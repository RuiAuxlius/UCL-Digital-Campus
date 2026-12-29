"""Plan registered to the Wilkins range using the 20 m scale bar on Burwell's plan."""
from dining_parts import *
def door(f,w=2.327,opened=True,title=''):
 # Standing outside looking in. The dining-hall pair is held against the reveals.
 frame(f,0,0,1.79,w,.16,3.574,.074,K,.004,'Painted liner',bottom=False)
 h=2.401
 screen(f,0,0,2.941,w-.081,1.097,4,1,K,'clearPane',.042)
 t=(w-.162)*.5
 for s in(-1,1):
  a=f.at(s*t,.02,-s*1.51 if opened else 0)
  x=-s*t*.5
  frame(a,x,0,h*.5,t-.011,.068,h,.079,K,.003,'Door')
  screen(a,x,0,1.706,t-.147,1.284,2,1,K,'clearPane',.026)
  screen(a,x,0,.562,t-.156,.967,2,1,K,'clearPane',.027)
  for b in (-1,1):
   a.b('Push bar',x,b*.054,.991,t-.083,.049,.074,J,.003)
   a.b('Kick rail',x,b*.04,.096,t-.081,.027,.141,J,.003)
   a.rod('Pull',(-s*(t-.123),.096*b,.931),(-s*(t-.123),.096*b,1.323),.018,J,9)
 if title:
  f.b('Wayfinding',0,-.096,2.77,1.812,.06,.246,I,.003)
  f.txt(title,0,-.138,2.763,.132,K)
def gallery(s):
 f=P.at(0,0)
 # Two side aisles, round luminaires, pilasters, dark recessed ventilation grilles.
 g.group(ZONE+('03 North dining aisle' if s<0 else'04 South dining aisle'))
 for j in range(6):
  y=31.602+3.748*j
  a=f.at(s*7.061,y,T*s)
  for x,w,d,h,m in[(0,1.326,1.02,4.36,'rfAlabaster'),(0,1.403,1.123,.316,K)]:
   a.b('Arcade pier',x,0,h*.5,w,d,h,m,.009)
  for v in(-1,1):
   u=a.at(0,v*.51,0 if v<0 else pi)
   u.b('Annular frame',0,-.044,3.726,1.41,.147,.186,K,.007)
   u.b('Bed mould',0,-.055,3.881,1.493,.196,.116,W,.008)
   u.b('Ventilation',0,-.011,1.211,.941,.063,1.809,W)
   for i in range(30):u.b('Vent',0,-.047,.436+i*.053,.729,.014,.019,'rfCoir')
   if v<0:u.b('Aisle plinth',0,-.056,.169,1.461,.219,.324,W)
  if j<5:
   # Real extrados, increasing haunch thickness towards the spring.
   for k in range(18):
    u=k*pi/18;v=(k+1)*pi/18
    x=1.872+1.263*cos(u);X=1.872+1.263*cos(v)
    a.shape('Arched soffit',[(x*s,3.49+.779*sin(u)),(X*s,3.49+.779*sin(v)),(X*s,4.379),(x*s,4.379)],-.489,.489,'rfAlabaster')
 for j in range(7):
  y=29.694+3.755*j
  a=f.at(s*11.83,y,-T*s)
  if s<0 and j>=6:continue
  if s>0 and j==6:
   a.b('Service return',0,0,2.13,3.77,.363,4.26,'rfAlabaster');continue
  # Align glass and open pairs with historic openings. The last north door lies under the terrace bridge.
  if j%2:
   door(a,2.358,j in (1,3) or (j==5 and s>0),'Refectory'if j==3 else '')
  else:
   a.b('Sill',0,0,.52,2.389,.394,1.046,W)
   screen(a,0,0,2.276,2.392,2.492,4,2,K,'clearPane',.043)
   a.b('Stone cill',0,0,1.044,2.513,.558,.087,K,.008)
  for v in(-1,1):
   a.b('Masonry',1.535*v,0,2.18,.72,.436,4.36,W)
   a.b('Deep reveal',1.23*v,0,1.789,.12,.557,3.577,K,.005)
  a.b('Head',0,0,3.944,2.498,.509,.881,W)
  a.b('Soffit',0,0,3.562,2.663,.604,.088,K,.009)
 # Aisle seating, generally recessed between exits.
 rng=Random(1131+s)
 for y in(37.09,44.566):
  a=f.at(s*11.119,y,-s*T)
  a.ins('Refectory • Booth',0,0)
  for side in(-1,1):
   u=side*.978
   table(a.at(u,-.666),1.601,.683)
   for side2 in(-1,1):
    chair(a,u+.349*side2,-1.337,0,rng,True)
   if (y>40)==(s>0) and side<0:tray(a,u-.184,-.711,0,rng)
 for i in range(5):
  a=f.at(s*7.919,29.426+i*3.748)
  if i in (0,2,4):quad(a.at(0,0,.785),rng,i in (0,4))
 # More depth than a luminous disk. Each circle has a housing, opal return and wire drops.
 for i in range(6):
  y=30.026+i*3.804
  p=f.at(9.563*s,y)
  p.ins('Refectory • Halo 0',0,0)
  p.light('Refectory | opal hoop',0,0,3.091,77.,2.066,1.816)
  p.light('Refectory | bounce',0,0,3.469,56.,2.063,1.834,(0,0,4.267))
  p.light('Refectory | borrowed light',2.039*s,0,2.461,99.,1.746,2.447,(0,0,1.053),(.791,.887,1.))
 for i in range(14):
  f.b('Tiled border',s*9.673,28.459+1.633*i,-.003,4.083,1.626,.025,'rfSand'+str(rng.randint(1,3)))
