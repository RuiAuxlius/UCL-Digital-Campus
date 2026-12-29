"""Check the final camera edit against the live players, cycles and fleet.

Reuse the very keys that London renders, including its 60 s wrap for cyclists.
Test every shutter sample. Bodies are conservative volumes, not skinned meshes.
Report clearances and very close centre crossings separately from collisions.
"""
from pathlib import Path
import numpy as np,sys,struct,json,hashlib
from blocking15 import D,J
L=D/'logs';SRC=D/'viewer/build/UCL_015/bloomsbury';STAGE=D/'tmp/films/Passage/cameras'
sys.path[:0]=[str(D/'architecture'),str(D.parent/'19_Campus'),str(D.parent/'04_Scripts')]
import circulation
def read(file,fmt):
 s=struct.Struct('<'+fmt)
 return s.unpack(file.read(s.size))
def keyframes(f,n,w):
 k=np.fromfile(f,'<f4',n*w).reshape(n,w).astype(float)
 assert (np.diff(k[:,0])>0).all() and np.isfinite(k).all()
 return k
def actors():
 m=J.load(L/(SRC.parent.name+'.json'))
 with (SRC/'traffic3_bikes.ucl').open('rb')as f:
  magic,n,loop=read(f,'8s2I');assert magic==b'UCLBKE03'
  bikes=[]
  for i in range(n):
   n,model,code,_=read(f,'4I');keys=keyframes(f,n,10);keys[:,0]-=1
   bikes.append((keys,loop))
  assert not f.read(1)
 with (SRC/'players3.ucl').open('rb')as f:
  magic,_,_,_,actors,size,_,_=read(f,'8s6I32s')
  f.seek(size,1);bicycle=0;counts=[0]*4
  for i in range(actors):
   model,mode,n,wrap,r,g,b,scale,*_=read(f,'4I8f')
   k=keyframes(f,n,5)
   counts[mode]+=1
   if mode==3:
    yield 'cycle '+str(bicycle),k,0,-.02,1.93,(.366,.926),bikes[bicycle]
    bicycle+=1
   elif mode==2:yield 'reader '+str(i),k,0,-.46,1.2,.334,None
   else:
    a=m['actors'][i];radius=circulation.radius(a)
    yield f'P{i:03d} '+a['place'],k,wrap,.06,(2.23 if radius>.6 else 1.84*scale),radius,None
  assert bicycle==len(bikes) and sum(counts[:2])==len(m['actors']) and not f.read(1)
 with (SRC/'traffic3.ucl').open('rb')as f:
  magic,models,tints,routes,_,clock,version=read(f,'8s6I')
  assert magic==b'UCLTRF03' and routes==len(m['traffic'])
  f.seek(tints*48+clock*32,1)
  for i in range(models):
   name,v,solid,glass,*_=read(f,'64s4I4f');f.seek(v*16+(solid+glass)*4,1)
  labels={z['id']:z for z in m['traffic']}
  for i in range(routes):
   model,code,lane,n,*_=read(f,'4I8f')
   k=keyframes(f,n,8);k[:,0]-=1
   a=labels[code]
   height=4.49 if a['key']=='390' else (2.422 if a['key']in ('Holborn','Euston')else 1.944)
   yield a['label'],k,k[-1,0],-.05,height,(a['asset']['L']+.094,a['asset']['track']+.189),None
  assert not f.read(1)
def interp(t,k,wrap):
 if wrap:t=t%wrap
 if len(k)==1:return np.broadcast_to(k[0,1:5],(len(t),4))
 j=np.searchsorted(k[:,0],t,side='right').clip(1,len(k)-1)
 a,b=k[j-1,:5],k[j,:5]
 w=np.clip((t-a[:,0])/(b[:,0]-a[:,0]),0,1)
 far=np.max(np.abs(a[:,1:3]-b[:,1:3]),axis=1)>100.
 w[far]=(w[far]>.5)
 return a[:,1:]+(b[:,1:]-a[:,1:])*w[:,None]
