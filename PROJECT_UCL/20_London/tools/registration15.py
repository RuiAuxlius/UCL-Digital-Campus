"""Transfer nine estimated photo pinholes to Blender, preserving off-axis crops.
The numerical check validates projection transfer. It cannot validate site geometry.
"""
from pathlib import Path
import json,math
from math import sin,cos,pi,hypot
D=Path(__file__).resolve().parents[1]
def read(key):return json.loads((D/'fronts'/(key+'_fit.json')).read_text())
def records():
 out={}
 def camera(no,title,c,photo,size,ev,origin,turn,points,uv,principal=None,gate=1.):
  x,y,z,h,t,r,f=c;w,l=size
  def transform(p):
   u,v,a=p
   return origin[0]+u*cos(turn)+v*sin(turn),origin[1]+v*cos(turn)-u*sin(turn),a
  out[no]=dict(title=title,photo=photo,pose=[*transform((x,y,z)),h+turn,t,r,f],
      size=[w,l],centre=principal or [w/2,l/2],ev=ev,gate=gate,
      points=list(map(transform,points)),target=uv)
 a=read('entry15')
 g=a['gower']
 camera(2520,'Gower Street • Oak leaves',g['model'],g['source'],g['grid'],1.04,g['origin'],0,
        [p[1]for p in g['points']],[p[3]for p in g['points']],gate=0.)
 k=read('lantern')
 pts=k['reference_points']
 for i,d in enumerate(k['fits']):
  fw,fh,ox,oy,cw,ch,width=d['grid']
  camera(2521+i,['Torrington Place • From the west','Torrington Place • From the east'][i],
       d['camera'],d['photo'],[cw,ch],1.19,k['road_gate'],-pi/2,
       pts,[[x*cw/width,y*cw/width]for x,y in d['reprojected']],[fw/2-ox,fh/2-oy])
 v=read('vault')
 camera(2523,'Malet Place • Medical Sciences arch',v['camera'],v['ref'],v['sample_px'][:2],1.16,[108.974,-6.59],-pi/2,
        [[x,0,z]for x,z in v['opening']+v['coping']],
        [[x+720,y+288]for x,y in [(287,704),(417,706),(352,612),(73,189),(229,177),(409,164),(477,158)]])
 a=a['darwin'];pose=a['pose'][:];pose[3]=pi-pose[3]
 camera(2524,'Darwin Walk • Stair and door',pose,a['source'],a['grid'],.78,a['origin'],0,a['marks'],a['fit'])
 m=read('library')
 camera(2525,'Making • Travelling ladder',m['camera'],m['source'],m['grid'],.23,[185.518,-11.946],pi,m['marks'],m['projected'])
 for key,r in read('detail').items():
  camera(int(key),r['title'],r['camera'],r['photo'],r['grid'],r['ev'],[0,0],0.,r['marks'],r['reprojected'])
 return out
PLATES=records()
def rotary(pose):
 from mathutils import Vector, Matrix
 x,y,z,h,t,r,f=pose
 ahead=Vector((sin(h)*cos(t),cos(h)*cos(t),sin(t)))
 right=Vector((cos(h),-sin(h),0))
 up=right.cross(ahead)
 mat=Matrix((right*cos(r)+up*sin(r),up*cos(r)-right*sin(r),-ahead)).transposed().to_4x4()
 mat.translation=(x,y,z)
 return mat
def install(folder,guide):
 import bpy
 guide+=['','REFERENCE ANGLES   /   Reconstructed framing. Source links on the cameras.',
  '2520 is in portrait orientation. 2521 and 2522 retain the source lens shifts.',
  'Cameras 2520–2528 are viewpoints for comparison. They may be outside walking bounds.','']
 for k,p in PLATES.items():
  name='CAM %d · '%k+p['title']
  d=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,d)
  w,h=p['size'];cx,cy=p['centre'];scale=3840/max(w,h)
  folder.objects.link(o)
  d.sensor_fit='HORIZONTAL';d.sensor_width=36.;d.lens=p['pose'][-1]*36./w
  d.shift_x=.5-cx/w;d.shift_y=(cy-h*.5)/w
  d.clip_start=.021;d.clip_end=1280.;d.display_size=.14;d.passepartout_alpha=.94
  o.matrix_world=rotary(p['pose'])
  o['View number']=k;o['Duration']=1;o['Print EV']=p['ev'];o['Gate pose']=p['gate'];o['Iron pose']=0. if k in (2521,2522) else 1.
  o['Plate width']=round(scale*w);o['Plate height']=round(scale*h)
  o['Framing reference']=p['photo'];o['Observation grid']='%d × %d'%(w,h)
  o['Scope']='Estimated photographic viewpoint. Study geometry may differ from the source.'
  guide.append('%4d    %4d × %4d      %s'%(k,o['Plate width'],o['Plate height'],p['title']))
def check(s,cams):
 import bpy
 from mathutils import Vector
 from bpy_extras.object_utils import world_to_camera_view
 bpy.context.view_layer.update()
 rx,ry=s.render.resolution_x,s.render.resolution_y
 table={}
 try:
  for k,p in PLATES.items():
   o=cams[k];w,h=p['size']
   s.render.resolution_x=w;s.render.resolution_y=h
   errs=[]
   for point,(u,v) in zip(p['points'],p['target'],strict=True):
    q=world_to_camera_view(s,o,Vector(point))
    assert q.z>0
    errs.append(hypot(q.x*w-u,(1.-q.y)*h-v))
   # Includes rounded pixel coordinates and Blender float transforms.
   table[k]=dict(count=len(errs),max_px=max(errs),mean_px=sum(errs)/len(errs))
   assert max(errs)<.026,(k,table[k])
 finally:
  s.render.resolution_x=rx;s.render.resolution_y=ry
 return table
if __name__=='__main__':
 import bpy
 bpy.ops.wm.read_factory_settings(use_empty=True)
 s=bpy.context.scene
 install(s.collection,[])
 print(check(s,{o['View number']:o for o in s.objects}))
