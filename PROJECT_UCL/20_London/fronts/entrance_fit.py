"""20 Bedford Way. Pinhole resection from one public access photograph.
The implied width is conditional on tread rise and run. The photo is not
required or distributed. Coordinates below were read on a 1200 x 900 image.
"""
from pathlib import Path
import numpy as np, json, math
from scipy.optimize import least_squares
D=Path(__file__).resolve().parents[1]
SOURCE='https://www.accessable.co.uk/ucl/access-guides/institute-of-education-bedford-way-20'
# The far right part of the stair vanishes behind a pier, so use the
# left corner locations and brass line gradients instead of inventing ends.
L=np.array([[235.,493.],[285.,455.],[333.,419.],[378.,386.],[419.,355.],[457.,327.]])
R=np.array([[746.,778.],[814.,682.],[877.,597.]])
# Image observations on three upper brass nosings. Only the coordinate
# perpendicular to a projected line constrains its fit.
TOP=np.array([[834.,493.],[834.,427.],[834.,367.]])
def basis(v):
 x,y,up,h,p,a,mm=v[:7]
 f=np.array([np.sin(h)*np.cos(p),np.cos(h)*np.cos(p),np.sin(p)])
 rt=np.array([np.cos(h),-np.sin(h),0])
 u=np.cross(rt,f)
 return np.array([rt*np.cos(a)+u*np.sin(a),u*np.cos(a)-rt*np.sin(a),f])
def project(v,xyz):
 x,y,z=((np.array(xyz)-v[:3])@basis(v).T).T
 return np.c_[600+v[6]*x/z,450-v[6]*y/z]
def ends(v,r,t):
 i=np.arange(6)
 s=np.c_[i*0,i*t,(i+1)*r]
 return project(v,s),project(v,s+[v[7],0,0])
def fit(r=.148,t=.30,fixed=None):
 def unpack(q):
  return np.r_[q,fixed] if fixed else q
 def residual(q,penalties):
  v=unpack(q)
  l,h=ends(v,r,t)
  slope=(h[3:,1]-l[3:,1])/(h[3:,0]-l[3:,0])
  dl=(TOP[:,1]-l[3:,1]-(TOP[:,0]-l[3:,0])*slope)/np.sqrt(1+slope**2)
  d=np.r_[(l-L).ravel(),(h[:3]-R).ravel(),dl*.56]
  if penalties:d=np.r_[d,(v[2]-1.55)*26,v[5]*145,(v[6]-800)*.006]
  return d
 q=[4.55,-1.45,1.52,-.75,-.27,0.,781.]+([]if fixed else [3.5])
 result=least_squares(lambda x:residual(x,True),q,loss='soft_l1',f_scale=3.)
 assert result.success
 v=unpack(result.x)
 l,h=ends(v,r,t)
 errors=np.linalg.norm(np.vstack((l-L,h[:3]-R)),axis=1)
 rms=np.sqrt(np.mean(errors**2))
 def closest(line,target):
  goal=np.array(target)
  u=basis(v)[:2]
  p=project(v,np.array(line))
  a=p[1]-p[0];n=np.clip((goal-p[0])@a/(a@a),0.,1.)
  return float(np.linalg.norm(goal-p[0]-a*n))
 # Independent of the top-edge objective. Horizontal alignment of two
 # floor sockets is allowed to move along the short portions of the tread.
 w=v[7]
 checks=[closest([[w/2,0,r],[w/2,.30,r]],[433.,572.]),
         closest([[w/2,1.50,6*r],[w/2,1.85,6*r]],[677.,347.])]
 return dict(rise=r,run=t,free=fixed is None,pose=v.tolist(),width_m=float(w),corner_median_px=float(np.median(errors)),corner_rms_px=float(rms),
             roll_deg=float(np.degrees(v[5])),post_distance_px=checks)
def build():
 cases=[fit(r,t) for r,t in [(.148,.30),(.155,.28),(.174,.26),(.145,.34),(.16,.325),(.16,.30),(.165,.35)]]
 selected=round(cases[0]['width_m'],2)
 data=dict(source=SOURCE,section='Getting Around • lower level 3 looking towards Bedford Way',reference=[1200,900],
           primary=fit(fixed=selected),alternate=fit(fixed=4.997),sensitivity=cases,assumptions='One perspective image. Rise and run are assumed, with no independent scale bar.')
 return data
if __name__=='__main__':
 data=build()
 for item in [data['primary'],data['alternate'],*data['sensitivity']]:
  print(item['width_m'],np.round(item['pose'],3),np.round([item['corner_median_px'],item['corner_rms_px'],*item['post_distance_px']],3))
 (D/'fronts/entrance_fit.json').write_text(json.dumps(data,indent=1)+'\n')

