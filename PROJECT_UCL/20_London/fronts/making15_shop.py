"""The lower workshop at Bloomsbury. A mezzanine occupies the rear bays.
Static machinery, kit and samples are illustrative, in their photographed style.
The bridge girder and its suspended equipment are physical, not a texture.
"""
from making15_parts import *
from making15_library import body
MEZZ=19.962
FOOT=15.338
MST=12.694
GAUGE=1.024
RIGHTW=13.497
LEFTW=3.89
def stair():
 layer('16 • Workshop / lower hall, steps and platform')
 block('Floor',LEFT-.026,RIGHT,DOWN-.025,BACK,LOW-.225,LOW,'Poured')
 block('Drop',LEFT-.04,RIGHT,DOWN-.145,DOWN,LOW-.153,-.1,'Poured')
 block('Ceiling',LEFT,RIGHT,FRONT,BACK,F1-.191,F1,'White')
 block('Services apron',LEFT,RIGHT,FRONT-.018,FRONT+.043,3.462,F1-.172,'White')
 block('Dry lining',LEFT-.079,LEFTW,7.633,BACK,LOW-.115,F1-.187,'Chalk')
 block('Dry lining',RIGHTW,13.576,FRONT,BACK,LOW-.115,F1-.187,'White')
 block('Dry lining',LEFT,RIGHT,BACK-.092,BACK+.031,LOW-.115,F1-.187,'White')
 for x in (LEFTW,RIGHTW):
  box('Kick',x,17.716,LOW+.083,.036,15.233,.166,'Ink')
 # Four steps down into the workshop. The platform pictured in the open
 # threshold has a separate steel enclosure and two gated faces.
 n=4;r=(G-LOW)/n;d=.276
 for j in range(n):
  z=G-(j+1)*r
  y=DOWN+d*j
  box('Tread',LANE,y+d/2,(LOW-.034+z)/2,1.979,d,.034+z-LOW,'Poured')
  box('Strip',LANE,y+.02,z+.003,1.98,.044,.006,'Safety')
  box('Non-skid',LANE,y+.064,z+.003,1.978,.037,.006,'Mat')
 box('Top strip',LANE,DOWN-.035,G+.002,1.983,.07,.006,'Safety')
 for i in (-1,1):
  x=LANE+i*.965
  for y,z in ((DOWN-.073,G),(DOWN+d*3.2,LOW+.099)):
   cyl('Post',x,y,z+.437,.025,.981,'GreyIron')
   cyl('Foot',x,y,z+.002,.053,.016,'Inox')
  path('Grip',[(x,DOWN-.265,G+.94),(x,DOWN-.044,G+.94),(x,DOWN+1.003,LOW+.982),(x,DOWN+1.272,LOW+.982)],.024,'BrightSteel',10)
  extr('Side plate',[(DOWN,LOW-.033),(DOWN,G),(DOWN+d*(n-1),LOW+.032),(DOWN+d*n,LOW-.033)],x-.052,x+.052,'Lead')
 for x,X in ((3.882,4.403),(6.265,6.561),(8.638,RIGHTW)):
  box('Top handrail',.5*(x+X),DOWN-.058,G+1.015,X-x,.051,.051,'Steel')
  box('Toe rail',.5*(x+X),DOWN-.06,G+.061,X-x,.059,.124,'GreyIron')
  box('Glass',.5*(x+X),DOWN-.06,G+.527,X-x,.018,.917,'Float')
  for j in range(ceil(X-x)+1):
   q=x+(X-x)*j/ceil(X-x)
   box('Angle',q,DOWN-.06,G+.514,.051,.056,1.023,'Steel')
 x=5.334;y=11.329;w=1.83;l=1.672
 box('Platform base',x,y,LOW+.047,w,l,.089,'Lead')
 box('Lift scissor housing',x,y,LOW+.31,w-.11,l-.121,.449,'Rail')
 for j in range(7):box('Lift bellows',x,y,LOW+.107+j*.063,w-.024,l-.072,.028,'Soot')
 box('Footplate',x,y,G-.066,w,l,.126,'Orange')
 box('Platform',x,y,G,w-.153,l-.035,.011,'Steel')
 for s in (-1,1):
  for t in (-1,1):box('Post',x+s*w/2,y+t*l/2,G+.567,.073,.065,1.141,'Orange',.004)
  for z in (.088,1.101):
   box('Bar',x,y+s*l/2,G+z,w,.052,.063,'Orange',.003)
   box('Bar',x+s*w/2,y,G+z,.055,l,.067,'Orange',.003)
  box('Guard',x,y+s*l/2,G+.631,w,.018,.915,'LowIron')
  box('Guard',x+s*w/2,y,G+.593,.017,l,.932,'Float')
  box('Safety',x-.173,y+s*l/2,G+.614,.037,.049,1.051,'Orange')
 box('Console',x-.934,y-.31,G+1.004,.147,.289,.193,'GreyIron',.014)
 cyl('Stop',x-.947,y-.258,G+1.12,.044,.024,'Signal')
 # A strong black plinth on the underside of green-tinted safety glass.
 layer('17 • Mezzanine / dark strings and green glass')
 block('Deck',LEFTW,RIGHTW,MEZZ,BACK-.086,MEZ-.221,MEZ,'White')
 block('Floor',LEFTW,RIGHTW,MEZZ,BACK-.086,MEZ,MEZ+.023,'Carbone')
 box('Beam',8.684,MEZZ,MEZ-.073,9.598,.145,.191,'Sash')
 box('Capping',8.684,MEZZ-.089,MEZ+.049,9.594,.028,.051,'Black')
 X=MST-GAUGE*.5
 for i in range(6):
  x=LEFTW+(X-LEFTW)*(i+.5)/6
  w=(X-LEFTW)/6
  box('Laminated screen',x,MEZZ+.031,MEZ+.597,w-.008,.015,1.114,'MezzScreen')
  box('Tinted glass edge',x+.5*w,MEZZ+.031,MEZ+.595,.012,.023,1.121,'SeaGlass')
  box('Base channel',x,MEZZ+.03,MEZ+.091,w,.085,.178,'Soot')
  box('Edge channel',x,MEZZ+.031,MEZ+1.16,w,.037,.031,'Forest')
  if i%2==0:box('Post',x-w*.5+.022,MEZZ+.071,MEZ+.574,.044,.068,1.143,'Lead')
 for i in range(16):
  h=(MEZ-LOW)/16;d=(MEZZ-FOOT)/16
  z=LOW+(i+1)*h;y=FOOT+(i+.5)*d
  box('Nosing',MST,y,z-.025,GAUGE,d+.008,.049,'Mat')
  box('Checkerplate',MST,y-d*.45,z-.031,GAUGE,.039,.072,'Steel')
  box('Riser',MST,y-d*.433,z-.101,GAUGE,.034,h-.04,'Carbone')
  if i in (0,15):box('Strip',MST,y-d*.421,z+.006,GAUGE,.052,.013,'Safety')
 for side in (-1,1):
  x=MST+side*.497*GAUGE
  trim('String',(x,FOOT,LOW-.024),(x,MEZZ,MEZ-.024),.194,'Black',.072,True)
  for t in (0.,.25,.5,.75,1.):
   y=FOOT+(MEZZ-FOOT)*t;z=LOW+(MEZ-LOW)*t
   box('Upright',x,y,z+.534,.049,.054,1.069,'Soot')
  for h,r in ((1.041,.029),(.68,.014),(.384,.014)):
   path('Rail',[(x,FOOT-.137,LOW+h),(x,FOOT,LOW+h),(x,MEZZ,MEZ+h),(x,MEZZ+.342,MEZ+h)],r,'Soot',10)
  box('Post',x,MEZZ+.336,MEZ+.514,.053,.052,1.026,'Soot')
 box('Cabinet under stairs',MST,18.623,LOW+.664,GAUGE-.124,2.406,1.321,'Black')
 box('High cabinet',MST,19.503,LOW+1.604,GAUGE-.123,.626,.584,'Ink')
 box('Lower return',13.343,MEZZ+.054,MEZ+.591,.266,.058,1.131,'SeaGlass')
