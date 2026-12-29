"""Transparent East gallery, entrance, gates and steel stair."""
from making15_parts import *
from making15_elevation import fins,MULLION,APRON
WIDE=-.14
S0,S1=1.322,4.952
XLOW,XHIGH,DECK=3.008,1.908,(RAMP+F1)*.5
NSTEP=14
def slot(f,u,d,z):
 f.b('Reader',u,d,z,.093,.047,.203,'Ebony',.014)
 f.b('Status',u,d+.024,z+.052,.055,.013,.01,'Read')
 f.disk('Contactless',u,d+.026,z-.037,.021,.003,'Silver')
def planter(x,y,w,d,shape=0,h=.622):
 box('Recessed plinth',x,y,.064,w-.123,d-.115,.098,'Soot')
 if shape:
  box('Corten planter',x,y,h*.5+.06,w,d,h-.08,'Rust',.009)
  for i in range(14):
   u=x+RNG.uniform(-.43,.43)*w
   l=RNG.uniform(.073,.76)*h
   box('Water trail',u,y-d/2-.002,h+.02-l/2,RNG.uniform(.01,.046),.006,l,'Oxide')
 else:
  for i in range(5):box('Slatted edge',x,y,.121+i*(h-.076)/5,w,d,(h-.076)/5-.009,('Lip','End','Oak','Walnut','Board')[i],.004)
  for s in (-1,1):
   for t in (-1,1):box('Tie',x+w*.34*s,y+d*.5*t,h*.5+.041,.023,.101,h-.08,'Soot')
 box('Mulch',x,y,h+.02,w-.124,d-.124,.061,'Earth')
 for i in range(round(w*d*49)):
  a=x+RNG.uniform(-.414,.414)*w;b=y+RNG.uniform(-.407,.407)*d
  r=RNG.uniform(.116,.296)
  length=RNG.uniform(.149,.373)
  key=RNG.choice(('Spring','Moss','Moss','Dry','GreyGreen','Sage','Sage2'))
  for j in range(5):
   az=j*tau/5+i*3.;p=(a,b,h+.045)
   v=[p]
   for t in (.47,.76):
    for s in (-1,1):
     v.append((a+cos(az)*r*t+s*sin(az)*.025,b+sin(az)*r*t-s*cos(az)*.025,h+.046+length*sin(2.409*t)))
   v.append((a+cos(az)*r,b+sin(az)*r,h+.046+length*.51))
   poly('Groundcover',v,[(0,1,2),(1,3,4,2),(3,5,4)],key)
 if shape:
  tree=RNG.getstate()
  def branch(p,angle,high,r,level):
   end=(p[0]+cos(angle)*high*(.207 if level==3 else .85),p[1]+sin(angle)*high*(.214 if level==3 else .67),p[2]+high)
   tube('Branch',p,end,r,'Board',6,max(.003,r*.55))
   if level:
    for i in range(4):
     branch(end,angle+1.79*i+.32,high*RNG.uniform(.53,.74),r*.546,level-1)
   else:
    for i in range(3):
     t=angle+i*tau/3
     q=(end[0]+.12*cos(t),end[1]+.09*sin(t),end[2]+.06)
     poly('New growth',[end,q,(q[0]-.045*sin(t),q[1]+.033*cos(t),q[2]+.075)],[(0,1,2)],RNG.choice(('Sage','Dry','Sage2','Fernleaf')))
  branch((x,y,h+.039),1.,.737,.032,3);RNG.setstate(tree)
