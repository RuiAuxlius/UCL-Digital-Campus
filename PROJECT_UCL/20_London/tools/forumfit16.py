"""Fit a new level, shifted camera. Compare the 2702 camera on its own
six check points, and use a separate set of 21 manually picked tread levels
on the centre-left run. The photo informed the design, so this is an image
correspondence test, not an independent measurement of construction accuracy.
"""
from forumsection16 import D,F,read,save,sha,preflight
from forumplan16 import F as PLAN,preflight as plan_check
from pathlib import Path
import argparse,math,json
import numpy as np
from scipy.optimize import least_squares
H=D/'logs/Halls16'
REF=H/'Resections.json';OUT=H/'MezzanineLens.json'
G=.045;M=3.08;LOWER=74.1;UPPER=65.1
CENTRE=35.8549
# Nine lower and twelve upper front arrises. Read by recurrence of the
# limestone/anti-slip border in the left-hand flight of pp. 4 and 5.
LINES=[641,621,601,583,567,551,537,523,511,
       500,491,483,475,467,459,452,445,438,432,426,420]
OBSERVED_AT=36.278
def baseline():
 room=read(REF)['plates'][1];assert room['id']==2702 and room['size']==[1076,760]
 return room
def levels():
 s=read(F);preflight(s)
 plan=read(PLAN);plan_check(plan)
 B,T=s['lower'],s['upper']
 r=(M-G)/(B+T)
 p=r*s['local_pitch_to_rise']
 anchor=CENTRE-p*plan['x_spine']
 def w(a,b,c,d):
  return [anchor+p*a,anchor+p*b,LOWER-round(d)*p,LOWER-round(c)*p]
 stations=[LOWER-p*round(z)for z in plan['riser_offsets']]
 return dict(front=LOWER,back=stations[-1],going=p,rise=r,gap=p*round(s['landing_in_goings']),
   ground=G,mezzanine=M,counts=[B,T],stations=stations,seat=anchor,
   guard=anchor+p*plan['x_guard'],upper_face=anchor+p*(plan['x_guard']+1.5),spine=CENTRE,cheek=anchor+p*plan['x_cheek'],
   outside=anchor+p*plan['x_cheek_outside'],posts=[w(*v)for v in plan['post_blocks']],
   benches=[w(*v)for v in plan['benches']],datum='Floor levels kept, pitch from section, offsets and widths from plan. The slab extends to reach the last riser.')
def matrix(a):
 c=math.cos(a);s=math.sin(a)
 return np.array([[-c,0,-s],[-s,0,c],[0,1,0]],dtype=float)
def project(pts,eye,B,f,axis):
 p=(np.array(pts)-np.array(eye))@np.array(B)
 assert np.min(-p[:,2])>.04
 return p[:,:2]/(-p[:,2:3])*[f,-f]+axis
def distances(x):
 a=np.asarray(x);b=np.abs(a)if a.ndim==1 else np.linalg.norm(a,axis=1)
 return dict(n=len(b),rms=round(float(np.sqrt(np.mean(b**2))),4),
    median=round(float(np.median(b)),4),maximum=round(float(np.max(b)),4))
def rows(shape):
 # Three lower levels, a clear landing, then four three-rise levels.
 # The separate benches on the landing and at M are in the plan.
 front=shape['stations'];h=shape['rise'];p=shape['going']
 return [[front[j],G+(j+3)*h]for j in [0,3,6,9,12,15,18]]+[[shape['benches'][1][3],M+3*h],[shape['benches'][0][3],G+12*h]]
def lens():
 b=baseline();shape=levels()
 xyz=np.array([m['xyz']for m in b['markers']],float)
 uv=np.array([m['observed']for m in b['markers']])
 use=np.array([m['in_fit']for m in b['markers']])
 assert use.sum()==17 and len(use)==23
 ledges=rows(shape);k=shape['rise']
 nosing=np.array([[OBSERVED_AT,u+.006,G+k*(i+1)]for i,u in enumerate(shape['stations'])])
 def points(x):
  # Fit width from plan. Only the masking wall in front of the
  # long upper bench is inferred from the entrance photograph.
  q=xyz.copy()
  q[:5,0]=(q[:5,0]-CENTRE)*.921+CENTRE+.057
  q[:5,2]-=.424
  for j in range(6):
   y,z=ledges[j]
   q[5+j*2:7+j*2,1:]=[y+.027,z-.011]
   q[5+j*2,0]=shape['seat']
   q[6+j*2,0]=shape['guard']if j<3 else shape['upper_face']
  q[17:20,0]=[shape['cheek'],CENTRE,shape['guard']]
  q[21:,0]=[shape['cheek'],CENTRE]
  q[21:,1]=shape['back']
  q[20,1]=shape['front']+.19
  q[21,2]=M;q[22,2]=M+.96
  q[17:20,2]=G
  q[20,2]=G+.945
  return q
 old=(b['eye'],b['basis'],b['focal_px'],b['principal'])
 orig=project(xyz,*old)
 newpts=points(None)
 phys=project(newpts,*old)
 # Fit only the camera and the old 17 target points. Alternate treads
 # sampled as controls allow the new lens to be evaluated between them.
 pin=np.array([0,2,4,6,8,10,12,14,16,18,20],int)
 rest=np.setdiff1d(np.arange(len(nosing)),pin)
 def camera(v):
  x,y,z,yaw,f,px,py=np.array([*old[0],.0064788,old[2],*old[3]])+v*[.23,.52,.22,.008,52,16,24]
  return [x,y,z],matrix(yaw),f,[px,py]
 def func(v):
  cam=camera(v)
  err=project(newpts,*cam)-uv
  step=project(nosing,*cam)[:,1]-LINES
  return np.r_[err[use].ravel()/4.,step[pin]/2.,v*.83]
 fit=least_squares(func,np.zeros(7),bounds=(-2.88,2.88),loss='soft_l1',max_nfev=380,ftol=2.e-11,gtol=1.e-11)
 assert fit.success
 cc=camera(fit.x)
 new=project(newpts,*cc)
 def stats(projections):
  return dict(control=distances((projections-uv)[use]),check=distances((projections-uv)[~use]))
 def steps(c):
  projected=project(nosing,*c)[:,1];err=projected-LINES
  return dict(fit=distances(err[pin]),check=distances(err[rest]),image_y=projected.round(2).tolist())
 result=dict(shape=shape,plan=sha(PLAN),levels=ledges,diagram=sha(F),reference=sha(REF),solver=sha(Path(__file__)),
     previous=stats(orig),solid_only=stats(phys),current=stats(new),treads=steps(cc),previous_lens=steps(old),
     observed=LINES,controls=pin.tolist(),checks=rest.tolist(),sizes=b['size'],
     new_lens=dict(eye=cc[0],basis=cc[1].tolist(),focal_px=cc[2],centre=cc[3]),
     points=[dict(label=row['name'],position=pt.round(6).tolist(),origin=row['observed'],fit=row['in_fit'],new=after.round(4).tolist(),error=round(float(np.linalg.norm(after-row['observed'])),3))
      for pt,row,after in zip(newpts,b['markers'],new)],
     note='The end of the upper facing is set 1.5 goings in from the slab edge, inferred. An apparent edge in the photograph can sit inside a post, in front of an occluded end or be hidden by a person. Occupants and material thickness inferred. The six test marks were outside the camera solver. They informed visual design. This is not a blind survey.')
 return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');p.add_argument('--trial',action='store_true')
 o=p.parse_args();v=lens()
 for key in ('previous','solid_only','current','treads','new_lens'):print(key,v[key],flush=True)
 if not o.trial:save(OUT,v,o.check)

