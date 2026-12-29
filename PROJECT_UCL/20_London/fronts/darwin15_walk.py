"""Darwin Walk: paving, folded-metal plant screen and two entrance courts.

Measured access guide dimensions are kept independent of inferred ground
levels. Local handedness on the covered porch is viewer-right along -X.
"""
from darwin15_parts import *
from darwin15_front import drip
START=-11.87
RAMP0=171.58
RAMP1=196.236
RAMP_EDGE=-46.024
RW=1.34
RAMP_BACK=RAMP_EDGE-RW
WEST=166.135
EAST=171.636

def flags(l,r,p,q,z,nx,ny,mats,n='Flags',joint=.005):
 dx=(r-l)/nx
 dy=(q-p)/ny
 for i in range(nx):
  for j in range(ny):
   x=l+(i+.5)*dx
   y=p+(j+.5)*dy
   P(x,y,z-.019,dx-joint,dy-joint,.038,RNG.choice(mats),n)

def paving():
 group('12 Darwin Walk / pavement')
 # Flush junctions with Malet Place, the rear court and existing service yard.
 # The brick DMS return is 0.49 m out of parallel with the folded screen.
 x=lambda y:166.365+.415*(y-TOE)/(START-TOE)
 plate([(166.200,TOE),(171.714,TOE),(171.72,START),(166.662,START)],-.134,.010,'Band','Lane foundation')
 box6(135.309,166.292,-52.86,TOE,-.089,.016,'Matte','Service yard')
 box6(166.243,171.58,Y0,TOE,-.114,.009,'Bedding','Court foundation')
 box6(171.58,203.69,-50.126,-45.506,-.136,.010,'Gravel','Secondary yard')
 # Poured asphalt inset with long repaired strips, jointed concrete margins.
 # Cut the contact lines in plan, including the taper, instead of a texture.
 k=16
 for j in range(k):
  a=TOE+j*(START-TOE)/k
  b=TOE+(j+1)*(START-TOE)/k
  for t in (0,1):
   u=a+(b-a)*t*.5+.002
   v=a+(b-a)*(t+1)*.5-.002
   for x0,x1 in ((170.424,171.116),(171.119,171.67)):
    box6(x0,x1,u,v,.009,.018,RNG.choice(('Flag','Flag','Light','Sandy','Gravel')),'Precast edge')
   plate([(x(u)-.069,u),(x(u)+.572,u),(x(v)+.572,v),(x(v)-.069,v)],.005,.018,RNG.choice(('Flag','Light','Gravel')),'Tapered margin')
  a+=.002;b-=.002
  if j in (0,5,11,13):
   # darker rectangular repairs in the line of the services
   t=168.625+(j%5)*.181
   plate([(x(a)+.576,a),(t,a),(t,b),(x(b)+.576,b)],.009,.018,'Damp','Reinstated asphalt')
   box6(t+.004,170.419,a,b,.009,.018,'Matte','Footway')
  else:
   plate([(x(a)+.576,a),(170.419,a),(170.419,b),(x(b)+.576,b)],.009,.018,
         RNG.choice(('Matte','Matte','Gravel','Matte','Gravel','Damp')),'Asphalt panels')
 # Drained edge and cast gratings. Deliberately asymmetric in section.
 a=TOE+.015;b=START-.067
 for s in (0,1):
  def at(y):return x(y)+.492 if not s else 170.452
  for offset,w,h,m in ((0,.076,.021,'Edge'),(-.042,.009,.023,'Lead'),(.042,.009,.023,'Lead')):
   q,n=wall((at(a)+offset,a),(at(b)+offset,b))
   q.box(0,0,.012,n,w,2*(h-.012),m,'Drain channel')
  for i in range(100):
   y=a+(i+.5)*(b-a)/100
   P(at(y),y,.023,.079,.016,.007,'GreyTin','Grate tie')
  for j in range(9):
   y=a+1.2+j*3.88
   P(at(y),y,.023,.108,.168,.009,'Seal','Silt drain')
   for k in range(6):P(at(y),y+(k-2.5)*.026,.029,.106,.012,.005,'Pipe','Slotted drain')
 for u,y,w,h in ((169.596,-20.87,.7,.9),(169.59,-21.799,.7,.9),(168.077,-39.451,.555,.6),(168.487,-16.338,.78,.77)):
  for e,z,m in ((.05,.018,'Lip'),(.03,.021,'Seal'),(.015,.022,'Steel'),(0,.024,'Plane')):
   P(u,y,z,w+e,h+e,.008,m,'Cast access panel')
  for i in (-1,1):
   P(u+i*w*.407,y,.029,.026,h*.24,.011,'Black','Lifting socket')
   for t in (-1,1):post(u+i*w*.422,y+t*h*.44,.029,.013,.008,'Steel','Panel bolt',6)
  for j in range(7):P(u,y+(j-3)*h*.119,.028,w*.654,.009,.003,'Graphite','Slip ribs')