def outside():
 layer('06 • Street / rising approach and limestone rail')
 # At street level the bounding OSM projection follows the face of this rail.
 rail=-2.279;x=-.034
 block('Entrance apron',-3.701,3.681,rail+.044,.186,-.116,RAMP,'Screed3')
 for s in (-1,1):
  # slight opposing ramp faces approach from both sides
  pts=[(3.677*s,-.038),(5.741*s,-.038),(5.741*s,G),(3.677*s,RAMP)]
  face.profile('Ramp',pts,-.159,-rail-.039,'Screed2',.002)
  for i in range(15):
   x=s*(3.719+.134*i);h=RAMP-.061*(abs(x)-3.677)/2.064
   box('Ramp edge course',x,rail+.123,h-.032,.128,.157,.067,'Carbone')
  for j in range(2):
   x=s*(1.848+.173*j);box('Granite seam',x,-1.061,RAMP+.001,.004,1.89,.002,'Stone')
 block('Rail bed',-3.748,3.676,rail-.167,rail+.197,-.111,.164,'Stain')
 for i in range(7):
  x=-3.781+(i+.5)*1.068
  box('Washed aggregate',x,rail,.395,1.064,.361,.554,'Cast',.011)
  for j in (0,1):
   x0=x+(j-.5)*.443
   cyl('Socket',x0,rail,.679,.042,.013,'Stainless',10)
   cyl('Railing standard',x0,rail,.834,.016,.336,'BrightSteel',9)
 for s in (-1,1):
  x=s*3.407-.039
  tube('Bent rail',(x,rail,.681),(x,rail,.981),.022,'Inox')
  ball('Bent heel',x,rail,.985,.024,'Inox',9,4)
 tube('Round handrail',(-3.472,rail,.988),(3.396,rail,.988),.024,'Inox',14)
 for x in (4.051,11.778):
  cyl('Bollard',x,-2.227,.514,.055,.991,'Inox',18)
  cyl('Socket',x,-2.227,.039,.095,.047,'Steel',16)
  cyl('Cap',x,-2.227,1.011,.052,.019,'Aluminium',18)
  cyl('Joint',x,-2.227,.966,.056,.008,'GreyIron',18)
 # Narrow service bay and projecting return next to the glazed doors.
 fins(face,(MULLION+APRON)*.5,APRON-MULLION-.186,G,F1-.128,.045,.064,'Brushed','Plenum')
 face.b('Marker surround',-6.926,.119,.848,.274,.049,.291,'Zinc')
 face.b('Service marker',-6.926,.149,.848,.096,.03,.111,'Cross')
 face.b('Lighter spandrel',(APRON+SOUTH)/2,.064,2.454,SOUTH-APRON-.142,.122,F1-.332,'Spandrel')
 face.fr('Splayed plate',(APRON+SOUTH)/2,.108,2.454,SOUTH-APRON-.018,.143,F1-.146,.062,'Graphite')
 face.b('Low basalt lining',(APRON+SOUTH)/2,.14,.135,SOUTH-APRON,.138,.247,'Lead')
 planter(-6.223,-1.409,.936,.936,1,.995)
 planter(-15.784,-1.032,2.953,1.342,0,.393)
 planter(-17.975,-1.281,.921,.925,1,.923)
 block('Stair well gravel',-18.638,-14.196,.017,4.166,-.16,G,'Grey')
 block('Smoke apron',-18.63,-14.191,3.925,4.139,G,2.444,'White')
