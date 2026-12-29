"""Gordon Street NO.15. Local coordinates coincide with Project UCL metres.
The stage is towards positive Y. Use rear-facing elevations at pi radians.
"""
from form import g,colors
from titling import glyph
from random import Random
from math import cos,sin,pi,tau,atan2,sqrt,hypot,dist
P='183 Bloomsbury Theatre / '
V=.707;G=1.795;A=2.338;M=4.146;U=6.936;H=3.187;X=-2.018;LOW=1.142
MATERIALS={}
def mat(family,**tones):
    for key,val in tones.items():
        k='bt16'+key
        assert k not in MATERIALS and len(val)==6
        colors[k]=val
        MATERIALS[k]=family
mat('fabric',Garnet='a6313c',Fraise='ba4343',Opera='b63b40',Berry='c44849',Crimson='912c39',
    Piping='cb4c49',Fold='722436',Welt='511824',Burgundy='6c2438',Mask='221e24',Black='181820',
    Felt='322d30',Pepper='867870',Sisal='b6a795',Damask='dad1c6',Dust='5d5652')
mat('paint',Casing='3b3637',Rack='2b2b31',Av='47474d',Block='474444',Ecru='e3dacc',
    White='eeece6',Mushroom='d6ccbf',Rose='be9790',Pearl='ebd2c5',Pale='d5b0a7',Tile='d2b6a3',
    WarmGrey='9c958d',Lime='afa091',Shell='2d292b',Cloud='b59589',Plaster='c4a79e',Bullnose='514142',Lavender='ced3e3',Mortar='8a7d70',Pewter='76675c')
mat('metal',Alloy='797677',Bronze='765f4b',Dusk='594334',Slag='383130',Zinc='464144',
    Lacquer='252428',Rim='393639',Mesh='17171b',GlassCoat='292334',Baffle='251f2b',Rail='a28561',Channel='2d4178',Mica='665750')
mat('steel',Brass='b28a4f',Gold='c9a869',Nickel='aba69c',Palladium='d9d4c6',Steel='8f9797',
    Satin='b4b4a9',Tin='625c58',Fawn='bfb89f',Gilt='cdac74',Rivet='796857')
mat('rubber',Gasket='231e22',Lead='201e22',Rubber='383338',Graphite='4b4345',Tire='18171b',Rubbed='5e5555',
    Ribbon='26252b',PVC='434849',Tape='292930')
mat('wood',Bole='754837',Dark='402823',Cedar='995944',Chestnut='965638',Oak='b3764c',
    Heart='77412c',Veneer='ad6b45',Alder='9e6346',Grain='845038',Amberwood='bd7954',
    Fruit='b26b45',Edge='d18c5c',Gum='583323',Teak='aa603f')
mat('concrete',Board='998d7d',Pore='7c7267',Precast='aea99d',Curve='968f82',Silt='655e53')
mat('brickUnit',DarkBrick='453936',Chocolate='513e35',Coffee='5a4435',Mocha='5a4840',
    Flint='514943',Smoke='685550',Paver='6e6766',Ash='5e5554',Iron='585356',
    WalnutBrick='664f3d',Soot='544c49',Umber='634737',Brick='785648',BackStock='80644d',Klinker='826356')
mat('terrazzo',PearlFloor='cbbdab',Floor='c8b9a5',Quartz='b6ae9e',Tread='766e6a',Slate='62585a')
mat('linoleum',Lino='414046',Patch='534f53',Shadow='2f2a2d')
mat('glass',SmokeGlass='7b8c96',FlintGlass='b9c9cb',WarmGlass='c0b8ad',Etch='cae0db')
mat('window',Frost='a5aeaa',Reeded='acbbb6',Mirror='434448',Sapphire='304257',Tank='576364')
mat('light',Opal='fff3db',Milk='f2f3f7',Glow='fad7b7',Honey='eaa360',Amber='f49946',
    QuartzLamp='f0e1cb',Pink='ed4774',Rosebud='a73458',Halo='608bf3',Mint='52e8bc',Indicator='f75125',
    Lens='899ad2',Panel='56949a')
