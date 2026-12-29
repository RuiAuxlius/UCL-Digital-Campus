"""Rooflight, inclined way, projecting pipework and the covered edge of
Anatomy Yard. Rear openings are an interpretation constrained by the EA DSM.
"""
from petrie15_front import *
from lane15_ground import paving,lay,plate,box,union_all
def roof():
 group('07   /   Skylights and roof decks')
 # Original gallery ceiling peaks at +7.538. EA 1 m DSM has a parapet
 # of 8.5-9 m and ridges at 10-11 m. Provide a low deck under each shed.
 p.rect('Deck',A,B,.117,30.887,7.628,8.294,'Silt')
 p.rect('Asphalt',A+.033,B-.043,.158,30.802,8.273,8.339,'Tar')
 p.rect('Rear gable',A,B,30.573,30.928,-.076,8.576,'Side')
 p.rect('South blind wall',A,A+.421,.014,30.81,-.061,8.632,'Body')
 # Leave the gallery backing. Blank timbered shutters cover the service bays.
 p.rect('Floor',A,-.912,.123,30.73,2.865,3.108,'Silt')
 p.rect('Floor',.913,B,.123,30.73,2.877,3.097,'Silt')
 p.rect('Floor',-.929,.921,8.083,30.73,2.874,3.089,'Silt')
 p.rect('Return',B-.344,B,.001,30.949,-.074,8.695,'Side')
 p.rect('Coping',B-.431,B+.061,.049,30.99,8.689,8.788,'Cladding',.008)
 p.rect('Coping',A-.041,B+.041,30.547,31.,8.554,8.639,'Lime',.005)
 for j in range(12):
  p.b('Raised seam',A+(j+.5)*1.468,15.578,8.336,.026,30.123,.035,'Pewter')
 for j in range(4):
  centre=5.527+6.502*j
  low=8.578 if j<2 else 8.446
  top=[10.211,10.877,9.824,9.659][j]
  left=-3.372+(0 if j<2 else .558)
  right=10.881
  p.rect('Clerestory   /   kerb',left,right,centre-2.219,centre+2.219,8.317,low,'Gun')
  for side in (-1,1):
   v=[p.p(x,y,z)for x,y,z in [(left,centre,top),(right,centre,top),(right,centre+side*2.219,low),(left,centre+side*2.219,low)]]
   surface('Wired glass',v if side>0 else v[::-1],'Deco'if side>0 else'SeaGlass')
   p.rod('Valley',(left,centre+side*2.219,low),(right,centre+side*2.219,low),.054,'Lead',8)
   for k in range(21):
    x=left+(right-left)*k/20
    p.rod('Came',(x,centre,top+.013),(x,centre+side*2.219,low+.012),.023,'Pewter',6)
  p.rod('Ridge',(left-.15,centre,top),(right+.15,centre,top),.079,'Gun',10)
  for x in (left,right):
   q=[p.p(x,centre+y,z)for y,z in [(-2.219,low),(2.219,low),(0,top)]]
   surface('Glazed gable',q if x==right else q[::-1],'Smoke')
   for k in range(7):
    y=-2.113+.701*k
    p.rod('Gable end',(x,centre+y,low),(x,centre+y,top-abs(y)*(top-low)/2.219),.023,'Pewter',5)
 for x,y,z in [(10.918,3.146,1.021),(-3.722,1.719,.771),(6.711,14.971,.674),(7.625,14.971,.677),(10.7,15.154,1.021)]:
  u,v=p.p(x,y,0)[:2]
  turn('Ventilator',u,v,8.297,8.336+z,.159,'Pewter',10)
  for a in (0,.089,.165):turn('Ventilator   /   cowl',u,v,8.319+z+a,8.393+z+a,.227,'Gun',10,.153)
def bin_at(f,i=0):
 x,y=f.p(0,0,0)[:2]
 loft('Bin',[(.261,.028),(.305,.089),(.281,.191),(.292,.843),(.303,.851),(.31,.924),(.267,.976),(.241,.994)],x,y,'Pitch',14)
 for i,h in enumerate((.145,.81,.901)):turn('Bin   /   band',x,y,h,h+.023,.305,'Coal',14)
 for j in range(10):
  a=tau*j/10
  turn('Bin   /   flute',x+.285*cos(a),y+.285*sin(a),.172,.794,.009,'Satin',6)
 f.b('Bin   /   opening',0,-.286,.725,.332,.02,.156,'Night',.009)
 f.b('Bin   /   rim',0,-.312,.814,.326,.048,.023,'Lead')
 f.b('Bin   /   label',0,-.295,.551,.199,.013,.124,'Green')
 f.label('Recycle',0,-.304,.536,.036,limit=.18)