def entry():
 layer('07 • Engineering / level access and automatic doors')
 z=RAMP
 block('Underlay',-5.886,3.813,.019,7.422,-.133,z-.019,'Grey')
 for i in range(16):
  for j in range(12):
   x=-5.89+(i+.5)*.606;y=.018+(j+.5)*.616
   box('Stoneware tile',x,y,z-.01,.603,.613,.022,RNG.choice(('Screed','Screed2','Screed','Screed3')))
 face.b('Sill',0,.034,z+.007,2.109,.273,.015,'Steel')
 box('Recess mat',0,1.179,z+.008,3.193,1.804,.016,'Mat')
 for j in range(35):box('Mat bar',0,.314+j*.051,z+.017,3.192,.013,.005,'Steel')
 for s in (-1,1):box('Recess edge',s*1.61,1.185,z+.009,.031,1.851,.018,'Zinc')
 for s in (-1,1):
  x=s*2.332
  face.b('Entrance light',x,.013,1.331,2.368,.032,2.467,'PaleGlass')
  face.b('Glass foot',x,.043,z+.018,2.397,.084,.052,'Dark')
  face.b('Vinyl strip',x,.038,1.238,2.034,.011,.379,'Placard')
  face.b('UCL colour bar',x,.045,1.069,1.918,.006,.042,'Ratio')
  face.sign(x-.253,.046,1.294,'UCL Engineering',.142,'Snow',1.711)
  face.sign(x-.229,.046,1.172,'Malet Place Engineering Building',.075,'Snow',1.817)
  for j in range(20):
   for h in (.802,1.59):
    face.disk('Glazing manifestation',x+(j-9.5)*.113,.038,h,.018,.006,'Silver',7)
  for h in (.972,1.959):face.disk('Patch',s*3.533,.06,h,.036,.058,'BrightSteel')
  x=1.372*s
  face.b('Retracted sliding door',x,-.073,1.332,1.022,.028,2.432,'LowIron')
  face.fr('Door rail',x,-.082,1.327,1.064,.061,2.452,.035,'Inox')
  for j in range(8):face.disk('Door dot',x+(j-3.5)*.12,-.031,1.611,.027,.019,'Snow',8)
  face.b('Automatic entrance jamb',1.104*s,.049,1.348,.102,.174,2.512,'Aluminium')
 face.b('Lintel',0,.016,2.643,7.169,.132,.109,'Lead')
 face.b('Motor',0,.111,2.608,2.33,.183,.128,'Inox',.007)
 face.b('Control sensor',0,.214,2.583,.27,.056,.056,'Ebony',.006)
 slot(face,-1.133,.147,z+1.12)
 face.span('Linear actuator',(-1.073,-.224,2.967),(1.073,-.224,2.967),.183,'Steel',18)
 for i in range(3):
  x=(i-1)*2.371
  face.b('Clerestory',x,.046,3.69,2.358,.024,1.966,'BlueGlass')
  if i<2:
   face.b('Silicone seal',x+1.185,.049,3.686,.021,.058,2.013,'Ink')
   for h in (2.698,3.614,4.602):face.disk('Clamp',x+1.186,.108,h,.031,.053,'Inox')
 face.b('Entry roof seam',0,.069,F1-.073,7.173,.096,.144,'GreyIron')
 # Security barrier station. Broad central path and two narrower apertures.
 # All movable wings are shown fully folded along their casing.
 for i,x in enumerate((.47,-.75,-1.52,-2.29)):
  w=.34 if i<=1 else .14
  if i>1:x-=.1
  # Internal edges for the three lanes are aligned explicitly below.
  if i==2:x=-1.534
  if i==3:x=-2.204
  box('Gate plinth',x,2.865,z+.081,w-.033,1.084,.144,'Soot',.01)
  box('Reader body',x,2.865,z+.532,w,1.117,.973,'Gloss',.018)
  box('Satin cap',x,2.865,z+1.042,w+.008,1.147,.065,'Inox',.012)
  for s in (-1,1):
   y=2.865+s*.55
   box('Rounded endplate',x,y,z+.561,w,.061,1.005,'Inox',.021)
   box('Contactless reader',x,y-.101*s,z+1.08,w*.692,.146,.013,'Ebony',.004)
   tube('Sensor',(x,y,z+.836),(x,y+s*.044,z+.836),.044,'Net',10)
   tube('Blue status',(x,y,z+.976),(x,y+s*.044,z+.976),.026,'Read',12)
  if i==3:continue
  u=x-w*.5+.021
  box('Folded barrier',u,2.883,z+1.476,.021,.984,.922,'Float')
  for s in (-1,1):
   box('Glass end trim',u,2.883+s*.486,z+1.476,.026,.019,.918,'Sill')
   Face(u,2.848,-pi/2).roundel(.189*s,.016,z+1.631,.071)
 # Two side doors and high glazing.
 for s,x,w in ((-1,-2.941,1.067),(1,1.063,.786)):
  face.b('Lobby leaf',x,-2.899,z+1.172,w-.068,.03,2.341,'Float')
  face.fr('Lobby jamb',x,-2.895,z+1.18,w,.089,2.356,.048,'Aluminium',0.,False)
  u=x+s*(w*.5-.106)
  face.span('Tall pull',(u,-2.792,z+.611),(u,-2.792,z+1.346),.011,'Inox')
  for a in (.655,1.304):face.span('Pull standoff',(u,-2.878,z+a),(u,-2.789,z+a),.009,'Steel')
  for j in range(7):face.disk('Dot logo',x+(j-3)*.081,-2.866,1.546,.022,.009,'Silver',7)
  face.b('Head closer',x,-2.847,z+2.29,.293,.076,.085,'Steel')
 face.b('Barrier head',-.933,-2.9,z+2.367,5.149,.087,.074,'Inox')
 face.b('Transom over barriers',-.972,-2.9,z+2.692,5.137,.019,.541,'Float')
 face.b('Head rail',-.957,-2.9,z+2.996,5.066,.092,.072,'Zinc')
 face.b('Gate end',1.432,-2.861,z+1.491,.114,.271,3.001,'White')
 face.b('Lobby end',-3.573,-2.895,z+1.507,.147,.152,3.014,'White')
 for t in (.554,.789):face.b('Information beyond barriers',1.006,-3.229,z+t,.59,.087,.219,'Slate')
 # A-frame leans against the left reveal, beyond pedestrian clearance.
 f=Face(-2.495,1.861,.16)
 for s in (-1,1):
  x=s*.237
  for t in (-1,1):f.span('A-frame',(x,t*.231,z),(x,.0,z+1.132),.016,'Sill')
 f.b('Framed directory',0.,.108,z+.65,.465,.048,.824,'Placard')
 f.sign(0,.153,z+.92,'Engineering',.054,'Snow',.377)
 for j in range(7):f.b('Directory text',0,.149,z+.764-.053*j,.333-.016*(j%3),.015,.012,'Silver')
 f.roundel(.0,.154,z+.188,.046)
