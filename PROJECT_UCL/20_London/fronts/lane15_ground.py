"""Unrolled Malet Place. Use OSM 849005549/878165843 in the local campus
frame and cut around the retained ramp. All surface work is new geometry.
The locations of joints and services are illustrative. Re-entrant angles in
the source footprints are kept, including the offsets near Engineering.
"""
from lane15_parts import *
from shapely import Polygon,box,constrained_delaunay_triangles as triangulate,union_all,affinity
import json
L=235.236
E=7.883
# The original site is low by 8 to 22 cm between the flags and street.
# The new walk crosses on a dropped sill, on the same grade as the gate.
T=.021
RNG=random.Random(4533)
def paving(key):
 pts=next(w['xy']for w in json.load(open(D.parent/'19_Campus/geo/ways.json')) if w['id']==key)
 return Polygon([local(x,y,0)[:2]for x,y in pts])
def fit(x,y,w,d,angle=0):
 p=box(x-w/2,y-d/2,x+w/2,y+d/2)
 return affinity.rotate(p,angle,origin=(x,y),use_radians=True) if angle else p
def islands(p):
 if p.geom_type=='Polygon':
  if not p.is_empty and p.area>2.e-7:yield p
 elif hasattr(p,'geoms'):
  for q in p.geoms:yield from islands(q)
def lay(tag,p,tone,z=T):
 for shape in islands(p):
  for cell in triangulate(shape).geoms:
   a,b,c=list(cell.exterior.coords)[:3]
   if (b[0]-a[0])*(c[1]-a[1])<(c[0]-a[0])*(b[1]-a[1]):b,c=c,b
   if cell.area>1.e-9:surface(tag,[(x,y,z(x,y) if callable(z) else z)for x,y in (a,b,c)],tone)
def line(x,y,u,v,w,tone='Line',z=T+.004):
 f,d=between((x,y),(u,v))
 surface('Road   /   paint',[f.p(a,b,z)for a,b in [(-d/2,-w/2),(d/2,-w/2),(d/2,w/2),(-d/2,w/2)]],tone)
def bricks(p,w,d,tones,z,tag='Setts',gap=.006,strip=False,desk='Bed'):
 l,b,r,t=p.bounds
 lay(tag+'   /   joint',p,desk,z-.0036)
 for j in range(math.ceil((t-b)/d)):
  a=l-(0 if strip or j%2==0 else .5)*w;y=b+j*d
  while a<r:
   q=p&box(a+gap*.5,y+gap*.5,a+w-gap*.5,y+d-gap*.5)
   if not q.is_empty and q.area>.0009:lay(tag,q,RNG.choice(tones),z+RNG.uniform(-.0007,.0007))
   a+=w
def plate(x,y,w,d,a,drain=False,colour='Soft'):
 f=Axis(x,y,a)
 def b(x0,y0,w0,d0,z,t):
  surface('Street   /   '+t,[f.p(x0+u*w0,y0+v*d0,z)for u,v in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]],t)
 b(0,0,w,d,T-.0064,'Pitch')
 for i in (-1,1):
  for gap,th,gcz,tone in [(.009,.018,.0006,'Grate'),(.026,.009,-.0012,'Lead'),(.039,.015,.0015,'Pewter')]:
   b(i*(w*.5-gap),0,th,d-2*gap,T+gcz,tone)
   b(0,i*(d*.5-gap),w-2*gap+th,th,T+gcz,tone)
 if drain:
  for j in range(10):f.b('Drain   /   bridge',0,(j-4.5)*(d-.092)/10,T-.0006,w-.086,.018,.008,'Grate',.001)
  f.b('Drain   /   spine',0,0,T,.019,d-.091,.009,'Gun',.001)
  for side in (-1,1):b(0,side*(d*.5-.053),w-.08,.014,T,'Gun')
 else:
  b(0,0,w-.091,d-.091,T-.0008,colour)
  for side in (-1,1):
   for h in (-1,1)if w>.7 else (0,):
    dx=h*(w/2-.11);dy=side*(d/2-.066)
    b(dx,dy,.088,.050,T+.0018,'Grate')
    b(dx,dy,.064,.038,T+.0027,'Ledge')
    b(dx,dy,.04,.017,T+.0033,'Pitch')
    b(dx,dy,.009,.018,T+.0042,'Nickel')
   for h in (-1,1):
    u,v,_=f.p(h*(w*.5-.039),side*(d*.5-.039),0)
    patch('Street   /   key',u,v,T+.0027,(.011,.011),'Worn',7)
    b(h*(w*.5-.039),side*(d*.5-.039),.012,.0028,T+.0031,'Coal')
 return fit(x,y,w-.001,d-.001,a)
