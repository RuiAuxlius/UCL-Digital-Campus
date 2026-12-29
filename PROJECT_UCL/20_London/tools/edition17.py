"""Edition printer for High Windows and Circle Slips.

All rendering happens with the scene camera in Cycles. Source models and C8
are read-only. A new scene group gets a separate .blend and inspection.
"""
import argparse,hashlib,json,math,sys,os
from pathlib import Path
from collections import Counter
import bpy
import numpy as np
from mathutils import Vector,Matrix
from PIL import Image
from pressure import wait_for_view,snapshot
from finder16 import open_scene
from letterpress16 import D,sha,save,read
from seats16 import look
ROOT=D.parent/'17_Exports/London/Workshop'
TEST=D/'tests/Prints17';H=D/'logs/Halls16'
def cube(a,n=6):return np.round(np.asarray(a,dtype=float),n).tolist()
def axis(name,size,ev,eye,goal,lens,sx=0.,sy=0.,reference='',basis=None):
 if basis is None:basis=look(eye,goal)
 assert np.max(np.abs(np.array(basis).T@basis-np.eye(3)))<.00002
 assert np.linalg.det(basis)>.9999
 return dict(name=name,size=list(size),ev=ev,eye=cube(eye,8),basis=cube(basis,9),
      lens=float(lens),shift=[sx,sy],reference=reference)
def measured(name,item,ev,source):
 return axis(name,item['size'],ev,item['eye'],None,item['lens'],*item['shift'],source,item['basis'])
def source(v):
 a=read(v.PRE)
 assert sha(v.SRC)==a['sha256'],v.SRC
 open_scene(v.SRC)
 s=next(t for t in bpy.data.scenes if t.name.startswith(v.SURVIVE))
 s.use_fake_user=True
 bpy.context.window.scene=s
 for other in list(bpy.data.scenes):
  if other!=s:bpy.data.scenes.remove(other)
 for o in list(bpy.data.objects):
  if o.type=='CAMERA':bpy.data.objects.remove(o,do_unlink=True)
 for o in list(bpy.data.texts):bpy.data.texts.remove(o)
 s.animation_data_clear()
 s.timeline_markers.clear()
 s.render.use_motion_blur=False;s.render.use_compositing=False;s.render.use_sequencer=False
 s.render.use_persistent_data=False
 s.frame_start=1;s.frame_end=1;s.frame_set(1)
 s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE'
 s.cycles.device='CPU';s.cycles.samples=40;s.cycles.max_bounces=8;s.cycles.diffuse_bounces=6;s.cycles.transparent_max_bounces=18
 s.render.engine='CYCLES';s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
 s.render.image_settings.color_depth='16';s.render.image_settings.compression=27
 s.render.pixel_aspect_x=s.render.pixel_aspect_y=1.
 s.render.use_border=False;s.render.use_crop_to_border=False
 s.render.fps=24;s.render.fps_base=1.
 bpy.context.preferences.filepaths.save_version=0
 s.view_layers[0].update()
 print('Source',v.SRC.name,len(s.objects),snapshot(),flush=True)
 return s
def dims(item,width=3840):return [round(q*width/max(item['size']))for q in item['size']]
def gate(s,j,item,v):
 label=f'{j}   /   '+item['name']
 c=bpy.data.cameras.new(label)
 c.sensor_fit='HORIZONTAL';c.sensor_width=36;c.lens=item['lens'];c.shift_x,c.shift_y=item['shift']
 c.clip_start=.01;c.clip_end=700;c.display_size=.067;c.passepartout_alpha=1.
 o=bpy.data.objects.new(label,c);s.collection.objects.link(o)
 h=Matrix(item['basis']).to_4x4();h.translation=Vector(item['eye'])
 o.rotation_mode='QUATERNION';o.matrix_world=h
 o['Position']=item['eye'];o['Reference']=item['reference']or'Original study';o['View']=j
 s.camera=o;s.name=label;s.view_settings.exposure=item['ev']
 s.render.resolution_x,s.render.resolution_y=dims(item)
 s.render.resolution_percentage=50
 s.render.filepath='//Renders/'+v.SHORT+'/'+str(j)+'-'
 s['Study index']=j;s['Guide']='20_London/fronts/Details.html'
 s.use_fake_user=True
 return s
def ui(s,entry,title):
 t=bpy.data.texts.new('00   /   '+title);t.use_fake_user=True;t.write(entry)
 for w in bpy.data.screens:
  for area in w.areas:
   a=area.spaces.active
   if area.type=='TEXT_EDITOR':a.text=t
   if area.type=='VIEW_3D':
    a.overlay.show_overlays=False;a.use_local_camera=False;a.camera=s.camera;a.clip_start=.012
    a.region_3d.view_perspective='CAMERA';a.shading.type='SOLID';a.shading.color_type='MATERIAL'
