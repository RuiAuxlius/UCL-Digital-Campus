"""Landscape following the bicentenary works, spring to early autumn 2026.
A distinct Catalpa, native-scale furniture and live groundcover. See research/grove.md.
"""
from math import *
from random import Random
import numpy as np
import geo
from geo import mesh,box,beam,cyl,sphere,torus,instance,prototype,label,group,rotate,prism
from campus_api import CAMERAS,camera
from shapely.geometry import Polygon,Point,LineString
from shapely import contains_xy,constrained_delaunay_triangles
from shapely.geometry.polygon import orient
import arbor
PALETTE=dict(phloem='524032',phloemBean='604B39',phloemTip='58422D',finePea='85745B',duffSouth='4F3A28',
 rind='705238',sapwood='B3996B',pinwood='977350',weatherPlate='713A26',memSteel='CAD7DC',memSign='18273C',
 castCream='D2CBBA',dryCulm='976F39',ochreCulm='B59750',fineCulm='839447',limeCulm='768337',leafCulm='42522C',
 castShadow='383335',castBench='252720',brushed='77756A',fineBlock='918778',greenBlock='877F71',lemonBlock='A2917A',
 amberCone='C59837',cafeBlack='252525',cafeMetal='373632',oxblood='613C2F',sapBark='584338',
 paraGlass='3C3C3A',calcite='BEB7AA',quadGrate='373635',boltHead='747573',pebbleSepia='826A4F',pebbleGrey='8F8171',pastel='D0A047')
P='07 Gardens / '
G=(22.182,-20.453)
NAMES=['Tilia • 0','Tilia • 1','Ginkgo · flabellate leaves','Catalpa · Indian bean','Tree · newly planted']
def prepare():
 import landscape
 landscape.planting=planting;landscape.cafe=cafe
 # The original model's circular plinth and peripheral seats occupied part of
 # the planted area. Form a clipped deck on this side of the little observatory.
 landscape.observatory=observatory
def omit(g,n,m,c,d):
 x,y,z=c
 if g.startswith('08 Court / Seating'):
  if abs(abs(x)-21.04)<.52 and abs(y+16.21)<.341:return True
  if abs(abs(x)-28)<.46 and abs(y+24.)<.161:return True
 if g.startswith(P+'Lawns')and n=='Lawn 05':return True
 return False
def at(p,a,l,z):return p[0]+cos(a)*l,p[1]+sin(a)*l,z
def hoop(pos,r1,r2,z0,z1,mat,n=88,a=0,b=tau,bevel=0,closed=True):
 vs=[];fs=[]
 for i in range(n if closed else n+1):
  t=a+(b-a)*i/n
  vs.extend([at(pos,t,R,Z) for R,Z in [(r1,z0),(r2,z0),(r2,z1),(r1,z1)]])
 for i in range(n):
  j=i*4;k=((i+1)%n)*4 if closed else j+4
  fs.extend((j+l,j+(l+1)%4,k+(l+1)%4,k+l)for l in range(4))
 if not closed:
  fs+=[(0,1,2,3),tuple(n*4+i for i in (3,2,1,0))]
 mesh('Curving segment',vs,fs,mat,False,bevel)
def marker():
 # The engraved panel is re-set in type. A short dedication, without using
 # the lettering from the photograph as a map. Stem faces the near walkway.
 a=1.066;tilt=.552;x=23.418;y=-20.888;z=.728
 beam('Steel marker',(x,y,.014),(x,y,z-.021),.025,'castBench',12)
 p=(x,y,z)
 def q(u,v,w):return rotate([(u,v,w)],p,(tilt,0,a))[0]
 box('Memorial • brushed steel',p,(.454,.334,.009),'memSteel',(tilt,0,a),bevel=.002)
 box('Top clamp',q(0,.0,-.018),(.22,.065,.024),'castBench',(tilt,0,a),.003)
 for d in (-1,1):cyl('Post collars',(x,y,z-.081+d*.017),.031,.009,'brushed',14)
 def text(t,x0,y0,s):
  label('Tree dedication',t,q(x0,y0,.00468),s,'memSign',(tilt,0,a),extrude=.00016,bevel=.000028)
 text('UCL',-.033,.113,.059)
 # A small campus outline in the heading
 for i in range(6):box('Portico device',q(.026+i*.0089,.105,.00487),(.00456,.022,.00041),'memSign',(tilt,0,a))
 box('Cornice',q(.048,.118,.00491),(.052,.0052,.00041),'memSign',(tilt,0,a))
 mesh('Pediment',[q(.023,.121,.005),q(.075,.121,.005),q(.049,.135,.005)],[(0,1,2)],'memSign')
 for y0,t,s in [(.047,'INDIAN BEAN TREE',.020),(.018,'Catalpa bignonioides',.017),(-.015,'Planted in 2006 in memory of',.016),(-.061,'MRS GLADYS WUNDOWA',.0245),(-.113,'7 July 2005',.016)]:
  text(t,0,y0,s)
