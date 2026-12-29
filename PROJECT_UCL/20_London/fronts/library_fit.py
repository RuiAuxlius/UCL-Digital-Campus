"""Independent view check for the Materials Library at Bloomsbury.
The movable cabinet and the overhead travelling beam are not survey controls.
Picks in pixels on the 506 x 330 reference grid, origin at top left.
"""
from pathlib import Path
import numpy as np, json
from scipy.optimize import least_squares
from lantern_fit import frame
D=Path(__file__).resolve().parent
SOURCE='https://www.instituteofmaking.org.uk/materials-library/about'
def solve():
 # Corner elevations of the four wheeled modules, SWL plate and ladder.
 xyz=[[x,8.188,z]for z in (1.1325,.163)for x in (8.482,11.23)]
 # Updated metal plaque. Its position is fitted separately, so it is
 # not an independent test of the shelf fit. Retain the old result below.
 old=[[x,10.888,z]for z in (3.3865,3.0755)for x in (7.5165,8.9035)]
 xyz+=[[x,10.888,z]for z in (3.3795,3.1165)for x in (7.298,8.298)]
 xyz+=[[10.65,9.309-(8.465*.62943+i*.228),.051]for i in (-1,1)]
 xyz+=[[11.137,9.309-(8.465*.62943+i*.228),2.802]for i in (-1,1)]
 target=np.array([[221,183],[366,183],[221,233],[366,233],[177,90],[218,90],[177,101],[218,101],[412,292],[426,300],[450,26],[461,20]],float)
 def project(c,features=xyz):
  x,y,d=((np.array(features)-c[:3])@frame(c).T).T
  return np.c_[253+c[6]*x/d,165-c[6]*y/d]
 def error(v):
  e=project(v)-target
  return np.r_[e[[0,1,2,3,8,9,10,11]].ravel(),(v[0]-9.04)/.08,(v[2]-1.53)/.062,v[5]/.005,v[3]/.012,(v[6]-418.)/24.]
 r=least_squares(error,[9.08,.11,1.54,0.,.0,0.,418.],bounds=([8.,-1.9,1.24,-.2,-.12,-.05,264.],[10.,1.87,1.82,.2,.12,.05,564.]),loss='soft_l1',f_scale=3.)
 a=r.x;b=project(a);errors=np.linalg.norm(b-target,axis=1)
 return dict(source=SOURCE,reference='ML-overveiw_2024-03-27-104121_fkpk.webp',grid=[506,330],camera=a.round(9).tolist(),marks=xyz,
             pixels=target.tolist(),projected=b.round(3).tolist(),fit=[0,1,2,3,8,9,10,11],prior_plate_rms_px=float(np.mean(np.linalg.norm(project(a,old)-target[4:8],axis=1)**2)**.5),rms_px=float(np.mean(errors[[0,1,2,3,8,9,10,11]]**2)**.5),median_px=float(np.median(errors[[0,1,2,3,8,9,10,11]])),plate_rms_px=float(np.mean(errors[4:8]**2)**.5),
             limits='Only one view. The beam, ladder and storage units are movable. The beam label is adjusted separately to this view and is not a check on real-world accuracy.')
if __name__=='__main__':
 q=solve();print(q['camera'],q['rms_px'],q['median_px'])
 print((np.array(q['projected'])-q['pixels']).round(1).tolist())
 (D/'library_fit.json').write_text(json.dumps(q,indent=1)+'\n')
