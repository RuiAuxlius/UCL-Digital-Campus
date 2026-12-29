"""Create three cast and bicycle rigs. Actions use the same slow-down as
Gower Street traffic. All local motions are independent of their route.
"""
from pathlib import Path
import sys,time,math
D=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(D/'architecture'),str(D.parent/'19_Campus'),str(D.parent/'04_Scripts')]
import bpy,geo,gait,wardrobe,study_pose as sp,cyclesport as cs,bicycle as bi
from mathutils import Euler,Matrix,Quaternion,Vector as V
from math import *
from gait import mat_about
import numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.render.fps=24
def finish(m):
 if m not in bi.PALETTE:return wardrobe.mat(m)
 name='Spokes • '+m
 mat=bpy.data.materials.get(name)
 if mat:return mat
 mat=bpy.data.materials.new(name);mat.use_nodes=True
 mat.diffuse_color=wardrobe.colour(bi.PALETTE[m]);p=mat.node_tree.nodes['Principled BSDF']
 p.inputs['Base Color'].default_value=mat.diffuse_color
 p.inputs['Specular IOR Level'].default_value=.372;p.inputs['Roughness'].default_value=.583
 if m in ('chromium','steelRod','inkAlloy','ironGrey','mica'):
  p.inputs['Metallic'].default_value=.867;p.inputs['Roughness'].default_value=.274
 if m in bi.PAINT or m in ('visor','mossVisor','thistle'):
  p.inputs['Coat Weight'].default_value=.609
  p.inputs['Coat Roughness'].default_value=.234
 if m in ('stopCoral','lightPearl'):
  p.inputs['Emission Color'].default_value=mat.diffuse_color
  p.inputs['Emission Strength'].default_value=2.65 if m=='lightPearl'else .89
  mat.cycles.emission_sampling='NONE'
 return mat
def combine(col,name,pos=(0,0,0),rig=None,follow='Head'):
 pts=[];polys=[];smooth=[];indices=[];lookup={}
 for (_,_,m,rounded,b),(v,it,fr,label) in geo.DATA.items():
  if m not in lookup:lookup[m]=len(lookup)
  origin=len(pts)
  pts.extend(np.array(v).reshape(-1,3).tolist())
  f=list(fr)+[len(it)];q=np.array(it)+origin
  polys.extend(q[p:h].tolist()for p,h in zip(f,f[1:]))
  smooth.extend([rounded]*len(fr));indices.extend([lookup[m]]*len(fr))
 geo.DATA.clear()
 me=bpy.data.meshes.new(name)
 me.from_pydata(pts,[],polys)
 for m in lookup:me.materials.append(finish(m))
 me.polygons.foreach_set('use_smooth',np.asarray(smooth,'?'));me.polygons.foreach_set('material_index',np.asarray(indices,'i4'));me.update()
 o=bpy.data.objects.new(name,me);col.objects.link(o);o.location=pos
 if rig:
  o.parent=rig
  g=o.vertex_groups.new(name=follow);g.add(list(range(len(pts))),1.,'REPLACE')
  m=o.modifiers.new('Over '+follow,'ARMATURE');m.object=rig
 return o
def motion(code,bones,soles,t,k):
 d,a,stop=cs.rolling(t,k)
 x,y,z=bi.GRIP
 ped=[];check=[]
 # Move off the nose of the saddle and put the left boot on the road only
 # once there is almost no forward speed. The opposite foot stays clipped in.
 sway=.009*cos(a+.74)
 shift=V((sway*(1-stop)-.083*stop,bi.SADDLE[0]+.222*stop,.971+.005*cos(a*2)-.165*stop))
 if code=='027025':shift.z-=.014
 if code=='023017':shift.z+=.007*(1-stop)
 hip=bones['Balance'][0]
 pose={'Balance':mat_about(hip,shift,Euler((.147-.133*stop,sway*2,-.013*sin(a))).to_quaternion())}
 bend=-.491-.022*cos(a*2)+.253*stop
 rot=Euler((bend,sway*2,.022*sin(a)+.018*cos(t))).to_quaternion()
 pose['Spine']=mat_about(hip,shift,rot)
 neck=bones['Thorax'][0]
 pose['Thorax']=pose['Spine']@mat_about(neck,neck,Quaternion((1,0,0),-.081))
 q=bones['Head'][0]
 turn=.032*sin(.872*t)+.249*stop*sin(.929*t+.7+k)-(.564 if k==2 else 0.)
 pose['Head']=mat_about(q,pose['Thorax']@q,Euler((-.111-.022*cos(a*2),-.012*sin(a),turn)).to_quaternion())
 for i,side in enumerate(sp.SIDES):
  sg=i*2-1
  h=a+pi*(1-i)
  cy=bi.CH[0]+bi.CRANK*sin(h);cz=bi.CH[1]+bi.CRANK*cos(h)
  shift2=stop if i==0 else 0.
  px=sg*.132
  ped.append((px,cy,cz))
  pitch=-.065-.096*sin(h-.47)
  heel=soles[i][3];shoe=soles[i][2]
  yp=shoe[:,1]*cos(pitch)-shoe[:,2]*sin(pitch)
  zp=shoe[:,2]*cos(pitch)+shoe[:,1]*sin(pitch)
  sample=zp[(abs(yp-.099)<.046)&(abs(shoe[:,0])<.063)]
  support=-float(np.min(sample)) if sample.size else heel
  foot=V((px,cy-.099,cz+support+.009))
  if i==0:
   swing=sin(pi*shift2)
   foot=foot.lerp(V((-.278,.027,.0013+soles[i][3])),shift2)
   foot.x-=.075*swing;foot.z+=.101*swing;pitch*=1.-shift2
  # Shoe height comes from the forefoot, not the back of a tilted heel.
  knee=sp.hinge(bones,pose,soles,side,i,foot,pitch,-.031*sg)
  grasp=V((sg*x,y,z))
  if k==2 and i==0:grasp+=V((.007,.009,-.034))
  elbow,wrist=sp.chain(bones,pose,'Upper arm.'+side,'Sleeve.'+side,grasp+V((0,.006,-.024)),V((sg*.327,-.809,-.602)))
  check.append(((wrist-grasp).length,foot.z-soles[i][3]))
 return pose,ped,a,d,check

