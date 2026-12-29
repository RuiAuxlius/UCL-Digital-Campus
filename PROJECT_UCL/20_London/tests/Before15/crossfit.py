from pathlib import Path
import sys,math
sys.path.insert(0,'fronts')
import lantern_fit as L
import numpy as np
from scipy.optimize import least_squares
from math import pi,sin,cos
base=L.recover()
g0=[.914,4.98,4.61,3.975,3.725,1.075,1.21,3.096,3.45]
# guess EFB reveal and engineering upper. hand reads 823x672,854x724.
left=[[-4.484,-1.708,.011],[-4.484,-1.708,3.918]]
right=[[5.009,-.009,.05],[5.009,-.009,3.422]]
corners=[[[74.,601],[65.,141]],[[774.,620],[782.,260]]]
def solve(basec0=.22,basec1=.22,rotation=.02,start=[.1,-.07,0],exif=120.,priors=True):
 cams=[base['fits'][i]['camera']for i in range(2)]
 a=g0+cams[0]+cams[1]+start
 def vectors(a):
  dx,dy,r=a[-3:];pt=L.landmarks(a[:9],3.3)
  frame=np.array([[cos(r),sin(r),0.],[-sin(r),cos(r),0],[0,0,1]])
  coords=np.array(pt)@frame+[dx,dy,0.]
  errors=[]
  for j,k in enumerate([9,16]):
   c=a[k:k+7]
   d=L.project(j,c,coords)-L.MEASURE[j]
   d[[0,5]]*=.5;d[10:12]*=.66
   rect=L.project(j,c,[left,right][j])-corners[j]
   errors.append((d,rect))
  return errors
 def cost(a):
  diff=[]
  for j,k in enumerate([9,16]):
   c=a[k:k+7]
   d,rect=vectors(a)[j];diff.extend(d.ravel())
   diff.extend((np.array(rect)/[[2.,4.],[2.8,6.]]).ravel())
   diff.extend([(c[-1]-[3330,3970][j])/[exif,500][j]*6,(c[2]-1.63)*58.,c[5]*219.])
  diff.extend([(a[0]-.92)*35,(a[3]-a[4]-.309)*24])
  diff.extend([(a[23])*(6/basec0),(a[24])*(6/basec1),a[25]*(6/rotation)])
  return diff
 res=least_squares(cost,a,loss='soft_l1',f_scale=5.,max_nfev=900);q=res.x
 mm=lambda x:np.round(x,2).tolist()
 print(mm(q[-3:]),mm(q[:2]),mm(q[9:16]),mm([q[16],q[17],q[22]]),'cost',round(res.cost))
 for j,(e,c) in enumerate(vectors(q)):
  print('photo',j,'rms',round(np.mean(np.sum(e*e,axis=1))**.5,2),'corners',mm(c),'centre pixel',mm(L.project(j,q[9+j*7:16+j*7],[[0,0,.06]])[0]))
 return q
for conf in ((.05,.05,.002),(.48,.48,.014),(.86,.76,.042),(1.,1.,.09),(2.,2.,.15)):
 solve(*conf)