mat('sign',Paper='f1eadf',Print='ebe0cc',Red='bf4c41',Scarlet='9d2136',Blue='243b67',Ultramarine='314578',
    Label='253f4a',Copper='cf844d',Chalk='d7cfba',Ink='201e22',Teal='275654',Pool='5aa5a7',Cyan='65a4b4',
    Yellow='ecbd42',Coral='ec8566',Lilac='b8afcb',Magenta='872347',Dusty='cb7987',SmokeGrey='858990')
def K(t):
    key='bt16'+t
    if key not in MATERIALS:raise KeyError(t)
    return key
def group(s):g.group(P+s)
def B(x,y,z,w,d,h,t,n='Fitting',a=0,b=0):
    assert min(w,d,h)>.00002,(n,w,d,h)
    g.box(n,(x,y,z),(w,d,h),K(t),rot=a,bevel=b)
def W(x,X,y,Y,z,Z,t,n='Fitting',b=0):
    B((x+X)/2,(y+Y)/2,(z+Z)/2,X-x,Y-y,Z-z,t,n,0,b)
def R(a,b,r,t,n='Tube',N=9,r2=None):
    g.beam(n,a,b,r,K(t),N,r2)
def C(x,y,z,r,h,t,n='Boss',N=14,r2=None):
    g.cyl(n,(x,y,z),r,h,K(t),N,r2)
def rope(q,r,m,n='Flexible cord',N=6):
    for a,b in zip(q,q[1:]):R(a,b,r,m,n,N)
class F:
    """A local vertical plane. The first axis goes right, the second towards the eye."""
    def __init__(self,x,y,a=0):
        self.x=x;self.y=y;self.a=a;self.c=cos(a);self.s=sin(a)
    def p(self,u,t,z):return (self.x+u*self.c+t*self.s,self.y+u*self.s-t*self.c,z)
    def turn(self,u,t=0,a=0):return F(*self.p(u,t,0)[:2],self.a+a)
    def b(self,u,t,z,w,d,h,s,n='Moulding',b=0,tilt=0):
        B(*self.p(u,t,z),w,d,h,s,n,self.a if not tilt else (tilt,0,self.a),b)
    def r(self,p,q,r,s,n='Rail',N=8,r2=None):
        R(self.p(*p),self.p(*q),r,s,n,N,r2)
    def disc(self,u,t,z,r,h,s,n='Stud',N=12,r2=None):
        self.r((u,t,z),(u,t+h,z),r,s,n,N,r2)
    def ring(self,u,t,z,r,w,m,n='Ring',N=20,S=6):
        q=[(u+r*cos(i*tau/N),t,z+r*sin(i*tau/N))for i in range(N+1)]
        for a,b in zip(q,q[1:]):self.r(a,b,w,m,n,S)
    def line(self,q,r,m,n='Letter',N=6):
        rope([self.p(*v)for v in q],r,m,n,N)
    def frame(self,u,t,z,w,d,h,b,m,n='Frame'):
        for s in (-1,1):
            self.b(u+s*(w-b)*.5,t,z,b,d,h,m,n)
            self.b(u,t,z+s*(h-b)*.5,w-2*b,d,b,m,n)
    def poly(self,p,t0,t1,m,n='Face'):
        if sum(a*y-b*x for (a,b),(x,y)in zip(p,p[1:]+p[:1]))<0:p=p[::-1]
        pts=[self.p(x,t,z)for t in (t0,t1)for x,z in p]
        # The standalone glTF packer uses fan triangulation on n-gons.
        # Pre-triangulate concave faces to keep Blender and glTF identical.
        import shapely as sh
        poly=sh.Polygon(p)
        assert poly.is_valid,(m,n,p)
        count=len(p)
        faces=g.ends(count)[2:]
        loc={tuple(pt):j for j,pt in enumerate(p)}
        for tri in sh.get_parts(sh.constrained_delaunay_triangles(poly)):
            q=tuple(loc[tuple(v)]for v in list(tri.exterior.coords)[:-1])
            if not tri.exterior.is_ccw:q=q[::-1]
            faces.extend([q[::-1],tuple(count+i for i in q)])
        g.mesh(n,pts,faces,K(m))
    def text(self,u,t,z,value,size,m,track=.055,depth=.0012,maxw=0,angle=0,serif=False,front=False):
        # True DM Sans outlines, automatically kerned to fit the type area here.
        line=[glyph(serif,k)for k in value]
        total=sum(v[0]for v in line)+(len(line)-1)*track
        if maxw:size=min(size,maxw/total)
        cursor=-total*size*.5
        def xyz(x,y,d):
            i=cursor+x*size;j=(y-.356)*size
            return self.p(u+i*cos(angle)-j*sin(angle),t+d,z+i*sin(angle)+j*cos(angle))
        for width,pts,cells in line:
            if cells:
                if front:
                    # A flat transfer ink is flush on the opaque support.
                    flat=[f for f in cells if min(f)>=len(pts)]
                    g.mesh('Printed numbers',[xyz(i,j,0)for i,j in pts],
                           [tuple(k-len(pts)for k in q)for q in flat],K(m))
                else:
                    g.mesh('Cast type',[xyz(i,j,d)for d in (0,depth)for i,j in pts],cells,K(m))
            cursor+=(width+track)*size