def pool(r,detail):
 """Individually packed, fissured log sections laid nearly flush in Corten."""
 R=1.565 if detail else 1.042
 high=.231 if detail else .209
 hoop((0,0),R-.012,R,.0,high,'weatherPlate',148 if detail else 82,bevel=.0012)
 cyl('Inner shade',(0,0,.045),R-.013,.089,'duffSouth',87)
 if detail:
  for i in range(7):
   t=tau*i/7
   for h in (.063,.162):sphere('Corten rivet',at((0,0),t,R,h),(.006,.006,.006),'weatherPlate',6,4)
  cyl('Pea shingle',(0,0,.012),R+.151,.016,'finePea',96)
  for i in range(1803):
   t=r.random()*tau;rho=R+r.uniform(-.01,.147);s=r.uniform(.004,.025)
   p=at((0,0),t,rho,r.uniform(.014,.022))
   sphere('Shingle',p,(s,s*.765,s*.663),r.choice(['pebbleSepia','pebbleGrey','finePea','duffSouth','rind']),5,3)
 discs=[]
 for i in range(4500 if detail else 1700):
  t=r.random()*tau;d=R*sqrt(r.random());x=d*cos(t);y=d*sin(t)
  rad=min(R-d-.018,d-(.285 if detail else .32),r.uniform(.181,.251)if detail else r.uniform(.109,.168))
  if rad<.048:continue
  for a,b,c in discs:
   rad=min(rad,hypot(a-x,b-y)-c-.006)
   if rad<.048:break
  if rad<.048 or rad<.123 and i<342:continue
  discs.append((x,y,rad));z=high+r.uniform(-.048,.049);m=r.choices(['sapwood','pinwood'],[7,3])[0]
  if not detail:
   cyl('Log habitat',(x,y,(z+.079)/2),rad,z-.08,'rind',10)
   cyl('Annual rings',(x,y,z),rad*.894,.002,m,10);continue
  n=23;skew=r.uniform(.79,1.02);th=r.random()*tau
  ax=r.uniform(-.069,.081);ay=r.uniform(-.072,.083);pts=[]
  for k in range(n):
   theta=th+tau*k/n;actual=rad*r.uniform(.945,1.008)
   u=cos(theta)*actual;v=sin(theta)*actual*skew;pts.append((u,v,ax*u+ay*v))
  def disc(s,e,u):
   return [(x+s*dx,y+s*dy,e+u*dz) for dx,dy,dz in pts]
  d=disc(.973,.064,0)+disc(1,z-.006,1)+disc(.942,z,1)+disc(.858,z+.0015,1)
  faces=[(k+s,k+(s+1)%n,k+n+(s+1)%n,k+n+s)for k in (0,n,2*n)for s in range(n)]
  mesh('Habitat • split branches',d,faces,'rind')
  mesh('End grain',d[3*n:], [tuple(range(n))],m)
  for j in range(1,r.randint(2,7)):
   s=r.uniform(.14,.829);v=disc(s,z+.0018,1)+disc(s+.012,z+.0018,1)
   mesh('End grain • late wood',v,[(k,k+n,(k+1)%n+n,(k+1)%n)for k in range(n)],'pinwood'if m=='sapwood'else 'rind')
  for j in range(1,r.randint(1,4)):
   u=r.randrange(n);dx,dy,dz=pts[u];s=r.uniform(.014,.78)
   mesh('Checks',[(x+dx*s,y+dy*s,z+.00225+dz*s),(x+dx*.934,y+dy*.934,z+.0023+dz*.934),(x+dx*.91-dy*.027,y+dy*.91+dx*.027,z+.0023+dz*.91)],[(0,1,2)],'duffSouth')
def marker_pool():
 group(P+'South / Indian bean and dedication')
 instance(NAMES[3],(*G,.023),.143)
 pool_name='Indian bean • well'
 with prototype(pool_name):pool(Random(683),True)
 instance(pool_name,(*G,0))
 marker()
new_positions={}
terrace=None
def core_trees(gis):
 for t,(kind,small,ward)in enumerate([('lime',False,False),('lime',False,True),('ginkgo',False,False),('catalpa',False,False),('lime',True,False)]):
  with prototype(NAMES[t]):arbor.crown(571+t*49,kind,small,ward)
 group(P+'Canopy • OSM tree positions')
 r=Random(1108)
 with prototype('Coppice • tree well'):pool(Random(756),False)
 for i,ob in enumerate(gis['trees']):
  x,y=ob['xy'];h=[1.271,1.224,.971,1.081,1.141,1.018,.892,.938,.977,.931,.92,1.135,.932,.968,1.043,.895][i]
  typ=2 if i in (5,7,10) else i%2
  instance(NAMES[typ],(x,y,.036),r.random()*tau,(h*.912,h*.938,h))
  # Well height follows the immediate substrate. Keep the mapped lawns intact.
  instance('Coppice • tree well',(x,y,0),r.random()*tau,(1.,1.,.931))
 marker_pool()
 group(P+'New planting • estimated')
 for j,(x,y,h)in enumerate([(23.326,-8.387,.966),(-21.742,-8.731,.968),(29.952,-9.234,.948),(-35.885,-36.041,1.08),(38.118,-37.163,.84),(-30.544,-11.696,.963)]):
  x,y=new_positions.get(j,(x,y))
  instance(NAMES[4],(x,y,.1),.81+2.71*j,(h*1.03,h*1.11,h))
  cyl('Mulched hollow',(x,y,.102),.638,.019,'duffSouth',40)

def arcmesh(name,path,diam,mat='castBench',n=6):
 """Bent wire path with smooth ring normals."""
 r=Random(1)
 arbor.loft(path,[diam*.5]*len(path),n,r,mat,0.)
