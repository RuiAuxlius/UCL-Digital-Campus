"""Malet Place, local x north, y inward, z up. SI metres throughout.
The sign, ceramic rainscreen, cabinet samples and machinery are geometry.
"""
from form import g,colors,D
from math import pi,sin,cos,sqrt,tau,ceil,atan2,hypot
from random import Random
from titling import glyph
from functools import lru_cache
SPINE=(185.518,-11.946)
G=.028
F1=4.813
H=3.574
TOP=F1+8*H
RAMP=.089
LOW=G-4*.161
MEZ=LOW+2.706
WING=13.723
STAIR_LEFT=-14.156
STREET=-.087
SOUTH=-3.751
NORTH=3.753
ENTRE=9.154
LEFT=3.827
RIGHT=13.614
BACK=25.453
FRONT=9.403
DOWN=10.501
LANE=7.597
RNG=Random(27703019)
MATERIALS={}
def finish(cat,**mats):
 for key,value in mats.items():
  assert len(value)==6 and key not in MATERIALS
  MATERIALS['mk15'+key]=cat
  colors['mk15'+key]=value
finish('brickUnit',Buff='d2a276',Buff2='d7a87f',Toast='bd8b60',
       Taupe='c7976d',Peach='d8a475',Pale='ddba95',Sienna='c28d69')
finish('stone',Dust='88816f',PaleStone='b1a998',Tilt='d0c2b1',Lime='c9c4b8',Gravel='9b917d')
finish('concrete',Cast='cfc5b4',Stain='938b7f',Slab='8e8b89',Cement='aea99f',Limestone='d7cdbd')
finish('paving',Grey='979697',Warm='aca59b',Denim='6e737a',Carbone='626769',Tile='b6aba0')
finish('terrazzo',Screed='aa9f8e',Screed2='b1a696',Screed3='b5aa9c',Poured='948f83',Landing='948a7e',Studio='92714f')
finish('metal',Inox='a3a5a4',BrightSteel='c7c4b8',Brushed='999b9d',Aluminium='b8babb',Steel='7e8182',
       Zinc='64676e',GreyIron='424446',Stainless='acb4b5',Dark='34383b',Silk='575d63',Flash='a5aeae',Sill='5b666b',
       Oxide='86553a',Rust='98623f',Copper='bd7353',Latten='bd9755',Lead='474c52',Soot='26282b',Screen='7a858c',
       Ebony='1f2429',Skirt='505456',Bronze='815f3a',Wire='979785',Gold='d29a40')
finish('paint',Shadow='171c1f',Gasket='252829',Mastic='393c3c',Sash='344150',Coat='465058',
       Rail='444d54',Bolt='282d2e',Graphite='353b40',Primer='625b56',White='eae9e5',Ivory='e5dece',Greywall='d3d1cc',
       Ice='bdd0d4',Smoke='828688',Ink='2b343b',Cool='678fa7',Blue='3869b2',Air='dce5e6',Earth='795f4c',
       Black='151718',Safety='f0bc25',Gantry='edaf1e',Goldwash='cc951c',Sky='779cb1',
       Stone='c5beb1',Signal='cf3f33',Kayak='aa4538',Mint='8bafa5',Key='343c39',Forest='264736',Rose='bf5865',
       Turquoise='29ad9e',Ochre='d5923e',Fern='496f67',Tea='7f903f',Bottle='547560',Olive='93a542',
       Pad='667066',Honey='ddac5a',Azure='3981a2',Crimson='9c303c',Cobolt='3357a2',Shell='dca39e',
       Brass='b79949',Chalk='f1f0e2',Orange='ee712b',Rim='d3ba93',Clay='a44a32')
finish('fabric',Canvas='b6a27f',Chair='34444c',Rag='c98755',Jute='a77b45',Mat='333637',Wool='736a60',Linen='e2ded7')
finish('rubber',Cover='252628',Cable='1b1d1f',Runner='46484a',SafetyMat='322e2c')
finish('wood',Ply='c19a64',Beech='bd965c',Pine='cfa974',Lip='71472b',Oak='915c38',Walnut='885334',
       Sap='b79056',Board='5c3925',End='6d3e27',Cherry='9b6444',Drawer='a16a41',Natural='dbb689')
finish('glass',PaleGlass='ccd6da',Float='dfe6ea',LeafGlass='bccee2',LowIron='deedea',Flint='d5dfd9',
       AmberGlass='eeae51',SmokeGlass='6b847d',BlueGlass='9db5c5',MezzScreen='388773')