def louvres():
 group('13 Darwin Walk / plant screen')
 # Repeated rigid blades, individually folded with hems and shadow throats.
 # y >= -17.02 is the glazed corner in making15.
 n=10;span=(45.50-17.02)/n
 with kit('Perforated bay'):
  f=Face(X0,Y0)
  f.fill(-span/2,span/2,-.024,.043,.013,4.793,'Night','Plant darkness')
  f.box(0,.116,.109,span-.069,.172,.169,'Plane','Kick plate')
  for j in range(38):
   h=.205+j*.119
   # Extrude the closed six-sided blade across u, with the return bent back
   # at the lower edge. Cross-section winding is handled by Face.shape.
   a=f.at(span/2-.037,0,-pi/2)
   a.shape([(.074,h+.126),(.094,h+.126),(.220,h+.021),(.203,h+.011)],
     .0,span-.074,('GreyTin','Galvanised','Galvanised','Steel')[j%4],'Folded louvre')
   a.shape([(.203,h+.011),(.22,h+.021),(.22,h-.003),(.203,h-.003)],0,span-.074,'GreyTin','Hem')
  for s in (-1,1):
   f.box(s*(span*.5-.026),.134,2.408,.048,.201,4.795,'Steel','Frame stile')
   f.box(s*(span*.5-.036),.235,2.408,.014,.013,4.762,'GreyTin','Rolled edge')
   for i in range(5):f.dot(s*(span*.5-.026),.241,.2+i*1.094,.011,.018,'Graphite','Rivet',7)
  f.box(0,.145,4.786,span-.007,.191,.052,'Plane','Overframe')
 for k in range(n):
  y=-17.02-(k+.5)*span;f=Face(171.18,y,-pi/2)
  f.use('Perforated bay',0,0,0)
  if k in (1,4,7,9):
   for sign in (-1,1):f.box(sign*.462,.258,3.557,.044,.247,.294,'Graphite','Angle cleat')
   f.box(0,.388,3.632,1.066,.281,.151,'Plane','Bulkhead',.018)
   f.box(0,.388,3.554,.982,.221,.038,'Black','Lip')
   f.box(0,.398,3.532,.947,.173,.012,'Milk','Diffuser')
  if k in (2,6):
   for s in (-1,1):
    f.box(s*.092,.248,1.33,.076,.033,.328,'Graphite','Paired latch')
    f.tube((s*.092,.29,1.247),(s*.092,.29,1.412),.013,'Satin','Plant access handle')
    for h in (1.247,1.412):f.dot(s*.092,.304,h,.015,.061,'Nickel','Stop',9)


def panels(f,x,d,z,w,h,m='Walnut',bars='Teak',cols=2,rows=4,glass=False):
 # Wood stile and rail assembly with recessed raised panels.
 f.box(x,d,z,w,.061,h,m,'Door leaf')
 gap=.069
 for i in range(cols):
  for j in range(rows):
   cw=(w-2*gap)/cols;ch=(h-2*gap)/rows
   u=x+(i-(cols-1)*.5)*cw
   v=z+(j-(rows-1)*.5)*ch
   f.box(u,d+.034,v,cw-.041,.012,ch-.048,'Cold' if glass else m,'Recess')
   f.frame(u,d+.047,v,cw-.023,ch-.026,.034,.019,bars,'Moulding')
   if not glass:f.box(u,d+.044,v,cw-.122,.026,ch-.129,bars,'Panel',.008)

def dms_return():
 group('14 North return / service door')
 f=Face(166.366,-46.801,atan2(30.433,.362))
 # Retain the library brick, string courses and existing Malet Place corner.
 f.box(17.11,.023,.145,34.27,.059,.268,'Grey','Weathered plinth')
 f.box(17.11,.035,.294,34.27,.094,.039,'Lip','Splayed cap')
 for x in (9.24,26.18,32.942):
  f.tube((x,.149,.347),(x,.149,18.42),.056,'Plane','Rainwater pipe',11)
  f.tube((x,.149,.347),(x+.144,.149,.078),.065,'Graphite','Shoe',10)
  for i in range(10):
   z=.665+1.78*i
   f.tube((x,.149,z),(x,.149,z+.065),.069,'Lead','Downpipe socket',11)
   f.box(x,.081,z+.046,.208,.15,.031,'Graphite','Pipe clip')
   for s in (-1,1):f.dot(x+.089*s,.165,z+.046,.011,.025,'Rust','Fixing',6)
  f.box(x,.149,18.38,.344,.26,.212,'Lead','Hopper head',.014)
 # Conduit follows the wall into the steel service box.
 for d in (.129,.171):
  f.tube((4.676,d,3.586),(32.871,d,3.586),.017,'Pipe','Conduit',8)
 for k in range(21):f.box(4.965+k*1.367,.095,3.579,.053,.203,.066,'Lead','Clip')
 for x in (7.405,12.011,22.928):
  f.box(x,.069,.791,1.341,.143,.733,'Lip','Vent cast surround')
  f.box(x,.151,.794,1.201,.057,.583,'Night','Brick vent')
  for j in range(7):f.box(x,.207,.548+j*.077,1.168,.116,.033,'GreyTin','Weather louvre')
  f.frame(x,.201,.794,1.222,.594,.153,.029,'Steel','Sash')
  for i in (-1,1):f.box(x+.236*i,.231,.79,.036,.107,.572,'Lead','Vent support')
 for i in (16.609,29.509):
  f.box(i,.097,1.667,.518,.171,.668,'Steel','Service cabinet',.009)
  f.frame(i,.177,1.667,.512,.656,.032,.022,'GreyTin','Cabinet seam')
  f.dot(i-.164,.206,1.672,.029,.032,'Graphite','Latch')
  for x in (-.1,0,.1):
   f.tube((x+i,.113,2.016),(x+i,.113,3.57),.014,'Pipe','Conduit',7)
  f.box(i,.103,3.557,.272,.155,.168,'Lead','Service box')
 # Painted render and timber door visible on the right of the approach photo.
 f.fill(-.023,5.334,.002,.103,.018,4.061,'Enamel','Rendered base')
 f.fill(-.001,5.35,.0,.227,3.975,4.143,'Cloud','Cornice')
 f.fill(-.001,5.36,.001,.239,4.144,4.183,'Lead','Coping')
 f.fill(2.986,5.34,.102,.139,.043,.334,'Grey','Dado')
 for k in range(14):
  drip(f,.095+.39*k,.103,3.975,RNG.uniform(.11,.72),RNG.uniform(.025,.08),'Plinth')
 t=f.at(1.626,.103)
 for s in (-1,1):
  t.box(1.121*s,.064,1.703,.17,.153,3.407,'White','Render return')
  t.box(s*.999,.052,1.669,.07,.093,3.317,'Pilaster','Door casing')
  panels(t,.478*s,.034,1.262,.947,2.431,'Walnut','Oak',2,3)
  t.box(s*.103,.119,1.062,.125,.031,.317,'Brass','Handle plate',.004)
  t.tube((s*.103,.158,.978),(s*.103,.158,1.176),.015,'Aged','Door pull')
  for z in (.978,1.176):t.dot(s*.103,.158,z,.016,.039,'BrassLight','Bolt')
  t.box(.479*s,.084,.091,.924,.018,.101,'Aged','Kick plate')
 t.box(0,.068,2.922,1.964,.077,.803,'Smoke','Fanlight')
 for j in range(6):t.box((j-2.5)*.323,.109,2.925,.038,.044,.781,'Aged','Glazing bar')
 t.box(0,.105,2.518,1.941,.086,.086,'DarkWood','Transom')
 t.box(0,.052,3.621,2.23,.121,.554,'Porcelain','Overdoor')
 t.box(0,.131,3.497,2.284,.187,.076,'Bleached','Lintel')
 t.box(0,.104,.037,2.08,.268,.041,'Base','Stone threshold')
 for x in (3.545,3.627):
  f.tube((x,.159,1.439),(x,.159,3.682),.019,'Bleached','Conduit',7)
 f.box(3.589,.199,1.477,.309,.125,.448,'GreyTin','Small cabinet')
 f.box(3.589,.272,1.477,.278,.029,.403,'Steel','Cabinet face')
 for i in range(4):f.box(3.589,.289,1.533+i*.039,.139,.009,.013,'Black','Vent')
 f.box(3.589,.293,1.41,.179,.012,.069,'BluePlaque','Asset tab')

