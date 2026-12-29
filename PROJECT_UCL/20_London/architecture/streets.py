"""Gower Street from Euston Square to Bedford Square. All dimensions are in the portico frame.
The kerbs follow a resampled OS-aligned way. Texture and camber use shared metric coordinates.
"""
import json,math,bisect,random,sys
from pathlib import Path
from math import sin,cos,pi,tau,hypot,atan2
import geo
from geo import mesh,box,group,beam,label,cyl,sphere,torus,instance,prototype
from campus_api import camera,route,CAMERAS,excavate
D=Path(__file__).resolve().parents[1];P=D.parent/'19_Campus'
W=json.loads((P/'geo/ways.json').read_text());byid={a['id']:a for a in W}
K='32 London / Gower Street / '
PALETTE=dict(chipAsh='57565A',chipBus='514F50',chipTrack='55575A',catEye='DDD6BF',yellowLine='E5BD63',lane='DBD6CE',
cover='4E4843',rustLine='80614A',tactile='B77867',paintRubber='292931',edgeChip='73736E',wetTimber='7D6755',camdenCharcoal='25282B',camdenPost='424442',camdenBlue='204A60',camdenInk='34363B',tflRed='BF3C30',tflBlue='192951',tflLight='F7ECDD',tflGold='FEC638',lampWarm='FFE6BB',walkSign='1D2223',seaGreen='396861',amber='F89021',laneAccent='A2AE94',bikeLime='AED039',gravelGutter='63594F',postShock='A6ABAA')
PALETTE.update({f'concreteFlag{i}':col for i,col in enumerate(['A6A29A','BAB5A9','999893','B1ABA1','9E9790','9F9E9B','B3AB9D'])})
# These are physical road junctions. The local centre of the carriageway turns north at Euston Square.
axis=sorted(set(tuple(p) for a in W if a.get('name')=='Gower Street' and a.get('highway')=='primary' for p in a['xy'] if -157.5<=p[0]<=619))
xs=[p[0]for p in axis];ys=[p[1]for p in axis]
def centre(x):
 j=max(0,min(len(xs)-2,bisect.bisect_right(xs,x)-1));u=(x-xs[j])/(xs[j+1]-xs[j])
 return ys[j]+(ys[j+1]-ys[j])*u
def bearing(x):return atan2(centre(x+1)-centre(x-1),2)
def at(x,u,z):return (x,centre(x)+u,z)
def stz(t):
 # Two per cent fall from the spine towards narrow side gutters.
 return -.056-.0125*abs(t)-.006*max(0.,min(1.,(abs(t)-4.40)*2.5))
def asphalt(x,t,lift=.0):return at(x,t,stz(t)+lift)
def omit(group,name,mat,center,size):
 x,y,z=center
 if name in ('Gower Street','Gower flag','East pavement') and group.startswith('01 Site /'):return True
 if group.startswith('08 Gower Street / Kerbs'):return True
 if 'Torrington Place • South entrance' in group and (name=='Street apron' or (name in ('Street','Kerb') and size[1]>size[0])):return True
 if 'Torrington Place • South entrance' in group and mat=='INSTANCE' and x>237 and y<0:return True
 if group=='10 Central Campus / Public realm' and name in ('Campus route','Edge') and -116<x<-96 and y<-51:return True
 if 'garden precinct' in group and name in ('Street','Flagged walk') and x<-110 and y<100:return True
 return False
