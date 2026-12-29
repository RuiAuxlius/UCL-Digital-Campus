"""Local isolated Blender study. Never loads or modifies a previous scene."""
import sys,os,math,json,time
from pathlib import Path
os.environ['PYTHONDONTWRITEBYTECODE']='1'
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent
R=D.parents[1]
sys.path[:0]=[str(D.parent/'architecture'),str(R/'19_Campus'),str(R/'04_Scripts')]
import geo,campus_api as api,ramsay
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
import bloomsbury,random
api.begin([ramsay]);api.finish()
geo.group('29  /  Bloomsbury streets / Ground')
bloomsbury.box('Outer datum',(7.5,-735,-.303),(635.,930.,.339),'rhSand')
geo.group('Mock context')
if a.legacy:
    from gower_shared import WAYS
    from shapely.geometry import Polygon,box as region
    geo.box('Grant and University Street test slab',(41,-180,-.16),(63,188,.271),'rhSand')
    for q in json.loads((D.parent/'survey/local_trees.json').read_text()):
        x,y=q['xy']
        if (25<x<52 and -440<y<-94) or (-51<x<35 and -449<y<-337):
            geo.cyl('Camden • test stem',(x,y,1.766),max(.082,float(q['dbh'] or 14)*.005),3.661,'bark',8)
    for x,y in ((33.923,-240.391),(44.086,-220.162),(35.615,-207.663),(32.869,-425.29),(33.169,-417.606)):
        geo.cyl('OSM • test stem',(x,y,1.736),.223,3.665,'bark',8)
    for k,w in WAYS.items():
        if k in ramsay.EXCLUDE:continue
        if not any(-60<x<75 and -453<y<-150 for x,y in w['xy']):continue
        if len(w['xy'])<3 or w.get('building')in ('roof','no'):continue
        geo.prism('Existing building',w['xy'],-.269,16.711,'stockFitz')
else:
    geo.box('Temporary road',(0,-391,-.106),(211,111,.159),'rhRoad')
if a.focus=='all':ramsay.build()
else:
    for k in a.focus.split(','):__import__('ramsay_'+k).build()
print('faces',sum(len(k[2]) for k in geo.DATA.values()),'instances',len(geo.REFS),'text',len(geo.TEXT),'lights',len(api.AREAS),flush=True)
if not a.numbers and not a.probe:sys.exit(0)
import bpy,interiors,finishes,weather
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
finishes.PALETTE.update(interiors.PALETTE)
finishes.PALETTE.update(ramsay.PALETTE)
geo.compile_scene(interiors.material)
ramsay.apply_materials()
print('Blender objects',len(bpy.data.objects),flush=True)
if not a.probe:
    api.camera(9000,'The Qube from Whitfield Street',(31.517,-355.869,1.837),(49.456,-341.767,9.71),17.411)
    api.camera(9001,'Ramsay Hall • Whitfield',(41.216,-359.785,1.677),(31.263,-335.255,5.883),19.571)
    api.camera(9002,'Maple + Midford',(44.381,-307.717,1.777),(30.371,-320.131,6.287),19)
    api.camera(9003,'2 Maple Street',(39.684,-308.576,1.701),(30.277,-296.169,5.236),19)
    api.camera(9004,'Maple Street • street lamps',(33.69,-302.681,1.64),(45.87,-331.336,4.844),18)
    api.camera(9005,'University Street • street to Maple',(31.32,-279.462,1.707),(35.63,-320.228,5.988),21)
weather.install(s);weather.apply(s,a.weather)
def orient(o,p,t):
    o.location=p;o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
for name,p,w,x,y,t,col,g in api.AREAS:
    l=bpy.data.lights.new(name,'AREA');l.shape='RECTANGLE';l.size=x;l.size_y=y;l.energy=w;l.color=col
    o=bpy.data.objects.new(name,l);s.collection.objects.link(o);orient(o,p,t)
if a.probe:
    import ramsay_probe
    ramsay_probe.probe(s,api)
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
s.render.threads_mode='FIXED';s.render.threads=2
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
for o in bpy.data.objects:
    for m in o.modifiers:
        if m.type=='BEVEL':m.show_render=False
c=bpy.data.objects.new('Camera',bpy.data.cameras.new('Local view'));s.camera=c;s.collection.objects.link(c);c.data.clip_start=.025
for i in a.numbers:
    v=api.CAMERAS[i]
    orient(c,v['eye'],v['target']);c.data.lens=v['lens']
    s.render.filepath=str(D/('ramsay_'+a.phase+str(i)+'.png'))
    t=time.monotonic();bpy.ops.render.render(write_still=True)
    print('View',i,'seconds',round(time.monotonic()-t,2),flush=True)
