"""The front of each tier is an arc between measured stair lines.
The source is identified by the SHA-256 of the Camden licensing drawing
in fronts/theatre16_arc.json. These points are in metres in the C8 axes.
Each list of original indices belongs to sheet 5 and can be re-read using
tests/HouseReview17/plan17.py. In the centre three lines are broken up in
plan. -1, -2, -3 refer to returns 970/975, 956/961, 949/951 respectively.
"""
import json,numpy as np
from math import pi,cos,sin,hypot,sqrt
from pathlib import Path
from collections import Counter
from shapely.geometry import Polygon,Point
D=Path(__file__).resolve().parents[1]
ARC=json.loads((D/'fronts/theatre16_arc.json').read_text())
SLIPS=json.loads((D/'tests/HouseReview17/Slips.json').read_text())
assert ARC['sha']==SLIPS['sha256']
TRACES={'north': ([1083, 1071, 1073, [1069, 1068], [1058, 1057], [1060, 1061], 1052, 1049, 1044, 1038, 1035, 1030],
 [[[-6.9723, -8.4582], [-8.068733, -8.424333 ]],
  [[-6.976533, -8.741833], [-7.971367, -8.707967 ]],
  [[-6.985, -9.008533], [-8.0264, -8.9789 ]],
  [[-7.112, -9.787467], [-8.221133, -9.745133 ]],
  [[-7.120467, -10.066867], [-8.2423, -10.0203 ]],
  [[-7.128933, -10.3378], [-8.259233, -10.287 ]],
  [[-7.0866, -11.116733], [-8.170333, -11.070167 ]],
  [[-7.0993, -11.396133], [-8.161867, -11.349567 ]],
  [[-7.112, -11.6713], [-8.1407, -11.628967 ]],
  [[-6.8834, -12.446], [-8.068733, -12.4206 ]],
  [[-6.891867, -12.729633], [-8.030633, -12.704233 ]],
  [[-6.900333, -13.0175], [-7.984067, -12.975167]]]),
 'south': ([880, 1023, 1021, [1018, 1019], [1013, 1014], [714, 715], 1007, 1002, 1000, 997, 992, 990],
 [[[6.989233, -8.4201], [8.072967, -8.424333 ]],
  [[6.993467, -8.703733], [7.958667, -8.707967 ]],
  [[7.0231, -8.9789], [8.0137, -8.983133 ]],
  [[7.141633, -9.757833], [8.199967, -9.745133 ]],
  [[7.141633, -10.033], [8.221133, -10.0203 ]],
  [[7.154333, -10.3124], [8.149167, -10.295467 ]],
  [[7.128933, -11.095567], [8.161867, -11.078633 ]],
  [[7.133167, -11.3792], [8.1534, -11.362267 ]],
  [[7.158567, -11.6586], [8.136467, -11.641667 ]],
  [[6.9215, -12.437533], [8.068733, -12.412133 ]],
  [[6.925733, -12.716933], [8.030633, -12.695767 ]],
  [[6.938433, -13.000567], [7.984067, -12.962467]]]),
 'centre': ([985, 981, 983, 976, [968, 969], -1, [963, 964], 962, -2, 952, 950, -3],
 [[[-0.613833, -12.348633], [0.635, -12.348633 ]],
  [[-0.613833, -12.628033], [0.635, -12.628033 ]],
  [[-0.613833, -12.920133], [0.630767, -12.920133 ]],
  [[-0.613833, -13.191067], [0.635, -13.191067 ]],
  [[-0.613833, -13.466233], [0.635, -13.466233 ]],
  [[-0.613833, -13.7668], [0.635, -13.7668 ]],
  [[-0.613833, -14.0208], [0.635, -14.037733 ]],
  [[-0.613833, -14.295967], [0.635, -14.3129 ]],
  [[-0.613833, -14.5965], [0.635, -14.5965 ]],
  [[-0.613833, -14.850533], [0.635, -14.867467 ]],
  [[-0.613833, -15.134167], [0.635, -15.1511 ]],
  [[-0.613833, -15.4347], [0.635, -15.4347]]])}
U=6.748;E=9.003
TERMS=[(x['station'],x['radius'])for x in ARC['circle']]
RIM=np.asarray(ARC['facade']['half_m'])
CENTRE=np.array(TRACES['centre'][1])
def side(q):
 return np.asarray(TRACES['north'if q<0 else'south'][1])
def low(q):
 return SLIPS['negative_x'if q<0 else 'positive_x']['platforms'][0]['stairs']['outside_to_inside_xy'][0]
