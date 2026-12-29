"""Arc-length walking circuits with continuous tangents, in metres at 24 fps.
Performed motion is shared between the planner, Blender build and proximity audit.
"""
import numpy as np,math,json
from math import pi,tau
from pathlib import Path
from scipy.interpolate import CubicSpline
D=Path(__file__).resolve().parents[1]
ROOT=D/'data'/'cast'
library=json.loads((ROOT/'Rehearsal.json').read_text())
def samples(raw,corner=.81):
 # Local quadratic bends with straight mid-runs. Keeping all samples in
 # the joining triangle avoids unbounded control-point overshoot.
 poly=np.array(raw,'f8')
 dst=[]
 for i,p in enumerate(poly):
  x=poly[i-1]-p;y=poly[(i+1)%len(poly)]-p
  a=np.linalg.norm(x);b=np.linalg.norm(y)
  k=min(corner,.458*a,.458*b);u=p+x*k/a;v=p+y*k/b
  if dst:
   n=max(1,int(math.ceil(np.linalg.norm(u-dst[-1])/.18)))
   dst.extend(np.linspace(dst[-1],u,n+1)[1:])
  for r in np.linspace(0,1,12)[1 if dst else 0:]:
   dst.append((1.-r)**2*u+2.*r*(1-r)*p+r*r*v)
 d=math.ceil(np.linalg.norm(dst[0]-dst[-1])/.18)
 dst.extend(np.linspace(dst[-1],dst[0],d+1)[1:])
 result=np.array(dst)
 return result
def circumference(row):
 dst=samples(row['circuit'],row.get('curve',.934))
 l=np.r_[0,np.cumsum(np.linalg.norm(dst[1:]-dst[:-1],axis=1))]
 return dst,l
def period(row):
 if not row.get('circuit'):return 0.,0
 dst,l=circumference(row)
 return l[-1],int(round(l[-1]*24/row['speed']))
def poses(row,frame):
 # frame origin 0 corresponds to Blender frame 1
 f=np.atleast_1d(frame)
 if not row.get('circuit'):
  return np.tile(np.array(row['stand'][:3]),(len(f),1)),np.full(len(f),row['stand'][3])
 dst,l=circumference(row)
 time=max(1.,round(l[-1]*24/row['speed']))
 dist=(f/time+row.get('phase',0))%1.*l[-1]
 def sample(t):
  return np.stack([np.interp(t%l[-1],l,x)for x in dst.T],axis=1)
 pos=sample(dist)
 if row.get('surface'):
  a=np.array(row['surface'])
  pos[:,2]=np.interp(dist/l[-1],a[:,0],a[:,1],period=1.)
 diff=sample(dist+.194)-sample(dist-.127)
 yaw=np.unwrap(np.arctan2(-diff[:,0],diff[:,1]))
 return pos,yaw
def strideperiod(row):
 if not row.get('circuit'):return float(library[row['role']]['period'])
 L,T=period(row)
 return library[row['role']]['stride']*row.get('scale',1.)*T/L
def radius(row):
 if row['role']in ('028016','042010'):return .787
 return .42 if row['role']in ('023029','015032')else .342
def timings(row,frames):
 return poses(row,np.arange(frames))[0]