def flank():
 group('08   /   The north return')
 # The street corner is brick to the coping. A low annex with an
 # iron door extends into the yard, behind the corner guard.
 q=p.offset(B+.037,0,pi/2)
 bed(q,.123,3.322,.009,4.129,-.007,True,0)
 bed(q,.121,3.342,4.134,8.71,-.006,False)
 q.rect('Side range',3.292,30.794,-.001,.241,-.176,8.685,'Body')
 for x in (3.24,6.769,10.437,13.993,17.633,21.23,24.828,28.262):
  q.rect('Buttress',x-.133,x+.168,-.129,.07,.013,8.678,'Body')
  q.rect('Cap',x-.166,x+.191,-.166,.156,8.671,8.775,'Base')
  if 9<x<27:
   window(q,x-2.473,x-.988,5.188,7.121,-.091,3,4,'Bracket','Smoke')
   louvre(q,x-1.797,2.142,1.957,.738)
 for j in range(3):
  q.b('String',15.423,-.113,3.988+j*.102,30.878,.239,.074,'ClayDark' if j!=1 else'Stock')
 q.b('Annex',2.804,-.354,1.211,4.881,.668,2.332,'Body')
 q.b('Annex   /   roof',2.793,-.408,2.439,5.102,.829,.172,'Gun',.006)
 q.b('Annex   /   door',2.718,-.73,1.131,1.337,.132,2.207,'BlueGate',.006)
 q.b('Annex   /   lock',2.215,-.825,1.034,.165,.103,.047,'Pewter',.004)
 for z in (.041,2.194):q.b('Annex   /   bed',2.718,-.763,z,1.451,.123,.074,'Lead')
 for x in (2.015,3.421):q.b('Annex   /   jamb',x,-.74,1.126,.086,.173,2.189,'Grate')
 q.b('Assembly   /   plate',.98,-.701,1.591,.766,.029,1.233,'White')
 q.b('Assembly   /   field',.98,-.719,1.591,.733,.023,1.211,'Green')
 q.pipe('Assembly   /   check',[(.714,-.745,1.833),(.94,-.745,1.559),(1.23,-.745,2.097)],.034,'White',9)
 q.label('Assembly Point',.98,-.738,1.322,.084,limit=.671)
 q.label('Anatomy Yard',.984,-.737,1.164,.087,limit=.66)
 for i,x in enumerate((.288,5.412,10.221,22.009)):
  q.pipe('Cast stack',[(x,-.153,8.696),(x,-.153,7.028),(x-.206,-.157,6.862),(x-.206,-.157,4.373),(x-.143,-.257,4.07),(x-.143,-.257,2.44 if i==0 else .184)],.071,'Lead',9)
  for j in range(4):
   q.b('Stack   /   collar',x-.138,-.167,7.34-j*1.582,.208,.291,.069,'Coal',.005)
 for a in range(4):
  z=4.41+.143*a
  q.pipe('Services',[(.151,-.214,z),(.983,-.225,z-.054),(1.111,-.308,z-.246),(9.48,-.31,z-.292),(14.39,-.312,z-.298),(25.309,-.312,z-.348)],.023,'Gun',7)
 for i,x in enumerate((.685,1.419,5.527,10.566,26.348)):
  q.b('Service   /   junction',x,-.263,4.529,.397,.252,.441,'Ledge')
  q.b('Service   /   cover',x,-.409,4.534,.431,.071,.439,'Cool',.005)
  if i==1:
   q.pipe('Fixture',[(x,-.113,4.611),(x,-.689,4.726),(x+.079,-.71,4.933)],.045,'Lead')
   q.b('Work light   /   back',x+.086,-.729,4.955,.489,.428,.129,'Cowl',.005)
   q.b('Work light   /   glow',x+.086,-.729,4.879,.432,.351,.047,'Desk',.004)
 for z in (3.629,5.52):
  q.pipe('Electricity',[(.09,-.182,z),(.635,-.206,z-.133),(3.814,-.207,z-.453),(7.408,-.203,z-.014)],.024,'Lead',7)
 bin_at(p.offset(B-.391,-.596,.242))
 bin_at(p.offset(3.289,-.582,-.117))
 # One old, domed bollard, with an iron collar at the street corner.
 u,v=p.p(B+.411,-.123,0)[:2]
 loft('Stone guard',[(.181,.018),(.167,.416),(.13,.551),(.087,.588),(.024,.604)],u,v,'BlueStone',14)
 turn('Stone guard   /   band',u,v,.099,.146,.178,'Grate',12)
