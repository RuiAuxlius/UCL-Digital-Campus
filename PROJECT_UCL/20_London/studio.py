"""Versioned, non-destructive build. Run with the included dependency versions in a new Python process."""
import os,sys,time,math,hashlib,argparse,json,importlib,re,gc
from pathlib import Path
D=Path(__file__).resolve().parent
R=D.parent;C=R/'19_Campus';PREV=R/'04_Scripts'
sys.path[:0]=[str(D/'architecture'),str(D),str(C),str(PREV)]
# 'studio' in 04_Scripts need not be imported by the build.
cfg=argparse.ArgumentParser()
cfg.add_argument('version')
cfg.add_argument('--proof',action='store_true',help='Build a disposable copy under tests/')
cfg.add_argument('--quick',action='store_true',help='No camera keyframes or embedded UI')
cfg.add_argument('--base',choices=['all','exterior','empty','core'],default='all')
cfg.add_argument('--include',default='*')
cfg.add_argument('--start',type=int,help='Opening camera. The complete build opens on CAM 284.')
cfg.add_argument('--no-filming',action='store_true')
cfg.add_argument('--no-shaders',action='store_true')
cfg.add_argument('--no-town',action='store_true')
args=cfg.parse_args()
if args.start is None:args.start=284 if args.include=='*' and args.base=='all' else 2
assert re.fullmatch('[a-zA-Z0-9_-]+',args.version)
if not args.proof:assert not args.quick and args.base=='all' and not args.no_town
T=time.monotonic()
for sub in ('tests','logs','11_Lighting','12_Cameras','stills','proofs','video','checks'):(D/sub).mkdir(exist_ok=True)
(R/'10_Master_Scenes').mkdir(exist_ok=True)
dest=(D/'tests' if args.proof else R/'10_Master_Scenes')/(args.version+'.blend')
if dest.exists()and not args.proof:raise FileExistsError(dest)
import bpy
from mathutils import Vector
import campus_api as api
from campus_api import camera,area,route,CAMERAS,AREAS,ROUTES
import geo
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.preferences.filepaths.save_version=0
s=bpy.context.scene;s.name='UCL  /  Bloomsbury · After the shower'
s.unit_settings.system='METRIC';s.unit_settings.scale_length=1.
s['Study']='Contemporary architectural interpretation with a 2022 composite height reference. Interior dimensions partly inferred.'
s['Origin']=(-.13369609291339069,51.52466016234983)
s['Horizontal datum']='Local XY, metres. Y axis at 55.7° east of north. See 20_London/survey/report.json'
s['Sources']='© OpenStreetMap contributors ODbL 1.0 · © Environment Agency 2022 · Contains OS data © Crown copyright and database right. OGL 3.0. Credits under 20_London.'
core='cruciform_hub wilkins_inside student_science ioe_arch bloomsbury petrie grant theatre links'.split()
if args.base=='exterior':core=['bloomsbury']
if args.base in ('empty','core'):core=[]
if args.no_town and 'bloomsbury' in core:core.remove('bloomsbury')
def getmods(keys):return [importlib.import_module(k)for k in keys]
# Order matters. Registry names and camera numbers depend on the sequence.
spec="""streets skyline north unionlife bartlett gower engineering medical torrington
fitz ramsay endsleigh museum teaching gallery maps_faculty maps_union maps_earth
graduate refectory gym queen squares learn peacegarden cruciform_detail westend
flyloft botanic grove parkland transport euston people study_break readers
cyclesport masonry civic acanthus ashlar stonework raking fenestration cornice
medallion axis pollinators terrace_lights gateway horology lantern showers casts
city optics airborne recess""".split()
if args.include!='*':spec=[n for n in args.include.split(',') if n]
print('Building',dest,'with',core,spec,flush=True)
base=getmods(core);new=getmods(spec);modules=base+new
def notice(*v):print('%.1fs'%(time.monotonic()-T),*v,flush=True)
def count():return sum(len(b[2])for b in geo.DATA.values())
if 'bloomsbury' in core:
 import bloomsbury
 class MappedSource:
  def __truediv__(self,n):
   if n=='geo/index.json':return D/'logs'/(args.version+'_context.json')
   return C/n
 bloomsbury.D=MappedSource()
 bloomsbury.EXTRA=set().union(*(getattr(m,'EXCLUDE',set()) for m in modules))
api.begin(modules)
# A material library may have imported a geometric helper before the boolean
# filter was registered. Rebind legacy aliases to the active dispatcher.
for _legacy in ('portico','wings','ground','cruciform','lodges','life','central','district','malet_vista'):
 _mod=sys.modules.get(_legacy)
 if _mod is None:continue
 for _key,_old in (('mesh',api._orig),('instance',api._inst),('label',api._text)):
  if getattr(_mod,_key,None)is _old:setattr(_mod,_key,getattr(geo,_key))
