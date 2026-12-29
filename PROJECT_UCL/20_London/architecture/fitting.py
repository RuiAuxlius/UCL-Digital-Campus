"""Mesh conditioning and connected-limb assignment in scan coordinates."""
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import ConvexHull
def adjacency(f,v):
 i=f.ravel();j=f[:,[1,2,0]].ravel()
 a=coo_matrix((np.ones(len(i)),(i,j)),shape=(len(v),len(v)))
 return a.tocsr()
def islands(v,f,low,high,minpoints=27):
 a=adjacency(f,v);w=np.flatnonzero((v[:,2]>low)&(v[:,2]<high))
 n,lab=connected_components(a[w,:][:,w],directed=False)
 return [w[lab==i]for i in np.argsort(-np.bincount(lab))if (lab==i).sum()>=minpoints]
def repair(v,f):
 # Collapse capture-stage remnants under a boot onto the edge of its outsole.
 # Keep vertex order and UV loops so all weights are reproducible.
 v=v.copy()
 for foot in islands(v,f,-1,.226):
  g=v[foot];w=g[(g[:,2]>.011)&(g[:,2]<.079)]
  if len(w)<5:continue
  hull=ConvexHull(w[:,:2]);poly=w[hull.vertices,:2]
  p0=poly;p1=np.roll(poly,-1,axis=0);axis=p1-p0;l=(axis**2).sum(1)
  for a in foot:
   if v[a,2]>.021:continue
   p=v[a,:2]
   if np.max(hull.equations[:,:2]@p+hull.equations[:,2])<.007:continue
   proj=np.clip(((p-p0)*axis).sum(1)/l,0,1)
   nearest=p0+proj[:,None]*axis
   gap=np.linalg.norm(p-nearest,axis=1);k=gap.argmin()
   v[a,:2]=nearest[k]+(p-nearest[k])*(.003+.005*np.tanh(7.*gap[k]))/max(.001,gap[k])
 return v
def split(v,f,sign):
 # Leg surfaces separated by a few mm in the picture can be metres apart
 # along the mesh. Use physically connected components below the hemline.
 for h in (.745,.661,.535,.344,.237):
  limbs=islands(v,f,-.01,h,90)
  if len(limbs)<2 or any(v[g,2].min()>.055 for g in limbs[:2]):continue
  for i,k in enumerate(sorted(limbs[:2],key=lambda g:np.mean(v[g,0]))):
   sign[k]=float(i)
  break
 return sign
def wristmask(code,side,v,f,candidate,position,elbow,anchor):
 # Pin the palm and cuffs before diffusing. Do not tie fingers to the
 # trousers when the arm brushes the rest surface.
 x,y,z=v.T;s=1 if side=='Right' else -1
 pos=np.array(position)
 wide=np.linalg.norm(v[:,:2]-pos[:2],axis=1)
 hub=(1.-np.clip((wide-.059)/.046,0,1))*(1.-np.clip((abs(z-pos[2])-.081)/.157,0,1))
 core=np.clip((s*(x-pos[0])+.075)/.039,0,1)*np.clip((.148-abs(y-pos[1]))/.048,0,1)
 core*=np.clip((.175-abs(z-pos[2]))/.062,0,1)
 q=np.maximum(candidate,np.maximum(hub,core))
 for ht in (min(1.106,position[2]+.23),min(1.021,position[2]+.16)):
  limbs=islands(v,f,.54,ht,60)
  for g in limbs:
   if np.min(np.linalg.norm(v[g]-pos,axis=1))<.058 and v[g,2].min()>.605:
    q[g]=1.
    for other in limbs:
     if other is g:continue
     q[other]=0.
    return q
 return q
