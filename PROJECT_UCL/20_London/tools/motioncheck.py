"""Audit envelopes on the actual 24 fps clock. Tested in metres.

A capsule rooted at each performer, a short body capsule on first-person walks
and oriented rectangles for vehicles. The camera is treated as a point with a
small lens buffer on flying/edit shots. This audit is separate from the static
Blender BVH. The optional motion dump comes from the saved F-Curves.
"""
from pathlib import Path
from collections import Counter
import numpy as np,sys,json,time
D=Path(__file__).resolve().parents[1];L=D/'logs';A=D/'architecture'
sys.path[:0]=[str(A),str(D.parent/'19_Campus'),str(D.parent/'04_Scripts')]
import circulation as walk
key=sys.argv[1]
metadata=json.loads((L/(key+'.json')).read_text())
rows=json.loads((walk.ROOT/'marks.json').read_text())['actors'] if '--marks' in sys.argv else metadata.get('actors',[])
trucks=metadata['traffic'];frames=np.load(L/(key+'_eyes.npz'))
moves=L/(key+'_motion.npz')
recorded=np.load(moves)if moves.exists()and '--marks'not in sys.argv else {}
n=max(len(frames[k])for k in frames)
ts=np.arange(n);report={'version':key,'sha256':metadata['sha256'],'recorded_curves':bool(recorded),'fps':24,'end':n,'performers':len(rows),'vehicles':len(trucks),'flags':[]}
class Body:
 def __init__(self,tag,pos,zlo,zhi,r,unit=None,ax=None):
  self.name=tag;self.p=pos;self.m0=zlo;self.m1=zhi;self.r=r;self.ax=ax;self.unit=unit
  self.lo=pos[:,:2].min(0)-r;self.hi=pos[:,:2].max(0)+r
 def hit(self,b,family):
  if np.any(self.lo>b.hi)or np.any(b.lo>self.hi):return
  k=min(len(self.p),len(b.p))
  # Singletons represent locked-off shots at frame 1. Static people persist.
  if len(self.p)==1 and self.name.startswith('P'):k=len(b.p)
  if len(b.p)==1 and b.name.startswith('P'):k=len(self.p)
  dp=b.p[:k]-self.p[:k]
  good=(dp[:,2]+b.m1>self.m0)&(dp[:,2]+b.m0<self.m1)&((dp[:,0]**2+dp[:,1]**2)<(self.r+b.r)**2)
  if not good.any():return
  if self.ax is not None:
   decal=np.abs(np.einsum('tai,ti->ta',self.ax[:k],dp[:,:2]))-self.unit
   if b.ax is not None:
    for u,v,sign in [(self,b,1),(b,self,-1)]:
     far=np.abs(np.einsum('tai,ti->ta',u.ax[:k],dp[:,:2]))
     cover=u.unit+np.abs(np.einsum('tai,tbi->tab',u.ax[:k],v.ax[:k]))@v.unit
     good&=(far<cover).all(1)
   else:good&=(np.maximum(decal,0.)**2).sum(1)<b.r**2
  if not good.any():return
  i=np.flatnonzero(good)
  for z in np.split(i,np.flatnonzero(np.diff(i)>1)+1):
   j=int(z[len(z)//2]);x=0 if len(self.p)==1 else j;y=0 if len(b.p)==1 else j
   f=dict(kind=family,a=self.name,b=b.name,first=int(z[0]+1),last=int(z[-1]+1),positions=[q.round(3).tolist()for q in (self.p[x],b.p[y])])
   report['flags'].append(f)
def bodypos(i,a):
 if 'p%d'%i in recorded:return recorded['p%d'%i].astype(float)
 if not a.get('circuit'):return walk.poses(a,[0])[0]
 _,T=walk.period(a);stamps=np.r_[np.arange(0,T,2 if a.get('surface')else 5),T];p=walk.poses(a,stamps)[0]
 return np.array([np.interp(ts%T,stamps,c)for c in p.T]).T
people=[Body('P%03d '%i+r['place'],bodypos(i,r),.08,(2.23 if walk.radius(r)>.6 else 1.834*r['scale']),walk.radius(r))for i,r in enumerate(rows)]
names=json.loads((L/(key+'_eyes.json')).read_text());routes={str(d['id']) for d in metadata['tracks'].values()}
eyes=[Body(names[k],frames[k].astype(float),-1.1 if k in routes else -.113,.1,.16)for k in frames]
def traveller(m):
 z='t%d'%m['id']
 if z in recorded:
  data=recorded[z].astype(float)
 else:
  import transport,euston
  keyframes=np.unique(np.r_[np.arange(0,1441,8),np.rint(np.array([4.1,7.7,15.21,18.41,30.734,34.964,41.72,44.68,53.03,56.13,60.,46.37])*24)])
  track=np.array([[*xyz,a]for xyz,a,roll in (transport.placement(m,f/24.)for f in keyframes)])
  data=np.array([np.interp(ts,keyframes,v)for v in track.T]).T
 a=data[:,3];x=np.cos(a);y=np.sin(a)
 dims=np.array([m['asset']['L']+.094,m['asset']['track']+.189])
 h=4.49 if m['key']=='390' else (2.422 if m['key']in ('Holborn','Euston') else 1.944)
 return Body(m['label'],data[:,:3],-.05,h,np.linalg.norm(dims),dims,np.stack([x,y,-y,x],1).reshape(-1,2,2))
fleet=[traveller(m)for m in trucks]
def bicycle(m):
 z='b%d'%m['id']
 if z in recorded:
  data=recorded[z].astype(float)
 else:
  import cyclesport as cs
  knots=cs.stamps()
  track=np.array([[*xyz,a]for xyz,a in (cs.placement(m,f/24.)for f in knots)])
  data=np.array([np.interp(ts,knots,v)for v in track.T]).T
 a=data[:,3];x=np.cos(a);y=np.sin(a)
 unit=np.array([.366,.926])
 data[:,0]-=.107*y;data[:,1]+=.107*x
 return Body(m['label'],data[:,:3],-.019,1.923,np.linalg.norm(unit),unit,np.stack([x,y,-y,x],1).reshape(-1,2,2))
cycling=metadata.get('cycles',[])
if '--velos'in sys.argv:
 import cyclesport
 cycling=cyclesport.slots()
for q in metadata.get('seated',[]):
 a=q['yaw']
 p=np.array([q['anchor']])+np.array([[-.09*np.sin(a),.09*np.cos(a),0.]])
 people.append(Body('P· '+q['node'],p,-.44,1.19,.334))
report['seated']=len(metadata.get('seated',[]))
report['bicycles']=len(cycling)
fleet.extend([bicycle(m)for m in cycling])
for j,a in enumerate(fleet):
 for b in fleet[:j]:a.hit(b,'traffic')
 for b in people:a.hit(b,'traffic • cast')
 for b in eyes:a.hit(b,'traffic • eye')
for j,a in enumerate(people):
 for b in people[:j]:a.hit(b,'cast')
 for b in eyes:a.hit(b,'cast • eye')
report['counts']=dict(Counter(q['kind']for q in report['flags']))
report['camera_samples']=sum(len(b.p)for b in eyes)
out=L/(key+('_cycles' if '--velos'in sys.argv else '_planned'if '--marks'in sys.argv else '_motion')+'.json')
out.write_text(json.dumps(report,ensure_ascii=False,indent=1))
print(report['counts'],len(people),'cast',len(eyes),'cameras',len(fleet),'vehicles',report['camera_samples'],'eye points')
for f in report['flags'][:18]:print(f['a'],f['b'],f['first'],f['last'],np.round(f['positions'],2).tolist())