def fromline(a,b):
    x,y=a;u,v=b
    return F((x+u)*.5,(y+v)*.5,atan2(v-y,u-x)),hypot(v-y,u-x)

def plate(poly,z,Z,m,n='Panel'):
    # Convex profiles only. Long curved edges are made of short, matched extrusions.
    g.prism(n,poly,z,Z,K(m))

def taper(a,b,c,d,z,Z,m,n='Casting'):
    plate([a,b,c,d],z,Z,m,n)

def spot(x,y,z,r=.06,m='Opal',n='Downlight'):
    C(x,y,z-.011,r*1.29,.023,'Casing',n,14)
    C(x,y,z-.023,r*1.09,.016,'Satin',n,14)
    C(x,y,z-.034,r*.926,.012,'Rack',n,14)
    C(x,y,z-.042,r*.715,.009,m,n,16)


def pipe(q,r,m,n='Bent tube',N=12):
    """Closed tangent sweep through a line of 3-D points. Rings are parallel
    transported with the tangent so that goosenecks do not acquire seams."""
    def unit(v):
        l=hypot(*v)
        assert l>1e-7
        return tuple(a/l for a in v)
    def cross(u,v):
        a,b,c=u;x,y,z=v
        return b*z-c*y,c*x-a*z,a*y-b*x
    def seg(a,b):return unit(tuple(y-x for x,y in zip(a,b)))
    direction=[seg(a,b)for a,b in zip(q,q[1:])]
    t=list(direction[:1])
    for a,b in zip(direction,direction[1:]):t.append(unit(tuple(x+y for x,y in zip(a,b))))
    t.append(direction[-1])
    # Choose an initial direction normal to the tube axis.
    u=(1.,0.,0.)if abs(t[0][0])<.88 else(0.,1.,0.)
    pts=[];faces=[]
    for j,(p,axis) in enumerate(zip(q,t)):
        v=unit(cross(axis,u));u=unit(cross(v,axis))
        for k in range(N):
            angle=tau*k/N
            pts.append(tuple(x+r*(a*cos(angle)+b*sin(angle))for x,a,b in zip(p,u,v)))
            if j:
                a=(j-1)*N+k
                b=(j-1)*N+(k+1)%N
                faces.append((a,b,b+N,a+N))
    faces.extend([tuple(reversed(range(N))),tuple(range(len(pts)-N,len(pts)))])
    g.mesh(n,pts,faces,K(m),True)

