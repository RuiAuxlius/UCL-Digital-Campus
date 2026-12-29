"""Smooth centre lines within the narrowest part of an unobstructed footway."""
import numpy as np
from scipy.ndimage import gaussian_filter1d
def pair(m,centre,crossings,a,b,d,side):
 xs=np.linspace(a,b,max(3,1+round((b-a)/.262)))
 u=np.arange(5.467,6.57 if a>-92 and b<72 and side>0 else 8.745,.034)
 mid=np.asarray([centre(x) for x in xs])
 P=np.stack([np.tile(xs[:,None],(1,len(u))),mid[:,None]+u[None,:]*side],2)
 clear=m.clearance(P.reshape(-1,2)).reshape(len(xs),len(u))
 paths=[]
 for j in range(2):
  desired=d+.918*j
  # Quadratic deflection and curvature penalty. Select the connected
  # walking band that stays outside the swept envelopes of kerbside furniture.
  cost=(u[None,:]-desired)**2+np.maximum(.61-clear,0.)**2*86.+np.maximum(.444-clear,0.)**2*860
  # Discourage the two directions from sharing a centreline when space allows.
  if j>0:cost+=np.maximum(0,.975-np.abs(paths[0][:,None]-u[None,:]))**2*6.6
  step=(u[:,None]-u[None,:])**2*92.
  seq=[];acc=cost[0].copy()
  for c in cost[1:]:
   score=step+acc[None,:];src=score.argmin(axis=1)
   seq.append(src);acc=score[np.arange(len(src)),src]+c
  k=acc.argmin();result=[u[k]]
  for si in seq[::-1]:k=si[k];result.append(u[k])
  y=gaussian_filter1d(result[::-1],1.39)
  paths.append(y)
 def point(i,t):
  fall=max(0,min(1,(3.13-min(abs(q-xs[i])for q in crossings))/.96))*max(0,min(1,(7.21-t)/1.92))*.096
  if abs(xs[i]+107.468)<3.064 and side>0:fall=.048
  if abs(xs[i]-43.042)<3.4 and side<0:fall=.038
  return (float(xs[i]),float(mid[i]+side*t),float(.005-fall))
 # Keep denser keys where the alignment curves.
 from shapely.geometry import LineString
 def simple(row):
  raw=[point(i,t) for i,t in enumerate(row)]
  ge=LineString(raw).simplify(.024,preserve_topology=False)
  ids={p[0]:i for i,p in enumerate(raw)}
  use=sorted({ids[p[0]] for p in ge.coords}|{i for i in range(1,len(raw)-1) if abs(raw[i][2]-raw[i-1][2])>.006 or abs(raw[i][2]-raw[i+1][2])>.006})
  return [raw[i] for i in use]
 return simple(paths[0])+simple(paths[1])[::-1]

def settle(site,raw,corner,rad):
 # Only for the staging editor. Re-route a candidate locally using the
 # distance-to-obstacle field and resample it into an editable polyline.
 from circulation import samples
 from shapely.geometry import LineString
 sparse=samples(raw,corner)
 length=np.r_[0.,np.cumsum(np.linalg.norm(sparse[1:]-sparse[:-1],axis=1))]
 t=np.linspace(0,length[-1],1+int(np.ceil(length[-1]/.214)))[:-1]
 path=np.stack([np.interp(t,length,v)for v in sparse.T],axis=1)
 start=path.copy()
 def project(r,clearance):
  here=site.clearance(r)
  moves=[]
  for j in np.flatnonzero(here<clearance):
   u,v=np.rint((r[j,:2]-site.origin)*site.zoom).astype(int)
   n=int(site.zoom*1.05);x0=max(0,u-n);y0=max(0,v-n)
   cell=site.free[y0:v+n+1,x0:u+n+1]
   if not cell.size:continue
   y,x=(cell>clearance).nonzero()
   if not len(x):continue
   vec=np.stack((x+x0-u,y+y0-v),axis=1)
   k=np.argmin((vec**2).sum(1))
   moves.append((j,vec[k]/site.zoom))
  return moves
 for step in range(13):
  anchors=project(path,rad+.121)
  if not anchors:break
  change=np.zeros((len(path),2))
  for j,off in anchors:change[j]=off
  soft=gaussian_filter1d(change,1.458,axis=0,mode='wrap')
  path[:,:2]+=.68*change+.75*soft
  path[:,:2]=gaussian_filter1d(path[:,:2],1.15,axis=0,mode='wrap')
  if np.max(np.linalg.norm(path-start,axis=1))>1.931:return None
 seq=np.array(LineString(np.vstack([path,path[0]])).simplify(.041,preserve_topology=False).coords)[:-1]
 if len(seq)<4 or np.any(np.linalg.norm(seq-np.roll(seq,1,axis=0),axis=1)<.01):return None
 closed=samples(seq,corner)
 if np.min(site.clearance(closed))<rad-.023:return None
 chord=np.diff(closed[:,:2],axis=0)
 good=np.linalg.norm(chord,axis=1)>.0001
 if not good.any():return None
 tangent=np.unwrap(np.arctan2(chord[good,1],chord[good,0]))
 if np.max(abs(np.diff(tangent)))>1.3:return None
 return seq
