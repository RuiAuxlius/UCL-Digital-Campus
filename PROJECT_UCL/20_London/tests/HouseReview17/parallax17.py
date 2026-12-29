"""Assess the page 8 composition using the built shell and the fixed row boundaries.
No reassigning of row widths or seat numbers in the model.
"""
from forumfit17 import *
from pathlib import Path
import argparse
data=json.loads((T/'Flown.json').read_text())
P=np.array(data['q_local'])
screen=np.array(data['screen']['area'])
def xyz(j,i,u,v,h):
 x,y,t=r.seat(j,i)
 return [x-u*cos(t)+v*sin(t),y-u*sin(t)-v*cos(t),r.height(j)+h]
def shell(j,i,u):
 # Project the outer point on the highest lacquered return, as built in chairs17.trim
 # and fronts/theatre16_chairs.profile. Circle D has nominal 550 mm seats.
 f=(1. if j!=4 or i<0 else 520./550.)
 raw=.228*u
 z=.903-.013*u**12
 ht=min(1.,max(0.,(z-.433)/.459))
 width=f*raw*(1.+.067*ht**.393)
 dep=.227-.046*u*u+.036*ht**1.25-(.018*ht+.006)*(raw/.23)**2
 h=z+.007*ht*((raw/.23)**2-.4)+(.1 if j!=4 else 0.)
 return xyz(j,i,width,dep,h)
def marks():
 E=np.array([xyz(4,12,-.2825,0.,.411),
             xyz(4,12,-.279,.166,.005),
             xyz(4,12,-.279,-.163,.005),
             xyz(4,11,-.268,.166,.005),
             shell(4,12,-1.),shell(4,12,0.),xyz(4,12,-.257,-.15,.609)])
 V=np.array([[296.,642.],[263,805],[329,748],[102,729],[154,495],[65,481],[299,525]])
 return E,V
Eg,Ev=marks()
Dn=np.array([shell(3,j,u)for j in range(11,7,-1)for u in (1.,-1.)])
# Outline checks fall outside the original fit.
Dmid=np.array([shell(3,i,0.)for i in range(11,7,-1)])
Duv=np.array([[790.,613.],[568.,570.],[395.,531.],[266.,500.]])
Cg=np.array([shell(2,i,-1.) for i in range(12,9,-1)])
printq=lambda x: np.asarray(x).round(2).tolist()
def residuals(p):
 e=project(p,G[:6])-a[:6]
 k=project(p,station)-mid
 return [e,errors(p)[:,None],k,project(p,corners)-surf,throw(p,screen).reshape(-1,2),
       project(p,Eg)-Ev,project(p,Dn)-Dd,project(p,Dmid)-Duv]
def scores(p):
 return dict(zip(['far','rail','side','portal','screen','E','D','unfitted_D'],[round(float(group_error(z)),3) for z in residuals(p)]))
def solvefixed(weight=1.,mask=True,show=False):
 def fun(u):
  p=P+u*sigma
  l=project(p,stairs)
  outline=np.maximum(0.,np.minimum(1100.-l[:,0],831.-l[:,1]))
  Gc,rail,S,sc,t,E,D,Q=residuals(p)
  return np.r_[Gc.ravel()/6.,rail.ravel()/5.,S.ravel()/9.,sc.ravel()/11.,t.ravel()/11.,
        E.ravel()/16.*weight,D.ravel()/15.*weight,outline/8.*float(mask),u*.85]
 out=least_squares(fun,np.zeros(9),max_nfev=160,loss='soft_l1',f_scale=2.,ftol=1e-9,bounds=(-3.75,3.75))
 p=P+out.x*sigma
 if show:
  print(weight,mask,printq(p),scores(p))
  print("stair",printq(project(p,stairs)[:1]),"C",printq(project(p,Cg)))
 return p

def nudge(v,q,d):
 """Move the observed end of a row by translation in local xy and a yaw."""
 c=np.asarray(r.seat(q,r.CIRCLE[q]-1))
 dx,dy,theta=d
 M=np.eye(3);M[:2,:2]=[[cos(theta),sin(theta)],[-sin(theta),cos(theta)]]
 pivot=np.r_[c[:2],0.]
 return (v-pivot)@M+pivot+[dx,dy,0.]
