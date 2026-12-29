"""Resin-bound aggregate, recessed lights and inspection cover under the arch.

The upstanding brick and vault belong to lane15_vault. The path keeps all
three existing gradients. The survey sightline along the ramp gives the
lateral position of the drain cover and its width relative to the railings.
Paver depth, lamps, fasteners, scatter and finish are inferred.
"""
from lane15_parts import *
from shapely import Polygon,Point,box,union_all
from lane15_ground import lay
swatches('asphalt',FineHoney='c0a278',FineSand='b99b73',FineShade='a48965',
         FineTrack='b49874',FineSilt='857053',FineOchre='988461',HotFill='6b6253')
swatches('castiron',PlateSteel='999283',Dulled='888275',SilverEdge='c9c3b7',BlackPitch='342f2c')
swatches('window',OpaqueLens='3e5758')
swatches('stone',Chip='797060',Gravel='d1b789',ChalkChip='e4d9bd',Mastic='7c7061')
slope=(.025+.523)/5.594
v0=85.089;v1=91.229;v2=108.877;v3=114.471
def grade(x):
 if x<v1:return -.523+(v1-x)*(.547/(v1-v0))
 if x>v2:return -.523+(x-v2)*slope
 return -.523
# Optical z-up frame. x on the incline is positive to Torrington, y left.
def pos(x,y,d):return local(x,y-6.59,grade(x)+.0044+d)
def poly(name,xy,d,tone):
 surface(name,[pos(x,y,d)for x,y in xy],tone)
def rect(name,x,y,a,b,d,tone):
 poly(name,[(x-a,y-b),(x+a,y-b),(x+a,y+b),(x-a,y+b)],d,tone)
def disk(name,x,y,r,d,tone,n=9):
 poly(name,[(x+r*cos(tau*i/n),y+r*sin(tau*i/n))for i in range(n)],d,tone)
def ring(name,x,y,profile,tone,n=36):
 pts=[pos(x+r*cos(tau*i/n),y+r*sin(tau*i/n),d)for r,d in profile for i in range(n)]
 idx=[]
 for j in range(len(profile)-1):
  for i in range(n):
   k=(i+1)%n
   idx.append(tuple(j*n+t for t in (i,k,n+k,n+i)))
 g.mesh(name,pts,idx,m(tone))
def light(x,y):
 ring('Flush light   /   rim',x,y,[(.129,-.0023),(.129,.0006),(.127,.0022),(.102,.0022),(.099,.001)],'SilverEdge')
 ring('Flush light   /   gasket',x,y,[(.099,.001),(.094,-.0007)],'BlackPitch')
 disk('Cast lens',x,y,.094,-.0007,'OpaqueLens',36)
 ring('Flush light   /   facets',x,y,[(.084,-.00043),(.081,.00051),(.079,-.00043)],'Patina',36)
 for i in range(6):
  t=(i+.5)*tau/6
  disk('Cap screw',x+.116*cos(t),y+.116*sin(t),.0057,.00266,'Gun',7)
def cover(x,y):
 rect('Gully box',x,y,.724,.497,-.0027,'BlackPitch')
 for k in (-1,1):
  rect('Service rim',x,y+k*.486,.724,.011,.001,'SilverEdge')
  rect('Service rim',x+k*.712,y,.012,.477,.001,'SilverEdge')
  rect('Lift plate',x+k*.349,y,.341,.467,-.0002,'PlateSteel' if k==1 else 'Dulled')
  rect('Lift plate   /   arris',x+k*.349,y-.459,.335,.004,.0003,'SilverEdge')
  for a in (-1,1):
   u=x+k*.349;v=y+.371*a
   rect('Keyway',u,v,.019,.049,.0006,'Gun')
   rect('Keyway',u,v,.007,.033,.0009,'Pitch')
   for t in (-1,1):disk('Fastener',u+t*.291,v,.011,.0009,'Patina')
  for j in range(12):
   for i in range(15):
    u=x+k*.349+(j-5.5)*.052;v=y+(i-7)*.056
    if abs(v)>.321 and abs(u-x-k*.349)<.052:continue
    s=.011 if (i+j)%2 else -.011
    w=.004 if s>0 else -.004
    poly('Chequer tread',[(u-.014,v-s),(u+w,v-.004),(u+.014,v+s),(u-w,v+.004)],.00093,'SilverEdge'if s>0 else 'Mastic')
