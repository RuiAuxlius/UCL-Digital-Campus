"""Local isolated Blender study. Never loads or modifies a previous scene."""
import sys,os,math,json,time
from pathlib import Path
os.environ['PYTHONDONTWRITEBYTECODE']='1'
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent
R=D.parents[1]
sys.path[:0]=[str(D.parent/'architecture'),str(R/'19_Campus'),str(R/'04_Scripts')]
import geo,campus_api as api,engineering
import argparse
ap=argparse.ArgumentParser()
ap.add_argument('numbers',nargs='*',type=int)
ap.add_argument('--width',type=int,default=640)
ap.add_argument('--samples',type=int,default=4)
ap.add_argument('--phase',default='I')
ap.add_argument('--cpu',action='store_true')
ap.add_argument('--weather',default='rain')
ap.add_argument('--focus',choices=['room','making','front','gower','darwin','rockefeller','all'],default='all')
ap.add_argument('--probe',action='store_true')
ap.add_argument('--shop',action='store_true')
ap.add_argument('--legacy',action='store_true')
a=ap.parse_args()
legacy=a.legacy or a.focus=='rockefeller'
if legacy:
    import grant, central
    api.begin([engineering,grant])
    import cruciform
    cruciform.library()
    cruciform.side_blocks({k:v['xy'] for k,v in central.B.items()},True)
    if a.legacy:
        central.south_walk()
    api.finish()
    grant.build()
    api.route('Legacy • visitor side of University Street',[(44.947,-82.216,1.601),(46.53,-83.37,1.606),(47.528,-87.28,1.613),(47.546,-94.549,1.613),(45.6,-98.,1.6),(47.3,-99.4,1.602)])
    if a.legacy:api.route('Legacy • South Gate and Malet Place',[(78.189,-67.892,1.642),(78.182,-38.234,1.642),(78.182,-19.684,1.642),(79.666,-10.158,1.64),(81.055,-7.911,1.64),(91.941,-6.593,1.643),(110.661,-6.593,1.644),(119.611,-7.193,1.645)])

if a.shop:
    import gower_bookshop
    gower_bookshop.build()
if a.focus=='all':engineering.build()
else:
    __import__('eng_'+a.focus).build()
    if a.focus=='front':__import__('eng_room').build()
    if a.focus=='darwin':__import__('eng_gower').build()
print('faces',sum(len(k[2]) for k in geo.DATA.values()),'instances',len(geo.REFS),'text',len(geo.TEXT),'lights',len(api.AREAS),flush=True)
if not a.numbers and not a.probe:sys.exit(0)
import bpy,interiors,finishes,weather
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
api.begin([engineering])
geo.group('01 Site / Datum')
geo.box('Datum',(224,-71,-.192),(455,316,.214),'asphalt')
for x,y,w,d in [(147,-107,178,51),(337,-107,176,51),(335,-40,171,62),(121,-21,235,100)]:
    geo.box('Flagged',(x,y,-.056),(w,d,.12),'sidewalk')
geo.group('10 Central Campus / Public realm')
geo.box('South side yards',(159.035,17.009,-.139),(154.14,161.08,.229),'sidewalk')
api.finish()
finishes.PALETTE.update(interiors.PALETTE)
finishes.PALETTE.update(engineering.PALETTE)
if legacy:finishes.PALETTE.update(grant.PALETTE)
if a.legacy:
    import student_science as lib
    ang=math.atan2(.362,-30.433)
    lib.orient(155.049-lib.ENTRY*math.cos(ang),-11.908-lib.ENTRY*math.sin(ang),ang)
    lib.library_ramps();lib.library_front();lib.orient()
    finishes.PALETTE.update(lib.PALETTE)
geo.compile_scene(interiors.material)
engineering.apply_materials()
weather.install(s);weather.apply(s,a.weather)
def orient(o,p,t):
    o.location=p;o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
for name,p,w,x,y,t,col,g in api.AREAS:
    l=bpy.data.lights.new(name,'AREA');l.shape='RECTANGLE';l.size=x;l.size_y=y;l.energy=w;l.color=col
    o=bpy.data.objects.new(name,l);s.collection.objects.link(o);orient(o,p,t)
if a.probe:
    import eng_probe
    eng_probe.probe(s,api)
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
    s.render.filepath=str(D/('eng_'+a.phase+str(i)+'.png'))
    t=time.monotonic();bpy.ops.render.render(write_still=True)
    print('View',i,'seconds',round(time.monotonic()-t,2),flush=True)
