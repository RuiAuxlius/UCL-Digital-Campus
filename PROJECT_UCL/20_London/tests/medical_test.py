"""Local isolated Blender study. Never loads or modifies a previous scene."""
import sys,os,math,json,time
from pathlib import Path
os.environ['PYTHONDONTWRITEBYTECODE']='1'
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent
R=D.parents[1]
sys.path[:0]=[str(D.parent/'architecture'),str(R/'19_Campus'),str(R/'04_Scripts')]
import geo,campus_api as api,medical
import argparse
ap=argparse.ArgumentParser()
ap.add_argument('numbers',nargs='*',type=int)
ap.add_argument('--width',type=int,default=640)
ap.add_argument('--samples',type=int,default=4)
ap.add_argument('--phase',default='I')
ap.add_argument('--cpu',action='store_true')
ap.add_argument('--weather',default='rain')
ap.add_argument('--focus',default='all')
ap.add_argument('--probe',action='store_true')
ap.add_argument('--wide',action='store_true')
ap.add_argument('--legacy',action='store_true')
a=ap.parse_args()
import wings
api.begin([medical])
for k in ('mesh','instance','label'):setattr(wings,k,getattr(geo,k))
import central
geo.group('01 Site / Datum')
geo.box('London ground',(0,0,-.47),(680,610,.5),'aggregate')
geo.box('Main precinct',(0,7,-.15),(164,151,.24),'mortar')
central.routes();central.south_walk()
geo.group('10 Central Campus / South Gate range')
geo.box('Anatomy wing',(87.6,-46.7,8),(14,37.79,16),'stockUmber')
geo.group('04 Quadrangle / South Wing')
fc=wings.Face(51.88,-21.945,-math.pi/2)
wings.wall(fc,52.55,15.42,13.12)
wings.rear_windows(fc.offset(0,-15.42,math.pi),52.55,15,13.09,True)
geo.group('Mock context')
geo.box('Petrie',(127.555,-20.999,7),(17.742,18.975,14),'stockFins')
if a.legacy:
    import district
    from gower_shared import WAYS
    for k in (27703112,90016556,875290549,875290550,224890389):geo.prism('Existing yard range',WAYS[k]['xy'],-.12,14,'stockArlesey')
    geo.box('AHB • sample planted bed',(74.851,35.726,.321),(4.495,3.201,.716),'stockLemon')
    for key,n,h,m,sty in district.PIECES:
        if key in medical.EXCLUDE:
            o=district.MAP[key];geo.group('09 Bloomsbury / '+o['name']);district.skin(district.ring(o['xy']),n,h,m,sty)
api.finish()
if a.focus=='all':medical.build()
else:
    for k in a.focus.split(','):__import__('medical_'+k).build()
print('faces',sum(len(k[2]) for k in geo.DATA.values()),'instances',len(geo.REFS),'text',len(geo.TEXT),'lights',len(api.AREAS),flush=True)
if not a.numbers and not a.probe:sys.exit(0)
import bpy,interiors,finishes,weather
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
finishes.PALETTE.update(interiors.PALETTE)
finishes.PALETTE.update(medical.PALETTE)
geo.compile_scene(interiors.material)
medical.apply_materials()
weather.install(s);weather.apply(s,a.weather)
def orient(o,p,t):
    o.location=p;o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
for name,p,w,x,y,t,col,g in api.AREAS:
    l=bpy.data.lights.new(name,'AREA');l.shape='RECTANGLE';l.size=x;l.size_y=y;l.energy=w;l.color=col
    o=bpy.data.objects.new(name,l);s.collection.objects.link(o);orient(o,p,t)
if a.probe:
    import medical_probe
    medical_probe.probe(s,api)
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
    s.render.filepath=str(D/('medical_'+a.phase+str(i)+'.png'))
    t=time.monotonic();bpy.ops.render.render(write_still=True)
    print('View',i,'seconds',round(time.monotonic()-t,2),flush=True)
