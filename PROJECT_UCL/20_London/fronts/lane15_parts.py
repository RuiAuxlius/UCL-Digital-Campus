"""Malet Place hardware library. x to Foster Court, y from the gates to South
Quad, z up, all in metres. Source origin is the vehicle opening, not the kerb.
"""
from form import g,colors,D,F
from math import sqrt,sin,cos,pi,tau,dist,atan2,hypot
from titling import glyph
import math,random
ORG=(235.236,-7.883)
def local(x,y,z):return (y-ORG[1],ORG[0]-x,z)
def locs(points):return [local(*p) for p in points]
def grp(name):g.group('175 Malet Place / '+name)
MATERIALS={}
def swatches(role,**col):
 for k,v in col.items():
  m='mp15'+k;assert m not in MATERIALS
  MATERIALS[m]=role;colors[m]=v
swatches('castiron',Ink='16191f',Satin='212228',Lead='302f32',Pitch='11141a',Coal='282729',Ledge='5a5955',Grate='4a4947',Pewter='73726d')
swatches('concrete',BlueStone='817f7c',Lining='b9b1a3',Cream='d8d0c1',Screed='877d6e',Board='b6aea0')
swatches('metal',Gilt='cea356',Worn='93806b',Bronze='8d6c43',Nickel='c2bcac',Patina='56615e',Rust='824630',Coupler='8a7760',Duct='7e8385',Gun='525555')
swatches('steel',Brushed='999d9e',Cowl='c5c2bd',Ring='6b7072')
swatches('glass',Crystal='d5dedf',Door='bad0d8')
swatches('window',Smoke='354049',SeaGlass='77868a',Dark='24303b',Deco='4e5e65',OchreGlass='b09a74')
swatches('light',Frost='ffe4b8',Desk='fff5e1')
swatches('stone',Base='989188',Cladding='b8af99',Plaque='ccc2ac',Coping='d4c9b2',Silt='73716c')
swatches('paving',Flag='aca596',Fawn='a8a49d',Portland='beb5a3',Kiln='a78c72',Tint='9c9484',Tactile='d0b077',
         Grit='7e7d76',Setts='666666',Blue='585c62',London='616369',Grey='72716d',Taupe='857971',Buff='997b68',Clay='776764',Bed='43403d',Runoff='62605a')
swatches('asphalt',Road='808080',Tar='707173',Soft='7a7b7b',Char='484648',New='595958',DarkBay='4f5156',Fine='878681',Patch='6e6c68')
swatches('thermoplastic',Stripe='dfb44f',Mark='cfccc0',Spent='ac9e77',Line='aaa69e')
swatches('sign',Paper='f2efe6',White='f8f6ec',Deep='162535',Cyan='90b8d5',Night='101618',Gold='d6b86e',Plum='833540',Green='106a59',Teal='215b50',Navy='123e74',Signal='b53f22',Lemon='efc74b',Moss='535b33',DarkGreen='385044')
swatches('rubber',Tyre='2a2b28',Joint='47403e')
swatches('wood',DarkOak='735141',Bench='a67e57',Stain='6c4b31',Teak='976e49',Peel='815832')
swatches('paint',DoorBlack='302d30',Putty='c8c4b4',Bottle='283e37',Letter='48515b',BlueGate='181f28',Old='c4b494',Bracket='70614e',Sash='e1ded3',Blackboard='181d20',Cool='687279',Safety='f2b61d')
swatches('fabric',Orange='c76131',Red='a7402c',Cotton='ebd8b3',Top='8f372b',NavyFlag='232d36')
swatches('brickUnit',Stock='7b6246',Stock2='9b7955',Stock3='927653',ClayDark='5c4633',Yellow='aa8861',Smoked='6c533c',DeepBrick='463932',Ash='806d51',PatchBrick='ad9067',Rose='bb7b58')
swatches('brick',Body='82654a',Side='644b37')
swatches('leaf',Leaf0='293d21',Leaf1='354a2f',Leaf2='566b35',Leaf3='7c8347',Leaf4='866839',Leaf5='4a602b',Leaf6='5a4c31',Leaf7='91a351')
def m(tag):
 k='mp15'+tag
 if k not in MATERIALS:raise ValueError(tag)
 return k
def cube(tag,x,y,z,w,d,h,tone,b=.0,angle=0):
 assert min(w,d,h)>0,(tag,w,d,h)
 g.box(tag,(x,y,z),(w,d,h),m(tone),rot=angle,bevel=b)
def span(tag,x,u,y,v,z,h,tone,b=.0):
 cube(tag,(x+u)/2,(y+v)/2,(z+h)/2,u-x,v-y,h-z,tone,b)
def bar(tag,a,b,r,tone,n=10,r2=None):
 g.beam(tag,a,b,r,m(tone),n,r2)
def turn(tag,x,y,z,z1,r,tone,n=16,r2=None):
 g.cyl(tag,(x,y,(z+z1)/2),r,z1-z,m(tone),n,r2)
