"""Constrained cross-view study of the summer quadrangle.
The 031 plate has corrected verticals. Its focal EXIF may precede cropping.
Distances in the ground frame are approximate, not a survey.
"""
from axis_fit import D,project
from scipy.optimize import least_squares
import json, numpy as np
from pathlib import Path
view=json.loads((D/'survey/axis_ties.json').read_text())['UCL_roof']['params']
# observations in a 1227 x 818 reduction. Along the wall, both sides are
# tied to the reconstructed widths. A half-open door gives the central tie.
points=[]
for i,(x,u) in enumerate([(20.368,51),(23.994,252),(27.62,451),(31.433,650),(35.129,851),(38.825,1052)]):
 for z,y in [(6.609,305),(9.388,162)]+([(4.011,469),(.094,655)] if i==3 else [(1.50,589),(3.86,471)]):
  if i==5 and z>6: continue
  points.append(((x,6.59,z),(u,y)))
for p,q in [((33.455,4.84,2.386),(781,547)),((33.455,4.84,.058),(780,676)),((31.435,3.57,.013),(652,681))]:
 points.append((p,q))
p,q=map(np.array,zip(*points))
def cam(v,xyz):
 cx,cy,cz,f,hor,ratio=v[:6];x,y,z=xyz.T
 return np.stack([613.5+f*(x-cx)/(y-cy),hor-ratio*f*(z-cz)/(y-cy)],axis=-1)
def pole(v):
 x,y,H=v[6:9]
 return np.array([[x,y,.209],[x,y,H]])
a=np.array([[323,734],[319,360]])
b=np.array([[986,411],[992,362]])
start=[30.74,-13.1,1.62,1050,575,.966,28.4,-3.19,4.116]
sigma=[.44,5.,.23,236,24,.044,2.,2.,.48]
def loss(v):
 return np.r_[((cam(v,p)-q)/6.).ravel(),((cam(v,pole(v))-a)/6.).ravel(),((project(view,pole(v))-b)/8.).ravel(),(v-start)/sigma]
v=least_squares(loss,start,loss='soft_l1',f_scale=1.5).x
P=pole(v)
def rounded(x):return np.asarray(x).round(5).tolist()
def data():
 return dict(front='Neilcott 031, 6000x4000 reduced to 1227x818, corrected verticals, compare 1910',top='UCL Estates, 1x22, 1620x1080',
  ties=rounded(np.c_[p,q]),pole=rounded(np.c_[P,a,b]),camera=rounded(v[:6]),front_error_px=rounded(cam(v,P)-a),roof_error_px=rounded(project(view,P)-b),
  median_wall_error_px=round(float(np.median(np.linalg.norm(cam(v,p)-q,axis=1))),2),
  qualification='Rectified photo fit with independent vertical scale. In Blender the vertical field instead uses square pixels. Ground distance and obscured connections are estimates.')
if __name__=='__main__':
 d=data();print({k:t for k,t in d.items()if k not in ('ties','front','top')})
 (D/'survey'/'summer_entry.json').write_text(json.dumps(d,indent=1)+'\n')

