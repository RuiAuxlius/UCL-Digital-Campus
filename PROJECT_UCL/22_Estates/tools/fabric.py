"""Metre-scale exterior primitives. Facade frames point +u right, +v inward.
All vertices kept in a building's own (+Z up) frame, with the default
street-facing edge along +X at negative Y. Faces wind outwards.
"""
from math import sin,cos,pi,sqrt,hypot
from array import array
from itertools import chain
import shapely as shp
from shapely.geometry import Polygon,LineString,Point,box
from shapely.geometry.polygon import orient

# Artist's palette, sRGB base colours. Metallic and roughness are design values,
# not field measurements. Exterior glass is opaque and toned on purpose.
PAINT=dict(
    stock='957959',straw='ae9170',pale='d2bc98',ochre='b4936e',red='984e37',
    ox='743e32',iron='262e33',tan='927462',brown='745643',warm='9e6951',rose='ab7969',
    ash='736e63',mortar='c3ae94',cream='daceb3',wash='ece2cd',lime='ded3bc',
    lead='626875',slate='4f5055',clay='89513c',flue='c7865e',terra='ba6941',
    cap='c6b9a6',zinc='829393',oldzinc='7b948a',shale='4c5157',alum='bdc8cf',
    tar='343935',carbon='323532',felt='555553',rough='817b72',steel='b4b6b6',
    bronze='946a47',oxide='a5512b',rust='86391b',larch='a77e53',saffron='f18922',
    timber='594036',ebony='332f2c',oak='815639',pitch='292723',dark='151f25',
    blue='1b394e',green='264941',prussian='233749',sage='6d8071',shop='2d765a',
    sun='be9c62',gold='b19459',chalk='e8e5db',milk='ecebe4',paper='d5d5c9',
    pane0='324654',pane1='566776',pane2='475965',pane3='364750',pane4='746f66',
    sea0='264553',sea1='456979',sea2='67909c',sea3='48616e',sea4='365a65',
    silver='c4cdd0',mirror='8597a4',ice='93aab4',dusk='687d8b',pcb='20394f',
    light='bd9462',sand='968970',sub='837564',ivory='d8d4c4',moss='5e6751')
def pbr(k):
    col=PAINT[k]
    f=[int(col[i:i+2],16)/255. for i in (0,2,4)]
    lin=[j/12.92 if j<=.04045 else ((j+.055)/1.055)**2.4 for j in f]
    if k.startswith(('sea','pane'))or k in {'mirror','ice','dusk','pcb'}:metal,rough=.38,.235
    elif k in 'steel zinc lead oldzinc alum iron bronze gold saffron oxide silver'.split():metal,rough=.59,.43
    elif k in 'wash milk chalk green prussian shop'.split():metal,rough=.02,.51
    else:metal,rough=0.,.83
    return [round(i,5) for i in lin],metal,rough

def pane(row,col,sea=False):
    x=(row*191+col*911+421*((row*col)%13))%37
    if x==1 and not sea:return 'light'
    return ('sea' if sea else 'pane')+str((x+row+2*col)%5)