def seat(width=.537):
 # Width, run and bend radii estimated from the oblique and café photographs.
 for side in (-1,1):
  x=side*(width*.5-.013)
  for i in (-1,1):
   y=.226*i
   arcmesh('Foot',[(x*1.023,y,.009),(x*.993,y*.847,.413)],.024)
   cyl('End cap',(x*1.023,y,.013),.016,.026,'castBench',9)
  arcmesh('Arm rail',[(x,-.199,.412),(x,-.207,.582),(x,-.202,.604),(x,-.184,.625),(x,-.163,.632),(x,.178,.632),(x,.193,.634),(x,.219,.647),(x,.228,.681)],.025)
  arcmesh('Side rail',[(x,-.205,.416),(x,.19,.416),(x,.226,.452),(x,.234,.62),(x,.286,.848)],.026)
 for y,z in [(-.218,.457),(.103,.416),(.2,.458),(.228,.623),(.277,.844),(-.156,.37)]:
  beam('Crossbar',(-width*.49,y,z),(width*.49,y,z),.013,'castBench',8)
 count=round((width-.048)/.047)+1
 for j in range(count):
  x=(width-.054)*(j/(count-1)-.5)
  curve=.031*((x/width*2)**2-1.)
  arcmesh('Bent wire',[(x,-.219,.425),(x,-.222,.443),(x,-.212,.455),(x,-.189,.46),
   (x,-.092,.456+curve*.38),(x,.102,.445+curve*.442),(x,.143,.45),(x,.184,.474),
   (x,.203,.516),(x,.215,.621),(x,.24,.733),(x,.266,.822),(x,.269,.837),(x,.276,.852)],.013)
 for end in (-1,1):
  for z,y in [(.423,-.197),(.418,.186)]:
   sphere('Armrest fitting',(width*.49*end,y,z),.016,'brushed',8,4)
def tabletop():
 for z,R,H,m in [(.018,.235,.024,'castBench'),(.034,.194,.017,'castBench'),(.049,.103,.025,'castBench'),
  (.377,.042,.689,'cafeBlack'),(.684,.153,.029,'castBench'),(.719,.395,.024,'cafeBlack'),(.742,.414,.025,'cafeMetal')]:
  cyl('Café table',(0,0,z),R,H,m,48)
 torus('Rolled edge',(0,0,.742),.408,.008,'castBench',56,6)
def furniture():
 for name,width in [('Wire seat',.529),('Wire bench',1.414),('Wire stool',.602)]:
  with prototype(name):
   if name=='Wire stool':
    for side in (-1,1):
     for h in (-1,1):
      beam('Leg',(side*.291,h*.228,.003),(side*.267,h*.186,.442),.014,'castBench',8)
    for j in range(9):box('Strip',((j-4)*.066,0,.45),(.058,.417,.024),'castBench',bevel=.008)
    for y in (-.179,.177):box('Brace',(0,y,.415),(.563,.027,.047),'castBench',bevel=.006)
   else:seat(width)
 with prototype('Café · table'):tabletop()
 with prototype('Café · cup'):
  for z,R,H,m,r2 in [(.064,.031,.122,'castCream',.044),(.061,.037,.059,'pinwood',.043),(.128,.046,.012,'cafeMetal',.048),(.139,.044,.011,'cafeBlack',.041)]:
   cyl('Takeaway',(0,0,z),R,H,m,24,r2)
  torus('Lid',(0,0,.144),.038,.002,'cafeBlack',31,5)
  box('Slot',(.031,0,.146),(.004,.015,.002),'castShadow',bevel=.001)
 with prototype('Café · reading'):
  for h,size,m in [(0,(.288,.207,.017),'oxblood'),(.011,(.272,.201,.021),'castCream'),(.023,(.283,.206,.003),'oxblood')]:
   box('Cloth binding',(0,0,h+.01),size,m,bevel=.002)
  box('Book mark',(.061,-.092,.026),(.012,.061,.0008),'castCream')
  beam('Pencil',(-.061,.003,.04),(.069,.021,.04),.004,'amberCone',6)
def cafe(x,y,z,a):
 instance('Café · table',(x,y,z))
 for j in (-1,1):
  t=a+pi*.5*j
  instance('Wire seat',at((x,y),t,.656,z),t-pi*.5-.136*j)
 if sin(46*x+18*y)>.14:
  instance('Café · cup',at((x,y),a+.82,.246,z+.756))
  if cos(2.81*y)>.432:instance('Café · reading',at((x,y),a-.428,.102,z+.756),a+.01)

def flat(name,poly,z0,z1,mat):
 # Triangulate concave beds and cut-outs, with an independent cast edge.
 for tr in constrained_delaunay_triangles(poly).geoms:
  pts=list(orient(tr,sign=1).exterior.coords)[:-1]
  mesh(name,[(x,y,z1)for x,y in pts],[tuple(range(len(pts)))],mat)
 for p in ([poly]if poly.geom_type=='Polygon'else poly.geoms):
  if p.is_empty:continue
  p=orient(p,sign=1)
  for ring in [p.exterior,*p.interiors]:
   coords=list(ring.coords);vs=[(x,y,z)for x,y in coords for z in(z0,z1)]
   mesh(name,vs,[(2*j,2*j+2,2*j+3,2*j+1)for j in range(len(coords)-1)],mat)

