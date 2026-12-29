"""Quiet reading in Donaldson. Register an additional library of posed scans.
This tool creates only new bpy data. A projection preflight isolates table,
chair and clothing clearances before the motion is copied into a campus.
"""
from call_sheet import *
import study_pose as sp
from study_pose import *
import json,os
from dataclasses import dataclass
@dataclass
class Reader:
 pose:str
 lean:float
 head:float
 yaw:float
 depth:float
 hip:float
 desk:float
 liftL:float=.412
 liftR:float=.423
 reach:float=.351
# Axis Y points into the desk. Measures relative to the front of the seat.
CHAIR=.474
LEDGE=.776-CHAIR
CODES={
'015032':Reader('Books',-.114,-.49,-.104,.193,.123,.317,.355,.404,.422),
'023017':Reader('Laptop',-.198,-.251,.081,.182,.147,.176,.392,.348,.389),
'027025':Reader('Notes',-.168,-.481,.474,.177,.126,.196,.394,.393,.349),
'023029':Reader('Journal',-.266,-.429,-.451,.18,.142,.227,.419,.314,.377),
'102019':Reader('Phone',-.148,-.106,-.038,.174,.129,.211),
'027006':Reader('Reflection',-.082,-.276,.392,.187,.139,.222),
'112018':Reader('Lecture',-.181,-.313,-.074,.179,.133,.234)}
def plan(code,reader):
 if code=='023029':CASES[code]=(.133,.466,.427,-.213,-.528,-.128,'rest',.148)
 x,l,r,pitch,az,roll,kind,alt=CASES[code]
 CASES[code]=(x,l,r,reader.lean,reader.yaw,reader.head,'independent',reader.hip)
def pose_for(bones,soles,code,style,t):
 ph=t*tau;q=int(code)*.319
 pose=sit(bones,soles,code,t,0.,style.depth,CHAIR)
 root=bones['Head'][0];l=sin(ph+q);look=.032*sin(ph*3+q)-.014*sin(ph*4+1.8)
 nod=.012*l+.024*cos(2.*ph+q)
 if style.pose in ('Lecture','Reflection'):look+=.186*l;nod+=.043*sin(ph+1.561)
 if style.pose=='Phone':nod*=.5;look*=.167
 pose['Head']=mat_about(root,pose['Thorax']@root,Euler((style.head+nod,-.025*l,style.yaw+look)).to_quaternion())
 for i,side in enumerate(SIDES):
  if 'Upper arm.'+side not in bones:continue
  sg=i*2-1
  x=sg*.107;dy=style.reach;dz=style.liftR if i else style.liftL
  touch=sin(ph*6+q+i)*.0023
  if style.pose=='Laptop':
   x*=.69;dy+=.009*sin(ph*3+i*2.11);dz+=touch*.81
  if style.pose=='Notes'and i:
   x=.039+.028*sin(ph*3)+.014*sin(ph*7+.785);dy+=.014*cos(ph*3+1.22);dz+=.007*cos(5*ph+q)
  elif style.pose in ('Books','Journal'):
   x+=.015*sg;dy+=.003*sin(ph*2+q)
   if i:
    u=max(0.,cos(ph+q))**5
    x-=u*.038;dy-=u*.031;dz+=u*.024
  chain(bones,pose,'Upper arm.'+side,'Sleeve.'+side,V((x,dy,dz)),V((sg*.288,-.149,-.784)),True)
 return pose
