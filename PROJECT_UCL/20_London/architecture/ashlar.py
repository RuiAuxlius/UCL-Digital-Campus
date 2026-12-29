"""The return flights and the West tablet. An image-based reconstruction in metres.
Replaces a simplified set of lower treads and bed joints, retaining the axis of
the landing, the upper stairs, the iron rail and the incised memorial.
"""
from math import *
import geo,portico
from random import Random
from campus_api import camera,CAMERAS
from geo import box,beam
from portico import RISER as R
PALETTE=dict(caen01='B8ADA0',caen02='C6BBAE',caen03='BEB5A4',caen04='BBB2AA',caen05='CCC1AD',
             chalkFill='DED5BF',limestoneMould='C6BDB0',ironBoot='282828',ironHighlight='5C5447',oxidePin='5F4935',
             rampEdge='B9B5A9')
# Ashlar measured on the 1758 wide detail. Keep a free bed at the engraved edge.
JW=1.69082
UPPER=(-5.94,-5.249,-4.040,-2.777,-JW,JW,2.849,4.068,5.096,5.94)
LOWER=(-5.94,-4.675,-3.34,-2.285,-.852,.819,2.104,3.318,4.727,5.94)
Y0=-11.117
RUN=.3147
Y1=-9.924
Y2=-6.85
WEST='02 Wilkins / 01 Return flights and cenotaph / '
def randmat(rng):return 'caen0'+str(rng.choice((1,2,2,3,3,4,5)))
def clamp(x):return min(1,max(0,x))
def level(x,y):
 # A comfort curve above the step centres, not a collision ramp in the model.
 # The first three steps span the whole plinth. The upper stair is unchanged.
 x=abs(x)
 if y<Y1-.17:return .495*clamp((y-Y0+.5*RUN)/(3*RUN))
 if x>8.27:return .495+1.485*clamp((y-Y1+.5*(Y2-Y1)/9.)/(Y2-Y1))
 if x>6.07:return 1.98+.825*clamp((8.27-x)/2.2)
 return 2.805+clamp((y+5.38)/4.48)*2.64
def travel_changes():
 import travel
 travel.level=level
 # Include both ends of the flat part of the landing in the fitted motion.
 first=[p for p in travel.P if p[0]<44]
 end=[p for p in travel.P if p[0]>49]
 travel.P=first+[(43.91,9.241,-11.942,1,3),(44.483,9.399,-11.274,0,3),
   (45.225,9.522,-10.331,-1,2),(45.397,9.566,-10.086,-2,2),
   (48.766,9.57,-7.021,-14,1),(49.,9.521,-6.827,-21,1)]+end
def prepare():
 # The same patch is used in the core shooting set and the complete campus.
 import sys
 if 'bpy'in sys.modules:travel_changes()
 if 'people' in sys.modules:
  import people
  people.move_to_landing=move_to_landing
 old=portico.stairs
 def dressed(draft=False):
  if draft:return old(True)
  B,L,S=portico.box,portico.beam,portico.sphere
  def omit(name,c,d,m,*a,**kw):
   if name in ('Lower tread','Bullnose','Rain shadow','Harness joint','Half landing','Half landing inboard infill',
     'Quarter-turn return flight','West buttress','Bed joint','Buttress return joint','Scraper blade'):return
   if name=='Ashlar' and c[1]<-7.87:
    # Keep the tablet backing, coping, primary support and existing rail.
    if abs(d[0]-15)<.002 or (abs(d[0]-11.86)<.01 and c[2]<1.) or (abs(d[0]-12)<.001 and c[2]<1.):return
    if c[1]<-9.164 and c[2]<2.699 and m=='soot':return
   B(name,c,d,m,*a,**kw)
  def iron(name,*a,**kw):
   if not name.startswith('Scraper'):L(name,*a,**kw)
  def crown(name,*a,**kw):
   if not name.startswith('Scraper'):S(name,*a,**kw)
  try:
   portico.box=omit;portico.beam=iron;portico.sphere=crown;old(False)
  finally:portico.box=B;portico.beam=L;portico.sphere=S
  build_returns()
 portico.stairs=dressed
def move_to_landing(r):
 # A visitor originally at pavement height is now on the landing. Keep the
 # same person, pose, and orientation. Only their mark is moved, not time.
 if r.get('role')=='015009' and 'stand' in r and abs(r['stand'][1]+10.623)<.01 and abs(r['stand'][0]-10.7)<.005:
  r['stand'][1:3]=[-10.248,.49852]