def observatory(x,y,s):
 p=(x,y)
 group(P+('South' if s>0 else 'North')+' Observatory')
 if s<0:furniture()
 def q(a,u,v,z):return x+cos(a)*u-sin(a)*v,y+sin(a)*u+cos(a)*v,z
 # The circular pieces are cut around the planted edge. There is no extra
 # geometry under the tree well or in the walking cut.
 patio=Point(x,y).buffer(4.501,quad_segs=30)
 if s>0:patio=patio.intersection(Polygon([(9.,-35.),(22.,-35.),(21.441,-23.74),(18.952,-19.249),(12.,-18.)]))
 else:patio=patio.difference(Polygon([(-21.22,-25.06),(-25.29,-22.23),(-24.78,-17.69),(-18.99,-19.34)]))
 flat('Bluestone apron',patio,-.014,.117,'castCream')
 for h,rad,d,m in [(.166,2.676,.114,'calcite'),(.245,2.554,.151,'castCream'),(.35,2.481,.118,'calcite'),
  (2.723,2.535,.155,'castCream'),(2.855,2.639,.128,'castBench'),(2.979,2.551,.122,'lead'),(5.517,.36,.104,'lead')]:
  cyl('Observatory cornice',(x,y,h),rad,d,m,96)
 # Four operating hatches and a real recessed counter. A central core holds equipment.
 cyl('Central pier',(x,y,1.637),1.495,2.552,'cafeBlack',60)
 for i in range(4):
  a=i*pi*.5
  hoop(p,2.151,2.393,.39,2.691,'castCream',19,a+.323,a+pi*.5-.323,.006,False)
  for j in (-1,1):
   aa=a+j*.329
   box('Flush jamb',at(p,aa,2.373,1.548),(.283,.165,2.363),'calcite',aa,.008)
   box('Timber lining',q(a,2.225,j*.732,1.553),(.265,.066,2.289),'sash',a,.006)
   box('Frame',q(a,2.142,j*.678,1.592),(.061,.036,2.249),'cafeBlack',a,.004)
  box('High sill',q(a,2.27,0,.693),(.186,1.476,.659),'calcite',a,.008)
  box('Back counter',q(a,1.993,0,.995),(.844,1.421,.051),'brushed',a,.009)
  box('Counterslab',q(a,2.466,0,1.028),(.41,1.739,.063),'castCream',a,.011)
  box('Timber transom',q(a,2.25,0,2.547),(.282,1.59,.28),'castCream',a,.009)
  # Four quadrants, operating and shuttered windows.
  if (s<0 and i in(1,2))or(s>0 and i in (0,3)):
   box('Inside shutters',q(a,2.174,0,1.729),(.076,1.398,1.372),'paraGlass',a)
   for j in range(-8,9):box('Louvres',q(a,2.232,0,1.739+j*.076),(.035,1.412,.057),'brushed',a,.004)
  else:
   for k in range(2):
    for j in range(4):
     instance('Café · cup',q(a,1.885+.112*k,.31+j*.103,1.029))
   box('Espresso',q(a,1.934,-.228,1.221),(.401,.614,.409),'cafeBlack',a,.028)
   box('Machine plate',q(a,2.14,-.228,1.332),(.039,.563,.113),'brushed',a,.006)
   for j in (-1,1):
    cyl('Group head',q(a,2.14,-.211+j*.125,1.243),.049,.119,'brushed',11)
    beam('Portafilter',q(a,2.188,-.211+j*.125,1.22),q(a,2.266,-.141+j*.125,1.246),.019,'cafeBlack',9)
    box('Hot light',q(a,1.963,j*.25,2.425),(.116,.394,.014),'glow',a)
   for j in (-1,0,1):instance('Café · cup',q(a,1.944,-.291+j*.112,1.433))
  box('Shelf',q(a,1.843,0,2.121),(.375,1.326,.026),'castBench',a)
  for j in range(6):
   box('Jar label',q(a,1.841,-.472+j*.186,2.227),(.095,.125,.178),'pinwood',a,.007)
   box('Ticket',q(a,1.894,-.472+j*.186,2.237),(.004,.071,.062),'castCream',a)
 # Copper hemisphere with standing seams and a shallow shutter.
 def pt(a,b,R=2.537):return at(p,a,R*cos(b),3.033+.949*R*sin(b))
 for j in range(16):
  a=j*pi/8;v=[pt(a+pi*u/48,1.524*t/19)for t in range(20)for u in range(7)]
  mesh('Copper leaf',v,[(k,k+1,k+8,k+7)for k in range(7*19)if k%7<6],'rotundaCopper',True)
  arcmesh('Standing seam',[pt(a,1.53*t/23,2.548)for t in range(24)],.046)
 for h in (.017,.115,.372,.712,1.008,1.323):
  torus('Weld',(x,y,3.033+2.412*sin(h)),2.546*cos(h),.013,'castBench',96,6)
 for j in range(8):
  a=(j+.5)*pi/4
  box('Pilaster',at(p,a,2.369,1.556),(.17,.278,2.302),'castCream',a,.009)
  beam('Leader',at(p,a+.079,2.478,.131),at(p,a+.079,2.478,2.841),.036,'castBench')
 for j in range(5):
  a=(-1.404 if s>0 else .023)+j*1.208
  u,v,_=at(p,a,3.574,.0)
  if patio.contains(Point(u,v).buffer(.689)):cafe(u,v,.117,a)
 # Road-facing curved seating only.
 for j in range(5):
  a=j*.224+(-1.371 if s>0 else 3.57)
  hoop(p,4.127,4.5,.112,.567,'castCream',6,a,a+.221,.011,False)