def height(x):return U+(E-U)*x/4.
def rear(x):return -17.204+.01834*x*x
def front(x):return np.interp(abs(x),RIM[:,0],RIM[:,1])
def radial(q,j):
 # Blend only the final bay of the fitted radius into the denser
 # short survey linework where the treads flatten onto the stair.
 rows=side(q);end=rows[j*3+2,0]
 c=CENTRE[j*3+2,int(q>0)]
 y,r=TERMS[j]
 u=np.linspace(c[0],end[0],57)
 v=y+r-np.sqrt(r*r-u*u)
 v+=(np.abs(u-c[0])/(abs(end[0]-c[0])))**7*(end[1]-v[-1])
 v+=(np.abs(u-end[0])/(abs(end[0]-c[0])))**3*(c[1]-v[0])
 return np.array([u,v]).T
def near(q):
 x=CENTRE[0,int(q>0),0]
 p=np.r_[x,RIM[RIM[:,0]>abs(x),0]*q]
 return np.stack([p,front(p)],1)
def turn(q):return [8.018*q,-13.2038 if q>0 else -13.2122]
def upper(q):return 8.439*q
def tier(q,j):
 stairs=side(q)
 if j==0:
  a,b=low(q)
  k=[*near(q),b,a,stairs[0,1]]
 else:
  k=[*radial(q,j-1),stairs[3*j-1,1]]
  if j<4:k.append(stairs[3*j,1])
 if j<4:
  k.extend(stairs[j*3:j*3+2,0])
  k.extend(radial(q,j)[::-1])
 else:
  x=upper(q)
  k.extend([turn(q),[x,-14.746]])
  k.extend((u,rear(u))for u in np.linspace(x,CENTRE[0,int(q>0),0],64))
 return np.asarray(k)
def seat(j,i,q=1):
 # The pitch of each block is estimated between fixed stair lines.
 # Retain the nominal classes of the guide as cushion variations.
 p0=[.946,.937,.941,0.949,0.944][j]-(.019 if q<0 else 0)
 pitch=[.528,.523,.54,0.555,0.522][j]
 y,r=TERMS[j]if j<4 else(-16.4460,12.2790)
 r-=.369;y+=.369
 angle=(p0+pitch*i)/r
 return r*sin(angle),y+r*(1-cos(angle)),angle
CIRCLE=[14,14,13,12,13]
def proof():
 usable=[]
 for q in (-1,1):
  for j,n in enumerate(CIRCLE):
   poly=Polygon(tier(q,j))
   assert poly.is_valid,(q,j)
   results=[]
   for i in range(n):
    X,Y,t=seat(j,i,q)
    def xform(x,y):return (q*(X+x*cos(t)+y*sin(t)),Y+x*sin(t)-y*cos(t))
    points=[xform(x,y)for x in (-.276,-.209,.209,.276)for y in (-.133,.0,.19)]
    for x,y in points:
     p=Point(x,y)
     inside=poly.covers(p)
     margin=round(1000*poly.exterior.distance(p),2)
     results.append(margin if inside else -margin)
   usable.append([q,j,n,round(poly.area,5),min(results)])
 return usable
if __name__=='__main__':print(proof())

def patch(s):
 # Use a rigid movement for each chair, including its lettering
 # and the separate arm on the other side of the last chair.
 import bpy
 from mathutils import Matrix,Vector
 from refit16 import groups,world,write
 from seating16 import CX,CY
 report=Counter()
 for j,n in enumerate(CIRCLE):
  col=bpy.data.collections['H   /   04   Circle   •   '+'ABCDE'[j]]
  a=sorted((o for o in col.objects if o.get('Seat index')is not None),key=lambda v:v['Seat index'])
  assert len(a)==2*n
  refs=[];mats=[]
  for idx,o in enumerate(a):
   q=1 if o.location.x>CX else -1
   i=idx-n if q>0 else n-idx-1
   x,y,t=seat(j,i,q)
   T=Matrix.Rotation(pi+q*t,4,'Z')
   T.translation=Vector((CX+q*x,CY+y,height(j)))
   old=o.matrix_world.copy();refs.append(np.array(o.location[:]))
   mats.append(T@old.inverted());o.matrix_world=T;report['shifted']+=1
  refs=np.array(refs)
  def find(p):
   return int(np.argmin(np.linalg.norm(refs[:,:2]-p[:2],axis=1)))
  for ob in list(col.objects):
   if ob.get('Seat index')is not None:continue
   if ob.type=='EMPTY':
    assert 'aisle arm'in ob.name
    # The extra arm is always at the last position in a half-row,
    # including when its old centre was just over half a pitch away.
    k=n-1 if ob.location.x<CX else 2*n-1
    ob.matrix_world=mats[k]@ob.matrix_world;report['aisle arms']+=1
   elif ob.type=='MESH':
    v=world(ob)
    for ids in groups(ob):
     p=v[ids];k=find(p.mean(0));m=np.array(mats[k])
     v[ids]=p@m[:3,:3].T+m[:3,3]
    write(ob,v);report['numbering and shields']+=1
 assert report['shifted']==132 and report['aisle arms']==10
 s.view_layers[0].update()
 return dict(report)
