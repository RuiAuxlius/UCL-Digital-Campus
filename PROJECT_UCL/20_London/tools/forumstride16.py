"""Two ordinary descents on the Student Centre stair.
The staircase pitches and height come from the geometry solver. Original
CC BY scans are rigged here, with both legs fitted to the actual steps.
The action is editable and the packed scene has no runtime scripts.
"""
import sys,math,os,argparse,json
from pathlib import Path
from math import sin,cos,pi,tau,sqrt
import numpy as np
from forumsection16 import D,read,sha,save
sys.path.insert(0,str(D/'architecture'))
import bpy
from mathutils import Vector as V,Matrix,Euler,Quaternion
import study_pose as fit
import gait,roster
from gait import mat_about,smooth
from pressure import snapshot
from refit16 import world
ROOT=D/'tests/Forum16';CACHE=D/'tmp/films/C8/Descent.blend'
META=D/'logs/Halls16/Descent.json';FIT=D/'logs/Halls16/MezzanineLens.json'
TITLE='196   /   Steps in time'
# World centre of travel, touchdown count at the centre of the shift,
# frames per step and torso turn towards the companion.
ROLES=[('042003',37.358,8.714,13.48,.106),('081004',36.535,8.12,12.971,-.157)]
FRAMES=72
def setup():
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.context.preferences.filepaths.save_version=0
 s=bpy.context.scene;c=bpy.data.collections.new(TITLE);s.collection.children.link(c)
 s.render.fps=24;s.frame_start=1;s.frame_end=72
 return s,c
def profile():
 a=read(FIT)['shape'];p=a['going'];r=a['rise']
 # The leading edge of each limestone tread projects 6 mm from
 # its structural datum. Do the height test at the edge of the lip.
 return p,r,np.array(a['stations'][::-1])+ .006,a['mezzanine']
def measure():
 s,c=setup()
 for code in ['081004','015009','027025','028021','027006','042003']:
  ob,rig,bones,soles,rest=fit.specimen(code,c,'Crossing')
  for i,side in enumerate(['Left','Right']):
   p,a,parent=bones['Femur.'+side];k,b,_=bones['Tibia.'+side]
   pos,pitch,q,h=soles[i];heel=q[q[:,2]<q[:,2].min()+.026]
   print(code,side,len(q),'z',round(h,4),'pitch',pitch,'thigh,leg',round((p-a).length,3),round((k-b).length,3),'sole',(np.ptp(heel,axis=0)*1000).astype(int).tolist(),(q.min(0)*1000).astype(int).tolist(),(q.max(0)*1000).astype(int).tolist(),flush=True)
 print(snapshot())

def sole_target(sole,t,index,x,sign,step,speed):
 p,r,edges,z=step;bone,base,q,h=sole
 # Landing sequence. The heel starts to lift after 75% of a step,
 # the standing toe bears weight for another 0.41 step, then releases.
 foot=int(math.floor((t-index)/2))*2+index
 f=t-foot;end=1.175
 bank=sign*-.036
 planted=f<=end
 def contact(i,tilt):
  R=Euler((tilt,0,bank)).to_quaternion()
  a=q@np.asarray(R.to_matrix()).T
  forward=edges[0]+p*i
  # Position the back of the heel 8 ... 14 mm from the next riser.
  rest=q@np.asarray(Euler((0,0,bank)).to_matrix()).T
  offset=p+float(rest[:,1].min())-.010
  centre=forward-offset
  # Roll about the metatarsal heads rather than about the ankle.
  dy=.641*(.157*(1.-cos(tilt))-.082*sin(tilt))
  dy=max(dy,float(rest[:,1].min()-a[:,1].min())-.0064)
  y=centre+dy
  # Find first contact on the continuous shoe envelope rather than
  # snapping to the last scanned vertex in front of the nosing.
  v=a[:,1]+y-forward
  back=v<=0.;b=a[back,2];out=a[~back,2]
  low=b.min()
  if len(out):
   A=v[~back,None];B=-v[back]
   cut=(out[:,None]*B+A*b)/(A+B)
   low=min(low,cut.min())
  lo=z-r*i-float(low)+.00071
  return np.array([x,y,lo],float)
 if planted:
  tilt=-.212*(1.-smooth(f/.211))-.498*smooth((f-.765)/(end-.765))
  point=contact(foot,tilt)
 else:
  u=(f-end)/(2.-end)
  tilt=-.498-.216*sin(pi*u)**1.84+.286*smooth((u-.586)/.414)
  # Express the flight relative to the lower toe, then carry that
  # pivot forward early. The heel must clear the last nose while the
  # foot is still pitched, avoiding the sudden drop of a clamped IK foot.
  step_h=smooth(min(1.,u*1.237))
  point=contact(foot+2,tilt)
  point[1]-=2*p*(1.-step_h)
  point[0]+=sign*.027*sin(pi*u)**1.42
  point[2]+=2*r*(1.-smooth((u-.223)/.777))+.045*sin(pi*u)**1.74
  R=Euler((tilt,0,bank)).to_quaternion();a=q@np.array(R.to_matrix()).T
  ground=z-r*np.sum((point[1]+a[:,1:2])>edges[np.newaxis,:]+.002,axis=1)
  floor=max(ground-a[:,2])+.00094+.014*sin(pi*u)
  point[2]=max(point[2],floor)
 return V(point),Euler((tilt,0,bank)).to_quaternion()@Quaternion((1,0,0),base),f,planted

