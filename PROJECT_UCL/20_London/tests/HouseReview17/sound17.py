"""Only visible geometry and photo correspondence. No rigging specification."""
from pathlib import Path
from itertools import product
from math import sin,cos
import numpy as np,json
from scipy.optimize import least_squares
T=Path(__file__).resolve().parent
cam=json.loads((T/'CircleCamera.json').read_text())
def project(pts,key='architecture'):
 a=cam[key]
 rel=(np.asarray(pts)-np.asarray(a['q_local'][:3]))@np.array(a['basis'])
 return np.asarray(a['principal'])+rel[:,:2]*[-a['focal_px'],a['focal_px']]/rel[:,2,None]
def corners(centre,size,angle=0.):
 box=np.array(list(product(*[[-.5*w,.5*w] for w in size])))
 c=cos(angle);s=sin(angle)
 return box@np.array([[c,s,0],[s,-c,0],[0,0,1]])+np.asarray(centre)
def bounds(pts,key='architecture'):
 out=project(pts,key)
 return np.r_[out.min(0),out.max(0)]
def size(n):return [.524,.40,.216*n+.004*(n-1)]
cases=[
 ('centre',7,[932,110,978,212],[0,-2.28,10.35],[.0001,.52,.3],0.),
 ('stalls',3,[679,398,703,428],[-5.80,-1.745,4.65],[.14,.16,.12],.79),
 ('sub',0,[647,460,679,493],[-6.84,-1.85,2.6555],[.018,.025,.001],.26)]
def solve(case):
 name,n,img,seed,std,angle=case
 whd=size(n) if n else [.59,.65,.635]
 def cost(p):
  res=bounds(corners(p,whd,angle))-img
  return np.r_[res/2.,(p-seed)/std]
 out=least_squares(cost,seed)
 centre=out.x;point=corners(centre,whd,angle)
 print(name,centre.round(4),whd,bounds(point).round(1),bounds(point,'composition').round(1))
 return centre.tolist()

base='https://emacoustics.co.uk/docs/products/'
# Input order per manufacturer. Convert to width depth height for the 3D editor.
specs=[('HALO-C',216,492,400,13,'3 per side at stalls and 7 central'),
       ('EMS-118',635,590,650,2,'ground, one per side'),
       ('EMS-61',368,195,208,4,'front fills'),
       ('EMS-129',622,380,364,2,'left and right, current venue rider'),
       ('EMS-126',622,380,364,0,'reference only, previous installation article identifies this model instead of EMS-129'),
       ('EMS-81X',462,262,261,2,'balcony fills'),
       ('M-10',297,560,400,6,'onstage monitor inventory, placement varies by show')]
products=[dict(model=m,count=n,source=base+m.lower()+'/',room_role=why,body_WDH_m=[w/1000,d/1000,h/1000])
          for m,h,w,d,n,why in specs]
def clip(v,n=4):return np.asarray(v).round(n).tolist()
def geometry():
 out=[]
 for case in cases:
  name,n,img,seed,sigma,ang=case
  trial=solve(case)
  selected={'centre':[0.,-2.19,10.30],'stalls':[-5.84,-1.73,4.62],'sub':[-6.84,-1.85,2.6555]}[name]
  box=size(n) if n else [.59,.65,.635]
  q=corners(selected,box,ang)
  d=dict(role=name,photo_bounds_px=img,rough_fit_m=clip(trial),proposed_centre_m=selected,
   F_angle_rad=ang,mirror_for_positive_X=name!='centre',display_extent_WDH_m=clip(box),
   projected_bounds_px={k:clip(bounds(q,k),1)for k in ['architecture','composition']})
  if n:
   d.update(module_count=n,module_centres_z_m=clip(selected[2]+.22*((n-1)/2-np.arange(n))))
   if name=='stalls':
    d['approx_gap_to_soffit_m']=round(6.748-1.26-.421-q[:,2].max(),3)
  else:
   wall=np.interp(q[:,1],[-2.007,-.521],[7.689,6.24])
   d['gap_to_C8_wall_m']=round(float((wall+q[:,0]).min()),4)
   d['gap_to_pit_side_m']=round(float((-6.384-q[:,0]).min()),4)
   assert d['gap_to_C8_wall_m']>.06 and d['gap_to_pit_side_m']>.06
  out.append(d)
 return out
def write():
 spec={'source':'https://www.bloomsburytheatre.com/sites/default/files/2026-08/Technical%20specifications%20rev%20K%20June%202026%20%28003%29.pdf#page=9',
   'installation':'https://emacoustics.co.uk/bloomsbury-theatre-re-opens-with-halo-c-from-em-acoustics/',
   'photo':cam['sources'][1],
   'note':'Auditorium visualization only. The equipment names and counts follow the current venue rider. The older installation article differs on the upper LR model but the two published cabinet envelopes are identical. Product data follow the manufacturer. HALO-C body is 492 mm wide, lateral pins extend to 524 mm. The 220 mm silhouette spacing is an artistic estimate.',
   'position_note':'Suggested visual placements only. No rigging, load, installation or acoustic calculations. These dark silhouettes in the photograph are consistent with the three flown HALO-C elements beneath each low slip, seven at centre and a floor cabinet on each side. The exact equipment locations are not published. A centre array may be partly occluded at its upper edge. The stage-floor monitor inventory need not be present in full.',
   'basis':'Local coordinates same as Slips.json. For paired objects in the positive half mirror X and reverse the heading. Z is absolute.',
   'catalogue':products,'suggestions':geometry()}
 (T/'Sound.json').write_text(json.dumps(spec,indent=2,ensure_ascii=False)+'\n')
if __name__=='__main__':write()

