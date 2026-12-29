"""Seated students and cycle couriers. Bodies are Digital Reality Lab scans (CC BY).
Pose design uses original knee and shoulder lengths and solves the new targets in
metres. Rest pose is retained along with an editable action for each subject.
"""
from math import *
from mathutils import Quaternion,Matrix,Euler,Vector as V
import bpy,numpy as np
import gait,roster
from gait import mat_about,curves,smoothstep
EXTRA={
 '027006':((14,79,834),(-88,107,463),(-151,14,90),(121,46,461),(61,25,90)),
 '028021':((2,-96,844),(-67,-34,458),(-68,-28,93),(71,1,469),(58,-33,91)),
 '040023':((2,-103,950),(-132,-107,519),(-208,-114,89),(143,-107,518),(192,-125,91)),
 '102022':((23,-133,871),(-146,-47,468),(-242,-24,82),(99,-111,464),(61,-146,87)),
 '015009':((17,-78,867),(-87,-131,473),(-47,-105,91),(165,-33,474),(197,-71,90))}
# Draw the arms naturally out of a neutral stance. Parameters address the
# two elbows and sleeves separately so a wrist can rest against the knee.
CASES={
 # spread, ankle y positions, bend, head turn, tilt, sleeve mode, seated height
 '015032':(.119, .437,.417,-.184,.812,-.087,'together',.124),
 '027006':(.128,.407,.441,-.138,-.754,-.04,'folded',.141),
 '102019':(.127,.409,.442,-.184,-.053,-.103,'message',.118),
 '040023':(.151,.452,.47,-.177,.498,-.117,'folded',.156),
 '028021':(.092,.452,.404,-.125,.104,.023,'message',.125),
 '102022':(.122,.421,.438,.051,.178,.111,'picture',.125),
 '023017':(.161,.41,.466,-.294,.33,-.049,'rest',.124),
 '112018':(.138,.44,.426,-.155,-.539,-.152,'pockets',.122),
 '027025':(.123,.418,.398,-.171,.468,-.117,'rest',.12)}
SIDES=('Left','Right')
def specimen(code,col,tag):
 gait.LANDMARKS.update(EXTRA)
 ob=roster.raw(code,col)
 v,f,t=roster.load(code);v[:,2]-=v[:,2].min()
 bones=gait.skel(code,v);rig=gait.bind(ob,col,bones)
 w=gait.weight(v,f,bones,code)
 gait.attach(ob,w,bones)
 rig['study']=ob['study']=code;rig['source']=roster.CREDIT
 rig.name=tag+' • '+code;rig.hide_render=True
 rest={k:rig.data.bones[k].matrix_local.copy()for k in bones}
 return ob,rig,bones,gait.get_sole(v,w,bones,code),rest
def chain(bones,pose,a,b,end,bias=V((0.,1.,0.)),clamp=False):
 p,q,parent=bones[a];r=bones[b][1]
 h=pose[parent]@p
 l1=(p-q).length;l2=(q-r).length
 ray=end-h;n=ray.normalized()
 d=max(abs(l1-l2)+.0001,min(l1+l2-.0001,ray.length))
 if clamp:end=h+n*d
 z=(l1*l1-l2*l2+d*d)/(2*d)
 u=(bias-n.dot(bias)*n).normalized()
 j=h+n*z+u*sqrt(max(.00001,l1*l1-z*z))
 pose[a]=mat_about(p,h,(q-p).rotation_difference(j-h))
 pose[b]=mat_about(q,j,(r-q).rotation_difference(end-j))
 return j,end
def hinge(bones,pose,ankles,side,i,to,tilt=0.,spread=0.,bank=0.):
 sg=2*i-1
 h=pose['Balance']@bones['Femur.'+side][0]
 ankle,base,shoe,heel=ankles[i]
 q=Euler((base+tilt,bank,spread)).to_quaternion()
 if len(to)==2:
  pitch=min(float(v[2]*cos(tilt)+v[1]*sin(tilt))for v in shoe)
  goal=V((*to,-.33-pitch+.0022))
 else:goal=V(to)
 knee,_=chain(bones,pose,'Femur.'+side,'Tibia.'+side,goal,V((sg*.136,1.,.272)))
 pose['Boot.'+side]=mat_about(ankle,goal,q)
 return knee
def sit(bones,ankles,code,f,raise_by=0.,deep=.087,step=.33):
 a=tau*f;x,l,r,pitch,az,roll,kind,alt=CASES[code]
 j=int(code)%100;ph=a+j*1.613
 pelvis=bones['Balance'][0]
 origin=V((0,-deep,alt+raise_by))
 shape=Quaternion((1,0,0),.168)
 pose={'Balance':mat_about(pelvis,origin,shape)}
 stretch=.008*sin(2*a-.655)+.0115*sin(4*a)
 ribs=Euler((pitch+stretch,.026*sin(ph),az*.134+.028*sin(a))).to_quaternion()
 pose['Spine']=mat_about(pelvis,origin,ribs)
 pose['Thorax']=pose['Spine']@mat_about(bones['Thorax'][0],bones['Thorax'][0],Euler((pitch*.294,.01*cos(ph),az*.068)).to_quaternion())
 neck=bones['Head'][0]
 look=sin(a+.69)*.106-.042*cos(2*a)+.047*sin(3*a)
 if kind in ('picture','message'):look*=.17
 pose['Head']=mat_about(neck,pose['Thorax']@neck,Euler((roll+stretch*1.321,.012*sin(ph*2)-az*.124,az+look)).to_quaternion())
 for i,side in enumerate(SIDES):
  sg=2*i-1
  ankleY=(l if not i else r) - (.205 if step>.40 else 0.)
  x1=sg*x
  if code=='102022':x1+=.057
  if code=='028021':x1-=.049
  knee=hinge(bones,pose,ankles,side,i,(x1,ankleY,.0022-step+ankles[i][3]),spread=-sg*.108)
  if kind not in ('together','rest'):continue
  target=knee+V((sg*.006,.076,.032))
  if kind=='together':
   target=V((sg*.037,.348,knee.z+.123+sg*.023))
   if step>.4:target=V((sg*.044,.183,knee.z+.124+sg*.016))
  if code=='027025'and i:target=V((.26,.152,.494+.021*sin(ph)))
  if 'Upper arm.'+side in bones:
   chain(bones,pose,'Upper arm.'+side,'Sleeve.'+side,target,V((sg*.21,-.282,-.681)),True)
 return pose
