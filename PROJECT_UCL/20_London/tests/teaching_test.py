"""Compile just the Teaching modules. Optional checks use Blender's own evaluated geometry.
Example from 20_London: ../../.venv/bin/python tests/teaching_test.py math 530,532 --tag b
"""
import argparse,json,os,sys,time,math
from pathlib import Path
T=Path(__file__).resolve().parent
R=T.parents[1]
sys.path[:0]=[str(R/'04_Scripts'),str(R/'19_Campus'),str(T.parent/'architecture')]
p=argparse.ArgumentParser()
p.add_argument('part',choices=['math','chadwick','geography','huxley'])
p.add_argument('numbers',nargs='?',default='')
p.add_argument('--width',type=int,default=512)
p.add_argument('--samples',type=int,default=3)
p.add_argument('--tag',default='a')
p.add_argument('--audit',action='store_true')
p.add_argument('--legacy',action='store_true')
p.add_argument('--bevel',action='store_true')
p.add_argument('--geom',action='store_true')
p.add_argument('--sky',default='rain')
a=p.parse_args()
assert a.tag.isalnum() and a.width<=960 and a.samples<=16
import geo as g, campus_api as cap, teaching as n
pal=n.PALETTE.copy()
from teaching_parts import prototypes
if a.part=='math':
    import unionlife as su,north_hotel,north_physics
    cap.begin([su,n]);cap.finish()
    north_hotel.union(north_physics.P)
    su.build('G')
    pal.update(su.PALETTE)
    cap.ROUTES.clear()
    n.build(False)
else:
    import importlib
    study=importlib.import_module('teaching_'+a.part)
    if a.part in ('chadwick','geography'):
        import streets
        from types import SimpleNamespace
        cap.begin([streets,SimpleNamespace(prepare=study.C.ready,omit=study.C.remove)])
        import wings,lodges
        wings.masses();lodges.gates()
        cap.finish()
        # Keep only one end of the quad. No ground, portico, residential blocks or global lighting.
        def near(x):return x.startswith(study.C.group)or x.startswith('08 Gower Street')or(a.part=='geography' and x.startswith('04 Quadrangle / North Wing'))
        for k in list(g.DATA):
            if not near(k[1]):del g.DATA[k]
        g.REFS[:]=[r for r in g.REFS if near(r[1])]
        g.TEXT[:]=[r for r in g.TEXT if near(r[1])]
        pal.update(streets.PALETTE)
    if a.part=='huxley':
        cap.begin([study])
        import central
        central.south()
        cap.finish()
        for k in list(g.DATA):
            if k[1]!=study.LEGACY:del g.DATA[k]
        g.REFS[:]=[r for r in g.REFS if r[1]==study.LEGACY]
        g.TEXT[:]=[r for r in g.TEXT if r[1]==study.LEGACY]
        if a.legacy:
            import medical,medical_quad
            pal.update(medical.PALETTE)
            medical_quad.public_kits();medical_quad.external();medical_quad.hub()
            for i in list(cap.CAMERAS):
                if not 556<=i<=559:del cap.CAMERAS[i]
            g.group('Test • South Junction')
            for k in (680050665,50059493,877709714):
                g.prism('Context',central.ring(central.B[k]['xy']),-.142,14.421,'stock')
    prototypes()
    study.build()
missing={i[2] for i in g.REFS}-{k[0] for k in g.DATA}
if missing:print('MISSING PROTOTYPES',missing,flush=True)
print('TEACHING',sum(len(x[2])for x in g.DATA.values()),'faces',len(g.REFS),'refs',len(g.TEXT),'labels',len(cap.AREAS),'lights',flush=True)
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
        if i<530:continue
        for vec in ((0,0,-1),(0,0,1),(1,0,0),(-1,0,0),(0,1,0),(0,-1,0)):
            close=cast(q['eye'],vec,.237)
            if close:print('EYE',i,close,flush=True)
    (T/('teaching_'+a.tag+'_walk.json')).write_text(json.dumps(stats,ensure_ascii=False,indent=1))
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
cam=bpy.data.cameras.new('Teaching test');ob=bpy.data.objects.new('Teaching test',cam);s.collection.objects.link(ob);s.camera=ob
cam.clip_start=.04;cam.clip_end=500.
ev=s.view_settings.exposure
for i in map(int,a.numbers.split(',')):
    q=cap.CAMERAS[i];cam.lens=q['lens'];ob.location=q['eye'];ob.rotation_euler=(Vector(q['target'])-Vector(q['eye'])).to_track_quat('-Z','Y').to_euler()
    s.view_settings.exposure=ev+float(q.get('ev',0))
    cam.dof.use_dof=bool(q.get('focus'))
    if cam.dof.use_dof:cam.dof.focus_distance=q['focus'];cam.dof.aperture_fstop=q.get('aperture',6.3)
    s.render.filepath=str(T/('teaching_'+a.tag+'_%d.png'%i));t=time.monotonic();bpy.ops.render.render(write_still=True)
    print('VIEW',i,round(time.monotonic()-t,2),flush=True)
