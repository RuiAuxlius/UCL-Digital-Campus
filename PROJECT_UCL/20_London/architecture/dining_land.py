"""Wilkins Terrace. Opening in the upper deck and the public stair to the refectory.
Stair endpoints trace OSM 680050672/675/673, 90028607. Exact risers interpreted.
"""
from dining_parts import *
from math import ceil
from shapely.geometry import Polygon,box
import shapely
import central
G=.704;U=.794;A=1.364;HALF=Z+1.44;AX=-22.21
# Cross-sectional control points in local x, y, z. The upper entrances agree
# with existing floor heights in the Wilkins building.
PORT=-31.425
PLAZA='81 Wilkins Terrace / '
def guard(f,y,a,b,z,h=1.078,bar=.097):
 if b-a<=.02:return
 for dz,r in((h,.025),(.111,.014),(h-.066,.014)):
  f.rod('Handrail',(a,y,z+dz),(b,y,z+dz),r,I,10)
 n=ceil((b-a)/1.564)
 for i in range(n+1):f.b('Iron post',a+(b-a)*i/n,y,z+h*.493,.037,.052,h,I,.002)
 if bar:
  n=ceil((b-a)/bar)
  for i in range(n):f.b('Picket',a+(b-a)*(i+.5)/n,y,z+h*.512,.013,.027,h-.149,I,.002)
def stair(f,z,Z1,span,run,n,sides=(-1,1),solid=False,fill=None):
 # Local direction +Y. The top is shared with adjacent inset landings.
 h=(Z1-z)/n;d=run/n;onrise=h>0
 for i in range(n):
  y=d*(i+.5);t=z+h*(i+1)
  b=t-.243 if not solid else float(fill if fill!=None else min(z,Z1)-.203)
  f.slab('Portland tread',-span*.5,span*.5,y-d*.5,y+d*.5,b,t,'rfLimestone',.003)
  f.b('Landing contrast',0,y-d*.5+.05 if onrise else y+d*.5-.05,t+.001,span-.017,.052,.004,'rfAsh')
  f.b('Recessed brass',0,y-d*.5+.1 if onrise else y+d*.5-.1,t+.001,span-.027,.006,.004,J)
 for s in sides:
  x=s*(span*.5-.096)
  f.path('Stair rail',[(x,-.182,z+.907),(x,0,z+.909),(x,run,Z1+.909),(x,run+.263,Z1+.91)],.026,I,9)
  for dz in(.143,.829):
   f.rod('Lower rail',(x,0,z+dz),(x,run,Z1+dz),.013,I)
  nvert=ceil(run/.103)
  for j in range(nvert+1):
   t=j/nvert
   f.b('Rail post',x,t*run,z+(Z1-z)*t+.423,.026 if j%12==0 else .015,.039 if j%12==0 else .017,1.026 if j%12==0 else .821,I)
def seat(f,w=1.284):
 f.b('Bench plinth',0,0,.189,w-.09,.534,.376,I,.019)
 for i in range(15):
  x=(i-7)*w/15
  f.b('Ash batten',x,0,.429,w/15-.009,.683,.069,B,.005)
  for v in(-1,1):f.b('Folded ash',x,v*.306,.249,w/15-.009,.066,.33,'rfBirch',.004)
 for i in(-1,1):f.b('End rail',i*(w*.5+.016),0,.249,.043,.71,.451,I,.009)
