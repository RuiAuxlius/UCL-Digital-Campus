"""Recover an effective level camera and common lodge bay dimensions.
Input: hand-read pixels, entrance detail of Survey of London UCL chapter p.19.
Rectified photograph; image axes in the cropped aperture, no distribution of the image.
"""
from pathlib import Path
from math import *
from scipy.optimize import least_squares
import numpy as np,json
D=Path(__file__).resolve().parents[1]
NAMES='eyeX eyeY eyeZ pixelF horizon yaw roll axisX centreY centres skew width depth soffit eaves ridge cap louvre shaft'.split()
SEED=[-.3,-80.98,1.625,1111.,412.,-.021,.002,-.437,-62.732,10.898,-.211,4.84,4.86,3.14,.556,4.41,5.89,1.12,.0]
SD=[.8,.88,.19,130.,81.,.039,.006,.35,.34,.26,.264,.244,.28,.26,.114,.258,.349,.13,.22]
def fit(p,measures=False):
 a,b,h,f,hy,yaw,roll,x,y,d,sk,w,l,ht,e,rr,t,lu,sh=p
 out=[]
 def point(tag,X,Y,Z,u,v,err=3.):
  xp=(X-a)*cos(yaw)-(Y-b)*sin(yaw)
  yp=(X-a)*sin(yaw)+(Y-b)*cos(yaw)
  up=767+f/yp*(xp*cos(roll)-(Z-h)*sin(roll))
  vp=hy-f/yp*((Z-h)*cos(roll)+xp*sin(roll))
  out.append(dict(tag=tag,control=[u,v],fit=[up,vp],xyz=[X,Y,Z],sigma=err))
 point('Wilkins · pediment',0,-.989,19.49,795,165,4.)
 point('Wilkins · lantern',0,15.5,30.772,795,47,6)
 # The four central bays on this photograph are unobstructed.
 for i,u in enumerate((745,780,816,852)):
  X=(i-1.5)*2.54
  point('Wilkins · plinth',X,0,5.445,u,359,3.2)
  point('Wilkins · abacus',X,0,14.595,u,227,3.2)
 for sign,left,right,rx,ry,tx,ty,bottom,ex,ix,yy in ((-1,221,558,613,507,433,144,236,156,594,305),(1,980,1313,935,508,1112,148,238,1346,952,305)):
  xc=x+sign*d/2;yc=y+sign*sk
  for s,u in ((-1,left),(1,right)):
   point('Brick · foot',xc+s*w/2,yc-l/2,0.,u,528,3.)
   point('Brick · cornice',xc+s*w/2,yc-l/2,ht,u,312,3.)
  point('Brick · return',xc-sign*w/2,yc+l/2,0.,rx,ry,4.8)
  point('Silhouette · eave',xc+sign*(w/2+e),yc-l/2-e,ht+.096,ex,yy,6.)
  point('Inner · eave',xc-sign*(w/2+e),yc-l/2-e,ht+.096,ix,yy,5.)
  point('Belvedere · cap',xc+sign*sh,yc-lu/2,t,tx,ty,4.)
  point('Belvedere · curb',xc+sign*sh,yc-lu/2,rr,tx,bottom,4.)
  for i in (-1,1):
   point('Louvre surround',xc+sign*sh+i*lu/2,yc-lu/2,rr+.731,tx+i*34.5,(ty+bottom)/2,4.)
 if measures:return out
 r=[(u-v)/q['sigma'] for q in out for u,v in zip(q['fit'],q['control'])]
 ri=[(v-u)/s for v,u,s in zip(p,SEED,SD)]
 return r+ri+[(w+2*e-6.027)/.156,(l+2*e-6.071)/.197]
solution=least_squares(fit,SEED,x_scale=SD,loss='soft_l1',diff_step=.001,max_nfev=3000,xtol=1e-10)
p=solution.x
measures=fit(p,True)
px=np.array([q['control']for q in measures])-np.array([q['fit']for q in measures])
dist=np.linalg.norm(px,axis=1)
report=dict(reference='https://discovery.ucl.ac.uk/id/eprint/10220500/1/University-College-London.pdf#page=19',source='Survey of London / UCL, plate with 2024 banners. Hand-read photograph in 1534 × 654 entrance detail.',method='Robust projective fit to a rectified street view and 2 OSM roof outlines. Shape and camera calibrated jointly. In-sample distances only. Dimensions class C.',estimate=dict(zip(NAMES,p)),width=1534,height=654,median_px=float(np.median(dist)),rms_px=float(np.mean(dist**2)**.5),max_px=float(max(dist)),checks=measures)
print(dict((k,round(t,4))for k,t in zip(NAMES,p)))
print(report['median_px'],report['rms_px'],report['max_px'])
for i,q in enumerate(measures):
 if dist[i]>5:print(q['tag'],q['control'],q['fit'])
(D/'survey/gates.json').write_text(json.dumps(report,indent=2,ensure_ascii=False))

