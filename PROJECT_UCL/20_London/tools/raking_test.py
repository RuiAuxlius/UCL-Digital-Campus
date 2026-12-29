"""Non-Blender tests for watertight courses and header lights."""
from pathlib import Path
import sys
D=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(D/'architecture'),str(D.parent/'04_Scripts'),str(D.parent/'19_Campus'),str(D)]
import ashlar,raking as r,geo as g,portico,stonework,campus_api as api
import numpy as np
from collections import Counter
import json
def execute():
 api.begin([ashlar,stonework,r])
 portico.mesh=g.mesh;portico.label=g.label
 portico.stairs(False)
 portico.entablature(False)
 api.finish()
 stonework.build();r.build()
 return g.DATA
def mesh(data):
 for (p,group,m,s,b),(xyz,ids,faces,name)in data.items():
  xyz=np.frombuffer(xyz,np.float32).reshape(-1,3)
  ids=np.frombuffer(ids,np.int32)
  faces=np.frombuffer(faces,np.int32)
  yield (p,group,m,s,b),xyz,ids,faces,name
def validate(data):
 area=0;size=0;bundles=0;keys=[];overlaps=[]
 for key,v,ids,starts,n in mesh(data):
  if key not in r.LIME:continue
  assert len(r.LIME[key])==len(v)and len(v)%88==0
  assert len(v)>0 and not np.any(~np.isfinite(v))
  assert (v[0]-r.FIRST[key]).dot(v[0]-r.FIRST[key])<1.e-8
  assert ids.max()<len(v)and ids.min()==0
  reverse=Counter()
  for a,b in zip(starts,np.r_[starts[1:],len(ids)]):
   row=ids[a:b].tolist()
   assert len(set(row))==len(row),(key,row)
   reverse.update(zip(row,row[1:]+row[:1]))
  for (a,b),cnt in reverse.items():assert cnt==1 and reverse[b,a]==1,(a,b,key)
  # Signed volume with each solid recentered independently.
  co=v.astype('d').reshape(-1,88,3)
  centers=co.mean(axis=1)
  w=(co-centers[:,None,:]).reshape(-1,3)
  cut=ids[np.r_[1:len(ids),0]].copy()
  cut[np.r_[starts[1:]-1,len(ids)-1]]=ids[starts]
  tr=np.cross(w[ids],w[cut])
  faces=.5*np.add.reduceat(tr,starts,axis=0)
  assert np.min(np.linalg.norm(faces,axis=1))>5.e-8
  signed=np.bincount(ids[starts]//88,np.sum(faces*w[ids[starts]],1))/3.
  vbox=np.ptp(co,axis=1).prod(axis=1)
  assert np.all((signed>vbox*.974)&(signed<=vbox*1.0001)),(n,np.round(signed/vbox,4))
  area+=np.linalg.norm(faces,axis=1).sum()
  bundles+=1
  size+=len(v)//88
  keys.append((key[2],len(v),tuple(v[0].tolist())))
  # Test every exposed board. We need a genuine opening above the glazed well.
 assert len(keys)==len(set(keys))
 roofs=[]
 for key,v,ids,starts,n in mesh(data):
  if not key[1].endswith('/ Patent glazing') or key[2]not in ('leadedWhite','prismDust'):continue
  if key[2]=='prismDust':v=v[6:] # Two triangular end lights
  x,y,z=v.T
  roofs.append(dict(name=key[1],centre=np.round(v.mean(axis=0).astype('d'),3).tolist(),z_span=[float(z.min()),float(z.max())],panes=len(z)//8))
 assert sum(q['panes'] for q in roofs)==36,roofs
 # Vertical probes between the copper ribs, at the centre of each bay.
 seen={}
 for s in [-1,1]:
  for j in range(9):
   x=s*(7.264+(12.786-7.264)*(j+.5)/9.)
   y=-3.457
   hits=[];blockers=[]
   for key,v,ids,starts,n in mesh(data):
    if key[0]:continue
    xy=v[ids,:2]
    lo=np.minimum.reduceat(xy,starts,axis=0);hi=np.maximum.reduceat(xy,starts,axis=0)
    z=np.maximum.reduceat(v[ids,2],starts)
    inside=np.flatnonzero((lo[:,0]<x)&(hi[:,0]>x)&(lo[:,1]<y)&(hi[:,1]>y)&(z>3.819))
    for i in inside:
     row=ids[starts[i]:starts[i+1] if i+1<len(starts)else len(ids)]
     a=v[row,:2];b=np.roll(a,-1,axis=0)
     d=(a[:,1]>y)!=(b[:,1]>y)
     if np.count_nonzero(a[d,0]+(b[d,0]-a[d,0])*(y-a[d,1])/(b[d,1]-a[d,1])>x)%2==0:continue
     if key[2]in ('leadedWhite','prismDust'):hits.append(n)
     elif 'Wilkins / 11'not in key[1]:blockers.append((n,key[1],float(z[i])))
   assert hits and not blockers,(s,j,hits,blockers)
   seen[str((s,j))]=True
 out=dict(rays=len(seen),rebuilt_stones=int(size),attribute_batches=bundles,closed=True,area_total_m2=round(float(area),4),glazing=roofs,
       source_faces=sum(len(row[2])for row in data.values()),openings=2)
 print(out)
 (D/'logs/raking_verify.json').write_text(json.dumps(out,indent=2,ensure_ascii=False))
if __name__=='__main__':validate(execute())
