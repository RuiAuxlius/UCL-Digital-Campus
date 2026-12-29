"""Anatomical rigging for a small group of DRL HSRD-100 outfit scans.
All measurements in the scan frame (+Y forward, +Z up). Neither mocap nor
motion projection. Heel, toe, patella and arm trajectories can be edited.
"""
from math import *
from mathutils import Vector,Quaternion,Matrix,Euler
import bpy,numpy as np
from random import Random
import fitting
from scipy.sparse import coo_matrix,diags
from pathlib import Path
# hip centre, knee L, ankle L, knee R, ankle R. L/R correspond to ±X
# in the camera looking at the back. Landmarks sampled in mm, visually checked.
LANDMARKS={
 '015032':((54,58,880),(-82,10,507),(-106,-205,108),(106,32,496),(73,42,90)),
 '023017':((-10,-14,850),(-97,18,472),(-86,13,88),(92,-107,470),(103,-283,108)),
 '023029':((-13,123,844),(-90,119,466),(-71,97,85),(106,41,468),(98,-93,103)),
 '027025':((46,35,836),(-84,-21,458),(-96,-322,175),(113,19,455),(63,31,86)),
 '081004':((3,135,908),(-104,142,511),(-70,141,110),(120,108,520),(124,-169,123)),
 '040012':((4,-24,961),(-124,-51,538),(-168,-55,94),(144,-70,548),(182,-129,96)),
 '102019':((-21,3,892),(-109,89,492),(-109,42,89),(62,16,489),(43,-15,88)),
 '112018':((103,-20,871),(8,-10,463),(-8,-17,93),(178,-63,475),(160,-123,94)),
 '161013':((48,-147,904),(-80,-151,485),(-119,-179,87),(172,-125,506),(209,-137,90)),
 '042003':((72,21,952),(-54,2,513),(-82,-31,98),(175,13,514),(219,5,96))}
# Once the last heel is raised, the back shoe points down toward the ground.
REST_PITCH={'015032':(-.127,.005),'023017':(-.014,-.166),'023029':(0.,-.133),
 '027025':(-.651,.008),'081004':(.016,-.071)}
# Exterior arm centre, arm segment length, normalised grip, garment contacts.
SWINGS={
 '015032':((-.133,.199,.789),(.256,.095,.79)),
 '023017':((-.303,-.048,.799),(.182,.171,.782)),
 '023029':((-.279,.074,.79),(.151,.273,.782)),
 '027025':((-.106,.305,.904),(.315,.011,.776)),
 '081004':((-.219,.024,.811),(.249,.251,.806)),
 '040012':((-.321,.075,.86),None),
 '161013':((-.184,-.207,.838),None)}
IDLE=['015009','027006','028016','028021','040023','042010','081010','102022','112007','161009']
COVER={'081004':.704,'028016':.482,'112007':.681}
V=Vector
def vec(point):return V(tuple(i*.001 for i in point))
def saturate(x):return min(1.,max(0.,x))
def smooth(x):
 x=saturate(x);return x*x*(3.-2.*x)
def smoothstep(a,b,q):
 t=np.clip((q-a)/(b-a),0.,1.)
 return t*t*(3.-2.*t)
