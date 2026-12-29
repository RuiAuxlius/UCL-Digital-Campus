"""25 Gordon Street, from hall to stair and lift returns.
Keep the full departmental rooms and wall art. The geometry here fits the
existing hollow core. See UCL_014.md for observed and interpreted details."""
from form import *
import maths14_parts as a
from maths14_parts import Face,levels as L,rect as b,wire as tube,block,metalpath
from math import hypot,ceil
name='Gordon Stair'
base='Landings'
ang=a.azimuth
foot=[a.origin]+[(a.origin[0]+x*cos(ang)-y*sin(ang),a.origin[1]+x*sin(ang)+y*cos(ang))for x,y in a.outline]
REPLACE=['01 Vertical circulation • level 3']
HIDE_OBJECTS=['Wayfinding.%03d'%n for n in (8,10,12,13,14)]+[
 'Edge • suCitrus','Wall light • suOpal',
 '5.001','6.001','7','8.003','8.004',
 '4.001','5.002','6.002','7.003','8.005',
 'MATHEMATICS','MATHEMATICS.001','MATHEMATICS.002','MATHEMATICS.004','MATHEMATICS.005',
 '25  GORDON STREET','25  GORDON STREET.001','25  GORDON STREET.002',
 '25   GORDON  STREET','25   GORDON  STREET.001','UCL.194','UCL.196',
 'Spindle • mpRail']
CUTS=[
 dict(objects=['Half landing • suGrey','Handrail • suBlack','Landing colour • suMango',
               'Landing colour • suBlue','Acoustic ceiling • suCoal','Lining • suNavy'],
      box=(1.06,13.81,-.04,5.34,19.351,14.94)),
 dict(objects=['Half landing • nSoot.001','Half landing • nSoot.002','Half landing • nSoot.003',
               'Accent • mpDuck','Accent • mpOxford','Accent • mpSlate','Colour panel • mpHague']+
               [n+s for n in ('Vinyl tread • mpFelt','Contrast edge • mpIvory','Top rail • mpHazel','Bottom rail • tInk')for s in('','.001','.002')]+
               ['Line light • opalWarm.%03d'%n for n in(1,2,3)],
      box=(1.066,14.,14.957,5.337,19.354,31.415)),
 dict(objects=['Floor colour • tCivic','Floor colour • tCivic.001','Floor colour • tCivic.002','Landing colour • mpSlate','Colour panel • mpHague'],
      box=(-.08,11.75,14.96,.902,13.45,31.67)),
 # Old pair of lifts on the west arm had nothing beneath it. Group 12
 # also holds the corridor prints, curved diagrams and fourth-floor crest.
 dict(collections=['12 Mathematical artwork'],box=(-10.15,10.33,15.,-5.695,11.56,31.47)),
 dict(collections=['12 Mathematical artwork'],box=(1.09,14.04,15.,5.29,14.13,24.11))]
# Use the exact hinges, brass fittings and type from the threshold.
palette={
 'terrazzo':dict(GreyStone='696662',DustStone='827e76',ClayStone='766e64'),
 'linoleum':dict(StairBlue='273850',LandingBlue='24364a',LinoBlack='282b30',Warmfloor='a89480'),
 'wood':dict(Chestnut='64402e',WallOak='bb9164',Tea='3f2920'),
 'paint':dict(Case='e7e3d6',Soft='d3cbb8',Capping='bcb8aa',Pale='e8e8df',Gloss='eeece6',
              Half='aeaaa3',Wash='84b7b7',Bay='698a87',Smoke='706f64',OfficeGreen='55594a',
              Charcoal='303235',Ink14='22232e',FloorGrey='85827b'),
 'metal':dict(LiftBronze='7e7160',Steel14='a6aba9',Satin='8e8981',Verdigris='767872',
              Bracket='47423c',Wheel='2a2927',Socket='9c8d6b',BlackBar='25232a',Raw='cac2ab'),
 'light':dict(Whisper='fff5de',LCD14='ed925f',Exit14='b2e6ce'),
 'fabric':dict(Seat14='922f43',Hessian='b7ac99',Pine='474e44',Paper14='e6e0ca'),
 'sign':dict(Black14='161921',White14='fcf8ef',Teal14='0b6753',Red14='c4453b',Wheat14='e9bc5c',
              Royal='293154',Ice='9bbdcd',Photo='c7d1d2'),
 'glass':dict(Glazed14='c2cbcf')}
