"""No 15. Set the roof of the sports block and the fly grid against the sky.

The same fabric appears behind the cupola, in the theatre and in the London
model. Replaces a single podium extruded from the pre-2026 central model.
The Survey of London section (fig. 169) gives the arrangement and 12 patches
of DSM cells give approximate height levels. See survey/loft.py.
"""
import geo as g
import sys
from math import sin,cos,pi,hypot,atan2
from random import Random
from campus_api import camera
K='130 Bloomsbury Theatre / '
ACTIVE=False
PALETTE={'loftZinc':'777876','loftRim':'9c9b94','loftBitumen':'393b3c','loftScreen':'5e6365','loftPewter':'adaba4',
 'loftPitch':'272b2c','loftCopper':'837b70','loftMesh':'535658','loftLight':'bdbab2','loftStripe':'797571',
 'loftRed':'8f6048','loftSlip':'a7836e','loftDark':'674e46','loftJoint':'554846','loftFin':'977261','loftStain':'69574c'}
def prepare():
 global ACTIVE
 ACTIVE=True
def omit(group,name,mat,center,size):
 if group!='10 Central Campus / Bloomsbury Theatre':return False
 return name in ('Fly tower','Tower roof')
def box(n,x,y,z,w,d,h,m='loftScreen',r=0):g.box(n,(x,y,z),(w,d,h),m,r)
def block(n,l,r,y,Y,a,b,m):
 box(n,(l+r)*.5,(y+Y)*.5,(a+b)*.5,r-l,Y-y,b-a,m)
def strut(n,a,b,r=.021,m='loftZinc'):g.beam(n,a,b,r,m,9)
def collar(p,d,h,r,m='loftLight'):
 x,y,z=p;v=(d[0]*.5,d[1]*.5,d[2]*.5)
 strut('Collar',(x-v[0]*h,y-v[1]*h,z-v[2]*h),(x+v[0]*h,y+v[1]*h,z+v[2]*h),r,m)
def edge(x1,y1,x2,y2,z,cap=True):
 # Weighted non-penetrating posts and staggered union sleeves.
 length=hypot(x2-x1,y2-y1);n=max(1,round(length/1.592))
 dx,dy=(x2-x1)/length,(y2-y1)/length;a=atan2(dy,dx)
 for i in range(n+1):
  x=x1+dx*i*length/n;y=y1+dy*i*length/n
  if i or cap:
   box('Recycled base',x,y,z+.048,.268,.406,.096,'loftPitch',a)
   box('Shoe',x,y,z+.119,.114,.186,.057,'loftZinc',a)
   g.cyl('Standard',(x,y,z+.604),.022,1.012,'loftRim',9)
   for s in (-1,1):g.cyl('Anchor',(x-dy*.07*s,y+dx*.07*s,z+.153),.012,.029,'loftScreen',6)
  for h in (.566,1.103):
   if i or cap:collar((x,y,z+h),(dx,dy,0),.134,.032,'loftScreen')
   if i==0: strut('Handrail',(x1,y1,z+h),(x2,y2,z+h),.022,'loftPewter')
def screen(x,y,z,w,h,n=15):
 box('Intake shadow',x,y+.038,z+h*.5,w,.092,h,'loftPitch')
 for j in range(n):
  u=(j+.5)/n
  b=z+u*h
  # Folded Z-blades, actual depth in section
  vs=[(x+s*w*.5,y+v,b+t)for s in (-1,1)for v,t in [(-.092,-.029),(-.091,-.014),(.024,.046),(.024,.031)]]
  g.mesh('Airfoil',vs,[(0,1,2,3),(4,7,6,5)]+[(i+4,(i+1)%4+4,(i+1)%4,i)for i in range(4)],'loftScreen'if j%5 else'loftZinc')
 for s in (-1,1):box('Vent edge',x+s*(w*.5-.023),y,z+h*.5,.061,.207,h+.075,'loftRim')
 for s in (0,h):box('Deep sill',x,y-.018,z+s,w+.115,.248,.067,'loftPewter')
def roof(a,b,c,d,z):
 # All heights refer to visible finished roof.
 block('Insulated flat roof',a,b,c,d,z-.218,z,'lead')
 N=round((b-a)/.652);step=(b-a)/N
 for i in range(N):
  x=a+(i+.5)*step
  box('Panel',x,(c+d)*.5,z+.004,step-.016,d-c,.008,'loftScreen' if i%8!=0 else'loftZinc')
  box('Lap',x-step*.5+.017,(c+d)*.5,z+.028,.038,d-c,.051,'loftZinc')
 for x in (a,b):box('Edge welt',x,(c+d)*.5,z+.021,.042,d-c,.069,'loftRim')
 for y in (c,d):
  box('Overhang',(a+b)*.5,y,z-.053,b-a+.112,.138,.146,'loftZinc')
  for i in range(N):
   x=a+(i+.5)*step
   box('Turned end',x,y,z+.012,step-.009,.151,.031,'loftRim')
   box('Underlap',x,y-.061,z-.124,step-.005,.025,.032,'loftScreen')