PALETTE.update(rotundaCopper='6E655A')
def cast(a,b,w,h,slot=1.78,rack=False,datum=.002):
 x,y=a;u,v=b;L=hypot(u-x,v-y);t=atan2(v-y,u-x);n=max(1,round(L/slot))
 for i in range(n):
  f=(i+.5)/n;cx=x+(u-x)*f;cy=y+(v-y)*f
  box('Precast block',(cx,cy,(h+datum)*.5),(L/n-.007,w,h-datum),'castCream',t,.008)
  if h>.34:
   box('Dark foot',(cx,cy,datum+.032),(L/n-.019,w+.003,.017),'castShadow',t,.002)
   if rack:
    xx=-sin(t)*(w*.5-.068);yy=cos(t)*(w*.5-.068)
    box('Back',(cx+xx,cy+yy,h+.171),(L/n-.005,.136,.347),'castCream',t,.009)
def water(x,y,t):
 # Pair of accessible bottle and drinking fountains. Positions interpretive.
 def p(u,v,z):return rotate([(u,v,z)],(x,y,0),t)[0]
 cyl('Public water',(x,y,.544),.141,1.088,'castBench',32)
 for h in [.017,.852,1.072]:cyl('Collar',(x,y,h),.149,.017,'brushed',32)
 for k in [-1,1]:
  z=.716+k*.128
  box('Bowl arm',p(k*.172,0,z),(.271,.139,.125),'castBench',t,.021)
  cyl('Steel bowl',p(k*.324,0,z+.083),.146,.119,'brushed',36,.189)
  torus('Rounded edge',p(k*.324,0,z+.145),.185,.012,'brushed',36,7)
  cyl('Drain',p(k*.324,0,z+.148),.043,.006,'castShadow',16)
  arcmesh('Bubbler',[p(k*.19,0,z+.139),p(k*.19,0,z+.21),p(k*.206,0,z+.232),p(k*.223,0,z+.239),p(k*.242,0,z+.231)],.024,'brushed',8)
  cyl('Button',p(0,0,1.091),.043,.015,'boltHead',20)
def garden_beds(gis):
 group(P+'South / Dry garden • measured view 007')
 well=Point(*G)
 for i in range(4):
  a=1.016+i*.917
  hoop(G,1.82,2.381,.001,.936,'castCream',23,a,a+.911,.011,False)
 # Sections and intersections follow the outer ends of the old southern return.
 A=at(G,1.016,1.82,0)[:2]
 B=(23.845,-17.407);C=(16.53,-14.485);E=(12.273,-15.291)
 F=(12.76,-19.732);K=(18.849,-19.479)
 cast((A[0]-.067,A[1]+.031),(B[0]-.135,B[1]+.051),.36,.935,.758)
 cast((23.696,-17.346),C,.375,.935)
 cast((16.402,-14.671),E,.46,.523)
 cast(E,F,.447,.433)
 cast(F,K,.37,.776)
 cast(K,(20.352,-19.516),.326,.813)
 sbed=Polygon([B,C,E,F,K,(20.685,-22.61)]).difference(well.buffer(2.2,quad_segs=23))
 sbed=sbed.difference(Point(16.68,-23.83).buffer(4.5,quad_segs=22))
 flat('South lawn • revised',sbed,-.04,.281,'grass')
 # Another low court-side terrace with a young tree.
 s2=[(18.12,-10.141),(25.371,-9.748),(25.664,-4.656),(19.163,-4.752)]
 if terrace:s2=[]
 else:
  flat('Grove beside the return',Polygon(s2),-.04,.296,'grass')
  for i,(a,b)in enumerate(zip(s2,s2[1:]+s2[:1])):cast(a,b,.407,.744 if i<2 else .507)
 def seatplace(name,x,y,heading=0):instance(name,(x,y,.006),heading)
 seatplace('Wire seat',19.533,-10.894,.18)
 seatplace('Wire bench',21.861,-10.689,.047)
 seatplace('Wire stool',23.451,-10.396,.046)
 seatplace('Wire bench',24.765,-10.451,.053)
 for x,y,a in [(20.791,-15.636,2.761),(17.863,-14.584,2.754)]:seatplace('Wire bench',x,y,a)
 seatplace('Wire seat',16.593,-13.812,2.862)
 water(10.443,-18.584,-.154);water(-10.308,-18.537,.071)
 # Narrow cross-laid stone setts around the memorial instead of the large flags
 # used along the main axis. Each stretcher is modelled, no plane decal.
 group(P+'South / Stretcher margin')
 rng=Random(9922)
 for i in range(-17,25):
  for j in range(-14,14):
   t=-.378;du=i*.116;dv=(j+.5*(i%2))*.275
   # Cropped half setts alongside a soldier course. The line joins the
   # end of the seat and the joint visible at the bottom of the study.
   v0=max(dv-.135,-2.885);v1=min(dv+.135,3.019)
   if v1-v0<.052:continue
   dv=.5*(v0+v1)
   u,v,w=rotate([(du,dv,0)],(*G,0),t)[0]
   if hypot(du,dv)<1.698 or du<.42 and abs(dv)>1.812:continue
   box('Natural setts',(u,v,-.0035),(.111,v1-v0,.025+rng.uniform(-.001,.001)),rng.choice(['fineBlock','fineBlock','greenBlock','fineBlock','greenBlock','lemonBlock']),t,.0031)
 for sign,edge in [(-1,-2.885),(1,3.019)]:
  for i in range(9):
   u,v,w=rotate([(.49+.272*i,edge+sign*.066,0)],(*G,0),-.378)[0]
   box('Dark soldier edge',(u,v,-.0037),(.267,.119,.0248),'greenBlock',-.378,.003)
 # Replacement lamp standard beside the tree. Exact footing is inferred.
 pole=(19.548,-21.082)
 for z,r,h in [(2.811,.127,5.311),(.516,.148,.761),(4.967,.142,.068),(5.439,.189,.127)]:
  cyl('Post',(*pole,z),r,h,'castBench',24)
 for s in [-1,1]:
  beam('Lamp arm',(*pole,5.211),(pole[0]+s*.321,pole[1],5.231),.037,'castBench',10)
  box('LED housing',(pole[0]+s*.386,pole[1],5.237),(.296,.178,.134),'castBench',(.23,0,0),.006)
  box('Lens',(pole[0]+s*.386,pole[1],5.178),(.242,.142,.021),'glow',(.23,0,0),.006)
 # March OSM extents. Leave the fifth indexed polygon in place, adjusting its
 # front lip for the measured tree view and keeping a 1.8m clear passage.
 group(P+'Seat walls / Mapped lawns')
 beds=[]
 for i,rec in enumerate(gis['lawns']):
  poly=rec['xy']
  if terrace and i in terrace.PLOTS:
   beds.append(terrace.garden(i))
   continue
  if i==5:
   poly=[(26.863,-19.387),(29.442,-20.643),(30.076,-19.688),(29.986,-18.216),(27.031,-17.863)]
   flat('South grass',Polygon(poly),-.04,.094,'grass')
  for j,((x,y),(u,v)) in enumerate(zip(poly,poly[1:]+poly[:1])):
   bench=(j==0 or (i>=9 and j<5) or (i in (0,3,6,7) and j==2))
   w,h=(.494,.478) if bench else (.199,.197)
   cast((x,y),(u,v),w,h,1.67,bench and i in(0,3,4) and j==0)
  beds.append((Polygon(poly),.09,False))
 return beds+[(sbed,.281,True),(Polygon(s2),.296,True)]

