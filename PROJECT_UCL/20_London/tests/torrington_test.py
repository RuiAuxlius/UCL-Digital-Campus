"""Local isolated Blender study. Never loads or modifies a previous scene."""
import sys,os,math,json,time
from pathlib import Path
os.environ['PYTHONDONTWRITEBYTECODE']='1'
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent
R=D.parents[1]
sys.path[:0]=[str(D.parent/'architecture'),str(R/'19_Campus'),str(R/'04_Scripts')]
import geo,campus_api as api,torrington
import argparse
ap=argparse.ArgumentParser()
ap.add_argument('numbers',nargs='*',type=int)
ap.add_argument('--width',type=int,default=640)
ap.add_argument('--samples',type=int,default=4)
ap.add_argument('--phase',default='I')
ap.add_argument('--cpu',action='store_true')
ap.add_argument('--weather',default='rain')
ap.add_argument('--focus',choices=['house','lobby','theatre','west','street','huntley','chenies','all'],default='all')
ap.add_argument('--probe',action='store_true')
ap.add_argument('--shop',action='store_true')
ap.add_argument('--legacy',action='store_true')
ap.add_argument('--wide',action='store_true')
ap.add_argument('--grant',action='store_true')
a=ap.parse_args()
if a.grant:
    import grant,engineering
    api.begin([engineering,grant])
    import central,cruciform,eng_rockefeller
    cruciform.library()
    cruciform.side_blocks({k:v['xy'] for k,v in central.B.items()},True)
    api.finish()
    grant.build();eng_rockefeller.build()
if a.shop:
    import gower_bookshop
    gower_bookshop.build()
if a.focus=='all':torrington.build()
else:
    if a.focus in ('house','lobby','theatre'):
        import torrington_house as house
        house.build()
        if a.focus in ('lobby','theatre'):
            import torrington_lobby
            torrington_lobby.build()
        if a.focus=='theatre':__import__('torrington_theatre').build()
    elif a.focus=='huntley':
        import torrington_west as w,torrington_huntley as h
        w.furnishing();h.build()
    elif a.focus=='chenies':
        import torrington_west as w,torrington_huntley as h,torrington_lobby as l,torrington_chenies as cm,torrington_street as st
        w.furnishing();h.kits();l.stool('Office chair','tpCarbon');st.build();cm.build()
    else:__import__('torrington_'+a.focus).build()
print('faces',sum(len(k[2]) for k in geo.DATA.values()),'instances',len(geo.REFS),'text',len(geo.TEXT),'lights',len(api.AREAS),flush=True)
if not a.numbers and not a.probe:sys.exit(0)
import bpy,interiors,finishes,weather
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
import bloomsbury
api.begin([torrington])
geo.group('01 Site / Datum')
geo.box('London ground',(0,0,-.47),(680,610,.5),'aggregate')
api.finish()
geo.group('29  /  Bloomsbury streets / Ground')
bloomsbury.box('Paved city',(46.5,-214,-.287),(383,112,.311),'farGrey')
bloomsbury.box('Paved city',(281.5,-214,-.287),(87,112,.311),'farGrey')
bloomsbury.box('Outer datum',(230,-307,-.303),(280,74,.339),'farGrey')
if not a.legacy:
    geo.box('Footway',(234,-187,-.056),(6.,185,.12),'sidewalk')
    geo.box('Street',(241,-216,-.069),(10.,176,.105),'asphalt')
    geo.box('Footway',(246,-213,-.056),(6.,155,.12),'sidewalk')
else:
    import wings
    bloomsbury.Face=wings.Face
    for u in json.load(open(R/'19_Campus/geo/ways.json')):
        if u.get('highway') and any(35<x<308 and -304<y<-104 for x,y in u['xy']):bloomsbury.road(u)
    for row in json.load(open(D.parent/'survey/local_trees.json')):
        x,y=row['xy']
        if (221<x<258 or 40<x<229) and -283<y<-115:geo.cyl('Camden • trunk',(x,y,3.3),row['dbh']*.0053,6.7,'bark',14)
    geo.box('University St • pavement',(46.238,-124.928,-.018),(3.31,93,.041),'sidewalk',-.029)
    geo.box('Existing pavement',(235.256,-144.33,-.019),(3.82,55,.041),'sidewalk',-.028)
finishes.PALETTE.update(interiors.PALETTE)
finishes.PALETTE.update(torrington.PALETTE)
finishes.PALETTE.update(bloomsbury.PALETTE)
if a.grant:finishes.PALETTE.update(grant.PALETTE)
geo.compile_scene(interiors.material)
torrington.apply_materials()
weather.install(s);weather.apply(s,a.weather)
def orient(o,p,t):
    o.location=p;o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
for name,p,w,x,y,t,col,g in api.AREAS:
    l=bpy.data.lights.new(name,'AREA');l.shape='RECTANGLE';l.size=x;l.size_y=y;l.energy=w;l.color=col
    o=bpy.data.objects.new(name,l);s.collection.objects.link(o);orient(o,p,t)
if a.probe:
    import torrington_probe
    torrington_probe.probe(s,api)
if not a.numbers:sys.exit(0)
s.render.engine='CYCLES'
if not a.cpu:
    opts=bpy.context.preferences.addons['cycles'].preferences
    opts.compute_device_type='METAL';opts.refresh_devices()
    for d in opts.devices:d.use=d.type=='METAL'
s.cycles.device='CPU' if a.cpu else 'GPU'
s.render.use_persistent_data=True
s.render.resolution_x=a.width;s.render.resolution_y=round(a.width*.625);s.render.resolution_percentage=100
s.cycles.samples=a.samples;s.cycles.max_bounces=5;s.cycles.diffuse_bounces=2;s.cycles.use_denoising=True;s.cycles.glossy_bounces=2;s.cycles.sample_clamp_indirect=5
s.render.threads_mode='FIXED';s.render.threads=4
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
for o in bpy.data.objects:
    for m in o.modifiers:
        if m.type=='BEVEL':m.show_render=False
c=bpy.data.objects.new('Camera',bpy.data.cameras.new('Local view'));s.camera=c;s.collection.objects.link(c);c.data.clip_start=.025
for i in a.numbers:
    v=api.CAMERAS[i]
    orient(c,v['eye'],v['target']);c.data.lens=v['lens']
    s.render.filepath=str(D/('torrington_'+a.phase+str(i)+'.png'))
    t=time.monotonic();bpy.ops.render.render(write_still=True)
    print('View',i,'seconds',round(time.monotonic()-t,2),flush=True)