def face(a,b,y,base,z):
 # Field brick and a real mortar lattice in the shaded elevation.
 w=b-a
 h=.076;n=int((z-base)/h)
 for j in range(n):
  bottom=base+j*h
  box('Bed joint',(a+b)/2,y-.0017,bottom,w,.0055,.007,'loftStain')
  for i in range(int(w/.226)):
   x=a+.226*i+(.112 if j%2 else .013)
   if x<b:box('Open head',x,y-.0014,bottom+.038,.008,.005,.069,'loftStain')
 N=round(w/3.381)
 for i in range(N+1):
  x=a+w*i/N
  box('Movement joint',x,y-.028,(base+z)*.5,.036,.024,z-base,'loftJoint')
  if i<N:
   for v in (-1,1):box('Proud edge',x+v*.06,y-.041,(base+z)*.5,.075,.072,z-base-.031,'loftFin')
 box('Coping',(a+b)*.5,y-.032,z-.128,w+.16,.212,.105,'loftPewter')
 box('Throat',(a+b)*.5,y-.089,z-.21,w+.156,.097,.044,'loftPitch')
def rainpipe(x,y,b,z):
 y-=.148
 strut('Downpipe',(x,y,b),(x,y,z-.384),.066,'loftScreen')
 for i in range(5):
  u=b+.266+i*((z-b-.814)/4)
  box('Saddle',x,y+.087,u,.123,.159,.073,'loftMesh')
  collar((x,y,u),(0,0,1),.052,.081,'loftZinc')
 box('Hopper',x,y+.043,z-.379,.294,.266,.212,'loftScreen')
 box('Hopper roll',x,y+.043,z-.277,.338,.29,.048,'loftRim')
 for s in (-1,1):
  box('Return',x+s*.089,y-.057,z-.354,.013,.092,.148,'loftZinc')
def duct(a,b,w,d):
 # Sheet-metal box ducts with tee flanges, seam strips and supports.
 x,y,z=a;X,Y,Z=b;assert z==Z and (x==X or y==Y)
 u=atan2(Y-y,X-x);l=hypot(X-x,Y-y)
 box('Duct',(x+X)/2,(y+Y)/2,z,l,w,d,'loftZinc',u)
 n=round(l/1.181) or 1
 for i in range(n+1):
  v=i/n
  box('Joint',x+(X-x)*v,y+(Y-y)*v,z,.045,w+.083,d+.083,'loftRim',u)
  if i%2==0:box('Duct support',x+(X-x)*v,y+(Y-y)*v,z-d*.5-.138,.147,w*.67,.247,'loftPitch',u)
def unit(x,y,z,w=2.07,d=1.896,h=1.721,k=0):
 for u in (-.37,.37):box('Rubber mount',x+u*w,y,z+.097,.208,d,.194,'loftPitch')
 box('Plant cabinet',x,y,z+.146+h*.5,w,d,h,'loftCopper' if k else 'loftScreen')
 box('Weather hood',x,y,z+.179+h,w+.103,d+.173,.091,'loftRim')
 screen(x,y-d*.5-.073,z+.414,w-.375,h-.438,max(6,int((h-.41)*12)))
 for s in (-1,1):
  for i in range(3):box('Service panel',x+s*(.5*w+.017),y+(i-1)*d/3,z+.142+h*.5,.039,d/3-.031,h-.15,'loftZinc' if i!=1 else 'loftRim')
  box('Cover trim',x+s*w*.428,y-d*.5-.015,z+.142+h*.5,.067,.069,h,'loftPewter')
def banks():
 g.group(K+'44 Roof / baffled ventilation')
 # Existing high gym roof carries the four lower units in the full model.
 # The DSM peak above the auditorium is a separate set of higher hoods.
 for i,x in enumerate((-4.263,-1.,2.263,5.526)):
  if 'gym' not in sys.modules:
   box('Mechanical base',x,68.709,20.619,2.893,2.967,1.796,'loftZinc')
   screen(x,67.217,19.949,2.85,1.34,9)
  for s in (-1,1):
   box('Gantry',x+1.27*s,68.695,21.495,.114,3.298,.091,'loftScreen')
   for t in (-1,1):box('Gantry upright',x+1.27*s,68.695+1.547*t,20.571,.107,.108,1.794,'loftMesh')
  box('Return plenum',x,69.515,21.701,2.724,1.424,.324,'loftPitch')
  # Leave the fan throats toward the front exposed, keep the units separate.
  unit(x,69.583,21.79,2.681,1.211,1.082 if i else 1.294,i%2)
 for j,x in enumerate((-10.619,-7.357,5.983)):
  unit(x,76.97,21.461,2.062,1.877,1.324,j==0)
 duct((-9.58,76.972,22.033),(-8.413,76.972,22.033),.742,.667)
 duct((-4.876,76.969,21.992),(4.953,76.969,21.992),.862,.551)
 duct((-4.89,76.969,21.992),(-4.89,78.428,21.992),.862,.551)
