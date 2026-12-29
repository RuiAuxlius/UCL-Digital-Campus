"""A reversible architectural study of IOE's lower entrance. Builds a small
two-scene file with independent stair meshes and identical camera intrinsics.
No edit of the parent, shipped mobile geometry or the film is made here.
"""
from pathlib import Path
import sys, math, json, hashlib, bpy
from mathutils import Matrix,Vector
import numpy as np
D=Path(__file__).resolve().parents[1];sys.path.insert(0,str(D/'fronts'))
from entrance_fit import basis,project
from staging import digest,load
W=D.parent/'17_Exports/London/Workshop'
P=W/'Walking In.blend';OUT=W/'Bedford Landing.blend';temp=OUT.with_name('.study IOE pending.blend')
fit=load(D/'fronts/entrance_fit.json')
v=np.asarray(fit['primary']['pose'])
OLD=4.997
L=380.814;B=225.25;Z=-.808
active='01   /   Bedford Way  •  inferred span'
original='02   /   Bedford Way  •  014'
SRC='six steps and platform lift'
TAG='Level 3   /   width study'
ROOT=Vector((L,B,Z))
def patch(obj,extent):
 # Each of the bars and sockets translates rigidly. Only slabs, brass,
 # concrete infill, wall lining and nosings change span. All other local
 # geometry, including the platform lift, stays fixed.
 if obj.type!='MESH':return 0
 name=obj.name.split(' • ')[0]
 if name in ('Grout line','West skirting','East skirting'):return 0
 M=obj.matrix_world.copy();inv=M.inverted()
 shift=extent-OLD
 assert 3.28<extent<4.1
 moved=0
 for p in obj.data.vertices:
  w=M@p.co
  if w.x>385.56 and w.x<386.69:
   w.x+=shift
  elif abs(w.x-(L+OLD*.5))<.071 and name in ('Folded handrail','Intermediate rail','Radius joint'):
   w.x+=shift*.5
  else:continue
  p.co=inv@w;moved+=1
 if moved:
  obj.data.update()
  assert not obj.data.validate(verbose=False,clean_customdata=False)
  assert all(p.area>1.e-10 for p in obj.data.polygons)
  obj['Width adjustment']=float(shift)
 return moved
def duplicate(s,dst,focus):
 def branch(parent,copy):
  for child in parent.children:
   if child==focus:
    g=bpy.data.collections.new(TAG);copy.children.link(g)
    for o in child.objects:
     part=o.copy()
     if o.data:part.data=o.data.copy()
     g.objects.link(part)
   elif focus in list(child.children_recursive):
    c=bpy.data.collections.new(child.name+'   /   study');copy.children.link(c);branch(child,c)
    for o in child.objects:c.objects.link(o)
   else:copy.children.link(child)
 branch(s.collection,dst.collection)
 for o in s.collection.objects:dst.collection.objects.link(o)
 c=bpy.data.collections[TAG]
 bpy.context.window.scene=dst;dst.view_layers[0].update()
 n={o.name:patch(o,v[7]) for o in c.objects}
 assert n and {'Folded handrail','Vestibule column','Side return','Lower reception stair'}.issubset({o.split(' • ')[0]for o,q in n.items()if q}),n
 return {o:q for o,q in n.items()if q}
def expose(s,camera):
 r=s.render;r.engine='CYCLES';r.fps=24;r.fps_base=1
 r.resolution_x=2400;r.resolution_y=1800;r.resolution_percentage=50
 r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.color_depth='16'
 r.filepath='//Renders/Bedford '+s.name[:2]+' '
 s.camera=camera;s.world=bpy.data.scenes[original].world;s.view_settings.view_transform='AgX'
 s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=-.22
 s.unit_settings.system='METRIC';s.unit_settings.scale_length=1.
 s.frame_start=s.frame_end=1;s.frame_set(1)
 s.cycles.samples=64;s.cycles.max_bounces=7;s.cycles.use_adaptive_sampling=True
 s.cycles.use_denoising=True;s.cycles.sample_clamp_indirect=5.
 s['Data status']='Photo-derived option • Not measured'
 s['Camera source']=fit['source']
 s['Local rise']=float(fit['primary']['rise']);s['Local going']=float(fit['primary']['run'])
 s['Stair span between nosing ends']=float(v[7] if s.name==active else OLD)
