"""Seven bays, six rolled iron uprights, brick lintels and the deep louvres.
Local u travels north, v into the building. Preserve the old exhibition linings.
"""
from lane15_parts import *
from lane15_front import poster,wayfinding,board,sandwich
from lane15_ground import bricks,fit,T
from shapely import Polygon
import random
H=8.746
A=-5.129;B=12.532
# OSM 27703085. Hold the museum entrance at the original street node.
p=Axis(*local(131.221,-11.617,0)[:2],pi/2-.01319)
BAYS=[A,-1.59,1.58,3.913,6.068,8.233,10.38,B]
COLS=[A,-1.852,1.823,3.828,6.028,8.211,10.378,B]
R=random.Random(524)
soil=['Stock','Stock2','Stock3','Smoked','ClayDark','Ash','Yellow','PatchBrick']
def group(n):g.group('176 Petrie Museum / '+n)
def bed(q,l,r,z,Z,v,full=True,bond=1):
 # Mortar is a continuous shallow bed behind the individual stock bricks.
 # Darker lower third and replacement units under two exposed sills.
 if r<=l+.019 or Z<=z+.006:return
 q.rect('London stock   /   bed',l,r,v+.026,v+.19,z,Z,'Lime')
 count=max(1,round((Z-z)/.077))
 for j in range(count):
  h=z+(Z-z)*j/count
  a=l;w=.117 if j%2==0 else .223
  while a+.017<r:
   b=min(a+w,r)
   tint=R.choices(soil,[21,13,18,14,10,8,4,2] if h<5.04 else [14,22,17,8,6,12,6,4])[0]
   if R.random()>.981:tint='DeepBrick'
   gap=.0077+.0011*R.random()
   bottom=h+.0041;top=h+(Z-z)/count-.0045
   if b-a>gap and top>bottom:
    d=v+R.uniform(-.004,.004)
    if full:q.rect('London stock',a+gap*.5,b-gap*.5,d,v+.079,bottom,top,tint)
    else:surface('London stock   /   slips',[q.p(u,d,k)for u,k in [(a+.004,bottom),(b-.004,bottom),(b-.004,top),(a+.004,top)]],tint)
   a=b;w=.221+R.uniform(-.004,.004) if bond or R.random()>.4 else .108
def window(q,l,r,z,Z,v,h=4,w=4,light='Sash',tint='SeaGlass',cill=True):
 mid=(l+r)/2;cz=(z+Z)/2
 q.rect('Light   /   back',l-.034,r+.034,v+.073,v+.118,z-.026,Z+.016,'Dark')
 q.rect('Light   /   glazing',l,r,v+.047,v+.052,z,Z,tint)
 for i in range(w+1):
  x=l+(r-l)*i/w
  s=.078 if i in(0,w)else .064 if i==w//2 else .027
  q.b('Mullion',x,v,cz,s,.087,Z-z+.059,light,.002)
 for i in range(h+1):
  t=z+(Z-z)*i/h
  s=.069 if i in(0,h)else .053 if i==h//2 else .026
  q.b('Transom',mid,v-.004,t,r-l+.043,.065,s,light,.002)
 if cill:
  q.b('Window   /   sill',mid,v-.101,z-.069,r-l+.288,.342,.116,'Cladding',.006)
  q.b('Drip',mid,v-.241,z-.133,r-l+.216,.046,.026,'Lime',.003)