def raisedbrick(f,x0,x1,d,z0,z1,palette=('AmberBrick','Earth','Honey','CreamBrick','Darkbrick'),mortar='Buff',n='Facing brick',edge=.003):
 # Local headers are cut at the reveal. Material BrickUnit has no second
 # brick texture; relief and shrinkage are geometric at hand height.
 q=round((z1-z0)/.075)
 if q<1:return
 f.fill(x0,x1,d-.014,d,z0,z1,mortar,'Pointing bed')
 h=(z1-z0)/q
 for i in range(q):
  a=x0-((i%2)*.11125)
  while a<x1-.009:
   l=max(a,x0);r=min(a+.2225,x1)
   if r-l>.021:
    f.fill(l+.004,r-.004,d-.003,d+RNG.uniform(.003,.007),z0+i*h+.004,z0+(i+1)*h-.004,RNG.choice(palette),n,edge)
   a+=.2225

def ramp():
 group('15 Approach ramp / west court')
 # Long gentle approach along the service side. Public guide states clear
 # 1.34 m and no handrails. The longitudinal gradient is inferred.
 l=RAMP0;r=RAMP1;p=RAMP_BACK;q=RAMP_EDGE
 def z(x):return Z-(Z-.018)*(x-l)/(r-l)
 def slope(x1,x2,y1,y2,z0,z1,m,n):
  shell(n,[(x,y,z(x)+c)for c in(z0,z1)for x,y in ((x1,y1),(x2,y1),(x2,y2),(x1,y2))],g.CUBE,m)
 slope(l,r,p,q,-.097,-.004,'Dirty','Ramp deck')
 for i in range(13):
  a=l+i*(r-l)/13;b=l+(i+1)*(r-l)/13
  slope(a+.002,b-.002,p,q,-.011,0,'Precast' if i%4!=2 else 'Repairs','Ramp paving')
 for a,b in ((p-.174,p),(q,q+.123)):
  slope(l,r,a,b,-.169,.066,'Worn','Upstand')
  slope(l,r,a,b,.066,.084,'Copings','Chamfered arris')
 # Concrete retaining panels supporting a London-stock brick boundary.
 for j in range(10):
  a=l+j*(r-l)/10;b=l+(j+1)*(r-l)/10
  box6(a,b-.006,p-.202,p,-.034,1.542,'Cast' if j%3 else 'Dirty','Concrete plinth')
  box6(a,b,p-.218,p,1.542,1.589,'Lead','Drip edge')
  box6(a,b,p-.195,p,1.589,2.17,'Stock2' if j%3 else 'DirtyStock','Brick parapet')
  box6(a,b-.007,p-.209,p,2.17,2.219,'Copings','Retaining coping',.004)
  for v in (.281,.763):
   for h in (1.252,.483):Face(0,p,pi).dot(-(a+v*(b-a)),.001,h,.013,.004,'Shadow','Shutter tie',8)
  if j==0:raisedbrick(Face(0,p,pi),-b,-a,.0002,1.589,2.17,('Darkbrick','Earth','Dustbrick','GreyBrick'),'Grey','Weathered parapet',0)
  if j in (0,2,5,8):
   for k in range(5):drip(Face(0,p,pi),-a-.129-.112*k,.0004,1.542,RNG.uniform(.181,.568),RNG.uniform(.024,.089),'Worn')
 # The perpendicular screen turns the corner without overlapping the
 # glazing of the Institute. Each blade follows a rigid horizontal datum.
 n=10
 with kit('Rear screen'):
  f=Face(X0,Y0)
  w=(r-l)/n
  f.box(0,-.255,2.117,w,.317,4.18,'Night','Screen backing')
  for j in range(30):
   t=.429+j*.121
   a=f.at(w*.5-.028,0,-pi/2)
   a.shape([(-.102,t+.109),(-.081,t+.114),(0,t+.019),(0,t),(-.013,t)],0,w-.056,
      ('Steel','Galvanised','GreyTin')[j%3],'Inclined blade')
  for s in (-1,1):f.box(s*(w/2-.014),-.085,2.128,.027,.171,4.181,'Aluminium','Cover strip')
  f.box(0,-.109,.245,w-.055,.218,.452,'Lead','Sill')
  f.box(0,-.078,4.161,w-.055,.158,.097,'Graphite','Closure')
 for j in range(n):unit('Rear screen',l+(j+.5)*(r-l)/n,q,0)
 box6(l-.266,l,q,-45.499,-.031,4.172,'Steel','Corner infill')
 box6(170.961,l-.261,q,-45.498,-.029,4.157,'GreyTin','Return panel')
 # Roll the leading corner into the transverse panel. No gap allows a
 # sightline through the plant room at the crest of the ramp.
 f=Face(170.961,-45.747,-pi/2)
 f.box(0,.001,2.163,.482,.019,3.912,'Steel','Return panel')
 for u in (-.223,.213):
  f.box(u,.017,2.099,.023,.027,4.116,'Galvanised','Pressed seam')
  for i in range(8):f.dot(u,.039,.351+i*.471,.011,.019,'Pipe','Fixing',7)
 f.box(0,.024,2.174,.262,.044,.613,'Plinth','Service plate')
 f.box(0,.049,2.235,.184,.012,.093,'RedDark','Marker')
 f.box(0,.051,2.094,.173,.017,.079,'Green','Marker')
 # An existing brick link on the north side connects the upper floor.
 # Retain its span over the service yard and reinstate the narrow steel windows.
 group('16 Rear service passage / retained link')
 box6(158.862,163.217,-52.419,-46.703,7.531,10.295,'Stock','Inner bridge')
 for s in (-1,1):
  f=Face(161.04+s*2.18,-49.522,s*pi/2)
  for i in range(4):
   u=(i-1.5)*1.264
   f.box(u,.036,8.968,1.194,.114,1.471,'Blue','Wired glazing')
   f.frame(u,.126,8.968,1.236,1.531,.109,.052,'Satin','Link casement')
   f.box(u,.119,9.296,1.192,.103,.041,'Satin','Opening transom')
  f.box(0,.149,8.156,5.234,.251,.097,'Warm','Stone sill')
  f.box(0,.108,7.555,5.879,.17,.106,'Base','Ring beam')
 box6(158.759,163.394,-52.412,-46.681,10.295,10.512,'Lead','Lead flat roof')
 box6(135.48,166.123,-52.941,-52.416,-.091,1.223,'Stock2','Rear base')
 box6(172.662,187.741,-50.413,-49.925,-.086,.867,'Stock','Rear base')

