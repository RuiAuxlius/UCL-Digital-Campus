"""Wilkins cupola. Cut-away structure derived from Survey of London fig 56,
silhouette + local datum fit in tools/crown_profile.py. Micro-details are
reconstructions. Groups may be hidden individually for a construction study.
"""
from math import cos,sin,pi,sqrt,tau,asin,acos
import json,random
from pathlib import Path
import geo as g
from campus_api import camera
import portico
Y=15.5;P=tau/16;RNG=random.Random(1949)
Q=json.loads((Path(__file__).resolve().parents[1]/'survey/crown.json').read_text())['adopted']
R=Q['radius'];Z=Q['base'];C=Q['neck'];F=Q['tip']
T=acos(1.156/R);H=(C-.263-Z)/sin(T)
PALETTE=dict(crBoard='78614d',crLath='8d6d51',crBrick='73534a',crMortar='95816e',crStone='b0aba0',crSkirt='89837a',
 crFillet='c5beac',crChase='575552',crRebate='4c4942',crEbony='332f2c',crDross='4e4e50',crFlute='747476',
 crCurl='949493',crFlashing='868483',crPearl='b3b1ac',crField0='aba9a7',crField1='aba9a6',crField2='b8b4af',
 crField3='a2a19f',crField4='a5a4a0',crField5='b4b1ac',crCone='8b806b',crStud='807461')
G='02 Wilkins / 08 Crown / '
def omit(group,name,mat,center,size):
 return ((group=='02 Wilkins / 05 Drum and glazed cupola' and name not in ('Drum','Drip')) or
    (group=='02 Wilkins / 06 Lantern and flag' and center[2]>26.98))
def pt(r,a,z):return (r*cos(a),Y+r*sin(a),z)
def dome(t,a,h=0):
 # t measured along the elliptic quadrant. h is offset along the normal.
 c=cos(t*T);s=sin(t*T)
 n=h/sqrt((c*H)**2+(s*R)**2)
 return pt((R+H*n)*c,a,Z+(H+R*n)*s)
def ring(n,pr,m,num=128,s=False):
 portico.rings_mesh(n,[[pt(r,i*tau/num,z) for i in range(num)] for r,z in pr],m,s,False)
def roll(n,z,r,w,m,N=128,k=8):g.torus(n,(0,Y,z),r,w,m,N,k)
def patch(n,fun,nu,nv,m,s=True):
 row=nu+1;v=[fun(i/nu,j/nv) for j in range(0,nv+1)for i in range(0,row)]
 f=[(r+i,r+i+1,r+i+1+row,r+i+row)for r in range(0,nv*row,row)for i in range(nu)]
 g.mesh(n,v,f,m,s)
def ribbon(n,a,m,profile,ny=36,t0=0,t1=1):
 # Offset from centreline in units of one full bay.
 nv=len(profile)
 v=[dome(t0+(t1-t0)*i/ny,a+P*u,h)for i in range(ny+1)for u,h in profile]
 f=[(r+j,r+j+1,r+j+nv+1,r+j+nv) for r in range(0,ny*nv,nv) for j in range(nv-1)]
 g.mesh(n,v,f,m,True)
def structure():
 g.group(G+'01  /  Brick support cone')
 ring('Loadbearing cone',[(5.552,18.876),(5.243,21.25),(4.682,21.44),(1.127,27.656),(.915,28.18),(.782,28.18),(.926,27.66),(4.467,21.438),(4.974,21.247),(5.283,18.876)],'crBrick')
 for k in range(17):
  u=(k+.5)/17;roll('Bed line',21.44+u*6.216,4.676-u*3.556,.014,'crMortar',80,4)
 ring('Seating ring',[(5.111,21.128),(5.411,21.324),(5.414,21.412),(5.348,21.472),
    (5.346,21.523),(5.296,Z-.094),(5.316,Z-.046),(5.313,Z+.011),(4.895,Z+.011),(4.897,21.227)],'crSkirt',160)
 roll('Seat roll',Z-.066,5.309,.039,'crFlashing')
 g.group(G+'02  /  Laminated ribs • 1949')
 for k in range(32):
  a=k*P/2;w=.034 if k%2==1 else .022
  ribbon('Oak lamina',a,'crLath',[(w,-.038),(-w,-.038),(-w,-.186),(w,-.186),(w,-.038)],24)
  for j in range(1,19):
   t=j/19
   b=P*.25
   g.beam('Bent lath',dome(t,a,-.071),dome(t,a+b,-.071),.033,'crBoard',4)
   g.beam('Bent lath',dome(t,a+b,-.071),dome(t,a+2*b,-.071),.033,'crBoard',4)
  if k%2==1:
   g.beam('Knee',dome(.212,a,-.127),pt(4.451,a,21.161),.059,'crBoard',4)
   g.beam('Knee',dome(.083,a,-.127),pt(3.815,a,22.628),.059,'crBoard',4)
   g.beam('Radial stay',dome(.477,a,-.127),pt(2.716,a,24.711),.05,'crBoard',4)
 patch('Continuous boarding',lambda u,v:dome(v,-u*tau,-.036),144,31,'crBoard')