def shutters(q,x,w,h,vent=True):
 q.rect('Service shutter',x-w*.5,x+w*.5,-.021,.122,.016,h,'Ink')
 half=w*.5
 for a in (-1,1):
  f=q.offset(x+a*w*.25,-.054)
  for b in (-1,1):
   f.b('Slotted IPE',b*(half*.5-.041),0,h*.5,.078,.093,h-.028,'BlueGate',.003)
  for z in ([.079,.853,1.115,1.824,h-.801,h-.098] if vent else [.081,h-.053]):
   f.b('Flush panels',0,0,z,half-.103,.089,.085,'DoorBlack',.003)
  if vent:
   for z in (.144,h-.743):
    f.b('Air gap',0,-.049,z+.305,half-.178,.009,.63,'Pitch')
    for j in range(11):
     g.box('Z   /   folded blade',f.p(0,-.067,z+.0552*j), (half-.188,.07,.034),m('Cool' if j%5==0 else'Letter'),rot=(.376,0,f.a))
     f.b('Air grille   /   shadow',0,-.086,z+.0552*j-.021,half-.182,.035,.021,'DoorBlack')
  f.b('Kickplate',0,-.041,.103,half-.049,.023,.041,'Lead')
  f.b('Anchor bolt',-a*(half*.5-.157),-.063,1.001,.119,.043,.038,'Gun',.003)
  for j in (.42,1.298,h-.38):
   f.rod('Pin hinge',(a*half*.492,-.04,j-.054),(a*half*.492,-.04,j+.054),.016,'Gun',7)
  if not vent:
   f.b('Safety sticker',0,-.058,1.497,.175,.011,.192,'Paper')
   f.b('Safety sticker   /   blue',0,-.066,1.492,.118,.01,.12,'Traffic')
   f.b('Safety sticker   /   white',0,-.074,1.48,.061,.006,.019,'Paper')
def louvre(q,x,z,w,h):
 q.b('Louvre   /   black',x,-.019,z,w,.066,h,'Blackboard')
 for j in range(15):
  g.box('Louvre   /   pale edges',q.p(x,-.089,z+h*(j/15-.471)),(w-.066,.09,h/27),m('Ledge'),rot=(.417,0,q.a))
 for side in (-1,1):q.b('Louvre   /   rib',x+side*(w*.5-.017),-.066,z,.045,.163,h+.014,'Ink')
 q.b('Louvre   /   foot',x,-.076,z-h*.5,w,.179,.064,'Gun')
def frame():
 group('01   /   Rolled iron')
 for i,x in enumerate(COLS):
  if i==1 or i in (4,5):continue
  f=p.offset(x,-.168)
  f.b('Rolled iron   /   web',0,.106,2.053,.085,.306,4.092,'BlueGate')
  f.b('Rolled iron   /   flange',0,0,2.026,.204,.046,4.057,'Ink')
  for z,w,h in [(.192,.241,.376),(3.332,.252,.089),(3.829,.283,.063),(3.938,.329,.122),(4.046,.387,.091)]:
   f.b('Plate',0,0,z,w,.214,h,'Lead',.004)
   for side in (-1,1):f.rod('Bolt',(side*w*.36,-.104,z),(side*w*.36,-.128,z),.014,'Ledge',7)
  for side in (-1,1):
   f.b('Cap end',side*.085,-.036,3.652,.023,.148,.186,'Pillar')
   for z in (.084,.309,1.551,2.883,3.598):f.rod('Rivet',(side*.067,-.011,z),(side*.067,-.037,z),.013,'Gun',7)
 for z,d,h,t in [(4.314,.192,.534,'Lead'),(4.292,.213,.415,'Ink'),(4.576,.417,.076,'Pillar'),(4.052,.431,.073,'Pillar'),(4.602,.439,.019,'Grit')]:
  p.b('Spanning girder',(A+B)/2,-.125,z,B-A+.258,d,h,t,.004)
 for i,x in enumerate([A+.039,1.829,3.832,8.216,10.378,B-.016]):
  f=p.offset(x,-.244)
  f.b('Gusset',0,0,4.311,.162,.04,.458,'Satin')
  for side in (-1,1):
   for j in range(3):f.rod('Hot rivet',(side*.044,-.019,4.163+j*.134),(side*.044,-.045,4.163+j*.134),.018,'Lead',8)
 for x in (2.226,11.906):
  p.b('Bulkhead   /   base',x,-.338,4.144,.214,.191,.248,'Ink',.009)
  p.b('Bulkhead   /   frosted',x,-.438,4.148,.155,.044,.172,'Frost',.007)
  p.b('Bulkhead   /   cowl',x,-.42,4.254,.216,.191,.04,'Grate',.003)
 p.pipe('Eaves   /   half round',[(A-.023,-.304,4.71),(-.115,-.304,4.69),(6.111,-.304,4.671),(B+.07,-.304,4.651)],.077,'Gun',12)
 for u in (A-.056,1.756,B-.038):
  p.pipe('Downpipe',[(u,-.27,4.749),(u,-.273,4.617),(u,-.174,4.429),(u,-.167,.387),(u,-.23,.21)],.062,'Coal')
  for z in (.471,1.821,3.54):
   p.b('Holderbat',u,-.107,z,.189,.247,.039,'Gun',.004)
