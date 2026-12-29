"""Independent sightline study from the public Darwin Walk photograph.

Local frame: x positive south / to viewer's left, y positive east toward
Malet Place, z upwards. Survey origin is OSM node 510786052 at the main door.
All pixel observations here are hand-picked from the public photographs.
Do not treat this single-view pose study as a measured floor plan.
"""
from pathlib import Path
import json, math, numpy as np
from scipy.optimize import least_squares
D=Path(__file__).resolve().parents[1]
SRC='https://www.accessable.co.uk/ucl/access-guides/darwin-building'
# First court view 200x150: four corners of the clear 1800 opening, the centre
# joint of the six landings, outer left edge and outer right return. Incomplete
# tread ends are partially obscured by the handrails.
def pixels(p):
 x,y,z,yaw,pitch,roll,f=p[:7]
 fw=np.array([math.sin(yaw)*math.cos(pitch),-math.cos(yaw)*math.cos(pitch),math.sin(pitch)])
 rr=np.array([-math.cos(yaw),-math.sin(yaw),0])
 up=np.cross(rr,fw)
 return np.array([rr*math.cos(roll)+up*math.sin(roll),up*math.cos(roll)-rr*math.sin(roll),fw])
def project(p,pts):
 a,b,c=(pixels(p)@(np.array(pts)-p[:3]).T)
 return np.column_stack((100+a*p[6]/c,75-b*p[6]/c))
def solve(fixed=None,step=.317,height=.161):
 # Photo aperture width and step count are known. Retain the gross floor
 # elevation near the existing landing. The six individual treads were
 # estimated from perspective and only loosely constrain the solution.
 goal=np.array([[68.5,78.5],[86.,78.7],[68.5,57.2],[86.,57.4],[92.,108.2],[96.1,86.3],[50.,107.],[66.,85.4],[137.1,110.8],[132.8,86.9]])
 def to(q):
  return q if not fixed else np.r_[q,fixed]
 def features(q):
  x,y,z,yaw,pitch,roll,f,door,c,span,pad=q
  def edge(x,i):return [x,pad+(6-i)*step,.018+i*height]
  return [[u,0,a]for a in [.018+height*6,.018+height*6+door] for u in (.9,-.9)]+[edge(c+l*span*.5,i) for l in (0,1,-1)for i in (1,6)]
 def fun(u):
  p=to(u);x,y,z,yaw,pitch,roll,f,door,c,span,pad=p
  err=project(p,features(p))-goal
  prior=np.array([(f-145.)/16.,(door-2.15)/.19,roll/.037,(z-1.56)/.131])
  return np.r_[err.ravel(),prior]
 guess=[-.8,11.,1.61,-.103,-.031,0.,144.,2.26,-.68,4.124,2.13]
 if fixed:guess=guess[:-len(fixed)]
 opt=least_squares(fun,guess,loss='soft_l1',f_scale=1.3)
 v=to(opt.x);projected=project(v,features(v));err=np.linalg.norm(projected-goal,axis=1)
 assert opt.success
 return dict(rise=height,going=step,pose=v[:7].tolist(),height=v[7],axis=v[8],span=v[9],pad=v[10],fit=projected.round(3).tolist(),median_px=float(np.median(err)),rms_px=float(np.sqrt(np.mean(err**2))))
def run():
 from darwin15_parts import DOOR,Y0,H,T,W,STAIR,PAD,HEAD
 # In 014 the sixth riser is at the leading edge of a 321 mm tread.
 old=solve([2.39,0,3.49,-49.653-.317*5+.321/2-Y0])
 new=solve([HEAD,STAIR-DOOR,W,PAD],step=T,height=H)
 out=dict(source=SRC,image='Darwin Walk / approach, first view (200 x 150)',
          note='Ten manually read points. Model comparison is a fit to one view, not independent validation.',
          legacy=old,adopted=new,unconstrained=solve())
 f=D/'tests/Darwin15/fit.json'
 f.parent.mkdir(exist_ok=True)
 f.write_text(json.dumps(out,indent=2)+'\n')
 print('Median reprojection /px',old['median_px'],new['median_px'])
if __name__=='__main__':run()

