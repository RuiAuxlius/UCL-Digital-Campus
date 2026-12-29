"""Metric fabrication helpers, local in Gordon / Gower street coordinates.
No bpy. Every reveal, ledge, plaque, fanlight and letter is ordinary mesh.
"""
from form import *
from titling import glyph
from math import hypot,ceil
GROUP='174 Mathematics / '
def section(s):g.group(GROUP+s)

# x across 25 Gordon Street from left to right, y into building, z upward.
# Gordon 25 is a *local* frame. No conversion from geographic to Blender
# coordinates is repeated on build; the host applies this transform once.
origin=(-75.89064027880877,93.45626763546267)
azimuth=3.0660554933135824
outline=[(-13.900260,0.),(13.900260,0.),(13.901497,14.920271),
         (12.401586,14.939444),(12.642211,26.488188),(-.805030,26.980427),
         (-.886959,13.582678),(-14.375706,13.665163)]
levels=(.081,3.650,7.219,10.788,15.051,18.526,21.986,25.381,28.487)
bays=(-7.868,-4.721,-1.573,1.573,4.721,7.868)

MATERIALS={}
def finish(category,**rows):
    for k,v in rows.items():
        colors['ma14'+k]=v
        MATERIALS['ma14'+k]=category
# Palette taken from the restored, damp finish. Exposure and the hue of
# reflected window light are resolved by the host's physical material set.
finish('brick',Red='b66b4a',Stock='84695b',Red2='af6140')
finish('brickUnit',Rubber='aa5834',Orange='bc6843',Darkred='934f37',Fire='cc7a53')
finish('stone',Portland='bfad95',Sand='af9e8c',Repair='cec0ad',Brown='958474',
       Cast='91816e',Drip='6c5f55',Soot='50483f',Cream='dbccb7')
finish('metal',Iron='232328',Steel='949593',Black='121820',Lathe='514a46',
       Plate='948c80',Nickel='bcbab6',Lead='47464a',Zinc='5c5d62',Bronze='9c7442')
finish('paint',Egg='e9e7df',White='efece6',Deep='232237',Marine='21213f',Skirt='d4cec2',
       Shade='a7a49a',Pink='c95353',Signal='e8492b',Blacktrim='161920',Lift='ebe5d6',
       Sky='7cb8b1',Mint='57a6a2',Ash='c5c2b9',Obsidian='262727',Blue='294470',Grape='672c48')
finish('sign',Gold='eea835',Ivory='fff6e3',Print='161627',OrangeSign='f29324',
       Plum='68253d',RedSign='c23d22',Green='4c8162',BlueSign='303764',Cyan='c5dcdc')
finish('light',Opal='fff0d5',Strip='fffbeb',Amber='f7c570',Ready='acffb9',Display='d3dcf5')
finish('window',Pane1='596570',Pane2='76828b',Pane3='464f58',Skyroom='848e92',
       FanMist='aabcc0',FanHoney='d6993f',Haze='b1c7c6',Frost='8f9a9b')
finish('glass',Clear='d9e7e9',Warmglass='e8e0c6',Toughened='c2d3d4')
finish('wood',Birch='dcc19b',Edge='b89871',Ply='b98859',Seat='a16940')
finish('fabric',Mat='2a2c2c',Nylon='242c36',Teal='277477',Slate='485a61',Wine='96383b',
       Carpet='414f65',CreamFlag='c6bfa6',Flag='242332')
finish('paving',Concrete='adaaa0',Joint='645e56',Path='d1c8bb',Terrazzo='aca897',Band='484744')
RNG=random.Random(251836)
STONES=('Sand','Portland','Brown','Sand','Portland','Sand','Repair')
RED=('Rubber','Fire','Orange','Darkred','Orange')

def k(m):return 'ma14'+m
def rect(x,y,z,w,d,h,m,n='Partition',r=0,b=0):
    if min(w,d,h)>1.e-5:g.box(n,(x,y,z),(w,d,h),k(m),rot=r,bevel=b)
def block(x,X,y,Y,z,Z,m,n='Lining',b=0):
    rect((x+X)/2,(y+Y)/2,(z+Z)/2,X-x,Y-y,Z-z,m,n,0,b)
def wire(a,b,r,m='Iron',n='Bent rail',N=7,R=None):
    g.beam(n,a,b,r,k(m),N,R)
