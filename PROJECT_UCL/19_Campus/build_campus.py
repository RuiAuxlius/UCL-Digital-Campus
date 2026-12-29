"""Build the next campus version in a fresh Blender module process. Run from any directory."""
import sys,math,time,importlib,json,argparse,hashlib,os,re
from pathlib import Path
start=time.monotonic()
D=Path(__file__).resolve().parent;R=D.parent
sys.path[:0]=[str(D),str(R/'04_Scripts')]
parser=argparse.ArgumentParser()
parser.add_argument('version');parser.add_argument('--modules',default='cruciform_hub,wilkins_inside,student_science,ioe_arch,bloomsbury,petrie,grant,theatre,links')
parser.add_argument('--focus',default='');parser.add_argument('--start',default=2,type=int);parser.add_argument('--draft',action='store_true')
parser.add_argument('--legacy-views',action='store_true',help='Use the first 009 elevations and indoor framing.')
a=parser.parse_args()
for item in ('tests','logs','geo','images'):(D/item).mkdir(exist_ok=True)
(R/'10_Master_Scenes').mkdir(exist_ok=True)
assert re.fullmatch('[a-zA-Z0-9_-]+',a.version)
out=R/'10_Master_Scenes'/(a.version+'.blend') if not a.draft else D/'tests'/(a.version+'.blend')
if out.exists() and not a.draft:raise FileExistsError(out)
from campus_api import *
import campus_api as api
import bpy
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
s.name='UCL  •  A day inside Bloomsbury';s.unit_settings.system='METRIC';s.unit_settings.scale_length=1.
s['Coordinates']='55.7° true bearing of +Y, +Z up, 1 m/unit. See 02_GIS/transform.json'
s['Origin']=(-.13369609291339069,51.52466016234983)
s['Sources']='© OpenStreetMap contributors · ODbL 1.0 · https://www.openstreetmap.org/copyright • UCL, Historic England and architects. See 19_Campus.'
s['Scope']='Interpreted exterior and selected interior studies. Not a survey or wayfinding system.'
modules=[importlib.import_module(m) for m in a.modules.split(',') if m]
begin(modules)
for n in ('ground','wings','portico','cruciform','lodges','life','central','district','malet_vista'):
    print('008',n,flush=True);importlib.import_module(n).build()
finish()
for mod in modules:
    print('Add',mod.__name__,flush=True)
    if mod.__name__=='bloomsbury':mod.EXTRA=set().union(*(getattr(m,'EXCLUDE',set()) for m in modules))
    mod.build()
if not a.legacy_views:
    # Recompose still views with the completed street trees, storey sign and sorting kiosk in place.
    for k,eye,target,lens in [(68,[371.797,176.673,2.8],[364,205,9.58],20),(51,[32.89,75.76,1.804],[34.58,67.487,4.195],20),(56,[154.978,-19.76,1.945],[156.273,-25.522,1.865],22)]:
        if k in CAMERAS:CAMERAS[k].update(eye=eye,target=target,lens=lens)
if a.focus:
    keep=tuple(a.focus.split(','))
    for key in list(geo.DATA):
        if not key[0] and not key[1].startswith(keep):del geo.DATA[key]
    geo.REFS[:]=[row for row in geo.REFS if row[0] or row[1].startswith(keep)]
    geo.TEXT[:]=[row for row in geo.TEXT if row[0] or row[1].startswith(keep)]