def positions(row):
 raw=np.fromfile(STAGE/row['file'],'<f4').reshape(-1,36)
 assert row['sha256']==J.sha(STAGE/row['file']) and len(raw)==row['end']
 pose=J.triad(raw);n=row['taps'];h=row['shutter']
 dt=np.array([(-1 if i%2==0 else 1)*(i//2+.5)*h/n for i in range(n)])
 f=np.arange(len(pose))
 t=(f[:,None]+dt).reshape(-1)
 v=np.stack([np.interp(t,f,q) for q in pose[:,:3].T],1)
 a,b=[np.interp(t,f,q) for q in np.unwrap(pose[:,3:5],axis=0).T]
 d=np.stack([np.sin(a)*np.cos(b),np.cos(a)*np.cos(b),np.sin(b)],1)
 return np.maximum(0.,row['seconds']*24+t),v,d
def test(row,cast):
 t,p,forward=positions(row);n=row['taps']
 nearest=99;contact=[];crossing=[]
 for name,k,period,z0,z1,r,cycle in cast:
  radius=np.linalg.norm(r)
  keys=k if cycle is None else np.vstack((k[:,:3],cycle[0][:,:3]))
  if (p[:,:2].max(axis=0)+4+radius<keys[:,1:3].min(axis=0)).any() or (p[:,:2].min(axis=0)-4-radius>keys[:,1:3].max(axis=0)).any():continue
  v=interp(t,k,period)
  if cycle is not None:
   late=t>1440
   v[late]=interp(t[late],*cycle)
  dp=p-v[:,:3]
  above=np.maximum.reduce([dp[:,2]-z1,z0-dp[:,2],np.zeros(len(t))])
  if isinstance(r,tuple):
   c=np.cos(v[:,3]);s=np.sin(v[:,3])
   u=np.stack([dp[:,0]*c+dp[:,1]*s,dp[:,1]*c-dp[:,0]*s-(.107 if cycle else 0.)],1)
   margin=np.linalg.norm(np.maximum(0.,np.abs(u)-r),axis=1)
  else:margin=np.maximum(0.,np.linalg.norm(dp[:,:2],axis=1)-r)
  d=np.hypot(margin,above);j=np.argmin(d)
  if d[j]<nearest:nearest=d[j];who=name;idx=j//n
  if d[j]<.129:contact.append([name,int(j//n)+1,round(float(d[j]),4)])
  # A person less than 1.4 m away and directly under the lens can be
  # distracting even if physically clear. Keep this as a review list.
  if not isinstance(r,tuple):
   u=np.clip(-np.einsum('ij,ij->i',dp,forward),0,1.4)
   off=dp+u[:,None]*forward
   blocked=(off[:,2]>z0)&(off[:,2]<z1)&(np.linalg.norm(off[:,:2],axis=1)<r+.07)&(u>.01)
   if blocked.any():
    j=np.flatnonzero(blocked)
    crossing.append([name,int(j.min()//n)+1,int(j.max()//n)+1])
 return dict(shot=row['shot'],samples=len(t),metres=round(float(nearest),4),closest=who if nearest<99 else None,
  frame=int(idx+1) if nearest<99 else None,contact=contact,foreground=crossing)
def opening_margin(edit):
 # Conservatively wrap the timber, iron straps and projecting bosses. Apply
 # exactly the render-thread transform; the complete open pose is also in
 # the static building collision survey. Times include the sub-frame shutter.
 import math
 sys.path.insert(0,str(D/'tools'))
 from leaf_motion15 import opening,angle
 t,p,_=positions(next(row for row in edit if row['shot']in (5203,5303)))
 margins=[]
 for sign in (1,-1):
  q=np.array([angle(sign,opening(float(x)/24.)) for x in t])
  x,y=p[:,0]-(74.970-sign*.708),p[:,1]+64.92
  a=sign*(np.cos(q)*x+np.sin(q)*y);b=-np.sin(q)*x+np.cos(q)*y
  margin=np.hypot(np.maximum(0.,np.abs(a-.349)-.369),np.maximum(0.,np.abs(b)-.127))
  margins.append(dict(sign=sign,metres=round(float(margin.min()),5),seconds=round(float(t[margin.argmin()]/24),5)))
  assert margin.min()>.28
 return margins
def iron_margin(edit,cast):
 from leaf_motion15 import iron_phase,swing
 t,p,_=positions(edit[-1])
 assert edit[-1]['iron']==-3 and t[-1]/24.>94.51
 margins=[]
 for sign,x,y in [(-1,236.829793,-8.71356),(1,236.322991,-5.257976)]:
  q=3.30496924236-sign*.025+np.array([swing(sign,iron_phase(float(v)/24.)) for v in t])
  best=99.
  # Camera and all players, including repeated trajectories at the campus clock.
  for k in [None,*cast]:
   if k is None:v=p;radius=0.;name='lens'
   else:
    name,keys,wrap,z0,z1,r,cycle=k
    v=interp(t,*(cycle or (keys,wrap)));radius=np.linalg.norm(r)
   dx,dy=v[:,0]-x,v[:,1]-y
   a=np.cos(q)*dx+np.sin(q)*dy;b=-np.sin(q)*dx+np.cos(q)*dy
   d=np.hypot(np.maximum(0.,np.abs(a-.861)-.927),np.maximum(0.,np.abs(b)-.158))-radius
   if d.min()<best:best=d.min();obj=name
  margins.append(dict(sign=sign,metres=round(float(best),5),object=obj))
  assert best>.13,margins[-1]
 return margins
def verify():
 global STAGE
 tall='--portrait'in sys.argv
 if tall:STAGE=D/'tmp/films/Refrain/cameras'
 cast=list(actors());edit=J.load(STAGE/'edit.json');result=[test(row,cast) for row in edit]
 issues=[row for row in result if row['contact'] or row['foreground']]
 print(len(cast),'moving or static bodies',len(result),'cuts',sum(r['samples']for r in result),'samples')
 for r in issues:print(r)
 print('Minimum',min(result,key=lambda x:x['metres']))
 stamp=dict(scene=J.load(SRC/'inside.json')['sha256'],edit=J.sha(STAGE/'edit.json'),bodies=len(cast),cuts=result,leaves=opening_margin(edit),iron=iron_margin(edit,cast))
 J.save(L/('RefrainClearance.json' if tall else 'Clearance15.json'),stamp)
 print('Gate clearances',stamp['leaves'],stamp['iron'])
 assert not any(r['contact'] or r['foreground'] for r in result)
if __name__=='__main__':verify()