def create():
 assert digest(P)==load(D/'logs/Inside14.json')['sha256']
 bpy.ops.wm.open_mainfile(filepath=str(P),use_scripts=False,load_ui=False)
 d=bpy.data;s=next(t for t in d.scenes if 'IOE' in t.name);s.name=original;bpy.context.window.scene=s
 for t in list(d.scenes):
  if t!=s:d.scenes.remove(t)
 for t in list(d.texts):d.texts.remove(t)
 dst=d.scenes.new(active)
 focus=d.collections[SRC]
 moved=duplicate(s,dst,focus)
 from entry_detail import apply
 assembled=apply(d.collections[TAG],ROOT,float(v[7]))
 dst['New furniture footprints']=json.dumps(assembled.pop('bounds'))
 print('Joinery',assembled,flush=True)
 for lum in list(d.collections[TAG].objects):
  if lum.type=='LIGHT' and lum.name.startswith('Sky   /   '):s.collection.objects.link(lum)
 cd=d.cameras.new('1200 by 900 frame');cd.sensor_fit='HORIZONTAL';cd.sensor_width=36.;cd.lens=v[6]*36./1200.
 cd.clip_start=.023;cd.clip_end=1200;cd.display_size=.162
 camera=d.objects.new('Bedford Way   /   toward the gates',cd)
 rt,up,fwd=basis(v);mat=Matrix((rt,up,-fwd)).transposed().to_4x4()
 mat.translation=ROOT+Vector(v[:3]);camera.matrix_world=mat
 # Daylight spill from the high-level glazing, common to both pictures.
 source=d.lights.new('Bedford Way   /   daylight spill','AREA')
 source.energy=324.;source.shape='RECTANGLE';source.size=2.34;source.size_y=1.74;source.color=(.75,.86,1.)
 window=d.objects.new('Door light',source);window.location=(382.405,230.118,2.491)
 window.rotation_euler=(Vector((382.325,225.163,-.544))-window.location).to_track_quat('-Z','Y').to_euler()
 for owner in (s,dst):
  owner.collection.objects.link(camera);owner.collection.objects.link(window);expose(owner,camera)
 for c in dst.collection.children_recursive:
  # Clear orphan asset markers only from the study file.
  if c.asset_data:c.asset_clear()
 bpy.context.window.scene=dst;bpy.context.view_layer.update()
 txt=d.texts.new('About   /   Bedford Way');txt.use_fake_user=True
 txt.write("""LEVEL THREE     /     IOE    •    20 Bedford Way
Scene 01 studies the width of the six-step reception flight.
Scene 02 holds the 014 version at the SAME camera position and focal length.
Both are 3D models. All stair parts remain editable. No background photo.

The reference gives horizontal projections, without a survey scale.
0.148 m rise and 0.30 m going are retained from the 014 model.
The nosing span, handrails, pier, aggregate, stringers lift, desk return and adjacent infill
change. No conclusion about accessible clear width should be drawn.
The main staircase behind the lobby and the cafe stair are separate.
See fronts/entrance_fit.py and fronts/Bedford.md for assumptions.
© OpenStreetMap contributors, ODbL 1.0   openstreetmap.org/copyright
"""+fit['source']+'\n')
 for scr in d.screens:
  for a in scr.areas:
   if a.type=='TEXT_EDITOR':a.spaces.active.text=txt
   if a.type=='VIEW_3D':
    a.spaces.active.overlay.show_overlays=False
    region=a.spaces.active.region_3d;region.view_perspective='CAMERA';region.view_camera_zoom=9.
    a.spaces.active.camera=camera
 d.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(temp),compress=True)
 return moved

