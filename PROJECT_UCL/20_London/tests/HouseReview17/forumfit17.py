"""Same room and row counts. Revisit the p.8 perspective with more emphasis
on the E chair and the flown image. Use curtain-side references independently
from the chair and the wing wall. All controls are visual estimates only.
"""
from sight17 import *
from scipy.optimize import least_squares
from math import pi,tau
from pathlib import Path
old_cam=json.loads((T/'Landing.json').read_text())
origin=np.array([-2.018,75.457,0.])
key=np.array(old_cam['q_local'])
d=near()
G=np.array([o['xyz']for o in old_cam['controls']])
a=np.array([o['pixel']for o in old_cam['controls']])
Dg=np.array([o['xyz']for o in old_cam['D_candidates']])
Dd=np.array([o['pixel']for o in old_cam['D_candidates']])
station=line-np.repeat([.42,.84,1.26],2)[:,None]*[0,0,1]
# width band and stage corners from the p. 8 shot
panel=np.array([[870.,393.],[898.,212.]])
corners=np.array([[-6.362,73.866-75.457,3.187],[-4.565,75.221-75.457,3.187]])
surf=np.array([[678.,457.],[779.,468.]])
sigma=np.array([.31,.29,.19,.12,.17,.014,68.,41.,66.])
def throw(p,u):
 x,y,z,h=u
 pt=np.array([[-x*.5,y,z],[-x*.5,y,z+h],[x*.5,y,z],[x*.5,y,z+h]])-[0.,75.457,0.]
 uv=project(p,pt);lo,top,r,q=uv
 cross=lambda a,b:a[1]+(b[1]-a[1])*((1079-a[0])/(b[0]-a[0]))
 return np.r_[(uv[:2]-panel).ravel(),cross(lo,r)-452.,cross(top,q)-221.]
def group_error(x):
 return rms(np.linalg.norm(x,axis=1))
def diff(p,t):
 b=project(p,G)-a
 cd=project(p,Dg)-Dd
 edge=project(p,station)-mid
 plane=project(p,corners)-surf
 rs=throw(p,t).reshape(-1,2)
 return dict(control=group_error(b[:6]),rail=rms(errors(p)),E=group_error(b[6:]),D=group_error(cd),slips=group_error(edge),portal=group_error(plane),screen=group_error(rs))
stairs=np.asarray([[7.954,-13.166,9.884],[7.954,-13.107,9.884],[8.039,-13.2038,9.827],[7.955,-12.807,9.676],[8.025,-12.595,9.492]])
def fit(E=1.,chair=.4,bias=1.,loud=True):
 def cost(q):
  v=q[:9];p=key+v*sigma
  aperture=q[9:]
  e=project(p,G)-a
  k=project(p,station)-mid
  cd=project(p,Dg)-Dd
  l=project(p,stairs)
  wire=np.maximum(0.,np.minimum(1124.-l[:,0],857.-l[:,1]))
  return np.r_[wire/4.,e[:6].ravel()/6,errors(p)/4.,k[:,0]/8.,k[:,1]/11.,
      (project(p,corners)-surf).ravel()/12.,e[6:].ravel()*E/14.,cd.ravel()*chair/22.,
      throw(p,aperture)/7.,v*bias,(aperture-[8.97,77.55,5.21,3.77])/[.4,.52,.6,.31]]
 q0=np.r_[np.zeros(9),9.,77.43,5.21,3.77]
 result=least_squares(cost,q0,bounds=(np.r_[[-2.2]*9,6.93,77.18,3.99,3.36],np.r_[[2.2]*9,9.15,78.66,5.74,5.15]),max_nfev=188,
     loss='soft_l1',f_scale=2.,ftol=1e-9)
 p=key+result.x[:9]*sigma;u=result.x[9:]
 if loud:print(E,chair,diff(p,u),np.round(p[:3],3),np.round(u,3))
 return p,u

def release():
 p,u=fit(.9,.56)
 print('Guard',project(p,stairs))
 result=calibration(p,1.)
 result.pop('controls')
 measured=diff(p,u)
 assert measured['control']<12 and measured['rail']<3 and measured['E']<46 and min(project(p,stairs)[:,0])>1100.
 assert .01<u[0]/2<4.565 and u[3]<=5.15
 marks=old_cam['controls']+old_cam['D_candidates']
 def foot(a,z=3.187):
  x,y=a
  v=matrix(*p[3:6])@np.r_[x-p[7],p[8]-y,-p[6]]
  return clip(p[:3]+origin+v*((z-p[2])/v[2]),6)
 targets=[dict(label=name,mark=xy,world=foot(xy))for name,xy in [('house left tub',[922,529]),('house right tub',[998,560]),('oak top',[943,552])]]
 source=json.loads((T/'CircleCamera.json').read_text())['sources'][1]
 result.update(stair_projection=clip(project(p,stairs),2),camera_fit=measured,baseline=diff(key,u),furniture=targets,
    screen=dict(annotations=[[870,393],[898,212],[1079,452],[1079,221]],area=clip(u,6),error=clip(throw(p,u),3),
     description='Effective blue crop on flown black, assuming a level centreline. Only the left edge and partial horizontal edges are in frame. The maximum projection surface is a limit, not the photographed crop.'),
    photo=source,controls=[dict(label=t['label'],xyz=t['xyz'],xy=t['pixel'],fit=clip(project(p,[t['xyz']])[0],2))for t in marks],
    limits='The controls belong to the same source image. The front chairs and the door fit have separate weights. The presumed D crests are weak candidates only and do not register. Furniture footprints are estimates on an assumed continuous level stage.')
 fn=T/'Flown.json';fn.write_text(json.dumps(result,ensure_ascii=False,indent=1)+'\n')
 print(targets)
if __name__=='__main__':release()
