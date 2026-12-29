"""Occupied seats in Donaldson. Install after gallery + study_break.
All Reader anchors are at the midpoint of the front edge of a leather seat.
The book, wrist, keyboard and table datums are measured in the same frame.
"""
import json
from pathlib import Path
from math import sin,cos,pi,dist
from random import Random
import geo as g
from gallery_law import D,TABLES,ZONE
from north_parts import Frame
from teaching_parts import Room
import study_break as cast
import campus_api as cap
D0=Path(__file__).resolve().parents[1]
PALETTE=dict(rdLeaf='f7f2e6',rdPrint='655652',rdRed='a03935',rdNavy='293451',rdPencil='daa256',
 rdSlate='99a6ac',rdKey='222835',rdLaptop='b5b8b7',rdHigh='e9b662',rdLid='494c55',rdSnap='524a4a',rdLine='a6acb6')
# (table number, side, seat, performer, garment RGB multiplier)
PLAN=[
 (0,-1,4,'027006',(.65,.613,.85)),(0,-1,5,'102019',(.75,1.067,1.191)),
 (0,+1,0,'015032',(1.34,.815,.514)),(0,+1,4,'023017',(.735,.865,1.141)),
 (1,-1,1,'027025',(.523,.815,.706)),(1,-1,5,'023029',(.955,1.03,1.15)),
 (1,+1,1,'112018',(.612,.81,1.261)),(1,+1,4,'015032',(.755,.762,.65)),
 (2,-1,4,'023017',(1.054,.603,.452)),(2,+1,0,'023029',(.754,.86,.787)),
 (3,-1,0,'102019',(1.325,.956,.615)),(3,+1,4,'027025',(1.127,.756,.634)),
 (4,+1,1,'015032',(.931,.92,1.071)),(5,+1,5,'023017',(.827,.929,.86))]
def prepare():
 import wilkins_inside as w
 legacy=w.deskarticles
 def books(*a,**k):
  if g.GROUP==ZONE+'Readers and furniture':return
  return legacy(*a,**k)
 w.deskarticles=books