def grasses(beds):
 group(P+'Meadow / Grasses and clover')
 r=Random(918);rng=np.random.default_rng(918)
 for ifield,(poly,z,hero)in enumerate(beds):
  region=poly.buffer(-.158)
  if region.is_empty:continue
  x,y,u,v=region.bounds
  count=int((u-x)*(v-y)*(129 if hero else 16))
  xx,yy=rng.uniform(x,u,count),rng.uniform(y,v,count)
  internal=contains_xy(region,xx,yy)
  for px,py in zip(xx[internal].tolist(),yy[internal].tolist()):
   theta=r.random()*tau
   wind=.5+.22*cos(px*1.27-py*2.53)+.213*sin(px*2.26+py*.92)
   h=r.uniform(.017,.092)*(.67+wind)*(.894 if not hero else 1.38)
   m=r.choices(['fineCulm','limeCulm','shadeCulm','dryCulm','ochreCulm'],[3.4,2.4,1.9,1.04,.56]if not hero else [1.1,1.74,.8,1.15,2.37])[0]
   verts=[];faces=[]
   for j in range(6 if hero else 4):
    a=theta+j*2.41;cs=cos(a);sn=sin(a)
    L=h*r.uniform(.574,1.17);w=r.uniform(.0014,.00451)
    x1=px+.016*cs;y1=py+.016*sn;dx=.475*L*cs;dy=.475*L*sn
    k=len(verts)
    verts.extend([(x1+w*sn,y1-w*cs,z-.004),(x1-w*sn,y1+w*cs,z-.004),(x1+.463*dx-w*.65*sn,y1+.468*dy+w*.65*cs,z+L*.74),
     (x1+.481*dx+w*.65*sn,y1+.471*dy-w*.65*cs,z+L*.741),(x1+dx+.013,y1+dy,z+L)])
    faces.extend([(k,k+1,k+2,k+3),(k+3,k+2,k+4)])
   mesh('Red fescue',verts,faces,m)
   if hero and r.random()<.013:
    t=r.uniform(.083,.179)
    beam('Stem',(px,py,z),(px+.02,py+.007,z+t),.0015,'shadeCulm',4)
    for i in range(7):
     a=tau*i/7
     sphere('Petal',(px+.02+.007*cos(a),py+.007+.007*sin(a),z+t),(.0051,.0041,.0021),'castCream',5,3)
    sphere('Oxeye',(px+.02,py+.007,z+t+.002),.0044,'pastel',6,4)