def grade(x,y):
 return T-max(0.,min(.030,(-1.079-y)*.009))
def torrington():
 grp('04   /   Torrington crossing')
 # tarmac apron on a gentle ramp, west temporary bicycle rail to the side.
 p=box(-4.461,-4.776,5.061,0.)
 cut=box(-4.41,-1.153,-3.132,-.061)
 # West mouth padded to the EFB and the first turned flag on No.35.
 lay('Crossing',p-cut,'Road',grade)
 for j in range(2):
  for x0,x1 in [(-8.669,-2.126),(2.301,8.37)]:
   y0=-4.776+j*.182
   q=box(x0,y0,x1,y0+.18)
   bricks(q,.895,.18,('Portland','Fawn','Base','Silt','Fawn'),.042+j*.001,'Dressed kerb',.008,True)
   span('Kerb   /   edge',x0,x1,y0,y0+.033,-.048,.04,'Fawn',.001)
   # Distressed short segments of the double yellow line.
   y=y0-.493
   for i,u in enumerate([x0+.004,x0+.49,x0+.515,x0+1.974,x0+2.423,x1-.371]):
    v=[x0+.48,x0+.51,x0+1.962,x0+2.419,x1-.385,x1][i]
    line(u,y,v,y,.079,'Spent' if i in (1,4)else'Stripe',-.007+j*.001)
 for side in (-1,1):
  # Each 400 mm pad is split by a real mortar joint. Work outwards.
  left,right=sorted((side*(2.126 if side<0 else 2.301),side*8.37))
  p=box(left,-4.414,right,-2.232 if side==1 else -1.836)
  if side<0:p=p|box(-8.37,-1.841,-4.374,-.015)
  q=box(left if side>0 else right-1.6,-4.282,left+1.6 if side>0 else right,-3.482)
  bricks(p-q,.601,.572,('Flag','Fawn','Flag','Tint','Portland'),.045,'Sidewalk',.009,False,'Grit')
  bricks(q,.4,.4,('Tactile','Tactile','Kiln'),.048,'Tactile',.006,True)
  for j in range(12):
   for i in range(24):
    patch('Tactile   /   blister',q.bounds[0]+(i+.5)/15,-4.282+(j+.5)/15,.052,(.0125,.0125),'Kiln'if(i+j)%3 else'Tint',8)
  x=right if side<0 else left
  span('Crossing   /   lip',x-.016,x+.016,-4.775,-2.16,-.11,.042,'Tint')
  for i in range(3):
   y=-4.763+.286*i
   line(x-.103*side,y,x-.103*side,y+.197,.07,'Mark',grade(0,y)+.004)
  for j in range(2):
   y=-5.094+j*.175
   line(x,y,x,y+.153,.07,'Spent' if j else'Stripe',-.004)
   line(x,-5.099,x,-4.88,.065,'Stripe',-.005)
 # No step or invisible chasm where the walk leaves the road.
 for x in (-1.588,-.631,.315,1.271):
  line(x,-4.596,x+.632,-4.596,.09,'Line',-.005)
 line(-1.561,-3.751,-1.13,-3.752,.082,'Mark',.0016)
 lay('Arrow',Polygon([(-1.135,-3.9),(-.857,-3.753),(-1.135,-3.61)]),'Mark',.003)
 for i in range(3):
  line(-.116,-6.751+.802*i,-.116,-6.418+.802*i,.089,'Spent',-.0074)