for cat,swatches in palette.items():a.finish(cat,**swatches)
MATERIALS=a.MATERIALS
# Lower Union, upper department and the tall transition above Phineas.
x0,x1,x2,x3=1.064,2.448,3.974,5.347
y0,y1,y2=14.223,16.855,18.544
cx=(x1+x2)/2
X1=(x0+x1)/2;X2=(x2+x3)/2;Y=(y1+y2)/2
def counts(i):return (9,6,9) if i==3 else (7,5,7)if i==7 else (8,5,8)
def turns(i):
 n,m,k=counts(i);h=(L[i+1]-L[i])/(n+m+k)
 return L[i]+h*n,L[i+1]-h*k
def gr(sub):g.group('174 Gordon Stair / '+sub)
def quarter(x,y,z,rad,r,begin,end,mat,tag='Quarter turn',steps=6):
 pts=[(x+rad*cos(begin+(end-begin)*j/steps),y+rad*sin(begin+(end-begin)*j/steps),z)for j in range(steps+1)]
 metalpath(pts,r,mat,tag,10)
def exit_sign(f,z,l=0):
 f.b(l,.046,z,.346,.101,.159,'Black14','Exit box',.003)
 f.b(l,.1,z,.321,.012,.137,'Teal14','Glass legend')
 f.b(l-.084,.111,z,.073,.009,.109,'Exit14','Exit door')
 for p,q in [((-.091,.032),(-.073,.012)),((-.073,.016),(-.099,-.009)),((-.099,-.009),(-.122,.001)),((-.083,-.001),(-.065,-.023)),((-.065,-.023),(-.066,-.046))]:
  f.tube((p[0]+l,.121,z+p[1]),(q[0]+l,.121,z+q[1]),.007,'Teal14','Running man',5)
 f.label(.046+l,.112,z-.017,'Exit',.058,'Exit14',.006,0)
def dial(f,x,z,w=.122):
 f.b(x,.053,z,w,.034,.247,'Satin','Call plate',.004)
 for s in(-1,1):
  f.disk(x,.076,z+s*.094,.005,.006,'Charcoal','Fixing',6)
 f.disk(x,.081,z,.026,.015,'Black14','Call ring',14)
 f.disk(x,.086,z,.018,.011,'Steel14','Call button',12)
 f.shape([(x-.008,z-.003),(x+.008,z-.003),(x,z+.007)],.085,.088,'Wheel','Call key')
def lift(f,u,z,num,single=False):
 # Paired side-opening cabinet leaves have distinct bronze tracks and
 # recessed stainless skins. Set the edge in front of the existing wall.
 w=.877 if single else .809
 f.b(u,.017,z+1.085,w+.157,.045,2.17,'Wheel','Lift opening')
 for s in(-1,1):
  f.b(u+s*(w/2+.035),.053,z+1.09,.069,.096,2.178,'Steel14','Trimmer',.004)
  f.b(u+s*(w*.25+.003),.047,z+1.043,w*.5-.007,.039,2.048,'Satin' if s==1 else 'Steel14','Steel panel',.002)
  f.b(u+s*(w*.25),.069,z+.099,.5*w-.008,.006,.143,'LiftBronze','Rub marks')
  f.b(u+s*(w*.5-.012),.071,z+1.069,.009,.006,2.112,'Verdigris','Compression seal')
 f.b(u,.057,z+2.131,w+.157,.097,.118,'Steel14','Head',.003)
 for k in range(3):
  f.b(u,.068+.042*k,z+.014,w+.047,.034,.029,'LiftBronze'if k==1 else'Wheel','Track')
 f.b(u,.054,z+2.297,.241,.049,.147,'Charcoal','Indicator',.004)
 f.label(u,.082,z+2.261,str(num)if num else 'G',.102,'LCD14',.012,0)
def guard(A,B,inner,public=False,open_side=True):
 # Rails run along the pitch line with a wall return or an enamel picket
 # on the well side. Preserve a rounded, graspable underside at the nose.
 x,y,z=A;X,Y,Z=B;d=hypot(X-x,Y-y);u=(X-x)/d;v=(Y-y)/d
 def pt(t,l=0.,h=0.):return x+(X-x)*t-v*l,y+(Y-y)*t+u*l,z+(Z-z)*t+h
 def rod(t,j,a,b,rad,mat,tag,n=8):tube(pt(t,0.,a),pt(j,0.,b),rad,mat,tag,n)
 hue='BlackBar'if public else'Chestnut'
 if not open_side:
  rod(.0,1.,.895,.895,.031,hue,'Handrail',12)
  for j in range(4):
   t=(j+.34)/3.68
   tube(pt(t,0,.895),pt(t,0,.792),.01,'Bracket','Saddle',8)
   tube(pt(t,0,.796),pt(t,inner*.087,.796),.013,'Bracket','Saddle',8)
   tube(pt(t,inner*.083,.796),pt(t,inner*.1,.796),.033,'Steel14','Fixing',10)
  for t in (0.,1.):tube(pt(t,0,.895),pt(t,inner*.09,.895),.031,hue,'Wall return',10)
  return
 N=ceil(d/.111)
 rod(0,1,.088,.088,.019,'Gloss','Base rail')
 rod(0,1,.875,.875,.022,'Soft','Rail shoe')
 rod(0,1,.92,.92,.039,hue,'Polished palm rail',12)
 for j in range(N+1):
  t=j/N;w=.048 if j in(0,N)else .024
  b(*pt(t,0,.442),w,w*1.233,.887,'Gloss','Enamel spindle',atan2(v,u),.002)
  if j in(0,N):
   b(*pt(t,0,.073),w+.023,w+.024,.157,'Steel14','Socket')
   b(*pt(t,0,.808),w+.01,w+.01,.032,'Socket','Ferrule')
