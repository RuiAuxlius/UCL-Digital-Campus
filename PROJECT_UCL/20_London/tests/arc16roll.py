import sys,json,math,numpy as np
from scipy.optimize import least_squares as solve
from pathlib import Path
sys.path.insert(0,str(Path.cwd()/'fronts'))
import rays16 as r
a=r.stalls()
pts=np.array([x['xyz'] for x in a['markers']])
obs=np.array([x['observed']for x in a['markers']])
keep=np.array([x['in_fit']for x in a['markers']])
# Selected circle lamps. Individual bulb numbers do not correspond. Measure
# distance to nearest point of the arc, respecting screen orientation.
arc=np.array([[617,33],[665,100],[735,142],[763,161],[823,191],[862,202],[908,224],[941,229],[1013,240],[1051,244],[1091,248],[1132,249],[1178,250],[1218,251],[1268,247],[1319,246]])
X=-2.018
f=-np.array(a['basis'])[:,2]
ref=np.r_[*a['eye'],math.atan2(f[1],f[0]),math.asin(f[2]),.05,a['focal_px'],a['principal']]
def rms(p,q):return round(float(np.sqrt(np.mean(np.sum((p-q)**2,axis=1)))),1)
def lens(x,y,z,a,b,c,F,u,v):
 return np.array([x,y,z,a,b,c,F,u,v])
def row(j,u):
 return 70.665-.828*j+.0212*u*u
def go(j,mode=0):
 eye=np.r_[6.18,row(j,6.18-X),3.172+1.107-.157*(6.6-j)]
 au=np.r_[eye,ref[3],.01,.01,843,689,435,0.,0.,0.]
 sig=np.r_[.931,.073,.054,.239,.051,.019,126.,78.,51.,.18,.371,.05]
 def params(x):
  p=au+x*sig
  u=p[0]-X;p[1]=row(j,u)+x[1]*sig[1];p[2]=au[2]+x[2]*sig[2]
  return p
 def cart(p):
  # use ±8.345 m main run
  A,B,C=p[9:12]
  u=np.linspace(3.113,-8.345,200)
  v=65.228+.026*u*u+.16+A+(B-A)*(u/8.345)**2
  return np.stack([X+u,v,7.108+C+u*0],1)
 def delta(p):
  c=cart(p);v=r.project(p[:9],c)
  t=v[1:]-v[:-1];q=arc[:,None,:]-v[None,:-1,:]
  x=np.clip((q*t).sum(2)/(t*t).sum(1),0.,1.)
  k=q-x[:,:,None]*t
  nearest=np.argmin((k*k).sum(2),1)
  return k[np.arange(len(arc)),nearest]
 def loss(x):
  p=params(x);d=delta(p)
  pred=r.project(p[:9],pts)
  return np.r_[(pred-obs)[keep].ravel()/15,d.ravel()/27.,p[4]/.019,p[5]/.014,x]
 def f(x):return loss(np.r_[x,np.zeros(12-len(x))])
 n=9 if mode==0 else 12
 result=solve(f,np.zeros(n),bounds=(-2.3,2.3),loss='soft_l1',ftol=1e-11,max_nfev=320)
 p=params(np.r_[result.x,np.zeros(12-n)]);pr=r.project(p[:9],pts)
 c=cart(p)
 print(j,mode,'controls',rms(pr[keep],obs[keep]),'arc',rms(delta(p),0),'other',rms(pr[~keep],obs[~keep]),np.round(p,3).tolist(),flush=True)
 return p.tolist()
if __name__=='__main__':
 rows={str(j)+'-'+str(m):go(j,m) for j in [6.48,5.48,4.48,3.48,2.48]for m in [0]}
 p=Path('tests/arc16.json');p.write_text(json.dumps({**json.loads(p.read_text()),**rows},indent=1))