def tactile(l,r,p,q,z):
 # Ribbed corduroy slabs at the head and foot. Bars cross direction of travel.
 n=8
 for i in range(n):
  a=l+(r-l)*i/n;b=l+(r-l)*(i+1)/n
  for j in range(2):
   y=p+(j+.5)*(q-p)*.5
   P((a+b)*.5,y,z+.001,b-a-.004,(q-p)*.5-.004,.012,
     RNG.choice(('Paver','Parchment','Sandy')),'Corduroy units')
   for t in range(8):
    P((a+b)*.5,y+(t-3.5)*(q-p)/16,z+.009,b-a-.022,.018,.006,'Parchment','Tactile ridge',b=.002)

def rail(x):
 # 42 mm round rail; tangent transition from the pitch to a flat end
 # with closed bends, visible ferrules and four anchor screws.
 a=TOE+.198;b=TOP-.253
 path=[(a,.059),(a,1.055-.091)]
 for i in range(1,6):
  q=pi*i/10
  path.append((a-.091+.091*cos(q),1.055-.091+.091*sin(q)))
 path.extend([(TOE+.029,1.055),(TOP+.025,1.86),(b+.101,1.86)])
 for i in range(1,6):
  q=pi*i/10
  path.append((b+.101-.101*sin(q),1.759+.101*cos(q)))
 path.append((b,Z+.019))
 linepipe([(x,y,z)for y,z in path],.022,'Inox','Curved guard',12)
 for k in (5,6,7,8):
  y,z=path[k];dome((x,y,z),.022,'Inox','Radiused joint',10,4)
 for y,z in ((a,.018),(b,Z)):
  post(x,y,z+.04,.03,.075,'Nickel','Ferrule',12)
  post(x,y,z+.012,.063,.023,'GreyTin','Anchor plate',12)
  for s in (-1,1):
   for d in (-1,1):post(x+.031*s,y+.031*d,z+.026,.006,.013,'Steel','Anchor',6)
 # One intermediate stanchion lands beyond the lip.
 post(x,TOE-T*2.68,.958,.018,.955,'Steel','Stanchion',10)

def entrance_steps():
 group('17 Six rises / upper platform')
 # Clear distinction between riser face, nosing and wearing surface.
 box6(L,M,Y0,TOP-T,-.039,Z-.012,'Cast','Arrival slab')
 flags(L,M,Y0,TOP-T,Z,6,8,('Flag','Light','Paver','Sandy'),'Landing flag')
 for i in range(6):
  y=TOE-i*T;z=.018+H*(i+1)
  box6(L,M,y-T,y-.007,-.032,z-.033,'Dirty','Concrete riser')
  for j in range(3):
   l=L+j*W/3;r=l+W/3
   box6(l+.001,r-.001,y-T+.002,y,z-.036,z,('Light','Flag','Gravel','Light')[(i+j)%4],'Precast tread',.004)
   box6(l+.002,r-.002,y-.067,y+.002,z-.011,z+.002,'Worn','Nose band')
   for a in (.013,.027,.041):box6(l+.002,r-.002,y-a-.004,y-a,z+.001,z+.004,'Lip','Inset line')
  for k in range(3):
   drip(Face(0,y-.007,pi),-L-.182-1.233*k,.0001,z-.041,RNG.uniform(.045,.119),.107,'Lip')
 for x in (L+.080,STAIR,M-.092):rail(x)
 tactile(L,M,TOE+.255,TOE+1.055,.018)
 tactile(L,M,TOP-1.078,TOP-.278,Z)
 # Upper ramp landing and right hand nib.
 box6(WEST-.039,L,Y0,TOE,-.016,Z,'Grey','North cheek')
 box6(M,RAMP0,Y0,RAMP_EDGE,-.061,Z-.017,'Cast','Dog-leg')
 flags(M,RAMP0,Y0,RAMP_EDGE,Z,3,12,('Sandy','Paver','Light','Paver'),'Ramp landing')
 box6(RAMP0,174.275,-50.116,RAMP_BACK-.202,.03,Z-.014,'Cast','Side gallery')
 flags(RAMP0,174.275,-50.116,RAMP_BACK-.202,Z,4,4,('Paver','Flag','Sandy'),'Gallery flags')
 # Exposed brickwork on the stair cheek, with dense stone coping.
 a=Face(M,0,-pi/2)
 a.fill(-TOE-.125,-TOP+.042,-.201,-.001,.015,1.053,'DirtyStock','Stair cheek')
 raisedbrick(a,-TOE-.125,-TOP+.042,-.001,.018,1.054,('GreyBrick','Dustbrick','Darkbrick','Earth','Dustbrick'),'Base')
 a.fill(-TOE-.142,-TOP+.059,-.209,.017,1.054,1.113,'Lip','Weathered cap',.005)
 box6(M,RAMP0,TOE+.008,RAMP_EDGE,.005,.966,'Cast','Headwall')
 # Close off the exposed edge at the entry to the top landing.
 box6(M,RAMP0,RAMP_EDGE,RAMP_EDGE+.161,.0,1.067,'Cast','Brick edge')
 d=Face(0,RAMP_EDGE+.161,pi)
 raisedbrick(d,-170.968,-M,.001,.516,1.063,('Darkbrick','Earth','Darkbrick','GreyBrick'),'Base','Cheek return',0)
 d.fill(-170.963,-M,.001,.024,.479,.512,'Lip','Chamfered sill')
 for u in (-170.781,-170.489,-170.291,-170.051):
  drip(d,u,.001,.479,RNG.uniform(.105,.414),RNG.uniform(.026,.111),'Dirty')
  d.dot(u,.003,.245,.016,.009,'Base','Tie hole',9)
 box6(M,RAMP0,RAMP_EDGE-.014,RAMP_EDGE+.178,1.067,1.114,'Lip','Wall cap',.005)
 box6(174.275,174.442,-50.088,RAMP_BACK-.2,.006,1.206,'Stock','Short return')
 box6(174.259,174.458,-50.089,RAMP_BACK-.198,1.206,1.262,'Copings','Return coping')