def pitch(i,idx,A,B,width,n,rounded=False):
 x,y,z=A;X2,Y2,Z=B;dx=X2-x;dy=Y2-y;run=hypot(dx,dy);a0=atan2(dy,dx)
 u=dx/run;v=dy/run;k=run/n;h=(Z-z)/n
 def xyz(t,l,z):return(x+u*t-v*l,y+v*t+u*l,z)
 def flat(t,l,H,w,d,T,m,tag,r=0):b(*xyz(t,l,H),w,d,T,m,tag,a0,r)
 # Continuous underside to the flights, not a stack of floating slabs.
 cross=Face(x+v*width/2,y-u*width/2,a0)
 cross.shape([(.0,z-.164),(run,Z-.164),(run,Z+.027),(.0,z+.027)],-width,0,'Case','String soffit')
 for j in range(n):
  H=z+h*(j+1);t=j*k
  blue=i==0 and idx==0
  mat='StairBlue'if blue else ('DustStone' if (i+2*j)%7==3 else 'GreyStone')
  flat(t+.5*k,0,H-h*.513,k+.001,width,h*1.026,'GreyStone','Concrete infill')
  if rounded and j<2:
   # The first two steps wrap the newel. The foremost tread protrudes
   # slightly into the lower landing and bends round to the right.
   r=.118 if j==0 else .083;d=.126 if j==0 else .062
   for ofs,T,ma in ((.021,h-.02,'StairBlue'),(.0,.029,'StairBlue')):
    outline=[(t-.016,width/2),(t-.016,-width/2-d+r)]
    outline+=[(t-.016+r-r*cos(q*pi/16),-width/2-d+r-r*sin(q*pi/16))for q in range(1,9)]
    outline.extend([(t+k,-width/2-d),(t+k,width/2)])
    poly=[xyz(t,l,0)[:2]for t,l in outline]
    g.prism('Scroll tread',poly,H-ofs-T,H-ofs,a.k(ma),.003)
   tube(xyz(t-.016,width/2,H-.01),xyz(t-.016,-width/2-d+r,H-.01),.013,'Raw','Returned nosing',8)
   for h0,r0,m0 in ((.011,.012,'Raw'),(.024,.005,'Wheel')):
    pts=[xyz(t-.016+r-r*cos(q*pi/16),-width/2-d+r-r*sin(q*pi/16),H-h0)for q in range(9)]
    metalpath(pts,r0,m0,'Returned nosing',8)
  else:
   flat(t+.5*k-.009,0,H-.014,k+.012,width,.032,mat,'Tread',.003)
   flat(t-.003,0,H-h*.54,.017,width,h-.029,mat,'Riser')
  if blue:
   flat(t+.002,0,H+.002,.052,width-.014,.009,'Raw','Pale tread insert')
   flat(t-.021,0,H-.019,.013,width-.008,.039,'Steel14','Face of nosing')
   for q in (.009,.018):flat(t+q,0,H+.007,.003,width-.035,.002,'Bracket','Anti-slip rib')
  else:
   flat(t-.009,0,H-.011,.012,width-.012,.021,'ClayStone','Worn arris')
   for q in (.031,.044,.057):flat(t+q,0,H+.0005,.005,width-.035,.002,'Smoke','Incised groove')
 # With a clockwise winding the well is always on the right.
 for side in (-1,1):
  inner=side==-1
  railx=(width/2-(.062 if inner else .086))*side
  public=i<3
  if not inner and i>=4 and idx in(0,2):continue
  guard(xyz(0,railx,z+h*.67),xyz(run,railx,Z),side,public,inner and i>=4)
 # Small raking skirting, fitted tightly to the outside wall.
 for side in ((1,-1) if i<4 else (1,)):
  f=Face(*xyz(0,side*(width*.5-.014),0)[:2],a0)
  f.shape([(0,z-.06),(run,Z-.065),(run,Z+.138),(0,z+h+.128)],-.016,.018,'Gloss','Raking skirting')
