import numpy as np,sys,math,json
sys.path.insert(0,'fronts')
import lantern_fit as f
from scipy.optimize import least_squares
from math import cos,sin
a=json.load(open('fronts/lantern_fit.json'));dim=list(a['elevation_m'].values())[:9]
ori=[*dim,*a['fits'][0]['camera'],*a['fits'][1]['camera'],.87,-1.22,.097]
# Photograph 4: scheme angle. Seven secondary controls in full 705px frame
# ground and head, No.35 at 237.25, then two louvre outriggers and floor
P0=[(-4.24,-1.8,.026),(-4.24,-1.8,3.984),(4.99,-2.017,.053),(4.99,-2.017,3.576),(-3.71,-2.575,4.092),(-6.792,-2.53,4.09),(-6.792,-2.53,7.99)]
M0=np.array([(386,441),(382,308),(611,435),(607,330),(428,301),(327,291),(328,134)],float)
M0=(M0*4608/705-[2390,1810])*823/1470
P1=[(5.,-.02,.073),(5.,-.02,3.371),(5.,-2.027,.112)]
M1=[[776,620],[786,268],[849,624]]
def test(sig,ext,rmax=.13):
 def inspect(u):
  x,y,r=u[-3:];R=np.array([[cos(r),sin(r),0],[-sin(r),cos(r),0],[0,0,1]])
  flat=np.array(f.landmarks(u[:9],3.3))@R+[x,y,0.]
  for j,k in enumerate([9,16]):
   c=u[k:k+7]
   d=f.project(j,c,flat)-f.MEASURE[j]
   D=f.project(j,c,[P0,P1][j])-[M0,M1][j]
   yield d,D
 def fn(u):
  dif=[]
  for j,(d,D) in enumerate(inspect(u)):
   d[[0,5]]*=.56;d[10:12]*=.65
   dif.extend(d.ravel())
   if j:D*=.48
   else:D[4:]*=.58
   dif.extend(D.ravel()*ext)
   cam=u[9+7*j:16+7*j]
   dif.extend([(cam[-1]-[3316,4320][j])/[17.,78.][j],(cam[2]-1.625)*54.,cam[5]*248.])
  dif.extend([(u[0]-.99)*35,(u[3]-u[4]-.309)*24])
  dif.extend(u[-3:]*np.array([6/sig,4.2/sig,6/rmax]))
  return dif
 goal=least_squares(fn,np.array(ori),bounds=([-np.inf]*23+[-.2,-1.938,-.03],[np.inf]*23+[1.28,.34,.20]),loss='soft_l1',f_scale=10,max_nfev=95,ftol=1e-6)
 u=goal.x;delta=list(inspect(u));print('params',np.round(u[-3:],3),'shape',np.round(u[:2],2),'c0',np.round(u[9:16],3))
 for i,(d,D) in enumerate(delta):print(i,round(float(np.mean(np.sum(d*d,axis=1))**.5),1),D.round().astype(int).T.tolist())
 return u
for j,t in enumerate(((.50,.57,.06),(.89,.86,.138),(.76,.41,.072))):
 u=test(*t);np.save('tests/Before15/ang%d'%j,u)
