"""Darwin Walk, Corfiato range: fabrication dimensions in campus metres.

Model space is local to the old entrance node. The constants are retained
in the campus frame so that the existing split stair and B40 remain editable.
"""
from form import *
from titling import glyph
from math import hypot, ceil, floor
from functools import lru_cache
X0,Y0=169.184,-53.517
Z=.984
S=-56.728
DOOR=169.997
HEAD=2.134
STAIR=168.032
W=3.54
T=.317
H=.161
PAD=5.12
TOP=Y0+PAD
TOE=TOP+5*T
DQ=DOOR-X0
L,M=STAIR-W*.5,STAIR+W*.5
RNG=random.Random(1954)
def xyz(x,y,z):return x-X0,y-Y0,z
def group(n):g.group('175 Darwin / '+n)
MATERIALS={}
def key(m):return 'dw15'+m
def palette(kind,**col):
 for m,c in col.items():
  k=key(m);assert k not in MATERIALS
  colors[k]=c;MATERIALS[k]=kind
palette('stone',Portland='d0c5af',Lime='c8bda8',Warm='c5b69f',Ashlar='cdc1ab',Patch='d9cbb5',Grey='bcb5a5',
        Stain='a79b86',Cill='ab9f89',Crease='675e54',Foul='786f5e',Shadow='58504a',Drip='655c4e',Base='7f7561',Silt='938574',Tar='4c4a45',Buff='b29e82')
palette('concrete',Cast='ada695',Dirty='888476',Copings='a59d8f',Repairs='bab19f',Bedding='57544c',Precast='ccc8bc',Lip='7a7161',Worn='968e7f')
palette('paving',Wet='7a776d',Light='aaa799',Gravel='999184',Wheat='a59682',Flag='a29e91',Matte='938e84',Band='736e65',Stripe='5f5d57',Damp='888071',
        Paver='b6b09e',Sandy='beb7ab',Flint='80766a',Parchment='c4baa6',Ecru='d7cdb7',Edge='484541')
palette('metal',Graphite='333438',Black='202022',Plane='484849',Seal='1d2021',Night='27282c',Bronze='594637',Aged='46372a',Auburn='6f4f38',
        Brass='997346',BrassLight='cda96a',Verdigris='737d69',Lead='575454',GreyTin='727577',Nickel='bdbbb2',Inox='a1a4a3',
        Steel='8f9192',Aluminium='a6aaa9',Satin='b0afaa',Chalk='dfded7',Galvanised='8e8c87',Pipe='717577',Bleached='c4bfb4',Rust='82563e')
palette('glass',Clear='cfddde',Tint='a3c1c8',Water='c5d9d2')
palette('window',Day='61717b',Blue='4b5b66',Cold='39444f',Sky='74808a',GreySky='82888b',Twilight='344450',Dormant='41474b',
        Sun='afa288',Haze='899498',Smoke='5a5d60',BlackGlass='252931',LightGloss='a6aba2')
palette('brick',Stock='aa8760',DirtyStock='8e7156',Stock2='a78a6a',Bond='9c7b5e',Stock3='af987d',BuffBrick='bca685')
palette('brickUnit',AmberBrick='ae926d',Gault='b8a480',Honey='ac926b',CreamBrick='c1ac8e',Darkbrick='877455',Dustbrick='8d795d',GreyBrick='928877',Earth='977b56',Weathered='b7a084')
palette('wood',Oak='9d7450',Walnut='614436',Teak='744635',Rosewood='4b2d21',Mahogany='683e2b',Chestnut='623a2c',DarkWood='382720',Cherry='73423b',Pilaster='482a24',CherryRed='80423e')
palette('paint',White='e8e6dc',Porcelain='e1ded4',Plaster='eae6db',Linen='d8d5c8',Sand='cec3b3',Cloud='d3d3cc',Enamel='cdcbc0',
        Alabaster='e5e5e1',Arctic='e1e7eb',Mouse='6a6a68',Plinth='bbb7ae',Box='676568',Slate='363947',Anthracite='393738',Red='b33725',RedDark='8a3021',Ochre='d69742',
        Oxide='903122',Pine='617774',Ink='312f30',Canopy='313033',MattBlack='202123',SmokeWhite='c7c7bf',Beige='c9b391',Blush='dfd2c5')
palette('fabric',Office='525051',Burgundy='81333b',Pin='73303a',Curtain='93877a',Carpet='514f4b',Trim='41413f',Mat='383734')
palette('rubber',Gasket='1a1b1d',Grip='363534',Darkgrey='51504d')
palette('terrazzo',Ivory='c7bcaa',Tile='cfc4b5',Tile2='c6bbaa',Tile3='beb3a4')
palette('sign',Paper='f1eee1',Indigo='283551',Signal='d94a25',StripeRed='a34338',Cyan='658eb8',Lake='2a6e7a',Mint='9bb3a8',Navy='253655',Gold='e4bd69',
        BluePlaque='245399',RedInk='a72a34',Yellow='efbf5e',Pink='a84f6d',Aqua='4a959b',Dark='23242d',IvoryInk='f8f3dc',BlackInk='191d26',Cream='d9d0bd',
        Print='3d3c42',Orange='f3832e',Lift='676865',Green='2c7759',Brown='4f3830')
palette('light',Opal='fff4da',Bright='fffdf4',WarmWhite='ffdcab',Milk='d8e8f5',GreenLamp='67da9f',RedLamp='f15b38',LCD='87abb8')
def P(x,y,z,w,t,h,m,n='Block',a=0,b=0):
 if min(w,t,h)<.000001:raise ValueError((n,x,y,z,w,t,h))
 g.box(n,xyz(x,y,z),(w,t,h),key(m),rot=a,bevel=b)