def build():
 grp('Medical Sciences   /   07b   •   Inclined way')
 rng=random.Random(10788)
 lamps=[(109.768,y)for y in (-1.493,1.493)]
 cx,cy=113.191,.781
 cover(cx,cy)
 for x,y in lamps:light(x,y)
 holes=union_all([box(cx-.724,cy-.497,cx+.724,cy+.497)]+[Point(x,y).buffer(.129,quad_segs=9)for x,y in lamps])
 for a,b in ((v0,v1),(v1,v2),(v2,v3)):
  field=box(a,-1.958,b,1.958)-holes
  def bed(tag,p,tone):
   nonlocal field
   cut=field&p
   if cut.area<1.e-6:return
   # Convert to the same local axes as the rest of the street.
   from shapely import affinity
   lay(tag,affinity.affine_transform(cut,[0,1,-1,0,-6.59-ORG[1],ORG[0]]),tone,lambda u,v:grade(ORG[0]-v)+.0044)
   field=field-p
  for k in (-1,1):
   for u,tone in ((1.851,'FineSilt'),(1.674,'FineShade')):
    # Rain shadow, wider at the jambs.
    n=math.ceil((b-a)*6)
    edge=[(a+j*(b-a)/n,k*(u+.016*sin(.42*j)+rng.uniform(-.02,.021)))for j in range(n+1)]
    bed('Windblown fines',Polygon(edge+[(b,k*2.1),(a,k*2.1)]),tone)
  bed('Bound aggregate',box(a-.1,-2.,b+.1,2.),'FineHoney'if a==v2 else 'FineSand')
 # Two scuppers on each side of the covered walk, then narrow strainer bars
 # in existing metal channels. Leave the centre free of false horizontal seams.
 for y in (-1.798,1.798):
  for i in range(61):
   x=v2+.036+i*.091
   rect('Cast gutter bar',x,y,.011,.047,.0074,'Grate')
  for u in (91.85,107.985):
   rect('Sump',u,y,.24,.07,.008,'Pitch')
   for i in range(14):rect('Strainer',u+(i-6.5)*.033,y,.008,.066,.0087,'Grate')
 # Isolated grains and three little catches of windfall against the channel.
 for j in range(1527):
  x=rng.uniform(v2+.021,v3-.02);s=rng.choice((-1,1))
  y=s*(1.703-rng.random()**3*1.69)
  if holes.distance(Point(x,y))<.021:continue
  r=rng.uniform(.0015,.0065)
  disk('Quartz and flint',x,y,r,rng.uniform(.0005,.0022),rng.choice(('Chip','ChalkChip','Gravel','Mastic','FineTrack')),4)
 for x0,s in [(109.56,1),(111.764,-1),(113.349,1)]:
  for i in range(7):
   x=x0+rng.uniform(-.156,.337);y=s*rng.uniform(1.504,1.687)
   if holes.distance(Point(x,y))<.076:continue
   r=rng.uniform(.025,.054);t=rng.uniform(-pi,pi);c=cos(t)*r;b=sin(t)*r
   pts=[pos(x+u*c-v*b,y+u*b+v*c,z*r)for u,v,z in [(-1,0,.09),(-.08,-.54,.07),(.47,-.37,.16),(1,0,.21),(.06,.55,.12),(0,0,.254)]]
   g.mesh('Caught leaves',pts,[(l,(l+1)%5,5)for l in range(5)],m(rng.choice(('Mature','Wine','Autumn','Leaf6'))))

