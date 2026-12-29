"""Curved, faceted production servery and counters. Menus are illustrative."""
from dining_parts import *
def steelpan(f,i,rng):
 f.b('Enameled well',0,0,.063,.307,.479,.109,J,.021)
 f.b('Gastro rim',0,0,.118,.341,.493,.023,J,.009)
 f.b('Deep insert',0,0,.133,.302,.456,.024,'rfKitchen',.009)
 fill=['rfLeaf','rfBerry','rfCider','rfBread','rfCrumb','rfBasil','rfOlive','rfBread'][i%8]
 f.b('Main',0,0,.146,.288,.437,.013,fill,.006)
 for j in range(6):
  for r in range(4):
   x=(r-1.5)*.065+rng.uniform(-.006,.006);y=(j-2.5)*.067+rng.uniform(-.007,.007)
   f.ball('Garnish',x,y,.16+rng.uniform(-.007,.007),(.035,.039,.025 if i else .033),fill if rng.random()<.861 else rng.choice(['rfLeaf','rfCrumb']),6,4)
 f.rod('Serving spoon',(-.081,.049,.186),(.092,.291,.288),.009,J)
 f.ball('Bowl',-.081,.048,.189,(.043,.058,.017),J,8,5)
def service_line(f,w,n,kind=0):
 f.b('Hot cupboard',0,0,.448,w,.806,.796,W,.01)
 f.b('Strip',0,-.053,.054,w-.067,.627,.102,'rfKitchen')
 f.b('Tray slide',0,-.181,.884,w+.011,1.295,.094,K,.011)
 f.b('Counter induction',0,.003,.93,w-.12,.662,.037,'rfCoal',.01)
 for j in range(n):
  x=(j+.5-.5*n)*.365
  f.ins('Refectory • pan %d'%((j+kind)%8),x,-.026,.859)
  f.b('Card',x,-.37,1.004,.268,.038,.062,W)
  for k in(-1,0,1):f.b('Rule',x,-.391,1.006+.011*k,.143-.022*k,.003,.004,I)
 for j in(-1,1):
  x=j*(w*.5-.076)
  f.rod('Cover stay',(x,.235,.947),(x,.245,1.586),.023,J)
  f.rod('Cover rail',(x,.245,1.52),(x,-.289,1.52),.017,J)
  f.rod('Clip',(x,-.288,1.521),(x,-.296,1.301),.009,J)
  f.b('Vent',x*.489,-.406,.405,w*.35,.016,.398,'rfKitchen')
  for i in range(10):f.b('Slot',x*.489,-.418,.229+.039*i,w*.389,.031,.023,J)
 f.b('Soffit',0,-.026,1.535,w,.618,.024,'clearPane')
 f.b('Sneeze screen',0,-.297,1.373,w-.039,.016,.339,'clearPane')
 f.b('Heat lamp',0,.056,1.513,w-.282,.15,.047,J)
 f.b('Glow',0,.052,1.484,w-.307,.127,.023,'rfHearth')
 f.light('Refectory | heat lamp',0,-.022,1.462,7.147,w-.343,.142,c=(1.,.7,.438))
def board(f,k):
 # Small screens are electronic signs with real, editable type and geometric icons.
 titles=['S O U P','H A R V E S T','V E R D E','B A K E','P A S T A','B O W L S']
 names=['Pea  /  mint','Seasonal plates','Garden salad','From the oven','Ragù   +   basil','Grains  /  herbs']
 col=['rfSpinach','rfPumpkin','rfBasil','rfCayenne','rfOlive','rfPlum'][k]
 f.b('Swivel',0,.11,.327,.086,.092,.824,J,.003)
 f.b('Housing',0,0,0,1.431,.078,.808,I,.008)
 f.b('Display',0,-.042,0,1.369,.013,.741,K)
 f.b('Identity',-.226,-.056,.219,.865,.013,.216,col)
 f.txt(titles[k],-.24,-.069,.208,.092,'rfGlow')
 f.txt(names[k],-.24,-.06,-.014,.074,I)
 for j in range(3):f.b('Rule',-.268-.023*j,-.062,-.139-.038*j,.704-.041*j,.006,.01,'rfCoir')
 f.rod('Plate',(.432,-.052,.046),(.432,-.059,.046),.217,col,32)
 f.rod('Border',(.432,-.061,.046),(.432,-.066,.046),.192,'rfAlabaster',32)
 f.rod('Supper',(.432,-.069,.046),(.432,-.074,.046),.175,col,32)
 for i in range(10):
  f.rod('Icon',(.432+.133*cos(i*2.39),-.075,.046+.122*sin(i*2.39)),(.432+.133*cos(i*2.39),-.079,.046+.122*sin(i*2.39)),.032,['rfLeaf','rfCrumb','rfCider'][i%3],7)
def stacks(f):
 for j in range(8):
  turned(f,'Plate',0,0,.012+j*.013,[(.001,0),(.072,0),(.117,.024),(.125,.032),(.125,.036),(.121,.036),(.07,.006),(.001,.006)],K,16)
def island(f):
 for m,z,h,w in ((I,.098,.196,.432),(W,.506,.803,.609),(K,.908,.104,.767)):
  f.b('Round-ended island',0,0,z,.832,2*w,h,m)
  for s in(-1,1):f.col('Nose',s*.416,0,z,w,h,m,28)
 for x in(-.787,.753):f.ins('Refectory • Stack',x,0,.979)
 for v in(-1,1):
  f.rod('Guard',(v*.622,.044,.948),(v*.622,.044,1.394),.018,J,10)
 f.b('Cover',0,.044,1.405,1.633,.817,.022,'clearPane')
 for j in range(3):f.ins('Refectory • pan %d'%(j+3),.341*(j-1),-.114,.954)
