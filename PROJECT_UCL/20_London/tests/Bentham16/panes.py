from pathlib import Path
import numpy as np,struct,sys
f=Path('viewer/build/UCL_015/bloomsbury/scene.ucl').open('rb');f.seek(16)
for i in range(1309):
 v,t,n,flag=struct.unpack('<4I',f.read(16));f.seek(16,1)
 if i in (1305,1307,1308):
  x=np.frombuffer(f.read(16*v),'<f4').reshape((-1,4))[:,:3];f.seek(64*n,1)
  tri=np.frombuffer(f.read(4*t),'<i4').reshape((-1,3));f.seek(-(4*t)%16,1)
  labels=np.arange(v)
  for _ in range(8):
   q=np.min(labels[tri],axis=1)
   for k in range(3):np.minimum.at(labels,tri[:,k],q)
   labels[:]=labels[labels]
  desc=[]
  for j in np.unique(labels):
   pts=x[labels==j];lo=pts.min(0);hi=pts.max(0);desc.append(np.r_[lo,hi])
   if i==1305 or hi[1]-lo[1]>20 and lo[2]>4.2 and hi[2]<6:print(i,len(pts),*np.round(np.r_[lo,hi],4))
  np.save('tests/Bentham16/window'+str(i)+'.npy',np.array(desc))
 else:f.seek(16*v+64*n+(4*t+15)//16*16,1)