def return_stair(s):
 geo.group(WEST+('North' if s<0 else 'South')+' / Lower flight')
 d=(Y2-Y1)/9.
 for j in range(9):
  y=Y1+j*d;z=(4+j)*R
  # The lower stops of the mouldings project into the lowest steps.
  left,right=7.492,11.823
  x=.5*(left+right)*s
  box('Lower stair body',(x,y+d*.5,(z-.062)/2),(right-left,d+.0003,z-.062),'step')
  seam0=left+1.332+.241*(j%2);seam1=left+2.663+.189*(j%3==1)
  for a,b in [(left,seam0),(seam0,seam1),(seam1,right)]:
   mid=(a+b)*.5*s
   box('Lower step · running joints',(mid,y+d*.5-.009,z-.031),(b-a-.003,d+.018,.062),'step',bevel=.005)
   box('Eroded lip',(mid,y-.017,z-.028),(b-a-.0035,.025,.043),'rampEdge',bevel=.009)
   box('Lower step riser',(mid,y-.004,z-.116),(b-a-.004,.014,.108),'caen03' if j%2==0 else 'caen05',bevel=.003)
  for xx in (seam0,seam1):
   box('Filled nosing joint',(s*xx,y+.166,z-.034),(.004,d+.014,.066),'chalkFill')
   box('Filled vertical joint',(s*xx,y-.002,z-.109),(.004,.011,.108),'chalkFill')
 # The half landing returns to the centre line. No diagonal obstruction.
 box('Half landing',(s*9.94,-6.043,.983),(3.78,1.619,1.994),'step',bevel=.004)
 box('Inboard infill',(s*7.771,-7.404,.984),(.561,1.123,1.992),'step',bevel=.004)
 for j in range(5):
  x=8.05-(j+.5)*.44;z=(13+j)*R
  box('Quarter turn',(s*x,-6.59,(z-.044)*.5),(.44,2.704,z-.044),'caen03',bevel=.0031)
  for y in (-7.265,-5.915):
   box('Return tread',(s*(x+.005),y,z-.022),(.45,1.346,.044),'step',bevel=.006)
   box('Return round over',(s*(x+.219),y,z-.026),(.035,1.345,.046),'rampEdge',bevel=.009)
def slab(x,y,z,w,d,h,m,n='Ashlar',b=.0037):
 box(n,(x,y,z+h/2),(w,d,h),m,bevel=b)
def run(x0,x1,y0,y1,z0,z1,m,n,b=.003):
 slab(.5*(x0+x1),.5*(y0+y1),z0,x1-x0,y1-y0,z1-z0,m,n,b)
def entry():
 rng=Random(1978)
 geo.group(WEST+'Threshold / Three continuous courses')
 for j in range(3):
  y=Y0+RUN*j;z=R*(j+1);back=y+RUN if j<2 else Y1+.084
  run(-14.175,14.175,y+.047,back,-.021,z-.052,'caen04','Tread support',0.)
  pts=[-14.17]+[(k-.5+.5*(j%2))*1.415+rng.uniform(-.124,.124)for k in range(-9,11) if abs(k-.5+.5*(j%2))<9.81]+[14.17]
  for l,r in zip(pts,pts[1:]):
   if r-l<.048:continue
   run(l+.0017,r-.0017,y+.019,y+.089,z-R-.001,z-.037,randmat(rng),'Threshold riser',.003)
   run(l+.0017,r-.0017,y-.019,back,z-.058,z,'step','Threshold tread',.005)
   run(l+.0018,r-.0018,y-.023,y+.008,z-.029,z+.0001,'rampEdge','Eroded bullnose',.0079)
   if l>-14.16:run(l-.0021,l+.0021,y-.008,back,z-R,z-.0035,'chalkFill','Vertical repair',.0005)
 # Solid under the centre. The shoulder bays remain independent of the treads.
 for x0,x1 in [(-14.172,-11.612),(-7.723,7.723),(11.612,14.172)]:
  run(x0,x1,Y1+.079,-7.949,-.021,.495,'step','Back shelf')