def ceiling():
 layer('08 • Coffer trays / cast dishes and light')
 # Conical recesses in square trays like the exposed formed soffit. The
 # ring is a continuous sheet. Central reflector has its own planar shade.
 ranges=[]
 for i in range(4):
  for j in range(2):
   x=-2.92+1.22*i;y=.79+1.474*j
   box('Concrete pan',x,y,F1-.238,1.213,1.464,.074,'Greywall')
   for ix in range(5):
    for iy in range(6):
     u=x+(ix-2)*.23;v=y+(iy-2.5)*.232
     bore(u,v,F1-.27,.104,x<-.25)
   box('Recess bar',x,y+.721,F1-.317,1.229,.047,.094,'Inox')
 for i in range(5):
  x=-3.53+i*1.22
  box('Frame joist',x,1.523,F1-.357,.061,2.928,.186,'Aluminium')
  if i in (1,3):box('Long luminaire',x+.029,1.516,F1-.469,.071,2.572,.041,'WhiteLite')
 block('Drop ceiling',SOUTH-.013,1.342,2.959,5.126,3.222,3.322,'Ivory')
 for x in (-3.181,-2.288,.678):downlight(x,4.131,3.216)
 block('Rear ceiling',-5.968,3.739,5.062,7.413,3.222,3.361,'White')
 for x in (-4.673,-2.23,-.483,1.189,2.873):downlight(x,5.948,3.211)
 for x in (1.341,-3.562):box('Landing pier',x,3.782,1.653,.227,.331,3.23,'White',.009)
 for x in (1.321,-3.558):box('Head rails',x,3.029,3.851,.366,.097,1.221,'White')
 box('Air grille',-2.674,3.04,3.538,1.168,.078,.187,'Zinc')
 for i in range(8):box('Louvre',-2.674,2.99,3.451+i*.02,1.144,.032,.008,'Soot')
def bore(x,y,z,r,lit=False):
 p=[];faces=[];N=12
 for k in range(N):
  a=tau*k/N
  p.extend([(x+r*s*cos(a),y+r*s*sin(a),z+d) for s,d in ((1.,-.061),(.74,-.009))])
  i=2*k;j=(i+2)%(2*N)
  faces.append((i,i+1,j+1,j))
 faces.append(tuple(range(2*N-1,0,-2)))
 poly('Pressed dimple',p,faces,'Stone' if lit else'Smoke')