def stairs(c,m):
 from gallery17 import Deck,station,units
 r=Deck(c,m,'13   /   The three stairs')
 rail=Deck(c,m,'14   /   Swept brass on both walls')
 wall=Deck(c,m,'15   /   The gallery front')
 land=Deck(c,m,'16   /   Five curved levels')
 def surf(name,v,h,key,r=r):
  v=np.asarray(v)
  assert Polygon(v).is_valid,name
  r.quad(name,v,h-.046,h,key)
  r.quad('Tread backing',v,U-.296,h-.044,'Rim')
 def step(a,b,h,j):
  # Leading nosing with a narrow pale traction strip.
  N=np.array([0.,-1.])
  r.strip('Dark nosing',a,b,.002,.059,h-.009,h+.002,'Rail',N,-.002,-.002)
  r.strip('Tactile inlay',a,b,.012,.018,h+.00185,h+.00251,'Nickel',N,-.006,-.006)
  r.strip('Vertical return',a,b,-.008,.008,h-.19,h+.0008,'Casing',N,-.004,-.004)
  r.strip('Angle',a,b,-.009,-.001,h-.011,h+.001,'Rim',N,-.004,-.004)
  if j%3!=2:
   k=station(a,b,.58);x,y=k
   r.slab('Edge recess',x-.119,x+.119,y-.011,y+.014,h-.112,h-.046,'Lacquer')
   r.slab('Low tread lamp',x-.061,x+.061,y+.013,y+.016,h-.088,h-.072,'Honey')
 # The centre has a 1.249 m clear width where the three
 # intermediate lines cross the arc. No lengthwise handrails.
 lip=[(x,front(x))for x in np.linspace(CENTRE[0,0,0],CENTRE[0,1,0],15)]
 surf('Re-laid centre',[*lip,*CENTRE[0][::-1]],U,'Pepper')
 for i,(a,b)in enumerate(CENTRE):
  if i<11:t,u=CENTRE[i+1]
  else:t,u=[(x,rear(x))for x in CENTRE[0,:,0]]
  h=height((i+1)/3)
  surf('Re-laid centre',[a,b,u,t],h,'Dust')
  step(a,b,h,i)
 for q in (-1,1):
  edge=side(q)
  for j in range(5):
   h=height(j)
   pts=tier(q,j)
   surf('Re-laid radial tier',pts,h,'Pepper',land)
   if j:
    v=radial(q,j-1)
    for a,b in zip(v,v[1:]):
     N=units(b-a);N=q*np.r_[N[1],-N[0]]
     land.strip('Pencil trim',a,b,.003,.041,h-.005,h+.0016,'Rim',N,.00067,.00067)
     land.strip('Bevel',a,b,.004,.0073,h+.001,h+.0019,'Rail',N)
     land.strip('Seam',a,b,-.003,.003,h-.521,h-.508,'Lacquer',N)
  for i,(a,b)in enumerate(edge):
   h=height((i+1)/3)
   if i%3!=2:
    t,u=edge[i+1]
    surf('Re-laid side stair',[a,b,u,t],h,'Dust')
   step(a,b,h,i)
  # Behind the wall the upper gallery stays level. Its outer edge
  # follows the room and the last part turns into the entrance.
  p0=low(q)[0]
  frontwall=np.vstack([p0,edge[:,1],turn(q)])
  railpath=[];wire=[]
  levels=[U]+[height((i+1)/3)for i in range(12)]+[E]
  for j,(a,b)in enumerate(zip(frontwall,frontwall[1:])):
   t=units(b-a);N=np.r_[t[1],-t[0]]*q
   base=U-.288;top=E+.485
   # A half bay transition turns from the flight to the descending
   # slip. Keep an open connection at the rear of the gallery.
   wall.strip('Rake return',a,b,-.157,-.008,base,top,'Rack',N,.003,.004)
   length=np.linalg.norm(b-a)
   n=max(1,round(length/.294))
   for k in range(n):
    g=station(a,b,k/n);f=station(a,b,(k+1)/n)
    for z,Z in [(base+.022,U+.75),(U+.781,top-.022)]:
     wall.strip(('Pressed black panel',.0011),g,f,-.011,.003,z,Z,('Rack','Casing','Rim')[(j+k)%3],N,-.0022,-.0022)
     for u in (.104,.897):
      p=station(g,f,u)
      for H in (z+.121,Z-.118):
       wall.rod('Rose',(*p,H),(*(p+N*.006),H),.0126,'Lacquer')
       wall.rod('Button',(*(p+N*.004),H),(*(p+N*.0084),H),.0057,'Rivet',8)
   wall.strip('Horizontal clip',a,b,-.011,.009,U+.75,U+.78,'Casing',N)
   wall.strip('Handrail backing',a,b,-.137,.034,top-.027,top+.025,'Lacquer',N,.005,.005)
   wire.append((*(a-N*.021),E+.824))
   if j%2==1 or j==0:
    p=a-N*.021
    wall.cyl('Gallery upright',*p,top-.019,E+.827,.0128,'Gold')
    wall.cyl('Brass socket',*p,top+.009,top+.047,.027,'Brass',18)
   # Upper floor from the gallery wall to the rear sweep.
   if j>0:
    outer=q*10.586
    c1=np.r_[outer,a[1]];c2=np.r_[outer,b[1]]
    # The access door hides the change behind the wall.
    surf('Gallery carpet',[a,b,c2,c1],E,'Pepper',land)
  last=frontwall[-1]
  end_y=rear(upper(q))
  p=np.r_[upper(q),end_y]
  ys=[np.r_[x,rear(x)]for x in np.linspace(upper(q),10.586*q,21)]
  ys.append(np.r_[q*10.586,last[1]])
  surf('Gallery carpet',[last,[upper(q),-14.746],*ys],E,'Pepper',land)
  wire.append((last[0]+q*.021,last[1],E+.824))
  wall.tube('Upper brass',wire,.0214,'Gold',20)
  wall.cyl('Gallery upright',last[0]+q*.021,last[1],E,E+.825,.014,'Gold')
  # The railing folds through four runs of three risers. Each change
  # from level to rake has a short radius and a returning wall sleeve.
  pts=[]
  for j in range(4):
   f,g,h=edge[j*3:j*3+3,1]
   x1=f+[-q*.106,.122];x2=h+[-q*.118,-.119]
   if j==3:x2=np.array([q*7.954,-13.107])
   z0=height(j)+.881;z1=height(j+1)+.881
   pts.extend([np.r_[x1,z0],np.r_[x2,z1]])
   for t,w,z in [(f,x1,z0),(h,x2,z1)]:
    u=np.r_[w[0],t[1]]
    rail.rod('Stand-off',(*t,z-.082),(*w,z-.082),.0127,'Brass')
    rail.cyl('Saddle',*w,z-.084,z,.0131,'Brass')
    rail.rod('Socket',(*t,z-.082),(*u,z-.082),.0183,'Rim')
  shape=[pts[0]+[.136*q,.167,-.073],pts[0]+[0,.167,0.]]
  for j,(a,b,t)in enumerate(zip([shape[-1],*pts[:-1]],pts,[*pts[1:],pts[-1]+[0.,-.504,0.]])):
   u=b+units(a-b)*.054;v=b+units(t-b)*.054
   shape.extend((1-f)**2*u+2*f*(1-f)*b+f*f*v for f in np.linspace(0.,1.,7))
  # Return to the stub wall at the end of the last tread.
  # Plan segments 2333 / 2563. The cross landing is open behind it.
  shape.extend([pts[-1]+[0.,-.059,0.],pts[-1]+[.031*q,-.067,-.014],pts[-1]+[.136*q,-.067,-.139]])
  rail.tube('Lateral stair handrail',shape,.0221,'Gold',20)
  # Single post at the back of the front wall. Behind this point
  # the stair is level with E and opens out onto the cross landing.
  rail.cyl('Final landing post',*shape[-2][:2],E,shape[-2][2]+.001,.012,'Brass',14)
 return dict(centre=r.finish(),baluster=rail.finish(),walls=wall.finish(),platforms=land.finish())