def gantry():
 layer('18 • Crane / SWL 10t and wall rails')
 # The yellow longitudinal rails and the bridge sit at different heights.
 for x,s in ((4.299,1),(13.081,-1)):
  for y in (10.871,15.298):
   box('Support',x-s*.241,y,1.018,.289,.201,3.413,'Blue')
   box('Knee',x,y,2.589,.583,.371,.318,'Gantry')
  for z in (2.683,3.141):
   box('Girder flange',x,12.543,z,.558,6.211,.064,'Gantry')
  box('Girder',x,12.543,2.911,.098,6.211,.428,'Gantry')
  box('Rail',x,12.543,3.218,.069,6.211,.09,'Steel')
  box('Power bar',x+s*.241,12.546,2.706,.047,6.236,.046,'Signal')
  for j in range(8):
   y=9.519+j*.801
   box('Web rib',x+s*.143,y,2.908,.201,.052,.408,'Goldwash')
   box('Tag',x+s*.221,y,2.834,.041,.089,.087,'Dark')
  for j in range(15):
   tube('Hazard stripe',(x+s*.286,9.482+.419*j,2.651),(x+s*.286,9.531+.419*j,2.719),.022,'Black',5)
 z=3.231;y=10.972
 f=Face(8.721,y)
 f.b('Web',0,.0,z,8.833,.071,.528,'Gantry')
 for i in (-1,1):
  f.b('Cover plate',0,.0,z+i*.281,8.832,.584,.073,'Gantry',.009)
  f.b('Leading edge',0,.305,z+i*.269,8.799,.051,.062,'Safety')
  f.b('End truck',4.389*i,.0,z+.132,.612,2.123,.429,'Gantry')
  for t in (-1,1):
   f.b('Cap',4.392*i,t*.927,z+.128,.634,.135,.479,'Goldwash')
   f.disk('Stop',4.395*i,t*.921+.117,z+.102,.136,.076,'Cable')
  f.b('Trap',4.114*i,.033,z-.048,.087,.432,.411,'Goldwash')
 f.b('Load plate',-.923,.067,z+.017,1.0,.034,.263,'Ivory')
 f.sign(-.923,.087,z-.065,'SWL  10t',.201,'Decal',.913,.024,.001,stroke=.008)
 for i in (-1,1):
  for t in (-1,1):f.disk('Rivet',-.923+i*.479,.089,z+.017+t*.109,.008,.014,'Steel',7)
 for u,w in ((2.436,.739),(3.201,.757)):
  f.b('Hoist gear',u,.313,z+.014,w,.619,.464,'Safety',.015)
  f.b('Cover',u,.639,z+.031,w-.031,.047,.429,'Gantry')
  f.b('Slot',u-.287,.668,z,.023,.031,.188,'Graphite')
 f.b('Motor',3.821,.175,z+.058,.353,.461,.173,'Steel')
 f.b('Cable trough',2.882,.026,z+.361,1.459,.292,.141,'GreyIron')
 f.b('Trolley',2.821,.179,z-.316,1.878,.528,.095,'Dark')
 for x in (2.619,2.756,2.896):f.span('Rope',(x,.021,z-.296),(x,.021,2.423),.012,'Inox')
 f.b('Hook block',2.761,.027,2.409,.249,.242,.251,'Steel',.018)
 f.disk('Sheave',2.764,.161,2.433,.091,.173,'BrightSteel')
 a=[(2.783+.112*cos(.384+i*.448),.047,2.186+.114*sin(.384+i*.448)) for i in range(10)]
 for p,q in zip(a,a[1:]):f.span('Hook',p,q,.022,'GreyIron')
 # Red twisted outlet clusters visible from the street.
 for i in range(3):
  x=12.567-.031*i;y=10.766+.622*i
  tube('Drop',(x,y,2.771),(x-.249,y,2.387),.016,'Black')
  tube('Socket box',(x-.211,y,2.438),(x-.404,y,2.259),.098,'Signal',10,.115)
  tube('Socket ring',(x-.404,y,2.259),(x-.429,y,2.241),.097,'Crimson')