def bistro():
 # Patio furniture. The lattice pattern is open geometry in the moulded back.
 with g.prototype('Refectory • Court chair'):
  f=O
  for i in (-1,1):
   for j in(-1,1):
    f.rod('Tapered leg',(.214*i,.207*j,.012),(.159*i,.151*j,.436),.012,I,8,.022)
   f.path('Side rail',[(i*.207,.189,.413),(i*.201,.122,.597),(i*.196,-.122,.649),(i*.203,-.202,.693)],.014,'rfKitchen',7)
  f.b('Moulding',0,0,.447,.429,.423,.042,'rfKitchen',.016)
  for k in (-1,1):
   for m in range(-3,4):
    a=.087*m
    u=max(-.192,a-.086);v=min(.192,a+.086)
    if v-u<.012:continue
    def pt(x):
     z=.639+k*(x-a)*1.989
     return x,-.198-.138*(z-.47),z
    f.rod('Woven back',pt(u),pt(v),.009,'rfKitchen',6)
  for m in(-1,1):f.rod('Back post',(m*.204,-.202,.462),(m*.199,-.242,.809),.017,'rfKitchen',7)
  f.rod('Crest',(-.206,-.242,.809),(.206,-.242,.809),.022,'rfKitchen',8)
 with g.prototype('Refectory • Patio table'):
  O.col('Circular top',0,0,.739,.551,.047,W,29)
  O.tor('Chrome edge',0,0,.735,.546,.011,J)
  O.col('Base',0,0,.031,.269,.046,I,20)
  O.col('Stem',0,0,.369,.054,.689,I,14)
  O.col('Spreader',0,0,.676,.141,.069,I,14,.189)
def table_out(f,rng):
 f.ins('Refectory • Patio table',0,0)
 for j in range(4):
  a=f.at(0,0,j*T+.785)
  a.ins('Refectory • Court chair',rng.uniform(-.046,.046),rng.uniform(-.871,-.787),0,rng.uniform(-.12,.16))
def subfloor():
 g.group(PLAZA+'01 The two lower cloisters')
 # The roofs of the covered walks are below the windows of the upper refectory.
 # North walls stop below the bridge connecting to JBR. Low south wing continues
 # around the corner beneath the short pedestrian bridge to the garden.
 rng=Random(574)
 bistro()
 for s,x,a,b,n in [(-1,-15.299,23.036,46.966,8),(1,14.938,23.901,55.074,10)]:
  f=P.at(x,0,0)
  h=3.483 if s<0 else 3.431
  near,far=sorted((11.904*s,x+s*.215))
  f.b('Architrave',0,(a+b)*.5,h-.138,.389,b-a+.076,.277,W,.008)
  f.b('Roll',.125*s,(a+b)*.5,h-.273,.186,b-a+.108,.078,'rfAlabaster',.008)
  O.slab('Cloister coping',near,far,a,b,Z+h,Z+h+.167,'lead')
  O.slab('Bedded soffit',near,far,a,b,Z+h-.148,Z+h,W)
  O.slab('Cloister perimeter',near,far,a-.172,b+.187,Z-.132,Z,W)
  for i in range(n+1):
   y=a+.127+(b-a-.217)*i/n
   if s>0 and i in (8,9):continue
   f.col('Round support',0,y,(h-.243)*.5,.154,h-.238,'rfAlabaster',20,.141)
   for q,r,d in ((.049,.233,.096),(.143,.207,.109),(.209,.182,.039),(h-.437,.16,.04),(h-.388,.192,.062),(h-.349,.213,.051)):
    f.col('Entasis',0,y,q,r,d,W,20)
   f.b('Capital',0,y,h-.29,.466,.467,.082,W,.009)
   f.b('Base',0,y,.031,.477,.477,.062,K,.003)
   if i%2==0:
    f.col('Downlight',-1.276*s,y,h-.159,.106,.034,E,16)
    f.light('Refectory | cloister',-1.276*s,y,h-.186,17.11,.291,.294)
  O.slab('Riser',near,far,a-.123,a+.067,Z,.125,'stock')
 # Lower pavement. The east return flight and its landing are detailed separately.
 for x0,X,a,b in[(-21.12,-15.43,23.184,46.978),(14.977,16.331,24.012,48.195),(15.019,20.807,48.11,55.081),
                  (16.289,47.484,23.945,29.127),(-23.549,-21.08,28.873,46.985)]:
  O.slab('Bedding',x0,X,a,b,Z-.167,Z-.025,'rfCoir')
  nx=max(1,round((X-x0)/1.171));ny=max(1,round((b-a)/.697))
  dx=(X-x0)/nx;dy=(b-a)/ny
  for i in range(nx):
   for j in range(ny):
    O.b('Limestone',x0+(i+.5)*dx,a+(j+.5)*dy,Z-.015,dx-.004,dy-.005,.031,'rfSand'+str(rng.randint(1,3)))
 for y in(27.897,30.754,33.527,41.356,44.337):
  p=P.at(-16.997 if y!=30.754 else -18.014,y,rng.uniform(-.254,.221))
  table_out(p,rng)
  if y in (30.754,44.337):tray(p,.027,-.108,.096,rng)
 O.slab('West retaining wall',-21.127,-12.,22.897,23.179,Z,.653,'stock')
 O.slab('East retaining wall',-21.127,-12.,46.984,47.159,Z,.61,'rfLimestone')
 O.slab('Lightwell return',-21.138,-20.979,23.052,29.34,Z,U,'rfAlba')
 # The slab above this bay turns towards the old North Cloister.
 O.slab('West end',-23.559,-20.921,28.906,29.197,Z,U,'rfLimestone')
 O.slab('Western flank',-20.876,-19.119,23.163,29.262,Z,U-.489,'rfLimestone')
 O.slab('Link to Bentham',-20.965,-12.048,47.007,55.608,.116,.418,'rfLimestone')
 O.slab('East return below bridge',-20.919,-12.014,49.832,55.307,Z,.38,'rfLimestone')
 O.slab('Lightwell wall',-19.151,-19.021,23.083,29.239,Z,.732,'rfLimestone')
 O.slab('External wall',-23.813,-23.403,29.256,47.216,Z,U+.044,'rfAlba')
 for j in range(18):
  O.b('Weep joint',-23.385,29.947+.972*j,Z+1.96,.019,.008,3.714,'rfCoir')
 for s in(-1,1):
  for j in range(15):
   O.b('Channel',-15.631,s*5.716+36.969+.258*(j-7),Z+.002,.163,.25,.014,I)
   for i in range(7):O.b('Grating',-15.643,s*5.716+36.969+.258*(j-7)+.029*i-.092,Z+.01,.143,.009,.018,J)
 for y in(25.356,29.772,35.049,40.382,44.832):
  for x in(-15.882,-20.423):
   if x<-19 and 34<y<40:continue
   P.col('Well fitting',x,y,.011,.112,.043,J,17)
   P.col('Lens',x,y,.034,.087,.017,'rfHearth',17)