def yard():
 group('09   /   Anatomy Yard')
 # Extend the relaid apron to the existing Medical Sciences face. Preserve
 # the building returns, near the rise to the Anatomy doors at the far end.
 y=paving(878165843)
 extra=[(108.819,-10.129),(108.954,-22.463),(108.809,-27.295),
  (110.362,-27.229),(110.39,-29.163),(108.629,-29.197),(108.352,-46.447),
  (110.417,-46.52),(118.111,-46.52),(118.173,-42.364),(118.337,-35.38),
  (118.649,-11.403),(112.384,-11.374),(112.168,-10.133)]
 y=y|Polygon([local(*k,0)[:2]for k in extra])
 covers=union_all([plate(*local(x,v,0)[:2],w,d,.012,drain)for x,v,w,d,drain in [
 (114.31,-13.68,.876,.641,False),(116.27,-23.327,.633,.62,False),(114.493,-27.733,.47,.461,False),
 (112.5,-36.327,.342,.284,True),(116.051,-42.886,.281,.494,True)]])
 y=y-covers
 for i in range(2):
  u=-11.652-i*21.371
  p0,p1=local(112.412,u,0)[:2],local(118.354,u-.271,0)[:2]
  band=box(p1[0],p1[1],p0[0],p0[1])
  bricks(y&band,.099,.193,('Grit','Grey','Setts','London'),.027,'Channel')
  y=y-band
 lay('Yard',y,'Tar',lambda x,v:.023+.015*min(1.,max(0.,(-x-4.37)/34)))
 # Drained strip and the security screen at the front of the medical wing.
 r=Axis(*local(108.959,-11.094,0)[:2],pi)
 for i,(a,b)in enumerate([(1.332,15.71),(18.309,24.698),(25.761,34.116)]):
  r.rect('Light well   /   curb',a,b,1.50,1.679,.034,.236,'Dust')
  r.rect('Vent grille',a,b,.126,1.5,.028,.064,'Coal')
  for j in range(round((b-a)/.112)):
   x=a+j*.112
   r.b('Grille   /   rib',x,.814,.084,.013,1.375,.042,'Gun')
   r.b('Spear',x,1.59,.746,.021,.021,1.024,'Ink')
  for j in range(round((b-a)/1.535)+1):
   r.b('Post',a+(b-a)*j/round((b-a)/1.535),1.594,.751,.067,.072,1.103,'Ink',.003)
  for h in (.311,1.142,1.263):r.b('Top rail',(a+b)/2,1.59,h,b-a,.064,.043,'Lead',.004)
 # Wheelie bins beside the two-storey service wing.
 for i in (0,1,2):
  a=Axis(*local(117.087,-18.415-i*1.419,0)[:2],pi+.047*i)
  a.b('Bin   /   tank',0,0,.722,1.166,.87,1.036,'Top' if i==0 else'Bottle',.028)
  a.b('Bin   /   lid',0,0,1.263,1.217,.962,.121,'Red' if i==0 else'DarkGreen',.024)
  a.b('Bin   /   handle',0,-.511,1.262,.947,.069,.039,'Coal')
  for s in (-1,1):
   for t in (-1,1):a.rod('Wheel',(s*.412,t*.343,.141),(s*.494,t*.343,.141),.104,'Tyre',10)
  a.b('Waste   /   paper',.026,-.441,.92,.419,.029,.238,'Paper')
  a.label(('General waste' if i==0 else'Mixed recycling'),.023,-.458,.91,.053,'Ink',limit=.396)
def dms():
 group('10   /   DMS Watson')
 q=Axis(*local(155.047,-11.84,0)[:2],pi/2-.011)
 for s in (-1,1):
  u=s*1.68
  wayfinding(q.offset(u,-.191),0,1.76,.634,.798,[('UCL',.223,.112),('Science',-.081,.091),('Library',-.203,.091)],'Night','Safety')
  x,y=q.p(s*8.925,-2.013,0)[:2]
  loft('Watson   /   bollard',[(.081,.013),(.084,.047),(.064,.077),(.063,1.029),(.053,1.053)],x,y,'Brushed',12)
  turn('Watson   /   collar',x,y,.781,.856,.065,'Gun',12)
 q.b('Library   /   projecting blade',0,-.479,3.399,.118,.993,.563,'Night',.004)
 q.b('Library   /   colour band',0,-.485,3.155,.131,1.013,.058,'Safety')
 for a in (-1,1):
  v=q.offset(.066*a,-.524,pi*.5*a)
  v.label('UCL',0,-.007,3.438,.143,'Paper',limit=.768)
  v.label('Science Library',0,-.007,3.286,.089,'Paper',limit=.829)
 # Merely the sign plate. The old double ramp and entrance remain usable.
def build():
 roof()
 flank()
 yard()
 dms()