def body():
 g.group(K+'40 Fly tower / set back and grid')
 # Side boxes flank the fly grid rather than filling the void below it.
 for x in (-12.286,8.383):box('Side return',x,79.999,21.381,.175,9.936,6.044,'lodgebrick')
 block('Fly shutter',-12.33,8.46,74.957,75.121,18.425,21.424,'lodgebrick')
 block('Fly header',-12.328,8.492,75.06,84.859,21.303,21.44,'loftBitumen')
 block('Inner parapet',-12.358,8.469,78.374,84.876,21.389,24.199,'lodgebrick')
 block('High wing',-22.624,-12.298,69.802,89.974,18.477,24.196,'lodgebrick')
 block('Low wing',8.458,17.592,77.533,88.393,18.48,24.182,'lodgebrick')
 for x0,x1,y,z in [(-22.624,-12.298,69.802,24.212),(-12.358,8.469,78.374,24.225),(8.458,17.592,77.533,24.218)]:
  bottom=21.46 if x0==-12.358 else 18.51
  face(x0,x1,y,bottom,z)
  for x in (x0+.337,x1-.398):rainpipe(x,y,bottom,z)
 face(-12.283,8.36,74.957,18.5,21.418)
 g.group(K+'41 Fly tower / roof joints')
 roof(-22.68,-12.305,69.689,85.824,24.347)
 roof(-12.319,8.493,78.251,85.836,24.402)
 roof(8.473,17.623,77.405,85.842,24.333)
 edge(-22.106,70.111,-12.765,70.111,24.361)
 edge(-22.106,70.111,-22.106,83.798,24.361,False)
 edge(-11.841,78.86,-5.236,78.86,24.414)
 edge(4.335,78.86,8.026,78.86,24.414)
 edge(8.942,78.082,16.95,78.082,24.349)
 edge(-12.031,75.334,8.108,75.334,21.439)
 for x in (-8.641,5.756):
  for i in range(4):
   xx=x+(i-1.5)*.633
   box('Lead cover',xx,78.153,23.023,.57,.463,2.254,'loftZinc')
   for v in range(8):box('Key',xx,77.902,22.111+v*.246,.588,.053,.039,'loftScreen')
def hood():
 g.group(K+'42 Fly tower / raised vent')
 # Taller centre of the fly-grid extraction hood.
 a,b=-4.51,3.978
 block('Vent box',a,b,78.813,84.896,24.391,25.453,'loftBitumen')
 for i in range(6):
  x=a+(i+.5)*(b-a)/6
  screen(x,78.781,24.539,(b-a)/6-.151,.778,10)
 for x in (a,b):
  for i in range(13):box('Standing joint',x,79.091+.46*i,24.912,.071,.051,1.043,'loftRim')
 roof(a-.105,b+.119,78.717,84.998,25.593)
 g.group(K+'43 Fly tower / pipework')
 for x in (-11.326,-9.756,-8.27):
  for s in (0,1):
   xx=x+.236*s
   strut('Exhaust',(xx,80.417,24.349),(xx,80.417,25.151+s*.157),.094,'loftScreen')
   collar((xx,80.417,25.148+s*.157),(0,0,1),.083,.119,'loftRim')
   g.cyl('Weather cap',(xx,80.417,25.283+s*.157),.185,.079,'loftRim',10,.098)
 for v in range(3):
  y=72.854+.451*v
  strut('Insulated run',(-21.522,y,24.652),(-12.855,y,24.652),.095,'loftLight')
  for i in range(7):
   x=-21.448+1.414*i;collar((x,y,24.652),(1,0,0),.076,.117,'loftScreen')
   box('Seat',x,y,24.426,.089,.394,.16,'loftZinc')
 for i in range(3):unit(-20.163+i*2.94,77.26,24.355,2.641,3.217,1.34,i%2)
def build():
 body();hood();banks()
 camera(1870,'Gordon Street • stepped roofscape',(-31.49,39.416,28.4),(-5.481,77.534,22.111),34.75)
 camera(1871,'Bloomsbury • above the fly grid',(-9.983,67.417,25.283),(-3.968,79.421,23.954),39.96)
 camera(1872,'Western lantern • dome against the theatre',(-11.314,-23.055,18.081),(-.973,9.732,24.354),44.05)
 camera(1873,'No 15 • the long zinc cover',(-8.48,72.11,37.401),(-1.189,81.522,24.399),31)
def apply_materials():
 import bpy
 for name in PALETTE:
  m=bpy.data.materials.get(name)
  if not m or not m.use_nodes:continue
  s=m.node_tree.nodes.get('Principled BSDF')
  if not s:continue
  if name[4:] in ('Red','Slip','Dark','Fin','Stain','Joint'):continue
  m.diffuse_color[3]=1.
  s.inputs['Metallic'].default_value=.05 if name in ('loftBitumen','loftPitch')else .55
  s.inputs['Roughness'].default_value=.68 if name in ('loftBitumen','loftPitch')else .49

