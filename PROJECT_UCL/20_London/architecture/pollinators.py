"""Inset pollinator cassettes on the raised lawn at the north of Main Quad.

Use after axis and before gateway. The small setback follows polygon 1487825300.
See research/pollinators.md for the single-view study and limits. No texture is
sampled from the photograph. Screens, bored nesting stems and seats are geometry.
"""
from math import pi,tau,cos,sin,sqrt,hypot,atan2
from pathlib import Path
import json,sys
from random import Random
from shapely.geometry import Polygon,Point,LineString
from shapely import constrained_delaunay_triangles
from shapely.geometry.polygon import orient
import geo as g
from campus_api import camera

EXCLUDE=set()
PREFIX='07 Gardens / North • Habitat wall / '
PALETTE=dict(
 polIvory='DDD7CD',polPale='DAD5CB',polLintel='E1DCD2',polStain='A28F75',polDarkMortar='493C30',polFelt='35332E',
 polLiner='29282A',polPlate='222222',polMesh='211F1E',polRim='393632',polSpindle='827B6C',polHex='4D453A',
 polBore='151212',polReed='574439',polElder='46392F',polHeart='715A42',polLeaf='856B50',
 polSand='BAA38F',polGrain='997D66',polGrit='CFBEA9',
 polDrain='51514C',polGroove='312F2B',polBrass='8A8058',polWashed='ACAB9D',polGauge='C7C6B9',
 polMoss='475F39',polSprout='57734B',polFescue='48663B',polWinter='857748',polDeep='31482D',
 polMulch='655339',polCulm='97815D',polGravel='928371')
ID=1487825300
BED=[tuple(x) for x in next(k['xy']for k in json.loads((Path(__file__).resolve().parents[2]/'02_GIS/main_quad.json').read_text())['lawns'] if k['id']==ID)]
assert len(BED)==6
W=.286;H=.706
# Aperture diameter / wall height 0.627, centre 0.490 above grade.
R=.2212;M=.3461;RECESS=.0116
AREAS=(2,3,4)
OPENINGS=[]
METRICS={}
FRAME='Quad • spun ring and fine mesh'
HALF='Quad • nesting reeds and earthen lower chamber'
FULL='Quad • full-depth winter reeds'
HALF_ALT=HALF+' • B';FULL_ALT=FULL+' • B'
def prepare():
    # Keep the changes local to this one call. No existing seat, lawn edge
    # or drain can be doubled in a build which omits this module.
    grove=sys.modules.get('grove')
    if not grove or getattr(grove.garden_beds,'pol_section',False):return
    original=grove.garden_beds
    def beds(gis):
        old=grove.cast
        def cast(a,b,*args,**kw):
            if (tuple(a),tuple(b)) in {(BED[i],BED[i+1])for i in AREAS}:return
            return old(a,b,*args,**kw)
        try:
            grove.cast=cast
            result=original(gis)
        finally:grove.cast=old
        j=next(i for i,r in enumerate(gis['lawns'])if r['id']==ID)
        poly,base,hero=result[j]
        # Re-use the exact original clump positions, random stream and density.
        result[j]=(poly,.413,hero)
        return result
    beds.pol_section=True
    grove.garden_beds=beds

def add(a,b,k=1):return a[0]+b[0]*k,a[1]+b[1]*k
def sub(a,b):return a[0]-b[0],a[1]-b[1]
def dot(a,b):return a[0]*b[0]+a[1]*b[1]
def ortho(a):return -a[1],a[0]
def unit(a,b):
    u,v=sub(b,a);d=hypot(u,v);return u/d,v/d
def offset(prev,p,nxt,r):
    a=ortho(unit(prev,p));b=ortho(unit(p,nxt))
    return add(p,add(a,b),r/(1+dot(a,b)))
def structure():
    # The old kerb centreline defined the map. Keep its outer face while
    # extending the extra thickness towards the raised turf.
    nodes=BED[5:1:-1]
    def line(r):
        p=[add(nodes[0],ortho(unit(*nodes[:2])),r)]
        p.extend(offset(a,b,c,r)for a,b,c in zip(nodes,nodes[1:],nodes[2:]))
        return p+[add(nodes[-1],ortho(unit(*nodes[-2:])),r)]
    outer=line(-.0995);inner=line(W-.0995)
    return [Bay(a,b,c,d)for a,b,c,d in zip(outer,outer[1:],inner,inner[1:])]

