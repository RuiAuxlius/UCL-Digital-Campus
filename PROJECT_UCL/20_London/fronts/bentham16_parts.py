"""Shared fabrication coordinates for the upper refectory.
Lengths in metres. In a Frame, u runs right, d towards the observer and
z up from finished floor. Fixed object origins are in the campus frame.
"""
from form import g, colors, D
from titling import glyph
from math import sin,cos,pi,tau,atan2,sqrt,hypot,ceil,asin
from random import Random
from functools import lru_cache

MATERIALS={}
def key(k):return 'jb16'+k
def palette(kind,**mapping):
    for m,s in mapping.items():
        assert key(m) not in colors and len(s)==6
        colors[key(m)]=s
        MATERIALS[key(m)]=kind
palette('paint',Madder='ab684c',GlazedRed='8f4b36',Chalk='f1eae0',Lime='e6e1d9',Cloud='f6f4ee',Stone='c9c0b3',
    Bone='ddd6c9',Ceiling='eae6df',Mortar='918370',Putty='c5bdad',
    Mushroom='918376',Greige='b5a898',Warm='d7c9b5',Fog='d3d2cc',
    Shell='e0ded4',Shell2='ece9de',Shell3='d2d2ca',Ivory='e6e1d1',
    Nickel='a29e95',Frame='3f4244',Carbon='25292d',Soot='393938',
    Whiteboard='dededa',Ice='dce3e5',Gray='848482')
palette('fabric',Acoustic='d0c6b9',Acoustic2='c9c2b8',Acoustic3='d7cec3',
    Cloth='a49a8a',Blinds='eae4d2',Shade='d4c9b4',Graphite='464548',
    Slate='344454',Indigo='303844',Teal='385a58',Aubergine='603648',
    Oxford='464e65',Khaki='ab9c7b',Coir='5c5854',Scrim='222326')
palette('wood',Floor1='cda16d',Floor2='c2996b',Floor3='be9365',Floor4='cfa677',
    Floor5='bc8e5c',Floor6='cca373',Floor7='c19970',Splice='96734f',Endgrain='966c43',
    Maple='d0aa75',Oiled='ab7849',Silk='b68a5b',Lipped='e4c088',Walnut='815434',
    Inked='5c402c',Burr='7f6149',Chocolate='48312a',Birch='e6cfac')
palette('metal',Pewter='87827c',Steel='aaadae',PolishedSteel='c2c0b9',Aluminium='959994',
    BrushedBronze='736051',SatinBlack='343335',DarkBronze='392f2a',Copper='90694e',
    Bronze='725c40',Gold='c0a06c',Chrome='ddd9d0',WhiteMetal='d4d2cc',Pipe='5f5e5b')
palette('rubber',Cable='1f1f20',Grommet='454440',Rim='353537',Tape='525356',Trim='626360')
palette('terrazzo',Basalt='514f4c',Basalt2='605d57',Basalt3='474646',Dark='3f4142',
    Crema='bba88d',Crema2='c3b096',Crema3='d0bda0',Crema4='d8c6ab',Tread='a7a196')
palette('stone',Portland='c5b598',Cill='b3a284',LightStone='d7c7a9',Bedding='8d806d',
    Rubble='988976',Drip='6a5b4e',Pale='cbbda0',Whitewash='d7cdb6')
palette('brickUnit',Stock='947e58',Honey='a68e65',Ochre='8e7753',Brown='836c4c',Marl='8f7856',
    Pastel='ad976e',Salmon='997354',Fired='765f48',Wash='a39372',Clinker='7c6c4e')
palette('leaf',Myrtle='35523a',Herb='4c743b',Lichen='639049',Olive='778741',Leaf='396742',
    Jade='2e5a41',Clover='4a8556',Fern='57814a',Limebud='8fa857',Tip='a9bc71')
palette('light',Opal='f9eed7',Milk='faf6ea',Cove='ffe0ae',Pearl='fff8e5',Arc='f9f7ef',
    LED='a1cbff',Signal='abd38e',Warning='f58d69',BlueLamp='5fa9ea',Bead='f1c679')