def mat_about(p,q,r):return Matrix.Translation(q) @ r.to_matrix().to_4x4() @ Matrix.Translation(-p)
def transform(p,m):return m@p
def skel(code,v):
 h=float(v[:,2].max());x,y,z=v.T
 m=np.median(v[z>h-.135],0);head=V((float(m[0]),float(m[1]),h-.201))
 neck=V((head.x,head.y-.021,h-.284))
 w=v[abs(z-h*.51)<.04];pelvis=V((float((w[:,0].min()+w[:,0].max())*.5),float((w[:,1].min()+w[:,1].max())*.5),h*.52))
 if code in LANDMARKS:pelvis=vec(LANDMARKS[code][0])
 shoulder=pelvis.lerp(neck,.943)
 sp=pelvis.lerp(shoulder,.437)
 width=.098*(h/1.76)
 bones={'Balance':(pelvis,pelvis+V((0,0,.051)),None),'Spine':(pelvis,sp,'Balance'),'Thorax':(sp,neck,'Spine'),'Head':(neck,head+V((0,0,.17)),'Thorax')}
 if code in LANDMARKS:
  for i,side in enumerate(('Left','Right')):
   sg=2*i-1
   hip=pelvis+V((width*sg,0,0));k,a=(vec(u)for u in LANDMARKS[code][1+2*i:3+2*i])
   f=V((.013*sg,.17,-.042));f.rotate(Quaternion((1,0,0),REST_PITCH.get(code,(0,0))[i]))
   bones['Femur.'+side]=(hip,k,'Balance')
   bones['Tibia.'+side]=(k,a,'Femur.'+side)
   bones['Boot.'+side]=(a,a+f,'Tibia.'+side)
   wrist=SWINGS.get(code,[None]*2)[i]
   if wrist:
    wr=V(wrist);wr.z+=.06
    sh=shoulder+V((sg*h*.103,0,0))
    elbow=sh.lerp(wr,.542)+V((.039*sg,-.064,0))
    bones['Upper arm.'+side]=(sh,elbow,'Thorax')
    bones['Sleeve.'+side]=(elbow,wr+V((0.,.014,-.129)),'Upper arm.'+side)
 return bones
def bind(ob,col,bones):
 data=bpy.data.armatures.new(ob.name+' • fitted armature')
 rig=bpy.data.objects.new('Rig '+ob.name,data)
 col.objects.link(rig);rig.show_in_front=False
 rig.data.display_type='STICK'
 ob.parent=rig
 bpy.context.view_layer.objects.active=rig
 rig.select_set(True)
 bpy.ops.object.mode_set(mode='EDIT')
 for key,(p,q,parent)in bones.items():
  bb=data.edit_bones.new(key);bb.head=p;bb.tail=q
  if parent:bb.parent=data.edit_bones[parent]
 bpy.ops.object.mode_set(mode='OBJECT')
 rig.select_set(False)
 mod=ob.modifiers.new('Surface bind','ARMATURE');mod.object=rig;mod.use_deform_preserve_volume=True
 return rig