def scraper(x):
 # A pair set end-on to the stairs. The wearing plate is sunk into the
 # limestone. Raised swan necks and counter-scrolls frame the flat blade.
 y=-10.209;z=.495
 geo.group(WEST+'Threshold / Cast iron and rubbed edges')
 for s in (-1,1):
  yc=y+s*.202
  box('Flanged shoe',(x,yc,z+.0147),(.136,.118,.0294),'ironBoot',bevel=.007)
  box('Inset sill',(x,yc,z+.002),(.177,.149,.005),'oxidePin',bevel=.0017)
  for k in (-1,1):
   for q in (-1,1):
    geo.cyl('Hex head',(x+k*.048,yc+.039*q,z+.034),.009,.01,'ironHighlight',6)
    geo.cyl('Washer',(x+k*.048,yc+.039*q,z+.03),.012,.003,'oxidePin',12)
  def rib(dx,profile,m='ironBoot'):
   path=[(x+dx,y+s*u,z+v)for u,v,r in profile]
   portico.path_tube('Swept iron scroll',path,[r for u,v,r in profile],m,10)
  rib(0,[(.208,.029,.041),(.204,.064,.03),(.194,.108,.021),(.179,.143,.025),(.184,.178,.036),(.205,.232,.032),(.21,.271,.019),(.206,.286,.012)])
  for dx in (-.024,.024):
   p=[(.176,.112,.009),(.231,.144,.012),(.257,.183,.014),(.264,.214,.011)]
   for j in range(19):
    t=j/18;a=1.61*pi*t
    r=.044-.039*t
    p.append((.215+r*cos(a),.216+r*sin(a),.012-.007*t))
   rib(dx,p)
   rib(dx,[(.201,.043,.008),(.171,.094,.012),(.166,.138,.015),(.16,.169,.01),(.105,.183,.004)])
  geo.sphere('Acorn',(x,yc,z+.266),(.035,.031,.035),'ironBoot',12,8)
  geo.sphere('Wear',(x,yc,z+.294),(.012,.012,.01),'ironHighlight',9,6)
  beam('Retaining pin',(x-.042,y+s*.19,z+.198),(x+.042,y+s*.19,z+.198),.0134,'ironHighlight',14)
 # Horizontal blade and back edge. Use a ruled infill so the shallow lower
 # crescent and the V in the centre remain visible in silhouette.
 rows=[]
 for i in range(33):
  v=i/16.-1;u=abs(v);a=.155+.012*sin(pi*u)-.034*exp(-17*u)-.058*u**5
  top=.207+.029*u*u
  rows.append([(x+dx,y+.198*v,z+h)for dx,h in [(-.014,a),(-.017,top),(.017,top),(.014,a)]])
 portico.rings_mesh('Boot scraper blade',rows,'ironBoot',False)
 for i in range(-10,10):
  def p(t):return (x,y+t*.0198,z+.207+.029*(t/10)**2)
  beam('Bright worn crest',p(i),p(i+1),.003,'ironHighlight',7)
def roll(x,y,w,d,z,profile,m):
 rows=[]
 for off,h in profile:
  row=[]
  for a,b,phi in ((1,1,0),(-1,1,pi/2),(-1,-1,pi),(1,-1,1.5*pi)):
   for k in range(4):
    th=phi+pi*k/6
    row.append((x+a*(w/2+off-.008)+.008*cos(th),y+b*(d/2+off-.008)+.008*sin(th),z+h))
  rows.append(row)
 portico.rings_mesh('Moulded return',rows,m)
def pier(s,outer):
 rng=Random(132+s+outer*773)
 x=s*(12.771 if outer else 6.706);w=2.132 if outer else 1.962
 y=-8.937;d=2.095
 geo.group(WEST+('North'if s<0 else 'South')+' / '+('Outer'if outer else 'Inner')+' pier')
 for side in (-1,1):
  slab(x+(w+.249)*.25*side,y,.495,w*.5+.122,d+.222,.513,randmat(rng),'Plinth')
 roll(x,y,w,d,1.004,[(.116,0),(.136,.011),(.143,.028),(.14,.058),(.119,.078),(.107,.084),
   (.105,.092),(.09,.098),(.08,.105),(.075,.12),(.075,.129),(.047,.205),
   (.037,.22),(.037,.233),(.042,.237),(.048,.247),(.048,.258),(.04,.264),(.018,.267),(.015,.278),(0,.294)],'limestoneMould')
 # An alternating bond with heavily worn outer blocks on the bottom course.
 zlist=[1.298,1.887,2.509,3.092]
 for j,(lo,hi)in enumerate(zip(zlist,zlist[1:])):
  dy=d
  slab(x,y,lo,w-.013,d-.013,hi-lo,'chalkFill','Lime bedding',.002)
  if j==0:
   slab(x,y,lo+.003,w,d,hi-lo-.006,randmat(rng),'Large ashlar')
  elif j==1:
   # Stagger the header a little to the outside.
   cut=x+(.117 if outer else -.114)*s
   for aa,bb in ((x-w/2,cut),(cut,x+w/2)):
    for h in (-1,1):
     slab((aa+bb)/2,y+h*d*.25,lo+.003,bb-aa-.009,d*.5-.008,hi-lo-.006,randmat(rng),'Bond stone')
  else:
   for h in (-1,1):slab(x,y+h*d*.25,lo+.003,w,d*.5-.005,hi-lo-.006,randmat(rng),'Through stone')
 roll(x,y,w,d,3.092,[(-.003,0),(.015,.016),(.026,.039),(.035,.047),(.039,.059),(.047,.076),
  (.047,.103),(.064,.107),(.068,.115),(.078,.119),(.081,.15),(.101,.194),(.137,.236),(.139,.253),
  (.161,.271),(.168,.281),(.168,.291),(.157,.3),(.163,.319),(.178,.338)],'limestoneMould')
 for side in (-1,1):
  slab(x+side*.25*(w+.388),y,3.43,(w+.382)/2,d+.405,.166,randmat(rng),'Capping stone',.006)
 slab(x,y,3.589,w+.415,d+.44,.041,'limestoneMould','Overhanging drip',.004)
 # Traces left by dark rainwater where the caps meet.
 yy=y-d/2-.208
 box('Recessed joint',(x,yy+.006,3.501),(.005,.009,.155),'patchMortar')