def solveFree(mask=True,show=True,compact=False):
 scal=np.r_[sigma,[.20,.29,.14,.07,.07,.04]]
 if compact:scal[12:]=[.008,.013,.001]
 def model(u):
  m=u*scal
  return P+m[:9],m[9:12],m[12:]
 def fun(u):
  p,er,dr=model(u)
  l=project(p,stairs)
  outline=np.maximum(0.,np.minimum(1100.-l[:,0],831.-l[:,1]))
  Gc,rail,S,sc,t,*_=residuals(p)
  E=project(p,nudge(Eg,4,er))-Ev
  D=project(p,nudge(Dn,3,dr))-Dd
  return np.r_[Gc.ravel()/6.,rail.ravel()/5.,S.ravel()/9.,sc.ravel()/11.,t.ravel()/11.,
        E.ravel()/10.,D.ravel()/10.,outline/8.*float(mask),u]
 out=least_squares(fun,np.zeros(15),max_nfev=160,loss='soft_l1',f_scale=2.,ftol=1e-9,bounds=(-3.75,3.75))
 p,er,dr=model(out.x)
 if show:
  print('pose',printq(p),'E',printq(er),'D',printq(dr))
  print('fit',printq([group_error(x)for x in residuals(p)[:5]]+[group_error(project(p,nudge(g,i,v))-k)for g,i,v,k in [(Eg,4,er,Ev),(Dn,3,dr,Dd),(Dmid,3,dr,Duv)]]))
  print('E feet & arm',printq(project(p,nudge(Eg,4,er))),'C',printq(project(p,Cg)))
 assert out.success
 return p,er,dr


def support(q,offset):
 from shapely.geometry import Point, Polygon
 edge=Polygon(r.tier(1,q))
 k=r.CIRCLE[q]
 # A conservative foot envelope identical to the riser test, not a full swept volume.
 sample=np.array([xyz(q,i,a,b,0.)for i in range(k)for a in (-.276,-.209,.209,.276)for b in (-.133,0.,.19)])
 points=nudge(sample,q,offset)[:,:2]
 signed=[edge.exterior.distance(Point(x))*(1 if edge.covers(Point(x))else -1)for x in points]
 return dict(tested=len(signed),outside=sum(x<0 for x in signed),margin_mm=round(1000*min(signed),3),min_centre_mm=round(float(points[:,0].min()*1000.),2))
def bench(p,er,dr):
 E=nudge(Eg,4,er);D=nudge(Dn,3,dr)
 Pts=nudge(Dmid,3,dr)
 score=scores(p)
 for key,cloud,obs in [('E',E,Ev),('D',D,Dd),('unfitted_D',Pts,Duv)]:score[key]=round(float(group_error(project(p,cloud)-obs)),3)
 return dict(camera=clip(p,6),E_xy_yaw=clip(er,6),D_xy_yaw=clip(dr,6),reprojection_px=score,
     D_footprint=support(3,dr),E_footprint=support(4,er),unfitted_rim=clip(project(p,Pts),2))
def publish():
 modes={'published':bench(P,[0.]*3,[0.]*3),'camera_only':bench(solvefixed(),[0.]*3,[0.]*3)}
 for name,flag in [('unconstrained_E',True),('both_moved',False)]:
  p,e,d=solveFree(show=False,compact=flag)
  modes[name]=bench(p,e,d)
 source=data['photo']
 notes=dict(measurement=source,diagram='https://www.bloomsburytheatre.com/sites/default/files/2026-01/Bloomsbury%20Theatre%20Visual%20Story.pdf#page=13',
  constraints='Keep 13 seats in each half of E and 12 in D, the centre aisle and the Camden treads. Right bank only. Local XY in metres. Last offset is yaw in radians.',
  method='Fresh measurements of four candidate D midpoints in the same image, not fitted. They are correlated with the earlier endpoints. The rigid offsets estimate how much movement a simple fit asks for. A negative foot margin disqualifies a rigid layout, not every alternative geometry.',
  not_issued='Studies only. Neither moved arrangement is used for a camera, exported seating chart, or render.',
  D_midpoints_px=printq(Duv),right_half_ABC=[14,14,13],fits=modes)
 for key,r0 in modes.items():
  print(key,r0['reprojection_px']['D'],r0['E_footprint'],r0['D_footprint']['outside'])
 assert modes['published']['E_footprint']['outside']==modes['published']['D_footprint']['outside']==0
 assert all(modes[x]['D_footprint']['outside']+modes[x]['E_footprint']['outside']>0 for x in ('unconstrained_E','both_moved'))
 name=T/'Parallax.json'
 if args.check:assert json.loads(name.read_text())==notes
 else:name.write_text(json.dumps(notes,ensure_ascii=False,indent=1)+'\n')
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--check',action='store_true')
 args=ap.parse_args();publish()
