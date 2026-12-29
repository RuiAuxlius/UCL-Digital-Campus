"""The C8 cut, a plan-led second reconstruction of the audience room.
An independent model in the working theatre coordinates. We use only public
auditorium geometry. The dimensions are in metres. No link to an online service.
"""
from pathlib import Path
from math import pi,sin,cos,tan,sqrt,hypot,atan2,asin,acos,tau,dist
from random import Random
from collections import Counter
import numpy as np
import sys,math,json
D=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(D/'fronts'))
from theatre16_parts import B,W,C,K,R,F,plate,taper,fromline,spot,pipe,g,MATERIALS,colors
import theatre16_house as house
from theatre16_chairs import STALLS,CIRCLE,shield
survey=json.loads((D/'fronts/theatre16_arc.json').read_text())
CX=-2.018
CY=75.457
A=2.338
def level(v):return round(A+(v-survey['levels_mm']['base'])*.001,6)
S,BM,N,M=map(level,survey['levels_mm']['stalls'])
U,E=map(level,survey['levels_mm']['circle'])
assert (S,BM,N,M,U,E)==(2.548,2.998,3.878,4.328,6.748,9.003)
# Centre of a tread is laterally shifted from the datum by a circle.
# The short centre risers on the balcony are subdivided in three.
TOPS=[(d['station'],d['radius']) for d in survey['circle']]
STALL=[(-5.650,23.)]+[(d['station'],d['radius']) for d in survey['stalls']]
RIM=np.asarray(survey['facade']['half_m'])
SD=np.r_[0.,np.linalg.norm(np.diff(RIM,axis=0),axis=1).cumsum()]
L=SD[-1]
def mark(t):
 return ('C8 / '+t)
def group(t):g.group(mark(t))
def at(x,y):return (CX+x,CY+y)
def front(t):
 # Arc distance is signed and measured from the middle of the fascia.
 assert abs(t)<=1.0001
 q=abs(t)*L
 x,y=(float(np.interp(q,SD,a))for a in RIM.T)
 return (-x if t<0 else x,y)
def radial(x,v):
 y,r=v
 return y+(r-sqrt(max(0.,r*r-x*x)))
def yfront(x):
 u=abs(x)
 if u<=RIM[-1,0]:return float(np.interp(u,RIM[:,0],RIM[:,1]))
 # The low slips spring off a step at the two ends of the timber arc.
 return float(RIM[-1,1])+.013
def deck(z):return U+(E-U)*z/4.
def height(i):
 # Row C at the first tread after the apron. Half rows beside an aisle
 # are interpolated between the spot levels at those doors.
 return round(float(np.interp(i,[0.,3.,8.,11.],[S,BM,N,M])),6)
def lowrow(j,x):
 a=STALL[j]
 b=STALL[j+1]if j<11 else (-17.846,34.27)
 f=.575 if j!=11 else .482
 y=radial(x,a)*(1-f)+radial(x,b)*f
 t=asin(x/((1-f)*a[1]+f*b[1]))
 return CX+x,CY+y,height(j),pi+t
def window(j):
 if j<4:
  depth,r=TOPS[j]
  return depth+.369,r-.369
 return -15.928,11.43