class Bay:
    def __init__(self,a,b,c=None,d=None):
        self.a=a;self.u=unit(a,b);self.n=ortho(self.u)
        self.length=hypot(*sub(b,a));self.angle=atan2(self.u[1],self.u[0])
        self.start=dot(sub(c,a),self.u)/W if c else 0.
        self.end=dot(sub(d,b),self.u)/W if d else 0.
    def at(self,x,y,z):
        p=add(add(self.a,self.u,x),self.n,y)
        return p[0],p[1],z
    def box(self,label,x,y,z,l,w,h,mat,b=0):
        g.box(label,self.at(x,y,z),(l,w,h),mat,self.angle,b)
    def rod(self,label,p,q,r,mat,steps=10):g.beam(label,self.at(*p),self.at(*q),r,mat,steps)
    def skin(self,label,strips,mat,close=False):
        verts=[self.at(*p)for s in strips for p in s]
        n=len(strips[0]);m=len(strips)
        faces=[]
        for j in range(m if close else m-1):
            for i in range(n-1):
                k=j*n+i;q=((j+1)%m)*n+i
                faces.append((k,k+1,q+1,q))
        g.mesh(label,verts,faces,mat)
def ring(label,path,mat,count=64):
    # Section is a list of (radius, setback) samples, with local normal -Y.
    V=[];F=[];n=len(path)
    for i in range(count):
        a=i*tau/count;u=cos(a);v=sin(a)
        V.extend((u*r,t,v*r)for r,t in path)
        for j in range(n-1):
            k=n*i+j;h=n*((i+1)%count)+j
            F.append((k,h,h+1,k+1))
    g.mesh(label,V,F,mat)
def axial(label,x,y,z,r,t,mat,n=10):
    g.beam(label,(x,y,z),(x,y+t,z),r,mat,n)
def shroud():
    with g.prototype(FRAME):
        ring('Rolled outer edge',[(.21955,.0112),(.2196,.0034),(.2185,.0023),(.2151,.0023),(.2143,.0032),(.2143,.0112)],'polRim',72)
        ring('Blackened steel flange',[(.216,.0032),(.197,.0032),(.194,.005),(.194,.014),(.191,.0168)],'polPlate',72)
        ring('Stepped liner',[(.193,.015),(.194,.096),(.209,.097),(.212,.075),(.214,.012)],'polLiner',72)
        for j in range(8):
            a=j*tau/8+.2141;x=.2064*cos(a);z=.2064*sin(a)
            axial('Torx washer',x,.0025,z,.0055,.0015,'polHex')
            axial('Recessed screw',x,.0013,z,.004,.0016,'polSpindle',12)
            axial('Socket',x,.00115,z,.0018,.0004,'polBore',6)
        screen()
def screen():
    # Thin black perforated steel. Clip each shared rib against the bore;
    # no alpha cut-out. The mesh is shared between all the openings.
    pitch=.0206;size=pitch/sqrt(3);rad=.1958
    segments=set()
    for row in range(-12,13):
        z=row*size*1.5
        for col in range(-11,12):
            x=(col+(row%2)*.5)*pitch
            if x*x+z*z>(rad+size)**2:continue
            v=[(round(x+size*sin(i*tau/6),7),round(z+size*cos(i*tau/6),7))for i in range(6)]
            for a,b in zip(v,v[1:]+v[:1]):segments.add(tuple(sorted([a,b])))
    V=[];F=[]
    for p,q in sorted(segments):
        u=unit(p,q);n=ortho(u);v=dot(n,p)
        if abs(v)>=rad:continue
        k=sqrt(rad*rad-v*v)
        left=max(dot(u,p),-k);right=min(dot(u,q),k)
        if right-left<.0004:continue
        start=len(V)
        for d in (.0143,.01645):
            for x,z in ((left-.00037,v+.00109),(right+.00037,v+.00109),(right+.00037,v-.00109),(left-.00037,v-.00109)):
                V.append((x*u[0]+z*n[0],d,x*u[1]+z*n[1]))
        F.extend(tuple(start+i for i in h)for h in g.CUBE)
    METRICS['hexRibs']=len(F)//6
    g.mesh('Fine gauge honeycomb',V,F,'polMesh')