def check(p):
 from bpy_extras.object_utils import world_to_camera_view
 bpy.ops.wm.open_mainfile(filepath=str(p),use_scripts=False,load_ui=False)
 d=bpy.data
 assert set(d.scenes.keys())=={active,original}
 assert not d.libraries and not [i for i in d.images if i.source=='FILE' and not i.packed_file]
 assert d.scenes[active].camera==d.scenes[original].camera
 eyes=np.load(D/'logs/UCL_014_eyes.npz');sections=[]
 for name in (active,original):
  scene=d.scenes[name];bpy.context.window.scene=scene;bpy.context.view_layer.update()
  graph=bpy.context.evaluated_depsgraph_get()
  width=scene['Stair span between nosing ends'];x1=L+width
  c=d.collections[TAG if name==active else SRC]
  assert c in list(scene.collection.children_recursive)
  assert d.collections[SRC if name==active else TAG] not in list(scene.collection.children_recursive)
  flight=next(o for o in c.objects if o.name.startswith('Lower reception stair'))
  k=max((flight.matrix_world@p.co).x for p in flight.data.vertices)
  assert abs(k-x1)<.0001,(k,x1)
  # Sample every tread at 16 unobstructed lateral locations.
  worst=0.;n=0
  for j in range(6):
   for x in np.linspace(L+.24,x1-.24,16):
    # A newel can occur along the centre. Always test the floor either side.
    if abs(x-L-width*.5)<.092:continue
    ok,hit,normal,fi,ob,matrix=scene.ray_cast(graph,(x,B+j*.30+.175,Z+(j+1)*.148+.07),(0,0,-1),distance=.09)
    assert ok,(name,j,x)
    worst=max(worst,abs(hit.z-Z-(j+1)*.148));n+=1
  assert worst<.005,worst
  # The footprint regression uses the same physical camera rail, not the
  # potentially elevated head bob. Subtract the socket radius.
  stats={}
  for key in ('104','1193'):
   e=eyes[key]
   e=e[(e[:,0]>L)&(e[:,0]<L+OLD)&(e[:,1]>=B-.1)&(e[:,1]<=B+1.90)&(e[:,2]<2.)]
   rails=np.array([L-.123,L+width/2,x1+.132] if name==active else [L+.104,L+width/2,x1-.104])
   gap=float(np.abs(e[:,0,None]-rails).min()-.044)
   assert len(e)>20 and gap>.32
   stats[key]=dict(samples=len(e),min_lateral_m=gap)
  fixtures={}
  for key in ('104','1193','65','1182') if name==active else ():
   e=eyes[key]-np.array(ROOT)
   e=e[(e[:,2]>1.95)&(e[:,2]<3.0)&(e[:,1]>1.)&(e[:,1]<4.3)&(e[:,0]>-4.)&(e[:,0]<5.)]
   assert len(e),key
   gaps=[]
   for xl,xh,yl,yh in json.loads(scene['New furniture footprints']):
    p=e[:,:2];delta=p-np.clip(p,[xl,yl],[xh,yh])
    gaps.append(float(np.linalg.norm(delta,axis=1).min()))
   fixtures[key]=dict(samples=len(e),edge_m=gaps)
   assert min(gaps)>.294,(key,gaps)
  # Check that Blender's saved camera projects back onto the pinhole.
  seen=[];angles=[]
  for j in range(6):
   for x in (0.,width):
    pt=(x,j*.30,(j+1)*.148);angles.append(pt)
    uv=world_to_camera_view(scene,scene.camera,ROOT+Vector(pt))
    seen.append([1200*uv.x,900*(1-uv.y)])
  err=float(np.max(np.abs(project(v,angles)-seen)))
  assert err<.08,err
  print(name,width,n,worst,err,stats,flush=True)
  sections.append(dict(scene=name,width_m=width,probes=n,error_m=worst,projection_px=err,routes=stats,fixtures=fixtures))
 bpy.context.window.scene=d.scenes[active]
 return sections
if __name__=='__main__':
 log=D/'logs/BedfordLanding.json'
 if '--check'in sys.argv:
  check(OUT);assert digest(OUT)==load(log)['sha256']
 else:
  moved=create()
  secs=check(temp)
  info=dict(file=OUT.name,sha256=digest(temp),parent=digest(P),scenes=secs,changed=moved,fit=digest(D/'fronts/entrance_fit.json'))
  temp.replace(OUT);log.write_text(json.dumps(info,ensure_ascii=False,indent=1)+'\n')
  print('RELEASED',OUT.name,OUT.stat().st_size)

