"""Local work bench for the stone models. The master consumes the same geometry.
Inspect surfaces, reveal depth and wet joints before committing full frames.
Python with bpy, from 20_London. No scene handlers, no network connections.
"""
from pathlib import Path
import sys,os,math,json,time
D=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(D/'architecture'),str(D),str(D.parent/'19_Campus'),str(D.parent/'04_Scripts')]
import bpy,numpy as np
from mathutils import Vector
import campus_api as api,geo as g,portico,finishes,interiors,weather
import acanthus,ashlar,stonework,raking,casts,lantern,civic,optics
def frame_orders(scene,camera):
 # Account for the finial, inscription and flag on the highest roof.
 # Include real instanced vertices. The flags and door plates are not
 # coincident with the axis, so a symmetric 56 m view clipped both ends.
 bpy.context.view_layer.update()
 deps=bpy.context.evaluated_depsgraph_get()
 mat=camera.matrix_world.inverted()
 lo=np.full(2,np.inf);hi=-lo
 cache={}
 for ref in deps.object_instances:
  o=ref.object
  if o.type not in {'MESH','FONT','CURVE'} or o.hide_render:continue
  key=o.data.as_pointer()
  if key not in cache:
   arr=np.array(list(o.bound_box),dtype='float32')
   if o.type=='MESH':
    arr=np.empty((len(o.data.vertices),3),dtype='float32');o.data.vertices.foreach_get('co',arr.ravel())
   cache[key]=arr
  x=cache[key]
  if not len(x):continue
  a=np.asarray(mat@ref.matrix_world)[:2,:]
  px=x@a[:,:3].T+a[:,3]
  lo=np.minimum(lo,px.min(axis=0));hi=np.maximum(hi,px.max(axis=0))
 centre=(lo+hi)*.5
 camera.location+=camera.matrix_world.to_3x3()@Vector((*centre,0.))
 camera.data.ortho_scale=1.124*max((hi-lo)*[1.,1/.648])
 print('Camera 48',centre,hi-lo,'scale',camera.data.ortho_scale,flush=True)
 bpy.context.view_layer.update()
def build(subset=False):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 s=bpy.context.scene;s.name='Masonry studies   /   Wilkins'
 s.unit_settings.system='METRIC';s.unit_settings.scale_length=1.
 mods=[ashlar,stonework,raking,casts]if subset else[civic,acanthus,ashlar,stonework,raking,lantern,casts]
 api.begin(mods);portico.mesh=g.mesh;portico.label=g.label
 if subset:
  portico.stairs(False)
  g.group('02 Wilkins / 02 Corinthian order');portico.plain_order()
  portico.entablature(False)
 else:portico.build(False)
 api.finish()
 if subset:civic.inscription()
 for m in mods:m.build()
 for m in mods:
  if hasattr(m,'after_geometry'):m.after_geometry()
 # Orthographic views are separate from the campus plate cameras.
 for k,title,eye,target,width in [
  (40,'The three flights',(0.,-36.,3.417),(0.,-.53,3.417),32.5),
  (41,'Two wells',(0.,-3.55,65.7),(0.,-3.55,0.),35.7),
  (42,'View down the stairs',(-20.,-34.,37.),(.21,-4.802,2.616),35.8),
  (43,'Ink and section',(-28.,-12.,16.594),(0.,-4.491,1.612),36.),
  (44,'The facing',(-.33,-28.,2.196),(-.33,-9.187,2.196),16.97),
  (45,'The north well',(-11.805,-9.216,8.034),(-10.169,-2.876,4.521),8.9),
  (46,'Returns',(-22.,-19.,19.),(-9.771,-4.802,2.716),14.5),
  (47,'Ashlar at full size',(-.102,-24.,2.431),(-.102,-9.187,2.431),4.1),
  (48,'The orders',(-41.8,-39.36,38.2),(0.,6.482,10.387),56.45),
  (49,'The pediment',(-8.3,-27.41,26.4),(0.,3.774,17.961),30.47)]:
  api.camera(k,title,eye,target,50.)
  api.CAMERAS[k]['o']=width
 finishes.PALETTE.update(interiors.PALETTE)
 for m in mods:finishes.PALETTE.update(getattr(m,'PALETTE',{}))
 matkeys={k[2]for k in g.DATA}
 before=sum(len(v[2]) for v in g.DATA.values())
 colls=g.compile_scene(interiors.material)
 for m in mods:
  if hasattr(m,'apply_materials'):m.apply_materials()
 for k,x in colls.items():
  if len(k)==2 and len(x.all_objects)>0 and k[0]=='02 Wilkins' and not subset:
   x.asset_mark();a=x.asset_data;a.author='PROJECT UCL'
   a.description='Wilkins · west front. Collection origin in campus metres.'
   for tag in ['London','Bloomsbury','UCL','Wilkins','Stone']:a.tags.new(tag)
 shots={}
 camcoll=bpy.data.collections.new('Study cameras');s.collection.children.link(camcoll)
 for k,v in api.CAMERAS.items():
  c=bpy.data.cameras.new(v['name']);c.sensor_width=36.;c.lens=v['lens'];c.clip_start=.02;c.clip_end=500
  if 'o'in v:c.type='ORTHO';c.ortho_scale=v['o']
  o=bpy.data.objects.new('CAM %04d  ·  '%k+v['name'],c);camcoll.objects.link(o)
  o.location=v['eye'];o.rotation_euler=(Vector(v['target'])-o.location).to_track_quat('-Z','Y').to_euler()
  c.shift_y=v.get('shift',0.)
  if v.get('roll'):o.rotation_euler.rotate_axis('Z',v['roll'])
  c.display_size=.12;shots[k]=o
 s.camera=shots[42 if subset else 48]
 if not subset:frame_orders(s,shots[48])
 s.world=bpy.data.worlds.new('Diffuse light')
 nt=s.world.node_tree.nodes;nt.get('Background').inputs[0].default_value=(.623,.756,.989,1);nt.get('Background').inputs[1].default_value=.692
 sun=bpy.data.lights.new('April daylight','SUN')
 sun.energy=5.822;sun.angle=.033;sun.color=(1.,.979,.913)
 a=bpy.data.objects.new('April daylight',sun);s.collection.objects.link(a)
 a.location=weather.solar(117,12.28917)*34.;a.rotation_euler=(-a.location).to_track_quat('-Z','Y').to_euler()
 s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.use_denoising=True;s.cycles.samples=16;s.cycles.max_bounces=4
 s.render.resolution_percentage=100;s.render.resolution_x=2560;s.render.resolution_y=1720
 s.render.threads_mode='FIXED';s.render.threads=1
 s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
 s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.film_transparent=True
 s['Centre']='Line of 10 front shafts. Y positive towards Flaxman';s['Raw polygons']=before
 print('Sources',len(g.REFS),before,len(bpy.data.materials),len(matkeys),len(bpy.data.meshes),len(shots),flush=True)
 return shots
