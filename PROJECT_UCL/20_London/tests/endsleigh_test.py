"""Compile just the Endsleigh modules. Optional checks use Blender's own evaluated geometry.
Example from 20_London: ../../.venv/bin/python tests/endsleigh_test.py bentham 237,238 --tag b
"""
import argparse,json,os,sys,time,math
from pathlib import Path
T=Path(__file__).resolve().parent
R=T.parents[1]
sys.path[:0]=[str(R/'04_Scripts'),str(R/'19_Campus'),str(T.parent/'architecture')]
p=argparse.ArgumentParser()
p.add_argument('part',choices=['shell','bentham','drayton','gordon','ingold','ingold_shell','walk','endsleigh'])
p.add_argument('numbers',nargs='?',default='')
p.add_argument('--width',type=int,default=512)
p.add_argument('--samples',type=int,default=3)
p.add_argument('--tag',default='a')
p.add_argument('--audit',action='store_true')
p.add_argument('--legacy',action='store_true')
p.add_argument('--street',action='store_true')
p.add_argument('--bevel',action='store_true')
p.add_argument('--geom',action='store_true')
p.add_argument('--sky',default='rain')
a=p.parse_args()
assert a.tag.isalnum() and a.width<=960 and a.samples<=16
import geo as g, campus_api as cap, endsleigh as n
pal=n.PALETTE.copy()

if a.street:
    assert a.part=='walk'
    import endsleigh_ingold as c, endsleigh_gordon as d, bartlett_parts, bartlett_school, bartlett_street, north_hotel, north_physics, student_science as sc, theatre,central
    pal.update(sc.PALETTE);pal.update(theatre.PALETTE);pal.update(bartlett_parts.PALETTE)
    cap.begin([theatre,sc]);central.eastern_range();central.routes();cap.finish()
    north_hotel.union(north_physics.P)
    import bartlett_studio
    bartlett_studio.prototypes();bartlett_school.facade();bartlett_street.build('A')
    theatre.shell();sc.orient();sc.student_shell()
    c.envelope();c.views()
    d.envelope();d.views()
    cap.ROUTES.clear()
    previous=T.parent/'logs'/'Rain09.json'
    if previous.exists():
        old=json.loads(previous.read_text())
        for name,pts in old['routes'].items():
            keep=[p for p in pts if -90<p[0]<70 and 90<p[1]<110 and p[2]<3]
            if len(keep)>1:cap.route('Reference | '+name,keep)
        for i in (54,151,156):
            if str(i) in old['cameras']:cap.CAMERAS[i]=old['cameras'][str(i)]
if a.legacy:
    cap.begin([n])
    import district
    district.build()
    cap.finish()
if a.part=='endsleigh':n.build()
elif a.part=='ingold_shell':
    import endsleigh_ingold as c
    c.envelope();c.views()
elif a.part=='shell':
    import endsleigh_bentham as b
    b.exterior();b.views()
else:
    import importlib
    importlib.import_module('endsleigh_'+a.part).build()
missing={i[2] for i in g.REFS}-{k[0] for k in g.DATA}
if missing:print('MISSING PROTOTYPES',missing,flush=True)
print('ENDSLEIGH',sum(len(x[2])for x in g.DATA.values()),'faces',len(g.REFS),'refs',len(g.TEXT),'labels',len(cap.AREAS),'lights',flush=True)
if a.geom:sys.exit(0)

g.group('Test • context slab')
n.carve_surface(g.box)('Test ground',(-60,190,-.132),(420,411,.25),'paving')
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
    if a.street:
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
            if X<-91 or x>72 or Y<89 or y>111 or z>2.1 or Z<-.45:continue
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
    (T/('endsleigh_'+a.tag+'_walk.json')).write_text(json.dumps(stats,ensure_ascii=False,indent=1))
if not a.numbers:sys.exit(0)
s.render.engine='CYCLES';s.render.threads_mode='FIXED';s.render.threads=4
s.cycles.samples=a.samples;s.cycles.max_bounces=3;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=2
s.cycles.transparent_max_bounces=12;s.cycles.sample_clamp_indirect=5.;s.cycles.use_denoising=True
s.render.resolution_x=a.width;s.render.resolution_y=round(a.width*9/16);s.render.resolution_percentage=100;s.render.use_persistent_data=True
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
weather.install(s);weather.apply(s,a.sky)
for name,xyz,W,sx,sy,to,c,group in cap.AREAS:
    l=bpy.data.lights.new(name,'AREA');l.shape='RECTANGLE';l.size=sx;l.size_y=sy;l.energy=W;l.color=c
    obj=bpy.data.objects.new(name,l);s.collection.objects.link(obj);obj.location=xyz
    obj.rotation_euler=(Vector(to)-Vector(xyz)).to_track_quat('-Z','Y').to_euler()
cam=bpy.data.cameras.new('Endsleigh test');ob=bpy.data.objects.new('Endsleigh test',cam);s.collection.objects.link(ob);s.camera=ob
cam.clip_start=.04;cam.clip_end=500.
ev=s.view_settings.exposure
for i in map(int,a.numbers.split(',')):
    q=cap.CAMERAS[i];cam.lens=q['lens'];ob.location=q['eye'];ob.rotation_euler=(Vector(q['target'])-Vector(q['eye'])).to_track_quat('-Z','Y').to_euler()
    s.view_settings.exposure=ev+float(q.get('ev',0))
    cam.dof.use_dof=bool(q.get('focus'))
    if cam.dof.use_dof:cam.dof.focus_distance=q['focus'];cam.dof.aperture_fstop=q.get('aperture',6.3)
    s.render.filepath=str(T/('endsleigh_'+a.tag+'_%d.png'%i));t=time.monotonic();bpy.ops.render.render(write_still=True)
    print('VIEW',i,round(time.monotonic()-t,2),flush=True)
