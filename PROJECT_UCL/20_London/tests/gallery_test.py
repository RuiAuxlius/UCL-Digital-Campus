"""Local Wilkins test. e.g. ../../.venv/bin/python tests/gallery_test.py law 42,43 --audit --tag run01"""
import argparse,json,os,sys,time,math
from pathlib import Path
T=Path(__file__).resolve().parent
R=T.parents[1]
sys.path[:0]=[str(R/'04_Scripts'),str(R/'19_Campus'),str(T.parent/'architecture')]
p=argparse.ArgumentParser()
p.add_argument('part',help='Commas separate modules. Use all for an assembled Wilkins test.')
p.add_argument('numbers',nargs='?',default='')
p.add_argument('--width',type=int,default=512)
p.add_argument('--samples',type=int,default=3)
p.add_argument('--tag',default='a')
p.add_argument('--audit',action='store_true')
p.add_argument('--legacy',action='store_true')
p.add_argument('--cafe',action='store_true')
p.add_argument('--bevel',action='store_true')
p.add_argument('--geom',action='store_true')
p.add_argument('--trim',default='')
p.add_argument('--sky',default='rain')
a=p.parse_args()
assert a.tag.isalnum() and a.width<=960 and a.samples<=16
import geo as g, campus_api as cap, gallery as n, wilkins_inside as w, importlib
if a.part!='all':n.ACTIVE=tuple(k for k in a.part.split(',') if k!='old')
pal={**w.PALETTE,**n.PALETTE}
mods=[w,n]
if a.legacy:
    import north
    mods=[w,north,n]
if a.cafe:
    import medical
    mods.insert(-1,medical);pal.update(medical.PALETTE)
cap.begin(mods)
import wings,portico,central
if a.trim=='flax':
    portico.building(False);portico.cupola(False)
else:
    wings.masses()
    if a.trim:portico.building(False);portico.cupola(False)
    else:portico.build()
    if "ground" in n.ACTIVE:central.eastern_range()
    central.garden()
cap.finish()
def near(x):
    return x.startswith(('02 Wilkins','03 Wilkins','06 Main Library','04 Quadrangle / South Wing','10 Central Campus / Bernard Katz','10 Central Campus / Japanese Garden','10 Central Campus / Wilkins Terrace'))
for k in list(g.DATA):
    if not near(k[1]) and not k[0]:del g.DATA[k]
g.REFS[:]=[r for r in g.REFS if near(r[1]) or r[0]]
g.TEXT[:]=[r for r in g.TEXT if near(r[1]) or r[0]]
if a.trim=='flax':
    w.jbr=w.garden_room=w.cloisters=lambda:None
w.build()
if a.legacy:north.connect_wilkins()
n.build()
if a.cafe:
    import medical_cafe
    medical_cafe.build()
if a.trim=='flax':
    for k in list(cap.ROUTES):
        if not any(t in k for t in ('Portico to Donaldson','Membership','Flaxman','Donaldson to the law')):del cap.ROUTES[k]
if a.trim=='rooms':
    def trim(k):return k.startswith('02 Wilkins') or k.startswith('04 Quadrangle')
    for k in list(g.DATA):
        if trim(k[1]) and not k[0]:del g.DATA[k]
    g.REFS[:]=[r for r in g.REFS if not trim(r[1])or r[0]]
    g.TEXT[:]=[r for r in g.TEXT if not trim(r[1])or r[0]]
missing={i[2] for i in g.REFS}-{k[0] for k in g.DATA}
if missing:print('MISSING PROTOTYPES',missing,flush=True)
print('GALLERY',sum(len(x[2])for x in g.DATA.values()),'faces',len(g.REFS),'refs',len(g.TEXT),'labels',len(cap.AREAS),'lights',flush=True)
if a.geom:sys.exit(bool(missing))

g.group('Test • context slab')
g.box('Test ground',(-60,19,-.132),(420,411,.25),'paving')
import bpy,finishes,weather,interiors
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
finishes.PALETTE.update(interiors.PALETTE);finishes.PALETTE.update(pal)
g.compile_scene(interiors.material);n.apply_materials()
for ob in bpy.data.objects:
    for mod in ob.modifiers:
        if mod.type=='BEVEL' and not a.bevel:mod.show_viewport=mod.show_render=False
