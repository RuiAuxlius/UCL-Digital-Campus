"""Malet Place, east side. The ground floor is a mix of Portland piers,
recessed cast frames, deep reveals and partly blinded lights. Calibrated to
the retained 4.304 m and 4.714 m centres at the slab above. The upper room,
lift, three existing stair landings and the passage remain in place.
"""
from lane15_parts import *
U=Axis(*local(149.078,-2.428,0.)[:2],-pi/2-.0091)
HIDE=['Eng · FC • stone '+str(j)+('.%03d'%i if i else '')for j,n in [(0,9),(1,6)]for i in range(n)]
HIDE +=['Signwriting.%03d'%i for i in (367,368,369,370,371,374,375,376)]
HIDE +=['Enamel plaque • msBottle','Enamel plaque • ironInk.002','Enamel plaque • stoneWindow']
swatches('concrete',Silica='b4ab9e',Mottled='b2a697',StoneChip='a0988d',Quartz='c7bfb0',Etched='bcb6af',Silicate='c4bba8',GreyCement='89837c')
swatches('stone',Dove='d6d0bd',CreamBath='c9bfa7',ShellStone='cfc7b3',Plinth='a8a193',Sludge='847b6b',Aged='b7b1a2')
swatches('paint',Zamak='d4cfc2',Silver='aaaba2',PrimerFC='bab4aa',GreyBlue='78868a',Vacant='d4ded3',PaperIce='b7c9d1',NightBlind='29363c',Drip='989487',Fade='999181')
swatches('metal',RustFC='7f452c',Flashing='353636',PurpleInk='35333c',Roll='616569',SilverRoll='a5a295')
swatches('window',Bay1='5b6260',Bay2='58666d',Bay3='4c555e',Bay4='444f55',Bay5='949b91')
R=random.Random(94213)
def meshblock(q,x,z,w,h):
 # Frosted high-level basement lights. The inner panel is visible behind
 # the deep outer concrete reveal and the folded edge of the channel.
 q.b('Basement   /   reveal',x,-.107,z,w,.168,h,'Ledge')
 q.b('Basement   /   frame',x,-.195,z,w-.093,.03,h-.077,'Silver')
 a,b=round((w-.113)/.156),round((h-.096)/.158)
 for i in range(a):
  for j in range(b):
   k=x+(w-.107)*((i+.5)/a-.5);t=z+(h-.093)*((j+.5)/b-.5)
   q.b('Cast glass',k,-.223,t,(w-.107)/a-.013,.073,(h-.093)/b-.013,R.choice(['Bay1','Bay2','Bay3','Bay5']),.009)
def grooves(q,x,w,z,Z):
 q.b('Portland pier   /   core',x,-.103,.5*(Z+z),w,.694,Z-z,'Aged')
 n=10
 for j in range(n):
  t=z+(Z-z)*(j+.5)/n;h=(Z-z)/n-.006
  q.b('Portland pier   /   course',x,-.426,t,w-.006,.096,h,
    R.choice(['Dove','CreamBath','ShellStone','CreamBath'])if j>0 else'Plinth',.0025)
  if j in (0,1,8,9):
   for i in range(5):
    d=R.uniform(.081,.93)*h
    q.b('Stone   /   streak',x+R.uniform(-.392,.392)*w,-.4743,t+(h-d)*.497,
       R.uniform(.004,.037),.001,d,'Drip'if i<2 else'Aged')
def sash(q,x,lane,shade,w=1.17):
 low,head=1.566,3.865
 q.b('Frame   /   edge',x,-.111,2.713,w,.112,head-low,'Roll')
 q.b('Frame   /   rear',x,-.176,2.713,w-.049,.013,head-low-.072,'Bay'+str(lane%5+1))
 for s in (-1,1):
  q.b('Aluminium jamb',x+s*(w*.5-.039),-.219,2.713,.059,.097,head-low,'Zamak',.003)
  q.b('Seal',x+s*(w*.5-.073),-.251,2.713,.011,.012,head-low-.036,'Ledge')
  q.b('Track   /   stop',x+s*(w*.5-.026),-.279,2.713,.023,.021,head-low,'PrimerFC')
 for z,h in [(1.619,.088),(2.249,.065),(2.293,.027),(3.822,.055)]:
  q.b('Runner',x,-.229,z,w-.043,.111,h,'Silver' if z==2.293 else 'Zamak',.003)
 q.b('Handle',x+.009,-.297,2.226,.118,.042,.023,'SilverRoll',.003)
 q.b('Sash   /   reflection',x,-.255,2.72,w-.136,.009,2.136,'Crystal')
 if shade==1: # cream vertical blinds at low level
  for j in range(15):
   u=x+(j-7.)*(w-.138)/15
   q.b('Cloth drops',u,-.199,2.728,(w-.138)/15+.003,.007,2.123,'Etched'if j%4 else'Quartz',rot=.22)
   q.b('Weight',u,-.215,1.689,.021,.01,.031,'Lead')
 elif shade in (2,3):
  n=27 if shade==2 else 51
  for j in range(n):q.b('Slats',x,-.205,3.776-.04*j,w-.139,.03,.024,'PrimerFC'if shade==2 else 'NightBlind')
  for s in (-.29,.29):q.rod('Drawcord',(x+s,-.226,3.777),(x+s,-.226,3.793-n*.04),.0036,'Zamak',5)
 elif shade==4:
  q.b('Privacy film',x,-.209,1.941,w-.138,.029,.521,'Vacant')
  q.b('Roller',x,-.194,3.137,w-.135,.005,1.309,'PaperIce')
  q.b('Cord pull',x+w*.368,-.22,2.973,.003,.007,1.379,'Satin')