def origins(v):
 names=['edition17','finder16','refit16','finishes16','gordon16','seats16']+v.CODE
 files=[D/'tools'/(p+'.py')for p in names]+v.INPUTS+[v.PRE]
 return {p.relative_to(D).as_posix():sha(p) for p in files}
def inspect_rays(s,views,limit=135):
 # Absolute camera matrices, one evaluated copy of the entire scene.
 s.view_layers[0].update();dg=bpy.context.evaluated_depsgraph_get()
 result={}
 for sc in sorted(bpy.data.scenes,key=lambda q:q.name):
  j=sc['Study index'];d=views[j];o=sc.camera;r=sc.render;v=o.data
  assert o.parent is None and o.type=='CAMERA'and j==o['View']
  assert not o.animation_data and not o.constraints and len(sc.objects)==len(s.objects)
  assert sum(obj.type=='CAMERA' for obj in sc.objects)==1
  assert not r.use_motion_blur and r.engine=='CYCLES'
  assert r.resolution_percentage==50 and dims(d)==[r.resolution_x,r.resolution_y]
  assert abs(sc.view_settings.exposure-d['ev'])<.00001
  assert abs(v.lens-d['lens'])<.00002 and np.linalg.norm(np.r_[v.shift_x,v.shift_y]-d['shift'])<.000002
  A=o.matrix_basis
  eye=A.translation;B=A.to_3x3()
  assert np.linalg.norm(np.array(eye)-d['eye'])<.000007
  assert np.linalg.norm(np.array(B)-d['basis'])<.00001
  stats=Counter();dist=[];centre=None
  for ri,b in enumerate(np.linspace(.027,.973,11)):
   for ci,a in enumerate(np.linspace(.021,.979,17)):
    aim=B@Vector((a-.5+v.shift_x,(.5-b)*r.resolution_y/r.resolution_x+v.shift_y,-v.lens/36.))
    ok,q,n,_,who,_=s.ray_cast(dg,eye,aim,distance=limit)
    gap=(q-eye).length if ok else limit;tag=who.name if ok else 'Sky'
    stats[tag]+=1;dist.append(gap)
    if ri==5 and ci==8:centre=[tag,round(gap,5)]
  res=cube(np.percentile(dist,[0,10,50,90,100]),5)
  print('View',j,centre,res,stats.most_common(3),flush=True)
  assert min(dist)>.064 and res[2]>.24 and stats['Sky']<161
  result[str(j)]=dict(id=j,scene=sc.name,pixels=dims(d),camera=d,range_m=res,axis=centre,
    traces=len(dist),targets=dict(sorted(stats.items())))
 return result

def staged(v):
 s=source(v)
 record=v.construct(s)
 s['Edition']=json.dumps(record,sort_keys=True,ensure_ascii=False)
 s['Ancestry']=sha(v.SRC)
 s['Inputs']=json.dumps(origins(v),sort_keys=True)
 s.view_layers[0].update()
 views=v.views()
 batch=[s]+[s.copy()for _ in range(len(views)-1)]
 for sc,j in zip(batch,views):gate(sc,j,views[j],v)
 bpy.context.window.scene=s
 s.view_layers[0].update()
 return s
def open_test(v,path):
 open_scene(path)
 s=bpy.context.scene
 views=v.views()
 assert s['Study index']==next(iter(views))
 assert len(bpy.data.scenes)==len(views)and not bpy.data.libraries
 unpacked=[i.name for i in bpy.data.images if i.source=='FILE' and not i.packed_file]
 assert not unpacked,unpacked
 assert not any(t.use_module for t in bpy.data.texts)
 assert s['Ancestry']==sha(v.SRC)==read(v.PRE)['sha256']
 assert json.loads(s['Inputs'])==origins(v)
 record=json.loads(s['Edition'])
 rays=inspect_rays(s,views)
 tests=v.measure(s,record)
 info=dict(file=v.OUT.name,bytes=path.stat().st_size,sha256=sha(path),source=v.SRC.name,derived=sha(v.SRC),
    hashes=origins(v),objects=len(bpy.data.objects),lights=sum(o.type=='LIGHT'for o in s.objects),
    materials=len(bpy.data.materials),packed=sum(bool(x.packed_file)for x in bpy.data.images),
    faces=sum(len(x.polygons)for x in bpy.data.meshes),fabrication=record,
    cameras=rays,checks=tests)
 print('Inspect',info['file'],info['bytes'],info['objects'],info['packed'],snapshot(),flush=True)
 return info