def front():
 R.seed(73)
 group('02   /   Shutters and fanlights')
 # Structural wall is continuous below the galleries, except at the
 # public portal. The rooms above keep their original floor and partitions.
 p.rect('Lower envelope',A,-.918,.115,.59,-.12,4.652,'Side')
 p.rect('Lower envelope',.918,B,.115,.59,-.12,4.652,'Side')
 p.rect('Entrance head',-.918,.918,.042,.452,2.858,4.652,'Body')
 for l,r in [(A,A+.246),(-2.249,-.864),(.864,1.871)]:
  bed(p,l,r,0.,4.044,.006,False)
 bed(p,-.889,.889,2.865,4.054,.005,False)
 p.b('Pressed hood',0,-.134,3.633,3.622,.23,.157,'Lead',.006)
 p.b('Brick head',0,-.015,3.374,3.642,.196,.339,'Stock3')
 # The third bay has a narrow service door under its fanlight.
 bed(p,1.91,3.784,.014,2.831,.012,True,0)
 window(p,2.161,3.524,2.844,3.897,-.021,3,4,'Lead','Smoke',False)
 p.b('Service door',2.98,-.034,1.151,.92,.128,2.279,'BlueGate',.005)
 for j in range(11):p.b('Intake',2.978,-.113,.159+.065*j,.656,.047,.034,'Ledge',.002)
 p.b('Service   /   plate',3.344,-.127,1.05,.117,.031,.171,'Gun',.003)
 poster(p.offset(0,-.104),2.98,1.627,.411,.582,0)
 bed(p,6.009,8.203,.012,3.209,.008,True)
 for x in (4.915,9.297):
  shutters(p,x,2.044,3.036)
  louvre(p,x,3.512,1.637,.916)
 louvre(p,7.112,3.547,1.755,.86)
 for i in range(2):
  poster(p.offset(0,-.121),4.441+i*.945,1.544,.459,.545,3-i)
 shutters(p,11.454,1.973,3.018,False)
 window(p,10.512,12.391,3.037,3.966,-.06,3,4,'Lead','Deco',False)
 q=p.offset(7.12,-.071)
 q.b('Assembly   /   white',0,0,2.179,.907,.053,1.284,'Paper')
 q.b('Assembly   /   green',0,-.032,2.179,.863,.018,1.241,'Green')
 for i,t in enumerate(['Assembly','Point','Anatomy Yard']):
  q.label(t,0,-.043,2.483-.137*i,.109,'Paper',limit=.734)
 q.pipe('Arrow',[(-.042,-.049,1.967),(.232,-.049,1.967),(.133,-.049,2.052)],.013,'White',7)
 q.rod('Arrow',(.225,-.049,1.967),(.134,-.049,1.889),.013,'White',7)
 q.label('UCL',-.202,-.042,1.675,.102)
 for x in (6.403,7.783):
  p.b('Air brick',x,-.024,.279,.298,.069,.157,'ClayDark')
  for i in range(6):
   for j in range(2):p.b('Vent',x+(i-2.5)*.041,-.061,.244+.068*j,.021,.015,.052,'Dark')
 frame()
 upper()
