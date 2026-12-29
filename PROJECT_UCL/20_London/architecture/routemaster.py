"""London hybrid double-decker study. Lower and upper saloons, bowed glazing,
stair enclosure, seats, destination blinds and wheel openings are modelled separately.
See https://heatherwick.com/project/new-routemaster/ for the design reference.
"""
from motorcar import *
from geo import label
from math import sqrt
PALETTE.update(busBlue='28374B',busCopper='956348',busSilver='7D8589',busDoor='28292A',busBlind='181A1C',busDestination='FFCE82',busChintz='713439',busBody='C12028',busSeat='744139',busInterior='B89868',busRoof='CCA4A0',busTread='615958',busStrip='FFF4CD')
RED='busBody';GL='coachSolar';RUB='coachBlack'
L=5.615;W=1.26;H=4.39;AXLES=[-2.789,3.245];T=.498
# Lower mid-body section with rolled bottom rail and open wheel houses.
def half(x):
 d=max(0.,abs(x)-L+.486)
 return W-.444+sqrt(max(.0,.486**2-d*d))-.042
def bumper(x):
 m=.184
 for t in AXLES:
  delta=x-t
  if abs(delta)<.567:m=.498+sqrt(max(.0,.567**2-delta**2))
 return m
def glass(sign,a,b,z,Z,mm=GL):
 y=W*sign
 mesh('Side glass',[(a,y,z),(a,y,Z),(b,y,Z),(b,y,z)],[(0,1,2,3)if sign>0 else(3,2,1,0)],mm)
def shoe(side,a,b,z,Z,m,d=.031):
 box('Cladding',((a+b)/2,side*W,(z+Z)/2),(b-a,d,Z-z),m)
def opening(sign,x,w):
 # Twin door. An inset red hand pole is visible through the glass.
 f=Face(x,sign*W,pi if sign>0 else 0)
 f.b(0,-.096,.328,w,.303,.181,'busTread','Step')
 for j in (-1,1):
  u=j*w*.243
  f.b(u,-.016,1.362,w*.479,.025,2.084,GL,'Door glass')
  f.b(u,0,1.439,w*.488,.031,.136,'busDoor','Rubber division')
  f.b(u,.012,1.25,w*.443,.013,.029,'busInterior','Visibility marking')
  f.b(u,-.141,1.36,.042,.043,1.824,'coachRail','Safety rail')
  f.b(u,-.192,1.559,w*.473,.033,.052,'busCopper','Bar')
 for u in [-w/2,0,w/2]:f.b(u,.03,1.343,.065,.119,2.214,'busDoor','Door jamb')
 f.b(0,.017,2.37,w+.063,.113,.129,'busBlind','Door fascia')
 f.b(0,.046,.291,w,.089,.065,'coachDecal','Yellow nosing')