def rear_windows():
 group('18 Rear range / steel casements')
 for v,m in enumerate(('Cold','Day','Haze','Smoke','Sun','Blue')):
  with kit('Rear light %d'%v):
   f=Face(X0,Y0)
   w=1.79;h=1.876
   f.box(0,-.148,0,w+.078,.047,h+.063,m,'Steel window')
   f.frame(0,-.141,0,w+.121,h+.164,.233,.067,'Shadow','Brick reveal')
   f.frame(0,-.074,0,w+.021,h+.032,.119,.064,'Satin','Steel outer')
   f.frame(0,-.012,0,w-.053,h-.074,.038,.017,'Aluminium','Glazing bead')
   f.box(0,-.057,.61,w-.079,.071,.054,'White','Top vent')
   f.box(0,-.06,.627,.046,.077,.533,'Steel','Stile')
   f.box(.24,-.06,-.164,.064,.079,1.502,'Satin','Casement stile')
   f.box(.559,-.055,-.616,.576,.078,.046,'Satin','Low rail')
   if v in (2,3,4):
    cnt=5 if v==3 else 14
    for j in range(cnt):f.box(-.007,-.11,.832-j*.074,1.684,.013,.022,'Ivory' if v!=4 else 'GreyTin','Shade')
   if v in (0,1,5):
    f.box(-.329,-.103,.692,.675,.011,.066,'GreySky','Distant transom')
    f.box(.523,-.103,.672,.38,.011,.083,'LightGloss','Ceiling reflection')
   f.box(0,.019,-1.013,w+.201,.26,.095,'Precast','Weathered sill',.005)
   f.box(0,.111,-1.072,w+.186,.049,.036,'Lip','Drip')
   f.box(0,.074,.987,w+.235,.168,.063,'Cast','Lintel')
   f.box(.225,.021,-.203,.144,.058,.018,'Enamel','Catch')
 levels=(2.943,6.306,9.76,13.143,16.589)
 for a,b,n in [((203.656,-50.013),(172.747,-49.868),9),
               ((EAST,Y0),(WEST,Y0),2),
               ((166.132,-52.552),(133.421,-52.364),10),
               ((133.477,-49.387),(121.695,-49.287),4)]:
  f,w=wall(a,b);main=w<6
  # For the central pair the overhang and the existing door aperture set
  # their own datum. Neighbouring bays transition to the service courtyard.
  for j,z in enumerate(levels):
   if main and j==0:continue
   z0=(.608,4.334,8.032,11.47,14.865)[j]
   z1=(4.334,8.032,11.47,14.865,18.267)[j]
   f.fill(-w*.5,w*.5,-.516,-.198,z0,z1,'Stock2','Backing')
   for i in range(n):
    pitch=w/n
    l=i*pitch-w*.5;r=l+pitch
    u=(l+r)*.5
    c=('Stock2','Stock','Stock2','Bond','Stock2','Stock','Stock2','Stock3')[(4*j+i*3)%8]
    x=f.p(u,0,0)[0]
    if not j and (x>166 and x<181.9):
     # service doors have a separate, deep stone surround
     f.fill(l,r,-.206,-.146,z0,z1,'Lime','Service backing')
     continue
    if main:
     u+=(-.184,.214)[i]
    for A,B,P,Q in [(l,u-.923,z0,z1),(u+.923,r,z0,z1),(u-.923,u+.923,z0,z-.973),(u-.923,u+.923,z+.987,z1)]:
     f.fill(A,B,-.204,.001,P,Q,c,'Masonry')
     if main and j==1:
      raisedbrick(f,A,B,.0016,P,Q,('AmberBrick','AmberBrick','Earth','Honey','Honey','Darkbrick','Dustbrick','Weathered'),'Grey','London stock',0)
    f.use('Rear light %d'%((j*3+i*7+n+(j*i)%3)%6),u,0,z)
    if j and (main or i%3==0):
     for v in range(3):
      drip(f,u+(.87 if (j+i)%2 else -.87)+.05*(v-1),.009 if main and j==1 else .0011,z-1.069,
           RNG.uniform(.251,.648),RNG.uniform(.035,.081),'Silt'if v else 'Foul')
   if not main and j:
    f.box(0,.013,z0+.029,w,.112,.079,'Buff','Floor seam')
   if j==4:
    f.box(0,.013,18.285,w+.04,.314,.089,'Cast','Coping')
    f.box(0,.043,18.351,w+.076,.361,.053,'Lead','Capping')
  if not main:
   for i in range(0,n,4):
    x=(i+.088)*w/n-w*.5
    f.tube((x,.154,.272),(x,.154,18.29),.054,'Pipe','Rainwater downpipe',9)
    for j in range(9):
     f.box(x,.105,.824+j*2,.194,.213,.037,'Lead','Clip')
     f.tube((x,.154,.814+j*2),(x,.154,.902+j*2),.066,'GreyTin','Collar',10)
 # A stepped return is visible between the casement pair and the red doors.
 box6(EAST,172.754,Y0-.36,-51.731,4.174,18.235,'Stock','Inner return')
 box6(EAST,172.754,-51.732,-50.063,4.174,18.235,'DirtyStock','Service stack')
 box6(172.751,173.317,-50.24,-50.132,4.179,18.24,'Stock','Reveal')
 box6(165.658,WEST,Y0-.396,-52.513,4.144,18.188,'Stock2','Return pier')
 # Separate bridge slab at north wing abutment.
 box6(158.762,163.263,-52.669,-52.382,7.536,10.428,'Stock2','Link reveal')