def upper():
 group('03   /   Seven sashes')
 p.rect('Upper backing',A,B,.261,.494,4.61,8.539,'Side')
 for j,(l,r)in enumerate(zip(BAYS,BAYS[1:])):
  # A pair of slightly deeper piers at the end near the shop.
  mid=(l+r)*.5
  w=min(1.683,r-l-.633)
  bed(p,l,r,4.608,5.286,.059,False)
  bed(p,l,r,7.58,8.64,.061,False)
  bed(p,l,mid-w/2,5.286,7.58,.058,False)
  bed(p,mid+w/2,r,5.286,7.58,.058,False)
  window(p,mid-w/2+.042,mid+w/2-.042,5.347,7.252,.179,4,4,'Sash',['SeaGlass','Deco','SeaGlass','OchreGlass','Deco','Smoke','SeaGlass'][j])
  p.b('Deep reveal',mid,.148,7.379,w,.262,.179,'Ash')
  p.b('Lintel',mid,.022,7.508,w+.107,.283,.183,'Cladding',.004)
  for s in (-1,1):p.b('Canted reveal',mid+s*(w/2-.021),.188,6.397,.072,.18,2.187,'Stock')
  p.b('Sill fillet',mid,.009,5.214,w+.188,.164,.048,'Silt')
  for i in range(int(w/.119)):
   p.b('Soldier',mid-w*.5+.01+.119*i,.031,8.306,.112,.108,.236,R.choice(soil))
  p.b('Cornice   /   roll',mid,.015,8.448,r-l,.179,.046,'Stock2')
  p.b('Cornice   /   course',mid,.018,8.173,r-l,.16,.075,'Smoked')
  if j in(2,5):p.b('Ventilator',mid,.077,7.083,w-.123,.068,.31,'Letter',.002)
 for i,x in enumerate(BAYS):
  r=.136 if i in (0,7) else .169
  bed(p,x-r,x+r,4.569,8.696,-.117,True)
  p.b('Pier cap',x,-.031,8.677,r*2+.061,.211,.117,'Cladding')
 p.b('Parapet',3.683,.094,H,17.987,.489,.097,'Coping',.005)

def flag():
 group('04   /   Projecting flag')
 # Back-to-back printing on a bowed textile plane and two return brackets.
 x=A-.08
 for z in (4.788,7.931):
  p.b('Banner   /   plate',x,-.234,z,.161,.095,.371,'Ink',.004)
  p.b('Banner   /   cantilever',x,-1.066,z,.064,1.893,.073,'Ink',.007)
  p.rod('Banner   /   brace',(x,-.196,z+.217),(x,-.85,z),.021,'Lead')
  p.b('Banner   /   hem',x,-1.178,z,.078,1.762,.063,'Ink',.004)
 for sign in (-1,1):
  q=p.offset(x+sign*.014,-1.173,sign*pi/2)
  # A rigid printed centre and slight wind curl near the lower edge.
  q.b('Petrie   /   banner',0,.006,6.36,1.609,.012,3.072,'Orange')
  q.b('Petrie   /   header',0,-.003,7.675,1.609,.012,.429,'Deep')
  q.b('Petrie   /   stripe',0,-.004,7.474,1.585,.005,.018,'Cotton')
  q.label('UCL',.502,-.016,7.577,.211,'White',-.077,.002,.431)
  q.label('PETRIE',-.713,-.016,7.011,.389,'Paper',.018,.003,1.439,False,-1)
  for z in (6.912,5.872,5.262):q.b('Banner   /   rule',-.045,-.018,z,1.348,.006,.021,'Paper')
  for i,t in enumerate(('Museum of','Egyptian','Archaeology')):
   q.label(t,-.687,-.018,6.627-.301*i,.212,'Paper',.002,.003,1.399,False,-1)
  for i,t in enumerate(('open to','the public')):
   q.label(t,-.69,-.018,5.625-.267*i,.221,'Night',.008,.003,1.368,False,-1)
  # A small profile drawn with actual segments rather than a raster decal.
  q.pipe('Profile',[(u,-.021,v)for u,v in [(-.585,4.919),(-.591,5.117),(-.506,5.171),(-.32,5.164),(-.282,5.091),(-.18,5.026),(-.258,5.01),(-.254,4.95),(-.344,4.933),(-.339,4.871)]],.013,'Pitch',6)
  q.pipe('Eye',[(-.414,-.022,5.073),(-.356,-.022,5.098),(-.302,-.022,5.077)],.009,'Pitch',5)