def envelope():
 g.group(G+'03  /  Lead gores and cross rolls')
 for k in range(16):
  a=k*P
  # The visible transverse joints follow chords of the timber backing.
  for j in range(22):
   t0=j/22;t1=(j+1)/22
   if j>19:t1=min(t1,1)
   slip=RNG.uniform(-.002,.002)
   def sheet(u,v):
    t=t0+v*(t1-t0);fold=.016*(1.-v)**5-.006*(sin(pi*u)**2)*sin(pi*v)
    return dome(t,a+(u-.5)*.657*P,fold+.004+slip)
   patch('Struck sheet',sheet,9,3,'crField%d'%RNG.randrange(6))
   patch('Underfold',lambda u,v:dome(t0+.0082*(v-.53),a+(u-.5)*.67*P,.009+.015*sin(v*pi)),8,2,'crDross')
   patch('Rolled lap',lambda u,v:dome(t0+.0052*(v-.5),a+(u-.5)*.67*P,.016+.017*sin(v*pi)),8,3,'crCurl')
  for s in (-1,1):
   for i in range(10):
    t=(i+.44)/10
    g.sphere('Clip head',dome(t,a+s*.295*P,.013),(.013,.013,.013),'crStud',6,3)
 g.group(G+'04  /  Standing seams and guilloche')
 for k in range(16):
  a=(k+.5)*P
  ribbon('Run-off shadow',a,'crDross',[(-.193,-.007),(-.175,.055),(.175,.055),(.193,-.007)])
  ribbon('Raised fascia',a,'crFlute',[(-.137,.043),(-.122,.103),(-.094,.126),(.094,.126),(.122,.103),(.137,.043)])
  for s in (-1,1):
   ribbon('Hollow roll',a+s*.138*P,'crCurl',[(-.028,.054),(-.024,.151),(-.017,.177),(0,.186),(.018,.174),(.025,.158),(.028,.054)])
   ribbon('Casing return',a+s*.081*P,'crDross',[(-.009,.119),(0,.144),(.009,.119)])
   ribbon('Solder bead',a+s*.165*P,'crPearl',[(-.004,.076),(0,.121),(.005,.076)],32)
  # Crossed, cambered fillets around individual cabochons.
  for s in (-1,1):
   def plait(u,v):
    t=.011+v*.817;phase=v*pi*14
    lane=s*.053*sin(phase)+.029*(u-.5)
    return dome(t,a+P*lane,.122+.042*max(sin(u*pi),0.)**.677+.011*s*cos(phase))
   patch('Braided lead',plait,5,140,'crCurl')
  for j in range(14):
   t=.011+.817*(j+.5)/14
   patch('Chased bosses',lambda u,v:dome(t+.013*(2*v-1),a+P*.039*(2*u-1)*sin(v*pi),.125+.048*sin(pi*u)*sin(v*pi)),5,5,'crPearl')
  # Repoussé palm at foot and the lapped ends under the crest.
  for m in range(5):
   h=(m-2)*.5;b=.067-.022*abs(h)
   def palm(u,v):
    p=sin(pi*v)**.62
    return dome(.003+b*v,a+(.131*h*(v**.68)+(u-.5)*.082*p)*P,.157+.096*p*(1.-abs(2*u-1)*.56))
   patch('Acanthus',palm,4,7,'crFlashing'if m%2 else'crPearl')
