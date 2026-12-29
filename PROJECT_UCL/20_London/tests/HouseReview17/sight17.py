"""A second fit of the published seat E photograph, after the new treads.
All units metres and pixels. No photograph is required by the solver.
"""
from circle17 import *
import riser17 as r
from math import cos,sin
def chair(j,i,d):
 x,y,t=r.seat(j,i,-1)
 return [-x+d*cos(t),y-d*sin(t),r.height(j)+(.411 if j==4 else .422)]
def near():
 def p(j,i,u,v,h):
  x,y,t=r.seat(j,i)
  return [x-u*cos(t)+v*sin(t),y-u*sin(t)-v*cos(t),r.height(j)+h]
 rows=[
  ('E',p(4,12,-.2825,0.,.411),(296,642)),
  ('foot a',p(4,12,-.28,.166,0.),(263,806)),
  ('foot b',p(4,12,-.28,-.163,0.),(329,748)),
  ('foot c',p(4,11,-.266,.16,0.),(102,728)),
  ('top outside',p(4,12,-.229,.201,.894),(154,495)),
  ('middle',p(4,12,0.,.263,.9),(65,481)),
  ('end arm',p(4,12,-.252,-.15,.609),(299,525))]
 for i in range(11,7,-1):
  rows.append(('D inner '+str(i),p(3,i,.228,.179,.989),[(672,585),(477,539),(323,502),(214,482)][11-i]))
  rows.append(('D outer '+str(i),p(3,i,-.228,.18,.996),[(905,624),(667,585),(471,539),(314,502)][11-i]))
 return rows
def multiple(a1=.61,a2=1.24,a3=.244,a4=1.):
 G=controls()[:3]
 for j,(label,xy)in enumerate(zip('ABC',((274,464),(184,427),(76,386)))):
  G.append((label+' shield',chair(j,0,.273),xy,1.))
 xyz=np.array([g[1]for g in G]);uv=np.array([g[2]for g in G])
 stairs=np.asarray([[7.954,-13.166,9.884],[7.954,-13.107,9.884],[8.039,-13.2038,9.827],[7.955,-12.807,9.676],[8.025,-12.595,9.492]])
 station=line-np.repeat([.42,.84,1.26],2)[:,None]*[0,0,1]
 ini=np.array([8.358,-14.74,10.66,2.52,-.325,0.,761.,540.,407.])
 sigma=np.array([.59,.73,.34,.29,.26,.011,117.,33.,58.])
 def model(u):return ini+sigma*u
 def cost(u):
  q=model(u);p=q[:9]
  z=project(p,station)-mid
  a,b=project(p,stairs).T
  mask=np.maximum(0,np.minimum(1120-a,857-b))/8.
  w=near();curve=project(p,[pt[1]for pt in w])-[pt[2]for pt in w]
  weights=np.r_[1./6.,np.ones(3)*a1/20.,np.ones(3)*a2/15.,np.ones(8)*a3/26.]
  return np.r_[((project(p,xyz)-uv)/4.).ravel(),z[:,0]/6.,z[:,1]/8.,errors(p)/5.,mask*a4,u,(curve*weights[:,None]).ravel()]
 out=least_squares(cost,np.zeros_like(ini),loss='soft_l1',f_scale=2.,ftol=1.e-8,bounds=(-3,3),max_nfev=200)
 q=model(out.x);p=q[:9]
 w=near();curve=project(p,[pt[1]for pt in w])-[pt[2]for pt in w]
 result=calibration(p,5./6.)
 marks=[(name,xyz,xy)for name,xyz,xy,w0 in G]+w[:7]
 R=[dict(label=t,xyz=clip(x),pixel=uv,fit=clip(project(p,[x])[0],2))for t,x,uv in marks]
 def error(k):return rms([np.linalg.norm(np.subtract(a['fit'],a['pixel']))for a in k])
 # Keep the uncertain row assignment separate from the marked E foot.
 R2=[dict(label=t,xyz=clip(x),pixel=xy,fit=clip(project(p,[x])[0],2))for t,x,xy in w[7:]]
 result.update(controls=R,D_candidates=R2,D_candidate_rmse_px=error(R2),door_and_ABC_rmse_px=error(R[:6]),E_points_rmse_px=error(R[6:]),landing=clip(project(p,stairs),1),
    edge_u_fit_dropped=clip(project(p,station)[:,0],3),control_comment='Updated treads. Original image 1080 x 810, 13 fit marks, two rail traces and 8 weakly weighted crest candidates. In-sample fit, not a survey. D upper contours remain uncertain in the foreground.')
 print(result['door_and_ABC_rmse_px'],result['rail_curve_rmse_px'],result['E_points_rmse_px'],result['q_local'])
 return result
if __name__=='__main__':
 q=multiple()
 dest=T/'Landing.json'
 assert q['door_and_ABC_rmse_px']<16 and q['rail_curve_rmse_px']<5.
 dest.write_text(json.dumps(q,indent=1,ensure_ascii=False)+'\n')