def build():
 rng=Random(444)
 g.group(ZONE+'05 Curved servery / pass and island')
 for i in range(8):
  with g.prototype('Refectory • pan %d'%i):steelpan(O,i,rng)
 with g.prototype('Refectory • Stack'):stacks(O)
 P.slab('Subfloor',-8.273,10.281,54.821,67.233,-.254,-.012,'rfKitchen')
 for i in range(19):
  for j in range(14):
   P.b('Quarry tile',-7.827+i*.988,55.268+j*.884,-.007,.981,.876,.014,rng.choice(['rfAsh','rfKitchen','rfKitchen']))
 P.slab('Ceiling',-8.025,10.333,54.817,67.203,3.106,3.191,K)
 P.slab('East wall',-8.142,10.338,66.818,67.111,0,3.155,W)
 P.slab('Service hall',-8.282,-7.978,54.961,67.111,0,3.155,W)
 P.slab('Service return',10.09,10.391,54.961,67.123,0,3.146,W)
 P.slab('Lift end',6.32,10.362,54.616,57.284,0,3.146,W)
 P.slab('Kitchen',-7.981,-6.631,54.709,61.371,0,3.146,W)
 P.slab('Lining',-7.912,-6.279,54.673,55.217,0,3.146,W)
 P.slab('Deck closure',-6.838,6.812,54.903,55.084,2.951,4.25,W)
 # Outer wall follows an arc with a second concentric set-back above the counter.
 for i in range(22):
  a=T+i*T/22;b=T+(i+1)*T/22
  def p(r,a):return (.357+r*cos(a),59.515+r*sin(a))
  for r,m,z,h in [(7.132,'rfKitchen',0,3.17),(6.372,W,0,.866),(6.061,'rfHint',.866,.962),(5.81,'rfAlabaster',2.187,3.114),(5.678,B,2.089,2.187)]:
   P.poly('Curved apron',[p(r,a),p(r,b),p(r-.269,b),p(r-.269,a)],z,h,m)
 for s in range(2):
  a=P.at(.357,59.515,s*T)
  lo=-4.692 if s else 0;hi=9.791 if not s else .012
  for r,m,z,h in [(7.132,'rfKitchen',0,3.17),(6.372,W,0,.867),(6.061,'rfHint',.868,.961),(5.81,W,2.187,3.114),(5.678,B,2.089,2.187)]:
   a.slab('Serving return',lo,hi,r-.269,r,z,h,m)
  for j in range(round((hi-lo)/.241)):
   x=lo+.117+j*.241
   a.b('Tile',x,6.828,1.517,.236,.048,1.156,'rfAsh')
   for k in range(4):a.b('Joint',x,6.791,1.098+k*.251,.24,.02,.013,I)
 counters=[(-5.017,57.524,T,2.859,7),(-4.881,60.781,1.234,2.767,6),(-3.638,62.915,.811,2.259,5),(-1.46,64.392,.374,2.457,5),
           (1.657,64.775,0,3.211,7),(5.562,64.583,-.066,3.597,9)]
 for i,(x,y,a,w,n) in enumerate(counters):
  f=P.at(x,y,a)
  service_line(f,w,n,i)
  board(f.at(.0,.196,0,2.541),i)
  for j in(-1,1):f.ins('Refectory • Stack',j*(w*.5-.222),-.598,.934)
  f.b('Valance',0,.191,2.092,w+.1,.526,.117,B)
  f.b('Bar warmer',0,.031,2.023,w-.045,.101,.044,E)
 for x in(-2.474,3.082,7.116):
  for y in(57.402,61.336):
   P.light('Refectory | servery',x,y,2.836,88.,3.198,3.732)
 for j in range(72):
  y=55.209+j*.099
  P.b('Timber demarcation',-5.984,y,2.982,2.628,.053,.216,B)
 for j in range(31):
  x=-3.624+12.926*rng.random();y=55.791+7.959*rng.random();a=rng.uniform(-1.5,1.5)
  P.b('Linear luminaire',x,y,3.026,rng.uniform(.93,2.146),.072,.098,K,0,a)
  P.b('Tungsten diffuser',x,y,2.974,.931,.063,.016,E,0,a)
 island(P.at(.316,59.793,T))
 for j in range(5):
  a=P.at(9.916,58.467+1.41*j,-T)
  a.b('Display',0,0,1.094,1.377,.634,2.181,I)
  a.b('Interior',0,-.349,1.15,1.216,.131,1.733,K)
  for s in range(4):
   z=.393+s*.406
   a.b('Shelf',0,-.518,z,1.234,.312,.046,J)
   a.b('Concealed light',0,-.636,z-.026,1.182,.062,.018,E)
   for i in range(9):
    x=(i-4)*.128
    a.col('Bottle',x,-.497,z+.127,.045,.201,('rfBasil','rfPumpkin','rfBerry','rfMint')[s],8)
    a.col('Label',x,-.497,z+.134,.046,.084,W,8)
    a.col('Cap',x,-.497,z+.236,.033,.017,I,8)
  a.txt(['C O L D','D R I N K S','W A T E R','J U I C E','C O L D'][j],0,-.382,2.067,.092,'rfGlow')
 spot(1608,'Wilkins Refectory · lunch service',(-1.857,55.827,1.437),(-.025,62.416,1.52),22,.48)
 spot(1609,'Wilkins Refectory · ready for service',(4.076,56.559,1.539),(-3.621,61.634,1.367),23,.51)
 spot(1610,'Wilkins Refectory · counter selection',(-.769,61.193,1.614),(-3.146,62.364,1.169),40,.55,focus=2.67)

