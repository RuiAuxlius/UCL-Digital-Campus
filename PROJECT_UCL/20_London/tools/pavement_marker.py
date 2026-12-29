"""Fit the forecourt commemorative stone in metres. Source URLs and
uncertainty are in research/grove.md, uncalibrated focal length priors in mm.
"""
from pathlib import Path
from math import *
import numpy as np,json
from scipy.optimize import least_squares
D=Path(__file__).resolve().parents[1]
# Columns and trees behind the event. Standing height used only as broad scale.
# Stones are in the Main Quad's local orthographic frame, Z=0.
def project(u,p):
 ex,ey,ez,a,b,f,dy=u[:7]
 dx,dy1,dz=np.array(p)-u[:3]
 dep=dy1*cos(a)-dx*sin(a);lat=dx*cos(a)+dy1*sin(a)
 z=dz*cos(b)-dep*sin(b);d=dep*cos(b)+dz*sin(b)
 return np.array((460+f*lat/d,322.5+dy-f*z/d))
def markers(u):
 px,py,R=u[7:10]
 a=u[3];rx=cos(a)*R;ry=sin(a)*R
 return [(5,-59.714,0,715,296,12,8,'South lodge foot'),
  (5,-59.714,2.99,715,216,13,7,'Arched transom'),
  (4.246,-59.714,1.5,737,253,9,12,'South lodge jamb'),
  (5.754,-59.714,1.5,694,253,9,12,'South lodge jamb'),
  (10.79,-48.2,0,466,309,18,12,'Chadwick corner'),
  (10.79,-48.2,5.093,466,92,18,17,'Chadwick storey'),
  (10.487,-41.104,0,280,314,39,16,'Ginkgo, assigned'),
  (10.601,-33.948,.1,55,341,47,18,'Ginkgo, mapped'),
  (px,py,0,393,544,4,6,'Medallion'),
  (px-rx,py-ry,0,154,549,5,16,'Medallion edge'),(px+rx,py+ry,0,632,552,5,16,'Medallion edge'),
  (px+ry,py-rx,0,382,604,23,7,'Near edge'),(px-ry,py+rx,0,401,500,23,7,'Far edge')]
def fit():
 def cost(p,turn=False):
  out=list(np.subtract(p[[0,2,5,6,7,9]],[-1.623,1.52,1264.,0.,-.3,.89])/[5.,.287,68.,21.,1.61,.171])
  for *q,x,y,a,b,n in markers(p):
   dp=project(p,q)-[x,y];out.extend(dp/[a,b])
   if turn:print(n,dp.round(2),project(p,q).round(2))
  return out
 v=least_squares(cost,[-3.,-21.,1.44,3.596,-.056,1264.,0.,0.,-27.,1.],bounds=([-10.,-37.,.89,2.9,-.37,1141.,-42.,-8.,-43.,.47],[12.,-6.,1.916,3.998,.18,1390.,42.,8.,-13.,1.36]),loss='soft_l1')
 print(v.x.round(4));cost(v.x,True)
 return v.x
def local(v,x,y):
 d,h,p,f,cx,cy=v
 u=cos(p)*(d+y)+sin(p)*h
 return np.array([cx+f*x/u,cy-f*(sin(p)*(d+y)-cos(p)*h)/u])
def ringfit():
 def cor(v):
  # Ring extrema, top and bottom values are on the paving plane.
  a=v[:6];res=[]
  for r,lo,hi,l,R in [(1.,6.,815.,54.,1231.),(v[6],97.,597.,268.,1013.),(v[7],41.,725.,138.,1145.)]:
   res.extend([local(a,0,r)[1]-lo,local(a,0,-r)[1]-hi])
   t=-r*sin(pi/2-a[2])/(a[0]*cos(a[2])+a[1]*sin(a[2]))
   y=r*t;x=r*sqrt(1.-t*t)
   res.extend([local(a,-x,y)[0]-l,local(a,x,y)[0]-R])
  return np.array(res+[(a[3]-1462)/12,(a[4]-640)/3,(a[5]-415)/5])
 s=least_squares(cor,[1.81,1.84,.724,1463.,640.,415.,.65,.864])
 print('Emblem',s.x.round(5),s.fun.round(3))
 return s.x
def detail(v):
 from PIL import Image
 photo=Image.open(D/'research/colonnade/keystone.jpeg')
 rgb=np.asarray(photo.convert('RGB'))[:,:,:3].astype(float)
 uv=v[:6]
 from scipy.ndimage import gaussian_filter1d
 from scipy.signal import find_peaks
 rings=[]
 for r1,r2 in [(.71,.834),(.89,.975)]:
  a=np.arange(8192)*tau/8192
  rows=[]
  for r in np.linspace(r1,r2,47):
   x,y=local(uv,r*np.cos(a),r*np.sin(a))
   xv=np.clip(np.rint(x).astype(int),0,1279);yv=np.clip(np.rint(y).astype(int),0,829)
   rows.append(rgb[yv,xv,:])
  m=np.mean(rows,axis=0)
  strength=m[:,0]-.79*m[:,2]
  H=gaussian_filter1d(m[:,0]-.8*m[:,2],6,mode='wrap')
  p=find_peaks(np.tile(H,3),distance=112,prominence=10)[0]
  p=p[(p>=8192)&(p<16384)]-8192
  rings.append(np.round(a[p],6).tolist())
  A=np.fft.rfft(strength)
  peak=np.argsort(np.abs(A[23:80]))[::-1][:5]+23
  print('Joints',peak,'angle',[(round(float(-np.angle(A[i])/i),5),round(float(abs(A[i])/8192),2))for i in peak])
 print('Text widths')
 lines=[]
 d,h,p,f,cx,cy=uv
 for a,b,y0 in [(560,723,176),(477,803,202),(389,889,246),(483,802,300),(375,904,353),(534,748,394),(479,805,452)]:
  q=(y0-cy)/f
  y=h*(cos(p)-q*sin(p))/(q*cos(p)+sin(p))-d
  width=(b-a)*(cos(p)*(d+y)+sin(p)*h)/f
  lines.append((round(y,5),round(width,5)));print(*lines[-1])
 return {'joints_rad':rings,'lettering':lines}
if __name__=='__main__':
 u=fit();v=ringfit()
 # For reference-only photographs unavailable in the public bundle, use the
 # saved numeric observations. No reference image is read by the Blender generator.
 measured=D/'survey/stone_relief.json'
 if (D/'research/colonnade/keystone.jpeg').is_file():
  points=detail(v)
  assert list(map(len,points['joints_rad']))==[43,40]
  measured.write_text(json.dumps(points,indent=1))
 (D/'survey'/'stone.json').write_text(json.dumps({'evidence':'UCL News, 5 February and 5 March 2026. Unsurveyed scale, independent lens priors.', 'solved':u.tolist(),'adopted':[0.,-21.4,.99],'ring_camera':v.tolist(),'observed':markers(u)},indent=1))