def stairs():
 layer('09 • Right hand stair / ground to level 1')
 for k,x in enumerate((XLOW,XHIGH)):
  z=RAMP if not k else DECK
  y=S1 if not k else S0;d=S0-S1 if not k else S1-S0
  for i in range(NSTEP):
   t=i/NSTEP
   y0=y+d*(t+.5/NSTEP);h=z+(i+1)*(F1-RAMP)/(2*NSTEP)
   box('Folded tread',x,y0,h-.029,1.037,abs(d)/NSTEP+.012,.057,'GreyIron')
   box('Anti-slip insert',x,y0,h+.001,1.028,abs(d)/NSTEP-.016,.003,'Mat')
   box('Safety nosing',x,y0-d/NSTEP*.437,h+.004,1.039,.053,.006,'Safety')
   for s in (-1,1):
    box('Bent keel',x+s*.463,y0,h-.081,.048,.137,.073,'Steel')
  for s in (-1,1):
   u=x+s*.51
   trim('Raking string',(u,y,z-.016),(u,y+d,z+(F1-RAMP)/2-.016),.194,'Steel',.055,True)
   for a in (0.,.25,.5,.75,1.):
    y0=y+d*a;h=z+a*(F1-RAMP)*.5
    box('Upright',u,y0,h+.559,.042,.047,1.099,'Steel')
    box('Bracket shoe',u,y0,h+.158,.078,.081,.111,'Zinc')
   for w,r in ((1.091,.031),(.468,.008),(.725,.008),(.935,.008)):
    tube('Stair grip',(u,y,z+w),(u,y+d,z+w+.5*(F1-RAMP)),r,'BrightSteel',10)
   for t in (0.,1.):
    yy=y+d*t;h=z+t*(F1-RAMP)*.5+1.091
    tube('Grip end',(u,yy,h),(u,yy+(.14 if t==1 else -.14)*(1 if k else -1),h),.031,'BrightSteel')
 block('Turn platform',1.347,3.584,.106,S0+.011,DECK-.148,DECK,'GreyIron')
 for x in (XLOW,XHIGH):
  for s in (-1,1):
   if (x==XLOW and s==-1) or (x==XHIGH and s==1):continue
   u=x+s*.51
   box('Front rail',u,.246,DECK+.538,.041,.044,1.073,'Steel')
   for w,r in ((1.091,.031),(.433,.009),(.743,.009)):tube('End guard',(u,.249,DECK+w),(u,S0,DECK+w),r,'Inox')
 for w,r in ((1.091,.034),(.403,.009),(.718,.009)):tube('Landing guard',(1.383,.244,DECK+w),(3.539,.244,DECK+w),r,'Inox',10)
 # Leave the middle turning area clear of rails.
 block('Upper crosswalk',-5.837,3.753,S1+.003,7.495,F1-.219,F1,'Screed')
 block('Upper approach',-5.834,1.337,.339,4.931,F1-.215,F1-.025,'Cast')
 for i in range(8):
  x=1.321+1.127*(i%2);y=.576+i//2*1.424
  if x>1.4:continue
  box('Well spindle',x,y,F1+.536,.035,.047,1.072,'Zinc')
 for y in (.489,4.706):
  box('Turn post',1.322,y,F1+.561,.033,.031,1.122,'Steel')
 for h in (.339,.616,.827,1.101):
  tube('Edge rail',(1.327,.536,F1+h),(1.327,4.871,F1+h),.022,'Steel')
  tube('Flight guard',(2.468,S1+.071,F1+h),(3.584,S1+.071,F1+h),.024,'Steel')
 for x in (2.468,3.584):box('Head post',x,S1+.071,F1+.564,.049,.049,1.112,'Steel')
 f=Face(3.667,0,-pi/2)
 f.extent('Blue portal wall',-7.403,-6.826,-.12,.0,G,3.334,'Cool')
 f.extent('Blue portal wall',-5.353,-.092,-.115,0.,G,3.332,'Cool')
 f.extent('Blue portal wall',-6.826,-5.353,-.12,.0,2.525,3.382,'Cool')
 f.fr('Door to the materials case',-6.092,.046,1.333,1.406,.123,2.41,.063,'Zinc',.0,False)
 f.b('Fixed glazing',-6.093,.024,1.329,1.291,.031,2.301,'LowIron')
 for a in (0.32,1.142,1.601):f.b('Door stile',-6.094,.053,a,1.305,.026,.024,'Steel')
 f.span('Grab',(-5.871,.129,.888),(-5.871,.129,1.586),.022,'Inox')
 slot(f,-5.015,.052,1.264)
 f.b('Storey letter',-2.181,.028,2.32,.726,.048,.759,'Slate')
 f.sign(-2.181,.054,2.127,'G',.508)
 f.extent('Stair lining',-7.399,-.16,-.116,.0,3.338,F1+H-.143,'White')
 f.b('Upper floor letter',-5.571,.014,F1+1.886,.726,.033,.741,'Slate')
 f.sign(-5.571,.041,F1+1.683,'1',.505)
 # Close only the cross corridor above the first office level.
 block('Roof over link',-3.768,3.781,3.431,7.582,F1+H-.179,F1+H,'White')
 block('Technical zone',-3.761,3.779,3.431,7.582,F1+H,TOP,'Slab')