def prepare():
 import lodges,central,wings
 # The two former west ranges originally had 2.96 m deep stairs which broke
 # through the fence and occupied the usable pavement. Form five compact risers.
 olddoor=wings.door;oldrail=lodges.fence;entries=[]
 def doorway(f,u,width=1.72,base=.71,top=4.05,text=None,stairs=True):
  g=f.offset(u)
  if not stairs or not (-65.62<g.y<-65.06 and 62<abs(g.x)<79):
   return olddoor(f,u,width,base,top,text,stairs)
  olddoor(f,u,width,base,top,text,False)
  entries.append(g.x)
  for j in range(5):
   depth=.339+j*.279
   g.l(0,depth*.5,-.05,base*(5-j)/5,width+.51,depth,'step','Entrance stair')
   g.b(0,depth-.009,base*(5-j)/5-.02,width+.556,.059,.047,'pale','Rounded nosing',.006)
 def opening(a,b,*args,**kw):
  if abs(b[0]-a[0])>53 and -68<a[1]<-65 and -68<b[1]<-65:
   for x in entries:
    t=(x-a[0])/(b[0]-a[0]);e=1.242/abs(b[0]-a[0])
    if e<t<1.-e:
     def at(r):return tuple(p+(q-p)*r for p,q in zip(a,b))
     oldrail(a,at(t-e),*args,**kw)
     return oldrail(at(t+e),b,*args,**kw)
  return oldrail(a,b,*args,**kw)
 wings.door=doorway;lodges.fence=opening
 lodges.streets=lambda:None
 excavate('01 Site / Datum',(-155,-83.131,-.219,155,-79.15,.015))
 excavate('11 Malet Street / Footways',(314.,-84.,-.32,623.,-69.2,.12))
 # The two cross streets cut the older western pavement back to the building thresholds.
 for a,b in [(-49,-37.5),(37.8,48.4)]:
  excavate('01 Site / Datum',(a,-109,-.3,b,-77,.1))
 excavate('10 Central Campus / Public realm',(-114,-88,-.28,-99,-55,.054))
 excavate('10 Central Campus / Public realm',(238,-75,-.3,251,20,.065))
 if 'bloomsbury' in sys.modules:
  import bloomsbury
  old=bloomsbury.road
  def road(w):
   p=w['xy'];x,y=p[len(p)//2]
   if w.get('name')=='Gower Street' and w.get('highway') in ('cycleway','primary'):return False
   if w.get('name')=='Torrington Place' and max(q[1]for q in p)<37 and min(q[1]for q in p)>-184:return False
   if w.get('name')in('Grafton Way','University Street','Gower Place')and -162<y<-48:return False
   if w.get('highway')in('footway','cycleway','path') and -160<x<617 and abs(y-centre(x))<9.05:return False
   if w.get('highway')in('footway','cycleway','path') and -137<y<9 and abs(243.1+.03*(y+75)-x)<7:return False
   return old(w)
  bloomsbury.road=road
def strip(name,rows,m):
 # rows are a pair of points left to right in local transverse coordinates
 v=[co for r in rows for co in r]
 if len(v)<4:return
 mesh(name,v,[(j,j+2,j+3,j+1) for j in range(0,len(v)-2,2)],m)
def segment(name,a,b,w,m,z=None):
 x,y,h=a;X,Y,H=b;den=hypot(x-X,y-Y)
 if den<.00001:return
 u=(y-Y)*w*.5/den;v=(X-x)*w*.5/den
 if z is not None:h=H=z
 mesh(name,[(x-u,y-v,h),(X-u,Y-v,H),(X+u,Y+v,H),(x+u,y+v,h)],[(0,1,2,3)],m)
def line(a,b,w=.095,m='lane',z=.0037):segment('Thermoplastic',(asphalt(*a,z)),(asphalt(*b,z)),w,m)
def signpost(x,y,east=True):
 # Gently tapering double sleeve and swept bracket. Grouped geometry remains editable.
 import lodges
 lodges.streetlight(x,y,-1 if east else 1)
 z=.008
 cyl('Spigot foot',(x,y,z+.042),.165,.084,'iron',18)
 for k in range(4):
  a=k*pi/2+.6;cyl('M16 fixing',(x+.131*cos(a),y+.131*sin(a),z+.094),.012,.023,'lead',6)
 for h in (.13,.47,.491,1.59,1.629):cyl('Band',(x,y,h),.115,.017,'camdenPost',12)
 if -89<x<249 and abs(x)>16:
  from wings import Face
  f=Face(x,y,0 if east else pi)
  f.b(0,.10,2.92,.39,.032,.54,'camdenPost','Repeater');f.b(0,.12,2.92,.36,.021,.51,'sash','Sign body')
  f.rod((0,.134,2.976),(0,.151,2.976),.152,'signalRed',28)
  f.rod((0,.151,2.976),(0,.155,2.976),.116,'inkwhite',28)
  label('Speed','20',f.p(0,.161,2.966),.146,'camdenInk',(pi/2,0,f.a),extrude=.001,bevel=.0002)
  label('Zone','M P H',f.p(0,.15,2.749),.052,'camdenInk',(pi/2,0,f.a),extrude=.001)
def gully(x,side):
 t=4.887*side;u,y,z=asphalt(x,t,.003)
 box('Channel',(u,y,z),(.63,.384,.010),'cover',bearing(x))
 box('Water gap',(u,y,z+.006),(.546,.296,.006),'black',bearing(x))
 for i in range(10):
  box('Trap bar',(x-.235+.052*i,y,z+.013),(.023,.32,.012),'edgeChip',bearing(x))
 for dy in (-.071,.071):box('Stay',(x,y+dy,z+.013),(.538,.016,.013),'cover',bearing(x))
 for j in (-1,1):
  cyl('Gully bolt',(x+j*.295,y,z+.009),.013,.012,'rustLine',6)
def cover(x,t,kerb=False):
 x,y,z=asphalt(x,t,.009) if not kerb else at(x,t,.012)
 for radius,h,m in ((.356,.001,'cover'),(.332,.004,'rustLine'),(.312,.007,'cover')):
  cyl('Rim',(x,y,z+h),radius,.009,m,40)
 for k in range(-5,6):
  hh=.052*k
  box('Cover tread',(x,y+hh,z+.013),(.55-abs(k)*.054,.019,.009),'edgeChip',rot=.007)
 torus('Seated iron',(x,y,z+.012),.274,.0065,'cover',32,5)
crossings=[-150.22,-52.31,-9.929,36.372,51.274,234.917,253.145,376.72,398.73,516.71,537.19,602.08]
junctions=[(-107.468,1,3.04,.088,46),(-43.122,-1,3.27,.035,95),(43.042,-1,3.27,.04,92),(243.1,0,5.01,.028,0),(385.87,-1,3.2,-.044,17),(526.34,0,3.4,-.011,17),(617.88,0,3.29,.0,19)]
def intersection(x,side,gap=0):
 return any(abs(x-c)<half+gap for c,s,half,slope,depth in junctions if s==side or s==0)
def walkway(x,side):return not intersection(x,side,.58)
def crossing(x,w):return any(abs(x-a)<w for a in crossings)
def make_surface():
 group(K+'01 / Two way running lanes')
 es=sorted(set([-157.5,618.,*xs]+[i for i in range(-157,618,3)]))
 for k,(a,b) in enumerate(zip([-5.25,-4.98,-3.33,0,3.33,4.98],[-4.98,-3.33,0,3.33,4.98,5.25])):
  strip('Gower · gutter' if k in (0,5) else 'Cycleway' if k in (1,4) else 'Cambered carriageway',
  [(asphalt(x,a),asphalt(x,b)) for x in es],('gravelGutter' if k in(0,5)else 'chipTrack' if k in(1,4)else 'chipAsh'))
 # The previous planar ground slab stops at the kerb. Cut a card-free vertical return at the boundary.
 for side in (-1,1):
  strip('Kerb foundation',[(asphalt(x,side*5.21,-.12),at(x,side*5.28,-.012)) for x in es],'edgeChip')
  strip('Joint bedding',[(at(x,side*5.21,-.021),at(x,side*10.32,-.021)) if side==1 else(at(x,side*10.32,-.021),at(x,side*5.21,-.021)) for x in es if x<619],'mortar')
 group(K+'02 / Granite kerbs, York flags and service boxes')
 rng=random.Random(197501)
 for side in (-1,1):
  def drop(x):
   return min(1.,max(0.,(3.12-min(abs(x-p) for p in crossings))/.96))
  def zdrop(x,t):
   return .004-.098*drop(x)*min(1.,max(0.,(7.21-t)/1.92))
  for i in range(-163,644):
   x=i*.96
   if not walkway(x,side):continue
   a=bearing(x);z=zdrop(x,5.24)
   box('Granite bullnose',at(x,side*5.183,z-.078),(.955,.235,.163),'granite',a,bevel=.008)
   if i%19==0 and not crossing(x,4.2):gully(x,side)
   if i%44==0 and -115<x<314 and not crossing(x,2):cover(x,side*6.691,True)
  for j in range(7):
   x=-157.5-.458*(j%2);t=5.309+j*.719;width=.713
   while x<618:
    sz=rng.choice([.738,.924,.956,.99,1.117,1.187]);u=x+sz*.5
    if walkway(u,side):
     h=rng.uniform(-.0011,.0008)
     y=min(t+width,10.37)
     if side==1 and abs(u)<73:y=min(y,-64.005-centre(u))
     if y>t+.03:
      # 2.5 mm chamfer with independent tilt at the dropped kerbs.
      rr=[]
      for pad,off in ((0.,-.033),(.001,-.0028),(.0036,0.)):
       for xm,ym in [(x+.003+pad,t+pad),(x+sz-.003-pad,t+pad),(x+sz-.003-pad,y-pad),(x+.003+pad,y-pad)]:
        rr.append(at(xm,side*ym,zdrop(xm,ym)+h+off))
      fs=[(8,9,10,11)]+[(k+g,k+(g+1)%4,k+(g+1)%4+4,k+g+4) for k in (0,4)for g in range(4)]
      mesh('Dressed flag',rr,fs if side>0 else [a[::-1]for a in fs],f'concreteFlag{rng.randrange(7)}')
    x+=sz
 group(K+'03 / Junction mouths')
 for x,sg,half,slope,length in junctions:
  for dr in ([sg] if sg else [1,-1]):
   y=centre(x);L=length if length else (110 if dr>0 else 95)
   def pt(d,r,z):return (x+slope*dr*d+r,y+d*dr,z)
   def road(d):return -.011 if d>=12.6 else -.019
   for shift in (-1,1):
    for t0,t1,z in [(5.001,10.9,-.018),(10.9,L,-.013)]:
     a=pt(t0,0,z);b=pt(t1,0,z);d0=pt(t0,half*shift,z);d1=pt(t1,half*shift,z)
     pts=[a,b,d1,d0];mesh('Cross street',pts,[(0,1,2,3) if shift*dr<0 else (3,2,1,0)],'chipBus')
    a=pt(5.001,0,-.136);b=pt(5.001,half*shift,-.136)
    mesh('Apron ramp',[a,b,pt(6.53,half*shift,-.010),pt(6.53,0,-.010)],[(0,1,2,3)],'chipBus')
    for k in range(6,int(L)):
     if x==243.1 and dr>0 and 65<k<75:continue
     box('Return kerb',pt(k+.5,shift*(half+.066),-.036),(.168,.992,.105),'granite',-atan2(slope,1))
     if k<L-2 and k%6==0:segment('Dash',pt(k,0,-.006),pt(k+2,0,-.006),.092,'lane')
     if k>8 and k<L-1:
      for j in (0,1):segment('No waiting',pt(k,shift*(half-.216+j*.114),-.006),pt(k+1,shift*(half-.216+j*.114),-.006),.056,'yellowLine')
    # Footways connect to the camera-visible cross-street blocks.
    if x in (-43.122,43.042,243.1,-107.468):
     width=3.32 if x!=243.1 else 3.81
     for j in range(5):
      for k in range(10,int(L)):
       if x==243.1 and dr>0 and 64<k<76:continue
       box('Side flag',pt(k+.5,shift*(half+.16+width/5*(j+.5)),-.019),(.196*width,.993,.041),'concreteFlag'+str(rng.randrange(7)),-atan2(slope,1))
    if x==243.1 and dr>0:
     for k in range(12,98,5):
      if 60<k<77:continue
      segment('Cycle divider',pt(k,shift*3.03,-.0051),pt(k+2.2,shift*3.03,-.0051),.1,'lane')
def markings():
 from lodges import cycle_icon,signal
 group(K+'04 / Crossings, signals and cycle protection')
 for x in range(-156,617,6):
  if not crossing(x,10)and not intersection(x,-1,2) and not intersection(x,1,2):line((x,0),(x+2.11,0),.092)
 for sign in (-1,1):
  for x in range(-156,617,3):
   u=x+1.5
   if not crossing(u,9.78)and not intersection(u,sign,1.68):
    for t in (4.731,4.866):line((x,t*sign),(x+3.,t*sign),.062,'yellowLine')
    line((x,3.306*sign),(x+1.95,3.306*sign),.102,'lane')
    if -145<x<339 and x%12==0 and not crossing(x,14):
     # Flexible separator in the buffer between cycles and general traffic.
     X=x+.941;rad=.188;ang=bearing(X);z=stz(3.184)
     p=asphalt(X,3.183*sign,.019)
     box('Track separator',p,(1.641,.291,.068),'paintRubber',ang,bevel=.022)
     for h in (-.7,-.24,.24,.7):box('Reflective inset',asphalt(X+h,3.183*sign,.056),(.193,.231,.007),'lane',ang)
     if x%24==0:
      cyl('Flexible bollard',asphalt(X,3.183*sign,.384),.052,.726,'camdenCharcoal',12)
      for f in (.37,.64):cyl('Reflector',asphalt(X,3.183*sign,f),.054,.117,'postShock',12)
  for x in range(-136,519,27):
   if not crossing(x,5) and not intersection(x,sign,8):cycle_icon(x,centre(x)+sign*4.06,sign)
  for x in range(-145,574,29):
   x=x+(3 if sign>0 else -6)
   if not crossing(x,5.5) and not intersection(x,sign,5.):signpost(x,centre(x)+sign*5.713,sign>0)
 for x in crossings:
  for side in (-1,1):
   for i in range(19):
    u=-4.792+i*.532;box('Delineator',asphalt(x+1.876*side,u,.014),(.109,.1,.012),'catEye',bearing(x))
   for off in (0,3.23*side,4.802*side):
    t=off
    for j in range(4):
     u=x+side*(2.16+j*1.964)
     if intersection(u,side,2):continue
     a=(u,t+.152*side);b=(u+1.891*side,t-.153*side);c=(u+1.87*side,t+.124*side)
     line(a,b,.085,'lane',.008);line(b,c,.085,'lane',.009)
   p=x+1.968*side;y=centre(p)+side*5.716
   signal(p,y,side)
   for col in range(10):
    for row in range(3):
     xx=x+(.316*(col-4.5));yy=centre(xx)+side*(5.527+row*.32)
     h=.004-.098*min(1.,(7.21-(5.527+row*.32))/1.92)
     box('Corduroy crossing',(xx,yy,h+.008),(.312,.32,.024),'tactile',bearing(xx))
     if x<=268 and x>=-120:
      for k in range(3):
       for j in range(3):
        cyl('Blister',(xx+(k-1)*.088,yy+(j-1)*.088,h+.023),.018,.01,'tactile',6)
   xx=x-side*4.1
   if not intersection(xx,side,2):line((xx,.13*side),(xx,4.425*side),.221,'lane',.018)
 for j in range(-9,25):cover(j*13.814+.5,1.81*(-1)**j)
def street_views():
 def shot(i,n,p,t,lens,shift=.0,ev=0):
  camera(i,n,p,t,lens);CAMERAS[i].update(shift=shift,ev=ev)
 shot(121,'Gower Street · to Euston Square',(121,-72.51,1.57),(-65,-74.92,4.25),64,.059)
 shot(122,'The lodges · across the carriageway',(-17,-79.9,1.7),(0,-52,3.7),33,.102)
 shot(123,'Waterhouse · Cruciform',(-50.441,-68.364,1.65),(6,-85,6.2),36,.061)
 shot(124,'Waterstones · Torrington Place',(218,-67.96,1.6),(265,-66,5.2),42,.047)
 shot(125,'The portico · roof study',(63,-27,90),(-42,5,12),26,0)
 shot(126,'East pavement · University Street',(57.5,-69.162,1.55),(-44.75,-82.8,4.84),72,.052)
 shot(127,'After a shower · pavement level',(18,-69.1,.47),(-8,-75.66,1.63),54,.069)
 shot(128,'Dusk · from the crossing',(-9.86,-78.77,1.63),(-.5,-56,2.84),30,.095)
 shot(129,'Two hundred years · from Cruciform',(-.38,-82.36,1.61),(-.29,6.4,6.95),41,.099)
 shot(130,'Gower St · southbound',(-80,-77.55,1.54),(80,-73.9,4.8),77,.047)
def build():
 make_surface();markings();street_views()