def crown():
 g.group(G+'05  /  Scallop and dentil course')
 # Shell courses sweep down in alternating soft scallops across the upper gores.
 ring('Collar',[(1.756,C-.512),(1.414,C-.34),(1.286,C-.283),(1.275,C+.024),(1.02,C+.059)],'crDross')
 for i in range(48):
  a=tau*i/48;b=tau/48
  def petal(u,v):
   t=.876+.026*(2*u-1)**2;flute=(.022+.098*sin(u*pi)**.7)*(.996-v*.59)
   return dome(t+(1-t)*v,a+b*(u-.5),.133+flute+.053*sin(v*pi))
  patch('Scallop',petal,7,7,'crCurl' if i%2 else'crFlashing')
  def fold(u,v):
   t=.876+.026*(2*u-1)**2
   return dome(t-.004*sin(v*pi),a+b*(u-.5),.133+.022+.098*sin(u*pi)**.7-.271*v)
  patch('Scallop underturn',fold,7,4,'crFlute')
  def shell(u,v):
   t=.927+.018*(2*u-1)**2
   return dome(t+.04*v,a+b*u,.233+.107*sin(u*pi)**.65+.018*sin(v*pi))
  patch('Purl',shell,6,4,'crFlashing')
  def foldTop(u,v):
   t=.927+.018*(2*u-1)**2
   return dome(t-.004*sin(v*pi),a+b*u,.233+.107*sin(u*pi)**.65-.165*v)
  patch('Turn in',foldTop,6,3,'crFlute')
  def tongue(u,v):
   return pt(1.219+.185*sin(pi*.5*v)**3+.076*sin(pi*u)*(.434+v*.566),a+b*(u-.624)*.933,C-.205+.162*v)
  patch('Water-leaf',tongue,5,6,'crChase')
  g.box('Dentil',pt(1.448,a,C-.024),(.174,.099,.146),'crChase',a,.008)
 ring('Corona',[(1.21,C-.091),(1.376,C-.075),(1.377,C-.035),(1.475,C-.02),(1.489,C+.092),(1.501,C+.146),(1.478,C+.162),(1.128,C+.169),(1.123,C+.236)],'crFlute',160)
 for r,z,w,m in ((1.473,.124,.028,'crCurl'),(1.49,.038,.016,'crPearl'),(1.145,.202,.027,'crSkirt')):
  roll('Fillet',C+z,r,w,m)
 g.group(G+'06  /  Portland lantern')
 D=F-C;z0=C+.225;h=(D-.225)/3.19
 f=lambda z:z0+z*h
 ring('Lantern ashlar',[(1.145,f(0)),(1.141,f(.062)),(.983,f(.11)),(.975,f(1.744)),(1.047,f(1.84)),(1.165,f(1.93)),(1.174,f(2.039)),(.143,f(2.051))],'crSkirt')
 for i in range(8):
  a=i*pi/4;b=pi/4
  for j in range(5):
   z=j*.335+.085
   patch('Dressed panel',lambda u,v:pt(1.006,a+(.13+.74*u)*b,f(z+.33*v)),9,1,'crStone'if (i+j*3)%7 else'crFillet')
  for s in (-1,1):
   x=a+s*.119
   g.box('Margin',pt(1.003,x,f(.946)),(.051,.058,1.671*h),'crRebate',x,.004)
  for z,zz,r,w,m in ((0,.087,1.087,.396,'crSkirt'),(.087,.14,1.131,.391,'crFillet'),(.14,1.539,1.087,.32,'crStone'),
      (1.539,1.59,1.109,.352,'crFillet'),(1.59,1.674,1.104,.386,'crSkirt'),(1.674,1.726,1.152,.444,'crFillet'),
      (1.726,1.784,1.175,.487,'crChase')):
   g.box('Pier and cap',pt(.926+(r-.926)*.5,a,f((z+zz)*.5)),(r-.926,w,(zz-z)*h),m,a,.006)
  for s in (-1,1):
   g.beam('Reed',pt(1.105,a+s*.103,f(.16)),pt(1.105,a+s*.103,f(1.53)),.021,'crFillet',9)
  g.box('Frieze block',pt(1.071,a,f(1.867)),(.141,.373,.173*h),'crStone',a,.008)
 for r,z,w,m in ((1.034,.105,.029,'crFillet'),(1.018,1.581,.016,'crChase'),(1.087,1.763,.042,'crStone'),(1.133,1.927,.041,'crSkirt'),(1.162,2.034,.035,'crDross')):
  roll('Moulding',f(z),r,w,m)
 g.group(G+'07  /  Fluted cap and pinial')
 ring('Bonnet',[(1.173,f(2.042)),(1.176,f(2.093)),(.854,f(2.131)),(.412,f(2.377)),(.378,f(2.442)),(.262,f(2.474)),(.22,f(2.548)),(.196,f(2.576)),(.151,f(2.784)),(.09,f(2.831))],'crFlashing')
 for i in range(32):
  a=tau*i/32;b=tau/32
  patch('Fan',lambda u,v:pt(1.066-.694*v,a+b*u,f(2.082+.321*v+.034*sin(pi*v)+.049*sin(pi*u)) ),6,6,'crCurl')
  if i%2==0:g.beam('Rake',pt(1.079,a,f(2.072)),pt(1.063,a,f(2.225)),.0126,'crStud',6)
 for z,r,w in ((2.419,.401,.031),(2.53,.221,.048),(2.756,.18,.038),(2.832,.143,.018)):roll('Torus',f(z),r,w,'crDross',48)
 g.sphere('Stone finial',(0,Y,f(2.99)),(.142,.142,.20*h),'crCone',24,14)
 for j in range(7):
  z=2.821+j*.049;r=.129*sqrt(1-((z-2.99)/.209)**2)
  for k in range(10):
   a=tau*(k+j*.5)/10
   g.sphere('Pine cone • scale',pt(r,a,f(z)),(.036,.036,.061*h),'crStud',8,4)