def seating():
 # Row count and block counts are retained from the seating guide. The
 # tread surfaces now come from the architectural plans. No scaled chairs.
 for j in range(12):
  n=STALLS[j+2]
  for a,b in ([(0,n)] if j<10 else [(0,9),(9,n)]):
   def sx(i):
    if j>=10:return .544*(i-14 if i<9 else i-4)
    pitch=.534 if j==0 else .536
    return pitch*(i-(n-1)/2)
   yield 'Stalls',chr(67+j),a+1,[lowrow(j,sx(i))for i in range(a,b)]
 for j,n in enumerate(CIRCLE):
  y,r=window(j)
  for s in (-1,1):
   row=[]
   for i in range(n):
    theta=s*(.906+i*.545)/r
    x=r*sin(theta)
    row.append((CX+x,CY+y+r*(1-cos(theta)),deck(j),pi+theta))
   yield 'Circle',chr(65+j),1 if s<0 else n+1,row[::-1]if s<0 else row
 for s in (-1,1):
  # Eight individual seats in each raised side return, four in the lower bay.
  pts=[(CX+s*(9.012+.104*cos((i-3.5)*.323)),CY-9.1-.554*i,E,pi+s*1.189)for i in range(8)]
  yield 'Upper slips','GS',1,pts if s<0 else pts[::-1]
  pts=[]
  for i in range(4):
   t=(-.15,.002,.326,.475)[i]
   pts.append((CX+s*(7.624-.48*sin(t*2)),CY+(-6.604,-5.995,-4.217,-3.624)[i],U,pi+s*(1.364+.48*t)))
  for i in [0,2]:
   pts2=pts[i:i+2]
   yield 'Lower slips','CS',1+i,pts2[::-1] if s<0 else pts2
def c8():
 for section,row,first,seq in seating():
  if section=='Stalls' and row=='C':return seq[8-first]
 raise RuntimeError('No C8 in the seating plan.')
def seats():
 rg=Random(1666);n=Counter()
 for section,letter,start,places in seating():
  group('04   '+section+'   •   '+letter)
  for j,(x,y,z,r)in enumerate(places):
   special=section=='Stalls'and letter=='C'and j+start==8
   folded=not(section=='Stalls' and j>1 and j<len(places)-2 and (j*7+ord(letter)*13)%23==0)
   assert not (special and folded)
   g.instance('BT16 chair %d'%rg.randrange(4)if folded else'BT16 open',(x,y,z),r)
   f=F(x,y,r)
   f.b(0,-.215,z+.886,.045,.004,.022,'Shell','Seat number')
   f.text(0,-.212,z+.886,str(j+start),.016,'Paper',.011,.001,.031,front=True)
   if special:
    f.b(0,-.211,z+.913,.045,.016,.001,'Bronze','C8 • brass return',.0004)
   if j==0:shield(f,z,1,letter)
   if j==len(places)-1:
    g.instance('BT16 aisle arm',f.p(-.251,0,z),r)
    shield(f,z,-1,letter)
   n[section]+=1
 assert dict(n)=={'Stalls':341,'Circle':132,'Upper slips':16,'Lower slips':8},n
 return dict(n)
def bounds():
 # A metric check on neighbouring centres, the central passage and two
 # aisle edges. The separate mesh pass probes seats, risers and eye rays.
 p=[v for _,_,_,q in seating()for v in q]
 a=np.asarray(p)[:,:3]
 w=np.linalg.norm(a[:,None,:]-a[None,:,:],axis=2)
 np.fill_diagonal(w,100.)
 i,j=np.unravel_index(w.argmin(),w.shape)
 nearest=float(w[i,j])
 assert nearest>.523,(nearest,p[i],p[j])
 centre=min(abs(v[0]-CX)-.293 for section,_,_,q in seating()if section=='Circle'for v in q)
 assert centre>.58
 return dict(n=len(p),closest=round(nearest,4),aisle=round(centre*2,4),c8=list(c8()))

def ruled(xa,xb,y1,y2,z0,z1,m,n='Riser',steps=48):
 # Curves and ruled surfaces are sampled in plan at matching x. Each bay
 # is a closed, extruded piece with its own convex footprint.
 for k in range(steps):
  x=xa+(xb-xa)*k/steps;t=xa+(xb-xa)*(k+1)/steps
  a,b,c,d=y1(x),y1(t),y2(t),y2(x)
  assert min(d-a,c-b)>.00004,(n,xa,xb,x,t,a,b,c,d)
  taper(at(x,a),at(t,b),at(t,c),at(x,d),z0,z1,m,n)