def drawings():
 with g.prototype('Law • open cases'):
  f=Room()
  # Curved leaves, cloth covers, raised headbands, gilt spine.
  f.rod('Binding',(0,-.14,.019),(0,.14,.019),.016,'rdNavy',12)
  for s in (-1,1):
   f.b('Linen',s*.101,0,.0025,.203,.277,.005,'rdNavy',.0014)
   E=[(.007,.025),(.021,.031),(.042,.0331),(.078,.0327),(.136,.0293),(.194,.0266)]
   for j,((x,z),(u,v)) in enumerate(zip(E,E[1:])):
    f.shape('Book block',[(s*x,.005),(s*u,.005),(s*u,v),(s*x,z)],-.134,.134,'rdLeaf')
   for h in (.009,.015,.019):
    f.b('Edge',s*.1938,0,h,.00052,.267,.00053,'glPacifica')
   k=Random(s*975)
   for j in range(24):
    if j==11:continue
    y=.089-j*.0077
    X=.142 if j not in (0,10,12,23)else k.uniform(.071,.112)
    # Split lines at the curvature changes in the paper.
    for (x,z),(u,v) in zip(E,E[1:]):
     a,b=max(.026,x),min(.026+X,u)
     if a>b-.002:continue
     def page(x0):return s*x0,z+(v-z)*(x0-x)/(u-x)+.00031
     f.tilt('Type',page(a),page(b),y,.0018,.00047,'rdLine'if j%5 else'rdPrint')
   f.tilt('Catchline',(s*.093,.0322),(s*.135,.0297),.106,.005,.00052,'rdRed')
  f.b('Press ribbon',.012,-.066,.0333,.007,.196,.0005,'rdRed',r=-.053)
 with g.prototype('Law • laptop'):
  f=Room()
  f.b('Keyboard pan',0,0,.006,.335,.221,.012,'rdLaptop',.002)
  f.b('Touch',0,-.064,.0124,.131,.073,.0012,'rdSlate',.0005)
  for j in range(6):
   y=.086-.018*j
   for i in range(15):
    if j==5 and i in range(4,11) and i!=7:continue
    f.b('Key',.0204*(i-7),y,.01354,.141 if j==5 and i==7 else .017,.0154,.003,'rdKey',.00075)
  f.rod('Hinge',(-.139,.099,.016),(.139,.099,.016),.007,'rdLid',12)
  t=.236
  def lid(n,x,y,z,w,h,m,d=.0006):
   g.box(n,(x,.099+y*cos(t)+z*sin(t),.016-y*sin(t)+z*cos(t)),(w,d,h),m,(-t,0,0),.0012 if d>.005 else 0.)
  lid('Display back',0,0,.106,.332,.216,'rdLid',.007)
  lid('Display',0,-.0039,.106,.314,.193,'rdKey')
  lid('Proofs',.057,-.0046,.107,.128,.176,'glPaper')
  lid('News',-.073,-.0046,.107,.125,.176,'glBlue')
  rng=Random(819)
  for d in range(2):
   x=.057-.13*d
   for j in range(17):
    w=rng.uniform(.063,.098)
    lid('Page',x-.05+w*.5,-.00532,.157-j*.007,w,.0022,'rdPrint'if d==0 else'glLavender')
   lid('Heading',x-.019,-.00532,.178,.062,.006,'rdRed' if d==0 else 'glLit')
  lid('Registration',0,.0039,.107,.024,.024,'rdSlate')
 with g.prototype('Law • foolscap'):
  f=Room()
  f.b('Card',0,0,.002,.227,.309,.004,'glWine',.001)
  f.b('Paper',.002,0,.006,.216,.303,.005,'rdLeaf')
  f.b('Margin',-.073,.0,.0089,.0007,.297,.00052,'rdRed')
  for j in range(21):
   y=.111-.012*j
   f.b('Rule',.001,y,.0089,.193,.00073,.00051,'rdLine')
   if j>8:continue
   for i in range(3):
    u=-.065+.048*i
    for k in range(8):
     f.b('Note',u+.0049*k,y+.004+.0014*cos(j+k*i),.0094,.0051,.00131,.00051,'rdNavy',r=.279*sin(j*8+i*3+k))
  for i in range(17):
   y=(i-8)*.017
   f.rod('Wire',(-.113,y,.0097),(-.099,y,.0097),.00135,'rdSlate',6)
 for j,c in enumerate(['rdNavy','glWalnut','glWine']):
  with g.prototype('Law • treatise '+str(j)):
   f=Room()
   h=(.049,.037,.058)[j]
   for side in (-1,1):f.b('Board',0,0,h*.5+side*(h*.5-.002),.179,.242,.004,c,.001)
   f.b('Pages',.001,.0,h*.5,.167,.232,h-.008,'rdLeaf')
   f.b('Spine',-.085,0,h*.5,.009,.24,h-.003,c,.002)
   for u in (-1,1):
    for y in (.087,.095):f.b('Bands',-.0896,u*y,.5*h,.0006,.003,h-.004,'glGilt')
   for i in range(4):f.b('Title',.0,.059-.01*i,h+.00035,.101-.011*i,.004,.0006,'glGilt')
 with g.prototype('Law • mechanical pencil'):
  f=Room()
  f.rod('Barrel',(-.069,0,.005),(.061,0,.005),.0048,'rdPencil',8)
  f.rod('Grip',(.039,0,.005),(.066,0,.005),.0051,'rdLid',10)
  f.rod('Lead',(.066,0,.005),(.084,0,.005),.0045,'rdSlate',8,.00084)
  f.rod('Clip',(-.063,.002,.011),(-.032,.002,.011),.001,'rdSlate',6)
  f.rod('Spring',(-.076,0,.005),(-.063,0,.005),.005,'rdLid',10)

