from pathlib import Path
import sys,json,math
sys.path.insert(0,'fronts')
sys.path.insert(1,'tools')
from rays16 import project,matrix,DATA
from scipy.optimize import least_squares
import numpy as np
g=json.loads(DATA.read_text())['plates'][-1]
xyz=np.array([v["xyz"]for v in g['markers']])
uv=np.array([v["observed"]for v in g['markers']])
mask=np.array([v['in_fit']for v in g['markers']])
v=np.array(g['circle_probe']['observed'])
X=-2.018
u=np.linspace(2.8,-8.345,150)
ball=np.stack([X+u,65.228+.026*u*u+.16,7.108+0*u],1)
def arc(p):
 edge=project(p,ball)
 t=np.diff(edge,axis=0)
 a=v[:,None,:]-edge[None,:-1,:]
 scale=np.clip((a*t).sum(2)/(t*t).sum(1),0.,1.)
 diff=a-scale[:,:,None]*t
 return diff[np.arange(len(v)),np.argmin((diff*diff).sum(2),1)]
def physical(a):
 x,j,h,*k=a
 return np.r_[x,70.665-.828*j+.0212*(x-X)**2,2.475+.152*(j-2)+h,k]
def project0(a):
 p=physical(a);e=project(p,xyz)-uv
 return e,arc(p)
def cost(a,sw=.66):
 try:e,b=project0(a)
 except AssertionError:return np.full(9+2*(9+16),1.e5)
 return np.r_[e[mask].ravel(),b.ravel()*sw,10.*(a-np.array([4.32,3.8,1.32,-2.211,.079,.011,919.,699,468]))/[1.85,2.3,.205,.24,.084,.031,165,88,69]]
def rms(e):return ((e**2).sum(1).mean())**.5
for sw in (.02,.4,.9,1.7):
 res=least_squares(cost,[5.22,3.5,1.13,-2.191,.083,.015,837.,603.,412.],args=(sw,),bounds=([-1.147,2.05,.999,-2.511,-.19,-.14,555,420,310],[6.613,8.2,1.861,-1.8,.239,.133,1400.,967.,620.]),loss='soft_l1',f_scale=15.,max_nfev=200)
 p=physical(res.x);e,d=project0(res.x)
 print('Weight',sw,'eye',np.round(res.x[:3],3),'cam',np.round(p,3),'\n RMS',np.round([rms(e[mask]),rms(e[~mask]),rms(d)],2),np.round(np.linalg.norm(e[-2:],axis=1),1))