def strip(top,x0,x1,y,z,width,depth,mat,name):
 ruled(x0,x1,y,lambda x:y(x)+width,z-depth,z,mat,name,top)
def rake():
 group('01   Stalls   •   11 surveyed risers')
 for i,v in enumerate(STALL):
  z=height(i)
  def fore(x):return radial(x,v)-(.123 if i==0 else 0)
  def back(x):return radial(x,STALL[i+1])if i<11 else -18.131+.01395*x*x
  ruled(-9.983,9.983,back,fore,2.169,z,'Pepper','Wool on rake',72)
  for s in (-1,1):
   a,b=sorted((s*8.329,s*9.901))
   # The raised aisle edges catch the aisle lamps in the house.
   strip(8,a,b,lambda x:fore(x)-.078,z+.003,.072,.005,'Rim','Contrast strip')
   strip(8,a,b,lambda x:fore(x)-.030,z+.004,.019,.004,'Rail','Glint')
   x=s*8.88;y=fore(x)
   q=F(*at(x,y),pi+asin(x/v[1]))
   q.b(0,.004,z-.065,.236,.018,.062,'Rack','Aisle lamp')
   q.b(0,.017,z-.068,.114,.011,.012,'Honey','Footlight')
   q.b(0,.019,z-.044,.229,.031,.011,'Rail','Hood')
  # A narrow rolled return covers the central run of the nosing.
  strip(60,-8.327,8.327,lambda x:fore(x)-.017,z+.0025,.018,.012,'Dusk','Bent edge')
  if i>0:
   strip(64,-8.58,8.58,fore,z-.039,.003,.028,'Rim','Kick mark')
 # The platform under the lighting desk includes two supports.
 W(CX-2.053,CX+2.053,CY-17.973,CY-15.857,M-.262,M+.013,'Rack','Control base')
def side(y):
 # Low slips. The first kink is visible from the front rows.
 a=(-7.229,-6.607,-5.924,-5.022,-4.912,-3.846,-2.568,-1.307,-.997)
 b=(6.536,6.835,6.971,6.956,6.747,6.501,5.998,5.159,4.902)
 return float(np.interp(y,a,b))
