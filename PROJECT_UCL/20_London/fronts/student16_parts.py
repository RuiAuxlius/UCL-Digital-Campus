"""Construction units for 27–28 Gordon Square, University College London.
Dimensions passed to these functions are in the Bloomsbury frame, metres.
Meshes are stored relative to the Gordon Street entrance survey point.
"""
from math import sin, cos, hypot, pi, tau, sqrt, atan2, asin, ceil
from random import Random
from form import D, F, g, colors
from titling import glyph

X,Y = 35.182,88.325
G,M=.045,3.08
L=(7.22,11.09,14.95,18.79,22.37)
BAY=6.925
PILLARS=tuple(X+i*BAY for i in (-1.5,-.5,.5,1.5))
BAYS=tuple(X+i*BAY for i in (-1,0,1))
W=6.214
VEIL=88.391
TOP=65.10
START=74.10
BREAK=1.28
R=(M-G)/18
T=(START-TOP-BREAK)/18

def point(x,y,z):return (x-X,y-Y,z)
def grp(tag):g.group('181 Student Centre / '+tag)
MATERIALS={}
def k(m):return 'sc16'+m
def palette(family,**d):
    for key,s in d.items():
        assert k(key) not in MATERIALS,key
        MATERIALS[k(key)]=family
        colors[k(key)]=s

palette('concrete',Milk='efeada',Cast='cbc6bb',Fossil='b5afa5',Clay='b6aea4',
        Grit='b9b1a2',Plane='ada597',Joint='84796a',Soot='796e60',Drip='8b8378',
        Screed='a59a8e',Pore='877e73',Plug='a2988a',Cream='c5bdaf',ChalkDust='cabeb1')
palette('brickUnit',Pearl='eeeae1',Chalk='e7e4dc',Rice='f0ede4',Ash='dfdcd3',
        Mist='e2e2dc',Shale='ccc8be',Putty='d8d4c9',Stoneware='bfbab0')
# The lower forum is sawn, close-grained limestone. Keep aggregate
# in the upper slabs, where the broad polished planes are visible.
palette('stone',Pale='9d948b',Grey='91887f',Ivory='998f86',Taupe='968e84',
        Dusk='8f8578',Honed='988d81',Ashlar='81776e',EdgeStone='b3a799')
palette('terrazzo',Jute='a59e93')
palette('wood',Flax='b08765',Sawn='9e7554',Maple='b98f72',Oak='a77953',Oak2='976342',
        Edge='845632',End='805336',Crown='ba9273',Sapele='754931',Umber='543729',
        Rail='8f6341',Tongue='986747',Polished='ab805d',Split='8c6043',Bark='574637')
palette('leaf',Herb='4b5e3f',Rosemary='637053',Sage='7c8761',Sprout='8c9568',
        Peat='3c4d37',Bay='53684a',Needle='475344',SilverLeaf='75846a')
palette('metal',Manganese='47413b',Anodised='463d37',Patinated='50433b',Matte='302d2b',
        Chief='1e2021',Rain='2e363e',Hot='736050',Zinc='4a5052',Graphite='393e3e',
        Brass='a68759',Honey='c79550',Buck='92846e',Deep='191d1e',Rib='373532',
        Frame='5b5044',Pewter='8d8883',Shoe='191d1f',Dove='a59e91',Bright='c4b197')
palette('steel',Inox='9d9d97',Silver='c4c3b9',Brushed='827f7a',Chrome='c5bda9')
palette('paint',Seal='1a1c1e',Void='111316',Scribe='665e55',Vein='847d72',Mortar='b6b3aa',
        Base='302f30',Vent='292523',Vinyl='ece7d9',PearlGrey='d7d5cb',White='f0ede6',
        Jade='257468',Teal='21636a',Sea='377f83',Blue='426272',Celadon='728776',
        Moss='59664a',Forest='293e38',Crimson='a63832',Scarlet='bd4b36',Honeybee='d0a539',
        BlueGrey='617279',Mint='a6beb7',SteelBlue='2e414d',Copper='c88559',Tangerine='bd6738',
        Chocolate='4b4038',Paper='e4e2d6',Olive='7e7949',Mauve='73556d',Mouse='847b70')
palette('glass',LowIron='dce8e7',Neutral='c9dadc',Warm='dfd9cc',BlueGreyG='abc3ce')
palette('window',Spandrel='263c48',Screen='496971',DarkBlue='293840')
palette('fabric',Linen='cdc6b8',Muslin='ded9ce',Canvas='70655a',Knitted='3b423f',Mulberry='8d3330',
        Ember='ac4135',Wool='4f4a47',Nap='494443',Felt='554f4b',Slate='364451',Shadow='20272b',OliveCloth='74734d',Ivy='245557',
        Azure='31667b',Flannel='686768',Ink='2c3038',Ochre='b0773f',Velvet='662c31')
palette('rubber',Rubber='37373a',Mat='414244',Tread='43392e',Cord='252222')
palette('light',Glow='ffecd2',Fresh='fff4dc',Tape='f6e1ba',Led='fbf9ed',BlueLed='cde1f3',
        Indicator='9edb9e',Signal='e68461')
palette('sign',Letter='f6f2e9',Carbon='242728',Pencil='575656',AzureInk='2c5774',
        Neon='70c0a8',Chlorophyll='126352',Enamel='ede6d3',Cold='829eb7',Wine='862c33')

