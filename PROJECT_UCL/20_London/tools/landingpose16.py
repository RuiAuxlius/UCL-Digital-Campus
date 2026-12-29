"""Second camera calibration for the Wilkins upper landing.
Use the upper landing photo from UCL Estates as a reference image only.
Pixel convention is from the top left of the published 534 by 378 frame.
"""
from pathlib import Path
import numpy as np,math,json,hashlib,sys
from scipy.optimize import least_squares
from math import sin,cos,pi
R=Path(__file__).resolve().parents[1]
Q=R/'tests/Bentham16'
L=R/'logs/Halls16'
def sha(f):
 with f.open('rb')as a:return hashlib.file_digest(a,'sha256').hexdigest()
def read(f):return json.loads(f.read_text())
def rotation(angle):
 return np.array([[-sin(angle),0.,cos(angle)],[cos(angle),0.,sin(angle)],[0,1.,0]])
def uv(params,xyz):
 x,y,z,a,f,cy=params[:6]
 p=(np.array(xyz)-[x,y,z])@rotation(a)
 return p[:,:2]/np.maximum(-p[:,2:],.001)*[f,-f]+[267,cy]
def landmarks():
 # Reuse physical points from VF 2703 but select them in the second view.
 d=read(L/'Resections.json')['plates'][2]
 m=np.array([p['xyz']for p in d['markers']])
 extra=[[-5.441,30.677,1.228],[-5.441,28.839,1.228]]
 px=[[358,80],[466,55],[365,95],[457,72],[371,103],[451,85],[371,122],[451,111],[474,113],[474,166],[507,174],[516,109],[516,168],[516,193],[463,265],[358,228]]
 return np.r_[m[:14],extra],np.array(px)
def rms(dx):return round(float(np.sqrt(np.mean(np.sum(dx**2,axis=-1)))),4)
def fit(debug=False):
 q0=[-1.35,31.6,2.748,.831,331.,173.]
 lo=[-2.91,29.3,2.37,.266,183.,111.]
 hi=[.98,32.329,3.08,1.217,572.,238.]
 xyz,px=landmarks()
 def err(q):
  return np.r_[(uv(q,xyz)-px).flatten(),(q[-1]-187.)/11.]
 opt=least_squares(err,q0,bounds=(lo,hi),loss='soft_l1',f_scale=2.6,ftol=1e-12,gtol=1e-12)
 q=opt.x
 pix=uv(q,xyz)
 if debug:print(q,'mm=',q[4]/534.*36,'RMS',rms(pix-px),np.c_[px,pix].round(1))
 # Recover sightline intersections at the wall and floor.
 def solve(u,v,k,value):
  direction=rotation(q[3])@[(u-267)/q[4],(q[-1]-v)/q[4],-1.]
  return q[:3]+direction*((value-q[k])/direction[k])
 if debug:
  for i,j in [(98,147),(144,67),(190,147),(179,146),(134,103),(116,191)]:print('window',i,j,solve(i,j,1,26.64).round(3))
  for i,j in [(278,317),(278,198),(8,220),(269,185),(357,169)]:print('guard',i,j,solve(i,j,2,1.228 if j>275 else 2.301).round(3))
  for x in [-3.865,-5.34,-2.05]:
   print('check',x,uv(q,[(x,29.154,2.301),(x,28.22,2.301),(x,26.64,3.26)]))
 return q
def arch(q):
 # Daylight opening approximately 5.55 metres from the camera, with a
 # splayed bay. A single view leaves its true plan and depth ambiguous.
 axis=math.radians(36.)
 obs=np.asarray([[98,147],[190,147],[100,112],[115,80],[133,66],[158,71],[180,96],[187,118]])
 def curve(g):
  x,z,w,h=g
  t=np.linspace(0,pi,401)
  return [x,26.809,z]+np.outer(w*np.cos(t),[cos(axis),sin(axis),0.])+np.outer(h*np.sin(t),[0,0,1])
 def residual(g):
  p=uv(q,curve(g))
  d=np.linalg.norm(obs[2:,None]-p[None],axis=-1).min(1)
  return np.r_[(p[[0,-1]]-obs[:2]).flatten(),d,(g[2]-1.11)*1.4]
 opt=least_squares(residual,[-2.04,2.835,1.21,1.477],bounds=([-2.5,2.6,.82,1.18],[-1.63,3.19,1.73,1.661]))
 x,z,b,h=opt.x
 projected=uv(q,curve(opt.x))
 pairs=[int(np.argmin(np.linalg.norm(projected-p,axis=1)))for p in obs]
 return dict(centre=[round(x,6),26.809,round(z,6)],radii=[round(b,6),round(h,6)],orientation=36.,
      observation=obs.tolist(),stations=pairs,projected=projected[pairs].round(6).tolist(),rms=rms(projected[pairs]-obs))
def pack():
 q=fit();xyz,xys=landmarks();uvs=uv(q,xyz);W=arch(q)
 ref=read(Q/'public.json')['lift3']
 return dict(size=[534,378],url=ref,photo=sha(Q/'lift3.jpg'),source=sha(Path(__file__)),paired=sha(L/'Resections.json'),crop='Full lightbox reference. One image, no differential warp.',
  note='The elevation of the door is derived from 2703. These points are fitted observations. The window depth, wall angle and passage outside the frame are not surveyed.',
  q=q.round(9).tolist(),lens=round(q[4]*36/534.,8),shift=round((q[-1]-189.)/534.,9),basis=rotation(q[3]).round(11).tolist(),
  marks=[dict(xyz=p.tolist(),photo=t.tolist(),projected=v.round(5).tolist())for p,t,v in zip(xyz,xys,uvs)],rms=rms(uvs-xys),window=W)
if __name__=='__main__':
 o=pack();path=L/'Recess.json'
 text=json.dumps(o,ensure_ascii=False,indent=1)+'\n'
 if '--check'in sys.argv:assert text==path.read_text()
 else:path.write_text(text)
 print(o['q'],o['rms'],[(k,o['window'][k])for k in ['centre','radii','rms']])

