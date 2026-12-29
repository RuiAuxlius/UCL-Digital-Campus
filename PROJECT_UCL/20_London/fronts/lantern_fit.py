"""Two independent pinholes, one iron gate elevation. No images in the output.
Origin at OSM 4253295/865465672. The measured opening sets local scale.
The two crops are numerical observation grids, not textures.
"""
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
import json,math
D=Path(__file__).resolve().parents[1];F=D/'fronts'
SOURCES=['https://commons.wikimedia.org/wiki/File:UCL_Engineering_and_Malet_Place.jpg',
         'https://www.ucl.ac.uk/arts-humanities/sites/arts_humanities/files/2025-08/33-35%20Torrington%20Place.jpg']
REF='https://www.accessable.co.uk/ucl/ucl/access-guides/route-2-quad-to-malet-place'
# Full image, origin and size of pixel sample, working width.
GRIDS=[(4608,3456,2390,1810,1470,1200,823),(5705,3999,0,1970,2230,1890,854)]
# centre, crown, eaves, lantern base, cap table, then inner leaf sill,
# two lock rails, spike bar and main top transom. Near/far base obscured in part.
MEASURE=[
 [(372,605),(347,69),(349,109),(352,182),(353,213),
  (695,580),(661,101),(664,140),(668,201),(671,230),
  (432,613),(649,595),(437,506),(644,493),(436,487),(643,477),
  (411,282),(640,290),(404,236),(625,245)],
 [(55,671),(112,43),(105,91),(94,171),(88,210),
  (613,636),(641,101),(635,144),(629,210),(628,245),
  (128,680),(543,650),(145,550),(546,534),(149,534),(548,518),
  (174,286),(558,304),(174,239),(559,259)]
]
def landmarks(size,opening):
 w,h,e,b,c,r,s,t,f=size
 l=opening/2
 return [(d*(l+w/2),0,z)for d in(-1,1)for z in (0,h,e,b,c)]+[(d*l,-.018,z) for z in (0,r,s,t,f)for d in(-1,1)]
def frame(a):
 x,y,z,h,p,r,f=a
 look=np.array((np.sin(h)*np.cos(p),np.cos(h)*np.cos(p),np.sin(p)))
 right=np.array((np.cos(h),-np.sin(h),0.))
 up=np.cross(right,look)
 return np.array((right*np.cos(r)+up*np.sin(r),up*np.cos(r)-right*np.sin(r),look))
def project(i,cam,pts):
 fw,fh,ox,oy,crop,_,w=GRIDS[i]
 u,v,z=((np.array(pts)-cam[:3])@frame(cam).T).T
 return np.c_[fw/2-ox+u*cam[-1]/z,fh/2-oy-v*cam[-1]/z]*w/crop
def recover(opening=3.3):
 # Use a soft penalty on camera roll, lens and camera height because the
 # centre of the facade supplies relatively weak out-of-plane constraints.
 p0=[.914,4.98,4.61,3.975,3.725,1.075,1.21,3.096,3.45]
 b0=[-9.,-15.,1.673,.51,.16,0.,3176.]
 b1=[3.8,-6.9,1.72,-.14,.12,-.019,3955.]
 def errors(a,priors=True):
  coords=landmarks(a[:9],opening)
  r=[];extra=[]
  for i,k in enumerate((9,16)):
   cam=a[k:k+7]
   d=project(i,cam,coords)-MEASURE[i]
   d[[0,5]]*=.49;d[10:12]*=.651
   r.extend(d.ravel());extra.extend([(cam[-1]-[3300,3970][i])*.006,(cam[2]-1.63)*58.,cam[5]*219.])
  extra.extend([(a[0]-.92)*35,(a[3]-a[4]-.309)*24])
  return np.r_[r,extra] if priors else np.array(r)
 ans=least_squares(errors,p0+b0+b1,loss='soft_l1',f_scale=4.,max_nfev=600)
 assert ans.success
 v=ans.x
 keys=['clearance_to_centres','top','eaves','lantern_base','table','tie_low','tie_high','spike_foot','spike_tip']
 rec=dict(zip(keys,v[:9].round(4).tolist()))
 rec['centres']=round(rec['clearance_to_centres']+opening,4)
 # First parameter includes both hinges and the working space of the open
 # leaves. It is not the width of the iron cage itself.
 pts=landmarks(v[:9],opening)
 stats=[]
 for i,k in enumerate((9,16)):
  q=v[k:k+7]
  re=project(i,q,pts);d=np.linalg.norm(re-MEASURE[i],axis=1)
  stats.append(dict(photo=SOURCES[i],grid=list(GRIDS[i]),camera=q.tolist(),lens_equiv_mm=round(q[-1]*36/GRIDS[i][0],3),
     rms_px=round(float(np.sqrt(np.mean(d*d))),4),median_px=round(float(np.median(d)),4),reprojected=re.round(5).tolist()))
 return dict(opening_m=opening,elevation_m=rec,reference_points=pts,fits=stats)
def measure():
 src=D.parent/'19_Campus/geo/ways.json'
 w={r['id']:r['xy']for r in json.loads(src.read_text())if r['id']in (865465672,4253295,849005549)}
 assert [235.236,-7.883]in w[865465672] and [235.236,-7.883]in w[4253295]
 assert [235.121,-11.131]in w[865465672]
 from corner15_fit import anchored
 import sys
 result=anchored(sys.modules[__name__])
 print(result['elevation_m'])
 for i,r in enumerate(result['fits']):
  print(i,r['rms_px'],r['median_px'],np.round(r['camera'],4))
  print(np.round(np.array(r['reprojected'])-np.array(MEASURE[i]),1).T)
 result.update(gate_reference=REF,ways=w,road_gate=[235.236,-7.883],side_gate=[235.121,-11.131],side_opening_m=.85,
   measurements=MEASURE,licence='Map data © OpenStreetMap contributors, ODbL 1.0',notes='Heights and ironwork inferred from two photographs. Off-axis scope and stone kerbs limit accuracy. The original reference images are not distributed.')
 result['sensitivity']=[anchored(sys.modules[__name__],width)['elevation_m'] for width in (3.2,3.4)]
 x,y,a=result['offset']
 result['lamp_midpoint']=[235.236-y,-7.883+x]
 result['openings_note']='Road and side gate nodes are map controls. Only the street and the ground retain this origin. The ironwork is positioned using the measured corner correction.'
 (F/'lantern_fit.json').write_text(json.dumps(result,indent=1,ensure_ascii=False)+'\n')
 return result
if __name__=='__main__':measure()