def weight(v,f,bones,code):
 # Analytical controls with heat diffusion along short triangles. Diffusion
 # follows the garment in 3-D, so two adjacent fingertips need not be welded.
 x,y,z=v.T;h=float(max(z));p=bones['Balance'][0];neck=bones['Head'][0]
 a=smoothstep(p.z-.072,p.z+.144,z);b=smoothstep(p.z+.119,neck.z-.057,z)
 c=smoothstep(neck.z-.064,neck.z+.098,z)
 if code in ('028016','042010','161009','102022','040012'):
  c*=1.-smoothstep(.082,.147,np.hypot(x-neck.x,y-neck.y))
 if code in ('040012','161009','102022'):c*=.267
 w={'Balance':1-a,'Spine':a*(1-b),'Thorax':b*(1-c),'Head':c}
 if code in LANDMARKS:
  knees=[bones['Tibia.'+l][0] for l in ('Left','Right')];ankles=[bones['Boot.'+l][0]for l in ('Left','Right')]
  zmid=np.array([(sum(t.x for t in q)*.5,sum(t.z for t in q)*.5) for q in [ankles,knees,[p,p]]])
  mid=np.interp(z,zmid[:,1],zmid[:,0])
  sign=fitting.split(v,f,smoothstep(-.025,.025,x-mid))
  hips=1.-smoothstep(p.z-.155,p.z+.059,z)
  for key in list(w):w[key]*=1.-hips
  for i,side in enumerate(('Left','Right')):
   joint=hips*(sign if i else 1.-sign)
   bend=smoothstep(knees[i].z-.079,knees[i].z+.073,z)
   shoe=1.-smoothstep(ankles[i].z+.015,ankles[i].z+.098,z)
   w['Femur.'+side]=joint*bend
   w['Tibia.'+side]=joint*(1-bend)*(1.-shoe)
   w['Boot.'+side]=joint*shoe
   if not 'Sleeve.'+side in bones:continue
   sh,elbow,_=bones['Upper arm.'+side];wr=bones['Sleeve.'+side][1]
   sg=2*i-1
   u=np.interp(z,[wr.z,elbow.z,sh.z],[wr.x,elbow.x,sh.x])
   cy=np.interp(z,[wr.z,elbow.z,sh.z],[wr.y,elbow.y,sh.y])
   narrow=smoothstep(elbow.z+.003,sh.z+.053,z)
   mask=smoothstep(-.057,-.022,sg*(x-u)+narrow*.016)
   mask=np.maximum(mask,(1.-smoothstep(.051,.081,np.hypot(x-u,y-cy)))*.972)
   mask*=smoothstep(wr.z-.081,wr.z+.048,z)*(1.-smoothstep(sh.z-.075,sh.z+.081,z))
   mask=fitting.wristmask(code,side,v,f,mask,SWINGS[code][i],elbow,sh)
   for k in list(w):w[k]*=1-mask
   bend=smoothstep(elbow.z-.08,elbow.z+.058,z)
   w['Upper arm.'+side]=mask*bend;w['Sleeve.'+side]=mask*(1.-bend)
 i=f.ravel();j=f[:,[1,2,0]].ravel()
 dist=np.linalg.norm(v[i]-v[j],axis=1)
 a=coo_matrix((np.minimum(1.,.031/(dist+.002)),(i,j)),shape=(len(v),len(v))).tocsr()
 a+=a.T;d=diags(1./np.maximum(.0001,a.sum(1).A.ravel()))@a
 q=np.array([w[k]for k in bones]).T
 for _ in range(5):q=q*.65+(d@q)*.35
 q[q<.016]=0.;q/=np.maximum(1.e-9,q.sum(1)[:,None]);return q
def attach(ob,w,bones):
 for i,key in enumerate(bones):
  g=ob.vertex_groups.new(name=key)
  data=np.rint(w[:,i]*127).astype(int)
  for val in np.unique(data):
   if val>0:g.add(np.flatnonzero(data==val).tolist(),float(val/127.),'REPLACE')

def frames(bones,pose):
 # Local quaternion keys from desired skin-space frames.
 # Parents are traversed in creation order. No selection/context or IK
 # constraints are needed when the saved scene is evaluated.
 out={}
 for key,(p,q,parent)in bones.items():
  target=pose[key] if key in pose else out[parent] if parent else Matrix.Identity(4)
  out[key]=target
 return out
def key(rig,rest,bones,pose,when,prior):
 inv={k:r.inverted()for k,r in rest.items()}
 targets=frames(bones,pose)
 for k,(p,q,parent)in bones.items():
  if k not in pose:continue
  m=inv[k]@(targets[parent].inverted() if parent else Matrix.Identity(4))@targets[k]@rest[k]
  b=rig.pose.bones[k]
  if m.translation.length>.00003 or not parent or k.startswith(('Tibia','Boot')):
   b.location=m.translation;b.keyframe_insert(data_path='location',frame=when,group=k)
  rot=m.to_quaternion()
  if k in prior:rot.make_compatible(prior[k])
  prior[k]=rot;b.rotation_mode='QUATERNION';b.rotation_quaternion=rot
  b.keyframe_insert(data_path='rotation_quaternion',frame=when,group=k)
def curves(rig):
 return [c for layer in rig.animation_data.action.layers for st in layer.strips for folder in st.channelbags for c in folder.fcurves]