def stair(i):
 gr('%02d  •  '%i+('From the Students’ Union' if not i else 'From '+str(i))+' to '+str(i+1))
 n,m,k=counts(i);z=L[i];Z=L[i+1];p,q=turns(i)
 pitch(i,0,(X1,y0,z),(X1,y1,p),x1-x0,n,i==0)
 pitch(i,1,(x1,Y,p),(x2,Y,q),y2-y1,m)
 pitch(i,2,(X2,y1,q),(X2,y0,Z),x3-x2,k)
 # True quarter landings. Behind them the riser enclosure carries the
 # condensate pipe, vertical power and an access grille above each light.
 for left,right,h in [(x0,x1,p),(x2,x3,q)]:
  block(left,right,y1,y2,h-.209,h-.022,'Case','Turn soffit')
  block(left,right,y1,y2,h-.022,h,'LandingBlue'if i==0 and left==x0 else'GreyStone','Mid-landing')
  for x in (left+.012,right-.012):
   if x<1.15 or x>5.2:block(x-.017,x+.017,y1,y2,h,h+.124,'Pale','Skirting')
  block(left,right,y2-.026,y2,h,h+.117,'Pale','Skirting')
  if i<4:
   h1,h2=left+.081,right-.081
   tube((h1,y2-.084,h+.911),(h2,y2-.084,h+.911),.031,'BlackBar','Return rail',10)
   for x in(h1+.101,h2-.101):
    tube((x,y2-.084,h+.911),(x,y2,h+.883),.014,'BlackBar','Bracket')
 if i>=4:
  # The broad palm rail rises very slightly while it rounds each quarter.
  for c0,c1 in ((x1,p),(x2,q)):
   d=1 if c0==x1 else -1
   xx=c0-.062*d;yy=y1+.062
   B=1 if d>0 else -1
   r=.062
   start=pi if d>0 else 0.
   t=1 if d<0 else -1
   pts=[(c0+r*cos(start+t*j*pi/14),y1+r*sin(start+t*j*pi/14),c1+.92+(j if d>0 else 7-j)/7*.67*(q-p)/m) for j in range(8)]
   metalpath(pts,.039,'Chestnut','Gooseneck',12)
   tube((xx,y1,c1-.02),(xx,y1,c1+.917),.031,'Gloss','Newel post',10)
 # Full-height, accessible service cupboard with a flush grille and raceway.
 block(x0-.032,x3+.019,y2,19.05,z-.008,Z,'Pale'if i>0 else 'Case','Shaft return')
 for x in(x0+.096,x3-.102):
  tube((x,y2-.058,z),(x,y2-.058,Z),.034,'Soft','Enamel pipe',10)
  for u in(.249,1.634,2.431):tube((x,y2-.058,z+u),(x,y2-.058,z+u+.039),.043,'Capping','Pipe clip',10)
 f=Face(cx,y2)
 f.b(0,.023,(p+q)*.5+1.815,1.284,.055,.319,'Capping','Return air')
 f.b(0,.053,(p+q)*.5+1.815,1.141,.016,.24,'Smoke','Duct')
 for j in range(7):f.b(0,.069,(p+q)/2+1.709+j*.035,1.139,.032,.018,'Soft','Louvre')
 for kx in(-.381,0,.381):f.b(kx,.081,(p+q)/2+1.812,.017,.017,.245,'Capping','Stiffener')
 h0=(p+q)*.5+2.307
 f.b(0,.067,h0,1.463,.147,.129,'Capping','Batten')
 f.b(0,.133,h0-.016,1.407,.111,.081,'Whisper','Opal glass',.014)
 # Face the incoming flight and keep the sign clear of the handrail.
 at=X1-cx+.074
 f.b(at,.032,p+1.717,.412,.076,.523,'Royal','Landing sign',.007)
 f.label(at,.079,p+1.692,str(i+1),.236,'White14',.02,.002)
 f.label(at,.079,p+1.564,'UP',.065,'Wheat14',.047,0.)
 # Finish the lower landings with the quiet pale lining visible in the
 # photographs. Artwork on the upper walls remains in its own collection.
 if i<=3:
  for sx,side in ((1,x0),(-1,x3)):
   line=Face(side,16.34,pi/2*sx)
   line.b(0,-.023,(z+Z)*.5,4.49,.075,Z-z,'Wash' if i==0 and sx==1 else 'Case','Stair lining')
   line.b(1.996*sx,.021,(z+Z)*.5,.074,.036,Z-z,'Pale','Corner bead')
  if i==0:
   case=Face(x0+.024,15.439,pi/2)
   case.b(0,.029,2.251,1.375,.057,1.087,'Tea','Poster case',.006)
   case.b(0,.065,2.251,1.296,.02,1.022,'Black14','Felt board')
   for j in(-1,0,1):
    x=.401*j
    case.b(x,.078,2.223,.353,.009,.793,('Ice','Hessian','Pine')[j+1],'Print')
    case.b(x,.087,2.493,.287,.011,.104,'Royal','Masthead')
    case.b(x,.086,2.183,.279,.008,.287,('Ink14','Red14','Wash')[j+1],'Photograph')
    for l in range(4):case.b(x-.011,.093,1.902+l*.03,.209+.033*(l%2),.008,.008,'White14','Schedule')
   case.b(0,.111,2.255,1.268,.006,1.013,'Glazed14','Glass case')
   for a1 in (-1,1):
    case.b(.662*a1,.077,2.251,.037,.073,1.101,'Chestnut','Picture moulding')
    case.b(0,.077,2.251+.531*a1,1.351,.073,.036,'Chestnut','Picture moulding')
 # Central well. The main lift ends at the Union. Its enclosure continues
 # to the transition landing with a solid cap below the open upper stair.
 if i<4:
  block(x1+.007,x2-.007,y0,16.817,z-.019,Z,'Case','Lift enclosure')
  face=Face(cx,y0)
  face.b(0,.017,(z+Z)/2,x2-x1,.036,Z-z,'Wash'if i==0 else 'Pale','Lift facade')
  face.b(0,.035,z+.063,x2-x1,.033,.126,'Wheel','Skirting')
  lift(face,.124,z,i,True)
  dial(face,-.525,z+1.117)
  face.b(-.513,.058,z+1.65,.277,.042,.201,'Black14','Braille sign')
  face.label(-.519,.082,z+1.598,'G' if not i else str(i),.117,'White14',0,0)
  if i==0:
   # Under-stair enclosure. Retain floor clearance at the service door.
   block(x2,x3,y0+.12,y1,.073,q-.182,'Case','Store room')
   Face(x3,y0,pi/2).shape([(.0,q-.192),(y1-y0,q-.192),(y1-y0,q-.149),(.0,Z-.147)],-(x3-x2),0,'Case','Cupboard soffit')
   store=Face(X2,y0+.093)
   store.b(0,.021,1.163,.976,.099,2.179,'Charcoal','Under-stair store')
   store.b(0,.069,1.169,.878,.034,2.064,'OfficeGreen','Service door')
   store.b(0,.092,.21,.872,.019,.188,'Steel14','Kick plate')
   store.disk(.356,.136,1.123,.043,.041,'Satin')
   store.tube((.356,.176,1.123),(.179,.176,1.123),.018,'Steel14','Lever',10)
   store.disk(.0,.093,1.733,.085,.017,'Royal')
   store.label(.0,.099,1.722,'Keep shut',.021,'White14',.01,0.)
 if i>=4:
  # Guard the rectangular opening on the main landing.
  guard((x1-.062,y0,z+.038),(x2+.062,y0,z+.038),-1)
  for x in(x1-.062,x2+.062):
   tube((x,y0,z+.917),(x,y0,z+1.056),.038,'Chestnut','Ramp return',10)
  if i==7:
   guard((x0+.064,y0,Z),(x2+.071,y0,Z),1)
   tube((x0+.064,y0,Z+.923),(x0+.064,y0+.173,Z+.923),.039,'Chestnut','Wall return')
 if i==0:
  block(1.03,5.633,13.255,14.221,.079,.1,'LandingBlue','Entrance mat')
  block(.923,1.06,13.26,14.24,.075,3.066,'Wash','Inner return')
  block(5.389,5.697,13.26,14.23,.076,3.061,'Case','Landing lining')
  block(.972,5.696,13.276,14.259,3.011,3.179,'Case','Foyer ceiling edge')
  exit_sign(Face(1.752,14.089),2.779)
