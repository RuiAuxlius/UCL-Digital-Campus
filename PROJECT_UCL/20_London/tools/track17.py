"""Three new live plates for A Seat in Bloomsbury.
Non-destructive derivatives of the final independent studies, with actors,
an original seated audience and a second angle on the open orchestra pit.
The shared timebase is 24 fps. All camera motion is expressed in metres.
"""
from pathlib import Path
import math,os,sys,hashlib,json,argparse
from math import pi,cos,sin
import numpy as np
from letterpress16 import sha,save,read,D
H=D/'logs/Halls16';LOG=H/'Tracks'
WS=D.parent/'17_Exports/London/Workshop'
VOLUME=WS/'Three Interiors'
RUSHES=D/'tmp/films/Interiors'
REPORT=H/'C8'
GATE=(2048,858)
SPAN=72
SITES={
 2:('Mezzanine',3001,'Oak and stone','Student Centre'),
 4:('Windows',3108,'First listeners','Jeremy Bentham Room'),
 7:('Circle',3209,'Before the downbeat','Bloomsbury Theatre')}
PROP='C8  /  Stalls     •     film prop'
CREDIT='Digital Reality Lab / HSRD-100 / CC BY 4.0. Original retopology, custom rigging, posing, texture reduction and lighting. https://huggingface.co/datasets/digitalrealitylab/HSRD-100  https://creativecommons.org/licenses/by/4.0/'
def file(j):return VOLUME/(SITES[j][2]+'.blend')
def report(j):return LOG/f'Roll{j}.json'
def study(j):return H/(SITES[j][0]+'.json')
def frame_name(j):return 'Roll   %02d   /   '%j+SITES[j][2]
def inputs(j):
 sources=[study(j),D/'tools/track17.py',D/'tools/stock16.py',D/'tools/seats16.py',D/'tools/finder16.py',
  H/'C8/Letterpress.json']
 if j==2:sources.extend([H/'MezzanineLens.json'])
 return {x.relative_to(D).as_posix():sha(x) for x in sources}
def lens(j):
 rec=read(study(j));src=rec['cameras'][str(SITES[j][1])]
 if j==2:
  u=read(H/'MezzanineLens.json')['new_lens'];return u['eye'],u['basis']
 return src['camera']['eye'],src['camera']['basis']
def geometry(j,frame,optics):
 from seats16 import look
 t=(frame-1)/(SPAN-1)
 # Overcrank through the cut. Avoid the still two-frame hang that a
 # pure ease-in/out would produce at both ends of each 72-frame take.
 v=(t-.5)*.481-.2595*cos(pi*t);c=1.-v*v*4.
 eye,B=optics
 a=np.array(B,dtype=float);o=np.array(eye,dtype=float)
 r,u,k=a.T;f=-k
 if j==2:
  # Translating along the entrance with the verticals kept parallel.
  # The camera catches both walkers as they reach the break in the stair.
  o+=r*(.927*v-.123)+f*(.726*v+.321)+u*(.132*v-.026+.018*c)
  a=look(o,o+f*11.5-r*(.388*v))
  mm=29.6;offset=[.002,.061-.023*v]
 elif j==4:
  # A sidestep behind the last row. Pass one shoulder while keeping
  # a fanlight and a suspended glass bowl in the upper part of frame.
  o+=r*(.764*v-.01)+u*(.063+.115*v)+f*(.052-.253*v)
  a=look(o,o+f*8.1-r*(.314*v)-u*(.056*v))
  mm=25.151;offset=[.024,.017+.016*v]
 else:
  # The sweep across two deck arcs ends at the right-hand stair.
  o+=r*(1.692*v-.155)+u*(.123*v+.104*c)+f*(.51*v-.137)
  a=look(o,np.array([-2.021+.564*v,72.777-.841*v,2.934-.588*v]))
  mm=18.281;offset=[.0,.037+.028*v]
 assert np.max(abs(a.T@a-np.eye(3)))<1e-6
 return dict(eye=o,basis=a,lens=mm,shift=np.asarray(offset),focus=0.,stop=6.3)