palette('sign',Label='383c42',Letter='f5f1e8',Black='171c23',Ink='3b3b3e',Grey='72716e',
    Violet='60295c',Sky='7099a5',OchreInk='bf8a45',Saffron='daa951',Berry='9d4241',
    Berry2='aa6760',Red='c44335',Turquoise='438780',Green='366c55',Cobalt='315980',
    Card='dcc9a2',Paper='efebdc',ShellInk='bab5ad',Sheet='e1dfd8',PaleBlue='c8d4d8',
    Cream='e9dbb8',Earth='826448',MidGreen='81947d',Umber='9f7256',Sea='538498',
    Frost='eef5ef',Lavender='bdadcf',Coral='d55a4c',Purple='763d82',Navy='22384c')
palette('window',Screen='253646',Display='536164',Speaker='2e3236',LiftGlass='393631')
palette('glass',Glass='e8f2ec',Float='edf5ee',Tint='719092')

Z=1.228        # top of the timber, 14 mm above the inherited structural slab
ENTRY=38.465
END=54.694
PIER=6.91
MAIN=(39.136,42.882,46.632,50.326,54.107)
PITCH=31.83/8
BAY0=39.43
WINS=tuple(BAY0+PITCH*(i+.5) for i in range(4))
T=WINS[2]
WALL=11.394
HEIGHT=4.744
DATUM=1.214
PLAT=.279
RAND=Random(1939)
TAG='182 Upper refectory / '
def group(s):g.group(TAG+s)
def kit(s):return g.prototype('JB16 | '+s)
def unit(s,p,a=0,scale=(1.,1.,1.)):g.instance('JB16 | '+s,p,a,scale)
def mesh(n,v,f,m,smooth=False,r=0):
    g.mesh(n,v,f,key(m),smooth,r)
def tube(a,b,r,m,n='Drawn tube',s=9,R=None):
    g.beam(n,a,b,r,key(m),s,R)
def ball(p,q,m,n='Finial',s=12,t=6):g.sphere(n,p,q,key(m),s,t)
def polyline(points,r,m,n='Flex',s=8):
    for a,b in zip(points,points[1:]):tube(a,b,r,m,n,s)
def sides():
    return (-1,1)