def lift(f,u,z):
 f.b('Lift recess',u,.027,z+1.149,1.263,.083,2.301,'Dark')
 f.fr('Lift reveals',u,.079,z+1.144,1.221,.109,2.246,.098,'Brushed',.008,False)
 for sign in (-1,1):f.b('Lift leaf',u+.224*sign,.091,z+1.06,.446,.021,2.107,'Inox')
 for j in range(6):f.b('Threshold line',u,.137+j*.017,z+.004,.994,.009,.008,'Shadow')
 f.b('Landing display',u,.138,z+2.207,.183,.031,.075,'LCD')
 f.sign(u,.16,z+2.184,'G'if z<F1 else'1',.062,'WhiteLite')
 f.b('Call station',u+.691,.086,z+1.178,.113,.042,.417,'Steel',.006)
 for j in range(2):f.disk('Call button',u+.691,.122,z+1.201-.112*j,.024,.023,'BrightSteel')
def door(f,u,z,m='Dark'):
 f.fr('Frame',u,.024,z+1.098,1.055,.141,2.196,.066,'Ink',.004,False)
 f.b('Flush leaf',u,.033,z+1.057,.938,.073,2.118,m,.005)
 f.b('Kick plate',u,.074,z+.155,.918,.011,.273,'Inox')
 f.disk('Closer',u+.346,.105,z+1.07,.053,.032,'Inox')
 f.span('Lever',(u+.368,.135,z+1.059),(u+.258,.135,z+1.059),.014,'Aluminium')
 f.b('Notice',u,.085,z+1.519,.224,.023,.145,'Silver')
def left():
 for j,z in enumerate((RAMP,F1)):
  layer('10 • Left / lift alcove' if j==0 else '11 • Cross gallery / level one')
  block('Cross corridor',-5.96,3.812,7.334,7.443,z,z+3.383,'White')
  block('Lift shaft',-5.945,-5.77,3.221,7.345,z,z+3.367,'White')
  block('Side return',-5.862,-3.598,3.19,3.354,z,z+3.479,'White')
  block('Portal return',-3.782,-3.609,.08,3.354,z,z+3.487,'White')
  if j:
   block('Above portal',-3.791,-3.651,.016,3.212,z+3.246,z+H,'White')
   block('Rear soffit',-5.837,3.672,3.406,7.347,z+3.277,z+3.429,'White')
  f=Face(-5.793,0,pi/2)
  for p in (4.372,6.147):lift(f,p,z)
  f=Face(0.,7.316)
  for p in (-4.312,.52,1.871):door(f,p,z)
  if j:
   for i in range(5):
    x=-3.392+i*.599
    for k in (0,1):
     f.b('Locker',x,.242,z+.484+k*.911,.588,.436,.904,'Blue',.008)
     f.b('Locker grip',x+.205,.479,z+.58+k*.911,.113,.038,.047,'Silver')
     f.disk('Lock',x+.211,.507,z+.507+k*.911,.019,.02,'Lead')
     for t in range(3):f.b('Slot',x,.464,z+.826+k*.912+t*.018,.263,.005,.009,'Sash')
   for x in (-4.964,-2.461,.125,2.864):downlight(x,5.996,z+3.281,.138)
   for i in range(9):box('Carpet',-5.169+i*.991,6.113,z+.008,.99,2.162,.016,'Chair')
  else:
   f.b('Glazed recess',-1.674,.018,z+1.368,3.011,.054,2.765,'Sky')
   f.fr('Office door frame',-1.654,.103,z+1.258,2.417,.12,2.379,.067,'Inox',.004,False)
   for x in (-2.232,-1.081):f.b('Secondary leaf',x,.08,z+1.228,1.143,.018,2.224,'Tint')
   f.b('Glazed slot',-.438,.096,z+1.139,.057,.081,2.271,'Steel')
   f.b('Directory',2.942,.042,z+1.596,.485,.074,.766,'Slate')
   f.sign(2.815,.085,z+1.747,'G',.176,'Snow')
   for k in range(7):f.b('Floor list',2.92,.085,z+1.601-.041*k,.342-.01*(k%3),.007,.01,'Snow')
   for k in range(3):f.cover(-3.463,.073,z+1.235+.334*k,.236,.301,('Cross','Exit','Arrow')[k])