def issue(v,opt):
 nxt=v.OUT.with_name('.'+v.SHORT+'.next.blend')
 if opt.check:
  assert open_test(v,v.OUT)==read(v.REPORT)
  print('Verified',v.OUT.name,flush=True)
  return
 if not opt.reopen:
  s=staged(v)
  ui(s,v.notes(),v.OUT.stem)
  bpy.data.orphans_purge(do_recursive=True)
  bpy.ops.file.pack_all()
  assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(nxt),compress=True,relative_remap=True)
  del s
 result=open_test(v,nxt)
 nxt.replace(v.OUT);save(v.REPORT,result)
 print('Released',v.OUT.name,flush=True)
def location(v,opt):
 d=TEST if opt.width<2400 else D/'proofs/Halls'/v.SHORT
 d.mkdir(parents=True,exist_ok=True)
 ext=' '+opt.suffix if opt.width<2400 else ''
 return d/(v.SHORT+' '+str(opt.plate)+ext+'.png')
def print_plate(v,opt):
 j=opt.plate
 pic=location(v,opt);meta=pic.with_suffix('.json')
 rec=read(v.REPORT);d=rec['cameras'][str(j)]
 assert sha(v.OUT)==rec['sha256'] and origins(v)==rec['hashes']
 assert opt.width<2400 or (opt.spp>=20 and opt.metal)
 assert v.views()[j]==d['camera']
 state=dict(study=sha(v.REPORT),shot=j,width=opt.width,spp=opt.spp,metal=opt.metal,
      bounces=opt.bounce,depth=16 if opt.width>=1920 else 8)
 if not opt.check:
  import gordon16
  open_scene(v.OUT)
  sc=bpy.data.scenes[d['scene']]
  isolate(sc)
  gordon16.SIZES[j]=d['pixels']
  proof=gordon16.render(sc,pic,opt)
  save(meta,dict(state=state,image=proof))
 t=read(meta);r=t['image']
 assert t['state']==state and sha(pic)==r['sha256']
 with pic.open('rb')as f:
  f.seek(24);assert f.read(2)==bytes([state['depth'],2])
 with Image.open(pic)as im:
  assert r['dimensions']==list(im.size)==dims({'size':d['pixels']},opt.width)
  arr=np.array(im.convert('L'))
 assert abs(arr.mean()-r['mean'])<.001 and 20<arr.mean()<226 and arr.std()>14
 assert abs(float(d['camera']['ev'])-r['ev'])<.00002
 assert r['clip']<.08
 print('Verified',pic.name,r['dimensions'],r['seconds'],r['mean'],r['clip'],flush=True)
def isolate(scene,retain=()):
 # Only discard unused sibling scenes in a transient rendering session.
 # A separate process opens and inspects the complete saved .blend.
 bpy.context.window.scene=scene
 for other in list(bpy.data.scenes):
  if other!=scene and other['Study index']not in retain:bpy.data.scenes.remove(other)
 scene.view_layers[0].update()
def trial(v,opt):
 import gordon16
 s=staged(v)
 print('Study',s.name,s['Edition'][:651],flush=True)
 if opt.survey:v.measure(s,json.loads(s['Edition']))
 inspect_rays(s,v.views())
 for i,j in enumerate(opt.trial):
  sc=next(q for q in bpy.data.scenes if q['Study index']==j)
  isolate(sc,opt.trial[i+1:])
  gordon16.SIZES[j]=dims(v.views()[j])
  name=TEST/(str(j)+'-'+opt.suffix+'.png')
  gordon16.render(sc,name,opt)
def main():
 a=argparse.ArgumentParser(description=__doc__)
 a.add_argument('place',choices=['windows','circle']);a.add_argument('--plate',type=int)
 a.add_argument('--metal',action='store_true');a.add_argument('--spp',type=int,default=4)
 a.add_argument('--threads',type=int,default=1);a.add_argument('--width',type=int,default=672)
 a.add_argument('--bounce',type=int,default=4);a.add_argument('--suffix',default='A')
 a.add_argument('--reopen',action='store_true');a.add_argument('--check',action='store_true')
 a.add_argument('--trial',nargs='*',type=int);a.add_argument('--survey',action='store_true')
 opt=a.parse_args();assert opt.suffix.isalnum()
 TEST.mkdir(parents=True,exist_ok=True)
 if opt.place=='windows':import windows17 as v
 else:import circle17 as v
 if opt.trial!=None:
  assert not opt.plate and not opt.check and not opt.reopen
  trial(v,opt)
 elif opt.plate:print_plate(v,opt)
 else:issue(v,opt)
if __name__=='__main__':main()