def ball(tag,x,y,z,r,tone,k=12,j=7):
 g.sphere(tag,(x,y,z),r,m(tone),k,j)
def loft(tag,sections,x,y,tone,n=16,rot=0,smooth=False,bev=0):
 vs=[];f=[]
 for j,(r,z) in enumerate(sections):
  vs.extend((x+r*cos(rot+tau*i/n),y+r*sin(rot+tau*i/n),z)for i in range(n))
  if j:
   u=(j-1)*n
   for i in range(n):
    v=(i+1)%n
    f.append((u+i,u+v,u+n+v,u+n+i))
 f.extend([tuple(range(n-1,-1,-1)),tuple(range(len(vs)-n,len(vs)))])
 g.mesh(tag,vs,f,m(tone),smooth,bev)
def pole(tag,x,y,z,z1,w,tone,edge=.003):
 cube(tag,x,y,(z+z1)*.5,w,w,z1-z,tone,edge)
class Axis:
 def __init__(self,x,y,a=0):
  self.x=x;self.y=y;self.a=a;self.c=cos(a);self.s=sin(a)
 def p(self,u,v,z):return self.x+u*self.c-v*self.s,self.y+u*self.s+v*self.c,z
 def b(self,tag,x,y,z,w,d,h,tone,bev=0,rot=0):
  cube(tag,*self.p(x,y,z),w,d,h,tone,bev,rot+self.a)
 def rect(self,tag,l,r,p,q,z,Z,tone,bev=0):
  self.b(tag,(l+r)/2,(p+q)/2,(Z+z)/2,r-l,q-p,Z-z,tone,bev)
 def rod(self,tag,a,b,r,tone,n=10,r2=None):
  bar(tag,self.p(*a),self.p(*b),r,tone,n,r2)
 def offset(self,x,y,a=0):return Axis(*self.p(x,y,0)[:2],self.a+a)
 def label(self,txt,x,y,z,size,tone='White',k=.024,depth=.003,limit=0,roman=False,align=0):
  # Outward face is -Y. z is a baseline. align=-1 starts at the stated x.
  runs=[glyph(roman,c) for c in txt]
  length=sum(h for h,pts,idx in runs)+k*(len(runs)-1)
  s=min(size,limit/length)if limit else size
  xx=x-s*length*(align+1)*.5
  for width,v,faces in runs:
   if faces:
    g.mesh(txt,[self.p(xx+a*s,y-t,z+b*s)for t in (0,depth)for a,b in v],faces,m(tone))
   xx+=s*(width+k)
 def pipe(self,tag,points,r,tone,n=10):
  for a,b in zip(points,points[1:]):self.rod(tag,a,b,r,tone,n)
  for x,y,z in points[1:-1]:ball(tag,*self.p(x,y,z),r,tone,n,5)
def between(a,b):
 x,y=a;u,v=b
 return Axis((x+u)*.5,(y+v)*.5,atan2(v-y,u-x)),hypot(u-x,v-y)
def rail(tag,a,b,w,z,h,tone,bev=.0):
 f,l=between(a,b)
 f.b(tag,0,0,z,l,w,h,tone,bev)
def triangle(tag,a,b,c,tone):
 g.mesh(tag,(a,b,c),[(0,1,2)],m(tone))
def surface(tag,p,tone):
 g.mesh(tag,p,[tuple(range(len(p)))],m(tone))
def quad(tag,x,u,y,v,z,tone):
 surface(tag,[(x,y,z),(u,y,z),(u,v,z),(x,v,z)],tone)
def patch(tag,x,y,z,r,tone,n=10,noise=0,rand=None):
 rng=rand or random.Random(2460)
 pts=[]
 for i in range(n):
  a=tau*i/n;s=1.+rng.uniform(-noise,noise)
  pts.append((x+s*r[0]*cos(a),y+s*r[1]*sin(a),z))
 surface(tag,pts,tone)

# Address-specific colours. The four brick tones are different kiln loads.
swatches('brickUnit',Efb1='d4a670',Efb2='dba86a',Efb3='e0b075',Efb4='d3a36a',Efb5='cc9962')
swatches('wood',Bark='645044',BarkShade='49382e',WoodLight='806957')
swatches('paving',Mould='463b30',Pebble='756657')
swatches('metal',Corten='8f4e32',Ore='824932',RedOx='a45932')
swatches('leaf',Autumn='ab7c38',Wine='77362c',Mature='724536')
swatches('paint',Charcoal='262526',Pillar='3e4240',Faience='ded4bd',Tangerine='cf622c')
swatches('sign',Sky='5084bd',IvorySign='fff1ca',Rain='233340',Sea='448d8b',Goldfoil='cd9a48',Fire='ba4333',Traffic='21589a')
swatches('concrete',Dust='958c7c',Lime='908474',Gault='b0a186',Pale='d5cdb9')