def ease(arm,label,steps,cyclic=True):
 ad=arm.animation_data;ad.action.name=label
 for c in curves(arm):
  pts=c.keyframe_points
  if len(pts)<steps+1 and ('location' in c.data_path):
   # tiny numerical error on a non-translating joint 
   if all(abs(k.co[1])<.0001 for k in pts):
    for pt in pts:pt.co[1]=0.
  for pt in pts:
   pt.interpolation='BEZIER';pt.handle_left_type='AUTO_CLAMPED';pt.handle_right_type='AUTO_CLAMPED'
  if cyclic:c.modifiers.new(type='CYCLES')
def idle(rig,bones,code):
 period=233+int(code)%43
 rest={k:rig.data.bones[k].matrix_local.copy()for k in bones}
 head=bones['Head'][0];p=bones['Balance'][0];prior={}
 for j in range(25):
  a=tau*j/24
  sway=.019*sin(a)+.0081*sin(a*3+.47)
  pitch=.012*sin(2*a-.81)+.007*sin(a*3+.67)
  turn=.081*sin(a+.27)+.053*sin(2*a-.146)+.029*sin(4*a+.15)
  if code in ('102022','015009','040012','112007','028021','161009'):turn*=.32
  ribs=mat_about(p,p,Euler((pitch,sway*.802,sway*.71)).to_quaternion())
  neck=mat_about(head,head,Euler((pitch*3.4,turn*.27,turn)).to_quaternion())
  pose={'Spine':ribs,'Head':ribs@neck}
  key(rig,rest,bones,pose,1+j*period/24,prior)
 ease(rig,'Between lectures • '+code,24)
 return period
def get_sole(v,w,bones,code):
 out=[]
 for i,side in enumerate(('Left','Right')):
  k='Boot.'+side
  a=bones[k][0];pitch=-REST_PITCH.get(code,(0,0))[i]
  rot=Quaternion((1,0,0),pitch)
  loc=v[w[:,list(bones).index(k)]>.888]
  df=(loc-np.array(a))@np.array(rot.to_matrix()).T
  # Exclude the minute floor slivers sometimes captured in photogrammetry.
  df=df[abs(df[:,0])<.214]
  if not len(df):raise ValueError(code)
  q=df[df[:,2]<np.min(df[:,2])+.109]
  z0=-np.min(df[:,2])
  out.append((a,pitch,q,z0))
 return out
def ankle(f,stride,sole,x):
 # Heel-strike, pressure transfer, toe pivot, passing position, heel lift.
 # Backward speed of the planted sole equals the speed of the floor.
 a,offset,shape,h0=sole
 tilt=.169*(1.-smooth(f/.104))-.768*smooth((f-.389)/.206)
 if f>.595:tilt+=.948*smooth((f-.6)/.309)-.011*smooth((f-.909)/.091)
 q=shape[:,2]*cos(tilt)+shape[:,1]*sin(tilt)
 contact=-float(np.min(q))
 cy=.187 if tilt<0 else -.056
 roll=cy*(1.-cos(tilt))-h0*sin(tilt)
 y=(.255-f)*stride+roll
 lift=0
 if f>.595:
  t=(f-.595)/.405;u=3*t*t-2*t**3
  y+=stride*u
  lift=.094*sin(t*pi)**1.7
 z=contact+lift+.0017
 return V((x,y,z)),Quaternion((1,0,0),offset+tilt)
def joints(h,end,l1,l2):
 ray=end-h;s=ray.length;n=ray.normalized()
 z=(l1*l1-l2*l2+s*s)/(2.*s)
 forward=V((0,1,0));bend=(forward-n.dot(forward)*n).normalized()
 return h+n*z+bend*sqrt(max(.00001,l1*l1-z*z))