if args.base!='empty':
 for n in ('ground','wings','portico','cruciform','lodges','life','central','district','malet_vista'):
  if args.base=='core'and n in ('district','malet_vista'):continue
  importlib.import_module(n).build()
  notice('base',n,count())
api.finish()
cost={}
for m in modules:
 n=count();m.build();cost[m.__name__]=count()-n
 notice('layer',m.__name__,cost[m.__name__],len(geo.REFS))
for mod in new:
 if hasattr(mod,'after_geometry'):mod.after_geometry()
for k,eye,target,lens in [(68,[371.797,176.673,2.8],[364,205,9.58],20),(51,[32.89,75.76,1.804],[34.58,67.487,4.195],20),(56,[154.978,-19.76,1.945],[156.273,-25.522,1.865],22)]:
 if k in CAMERAS:CAMERAS[k].update(eye=eye,target=target,lens=lens)
import finishes,interiors,weather,cameras
finishes.PALETTE.update(interiors.PALETTE)
for mod in modules:finishes.PALETTE.update(getattr(mod,'PALETTE',{}))
mats=sorted(set(k[2] for k in geo.DATA))
report={'name':args.version,'modules':[m.__name__ for m in modules],'changes':dict(api.STATS),'materials':mats,
'layer_delta':cost,'source_faces':count(),'source_vertices':sum(len(q[0])//3 for q in geo.DATA.values()),'cameras':CAMERAS,'routes':ROUTES,'lighting':AREAS}
known_libraries={key[0] for key in geo.DATA}|{q[0]for q in geo.TEXT}|{q[0]for q in geo.REFS}
missing=sorted({q[2]for q in geo.REFS}-known_libraries)
if missing:raise ValueError('Unresolved collection references: '+repr(missing))
notice('meshing',report['source_faces'],len(mats))
colls=geo.compile_scene(interiors.material)
if not args.no_shaders:
 for mod in new:
  if hasattr(mod,'apply_materials'):mod.apply_materials()
if any(mod.__name__=='optics'for mod in new):sys.modules['optics'].london_seasons(weather.PRESETS)
weather.install(s);cameras.make()
def collection(name):
 c=bpy.data.collections.new(name);s.collection.children.link(c);return c
lamps=collection('26  /  Interior daylight and fittings');cams=collection('27  /  Bloomsbury · plates');walks=collection('28  /  Walkthroughs')
for name,xyz,W,sx,sy,to,c,group in AREAS:
 l=bpy.data.lights.new(name,'AREA');l.shape='RECTANGLE';l.size=sx;l.size_y=sy;l.energy=W;l.color=c;l['interior_watts']=W;l['area']=group
 ob=bpy.data.objects.new(name,l);lamps.objects.link(ob);ob.location=xyz;ob.rotation_euler=(Vector(to)-Vector(xyz)).to_track_quat('-Z','Y').to_euler()
def cam(i,name,eye,target,mm,col):
 data=bpy.data.cameras.new(name);data.display_size=.27;data.clip_start=.026;data.clip_end=4600;data.lens=mm;data.sensor_width=36.
 ob=bpy.data.objects.new('CAM %02d · '%i+name,data);col.objects.link(ob);ob.location=eye;ob.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
 return ob
for i,q in CAMERAS.items():
 ob=cam(i,q['name'],q['eye'],q['target'],q['lens'],cams)
 if q.get('roll'):ob.rotation_euler.rotate_axis('Z',q['roll'])
 ob.data.shift_y=q.get('shift',0);ob['ev']=q.get('ev',0.)
 if q.get('fit_pixels'):ob['survey_pixels']=q['fit_pixels']
 if q.get('focus'):
  ob.data.dof.use_dof=True;ob.data.dof.focus_distance=q['focus'];ob.data.dof.aperture_fstop=q.get('aperture',6.3);ob.data.dof.aperture_blades=9
report['edit']=[];report['tracks']={}
if not args.quick:
 import travel,film,wind,controls,story,walks3
 notice('travel')
 travel.animate(s);notice('wind');wind.install(s)
 notice('shot list')
 film.ROOT=D;film.install(s)
 class Redirect:
  def __truediv__(self,key):return (R if str(key).startswith('04_Scripts') else D)/key
 controls.install(s,Redirect())
 notice('walk animation')
 report['tracks']=walks3.animate(cam,walks,ROUTES)
 report['edit']=story.create(cam,walks,CAMERAS)
 t=next(t for t in bpy.data.texts if 'Studio.py' in t.name)
 code=t.as_string().replace("if l.type!='SUN':","if l.get('interior_watts') is not None:continue\n        if l.type!='SUN':")
 code=code.replace('1–32 fixed views except 11, 21 and 28, the moving camera','See 02 • London.txt').replace('scene.frame_end={21:3840,28:1440}.get(CAMERA,2688)',"scene.frame_end=int(scene.camera.get('frames',{21:3840,28:1440}.get(CAMERA,2688)))")
 code=code.replace('CAMERA = 2        ',f'CAMERA = {args.start}        ')
 code=code.replace('PEOPLE = True','PEOPLE = True\nTRAFFIC = True').replace("collection.name.startswith('10 Life')","collection.name.startswith(('10 Life','42 London life'))")
 code=code.replace("    if 'bicenten'","    if collection.name.startswith(('43 Moving','44 Public')):collection.hide_render=collection.hide_viewport=not TRAFFIC\n    if 'bicenten'")
 code=code.replace("    if 'bicenten'","    if collection.name.startswith('65 April / Recess'):collection.hide_render=collection.hide_viewport=(not PEOPLE or SETTING!='april')\n    if 'bicenten'")
 code=code.replace("{21:3840,28:1440}","{11:2688,21:3840,28:1440,120:1440}")
 code=code.replace("if l.get('interior_watts') is not None:continue","if l.get('interior_watts') is not None or l.get('practical'):continue")
 if any(m.__name__=='optics'for m in new):
  lib=(D/'architecture'/'optics.py').read_text().split('# BEGIN EMBEDDED LIGHTING')[1].split('# END EMBEDDED LIGHTING')[0]
  code=code.replace('def tex(file):',lib+'\ndef tex(file):')
  code=code.replace('scene=bpy.context.scene','london_seasons(PRESETS)\nscene=bpy.context.scene')
  code=code.replace('drizzle, summer, autumn','drizzle, spring, april, summer, autumn').replace('Nine repeatable','Eleven repeatable')
  code=code.replace('apply(scene,SETTING)','apply(scene,SETTING)\nlondon_light(scene,SETTING)')
  if 'airborne'in spec:
   airlib=(D/'architecture'/'airborne.py').read_text().split('# BEGIN EMBEDDED SKY')[1].split('# END EMBEDDED SKY')[0]
   code=code.replace('def animate_day(s,cam):',airlib+'\ndef animate_day(s,cam):\n    if cam==1981:return air_day(s)')
   code=code.replace('Choose CAM 11 or CAM 28','Choose CAM 11, CAM 28 or CAM 1981').replace('with camera 11 or 28 on','with camera 11, 28 or 1981 on')
 code=code.replace("if 'bicenten' in collection.name.lower() or 'ucl200' in collection.name.lower()", "if collection.name.startswith(('08 Bicentenary freestanding sign','09 UCL200 hangings'))")
 code+="\n# Use the full uncropped frame of a survey camera.\nif scene.camera.get('survey_pixels'):\n    px,py=scene.camera['survey_pixels']\n    scene.render.resolution_y=round(width*py/px)\n"
 compile(code,'London_Studio.py','exec')
 t.clear();t.write(code);(D/'11_Lighting/London_Studio.py').write_text(code)
 for m in new:
  if hasattr(m,'animate'):m.animate(s,cam,report)
 if not args.no_filming and (D/'reel.py').exists():
  import reel
  reel.install(s,cam,report)
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=24;s.cycles.use_denoising=True;s.cycles.max_bounces=6;s.cycles.diffuse_bounces=4;s.cycles.glossy_bounces=3;s.cycles.sample_clamp_indirect=6
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100;s.render.fps=24;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
s.camera=cameras.get(args.start);s.frame_set(1)
for m in new:
 if hasattr(m,'finalise'):m.finalise(s,report)
listing='BLOOMSBURY   /   camera index\n\nSelect the number in 00 • UCL Studio.py, run the text and switch to camera view using Numpad 0.\n\n'+'\n'.join('%02d   %s'%(i,q['name']) for i,q in sorted(CAMERAS.items()))+'\n\nWalks\n'+'\n'.join('%d   %s   %.1f seconds'%(v['id'],k,v['frames']/24) for k,v in report['tracks'].items())
if report['edit']:listing+='\n\n120    Inside Bloomsbury    60 seconds'
if report.get('feature'):listing+='\n\n1799    After the Shower    complete 60s edit\n1801–1817    Separate shots    see 04 • Film.txt'
bpy.data.texts.new('02 • London.txt').write(listing)
if args.base=='all' and (D/'tools'/'link_field.py').is_file():
 from tools.link_field import code as field_script
 script=field_script()
 compile(script,'03 • Field.py','exec')
 bpy.data.texts.new('03 • Field.py').write(script)
 report['field_reader']={'sha256':hashlib.sha256(script.encode()).hexdigest(),'auto_run':False}
 bpy.data.texts.new('03 • Field Lab.txt').write("""CAMPUS FIELDS   /   Apple Silicon & Blender
Launch Explore/UCL Field Lab.app. Use the export data button and choose a folder.
To read a saved result, run the text 03 • Field.py in Blender just once per session.
In the 3D View sidebar (N) open UCL › Field Lab and choose the new data directory.
Place an overlay. Solid › Color › Attribute or Material Preview displays its ramp.
For exact numbers select its mesh and inspect ucl_value in the Spreadsheet.
The slice height uses metres above the Main Quad datum. The seven layers named
立面 use wall samples. The other surface layers read the uppermost surface.
The display offset does not change the simulation. Press F in the Mac lab
to pin a pair of sensors on the North and South Wings. Export a snapshot.
A complete, independently playable thermal day is in Quad Clock.blend.
For time scrubbing in a web browser see 20_London/observatory/index.html.
Every imported layer is a new collection. Visible in the viewport only by default.
The button to query a point samples the 3D cursor. Results are simulated snapshots.
For the equations, sources and limitations refer to 20_London/climate/README.md.
""")
if report.get('orchestra_pit'):
 bpy.data.texts.new('05 • Theatre.txt').write("""BLOOMSBURY THEATRE     /     REHEARSAL BREAK

CAM 2080   •   The stalls and the open pit
CAM 2084   •   At the stage piano in the pit
CAM 2095   •   Between the cymbals
CAM 1215   •   Walk down into the orchestra pit
CAM 1815   •   Sequence from the balcony to the grand piano

This campus file shows the orchestra configuration, with the front two
rows removed. For the separate configurations, the empty lift, and music
open 17_Exports/London/Workshop/Orchestra.blend.
Before the Call.blend contains the complete edited camera sequence.
See 20_London/research/Pit.md for the drawings and the inferred dimensions.
""")
if not args.quick:
 note=next(t for t in bpy.data.texts if 'START HERE' in t.name);content=note.as_string().replace('The master opens at the quad.','Choose a numbered view or walk in 02 • London.txt. Third volume, see 20_London for evidence and limitations.')
 note.clear();note.write(content)
for screen in bpy.data.screens:
 for ar in screen.areas:
  if ar.type=='VIEW_3D':
   sp=ar.spaces.active;sp.clip_end=4200;sp.clip_start=.025;sp.region_3d.view_distance=8;sp.region_3d.view_location=s.camera.location;sp.region_3d.view_perspective='CAMERA'
   sp.overlay.show_overlays=False;sp.shading.color_type='MATERIAL';sp.shading.show_cavity=True;sp.shading.cavity_type='WORLD'
names=[o.name.split(' · ')[0] for o in bpy.data.objects if o.type=='CAMERA'];assert len(names)==len(set(names))
notice('saving')
# Remove unreferenced dummy materials left over from rig and prop imports.
# All controlled skies are fake-user images. Scene and weather inventories
# should be identical after a read-only reopen, even with scripts disabled.
bpy.data.orphans_purge(do_recursive=True)
# The rig loader used link=False. It can leave the paths of the donor
# .blend files in the running bpy process with no externally linked IDs.
report['append_sources']=len(bpy.data.libraries)
external=[k for k in bpy.data.user_map() if k.library is not None]
assert not external,[repr(k) for k in external[:6]]
report['linked_ids']=len(external)
used={slot.material for ob in bpy.data.objects for slot in ob.material_slots if slot.material}
report['used_datablocks']=dict(materials=len(used),**{k+'s':len({o.data for o in bpy.data.objects if o.type==k.upper()}) for k in ('light','camera')})
bpy.ops.file.pack_all()
report['packed_inventory']=sorted(im.name for im in bpy.data.images if im.packed_file)
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
with dest.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
report.update(sha256=sha,seconds=time.monotonic()-T,objects=len(bpy.data.objects),library_count=len({k.library for k in external}),cameras_total=len(bpy.data.cameras),materials_total=len(bpy.data.materials),lights_total=len(bpy.data.lights),packed_images=sum(bool(im.packed_file)for im in bpy.data.images),unique_mesh_polygons=sum(len(o.polygons)for o in bpy.data.meshes))
(D/'logs'/(args.version+'.json')).write_text(json.dumps(report,ensure_ascii=False,indent=1))
notice('SAVED',str(dest),report['source_faces'],report['objects'])