def box(x,y,z,w,d,h,m,n='Profile',r=0,b=0):
    assert min(w,d,h)>1.e-6,(x,y,z,w,d,h,m,n)
    g.box(n,point(x,y,z),(w,d,h),k(m),rot=r,bevel=b)

def wall(x,u,y,v,z,w,m,n='Sheet',b=0):
    box((x+u)/2,(y+v)/2,(z+w)/2,u-x,v-y,w-z,m,n,b=b)

def cyl(x,y,z,r,h,m,n='Boss',N=12,r2=None):
    g.cyl(n,point(x,y,z),r,h,k(m),N,r2)
def rod(a,b,r,m,n='Handrail',N=9,r2=None):
    g.beam(n,point(*a),point(*b),r,k(m),N,r2)
def dot(x,y,z,r,m,n='Cap',N=10,I=5):
    g.sphere(n,point(x,y,z),r,k(m),N,I)
def torus(x,y,z,r,t,m,n='Rim',N=21,S=5):
    g.torus(n,point(x,y,z),r,t,k(m),N,S)
def prism(poly,z,h,m,n='Return'):
    g.prism(n,[(x-X,y-Y) for x,y in poly],z,z+h,k(m))
def mesh(name,p,f,m,smooth=False):
    g.mesh(name,[point(*q) for q in p],f,k(m),smooth)
def bar(p,q,w,h,m,n='Beam'):
    # Oriented cuboid. w is measured across its horizontal profile.
    a,b,c=(v-u for u,v in zip(p,q))
    d=hypot(a,b)
    assert d>.00002,(p,q)
    box(*[(u+v)*.5 for u,v in zip(p,q)],sqrt(d*d+c*c),w,h,m,n,(0,-atan2(c,d),atan2(b,a)))
def panel(x0,x1,y0,y1,a,b,c,d,m,n='Skew cladding'):
    # Two horizontal edges across x with independently specified heights at y0, y1.
    assert min(x1-x0,y1-y0,c-a,d-b)>.00001,(x0,x1,y0,y1,a,b,c,d)
    poly=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
    mesh(n,[(x,y,z)for (x,y),z in zip(poly*2,(a,a,b,b,c,c,d,d))],g.CUBE,m)
def front(x,y,z,s,h,m='Letter',n='Cut letters',t=.002,track=.038,angle=pi):
    """Extruded signs, geometric counters. angle=pi faces the street."""
    seq=[glyph(False,c)for c in s]
    u=-.5*h*(sum(w for w,_,_ in seq)+track*(len(seq)-1))
    a,b=cos(angle),sin(angle)
    for w,uv,faces in seq:
        if faces:
            verts=[(x+a*(u+i*h)+b*q,y+b*(u+i*h)-a*q,z+j*h)for q in (0.,t)for i,j in uv]
            mesh(n,verts,faces,m)
        u+=(w+track)*h
def print_face(frame,x,y,z,legend,h,m='Pencil',n='Letterpress',t=.00032,track=.057):
    # Raised type on a horizontal sheet, rotated with its binding.
    seq=[glyph(False,c)for c in legend]
    u=x-.5*h*(sum(w for w,_,_ in seq)+track*(len(seq)-1))
    for w,uv,faces in seq:
        if faces:
            verts=[frame.p(u+i*h,y+j*h,z+q)for q in (0.,t)for i,j in uv]
            mesh(n,verts,faces,m)
        u+=(w+track)*h

def place(name,x,y,z,r=0,scale=1.):
    g.instance('SC16 • '+name,point(x,y,z),r,scale)
def library(name):
    return g.prototype('SC16 • '+name)

class Plane:
    """Small assemblies can rotate as a unit about a leaf or desk."""
    def __init__(self,x,y,z,a=0):
        self.x=x;self.y=y;self.z=z;self.a=a;self.u=cos(a);self.v=sin(a)
    def p(self,x,y,z):
        return self.x+self.u*x-self.v*y,self.y+self.v*x+self.u*y,self.z+z
    def b(self,x,y,z,w,d,h,m,n='Profile',a=0,b=0):
        box(*self.p(x,y,z),w,d,h,m,n,self.a+a,b)
    def c(self,x,y,z,r,h,m,n='Boss',N=12,r2=None):
        cyl(*self.p(x,y,z),r,h,m,n,N,r2)
    def rod(self,p,q,r,m,n='Stem',N=8,r2=None):
        rod(self.p(*p),self.p(*q),r,m,n,N,r2)
    def bar(self,p,q,w,h,m,n='Section'):
        bar(self.p(*p),self.p(*q),w,h,m,n)
    def dot(self,x,y,z,r,m,n='Cap',N=10,I=5):
        dot(*self.p(x,y,z),r,m,n,N,I)
    def place(self,key,x,y,z,r=0,scale=1.):
        place(key,*self.p(x,y,z),r+self.a,scale)
    def section(self,name,rows,m,N=18,warp=None,smooth=True):
        """Lathe with independent row offsets, optional non-round warp."""
        verts=[];fs=[]
        for h,(z,x,y,a,b)in enumerate(rows):
            for j in range(N):
                t=tau*j/N
                p=(z,x,y,a,b,t)
                i=len(verts)
                verts.append(self.p(*(warp(*p) if warp else (x+a*cos(t),y+b*sin(t),z))))
                if h:
                    l=h*N+(j+1)%N
                    fs.append((i-N,l-N,l,i))
        fs+=[tuple(range(N-1,-1,-1)),tuple(range(len(verts)-N,len(verts)))]
        mesh(name,verts,fs,m,smooth)
