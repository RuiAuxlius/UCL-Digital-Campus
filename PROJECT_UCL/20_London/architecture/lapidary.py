"""Narrow monoline capitals and an incised, filled stone panel for the west stairs.
Shapes are our own, laid out to the four lines on the 1914-19 dedication.
The tag and archive retain the complete spelling alongside the cut geometry.
"""
from math import cos,sin,pi,tau
import shapely as sh
from shapely import LineString,Polygon
from shapely.geometry.polygon import orient
import geo
def bow(x,y,a,b,rx,ry,n=20):
 return [(x+rx*cos(a+(b-a)*i/n),y+ry*sin(a+(b-a)*i/n))for i in range(n+1)]
GLYPHS={
'A':(.76,[[(0,0),(.38,1),(.76,0)],[(.127,.349),(.633,.349)]]),
'B':(.625,[[(0,0),(0,1),(.293,1)]+bow(.293,.767,pi/2,-pi/2,.265,.233,12)+[(0,.534)],[(.248,.534)]+bow(.34,.267,pi/2,-pi/2,.266,.267,12)+[(0,0)]]),
'C':(.743,[bow(.397,.5,.686,tau-.686,.394,.50,25)]),
'D':(.696,[[(0,.0),(0,1)]+bow(.252,.5,pi/2,-pi/2,.443,.5)+[(0,0)]]),
'E':(.548,[[(.548,1),(0,1),(0,0),(.548,0)],[(0,.52),(.484,.52)]]),
'F':(.538,[[(.538,1),(0,1),(0,0)],[(0,.52),(.454,.52)]]),
'G':(.829,[bow(.409,.5,.765,tau-.14,.401,.50,25)+[(.806,.474),(.481,.474)]]),
'H':(.712,[[(0,0),(0,1)],[(.712,0),(.712,1)],[(0,.515),(.712,.515)]]),
'I':(.044,[[(.022,0),(.022,1)]]),
'J':(.512,[[(.512,1),(.512,.25)]+bow(.254,.25,0,-pi,.256,.246,12)]),
'K':(.629,[[(0,.0),(0.,1.)],[(.618,1),(0,.455),(.629,0)]]),
'L':(.529,[[(0,1),(0,0),(.529,0)]]),
'M':(.96,[[(0,0),(.125,1),(.48,.02),(.836,1),(.96,0)]]),
'N':(.754,[[(0,0),(0,1),(.754,0),(.754,1)]]),
'O':(.866,[bow(.433,.5,0,tau,.433,.5,31)]),
'P':(.582,[[(0,0),(0,1)]+bow(.284,.72,pi*.5,-pi*.5,.297,.28,14)+[(0,.44)]]),
'R':(.637,[[(0,0),(0,1)]+bow(.271,.737,pi*.5,-pi*.5,.284,.263,15)+[(0,.474)],[(.236,.473),(.637,0)]]),
'S':(.596,[bow(.296,.768,.427,pi+.947,.252,.232,15)+bow(.293,.267,1.072,-2.837,.289,.267,18)]),
'T':(.664,[[(0,1),(.664,1)],[(.332,1),(.332,0)]]),
'U':(.711,[[(0,1)]+bow(.3555,.346,pi,tau,.3555,.346,18)+[(.711,1)]]),
'V':(.763,[[(0,1),(.382,0),(.763,1)]]),
'W':(1.111,[[(0,1),(.284,0),(.556,.982),(.831,0),(1.111,1)]]),
'Y':(.72,[[(0,1),(.36,.512),(.72,1)],[(.36,.512),(.36,0)]]),
'1':(.213,[[(0,.912),(.175,1),(.175,0)]]),
'9':(.572,[bow(.286,.7,0,tau,.286,.301,21),[(.533,.551),(.175,0)]]),
'4':(.636,[[(.472,0),(.472,1),(.0,.284),(.636,.284)]]),
'–':(.576,[[(0,.412),(.576,.412)]]),'-':(.463,[[(0,.446),(.463,.446)]]),
' ':(.286,[])}
def polygon(mesh,depth,mat):
 v=[];f=[]
 tris=sh.constrained_delaunay_triangles(mesh)
 for tri in tris.geoms:
  pts=list(orient(tri,sign=1.).exterior.coords)[:3]
  if len(pts)<3:continue
  k=len(v);v.extend((x,depth,h)for x,h in pts);f.append((k,k+1,k+2))
 geo.mesh('Cut Portland stone' if mat!='memInk'else 'Inlaid letters',v,f,mat,False)
def incise(strings,half):
 import numpy as np
 from shapely.affinity import scale
 h=.101
 width=half*2-.061
 stroke=[]
 for j,s in enumerate(strings):
  tracking=.165
  L=sum(GLYPHS[o][0]for o in s)+tracking*(len(s)-1)
  base=2.557-j*.144;u=-L*.5
  for k in s:
   adv,paths=GLYPHS[k]
   for path in paths:
    v=[((u+x)*width/L,base+y*h)for x,y in path]
    if len(v)>3 and np.linalg.norm(np.subtract(v[0],v[-1]))<.00005:v[-1]=v[0]
    stroke.append(LineString(v))
   u+=adv+tracking
 boundary=sh.box(-half,2.055,half,2.686)
 cuts=sh.unary_union([a.buffer(.00363,cap_style=2,join_style=2,mitre_limit=2.9,quad_segs=2)for a in stroke])
 assert boundary.contains(cuts)
 y=-9.1826;d=.0039
 polygon(boundary.difference(cuts),y,'tabletStone')
 polygon(cuts,y+d,'memInk')
 v=[];f=[]
 for shape in cuts.geoms:
  shape=orient(shape)
  for ring in (shape.exterior,*shape.interiors):
   pts=list(ring.coords)[:-1];k=len(v);n=len(pts)
   v.extend((x,yy,z)for yy in (y,y+d) for x,z in pts)
   f.extend((k+i,k+(i+1)%n,k+n+(i+1)%n,k+n+i)for i in range(n))
 geo.mesh('Chisel depth',v,f,'memInk')
 for (x,z),(xx,zz) in zip(boundary.exterior.coords,list(boundary.exterior.coords)[1:]):
  geo.mesh('Dressed margin',[(x,y,z),(x,-9.171,z),(xx,-9.171,zz),(xx,y,zz)],[(0,1,2,3)],'tabletStone')
def cut(half):
 strings=[]
 for entry in list(geo.TEXT):
  if entry[2].startswith('War memorial /'):
   strings.append(entry[3]);geo.TEXT.remove(entry)
 if len(strings)==4:
  geo.group('02 Wilkins / 01 Return flights and cenotaph / Tablet • 1914–1919')
  incise(strings,half)