def program(ob,rig,bones,soles,rest,code,depth=.087,rise=0.,step=.33):
 period=260+int(code)%67
 prior={}
 for j in range(33):
  pose=sit(bones,soles,code,j/32,rise,depth,step)
  gait.key(rig,rest,bones,pose,1+j*period/32,prior)
 gait.ease(rig,'Study break • '+code,32)
 rig['period']=period
 return period
def readback(ob):
 dg=bpy.context.evaluated_depsgraph_get()
 me=ob.evaluated_get(dg).data
 v=np.empty(len(me.vertices)*3,'f4')
 me.vertices.foreach_get('co',v)
 return v.reshape(-1,3)
def interference(v,d=.28,h=.165):
 x,y,z=v.T
 layer=np.floor((-y+1.e-4)/d) if h<.4 else np.where(y<.003,0,-1)
 gap=z-h*layer
 t=(layer==0)&(abs(x)<.26);shoe=(layer==(-2 if h<.4 else -1))&(z<-.245)
 return [round(float(v),5)for v in [min(gap),min(gap[t]),np.quantile(gap[t],.028),min(gap[shoe])if shoe.any()else 1.]],v[gap.argmin()].round(3).tolist(),int((gap<-.004).sum())

def cushion(ob,rise=.33):
 """Invert skin rotation per vertex for a small seat-compression shape key.
 The result remains editable. Correct only the bottom of the trousers and
 soles in contact with stone. All rotations remain bone driven.
 """
 v=readback(ob)
 n=len(v)
 raw=np.empty((n,3),'f4')
 ob.data.vertices.foreach_get('co',raw.ravel())
 J=np.zeros((n,3,3),'f4')
 for k in range(3):
  p=raw.copy();p[:,k]+=.01
  ob.data.vertices.foreach_set('co',p.ravel());ob.data.update()
  J[:,:,k]=(readback(ob)-v)*100.
 ob.data.vertices.foreach_set('co',raw.ravel());ob.data.update()
 # Support the fabric where the two sit bones meet the stone, and form
 # the imprint of the nosing under the upper thigh.
 x,y,z=v.T
 w=np.zeros_like(z)
 bottom=(abs(x)<.237)&(y>-.352)&(y<.015)&(z>-.148)
 support=np.quantile(z[bottom],.021)
 roll=np.maximum(-.018,np.minimum(.029,support*.37))
 weight=(1.-smoothstep(.05,.247,z))*(1.-smoothstep(.047,.097,y))*smoothstep(-.167,-.087,z)
 skin=z-weight*roll
 floor=0.
 if rise>.4:
  # The centre of the chair is hollow and the folded lip curves up
  # around the front rod. Measure the underside of the trousers against it.
  floor=np.interp(y,[-.445,-.394,-.35,-.297,-.155,-.096,-.062,-.008,.019,.028,.036,.092],[.136,.039,.008,-.008,-.005,.001,.008,.015,.018,.016,.003,-.116])
  floor+=np.minimum(.007,.0068*(x/.22)**2)
  floor+=.0116*np.exp(-((y-.024)/.046)**2)
  floor=np.maximum(floor,np.interp(y,[-.035,.024,.045,.066,.122],[.006,.024,.017,.003,-.136]))
  weight=(1.-smoothstep(.053,.225,z))*(1.-smoothstep(.058,.111,y))*smoothstep(-.168,-.077,z)
 goal=floor+.0015+.0058*np.logaddexp(0.,(skin-floor-.0022)/.0058)
 w+=(goal-z)*weight
 # An outsole can have a small lump of photogrammetry at the studio floor.
 # Use the 8th percentile instead of connecting the heel with a single point.
 for i,side in enumerate(SIDES):
  g=ob.vertex_groups['Boot.'+side].index
  frac=np.array([next((p.weight for p in pt.groups if p.group==g),0.)for pt in ob.data.vertices])
  under=(frac>.80)&(z<-rise+.096)
  if under.sum()<4:continue
  diff=float(np.quantile(z[under]+rise,.094))-.0022
  contact=-rise+.00147+.0016*np.logaddexp(0.,(z-diff+rise-.002)/.0016)
  w+=frac*(contact-z)
 lateral=np.zeros(n)
 if rise>.4:
  edge=smoothstep(.135,.241,abs(x))*(1.-smoothstep(.19,.271,z))*smoothstep(-.041,.024,z)
  lateral=np.sign(x)*np.minimum(0.,.227-abs(x))*edge
 d=np.stack((lateral,np.zeros(n),w),1)
 final=raw+np.linalg.solve(J,d[...,None])[:,:,0]
 assert np.max(abs(final-raw))<.137,(ob.name,v[np.argmax(abs(w))],w.min(),w.max())
 ob.shape_key_add(name='Tailored')
 key=ob.shape_key_add(name='Pressure • seat and sole',from_mix=False)
 key.data.foreach_set('co',np.ascontiguousarray(final,dtype='f4').ravel())
 key.value=1.
 ob.data.update()
 return round(float(w.min()),5),round(float(w.max()),5)

