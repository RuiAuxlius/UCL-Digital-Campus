"""The northern gateway to the UCL walk. Geometry at Euston Square.
Underpass cut: two road centrelines, with relative levels from DSM cross sections.
The station portals are entrance studies. Underground networks are not modelled.
"""
from pathlib import Path
import sys,json,random,geo
from math import *
import shapely as sh
from shapely.geometry.polygon import orient
from geo import box,cyl,beam,mesh,prism,group,instance,prototype,label
from campus_api import camera,CAMERAS,route,area,excavate
from wings import Face
import streets
from transport import euston as outer
from skyline import axesOut,axes,poly
K='56 • Euston Square / '
EXCLUDE={95023721,95023723,95023725,746156596}
PALETTE=dict(ewConcrete='98938C',ewScar='7B776C',ewDark='3D4043',ewRail='505251',ewTarmac='4A4746',ewTact='B08D61',ewMortar='787471',
 ewCream='DDD2C3',ewSoot='BFBAAF',ewPearl='EEE3D2',ewZinc='7C8083',ewSash='B6B9AF',ewBack='343C46',ewBlack='22252B',ewPane='324A56',
 ewBlind='848884',ewShade='768188',ewNight='41535F',ewBrass='D6B68C',ewWine='6E2125',ewGold='D1AF71',ewWindow='643D2D',
 ewWarm='FFCE8A',ewMaroon='A54238',ewTerracotta='92604A',ewGreen='2F4B3E',ewBlue='1E3670',ewLinen='FBF2E4',ewTile='D8CFBA',ewTube='C82C30',
 ewSilver='86888C',ewWhite='DDDBD2',ewSign='303749',ewObsidian='282C30',ewIron='3F4446',ewStone='A49986',ewGarden='43512B',ewHoard='405159',
 ewReflect='425A65',ewBronze='756751',ewWarmGlass='9B7C56',ewTeal='2C5859',ewBlackstone='2F3035',ewTruss='63605D')
rng=random.Random(197217)
def lerp(t,p):
 a,b=p[0]
 if t<=a:return b
 for c,d in p[1:]:
  if t<=c:return b+(t-a)*(d-b)/(c-a)
  a,b=c,d
 return b
west=[(-226,-196.16),(-206.5,-190.1),(-198.7,-182.0),(-180.9,-176.1),(-157.3,-174.7),(-136.2,-173.9),(-111.5,-172.),(-101.8,-170.1),(-86.9,-166.5),(-79.5,-163),(-75.7,-160.1),(-68,-159.3),(-58.3,-160.1),(-33.4,-158.7),(-29.7,-160.1),(-17.,-159.),(-9.4,-158.3),(42.1,-150.8),(84.9,-148.),(109.7,-145.5),(134.,-142.3)]
# Section level at x0 relates to its adjacent pavement, not a single OS height.
center=[(-226,-214.1),(-198.6,-208.43),(-151.1,-199.77),(-129.,-194.15),(-110.5,-189.1),(-85.,-181.75),(-49.,-170.76),(-28.,-165.82)]
def cf(y):return lerp(y,center)
def height(y):return lerp(y,[(-229,-6.415),(-198.2,-6.31),(-179,-5.206),(-155,-3.817),(-131,-2.226),(-115,-1.254),(-100,-.478),(-91,-.111),(-86.5,-.066),(-24,-.062)])
def cw(y):return lerp(y,[(-229,8.191),(-198,8.319),(-118,8.271),(-68,8.297),(-49,7.55),(-28,5.716)])
def east(y):return outer(y) if y<88 else lerp(y,[(88,outer(88)),(109.9,-158.1),(123.,-156.1)])
def westside(y):return lerp(y,west)
def width(y,s):
 if s<0:return lerp(y,[(-220,3.64),(-185,3.28),(-139,3.574),(-103,3.793),(-73,4.232),(-52,3.771),(-28,4.956),(-17,5.823),(88,5.283),(111,5.572)])
 return lerp(y,[(-220,4.75),(-200,5.58),(-181,5.533),(-128,4.564),(-105,4.839),(-78,5.613),(-64,3.713),(-29,4.193),(-17,5.638),(112,5.543)])
def track(func,a,b,step=3.1):
 n=max(1,ceil((b-a)/step));return [(func(a+(b-a)*i/n),a+(b-a)*i/n)for i in range(n+1)]
def channel():
 pts=track(lambda y:cf(y)-cw(y)-.096,-228.91,-86.52)+track(lambda y:cf(y)+cw(y)+.096,-228.91,-86.52)[::-1]
 return sh.Polygon(pts).buffer(0)
Bshaft=sh.box(-192.207,-48.546,-187.429,-44.997)
WELL=sh.union_all([channel(),Bshaft])
def cut(fn):
 def clipped(name,loc,dims,m,*a,**kw):
  if name not in ('Paved city','Municipal test pad'):return fn(name,loc,dims,m,*a,**kw)
  x,y,z=loc;w,d,h=dims
  p=sh.box(x-w*.5,y-d*.5,x+w*.5,y+d*.5)
  if not p.intersects(WELL):return fn(name,loc,dims,m,*a,**kw)
  from campus_api import _prism
  _prism(name,p.difference(WELL),z-h*.5,z+h*.5,m,0)
 return clipped
