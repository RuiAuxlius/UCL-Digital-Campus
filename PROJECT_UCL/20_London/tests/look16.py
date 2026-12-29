from pathlib import Path
import sys,os
D=Path.cwd()
sys.path.insert(0,str(D/'tools'))
from cases16 import *
from finishes16 import *
i=int(sys.argv[1]);side=int(sys.argv[2]);samples=int(sys.argv[3]);label=sys.argv[4]
po=D/'tests'/label
po.mkdir(exist_ok=True,parents=True)
file=FILES/(NAMES[i-1]+'.blend')
open_scene(file)
sites={int(s.name[:4]):s for s in bpy.data.scenes}
scene=bpy.context.scene
docs={r['id']:r for r in data(DOC)['plates']}
print(finish(scene,i,docs),flush=True)
if i in (1,2):
 import return16 as ctx
 col=ctx.link(scene,i)
 for a in sites.values():
  if a!=scene:a.collection.children.link(col)
 if i==2:
  import masonry16
  print(masonry16.decorate(scene),flush=True)
  for other in sites.values():
   if other is not scene:
    for sub in scene.collection.children:
     if sub.name not in other.collection.children:other.collection.children.link(sub)
 print(col.name,len(col.all_objects),snapshot(),flush=True)
for other in sites.values():
 if other!=scene:
  for child in scene.collection.children:
   if child.name not in other.collection.children:other.collection.children.link(child)
  for item in scene.collection.objects:
   if item.type!='CAMERA'and item.name not in other.collection.objects:other.collection.objects.link(item)
  assert {o for o in other.objects if o.type!='CAMERA'}=={o for o in scene.objects if o.type!='CAMERA'}
for a in sys.argv[5:]:
 label,ev=a.split('@');key=int(label[:4]);s=sites[key]
 if len(label)>4:
  from mathutils import Matrix,Vector
  x,y,z,Y,P,R,f,h,g,*etc=data(D/'tests/arc16.json')[label[5:]]
  u,v,q=math.sin(Y),math.cos(Y),math.cos(P)
  forward=np.array([v*q,u*q,math.sin(P)])
  right=np.array([u,-v,0.])
  up=np.cross(right,forward)
  b=np.stack((right*math.cos(R)+up*math.sin(R),up*math.cos(R)-right*math.sin(R),-forward),1)
  mat=Matrix(b).to_4x4();mat.translation=Vector((x,y,z))
  s.camera.matrix_world=mat
  s.camera.data.shift_x=.5-h/1400
  s.camera.data.shift_y=(g-.5*933)/1400
  s.camera.data.lens=f*36/1400
  print('arc',label,flush=True)
 bpy.context.window.scene=s
 print(a,s.name,s.camera.name,s.view_settings.exposure,snapshot(),flush=True)
 s.view_settings.exposure=s.camera.get('Print EV')+float(ev)
 r=s.render;r.threads_mode='FIXED';r.threads=2;r.engine='CYCLES'
 r.resolution_percentage=100
 w,h=r.resolution_x,r.resolution_y
 r.resolution_x=round(w*side/max(w,h));r.resolution_y=round(h*side/max(w,h))
 r.use_persistent_data=False
 r.image_settings.color_depth='8';r.image_settings.compression=27
 s.cycles.samples=samples;s.cycles.device='CPU';s.cycles.max_bounces=6
 s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE'
 if hasattr(s.cycles,'denoising_use_gpu'):s.cycles.denoising_use_gpu=False
 r.filepath=str(po/('Viewfinder %s.png'%label))
 assert 'FINISHED'in bpy.ops.render.render(write_still=True,scene=s.name)
 print(a,snapshot(),flush=True)