PALETTE.update(shadeCulm='465D25')
def windfall(gis):
 group(P+'Windfall / Underfoot')
 r=Random(3987)
 for i in range(981):
  x,y=r.choice(gis['trees'])['xy'];x+=r.gauss(0,2.968);y+=r.gauss(0,3.22)
  L=r.uniform(.052,.124);u=r.uniform(.001,.009)
  verts=rotate([(-.51*L,0,0),(-.23*L,-.344*L,u),(.104*L,-L*.266,.003),(.57*L,0,.012),(.17*L,.313*L,u),(-.389*L,.315*L,.003),(-.031*L,0,.003)],(x,y,r.uniform(.001,.004)),r.random()*tau)
  mesh('Plane leaves',verts,[(0,1,2,6),(2,3,4,6),(4,5,0,6)],r.choice(['ochre','litter','rind','pinwood']))
def planting(gis):
 core_trees(gis)
 grasses(garden_beds(gis))
 windfall(gis)
def after_geometry():
 # Keep all three legacy references valid and retain the old random stream.
 # The third library is now a fan-leaved Ginkgo, so bind unspecialised 008
 # lime plantings to the first broad-leaved template.
 for i,(p,g,n,q,a,s) in enumerate(geo.REFS):
  if n=='Tilia • 2':geo.REFS[i]=(p,g,NAMES[0],q,a,s)
  if n.startswith('Tilia •')and abs(q[0]+16.88)<.01 and abs(q[1]-94.62)<.01 and not p:
   # The south face is kept off the theatre lobby glazing. This is the
   # only instance with this particular direction of pruning, in site axes.
   crown='Tilia • Gordon Street'
   with prototype(crown):arbor.crown(568,'lime',street=True)
   geo.REFS[i]=(p,g,crown,q,0.,(.836,.805,.815))
def build():
 for i,n,p,t,lens,sh in [
  (770,'Under the Indian bean',(25.315,-21.648,1.369),(22.481,-20.33,1.14),26,.03),
  (771,'In memory of Gladys Wundowa',(24.511,-21.567,1.681),(23.418,-20.888,.725),77,.001),
  (772,'South café • after lunch',(25.236,-25.79,1.451),(13.256,-23.274,1.281),59,.028),
  (773,'A table in the sun',(9.37,-21.657,1.138),(15.971,-24.134,1.156),53,.01),
  (774,'Ginkgo',(11.862,-38.618,1.612),(10.487,-41.104,5.141),25,.029),
  (775,'On the lawn',(21.293,-12.008,1.274),(9.814,-9.003,2.922),34,.032),
  (776,'Through the south garden',(39.963,-17.152,1.667),(-2.372,-14.29,1.92),55,.071),
  (777,'From Slade',( -40.157,-20.436,1.724),(.243,-16.93,1.682),48,.095),
  (778,'The Limes • from above',(-8.003,-59.07,21.96),(0,-18.242,8.872),25,.089)]:
  camera(i,n,p,t,lens);CAMERAS[i]['shift']=sh