def box6(l,r,p,q,z,Z,m,n='Box',b=0):
 P((l+r)*.5,(p+q)*.5,(z+Z)*.5,r-l,q-p,Z-z,m,n,0,b)
def post(x,y,z,r,h,m,n='Post',N=10,R=None):g.cyl(n,xyz(x,y,z),r,h,key(m),N,R)
def tie(a,b,r,m,n='Tie',N=8,R=None):g.beam(n,xyz(*a),xyz(*b),r,key(m),N,R)
def dome(p,r,m,n='Dome',N=10,rings=5):g.sphere(n,xyz(*p),r,key(m),N,rings)
def linepipe(path,r,m,n='Rail',N=9):
 for a,b in zip(path,path[1:]):tie(a,b,r,m,n,N)
def shell(n,v,f,m,smooth=False,b=.0):g.mesh(n,[xyz(*p)for p in v],f,key(m),smooth,b)
def plate(poly,z,Z,m,n='Plate',b=.0):g.prism(n,[(x-X0,y-Y0)for x,y in poly],z,Z,key(m),b)
def unit(name,x,y,z,a=0,scale=(1.,1.,1.)):g.instance('DW15 | '+name,xyz(x,y,z),a,scale)
def kit(name):return g.prototype('DW15 | '+name)
class Face:
 """u positive right; d outwards from wall face towards observer."""
 __slots__=('x','y','a','c','s')
 def __init__(self,x=0,y=0,a=0):
  self.x=x;self.y=y;self.a=a;self.c=cos(a);self.s=sin(a)
 def p(self,u,d,z):return self.x+self.c*u+self.s*d,self.y+self.s*u-self.c*d,z
 def at(self,u,d=0,a=0):return Face(*self.p(u,d,0)[:2],self.a+a)
 def box(self,u,d,z,w,t,h,m,n='Course',b=0):P(*self.p(u,d,z),w,t,h,m,n,self.a,b)
 def fill(self,l,r,p,q,a,b,m,n='Lining',edge=0):self.box((l+r)*.5,(p+q)*.5,(a+b)*.5,r-l,q-p,b-a,m,n,edge)
 def tube(self,a,b,r,m,n='Rod',N=8,R=None):tie(self.p(*a),self.p(*b),r,m,n,N,R)
 def dot(self,u,d,z,r,t,m,n='Roundel',N=16):self.tube((u,d-t,z),(u,d,z),r,m,n,N)
 def frame(self,u,d,z,w,h,t,f,m,n='Frame',b=0):
  for side in (-1,1):
   self.box(u+side*(w-f)*.5,d,z,f,t,h,m,n,b)
   self.box(u,d,z+side*(h-f)*.5,w-2*f,t,f,m,n,b)
 def label(self,t,u,d,z,size,m='Paper',n='Lettering',tracking=.027,depth=.003,width=None,roman=False,align=0):
  parts=[glyph(roman,ch)for ch in t]
  w=sum(i[0]for i in parts)+tracking*(len(parts)-1)
  if width:size=min(size,width/w)
  x=u-size*w*(align+1)*.5
  for span,verts,faces in parts:
   if verts:
    if depth>0:
     shell(n,[self.p(x+size*dx,v,z+size*dy)for v in(d,d+depth)for dx,dy in verts],faces,m)
    else:
     count=len(verts)
     shell(n,[self.p(x+size*dx,d,z+size*dy)for dx,dy in verts],[[i-count for i in face]for face in faces if min(face)>=count],m)
   x+=size*(span+tracking)
 def shape(self,poly,d,D,m,n='Cut profile',b=.0):
  if sum(x*Z-X*z for (x,z),(X,Z)in zip(poly,poly[1:]+poly[:1]))<0:poly=poly[::-1]
  shell(n,[self.p(u,c,z)for c in (d,D)for u,z in poly],g.ends(len(poly)),m,b=b)
 def use(self,name,u,d,z,a=0,scale=(1.,1.,1.)):unit(name,*self.p(u,d,z),self.a+a,scale)
def wall(a,b):
 dx=b[0]-a[0];dy=b[1]-a[1]
 return Face((a[0]+b[0])/2,(a[1]+b[1])/2,atan2(dy,dx)),hypot(dx,dy)
def panel(f,x,d,z,w,h,m='Linen',n='Sheet',edge='Enamel',t=.046):
 f.box(x,d,z,w,t,h,m,n,.003)
 f.frame(x,d+.5*t,z,w+.01,h+.01,.037,.021,edge,'Extruded border',.002)
def arrow(f,x,d,z,w,m='Paper',s=1):
 f.box(x-s*.064*w,d,z,w*.79,.004,.087*w,m,'Arrow stem')
 for sign in (-1,1):f.tube((x+s*w*.45,d,z),(x+s*w*.11,d,z+sign*w*.299),.042*w,m,'Arrowhead',5)
def placard(f,x,d,z,w,h,lines,m='Slate',stripe=False,edge='Graphite'):
 panel(f,x,d,z,w,h,m,'Directory',edge)
 if stripe:f.box(x,d+.028,z-h*.37,w-.032,.009,h*.092,'Orange','Wayfinding rail')
 for t,oy,k in lines:f.label(t,x-w*.43,d+.031,z+oy*h,k,'Paper','Raised directory',width=w*.857,align=-1)
def flyer(f,x,d,z,w,h,head='Lake',paper='Paper',seed=0):
 f.box(x,d,z,w,.006,h,paper,'Sheet')
 f.box(x,d+.004,z+h*.31,w*.87,.0026,h*.162,head,'Ink')
 for k in range(5):
  m=1-.087*((k*k+seed)%6)
  f.box(x+w*(m-1)*.41,d+.0048,z+h*(.097-.109*k),w*.83*m,.002,h*.031,'Lift','Printed line')