def bollard(x,y,heavy):
 if heavy:
  loft('Lift   /   shoe',[(.171,T-.009),(.171,T+.002),(.144,T+.008),(.12,T+.008),(.109,T+.004)],x,y,'Coal',26)
  loft('Lift   /   barrel',[(.102,T),(.104,.069),(.104,.843),(.099,.873),(.085,.878)],x,y,'Brushed',20)
  for z in (.597,.734):turn('Lift   /   yellow',x,y,z,z+.075,.106,'Safety',20)
  for z in (.575,.815):turn('Lift   /   satin',x,y,z,z+.014,.105,'Gun',20)
  turn('Lift   /   top',x,y,.876,.882,.069,'Lead',16)
  for i in range(6):
   a=tau*i/6;turn('Lift   /   tab',x+.144*cos(a),y+.144*sin(a),T+.008,T+.011,.008,'Pewter',6)
 else:
  loft('Post   /   steel',[(.088,T-.004),(.088,.04),(.065,.052),(.065,1.064),(.061,1.086),(.036,1.096)],x,y,'Brushed',16)
  for z in (.817,.926):turn('Post   /   mark',x,y,z,z+.014,.067,'Ring',16)
  turn('Post   /   key',x,y,1.094,1.097,.027,'Grate',12)
def closure():
 grp('05   /   Rising bollards')
 x=.319;y=15.012
 for p in (-2.629,-.706,.706,2.878):bollard(x+p,y,abs(p)<1)
 zone=fit(x,y-.002,2.211,2.154)
 for j in range(5):
  q=zone & fit(x+(j-2)*.865,y,5.,.069,-.792)
  lay('Hatching',q,'Stripe' if j!=3 else'Spent',T+.0058)
 for a in (-1,1):
  line(x+a*1.137,y-1.143,x+a*1.137,y+1.143,.066,'Stripe',T+.006)
  line(x-1.104,y+a*1.108,x+1.104,y+a*1.108,.066,'Stripe',T+.0061)
def one_way(x,y,a):
 f=Axis(x,y,a)
 for i in range(30):
  def q(j,r):return f.p(cos(tau*j/30)*r,sin(tau*j/30)*r,T+.0027)
  if i in (7,9,18,26):continue
  surface('Arrow   /   ring',[q(i,.388),q(i,.449),q(i+1,.449),q(i+1,.388)],'Line'if i%7 else'Mark')
 a=f.p(0,-.261,0);b=f.p(0,.177,0)
 line(*a[:2],*b[:2],.073,'Mark',T+.003)
 surface('Arrow   /   worn head',[f.p(u,v,T+.003)for u,v in [(-.131,.103),(.131,.103),(0,.283)]],'Line')

