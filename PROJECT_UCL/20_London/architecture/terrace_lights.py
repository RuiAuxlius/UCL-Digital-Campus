"""Light standards, west exhibition terraces and cycle furniture, summer 2026.
Photo studies 031 and 025, plus the Estates roof view. See research/Terrace.md.
Where the photos end the geometry is interpretive. Axes are in metres.
"""
from math import *
from pathlib import Path
from random import Random
import json,sys
import geo as g
from geo import box,beam,cyl,mesh,torus,group,instance,prototype,sphere
from shapely.geometry import Polygon
from campus_api import camera,CAMERAS,area
from wings import Face
import grove
SURVEY=json.loads((Path(__file__).resolve().parents[1]/'survey/summer_entry.json').read_text())
K='08 Court / '
P='07 Gardens / '
PALETTE=dict(qGraphite='25272C',qCap='34353A',qClamp='555557',qNickel='A8A9A8',qSocket='393734',
 qAnodised='87857C',qEye='7E908F',qOpal='CAD5CB',qShade='191C1D',qFlax='CCB994',qWater='74918B',
 qBar='797976',qStand='ABA9A5',qFoot='C6BDAF',qRubber='242121',qTyre='292729',qGuard='302F2F',
 qLeather='6D4135',qBicycle='184A53',qRuby='762332',qOchre='DE952B',qShell='CAC6B2',qBell='A18345',
 qTape='222224',qLens='BA341F',qYellow='CEA654',qLite='BAD2BD',qBlue='36669A',qOlive='49764B')
POLE='Quadrangle • twin shades and projectors'
CAP='qCap';CARB='qGraphite';NUT='qClamp';CR='qNickel';LIN='qShade';GLASS='qEye'
STAND='Sheffield • portable hoop and ballast'
BIN='Court · twin refuse case'
# Keep 02 untouched. That is the north pollinator garden.
PLOTS={
 0:([(-38.267,-15.369),(-38.257,-2.184),(-33.661,-2.107),(-33.783,-15.122)],.132,False),
 1:([(-28.859,-14.603),(-28.796,-2.016),(-24.917,-2.025),(-24.729,-14.584)],.149,False),
 3:([(18.12,-10.141),(25.811,-9.748),(25.789,-13.882),(28.641,-13.701),(28.866,-2.081),(18.988,-2.11)],.208,True),
 4:([(33.684,-14.083),(33.671,-2.104),(42.004,-2.088),(41.991,-14.108)],.159,False)}
REPAIR=[]
CUT=2.116
LEADING=(-14.16,3.2)
def prepare():
 REPAIR.clear()
 grove.new_positions.update({1:(-21.742,-8.731),2:(26.647,-8.071),5:(-26.826,-10.415)})
 grove.terrace=sys.modules[__name__]
def omit(group,name,mat,c,d):
 if name=='Sawn flag'and group.startswith('01 Site / Reclaimed Yorkstone')and LEADING[0]<c[1]<LEADING[1]:
  lo=c[0]-d[0]*.5;hi=c[0]+d[0]*.5
  for center in (-31.335,31.433):
   if lo>center+CUT or hi<center-CUT:continue
   if lo<center-CUT-.017:REPAIR.append((lo,center-CUT-.003,c[1]-d[1]*.5,c[1]+d[1]*.5,mat))
   if hi>center+CUT+.017:REPAIR.append((center+CUT+.003,hi,c[1]-d[1]*.5,c[1]+d[1]*.5,mat))
   return True
 if group.startswith('08 Court / Cycle stores'):return True
 if group.startswith('07 Gardens / Lawns')and name in {'Lawn 00','Lawn 01','Lawn 03','Lawn 04'}:return True
 if group.startswith(K+'Seating')and name in ('Column','Base sleeve','Arm','LED','Diffuser'):return True
 return False
def surround(name,a,b,w,h,m='castCream',pitch=1.746):
 # Butt joints of the hand-height walls are open. Use short end blocks
 # where a perpendicular bench finishes at the route.
 x,y=a;u,v=b;L=hypot(u-x,v-y);t=atan2(v-y,u-x);n=max(1,round(L/pitch))
 for i in range(n):
  q=(i+.5)/n;p=(x+(u-x)*q,y+(v-y)*q)
  box(name,(*p,(h+.027)*.5),(L/n-.005,w,h-.027),m,t,.008)
  box('Undercut',(*p,.015),(L/n-.027,w-.048,.041),'castShadow',t,.001)