def chair(f,z):
 # The red stacking chair near the radiator. A bent frame with separate
 # black stops, tapered backrest and rolled edge.
 for s in(-1,1):
  v=s*.209
  for d in(.043,.411):
   f.tube((v,d,z+.023),(v*.919,d+.009,z+.451),.013,'Steel14','Chrome tube',9)
   f.tube((v,d,z+.019),(v,d,z+.043),.017,'Wheel','Ferrule')
  f.tube((v*.92,.443,z+.407),(v*.92,.059,z+.407),.014,'Steel14','Rail',9)
  f.tube((v*.91,.102,z+.397),(v*.91,.038,z+.779),.012,'Steel14','Back',9)
 f.b(0,.257,z+.457,.463,.445,.072,'Seat14','Seat',.026)
 f.b(0,.109,z+.7,.445,.097,.287,'Seat14','Backrest',.033)
 for d in(.115,.374):f.tube((-.206,d,z+.417),(.206,d,z+.417),.012,'Steel14','Brace')
def directory(f,z,i):
 f.b(0,.026,z+1.533,.637,.054,1.175,'Charcoal','Degree directory',.004)
 f.label(-.079,.056,z+2.,'25 Gordon Street',.043,'White14',.001,0)
 f.label(.212,.057,z+1.99,str(i),.135,'White14',.004,0)
 f.label(-.084,.059,z+1.932,'UCL Mathematics',.034,'Photo',.003,0)
 for r,(n,txt) in enumerate(((8,'Offices'),(7,'Seminar rooms'),(6,'Departmental office'),(5,'500 and 505'),(4,'Tutorial rooms'),(3,'Phineas'),(0,'Gordon Street'))):
  h=z+1.833-.114*r
  col='Wheat14'if i==n else 'White14'
  f.b(0,.058,h+.056,.531,.006,.004,'Capping','Ruling')
  f.label(-.227,.061,h-.016,str(n) if n else 'G',.052,col,.0,0)
  f.label(.039,.061,h-.009,txt,.032,col,.007,0,limit=.402)
 f.label(.203,.061,z+.984,'UCL',.043,'White14',.03,0)