def shell():
 g.group(ZONE+'01 Floorboards and acoustic coffers')
 P.slab('Floor deck',-12.,12.,27.131,54.934,-.208,-.012,'rfCoir')
 rng=Random(304)
 for i in range(69):
  x=.209*(i-34);lo=27.139
  for j in range(16):
   hi=min(lo+(rng.uniform(1.684,2.823)if j else rng.uniform(.173,2.842)),54.934)
   P.b('Board',x,(lo+hi)*.5,-.008,.207,hi-lo-.003,.016,'rfOak'+str(rng.randint(1,3)))
   lo=hi
   if lo>54.932:break
 for s in(-1,1):
  P.slab('Aisle ceiling',min(11.986*s,6.39*s),max(11.986*s,6.39*s),27.36,50.511 if s<0 else 51.983,4.28,4.438,W)
  P.b('Bronze strip',7.2*s,41.041,.004,.037,27.758,.008,J)
  P.b('Aisle strip',7.431*s,41.04,-.001,.45,27.771,.021,'rfSand1')
  P.b('Rear floor',9.989*s,53.436,-.006,5.256,3.126,.026,'rfSand2')
 P.slab('Ceiling',-6.78,6.78,27.31,55.184,4.291,4.414,W)
 for i in range(-7,8):
  x=i*.854
  P.b('Acoustic panel',x,40.897,4.245,.79,26.713,.079,'rfAlabaster')
  for j in range(6):
   P.b('Micro perforation',x+.119*(j-2.5),40.898,4.201,.009,26.712,.009,K)
 for j in range(33):
  y=27.64+j*.838
  P.b('Acoustic seam',0,y,4.192,12.34,.062,.042,K)
 for s in(-1,1):
  P.b('Central lighting trough',s*2.986,41.076,4.083,.966,27.461,.229,K,.032)
  P.b('Concealed luminous ceiling',s*2.984,41.077,3.963,.879,27.428,.031,E)
  for i in range(7):
   y=29.871+i*3.729
   P.light('Refectory | ceiling slot',s*2.986,y,3.889,137.,1.015,3.446)
 # Hall entrance with a second row of doors set back in the vestibule.
 P.wall(-11.94,11.94,27.37,0,4.36,W,[(0,2.316,3.581)],.371)
 door(P.at(0,27.341,pi),2.339,True,'Lower Refectory')
 for i in (-1,1):
  P.b('Electronic sign',i*3.919,27.616,1.896,1.213,.081,.812,I)
  P.b('Paper',i*3.919,27.666,1.896,1.089,.025,.742,V if i<0 else 'rfMoss')
  P.at(i*3.919,27.687,pi).txt('W I L K I N S',0,-.01,1.945,.114,W)
  P.b('Lining',i*10.876,25.448,2.087,1.801,4.031,4.196,'rfAlabaster')
  P.b('Entrance return',i*2.921,25.164,1.847,.169,4.581,3.701,W)
 P.slab('Entrance floor',-3.15,3.15,22.149,27.545,-.163,0,'rfSand2')
 P.slab('Vestibule soffit',-3.124,3.124,22.216,27.481,3.446,3.551,'rfAlabaster')
 P.b('Airlock',0,22.933,1.772,6.211,.203,3.561,W)
 screen(P,0,23.076,1.401,2.445,2.688,4,2,I,'nOpal')
 P.b('Door rail',0,23.009,1.162,2.633,.207,.063,J)
 P.light('Refectory | entrance',0,24.92,3.36,82.,3.153,1.921)
 for i in range(13):P.b('Oak battens',1.251*(1 if i%2 else -1),23.535+i*.262,3.342,2.957,.071,.084,B)
 for s in(-1,1):gallery(s)
 P.slab('North return',-11.997,-6.42,49.479,49.777,0,4.386,W)
 P.slab('Recess',-9.673,-7.371,49.357,49.479,.091,2.511,D)
 P.slab('Service core',-11.987,-6.817,49.684,54.946,-.065,4.409,'rfAlabaster')
 P.slab('Lift core',7.182,11.972,49.623,55.016,-.065,4.109,'rfAlabaster')
 P.b('Store return',6.859,52.117,2.089,.68,5.968,4.218,W)
 P.b('North store',-6.84,52.117,2.089,.68,5.992,4.218,W)
 for s in(-1,1):
  for i in range(42):
   P.b('Oak lath',s*6.428,49.242+.134*i,1.963,.184,.057,3.942,D)
  P.b('Banquette',s*6.069,51.812,.203,.754,4.316,.403,I)
  P.b('Oxblood seat',s*6.069,51.812,.421,.765,4.316,.145,V,.032)
  for j in range(6):P.b('Pad',s*6.293,51.812,.596+j*.239,.254,4.324,.234,V,.026)
  for i in range(3):
   a=P.at(s*5.388,50.52+1.317*i,-T*s)
   a.ins('Refectory • Two places',0,0)
   for k in(-1,1):chair(a,.311*k,-.67,0,rng)
 P.light('Refectory | rear wash',0,52.118,3.312,94.,5.227,3.191)
