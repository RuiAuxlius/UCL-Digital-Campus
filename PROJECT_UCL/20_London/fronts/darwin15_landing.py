"""Lower flight. Parts fitted to the retained B40 model, in the Darwin frame.
The teal return, grey skirtings, oak rail and small inset downlights follow
the building-guide circulation photographs. Exact joints and fittings inferred.
"""
from darwin15_parts import *
def build():
 group('27 Basement / lime lining and reveals')
 # White boards across the facing wall. Keep the camera turn clear at x=166.
 rear=Face(X0,-64.957,pi)
 for i in range(12):
  t=-3.058+(i+.5)*.522
  rear.box(t,.007,-1.024,.520,.013,3.729,('Plaster','Cloud','Plaster','White')[i%4],'Lining panel')
  rear.box(t-.2606,.009,-1.054,.0018,.012,3.663,'Plinth','Shadow gap')
 rear.box(.071,.018,-2.914,6.34,.029,.124,'Mat','Skirting')
 rear.box(.071,.019,-2.847,6.34,.031,.011,'Satin','Top trim')
 # Flush vertical corner guards, following the teal portal colour.
 for x in (-2.931,2.752):
  rear.box(x,.013,-1.622,.071,.024,2.458,'Aluminium','Return strip',.003)
  rear.box(x,.029,-1.592,.041,.009,2.515,'Lake','Laminate')
 side=Face(172.17,-63.479,-pi/2)
 side.box(0,.019,-2.913,2.949,.029,.126,'Mat','Skirting')
 side.box(-.85,.025,-1.369,.431,.038,.695,'Aluminium','Notice sleeve',.006)
 side.box(-.85,.048,-1.37,.401,.006,.674,'Paper','Printed acrylic')
 for i in range(4):
  side.box(-.85,.053,-1.177-i*.068,.312,.003,.014,'Lake','Printed rule')
 # Two little pools of light on the final flight and a band of green
 # above the return. No directional or emergency instructions are modelled.
 P(X0,-64.867,.433,.514,.112,.181,'Enamel','Ceiling box',0,.014)
 P(X0,-64.806,.409,.477,.029,.101,'GreenLamp','Maintained panel',0,.009)
 for x in (166.714,167.793,169.968,171.164):
  post(x,-64.338,.841,.117,.071,'White','Plaster ring',18)
  post(x,-64.338,.807,.085,.016,'Opal','Downlight',18)
  post(x,-64.338,.794,.065,.014,'Bright','Reflector',18)
 group('28 Basement / paired stair strings')
 for s in (-1,1):
  # Thin nosing caps on each side. The upper return and the basement
  # floor meet in the existing tread system, which remains the support.
  for j in range(2):
   z=Z-1.98*j;y=S-j*4.368
   a=X0+s*1.252
   for k in range(12):
    t=y-(k+.5)*.263;h=z-.165*(k+1)
    P(a,t,h-.103,.075,.264,.218,'Warm','Raking skirting')
    P(a,t,h+.012,.077,.263,.012,'Satin','Nosing edge')
    if k%3==0:
     post(X0+s*1.214,t+.108,h+.024,.046,.045,'Nickel','Socket',12)
   for k in range(5):
    v=y-.789*k;h=z-.495*k
    tie((a-.041*s,v,h-.058),(a+.014*s,v,h-.058),.029,'Steel','Newel bolt',10)
    dome((X0+s*1.214,v,h+.86),.043,'Oak','Returned rail',12,5)
   # Stringer sloped with the 165/263 mm pitches.
   tie((a,y,z-.228),(a,y-3.156,z-2.208),.055,'Mouse','String',8)
  P(X0+s*1.248,S-3.762,Z-2.076,.071,1.212,.214,'Warm','Landing kerb')
  P(X0+s*1.249,S-3.762,Z-1.959,.079,1.212,.022,'Nickel','Kerb arris')
  # Continuous skirting on the two outer halls and a corner shoe.
  P(X0+s*2.906,-59.717,-2.904,.035,5.751,.144,'Mouse','Outer skirting')
  for k in range(2):
   y=S-3.156-k*1.212
   x=X0+s*1.214
   post(x,y,Z-1.956,.061,.047,'Steel','Plate',14)
   post(x,y,Z-1.938,.04,.016,'Nickel','Collar',12)
   for n in (-1,1):post(x,y+n*.042,Z-1.93,.006,.014,'Darkgrey','Flush pin',7)
 # Edge of the B40 screen and the adjacent teal lobby frame.
 f=Face(164.347,-55.810,pi/2)
 for sign in (-1,1):
  x=sign*1.37
  f.box(x,.069,-1.611,.031,.02,2.687,'Satin','Door stop')
  f.box(x,.055,-2.896,.046,.041,.141,'Graphite','Floor guard')
  for k in range(3):
   f.box(sign*1.006,.091,-2.709+.782*k,.029,.037,.116,'Inox','Pivot plate')