def prepare():
 excavate('01 Site / Datum',(-224.4,-229.1,-1.184,-166.1,-43.14,.086))
 if 'bloomsbury'in sys.modules:
  import bloomsbury
  bloomsbury.box=cut(bloomsbury.box)
  prev=bloomsbury.road
  def revised(w):
   pts=w['xy'];xy=pts[len(pts)//2];name=w.get('name','')
   if name=='Euston Underpass':return 0
   if name=='Euston Road'and any(-216<y<108 for x,y in pts):return 0
   if name=='North Gower Street'and max(x for x,y in pts)>-249:return 0
   if w.get('highway')in ('cycleway','path','steps','footway') and len(pts)>1 and (sh.LineString(pts).intersects(WELL) or -203<xy[0]<-145 and -162<xy[1]<99):return 0
   return prev(w)
  bloomsbury.road=revised
def strip(rows,m,name='Profile',rev=False):
 n=len(rows)
 mesh(name,[p for row in rows for p in row],[(i,i+1,i+3,i+2)if not rev else (i,i+2,i+3,i+1) for i in range(0,2*n-2,2)],m)
def deck(p,z,m,name):
 for tri in sh.get_parts(sh.constrained_delaunay_triangles(p)):
  pts=list(orient(tri,sign=1).exterior.coords)[:-1];mesh(name,[(x,y,z)for x,y in pts],[(0,1,2)],m)
def line(a,b,w,m,z=.004):
 x,y,u=a;X,Y,U=b;d=atan2(Y-y,X-x);L=hypot(Y-y,X-x)
 dx,dy=-sin(d)*w*.5,cos(d)*w*.5
 mesh('Thermoplastic',[(x-dx,y-dy,u+z),(X-dx,Y-dy,U+z),(X+dx,Y+dy,U+z),(x+dx,y+dy,u+z)],[(0,1,2,3)],m)
def retaining():
 group(K+'01 · Euston Road / Underpass, retaining walls and median')
 Y=[-228.89+i*2. for i in range(100)]+[-28.1]
 def p(y,k,z=0):return cf(y)+k*cw(y),y,height(y)+z
 for s in (-1,1):
  strip([(p(y,s*.038),p(y,s*.994))for y in Y],'chipAsh','Splayed carriageway',s<0)
  strip([(p(y,s*.984),p(y,s*1.029))for y in Y],'gravelGutter','Edge channel',s<0)
  for i,(y,Y2)in enumerate(zip(Y,Y[1:])):
   if i%3==0:line(p(y,s*.508),p(Y2,s*.508),.116,'lane')
   line(p(y,s*.918),p(Y2,s*.918),.085,'lane')
   line(p(y,s*.103),p(Y2,s*.103),.091,'lane')
   if y<-91:
    a=p(y,s*.033,.656);b=p(Y2,s*.033,.656)
    beam('Coiled rail',a,b,.081,'ewZinc',6)
    beam('Median post',p(y,s*.028),p(y,s*.028,.712),.062,'ewRail',6)
  for i,(y,v) in enumerate(zip(Y,Y[1:])):
   if y>-87:continue
   x=cf(y)+s*cw(y);X=cf(v)+s*cw(v)
   za=height(y)-.106;zb=height(v)-.106
   mesh('Concrete retaining panel',[(x,y,za),(X,v,zb),(X,v,.126),(x,y,.126)],[(0,3,2,1)if s>0 else (0,1,2,3)],'ewConcrete'if i%5 else 'ewScar')
   a=atan2(v-y,X-x);w=hypot(X-x,v-y)
   if y<-198.54:continue
   box('Top kerb',((x+X)*.5,(y+v)*.5,.117),(w+.035,.433,.451),'ewSoot',a,.006)
   for u in (.411,.546,.713,.885,1.068):beam('Galvanised rail',(x,y,u),(X,v,u),.045 if u>1.06 else .032,'ewRail',6)
   for off in (0,.5):
    px=x+(X-x)*off;py=y+(v-y)*off
    box('Rail stay',(px,py,.654),(.082,.124,.926),'ewRail',a)
    box('Amber reflector',(px,py,.848),(.093,.148,.084),'amber',a)
   beam('Panel joint',(x-s*.012,y,za),(x-s*.012,y,.192),.02,'ewDark',4)
 strip([(p(y,-.039),p(y,.039))for y in Y],'ewDark','Centre refuge')
 for z in (.061,.181):
  strip([(p(y,-.036,z),p(y,.036,z))for y in Y],'ewConcrete','Divider')
 for s in (-1,1):strip([(p(y,s*.036),p(y,s*.036,.189))for y in Y],'ewConcrete','Divider flank',s>0)
 # Real mouth and return. A short passage disappears beneath the next junction.
 lid=[(cf(y)+s*cw(y)+s*.221,y)for s,y in ((-1,-228.94),(1,-228.94),(1,-198.64),(-1,-198.64))]
 prism('Headwall',lid,-.985,-.039,'ewConcrete')
 box('Portal shadow',(cf(-228.75),-228.71,-3.2),(16.6,.215,6.45),'ewObsidian')
 beam('Tunnel brow',(cf(-198.64)-8.43,-198.64,.135),(cf(-198.64)+8.43,-198.64,.135),.276,'ewSoot',6)
 for i in range(24):
  x=cf(-198.64)+(i-11.5)*.705
  box('Guarding',(x,-198.646,.603),(.063,.077,.981),'ewRail')
  if i%3==1:box('Portal liner',(x,-198.502,-.624),(1.919,.077,.092),'ewWarm')
 for z in (.482,.693,.908,1.08):beam('Guard',(cf(-198.64)-8.49,-198.642,z),(cf(-198.64)+8.49,-198.642,z),.039,'ewRail')
 for s in (-1,1):
  for k in range(4):box('Recessed luminaire',(cf(-202-k*6)+s*4.461,-202-k*6,-1.028),(.23,2.41,.109),'ewWarm')
def lanes():
 group(K+'01 · Euston Road / Surface lanes and merge')
 ys=sorted(set([v for v in range(-222,126,2)]+[-198.6,-75.98,-28.,-29.7,123.8]))
 for sign,curve in [(-1,east),(1,westside)]:
  def pt(y,d,z=0):return curve(y)+d*width(y,sign),y,-.058+z
  strip([(pt(y,-1.013),pt(y,1.013))for y in ys],'chipBus' if sign<0 else 'chipAsh','Station approach')
  for k,(a,b)in enumerate(zip(ys,ys[1:])):
   if a<-208 or b>116:continue
   if k%3==1:line(pt(a,0),pt(b,0),.118,'lane')
   gap=(-81.68<a<-64.81)
   if not gap and not (-61<a<-53 or -121<a<-99):
    for u in (0.,.201):line(pt(a,sign*(1-(.268+u)/width(a,sign))),pt(b,sign*(1-(.268+u)/width(b,sign))),.087,'tflRed'if a<-35 else 'yellowLine')
   if a>-97 and a<-32 and k%4==2:line(pt(a,-sign*.762),pt(b,-sign*.762),.143,'lane')
   if gap:continue
   x,y,z=pt(a,sign);X,Y,Z=pt(b,sign)
   box('Granite edging',((x+X)*.5,(y+Y)*.5,-.058),(hypot(X-x,Y-y)+.012,.232,.193),'granite',atan2(Y-y,X-x),.004)
  # Fill residual triangular islands between the two roads. Leave the underpass open.
  def inner(y):return curve(y)-sign*width(y,sign)
  for a,b in zip(ys,ys[1:]):
   if a<-197 or a>-32:continue
   def edge(y):return cf(y)+sign*(cw(y)+.184)
   if min((inner(d)-edge(d))*sign for d in (a,b))<.018:continue
   rows=[((edge(y),y,.012),(inner(y),y,.012)) for y in (a,b)]
   strip(rows,'ewScar','Refuge',sign<0)
  # Separate paving outside each carriageway.
  for a,b in zip(ys,ys[1:]):
   if a<-209 or a>105 or -82.7<a<-64.27:continue
   if sign<0 and -51.12<a<-42.71:continue
   def point(y,t):return curve(y)+sign*(width(y,sign)+t),y,.005
   strip([(point(y,.04),point(y,4.97))for y in (a,b)],'concreteFlag1','Footway',sign<0)
   for j in range(7):line(point(a,j*.765+.231),point(b,j*.765+.231),.012,'ewMortar',.0025)
   line(point(a,.15),point(a,4.869),.012,'ewMortar',.0025)
 # The station split and wider convergence east of the cutting.
 strip([((east(y)+width(y,-1)-.11,y,-.073),(westside(y)-width(y,1)+.11,y,-.073))for y in ys if y>=-28.],'chipAsh','Merge')
 for y in range(-21,111,3):
  x=(east(y)+westside(y))*.5
  box('Divider block',(x,y,.034),(.745,3.11,.226),'ewSoot',-.107,.006)
 group(K+'01 · Euston Road / North Gower Street')
 def gy(x):return lerp(x,[(-252.,-72.57),(-230.,-73.1),(-198.83,-74.86),(-191.834,-75.98)])
 for a in range(-252,-192):
  b=a+1.011
  strip([((x,gy(x)-4.632,-.059),(x,gy(x)+4.632,-.059))for x in(a,b)],'chipAsh','North Gower',True)
  for s in (-1,1):
   if a>(-197 if s>0 else -201):continue
   strip([((x,gy(x)+s*4.578,.001),(x,gy(x)+s*9.859,.001))for x in(a,b)],'concreteFlag0','North Gower footpath',s>0)
   line((a,gy(a)+s*4.117,-.054),(b,gy(b)+s*4.117,-.054),.117,'yellowLine')
   for j in range(6):line((a,gy(a)+s*(4.927+j*.911),.001),(b,gy(b)+s*(4.927+j*.911),.001),.014,'ewMortar',.002)
   line((a,gy(a)+s*4.64,.001),(a,gy(a)+s*9.853,.001),.014,'ewMortar',.002)
  if a%4 in(0,1):line((a,gy(a),-.05),(b,gy(b),-.05),.097,'lane')
 # Leave a continuous pad for the actual Gower exit.
 strip([((x,-79.584,-.065),(x,-68.471,-.065)) for x in(-163.548,-157.117)],'chipAsh','Gower approach',True)
 # Box junction, give-way teeth and pedestrian studs.
 for sign,c,ww in [(-1,(-191.561,-75.58),7.981),(1,(-160.111,-74.233),8.475)]:
  f=Face(*c,-.125 if sign<0 else -.036)
  for k in range(4):
   a=Face(c[0],c[1],f.a+k*pi*.5)
   line(a.p(-ww*.5,ww*.5,-.042),a.p(ww*.5,ww*.5,-.042),.139,'yellowLine')
  for slope in (-1,1):
   for j in range(-3,4):
    t=j*ww/3.69
    q=abs(t)*.5;u=t*.5
    line(f.p(-ww*.5+q+u,slope*(-ww*.5+q-u),-.041),f.p(ww*.5-q+u,slope*(ww*.5-q-u),-.041),.088,'yellowLine')
  for k in (-1,1):
   for j in range(17):f.b((j-8)*.452,k*6.69,-.043,.097,.084,.012,'lane','Crossing stud')
def text(f,mark,x,t,z,h,m='ewLinen',th=.0028):
 label('Enamel lettering',mark,f.p(x,t,z),h,m,(pi/2,0,f.a),extrude=th,bevel=.00041)
def ring(f,u,t,z,r,R,b,w,m,N=48):
 vs=[];fs=[]
 for i in range(N):
  a=i*tau/N
  vs.extend(f.p(u+ra*cos(a),t+d,z+ra*sin(a)) for ra,d in ((r,b),(R,b),(R,w),(r,w)))
  k=i*4;l=(i+1)%N*4
  for j in range(4):fs.append((k+j,k+(j+1)%4,l+(j+1)%4,l+j))
 mesh('Illuminated ring',vs,fs,m)
def roundel(x,y,a,top=3.841):
 f=Face(x,y,a)
 cyl('Post foot',(x,y,.416),.138,.818,'ewIron',18,.103)
 cyl('Tapered post',(x,y,top*.444),.107,top*.888,'ewSilver',20,.075)
 for z in (.881,1.856,top-.71):cyl('Coupling',(x,y,z),.123,.045,'ewIron',20)
 ring(f,0,0,top,.397,.637,-.113,.113,'ewObsidian')
 for s in (-1,1):
  q=f.offset(0,0,pi if s<0 else 0)
  ring(q,0,0,top,.419,.607,.111,.125,'ewTube')
  q.b(0,.079,top,1.63,.139,.331,'ewObsidian','Roundel case',.021)
  q.b(0,.152,top,1.579,.018,.291,'ewWhite','Keyline',.012)
  q.b(0,.166,top,1.554,.014,.263,'ewBlue','Transport enamel',.007)
  text(q,'UNDERGROUND',0,.18,top,.166)
def entrance_a():
 group(K+'02 · Underground / South entrance A')
 f=Face(-127.72,-11.841,-.09409).offset(2.156,48.331)
 # The actual approach line is slightly oblique to Gower Street.
 f.b(0,-4.42,.027,8.912,10.21,.13,'ewTile','Travertine')
 f.b(0,-4.233,3.686,8.902,9.718,.244,'ewSilver','Soffit')
 for j in range(14):
  f.b(0,.543-j*.713,.094,8.87,.008,.003,'ewMortar','Paving joint')
 for j in range(12):f.b(-4.00+j*.716,-4.442,.094,.008,10.03,.003,'ewMortar','Paving joint')
 f.b(.217,.058,3.372,8.372,.43,.581,'ewIron','Air supply')
 for i in range(8):f.b(0,.309,3.144+i*.064,8.588,.121,.031,'ewZinc','Baffle')
 f.b(-.293,.27,2.927,5.893,.4,.37,'ewObsidian','Enamel nameboard')
 f.b(-.293,.481,2.928,5.836,.046,.298,'ewBlue','Ticket hall name')
 text(f,'EUSTON  SQUARE  STATION',-.311,.519,2.931,.224)
 for u in (-4.001,3.654):
  f.b(u,.218,1.621,1.019,.142,1.413,'ewIron','Frame')
  f.b(u,.303,1.621,.965,.053,1.332,'ewLinen','Entry information')
  text(f,'Travel information',u,.348,2.106,.09,'ewBlue')
  for j in range(5):
   f.b(u,.337,1.944-j*.201,.826,.018,.022,'ewSilver','Fine rule')
   f.b(u-.246,.338,1.87-j*.201,.303,.023,.081,('ewMaroon','ewGreen','ewBlue','ewGold','ewSign')[j],'Status')
   f.b(u+.164,.338,1.854-j*.201,.425,.019,.036,'ewZinc','Detail')

 for x in (-4.41,-2.953,2.525,4.317):
  cyl('Chrome drum',f.p(x,.139,1.97),.122,3.94,'ewSilver')
  cyl('Collar',f.p(x,.139,.195),.155,.279,'ewIron')
  cyl('Upper casing',f.p(x,.139,3.479),.168,.9,'ewSilver')
 for shift,c in [(-3.743,1.48),(3.468,1.73),(-2.381,1.183),(2.067,.952)]:
  f.b(shift,.114,1.41,c,.076,2.711,'clearPane','Laminated door')
  for z in (.747,1.433):f.b(shift,.164,z,c,.032,.074,'ewBlue','Sight band')
  for side in (-1,1):f.b(shift+side*c*.492,.135,1.414,.046,.083,2.707,'ewSilver','Glass rail')
  for z in (.141,2.69):f.b(shift,.113,z,c,.099,.095,'ewIron','Foot rail')
 for u in (-4.198,4.191):
  f.b(u,-4.514,1.929,.223,9.921,3.687,'ewTile','Flank')
  for y in (.14,-1.21,-2.56,-3.91,-5.26,-6.61,-7.96):
   f.b(u*.966,y,1.834,.076,.031,3.43,'ewSilver','Joint')
  for h in (.315,1.111,2.622,3.426):f.b(u*.969,-4.437,h,.103,9.378,.065,'ewBlue','Tile band')
 for u in (-2.671,.041,2.741):
  for i in range(4):
   t=-1.17-i*2.14
   f.b(u,t,3.498,1.503,.261,.085,'ewLinen','Lightbox')
   if i%2==0:area('Underground · diffused fitting',f.p(u,t,3.413),74.,1.603,.391,color=(.995,.918,.796))
 f.b(0,-9.13,1.906,8.85,.181,3.734,'ewObsidian','Lower concourse return')
 for z in (.124,.591,2.775,3.491):f.b(0,-8.932,z,8.89,.241,.127,'ewSilver','Landing fascia')
 for k in (-1,1):
  f.b(k*2.345,-6.117,.648,2.791,.14,1.131,'clearPane','Balustrade')
  f.rod((k*.942,-6.112,1.107),(k*3.746,-6.112,1.107),.042,'ewSilver',12)
  for j in range(4):f.b(k*(.957+j*.921),-6.112,.602,.047,.127,1.093,'ewIron','Baluster')
 f.b(0,-6.232,2.934,4.149,.112,.487,'ewBlue','Wayfinding')
 text(f,'Central London    ↓    Tickets',0,-6.161,2.917,.199)
 for k in (-1,1):
  f.b(k*2.196,-8.924,1.738,2.053,.151,2.307,'ewZinc','Enclosure')
  f.b(k*2.196,-8.831,1.739,1.89,.105,2.17,'ewNight','Lift doors')
  f.b(k*2.196,-8.769,1.739,.039,.044,2.15,'ewSilver','Parting line')
 roundel(*f.p(-4.988,3.031,0)[:2],-.084,3.781)
 # A projecting corner sign turns to readers on the Gower Street pavement.
 return f
def entrance_b():
 group(K+'02 · Underground / North entrance B')
 slab=sh.box(-193.881,-53.6,-182.776,-41.371).intersection(sh.Polygon([(east(y)-width(y,-1)+.03,y)for y in range(-55,-38)]+[(-199,-39),(-199,-55)]))
 deck(slab.difference(Bshaft),.014,'ewStone','Granite around entrance')
 f=Face(-187.46,-46.745,pi*.5)
 for i in range(10):
  f.b(0,-.128-.248*i,-.164*(i+1)-.164,3.411,.253,.329,'ewStone','Public stair')
  f.b(0,-.028-.248*i,-.164*(i+1)+.005,3.373,.051,.019,'ewSoot','Contrasting tread')
 f.b(0,-3.581,-1.75,3.576,2.193,.22,'ewTile','Landing')
 for j in range(4):f.b(0,-2.61-.574*j,-1.638,3.432,.01,.003,'ewMortar','Joint')
 for j in range(6):f.b(-1.435+j*.574,-3.525,-1.638,.011,2.088,.003,'ewMortar','Joint')
 for side in (-1,1):
  q=f.offset(1.766*side,-2.382,-side*pi*.5)
  q.b(0,-.071,-.818,4.801,.164,2.212,'ewTile','Glazed ceramic lining')
  for k in range(11):q.b(0,.019,-1.641+.192*k,4.789,.028,.008,'ewMortar','Tile joint')
  for k in range(25):q.b(-2.305+.192*k,.019,-.752,.008,.026,2.004,'ewMortar','Tile joint')
  q.b(0,.046,.209,4.849,.246,.147,'ewBlackstone','Coper')
  for j in range(34):q.b(-2.308+j*.14,.041,.744,.035,.052,1.108,'ewIron','Wrought guard')
  for z in (.381,1.199,1.282):q.b(0,.042,z,4.76,.092,.059,'ewIron','Railing')
  for j in range(5):q.b(-2.319+j*1.166,.052,.794,.081,.098,1.246,'ewBlack','Cast post')
  q.b(0,.062,2.581 if side>0 else .416,4.816,.21,2.429 if side>0 else .025,'ewZinc','Station flank')
  q.b(.32,.182,.331,.47,.224,.277,'ewLinen','Light case',.022)
  f.rod((1.582*side,-.021,.808),(1.582*side,-2.546,-.851),.037,'ewBlack',10)
 f.b(0,-4.746,1.944,3.821,.437,3.78,'ewTeal','Rendered upper return')
 for x in (-.761,.769):
  f.b(x,-4.519,1.636,.616,.117,1.559,'ewSash','Window surround')
  f.b(x,-4.446,1.645,.519,.068,1.419,'ewPane','Upper window')
  f.b(x,-4.405,1.608,.535,.039,.026,'ewSash','Window transom')
 for i in range(2):
  f.b(-1.271+2.547*i,-4.334,-.633,.789,.107,1.044,'ewWhite','Passenger information')
  for z in range(7):f.b(-1.271+2.547*i,-4.265,-.303-.11*z,.612,.044,.026,'ewSilver','Printed line')
 f.b(0,-4.523,-.651,3.507,.216,2.068,'ewTile','Lower return')
 for k in range(11):f.b(0,-4.4,-1.63+.19*k,3.41,.031,.009,'ewMortar','Tile')
 for k in range(18):f.b(-1.61+.19*k,-4.395,-.723,.009,.035,1.992,'ewMortar','Tile')
 for i in range(9):
  u=-4.254+i*.507
  f.b(1.747,u,1.968,.174,.496,3.931,'ewStone','Polished granite')
 f.b(0,-4.379,.128,3.548,.313,.198,'ewIron','Capping')
 f.b(0,-4.324,-.486,1.413,.101,.719,'ewWhite','Enamel')
 text(f,'EUSTON SQUARE',0,-4.261,-.294,.111,'ewSign')
 text(f,'STATION',0,-4.261,-.433,.108,'ewSign')
 f.b(0,-4.243,-.636,.835,.037,.129,'ewMaroon','Line')
 text(f,'METROPOLITAN',0,-4.212,-.638,.078)
 for x in (-.919,0,.919):
  f.b(x,-4.153,.171,.312,.264,.142,'ewWarm','Bulkhead',.018)
 area('Station B stair light',f.p(-.095,-3.627,.576),88,1.477,.39,color=(1,.788,.466))
 f.rod((0,0,.807),(0,-2.544,-.861),.041,'ewIron',10)
 for i in (0,4,9):cyl('Centre post',f.p(0,-.249*i-.05,.368-.164*i),.045,.994,'ewIron',10)
 roundel(-187.458,-48.782,-.317,3.596)
def post(x,y,a,kind=0):
 f=Face(x,y,a);h=8.14 if kind==1 else 6.75
 cyl('Cast foot',f.p(0,0,.607),.139,1.184,'ewIron',14,.101)
 cyl('Lighting column',f.p(0,0,h*.5+.276),.093,h-.486,'ewRail',12,.063)
 for z in (.244,1.211,1.399,2.153,h-.19):cyl('Sleeve',f.p(0,0,z),.116,.069,'ewBlackstone',12)
 if not kind:
  for k in range(16):
   def pt(i):
    t=pi*i/16;return 0,-.603+.603*cos(t),h-.502+.635*sin(t)
   f.rod(pt(k),pt(k+1),.035,'ewIron')
  c=f.p(0,-1.211,h-.576)
  for z,r,R in ((0,.313,.113),(.114,.10,.075),(.177,.079,.043)):cyl('Lamp cap',(c[0],c[1],c[2]+z),r,.163,'ewIron',16,R)
  cyl('Glass bowl',(c[0],c[1],c[2]-.137),.119,.161,'ewWarm',12,.213)
 else:
  f.rod((0,0,h-.138),(0,-1.759,h+.156),.089,'ewIron')
  f.b(0,-1.912,h+.153,.481,1.323,.191,'ewIron','Cowl',.014)
  f.b(0,-1.992,h+.062,.388,.899,.039,'ewWhite','Array')
def stop(x,y,a,code,shelter=True):
 f=Face(x,y,a)
 cyl('London stop',(x,y,1.887),.049,3.766,'ewTube',14)
 cyl('Stop flag holder',(x,y,2.72),.055,1.94,'ewWhite',12)
 ring(f,0,0,3.923,.002,.236,-.056,.056,'ewTube',32)
 for side in (-1,1):
  q=f.offset(0,0,0 if side>0 else pi)
  text(q,code,0,.069,3.926,.227)
  q.b(0,.06,2.962,.682,.102,1.293,'ewWhite','Flag')
  ring(q,0,.126,3.358,.123,.19,0,.018,'ewTube',24)
  q.b(0,.154,3.36,.573,.034,.087,'ewTube','London buses')
  text(q,'BUSES',0,.18,3.362,.073)
  q.b(0,.123,3.007,.671,.037,.231,'ewIron','Stop name')
  text(q,'Euston Square' if code!='W' else 'University College',0,.15,3.063,.068)
  text(q,'Station'if code!='W' else 'Hospital',0,.15,2.968,.082)
  for k in range(4):q.b(0,.129,2.641-.073*k,.602,.021,.006,'ewDark','Timetable')
  q.b(-.165,.151,2.782,.217,.036,.136,'ewTube','Route')
  text(q,'390',-.165,.183,2.786,.111)
  q.b(0,.079,1.362,.45,.085,.806,'ewIron','Lower case')
  q.b(0,.133,1.361,.4,.023,.75,'ewWhite','Schedule')
  for i in range(8):q.b(0,.15,1.065+i*.085,.352,.013,.018 if i!=7 else .07,'ewBlue','Printed line')
 if not shelter:return
 g=f.offset(-3.969,-.876)
 for u in (-2.63,-1.31,0,1.31,2.63):
  g.b(u,-.471,1.294,.081,.121,2.588,'ewIron','Shelter post')
  g.b(u,.131,2.546,.089,1.607,.128,'ewSilver','Rafter')
 for x0 in (-1.965,-.656,.656,1.965):g.b(x0,-.462,1.348,1.244,.036,2.232,'clearPane','Safety glass')
 for i in (0,1):g.b(0,-.431,1.274+i*.198,5.289,.021,.051,'ewWhite','Visibility strips')
 g.b(0,.157,2.619,5.77,1.847,.11,'ewSilver','Bus shelter canopy')
 g.b(0,1.035,2.629,5.811,.146,.258,'ewTube','Red fascia')
 text(g,'Euston Square Station',0,1.126,2.627,.161)
 for u in (-.663,.662):g.b(u,-.176,.492,1.264,.337,.105,'ewMaroon','Bench',.014)
 for u in (-1.102,0,1.102):g.b(u,-.193,.257,.087,.287,.493,'ewIron','Bench leg')
 g.b(2.613,.214,1.352,.157,1.403,2.43,'ewBlackstone','Poster format')
 for u in (-1,1):g.b(2.613+u*.084,.214,1.367,.027,1.288,2.288,'ewTeal','Panel')
def window(f,u,z,w,h,style=0):
 m=['ewWhite','ewBronze','ewSilver','ewIron'][style]
 f.b(u,-.021,z,w+.144,.096,h+.118,'ewObsidian','Architrave shadow')
 f.b(u,.038,z,w,.075,h,rng.choice(('ewNight','ewShade','ewBlind','ewBack','ewShade','ewWarmGlass')if style else ('ewSash','ewBlind','ewBlind','ewShade','ewNight')),'Casement glazing')
 if style<2:
  d=rng.uniform(.09,.93)*h
  if rng.random()>.17:f.b(u,.079,z+(h-d)*.5,w-.064,.018,d,rng.choice(('ewSash','ewSoot','ewCream','ewZinc')),'Blind')
 for side in (-1,1):
  f.b(u+side*(w*.5+.004),.092,z,.067,.149,h+.124,m,'Frame')
  f.b(u,.102,z+side*h*.5,w+.077,.14,.072,m,'Head')
  f.b(u+side*(w*.5+.078),.108,z,.093,.251,h+.218,'ewSoot'if not style else 'ewStone','Jamb')
 if w>.954:f.b(u,.113,z,.046,.094,h-.016,m,'Mullion')
 if style or h>1.852:f.b(u,.127,z+h*.144,w,.134,.061,m,'Transom')
 if style==1:
  for side in (-1,1):f.b(u+side*w*.24,.109,z,.033,.066,h,m,'Crittall')
 if not style:
  # A shallow segmental top to the rendered window.
  for k in range(8):
   def q(i):return (u+w*(i/8-.5),z+h*.5+.071*sin(pi*i/8)+.012)
   x,a=q(k);X,b=q(k+1)
   f.poly([(x,a),(X,b),(X,z+h*.5+.157),(x,z+h*.5+.157)],.013,.168,'ewSoot','Painted arch')
 f.b(u,.113,z-h*.5-.092,w+.347,.354,.123,'ewSoot'if style<2 else 'ewZinc','Projected sill',.006)
def parapet(f,w,z,top=False):
 for h,ow,d in ((0,.17,.227),(.147,.04,.31),(.239,.14,.355),(.369,.105,.462)):
  f.b(0,.057,z+h,w+.07,d,ow,'ewSoot'if top else 'ewCream','String course')
def hotel():
 group(K+'03 · North Gower Street / Euston Square Hotel')
 pts=poly(95023721);f,L=axes(pts[-1],pts[0]);H=16.772
 # Setback at the north-end attic, white render above a dark painted plinth.
 p=sh.Polygon(pts)
 def band(p,z,h,m):
  for r in sh.get_parts(p):
   if r.geom_type=='Polygon' and r.area>.01:prism('Hotel',list(r.exterior.coords)[:-1],z,h,m)
 band(p.buffer(-.134,join_style='mitre'),-.193,4.282,'ewObsidian')
 band(p.buffer(-.135,join_style='mitre'),4.28,10.543,'ewCream')
 band(p.buffer(-.139,join_style='mitre'),10.543,10.761,'ewZinc')
 upper=p.intersection(sh.box(-213.68,-66.,-192.,-41))
 band(upper.buffer(-.145,join_style='mitre'),10.714,H,'ewCream')
 band(upper.buffer(.005,join_style='mitre'),H,H+.117,'ewZinc')
 for i in range(3):
  f.b(-L*.5+2.63+i*3.036,-1.069,11.457,1.559,1.581,1.835,'ewTerracotta','Attic dormer')
  window(f.offset(-L*.5+2.63+i*3.036,-.319),0,11.474,.981,1.312)
 for j in range(5):
  x,y=((-217,-56),(-212,-59),(-206,-57),(-201,-49),(-197,-56))[j];z=10.747 if j==0 else H
  box('Stack',(x,y,z+.462),(1.432,.619,1.186),'ewCream',-.095)
  for off in(-.439,0,.439):cyl('Chimney pot',(x+off,y,z+1.217),.113,.453,'ewTerracotta',9)
 # The source photograph resolves ten bays and a five-bay western setback.
 offsets=[.847,3.136,6.251,9.041,11.727,15.442,20.47,23.704,26.961]
 widths=[.852,1.217,1.294,1.408,.867,1.646,1.72,.842,1.201]
 for k,(x,W) in enumerate(zip(offsets,widths)):
  u=x-L*.5
  for j,z in enumerate((2.246,5.949,9.053,12.152,15.181)):
   if j>=3 and x<11.:continue
   if j==0 and k in (3,8):continue
   window(f,u,z,W,(1.88,1.811,1.749,1.61,1.545)[j])
 f.b(0,.041,4.229,L,.3,.217,'ewDark','Painted cornice')
 f.b(0,.035,.57,L,.314,1.131,'ewBlackstone','Painted plinth')
 parapet(f,L,7.286);parapet(f,L,10.379)
 for z in (13.374,16.526):parapet(f.offset(5.526),L-11.052,z,True)
 g=f.offset(9.032-L*.5)
 g.b(0,.021,1.324,2.166,.34,2.723,'ewObsidian','Hotel entrance')
 g.b(0,.225,1.265,1.62,.134,2.259,'ewWindow','Hotel door')
 for j in range(19):
  a=pi*j/19;b=pi*(j+1)/19
  g.poly([(r*cos(t),2.164+r*sin(t))for r,t in ((.906,a),(1.079,a),(1.079,b),(.906,b))],.122,.246,'ewIron','Painted archivolt')
 for u in(-.933,0,.933):g.b(u,.309,1.179,.083,.087,2.266,'ewBlack','Hardwood')
 g.b(0,1.062,3.595,3.163,2.313,.388,'ewBlack','Dark entrance canopy',.015)
 text(g,'E U S T O N   S Q U A R E   H O T E L',0,2.229,3.589,.141,'ewGold')
 for i in range(6):
  for j in range(4):
   cyl('Marquee bulb',g.p((i-2.5)*.457,.323+.519*j,3.361),.039,.096,'ewWarm',10,.046)
 area('Hotel warm soffit',g.p(0,1.093,3.276),52,2.117,1.074,color=(1,.523,.19))
 g.b(1.622,.246,2.241,.827,.213,1.25,'ewBlackstone','Hotel plaque')
 for i,s in enumerate(['EUSTON','SQUARE','HOTEL']):text(g,s,1.622,.369,2.458-.213*i,.159,'ewGold')
 g=f.offset(L*.5-2.809)
 g.b(0,.171,1.163,3.039,.298,2.392,'ewObsidian','Cafe')
 for k in (-1,1):g.b(k*.679,.333,1.169,1.167,.061,2.251,'ewShade','Cafe glazing')
 g.b(0,.288,2.733,3.576,.577,.674,'ewBlack','Coffee bar cornice')
 text(g,'PASTA EXPRESSA',0,.594,2.741,.191,'ewGold')
 for i in(1.1,10.692,21.603,28.856):
  u=i-L*.5;h=10.49 if i<10.9 else H
  f.rod((u,.202,0),(u,.202,h),.049,'ewSoot',10)
  for j in range(int(h/3)):f.b(u,.165,j*3+.201,.143,.249,.064,'ewIron','Saddle')
 for i in range(1,len(pts)-1):
  a,b=pts[i],pts[i+1];g,L=axesOut(a,b,(-207.,-55.))
  if L<2.2:continue
  ht=H if g.x>-213.68 else 10.521
  n=max(1,round(L/3.63));g.b(0,.024,4.205,L,.334,.246,'ewDark','Base')
  for z in (7.34,10.41,13.398,16.482):
   if z<ht:parapet(g,L,z)
  for j in range(n):
   for z in (2.314,5.91,9.09,12.18,15.256):
    if z+.82<ht:window(g,((j+.5)/n-.5)*L,z,min(1.38,L/n*.512),1.809)
 for a,b in ((-13.809,-7.137),(-4.36,10.245)):
  n=ceil((b-a)/.134)
  for j in range(n+1):
   x=a+(b-a)*j/n
   f.rod((x,1.043,.034),(x,1.043,1.158),.015,'ewBlack',6)
   if j%10==0:cyl('Terminal',f.p(x,1.043,1.057),.055,.278,'ewIron',10)
  for z in (.159,1.04,1.113):f.b((a+b)*.5,1.043,z,b-a,.053,.035,'ewBlack','Frontage rail')
 # North Gower is the old postal frontage, the station corner is a narrow terrace.
 f.b(0,.735,.057,29.846,1.982,.153,'ewScar','Hotel pavement')
def offices():
 group(K+'04 · Regent’s Place / 210 and 222 Euston Road')
 for uid,c,h,n in [(95023723,(-193.,-29.),16.688,5),(95023725,(-201.,-.06),28.761,7)]:
  pts=poly(uid);p=sh.Polygon(pts).buffer(-.21,join_style='mitre')
  m='ewStone'if uid==95023723 else 'ewSoot'
  prism('Upper offices',list(p.exterior.coords)[:-1],-.224,h,'ewNight')
  if uid==95023723:
   prism('Portland stone',list(p.exterior.coords)[:-1],-.225,h+.11,'ewCream')
   box('Ventilation',(-192.34,-30.145,h+1.3),(6.195,12.619,2.725),'ewZinc',-.071)
   box('Cap',(-192.34,-30.145,h+2.698),(6.326,12.784,.117),'ewRail',-.071)
  else:
   f=Face(*c,-.075)
   f.b(0,0,h+.043,35.771,32.533,.194,'ewBlackstone','Terrace')
   f.b(-.749,-1.812,h+1.716,31.313,24.521,3.499,'ewPane','Refurbished roof level')
   f.b(-.749,-1.812,h+3.552,31.781,25.015,.247,'ewBronze','Capping')
   f.b(-4.435,-3.699,h+4.669,13.78,11.141,2.208,'ewZinc','Plant enclosure')
   for x in (-.65,1.125,4.876):f.b(x,5.986,h+4.003,2.621,3.007,1.61,'ewRail','Condenser')
   for a,L,r in ((0,31.33,24.6),(pi,31.33,24.6),(pi/2,24.6,31.33),(-pi/2,24.6,31.33)):
    g=f.offset(-.749+r*.5*sin(a),-1.812+r*.5*cos(a),a)
    nt=round(L/1.494)
    for j in range(nt+1):
     x=(j/nt-.5)*L
     g.b(x,.026,h+1.77,.099,.276,3.37,'ewDark','Mullion')
     g.b(x,1.176,h+.622,.037,.088,1.291,'ewRail','Post')
    g.b(0,1.167,h+.706,L,.047,1.217,'clearPane','Terrace screen')
    g.b(0,1.167,h+1.33,L,.078,.074,'ewZinc','Cap rail')
    for sign in (-1,1):
     g.b(sign*L*.347,.691,h+.271,4.812,.701,.606,'ewDark','Planter')
     for j in range(12):geo.sphere('Sedum shrub',g.p(sign*L*.347+(j-5.5)*.365,.694,h+.741),(.323,.214,rng.uniform(.17,.433)),'ewGarden',6,4)
  for a,b in zip(pts,pts[1:]+pts[:1]):
   f,L=axesOut(a,b,c)
   if L<1.:continue
   isentry=f.x>-185.22 and L>20;nt=max(1,round(L/(3.299 if n==7 else 2.453)))
   d=L/nt;dz=h/n
   if n==5:
    f.b(0,-.088,h*.5,L,.209,h,'ewCream','Facing')
    f.b(0,.004,2.156,L,.158,4.274,'ewStone','Base facing')
    for i in range(nt):
     x=(i+.5)*d-L*.5
     for j in range(n):
      window(f,x,(j+.552)*dz,min(d*.676,1.767),dz*(.724 if j==0 else .661),1)
    for i in range(14):f.b(0,.099,.173+i*.304,L,.081,.024,'ewScar','Rustication')
    for zh in (3.956,13.05,h-.334):parapet(f,L,zh)
   else:
    for i in range(nt):
     x=(i+.5)*d-L*.5
     for j in range(n):
      z=dz*(j+.5);wide=d*(.814 if j else .867);ht=dz*(.739 if j else .891)
      f.b(x,-.071,z,d-.02,.135,dz-.028,'ewStone','Stone facing')
      f.b(x,.007,z,wide,.091,ht,'ewIron','Shadow')
      for u in (-1,1):
       f.b(x+u*wide*.25,.067,z,wide*.5-.074,.032,ht-.165,rng.choice(['ewReflect','ewReflect','ewPane','ewShade','ewWarmGlass','ewNight']),'Office window')
       f.b(x+u*(wide*.5+.008),.099,z,.057,.155,ht+.096,'ewBronze','Bronze frame')
      f.b(x,.088,z,.041,.133,ht,'ewIron','Centre bar')
      for v in (-1,1):f.b(x,.051,z+v*(ht*.5+.027),wide+.189,.249,.099,'ewBronze','Head and sill')
      if rng.random()<.38:f.b(x,.093,z+ht*.31,wide-.144,.019,ht*.277,'ewShade','Blind')
    for i in range(nt+1):
     x=(i/nt-.5)*L
     f.b(x,.02,h*.5,.33,.339,h,'ewSoot','Pier')
     for j in range(n):f.b(x,.196,j*dz,.338,.026,.037,'ewScar','Stone joint')
    f.b(0,.051,h,L+.107,.319,.231,'ewCream','Parapet')
   if isentry:
    for x in (-4.412,4.412):f.b(x,.327,2.506,.48,.804,5.044,'ewCream','Pier')
    f.b(0,.325,4.865,9.264,.867,.612,'ewCream','Architrave')
    text(f,'2 1 0   E U S T O N   R O A D',0,.789,4.799,.349,'ewIron')
    f.b(0,.333,2.144,8.338,.198,4.277,'ewPane','Atrium')
    for j in range(9):f.b(-4.082+j*1.019,.522,2.138,.098,.201,4.249,'ewBlack','Structural glass fin')
    f.b(0,.57,2.791,8.35,.177,.148,'ewIron','Transom')
def tower():
 group(K+'04 · Regent’s Place / Euston Tower, existing frame')
 # The Environment Agency roof samples near 120 m resolve four interlocking
 # quadrants. The 8 m pedestal has a much wider footprint. No future proposal.
 f=Face(-275.,-269.,-.276)
 p=poly(746156596)
 prism('Podium',p,-.291,8.298,'ewRail')
 prism('Plant decking',p,8.298,8.637,'ewZinc')
 for a,b in zip(p,p[1:]+p[:1]):
  g,L=axesOut(a,b,(-275,-268))
  if L<1.56:continue
  g.b(0,.018,4.441,L,.141,7.487,'ewReflect','Double height foyer')
  g.b(0,.218,7.718,L+.23,.668,1.412,'ewSoot','Podium spandrel')
  n=ceil(L/2.96)
  for k in range(n+1):g.b((k/n-.5)*L,.222,4.087,.261,.516,8.207,'ewSoot','Pier')
 plan=[(-27.46,13.394),(-4.618,13.394),(-4.618,23.712),(9.086,23.712),(9.086,-.464),(18.766,-.464),(18.766,-13.424),(-4.093,-13.424),(-4.093,-23.48),(-18.279,-23.48),(-18.279,.12),(-27.46,.12)]
 coords=[f.p(u,t,0)[:2]for u,t in plan]
 prism('Tower',coords,8.42,120.756,'ewObsidian')
 prism('Roof',coords,120.756,121.013,'ewZinc')
 step=3.292
 for a,b in zip(coords,coords[1:]+coords[:1]):
  g,L=axes(a,b)
  # clockwise in local u,t, counterclockwise in true XY
  n=max(2,round(L/1.603))
  for j in range(34):
   z=8.737+j*step
   g.b(0,.06,z+.342,L+.115,.328,.674,'ewRail','Spandrel')
   g.b(0,.133,z+.676,L+.134,.212,.119,'ewSilver','Maintenance track')
   for k in range(n):
    u=((k+.5)/n-.5)*L
    g.b(u,.039,z+1.964,L/n-.02,.118,2.512,rng.choice(('ewReflect','ewNight','ewBack','ewPane','ewBack','ewNight')),'Grey tinted glass')
  for k in range(n+1):
   g.b((k/n-.5)*L,.196,64.613,.092,.357,111.919,'ewRail','Aluminium mullion')
  g.b(0,.161,120.386,L+.346,.338,1.277,'ewIron','Roof line')
 for u,t,w,d in ((-10,6,13,8),(2,-6,11,8)):
  f.b(u,t,122.37,w,d,2.79,'ewZinc','Cooling enclosure')
  for j in range(6):f.b(u,t,121.238+j*.465,w+.149,d+.17,.137,'ewDark','Fan louvre')
 for i in range(6):
  u=i*4.1-16.91
  f.rod((u,.436,120.72),(u,.436,124.22),.058,'ewRail',8)
 # A temporary site fence, without visualising uncompleted consented work.
 a,b=coords[2],coords[3]
 for a,b in zip(p,p[1:]+p[:1]):
  g,L=axesOut(a,b,(-275,-268))
  if L<3:continue
  g.b(0,1.644,1.149,L,.144,2.334,'ewHoard','Hoarding')
  for j in range(ceil(L/2.4)):g.b(j*2.4-L*.5,1.738,1.196,.027,.023,2.37,'ewZinc','Vertical seam')
def plaza():
 group(K+'01 · Euston Road / Crossings and furniture')
 # Fill the pavement behind the road returns and finely resolve the two main stops.
 for x0,y0,x1,y1 in [(-157.509,-67.94,-145.43,-60.111),(-145.49,-68.12,-112.13,-57.909),(-157.499,-60.753,-146.94,-41.39),(-153.501,-42.51,-145.51,-7.73),(-220.03,-71.39,-194.72,-64.49)]:
  box('Paving bed',((x0+x1)*.5,(y0+y1)*.5,-.0593),(x1-x0,y1-y0,.097),'ewMortar')
  u=x0
  while u<x1:
   X=min(x1,u+rng.choice([.57,.646,.78,.853,.94,1.148]));v=y0
   while v<y1:
    Y=min(y1,v+.704)
    if X-u>.027 and Y-v>.027:
     box('Pavement',((u+X)*.5,(v+Y)*.5,-.032+rng.uniform(-.0004,.0004)),(X-u-.008,Y-v-.008,.072),'concreteFlag%d'%rng.randrange(7))
    v=Y
   u=X
 for a,b in [(-245.71,-66.59),(-218.921,-66.98),(-203.68,-67.817),(-208.42,-80.31),(-232.97,-79.69)]:
  post(a,b,-.071+(pi if b>-72 else 0))
 for y in (-195.,-166.,-137.,-103.,-83.,-48.,-21.,17.,49.,84.):
  post(east(y)-width(y,-1)-.46,y,-pi*.5-.192,1)
  post(westside(y)+width(y,1)+.366,y,pi*.5-.126,1)
 for x,y,a,code in [(-210.604,-121.935,pi*.5-.25,'Q'),(-150.461,5.736,-pi*.5-.107,'P'),(-168.098,-140.572,-pi*.5-.09,'W')]:
  stop(x,y,a,code,True)
 for x,y in [(-141.884,-63.94),(-139.17,-82.423),(-117.8,-65.298),(-209.11,-77.968),(-171.09,20.371)]:
  f=Face(x,y,-.057)
  for j in range(4):
   q=f.offset((j-1.5)*1.013,0,pi*.51)
   for s in (-1,1):q.rod((s*.357,0,.028),(s*.357,0,.752),.034,'ewSilver')
   q.rod((-.357,0,.746),(.357,0,.746),.037,'ewSilver')
 for x,y,s in [(-187.62,-69.31,-1),(-195.95,-81.228,-1),(-164.758,-68.67,1),(-155.48,-79.522,1)]:
  f=Face(x,y,-.133+pi*(s<0))
  cyl('Stop signal',(x,y,1.782),.07,3.596,'ewIron',14)
  f.b(0,.123,2.893,.476,.172,1.124,'ewIron','Signal head')
  f.b(0,.238,2.894,.451,.067,1.096,'ewWhite','Keyline')
  f.b(0,.282,2.894,.423,.058,1.039,'ewObsidian','Lamp case')
  for j in range(3):
   z=3.208-.313*j
   f.rod((0,.302,z),(0,.374,z),.127,'ewDark',20)
   f.rod((0,.374,z),(0,.396,z),.101,'walkEmerald'if j==2 else 'ewBlack',20)
  f.b(0,.12,1.189,.188,.192,.286,'ochre','Pedestrian call box')
def build():
 retaining();lanes();plaza()
 g=entrance_a();entrance_b();hotel();offices();tower()
 for i,name,p,t,lens,shift in [
 (274,'Euston Square · entrance A',(-116.657,-68.057,1.681),(-131.721,-59.011,2.803),32,.042),
 (275,'South entrance • shelter from the rain',(-128.22,-66.36,1.635),(-130.781,-58.911,1.893),28,.08),
 (276,'North entrance • station steps',(-185.936,-47.197,1.605),(-190.917,-46.836,-.489),26,.023),
 (277,'A morning at the bus stop',(-215.13,-137.47,1.728),(-201.12,-101.271,2.763),51,.068),
 (278,'The cutting · view west from Gower Street',(-183.79,-83.086,1.623),(-208.31,-192.591,2.158),38,.066),
 (279,'North Gower Street · hotel',(-213.138,-84.088,1.784),(-208.447,-64.635,4.426),23,.102),
 (280,'Euston Road • Wellcome and 210',(-143.127,38.262,1.674),(-185.378,-18.687,10.675),40,.097),
 (281,'Through Euston Square',(-114.133,-68.203,1.71),(-209.529,-79.22,5.474),63,.075),
 (282,'Two Carriageways',(-154.481,-32.244,43.36),(-196.843,-109.899,2.064),27,.054),
 (283,'At the stop in the rain',(-202.633,-85.007,1.639),(-212.82,-137.594,4.05),51,.061)]:
  camera(i,name,p,t,lens);CAMERAS[i]['shift']=shift
 from campus_api import ROUTES
 p=[g.p(-.283,-5.451,1.724),g.p(-.309,-2.101,1.724),g.p(-.31,.771,1.711),(-130.801,-62.879,1.655),(-129.685,-65.083,1.655),(-126.312,-65.991,1.656),(-118.612,-66.817,1.64),(-110.658,-66.522,1.649),(-105.805,-66.443,1.607),(-99.634,-66.39,1.624),(-90.632,-67.021,1.647),(-84.42,-67.493,1.65),(-74.36,-67.544,1.646),(-60.634,-67.51,1.658),(-54.62,-67.322,1.658),(-50.34,-67.319,1.657),(-47.88,-67.341,1.657),(-40.47,-67.801,1.653),(-30.788,-67.771,1.651),(-16.815,-67.784,1.653),(-11.072,-67.829,1.652)]
 saved=ROUTES.get('Gower Street • Main Quad, portico and Donaldson')
 if saved:route('Euston Square • the commute to Main Library',p+saved)
 else:route('Euston Square • the daily walk',p+[(-6.47,-67.35,1.66)])
def apply_materials():
 import bpy
 for k in PALETTE:
  m=bpy.data.materials.get(k)
  if not m:continue
  b=m.node_tree.nodes.get('Principled BSDF')
  if not b:continue
  if k in ('ewPane','ewNight','ewShade','ewReflect','ewWarmGlass','ewBack','ewWindow'):
   b.inputs['Coat Weight'].default_value=.717;b.inputs['Roughness'].default_value=.135;b.inputs['Metallic'].default_value=.415
  elif k in ('ewObsidian','ewIron','ewZinc','ewSilver','ewBronze','ewBrass'):
   b.inputs['Metallic'].default_value=.746;b.inputs['Roughness'].default_value=.371
  elif k in ('ewLinen','ewWarm','ewTube','ewBlue','ewGold'):
   b.inputs['Emission Color'].default_value=m.diffuse_color;b.inputs['Emission Strength'].default_value={'ewLinen':.518,'ewWarm':2.476,'ewTube':.52,'ewBlue':.31,'ewGold':.444}[k]
def through(y,travel):
 s=-1 if travel>0 else 1
 edge=cf(y)+s*cw(y)*.389
 merge=east(y)+1.665 if travel>0 else westside(y)-1.583
 t=min(1.,max(0.,(y+53.)/33.))
 return edge+(merge-edge)*t*t*(3.-2.*t)
def drive(t):
 # A cruise and a progressive slowdown before a second release. No teleports.
 if t<12.71:return t*4.84
 if t<18.71:return 12.71*4.84+4.84*(t-12.71)*(1.-(t-12.71)/12)
 if t<28.7:return 15.71*4.84
 t=min(23.,t-28.7)
 return 15.71*4.84+2.095*(t-23./tau*sin(t*tau/23.))
def through_pose(item,t):
 travel=item['lane'];d=drive(t);y=item['base']+travel*d
 dx=through(y+.531,travel)-through(y-.531,travel)
 return (through(y,travel),y,height(y)-.001),atan2(1.062*travel,dx*travel),d*1.035
def tilt(item,t):
 travel=item['lane'];y=item['base']+travel*drive(t)
 return -atan2(travel*(height(y+.78)-height(y-.78)),1.622)