def tables():
 g.group(ZONE+'02 The long tables')
 rng=Random(1421)
 for y in (35.36,46.588):
  for s in (-1,1):
   x=3.452*s
   a=P.at(x,y)
   a.ins('Refectory • Banquette',0,0)
   for v in(-1,1):
    for j in range(4):
     b=a.at((j-1.5)*1.303,.988*v,pi if v>0 else 0)
     b.ins('Refectory • Two places',0,0)
     for k in(-1,1):chair(b,.322*k,-.704,0,rng)
     if rng.random()<.42:tray(b,.248,-.132,0,rng)
     if rng.random()<.24:b.ins('Refectory • Carafe',-.502,.202,.754)
   for j in range(8):
    u=(j-3.5)*.664
    for v in(-1,1):
     a.col('Pendant cable',u,.352*v,3.549,.005,1.32,J,6)
     a.col('Pencil lamp',u,.352*v,2.807,.026,.218,K,10)
     a.col('Frosted tip',u,.352*v,2.692,.021,.028,E,10)
 for i,y in enumerate((39.081,42.838)):
  for s in(-1,1):
   f=P.at(s*3.479,y)
   f.b('Walnut encased support',0,0,2.094,.757,.773,4.194,D,.009)
   f.b('Skirting',0,0,.081,.818,.836,.162,I)
   f.b('Veneer',0,-.388,1.901,.579,.019,3.68,'rfAsh')
   for v in(-1,1):
    a=f.at(0,0,0 if v<0 else pi)
    for p in(-1,1):
     a.b('Socket',.173*p,-.407,.973,.173,.021,.093,K)
     for u in(-.056,.056):a.b('Switch',p*.173+u,-.42,.976,.021,.009,.039,D)
     for j in (-1,0,1):
      if p>0:continue
      z=2.711+.075*j
      a.col('Pendant cable',j*.123,-.468,(4.22+z)*.5,.006,4.22-z,K,8)
      a.col('Opal pen',j*.123,-.468,z,.028,.231,K,10)
      a.col('Tip',j*.123,-.468,z-.08,.029,.059,E,10)
   for j in (-1,1):
    b=f.at(j*1.658,0)
    table(b,2.371,.886)
    for v in(-1,1):
     for k in(-1,0,1):chair(b,k*.643,v*.709,pi if v>0 else 0,rng)
    if j*s>0:tray(b,.519,-.117,0,rng)
   if i==0:f.ins('Refectory • Halo 1',0,1.876)
 for s in (-1,1):
  P.col('Slender column',3.448*s,31.602,2.129,.182,4.257,D,22)
  P.col('Slender column',3.448*s,50.278,2.129,.182,4.257,D,22)
  for i,x in enumerate((1.521,3.814,5.746)):
   quad(P.at(s*x,29.584,.785),rng,i==1)
  for x in(1.499,5.59):quad(P.at(x*s,31.47,.785),rng)
  quad(P.at(2.179*s,51.618,.785),rng,s==1)
 P.b('Landing table',0,51.915,.689,.902,1.457,.096,W,.008)
 P.b('Service plinth',0,51.915,.336,.768,1.328,.672,D,.006)
 for i in range(-2,3):
  for j in range(-3,4):P.ins('Refectory • Carafe',i*.135,51.915+j*.152,.737)
 P.b('Suspension',0,51.933,3.697,5.281,.083,.148,I,.006)
 P.b('Menu',0,51.913,3.467,3.231,.142,.489,D,.009)
 P.txt('W I L K I N S     /     R E F E C T O R Y',0,51.829,3.459,.138,K)
 for v in(-1,1):
  P.b('Station',3.681*v,54.734,.436,1.082,1.414,.872,'rfKitchen',.008)
  P.b('Counter',3.681*v,54.734,.933,1.226,1.629,.129,K,.023)
  f=P.at(v*3.682,54.885)
  f.b('Payment terminal',0,.1,1.229,.513,.124,.368,I,.008)
  f.b('Window',0,.038,1.23,.48,.02,.325,'rfMint')
  f.txt('Café',0,.01,1.23,.071,W)
 P.b('Bridge soffit',0,54.627,3.687,12.939,.553,.714,W)
 for x in (-6.118,-.488,.488,6.118):
  P.b('Supporting pier',x,54.627,1.729,.364,.673,3.458,W)
 P.b('West face',0,54.627,1.729,.903,.623,3.458,'rfHint')
def views():
 name='Wilkins Refectory · '
 spot(1600,name+'Long tables',(0,28.127,1.494),(0,46.362,1.721),29,.33)
 spot(1601,name+'North oculus',(2.097,40.958,1.643),(-11.847,40.465,1.839),26,.36)
 spot(1602,name+'Cloister and hoops',(-9.283,47.311,1.437),(-9.576,33.431,1.737),22,.22)
 spot(1603,name+'The window seat',(-7.748,40.234,1.501),(-10.983,44.253,1.327),36,.31,focus=5.117)
 spot(1604,name+'Coffee and tray',(-4.894,39.952,1.144),(-4.613,39.013,.814),45,.43,focus=.973,stop=3.8)
 spot(1605,name+'Last sitting',(1.668,53.236,1.583),(-1.158,39.497,2.096),24,.23)
 spot(1606,name+'The halo and the aisle',(6.551,40.993,1.449),(-3.992,40.291,1.841),20,.32)
 spot(1607,name+'Entering for lunch',(0,24.219,1.612),(0,37.519,1.559),27,.27)
def build():
 shell();tables();views()
