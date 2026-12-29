"""Gower Street proportions from the previous front photograph.
Independent single-view study using the approximate 75 m Corfiato range
and its 21-bay rhythm. The podium, windows and average bay spacing are
recovered together. No image data or portrait textures are embedded.
"""
import math
import numpy as np
from scipy.optimize import least_squares
from pathlib import Path
import json
D=Path(__file__).resolve().parents[1]
# Screen-space edges in the 1280 x 1036 source. Each tuple holds bay offset,
# sill row measured from below, u0, u1, v0 and v1. The tree hides several.
casements=[
 (-3,0,22,130,559,665),(-2,0,198,305,558,667),
 (-1,0,375,487,556,667),(0,0,558,671,556,667),(1,0,741,854,557,667),(3,0,1101,1203,558,666),
 (-1,1,379,490,374,481),(0,1,560,671,374,481),
 (-1,2,385,493,199,300),(0,2,563,672,199,300)]
def projection(c,v):
 x,y,z,yaw,pitch,roll,f=c
 u=np.array([math.cos(yaw),-math.sin(yaw),0])
 fw=np.array([math.sin(yaw)*math.cos(pitch),math.cos(yaw)*math.cos(pitch),math.sin(pitch)])
 up=np.cross(u,fw)
 r=np.array([u*math.cos(roll)+up*math.sin(roll),up*math.cos(roll)-u*math.sin(roll),fw])
 ray=(np.array(v)-[x,-y,z])@r.T
 return np.column_stack([640+f*ray[:,0]/ray[:,2],518-f*ray[:,1]/ray[:,2]])
def solve(fixed=None):
 params=[3.58,3.58,2.216,2.176,7.196,4.106,8.925,4.896,4.539,5.319,2.926,2.418,3.598,.995]
 def objective(q,raw=False):
  pose=q[:7]
  L,R,W,H,Z,G,pw,ow,oh,ph,dw,dh,low,wall=fixed or q[7:]
  v=[];targets=[]
  def corners(x,y,z,w,h,coords):
   v.extend([[x-w*.5,-y,z+.5*h],[x+w*.5,-y,z-.5*h]])
   l,r,a,b=coords
   targets.extend([[l,a],[r,b]])
  for i,j,l,r,a,b in casements:
   corners(i*(L if i<0 else R),.09,Z+G*j,W,H,(l,r,a,b))
  corners(-L*2,-.11,low,1.952,1.634,(204,297,757,846))
  corners( R*2,-.11,low,1.952,1.634,(931,1025,757,846))
  corners(0,1.25,(ph+.03)*.5,pw,ph-.03,(368,847,706,1016))
  corners(0,1.25,(oh+.12)*.5,ow,oh-.12,(461,758,744,1009))
  corners(0,.273,dh*.5+.122,dw,dh,(530,697,869,1000))
  v.extend([[-5.4,-.92,wall],[5.5,-.92,wall]])
  targets.extend([[317,953],[900,956]])
  err=projection(pose,v)-np.array(targets)
  if raw:return err
  # Bottom parapet point is interpolated vertically only.
  err[-2:,0]=0
  x,y,z,yaw,pitch,roll,f=pose
  e=[(z-1.68)/.077,(y-20.)/3.15,(f-1100)/241,yaw/.06,roll/.005]
  e+=[(L-3.584)/.051,(R-3.584)/.051,(W-2.21)/.138,(H-2.175)/.151,(ow-5.01)/.561,(ph-5.35)/.362]
  return np.r_[err.ravel(),np.array(e)*3]
 guess=[0,20.,1.68,.01,.36,0.,1040.] + ([]if fixed else params)
 fit=least_squares(objective,guess,loss='soft_l1',f_scale=3.1,max_nfev=360)
 assert fit.success
 res=objective(fit.x,True)
 res[-2:,0]=0
 d=np.linalg.norm(res,axis=1)
 return dict(pose=fit.x[:7].tolist(),dimensions=fixed or fit.x[7:].tolist(),
             median_px=float(np.median(d)),rms_px=float(np.sqrt(np.mean(d*d))),residuals=res.round(2).tolist())
def run():
 from darwin15_front import PITCH,LOW_CENTRE,FIRST,PITCH_Z,PORCH_W,OPEN_W,OFFSET,LENGTH
 # The first hypothesis is the earlier internal 015 draft. It is not 014.
 preliminary=[(OFFSET-.275)/14.5,(LENGTH-OFFSET-.365)/6.5,2.223,2.175,7.196,4.106,8.924,4.871,4.491,5.323,2.924,2.434,3.598,.995]
 final=[PITCH,PITCH,2.223,2.175,FIRST,PITCH_Z,PORCH_W,OPEN_W-.118,4.843,5.677,3.164,2.529,LOW_CENTRE,1.059]
 result=dict(source='https://uclpimedia.com/online/professor-of-genetics-at-ucl-faces-accusations-of-scientific-misconduct',
             note='Nominal camera model. Perspective correction, unmeasured volume extents and the partial occlusion of a tree bias this design comparison. The first trial refers to a 015 draft, not release 014.',
             parameters=['left pitch','right pitch','upper width','upper height','first centre','vertical pitch','porch width','aperture width','aperture head','parapet','door width','door height','ground centre','lightwell cap'],
             first_trial=solve(preliminary),adopted=solve(final),unconstrained=solve())
 target=D/'tests/Darwin15/gower.json'
 target.parent.mkdir(exist_ok=True,parents=True)
 target.write_text(json.dumps(result,indent=2)+'\n')
 print('Gower median px',result['first_trial']['median_px'],result['adopted']['median_px'])
if __name__=='__main__':run()