def track(o,keys,label):
 # Native Blender action with linear tangents for high frequency mechanical channels.
 action=bpy.data.actions.new(label)
 slot=action.slots.new('OBJECT',o.name)
 layer=action.layers.new('Gear')
 strip=layer.strips.new(type='KEYFRAME')
 bag=strip.channelbags.new(slot)
 o.animation_data_create();o.animation_data.action=action;o.animation_data.action_slot=slot
 for (path,j),pts in keys.items():
  cr=bag.fcurves.new(path,index=j);cr.keyframe_points.add(len(pts))
  cr.keyframe_points.foreach_set('co',np.array(pts,'f4').ravel())
  for k in cr.keyframe_points:k.interpolation='LINEAR'
  cr.update()
def rider(k,code,short):
 col=bpy.data.collections.new('Pedal '+str(k));s.collection.children.link(col)
 ob,rig,bones,soles,rest=sp.specimen(code,col,'Commuter')
 v=np.array([p.co[:]for p in ob.data.vertices])
 geo.DATA.clear()
 bi.helmet(code,v,k);combine(col,'Helmet • '+code,rig=rig,follow='Head')
 if k!=2:
  wardrobe.ruck(code,ob,bones['Balance'][0],bones['Head'][0].z+.284,'pack' if k==1 else 'duck','pocket'if k==0 else 'tweed')
  combine(col,'Backpack • '+code,rig=rig,follow='Thorax')
 bi.frame(k);bike=combine(col,'Diamond frame • '+code)
 bi.tyre(k);rear=combine(col,'Rear wheel • '+code,(0,bi.REAR,bi.R))
 forward=rear.copy();col.objects.link(forward);forward.location.y=bi.FRONT;forward.name='Front wheel • '+code
 bi.crank();crank=combine(col,'Crank • '+code,(0,*bi.CH))
 bi.pedal();a0=combine(col,'Right platform • '+code)
 a1=a0.copy();col.objects.link(a1);a1.name='Left platform • '+code
 leg1={('location',i):[]for i in range(3)};leg2={('location',i):[]for i in range(3)}
 prior={};rotation=[];gear=[]
 fs=list(range(0,260 if short else 1441,2))
 for f in fs:
  pose,ped,a,d,q=motion(code,bones,soles,f/24,k)
  gait.key(rig,rest,bones,pose,f+1,prior)
 for f in range(0,260 if short else 1441):
  d,a,_=cs.rolling(f/24.,k)
  ped=[(sign*.132,bi.CH[0]+sign*bi.CRANK*sin(a),bi.CH[1]+sign*bi.CRANK*cos(a))for sign in (-1,1)]
  rotation.append((f+1,-(d-cs.D0)/bi.R));gear.append((f+1,-a))
  for i in range(3):
   leg1['location',i].append((f+1,ped[0][i]));leg2['location',i].append((f+1,ped[1][i]))
 gait.ease(rig,'Riding • '+code,len(fs)-1,False)
 for m,movement,title in [(a1,leg1,'Left pedal'),(a0,leg2,'Right pedal'),(crank,{('rotation_euler',0):gear},'Power stroke'),(rear,{('rotation_euler',0):rotation},'Wheel')]:
  track(m,movement,title+' • '+code)
 forward.animation_data_create();forward.animation_data.action=rear.animation_data.action;forward.animation_data.action_slot=rear.animation_data.action_slot
 rig['motion']='Forward • coast • one foot down'
 print('On the road',code,'bicycle',len(bike.data.polygons),'wheel',len(rear.data.polygons),flush=True)
 return col,ob,rig

if __name__=='__main__':
 short='--sketch'in sys.argv
 riders=[rider(i,key,short) for i,key in enumerate(['015032','023017','027025'])]
 s.frame_set(1)
 bpy.context.preferences.filepaths.save_version=0
 out=(D/'tests/Riding.blend')if short else cs.BANK
 s.frame_end=259 if short else 1441
 bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
 print(out,flush=True)
