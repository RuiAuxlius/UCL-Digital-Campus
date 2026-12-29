"""Small standalone workplace audit, uses the same old building modules as the city."""
import argparse,json,sys,time,math
from pathlib import Path
sys.dont_write_bytecode=True
start=time.monotonic()
T=Path(__file__).resolve().parent;R=T.parents[1]
sys.path[:0]=list(map(str,(R/'04_Scripts',R/'19_Campus',T.parent/'architecture',T.parent/'east',T.parent)))
p=argparse.ArgumentParser()
p.add_argument('tag')
p.add_argument('--earth',action='store_true')
p.add_argument('--hub',action='store_true')
p.add_argument('--support',action='store_true')
p.add_argument('--slim',action='store_true')
p.add_argument('--project',action='store_true')
p.add_argument('--views',default='')
p.add_argument('--audit',action='store_true')
p.add_argument('--bevel',action='store_true')
p.add_argument('--dry',action='store_true')
p.add_argument('--probe',action='store_true')
p.add_argument('--width',default=437,type=int)
p.add_argument('--samples',default=3,type=int)
p.add_argument('--threads',default=2,type=int)
p.add_argument('--limit',type=int,default=0,help='Stop previews after N seconds, zero for no limit')
p.add_argument('--sky',default='rain')
a=p.parse_args()
assert a.tag.startswith('maps_') and a.tag[5:].isalnum()
assert a.width<=960 and a.samples<=16
import geo as g,campus_api as cap
if a.earth:
    import maps_earth_test
    mods=maps_earth_test.build(a)
elif a.hub:
    import medical,gallery,wilkins_inside as w,graduate as hub
    import gallery_prints,medical_cafe
    gallery.ACTIVE=('ground',)
    mods=(w,medical,gallery,hub)
    cap.begin(mods)
    import wings
    wings.masses()
    cap.finish()
    names=('04 Quadrangle / South Wing','03 Wilkins / South Junction')
    for k in list(g.DATA):
        if not k[0] and k[1] not in names:del g.DATA[k]
    g.REFS[:]=[r for r in g.REFS if r[0] or r[1] in names]
    g.TEXT[:]=[r for r in g.TEXT if r[0] or r[1] in names]
    w.furniture()
    medical_cafe.build()
    gallery_prints.south()
    gallery_prints.views()
    for n in cap.ROUTES:
        if n.startswith('UCL Art Museum'):cap.ROUTES[n]=cap.ROUTES[n][7:]
    hub.build()
else:
    import north,north_physics as ph,north_hotel,unionlife as su,teaching as teach,maps_faculty as faculty
    mods=(north,su,teach,faculty)
    if a.support:
        import maps_union
        mods=mods+(maps_union,)
    cap.begin(mods);cap.finish()
    if a.support and a.slim:
        import maps_life,teaching_parts
        north_hotel.union(ph.P)
        su.build('G')
        maps_life.kit()
        teaching_parts.prototypes()
    else:
        ph.build()
        su.build('G')
        teach.build(False)
        faculty.build()
    if a.support:maps_union.build()
pal={}
for m in mods:pal.update(m.PALETTE)
missing={v[2]for v in g.REFS}-{k[0]for k in g.DATA}
assert not missing,missing
for name,pts in cap.ROUTES.items():
    for x,y in zip(pts,pts[1:]):
        if math.dist(x,y)<.002:raise ValueError(name,x)
meta=dict(name=a.tag,modules=[m.__name__ for m in mods],routes=cap.ROUTES,cameras=cap.CAMERAS)
vol={i:sum(len(v[2])for k,v in g.DATA.items()if k[1].startswith(i)) for i in ('43 ','44 ','54 ','56 ','MAPS')}
print('MAPS mesh',sum(len(v[2])for v in g.DATA.values()),vol,len(g.TEXT),'texts',len(g.REFS),'instances',len(cap.AREAS),'lights',len(cap.CAMERAS),'views',len(cap.ROUTES),'routes',flush=True)
source=T/(a.tag+'_source.json')
source.write_text(json.dumps(meta,ensure_ascii=False,indent=1))
if a.project:
    import maps_zproxy
    maps_zproxy.draw(a,g,pal,cap.CAMERAS,T,R);sys.exit(0)
