"""Local isolated Blender study. Never loads or modifies a previous scene."""
import sys,os,math,json,time
from pathlib import Path
os.environ['PYTHONDONTWRITEBYTECODE']='1'
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent
R=D.parents[1]
sys.path[:0]=[str(D.parent/'architecture'),str(R/'19_Campus'),str(R/'04_Scripts')]
import geo,campus_api as api,cruciform_detail as cru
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
import cruciform_hub as hub
api.begin([hub,cru])
import cruciform as old
for k,orig in (('mesh',api._orig),('instance',api._inst),('label',api._text)):
    if getattr(old,k,None)is orig:setattr(old,k,getattr(geo,k))
geo.group('01 Site / Datum')
geo.box('London ground',(0,0,-.47),(680,610,.5),'aggregate')
geo.box('West pavement',(0,-93,-.121),(308,27.3,.22),'paving')
geo.box('Gower Street',(0,-74,-.19),(370,10.4,.14),'asphalt')
old.build()
api.finish()
hub.build()
if a.legacy:
    geo.group('Mock context')
    geo.box('Gower lane',(0,-74.46,-.103),(239,11.11,.075),'asphalt')
    geo.box('Gower flags',(0,-81.22,-.033),(239,3.79,.072),'paving')
    geo.box('Gate pavement',(0,-66.763,-.1),(238,4.191,.207),'paving')
    geo.box('UCLH side',(0,-156.809,-.17),(226,6.115,.189),'paving')
    for x,w in ((-47,73),(44,67)):
        geo.box('Chadwick',(x,-57,8.541),(w,17.,17.532),'stone')
    api.route('Grant current route test',[(-.19,-80.86,1.62),(2.351,-81.33,1.62),(18.172,-81.806,1.613),(32.174,-81.682,1.613)])
    for q in json.loads((D.parent/'survey/local_trees.json').read_text()):
        x,y=q['xy']
        if -119<x<35.4 and -152.63<y<-65:
            geo.cyl('Camden • test stem',(x,y,1.766),max(.082,float(q['dbh'] or 14)*.005),3.661,'bark',8)
counts=lambda:(len(geo.DATA),len(geo.REFS),len(geo.TEXT),len(api.AREAS))
ct=counts()
if a.focus=='all':cru.build()
else:
    for k in a.focus.split(','):__import__('cruciform_'+k).build()
print('MODULE object deltas',tuple(m-n for m,n in zip(counts(),ct)),flush=True)
print('faces',sum(len(k[2]) for k in geo.DATA.values()),'instances',len(geo.REFS),'text',len(geo.TEXT),'lights',len(api.AREAS),flush=True)
if not a.numbers and not a.probe:sys.exit(0)
import bpy,interiors,finishes,weather
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
finishes.PALETTE.update(interiors.PALETTE)
finishes.PALETTE.update(cru.PALETTE)
geo.compile_scene(interiors.material)
cru.apply_materials()
print('Blender objects',len(bpy.data.objects),flush=True)
weather.install(s);weather.apply(s,a.weather)
def orient(o,p,t):
    o.location=p;o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
for name,p,w,x,y,t,col,g in api.AREAS:
    l=bpy.data.lights.new(name,'AREA');l.shape='RECTANGLE';l.size=x;l.size_y=y;l.energy=w;l.color=col
    o=bpy.data.objects.new(name,l);s.collection.objects.link(o);orient(o,p,t)
if a.probe:
    import cru_probe
    cru_probe.probe(s,api)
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
    orient(c,v['eye'],v['target']);c.data.lens=v['lens'];c.data.shift_y=v.get('shift',0)
    s.render.filepath=str(D/('cru_'+a.phase+str(i)+'.png'))
    t=time.monotonic();bpy.ops.render.render(write_still=True)
    print('View',i,'seconds',round(time.monotonic()-t,2),flush=True)