def verify():
 import hashlib
 target=D.parent/'17_Exports/London/Workshop/Wilkins.blend'
 bpy.ops.wm.open_mainfile(filepath=str(target),load_ui=False,use_scripts=False)
 d=bpy.data;s=bpy.context.scene
 entry=dict(file=target.name,bpy=bpy.app.version_string,bytes=target.stat().st_size,
     active=s.camera.name,cameras=sorted(x.name for x in s.objects if x.type=='CAMERA'),
     assets=sorted(x.name for x in d.collections if x.asset_data),
     objects=len(s.objects),mesh_faces=sum(len(x.polygons) for x in d.meshes),
     materials=len(d.materials),packed=sorted(i.name for i in d.images if i.packed_file),
     missing=sorted(i.name for i in d.images if i.source=='FILE' and not i.packed_file),
     library_count=len(d.libraries))
 assert not entry['missing'] and not d.libraries
 assert entry['active'].startswith('CAM 0048') and entry['assets']
 assert all(any(t.startswith(f'CAM {i:04d} ') for t in entry['cameras'])for i in range(40,50))
 with target.open('rb')as handle:entry['sha256']=hashlib.file_digest(handle,'sha256').hexdigest()
 (D/'logs/Wilkins.json').write_text(json.dumps(entry,indent=1,ensure_ascii=False)+'\n')
 print('Verified',len(entry['assets']),'assets',entry['mesh_faces'],'faces',entry['sha256'],flush=True)
 return entry
def run():
 import argparse
 p=argparse.ArgumentParser()
 p.add_argument('numbers',nargs='*',type=int);p.add_argument('--lower',action='store_true')
 p.add_argument('--width',type=int,default=720);p.add_argument('--spp',type=int,default=3)
 p.add_argument('--save',action='store_true');p.add_argument('--suffix',default='bench')
 p.add_argument('--verify',action='store_true')
 a=p.parse_args()
 if a.verify:return verify()
 shots=build(a.lower)
 s=bpy.context.scene
 if a.save:
  assert not a.lower
  target=D.parent/'17_Exports/London/Workshop/Wilkins.blend';target.parent.mkdir(exist_ok=True,parents=True)
  for im in bpy.data.images:
   if im.source=='FILE' and not im.packed_file:im.pack()
  s.render.threads_mode='AUTO';s['Interpretation']='Reconstruction. See research/Axis.md and CORE.md.'
  bpy.data.texts.new('00 • Start here.txt').write(
   'WILKINS    /    WEST FRONT                                      METRES\n\n'
   'Component library extracted while building the Bloomsbury model.\n'
   'Origin at grade below the ten leading columns. Y increases towards Flaxman Gallery.\n'
   'Select Collection in Append, or choose the marked components in the Asset Browser.\n'
   'Views 40–49 use an orthographic projection to inspect the stonework.\n'
   'The transparent backdrop and single sun are for component studies.\n'
   'For the adjoining ranges, interiors, full weather and populated quad use UCL_011.blend.\n'
   'Dimensions are estimates. Reference information is in 20_London/research/Axis.md.')
  for screen in bpy.data.screens:
   for area in screen.areas:
    if area.type=='VIEW_3D':
     space=area.spaces.active
     space.region_3d.view_distance=38
     space.region_3d.view_location=(0.,5.,10.)
     space.region_3d.view_perspective='CAMERA'
     space.overlay.show_overlays=False;space.shading.color_type='MATERIAL'
     space.shading.show_cavity=True
  bpy.context.preferences.filepaths.save_version=0
  bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
 s.render.resolution_x=a.width;s.render.resolution_y=round(a.width*.648)
 s.cycles.samples=a.spp;s.cycles.max_bounces=2;s.render.threads_mode='FIXED';s.render.threads=1
 for n in a.numbers:
  s.camera=shots[n];s.render.filepath=str(D/'tests'/f'{a.suffix}_{n:04d}.png')
  bpy.ops.render.render(write_still=True)
 if a.save:verify()
if __name__=='__main__':run()