class Mesh:
    def __init__(self):
        self.parts={}
        self.group('01 Shell')
        self.angle=0.
    def group(self,k):
        self.part=self.parts.setdefault(k,{})
    def tri(self,k,a,b,c):
        s=self.part.get(k)
        if s is None:s=self.part[k]=array('f')
        s.extend(a);s.extend(b);s.extend(c)
    def quad(self,k,a,b,c,d):
        self.tri(k,a,b,c);self.tri(k,a,c,d)
    def count(self):
        return sum(len(t)//9 for g in self.parts.values()for t in g.values())
    def cap(self,g,z,k,reverse=False):
        for tri in shp.get_parts(shp.constrained_delaunay_triangles(g)):
            x,y,b=tuple(orient(tri,-1 if reverse else 1).exterior.coords)[:3]
            self.tri(k,(*x,z),(*y,z),(*b,z))
    def shell(self,p,h,k='stock',roof='felt',base=0):
        assert h>base and p.is_valid
        for g in polygons(p):
            self.cap(g,base,'sub',True)
            self.cap(g,h,roof)
            for ring in [g.exterior,*g.interiors]:
                for a,b in zip(ring.coords,ring.coords[1:]):
                    self.quad(k,(*a,base),(*b,base),(*b,h),(*a,h))
    def cylinder(self,x,y,z,r,h,k,n=12,top=None,closed=True,phase=0):
        assert r>0 and h>0 and (top is None or top>0)
        if top is None:top=r
        a=(x+r*cos(phase),y+r*sin(phase),z)
        b=(x+top*cos(phase),y+top*sin(phase),z+h)
        for j in range(1,n+1):
            t=j*pi*2/n+phase
            c=(x+r*cos(t),y+r*sin(t),z)
            d=(x+top*cos(t),y+top*sin(t),z+h)
            self.quad(k,a,c,d,b)
            if closed:self.tri(k,(x,y,z),c,a);self.tri(k,(x,y,z+h),b,d)
            a,b=c,d

def polygons(p):
    if p.is_empty:return
    if p.geom_type=='Polygon':
        if p.area>.005:yield orient(p)
    elif hasattr(p,'geoms'):
        for a in p.geoms:yield from polygons(a)
class Face:
    def __init__(self,m,p=(0.,0.),q=(1.,0.)):
        self.m=m
        self.x,self.y=p
        dx=q[0]-self.x;dy=q[1]-self.y
        self.L=hypot(dx,dy);self.c=dx/self.L;self.s=dy/self.L
    def xyz(self,u,v,z):
        return self.x+self.c*u-self.s*v,self.y+self.s*u+self.c*v,z
    def rect(self,k,u,z,w,h,out=.03):
        a,b=u-.5*w,u+.5*w
        self.m.quad(k,self.xyz(a,-out,z),self.xyz(b,-out,z),self.xyz(b,-out,z+h),self.xyz(a,-out,z+h))
    def block(self,k,u,z,w,h,out,depth,back=True):
        assert w>0 and h>0 and depth>0
        a,b=u-.5*w,u+.5*w
        c,d=-out,depth-out
        P=self.xyz
        e,g,j,l=P(a,c,z),P(b,c,z),P(b,d,z),P(a,d,z)
        f,i,t,r=P(a,c,z+h),P(b,c,z+h),P(b,d,z+h),P(a,d,z+h)
        Q=self.m.quad
        Q(k,e,g,i,f);Q(k,g,j,t,i);Q(k,l,e,f,r)
        Q(k,e,l,j,g);Q(k,f,i,t,r)
        if back:Q(k,j,l,r,t)
    def band(self,k,z,h,out,depth=None,extra=0.,closed=True):
        self.block(k,self.L/2,z,self.L+2*extra,h,out,depth if depth else out+.03,closed)
    def arch(self,k,u,z,r,t,out,steps=12):
        # Front return of a full semicircular arch. Radial wedges meet at the springing.
        P=lambda a,b:self.xyz(u+cos(a)*b,-out,z+sin(a)*b)
        for j in range(steps):
            p=j*pi/steps;q=(j+1)*pi/steps
            self.m.quad(k,P(p,r+t),P(q,r+t),P(q,r),P(p,r))
    def fan(self,k,u,z,r,out,steps=12):
        for j in range(steps):
            a=j*pi/steps;b=(j+1)*pi/steps
            self.m.tri(k,self.xyz(u,-out,z),self.xyz(u+cos(a)*r,-out,z+r*sin(a)),self.xyz(u+cos(b)*r,-out,z+r*sin(b)))
    def rail(self,k,u,z,w,h,out,spacing=.225):
        for q in (z+.06,z+h-.037):
            self.block(k,u,q,w,.037,out+.02,.044)
        n=max(1,round(w/spacing))
        for j in range(n+1):
            a=u+w*(j/n-.5)
            if j in (0,n):self.block(k,a,z,.05,h,out+.025,.05)
            else:self.rect(k,a,z,.024,h,out)

def edges(m,p,tolerance=.06):
    for g in polygons(p):
        for ring in [g.exterior,*g.interiors]:
            # Simplification used only for the repetitions. Exact walls retain every map vertex.
            pts=list(ring.simplify(tolerance).coords)if tolerance else list(ring.coords)
            for x,y in zip(pts,pts[1:]):
                if hypot(x[0]-y[0],x[1]-y[1])>.035:yield Face(m,x,y)
def fascia(m,p,z,k='cap',height=.18,out=.12,depth=.31):
    for f in edges(m,p,.01):
        if f.L>.12:f.band(k,z,height,out,depth)
def safe(p,eps=.02):
    q=shp.set_precision(p,eps,mode='valid_output')
    return q.buffer(0)if not q.is_valid else q
def spine_fence(m,x,y,z,width,k='iron'):
    Face(m,(x-width/2,y),(x+width/2,y)).rail(k,width/2,z,width,.85,.1)
def dome(m,x,y,base,d,rise,colour='silver',n=32,sections=10):
    def P(t,a):
        return x+d*cos(t)*cos(a),y+d*cos(t)*sin(a),base+rise*sin(t)
    for i in range(n):
        a=2*pi*i/n;b=2*pi*(i+1)/n
        for j in range(sections):
            lo=.5*pi*j/sections;hi=.5*pi*(j+1)/sections
            if j+1<sections:m.quad(colour,P(lo,a),P(lo,b),P(hi,b),P(hi,a))
            else:m.tri(colour,P(lo,a),P(lo,b),(x,y,base+rise))
        m.tri('lead',(x,y,base),P(0,b),P(0,a))