def notice(f,z,num):
 f.b(0,.036,z+1.553,1.545,.069,1.025,'Black14','Display rail',.005)
 f.b(0,.074,z+1.55,1.459,.012,.957,'Pine','Board')
 f.label(0,.085,z+1.916,'MATHEMATICS',.065,'Paper14',.077,0)
 for j in range(4):
  v=(j-1.5)*.342
  f.b(v,.088,z+1.498+.013*(j%2),.311,.016,.571,'Paper14','Notice')
  f.b(v,.1,z+1.746,.31,.009,.07,('Royal','Wheel','Red14','Bay')[(j+num)%4],'Heading')
  if j==2:
   for l in range(8):
    f.b(v-.017,.1,z+1.293+.038*l,.213+.029*cos(1.4*l),.011,.009,'Bracket','Events')
  else:
   f.b(v,.103,z+1.525,.234,.011,.216,'Photo' if j!=1 else 'Ink14','Graph')
   for s in(-1,1):
    for l in range(14):
     def pt(t):return v-.095+.19*t,.115,z+1.525+.061*cos(t*pi*(j+2)+num)*s
     f.tube(pt(l/14),pt((l+1)/14),.004,'Wheat14' if s==1 else 'Red14','Curve',4)
  for k in range(3):f.b(v-.021,.104,z+1.265+k*.036,.154+.037*(k%2),.009,.013,'Smoke','Rule')
  f.disk(v+.12,.11,z+1.785,.009,.01,'Raw','Map tack',7)
def gates(i,x,y,Y,z,t):
 # Smoke doors held fully open, with closers, middle vision strips,
 # tubular pulls, perforated kick strips and the emergency lamp.
 h=2.262;w=Y-y
 b(x,(y+Y)/2,z+(h+t)*.5,.17,w,t-h,'Case','Transom')
 b(x,(y+Y)/2,z+h-.019,.188,w,.089,'Charcoal','Door head')
 leaf=(Y-y-.192)*.5
 for side in(-1,1):
  yo=(y+.071)if side<0 else(Y-.071)
  b(x,yo,z+1.107,.161,.127,2.21,'Gloss','Jamb')
  # The open leaf points away from the centre of the landing on each side.
  face=Face(x+(.132+leaf*.5)*(1 if x>0 else -1),yo-side*.094,pi if side<0 else 0)
  face.b(0,0,z+.411,leaf,.055,.812,'Charcoal','Lower rail')
  face.b(0,0,z+1.976,leaf,.055,.438,'Charcoal','Upper rail')
  for j in(-1,1):
   face.b(j*(leaf+.209)*.25,0,z+1.286,(leaf-.209)*.5,.056,.943,'Charcoal','Door stile')
   face.b(.123*j,.013,z+1.286,.037,.072,.969,'Steel14','Vision trim')
  face.b(0,0,z+1.286,.213,.011,.947,'Glazed14','Vision light')
  face.b(0,.034,z+.148,leaf-.011,.016,.241,'Steel14','Kick plate')
  face.b(0,.047,z+2.081,.328,.089,.061,'Satin','Closer')
  face.tube((-.138,.091,z+2.098),(-.35,.12,z+2.133),.017,'Steel14','Closer arm')
  face.disk(0,.044,z+1.911,.058,.017,'Royal','Fire door')
  face.label(0,.048,z+1.902,'Fire door',.017,'White14',.001,0.)
  for t0 in(.809,1.304):face.tube((.297,.022,z+t0),(.297,.123,z+t0),.011,'Steel14','Handle end',7)
  face.tube((.297,.123,z+.809),(.297,.123,z+1.304),.014,'Steel14','Pull',10)
 exit_sign(Face(x-.088 if x>0 else x+.088,(y+Y)/2,-pi/2 if x>0 else pi/2),z+2.407)