finish('window',Spandrel='88a5b5',Spandrel2='89a4b2',Spandrel3='84a3b5',Tint='606c76',Tint2='6a7680',Skyroom='506471',
       Dusk='4c5358',SteelMirror='899096',OchreLite='938a78',Stop='536878',Net='333d42',LCD='0c1b24',
       Gloss='293036',SeaGlass='1d5b57',BottleGreen='406c52',JarBlue='3e7d94',Pitch='533522')
finish('sign',Vinyl='fcf8eb',Silver='d2d4d5',Snow='f8f6ec',Decal='12161a',Placard='172329',Ratio='ee833e',
       Stripe='f6d348',Exit='255940',Cross='af342f',Arrow='2d71a9',Spark='edf8fd',Slate='464a4b',
       Poster='dac8a1',Wash='dccba0',Rule='606265')
finish('light',Cold='e1f0f9',WhiteLite='fff4dc',Lit='ffdfae',Diffuse='ffda99',Read='63dab6',Red='f0603f',PaleBlue='96d2e7')
finish('leaf',GreyGreen='607252',Moss='74814f',Spring='91a65a',Sage='798250',Sage2='5d723f',Dry='8d865b',Fernleaf='486046')
def layer(s):g.group('174 Malet workshop / '+s)
def m(key):
 assert 'mk15'+key in MATERIALS,key
 return 'mk15'+key
def box(name,x,y,z,w,t,h,key,b=.0,r=.0):
 assert min(w,t,h)>1.e-6,(name,x,y,z,w,t,h)
 g.box(name,(x,y,z),(w,t,h),m(key),rot=r,bevel=b)
def block(name,x0,x1,y0,y1,a,b,key,e=.0):
 box(name,(x0+x1)/2,(y0+y1)/2,(a+b)/2,x1-x0,y1-y0,b-a,key,e)
def tube(name,a,b,r,key,n=8,r2=None):
 g.beam(name,a,b,r,m(key),n,r2)
def path(name,pts,r,key,n=8):
 for a,b in zip(pts,pts[1:]):tube(name,a,b,r,key,n)
def cyl(name,x,y,z,r,h,key,n=10,r2=None):
 g.cyl(name,(x,y,z),r,h,m(key),n,r2)
def ball(name,x,y,z,r,key,n=9,rings=5):g.sphere(name,(x,y,z),r,m(key),n,rings)
def arc(name,x,y,z,r,t,key,n=16):
 g.torus(name,(x,y,z),r,t,m(key),n,5)
def poly(name,pts,faces,key,b=.0):
 g.mesh(name,pts,faces,m(key),False,b)
def extr(name,shape,x0,x1,key,b=.0):
 # Extrude a planar profile in y,z along x.
 if sum(y*Z-Y*z for (y,z),(Y,Z) in zip(shape,shape[1:]+shape[:1]))<0:shape=shape[::-1]
 poly(name,[(x,y,z)for x in (x0,x1)for y,z in shape],g.ends(len(shape)),key,b)
def trim(name,p,q,r,key,w,slope=False):
 x,y,z=p;X,Y,Z=q;l=hypot(x-X,y-Y)
 a=atan2(Y-y,X-x)
 if slope:rot=(0,atan2(z-Z,l),a);l=hypot(l,Z-z)
 else:rot=a
 box(name,(x+X)/2,(y+Y)/2,(z+Z)/2,l,w,r,key,0,rot)
def ring(name,centre,normal,radius,wire,key,n=24,m=5):
 # normal 0,1,2 denotes x, y and z
 v=[];f=[]
 for i in range(n):
  a=tau*i/n
  for j in range(m):
   b=tau*j/m;d=radius+wire*cos(b)
   p=(d*cos(a),d*sin(a),wire*sin(b))
   v.append(tuple(centre[t]+p[(t-normal-1)%3] for t in range(3)))
   k=(i+1)%n;u=(j+1)%m
   f.append((i*m+j,k*m+j,k*m+u,i*m+u))
 g.mesh(name,v,f,globals()['m'](key),True)