def align(ob,v):
 # Refit the small residual folds of the clothes over a flat timber seat.
 # Use a finite-difference inverse through the actual preserving-volume rig.
 x,y,z=v.T;raw=np.empty(len(v)*3,'f');ob.data.vertices.foreach_get('co',raw);raw=raw.reshape(-1,3)
 J=np.empty((len(v),3,3),'f')
 for k in range(3):
  p=raw.copy();p[:,k]+=.01
  ob.data.vertices.foreach_set('co',p.ravel());ob.data.update()
  J[:,:,k]=(readback(ob)-v)*100.
 ob.data.vertices.foreach_set('co',raw.ravel());ob.data.update()
 w=np.zeros_like(v)
 w[:,2]=(1.-smoothstep(.006,.069,y))*smoothstep(-.171,-.09,z)*(1.-smoothstep(.04,.18,z))*np.maximum(.001-z,0.)
 # There is a hard lower edge to the seat back. Compress an overcoat locally.
 w[:,1]=np.maximum(-.389-y,0.)*(1.-smoothstep(.335,.452,z))*smoothstep(-.024,.051,z)
 w[:,0]=np.minimum(.166-abs(x),0.)*np.sign(x)*(1.-smoothstep(-.391,-.318,y))*(1.-smoothstep(.314,.418,z))
 for side in SIDES:
  g=ob.vertex_groups['Boot.'+side].index
  frac=np.array([next((p.weight for p in pt.groups if p.group==g),0.)for pt in ob.data.vertices])
  under=(frac>.76)&(z<-CHAIR+.096)
  if under.sum()<7:continue
  h=float(np.quantile(z[under]+CHAIR,.077))-.002
  floor=-CHAIR+.00152
  w[:,2]+=frac*(np.maximum(z-h,floor)-z)
 if np.max(np.abs(w))>.15:print('Large alteration',ob.name,w.min(0),w.max(0))
 final=raw+np.linalg.solve(J,w[...,None])[:,:,0]
 ob.shape_key_add(name='Tailored',from_mix=False);key=ob.shape_key_add(name='Pressed fabric',from_mix=False)
 key.data.foreach_set('co',np.ascontiguousarray(final,dtype='f4').ravel());key.value=1.;ob.data.update()
 return round(float(np.max(np.abs(w))),6)
def sample(v,ref):
 x,y,z=v.T;d=ref.desk
 def lo(z):return round(float(np.min(z)),5)if len(z)else None
 def hi(z):return round(float(np.max(z)),5)if len(z)else None
 desk=(y>d-.001)&(z>LEDGE-.071)&(z<LEDGE)
 edge=(y>d+.1155)&(y<d+.173)&(z>LEDGE-.181)&(z<LEDGE-.047)
 back=(y<-.392)&(abs(x)<.214)&(z>.099)&(z<.383)
 return dict(seat=lo(z[(y<.013)&(abs(x)<.22)&(z>-.132)]),floor=lo(z)+CHAIR,table=int(desk.sum()),apron=int(edge.sum()),
  back=int(back.sum()),left=lo(z[(y>d)&(x<0)&(z>.238)]),right=lo(z[(y>d)&(x>0)&(z>.238)]),
  knee=hi(z[(y>d)&(z<.208)]),touch=hi(y[(z>LEDGE-.13)&(z<LEDGE)]))
def main():
 actors={};meta={};snap={}
 for code,profile in CODES.items():
  col=bpy.data.collections.new('Reader '+code);s.collection.children.link(col)
  plan(code,profile)
  ob,rig,bones,sole,rest=specimen(code,col,'Reader')
  period=218+(int(code)*47)%121;frames=48
  prior={}
  for j in range(frames+1):
   pose=pose_for(bones,sole,code,profile,j/frames)
   gait.key(rig,rest,bones,pose,1+j*period/frames,prior)
  gait.ease(rig,'Reading • '+code,frames)
  rig['period']=period
  s.frame_set(1);peak=align(ob,readback(ob));s.frame_set(1)
  rows=[]
  for j in range(24):
   s.frame_set(1+round(period*j/24));v=readback(ob)
   if not j:snap[code]=v.copy()
   rows.append(sample(v,profile))
  def aggregate(k,fn):
   vals=[r[k]for r in rows if r[k] is not None]
   return None if not vals else round(float(fn(vals)),4)
  r={k:aggregate(k,max if k in ('apron','table','back','knee','touch')else min)for k in rows[0]}
  print(code,peak,r,flush=True)
  actors[code]=(ob,rig,col);meta[code]=dict(**vars(profile),period=period,deformation=peak,checks=r)
 out=Path(D)/'logs'/'Readers.json'
 out.write_text(json.dumps(meta,indent=1))
 np.savez(D/'tests'/'readers.npz',**snap)
 if '--save'in sys.argv:
  assert not any(any(q['checks'][k]for k in ('table','apron','back'))for q in meta.values())
  bpy.data.batch_remove(ids=[o for o in list(s.collection.objects)])
  s.world=None;s.camera=None;s.frame_set(1)
  bpy.context.preferences.filepaths.save_version=0
  bpy.ops.wm.save_as_mainfile(filepath=str(D/'data/cast/Pages.blend'),compress=True)
  (D/'data/cast/Pages.json').write_text(out.read_text())
if __name__=='__main__':main()