if a.audit:
    dep=bpy.context.evaluated_depsgraph_get();bpy.context.view_layer.update()
    def cast(p,vec,dist):
        hit,loc,normal,i,o,mat=s.ray_cast(dep,Vector(p),Vector(vec),distance=dist)
        if hit:return o.name,o.users_collection[0].name,tuple(round(u,3)for u in loc)
    if a.part:
        # Small bins keep the ray test proportional to the local geometry. Repeated
        # foliage uses a single BVH per evaluated mesh with inverse-scaled rays.
        from mathutils.bvhtree import BVHTree
        from collections import defaultdict
        bins=defaultdict(list);trees={}
        def key(x):return math.floor(x/5.)
        for hit in dep.object_instances:
            ob=hit.object
            if ob.type!='MESH':continue
            mat=hit.matrix_world.copy()
            pts=[mat@Vector(v) for v in ob.bound_box]
            (x,X),(y,Y),(z,Z)=[(min(v),max(v))for v in zip(*pts)]
            if X<-100 or x>100 or Y<-99 or y>111 or z>25.5 or Z<-.45:continue
            full=ob.name
            if full not in trees:trees[full]=BVHTree.FromObject(ob,dep)
            inv=mat.inverted_safe()
            record=((x-.31,X+.31,y-.31,Y+.31,z-.64,Z+.64),trees[full],mat,inv,inv.to_3x3(),full,ob.original.users_collection[0].name if ob.original.users_collection else "")
            for u in range(key(x-.31),key(X+.31)+1):
                for v in range(key(y-.31),key(Y+.31)+1):bins[u,v].append(record)
        def cast(p,vec,dist):
            x,y,z=p;q=Vector(p);d=Vector(vec);nearest=None
            for (a,A,b,B,c,C),tree,mat,inv,rot,full,coll in bins[key(x),key(y)]:
                if not a<=x<=A or not b<=y<=B or not c<=z<=C:continue
                dv=rot@d
                loc,_,_,_=tree.ray_cast(inv@q,dv,dist*dv.length)
                if loc is None:continue
                w=mat@loc
                dist=(w-q).length
                nearest=full,coll,tuple(round(v,3)for v in w)
            return nearest
    stats={}
    for title,pts in cap.ROUTES.items():
        events=[];probes=0
        for A,B in zip(pts,pts[1:]):
            steps=math.ceil(math.dist(A,B)/.087)
            for i in range(steps+1):
                x,y,z=[u+(v-u)*i/steps for u,v in zip(A,B)]
                probes+=1
                for dz in (0,.59,1.104):
                    q=(x,y,z-dz)
                    for v in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1)):
                        h=cast(q,v,.198 if dz==.59 else .147)
                        if h:
                            events.append(('collision',h));break
                ground=cast((x,y,z-1.31),(0,0,-1),.628)
                if not ground:events.append(('missing floor',tuple(round(v,3)for v in [x,y,z])))
                elif abs(ground[-1][-1]-(z-1.62))>.229:events.append(('level break',ground))
        stats[title]=dict(probes=probes,events=events)
        print('WALK',title,probes,len(events),events[:2],flush=True)
    for i,q in cap.CAMERAS.items():
        if not 40<=i<=49 and not 690<=i<=729 and not 800<=i<=849:continue
        for vec in ((0,0,-1),(0,0,1),(1,0,0),(-1,0,0),(0,1,0),(0,-1,0)):
            close=cast(q['eye'],vec,.237)
            if close:print('EYE',i,close,flush=True)
    (T/('gallery_'+a.tag+'_walk.json')).write_text(json.dumps(stats,ensure_ascii=False,indent=1))
if not a.numbers:sys.exit(0)
s.render.engine='CYCLES';s.render.threads_mode='FIXED';s.render.threads=3
s.cycles.samples=a.samples;s.cycles.max_bounces=3;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=2
s.cycles.transparent_max_bounces=12;s.cycles.sample_clamp_indirect=5.;s.cycles.use_denoising=True
s.render.resolution_x=a.width;s.render.resolution_y=round(a.width*9/16);s.render.resolution_percentage=100;s.render.use_persistent_data=True
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
weather.install(s);weather.apply(s,a.sky)
for name,xyz,W,sx,sy,to,c,group in cap.AREAS:
    l=bpy.data.lights.new(name,'AREA');l.shape='RECTANGLE';l.size=sx;l.size_y=sy;l.energy=W;l.color=c
    obj=bpy.data.objects.new(name,l);s.collection.objects.link(obj);obj.location=xyz
    obj.rotation_euler=(Vector(to)-Vector(xyz)).to_track_quat('-Z','Y').to_euler()
cam=bpy.data.cameras.new('Wilkins test');ob=bpy.data.objects.new('Wilkins test',cam);s.collection.objects.link(ob);s.camera=ob
cam.clip_start=.04;cam.clip_end=500.
ev=s.view_settings.exposure
for i in map(int,a.numbers.split(',')):
    if i==2:
        q=dict(eye=(0,-47,1.66),target=(0,3,3.2),lens=29.,shift=.131)
    elif i==1:
        q=dict(eye=(0,1.812,7.121),target=(0,11.193,7.663),lens=74.)
    else:q=cap.CAMERAS[i]
    s.render.resolution_y=round(a.width/q.get('ratio',16/9))
    cam.shift_y=q.get('shift',0)
    cam.lens=q['lens'];ob.location=q['eye'];ob.rotation_euler=(Vector(q['target'])-Vector(q['eye'])).to_track_quat('-Z','Y').to_euler()
    s.view_settings.exposure=ev+float(q.get('ev',0))
    cam.dof.use_dof=bool(q.get('focus'))
    if cam.dof.use_dof:cam.dof.focus_distance=q['focus'];cam.dof.aperture_fstop=q.get('aperture',6.3)
    s.render.filepath=str(T/('gallery_'+a.tag+'_%d.png'%i));t=time.monotonic();bpy.ops.render.render(write_still=True)
    print('VIEW',i,round(time.monotonic()-t,2),flush=True)