def rod(x,y,z,r,h,m,n='Post',N=8,R=None):
    g.cyl(n,(x,y,z),r,h,k(m),N,R)
def metalpath(pts,r,m='Iron',n='Moulding',N=6):
    for a,b in zip(pts,pts[1:]):wire(a,b,r,m,n,N)
def ball(x,y,z,r,m,n='Button',N=8,H=4):
    g.sphere(n,(x,y,z),r,k(m),N,H)
def polygon(pts,a,b,m,n='Threshold'):
    g.prism(n,pts,a,b,k(m))

class Face:
    """A wall with a rightward baseline and positive projection toward viewer.
    Like form.box, d is minus the local y. A front-facing label on a left
    wall uses angle pi/2, and on a right wall angle -pi/2.
    """
    def __init__(self,x=0,y=0,a=0):
        self.x=x;self.y=y;self.a=a;self.c=cos(a);self.s=sin(a)
    def p(self,u,d,z):
        return (self.x+self.c*u+self.s*d,self.y+self.s*u-self.c*d,z)
    def at(self,u,d=0,a=0):return Face(*self.p(u,d,0)[:2],self.a+a)
    def b(self,u,d,z,w,t,h,m,n='Course',bevel=0):
        rect(*self.p(u,d,z),w,t,h,m,n,self.a,bevel)
    def wall(self,x,X,d,D,z,Z,m,n='Reveal',b=0):
        self.b((x+X)/2,(d+D)/2,(z+Z)/2,X-x,D-d,Z-z,m,n,b)
    def tube(self,a,b,r,m='Iron',n='Tube',N=7,R=None):
        wire(self.p(*a),self.p(*b),r,m,n,N,R)
    def path(self,pts,r,m='Iron',n='Bead',N=6):
        metalpath([self.p(*p) for p in pts],r,m,n,N)
    def disk(self,u,d,z,r,t,m,n='Rose',N=16):
        self.tube((u,d-t,z),(u,d,z),r,m,n,N)
    def shape(self,poly,d,D,m,n='Cut stone'):
        if sum(u*Z-U*z for (u,z),(U,Z) in zip(poly,poly[1:]+poly[:1]))<0:poly=poly[::-1]
        g.mesh(n,[self.p(u,r,z)for r in(d,D)for u,z in poly],g.ends(len(poly)),k(m))
    def arc(self,u,z,r,R,d,D,m,n='Round head',a=0,b=pi,N=24,gap=0):
        for j in range(N):
            lo=a+(b-a)*j/N+gap;hi=a+(b-a)*(j+1)/N-gap
            ring=[(u+cos(h)*radius,z+sin(h)*radius)for h,radius in ((lo,r),(lo,R),(hi,R),(hi,r))]
            self.shape(ring if r>0 else ring[:-1],d,D,m,n)
    def label(self,x,d,z,txt,size,m='Ivory',tracking=.018,relief=.003,slant=0.,limit=None):
        # Baseline-centred. Tiny wayfinding has just a front face like a
        # silk-screen; large lettering has physical counters and returns.
        pieces=[glyph(False,c) for c in txt]
        width=sum(w for w,_,_ in pieces)+tracking*(len(pieces)-1)
        if limit:size=min(size,limit/width)
        cursor=-size*width*.5
        a=cos(slant);b=sin(slant)
        for width,vs,fs in pieces:
            if vs:
                if relief<=0:
                    faces=[tuple(i-len(vs) for i in f)for f in fs if min(f)>=len(vs)]
                    depths=(d,)
                else:faces=fs;depths=(d,d+relief)
                ps=[self.p(x+(cursor+u*size)*a-v*size*b,s,z+(cursor+u*size)*b+v*size*a)
                    for s in depths for u,v in vs]
                g.mesh(txt,ps,faces,k(m))
            cursor+=(width+tracking)*size
    def beadframe(self,u,d,z,w,h,t,hole,m,n='Frame',bottom=True):
        for sign in (-1,1):
            self.b(u+sign*(w-hole)*.5,d,z,hole,t,h,m,n)
            if bottom or sign==1:self.b(u,d,z+sign*(h-hole)*.5,w-2*hole,t,hole,m,n)
def edge(a,b):
    u,v=b[0]-a[0],b[1]-a[1]
    return Face(*a,atan2(v,u)),hypot(u,v)
FR=Face()