def stems(half,variant=0):
    rng=Random((1312 if half else 381)+1703*variant)
    with g.prototype((HALF,HALF_ALT)[variant] if half else (FULL,FULL_ALT)[variant]):
        axial('Rear pan',0,.127,0,.210,.005,'polBore',48)
        lower=.008 if half else -.208
        placed=0
        # Offset rows of open tube ends: irregular radius, thickness and setback.
        for row in range(18):
            z=lower+.0147+.0237*row
            if z>.196:break
            for j in range(-8,9):
                x=(j+.5*(row%2))*.0274+rng.uniform(-.0012,.0012)
                r=rng.uniform(.0081,.0134);z1=z+rng.uniform(-.0016,.0016)
                if hypot(x,z1)+r>.202:continue
                placed+=1;y=rng.uniform(.0316,.079);ri=r*rng.uniform(.517,.816)
                sides=rng.choice([7,8,9]);phase=rng.random()*tau
                loop=[]
                for h in range(sides):
                    angle=phase+h*tau/sides;w=rng.uniform(.92,1.067)
                    loop.append((w*cos(angle),w*sin(angle),rng.uniform(-.0018,.0018)))
                V=[]
                for rp,dp in [(r,.122),(r,y),(ri,y),(ri,.122)]:
                    V.extend((x+rp*co,dp+e,z1+rp*si)for co,si,e in loop)
                outer=rng.choice(['polElder','polReed','polHeart'])
                cap=rng.choice(['polElder','polHeart','polLeaf','polHeart','polReed'])
                for k,mat in enumerate([outer,cap,'polBore']):
                    faces=[(i,(i+1)%sides,(i+1)%sides+sides,i+sides)for i in range(sides)]
                    g.mesh('Bored cane',V[k*sides:(k+2)*sides],faces,mat)
        METRICS[('halfStems'if half else'fullStems')+('B'if variant else'A')]=placed
        if half:
            g.box('Horizontal keeper',(0,.025,0),(.392,.017,.011),'polPlate',bevel=.0015)
            g.box('Tray lip',(0,.079,.0029),(.389,.095,.005),'polLiner')
            for end in (-1,1):
                axial('Keeper screw',end*.096,.0158,0,.0037,.002,'polHex')
            # A rounded earthen section behind the lower half of the screen.
            n=36;arc=[(.196*cos(pi*j/n),-.196*sin(pi*j/n)) for j in range(n+1)]
            g.mesh('Recessed sand cassette',[(x,d,z)for d in(.043,.126)for x,z in arc],g.ends(len(arc)),'polSand')
            V=[];F=[]
            for _ in range(207):
                x=rng.uniform(-.192,.192);z=rng.uniform(-.19,-.008)
                if hypot(x,z)>.188:continue
                r=rng.uniform(.00046,.0017);q=len(V)
                V.extend([(x-r,.0429,z-r*.22),(x+r*.65,.04286,z-r),(x+r,.04284,z+r*.85),(x-r*.54,.0427,z+r)])
                F.append((q,q+1,q+2,q+3))
            g.mesh('Fine aggregate',V,F[::2],'polGrain')
            g.mesh('Fine aggregate',V,F[1::2],'polGrit')