def asphalt():
 grp('06   /   Camber and inspection chambers')
 lane=paving(849005549).buffer(.042,join_style=2)
 # Do not fill the undercroft. Preserve the older, continuous inclined way
 # where it falls by half a metre beneath the arch. The adjacent ramp to
 # the library and the MPEB platform retain their own architectural finish.
 lane=lane-box(-.97,L-114.479,3.629,131.)
 lane=lane & box(-6.,.0001,7.,129.)
 lane=lane-box(E-13.,L-171.63,E-11.861,L-166.75)
 lane=lane-box(-5.,L-135.95,E-11.402,L-118.1)
 # Extend around the north brick service wing. Any local fill ends outside
 # the exhibition entrance recess, which has a separately laid threshold.
 covers=[
 (-.863,4.878,.638,.807,.039,False,'Fine'),(2.881,6.28,1.176,.686,.002,False,'Soft'),
 (-.783,17.866,.881,.644,-.038,False,'Road'),(-1.728,18.084,.401,.699,0,False,'Patch'),
 (1.331,26.073,1.14,.672,.003,False,'Tar'),(1.336,26.817,1.14,.675,.003,False,'Tar'),
 (-1.721,32.645,.86,.73,.017,False,'Road'),(.034,43.607,.706,.973,.102,False,'Fine'),
 (2.976,49.636,1.219,.592,-.071,False,'Soft'),(-.779,59.81,.765,.839,-.027,False,'Patch'),
 (-1.595,59.769,.764,.839,-.027,False,'Patch'),(1.066,70.563,.737,.607,.003,False,'Tar'),
 (1.433,80.604,.899,.683,.012,False,'Road'),(.351,88.336,.671,.712,.13,False,'Soft'),
 (2.293,94.123,.758,.619,.011,False,'Patch'),(-.886,107.151,.862,.608,-.017,False,'Fine'),
 (1.02,116.583,1.058,.84,.009,False,'Patch')]
 for i,y in enumerate([3.388,18.778,28.119,40.262,58.226,70.992,84.094,99.007,113.281]):
  for s in (-1,1):
   if s==-1 and i in (4,5):continue
   x=(-2.764 if s==-1 else 3.659)+y*.00831
   if s==-1 and i>5:x+=.546
   covers.append((x,y+.496*s,.273,.482,-.007,True,'Pitch'))
 holes=union_all([plate(*r)for r in covers])
 assert all(lane.buffer(.03).covers(fit(*item[:5]))for item in covers)
 field=lane-holes
 bands=union_all([box(-5.5,a,7.,b)for a,b in [(14.874,15.17),(35.968,36.164),(65.804,66.099),(99.678,99.975),(120.079,120.379)]])
 # Small-format block paving where the public route slows at an entrance.
 bricks(bands&field,.201,.0993,('Grit','Blue','Setts','London','Blue','Grey'),T+.001,'Cross drain',.006)
 field=field-bands
 # Dressed sawcut margins follow the long frontages. No false stone tiles
 # in the centre. The patch boundaries are laid in the mesh, with cut-outs
 # around inlaid covers rather than texture decals floating over them.
 grp('07   /   Rolled aggregate')
 repair=[
 (2.832,30.114,1.59,21.83,-.011,'Soft'),
 (-1.205,19.175,2.13,4.463,.008,'Tar'),
 (-.283,43.016,1.476,7.113,.025,'Soft'),
 (-2.623,38.16,.478,28.846,-.013,'Patch'),
 (-.104,61.232,2.141,3.03,-.005,'Fine'),
 (1.435,80.402,1.15,3.532,.011,'Soft'),
 (2.903,97.734,.342,32.197,-.006,'Tar'),
 (-.886,107.151,1.633,1.27,-.017,'Soft')]
 for x,y,w,d,a,t in repair:
  p=fit(x,y,w,d,a)
  lay('Utility trench',p&field,t)
  field=field-p
 for i,sz in enumerate((
  (-3.132,1.542,-2.592,54.477), (3.389,.268,3.862,18.144),
  (3.529,19.44,4.449,86.255),(-2.907,64.012,-2.03,100.292),
  (3.917,86.255,4.522,115.),(-2.411,100.292,-1.833,119.806))):
  x,a,X,b=sz
  x+=.23 if i==3 else 0
  p=Polygon([(x,a),(X,a),(X+(b-a)*.0077,b),(x+(b-a)*.0077,b)])
  lay('Reinstatement',field&p,'Fine' if i==4 else'Soft')
  field=field-p
  for l in (x,X):lay('Saw line',lane&fit(l+(b-a)*.00385,(a+b)/2,.013,b-a,-.0077)-bands-holes,'Char',T+.0011)
 lay('Street   /   wearing course',field,'Road')
 # A little of the old directional stencil remains.
 grp('08   /   Route paint')
 for y in (22.05,51.393,89.05,118.466):
  mid=.48+.0079*y
  for side in (-1,1):one_way(mid+1.862*side,y,pi if side>0 else 0.)
  for n in (-1,0,1):
   line(mid,y+.94*n-.168,mid,y+.94*n+.204,.054,'Line',T+.002)
 # Scars are clipped to the road edge and all covers. A dark line only
 # a few millimetres wide is enough. Avoid an all-over scatter pattern.
 for j in range(22):
  x=RNG.choice([-2.611,3.952])+.0079*j*5.17+RNG.uniform(-.41,.41)
  y=RNG.uniform(3.,115.)
  for k in range(RNG.randint(5,17)):
   u,v=x+RNG.uniform(-.093,.093),y+RNG.uniform(.038,.364)
   theta=atan2(v-y,u-x);l=hypot(u-x,v-y)
   p=fit((x+u)/2,(y+v)/2,l+.004,RNG.uniform(.005,.016),theta)
   lay('Tar   /   fissure',(p&lane)-holes-bands,'New'if j%4 else'Char',T+.002)
   x,y=u,v
def route():
 RNG.seed(4533)
 torrington()
 closure()
 asphalt()