def descend(bones,soles,t,role,step):
 p,r,edges,z=step;code,x,count,interval,turn=role
 az=pi*t;center=bones['Balance'][0]
 roll=.038*sin(az-.19)
 yaw=-.061*cos(az-.173)
 root=Euler((-.031,roll,yaw)).to_quaternion()
 off=-.023*sin(az-.271)
 y=edges[0]+p*(t-.466)-.19+.007*sin(2*az-.231)
 positions=[];limits=[]
 for i,side in enumerate(['Left','Right']):
  sign=i*2-1
  hip,knee,_=bones['Femur.'+side];boot=bones['Boot.'+side][0]
  a,b=(hip-knee).length,(knee-boot).length
  lo=root@(hip-center)
  u=(hip.x-center.x)*.85
  pt,angle,phase,on=sole_target(soles[i],t,i,u,sign,step,interval)
  clearance=(pt.x-lo.x-off)**2+(pt.y-lo.y-y)**2
  limits.append(pt.z-lo.z+sqrt(max(.003,((a+b)*.995)**2-clearance)))
  positions.append((side,lo,hip,knee,boot,a,b,pt,angle,phase,on))
 # Vary the centre of gravity smoothly. Limit the leg extension on
 # the lower step before asking the two-link IK system for knee positions.
 H=.914 if code=='042003'else .87
 desired=z-r*t+H-.016*cos(az*2+.18)
 top=min(limits+[desired]);v=top-.017*math.log(sum(math.exp((top-f)/.017)for f in limits+[desired]))
 shift=V((off,y,v))
 pose={'Balance':mat_about(center,shift,root)}
 trunk=Euler((-.086+.015*sin(az*2-.42),-roll*.43,-yaw*.68+turn*.271)).to_quaternion()
 pose['Spine']=mat_about(center,shift,trunk)
 shoulder=bones['Thorax'][0]
 pose['Thorax']=pose['Spine']@mat_about(shoulder,shoulder,Euler((-.014,.013*sin(az-.7),turn*.226)).to_quaternion())
 neck=bones['Head'][0];exchange=sin(az*.336+1.15)
 head=Euler((-.193+.026*cos(az*2)+.042*exchange,.012*sin(az),turn*(.963+.706*exchange))).to_quaternion()
 pose['Head']=mat_about(neck,pose['Thorax']@neck,head)
 for side,h,hip,knee,boot,l1,l2,a,angle,f,plant in positions:
  dest=shift+h;dist=(a-dest).length
  j=gait.joints(dest,a,l1,l2)
  assert abs((dest-j).length-l1)<.002 and abs((j-a).length-l2)<.002
  pose['Femur.'+side]=mat_about(hip,dest,(knee-hip).rotation_difference(j-dest))
  pose['Tibia.'+side]=mat_about(knee,j,(boot-knee).rotation_difference(a-j))
  pose['Boot.'+side]=mat_about(boot,a,angle)
  if 'Sleeve.'+side in bones:
   sg=1 if side=='Right'else -1
   sh,elbow,_=bones['Upper arm.'+side]
   swing=sg*.132*cos(az+.246)-.069
   upper=pose['Thorax']@mat_about(sh,sh,Euler((swing,-sg*.056,-sg*.029)).to_quaternion())
   pose['Upper arm.'+side]=upper
   pose['Sleeve.'+side]=upper@mat_about(elbow,elbow,Quaternion((1,0,0),.143+.064*sin(az-.485)*sg))
 return pose,shift
