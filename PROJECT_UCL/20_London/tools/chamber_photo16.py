"""A resection of the public visual story using the plan-led auditorium.
The 14 existing observations and the 16 unnamed light centres are unchanged.
The same five checks remain outside the least-squares residual.
"""
from seating16 import *
from pathlib import Path
from scipy.optimize import least_squares
import rays16 as reference
from letterpress16 import read,sha,save,L
PLAN=D/'fronts/theatre16_arc.json'
DOC=L/'TheatreCamera.json'
PHOTO=L.parent/'Resections.json'
def points():
 original=read(PHOTO)['plates'][-1];assert original['id']==2707
 controls=original['markers']
 xyz=[]
 for k in (2,1,0):
  y,x,z,w=DOORS[k]
  h=face(k,-1)
  for sign in (-1,1):
   if k==0 and sign==1:continue
   xyz.append(h.p(sign*(w/2+.091),.156,z+2.355))
  if k:
   xyz.append(h.p(0,.112,z+1.141))
   xyz.append(h.p(0,.181,z+2.489))
 for c in (1,-1,0):xyz.append((CX+c*1.987,CY-15.83,M+.958))
 xyz.append(face(3,-1).p(0,.181,E+2.489))
 x,y=front(-1)
 xyz.append((*at(x+.132,y+.043),U+.172))
 assert len(xyz)==len(controls)
 arc=np.array(original['circle_probe']['observed'])
 sweep=[]
 for t in np.linspace(.41,-1.,220):
  x,y=front(t)
  a,b=front(max(-1.,t-.003))
  c,d=front(t+.003)
  r=atan2(d-b,c-a)
  sweep.append((CX+x-.16*sin(r),CY+y+.16*cos(r),U+.172))
 marks=np.array([u['observed']for u in controls])
 fit=np.array([u['in_fit']for u in controls])
 return original,np.array(xyz),marks,fit,np.array(sweep),arc
def arcerr(p,model,obs):
 w=reference.project(p,model)
 s=np.diff(w,axis=0)
 rays=obs[:,None,:]-w[None,:-1,:]
 h=np.clip((rays*s).sum(2)/np.maximum((s*s).sum(1),.0001),0.,1.)
 e=rays-s*h[:,:,None]
 return e[np.arange(len(obs)),np.argmin((e**2).sum(2),1)]
def room_camera(k,weight=.61):
 original,xyz,uv,keep,locus,arc=points()
 def regular(q):
  x,t,h,*d=q
  a,b,c,_=lowrow(k,x-CX)
  return np.r_[a,b+t,c+h,*d]
 centre=np.r_[4.391,.128,1.288,-2.233,.074,.031,874,663,451]
 sigma=np.r_[1.752,.219,.174,.191,.11,.034,205,114,85]
 def params(v):return regular(centre+sigma*v)
 def residual(v):
  p=params(v)
  try:
   obj=reference.project(p,xyz)-uv
   ap=arcerr(p,locus,arc)
   return np.r_[obj[keep].ravel()/8.8,weight*ap.ravel()/8.8,v]
  except AssertionError:return np.full(59,1e5)
 best=least_squares(residual,np.zeros(9),loss='soft_l1',f_scale=1.43,
  bounds=([-2.5,-1.56,-1.604,-1.9,-1.799,-2.21,-1.53,-2.36,-1.89],[1.36,1.59,2.62,2.28,2.05,2.22,2.22,2.33,1.83]),
  max_nfev=142,ftol=1e-11)
 assert best.success,best
 p=params(best.x)
 e=reference.project(p,xyz)-uv
 arc_distance=np.linalg.norm(arcerr(p,locus,arc),axis=1)
 lens=reference.collect(7,'观众厅 · 马蹄形楼座','以公开许可平面重新布置池座和楼座。门、音控台和灯弧参与定向，楼座转角和上方门灯单独核对。',2696,
   [(m['name'],v.tolist(),m['observed'],m['in_fit'])for m,v in zip(original['markers'],xyz,strict=True)],params=p)
 lens.update(id=2807,row=k+2,plan=sha(PLAN),base=sha(PHOTO),arc=reference.summarise(arc_distance),weights=weight,
  cost=round(best.cost,6),prior=(best.x*sigma+centre).round(8).tolist())
 return lens
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser()
 p.add_argument('--test',action='store_true')
 p.add_argument('--check',action='store_true')
 o=p.parse_args()
 opts=[]
 for k in range(5):
  q=room_camera(k)
  print(k,q['fit']['rms'],q['separate']['rms'],q['arc']['rms'],q['prior'][:3],round(q['lens'],3),q['cost'],[m['delta']for m in q['markers'][-2:]])
  opts.append(q)
 a=min(opts,key=lambda q:q['cost'])
 if not o.test:
  L.mkdir(parents=True,exist_ok=True)
  save(DOC,a,o.check)
  print('Optimum',a['row'],a['eye'],a['shift'])