if a.probe:
    from maps_probe import probe
    probe(meta,T/(a.tag+'_probe.json'))
if a.probe or a.dry:sys.exit(0)
import bpy,weather,finishes,interiors,walk
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
g.group('Temporary • campus grade')
g.box('Temporary slab',(-60,61,-.157),(403,308,.323),'sidewalk')
finishes.PALETTE.update(interiors.PALETTE);finishes.PALETTE.update(pal)
missing={k[2] for k in g.DATA if k[2]not in finishes.PALETTE}
if missing:print('EXTERNAL',missing)
g.compile_scene(interiors.material)
if a.hub:
    import maps_faculty
    maps_faculty.apply_materials()
for m in mods:
    if hasattr(m,'apply_materials'):m.apply_materials()
if not a.bevel:
    for ob in bpy.data.objects:
        for m in ob.modifiers:
            if m.type=='BEVEL':m.show_viewport=m.show_render=False
s.render.engine='CYCLES';s.render.threads_mode='FIXED';s.render.threads=a.threads
s.cycles.samples=a.samples;s.cycles.max_bounces=4;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=2
s.cycles.transparent_max_bounces=16;s.cycles.sample_clamp_indirect=5.;s.cycles.use_denoising=True
s.render.resolution_x=a.width;s.render.resolution_y=round(a.width*9/16);s.render.resolution_percentage=100;s.render.use_persistent_data=True
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
weather.install(s);weather.apply(s,a.sky)
for name,xyz,W,sx,sy,to,c,group in cap.AREAS:
    l=bpy.data.lights.new(name,'AREA');l.shape='RECTANGLE';l.size=sx;l.size_y=sy;l.energy=W;l.color=c
    ob=bpy.data.objects.new(name,l);s.collection.objects.link(ob);ob.location=xyz
    ob.rotation_euler=(Vector(to)-Vector(xyz)).to_track_quat('-Z','Y').to_euler()
CAMS={}
def cam(i,name,eye,target,mm,c):
    data=bpy.data.cameras.new(name);data.lens=mm;data.clip_start=.032;data.clip_end=1700
    ob=bpy.data.objects.new(name,data);c.objects.link(ob);ob.location=eye
    ob.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    if i in CAMS:raise KeyError(i)
    CAMS[i]=ob;return ob
for i,q in cap.CAMERAS.items():
    ob=cam(i,q['name'],q['eye'],q['target'],q['lens'],s.collection)
    ob.data.shift_y=q.get('shift',0.)
    ob['ev']=q.get('ev',0.)
    ob['ratio']=q.get('ratio',16/9)
# The 20_London city uses unwrapped yaw through pitched staircases and a
# sparse walk namespace. The original 009 animator collides with CAM 139–141.
import walks3
meta['tracks']=walks3.animate(cam,s.collection,cap.ROUTES)
source.write_text(json.dumps(meta,ensure_ascii=False,indent=1))
if a.audit:
    from east_check import audit
    audit(s,meta,lambda i:CAMS[i],lambda *q:print(*q,flush=True),T/(a.tag+'_walk.json'),a.bevel)
base=s.view_settings.exposure
for k in a.views.split(',') if a.views else ():
    if a.limit and time.monotonic()-start>a.limit:
        print('Stopped before',k,'for preview budget',a.limit,flush=True)
        break
    row=list(map(int,k.split(':')));i=row[0];ob=s.camera=CAMS[i]
    s.frame_set(row[1] if len(row)>1 else 1)
    s.view_settings.exposure=base+ob.get('ev',0.)
    s.render.resolution_y=round(a.width/ob.get('ratio',16/9))
    s.render.filepath=str(T/(a.tag+'_'+k.replace(':','-')+'.png'))
    bpy.ops.render.render(write_still=True);print('View',k,'elapsed',round(time.monotonic()-start,2),flush=True)