def stone(bay,x,X,left,right,bores,mat):
    # Each unit is a closed casting. A triangulated face surrounds the three
    # holes. The concrete lip, bore return, recess floor and cap share edges.
    top=H-.011
    start=lambda y:x+left*y
    end=lambda y:X+right*y
    p=lambda u,v,z:bay.at(u,v,z)
    outer=[(x,0),(X,0),(X,top),(x,top)]
    # Front ring vertex positions are shared in topological space; only the
    # light-facing end is cut. The soil side of the block remains unperforated.
    n=64
    rings=[[(c+R*cos(i*tau/n),M+R*sin(i*tau/n))for i in range(n)]for c in bores]
    surface=Polygon(outer,rings)
    assert surface.is_valid
    V=[];F=[];book={}
    def vid(point):
        key=tuple(round(v,9)for v in point)
        if key not in book:book[key]=len(V);V.append(point)
        return book[key]
    def face(points):F.append(tuple(vid(q)for q in points))
    for tri in constrained_delaunay_triangles(surface).geoms:
        face(p(a,0,b)for a,b in list(orient(tri,sign=1).exterior.coords)[:-1])
    for c in bores:
        def rim(r,y,j):
            a=tau*j/n
            return p(c+r*cos(a),y,M+r*sin(a))
        cross=[(R,0),(R-.0007,.0012),(R-.0011,.0028),(R-.0011,.151)]
        for (r,t),(s,q)in zip(cross,cross[1:]):
            for j in range(n):face([rim(r,t,j),rim(r,t,j+1),rim(s,q,j+1),rim(s,q,j)])
        face(rim(*cross[-1],j)for j in range(n))
        OPENINGS.append(dict(xyz=p(c,0,M),angle=bay.angle))
    arc=[(.011-.011*cos(a*pi/8),top+.011*sin(a*pi/8))for a in range(5)]
    profile=[(0,0),*arc,*[(W-y,z)for y,z in reversed(arc)],(W,0)]
    for j,((y,z),(v,h))in enumerate(zip(profile,profile[1:]+profile[:1])):
        if not j:continue
        face([p(start(y),y,z),p(end(y),y,z),p(end(v),v,h),p(start(v),v,h)])
    face(p(start(y),y,z)for y,z in profile)
    face(p(end(y),y,z)for y,z in profile[::-1])
    # Shared vertex indices and normals around the annular return.
    g.mesh('Portland-toned precast unit',V,F,mat)
