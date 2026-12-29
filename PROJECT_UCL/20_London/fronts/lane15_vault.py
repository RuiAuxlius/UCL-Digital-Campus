"""The rear of the Medical Sciences range and the ramp down from Malet Place.
Existing vault retained. A local section is drawn with its face toward -Y,
using the four uneven pairs of windows derived in vault_fit, and returning
into Anatomy Yard. All distances are in metres.
"""
from lane15_parts import *
import json
fit=json.loads((F/'vault_fit.json').read_text())
q=Axis(*local(109.106,-6.59,0)[:2])
def remove(a,b,c,d,h,H,keys):
 return dict(objects=keys,box=(*local(b,c,h),*local(a,d,H)))
HIDE=['Enamel plaque • msCard','Gas lantern • brass','Signwriting.279','Signwriting.280',
      'Arch voussoirs • stockFins.002','Head • stockArlesey','Sill • stoneWindow.003',
      'Coping • stoneWindow']+['Eng · MS • service light'+('.%03d'%j if j else '')for j in range(18)]
CUTS=[remove(108.84,109.89,-10.072,-3.1,-.03,16.844,
 ['Bed course • stoneWindow','Glazing • windowGrey.005','Sash • sash.006','Branch pipe • ironInk',
  'Hopper • iron.003','Hopper lip • lead','Bracket • iron.001','Diffuser • opalWarm.005','Arch moulding • stoneWindow']),
 remove(109.,113.,-9.,-4.,-.1,1.,['Ramp cheek • stockLemon'])]
L=-20.991;U=4.721
def group(name):grp('Medical Sciences   /   '+name)
swatches('brickUnit',Clay1='aa8f5c',Clay2='ad9269',Clay3='98784c',Clay4='96815e',Clay5='b69667',
    Clay6='846849',Clay7='706250',Clay8='856945',Soot1='604c39',Soot2='524437',Soot3='473c33',Soot4='625344',
    GreenBrick='514f36',PaleBrick='c0ac86',Clay9='7e765f',DarkMortar='695c4b')
swatches('concrete',Pointing='aa9b7d',Reveal='908360',Limewash='afa587',CreamDrip='c7bfa9')
swatches('paint',SilverFilm='afbfbe',Vellum='b8c4bf',CloudGlass='929e9b',Midday='aebbb9',CoolFilm='98a6a7',
         BlueBox='275f91',PaleBin='a9b5ad',BlueBoxTop='1f79ac',RustBox='b76632',ZincWhite='bbbcb2')
swatches('window',Campus1='758387',Campus2='707a80',Campus3='53626b',Campus4='494c4e',Campus5='96968b')
R=random.Random(819)
def wetting(u,h):
 # Dark plinth and long streaks below the hoppers and old flaunchings.
 t=max(.0,1-h*.21)*.79
 for a,z,s in [(-2.59,14.95,.12),(-2.79,5.43,.18),(2.768,7.91,.22),
                (1.919,12.061,.159),(1.96,2.946,.5),(-7.5,13.7,.152),
                (-12.971,15.03,.146),(-19.051,14.981,.264)]:
  if h<z and abs(u-a)<1.2:t+=.52*math.exp(-abs(u-a)/s)
 if h<5.6 and abs(u)<2.644:t+=.322-abs(u)*.056
 if 15.181<h<16.47 and abs(u)<2.443:t+=.58
 return min(1.,t)
def hue(u,h):
 w=wetting(u,h)
 if w>.66 and R.random()<.72:return R.choice(['Soot1','Soot2','Soot3','Soot4','Smoked','Clay8','GreenBrick'if h<1.14 else 'Clay7'])
 if R.random()<.052:return R.choice(['PaleBrick','Clay6','Clay8','Ash','Clay9'])
 if R.random()<w:return R.choice(['Clay6','Clay7','Clay8','Clay9','ClayDark','Soot4'])
 return R.choice(['Clay1','Clay1','Clay2','Clay3','Clay4','Clay4','Clay5','Clay1','Clay5','Yellow'])
