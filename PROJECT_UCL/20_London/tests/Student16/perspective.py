import numpy as np,math
from scipy.optimize import least_squares
# image six, select grid intersections at the face of the pale concrete beam.
data=[
 (0,286,740,287,1429,296,1195,286,1204,287,1433),
 (1,416,634,416,1444,408,1173,423,1166,416,1450),
 (2,588,493,588,1460,577,1137,598,1129,588,1460),
 (3,852,288,852,1477,821,1085,850,1072,852,1481),
]
def project(v,xyz):
 cx,cy,cz,theta,fx,cy0,cx0=v[:7]
 p=np.array(xyz)-np.array([cx,cy,cz])
 # theta~.67 rad from street normal towards -X
 F=np.array([-math.sin(theta),-math.cos(theta),0])
 R=np.array([-math.cos(theta),math.sin(theta),0])
 dx=p@R;dy=p@F
 return np.column_stack([cx0+fx*dx/dy,cy0-fx*p[:,2]/dy])
def indices(v):
 X,pitch,H,dz=v[7:]
 xs=X+np.array([1.5,.5,-.5,-1.5])*pitch
 points=[];uv=[]
 for x,row in zip(xs,data):
  if row[0]==0:x+=.38
  if row[0]==3:x-=.38
  points.extend([(x,88.39,H),(x,88.39,.03)]);uv.extend([row[1:3],row[3:5]])
  if row[0]!=0: points.append((x+(.78 if row[0]==3 else .34),88.39,6.735+dz));uv.append(row[5:7])
  if row[0]!=3:points.append((x-(.78 if row[0]==0 else .34),88.39,6.735+dz));uv.append(row[7:9])
 return np.array(points),np.array(uv)
prior=[18,105,1.66,-.7,1450,1350,599.5,35.182,6.8,19.55,0.]
sigma=[20,20,.15,.3,300,70,20,.08,.24,.24,.21]
def fn(v):
 xyz,uv=indices(v)
 return np.r_[(project(v,xyz)-uv).ravel()/3.,(v-prior)/sigma]
fit=least_squares(fn,prior)
v=fit.x
xyz,uv=indices(v)
puv=project(v,xyz)
print(v.round(3))
print(np.column_stack([uv,puv,puv-uv]).round(1))
print('points outside')
for x in (21.56,24.32,45.7,46.78,47.76,49.1,50.25,51.34,53,54,55.7):
 y=88.31 if x<24 else 87.17
 print(x,project(v,[(x,y,19.54),(x,y,.03)]).round(1).tolist())