def field():
 rng=Random(8172)
 geo.group(WEST+'Tablet / Dressed beds')
 # A continuous base and two courses of independent stone. Photographs
 # constrain the joints only where the sign does not hide them.
 for j in range(8):
  a=-5.91+11.82*j/8;b=a+11.82/8
  run(a+.003,b-.003,-9.287,-9.15,.495,1.027,randmat(rng),'Base ashlar',.006)
  for z,r,d,H in ((1.027,-9.287,-9.145,.034),(1.061,-9.327,-9.15,.087),(1.146,-9.238,-9.15,.042)):
   run(a+.002,b-.002,r,d,z,z+H,'limestoneMould','Moulded toe',.0122 if z==1.061 else .0067)
  beam('Rounded projection',(a+.004,-9.308,1.106),(b-.003,-9.308,1.106),.046,'limestoneMould',16)
 for j,(xs,z,h)in enumerate([(LOWER,1.182,2.052),(UPPER,2.052,2.702)]):
  run(-5.929,5.929,-9.1758,-9.147,z,h,'chalkFill','Repointing',.001)
  for a,b in zip(xs,xs[1:]):
   if j and a<0 and b>0:continue
   y=-9.1803+rng.uniform(-.0011,.0004)
   gap=rng.uniform(.0042,.0076)
   run(a+gap,b-gap,y,-9.155,z+.004,h-.006,randmat(rng),'Face stone',.0026)
   # Hairline lime repairs are interrupted, not a repeating brick texture.
   for k in range(rng.choice([2,3,5])):
    z0=rng.uniform(z+.02,h-.103);d=rng.uniform(.011,.072)
    x=a+gap+rng.uniform(-.0017,.0021)
    box('Dutchman',(x,y-.0006,z0+d*.5),(rng.uniform(.005,.013),.002,d),'patchMortar',bevel=.0006)
 for z in (1.1818,2.051):
  for k in range(32):
   x=rng.uniform(-5.742,5.742);w=rng.uniform(.074,.243)
   slab(x,-9.1803,z-.0059,w,.0021,rng.uniform(.0045,.0136),'chalkFill','Lime brush',.00073)
 # A blackened water throat behind the lip of the projecting upper coping.
 run(-5.81,5.81,-9.231,-9.166,2.692,2.733,'caen04','Damp return')
 run(-5.81,5.81,-9.247,-9.166,2.711,2.724,'oxidePin','Drip shadow')
def flank_courses(s):
 # Recessed wall at the back of the lower stair. Bed joints do not cross
 # the turn, and the joints of the main platform remain uninterrupted.
 rng=Random(27+s)
 geo.group(WEST+('North' if s<0 else 'South')+' / Platform face')
 for y0,zbase,x0,x1,count,w in [(-5.239,1.973,5.818,13.866,4,1.512),(-1.447,.027,13.889,15.821,7,1.166)]:
  for i in range(count):
   z=zbase+(4.564-zbase)*i/count;top=zbase+(4.564-zbase)*(i+1)/count
   run(min(s*x0,s*x1),max(s*x0,s*x1),y0-.017,y0+.018,z,top,'chalkFill','Platform joint')
   low=x0
   while low<x1-.008:
    high=min(low+(w if low>x0 or i%2 else w*.676)*rng.uniform(.843,1.097),x1)
    if x1-high<.244:high=x1
    run(min(low*s,high*s)+.004,max(low*s,high*s)-.004,y0-.022-rng.uniform(0,.002),y0+.01,z+.004,top-.004,randmat(rng),'Back wall',.0029)
    low=high
 # A heavy, pitched cheek facing the side of the court.
 for i in range(4):
  z=.495+2.297*i/4
  slab(13.976*s,-6.48,z,.019,2.77,.57,'caen0'+str(i+1),'Cheek facing')
