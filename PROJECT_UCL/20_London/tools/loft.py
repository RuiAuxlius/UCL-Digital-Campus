"""Validate independent roof meshes, model-only previews and DSM residuals."""
from pathlib import Path
import json,sys,struct,subprocess
import numpy as np
from math import *
from PIL import Image
P=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(P/'architecture'),str(P),str(P.parent/'19_Campus'),str(P.parent/'04_Scripts')]
import geo as g, flyloft as h
from campus_api import CAMERAS
h.build()
M={**h.PALETTE,'lead':'615f61','lodgebrick':'9c7058'}
V=[];F=[];C=[];k=0
metrics=[]
for (_,group,m,o,b),(v,f,i,n)in g.DATA.items():
 p=np.frombuffer(v,'<f').reshape(-1,3);I=np.frombuffer(f,'<i')
 L=np.frombuffer(i,'<i');cnt=np.diff(np.r_[L,len(I)])
 A=[]
 for j in range(1,cnt.max()-1):
  ids=L[cnt>j+1]
  A.append(np.stack([I[ids],I[ids+j],I[ids+j+1]],1))
 a=np.concatenate(A)
 rgb=(np.frombuffer(bytes.fromhex(M[m]),dtype='u1')/255.)**2.2
 F.append(a+k);V.append(p);C.append(np.broadcast_to(rgb,(len(a),3)));k+=len(p)
 u=p.astype('f8')[a];N=np.cross(u[:,1]-u[:,0],u[:,2]-u[:,0])
 assert np.isfinite(p).all()and np.min(np.linalg.norm(N,axis=1))>1.e-9
 term=(N*u[:,0]).sum(axis=1)/6
 vol=term.sum()
 # disjoint closed elements are indexed in contiguous vertex spans
 mark=np.bincount(a.min(1),minlength=len(p)+1)-np.bincount(a.max(1),minlength=len(p)+1)
 offset=np.flatnonzero(np.cumsum(mark)==0)+1
 sub=np.add.reduceat(np.bincount(a[:,0],weights=term,minlength=len(p)),np.r_[0,offset[offset<len(p)]])
 if (sub<1e-10).any():print('Nonpositive elements',m,(sub<1e-10).sum())
 assert (sub>1.e-10).all()
 e=np.concatenate([a[:,[0,1]],a[:,[1,2]],a[:,[2,0]]]).astype('i8')
 pairs=np.sort(e[:,0]*len(p)+e[:,1])==np.sort(e[:,1]*len(p)+e[:,0])
 metrics.append(dict(batch=group,material=m,faces=len(L),triangles=len(a),cubic_m=round(vol,5),bad_edges=int((~pairs).sum())))
 if vol<0 or not pairs.all():print('Check orientation',metrics[-1])
pts,faces,col=np.concatenate(V),np.concatenate(F),np.concatenate(C)
out=P/'tests'
photo=json.loads((P/'survey'/'loft.json').read_text())['transects']
d={'samples':sum(r['cells']for r in photo.values()),'groups':metrics,'pilot':{}}
for name,z in [('street-north',24.347),('street-south',24.333),('hood',25.593),('high-north',24.402),('high-south',24.402),('plant-bank',23.095)]:
 r=photo[name]
 d['pilot'][name]=dict(architectural_level=z,delta_at_street=round(z-r['offset_from_gordon'],3),delta_at_quad=round(z-r['offset_from_quaddatum'],3))
(P/'logs'/'loft.json').write_text(json.dumps(d,indent=2))
print(d['samples'],'cells in all surveyed patches',len(pts),'vertices',len(faces),'tris')
if '--proof'in sys.argv:
 for c in [1870,1871,1873]:
  meta=CAMERAS[c];w=868;ar=2;name='Loft'+str(c);l=meta['lens']
  path=out/'loft.dat';im=out/'loft.ppm'
  p,q=np.array(meta['eye']),np.array(meta['target'])
  v=pts-q
  with open(path,'wb')as ab:
   ab.write(struct.pack('<ii',len(v),len(faces)))
   v.astype('f').tofile(ab)
   faces.astype('i').tofile(ab)
   col.astype('f').tofile(ab)
  distance=np.linalg.norm(p-q);u=(p-q)/distance
  args=(atan2(u[0],-u[1]),asin(u[2]),distance,w,ar,36*distance/l,0,8)
  subprocess.run([str(out/'measure'),str(path),str(im),*map(str,args)],check=True)
  Image.open(im).save(out/(name+'.png'))