class Face:
 """Positive depth is outward. All axes remain right-handed."""
 def __init__(self,x=0.,y=0.,a=0.):
  self.x=x;self.y=y;self.a=a;self.c=cos(a);self.s=sin(a)
 def p(self,u,d,z):return self.x+self.c*u+self.s*d,self.y+self.s*u-self.c*d,z
 def shift(self,u,d=0,a=0):return Face(*self.p(u,d,0)[:2],self.a+a)
 def b(self,name,u,d,z,w,t,h,key,edge=0):box(name,*self.p(u,d,z),w,t,h,key,edge,self.a)
 def extent(self,name,u,U,d,D,z,Z,key,e=0):
  self.b(name,(u+U)/2,(d+D)/2,(z+Z)/2,U-u,D-d,Z-z,key,e)
 def span(self,name,start,end,r,key,n=8,r2=None):tube(name,self.p(*start),self.p(*end),r,key,n,r2)
 def disk(self,name,u,d,z,r,t,key,n=12):self.span(name,(u,d-t,z),(u,d,z),r,key,n)
 def fr(self,name,u,d,z,w,t,h,b,key,e=0,sill=True):
  for i in (-1,1):
   self.b(name,u+i*(w-b)*.5,d,z,b,t,h,key,e)
   if i==1 or sill:self.b(name,u,d,z+i*(h-b)*.5,w-2*b,t,b,key,e)
 def profile(self,name,shape,d,D,key,b=.0):
  if sum(y*Z-Y*z for (y,z),(Y,Z) in zip(shape,shape[1:]+shape[:1]))<0:shape=shape[::-1]
  poly(name,[self.p(y,s,z)for s in (d,D)for y,z in shape],g.ends(len(shape)),key,b)
 def sign(self,u,d,z,text,size,key='Vinyl',limit=None,track=.015,depth=.0,tilt=.0,serif=False,slant=.0,stroke=0.):
  pieces=[glyph(serif,ch) for ch in text]
  width=sum(r[0]for r in pieces)+track*(len(text)-1)
  if limit:size=min(size,limit/width)
  start=-.5*size*width;c=cos(tilt);s=sin(tilt)
  for w,vs,fs in pieces:
   if vs:
    n=len(vs)
    for dx in ((0.,stroke)if stroke>0 else (0.,)):
     a=[(start+dx+(i+slant*j)*size,j*size)for i,j in vs]
     if depth>0:v=[self.p(u+x*c-y*s,t,z+x*s+y*c)for t in(d,d+depth)for x,y in a];faces=fs
     else:v=[self.p(u+x*c-y*s,d,z+x*s+y*c)for x,y in a];faces=[tuple(i-n for i in f) for f in fs if min(f)>=n]
     poly(text,v,faces,key)
   start+=(w+track)*size
 def cover(self,u,d,z,w,h,ink='Rule',lines=6,seed=7):
  self.b('Notices',u,d,z,w,.009,h,'Snow',.002)
  self.b('Header',u,d+.0055,z+.335*h,w*.8,.003,h*.114,ink)
  for j in range(lines):
   t=(seed+j*j+3*j)%11
   self.b('Rule',u-.0105*w*t,d+.0062,z+h*(.196-.56*j/lines),(.784-t*.021)*w,.002,h*.027,'Rule')
 def roundel(self,u,d,z,r=.076):
  self.disk('Direction roundel',u,d,z,r,.005,'Arrow',24)
  self.b('Direction stem',u,d+.003,z-r*.119,r*.205,.003,r*1.15,'Snow')
  self.profile('Up arrow',[(u-.57*r,z+.13*r),(u-.443*r,z-.054*r),(u,z+.341*r),(u+.443*r,z-.054*r),(u+.57*r,z+.13*r),(u,z+.649*r)],d+.0005,d+.005,'Snow')
def instance(tag,x,y,z,a=0.,s=1.):g.instance('M15 • '+tag,(x,y,z),a,s)
def proto(tag):return g.prototype('M15 • '+tag)
face=Face()
def downlight(x,y,z,r=.081):
 cyl('Reflector',x,y,z,r,.026,'BrightSteel',14)
 cyl('Diffuser',x,y,z-.014,r*.748,.009,'WhiteLite',14)
def direction_arrow(f,u,d,z,r,side=1):
 f.b('Direction shaft',u-side*r*.288,d,z,r*.71,.006,r*.163,'Vinyl')
 f.profile('Direction tip',[(u-side*r*.01,z+.416*r),(u+side*r*.533,z),(u-side*r*.01,z-.416*r)],d-.003,d+.003,'Vinyl')