def articulate(bones,ankles,stride,hmed,f,standing):
 f%=1.;theta=f*tau
 center=bones['Balance'][0]
 roll=sin(theta)*.031
 yaw=-cos(theta-.078)*.083
 root=Quaternion((0,0,1),yaw)@Quaternion((0,1,0),roll)
 # A small lateral transfer of weight toward the loaded stance leg.
 shift=V((-.027*sin(theta-.189),.004*sin(theta*2),hmed-.022*cos(theta*2-.221)))
 feet=[];p=shift.z
 for i,side in enumerate(('Left','Right')):
  sg=i*2-1;r=(f+i*.5)%1.
  hip,knee,_=bones['Femur.'+side]
  boot=bones['Boot.'+side][0]
  l1=(hip-knee).length;l2=(knee-boot).length
  # In walking scans one folded leg has longer curved seams than the planted leg.
  # Redistribute that difference over both segments before solving the hinge.
  factor=(standing-ankles[i][3])/(l1+l2)
  l1*=factor;l2*=factor
  h=root@(hip-center);x=(hip.x-center.x)*.848+sg*.018*sin(pi*saturate((r-.595)/.405))
  a,turn=ankle(r,stride,ankles[i],x)
  # Do not stretch the leg when the forward heel first bears weight.
  bound=a.z-h.z+sqrt(max(.003,((l1+l2)*.999)**2-(shift.x+h.x-x)**2-(h.y+shift.y-a.y)**2))
  p=min(p,bound)
  feet.append((side,h,hip,knee,boot,l1,l2,a,turn))
 shift.z=p
 pose={'Balance':mat_about(center,shift,root)}
 pitch=-.043+.018*sin(2*theta-.55)
 torso=Euler((pitch,-roll*.61,-yaw*.945)).to_quaternion()
 pose['Spine']=mat_about(center,shift,torso)
 neck=bones['Head'][0];tilt=Euler((-.023+.019*cos(theta*2),.009*sin(theta),-.013*sin(theta))).to_quaternion()
 pose['Head']=mat_about(neck,pose['Spine']@neck,tilt)
 for side,h,hip,knee,boot,l1,l2,a,turn in feet:
  dest=shift+h;j=joints(dest,a,l1,l2)
  pose['Femur.'+side]=mat_about(hip,dest,(knee-hip).rotation_difference(j-dest))
  pose['Tibia.'+side]=mat_about(knee,j,(boot-knee).rotation_difference(a-j))
  pose['Boot.'+side]=mat_about(boot,a,turn)
  if 'Sleeve.'+side in bones:
   sg=1 if side=='Right' else -1
   sh,elbow,_=bones['Upper arm.'+side]
   swing=sg*.226*cos(theta+.125)-.016
   upper=pose['Spine']@mat_about(sh,sh,Euler((swing,sg*.002,-sg*.016)).to_quaternion())
   pose['Upper arm.'+side]=upper
   pose['Sleeve.'+side]=upper@mat_about(elbow,elbow,Quaternion((1,0,0),.065+.127*sin(theta-.485)*sg))
 return pose
def walk(rig,v,w,bones,code):
 soles=get_sole(v,w,bones,code)
 heights=[(bones['Femur.'+side][0]-bones['Femur.'+side][1]).length+(bones['Tibia.'+side][0]-bones['Boot.'+side][0]).length+sole[3]for side,sole in zip(('Left','Right'),soles)]
 h=min(heights)+.24*(max(heights)-min(heights));stride=h*1.396
 if code in ('081004','112018','023017'):stride*=.943
 steps=32;rest={k:rig.data.bones[k].matrix_local.copy()for k in bones};prior={}
 poses=[]
 for i in range(steps+1):
  pose=articulate(bones,soles,stride,h*.991,i/steps,h)
  key(rig,rest,bones,pose,1+i*24/steps,prior)
  poses.append(pose['Balance']@bones['Balance'][0])
 ease(rig,'On foot • '+code,steps)
 return stride,[round(min(p.z for p in poses),3),round(max(p.z for p in poses),3)]