def bay(f,w,i):
 # Natural joints of the retained datum. The ground floor backs onto
 # the old warehouse mass. The new windows are independent assemblies.
 half=w*.5;span=1.38 if w>3.9 else 1.207
 key='Silica'if i%3 else'Mottled'
 f.rect('Core',-half,half,-.023,.558,-.064,4.441,'StoneChip')
 f.rect('Skirting',-half,half,-.329,-.053,-.054,.083,'Sludge')
 f.rect('Lintel',-span,span,-.352,.063,3.859,4.336,key)
 f.rect('Pier   /   grey',-span,span,-.368,.131,.771,1.492,key)
 f.rect('Central mullion',-.134,.134,-.366,.041,1.486,3.871,'Silica')
 f.rect('Sill',-span-.049,span+.049,-.417,.039,1.468,1.589,'StoneChip',.004)
 f.rect('Drip',-span-.051,span+.051,-.397,-.359,1.435,1.47,'Sludge')
 glass=(i%5 if i not in (0,6,7,13)else 4)
 for side in (-1,1):
  x=side*(span+.134)*.5
  sash(f,x,i+(side>0),glass,span-.128)
  width=half-span
  grooves(f,side*(span+width*.5),width,-.031,4.415)
  f.b('Reveal   /   edge',side*(span+.042),-.388,2.676,.12,.184,3.367,'Silica')
  f.b('Base   /   end',side*(span-.098),-.294,.404,.196,.174,.766,key)
 f.rect('Base   /   middle',-.069,.069,-.351,.051,.071,.801,'GreyCement')
 if i%3==0:
  f.rect('Blind base',-span,span,-.369,.051,.058,.797,'Silica')
 elif i%3==1:
  for side in (-1,1):meshblock(f,side*(span-.123)*.5,.409,span-.276,.716)
 else:
  for side in (-1,1):
   x=side*.607
   f.b('Basement window',x,-.125,.413,1.169,.258,.781,'Silver')
   f.b('Dark panel',x,-.264,.429,1.028,.072,.706,'Bay3')
   for t in (-1,1):f.b('Slender batten',x+t*.169,-.329,.442,.037,.076,.646,'Sash')
  f.b('Tie bar',0,-.337,.803,span*2,.124,.107,'Silica')
 for h in (4.276,4.312,4.503):
  f.b('Shadow bead',0,-.319,h,w,.273,.059,'Flashing')
 f.b('Black fascia',0,-.391,4.452,w,.287,.287,'Satin',.007)
 f.b('Drip',0,-.539,4.568,w,.045,.046,'Ink')
 f.rod('Conduit',(-half,-.48,4.211),(half,-.48,4.211),.012,'GreyCement',7)
 for u in (-1.102,.918):
  f.b('Clamp',u,-.482,4.21,.026,.052,.057,'Ledge')
 if i%2==0:
  f.b('Bulkhead   /   seal',-half+.421,-.509,3.831,.318,.118,.317,'Coal',.023)
  f.b('Bulkhead   /   opal',-half+.421,-.588,3.831,.267,.128,.248,'Frost',.044)
  f.rod('Supply',(-half+.421,-.511,3.915),(-half+.421,-.511,4.208),.011,'Ledge')
  f.b('Bulkhead   /   cap',-half+.421,-.572,3.979,.339,.184,.048,'Satin',.021)