def side_door():
 group('19 Secondary entrance / service court')
 # The second published entrance is east of the main door; its position
 # on the rear wall follows the previous campus estimate. Eight risers,
 # with the portable yellow wedge serving the final threshold only.
 x=179.432;y=-49.818
 f=Face(x,y,pi)
 level=1.132
 for s in (-1,1):
  f.box(1.984*s,-.099,2.228,1.47,.438,4.293,'Ashlar','Stone reveal')
  f.box(1.194*s,.029,2.506,.183,.862,2.885,'Ashlar','Return')
  f.box(1.196*s,.471,2.506,.217,.069,2.873,'Cill','Reveal trim')
  inner=f.at(s*1.092,-.234,-s*pi/2)
  panels(inner,s*.418,0,2.352,.824,2.399,'Chestnut','Teak',1,4)
  for v in (1.562,2.298,3.004):
   f.box(2.037*s,.123,v,1.696,.013,.009,'Cill','Ashlar joint')
  drip(f,1.466*s,.121,3.829,1.132,.068,'Stain')
 f.box(0,.033,4.09,2.574,.856,.522,'Cill','Soffit')
 f.box(0,.391,4.262,2.73,.308,.179,'Precast','Lintel')
 f.box(0,.426,4.16,2.768,.246,.027,'Lip','Drip')
 f.box(0,.036,3.818,.427,.211,.042,'Milk','Porch light')
 f.box(0,-.264,2.412,2.164,.103,2.569,'DarkWood','Door lining')
 for s in (-1,1):
  panels(f,s*.364,-.178,2.215,.724,2.15,'Pilaster','Mahogany',2,4,True)
  panels(f,s*.916,-.175,2.215,.342,2.156,'Pilaster','Mahogany',1,4,True)
  u=s*.086
  f.box(u,-.101,2.201,.079,.021,.491,'Brass','Pull plate')
  f.tube((u,-.044,1.961),(u,-.044,2.441),.017,'BrassLight','Pull')
  for h in (1.961,2.441):f.dot(u,-.041,h,.022,.077,'Aged','Anchor',9)
 for j in range(6):f.box((j-2.5)*.349,-.173,3.528,.308,.041,.318-.022*abs(j-2.5),'BlackGlass','Fanlight')
 f.box(0,-.171,3.339,2.182,.128,.086,'Chestnut','Fanlight rail')
 # Cool enamel and brass plaques. Avoid inferred departmental room labels.
 panel(f,-1.909,.146,2.564,.962,.257,'Plane','Name plate','Aluminium')
 panel(f,1.704,.146,2.486,.594,.189,'Brass','Small plaque','BrassLight')
 f.fill(-1.233,1.233,-.279,.546,.022,level,'Cast','Upper sill')
 f.fill(-1.293,1.293,.545,2.067,.022,level-.112,'Flag','Small landing')
 f.fill(-1.251,1.251,.043,.578,level-.051,level,'Precast','Stone nosing')
 f.at(.61,0,-pi/2).shape([(.57,level-.122),(1.226,level-.122),(1.226,level-.107),(.57,level+.005)],0,1.22,'Yellow','Threshold wedge')
 # Return the lower flight parallel to the facade in the available yard.
 t=Face(x+1.293,y+1.306,pi/2)
 for i in range(7):
  a=i*.274;h=level-.112-(level-.13)*(i+1)/7
  t.fill(-.761,.761,a,a+.274,.004,h,'Dirty','Service step')
  t.box(0,a+.251,h,1.521,.039,.009,'Lip','Step nose')
 for s in (-1,1):
  u=s*.721
  t.tube((u,0,1.976),(u,1.917,.948),.023,'Steel','Rail')
  for d,z in ((0,1.02),(1.917,.013)):t.tube((u,d,z),(u,d,z+.955),.023,'Inox','Stanchion')
  t.tube((u,-.458,1.976),(u,0,1.976),.023,'Steel','Landing rail')
 for u in (-1.224,0,1.224):f.tube((u,2.028,1.017),(u,2.028,1.974),.022,'Inox','Return')
 f.tube((-1.282,2.028,1.974),(1.249,2.028,1.974),.022,'Inox','Landing rail')
 f.tube((1.249,2.028,1.974),(1.249,.472,1.974),.022,'Inox','Landing rail')