def front_end(sign):
 # Curved end is split into its structural rails, curved glazing and swept corner.
 f=Face(sign*L,0,pi/2*sign)
 def q(v,z,inset=0):
  u=v*W
  # Both corners curve back towards the straight body.
  rr=.486;k=max(0.,abs(u)-W+rr)
  t=-rr+sqrt(max(0,rr**2-k*k))-.062*v*v-.272*max(0.,z-3.86)**2/.28-inset
  return f.p(u,t,z)
 # swept upper black band at rear spans diagonally to the nearside platform
 def point(v,r):
  if sign>0:
   return [.186,.808,.956,2.165,2.728,2.86,3.994-.069*v*v,4.194-.104*v*v][r]
  a=(v+1)*.5
  return [.186,.226,.297+3.012*max(0.,a-.137)*1.06,2.526+1.371*a,.0,.0,.0,4.194-.104*v*v][r]
 strips=[(0,1,RED),(1,2,RUB),(2,3,GL),(3,4,'busBlind'),(4,5,RED),(5,6,GL),(6,7,RED)]if sign>0 else [(0,1,RED),(1,2,RED),(2,3,GL),(3,7,RED)]
 for a,b,m in strips:
  rows=[[q(v,lerp(point(v,a),point(v,b),r))for r in segments(0,1,6)]for v in segments(-1,1,34)]
  grid('Continuous rear screen' if sign<0 else 'Upper and lower windscreens',rows,m)
  tube([q(v,point(v,b),-.011)for v in segments(-1.,1.,33)],.032,RUB if m in (RUB,GL) or b==2 else RED,7)
 for u in (-1,1):
  for j,(z,m)in enumerate([(.467,'coachAngel' if sign>0 else 'coachWhite'),(.649,'coachAngel' if sign>0 else 'coachStop'),(.829,'coachAmber')]):
   a=q(u*.728,z,-.031);b=q(u*.728,z,-.084)
   sphere('Lamp pod',a,(.078,.097,.101),RUB,16,8)
   sphere('Lens',b,(.049,.059,.059),m,16,8)
 if sign>0:
  f.b(0,-.026,2.42,2.109,.116,.533,'busBlind','Roller box',.027)
  label('Destination','Archway',f.p(-.293,.039,2.458),.264,'busDestination',(pi/2,0,f.a),extrude=.0007,bevel=.0001)
  label('Route','390',f.p(.641,.039,2.423),.334,'busDestination',(pi/2,0,f.a),extrude=.002,bevel=.0001)
  for u in (-1,1):
   tube([q(u*.937,2.418),f.p(u*1.226,.321,2.422),f.p(u*1.352,.421,2.251)],.033,'coachGasket',7,'Mirror arm')
   sphere('Wide angle mirror',f.p(u*1.352,.413,2.127),(.093,.087,.193),RUB)
   tube([q(u*.481,1.047,-.026),q(u*.491,1.516,-.053),q(u*.574,1.912,-.042)],.012,'busDoor',7,'Wiper')
  for i in range(7):f.b(0,.034,.31+i*.052,1.086,.022,.019,'busDoor','Air inlet')
 else:
  f.b(0,.011,2.796,.766,.057,.38,'busBlind','Rear destination')
  label('Route','390',f.p(0,.049,2.799),.27,'busDestination',(pi/2,0,f.a),extrude=.001)
  f.b(-.794,.002,3.431,.484,.082,.527,'coachRed','Heat exchanger')
  for i in range(9):f.b(-.794,.055,3.209+i*.055,.443,.033,.024,'busBlind','Gills')
 f.b(.0,.044,.384,.526,.069,.123,'coachWhite'if sign>0 else 'coachDecal','Plate')
 label('Service number','LT 20 BLM',f.p(0,.084,.385),.08,'coachNumber',(pi/2,0,f.a),extrude=.00084,bevel=.0001)