def balcony():
 group('02   Circle   •   radial treads')
 start=7.462;finish=8.452
 def top(i,x):return radial(x,TOPS[i])
 def ends(i):
  def y0(x):return top(i,x)if i<4 else -17.194+.01826*x**2
  def y1(x):return top(i-1,x)if i>0 else yfront(x)
  return y0,y1
 for i in range(5):
  y0,y1=ends(i)
  if i==0:
   # Include every vector station of the front rail instead of a fitted
   # parabola. This is the visible profile in the auditorium.
   pts=[-start,*[-x for x in RIM[1:,0][::-1]],*RIM[:,0],start]
   for x,t in zip(pts,pts[1:]):
    taper(at(x,y0(x)),at(t,y0(t)),at(t,y1(t)),at(x,y1(x)),U-.283,U,'Pepper','Front tread')
  else:
   for x,t in [(-start,-.613),(.613,start)]:
    ruled(x,t,y0,y1,U-.283,deck(i),'Pepper','Upper tread',42)
    strip(42,x,t,lambda q:y1(q)-.064,deck(i)+.003,.062,.014,'Lacquer','Nosing')
  # Middle flight and two narrower outer flights.
  for s in [0,-1,1]:
   if not s and i==0:continue
   a,b=sorted((start*s,finish*s))if s else(-.613,.613)
   def edge(t,x):
    u=abs(x)
    if not s:return t(x)
    # Land on the rings at the exact end of each curved riser line.
    return t(start)+.052*(u-start)
   for j in range(3 if i else 1):
    low=(j+1)/3 if i else 1; high=j/3 if i else 0
    def bound(z):
     return lambda x:(1-z)*edge(y1,x)+z*edge(y0,x)
    z=deck(i-1+low)if i else U
    ruled(a,b,bound(low),bound(high),U-.283,z,'Dust','Aisle stair',6)
    strip(6,a,b,lambda x:bound(high)(x)-.03,z+.003,.022,.016,'Rail','Stair strip')
    if i>0:
     x=(a+b)*.5
     y=bound(high)(x)
     q=F(*at(x,y),pi)
     q.b(0,.017,z-.066,.239,.021,.052,'Rack','Courtesy light')
     q.b(0,.029,z-.071,.121,.002,.017,'Honey','Diffuser')
    if not s and i:
     C(CX-.577,CY+bound(low)(-.577)+.034,.44+z,.021,.88,'Brass','Upright',10)
     C(CX+.577,CY+bound(low)(.577)+.034,.44+z,.021,.88,'Brass','Upright',10)
 # Continuous central rails follow the individual bends between landings.
 for s in (-1,1):
  x=.577*s
  pts=[(*at(x,top(0,x)+.546),U+.876)]
  for i in range(1,5):
   y0,y1=ends(i)
   pts.append((*at(x,y0(x)+.034),deck(i)+.871))
  pipe(pts,.025,'Gold','Polished stair rail')
 group('02   Circle   •   side seats')
 for s in (-1,1):
  # The end of the upper benches has its own higher side gallery.
  a,b=sorted((s*finish,s*10.586))
  ruled(a,b,lambda x:-17.204+.01834*x*x,lambda x:-8.61,U-.279,E,'Dust','Upper slip',15)
  ruled(a,b,lambda x:-8.61,lambda x:-7.202,U-.279,U,'Pepper','Cross landing',8)
  for j in range(18):
   y=-8.61-j*.324
   f=F(*at(s*8.473,y-.162),-s*pi/2)
   # Full-height dark return broken into narrow facets. No curtain panel.
   f.b(0,.043,(E+U+.331)*.5,.324,.087,E-U+.713,'Rim'if j%3==0 else'Rack','Upper return')
   for h in range(4):
    f.disc(-.076,.091,U+.106+h*.772,.011,.004,'Tin','Fixing',8)
   f.b(0,.049,E+.539,.326,.136,.025,'Lacquer','Handrail shoe')
   f.r((-.163,.052,E+.806),(.163,.052,E+.806),.021,'Gold','Upper rail',10)
   if j%2==0:f.r((-.16,.052,E+.543),(-.16,.052,E+.806),.014,'Brass','Post')
  for j in range(4):
   y=top(j,start);y0=top(j-1,start)if j else -7.224
   h=deck(j)
   f=F(*at(s*start,(y+y0)*.5),-s*pi/2)
   if j:
    f.b(0,.023,(h+U)*.5,y0-y,.053,h-U+.035,'Rack','Rake return')
    f.r(((y0-y)*.5*s,.014,h+.8),((y-y0)*.5*s,.014,h+.8),.021,'Gold','Landing rail')
    f.r((0,.014,h),(0,.014,h+.799),.012,'Brass','Landing post')
    f.r(((y-y0)*.5*s,.014,h+.812),((y-y0)*.5*s,.014,h+.216),.019,'Gold','Return')
  # Low slips in plan. A shorter final panel dies into each stage tower.
  for j in range(16):
   t=-7.229+6.232*j/16
   v=-7.229+6.232*(j+1)/16
   def ox(y):return float(np.interp(y,[-7.229,-5.217,-2.333,-.997],[10.579,9.817,8.128,6.711]))
   edge=at(s*side(t),t);edge2=at(s*side(v),v)
   taper(edge,at(s*ox(t),t),at(s*ox(v),v),edge2,U-.322,U,'Dust','Low gallery')
   taper(edge,at(s*ox(t),t),at(s*ox(v),v),edge2,U-.421,U-.314,'Plaster','Lowered plaster')
   f,w=fromline(edge2,edge) if s>0 else fromline(edge,edge2)
   house.board(f,w,U,.844,j,cap=True)
   if j%3==1:
    x,y=at(s*(side(t)+.493),t+.084)
    spot(x,y,U-.422,.054,'Opal')
  a=at(s*side(-.997),-.997);b=at(s*6.711,-.997)
  f,w=fromline(a,b)if s<0 else fromline(b,a)
  house.board(f,w,U,.844,14,cap=True)
  x=CX+s*6.844
  for t in range(3):
   y=CY-15.281+t*.383
   C(x,y,E+.368,.017,.736,'Rim','Back post')
