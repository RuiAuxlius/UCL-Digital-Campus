"""A second fit of the published seat E photograph, after the new treads.
All units metres and pixels. No photograph is required by the solver.
"""
from circle17 import *
import riser17 as r
from math import cos,sin
def chair(j,i,d):
 x,y,t=r.seat(j,i)
 return [x-d*cos(t),y-d*sin(t),r.height(j)+(.411 if j==4 else .422)]
def solution(sigma_e=4.,end=1):
 G=controls()[:3]
 for j,(label,xy)in enumerate(zip('ABC',((274,464),(184,427),(76,386)))):
  G.append((label+' shield',chair(j,0,.273),xy,1.))
 G.append(('E shield',chair(4,12,-.2825),(296,642),5./sigma_e))
 xyz=np.array([g[1]for g in G]);uv=np.array([g[2]for g in G]);weight=np.array([g[3]for g in G])
 stairs=np.asarray([[7.954,-13.166,9.884],[7.954,-13.107,9.884],[8.039,-13.2038,9.827],[7.955,-12.807,9.676],[8.025,-12.595,9.492]])
 station=line-np.repeat([.42,.84,1.26],2)[:,None]*[0,0,1]
 ini=np.array([7.98,-13.762,10.47,2.52,-.325,0.,761.,540.,407.])
 sigma=[.59,.73,.34,.29,.26,.018,117.,33.,58.]
 def model(u):return ini+sigma*u
 def cost(u):
  p=model(u)
  z=project(p,station)-mid
  a,b=project(p,stairs).T
  # The top of the near wall and handrail end just beyond the picture.
  mask=np.maximum(0,np.minimum(1124-a,858-b))/6.
  return np.r_[((project(p,xyz)-uv)*weight[:,None]/5.).ravel(),z[:,0]/6.,z[:,1]/8.,errors(p)/5.,mask*end,u]
 out=least_squares(cost,np.zeros_like(ini),loss='soft_l1',f_scale=2.,ftol=1.e-10,bounds=(-3,3),max_nfev=200)
 p=model(out.x)
 assert out.success
 q=calibration(p,5./sigma_e)
 q['controls']=[dict(label=t[0],xyz=clip(t[1]),pixel=t[2],fit=clip(m,2))for t,m in zip(G,project(p,xyz))]
 q['door_and_ABC_rmse_px']=rms(np.linalg.norm((project(p,xyz)-uv)[:-1],axis=1))
 q['landing']=clip(project(p,stairs),1)
 q['edge_u_fit_dropped']=clip(project(p,station)[:,0],3)
 q['control_comment']='Screen coordinates from Visual Story page 8. Seven fit marks, continuous railing and stair returns. Projection errors are internal fit, not an independent survey.'
 return q
def test():
 for h in [0,1]:
  for f in (4.,7.,13.,23.):
   q=solution(f,h)
   print(f,h,clip(q['q_local'],3),q['door_and_ABC_rmse_px'],q['controls'][-1]['fit'],q['rail_curve_rmse_px'],q['landing'][0:2])

def near():
 def p(j,i,u,v,h):
  x,y,t=r.seat(j,i)
  # Additional rearward translation at E, if needed.
  return [x-u*cos(t)+v*sin(t),y-u*sin(t)-v*cos(t),r.height(j)+h]
 rows=[
  ('E',p(4,12,-.2825,0.,.411),(296,642)),
  ('foot a',p(4,12,-.28,.117,0.),(263,806)),
  ('foot b',p(4,12,-.28,-.119,0.),(329,748)),
  ('foot c',p(4,11,-.266,.126,0.),(102,728)),
  ('top outside',p(4,12,-.214,.186,.89),(154,495)),
  ('middle',p(4,12,0.,.227,.903),(65,481)),
  ('end arm',p(4,12,-.252,-.15,.563),(299,525))]
 for i in range(11,7,-1):
  rows.append(('D inner '+str(i),p(3,i,.228,.179,.989),[(672,585),(477,539),(323,502),(214,482)][11-i]))
  rows.append(('D outer '+str(i),p(3,i,-.228,.18,.996),[(905,624),(667,585),(471,539),(314,502)][11-i]))
 return rows

def multiple(a1=1.,a2=1.,a3=.185,a4=1.):
 G=controls()[:3]
 for j,(label,xy)in enumerate(zip('ABC',((274,464),(184,427),(76,386)))):
  G.append((label+' shield',np.array(chair(j,0,.273))*[-1,1,1],xy,1.))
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
 print('Q',clip(q,3),'far',rms(np.linalg.norm(project(p,xyz)-uv,axis=1)),'top',rms(errors(p)),'rail',clip(project(p,stairs)[:1],1))
 print('E xy',clip(curve[:7],1),'D',clip(curve[[8,10,12,14]],1))
 return q

for i in (0.,.5,1.2):multiple(a3=i)
