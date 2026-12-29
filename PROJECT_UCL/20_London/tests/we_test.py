"""Local isolated Blender study. Never loads or modifies a previous scene."""
import sys,os,math,json,time
from pathlib import Path
os.environ['PYTHONDONTWRITEBYTECODE']='1'
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent
R=D.parents[1]
sys.path[:0]=[str(D.parent/'architecture'),str(R/'19_Campus'),str(R/'04_Scripts')]
import geo,campus_api as api,westend as cru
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
ap.add_argument('--street',action='store_true')
ap.add_argument('--join',action='store_true',help='Include the actual second half of the connector in the audit')
a=ap.parse_args()
import theatre as hub,gym
api.begin([hub,gym,cru])
import central as old,wings
for k,orig in (('mesh',api._orig),('instance',api._inst),('label',api._text)):
    for module in (old,wings):
        if getattr(module,k,None)is orig:setattr(module,k,getattr(geo,k))
geo.group('01 Site / Datum')
geo.box('London ground',(0,74,-.47),(148,132,.9),'aggregate')
if a.legacy:old.eastern_range()
if a.street:geo.group('10 Central Campus / Public realm');geo.box('Gordon apron',(-1.54,94.82,-.141),(205.62,25.61,.229),'sidewalk')
api.finish()
hub.build()
geo.group('Mock context')
if a.street:
    import endsleigh,endsleigh_walk as street
    street.street_kit();street.paving()
    street.stall(-2.318,-2.643,False);street.stall(6.879,-2.688,True)
else:
    geo.box('Gordon pavement',(0,93.7,-.041),(100,5.84,.248),'paving')
    geo.box('Gordon Street',(0,102.68,-.206),(100,12.22,.215),'asphalt')
if a.legacy:
    gym.flights()
    gym.F.walk('TeamUCL Gym • Gordon Street via the Theatre and third-floor reception',gym.path()[:13])
    api.camera(560,'Upper gym',(10.647,83.739,3.349),(14.31,83.878,3.433),18)
counts=lambda:(len(geo.DATA),len(geo.REFS),len(geo.TEXT),len(api.AREAS))
ct=counts()
if a.focus=='all':cru.build()
else:
    for k in a.focus.split(','):__import__('westend_'+k).build()
cru.after_geometry()
print('MODULE object deltas',tuple(m-n for m,n in zip(counts(),ct)),flush=True)
print('faces',sum(len(k[2]) for k in geo.DATA.values()),'instances',len(geo.REFS),'text',len(geo.TEXT),'lights',len(api.AREAS),flush=True)
if not a.numbers and not a.probe:sys.exit(0)
if a.join:
    import dining_terrace as terrace,westend_passage as wt
    terrace.passage()
    edge=api.ROUTES[wt.GATE][-1]
    # Probe a second journey after the seam through both open manual doors.
    # A separate test label keeps the synthetic extension out of exported routes.
    extra=[edge]+[[x,y,edge[2]] for x,y in [
        (-24.451,64.757),(-27.082,64.728),(-27.608,64.569),(-27.917,64.261),
        (-27.993,63.781),(-27.993,61.676),(-27.987,58.621),(-27.987,55.594)]]
    api.route('Test only • through dining portal',extra)
import bpy,interiors,finishes,weather
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
finishes.PALETTE.update(interiors.PALETTE)
if a.street:finishes.PALETTE.update(endsleigh.PALETTE)
finishes.PALETTE.update(gym.PALETTE)
finishes.PALETTE.update(cru.PALETTE)
if a.join:finishes.PALETTE.update(terrace.PALETTE)
geo.compile_scene(interiors.material)
cru.apply_materials()
print('Blender objects',len(bpy.data.objects),flush=True)
weather.install(s);weather.apply(s,a.weather)
def orient(o,p,t):
    o.location=p;o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
for name,p,w,x,y,t,col,g in api.AREAS:
    l=bpy.data.lights.new(name,'AREA');l.shape='RECTANGLE';l.size=x;l.size_y=y;l.energy=w;l.color=col
    o=bpy.data.objects.new(name,l);s.collection.objects.link(o);orient(o,p,t)
if hasattr(cru,'animate'):cru.animate(s,None,{})
if a.probe:
    import we_probe
    we_probe.probe(s,api)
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
    s.render.filepath=str(D/('we_'+a.phase+str(i)+'.png'))
    t=time.monotonic();bpy.ops.render.render(write_still=True)
    print('View',i,'seconds',round(time.monotonic()-t,2),flush=True)