def build():
 from campus_api import CAMERAS
 structure();envelope();crown()
 if 732 in CAMERAS:CAMERAS[732].update(eye=(-18.94,-18.6,27.181),target=(-.412,14.76,26.213),lens=57.9)
 for k,name,p,q,l in (
   (986,'The drum, western rolls',(-11.714,1.667,26.163),(-.643,14.534,26.511),45.8),
   (987,'Foliage at the crown',(4.926,6.275,29.268),(.044,15.415,28.488),65.3),
   (988,'In the way of the gutter',(-4.643,9.131,22.173),(-1.12,11.073,25.013),36.9),
   (989,'Behind Wilkins, lead lattice',(13.643,43.21,20.9),(.131,15.517,23.13),64.82),
   (990,'Between oak and brick',(1.642,11.783,23.52),(.079,11.138,24.21),19.91),
   (991,'Across the tympanum',(-15.106,-23.19,15.696),(-.884,7.018,23.324),55.15),
   (992,'Light upon the lantern',(-2.036,-10.774,22.441),(.064,15.475,26.757),71.3)):
  camera(k,name,p,q,l)
def apply_materials():
 import bpy
 from masonry import Surface
 for key in PALETTE:
  m=bpy.data.materials.get(key)
  if not m or not m.node_tree:continue
  s=Surface(m)
  lead=key.startswith('crField') or key in ('crCurl','crPearl','crFlashing','crDross','crFlute')
  metal=key in ('crCone','crStud')
  limestone=key in ('crStone','crFillet','crSkirt','crRebate','crChase')
  rain=s.vector(s.p,(1,1,.219 if lead else .436),-2525,1362,'Water path')
  cloud=s.noise(s.p,1.71,4.3,-2295,848,'Bloom')
  line=s.noise(rain,11.56 if lead else 6.824,4.22,-2301,1356,'Wind and runoff')
  weight=s.mix(.381,cloud,line,-1916,1226,'Weathering')
  value=s.map(weight,.329,.681,.543 if lead else .397,1.27 if lead else 1.31,-1542,1284,'Reflectance')
  colour=s.mix(1.,s.c,value,-1272,1287,'Mottled slabs','MULTIPLY')
  tooth=s.noise(s.p,228.2,2.3,-1611,-396,'Porosity')
  hue=s.map(cloud,.36,.61,.06,.479,-1107,611,'Blue patina')
  layer=s.mix(hue,colour,(.658,.741,.84,1) if lead else (.847,.812,.743,1),-684,950,'Oxides','MULTIPLY')
  mid=s.noise(rain,14.02,3.8,-1791,86,'Beaten metal' if lead else 'Trowel marks')
  bump=s.bump(mid,.333,.00685 if lead else .00237,-916,92,'Dressed')
  normal=s.bump(tooth,.174,.00054 if lead else .00146,-559,-213,'Pores',bump)
  moist=s.knob('Surface water',.93,-498,-712)
  r=s.map(line,.309,.685,.262 if lead else .497,.488 if lead else .761,141,334,'Rough range')
  rough=s.mix(moist,r,(.838,.838,.838,1),572,352,'Damp','MULTIPLY')
  s.set(Base_Color=s.snow(layer),Normal=normal,Metallic=.738 if lead else .376 if metal else 0.,Roughness=rough,Coat_Weight=.151 if lead else .051)