def garden(i):
 path,z,hero=PLOTS[i];poly=Polygon(path)
 group(P+'Terraces / '+('North'if i<2 else 'South')+' • '+str(i))
 grove.flat('Low meadow',poly,-.041,z,'grass')
 # Outer longitudinal borders are low, opposite sides carry a sitting edge.
 for j,(a,b)in enumerate(zip(path,path[1:]+path[:1])):
  bench=(i==3 and j in (0,1,2,5) or i in (0,1,4)and j==3)
  w,h=(.416,.724 if i==3 else .479) if bench else (.264,.366 if i==3 else .326)
  x,y=a;u,v=b;L=hypot(u-x,v-y);dx=(u-x)/L;dy=(v-y)/L
  d1,d2=.137,.137
  if i==3 and j==0:d1=.209;d2=.198
  if i==3 and j==1:d1=-.207;d2=-.202
  if i==3 and j==2:d1=.213;d2=.13
  if ((i==3 and j in (3,5))or (i!=3 and j in (0,2))):d1=d2=-.128
  if (i==3 and j==3):d1=-.194
  if (i!=3 and j==0):d1=-.194
  if (i!=3 and j==2):d2=-.194
  surround('Low retaining wall',(x+dx*d1,y+dy*d1),(u-dx*d2,v-dy*d2),w,h)
 group(P+'Seat walls / Mapped lawns')
 return poly,z,hero
def bench(x0,x1,y,reverse=False):
 f=Face(.5*(x0+x1),y,pi if reverse else 0)
 n=max(1,round(abs(x1-x0)/2.743));w=abs(x1-x0)/n
 for j in range(n):
  a=(j+.5-n*.5)*w
  f.b(a,0,.033,w-.063,.804,.072,'castShadow','Recessed foot',.006)
  f.b(a,0,.259,w-.006,.894,.446,'castCream','Back-to-back seating',.014)
  f.b(a,0,.616,w-.006,.172,.278,'castCream','Backrest',.013)
  for k in (-1,1):
   f.b(a,.119*k,.483,w-.038,.014,.002,'qFoot','Drip',.001)
 for e in (-1,1):
  u=abs(x1-x0)*.5
  f.b(e*(u-.194),-.831,.247,.379,.794,.463,'castCream','Companion seat',.013)
  f.b(e*(u-.194),-.831,.029,.326,.733,.052,'castShadow','Undercut')
def cradle():
 f=Face(0,0)
 f.b(0,0,.031,.728,.419,.06,LIN,'Skirt')
 f.b(0,-.008,.483,.758,.459,.864,CARB,'Body',.014)
 for s in (-1,1):
  f.b(s*.39,0,.519,.028,.492,1.018,CAP,'Lining',.008)
  f.b(s*.17,.226,.823,.307,.018,.156,LIN,'Recess',.008)
  f.b(s*.17,.226,.334,.317,.017,.532,CAP,'Hatch',.002)
  f.b(s*.17,.235,.582,.305,.006,.033,'qOlive' if s==1 else 'qBlue','Band')
  f.rod((s*.175,.238,.472),(s*.175,.246,.472),.037,'qLite',20)
  for k in range(3):
   f.b(s*.17,.238,.369-.018*k,.136 if k==0 else .099,.005,.006,'qLite','Type')
  f.b(.19*s,.229,.919,.341,.082,.026,NUT,'Lip',.005)
 f.b(0,.233,.62,.743,.011,.031,'qYellow','Safety yellow')
 f.b(0,.234,.823,.033,.026,.189,CARB,'Partition')
 f.b(0,0,.972,.751,.49,.114,CAP,'Upper return',.011)
 f.b(0,0,1.036,.842,.557,.031,CAP,'Removable lid',.008)
 f.b(0,0,1.059,.834,.551,.018,CARB,'Pressed cover',.009)
 for s in (-1,1):
  for k in (-1,1):
   cyl('Rivet',(s*.348,k*.201,1.072),.012,.008,CR,8)