def porch_returns():
 group('20 Lower returns / red door')
 # Screen wall linking the white DMS flank to the return at the canopy.
 box6(165.854,WEST,Y0,TOE,.005,4.112,'Cloud','North return')
 box6(WEST,166.324,TOE-.271,TOE,.007,4.102,'Porcelain','Corner pier')
 box6(165.792,WEST+.059,Y0,TOE,4.112,4.184,'Precast','Return course')
 box6(165.773,WEST+.085,Y0,TOE,4.183,4.214,'Lead','Coping')
 box6(WEST-.177,WEST+.012,Y0,TOE,.075,.961,'Grey','Stone base')
 f=Face(WEST,Y0,pi/2)
 for j in range(7):
  f.box(.081+j*.958,.017,1.226,.956,.037,.022,'Plinth','Dado seam')
  for a in (1.225,3.778):
   drip(f,.205+.934*j,.001,a,RNG.uniform(.141,.55),RNG.uniform(.076,.217),'Plinth')
 for y in (-47.479,-51.086):
  x=WEST+.108
  post(x,y,2.427,.042,3.386,'Pipe','Rainwater pipe',11)
  for h in (1.495,2.46,4.105):
   post(x,y,h,.053,.074,'GreyTin','Pipe clip',10)
   P(x-.04,y,h,.148,.178,.03,'Steel','Pipe strap')
  tie((x,y,4.109),(x-.278,y,4.218),.043,'Steel','Offset')
  post(x,y,4.117,.049,.073,'Verdigris','Joint')
 for i in range(2):f.tube((.015,.032,2.689+.066*i),(6.562,.032,2.689+.066*i),.019,'Bleached','Surface conduit',7)
 for i in range(8):f.box(.177+.885*i,.036,2.718,.036,.078,.154,'Bleached','Saddle')
 # Inset east bay is expressed as a real return, not a free-standing door.
 box6(EAST,176.282,Y0-.12,-50.144,.002,4.355,'Porcelain','Recess wall')
 box6(EAST-.054,176.295,-50.174,-49.987,4.078,4.199,'Precast','Corner string')
 box6(EAST-.057,176.302,-50.147,-49.962,4.199,4.232,'Lead','Flashing')
 box6(EAST-.034,EAST+.06,Y0,-50.063,.845,4.161,'White','Side return')
 c=Face(172.417,-50.144,pi)
 c.fill(-.749,.749,.001,.181,Z,3.484,'Cloud','Recess')
 c.fill(-.602,.602,.181,.206,Z,3.254,'RedDark','Frame')
 c.box(.002,.207,2.094,1.101,.024,2.186,'Red','Red service door')
 c.box(.0,.221,1.085,1.097,.013,.117,'Oxide','Kick plate')
 c.box(.348,.237,2.109,.089,.023,.308,'Inox','Push plate')
 c.tube((.348,.28,2.005),(.348,.28,2.214),.011,'BrassLight','Door pull')
 c.frame(0,.221,2.117,1.209,2.278,.076,.049,'RedDark','Casing')
 panel(c,.116,.232,2.507,.148,.208,'Yellow','Small notice','RedDark',.007)
 c.box(.247,.296,2.078,.204,.027,.051,'Steel','Bar')
 # Large galvanised exhaust chute beside the visible red doors.
 c.box(-.872,.283,1.655,.364,.455,1.315,'Galvanised','Box')
 c.box(-.872,.513,1.824,.25,.023,.697,'Plane','Inset')
 for j in range(7):c.box(-.872,.527,1.581+j*.083,.246,.027,.033,'Graphite','Vent')
 # Windows in the left vestibule reveal.
 c=Face(EAST-.034,-52.345,-pi/2)
 c.box(0,.012,2.667,1.423,.038,1.327,'Day','Reveal glazing')
 c.frame(0,.066,2.667,1.503,1.432,.139,.07,'White','Reveal sash')
 c.box(0,.087,1.925,1.626,.183,.084,'Precast','Sill')
 for t in (-.244,.244):c.box(t,.079,2.663,.027,.079,1.27,'White','Glazing bar')
 for h in (1.35,1.412):
  c.tube((-2.192,.05,h),(1.151,.05,h),.026,'Pipe','Pipe return')
  c.tube((1.151,.05,h),(1.151,.05,h+.578),.024,'Steel','Pipe upstand')
  c.dot(1.151,.087,h,.054,.043,'GreyTin','Socket',10)
 for j in range(5):c.box(-1.923+.641*j,.056,1.36,.021,.073,.197,'Galvanised','Saddle')
 c.box(-1.684,.082,2.296,.27,.137,.302,'Bleached','Cabinet')
 # Brick projecting corner and rainwater head above the lean-to.
 post(EAST-.109,-50.052,4.517,.047,6.847,'Lead','Water pipe')
 for h in (1.295,2.734,4.411,5.781,7.096):
  post(EAST-.109,-50.052,h,.059,.119,'Pipe','Socket')
  P(EAST-.052,-50.052,h,.174,.117,.031,'Steel','Wall bracket')
 P(EAST-.101,-50.052,7.967,.264,.209,.161,'Lead','Hopper')