def shop():
 group('05   /   Street Slice')
 q=p.offset(-3.548,0)
 q.b('Shop   /   backing',0,.043,1.991,2.512,.119,3.963,'Smoke')
 for i in range(4):
  q.b('Shop   /   mullion',-1.203+.802*i,-.046,1.906,.047,.216,3.762,'Gun',.004)
 for z in (.127,.689,2.373,3.503):q.b('Shop   /   transom',0,-.046,z,2.463,.182,.047,'Gun',.002)
 q.b('Slice   /   fascia',0,-.137,2.973,2.496,.18,1.182,'Red',.008)
 for i,t in enumerate(['Street','Slice']):q.label(t,-1.063,-.233,3.033-.474*i,.511,'White',-.026,.003,1.486,True,-1)
 q.pipe('Slice   /   graphic',[(.56,-.24,2.481),(.437,-.24,3.192),(.602,-.24,3.372),(.858,-.24,3.413),(1.081,-.24,3.335),(.591,-.24,2.478)],.016,'Paper',7)
 for u,z in ((.662,3.186),(.789,3.225),(.641,2.972)):
  q.rod('Slice   /   dot',(u,-.225,z),(u,-.246,z),.045,'Paper',12)
 for side in (-1,1):
  x=side*.804
  q.b('Menu',x,-.163,1.463,.734,.083,1.633,'Paper')
  q.label('PIZZA',x,-.209,2.041,.198,'Plum',limit=.62)
  q.label('BY THE SLICE',x,-.208,1.924,.068,'Ink',limit=.61)
  for i in range(4):
   a,b=x-.145+.29*(i%2),1.694-(i//2)*.408
   q.rod('Pizza   /   rim',(a,-.196,b),(a,-.214,b),.106,'Goldfoil',18)
   q.rod('Pizza   /   base',(a,-.204,b),(a,-.219,b),.085,'Tangerine',18)
   for j in range(3):q.rod('Pizza   /   topping',(a+.048*cos(2.094*j),-.213,b+.048*sin(2.094*j)),(a+.048*cos(2.094*j),-.228,b+.048*sin(2.094*j)),.021,'Signal',7)
   q.b('Pizza   /   order',a,-.21,b-.149,.201,.008,.017,'Plum')
  for j in range(3):q.b('Shop   /   menu',x,-.209,.793+.057*j,.614-j*.031,.008,.013,'Plum')
 q.b('Door   /   rail',-.225,-.089,1.065,.037,.12,.496,'Brushed',.005)
def entry():
 group('06   /   Museum stair')
 # Two 0.69 m leaves in the push direction. Both drawn open for exploration.
 # The archive staircase begins at z=.080. The 1.30 m sloping strip connects
 # the newly shifted body path from either side of the front cheek.
 for side in (-1,1):
  q=p.offset(side*.777,-.016)
  q.b('Petrie   /   doorframe',0,0,1.484,.138,.183,2.812,'BlueGate',.005)
  q.b('Petrie   /   stop',side*.049,-.088,1.493,.077,.048,2.807,'Blackboard',.004)
  # Short return connects the 13 mm alignment difference in the old lining.
  q.b('Petrie   /   lining',side*.083,.253,1.43,.11,.507,2.746,'Cream')
  # Swing both leaves towards +v. Their handles and brass closers are real.
  leaf=Axis(*p.p(.715*side,.369,0)[:2],p.a+pi/2*side)
  for j in (-1,1):
   leaf.b('Oak   /   stile',j*.305,0,1.206,.083,.052,2.217,'BlueGate',.004)
  for z,h in [(.418,.637),(.859,.184),(2.238,.126)]:
   leaf.b('Oak   /   rail',0,0,z,.551,.05,h,'BlueGate',.004)
  leaf.b('Frosted light',0,0,1.562,.538,.018,1.352,'Door')
  for z in (.31,1.726,2.11):
   leaf.rod('Pintle',(-side*.327,-.029,z-.062),(-side*.327,-.029,z+.062),.024,'Gilt',9)
  leaf.rod('Brass   /   knob',(side*.245,0,1.059),(side*.245,-.109,1.059),.031,'Bronze',9)
  ball('Knob',*leaf.p(side*.245,-.111,1.059),(.049,.049,.049),'Gilt')
 window(p,-.677,.677,2.342,2.788,-.013,1,3,'BlueGate','Deco',False)
 p.b('Overlight',0,-.089,2.321,1.49,.194,.095,'BlueGate',.004)
 p.b('Entrance   /   head',0,-.091,2.875,1.719,.165,.172,'BlueGate',.006)
 p.b('Door   /   title',0,-.115,2.871,1.686,.146,.137,'Ink')
 p.label('PETRIE MUSEUM',0,-.194,2.839,.092,'Paper',.081,.002,1.395)
 p.b('Reveal   /   soffit',0,.234,2.796,1.718,.514,.131,'Sash')
 p.b('Wall light',1.249,-.077,2.367,.161,.18,.382,'Cowl',.01)
 p.b('Wall light   /   face',1.249,-.173,2.34,.134,.032,.316,'Frost',.008)
 # Intercom button is 1.25 m above the landing.
 p.b('Intercom',1.123,-.054,1.339,.186,.116,.297,'Lead',.005)
 for k in range(4):p.b('Intercom   /   perforation',1.123,-.115,1.4+k*.016,.102,.01,.006,'Satin')
 p.rod('Intercom   /   key',(1.123,-.116,1.329),(1.123,-.142,1.329),.023,'Nickel',12)
 p.b('Intercom   /   embossing',1.123,-.114,1.239,.146,.008,.029,'Paper')
 wayfinding(p.offset(-1.365,-.08),0,1.754,.669,.762,[('UCL',.201,.115),('Petrie Museum',-.017,.079),('First floor',-.194,.076)],'Night','Safety')
 board(p.offset(-1.391,-.021),0,1.021,.621,.635,3)
 for j in range(2):
  # Damaged varnish at the nosing of the first step on each flight.
  x=131.221
  for i in (0,9):
   ya=-12.82-j*3.523-.271*(i+.5)
   v=local(x,ya,.08+1.62*j+.162*(i+1))
   cube('Stair   /   contrast',v[0]+.102,v[1],v[2]+.006,.063,1.659,.006,'Safety',.001)
  f=Axis(*local(x,-13.048-3.523*j,0)[:2],pi/2)
  for s in (-1,1):
   for i in range(10):
    f.b('String   /   paint',.805*s,.271*i-.096,.308+i*.162+j*1.62,.043,.281,.223,'BlueGate')
   f.b('Frame',s*.805,.833,2.529+j*1.62,.03,.588,.453,'Lead')
   f.b('Paper',s*.787,.833,2.529+j*1.62,.01,.547,.423,'Paper')
   for k in range(4):f.b('Caption',s*.78,.833,2.399+k*.036+j*1.62,.009,.442-.021*k,.009,'Silt')
   f.b('Print',s*.78,.855,2.616+j*1.62,.01,.31,.123,'OchreGlass')
 landing()
def landing():
 q=p.offset(.021,-1.503)
 q.b('Petrie   /   low wall',0,0,.388,2.713,.341,.541,'Base',.009)
 q.b('Petrie   /   foot',0,0,.118,2.576,.233,.217,'Grit',.004)
 q.b('Petrie   /   cap',0,0,.653,2.726,.35,.061,'Plaque',.005)
 q.pipe('Petrie   /   rail',[(-1.102,0,.679),(-1.102,0,.913),(-1.061,0,.954),(-.997,0,.97),(.997,0,.97),(1.061,0,.954),(1.102,0,.913),(1.102,0,.679)],.028,'Brushed',9)
 q.rod('Rail   /   centre',(0,0,.676),(0,0,.964),.025,'Brushed',9)
 p.b('Door   /   sill',0,-.439,.053,2.752,1.774,.047,'Screed')
 # Paviors laid across the double-leaf opening.
 for j in range(13):
  for i in range(10):
   p.b('Petrie   /   blue paver',(i-4.5)*.179,-.066-.101*j,.078,.173,.095,.008,R.choice(('London','Setts','Blue','London','Grey')))
 for s in (-1,1):
  a=1.376*s;b=3.194*s
  v=[p.p(u,y,z)for z1 in (False,True)for y in (-1.329,.084)for u,z in ((a,.0765 if z1 else .003),(b,.0225 if z1 else .003))]
  g.mesh('Ramp   /   aggregate',v,[(1,0,2,3),(0,1,5,4),(0,4,6,2),(3,2,6,7),(3,7,5,1),(4,5,7,6)]if s>0 else
       [(3,2,0,1),(4,5,1,0),(2,6,4,0),(7,6,2,3),(1,5,7,3),(6,7,5,4)],m('Board'))
 p.b('Petrie   /   channel',0,-1.767,.022,7.233,.113,.009,'Pitch')
 for j in range(180):p.b('Petrie   /   comb',(j-89.5)*.04,-1.767,.027,.023,.107,.006,'Gun')
 sandwich(p.offset(-3.446,-2.181,.39),'PETRIE',1)
def build():
 front()
 shop()
 flag()
 entry()