def light():
 for z,r,h,r2,m in [(.023,.184,.046,None,NUT),(.066,.156,.051,.132,CAP),(.217,.127,.288,.11,CARB),
   (1.917,.089,3.65,.078,CARB),(3.744,.083,.052,None,CAP),(3.779,.091,.017,.084,CARB),(.861,.091,.025,None,NUT)]:
  cyl('Gunmetal column',(0,0,z),r,h,m,28,r2)
 for i in range(6):
  a=tau*i/6;cyl('Foot bolt',(.164*cos(a),.164*sin(a),.055),.012,.022,CR,6)
 for z in (.288,.337,2.951,3.392):torus('Joining ring',(0,0,z),.085,.006,CAP,26,5)
 for s in (-1,1):
  a=.79+(pi if s<0 else 0);dx,dy=cos(a),sin(a)
  x,y=dx*.243,dy*.243;z=2.958
  beam('Suspension',(dx*.064,dy*.064,z+.021),(x,y,z+.021),.024,CAP,12)
  for h,r,w,r2,m in [(.057,.064,.043,None,NUT),(-.011,.137,.121,.084,CAP),(-.091,.203,.052,.138,CARB),
                     (-.124,.208,.018,None,NUT),(-.142,.197,.021,.201,CARB),(-.155,.132,.028,.171,CARB),
                     (-.183,.113,.039,.121,GLASS),(-.205,.108,.016,None,CAP),(-.213,.092,.012,None,'qOpal')]:
   cyl('Twin shade',(x,y,z+h),r,w,m,27,r2)
  torus('Cast skirt',(x,y,z-.125),.201,.008,CAP,29,6)
  torus('Prism seal',(x,y,z-.197),.114,.007,CR,24,5)
  for j in range(12):
   u=tau*j/12
   beam('Heat sink',(x+.10*cos(u),y+.10*sin(u),z+.021),(x+.14*cos(u),y+.14*sin(u),z-.074),.0029,CAP,4)
 for i,(a,h,az,el,r) in enumerate([(-.09,3.329,-.89,-.843,.088),(3.08,3.329,-2.868,-.306,.081),(-.02,3.69,-1.13,-1.039,.048)]):
  c,z=cos(a),sin(a);x,y=c*(.215 if i<2 else .147),z*(.215 if i<2 else .147)
  beam('Branch',(.062*c,.062*z,h),(x,y,h),.026 if i<2 else .017,CARB,10)
  sphere('Gimbal',(x,y,h),[r*.73]*3,CAP,12,6)
  u,v,w=cos(az)*cos(el),sin(az)*cos(el),sin(el)
  def q(m):return x+u*r*m,y+v*r*m,h+w*r*m
  for l,k,ra,rb,m in [(-1.16,-.66,.26,.83,CAP),(-.66,-.36,.83,1.,CARB),(-.36,1.38,1,1,CARB),
     (1.37,1.61,1.016,1.02,CAP),(1.596,1.625,.852,.847,NUT),(1.624,1.642,.754,.754,LIN),(1.642,1.646,.684,.684,GLASS)]:
   beam('Adjustable housing',q(l),q(k),r*ra,m,23,r*rb)
  for t in (-.34,-.178,-.035,1.26):
   beam('Rib',q(t-.024),q(t+.024),1.034*r,CAP,23)
  for k in (-1,1):
   a=(x+k*r*sin(az)*.99,y-k*r*cos(az)*.99,h)
   b=(x+k*r*sin(az)*1.15,y-k*r*cos(az)*1.15,h)
   beam('Screw',a,b,.011,NUT,6)