def build():
 meta=json.loads((D0/'data/cast/Pages.json').read_text())
 chairs={(round(q[0]/1.047+2.5),min(range(6),key=lambda j:abs(TABLES[j]-q[1])),q[1]):i
  for i,(p,h,n,q,a,sc)in enumerate(g.REFS)if not p and n=='Donaldson • oak chair'and h==ZONE+'Readers and furniture'}
 if not chairs:return
 assert len(chairs)==72,len(chairs)
 byseat={(i,j,1 if y>TABLES[j]else -1):k for (i,j,y),k in chairs.items()}
 drawings()
 g.group(ZONE+'Reader possessions')
 rng=Random(1826)
 table=[]
 for a,(j,s,i,role,colour)in enumerate(PLAN):
  k=byseat[i,j,s];p,h,n,(x,seat,z),_,sc=g.REFS[k]
  assert abs(z-D)<.0005
  r=meta[role];d=r['desk'];eye=TABLES[j]+s*(.9135+d);ang=pi if s==1 else 0.
  g.REFS[k]=(p,h,n,(x,eye+s*.205,z),ang,sc)
  cast.add(role,(x,eye,z+.474),ang,colour,'Reader','Donaldson')
  q=Room(x,eye,ang,z+.7757)
  kind=r['pose'];side=rng.choice([-1,1])
  if kind=='Laptop':q.ins('Law • laptop',0,d+.222,.0,-.02)
  elif kind in ('Journal','Notes'):q.ins('Law • foolscap',-.013,d+.204,.0,.042)
  else:q.ins('Law • open cases',0,d+.173,.0,.053 if a%2 else -.072)
  if kind in ('Journal','Notes','Books','Reflection'):
   q.ins('Law • mechanical pencil',.254,d+.157,.0,-1.159)
  height=0.
  if a not in (0,5,9):
   for u in range(rng.randint(1,3)):
    c=(a+2*u)%3
    q.ins('Law • treatise '+str(c),side*(.312+rng.uniform(-.018,.023)),d+.433,height,rng.uniform(-.16,.14))
    height+=[.049,.037,.058][c]
  if a%4 in (0,3,2):q.ins('On the steps · flask',-side*.336,d+.512,.0,rng.uniform(-.83,.84))
  if a%3!=1:q.ins('Bag • '+('clayZip','navyPack','heavyCanvas')[a%3],side*.405,-.19,-.7757,rng.uniform(-.32,.32),.89)
  table.append(q)
 for j,s,i in [(0,-1,1),(1,1,0),(2,1,4),(2,-1,0),(3,1,5),(4,-1,1),(5,-1,4)]:
  p,h,n,(x,seat,z),ang,sc=g.REFS[byseat[i,j,s]]
  q=Room(x,TABLES[j]+s*.91,ang,z+.7757)
  q.ins('Law • open cases',0,.238,0,rng.uniform(-.18,.19))
  q.ins('Law • mechanical pencil',-.285,.294,.0,rng.uniform(-1.21,1.64))
  q.ins('Law • treatise 1',.298,.394,0,.083)
  q.ins('Law • treatise 0',.299,.384,.037,-.097)
 for i,name,k,xyz,target,mm,ap in [
  (1790,'Main Library • marginalia',4,(.991,.479,1.346),(.019,.261,1.114),44.14,5.6),
  (1791,'Donaldson • the law reports',2,(-1.071,.875,1.367),(.04,.112,1.155),35.1,6.4),
  (1792,'Quiet study',3,(-1.1,.45,1.681),(0,.265,1.072),40.1,6.8),
  (1793,'Reading light',7,(-1.394,-.052,1.361),(-.021,.19,1.124),49.7,7.1)]:
  q=table[k]
  p=q.p(*xyz[:2],xyz[2]-.7757);v=q.p(*target[:2],target[2]-.7757)
  cap.camera(i,name,p,v,mm)
  cap.CAMERAS[i].update(focus=dist(p,v),aperture=ap)
 print('Donaldson readers',len(PLAN),flush=True)