def glazed_entry():
 group('21 Darwin Walk / entrance pair')
 f=Face(DOOR,Y0,pi)
 # 1800 clear below transom. Two leaves fixed open at 90 degrees so that
 # the public sightline from the upper terrace reaches the split stair.
 f.fill(-1.146,-.917,-.156,.083,Z,4.382,'Warm','Stone jamb')
 f.fill(.917,1.173,-.156,.083,Z,4.382,'Warm','Stone jamb')
 f.fill(-EAST+DOOR,-1.146,-.16,.088,Z,4.389,'Plaster','Left pier')
 f.fill(-.917,.917,-.161,.083,3.868,4.368,'Warm','Head')
 f.fill(-.972,.972,-.193,.182,Z-.021,Z+.012,'Cill','Door sill')
 for j in range(7):f.box(0,.02+.023*j,Z+.013,1.869,.007,.004,'Nickel','Grooved threshold')
 f.box(0,-.013,3.465,1.82,.051,.658,'Tint','Fanlight')
 f.frame(0,.019,3.476,1.944,.787,.141,.061,'DarkWood','Fanlight frame')
 f.box(0,.071,3.662,1.748,.046,.29,'BlackGlass','Header')
 f.label('Darwin Building',0,.098,3.675,.147,'Paper','Transom lettering',width=1.531,depth=.0013)
 for s in (-1,1):
  f.box(s*.936,-.015,Z+HEAD*.5,.072,.139,HEAD,'DarkWood','Hinge post')
  a=f.at(s*.936,.035,-pi/2)
  a.frame(.4535,0,Z+HEAD*.5+.009,.907,HEAD-.026,.071,.063,'DarkWood','Open leaf',.003)
  a.box(.454,0,Z+HEAD*.5+.037,.811,.019,HEAD-.208,'Clear','Clear laminated glass')
  a.box(.456,0,Z+.096,.795,.058,.086,'Bronze','Foot rail')
  a.box(.456,0,Z+1.075,.816,.059,.056,'DarkWood','Push rail')
  a.box(.455,-s*.039,Z+.088,.871,.015,.086,'Bronze','Kick plate')
  for y in (-.092,.092):
   a.tube((.797,y,Z+.871),(.797,y,Z+1.327),.014,'Brass','Pull handle',9)
   for h in (.911,1.287):a.tube((.797,0,Z+h),(.797,y,Z+h),.014,'BrassLight','Boss')
  for h in (.213,1.092,1.856):
   post(*a.p(.01,-.037*s,Z+h),.013,.108,'Brass','Hinge pin',9)
  a.box(.181,0,Z+HEAD-.071,.263,.131,.074,'Graphite','Closer')
  f.tube((s*.788,-.023,Z+HEAD-.033),(s*.934,.193,Z+HEAD-.042),.01,'Steel','Closer arm')
 # Painted exterior screen. Ground-floor office visible behind the glazing.
 lo=1.981;hi=DOOR-WEST
 f.fill(1.173,lo,-.161,.079,Z,4.334,'Grey','Right pier')
 f.fill(lo,hi,-.173,.039,Z,1.947,'BuffBrick','Brick apron')
 f.fill(lo,hi,-.163,.039,3.811,4.385,'Plaster','Lintel')
 raisedbrick(f,lo,hi,.04,Z,1.924,('Gault','Gault','Weathered','CreamBrick','Honey'),'Lime','Light brick',0)
 x=(lo+hi)*.5;w=hi-lo
 f.box(x,.062,1.934,w+.019,.209,.082,'Precast','Office sill')
 f.box(x,-.044,2.894,w-.012,.023,1.824,'Clear','Office window')
 f.frame(x,.031,2.895,w+.022,1.931,.108,.066,'White','Office window')
 for i in range(1,4):
  f.box(lo+i*w/4,.054,2.912,.036,.063,1.772,'Chalk','Mullion')
 # Narrow graphite rebates keep the glazing legible against the off-white office.
 for i in range(4):
  u=lo+(i+.5)*w/4
  f.frame(u,.014,2.961,w/4-.018,1.235,.037,.021,'GreyTin','Bead')
  f.frame(u,.017,2.146,w/4-.018,.372,.044,.021,'GreyTin','Bead')
  f.box(u,-.086,2.146,w/4-.041,.018,.351,('Smoke','GreySky','Day','GreySky')[i],'Frosted lower panel')
  f.box(u,-.075,3.657,w/4-.041,.026,.132,('Sun','GreySky','LightGloss','Sun')[i],'Translucent glass')
 # Venetian blind and head track visible through the single front pane.
 f.box(x,-.147,3.611,w-.074,.114,.107,'Enamel','Venetian blind track')
 for j in range(10):f.box(x,-.141,3.542-.027*j,w-.079,.061,.013,'Bleached','Blind slat')
 for s in (-1,1):
  f.box(x+s*.661,-.113,3.44,.008,.013,.337,'Steel','Blind tape')
  f.box(x+s*.469,-.124,3.193,.011,.018,.617,'Mouse','Pull cord')
 f.box(x,.047,2.341,w-.067,.071,.058,'Chalk','Glazing rail')
 f.box(x,.041,3.579,w-.074,.058,.047,'White','Upper transom')
 for k in (-1,0,1):
  f.box(x+w*k*.3,.081,2.376,.142,.022,.021,'Steel','Opening catch')
 # Three narrow marks at the wayfinding pier. White bottom strip, dark frame,
 # orange rule and a colour-blocked event sheet echo the reference.
 for u in (1.218,1.311,1.804,1.878,1.927):
  drip(f,u,.0791,3.997,RNG.uniform(.259,.816),.057,'Stain')
 placard(f,1.571,.116,3.189,.704,.531,[('Darwin',.231,.09),('Building',.031,.09)],stripe=True)
 panel(f,1.571,.116,2.425,.704,.89,'Indigo','Event case','Graphite')
 f.box(1.571,.143,2.425,.61,.009,.8,'Arctic','Print')
 f.box(1.571,.15,2.438,.537,.009,.651,'Pink','Poster')
 a,b=1.3025,1.8395
 f.shape([(a,2.286),(b,2.725),(b,2.117),(a+.199,2.117)],.153,.157,'Indigo','Print')
 f.box(1.578,.16,2.486,.436,.006,.081,'RedInk','Accent')
 for j,w in enumerate((.312,.387,.286,.307,.219)):
  f.box(1.341+w/2,.162,2.694-j*.043,w,.005,.012,'Paper','Type')
 for j,w in enumerate((.251,.279,.163)):
  f.box(1.772-w/2,.162,2.272-j*.024,w,.005,.008,'Pink','Type')
 flyer(f,1.065,.096,2.446,.14,.227,'Indigo')
 # Projecting shallow canopy with returned drip, rails and underside joints.
 e=Face((WEST+EAST)/2,Y0,pi)
 span=EAST-WEST
 e.fill(-span/2,span/2,-.154,.167,3.94,4.37,'Canopy','Beam')
 e.fill(-span/2+.009,span/2-.009,.045,1.678,3.979,4.179,'Graphite','Suspended canopy')
 e.fill(-span/2+.002,span/2-.002,.042,1.728,4.177,4.238,'Plane','Capping')
 e.fill(-span/2+.003,span/2-.003,-.141,.031,4.216,4.379,'Lead','High flashing')
 e.fill(-span/2+.008,span/2-.008,1.647,1.706,3.922,4.183,'Canopy','Dark fascia')
 e.fill(-span/2+.006,span/2-.006,1.707,1.733,4.105,4.14,'Lead','Drip edge')
 for j in range(4):
  a=(j-1.5)*span/4
  e.box(a,.856,3.962,span/4-.013,1.563,.041,'Night' if j%2==0 else 'Canopy','Soffit')
 for x in (-1.363,0,1.363):
  e.box(x,.849,3.947,.044,1.596,.061,'Bleached','T-section')
 for x in (-2.05,.713):
  e.box(x,.934,3.927,.496,.108,.026,'Black','Inset strip')
  e.box(x,.934,3.908,.447,.079,.015,'Opal','Diffuser')
 for s in (-1,1):
  e.box(s*(span/2-.046),.855,4.067,.069,1.617,.225,'Lead','Canopy return')
  for h in (4.016,4.161):e.dot(s*(span/2-.062),1.71,h,.012,.012,'Steel','Fascia bolt',8)

def build():
 paving()
 louvres()
 dms_return()
 ramp()
 entrance_steps()
 rear_windows()
 side_door()
 porch_returns()
 glazed_entry()