import finishes,interiors,weather,cameras
finishes.PALETTE.update(interiors.PALETTE)
for module in modules:finishes.PALETTE.update(getattr(module,'PALETTE',{}))
report={'name':a.version,'modules':[m.__name__ for m in modules],'changes':dict(STATS),'materials':list(sorted(set(k[2] for k in geo.DATA))),
 'source_faces':sum(len(k[2]) for k in geo.DATA.values()),'source_vertices':sum(len(k[0])//3 for k in geo.DATA.values()),'cameras':CAMERAS,'routes':ROUTES,'lighting':AREAS}
colls=geo.compile_scene(interiors.material)
weather.install(s);cameras.make()
if not a.focus:
    import travel,film,flag_motion,controls
    travel.animate(s);flag_motion.install(s)
    (D/'12_Cameras').mkdir(exist_ok=True);(D/'11_Lighting').mkdir(exist_ok=True)
    film.ROOT=D;film.install(s)
    class Redirect:
        def __truediv__(self,key):return (R if str(key).startswith('04_Scripts') else D)/key
    controls.install(s,Redirect())
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=12;s.cycles.use_denoising=True;s.cycles.max_bounces=6;s.cycles.diffuse_bounces=4;s.cycles.glossy_bounces=3;s.cycles.sample_clamp_indirect=6
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100;s.render.fps=24;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
def collection(name):
    c=bpy.data.collections.new(name);s.collection.children.link(c);return c
lamps=collection('26  /  Interior daylight and fittings');cams=collection('27  /  Inside Bloomsbury');walks=collection('28  /  Walkthroughs')
for name,xyz,W,sx,sy,to,c,group in AREAS:
    l=bpy.data.lights.new(name,'AREA');l.shape='RECTANGLE';l.size=sx;l.size_y=sy;l.energy=W;l.color=c;l['interior_watts']=W;l['area']=group
    ob=bpy.data.objects.new(name,l);lamps.objects.link(ob);ob.location=xyz;ob.rotation_euler=(Vector(to)-Vector(xyz)).to_track_quat('-Z','Y').to_euler()
def cam(i,name,eye,target,mm,col):
    data=bpy.data.cameras.new(name);data.display_size=.27;data.clip_start=.024;data.clip_end=3000;data.lens=mm
    ob=bpy.data.objects.new('CAM %02d · '%i+name,data);col.objects.link(ob);ob.location=eye;ob.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    return ob
for k,v in CAMERAS.items():cam(k,v['name'],v['eye'],v['target'],v['lens'],cams)
from walk import animate
report['tracks']=animate(cam,walks,ROUTES)
from story import create
report['edit']=create(cam,walks,CAMERAS)
if not a.focus:
    t=next(t for t in bpy.data.texts if 'Studio.py' in t.name)
    script=t.as_string().replace("if l.type!='SUN':","if l.get('interior_watts') is not None:continue\n        if l.type!='SUN':")
    script=script.replace('1–32 fixed views except 11, 21 and 28, the moving camera','Select a listed view or path from 02 • Inside Bloomsbury.txt').replace('scene.frame_end={21:3840,28:1440}.get(CAMERA,2688)',"scene.frame_end=int(scene.camera.get('frames', {21:3840,28:1440}.get(CAMERA,2688)))")
    script=script.replace('CAMERA = 2        ',f'CAMERA = {a.start}        ')
    t.clear();t.write(script);(D/'11_Lighting/Inside_Studio.py').write_text(script)
listing='INSIDE BLOOMSBURY  /  Location finder\n\nUse 00 • UCL Studio.py in Scripting. Set CAMERA to any listed number and Run Script. Switch to camera view with Numpad 0. Use Space for playback.\n\n'+'\n'.join('%02d   %s'%(i,q['name']) for i,q in sorted(CAMERAS.items()))+'\n\nWalks\n'+'\n'.join('%d   %s   %.1f seconds'%(v['id'],k,v['frames']/24) for k,v in report['tracks'].items())
if report['edit']:listing+='\n\n120    Inside Bloomsbury    60.0 seconds'
bpy.data.texts.new('02 • Inside Bloomsbury.txt').write(listing)
if not a.focus:
    note=next(t for t in bpy.data.texts if 'START HERE' in t.name)
    content=note.as_string().replace('The master opens at the quad.', 'See 02 • Inside Bloomsbury.txt for room numbers and walks. CAM 120 is the new film.')
    note.clear();note.write(content)
s.camera=cameras.get(a.start);s.frame_set(1)
for screen in bpy.data.screens:
    for ar in screen.areas:
        if ar.type=='VIEW_3D':
            sp=ar.spaces.active;sp.clip_end=3300;sp.clip_start=.025;sp.region_3d.view_distance=8;sp.region_3d.view_location=s.camera.location;sp.region_3d.view_perspective='CAMERA'
            sp.overlay.show_overlays=False;sp.shading.color_type='MATERIAL';sp.shading.show_cavity=True;sp.shading.cavity_type='WORLD'
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
with out.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
report.update(sha256=sha,seconds=time.monotonic()-start,objects=len(bpy.data.objects),library_count=len(bpy.data.libraries),cameras_total=len(bpy.data.cameras),materials_total=len(bpy.data.materials),lights_total=len(bpy.data.lights),packed_images=sum(bool(im.packed_file) for im in bpy.data.images))
(D/'logs'/(a.version+'.json')).write_text(json.dumps(report,ensure_ascii=False,indent=1))
print('SAVED',str(out),report['source_faces'],report['objects'],report['seconds'],flush=True)
