"""Local isolated Blender study. Never loads or modifies a previous scene."""
import sys,os,math,json,time
from pathlib import Path
os.environ['PYTHONDONTWRITEBYTECODE']='1'
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent
R=D.parents[1]
sys.path[:0]=[str(D.parent/'architecture'),str(R/'19_Campus'),str(R/'04_Scripts')]
import geo,campus_api as api,gower
import argparse
ap=argparse.ArgumentParser()
ap.add_argument('numbers',nargs='*',type=int)
ap.add_argument('--width',type=int,default=640)
ap.add_argument('--samples',type=int,default=4)
ap.add_argument('--phase',default='I')
ap.add_argument('--cpu',action='store_true')
ap.add_argument('--weather',default='rain')
ap.add_argument('--focus',choices=['shop','houses','all'],default='all')
ap.add_argument('--probe',action='store_true')
a=ap.parse_args()
if a.focus=='shop':
    import gower_bookshop as shop
    shop.build()
elif a.focus=='houses':
    import gower_houses as houses
    houses.build()
else:gower.build()
print('faces',sum(len(k[2]) for k in geo.DATA.values()),'instances',len(geo.REFS),'text',len(geo.TEXT),'lights',len(api.AREAS),flush=True)
if not a.numbers and not a.probe:sys.exit(0)
import bpy,interiors,finishes,weather
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
geo.group('Test / Surrounds')
geo.box('Datum',(224,-71,-.192),(455,316,.214),'asphalt')
for x,y,w,d in [(147,-107,178,51),(337,-107,176,51),(335,-40,171,62),(206,-40,61,62)]:
    geo.box('Flagged',(x,y,-.056),(w,d,.12),'sidewalk')
finishes.PALETTE.update(interiors.PALETTE)
finishes.PALETTE.update(gower.PALETTE)
geo.compile_scene(interiors.material)
if hasattr(gower,'apply_materials'):gower.apply_materials()
weather.install(s);weather.apply(s,a.weather)
def orient(o,p,t):
    o.location=p;o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
for name,p,w,x,y,t,col,g in api.AREAS:
    l=bpy.data.lights.new(name,'AREA');l.shape='RECTANGLE';l.size=x;l.size_y=y;l.energy=w;l.color=col
    o=bpy.data.objects.new(name,l);s.collection.objects.link(o);orient(o,p,t)
if a.probe:
    import gower_probe
    gower_probe.probe(s,api)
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
    s.render.filepath=str(D/('gower_'+a.phase+str(i)+'.png'))
    t=time.monotonic();bpy.ops.render.render(write_still=True)
    print('View',i,'seconds',round(time.monotonic()-t,2),flush=True)
