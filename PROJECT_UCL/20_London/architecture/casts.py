"""Conservation study • understated, draped sculptural casts on the return.
Not a scan or a claim to reproduce the carving. The cast finish, tunic
pleats, foliate cloak, face details and metal lugs are hand interpretations.
"""
from math import sin,cos,pi,tau,sqrt,exp
import geo as g,portico
from random import Random
from masonry import Surface
PALETTE=dict(pCast='565451',pFoundry='625c54',pSink='413d39',pRub='796c5d',pBloom='62736b',pLeaf='51554f')
def prepare():
 old=portico.statue
 def study(s):
  u=g.GROUP
  g.group('02 Wilkins / 09 Casts / '+('North'if s<0 else'South'))
  old(s);drape(s)
  g.group(u)
 portico.statue=study
def drape(s):
 x0=s*6.425;y0=-4.343;z0=5.061
 def pt(x,y,z):return (x0+s*x,y0+y,z0+z)
 def line(n,pts,r,mat='pFoundry',k=7):
  if type(r)in (float,int):r=[r]*len(pts)
  portico.path_tube(n,[pt(*p)for p in pts],r,mat,k)
 def bump(n,c,size,m='pCast',m1=10):g.sphere(n,pt(*c),size,m,m1,6)
 def cloth(n,col,f,nu,nv,smooth=True):
  verts=[pt(*f(i/nu,j/nv)) for j in range(nv+1)for i in range(nu+1)]
  faces=[(i,i+1,i+2+nu,i+1+nu)[::s]for r in range(nv)for i in range(r*(nu+1),r*(nu+1)+nu)]
  g.mesh(n,verts,faces,col,smooth)
 # The hem is gathered up on the bearing leg, the profile of the belt
 # follows the contrapposto. The little cords are separately chased.
 def tunic(u,v):
  a=(u-.5)*tau-pi*.5
  phase=a+.152*sin(pi*v)+.24*(1.-v)*sin(2*a+s*.3)
  z=.626+.087*cos(a+.147)+.047*sin(a*4+2*s)
  dx=.253-v*.076;dy=.18-.029*v
  lift=.021*sin(phase*13+.25*sin(phase*5))+.009*cos(21*phase+1.7*v)+.0047*sin(33*phase-2.01*v)
  z+=v*(1.101-z)+.019*cos(a+s*.48)
  return .012+(dx+lift)*cos(a),.004+(dy+lift)*sin(a),z
 cloth('Chiton • lower folds','pCast',tunic,112,24)
 for v,w,m in ((.009,.006,'pRub'),(.033,.004,'pFoundry'),(.914,.008,'pBloom'),(.966,.019,'pRub')):
  line('Raised hem',[tunic(i/109,v)for i in range(110)],w,m,6)
 def shoulder(u,v):
  # Fine lateral folds die back under the arm and rise to the clasp.
  a=(u-.5)*tau-pi*.5
  r=.019*(.38+v*.46)*cos(18.*a+.66*sin(4*v)+.412*s)+.011*sin(10*a+3*v)
  z=.989+v*(.425+.075*cos(a-.22*s))+.021*cos(a)
  wt=.157+.081*v+.025*cos(v*pi*2)+.016*sin(a*3+v)
  return .029+(wt+r)*cos(a),.009+(.134+.036*v+r)*sin(a),z
 cloth('Draped torso','pFoundry',shoulder,96,23)
 for w in (0.,.017):
  line('Neck roll',[tuple(t+dz for t,dz in zip(shoulder(i/81,.98),(0,0,w)))for i in range(82)],.011,'pCast')
 # The trailing folds collect at one shoulder. Simulate carved undercuts.
 def fall(u,v):
  a=u*2-1;c=sin(pi*v)
  r=.025*sin(26*u+.85*cos(v*5.24))+.018*sin(13*u+.26*s)
  return .235+(.113+.028*c)*a-.064*v+.036*c+r,.18-.093*v+.012*c+.018*sin(20*u-2*v)+.071*a,.46+v*.969+.092*a*(1-v)**2
 cloth('Himation • return','pCast',fall,34,24)
 for u in (.015,.967):line('Bind',[fall(u,i/28)for i in range(29)],.009,'pRub')
 for j in range(5):
  p=[]
  for i in range(19):
   t=i/18;c=sin(pi*t);p.append((.179-.329*t+.012*j*(1.-t),-.102-.082*c+.018*cos(pi*t),1.454-.273*t-.035*j-.046*c))
  line('Fold',p,[.004+.016*sin(pi*i/18)**.54 for i in range(19)],'pCast',8)
 bump('Clasp',(.187,-.118,1.409),(.038,.021,.036),'pRub')
 bump('Pin',(.187,-.139,1.409),(.018,.007,.017),'pBloom')
 # Weathered palpebral ridges, deeply set planes and tresses.
 x=.022 if s>0 else -.036;d=.018 if s>0 else -.055
 for r in (-1,1):
  xx=x+r*.039-.022
  bump('Inset eye',(xx,-.145+d,1.642),(.026,.01,.011),'pSink')
  line('Eyelid',[(xx+.025*t,-.154+d+.007*t*t,1.643+.006*(1-t*t))for t in (-1,-.6,-.21,.12,.64,1)],.0031,'pRub')
  bump('Corner',(x-.012+r*.014,-.163+d,1.605),(.014,.006,.0045),'pFoundry')
 line('Labrum',[(x-.037+i*.0065,-.164+d,1.588-.001*sin(i*1.54))for i in range(8)],.003,'pSink')
 rng=Random(9183+s)
 for j in range(26):
  a=j/26*tau;startZ=rng.uniform(1.807,1.828);endZ=rng.uniform(1.668,1.692)+.036*sin(a+pi)
  path=[]
  for k in range(18):
   t=k/17;ax=a+.516*(1.-t)+.091*cos(t*5.1*pi+a)
   ray=.036+.084*sin(t*pi*.643)+.006*cos(16*t-a)
   path.append((x+ray*cos(ax),-.026+d+ray*sin(ax),startZ+t*(endZ-startZ)))
  line('Tress',path,[.004+.009*sin(pi*t/17)**.7 for t in range(18)],'pCast'if j%4 else'pRub',6)
 for j in range(8):
  a=j*pi*.25;g.cyl('Fixing',pt(.358*cos(a),.358*sin(a),.036),.019,.012,'pRub',6)
def build():
 for key in list(g.DATA):
  p,c,m,s,b=key
  if c.startswith('02 Wilkins / 09 Casts')and m=='lead':
   v,indices,starts,name=g.DATA.pop(key)
   assert (p,c,'pFoundry' if not s else'pLeaf',s,b) not in g.DATA
   g.DATA[p,c,'pFoundry' if not s else'pLeaf',s,b]=(v,indices,starts,name)
def apply_materials():
 import bpy
 for k in PALETTE:
  m=bpy.data.materials.get(k)
  if not m:continue
  s=Surface(m);q=s.vector(s.p,(1.,1.,.368),-2528,377,'Rain channel')
  a=s.noise(q,6.827,6.3,-2133,451,'Green oxidation')
  b=s.noise(s.p,67.6,3.76,-2174,14,'Pits')
  c=s.map(a,.429,.679,.02,.853,-1512,413,'Exposure',True)
  col=s.mix(c,s.c,(.062,.10,.082,1),-888,631,'Weathered copper')
  rough=s.map(b,.33,.7,.29,.579,-1078,-116,'Scattering')
  s.set(Base_Color=s.snow(col),Roughness=rough,Metallic=.714,Normal=s.bump(b,.23,.0047,-306,-116,'Chasing'))