def lamps():
 with prototype(POLE):light()
 with prototype(BIN):cradle()
 group(K+'Bicentenary / pools of light')
 x,y,H=SURVEY['pole'][1][:3]
 positions=[(x,y,.102),(28.18,-13.21,2.81),(-28.169,-3.47,1.68),(-28.21,-14.012,.673),
   (8.424,-33.431,.953),(-10.371,-33.304,2.094),(-36.969,-33.017,.64),(40.954,-34.665,3.318),
   (-8.481,-45.375,5.177),(8.794,-45.655,2.742)]
 for i,(x,y,t) in enumerate(positions):
  instance(POLE,(x,y,0.),t,(1.,1.,H/3.779))
  area('Quad | lantern %02d'%(i+1),(x,y,2.678),26.7,.58,.27,(x+1.13*cos(t),y+1.3*sin(t),-.23),(1.,.857,.708))
 group(K+'Terraces / common tables')
 for s in (-1,1):
  bench(s*18.904,s*28.811,-1.414)
  bench(s*33.813,s*39.013,-1.41)
  instance(BIN,(s*28.261,.293,.008),-s*1.283)
  for j in (21.398,24.651,34.893,37.516):
   instance('Café · table',(s*j,.056,.01),.941*j)
   for k in (-1,1):
    instance('Wire seat',(s*j-.634*k,.193,.015),k*1.427)

def hoop():
 from portico import path_tube
 r=.161;d=.408;h=.828
 v=[(-d,0,.043),(-d,0,h-r)]
 for k in range(1,11):
  a=k*pi/20;v.append((-d+r-r*cos(a),0,h-r+r*sin(a)))
 v+=[(-x,y,z)for x,y,z in reversed(v)]
 path_tube('Brushed stainless hoop',v,[.0237]*len(v),'qStand',14)
 for s in (-1,1):
  for a in (-1,1):box('Stiffener',(s*d+.028*a,0,.053),(.031,.113,.015),'qBar',bevel=.003)
  box('Spread plate',(s*d,0,.033),(.132,.196,.015),NUT,bevel=.003)
  for j in (-1,1):
   cyl('Foot stud',(s*d,j*.077,.047),.011,.013,'qAnodised',6)
  cyl('Weld',(s*d,0,.052),.029,.018,CR,13,.025)
def toe():
 # A ballasted base can sit on existing stone flags without holes.
 L=.451;W=.139
 s=[(-W,.011),(-W,.059),(-.101,.088),(-.032,.137),(.021,.137),(.103,.083),(W,.056),(W,.011)]
 s.reverse()
 g.mesh('Shouldered ballast',[(x,y,z)for y in (L*.5,-L*.5)for x,z in s],g.ends(len(s)),'qFoot',False,.005)
 for y in (-1,1):
  box('Packer',(0,y*.227,.028),(.092,.018,.037),NUT,bevel=.002)
def grade():
 import bicycle as b
 for m,h in b.PALETTE.items():PALETTE['qV'+m]=h
grade()
VELO=['Cycle • university green','Cycle • charcoal grey','Cycle • step-through']
def locked(k):
 # Use the Gower geometry without its control rig. The library transforms
 # stay flat so GLB and the smaller viewer can share the finished meshes.
 import bicycle as b,numpy as np
 def push(op,loc,tilt,*args):
  starts={q:len(x[0])for q,x in g.DATA.items()if q[0]==VELO[k]}
  op(*args)
  for key,(a,ii,ff,lbl) in g.DATA.items():
   if key[0]!=VELO[k] or len(a)==starts.get(key,0):continue
   xyz=np.frombuffer(a,dtype=np.float32,offset=4*starts.get(key,0)).reshape(-1,3)
   c,s=cos(tilt),sin(tilt)
   xyz[:,1:]=xyz[:,1:]@np.asarray([[c,s],[-s,c]],np.float32)
   xyz+=np.array(loc,np.float32)
 b.frame(k)
 for i,y in enumerate((b.FRONT,b.REAR)):push(b.tyre,(0,y,b.R),k*1.741+i*.287,k)
 alpha=1.351*k-.238
 push(b.crank,(0,*b.CH),alpha)
 for i in (-1,1):push(b.pedal,(i*.131,b.CH[0]-i*b.CRANK*sin(alpha),b.CH[1]+i*b.CRANK*cos(alpha)),0)
 for key in list(g.DATA):
  if key[0]!=VELO[k]:continue
  new=(*key[:2],'qV'+key[2],*key[3:])
  g.DATA[new]=g.DATA.pop(key)