def plot(s,c):
 step=profile();rigs=[]
 for actor in ROLES:
  code,x,count,interval,turn=actor
  ob,rig,bones,soles,rest=fit.specimen(code,c,'To the forum')
  rig.location.x=x
  h=rig['Course']=list((count,interval,turn));prior={};travel=[]
  footpaths=[];resolution=4
  for stamp in range(-2*resolution,(FRAMES+2)*resolution+1):
   frame=stamp/resolution
   t=count+(frame-36.)/interval
   p,shift=descend(bones,soles,t,actor,step)
   gait.key(rig,rest,bones,p,frame,prior)
   travel.append(list(shift))
   footpaths.append([list(p['Boot.'+side]@bones['Boot.'+side][0])for side in ('Left','Right')])
  gait.ease(rig,'Descending • '+code,152,False)
  for cr in gait.curves(rig):
   for pt in cr.keyframe_points:pt.interpolation='LINEAR'
  temp=np.array(footpaths)[4:-4]
  vel=np.diff(temp,axis=0)*(24*resolution)
  print('Pace',code,'peak m/s',np.abs(vel).max(axis=(0,1)).round(2).tolist(),'acceleration',np.abs(np.diff(vel,axis=0)).max(axis=(0,1)).round(2)*(24*resolution),flush=True)
  idx,side=np.unravel_index(abs(np.diff(vel,axis=0)[:,:,2]).argmax(),vel.shape[:2])
  stamp=idx+1+4-8;tt=count+(stamp/4.-36.)/interval
  print('Peak',code,'t',round(tt,3),'phase',(tt-side)%2,'v',vel[idx-3:idx+4,side,2].round(3).tolist(),flush=True)
  a=np.array(travel,dtype=float)[::resolution//2]
  print('Travel',code,'per half frame extrema ΔY and ΔZ (mm)',np.min(np.diff(a[:,1:],axis=0)*1000,0).round(2),np.max(np.diff(a[:,1:],axis=0)*1000,0).round(2),flush=True)
  ob['Walk source']=sha(D/'data/performers'/(code+'.npz'))
  rigs.append((rig,ob))
 # A separate reader for the short, high-end bench.
 code='027006';ob,rig,bones,soles,rest=fit.specimen(code,c,'Upper bench')
 z=3*step[1]
 fit.program(ob,rig,bones,soles,rest,code,.199,.011,.45)
 s.frame_set(1);fit.cushion(ob,.45);s.frame_set(36)
 raw=fit.readback(ob);rear=raw[:,1]<-.07
 lo,hi=float(raw[:,2].min()),float(raw[rear,2].min())
 assert .401<hi-lo<.48,(lo,hi)
 scale=z/(hi-lo);y,height=read(FIT)['levels'][7]
 rig.scale=V((scale,)*3);rig.rotation_euler.z=-.096
 rig.location=(32.969,y+.028,height-hi*scale+.00068)
 s.frame_set(36);s.view_layers[0].update()
 print('Upper bench',round(scale,4),round(lo,6),round(hi,6),flush=True)
 return rigs

def certify(s,trace=False):
 p,r,edges,z=profile()
 dg=bpy.context.evaluated_depsgraph_get();pairs=[]
 for actor in ROLES:
  code=actor[0];rig=s.objects['To the forum • '+code];ob=next(o for o in rig.children if o.type=='MESH')
  links=np.empty((len(ob.data.edges),2),'i')
  ob.data.edges.foreach_get('vertices',links.reshape(-1))
  pairs.append((rig,ob,links))
 record=[];ends=[];last={};skid=[];falls=[];footprint={};pelvis=[];face=[]
 for stamp in range(8,FRAMES*8+1):
  frame=stamp*.125
  s.frame_set(int(frame),subframe=frame-int(frame))
  fields=[]
  for i,(rig,ob,links)in enumerate(pairs):
   code,x,offset,interval,turn=ROLES[i];t=offset+(frame-36.)/interval
   current=ob.evaluated_get(dg);v=world(current);xv,yv,zv=v.T
   feet=v[zv<zv.min()+.593]
   height=z-r*np.searchsorted(edges,feet[:,1],side='left')
   gap=(feet[:,2]-height)*1000
   k=gap.argmin();d=gap[k]
   if d>.81:
    # Survey the actual evaluated edge segments where a shoe extends
    # beyond the lip. A corner contact may lie between mesh vertices.
    candidate=links[(zv[links[:,0]]<zv.min()+.316)|(zv[links[:,1]]<zv.min()+.316)]
    A,B=candidate.T
    for edge in edges[(edges>=feet[:,1].min())&(edges<=feet[:,1].max())]:
     mask=(yv[A]>edge)!=(yv[B]>edge)
     if not mask.any():continue
     aa,bb=A[mask],B[mask]
     q=(edge-yv[aa])/(yv[bb]-yv[aa])
     high=z-r*np.searchsorted(edges,edge,side='left')
     d=min(d,1000*((zv[aa]+q*(zv[bb]-zv[aa])).min()-high))
   if d < -1.4 or d>7.2: falls.append((frame,code,round(d,2),feet[k].round(4).tolist()))
   # The loaded shoe should not slide during its flat interval.
   for j,side in enumerate(['Left','Right']):
    phase=(t-j)%2
    if not .219<phase<.726:continue
    stepno=math.floor((t-j)/2)*2+j
    m=rig.matrix_world@rig.pose.bones['Boot.'+side].matrix
    h=np.asarray(m.translation,dtype=float)
    origin=last.setdefault((code,stepno),h)
    skid.append(1000*np.linalg.norm(h-origin))
   lo,hi=v.min(0),v.max(0)
   fields.append((lo[0],hi[0]));ends.append([frame,i,*lo,*hi,float(d)])
   if stamp%8==0:
    pelvis.append(list((rig.matrix_world@rig.pose.bones['Balance'].matrix).translation))
    if int(frame)in (1,18,36,54,72):
     face.append(dict(frame=int(frame),role=code,low=lo.round(5).tolist(),high=hi.round(5).tolist(),mm=round(float(d),4)))
  record.append([fields[0][0]-fields[1][1],fields[1][0]-(35.8549+.111),38.08-.149-fields[0][1]])
 s.frame_set(36)
 e=np.array(ends);clear=np.array(record)
 h=np.asarray(pelvis).reshape(-1,2,3)
 speed=np.diff(h,axis=0)*24
 result=dict(poses=len(e),samples=len(record),min_sole_mm=round(float(e[:,-1].min()),5),
  max_sole_mm=round(float(e[:,-1].max()),5),max_drift_mm=round(float(max(skid)),5),
  min_spacing_mm=np.round(clear.min(0)*1000,3).tolist(),bad=len(falls),
  vertical_speed_mps=np.round([speed[:,:,2].min(),speed[:,:,2].max()],4).tolist(),
  travel_m=np.round((h[-1]-h[0])[:,1:],4).tolist(),witness=face)
 print('Certify',{k:v for k,v in result.items()if k!='witness'},flush=True)
 if falls:print('Extremes',min(falls,key=lambda row:row[2]),max(falls,key=lambda row:row[2]),'start',falls[:2],flush=True)
 if trace:
  np.savez_compressed(ROOT/'ContactProof.npz',data=e,pelvis=h)
 return result
def copy_to(s):
 q=read(META)
 assert sha(CACHE)==q['sha256'] and sha(FIT)==q['lens']
 assert sha(Path(__file__))==q['solver']
 with bpy.data.libraries.load(str(CACHE),link=False)as(before,after):
  assert TITLE in before.collections
  after.collections=[TITLE]
 c=after.collections[0];s.collection.children.link(c)
 assert sum(o.type=='ARMATURE'for o in c.all_objects)==3
 s.frame_start=1;s.frame_end=FRAMES;s.render.fps=24
 s.frame_set(36);s.view_layers[0].update()
 return dict(report=sha(META),time=FRAMES,anchor=36,calibration=q['audit']['poses'])
def studio(s):
 # A temporary lighting stage, only for inspecting the fitted skins.
 from refit16 import light
 from finishes16 import solid
 from masonry16 import Pieces
 for ob in s.objects['Upper bench • 027006'].children:ob.hide_render=True
 s.render.engine='CYCLES';s.cycles.samples=5;s.cycles.use_denoising=True
 s.cycles.max_bounces=3;s.cycles.device='CPU'
 s.render.threads_mode='FIXED';s.render.threads=2
 s.render.resolution_x=566;s.render.resolution_y=472;s.render.resolution_percentage=100
 s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
 s.world=bpy.data.worlds.new('Soft box');s.world.color=(.377,.401,.445)
 light(s,'Header',(36.171,71.387,5.1),(36.97,67.31,2.982),206,3.5,2.54,(.96,.89,.83))
 light(s,'Edge',(39.05,67.46,4.94),(37.45,67.13,2.86),105,1.7,2.84,(.8,.928,1.))
 stair=Pieces(s.collection);p,r,edges,z=profile()
 for j in range(13):
  y=edges[0]+j*p
  stair.slab('Flags',35.,39.,y-p,y,.02,z-j*r,solid('Stone '+str(j),'B7AFA0'))
 stair.draw()
 lens=bpy.data.cameras.new('Camera');cam=bpy.data.objects.new('Proof',lens);s.collection.objects.link(cam);s.camera=cam
 for frame,w,num in [(1,-.01,1),(36,.16,2),(69,1.077,3)]:
  s.frame_set(frame);bpy.context.view_layer.update()
  lens.lens=64.
  target=V((36.931,67.932+(frame-36.)*.022,2.631-(frame-36.)*.011))
  cam.location=target+V((5.229*sin(w),5.229*cos(w),.16))
  cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
  s.render.filepath=str(ROOT/('Bodies%d.png'%num))
  bpy.ops.render.render(write_still=True)

def main():
 p=argparse.ArgumentParser();p.add_argument('--studio',action='store_true');p.add_argument('--observe',action='store_true');p.add_argument('--measure',action='store_true');p.add_argument('--check',action='store_true');o=p.parse_args()
 if o.measure:measure();return
 if o.studio:
  bpy.ops.wm.open_mainfile(filepath=str(CACHE),load_ui=False,use_scripts=False)
  studio(bpy.context.scene);return
 if o.check:
  bpy.ops.wm.open_mainfile(filepath=str(CACHE),load_ui=False,use_scripts=False)
  rep=read(META)
  assert sha(CACHE)==rep['sha256']and sha(Path(__file__))==rep['solver']
  assert certify(bpy.context.scene)==rep['audit']
  return
 s,c=setup();plot(s,c);a=certify(s,True)
 if o.observe:return
 assert a['bad']==0 and a['min_sole_mm']>0 and a['max_sole_mm']<1.7 and a['max_drift_mm']<.11 and min(a['min_spacing_mm'])>10
 CACHE.parent.mkdir(parents=True,exist_ok=True)
 bpy.ops.file.pack_all()
 assert 'FINISHED'in bpy.ops.wm.save_as_mainfile(filepath=str(CACHE),compress=True,relative_remap=True)
 save(META,dict(file=str(CACHE.relative_to(D)),sha256=sha(CACHE),solver=sha(Path(__file__)),lens=sha(FIT),steps=ROLES,credit=roster.CREDIT,audit=a))
if __name__=='__main__':main()
