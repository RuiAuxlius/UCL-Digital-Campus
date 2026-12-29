"""Three complementary views. Estimate only cameras, never distort the mesh.

Measured coordinates are recorded in inspection grids, independent of
download size. These are design comparisons, not survey or validation points.
Labels beginning ! identify a spot not used to select that camera.
"""
from pathlib import Path
import sys,json,numpy as np,math
from scipy.optimize import least_squares
from lantern_fit import frame
HERE=Path(__file__).resolve().parent
pi=math.pi
def fit(title,link,grid,ev,measured,guess,sigma):
 w,h=grid
 key,world,px=zip(*measured)
 world=np.array(world);px=np.array(px);chosen=np.array([not t.startswith('!') for t in key])
 def project(a):
  x,y,z=((world-a[:3])@frame(a).T).T
  return np.c_[w*.5+x*a[-1]/z,h*.5-y*a[-1]/z]
 def objective(a):
  delta=project(a)-px
  return np.r_[delta[chosen].ravel(),(a-guess)/sigma*5.2]
 best=least_squares(objective,guess,loss='soft_l1',f_scale=8,x_scale='jac',max_nfev=400)
 assert best.success
 a=best.x;uv=project(a)
 assert np.all(((world-a[:3])@frame(a).T)[:,2]>.1)
 res=np.linalg.norm(uv-px,axis=1)
 return dict(title=title,photo=link,grid=grid,ev=ev,initial=guess,camera=a.tolist(),sigma=sigma,
   labels=key,marks=world.tolist(),readings=px.tolist(),reprojected=uv.tolist(),
   fit_points=int(chosen.sum()),rms_px=float(np.mean(res[chosen]**2)**.5),
   checks_px={label:round(float(diff),3) for label,diff in zip(key,res)if label.startswith('!')})
def arch():
 # The photograph is square. The right-hand wall sits in front of the left
 # wall in the source. Objects inside the floor are checked separately.
 pts=[]
 def add(label,x,y,z,u,v):
  pts.append((label,[x,y-6.59,z],[u,v]))
 for side,u,V in ((1,94,393),(-1,478,392)):
  y=2.015*side
  add('Newel cap '+str(side),113.576,y,1.254,u,296 if side>0 else 299)
  add('Coping '+str(side),113.573,y,.479,u,V)
  add('Ramp cheek '+str(side),113.574,y,-.061,u,434 if side>0 else 428)
 add('Crown',109.15,0,2.343,296,54)
 for sign in (1,-1):
  add('Lamp bezel '+str(sign),109.768,1.493*sign,-.429,2 if sign>0 else 568,606 if sign>0 else 597)
 for label,x,y,u,v in [('L',112.467,1.278,148,456),('R',112.467,.284,244,456),
                     ('l',113.915,1.278,172,415),('r',113.915,.284,257,415)]:
  add('!Plate '+label,x,y,-.523+(x-108.877)*.548/5.594+.005,u,v)
 # Constrain the long street vanishing point.
 add('Street centre',995,-.015,1.119,313,306)
 return fit('The ramp to Malet Place','https://soundcloud.com/uclsound/malet-place-archway',[616,616],.987,pts,
   [106.7,-6.79,1.126,pi*.5,.012,.001,610.],[.53,.32,.142,.095,.068,.032,115.])
def darwin():
 from darwin15_front import PORTAL,PORCH_W,OPEN_W,PIER_X
 pts=[]
 def add(label,u,d,z,x,y):pts.append((label,PORTAL.p(u,d,z),[x,y]))
 for s,p,t,o,b,r,a,g,m,h,j,k in [
     (-1,63,10,62,400,181,74,181,387,241,201,124),
     (1,625,54,618,394,510,93,505,381,425,208,574)]:
  add('Coping '+str(s),s*PORCH_W/2,1.425,5.677,p,t)
  add('Plinth '+str(s),s*PORCH_W/2,1.244,.006,o,b)
  add('Spring '+str(s),s*OPEN_W/2,1.251,4.911,r,a)
  add('Jamb '+str(s),s*OPEN_W/2,1.246,.114,g,m)
  add('Screen '+str(s),s*1.581,.339,3.087,h,j)
  add('!Notice '+str(s),s*PIER_X,1.29,2.86,k,200 if s<0 else 213)
 add('Lower left',-1.582,.279,.126,241,374)
 add('Lower right',1.582,.279,.126,425,374)
 add('!Lintel',0,.319,3.336,332,195)
 return fit('Darwin Building • Gower Street','https://viewer.mapme.com/d1ed4db2-1873-4dfb-b3b1-892a0e0341f4',
  [640,428],.871,pts,[169.52,-76.38,1.423,.127,.139,0.,560.],[1.47,3.4,.39,.153,.119,.043,159.])
def cabinet():
 from making15_library import SHELVES,BAY as W
 pts=[]
 # The shelf front and back are at different depths. The published
 # frontal still is close to orthographic at the height of the gloves.
 def add(label,u,d,z,x,y):
  a,b,z=SHELVES.p(4*W+u,d,z)
  pts.append((label,[185.518-a,-11.946-b,z],[x,y]))
 for i,x in enumerate((1,132,264,393,523)):
  add('Top '+str(i),i*W,.075,2.157,x,82)
  if i!=3:add('Middle '+str(i),i*W,.075,1.55,x,207)
 add('Base left',0,.075,.939,0,341);add('Base right',4*W,.075,.939,525,341)
 add('Vase lip',1.5*W,-.28,2.496,195,16)
 add('Glass edge',2.35*W,.009,1.857,310,143)
 add('!Gloves',2.235*W,-.205,1.193,292,285)
 add('!Quartz',1.129,-.151,1.727,235,179)
 return fit('The specimen cabinet','https://www.instituteofmaking.org.uk/materials-library/about',
  [527,344],-.26,pts,[177.23,-17.462,1.718,-pi*.5,0.,0.,610.],[.435,.115,.144,.044,.04,.022,140.])
def write():
 records={i:b()for i,b in [(2526,arch),(2527,darwin),(2528,cabinet)]}
 for i,r in records.items():print(i,round(r['rms_px'],2),np.round(r['camera'],4),r['checks_px'])
 (HERE/'detail_fit.json').write_text(json.dumps(records,indent=1,ensure_ascii=False)+'\n')
if __name__=='__main__':write()