def lock(x,y,s,flank,j):
 from portico import path_tube
 # Flexible shackle runs around the top rail and down the seat stem.
 x=x-s*.119
 y0=y+.177*flank
 nodes=[(x+.03,y-.061*flank,.769),(x+.02,y-.067*flank,.833),(x,y-.034*flank,.894),(x,y+.021*flank,.892),
   (x-.012,y0,.832),(x-s*.034,y0+.055*flank,.78),(x-s*.039,y0+.081*flank,.699),
   (x+s*.021,y0+.102*flank,.669),(x+s*.068,y0+.064*flank,.676),(x+.03,y0-.015*flank,.693),
   (x+.03,y+.02*flank,.731),(x+.03,y-.061*flank,.769)]
 path_tube('Coiled cable',nodes,[.0091]*len(nodes),'qRubber' if j%4 else 'qYellow',8)
 box('Lock body',(x-.006,(y+y0)*.5,.862),(.038,.09,.035),CARB,(flank*-.247,0,0),.007)
 cyl('Combination barrel',(x-.006,.5*(y+y0),.88),.008,.009,'qBell',11)
def cycles():
 # Plate 025 looks toward the NW Wing with Slade on the right. The
 # occluded ends, spacing and number of unoccupied places are inferred.
 group(K+'Cycle stores / North-West Wing')
 with prototype(STAND):hoop()
 with prototype(STAND+' • ballast'):toe()
 for i in range(3):
  with prototype(VELO[i]):locked(i)
 rng=Random(25)
 for row,(x0,y0,p,n)in enumerate([(-38.074,-42.393,1.147,13),(-46.847,-42.478,1.122,10)]):
  for i in (-1,1):
   box('Reversible channel',(x0+.408*i,y0+.5*p*(n-1),.014),(.091,p*(n-1)+.546,.025),'qBar',bevel=.0028)
  for i in range(n):
   y=y0+i*p
   instance(STAND,(x0,y,.0))
   if i<n-1:
    for e in (-1,1):
     instance(STAND+' • ballast',(x0+.408*e,y+.5*p,.0),pi*row)
   if i in ((0,4,10,11,12)if row==0 else (2,7,8)):continue
   k=rng.choices([0,1,2],weights=(.27,.51,.22))[0]
   s=rng.choice([-1,1]);flank=rng.choice([-1,1]);angle=-s*pi*.5+rng.uniform(-.018,.018)
   # Contact points vary by the local stone joints, and never use the
   # support under the central bar as the tyre contact plane.
   x=x0+.053*s+rng.uniform(-.161,.164);offset=flank*rng.uniform(.206,.236)
   tilt=s*flank*rng.uniform(.035,.053)
   instance(VELO[k],(x,y+offset,.0023),(0,tilt,angle))
   lock(x,y,s,flank,i+row*3)
def walkway():
 # Narrow longitudinal blue stone strips. Preserve cut pieces of the
 # larger perpendicular flags instead of lifting this layer above them.
 import axis as a
 group('01 Site / Courtyard • approaches')
 rng=Random(1828)
 def place(x,X,y,Y,mat,n):
  a.stone(a.rect(x,X,y,Y),rng.uniform(-.00028,.00086),mat,n,inset=.00176,record=False)
 for x,X,y,Y,mat in REPAIR:place(x,X,y,Y,mat,'Shortened flag')
 for center in (-31.335,31.433):
  width=2*CUT
  a0,b0=LEADING
  margin=.156;run=width-2*margin;step=run/14.
  for side in (-1,1):
   x=center+side*(CUT-margin*.5)
   for i in range(31):
    y=a0+i*.56
    place(x-margin*.5+.0025,x+margin*.5-.0025,y+.0025,y+.5575,rng.choice(a.YORK),'Kerb band')
  for i in range(14):
   x=center-CUT+margin+step*i
   y=a0
   for j in range(46):
    Y=min(y+(.284 if j==0 and i%2 else .56),b0)
    if Y> b0-.124:Y=b0
    m=rng.choice(a.SETS) if y<-1.65 else rng.choice(a.YORK)
    place(x+.0023,x+step-.0023,y+.0023,Y-.0023,m,'Approach setts')
    if Y>=b0:break
    y=Y