def lip():
 group('03   Circle   •   walnut and dimmed practicals')
 house.U=U
 ledges=[];lights=[]
 def point(t):
  x,y=front(t);return at(x,y)
 pts=[point((j-18)/18)for j in range(37)]
 for j,(a,b)in enumerate(zip(pts,pts[1:])):
  f,w=fromline(b,a)
  house.board(f,w,U,.835,j,True)
  if j%3!=1:lights.append(f.p(0,.204,U+.172))
  f.r((-w/2-.004,.465,U+.46),(w/2+.004,.465,U+.46),.029,'Rack','Lighting boom',10)
  f.r((-w/2-.004,.486,U+.494),(w/2+.004,.486,U+.494),.011,'Lead','Heel and loom')
  if j%3==0 or j==35:
   f.b(.008,.309,U+.466,.045,.374,.064,'Rack','Cantilever')
   f.b(.008,.142,U+.4,.118,.033,.24,'Lacquer','Plate')
   f.r((.008,.139,U+.336),(.008,.404,U+.437),.016,'Rack','Knee')
   for d in (-.038,.038):f.disc(.008+d,.158,U+.341,.008,.01,'Tin','Bolt',6)
  if j in(2,7,12,16,19,23,28,33):house.projector(f,j)
  ledges.append((f,w))
 # Plaster follows the normal to the arc, continuing into two radiused returns.
 group('03   Circle   •   two curving soffits')
 normals=[]
 for i,(x,y) in enumerate(pts):
  v=pts[max(0,i-1)];k=pts[min(i+1,len(pts)-1)]
  a=atan2(k[1]-v[1],k[0]-v[0]);normals.append((-sin(a),cos(a)))
 def offset(i,d):
  return tuple(a+d*u for a,u in zip(pts[i],normals[i]))
 for j,(f,w)in enumerate(ledges):
  for a,b,h1,h2,m in [(-1.19,.129,-.413,-.279,'Plaster'),(-1.262,-1.183,-.418,-.271,'Casing'),
                      (-1.991,-1.261,-.489,-.274,'Plaster'),(-2.013,-1.986,-.475,-.268,'WarmGrey'),
                      (.128,.143,-.352,-.264,'Dusk')]:
   taper(offset(j,a),offset(j,b),offset(j+1,b),offset(j+1,a),U+h1,U+h2,m,'Sweep')
  if j%3==1:spot(*f.p(0,-.486,U-.413),.061,'Opal')
  if j%4==1:spot(*f.p(0,-1.694,U-.489),.049,'Glow')
 f=F(CX,CY+yfront(0),pi)
 f.b(0,.514,U+.076,.729,.082,.444,'Rack','Conductor return',.009)
 f.b(0,.558,U+.076,.688,.013,.387,'Shell','Dark monitor')
 f.b(.306,.568,U-.126,.005,.005,.004,'Indicator','Ready lamp')
 for s in(-1,1):
  f.b(s*.231,.439,U+.217,.043,.043,.477,'Rack','Screen bracket')
  f.b(s*.231,.455,U+.1,.067,.097,.053,'Rim','Mount')
 f.line([(-.245,.434,U+.264),(-.321,.39,U+.167),(-.338,.338,U+.082),(-.381,.29,U+.454)],.007,'Lead')
 return lights

