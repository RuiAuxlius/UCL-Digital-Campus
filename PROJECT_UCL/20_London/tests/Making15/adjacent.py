"""Boundary audit relative to the adjacent Malet Place module. CPU only."""
import sys
from pathlib import Path
F=Path(__file__).resolve().parents[2]/'fronts'
sys.path.insert(0,str(F))
import making15_check as m
import lane15 as lane
from street15 import world
import json,numpy as np
P=Path(__file__).resolve().parent
lane.build()
q,i,mats,labs=m.flatten()
t=m.local(world(q,lane))
info=json.loads((m.D/'logs/UCL_014.json').read_text())
p,meta=m.collect(info)
ids=[k for k in p if k in (337,338,2511,211,210)or 2440<=k<=2459]
pts={k:p[k]for k in ids}
# Check the entire external path through the lane, including foliage.
data=m.clearance(pts,t,i,labs)
print('separation',[(k,v['separation_min'])for k,v in data.items()if v['separation_min']<.63])
for k,v in data.items():
 if v['separation_min']<.339: print(k,v)
# Photographic centre rays may approach a tree before reaching the
# building. Report opaque and leafy parts separately.
rows={};V=t[:,0];A=t[:,1]-V;B=t[:,2]-V
for k,name,eye,at,mm in m.scene.cameras():
 if k not in (2440,2441,2442,2443,2449,2450):continue
 e=np.array(eye);v=np.array(at)-e
 h=np.cross(v,B);det=(h*A).sum(axis=1)
 inv=np.divide(1.,det,out=np.zeros_like(det),where=abs(det)>1.e-10)
 r=e-V;u=inv*(r*h).sum(axis=1)
 w=np.cross(r,A);b=inv*(w*v).sum(axis=1);d=inv*(B*w).sum(axis=1)
 indices=np.flatnonzero((u>=0)&(b>=0)&(u+b<=1)&(d>.0002)&(d<1.))
 if len(indices):
  j=indices[d[indices].argmin()]
  rows[k]=dict(hit=labs[i[j]],distance=round(float(np.linalg.norm(v)*d[j]),3))
print('centre hits',rows)
(P/'adjacent.json').write_text(json.dumps(dict(edge_clearance=data,centre_hit=rows,triangles=len(t)),indent=1,ensure_ascii=False)+'\n')