def directories():
 # Charcoal door leaves, square brushed signs, green direction strips.
 # A blue rail and a recessed fire point continue round the lift return.
 layer('11 • Cross gallery / directories and hardware')
 for z in (RAMP,F1):
  f=Face(-5.763,0,pi/2)
  for u in (4.372,6.147):
   f.b('Lift jamb marker',u+.694,.083,z+1.746,.167,.026,.174,'Arrow')
   f.b('Lining',u+.691,.101,z+1.741,.113,.012,.01,'Vinyl')
   f.disk('Jamb roundel',u+.689,.107,z+1.786,.021,.014,'Vinyl')
   f.b('List',u-.694,.089,z+1.486,.176,.014,.272,'Steel')
   f.cover(u-.694,.102,z+1.493,.155,.242,'Rule',8)
   f.b('Level plaque',u-.694,.089,z+1.141,.164,.014,.317,'Slate')
   f.sign(u-.698,.104,z+1.115,'G' if z<F1 else '1',.097,'WhiteLite')
   f.b('Call',u+.692,.104,z+.843,.108,.028,.131,'Shadow')
   f.disk('Indicator',u+.694,.122,z+.843,.024,.022,'Read')
   for x in (-1,1):
    f.b('Satin joint',u+.435*x,.078,z+1.061,.014,.028,2.113,'Steel')
  f=Face(0.,3.359,pi)
  f.b('Lower rail',4.666,.034,z+.069,2.099,.028,.132,'Greywall')
  f.span('Handrail',(3.793,.117,z+.946),(5.575,.117,z+.946),.021,'Brushed',10)
  for u in (3.806,4.733,5.572):
   f.disk('Rosette',u,.043,z+.895,.042,.053,'Inox')
   f.span('Link',(u,.034,z+.887),(u,.117,z+.937),.018,'Inox')
  f.b('Directory back',4.64,.034,z+1.655,.683,.067,.879,'Rail',.007)
  f.cover(4.651,.078,z+1.592,.561,.592,'Arrow',13,17)
  f.b('Heading',4.647,.082,z+2.001,.574,.024,.092,'Placard')
  f.sign(4.516,.107,z+1.978,'UCL',.068,'Snow',.201)
  f.b('Switch',5.051,.041,z+1.151,.071,.086,.111,'White')
  f.b('Emergency call',3.989,.068,z+1.414,.129,.079,.131,'Signal',.009)
  f.b('Button',3.989,.118,z+1.413,.083,.039,.079,'White')
  f.b('Emergency legend',3.989,.043,z+1.587,.099,.049,.109,'Cross')
  f.b('Hose point',3.989,.078,z+1.582,.069,.044,.061,'Vinyl')
  f=Face(.0,7.316)
  for u in (-4.312,.52,1.871):
   f.b('Closer',u,.11,z+2.051,.251,.107,.062,'Steel')
   f.span('Stem',(u-.071,.132,z+2.073),(u+.189,.119,z+2.167),.014,'Brushed')
   f.disk('Door notice',u,.102,z+1.704,.057,.017,'Arrow',15)
   for j in range(3):f.b('Rule',u,.115,z+1.721-j*.014,.058,.011,.005,'Vinyl')
  f.b('Exit strip',-4.284,.068,z+2.278,.477,.044,.131,'Exit')
  f.sign(-4.218,.103,z+2.252,'Fire exit',.07,'Snow',.266)
  direction_arrow(f,-4.446,.099,z+2.273,.093,-1)
  f.b('Terminator',2.831,.039,z+.067,1.122,.048,.119,'Greywall')
  if z==F1:
   f.cover(2.902,.059,z+1.583,.347,.541,'Rule',10,4)
   f.b('Trim',-.428,.488,z+.105,.047,.022,.211,'Steel')
   for u in (-4.312,.52,1.871):
    f.b('Corner plate',u+.574,.071,z+1.493,.113,.051,.18,'Smoke')
    f.b('White strip',u+.574,.105,z+1.498,.083,.023,.024,'Vinyl')
 # Keep the carpet continuous, with a slim line at the steel stair.
 block('Level one carpet',-3.6,1.307,.411,5.039,F1+.001,F1+.016,'Chair')
 block('Level one carpet',-5.654,-3.603,3.357,5.029,F1+.001,F1+.016,'Chair')
 box('Landing trim',1.933,5.039,F1+.011,1.142,.038,.02,'Brushed')
 for j in range(5):box('Tactile bar',1.933,5.226+j*.061,F1+.02,1.046,.028,.009,'Steel')
def build():
 outside();entry();ceiling();stairs();left();directories()