def landing(i):
 gr('%02d  •  Lift lobby and corridors'%i)
 z=L[i];hi=i>=7
 cw=.966 if hi else .994
 y=8.989 if hi else 9.39;Y=11.164 if hi else 11.421
 t=(L[i+1]-z-.249) if i<8 else 2.691
 # Lift pair rises on the axis of the ground floor. Faces turn 90° off
 # the long corridor. The lift cars themselves stop in the ground study.
 f=Face(1.05,0,pi/2)
 block(.78 if hi else .011,1.05,11.044,13.851,z-.019,z+t,'Case','Lift bank')
 block(.78 if hi else .011,1.069,11.021,11.086,z,z+t,'Pale','Return strip')
 for u in (11.679,12.886):
  lift(f,u,z,i)
 dial(f,12.294,z+1.119)
 f.b(12.293,.042,z+1.624,.16,.021,.171,'LiftBronze','Landing plate',.002)
 f.label(12.293,.06,z+1.581,str(i),.097,'White14',.01,.001)
 f.b(12.371,.019,z+2.531,2.653,.044,.157,'Royal','Header')
 f.label(12.22,.045,z+2.496,'UCL Mathematics',.109,'White14',.019,.001)
 f.label(13.383,.045,z+2.496,str(i),.119,'Wheat14',.011,.001)
 if i!=8:
  directory(Face(5.549,12.612,-pi/2),z,i)
  c=Face(5.536,11.651,-pi/2)
  c.b(0,.034,z+1.07,.089,.058,2.14,'Pale','Conduit')
  c.b(0,.068,z+1.348,.163,.121,.148,'Red14','Fire point',.01)
  c.b(0,.132,z+1.344,.114,.011,.067,'White14','Frangible centre')
 # Resilient surface to the landing, charcoal edging and thresholds.
 block(1.056,5.587,Y-.004,y0,z+.001,z+.013,'LandingBlue','Landing vinyl')
 block(1.063,5.561,13.986,14.184,z+.013,z+.016,'LinoBlack','Margin')
 block(.76,1.071,11.016,11.064,z+.01,z+.137,'Black14','Skirting')
 for sx in (5.453,):
  block(sx,sx+.102,Y,14.194,z+.013,z+.016,'LinoBlack','Margin')
 if i<7:
  block(5.539,5.566,11.533,14.024,z,z+.157,'Wheel','Skirting')
  block(5.526,5.571,11.522,14.017,z+.832,z+.939,'Wheel','Crash rail',.007)
 # A narrow band of carpet, piers, seams and continuous service runs
 # tie each arm together. Existing classroom thresholds remain open.
 surface='Hessian' if i in(4,6) else 'LandingBlue' if i==5 else 'LinoBlack'
 lo,hiX=(-12.41,11.558) if hi else (-13.418,13.393)
 block(lo,hiX,y,Y,z+.001,z+.01,surface,'Corridor')
 for xx in (1.614,5.181):
  block(xx-.02,xx+.02,y,Y,z+.01,z+.014,'Satin','Door plate')
 for n0 in range(-12,12,2):
  if n0+1<hiX:block(n0-.003,n0+.003,y,Y,z+.01,z+.011,'FloorGrey','Sheet seam')
 # Clear of suspended lights and the lintel to the lecture theatres.
 height=z+t
 for ey,sg in ((y+.17,1),(Y-.127,-1)):
  b((lo+hiX)*.5,ey,height-.046,hiX-lo,.146,.092,'Soft','Cable trunk')
  b((lo+hiX)*.5,ey,height-.094,hiX-lo,.164,.021,'Pale','Clip-on cover')
  if sg==1:
   for k in range(2):
    sy=ey+sg*(.146+.057*k)
    tube((lo,sy,height-.087),(hiX,sy,height-.087),.021,'Case','Service pipe',9)
    for xx in range(-12,12,2):
     tube((xx,sy,height-.087),(xx+.034,sy,height-.087),.027,'Capping','Pipe collar',8)
  for x in range(-12,12,2):
   b(x,ey,height-.105,.037,.175,.023,'Capping','Screw strap')
 for to in (-.793,-.202,.389):
  b((lo+hiX)*.5,(y+Y)*.5+to,height-.013,hiX-lo,.018,.021,'Capping','Suspension T')
 for xx in range(-12,12):
  b(xx,(y+Y)*.5,height-.011,.017,Y-y,.018,'Capping','Suspension T')
 for x in (-6.72,2.135,9.864):
  g.cyl('Ceiling pod',(x,(y+Y)*.5,height-.049),.081,.079,a.k('Pale'),14)
  g.cyl('Smoke sensor',(x,(y+Y)*.5,height-.098),.056,.028,a.k('Capping'),12)
 if i in(4,5,6):
  # Group of chairs and radiator where the old disconnected lifts stood.
  notice(Face(-8.107,Y),z,i)
  if i!=5:chair(Face(-8.404,Y-.027),z+.009)
  b(-9.127,Y-.048,z+.344,.762,.091,.619,'Case','Radiator',0,.004)
  for j in range(17):b(-9.467+.043*j,Y-.101,z+.374,.018,.045,.51,'Pale','Pressed fin')
  for side in(-.342,.342):
   tube((-9.127+side,Y-.033,z+.048),(-9.127+side,Y-.033,z+.285),.013,'Soft','Pipe',8)
  f=Face(-6.688,Y)
  f.b(0,.026,z+1.28,.102,.058,2.56,'Pale','Electrical run')
  f.b(0,.089,z+1.171,.108,.086,.116,'Gloss','Light switch',.004)
  f.b(0,.137,z+1.172,.051,.023,.046,'Soft','Rocker',.006)
 if hi:
  notice(Face(-8.697,Y),z,i)
  chair(Face(-8.655,Y-.022),z+.018)
 if i<7:
  # Existing door heads and classroom openings determine where fire
  # leaves can be stowed without crossing the walking paths.
  if i==6:gates(i,4.481,y,Y,z,t)
  if i==5:gates(i,-4.421,y,Y,z,t)
  if i==4:gates(i,-4.421,y,Y,z,t)
 # Old corridor level heads remain fixed at their observed axis.
 for x,sign in ((-4.421,-1),(4.481,1)):
  if i in (4,5,6):
   f=Face(x-.158*sign,(y+Y)*.5,pi/2 if sign<0 else -pi/2)
   f.b(0,.02,z+t-.226,1.429,.045,.204,'Ink14','Blade sign')
   s=({4:('Research','Common room'),5:('500    503','502    505'),6:('606    610','Offices')})[i][int(sign>0)]
   f.label(0,.047,z+t-.256,s,.092,'White14',.023,.001)
   f.shape([(-.568,z+t-.221),(-.489,z+t-.151),(-.489,z+t-.291)],.045,.05,'Wheat14','Chevron')