def apply_materials():
 import bpy
 from masonry import Surface
 # Photographic scans are sampled in metres using triplanar projection. The
 # Catalpa bark is a visual surrogate mixed with directional furrows.
 for k in ('phloem','phloemTip','phloemBean','planeWood','rind','sapwood','pinwood','finePea','grass','rotundaCopper','weatherPlate','memSteel','castCream','fineBlock','greenBlock','lemonBlock','pebbleSepia','pebbleGrey','duffSouth','castBench','cafeMetal'):
  m=bpy.data.materials.get(k)
  if not m:continue
  f=Surface(m);t=f.c
  if k in ('phloem','phloemBean','planeWood','grass','rind'):
   typ='bark_platanus'if k=='planeWood'else'sparse_grass'if k=='grass'else'trident_maple_bark'
   seed=(.55,.55,.55)if k=='grass'else (2.036,2.036,.729)if k=='phloemBean'else (1.03,1.034,.659)
   uv=f.vector(f.p,seed,-2330,777,'Scan repeat')
   c=f.tex(typ+'_Diffuse',uv,-1863,1261,False,True)
   d=f.tex(typ+'_Displacement',uv,-1843,844,True,True)
   a=f.tex(typ+'_Rough',uv,-1814,442,True,True)
   if k=='grass':
    patch=f.noise(f.p,.734,5,-1466,351,'Dry patches')
    tone=f.mix(f.map(patch,.29,.722,.0,1.,-1041,669),(.369,.285,.118,1),(.117,.174,.031,1),-513,617,'Fescues')
    base=f.mix(.37,c,tone,33,819,'Dried grass')
    colour=f.mix(.312,base,d,442,639,'Occluded at root','MULTIPLY')
    f.set(Base_Color=f.snow(colour),Normal=f.bump(d,.852,.046,404,-74),Roughness=.794)
   else:
    grain=f.vector(f.p,(92.,103.,19.),-2319,-421,'Growth direction')
    fibers=f.noise(grain,1.,4.3,-1717,-469,'Lenticels',.672)
    ribs=f.map(fibers,.345,.648,0.,1.,-1298,-387,'Furrows',True)
    light=f.mix(ribs,(.349,.316,.297,1),(1.685,1.49,1.476,1),-1042,535)
    colour=f.mix(.74,c,light,-706,865,'Bark relief','MULTIPLY')
    lichen=f.noise(f.p,12.42,5.38,-989,-129,'Lichen')
    msk=f.map(lichen,.617,.714,.012,.683,-448,212,'Lichen islands',True)
    colour=f.mix(msk,colour,(.169,.186,.097,1),28,675,'Lichen')
    n=f.bump(d,.71,.017,-629,-225,'Scale ridges')
    n=f.bump(ribs,.495,.008,116,-163,'Splits',n)
    f.set(Base_Color=colour,Normal=n,Roughness=a,Specular_IOR_Level=.31)
  elif k in ('rotundaCopper','weatherPlate'):
   uv=f.vector(f.p,(1.04,1.04,1.08),-2343,795,'Aged paint')
   scan=f.tex('green_metal_rust_Rough',uv,-1914,1288,True,True)
   d=f.tex('green_metal_rust_Displacement',uv,-1884,824,True,True)
   copper=k=='rotundaCopper'
   n=f.noise(f.vector(f.p,(2.864,3.076,.991),-2299,-18),1.992 if copper else 4.826,5.65,-1681,160,'Oxide')
   c=f.mix(f.map(n,.317,.682,0,1,-1026,701,'Patina',True),(.078,.051,.033,1)if copper else(.059,.022,.009,1),(.192,.19,.149,1)if copper else(.35,.103,.034,1),-418,723)
   col=f.mix(.52,c,scan,74,755,'Pitting','MULTIPLY')
   n1=f.bump(d,.372,.011,27,-78)
   f.set(Base_Color=col,Roughness=f.map(scan,0.,1.,.231,.545,491,318),Metallic=.711 if copper else .461,Normal=f.bump(n,.47,.0064,417,-124,'Oxide',n1))
  else:
   metal=k in ('memSteel','castBench','cafeMetal')
   scale=221 if metal else 94 if k in ('pinwood','sapwood')else 38
   n=f.noise(f.p,scale,4.1,-1707,481,'Casting traces')
   d=f.noise(f.p,1.37 if k.endswith('Block')or k=='castCream'else 16.741,5.1,-1711,1032,'Weathering')
   h=f.map(d,.24,.71,.54,1.167,-1218,1062)
   col=f.mix(.72,t,h,-852,796,'Fluctuation','MULTIPLY')
   col=f.mix(.214 if metal else .327,col,n,97,651,'Flecks','MULTIPLY')
   f.set(Base_Color=f.snow(col) if k=='castCream'or k.endswith('Block')else col,Metallic=.74 if metal else 0.,Roughness=.37 if metal else .724,Normal=f.bump(n,.217,.00033 if metal else .0047,94,-165))
   if k=='memSteel':f.set(Metallic=.422,Roughness=.396)
 for k in range(1,6):
  mat=bpy.data.materials.get('leaf%d'%k)
  if not mat:continue
  bs=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
  bs.inputs['Subsurface Weight'].default_value=0.
  bs.inputs['Roughness'].default_value=.64;bs.inputs['Coat Weight'].default_value=.038
  bs.inputs['Specular IOR Level'].default_value=.284
  out=next(n for n in mat.node_tree.nodes if n.type=='OUTPUT_MATERIAL')
  if out.inputs[0].links[0].from_node.type=='MIX_SHADER':continue
  nt=mat.node_tree
  tr=nt.nodes.new('ShaderNodeBsdfTranslucent');tr.location=(794,-361);mix=nt.nodes.new('ShaderNodeMixShader');mix.location=(1193,449);mix.inputs[0].default_value=.219
  nt.links.new(bs.inputs['Base Color'].links[0].from_socket,tr.inputs[0]);nt.links.new(bs.outputs[0],mix.inputs[1]);nt.links.new(tr.outputs[0],mix.inputs[2])
  out.location=(1413,473);nt.links.new(mix.outputs[0],out.inputs[0])
def animate(s,cam,report):
 import bpy
 # A pair of coherent wind fields deforms everything on a branch together,
 # with a smooth threshold at the junction to the fixed stem.
 nvert=0
 for index,t in enumerate(NAMES):
  for o in bpy.data.collections['Asset · '+t].objects:
   if o.type!='MESH':continue
   o.shape_key_add(name='Still air',from_mix=False)
   nvert+=len(o.data.vertices)
   P=np.empty(len(o.data.vertices)*3,dtype='f')
   o.data.vertices.foreach_get('co',P);P=P.reshape(-1,3)
   x,y,z=P.T;rho=np.sqrt(x*x+y*y)
   amount=np.clip((z-2.45)/7.15+.147*rho,0.,1.)**1.314
   ph=(.921*x+.326*y+.33*z+index*1.296)
   for q in (0,1):
    key=o.shape_key_add(name=('Light wind • long'if not q else'Light wind • cross'),from_mix=False)
    key.slider_min=-1.;key.slider_max=1.
    D=P.copy();psi=ph+q*pi*.5
    D[:,0]+=.038*amount*np.cos(psi+.25)
    D[:,1]+=.081*amount*np.cos(psi)
    D[:,2]+=.021*amount*np.sin(psi)
    key.data.foreach_set('co',D.ravel())
    duration=96+12*index
    for frame in range(1,duration+2,6):
     key.value=sin(tau*(frame-1)/duration-q*pi*.5)
     key.keyframe_insert(data_path='value',frame=frame,group='Wind over the lawns')
   for layer in o.data.shape_keys.animation_data.action.layers:
    for st in layer.strips:
     for bag in st.channelbags:
      for fc in bag.fcurves:fc.modifiers.new('CYCLES')
 report['tree_breeze_vertices']=nvert
 s.frame_set(1)