def northsteps():
 g.group(PLAZA+'02 Two return stairs')
 # Both upper runs arrive at a single shared landing with the last flight turning east.
 O.slab('Landing',-23.444,-20.919,35.594,39.292,Z-.056,HALF,'rfLimestone')
 stair(Room(AX,29.016),U,HALF,2.469,6.578,17,solid=True,fill=Z-.071)
 stair(Room(AX,46.997,pi),U,HALF,2.469,7.706,17,solid=True,fill=Z-.071)
 stair(Room(-20.919,37.447,-T),HALF,Z,3.414,2.519,9,solid=True,fill=Z-.071)
 for s in(-1,1):
  y=37.435+s*1.813
  O.b('Retaining face',-19.621,y,Z+.776,2.906,.247,1.577,'rfAlba')
 for y in(30.198,33.343,41.457,44.68):
  d=1.89
  O.b('Planting box',-20.338,y,Z+.273,1.03,d,.547,'rfLimestone',.009)
  O.b('Soil',-20.338,y,Z+.553,.866,d-.209,.049,D)
  for i in range(24):
   t=i*2.398;x=-20.363+.308*cos(t);v=y+.732*sin(t)
   for j in range(3):P.rod('Grass',(x,v,.535),(x+.124*sin(t+2.094*j),v+.137*cos(t+2.094*j),.738+.086*sin(t)),.011,'leaf'+str(j+1),5,.002)
 guard(O.at(-23.462,29.134,T),0,0,17.814,U,1.017,.108)
 for a,b,x in((23.057,29.236,-19.124),(47.121,48.239,-21.028)):
  guard(O.at(x,a,T),0,0,b-a,U)
 guard(O,29.179,-20.869,-19.143,U)
 guard(O,47.096,-20.861,-12.477,U)