def build():
 for n in range(8):stair(n)
 for n in range(4,9):landing(n)
def lights():
 # Retained lamps serve the landings. The extra lamp is on the other
 # side of the lift shaft, out of view behind the diffuser.
 return [('Stair flight '+str(i),(X1,15.621,L[i+1]+.466),.84,1.81,49.,(1.,.945,.86))for i in range(4)]
REFRAME={
 501:((3.128,-6.14,1.716),(.11,1.293,2.313),20.5),
 502:((.018,.734,1.691),(.607,4.344,1.52),18.4),
 506:((1.895,10.433,1.69),(2.141,14.748,1.627),21.3),
 539:((1.749,14.473,16.883),(2.826,17.642,17.169),20.5),
 1442:((3.246,17.838,18.456),(1.158,17.697,18.292),23.5),
 1454:((4.712,11.779,20.197),(1.131,12.223,19.837),21.6)}
def cameras():
 return [
  (2360,'Stair off the Union lobby',(2.491,10.834,1.719),(2.141,14.748,1.627),21.3),
  (2361,'Blue risers',(1.763,14.551,2.009),(2.237,17.483,2.741),19.),
  (2362,'Returning to the first floor',(4.393,17.862,3.728),(4.67,14.323,4.052),21.3),
  (2363,'Stair and light well',(1.788,17.739,17.996),(3.467,15.534,18.029),19.6),
  (2364,'Mathematics • fourth floor',(4.376,13.644,16.669),(2.127,9.361,16.492),19.1),
  (2365,'Mathematics • lifts on 5',(4.703,12.839,20.15),(1.113,12.222,19.912),22.2),
  (2366,'Mathematics • towards LT 500',(1.982,10.284,20.167),(-6.304,10.472,19.92),22.7),
  (2367,'Mathematics • office passage',(-4.652,10.249,23.6),(-10.132,10.63,23.408),22.),
  (2368,'Looking down from level 7',(2.996,13.295,27.01),(3.191,16.116,24.931),21.9),
  (2370,'Staircase from level 4',(3.101,11.025,16.676),(2.854,15.591,17.167),17.7),
  (2369,'Upper return',(1.806,15.413,24.329),(2.446,17.661,25.041),20.5)]