def services():
 layer('19 • Workshop / extraction and strips')
 for x in (5.929,8.693,11.446):
  for y in (10.902,13.648,16.737,19.122,21.444,24.084):
   h=4.371 if y>19.5 else 4.17
   box('Fitting',x,y,h,.149,2.079,.096,'White')
   for t in (-1,1):
    tube('Rod',(x,y+.883*t,h+.04),(x,y+.883*t,4.635),.007,'Zinc',6)
    box('Diffuse strip',x+t*.043,y,h-.046,.039,2.067,.028,'Cold')
 for x in (5.973,8.693,11.372):
  for y in (21.974,24.192):
   box('Light fitting',x,y,MEZ-.247,.177,1.792,.083,'Greywall')
   box('Strip',x,y,MEZ-.298,.142,1.781,.032,'WhiteLite')
 for i,x in enumerate((4.751,12.628)):
  tube('Duct',(x,9.526,4.283),(x,19.901,4.283),.166,'Inox',11)
  for j in range(10):
   y=9.742+1.106*j
   tube('Clamp',(x,y-.027,4.283),(x,y+.026,4.283),.179,'Steel',11)
  xx=(4.583,12.769)[i];y=18.836 if not i else 13.406
  path('Branch',[(x,y,4.255),(x,y,3.843),(x+(.185 if not i else -.185),y,3.618),(x+(.185 if not i else -.185),y,2.77)],.121,'Aluminium')
 # Exposed drop conduit, fire alarm bell and a clock on tools wall.
 for y in (11.813,14.441,18.741):
  x=3.959
  tube('Wireway',(x,y,LOW+.959),(x,y,2.681),.016,'Inox',6)
  box('Connection',x,y,LOW+1.19,.079,.169,.174,'Zinc')
  box('Socket',x+.059,y,LOW+1.189,.065,.097,.094,'Signal')
def build():
 stair();gantry();services()