def mainbank():
    g.group(PREFIX+'01 • Recessed limestone aggregate units')
    far,link,near=structure()
    OPENINGS.clear()
    for j,(edge,count) in enumerate(((far,3),(link,2),(near,2))):
        L=edge.length/count
        for k in range(count):
            lo,hi=L*k,L*(k+1)
            dx=edge.start if k==0 else 0.
            dX=edge.end if k+1==count else 0.
            holes=[lo+(i+.5)*L/3 for i in range(3)]if j!=1 else []
            if holes and dx>.5:holes[0]=max(holes[0],lo+.38)
            if holes and dX<-.5:holes[2]=min(holes[2],hi-.38)
            stone(edge,lo+.0028,hi-.0028,dx,dX,holes,['polIvory','polPale','polIvory','polLintel'][(j+k)%4])
            if k:
                edge.box('Recessed gasket',lo,W/2,H*.493,.009,W-.015,H-.017,'polFelt')
        # Fine contact stain at the pavement, varying in height along each unit.
        rng=Random(514+j);N=int(58*edge.length)
        levels=[]
        for i in range(N+1):
            x=.007+(edge.length-.014)*i/N
            h=.007+.0028*sin(x*1.34)+.0022*sin(7.14*x)+.0013*sin(28*x)+rng.uniform(-.0025,.002)
            levels.append([(x,-.00042,h),(x,-.00062,.0004)])
        edge.skin('Absorption at the foot',levels,'polStain')
    # The two bearing faces of each rebated mitre are separated by a 5.6 mm joint.
    for edge in [link,near]:
        p=edge.at(.003+edge.start*W*.5,W*.5,H*.5)
        g.box('Mitre bedding',p,(.009,W*hypot(1.,edge.start)-.019,H-.031),'polFelt',edge.angle-atan2(edge.start,1))
    g.group(PREFIX+'02 • Rings, cassettes and mesh')
    shroud()
    for variant in (0,1):stems(False,variant);stems(True,variant)
    for i,ob in enumerate(OPENINGS):
        angle=ob['angle']
        centre=add(ob['xyz'],(-sin(angle),cos(angle)),RECESS)+(M,)
        g.instance(FRAME,centre,angle)
        # The centre of each triple is a full cassette. At both sides only
        # the upper half contains stems. Additional stems vary in setback.
        fill=(FULL,FULL_ALT)[(i//3)%2] if i%3==1 else (HALF,HALF_ALT)[((i%3)//2+(i//3))%2]
        g.instance(fill,centre,angle)
    METRICS['openings']=len(OPENINGS)
    METRICS['rows']=(9,6)
def seats():
    g.group(PREFIX+'03 • Capped returns and fixed seats')
    # Return caps only over the existing narrow .197 m kerbs. The wall and
    # top of the .478 m long seat are already in grove and must not be repeated.
    for i in [1,5]:
        bay=Bay(BED[i],BED[(i+1)%6]);count=max(1,round(bay.length/1.67))
        for j in range(count):
            x=j*bay.length/count+.0055;X=(j+1)*bay.length/count-.0055
            if i==1:x=max(x,.206);X=min(X,bay.length-.195)
            if i==5:x=max(x,.194);X=min(X,bay.length-.201)
            if X<=x:continue
            bay.box('Raised seat end',(x+X)/2,-.043,.337,X-x,.284,.280,'polIvory',.007)
            bay.box('Joint return',(x+X)/2,-.004,.201,X-x-.01,.171,.011,'polFelt')
            # Lipped slab sits on individual stainless bearings.
            bay.box('Fixed slab',(x+X)/2,-.137,.514,X-x,.477,.076,'polLintel',.009)
            for sign in (-1,1):
                xx=(x+X)/2+sign*(X-x)*.314
                bay.box('Recessed plate',xx,-.092,.472,.087,.25,.018,'polLiner',.002)
                for u in(-.023,.023):
                    g.cyl('Anchor',bay.at(xx+u,-.024,.475),.006,.011,'polSpindle',8)
        # Close both ends of the retained kerb at framed corners.
        for end in (0,bay.length):
            bay.box('Mortar joint',.104 if end==0 else end-.104,-.042,.317,.202,.281,.241,'polPale',.005)
    bay=Bay(*BED[:2]);qty=max(1,round(bay.length/1.67));step=bay.length/qty
    for j in range(qty):
        a=j*step;b=a+step
        if j:
            bay.box('Shadow in movement joint',a,.011,.237,.008,.457,.447,'polDarkMortar')
        if j in (0,qty-1):continue
        # Existing sitting face and shadow course are unchanged. Put the
        # low rear curb at the grass edge, clear of the original seat pan.
        bay.box('Back pads',(a+b)/2,-.187,.4855,step-.026,.084,.015,'polFelt')
        bay.box('Low back rail',(a+b)/2,-.187,.613,step-.006,.114,.242,'polIvory',.007)
        for x in (a+.127,b-.127):
            bay.box('Concealed shoe',x,-.181,.488,.081,.132,.024,'polRim',.002)
            for r in (-.0265,.0265):
                bay.rod('Pin',(x+r,-.116,.488),(x+r,-.113,.488),.0041,'polSpindle',8)
                bay.rod('Socket',(x+r,-.113,.488),(x+r,-.1127,.488),.0017,'polBore',6)
    # Slim recessed flush access plate at the edge of the lawn. The black
    # steel slot and bridge bars sit below the rounded rubbing rails.
    g.group(PREFIX+'04 • Crossfall and sockets')
    edge=structure()[0]
    for j in range(3):
        L=edge.length/3;x=L*(j+.5);y=-.095
        gap=.35 if j==2 else .016;l=L-gap
        edge.box('Drainage throat',x,y,.0016,l,.039,.002,'polGroove')
        for v in (-.022,.022):
            edge.box('Rolled drainage lip',x,y+v,.0032,l,.007,.0047,'polDrain',.001)
        count=round(l/.052)
        for k in range(count):
            edge.box('Bridge',x-l/2+(k+.5)*l/count,y,.00327,.006,.04,.0033,'polDrain',.0008)
    # Inspection joint recessed into a single paver rather than a second
    # continuous grating across the courtyard.
    x=edge.length-.404;y=-.356
    edge.box('Flush outer frame',x,y,.002,.252,.187,.0041,'polDrain',.0012)
    edge.box('Rebated lid',x,y,.0049,.239,.174,.0031,'polWashed',.001)
    for i in (-1,1):
        for j in(-1,1):
            q=edge.at(x+i*.098,y+j*.061,.0064)
            g.cyl('Quarter-turn',q,.0071,.0014,'polBrass',12)
            g.box('Driver slot',(*q[:2],.00727),(.008,.0016,.0004),'polGroove',edge.angle+.46)
    for i in range(12):
        edge.box('Flush checkering',x+(i-5.5)*.012,y,.0067,.004,.12,.0011,'polGauge',.00042)
    # Narrow bore mouths in the low end provide a dark contact detail at grade.
    for edge in (structure()[1],structure()[2]):
        for x in (.155,edge.length-.155):
            edge.rod('Small scupper',(x,-.0021,.025),(x,.003,.025),.0123,'polDrain',12)
            edge.rod('Outlet shadow',(x,-.0023,.025),(x,-.0019,.025),.0082,'polBore',12)
def tufts():
    # Small folded blades under the retained sapling. One long side of each
    # catches morning light. Per-blade colour, lean, twist and taper differ.
    bank=[];reach={}
    for i in range(10):
        name='Habitat • fescue %02d'%i;bank.append(name);reach[name]=.12
        rng=Random(3031+87*i)
        with g.prototype(name):
            for j in range(65):
                ang=2.399963*j+rng.uniform(-.065,.065);r=.139*sqrt(rng.random())
                x,y=cos(ang)*r,sin(ang)*r
                phase=ang+rng.uniform(-1.31,1.31)
                lean=.44+rng.uniform(-.09,.46)
                h=rng.uniform(.14,.374)*(1-.49*r)
                w=rng.uniform(.0031,.0062)
                delta=rng.uniform(-.9,.9);V=[];F=[]
                for k,t in enumerate((0.,.34,.68,.88)):
                    a=phase+t*delta
                    length=lean*h*t**1.63
                    u=x+cos(a)*length;v=y+sin(a)*length;z=h*(t-.15*t**2)
                    b=w*(1.-t*.74)
                    V.extend([(u+sin(a)*b,v-cos(a)*b,z),(u+.416*b*cos(a),v+.416*b*sin(a),z+.36*b),
                        (u-sin(a)*b,v+cos(a)*b,z)])
                    if k:
                        n=3*(k-1);F.extend([(n,n+1,n+4,n+3),(n+1,n+2,n+5,n+4)])
                z=h*(.816+rng.uniform(-.043,.19))
                V.append((x+h*lean*cos(phase+delta),y+h*lean*sin(phase+delta),z))
                F.extend([(9,10,12),(10,11,12)])
                mat=rng.choices(['polSprout','polFescue','polWinter','polDeep','polMoss'],[29,38,4,19,26])[0]
                reach[name]=max(reach[name],max(hypot(vx,vy)for vx,vy,vz in V))
                g.mesh('Folded blade',V,F,mat)
            if i%3==2:
                for q in range(3):
                    a=2.39996*q
                    tip=(.084*cos(a),.084*sin(a),.29+.044*q)
                    g.beam('Bent stem',(.021*cos(a),.021*sin(a),0),tip,.00092,'polSprout',4)
                    for j in range(13):
                        b=2.39*j
                        p=(tip[0]+.0034*cos(b),tip[1]+.0034*sin(b),tip[2]-.072+.0058*j)
                        end=add(p,(cos(b),sin(b)),.008)+(.018+p[2],)
                        g.beam('Seed panicle',p,end,.00181,'polCulm',4,.00061)
    return bank,reach
def meadow():
    g.group(PREFIX+'05 • Raised bed and retained sapling')
    soil=orient(Polygon(BED).buffer(-.056,join_style=2),sign=1)
    # The old lawn survives below this build-up. Hide its top with real soil
    # and move the existing random blades vertically, preserving the seed.
    g.prism('Lawn build-up',list(soil.exterior.coords)[:-1],.079,.404,'polMulch')
    g.prism('Turf',list(soil.exterior.coords)[:-1],.403,.413,'polMoss')
    styles,reach=tufts()
    room=soil.buffer(-.295,join_style=2)
    # The swept footprint of a blade stays behind the seat back, including
    # the less regular returned parts at either end of the raised planter.
    inner=Polygon(BED).buffer(-.194,join_style=2)
    for i,w in ((0,.25),(1,.378),(5,.378)):
        inner=inner.difference(LineString([BED[i],BED[(i+1)%6]]).buffer(w))
    rings=inner.boundary

    rng=Random(34212);x,y,X,Y=room.bounds
    n=round(room.area*20.6);METRICS['clumps']=n
    count=0
    for _ in range(6*n):
        if count==n:break
        u,v=rng.uniform(x,X),rng.uniform(y,Y)
        spot=Point(u,v)
        if not room.contains(spot)or not inner.contains(spot):continue
        sapling=hypot(u+21.742,v+8.731)
        if sapling<.261:continue
        space=min(sapling-.147,spot.distance(rings))
        if space<.096:continue
        z=.957+.153*sin(2.388*v+3.1*u)+rng.uniform(-.134,.244)
        style=rng.choice(styles);angle=rng.random()*tau
        u0,v0=rng.uniform(.866,1.134),rng.uniform(.884,1.172)
        f=min(1.,space/reach[style]/max(u0,v0))
        g.instance(style,(u,v,.4113),angle,(f*u0,f*v0,z))
        count+=1
    assert count==n
    # Around the first centimetres of the existing trunk, a rough mulch patch.
    cx,cy=-21.742,-8.731
    g.cyl('Sapling mulch',(cx,cy,.4146),.313,.0058,'polMulch',29)
    for i in range(87):
        a=i*2.39996;r=rng.uniform(.112,.297)
        q=(cx+r*cos(a),cy+r*sin(a),.418+rng.uniform(-.0021,.0019))
        g.box('Bark chip',q,(rng.uniform(.013,.048),rng.uniform(.007,.022),rng.uniform(.0021,.0086)),
              rng.choice(['polElder','polGravel','polMulch','polCulm']),a+rng.uniform(-.6,.6))
    # Low inspection cap: a small pale square is visible across the hotel row.
    a=structure()[0]
    p=a.at(4.798,.723,.513)
    g.box('Lawn cap',p,(.144,.138,.206),'polPale',a.angle,.005)
    g.box('Cap shadow',(*p[:2],.608),(.149,.143,.006),'polFelt',a.angle)
    g.box('Upper casing',(*p[:2],.622),(.158,.151,.022),'polLintel',a.angle,.003)
def views():
    far,link,near=structure()
    for number,name,frame,eye,target,lens in [
        (1930,'Lawn wall • the two banks',near,(2.513,-1.716,1.403),(-.565,1.674,.292),24),
        (1931,'Earthen cassette • black honeycomb',near,(1.148,-1.17,.513),(.724,.04,.359),40),
        (1932,'Reed sleeves • alternate units',far,(1.716,-1.081,.584),(1.156,.024,.346),46),
        (1933,'Low seating • north of the portico',Bay(*BED[:2]),(-1.506,2.207,1.155),(3.441,-.103,.563),35),
        (1934,'Morning grass • the long return',far,(-2.701,-2.28,1.233),(3.486,.824,.529),38)]:
        camera(number,name,frame.at(*eye),frame.at(*target),lens)

def build():
    mainbank();seats();meadow();views()

def apply_materials():
    # The pale aggregate gets three scales of relief. Coordinates use the
    # shared scene origin to keep the cast end and rolled arris continuous.
    import bpy
    for name in PALETTE:
        m=bpy.data.materials.get(name)
        if not m or not m.use_nodes:continue
        t=m.node_tree;bs=next((q for q in t.nodes if q.type=='BSDF_PRINCIPLED'),None)
        if bs is None:continue
        metal=name in ('polPlate','polMesh','polLiner','polSpindle','polHex','polBrass','polDrain','polGauge','polRim','polWashed')
        if metal:
            bs.inputs['Metallic'].default_value=.75 if name in ('polSpindle','polGauge','polBrass')else .46
            bs.inputs['Roughness'].default_value=.29 if name in ('polSpindle','polBrass')else .43
        if name not in ('polIvory','polPale','polLintel','polSand','polRim','polMesh','polWashed','polReed','polFescue','polMoss','polSprout','polDeep','polWinter'):continue
        if t.nodes.get('Habitat • world'):continue
        def node(kind,x,y,tag):
            u=t.nodes.new(kind);u.location=x,y;u.name='Habitat • '+tag;u.label=tag;return u
        def wire(src,dst):t.links.new(src,dst)
        pos=node('ShaderNodeNewGeometry',-1490,135,'world').outputs['Position']
        def noise(source,scale,x,y,label):
            n=node('ShaderNodeTexNoise',x,y,label);n.inputs['Scale'].default_value=scale
            n.inputs['Detail'].default_value=3.75;n.inputs['Roughness'].default_value=.66
            wire(source,n.inputs['Vector']);return n.outputs[0]
        stone=name in ('polIvory','polPale','polLintel')
        plant=name in ('polFescue','polSprout','polMoss','polDeep','polWinter')
        if stone:
            streak=node('ShaderNodeVectorMath',-1270,365,'Vertical weather');streak.operation='MULTIPLY'
            streak.inputs[1].default_value=(9.3,9.3,.827);wire(pos,streak.inputs[0])
            wash=noise(streak.outputs[0],2.1,-1030,490,'Water tracks')
        else:wash=noise(pos,4.7 if plant else 37,-1030,490,'Mottle')
        grain=noise(pos,282 if stone else 640,-1010,21,'Aggregate')if not plant else None
        colour=bs.inputs['Base Color'];previous=colour.links[0].from_socket if colour.links else None
        shade=node('ShaderNodeMixRGB',-701,416,'Subtle tint');shade.blend_type='MULTIPLY'
        shade.inputs[0].default_value=.246 if not plant else .48
        if previous:wire(previous,shade.inputs[1])
        else:shade.inputs[1].default_value=colour.default_value
        wire(wash,shade.inputs[2]);base=shade.outputs[0]
        if stone:
            # Cast mortar has sparse, sharp pinpricks in a much softer matrix.
            pits=node('ShaderNodeMapRange',-789,81,'Pale aggregate')
            for i,k in enumerate((.371,.471,.47,1.)):pits.inputs[i+1].default_value=k
            pits.clamp=True;wire(grain,pits.inputs[0])
            dotcolour=node('ShaderNodeMixRGB',-475,61,'Pores')
            dotcolour.blend_type='MULTIPLY';dotcolour.inputs[0].default_value=.42
            wire(base,dotcolour.inputs[1]);wire(pits.outputs[0],dotcolour.inputs[2]);base=dotcolour.outputs[0]
            z=node('ShaderNodeSeparateXYZ',-1231,-246,'Ground contact');wire(pos,z.inputs[0])
            scale=node('ShaderNodeMapRange',-998,-267,'Capillary darkening')
            for i,k in enumerate([.0,.171,.462,1.]):scale.inputs[i+1].default_value=k
            scale.clamp=True;wire(z.outputs['Z'],scale.inputs[0])
            foot=node('ShaderNodeMixRGB',-445,287,'Darker plinth')
            foot.blend_type='MULTIPLY';foot.inputs[0].default_value=.66
            wire(base,foot.inputs[1]);wire(scale.outputs[0],foot.inputs[2]);base=foot.outputs[0]
        wire(base,colour)
        if not plant:
            bump=node('ShaderNodeBump',-379,-69,'Fine cast texture')
            bump.inputs['Strength'].default_value=.214 if stone else .093
            bump.inputs['Distance'].default_value=.00075 if stone else .00036
            wire(grain,bump.inputs['Height']);normal=bs.inputs['Normal']
            if normal.links:wire(normal.links[0].from_socket,bump.inputs['Normal'])
            wire(bump.outputs[0],normal)
        bs.inputs['Roughness'].default_value=.68 if stone else (.59 if plant else .46)