def additional():
 # Keep at least three metres free on each exhibition alignment.
 for s in (-1,1):
  group(K+'Terraces / flush drainage')
  f=Face(31.433 if s>0 else -31.335,3.552)
  for j in range(5):
   a=(j-2)*.609
   f.b(a,.004,.007,.601,.106,.016,'qBar','Heel-safe grate',.002)
   for i in range(17):
    f.b(a+(i-8)*.0333,.004,.0157,.014,.076,.002,LIN,'Grate gap')
  for j in (-1,1):
   for k in range(4):
    f.b(.797*j,.614+.078*k,.012,.163,.035,.021,CR,'Wayfinding strip',.005)
def build():
 lamps();cycles();walkway();additional()
 x,y,h,f,hor,r=SURVEY['camera']
 allshots=[
 (1910,'The south entrance · summer study',(x,y,h),(x,6.59,h),f*36./1227,(hor-409.)/1227),
 (1911,'Dusk in the dry garden',(30.914,-6.541,2.897),(27.891,-3.751,3.164),75,.008),
 (1912,'Passing the flower beds',(-31.319,-13.568,1.514),(-31.48,5.77,2.611),31,.085),
 (1913,'A path to the Slade',(-42.331,-31.015,1.193),(-42.466,-48.772,1.238),21.96,.066),
 (1914,'Three-speed',(-39.548,-35.181,.701),(-38.149,-34.15,.674),38.8,.022),
 (1915,'Paint and rain on the frame',(-46.401,-34.732,1.118),(-47.037,-35.868,.472),50.483,.017),
 (1916,'The exhibition approach',(31.401,-14.324,10.339),(31.402,-1.277,1.275),30,.0),
 (1917,'Seats before the doors',(30.584,-2.312,1.228),(25.119,.746,1.108),36.6,.062),
 (1918,'Opal light',(-28.214,-14.314,1.082),(-28.198,-14.08,2.881),36,.012),
 (1919,'On the way to drawing',(-42.69,-41.81,1.539),(-41.624,-21.474,1.939),37.1,.088)]
 for i,title,eye,target,lens,shift in allshots:
  camera(i,title,eye,target,lens);CAMERAS[i]['shift']=shift
 CAMERAS[1910].update(fit_pixels=[6000,4000])
def apply_materials():
 import bpy
 from masonry import Surface
 for m in PALETTE:
  data=bpy.data.materials.get(m)
  if data is None:continue
  f=Surface(data)
  if m=='qOpal':
   f.set(Base_Color=f.c,Emission_Color=(1.,.882,.72,1.),Emission_Strength=f.knob("Evening lamp",1.77,607,102),Roughness=.174,Coat_Weight=.312)
   continue
  if m in ('qEye','qLens','qVlightPearl','qVstopCoral'):
   f.set(Base_Color=f.c,Metallic=.56,Roughness=.12,Coat_Weight=.63,Coat_Roughness=.056)
   continue
  satin=m in ('qStand','qNickel','qAnodised','qBar','qVchromium','qVsteelRod','qVironGrey')
  base=m=='qFoot'
  enamel=m in ('qGraphite','qShade','qCap','qClamp') or m.endswith('Enamel')
  if not (satin or enamel or base):
   f.set(Base_Color=f.c,Roughness=.586)
   continue
  uv=f.vector(f.p,(3.1,3.1,.74)if satin else (1.,1.,1.),-1941,731,'Brushing')
  fleck=f.noise(uv,108 if base else 279.813,2.67,-1614,798,'Finish')
  sheen=f.noise(f.p,5.551,3.36,-1649,327,'Wash')
  shade=f.map(fleck,.183,.71,.643 if base else .854,1.09,-1253,907)
  col=f.mix(.822,f.c,shade,-921,843,'Pigment','MULTIPLY')
  rough=f.map(sheen,.201,.797,.563 if base else .189,.811 if base else .382,-1194,437,'Bloom')
  f.set(Base_Color=f.snow(col) if base else col,Metallic=.812 if satin else .042 if base else .341,
   Roughness=rough,Normal=f.bump(fleck,.227,.00138 if base else .000181,-456,104),
   Coat_Weight=.31 if enamel else .056,Coat_Roughness=.141)