def windows():
 # New light widths are snapped to the surviving masonry returns.
 for i,(a,b,h,H) in enumerate(fit['openings']):
  if i<8:
   a,b=((-1.516,-.316),(.342,1.53))[i%2];h,H=[(3.364,4.367),(6.382,8.307),(10.186,11.653),(12.774,14.626)][i//2]
  elif i in (15,17):a,b=3.019,4.553
  elif i==9:a,b=-5.044,-3.629
  yield i,a,b,h,H
 for i,x in enumerate([-18.66,-14.93,-11.196,-7.47]):
  for j,z in enumerate((4.361,8.94,12.923)):
   yield 21+i*3+j,x-.877,x+.877,z,z+(2.442 if j==2 else 2.598)
  if i!=3:yield 33+i,x-.673,x+.673,1.799,2.702
def reveal(i,a,b,h,H):
 w=b-a;c=(a+b)/2
 # The glazing is inset. Returns terminate inside the original masonry.
 q.rect('Window void',a-.041,b+.041,.139,.286,h-.061,H+.069,'Dark')
 for s in (-1,1):
  u=c+s*w*.5
  q.b('Box sash   /   reveal',u,.085,(h+H)/2,.061,.184,H-h+.161,'Reveal')
 q.b('Lintel   /   inner',c,.084,H+.049,w+.084,.206,.11,'Reveal')
 q.b('Stone sill',c,.022,h-.064,w+.185,.306,.112,'CreamDrip',.005)
 q.b('Sill   /   water check',c,-.111,h-.132,w+.116,.021,.025,'Silt')
 # Shallow brick soldier heads with dark steel soffits.
 n=round((w+.186)/.107)
 if H<16.2:
  q.b('Brick head',c,.024,H+.113,w+.219,.061,.209,'DarkMortar')
  for j in range(n):
   q.b('Gauged brick',c+(j+.5-n/2)*(w+.191)/n,-.006,H+.115,(w+.191)/n-.007,.066,.202,hue(c,H))
  q.b('Iron head',c,-.009,H-.004,w+.198,.067,.027,'Gun')
 for s in (-1,1):
  q.b('Mastic',c+s*(w/2-.022),.02,(h+H)/2,.021,.031,H-h,'Silt')
  q.b('Painted stile',c+s*(w/2-.052),.074,(h+H)/2,.071,.123,H-h,'Sash',.004)
 for z in (h+.034,H-.039):q.b('Frame',c,.063,z,w-.041,.115,.074,'Sash',.004)
 if i==8:
  q.b('Mechanical opening',c,.103,5.,w-.097,.056,H-h,'Lead')
  for j in range(27):
   z=h+.117+.1181*j
   q.b('Hill louvre',c,.032,z,w-.154,.082,.074,'Putty')
   q.b('Louvre leading edge',c,-.006,z+.039,w-.166,.051,.017,'Sash',.002)
  for x in [a+.049,c,b-.049]:q.b('Vent mullion',x,.004,h+.914,.092,.116,1.778,'Sash')
  q.b('Plant door   /   white blank',c+.311,.011,h+.688,.504,.052,1.167,'Putty')
  return
 nx=1 if w<.8 else 2
 if H-h>2.21:splits=(.239,.46,.738) if i==9 else (.333,.693)
 elif i in (0,1,12,16,17)or H-h<1.11:splits=()
 else:splits=(.586,)if i<4 else(.656,)
 if nx>1:q.b('Centre stile',c,.045,.5*(h+H),.072,.106,H-h-.033,'Sash',.002)
 for t in splits:q.b('Meeting rail',c,.052,h+t*(H-h),w-.097,.118,.068,'Putty',.003)
 levels=[h]+[h+t*(H-h)for t in splits]+[H]
 tone=['Campus3','Campus4','Campus2','Campus1','Campus5','Campus2'][(i+R.randrange(2))%6]
 for j in range(nx):
  for k,(z,Z)in enumerate(zip(levels,levels[1:])):
   x=a+(j+.5)*w/nx
   col=R.choice(['Campus4','Dark'])if i in(0,1,12)else R.choice([tone,tone,tone,'Deco','SeaGlass'])
   q.b('Sky in glass',x,.107,(z+Z)/2,w/nx-.057,.021,Z-z-.04,col)
   if i in (2,3,4,5,9,15):
    if (i,k,j) not in ((2,0,1),(3,0,0),(9,3,1),(15,0,1)):
     q.b('Opaline backing',x,.085,(z+Z)/2,w/nx-.059,.006,Z-z-.054,
         ['Vellum','CloudGlass','Midday','CoolFilm','SilverFilm'][(j+2*k+i)%5])
     q.b('Outer light',x,.059,(z+Z)/2,w/nx-.077,.005,Z-z-.062,'Crystal')
     if i in (2,3,9):q.b('Broken reflection',x+.011,.077,(z+Z)/2+.061,.019,.006,(Z-z)*.447,'CloudGlass')
   if (i+j)%8==0 and k==0:
    for n in range(6):q.b('Venetian blind',x,.088,Z-.065-n*.048,w/nx-.097,.015,.014,'Pillar')
 for s in (-1,1):q.b('Slot vent',c+s*w*.248,.003,H-.045,w*.314,.022,.012,'Ledge')
def masonry():
 # Stretchers alternate with headers. Only the upper field beyond human
 # reach uses a single outer face per unit, backed by a solid wall.
 group('01   •   London stocks')
 windows0=list(windows())
 H=16.547; z0=-.529
 course=(H-z0)/225
 # A continuous arch above the inclined path is formed separately below.
 for k in range(225):
  z=z0+k*course;Z=z+course; h=(z+Z)*.5
  cuts=[(a,b)for i,a,b,l,t in windows0 if l-.039<h<t+.029]
  if z<2.846:
   inner=2.222*math.sqrt(max(0.,1-(max(0.,z-.782)/2.091)**2))
   cuts.append((-inner,inner))
  bounds=[];at=L
  for a,b in sorted(cuts):
   if a>at+.022:bounds.append((at,a))
   at=max(at,b)
  if at<U-.023:bounds.append((at,U))
  for a,b in bounds:
   q.rect('Lime mortar',a,b,.032,.342,z-.0002,Z+.0002,'Pointing' if h>5.4 else 'DarkMortar')
   u=a
   while u+.022<b:
    w=.110 if k%4==0 or (u==a and k%2) else .221
    v=min(b,u+w+R.uniform(-.002,.002))
    if 0<b-v<.064:v=b
    x=(u+v)/2; c=hue(x,h); d=R.uniform(-.0034,.0034)
    if h<3.881 and x>-7.11:
     q.rect('Stock in lime',u+.0038,v-.0038,d,.066,z+.004,Z-.004,c)
    else:surface('Brickwork   /   upper face',[q.p(s,d,t)for s,t in
     [(u+.0039,z+.004),(v-.0039,z+.004),(v-.0039,Z-.004),(u+.0039,Z-.004)]],c)
    u=v
 group('02   •   Painted steel lights')
 for row in windows0:reveal(*row)
 for z,w,t,c in [(15.037,.121,.15,'Limewash'),(16.459,.124,.119,'Cladding'),(16.555,.065,.251,'Coping')]:
  for j in range(18):
   q.b('Course',L+(j+.5)*(U-L)/18,-.026,z,(U-L)/18-.008,t,w,c,.005)
 for x in (-4.5,.0,4.5):
  q.b('Access rail   /   foot',x,-.014,16.661,.144,.18,.219,'Lead')
 for z in (16.764,17.137,17.49):q.rod('Fall protection',(L,.063,z),(U,.063,z),.019,'Gun',10)
 for j in range(17):
  x=L+(U-L)*j/16
  q.rod('Stanchion',(x,.069,16.52),(x,.069,17.516),.021,'Lead')


def extruded(name,pts,v,V,tone,f=q):
 # polygon in u,z, in outward counterclockwise order
 if sum(x*b-y*a for (x,y),(a,b)in zip(pts,pts[1:]+pts[:1]))<0:pts=pts[::-1]
 n=len(pts);verts=[f.p(x,d,z)for d in (v,V)for x,z in pts]
 faces=[(j,j+n,n+(j+1)%n,(j+1)%n)for j in range(n)]
 faces.extend([tuple(range(n)),tuple(range(n*2-1,n-1,-1))])
 g.mesh(name,verts,faces,m(tone))
def arch():
 group('03   •   Radial brickwork')
 def arc(t,v):
  return ((1.854+.426*v)*cos(t),.773+(1.587+.577*v)*sin(t))
 def sector(a,b,u,v,d,D,tone):
  extruded('Segmental ring',[arc(a,u),arc(a,v),arc(b,v),arc(b,u)],d,D,tone)
 for i in range(79):
  a=i*pi/79;b=(i+1)*pi/79
  # Fully bed the three courses, including the outer arris. In the
  # opposite direction a gap here would let daylight through the soffit.
  sector(a,b,-.031,1.036,-.048,.522,'DarkMortar')
  # Exposed intrados at the mouth. The quarter-brick offsets at the
  # springing are seen from the pavement looking out along Malet Place.
  for j in range(3):
   u=max(0.,a-(pi/158 if j%2 and i else 0.))
   v=b-(pi/158 if j%2 and i<78 else 0.)
   sector(u+.0019,v-.0019,-.042+(i%3)*.002,.044,.059+j*.158,.210+j*.158,
          ['Soot1','Soot2','Soot3','DeepBrick','Soot4','GreenBrick','Clay7'][(i*19+i//3+j*3)%7])
  for j in (0,1,2):
   sector(a+.002,b-.002,j/3+.008,(j+1)/3-.009,R.uniform(-.074,-.054),.087,
          R.choice(['Soot2','GreenBrick','Soot3','Soot4','Clay7','DeepBrick','GreenBrick'if j==0 and i%13==0 else 'Soot3']))
 for s in (-1,1):
  q.b('Springing',s*2.063,.182,.184,.447,.444,1.347,'DarkMortar')
  for j in range(17):
   for u in range(2):
    q.b('Soot-blackened pier',s*(1.948+u*.21),.105,-.484+j*.074,.202,.366,.069,
           R.choice(['Soot1','Soot2','Soot3','GreenBrick','Soot4']))
  q.b('Impost',s*2.079,-.029,.791,.503,.181,.123,'Silt',.005)
 group('04   •   Former sign and central fitting')
 q.b('Shadow',0,-.023,2.998,2.453,.084,.068,'Pitch')
 for s in (-1,1):
  q.b('Tie',s*1.191,-.037,3.244,.043,.084,.53,'Ink')
  q.rod('Return brace',(s*1.178,-.062,3.002),(s*.684,-.046,3.412),.017,'Lead')
 q.b('Tablet',0,-.097,3.327,.42,.102,.53,'Ink',.005)
 q.b('Tablet   /   worn face',0,-.156,3.337,.352,.031,.414,'Clay7')
 for u in (-.153,.153):
  for z in (3.157,3.483):q.rod('Pin',(u,-.172,z),(u,-.192,z),.014,'Bronze')
 # The wayfinding is legible from the path, under the slab.
 q.b('Sign   /   opaque',0,-.544,5.047,1.716,.082,.329,'Coal',.004)
 q.label('South Quad',0,-.59,5.067,.12,'Paper')
 q.label('Main Quad    •    Gower Street',0,-.59,4.947,.071,'Putty')
 for x in (-.64,.64):q.b('Suspension',x,-.535,5.247,.015,.014,.096,'Lead')
 q.b('Bulkhead',0,-.181,4.683,.412,.267,.183,'Ink',.012)
 q.b('Bulkhead   /   glass',0,-.303,4.66,.347,.112,.103,'Frost',.005)
 for t in range(4):
  h=4.969+t*.083
  q.rod('Clipped conduit',(-2.726,-.048,h),(2.43,-.048,h),.021 if t==0 else .012,'Gun',8)
  for a in range(7):q.b('Conduit strap',-.016+a*.766-2.357,-.064,h,.029,.063,.058,'Lead')
def balcony():
 group('05   •   Iron escape balcony')
 q.b('Ledger',.046,-.336,5.368,5.349,.951,.165,'Lead',.008)
 q.b('Angle',.044,-.811,5.467,5.408,.072,.107,'Ink')
 q.b('Grating',.044,-.393,5.472,5.324,.734,.051,'Grate')
 for i in range(9):
  x=i*.657-2.578
  q.b('Cantilever',x,-.363,5.241,.081,.856,.117,'Pitch')
  q.rod('Cantilever   /   knee',(x,-.032,4.971),(x,-.644,5.232),.024,'Lead')
 for x in (-2.554,-1.239,.06,1.371,2.689):
  q.b('Finial',x,-.792,5.968,.049,.061,1.065,'Coal')
  q.b('Base socket',x,-.785,5.557,.083,.081,.152,'Ledge')
  ball('Rail cap',*q.p(x,-.791,6.519),.036,'Lead',9,5)
 for z in (5.566,6.172,6.455):
  q.b('Rail',.066,-.788,z,5.326,.043,.036,'Ink')
  for x in (-2.562,2.695):q.b('Rail return',x,-.411,z,.036,.779,.042,'Lead')
 for j in range(42):
  x=-2.547+j*.127
  q.b('Baluster',x,-.789,6.005,.021,.026,.918,'Lead')
  if j%2==0:q.b('Bush',x,-.793,6.172,.047,.049,.087,'Gun')
 for j in range(6):
  for x in (-2.562,2.695):q.b('Baluster',x,-.142-j*.116,6.005,.02,.021,.907,'Ink')
def stack(x,h,n):
 f=q.offset(x,0)
 f.rod('Soil stack',(0,-.134,.127),(0,-.134,h),.071,'Ink',12)
 f.pipe('Swan neck',[(0,-.134,.387),(0,-.135,.238),(0,-.247,.109),(0,-.247,.021)],.073,'Ink',10)
 for i in range(n):
  z=.539+(h-.642)*i/n
  f.b('Wall tie',0,-.073,z,.326,.104,.042,'Lead')
  f.rod('Collar',(0,-.133,z-.07),(0,-.133,z+.05),.088,'Lead',12,.098)
  f.rod('Rim',(0,-.133,z+.041),(0,-.133,z+.077),.106,'Gun',12)
  for s in (-1,1):f.rod('Bolt',(.128*s,-.106,z),(.128*s,-.141,z),.018,'Patina',8)
def hopper(x,h,s,w):
 q.b('Lead hopper',x,-.144,h,w,.315,.216,'Coal',.009)
 q.b('Lip   /   hopper',x,-.141,h+.091,w+.069,.344,.057,'Gun',.003)
 q.rod('Tapered chase',(x,-.145,h-.38),(x,-.145,h-.103),.078,'Pitch',12,.165)
 q.b('Offset',x+s*.32,-.106,h+.144,.638,.13,.106,'Lead')
 q.b('Moss',x,-.078,h-.422,.232,.114,.078,'GreenBrick')
def plumbing():
 group('06   •   Hoppers, returns and conductors')
 for x,h in [(-2.729,16.488),(2.811,7.89),(-12.971,16.29),(-19.958,14.93)]:
  stack(x,h,round(h/1.76));hopper(x,h,-1,.542)
 for s in range(3):
  u=-2.736-.143*s
  q.pipe('Stack   /   branch',[(u,-.09,6.028),(u,-.089,8.842),(u-.287,-.091,8.946),(u-.287,-.094,9.538)],.019,'Gun')
 q.pipe('Return',[(2.811,-.139,7.802),(2.78,-.138,7.984),(2.201,-.135,8.113),(2.115,-.133,8.253),(2.1,-.136,11.921)],.057,'Coal')
 hopper(2.121,12.01,-1,.425)
 for z in (8.427,9.641,11.16):q.b('Clip',2.114,-.133,z,.216,.149,.072,'Lead')
 for i in range(3):
  z=2.714+.161*i
  q.pipe('Offset',[(2.841,-.103,3.623+i*.151),(3.539,-.088,3.601+i*.151),(3.816,-.097,z),(4.729,-.098,z)],.048,'Lead')
 for x,z in ((-.022,12.114),(2.97,5.582),(-4.056,11.719),(-4.952,11.707),(-1.862,15.413)):
  q.b('Airbrick',x,-.021,z,.312,.136,.218,'Gun')
  for k in range(5):q.b('Vent   /   louvre',x,-.101,z+(k-2)*.042,.283,.024,.022,'Ink')
def ramp():
 group('07   •   Ramp cheek and balusters')
 for s in (-1,1):
  # u points to Malet Place. Top of pavement rises 0.548 m over 5.594 m.
  a=q.offset(s*2.015,0,-pi/2)
  height=lambda u:-.523+.548*(u+.229)/5.594
  z0=height(-.004)+.504;z1=height(4.473)+.504
  extruded('Low wall',[(-.121,-.585),(4.486,-.585),(4.486,z1),(-.121,z0)],-.133,.133,'DarkMortar',a)
  for j in range(12):
   for k in range(21):
    x=k*.213+.041
    z=-.501+j*.076
    if z>height(x)+.47:continue
    a.b('Brick cheek',x,0,z,.206,.281,.071,R.choice(['Smoked','Ash','GreenBrick','Soot4','Clay8']))
  for t in range(9):
   l=t*.498;r=l+.49
   extruded('Stone ramp coping',[(l,height(l)+.464),(r,height(r)+.464),
     (r,height(r)+.545),(l,height(l)+.545)],-.164,.164,'Silt',a)
  for i in range(33):
   x=.013+i*.139
   w=.051 if i%8==0 else .022
   a.b('Flat bar',x,0,height(x)+.926,w,w,.783,'Ink')
  for z in (.62,1.312):a.rod('Raking rail',(0,0,height(0)+z),(4.489,0,height(4.489)+z),.026,'Lead')
  a.b('Square post',4.47,.0,height(4.47)+.937,.067,.067,.94,'Lead')
  a.b('Cap',4.47,.0,height(4.47)+1.382,.085,.085,.047,'Ink',.008)
def pockets():
 from lane15_front import arched,bike
 group('10   •   Cycle rail and litter bin')
 class Ground(Axis):
  def p(self,u,v,z):return super().p(u,v,z-.0198)
 # Place the stand on the upper pavement, beyond the return of the ramp.
 a=Axis(*local(115.461,-3.636,0)[:2],-pi/2-.028)
 arched(a)
 for i,(dx,dy,tilt,finish) in enumerate([(-.116,-.222,.037,'Gun'),(.139,.217,pi-.103,'Plum')]):
  x,y,z=a.p(dx,dy,0)
  b=Ground(x,y,a.a+tilt)
  bike(b,finish)
  if i==1:
   b.b('Carrier',-.493,.011,.788,.437,.241,.021,'Ink',.005)
   for side in (-1,1):
    b.rod('Basket stay',(-.531,.06*side,.387),(-.683,.096*side,.782),.006,'Pewter')
    for z in (.815,.963,1.037):b.b('Basket rim',-.492,side*.136,z,.391,.012,.012,'Gun')
    for x in (-.681,-.302):
     b.b('Basket rim',x,0,1.037,.013,.269,.011,'Gun')
     b.rod('Basket stay',(x,side*.132,.787),(x,side*.132,1.04),.007,'Gun')
    for t in range(10):
     x=-.66+.038*t
     b.rod('Mesh',(x,.117*side,.797),(x,.136*side,1.036),.002,'Lead',4)
   b.b('Rear reflector',-.696,.012,.821,.012,.13,.041,'Signal')
 x,y,_=local(117.611,-3.355,0)
 loft('Bin   /   flutes',[(.234,.022),(.251,.064),(.229,.114),(.252,.8),(.269,.828),(.259,.874)],x,y,'Ink',24)
 for j in range(24):
  u=pi*j/12
  bar('Bin   /   bead',(x+.227*cos(u),y+.227*sin(u),.076),(x+.251*cos(u),y+.251*sin(u),.799),.006,'Gun',6)
 for s in (-1,1):cube('Bin pillar',x,y+s*.185,.94,.364,.133,.206,'Ink',.016)
 loft('Hood',[(.261,1.036),(.263,1.071),(.227,1.132),(.138,1.171),(.053,1.182)],x,y,'Ink',24)
 turn('Gilt band',x,y,.794,.807,.254,'Gold',24)
def build():
 R.seed(819);masonry();arch();balcony();plumbing();ramp();service();pockets()
def cameras():
 return [
 (2493,'Petrie flag to the arch',local(*fit['eye']),local(*fit['look']),fit['lens_mm']),
 (2494,'Medical Sciences return',local(125.633,-6.781,1.731),local(108.872,-6.949,6.012),21.28),
 (2495,'Under the balcony',local(115.652,-6.317,1.614),local(109.034,-6.739,3.111),20.553),
 (2496,'Along the rail',local(111.227,-6.119,1.356),local(126.624,-7.81,2.331),20.113)]

def service():
 group('08   •   Service corner')
 # Two wheeled bins in the recess to the west. No objects lie on the ramp.
 for i,(u,v,r,col,lid)in enumerate([(-4.841,-1.767,-.141,'BlueBox','BlueBoxTop'),(-3.463,-1.379,.199,'PaleBin','RustBox')]):
  a=q.offset(u,v,r)
  a.b('Chassis',0,0,.251,1.103,.81,.073,'Satin',.011)
  for s in (-1,1):
   for t in (-1,1):
    x=s*.437;y=t*.34
    a.rod('Castor',(x-.061,y,.131),(x+.061,y,.131),.101,'Coal',13)
    a.rod('Hub',(x-.074,y,.131),(x+.074,y,.131),.049,'Nickel',10)
    a.b('Swivel',x,y,.205,.078,.133,.072,'Gun')
  a.b('Shell',0,0,.73,1.183,.881,.964,col,.035)
  for s in (-1,1):
   a.b('Flank',s*.586,0,.887,.061,.939,.718,col,.014)
   a.pipe('Handle',[(s*.61,.08,.879),(s*.685,.08,.879),(s*.685,.329,.879),(s*.607,.329,.879)],.019,'Ring')
  for j in range(3):a.b('Flutes',0,-.447,.427+j*.057,1.085,.025,.022,col)
  a.b('Lid',0,0,1.244,1.287,1.018,.116,lid,.028)
  for j in range(9):a.b('Lid rib',(j-4)*.121,.037,1.299,.051,.797,.018,lid,.006)
  a.b('Lip',0,-.529,1.235,1.047,.064,.055,'Coal',.005)
  a.b('Stencil',0,-.448,.837,.551,.021,.239,'ZincWhite')
  a.label('UCL',.0,-.464,.862,.083,'Satin',limit=.255)
  a.label('Recycling' if i==0 else 'General waste',.0,-.464,.765,.047,'Satin',limit=.401)
 group('09   •   Stack and parapet')
 for j in (-1,1):
  u=3.162*j
  q.b('Parapet return',u,.431,16.73,.521,.657,.544,'Clay4')
  q.b('Parapet   /   cap',u,.411,17.029,.618,.713,.084,'Plaque')
  for s in (-1,1):turn('Clay pot',*q.p(u+s*.126,.438,0)[:2],17.066,17.319,.103,'Gun',10,.086)
 q.b('Cement panel',.128,.009,15.943,4.189,.151,.957,'Screed')
 for i in range(23):
  q.b('Roof slats',.128,.089,16.604+.026*i,3.936,.093,.018,'Pewter')
 for s in (-1,1):q.b('Supporting angle',.128+1.946*s,.059,16.927,.035,.159,.709,'Lead')