def southsteps():
 g.group(PLAZA+'03 Japanese Garden stairs and sunken walk')
 # Return on the centreline of OSM 90028607. Numerical levels and assumptions accompany each build.
 a=A-(A-Z)*8/29;b=A-(A-Z)*23/29
 stair(Room(20.626,49.427,T),A,a,1.79,2.316,8,solid=True,fill=Z-.072)
 O.slab('Garden landing',16.351,18.311,48.449,50.323,Z-.078,a,'rfSand1')
 stair(Room(17.388,50.318),a,b,1.836,3.553,15,solid=True,fill=Z-.076)
 O.slab('Second turn',16.403,18.312,53.871,55.083,Z-.079,b,'rfSand2')
 # The reported point at 54.304 is near the centre of a turning platform.
 # Widen the platform into the well, never through an adjacent SC structure.
 O.slab('East platform',16.278,16.545,53.586,55.073,Z-.074,b,'rfSand2')
 stair(Room(16.368,54.301,T),b,Z,1.389,1.82,6,solid=True,fill=Z-.109)
 O.slab('Service flank',18.388,20.834,50.328,55.103,Z-.036,A-.111,'rfSand1')
 O.slab('Garden retaining',16.325,16.547,29.019,48.489,Z-.054,G,'stock')
 O.slab('Outer return',20.536,20.784,50.374,55.166,Z,A,'rfSand1')
 O.slab('Landing edge',16.385,20.689,48.29,48.507,Z,A,'rfSand1')
 O.slab('Garden crest',16.247,16.487,48.114,50.331,Z,a,'rfLimestone')
 O.slab('Garden side',18.328,18.502,50.332,55.109,Z,A,'rfLimestone')
 O.slab('French drain',18.388,20.899,50.393,55.047,A-.121,A,'rfSand1')
 O.slab('Basement end',11.848,20.686,55.067,55.223,Z,.023,'stock')
 O.slab('South cloister flank',15.55,47.433,23.763,23.989,Z,.234,'stock')
 O.slab('Approach ramp return',16.282,47.492,29.11,29.279,Z,G-.093,'stock')
 O.slab('East passage end',47.394,47.659,23.81,29.352,Z,.697,'rfLimestone')
 guard(O,48.373,16.265,20.553,A)
 guard(O,50.411,18.31,20.633,A)
 guard(O.at(18.43,50.414,T),0,0,4.39,A)
 guard(O.at(16.282,29.222,T),0,0,18.994,G)
 guard(O.at(16.273,48.295,T),0,.071,1.601,a)
 for x in(29.929,32.749):
  for y in(24.342,28.793):
   O.b('Bridge bearer',x,y,Z+1.977,.22,.43,4.125,'rfLimestone')
 for x in(17.103,20.274,23.448,26.609,29.788,32.95,36.097,39.348,42.493,45.677):
  a=P.at(x,24.097)
  a.b('Arched sash',0,0,2.207,1.728,.213,2.021,I)
  screen(a,0,.124,2.204,1.691,2.039,3,3,'sash','darkglass')
  a.b('Lintel',0,0,3.268,2.115,.417,.121,K)
  a.b('Sill',0,.01,1.116,2.115,.348,.131,K)
  a.b('Reveal',1.484,-.007,1.891,.317,.315,3.881,'rfStock')
  if 28<x<36:continue
  O.b('Wall pack',x,24.326,-.631,.252,.124,.216,I,.009)
  O.b('Diffuser',x,24.378,-.654,.196,.071,.133,'rfHearth')
 for j in range(5):
  a=P.at(17.711+j*6.128,29.011)
  a.b('Steel leaf',0,-.043,1.138,1.901,.122,2.277,D)
  for s in(-1,1):
   a.b('Service light',s*.412,-.126,1.572,.566,.062,.848,'darkglass')
   a.b('Protection',s*.48,-.127,.243,.861,.041,.36,J)
   a.b('Handle',s*.109,-.158,1.087,.071,.109,.516,I)
  frame(a,0,-.123,1.179,2.067,.239,2.355,.112,W,.005,'Door lining',False)
  a.b('Wayfinding',0,-.157,2.636,1.663,.077,.243,I)
  a.txt(('UCL','ACBE','UCL','ACBE','UCL')[j],0,-.202,2.616,.143,W)
def build():
 subfloor();northsteps();southsteps()

