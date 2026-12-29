"""Compile just the northern modules. Optional checks use Blender's own evaluated geometry.
Example from 20_London: ../../.venv/bin/python tests/north_test.py klb 131,134 --tag b
"""
import argparse,json,os,sys,time,math
from pathlib import Path
T=Path(__file__).resolve().parent
R=T.parents[1]
sys.path[:0]=[str(R/'04_Scripts'),str(R/'19_Campus'),str(T.parent/'architecture')]
p=argparse.ArgumentParser()
p.add_argument('part',choices=['porch','klb','physics','slade','north'])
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
import geo as g, campus_api as cap, north_parts as n
pal=n.PALETTE.copy()
if a.legacy:
    import north,wilkins_inside as wi
    cap.begin([wi,north])
    import wings,central
    wings.build();central.kathleen();central.physics();central.routes()
    cap.finish()
    wi.build();pal.update(wi.PALETTE)
    cap.AREAS[:]=[r for r in cap.AREAS if r[1][0]<-40]
    cap.CAMERAS.clear();cap.ROUTES.clear()
    ok=lambda name:name.startswith(('03 Wilkins / North','04 Quadrangle / North','05 Gower / North','20 Wilkins / 02','20 Wilkins / 10','10 Central Campus'))
    for key in list(g.DATA):
        if not key[0] and not ok(key[1]):del g.DATA[key]
    g.TEXT[:]=[v for v in g.TEXT if v[0] or ok(v[1])]
    g.REFS[:]=[v for v in g.REFS if v[0] or ok(v[1])]
if a.part in ('klb','porch'):
    import north_klb as k
    k.envelope();k.outside_views()
    if a.part=='klb':k.inside()
elif a.part=='physics':
    import north_physics as ph
    ph.build()
elif a.part=='slade':
    import north_slade as sl
    sl.build()
else:
    import north
    north.build()
print('NORTH',sum(len(x[2])for x in g.DATA.values()),'faces',len(g.REFS),'refs',len(g.TEXT),'labels',len(cap.AREAS),'lights',flush=True)
if a.geom:sys.exit(0)
if a.part=='north':
    # Diagnostic angles only, outside the camera allocation of the assembled campus.
    from north_physics import P
    P.cam(931,'No 3',(-1.377,-39.471,6.54),(1.475,-26.312,7.14),13.3)
    P.cam(932,'Through route',(-1.789,-26.651,1.711),(.026,-7.743,3.221),22)
    P.cam(933,'Gower Place',(5.774,-35.371,2.11),(28.476,-31.336,5.942),17.4)
g.group('Test • context slab')
g.box('Datum',(-64,17,-.191 if a.legacy else -.128),(300,300,.25),'paving')
if a.part in ('porch','klb','north'):
    from north_klb import K
    if not a.legacy:K.b('Gower Place',0,-4.151,.012,137,5.253,.029,'asphalt')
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
    (T/('north_'+a.tag+'_walk.json')).write_text(json.dumps(stats,ensure_ascii=False,indent=1))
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
cam=bpy.data.cameras.new('North test');ob=bpy.data.objects.new('North test',cam);s.collection.objects.link(ob);s.camera=ob
cam.clip_start=.04;cam.clip_end=500.
ev=s.view_settings.exposure
for i in map(int,a.numbers.split(',')):
    q=cap.CAMERAS[i];cam.lens=q['lens'];ob.location=q['eye'];ob.rotation_euler=(Vector(q['target'])-Vector(q['eye'])).to_track_quat('-Z','Y').to_euler()
    s.view_settings.exposure=ev+float(q.get('ev',0))
    cam.dof.use_dof=bool(q.get('focus'))
    if cam.dof.use_dof:cam.dof.focus_distance=q['focus'];cam.dof.aperture_fstop=q.get('aperture',6.3)
    s.render.filepath=str(T/('north_'+a.tag+'_%d.png'%i));t=time.monotonic();bpy.ops.render.render(write_still=True)
    print('VIEW',i,round(time.monotonic()-t,2),flush=True)