class Frame:
    __slots__='x','y','z','a','c','s'
    def __init__(self,x=0,y=0,z=Z,a=0):
        self.x,self.y,self.z,self.a=x,y,z,a
        self.c,self.s=cos(a),sin(a)
    def p(self,u=0,d=0,z=0):
        return self.x+u*self.c+d*self.s,self.y+u*self.s-d*self.c,self.z+z
    def at(self,u=0,d=0,z=0,a=0):return Frame(*self.p(u,d,z),self.a+a)
    def b(self,u,d,z,w,t,h,m,n='Case',r=0,rot=0):
        assert min(w,t,h)>1.e-6,(n,m,w,t,h)
        g.box(n,self.p(u,d,z),(w,t,h),key(m),rot=self.a+rot,bevel=r)
    def wall(self,l,r,D,d,a,b,m,n='Lining',edge=0):
        self.b((l+r)*.5,(D+d)*.5,(a+b)*.5,r-l,d-D,b-a,m,n,edge)
    def post(self,u,d,z,r,h,m,n='Post',s=12,R=None):
        g.cyl(n,self.p(u,d,z),r,h,key(m),s,R)
    def ring(self,u,d,z,r,t,m,n='Bead',s=22,c=6):g.torus(n,self.p(u,d,z),r,t,key(m),s,c)
    def wire(self,p,q,r,m,n='Tubing',s=10,R=None):tube(self.p(*p),self.p(*q),r,m,n,s,R)
    def run(self,points,r,m,n='Power',s=8):polyline([self.p(*p)for p in points],r,m,n,s)
    def button(self,u,d,z,r,t,m,n='Boss',s=12):
        self.wire((u,d-t,z),(u,d,z),r,m,n,s)
    def dot(self,u,d,z,r,m,n='Catch',s=8,t=5):ball(self.p(u,d,z),r,m,n,s,t)
    def trim(self,u,d,z,w,h,t,f,m,n='Bead',r=0):
        for i in sides():
            self.b(u+i*(w-f)/2,d,z,f,t,h,m,n,r)
            self.b(u,d,z+i*(h-f)/2,w-2*f,t,f,m,n,r)
    def shape(self,pts,d,D,m,n='Profile',r=0):
        assert D>d
        if sum(x*Z0-X*z for (x,z),(X,Z0)in zip(pts,pts[1:]+pts[:1]))<0:pts=pts[::-1]
        mesh(n,[self.p(x,c,z)for c in(d,D)for x,z in pts],g.ends(len(pts)),m,r=r)
    def flat(self,pts,d,m,n='Ink'):
        if sum(x*Z0-X*z for (x,z),(X,Z0)in zip(pts,pts[1:]+pts[:1]))<0:pts=pts[::-1]
        mesh(n,[self.p(x,d,z)for x,z in pts],[tuple(range(len(pts)))],m)
    def fill(self,u,z,w,h,d,m):
        a,b=.5*w,.5*h
        self.flat([(u-a,z-b),(u+a,z-b),(u+a,z+b),(u-a,z+b)],d,m)
    def stroke(self,x,y,X,Y,d,w,m):
        r=.5*w/hypot(X-x,Y-y)
        a,b=(y-Y)*r,(X-x)*r
        self.flat([(x+a,y+b),(X+a,Y+b),(X-a,Y-b),(x-a,y-b)],d,m)
    def use(self,name,u=0,d=0,z=0,a=0,scale=(1.,1.,1.)):
        unit(name,self.p(u,d,z),self.a+a,scale)
    def ink(self,txt,u,d,z,size,m='Letter',tracking=.021,thick=0,roman=False,align=0,limit=100,n='Screen printed type'):
        # Ink sits on the face. Cast letters get front, returns and back.
        chars=[glyph(roman,c)for c in txt]
        width=sum(c[0]for c in chars)+tracking*(len(chars)-1)
        size=min(size,limit/width);cursor=u-(1+align)*.5*size*width
        for advance,vs,faces in chars:
            if vs:
                if thick>0:
                    pts=[self.p(cursor+x*size,b,z+y*size)for b in(d,d+thick)for x,y in vs]
                    mesh(n,pts,faces,m)
                else:
                    points=[self.p(cursor+x*size,d,z+y*size)for x,y in vs]
                    count=len(vs)
                    fs=[tuple(i-count for i in face)for face in faces if min(face)>=count]
                    clean=[]
                    for j,k,l in fs:
                        # Trim microscopic spur triangles before float conversion.
                        a,b,c=[vs[i]for i in(j,k,l)]
                        area=abs((a[0]-c[0])*(b[1]-c[1])-(b[0]-c[0])*(a[1]-c[1]))*size**2
                        if area>1.35e-8:clean.append((j,k,l))
                    if clean:mesh(n,points,clean,m)
            cursor+=size*(advance+tracking)
    def slat(self,u1,z1,u2,z2,d,D,w,m,n='Bar'):
        r=.5*w/hypot(u1-u2,z1-z2)
        x=(z1-z2)*r;z=(u2-u1)*r
        self.shape([(u1+x,z1+z),(u2+x,z2+z),(u2-x,z2-z),(u1-x,z1-z)],d,D,m,n)
    def arc(self,u,z,r,R,d,D,m,n='Arch',a=0,b=pi,steps=28):
        # Closed square-section sweep. Each station ordered around +tangent.
        pts=[]
        for i in range(steps+1):
            v=a+i*(b-a)/steps
            for rad,k in ((r,d),(R,d),(R,D),(r,D)):
                pts.append(self.p(u+rad*cos(v),k,z+rad*sin(v)))
        faces=[(0,1,2,3),(4*steps+3,4*steps+2,4*steps+1,4*steps)]
        for i in range(0,steps*4,4):
            for j in range(4):faces.append((i+j,i+j+4,i+4+(j+1)%4,i+(j+1)%4))
        mesh(n,pts,faces,m)
    def lines(self,u,d,z,w,h,rows=5,m='Ink',seed=0):
        rng=Random(seed)
        for j in range(rows):
            a=w*rng.uniform(.58,.98)
            self.b(u+.5*(a-w),d,z+h*(.5-(j+.5)/rows),a,.0013,h*.358/rows,m,'Ink lines')
O=Frame()
P=Frame(z=0)
def box(x,y,z,w,t,h,m,n='Revetment',r=0,a=0):
    O.b(x,-y,z,w,t,h,m,n,r,a)
def slab(l,r,s,e,a,b,m,n='Fill',edge=0):
    O.wall(l,r,-e,-s,a,b,m,n,edge)
def position(name,x,y,z=0,a=0,scale=(1.,1.,1.)):
    O.use(name,x,-y,z,a,scale)

