"""Find the actual visible surface at the basement edge."""
import numpy as np,struct
from pathlib import Path
D=Path(__file__).resolve().parents[2]
eye=np.array([169.298,-56.385,2.578])
target=np.array([169.184,-61.187,-.229])
f=target-eye; f=f/np.linalg.norm(f)
r=np.cross(f,[0.,0.,1.]);r/=np.linalg.norm(r);up=np.cross(r,f)
px=[(x,y)for x in (410,475,530,563,621,717)for y in (235,249,258,263,266,268,270,272,276,281,284,291)]
deltas=np.array([f+r*((x-480)*36/(960*19.6))+up*((270-y)*36/(960*19.6))for x,y in px])
lo=np.array([165.,-65.11,-3.12]);hi=np.array([173.,-56.34,2.76])
ans={p:[999]for p in px}
with (D/'viewer/build/UCL_015/bloomsbury/scene.ucl').open('rb')as fp:
 magic,n,_=struct.unpack('<8s2I',fp.read(16))
 for i in range(n):
  v,t,b,flags,red,g,bl,m=struct.unpack('<4I4f',fp.read(32))
  xyz=np.frombuffer(fp.read(16*v),'<f4').reshape((-1,4))[:,:3]
  tr=np.frombuffer(fp.read(64*b),'<f4').reshape((-1,4,4))
  ix=np.frombuffer(fp.read((4*t+15)//16*16),'<u4')[:t].reshape((-1,3))
  if b==1:
   if np.any(abs(tr[0,3,:2]-eye[:2])>50) and v<250 and max(abs(tr[0,3,:2]))<8 and np.any(abs(xyz[0,:2]-eye[:2])>30)and np.max(abs(xyz[:,:2]-xyz[0,:2]))<5: continue
  L=xyz.min(0);H=xyz.max(0);M=(L+H)/2.;R=(H-L)/2.
  midd=M@tr[:,:3,:3]+tr[:,3,:3];rad=R@abs(tr[:,:3,:3])
  for j in np.flatnonzero(((midd-rad<hi)&(midd+rad>lo)).all(1)):
   q=xyz@tr[j,:3,:3]+tr[j,3,:3]
   tri=q[ix]
   tri=tri[((tri.max(1)>lo)&(tri.min(1)<hi)).all(1)]
   if not len(tri):continue
   x,y,z=tri.transpose(1,0,2).astype(float)
   A=y-x;B=z-x;N=np.cross(A,B);P=eye-x
   w=(-N*P).sum(1);Den=deltas@N.T
   d=w[None,:]/np.where(abs(Den)<1e-10,np.inf,Den)
   vv,tt=np.where((d>0)&(d<11.6))
   if not len(vv):continue
   hit=eye+d[vv,tt,None]*deltas[vv]
   loc=hit-x[tt]
   la=(np.cross(loc,B[tt])*N[tt]).sum(1)
   lb=(np.cross(A[tt],loc)*N[tt]).sum(1)
   inside=(la>=0)&(lb>=0)&(la+lb<=(N[tt]**2).sum(1))
   for aa,bb,point in zip(vv[inside],tt[inside],hit[inside]):
    p=px[aa];delta=d[aa,bb]
    if ans[p][0]>delta:
     ans[p]=[round(float(delta),5),i,round(m),point.round(3).tolist(),tri[bb].round(4).tolist()]
for p,a in ans.items():
 if p[0]==530 or (p[1]==268):print(p,a[:4])
seen=set()
for p,a in ans.items():
 if len(a)>1 and a[1]not in seen:
  print('facet',a[1],p,a[4]);seen.add(a[1])
