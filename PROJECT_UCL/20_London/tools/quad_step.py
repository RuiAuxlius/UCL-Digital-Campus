"""Relocate one standing figure clear of the summer garden and umbrella clearance."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
from scipy.spatial import cKDTree
D=Path(__file__).resolve().parents[1]
r=D/'data/cast/marks.json';data=json.loads(r.read_text())
old=data['actors'][26]['stand']
assert data['actors'][26]['role']=='042010'
key='Rain21';p=np.load(D/'logs'/f'{key}_flow_quad.npz')
X,Y,_,_,z,t=p['m'];ij=np.stack(np.where(p['occ']),axis=-1)
src=np.array([-25.521,-7.479,.00253,-1.62])
x,y=np.meshgrid(np.r_[np.arange(-32.99,-29.29,.046),np.arange(-24.,-15.2,.046)],np.arange(-14.,-3.,.055))
n=np.column_stack([x.ravel(),y.ravel()])
wall=ij[:,::-1]/t+[X,Y]
mask=np.max(abs(wall-src[:2]),axis=1)<12.
clear=cKDTree(wall[mask]).query(n)[0]
f=np.load(D/'logs'/f'{key}_motion.npz')
xy=np.vstack([f[k][:,:2]for k in f.files if k!='p26'])
moving=cKDTree(xy[np.max(abs(xy-src[:2]),axis=1)<12.]).query(n)[0]
cf=np.load(D/'logs'/f'{key}_eyes.npz')
eyes=np.vstack([cf[k][:,:2]for k in cf.files if cf[k].ndim>1])
opt=cKDTree(eyes[np.max(abs(eyes-src[:2]),axis=1)<12.]).query(n)[0]
idx=np.argmin(np.linalg.norm(n-src[:2],axis=1)+np.maximum(1.15-np.minimum.reduce([clear,moving,opt]),0)*8.)
print(n[idx],clear[idx],moving[idx],opt[idx])
assert min(clear[idx],moving[idx],opt[idx])>.86
new=[*n[idx].round(4).tolist(),.00253,-1.62]
if '--apply'in sys.argv and old!=new:
 assert old==src.tolist()
 data['adjustments']=data.get('adjustments',[])+[dict(study=key,id=26,previous=old,revision=new,obstacle_m=clear[idx],
 closest_trajectory=moving[idx],closest_camera=opt[idx],reason='New west edge of low meadow, North 1')]
 data['actors'][26]['stand']=new
 temp=r.with_suffix('.stage');temp.write_text(json.dumps(data,ensure_ascii=False,indent=1));temp.replace(r)