def build_returns():
 entry();field()
 for s in (-1,1):
  return_stair(s)
  for outer in (False,True):pier(s,outer)
  for x in (7.837,11.523):scraper(s*x)
  flank_courses(s)

def build():
 for k,n,eye,pt,lens,fs in [
 (1715,'Threshold · scraper',(-8.682,-11.455,.726),(-7.828,-10.193,.646),72,5.2),
 (1716,'Threshold · ashlar',(-4.182,-11.75,1.549),(.128,-9.151,2.152),51,8.4),
 (1717,'Threshold · passage',(-9.461,-12.863,1.492),(-9.448,-8.711,1.982),31,6.8),
 (1718,'Threshold · upper landing',(10.457,-6.203,3.497),(4.532,-5.846,3.768),25,7.6),
 (1719,'Threshold · worn edges',(11.026,-10.855,.913),(11.745,-9.258,1.34),37,5.2)]:
  camera(k,n,eye,pt,lens);CAMERAS[k].update(focus=dist(eye,pt),aperture=fs)
def apply_materials():
 from stonework import mineral
 from masonry import Surface
 import bpy
 for k in PALETTE:
  m=bpy.data.materials.get(k)
  if not m:continue
  if k.startswith('caen')or k=='limestoneMould':
   # The chips in the tooling and the discolouration are at different
   # frequencies. Neither depends on the camera, perspective or a decal.
   f=mineral(m,'dado_stone')
   col=f.bsdf.inputs['Base Color'].links[0].from_socket
   normal=f.bsdf.inputs['Normal'].links[0].from_socket
   uv=f.vector(f.p,(.42,.43,.472),-2816,-2582,'Bed orientation')
   seed=int(k[-1]) if k.startswith('caen') else 8
   uv=f.vector(uv,(seed*.481,seed*.259,seed*.163),-2554,-2593,'Index of block','ADD')
   erosion=f.tex('worn_cracked_plaster_Diffuse',uv,-2348,-2588,False,True)
   shell=f.tex('sandstone_cracks_Diffuse',uv,-2342,-3239,False,True)
   shade=f.map(erosion,.081,.291,.679,1.273,-1881,-2584,'Salt and grime')
   shades=f.map(shell,.305,.497,.63,1.247,-1881,-3267,'Softer beds')
   col=f.mix(.56,col,shade,484,-2076,'Open grain','MULTIPLY')
   col=f.mix(.408,col,shades,702,-2291,'Spots','MULTIPLY')
   g=f.vector(f.p,(1.04,1.04,.187),-2623,-3821,'Rain streaks')
   runoff=f.noise(g,14.316,4.5,-2326,-3826,'Suspended traces',.677)
   wet=f.map(runoff,.158,.487,.413,0.,-2055,-3822,'Rain wash',True)
   col=f.mix(wet,col,(.351,.292,.244,1),971,-2512,'Minerals and dust','MULTIPLY')
   n=f.bump(shade,.273,.0017,628,-3014,'Crystal relief',normal)
   f.set(Base_Color=col,Normal=n)
  elif k=='chalkFill':
   f=Surface(m)
   tooth=f.noise(f.p,72.,4.612,-1081,1153,'Washed joints')
   p=f.mix(tooth,f.c,(.371,.303,.255,1),-271,873,'Lime')
   f.set(Base_Color=p,Roughness=.85,Normal=f.bump(tooth,.213,.0029,91,-371,'Sand'))
  elif k in ('ironBoot','ironHighlight','oxidePin'):
   f=Surface(m);cell=f.noise(f.p,19.2,4.319,-1326,1324,'Lost blacking')
   coverage=f.map(cell,.529,.79,.0,.75,-781,1288,'Oxide')
   paint=f.mix(coverage,f.c,(.117,.059,.031,1),-296,1101,'Rust bloom')
   tooth=f.noise(f.p,179.,3.2,-1223,-391,'Pits')
   f.set(Base_Color=paint,Normal=f.bump(tooth,.356,.0013,127,-218,'Minute rusting'),
    Roughness=.48 if k=='ironBoot' else .326,Metallic=.689,Coat_Weight=.177,Coat_Roughness=.121)