def end(f,north):
 # Preserve the width and arrival level of both steps and the platform.
 f.b('Overlight   /   dark panel',0,-.759,3.712,2.631,.074,1.28,'Flashing')
 for j in range(69):f.b('Corrugated board',.0374*(j-34),-.8,3.712,.018,.024,1.248,'PurpleInk')
 f.b('Door   /   channel',0,-.8,3.076,2.698,.124,.077,'Roll')
 f.b('Frame back',0,-.706,1.806,2.192,.103,2.535,'Bay3')
 for j in (-1,1):
  x=.492*j
  f.b('Door inner',x,-.791,1.816,.912,.018,2.284,'Bay1' if north else 'Bay3')
  for t in (-1,1):
   f.b('Door jamb',x+t*.462,-.798,1.814,.051,.092,2.335,'Satin',.004)
  for z in (.646,2.976,2.584):
   f.b('Frame',x,-.803,z,.91,.103,.061,'Coal')
  f.b('Glazing',x,-.811,1.626,.852,.011,1.813,'Door')
  f.b('Safety notice',x,-.828,1.818,.307,.009,.139,'White')
  f.label('GLASS',x,-.835,1.807,.039,'Ink',limit=.225)
  f.b('Shoe',x,-.828,.752,.872,.063,.153,'Gun',.005)
  f.pipe('Pull',[(j*.116,-.827,1.406),(j*.116,-.956,1.406),(j*.116,-.956,1.924),(j*.116,-.827,1.924)],.017,'Nickel')
  f.b('Portland lining',1.593*j,-.521,2.284,1.017,.198,4.485,'Mottled')
  f.b('Casing',1.168*j,-.641,1.917,.264,.322,3.217,'Silica')
 f.b('Capping',0,-.607,4.447,4.31,.464,.297,'Ink')
 if north:
  f.b('Wayfinding',1.557,-.722,2.112,.716,.163,.991,'Pitch')
  f.label('Foster Court',1.557,-.808,2.376,.101,'White',limit=.582)
  f.label('North End',1.557,-.809,2.189,.076,'White',limit=.499)
  f.b('Yellow band',1.557,-.811,1.776,.674,.014,.021,'Safety')
  for s in (-1,1):
   f.pipe('Stainless handrail',[(s*1.226,-.85,1.462),(s*1.226,-1.081,1.462),(s*1.226,-2.351,1.015),(s*1.226,-2.486,1.015)],.022,'Brushed')
   for y,z in [(-1.,1.455),(-2.189,1.061)]:
    f.rod('Handrail   /   foot',(s*1.226,y,.252 if y> -1.6 else .132),(s*1.226,y,z),.021,'Ring')
 else:
  f.b('Assembly',-1.54,-.674,2.537,.81,.123,.937,'Green')
  for j,t in enumerate(['Assembly','points','To Anatomy Yard','& South Junction']):
   f.label(t,-1.54,-.742,2.778-j*.157,.081,'White',limit=.694)
  for i in range(6):
   f.b('Lift screen',.182+i*.248,-2.343,1.038,.081,.05,1.633,'Silver')
  f.pipe('Lift   /   guard',[(.012,-2.36,1.08),(.012,-2.36,1.979),(1.513,-2.36,1.979),(1.513,-2.36,1.132)],.027,'Brushed')
def build():
 R.seed(94213)
 grp('Foster   /   01   •   North and south ranges')
 for side,n,pitch in [(-1,7,4.304),(1,8,4.714)]:
  a=U.offset(0,.304 if side>0 else .013)
  for j in range(n):
   x=side*(2.414+pitch*(j+.5))
   f=a.offset(x,0.)
   if j==n-2:end(f,side<0)
   else:bay(f,pitch,j+(0 if side<0 else 7))
 grp('Foster   /   02   •   Back of Physiological Laboratory')
 ff=Axis(*local(112.471,-1.884,0)[:2],-pi/2)
 for j in (0,1):bay(ff.offset((j-.5)*3.668,0),3.668,15+j)
 grp('Foster   /   03   •   Delivery passage')
 U.b('Fascia',0,-.613,4.487,4.944,.303,.267,'Ink')
 U.b('Threshold sign',2.602,-.801,1.682,.581,.049,.223,'GreyCement')
 U.label('FOSTER',2.602,-.829,1.697,.062,'Lining',limit=.431)
 U.label('COURT',2.602,-.829,1.612,.062,'Lining',limit=.373)
 for s in [-1,1]:
  U.b('Eaves',2.563*s,-.601,4.477,.691,.478,.269,'Satin')
  U.rod('Cable',(2.769*s,-.603,4.247),(2.769*s,-.606,3.872),.015,'Lead',7)