# The high pair and the third stalls opening change level at the wall.
# Distances along the room are from the apron datum, not screen positions.
# The first floor drawing shows a second interval opening at the side.
DOORS=[(-6.119,9.209,S,1.425),(-9.834,9.749,BM,1.351),(-15.105,9.357,N,1.379),
       (-14.114,10.378,E,1.392),(-9.963,10.432,E,1.37),(-5.558,9.742,U,1.217)]
def face(i,s):
 y,x,z,w=DOORS[i]
 # Radial rather than square returns at the ends of each side aisle.
 r=[-.29,.031,.192,.183,-.053,-.228][i]
 return F(*at(s*x,y),-s*pi/2-s*r)
def walls():
 group('05   Absorptive fins   •   stalls')
 # A backing of felt is separated from folded fins with a mid-tone cut
 # edge. All panels, bolt plates and the veneer returns use real solids.
 def blades(f,w,z,h,seed=7,shade='Rack',pitch=.072):
  f.b(0,-.142,h/2+z,w+.014,.235,h,'Black','Backing')
  n=max(2,round(w/pitch))
  for i in range(n):
   x=w*((i+.5)/n-.5)
   m=(shade,shade,'Rim','Lacquer','Casing')[((i+seed)*19+i*i*7)%5]
   f.b(x,-.006+.002*cos(i*.11),h/2+z,.031,.052,h-.006,m,'Fin')
   if i%3:
    f.b(x-.012,.017,h/2+z,.003,.009,h-.009,'Baffle','Folded edge')
  f.b(0,.01,z+.034,w,.024,.064,'Lacquer','Rubber skirting')
  f.b(0,.017,z+h-.039,w,.022,.061,'Rim','Rail')
 def arc(pts,z,Z):
  for j,(a,b)in enumerate(zip(pts,pts[1:])):
   f,w=fromline(a,b)
   blades(f,w,z,Z-z,j,'Rack')
 for s in(-1,1):
  for i,(y,x,z,w)in enumerate(DOORS):
   f=face(i,s)
   f.b(0,-.098,z+1.167,w+.224,.253,2.339,'Mask','Recess')
   f.frame(0,.071,z+1.177,w+.182,.135,2.36,.093,'Chestnut','Casing')
   house.chevron(f,z,w,.068)
   for d in(-1,1):
    for j in(0,1):
     u=d*(w*.5+.027+.051*j)
     f.b(u,.147,z+1.161,.024,.018,2.325,'Amberwood'if j else'Veneer','Lining')
    f.b(d*(w*.5+.081),.163,z+2.309,.012,.011,.016,'Tin','Stop')
   f.b(0,.147,z+2.327,w+.173,.019,.022,'Amberwood','Head')
   # Leave a clear reveal behind each sign.
   house.exitlight(f,z+2.489,.149)
   if i==2:
    f.b(0,.192,z+2.632,.649,.152,.028,'Rail','Return hood')
   if i>=3:
    f.b(0,.054,z+1.168,w-.013,.022,2.325,'Teak','Backing')
  def flank(seq,z,Z):
   p=[at(x*s,y)for x,y in seq]
   arc(p[::-1] if s>0 else p,z,Z)
  flank([(8.466,-17.055),(9.187,-16.54),(9.405,-15.18),(9.677,-13.668),(9.885,-12.02),
         (9.953,-10.319),(9.881,-9.232),(9.723,-8.152),(9.527,-7.169),(9.165,-5.3),
         (8.523,-3.621),(7.689,-2.007),(6.24,-.521),(4.704,-.124)],1.87,U-.213)
  # An elevated lobby above the circulation landing is wider than the
  # lower horseshoe. Rail finishes run past the end of the falling slips.
  flank([(9.584,-15.214),(10.422,-14.339),(10.587,-13.154),(10.651,-11.916),
    (10.598,-10.008),(10.357,-8.289),(10.146,-7.194),(9.817,-5.119),
    (9.069,-3.828),(8.659,-1.917),(8.225,-.109)],U-.311,14.53)
  # Two pale structural posts on each side of the upper curved envelope.
  for d in(-13.21,-8.811):
   x,y=at(s*9.891,d)
   z=E if d<-11 else U
   C(x,y,(14.53+z)/2,.201,14.53-z,'Ecru','Column',36)
   C(x,y,z+.065,.214,.131,'Casing','Foot',20)
   C(x,y,14.411,.232,.197,'Pewter','Head',22)
  # Each backing overlaps the adjacent arc to exclude light from the
  # outer concourse. The backstage shell and fly tower stay in place.
  W(*sorted((CX+s*10.498,CX+s*10.752)),CY-16.307,CY-.018,1.814,14.527,'Black','Return lining')
  W(*sorted((CX+s*4.57,CX+s*10.656)),CY-.126,CY-.059,1.891,14.45,'Rack','Portal lining')
 # Front faces point into +Y on the rear curved wall.
 pts=[at(x,-18.036+x*x/72.1)for x in np.linspace(8.63,-8.63,41)]
 arc(pts,1.904,U-.192)
 pts=[at(x,-17.079+x*x/55.7)for x in np.linspace(10.154,-10.154,41)]
 arc(pts,U-.345,14.5)
 group('05   Shadow return')
 # Close the pocket between the rear circle and the face of the drum.
 # It is exposed from the low seats when looking up beneath the soffit.
 ruled(-10.493,10.493,lambda x:-18.399+x*x/73.7,lambda x:-16.812+.01868*x*x,6.381,6.556,'Black','Shadow baffle',70)
 for s in (-1,1):
  a,b=sorted((s*9.471,s*10.735))
  W(CX+a,CX+b,CY-16.544,CY-10.725,6.309,6.497,'Rack','Rear return')
  f=face(4,s)
  f.b(0,.204,E+1.813,1.642,.137,2.111,'Rack','Closed lining')
  for j in range(23):f.b(-.773+j*.071,.275,E+1.813,.03,.034,2.102,'Casing','Closed slats')
 group('05   Mix position   •   wrap and nearfields')
 q=F(CX,CY-15.841,pi)
 q.b(0,-.046,M+.471,3.927,.082,.927,'Black','Sound desk cloth')
 for j in range(67):
  u=(j-33)*.058
  q.b(u,.001+.004*sin(j),M+.456,.029,.018,.882,'Mask','Gather')
 q.b(0,.012,M+.958,3.987,.089,.039,'Rack','Top line')
 for s in(-1,1):
  q.b(s*1.945,-.495,M+.466,.039,1.044,.931,'Black','Side curtain')
  q.b(s*1.761,-.211,M+1.051,.287,.238,.237,'Rack','Nearfield')
  q.disc(s*1.757,-.082,M+1.051,.083,.019,'Rim','Nearfield',14,.078)
  q.disc(s*1.757,-.061,M+1.051,.045,.012,'Mesh','Cone',9)
 for i in range(4):
  f=F(CX+(i-1.5)*1.193,CY-17.079,pi)
  f.b(0,.182,E+1.27,1.162,.042,1.216,'Mirror','Booth glazing')
  f.frame(0,.208,E+1.27,1.194,.083,1.278,.046,'Rack','Booth mullion')
  for j in range(4):
   f.b((j-1.5)*.11,.21,E+.936,.068,.041,.008,'Panel'if (j+i)%3==0 else'Lens','Reflection')
def model():
 assert not g.DATA and not g.REFS
 rake();balcony();bulbs=lip();walls()
 blocks=seats()
 return dict(supports=bounds(),zones=blocks,lamps=bulbs,polygons=sum(len(u[2])for u in g.DATA.values()),
   vertices=sum(len(u[0])//3 for u in g.DATA.values()),batches=len(g.DATA),instances=len(g.REFS))
if __name__=='__main__':
 r=model()
 print({k:v for k,v in r.items()if k!='lamps'})