def stop(j):return {2:-.129,4:.148,7:.092}[j]
def card(s,j):
 import bpy,stock16
 if j!=2:
  a=[o for o in s.objects if o.get('Seat')=='Stalls C8']
  assert len(a)==1
  return dict(centre=list(a[0].matrix_world.translation),angle=stock16.positions()[j//3+1][-1],existing=True)
 # Keep the printed die, ink masks, layout and turn from the previous
 # cut, then conform it to a single board of the new reading terrace.
 assert not any(o.get('Seat')=='Stalls C8'for o in s.objects)
 x,y,z,a=stock16.positions()[1];floor=read(H/'MezzanineLens.json')
 run=floor['shape']['going'];y,z=floor['levels'][0]
 loc=(x+.648,y-1.25*run,z,a)
 uv,faces,spec=stock16.die()
 bottom,trace=stock16.find(s,1,uv,loc)
 assert all(name.startswith('M / Sawn oak boards') for name,_ in trace['support']),trace
 xyz=np.vstack((bottom+[0.,0.,.000304],bottom))
 origin=np.array(trace['centre'])
 mesh=bpy.data.meshes.new('C8  /  Bench copy')
 mesh.from_pydata((xyz-origin).tolist(),[],faces)
 assert not mesh.validate()and len(mesh.polygons)==3448
 mesh.update()
 layer=mesh.uv_layers.new(name='Press')
 for p in mesh.polygons:
  p.material_index=int(p.index>=spec['flat'])
  p.use_smooth=p.index<2*spec['flat']
  for idx in p.loop_indices:
   layer.data[idx].uv=(uv[mesh.loops[idx].vertex_index%len(uv)]/[158.,66.]).tolist()
 body=bpy.data.materials.new('C8 • Paper core')
 body.diffuse_color=(.788,.694,.493,1);body.roughness=.831
 mesh.materials.append(stock16.material());mesh.materials.append(body)
 o=bpy.data.objects.new(PROP,mesh)
 s.collection.objects.link(o);o.location=origin.tolist()
 o['Seat']='Stalls C8';o['Pressed stock']='304 µm'
 s.view_layers[0].update()
 print('New ticket',trace,flush=True)
 return dict(**spec,**trace,existing=False)
def note(j):
 return """THREE INTERIORS    /    UCL    •    BLOOMSBURY

空格预览第 1 至 72 帧。小键盘 0 切换相机视图。渲染的完整画幅是
2048 × 858，24 fps。镜头位移在世界空间中逐帧写入，快门额外保留首尾各一帧。
这是独立的活动镜头，和《一张票》的对应镜头一样长。人物、演出及门票均为虚构。
请先另存再修改。

""" + SITES[j][3]+'   /   '+SITES[j][2]+'\n'+(
  'The two walkers have individual foot placements on the remade public stair.\n' if j==2 else
  'The lecture audience and the figures outdoors keep separate actions.\n'if j==4 else
  'Both platforms are in the concert position. The sky and house are static.\n')+(
  CREDIT+'\n'if j!=7 else'')+'Source study    /    '+read(study(j))['file']+'\n'


def track(j):
 import bpy,edition17
 import seats16
 from finder16 import open_scene
 info=read(study(j));source=WS/info['file']
 assert info['sha256']==sha(source)
 open_scene(source)
 s=next(sc for sc in bpy.data.scenes if sc.get('Study index')==SITES[j][1])
 bpy.context.window.scene=s
 s.use_fake_user=True
 for other in list(bpy.data.scenes):
  if other!=s:bpy.data.scenes.remove(other)
 for o in list(bpy.data.objects):
  if o.type=='CAMERA'and o!=s.camera:bpy.data.objects.remove(o,do_unlink=True)
 for t in list(bpy.data.texts):bpy.data.texts.remove(t)
 bpy.data.orphans_purge(do_recursive=True)
 bpy.context.preferences.filepaths.save_version=0
 s.view_layers[0].update()
 p=card(s,j)
 bpy.data.orphans_purge(do_recursive=True)
 s.name=frame_name(j);s['Roll']=j;s['Parent hash']=info['sha256']
 s['Ticket']=json.dumps(p,sort_keys=True,ensure_ascii=False)
 s['Files']=json.dumps(inputs(j),sort_keys=True)
 s.timeline_markers.clear();s.frame_start=1;s.frame_end=SPAN
 r=s.render
 r.resolution_x,r.resolution_y=GATE;r.resolution_percentage=100
 r.use_border=False;r.use_crop_to_border=False
 r.pixel_aspect_x=r.pixel_aspect_y=1.
 r.fps=24;r.fps_base=1.;r.use_motion_blur=True;r.motion_blur_shutter=.422
 r.engine='CYCLES';r.use_persistent_data=False
 r.filepath='//Sequence/'+SITES[j][0]+'/F'
 r.image_settings.file_format='PNG';r.image_settings.color_depth='16'
 r.image_settings.color_mode='RGB';r.image_settings.compression=22
 s.view_settings.exposure=stop(j)
 s.cycles.samples=32;s.cycles.use_animated_seed=False;s.cycles.max_bounces=7
 s.cycles.transparent_max_bounces=16;s.cycles.use_denoising=True
 s.cycles.adaptive_threshold=.03;s.cycles.device='CPU'
 o=s.camera;c=o.data;o.name=c.name=frame_name(j)
 c.clip_start=.009;c.clip_end=700.;c.sensor_width=36.;c.sensor_fit='HORIZONTAL'
 o.animation_data_clear();c.animation_data_clear()
 optics=lens(j)
 for n in range(0,SPAN+2):
  cam=geometry(j,n,optics);seats16.animate(o,cam)
  for target,name in [(o,'location'),(o,'rotation_quaternion'),(c,'shift_x'),(c,'shift_y')]:
   target.keyframe_insert(data_path=name,frame=n,group='Camera')
 for t in [o,c]:
  for layer in t.animation_data.action.layers:
   for strip in layer.strips:
    for bag in strip.channelbags:
     for f in bag.fcurves:
      for k in f.keyframe_points:k.interpolation='LINEAR'
      f.update()
 s.timeline_markers.new(SITES[j][3],frame=1)
 s.frame_set(1);s.view_layers[0].update()
 edition17.ui(s,note(j),SITES[j][2])
 return s
def inspect(j,s,quick=False):
 import bpy
 from mathutils import Vector,Matrix
 assert s.name==frame_name(j)and s['Roll']==j and s['Study index']==SITES[j][1]
 assert len(bpy.data.scenes)==1 and not bpy.data.libraries,(list(bpy.data.scenes),list(bpy.data.libraries))
 assert s['Parent hash']==read(study(j))['sha256'] and json.loads(s['Files'])==inputs(j)
 assert not any(i for i in bpy.data.images if i.source=='FILE'and not i.packed_file)
 assert not any(i.use_module for i in bpy.data.texts)
 assert s.frame_start==1 and s.frame_end==SPAN
 assert s.render.use_motion_blur and abs(s.render.motion_blur_shutter-.422)<.00001
 assert tuple([s.render.resolution_x,s.render.resolution_y])==GATE
 assert s.render.resolution_percentage==100 and s.render.fps==24
 assert abs(s.view_settings.exposure-stop(j))<.00001
 c=s.camera;v=c.data;t=json.loads(s['Ticket']);optic=lens(j)
 assert v.sensor_fit=='HORIZONTAL'and abs(v.sensor_width-36.)<1.e-6
 prop=next(o for o in s.objects if o.get('Seat')=='Stalls C8')
 assert np.linalg.norm(np.array(t['centre'])-np.array(prop.matrix_world.translation))<.00002
 probes=[];xyz=[];pos=0.;projection=0.;clearance=[]
 for n in ([1,19,37,55,72]if quick else range(1,SPAN+1)):
  s.frame_set(n)
  scene=bpy.context.evaluated_depsgraph_get()
  A=geometry(j,n,optic)
  origin=c.matrix_world.translation.copy();mat=c.matrix_world.to_3x3()
  delta=max(np.linalg.norm(np.array(mat)-A['basis']),np.linalg.norm(np.array(origin)-A['eye']))
  pos=max(float(delta),pos);xyz.append(np.array(origin))
  assert abs(A['lens']-v.lens)<.00001 and abs(A['shift'][1]-v.shift_y)<.00001
  # Pixel agreement between the analytic track and the keyed Blender
  # camera. Compare the four corners and centre at two separate depths.
  K=c.calc_matrix_camera(scene,x=GATE[0],y=GATE[1],scale_x=1.,scale_y=1.)
  M=np.array(K)@np.linalg.inv(np.array(c.matrix_world))
  d=[]
  for y in (-.184,0.,.184):
   for x in (-.426,0.,.426):
    eyevec=A['basis']@np.r_[A['shift']+np.r_[x,y],-A['lens']/36.]
    for depth in (2.,28.):
     a=M@np.r_[A['eye']+depth*eyevec,1.]
     off=(a[:2]/(2*a[3]))*GATE-np.r_[x,y]*GATE[0]
     projection=max(projection,float(np.linalg.norm(off)))
    ok,hit,_,_,owner,_=s.ray_cast(scene,origin,Vector(eyevec).normalized(),distance=132.)
    d.append((hit-origin).length if ok else 132.)
    if not x and not y:centre=owner.name if ok else'Sky'
  for axis in np.vstack((np.eye(3),-np.eye(3))):
   ok,q,_,_,o,_=s.ray_cast(scene,origin,Vector(axis),distance=.52)
   clearance.append((q-origin).length if ok else .52)
  assert min(d)>.144 and np.median(d)>.515 and d[4]<130.,(n,d,centre)
  probes.append([n,centre,np.round(d,3).tolist()])
 print('Track',j,len(probes),'gates',min(clearance),'clear',pos,projection,'px',probes[0][:2],probes[-1][:2],flush=True)
 assert min(clearance)>.074 and pos<.000019 and projection<.02
 speed=np.linalg.norm(np.diff(np.array(xyz),axis=0),axis=1)
 arc=round(float(speed.sum()),6)
 assert .246<arc<2.46 and min(speed)>.0012
 s.frame_set(1)
 return dict(roll=j,study=SITES[j][0],file=file(j).name,script=inputs(j),source=s['Parent hash'],ticket=t,
             clear_m=round(float(min(clearance)),6),delta_m=round(pos,8),pixel_error=round(projection,6),arc_m=arc,
             gates=probes,packed=sum(bool(i.packed_file)for i in bpy.data.images),objects=len(bpy.data.objects),
             frames=SPAN,dimensions=list(GATE),rate=24,shutter=.422)


def main(a):
 import bpy
 from finder16 import open_scene
 j=a.roll
 LOG.mkdir(parents=True,exist_ok=True)
 VOLUME.mkdir(parents=True,exist_ok=True)
 if a.check:
  assert report(j).exists()and file(j).is_file()
  open_scene(file(j));r=inspect(j,bpy.context.scene)
  assert dict(r,sha256=sha(file(j)))==read(report(j))
  print('Verified',file(j).name,flush=True)
  return
 s=track(j)
 if a.test:
  inspect(j,s,True)
  if a.frames:
   from live17 import expose
   for n in a.frames:expose(s,j,n,a.width,a.spp,a.threads,4,False,{},'Test'+a.label)
  return
 bpy.data.orphans_purge(do_recursive=True)
 bpy.ops.file.pack_all()
 tmp=VOLUME/('.take'+str(j)+'.blend')
 assert 'FINISHED'in bpy.ops.wm.save_as_mainfile(filepath=str(tmp),compress=True,relative_remap=True)
 del s
 open_scene(tmp)
 r=inspect(j,bpy.context.scene)
 r['sha256']=sha(tmp)
 tmp.replace(file(j))
 save(report(j),r)
 print('Issued',r['file'],r['arc_m'],'m',r['objects'],'objects',r['packed'],'packed',flush=True)
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('roll',type=int,choices=tuple(SITES))
 a.add_argument('--test',action='store_true');a.add_argument('--check',action='store_true')
 a.add_argument('--frames',type=int,nargs='+');a.add_argument('--width',type=int,default=588)
 a.add_argument('--threads',type=int,default=1);a.add_argument('--spp',type=int,default=3)
 a.add_argument('--label',default='A')
 opt=a.parse_args();assert opt.label.isalnum()
 main(opt)
