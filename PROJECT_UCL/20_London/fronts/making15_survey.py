"""Malet Place. Fit a sightline in street coordinates and compare projection
of the glazed bay against photographic evidence. No source pixels distributed.
The drawn scale bar fixes the rhythm. LiDAR and OSM remain separate checks.
"""
import numpy as np
from scipy.optimize import least_squares
from pathlib import Path
from math import sin,cos,atan2,tan,pi
import sys,json
R=Path(__file__).resolve().parents[1]
# Grimshaw, elevation 99058-n78-a3-2, viewed at 1594 x 936. The technical
# drawing is a different date from the Materials Library conversion.
SCALE=(479.5-195.5)/20
DRAWN=np.array([748.,792.,852.,889.,994.,1138.])
# AccessAble Malet Place Engineering, roadside view toward DMS Watson
# (a17) measured at 1190 x 894. Measurements on the left and right instead
# of silhouette points on the newer centre. Azimuth, elevation and camera
# height are regularised. Do not infer an as-built survey from the residuals.
L=np.array([[469,865],[475,703],[482,582],[487,470],[492,366],[498,272],[503,183],[509,99],[515,24]],float)
H=np.array([[651,849],[648,739],[646,682],[645,626],[643,572],[642,518],[641,470],[640,422],[640,375],[639,332]],float)
# x on the two interior mullions, at approximate floor heights.
MARKS=np.array([[572,721],[604,730],[574,638],[604,655],[575,554],[604,584],[576,475],[604,515],[577,407],[604,446]],float)
def projection(q,xyz):
 x,y,z,h,p,roll,f=q
 fwd=np.array([sin(h)*cos(p),cos(h)*cos(p),sin(p)])
 right=np.array([cos(h),-sin(h),0]);up=np.cross(right,fwd)
 basis=np.array([right*cos(roll)+up*sin(roll),up*cos(roll)-right*sin(roll),fwd])
 a,b,d=((np.array(xyz)-q[:3])@basis.T).T
 return np.c_[595+f*a/d,447-f*b/d]
def resect():
 z=np.r_[.028,4.813+np.arange(9)*3.574]
 def edge(q,u,depth=0.):return projection(q,[[u,depth,t] for t in z])
 # Fit the first corner floor heights and both silhouette lines. Left and
 # right hand ends are 27.93 m apart. Distant risers in the edge are not
 # all discernible, so use only visible high and low anchors on the right.
 def fit(q):
  l=edge(q,-14.17,-.117)
  r=edge(q,13.753,-.108)
  xx=np.interp(H[:,1],r[::-1,1],r[::-1,0])
  return np.r_[(l[:-1]-L).ravel(),xx-H[:,0],r[0,1]-H[0,1],r[-1,1]-294.,
               (q[2]-1.59)*50,q[5]*95,(q[6]-980)*.012]
 q=least_squares(fit,[-38.,-5.,1.61,1.36,.432,.009,914],loss='soft_l1',f_scale=4.).x
 def centre(ext):
  lines=[edge(q,u,-ext) for u in (-3.731,3.732)]
  return np.array([np.interp(y,lines[j%2][::-1,1],lines[j%2][::-1,0])-x for j,(x,y)in enumerate(MARKS)])
 best=least_squares(lambda u:centre(u[0]),[0.]).x[0]
 return dict(pose=q.tolist(),mean_edge_error_px=float(abs(fit(q)[:-3]).mean()),fronts={str(k):dict(rms_x_px=float(np.sqrt(np.mean(centre(k)**2))),samples=centre(k).round(3).tolist()) for k in (.087,2.31,round(float(best),4))})
def survey():
 sys.path.insert(0,str(R/'survey'))
 import topography as dem
 a=np.array(next(t['xy'] for t in json.loads((R.parent/'19_Campus/geo/ways.json').read_text())if t['id']==27703019))
 x,y=np.meshgrid(np.arange(182.,190.),np.arange(-10.,-15.,-1))
 relief=dem.sample(x,y,dem.DSM)-dem.sample(x,y)
 return dict(source='https://grimshaw.global/projects/education-and-science/ucl-new-engineering-building/',
  view='https://www.accessable.co.uk/ucl/access-guides/malet-place-engineering-building',
  osm=27703019,metres_per_px=1./SCALE,drawing_dims=[1594,936],corners=DRAWN.tolist(),sections=(np.diff(DRAWN)/SCALE).round(4).tolist(),
  measured_total_estimate=float(np.ptp(DRAWN)/SCALE),ground_span=float(np.linalg.norm(a[5]-a[-1])),
  drawn_floor_median=float(np.median(np.diff([305.,354.,406.,457.,507.,559.,610.,661.,710.]))/SCALE),
  height_m=json.loads((R/'survey/levels.json').read_text())['27703019'],
  east_samples_illustrative=[dict(y=float(v),median_m=round(float(np.median(q)),2),heights_m=np.round(q.astype(float),2).tolist()) for v,q in zip(y[:,0],relief)],
  alignment=resect())
if __name__=='__main__':
 s=survey()
 print(json.dumps(s,indent=1))
 file=R/'tests/Making15/survey.json';file.parent.mkdir(exist_ok=True,parents=True)
 file.write_text(json.dumps(s,indent=1)+'\n')