def build():
 key='Traffic · Archway service'
 with prototype(key):
  xs=sorted(set(segments(-L+.547,L-.547,42)+[t+.567*cos(pi*j/25)for j in range(26)for t in AXLES]+[t+s*.569 for s in(-1,1)for t in AXLES]))
  for sign in (-1,1):
   y=W*sign
   openings=[(-4.389,1.318),(.52,1.32),(4.338,1.233)] if sign>0 else []
   for a,b in zip(xs,xs[1:]):
    mid=(a+b)*.5
    if any(abs(mid-u)<.5*w for u,w in openings):continue
    grid('Low skirt',[[(x,sign*W*.833,bumper(x)),(x,sign*W*.975,bumper(x)),(x,y,bumper(x)+.034),(x,y,1.128)]for x in (a,b)],RED,sign>0)
   for t in AXLES:
    tube([(t+.576*cos(v),sign*1.259,.496+.576*sin(v))for v in segments(0,pi,26)],.037,'coachBlack',7,'Arch liner')
    beam('Wheel well',(t,.656*sign,.524),(t,sign*.949,.525),.548,'rubberTyre',34)
   # Three doors on the left. Both staircases are behind swept glazing.
   edges=[-L+.548]+[u+d*.5*w for u,w in openings for d in (-1,1)]+[L-.548]
   for lo,hi in zip(edges[::2],edges[1::2]):
    count=max(1,int((hi-lo)/1.17+.499))
    for i in range(count):
     a=lerp(lo,hi,i/count);b=lerp(lo,hi,(i+1)/count)
     glass(sign,a,b,1.117,2.196)
     shoe(sign,a,a+.069,1.105,2.248,'busDoor',.064)
     shoe(sign,a,b,1.846,1.873,'busDoor')
     shoe(sign,a,b,2.177,2.459,RED)
     shoe(sign,a,b,1.103,1.175,'busDoor')
   for u,w in openings:opening(sign,u,w)
   # Upper deck: the sweeping stair light reaches down through the belt.
   xs2=segments(-L+.548,L-.548,52)
   def boundary(x):
    if sign<0:return 2.853-1.376*max(0,min(1,(x-2.274)/2.22))
    return 2.853
   if sign<0:
    # Deck band is fitted around the rising stair edge.
    for a,b in zip(xs2,xs2[1:]):
     zl=max(2.184,boundary(a));zh=max(2.184,boundary(b))
     mesh('Stair fairing',[(a,y-.029,2.17),(b,y-.029,2.17),(b,y-.029,zh),(a,y-.029,zl)],[(0,1,2,3)],RED)
   else:shoe(sign,xs2[0],xs2[-1],2.414,2.853,RED,.041)
   grid('Upper deck ribbon', [[(x,sign*(W+.036),boundary(x)),(x,sign*(W+.021),3.976)]for x in xs2],GL,sign>0)
   for i in range(10):
    x=lerp(xs2[0],xs2[-1],i/9)
    shoe(sign,x-.019,x+.019,boundary(x),3.996,'busDoor',.099)
    z=boundary(x)
   tube([(x,sign*(W+.043),boundary(x))for x in xs2],.048,'busDoor',7,'Deck rail')
   shoe(sign,xs2[0],xs2[-1],3.942,4.057,'busDoor')
   shoe(sign,xs2[0],xs2[-1],4.024,4.134,RED)
   for s in (-1,1):
    tube([(s*(L-.544),sign*W,z)for z in (.186,1.34,2.81,4.118)],.056,'coachGasket',7,'Back edge')
   f=Face(-.72,y,pi if sign>0 else 0)
   # Contemporary poster strip. Type is real extruded geometry.
   f.b(0,.049,2.509,5.554,.041,.575,'coachCream','Advert surround')
   f.b(-1.952,.079,2.502,1.539,.034,.55,'busBlue','Navy rectangle')
   label('Bicentenary','UCL 200',f.p(-1.954,.102,2.519),.242,'coachWhite',(pi/2,0,f.a),extrude=.0013,bevel=.00025)
   label('Campus poster','B L O O M S B U R Y',f.p(.786,.09,2.504),.211,'busBlue',(pi/2,0,f.a),extrude=.0014,bevel=.00025)
   for j in range(10):f.b((-3.716 if sign<0 else -3.142),.024,.494+j*.051,.65,.051,.017,'coachRed','Power unit intake')
   for x in (-4.31,-1.991,1.62,3.932):f.b(x,.037,.533,.075,.025,.024,'coachAmber','Side marker')
  for sign in (-1,1):front_end(sign)
  def cap(v,u):
   r=.486;k=max(0.,abs(v)*W-W+r);edge=4.194-.104*v*v
   half=L-r+sqrt(max(0.,r*r-k*k))-.062*v*v-.272*max(0.,edge-3.86)**2/.28
   return (half*u,W*v,edge+.193*sqrt(max(0.,1-abs(v)**3.6))*sqrt(max(0.,1.-abs(u)**10)))
  grid('Rounded roof', [[cap(v,u)for v in segments(-1,1,34)]for u in segments(-1,1,46)],RED)
  box('Floor',(0,0,.338),(L*1.918,1.986,.19),'coachBlack')
  box('Upper floor',(0,0,2.44),(L*1.85,W*1.964,.168),'busTread')
  for h in [2.3,3.961]:
   for y in (-.631,.631):box('Linear glow',(0,y,h),(8.228,.064,.033),'busStrip')
  for s in (-1,1):
   for j in range(7):cyl('Grab pole',(-3.33+j*1.096,s*.685,1.398),.019,1.921,'coachRail',8)
  r=Random(31)
  for z in (.53,2.573):
   for j in range(11):
    x=-4.185+j*.798
    for s in (1,-1):
     if z<2 and ((s>0 and abs(x-.449)<1.)or x>2.49 or x<-3.8):continue
     y=s*.814
     box('Bench',(x,y,z+.321),(.437,.722,.113),'busSeat',bevel=.035)
     box('Padded back',(x-.196,y,z+.613),(.101,.741,.637),'busChintz',(0,-.092,0),.039)
     if r.random()<.427:cabin_person(x,y,z+.379,r.choice(['coachHoody','coachTweed','coachLeaf','busChintz']),driving=False,s=.927)
  cabin_person(4.687,-.584,.847,suit='coachAzure')
  for i in range(10):
   box('Helical stair',(-4.883,1.036-i*.206,.458+i*.211),(.72,.239,.114),'busTread')
   box('Nosing',(-4.885,1.136-i*.206,.516+i*.211),(.716,.047,.013),'coachRail')
  tube([(-5.019,.961-i*.202,1.341+i*.211)for i in range(10)],.031,'coachRail',8,'Rear stair rail')
 return dict(name=key,r=T,axles=AXLES,track=1.091,L=L)
