"""Movable recital scene in the Bloomsbury Theatre.
The venue's Rev K guide says a piano must be hired for the main stage.
Nominal dimensions based on a 275 cm concert grand. This is a study of an
instrument and lighting state, not a product or a record of a production.
All construction in instrument metres. See research/Recital.md.
"""
from math import *
import geo, campus_api as api
from geo import mesh, beam, cyl, prism, sphere, group, box
from wings import Face
from random import Random
PREFIX='130 Bloomsbury Theatre / '
G=PREFIX+'29 Stage / Concert grand / '
LX=PREFIX+'30 Stage / Light and drapes / '
PALETTE=dict(pianoforte='17171a',pianoBezel='242429',pianoProp='2c2521',pianoMatte='202024',
    pianoLiner='895b34',pianoCedar='c2a170',pianoBridge='ab7047',pianoGold='dea655',pianoBronze='ba8748',
    pianoPin='aaafb6',pianoWire='ede3d4',pianoBass='eab77b',pianoLace='710a22',pianoFelt='b6213b',
    pianoKey='fffaf1',pianoBlack='111114',pianoBench='302227',pianoThread='524342',pianoTyre='201b21',
    rigBody='252329',rigGel='60727a',rigScrew='858080',rigChoke='0e0e11',rigWarm='ffe5c3',rigCool='cfe6ff',
    rigBlack='211e26',rigVelour='502738',rigSilk='c6b9be',rigTape='aaa18c',rigGold='c9904a',rigWing='161720',
    rigDeck='363139',rigScuff='514b50',rigWine='9c2e45')
# Measurements of the layout in our assembly, not in the hired venue.
CENTRE=-2.018
DECK=3.187
ANCHOR=(-2.476,76.424,-1.302)
def cubic(a,b,c,d,n=18):
    return [tuple((1-t)**3*p+3*t*(1-t)**2*q+3*t*t*(1-t)*r+t**3*s for p,q,r,s in zip(a,b,c,d))
            for t in (k/n for k in range(1,n+1))]
def outline(edge=.146):
    # The case outline, clockwise in u,t, anticlockwise once transformed.
    q=[(-.8,edge),(.8,edge),(.8,-.527)]
    for b,c,d in [
        ((.8,-1.146),(.313,-1.197),(.211,-1.518)),
        ((.109,-1.839),(.197,-2.33),(-.201,-2.358)),
        ((-.601,-2.386),(-.8,-2.215),(-.8,-1.976))]:
        q+=cubic(q[-1],b,c,d)
    return q
def inside(path,metres):
    q=[]
    for a,p,b in zip(path[-1:]+path[:-1],path,path[1:]+path[:1]):
        def normal(x,y):
            u,v=y[0]-x[0],y[1]-x[1]
            r=hypot(u,v)
            return v/r,-u/r
        f=normal(a,p);g=normal(p,b)
        s=metres/(1.+f[0]*g[0]+f[1]*g[1])
        q.append(tuple(z+s*(u+v)for z,u,v in zip(p,f,g)))
    return q
def rim(f,path,a,b,za,zb,m,name,smooth=False):
    poly=inside(path,a) if a else path
    inner=inside(path,b)
    vs=[f.p(x,t,z)for ring,z in [(poly,za),(poly,zb),(inner,zb),(inner,za)]for x,t in ring]
    n=len(poly);faces=[]
    for band in range(4):
        j=band*n;k=(band+1)%4*n
        for i in range(n):
            p=(i+1)%n
            faces.append((j+i,j+p,k+p,k+i))
    mesh(name,vs,faces,m,smooth)
def case(f,z):
    group(G+'01 Bent rim and soundboard')
    q=outline()
    def plate(v,h,t,m,n,b=.0):prism(n,[f.p(x,y,0)[:2]for x,y in v],z+h,z+t,m,b)
    plate(q,.631,.721,'pianoforte','Underbelly',.0065)
    plate(inside(q,.023),.721,.813,'pianoCedar','Crowned spruce soundboard')
    rim(f,q,0,.045,z+.716,z+.976,'pianoforte','Bent outer rim')
    rim(f,q,.045,.068,z+.756,z+.946,'pianoLiner','Figured inner rim')
    rim(f,q,.005,.032,z+.975,z+.982,'pianoBezel','Top bevel')
    rim(f,q,-.001,.009,z+.667,z+.672,'pianoBezel','Under rail')
    rim(f,q,.068,.116,z+.808,z+.857,'pianoGold','Plate casting')
    rim(f,q,.107,.116,z+.853,z+.862,'pianoBronze','Lip to casting')
    # Soundboard ribs under the lip. Staying inside the actual bent waist
    # also keeps wire ends from crossing the curved treble cheek.
    for d in [.17,.53,.894,1.128,1.476,1.819]:
        f.b({1.128:-.102,1.476:-.252,1.819:-.294}.get(d,0.),-d,z+.618,
            1.34 if d<1.1 else 1.013 if d<1.4 else .693,.081,.066,'pianoProp','Undercase brace',.004)
    group(G+'02 Fallboard')
    f.b(0,.006,z+.737,1.499,.254,.117,'pianoforte','Keyframe')
    f.b(0,.23,z+.656,1.584,.31,.073,'pianoforte','Keybed',.005)
    f.b(0,.381,z+.701,1.57,.018,.024,'pianoBezel','Slip',.003)
    f.b(0,.322,z+.694,1.275,.037,.005,'pianoFelt','Front rail cloth')
    for s in (-1,1):
        f.b(s*.709,.266,z+.719,.166,.224,.113,'pianoforte','Cheek block',.006)
        # Profile on the side of the case at the keyboard.
        side=f.offset(s*.771,0.,pi*.5)
        side.poly([(-u,z+h)for u,h in [(.125,.642),(.384,.642),(.384,.733),(.367,.789),
            (.264,.82),(.213,.847),(.188,.914),(.139,.973),(.121,.973)]],-.025,.025,'pianoforte','Stepped arm')
    f.b(0,.154,z+.886,1.518,.021,.187,'pianoforte','Open fallboard',.006)
    for dz,m in [(.976,'pianoBezel'),(.786,'pianoLace'),(.775,'pianoFelt')]:
        f.b(0,.165,z+dz,1.398,.009,.01,m,'Front rail')
    # A small brass lock and escutcheon, no maker's mark.
    f.b(0,.168,z+.948,.052,.006,.019,'pianoGold','Lock',.002)
    f.rod((0,.171,z+.948),(0,.174,z+.948),.004,'pianoforte',12)
def keyboard(f,z,split=False):
    group(G+'03 Keyboard')
    dx=.02385
    u0=-25.5*dx
    whites=sorted(n for n in range(21,109) if n%12 in (0,2,4,5,7,9,11))
    def center(mid):
        # Bias the paired and grouped sharps toward an even width of rear keys.
        return u0+dx*(whites.index(mid-1)+.5)+{1:-.0022,3:.0022,6:-.0028,8:0.,10:.0027}[mid%12]
    for i,n in enumerate(whites):
        if split:group(G+'03 Keyboard / Key %03d'%n)
        u=u0+i*dx
        a,b=u-dx*.483,u+dx*.483
        A=center(n-1)+.0077 if n>21 and n-1 not in whites else a
        B=center(n+1)-.0077 if n<108 and n+1 not in whites else b
        assert B-A>.003
        q=[(a,.369),(b,.369),(b,.283)]
        if B<b:q.append((B,.283))
        q+=[(B,.168),(A,.168)]
        if A>a:q.extend([(A,.283),(a,.283)])
        prism('Natural',[f.p(x,y,0)[:2]for x,y in q],z+.707,z+.7504,'pianoKey',.00076)
        f.b(u,.369,z+.7478,.02329,.004,.0052,'pianoKey','Key top',.0007)
    for n in sorted(set(range(21,109))-set(whites)):
        if split:group(G+'03 Keyboard / Key %03d'%n)
        u=center(n)
        vs=[f.p(u+x*w,t,z+h)for h,w,l in [(.709,.0073,.28),(.756,.0073,.28),(.765,.0061,.274)]
           for x,t in [(-1,l),(1,l),(1,.17),(-1,.17)]]
        faces=geo.ends(4)
        mesh('Accidental',vs,[faces[0],tuple(range(8,12))]+[tuple(k+j for k in v)for j in (0,4)for v in faces[2:]],'pianoBlack',False,.00081)
    return 52,36


def scale_plan():
    # 88 notes. One wound bass, bichord bass and triple treble courses.
    # The split positions are a plausible scale, not a manufacturer's drawing.
    num=0
    for i in range(88):
        x=-.624+i*(1.248/87)
        bass=i<27
        n=1 if i<9 else 2 if bass else 3
        for k in range(n):
            dx=(k-(n-1)*.5)*(.0046 if bass else .00395)
            p=(x+dx,.014-(num%4)*.024,.916 if bass else .879)
            if bass:
                t=i/26
                b=(-.501+.438*t+dx*.87,-2.112+.394*t,.895)
            else:
                t=(i-27)/60
                b=(-.562+1.132*t+dx*.946,-1.884+1.588*t**1.162,.858)
            yield i,k,p,b,bass
            num+=1

def strings(f,z):
    group(G+'04 Duplex frame and scale')
    def wire(a,b,r,c,n=6):
        f.rod((a[0],a[1],z+a[2]),(b[0],b[1],z+b[2]),r,c,n)
    def rail(a,b,w,h,c):
        dx=b[0]-a[0];dy=b[1]-a[1]
        p=f.p((a[0]+b[0])*.5,(a[1]+b[1])*.5,z+a[2])
        box('Bridge',p,(hypot(dx,dy)+.004,w,h),c,f.a-atan2(dy,dx),.0013)
    f.b(0,-.046,z+.851,1.327,.244,.074,'pianoGold','Pin block surround',.013)
    for s in (-1,1):f.b(s*.651,-.043,z+.908,.034,.263,.081,'pianoBronze','Casting boss',.007)
    for t in (-.115,-.152):
        f.b(-.432,t,z+.912,.441,.008,.006,'pianoLace','Bass string cloth')
        f.b(.231,t,z+.877,.803,.008,.006,'pianoLace','Treble string cloth')
    prev=None
    for i,k,p,b,bass in scale_plan():
        x,y,h=p
        if k==0:
            if prev and i!=27:
                # Dark capping on two separate bent maple bridges.
                H=b[2]-.026
                rail((*prev[:2],H),(*b[:2],H),.035,.049,'pianoBridge')
                rail((*prev[:2],H+.024),(*b[:2],H+.024),.032,.004,'pianoProp')
            prev=b
        wire(p,b,.00104 if bass else .000571,'pianoBass'if bass else'pianoWire',5)
        cyl('Tuning pin',f.p(x,y,z+h+.0032),.00336,.0225,'pianoPin',7)
        cyl('Coil',f.p(x,y,z+h-.0037),.00467,.0079,'pianoBass'if bass else'pianoWire',7)
        cyl('Bridge pin',f.p(b[0],b[1],z+b[2]+.001),.00169,.011,'pianoGold',6)
        if i<66 and not k:
            dx=b[0]-x;dy=b[1]-y;g=(-.24-.077*sin(i/24)-y)/dy
            mid=f.p(x+g*dx+.0026,y+g*dy,z+h+g*(b[2]-h)+.0084)
            rot=f.a-atan2(dx,-dy)
            box('Damper felt',mid,(.01,.073,.012),'pianoLace',rot)
            box('Damper',(mid[0],mid[1],mid[2]+.009),(.0128,.079,.015),'pianoBlack',rot,.0025)
    for i,(p,q)in enumerate([
        ((-.664,-.082,.947),(-.609,-2.067,.944)),
        ((-.234,-.106,.948),(.036,-1.721,.945)),
        ((.131,-.107,.918),(.251,-1.262,.907)),
        ((.417,-.102,.914),(.517,-.961,.902)),
        ((.62,-.092,.921),(.67,-.687,.915))]):
        wire(p,q,.017,'pianoGold',14)
        for k in (p,q):
            a=f.p(k[0],k[1],z+k[2])
            cyl('Casting cup',a,.036,.043,'pianoGold',16)
            cyl('Tension bolt',(a[0],a[1],a[2]+.023),.011,.006,'pianoPin',8)
    f.b(.004,.081,z+.938,1.418,.091,.041,'pianoMatte','Music shelf',.006)
    for dx in (-.307,.307):
        f.rod((dx,.108,z+.957),(dx,-.029,z+1.132),.0088,'pianoBezel',10)
        f.rod((dx,.048,z+.957),(dx,.027,z+1.005),.0098,'pianoBronze',10)
        f.rod((dx-.013,-.029,z+1.132),(dx+.013,-.029,z+1.132),.0105,'pianoGold',12)
    # Music desk, canted towards the player at its foot, attached at both pins.
    # In the Face basis +d points towards the player. The local Y axis is -d.
    box('Music desk',f.p(0,-.016,z+1.09),(.645,.013,.169),'pianoMatte',
        (-radians(17.),0.,f.a),.0045)
    f.b(0,.061,z+1.008,.681,.147,.017,'pianoforte','Music ledge',.003)
    f.b(0,.027,z+1.016,.661,.033,.003,'pianoLace','Music desk felt')
    for dx in (-.26,.263):f.b(dx,.115,z+1.020,.056,.018,.008,'pianoGold','Music clip',.002)
def top(f,z):
    group(G+'05 Lid, hinges and prop')
    theta=radians(36.8)
    hinge=-.786
    def L(x,d,b=0):
        return f.p(hinge+(x-hinge)*cos(theta)-b*sin(theta),d,z+.987+(x-hinge)*sin(theta)+b*cos(theta))
    def part(path,h,t,m,n):
        vs=[L(x,y,q)for q in (h,t)for x,y in path]
        mesh(n,vs,geo.ends(len(path)),m,False,.0027)
    path=outline(-.155)
    part(path,0,.04,'pianoMatte','Lid top')
    part(inside(path,.008),-.004,.0002,'pianoforte','Polished lid veneer')
    part([(-.795,-.153),(.795,-.153),(.795,-.474),(-.795,-.474)],.041,.075,'pianoMatte','Folded front lid')
    for i in range(3):
        d=-.351-i*.728
        beam('Lid hinge',L(hinge,d+.06),L(hinge,d-.06),.0087,'pianoGold',10)
        f.b(-.798,d,z+.971,.006,.112,.037,'pianoBronze','Hinge plate')
        for s in (-1,1):
            beam('Pin',f.p(-.796,d+s*.042,z+.964),f.p(-.804,d+s*.042,z+.964),.0037,'pianoPin',8)
    for i in range(8):
        u=-.757+i*.202
        beam('Fold hinge',L(u,-.154,.033),L(u+.103,-.154,.033),.007,'pianoBronze',9)
    for a,b in zip(path,path[1:]+path[:1]):
        beam('Lid bead',L(*a,.012),L(*b,.012),.0068,'pianoBezel',6)
    try_at=L(.626,-.639,-.011)
    beam('Concert prop',f.p(.715,-.553,z+.914),try_at,.0241,'pianoProp',12,.0173)
    beam('Socket',try_at,L(.626,-.639,-.001),.037,'pianoGold',16)
    for i in range(2):
        f.rod((.703,-.561,z+.915),(.534+i*.061,-.918,z+.916),.013,'pianoMatte',8)
    f.b(.715,-.563,z+.921,.049,.073,.062,'pianoGold','Prop shoe',.004)


def grounded(f,z):
    group(G+'06 Legs and bronze casters')
    for j,(x,y)in enumerate([(-.673,.148),(.673,.148),(-.398,-2.016)]):
        p=f.offset(x,y,(.476,-.221,.739)[j])
        f.b(x,y,z+.602,.166,.171,.092,'pianoforte','Knee',.008)
        f.b(x,y,z+.548,.153,.161,.023,'pianoBezel','Moulded step',.003)
        f.b(x,y,z+.533,.142,.149,.007,'pianoBronze','Joint')
        f.b(x,y,z+.158,.092,.103,.033,'pianoGold','Foot',.003)
        # Square section taper with fine moulding, instead of a round spindle.
        vs=[f.p(x+s*u,y+t*v,z+h)for u,v,h in [(.043,.047,.165),(.068,.071,.539)]
            for s,t in [(-1,1),(1,1),(1,-1),(-1,-1)]]
        mesh('Ebony taper',vs,geo.ends(4),'pianoforte',False,.003)
        cyl('Socket',p.p(0,0,z+.123),.051,.041,'pianoGold',16)
        for s in (-1,1):
            a=p.p(s*.035,.008,z+.051)
            p.rod((s*.047,.008,z+.051),(s*.022,.008,z+.051),.051,'pianoTyre',21)
            p.rod((s*.05,.008,z+.051),(s*.02,.008,z+.051),.041,'pianoBronze',18)
            p.rod((s*.052,.008,z+.051),(s*.019,.008,z+.051),.025,'pianoGold',18)
        p.rod((-.056,.008,z+.051),(.056,.008,z+.051),.008,'pianoPin',11)
        p.b(0,.006,z+.086,.034,.047,.076,'pianoGold','Bronze fork',.012)
    group(G+'07 Pedal lyre')
    f.b(0,.055,z+.615,.361,.124,.047,'pianoforte','Pedal head',.006)
    f.b(0,.084,z+.119,.296,.132,.095,'pianoforte','Pedal trapwork',.008)
    for s in (-1,1):
        u=.118*s
        f.rod((u,.079,z+.163),(u,.062,z+.602),.016,'pianoforte',10,.023)
        f.rod((u,.072,z+.145),(u*2.93,-.608,z+.644),.0082,'pianoGold',9)
        f.b(u,.077,z+.189,.058,.066,.042,'pianoBezel','Lyre bracket',.005)
    for x in (-.069,0.,.069):
        f.rod((x,.078,z+.135),(x,.078,z+.592),.0041,'pianoPin',7)
        f.b(x,.15,z+.109,.049,.009,.052,'pianoBlack','Slot',.006)
        f.rod((x,.142,z+.105),(x,.249,z+.081),.0112,'pianoGold',9)
        box('Pedal',f.p(x,.268,z+.081),(.036,.098,.014),'pianoGold',(.056,0.,f.a),.0045)
    group(G+'08 Bench')
    f.b(0,.886,z+.412,.704,.331,.071,'pianoforte','Adjustable seat',.011)
    for s in (-1,1):
        f.rod((s*.342,.889,z+.412),(s*.396,.889,z+.412),.037,'pianoBezel',20)
        f.rod((s*.387,.889,z+.412),(s*.39,.889,z+.412),.022,'pianoGold',16)
        for t in (-1,1):
            x=.302*s;y=.886+.119*t
            f.b(x,y,z+.204,.055,.057,.389,'pianoforte','Bench leg',.006)
            f.b(x,y,z+.012,.06,.06,.024,'pianoTyre','Rubber foot',.004)
            f.b(x,y,z+.349,.064,.067,.017,'pianoBezel','Collar',.002)
    # A continuous, tucked leather top with recessed buttons and seat piping.
    nx,ny=44,23
    def cushion(i,j):
        u=i/nx*2-1;v=j/ny*2-1
        x=.362*u*(1-.032*v**8);t=.176*v*(1-.068*u**8)
        quilt=cos(4*pi*u)*cos(2*pi*v)
        h=.515-.038*(1.-(1-u**6)*(1-v**6))-.014*max(0.,quilt)**3
        return x,t+.886,h
    vs=[f.p(x,y,z+h)for j in range(ny+1)for i in range(nx+1)for x,y,h in [cushion(i,j)]]
    fs=[(k,k+nx+1,k+nx+2,k+1)for j in range(ny)for i in range(nx)for k in [i+j*(nx+1)]]
    out=[*range(nx)]+[nx+j*(nx+1) for j in range(ny)]+[ny*(nx+1)+i for i in range(nx,0,-1)]+[j*(nx+1)for j in range(ny,0,-1)]
    base=len(vs)
    vs.extend((vs[k][0],vs[k][1],z+.439)for k in out)
    for k,a in enumerate(out):
        b=out[(k+1)%len(out)]
        fs.append((a,b,base+(k+1)%len(out),base+k))
        if not k%2:
            c=out[(k+2)%len(out)]
            beam('Piping',vs[a],vs[c],.0021,'pianoThread',5)
    fs.append(tuple(range(base,base+len(out))))
    mesh('Tufted leather',vs,fs,'pianoBench',True)
    for j in range(-1,2):
        for i in range(-3,4):
            if (i+j)%2:continue
            x,y,h=cushion(nx*(i+4)/8,ny*(j+2)/4)
            cyl('Button',f.p(x,y,z+h+.0011),.0081,.0036,'pianoThread',10)
def piano(f,z,split=False):
    case(f,z)
    keyboard(f,z,split)
    strings(f,z)
    top(f,z)
    grounded(f,z)
    group(PREFIX+'28 Stage / Apron marks')


def views(f,z):
    for k,title,eye,q,lens,stop in [
        (2050,'A hired grand', (2.868,2.965,1.68),(-.158,-.249,.764),29.71,5.3),
        (2051,'From the pianist’s seat',(-.49,1.236,1.154),(.039,.032,.789),31.1,7.1),
        (2052,'Overlapping strings',(1.463,-1.085,1.591),(-.122,-1.252,.865),43.8,7.97),
        (2053,'Brass and ebony',(1.317,.61,.351),(.077,.115,.276),51.2,5.64),
        (2054,'The wing',(-1.753,-3.824,1.681),(-.054,-.851,.687),22.34,6.7),
        (2055,'Law of the octave',(.627,.666,.805),(.334,.258,.758),59.89,8.79),
        (2056,'Piano from house right',(4.169,-1.142,1.365),(-.024,-.642,.931),31.53,5.13)]:
        def world(p):return f.p(p[0],p[1],z+p[2])
        api.camera(k,title,world(eye),world(q),lens)
        api.CAMERAS[k].update(focus=dist(eye,q),aperture=stop)


def cloth(title,f,z,w,h,depth,gathers,material,seed,wave=0.):
    """Sewn widths. Rustle increases toward the free hem."""
    rnd=Random(seed)
    f0,f1,f2=[rnd.random()*tau for _ in range(3)]
    nx=gathers*9;ny=12
    def pt(i,j):
        u=i/nx;v=j/ny
        x=(u-.5)*w;g=2*pi*gathers*u+.45*sin(tau*u*3+f0)+.113*sin(tau*u*7+f1)
        r=(1-v)**2
        drift=sin(13*u+f1+v*.34)
        g+=r*(.492*drift+.149*sin(4*g-.547*v))
        x+=min(1.,min(i,nx-i)/4.)*depth*r*(.152*sin(g)+.28*drift)
        t=depth*(.84*sin(g)+.212*sin(2*g+f2)+.2*sin(5.1*u+v))*(1.16-.28*v)
        dz=.0081*(.57*cos(2*g)+.43*sin(4.53*u+f0))*(1-v)**4
        dz+=.0017*r*sin(tau*7*u)
        if wave:t+=wave*drift*sin(pi*v)
        return f.p(x,t,z+h*v+dz)
    vs=[pt(i,j) for j in range(ny+1)for i in range(nx+1)]
    fs=[(q,q+1,q+nx+2,q+nx+1)for j in range(ny)for i in range(nx)for q in [j*(nx+1)+i]]
    mesh(title,vs,fs,material,True)
    for j in (0,ny):
        for i in range(nx):beam('Rolled hem',pt(i,j),pt(i+1,j),.0057,'rigBlack',5)
    for i in (0,nx):
        for j in range(ny):beam('Selvedge',pt(i,j),pt(i,j+1),.007,'rigBlack',6)

def soft_goods(x,z):
    group(LX+'01 Black wool and tabs')
    # Four pairs of 2.4 m by 7.2 m legs, angled so that from the house
    # there is no clear sightline up the wings. Tops behind the borders.
    for j,d in enumerate((76.532,78.644,80.614,82.687)):
        for s in (-1,1):
            u=5.426+.264*j
            # Unlit backing to the first pair keeps the contour softboxes
            # off the rearmost folds visible from the centre of the house.
            if j==0:
                Face(x+s*u,d,s*.139).b(0,-.162,z+3.598,2.376,.014,7.184,'rigBlack','Leg lining')
            cloth('Wool leg',Face(x+s*u,d,s*.139),z+.016,2.40,7.2,.086,8,
                  'rigBlack' if j%2 else 'rigWing',j*13+29+s,.021)
            beam('Batten',(x+s*u-1.201,d,z+7.219),(x+s*u+1.201,d,z+7.219),.023,'rigBody',10)
    for s in (-1,1):
        cloth('Gathered tabs',Face(x+s*4.443,75.994),z+.036,.695,7.4,.125,4,'rigVelour',36+s,.043)
    cloth('House border',Face(x,75.853),z+6.965,12.,3.,.123,39,'rigWing',6891)
    group(LX+'02 Upstage')
    cloth('Black',Face(x,84.174),z+.018,11.,8.,.148,34,'rigBlack',827,.074)
    for s in (-1,1):
        cloth('Side masking',Face(x+s*6.78,79.939,-s*pi/2),z+.043,8.2,7.3,.066,27,'rigWing',331+s)
def surround(x,z):
    group(LX+'03 Apron')
    # The curved lip is modelled in pit_shell.structure().
    box('Stage seam',(x,75.385,z+.002),(9.108,.006,.004),'rigChoke')
    for s in (-1,1):
        f=Face(x+s*5.531,75.29,-s*.129)
        for j in range(35):
            u=(j-17)*.0535
            f.b(u,.145,6.492,.007,.004,7.87,'weNearBlack','Panel joint')
            if j%2==1:f.b(u+.021,.166,6.492,.025,.037,7.877,'weWalnut','Sapwood fin',.002)
        for dz in (.049,.169):
            f.b(0,.178,z+dz,1.88,.033,.02 if dz>.05 else .11,'rigBody','Toe plate')
        # Cheeks, black wool, grille backing and angled brackets of the flown PA.
        for j in range(5):
            xx=x+s*7.29
            for k in (-1,1):
                box('Cabinet cleat',(xx+k*.34,74.886,9.809-j*.346),(.038,.232,.255),'rigBody',(.09*j,0,0))
            for k in range(13):
                box('Grille return',(xx,74.735,9.8-j*.348+k*.017-.102),(.607,.009,.009),'rigChoke')
        beam('Speaker return',(x+s*7.29,75.039,9.951),(x+s*7.29,75.039,11.132),.016,'rigBody',9)
        # Three low-profile side lamps behind the cheek.
        for y in (77.487,80.012,82.278):
            q=Face(x+6.11*s,y,-s*pi/2)
            q.b(0,0,z+.106,.566,.378,.176,'rigBody','Floor strip')
            for j in range(3):q.b(.181*(j-1),0,z+.199,.162,.28,.026,'rigGel','Cyc lens')
    group(LX+'04 Floor')
    rnd=Random(158678)
    # Trolley turns and small toe scuffs in the glazed black surface.
    for i in range(197):
        t=rnd.uniform(-5.03,5.03);d=rnd.uniform(72.966,82.35)
        if (rnd.random()>.21 and abs(t)<1.5) or d<72.827+20.-sqrt(400.-t*t)+.15:continue
        a=rnd.uniform(-pi,pi)
        box('Shallow scuff',(x+t,d,z+.00169),(.043*rnd.uniform(.294,2.17),rnd.uniform(.0013,.0051),.0005),
            'rigScuff',a)

def sub(a,b):return tuple(i-j for i,j in zip(a,b))
def unit(v):
    d=hypot(*v)
    return tuple(c/d for c in v)
def cross(a,b):
    u,v,w=a;x,y,z=b
    return v*z-w*y,w*x-u*z,u*y-v*x
def lantern(x,y,z,target,m,j):
    p=(x,y,z-.371)
    forward=unit(sub(target,p));u=unit(cross((0.,0.,1.),forward)) if abs(forward[2])<.999 else (1.,0.,0.)
    v=cross(forward,u)
    def P(a,b,d):return tuple(i+r*a+s*b+q*d for i,r,s,q in zip(p,u,v,forward))
    def pipe(a,b,r,m,n=12,r2=None):beam('Barrel',P(0,0,a),P(0,0,b),r,m,n,r2)
    beam('Clamp',(x,y,z+.049),(x,y,z-.114),.024,'rigBody',9)
    for s in (-1,1):
        stop=P(s*.175,0,0)
        beam('Yoke',(x,y,z-.095),stop,.016,'rigBody',7)
        beam('Swivel',stop,P(s*.131,0,0),.029,'rigScrew',9)
        beam('Hand grip',P(s*.173,-.049,0),P(s*.173,.039,0),.018,'rigBody',7)
    pipe(-.216,.061,.137,'rigChoke',15,.161)
    for i in (0,1,2):pipe(-.161+i*.073,-.132+i*.073,.157,'rigBody',14)
    pipe(.046,.204,.166,'rigBody',14,.124)
    pipe(.193,.218,.149,'rigChoke',16)
    pipe(.216,.224,.125,m,18,.122)
    pipe(.224,.232,.097,m,18,.089)
    for k in range(4):
        # Separate leaves, splayed around the aperture.
        a=k*pi/2;ca=cos(a);sa=sin(a)
        def pos(r,w,t):return P(r*ca-w*sa,r*sa+w*ca,t)
        reach=.174 if k%2==0 else .166
        base=[pos(.135,-.104,.202),pos(.135,.104,.202),pos(.135+reach,.082,.298),pos(.135+reach,-.082,.298)]
        mesh('Barn doors',base,[(0,1,2,3)],'rigChoke')
        beam('Hinge',base[0],base[1],.006,'rigScrew',6)
    return P(0.,0.,.271)


# Address, stage target relative to X and deck, beam watts, full angle,
# edge blend and colour. A warm pool, side, silver return and a quiet rear.
CUES={
    (0,4):('LX | Bench',(-.77,76.328,.51),1947,26.,.66,(1.,.688,.408)),
    (0,7):('LX | Copper',(.219,76.711,.27),2125,33.,.61,(1.,.784,.604)),
    (1,3):('LX | Book',(-.301,76.271,.302),2006,25.,.73,(1.,.718,.479)),
    (2,8):('LX | Edge',(.241,76.314,.644),1864,30.,.713,(.607,.681,1.)),
    (2,2):('LX | Silk',(-.317,76.181,.443),1423,23.,.721,(.724,.789,1.)),
    (3,1):('LX | Mask L',(-3.76,83.94,.67),237,33.,.884,(.908,.365,.211)),
    (3,9):('LX | Mask R',(3.171,83.94,.39),248,31.,.84,(1.,.39,.205))}
def lamps(x,h):
    group(LX+'05 Fittings')
    for i in range(4):
        y=74.647+2.32*i
        beam('Lighting bar',(x-6.765,y,10.647),(x+6.765,y,10.647),.033,'rigBody',14)
        for t in (-6.49,-2.85,2.85,6.49):
            beam('Drop',(x+t,y,10.64),(x+t,y,15.785),.0067,'rigBody',5)
            cyl('Collar',(x+t,y,10.65),.041,.114,'rigScrew',9)
        for j in range(11):
            dx=(j-5)*1.188
            title,t,W,angle,blend,colour=CUES.get((i,j),(None,(dx*.673,76.007,h*.04),0.,0.,0.,None))
            to=(x+t[0],t[1],h+t[2])
            if W>0:m='rigWarm' if colour[0]==1 else 'rigCool'
            else:m='rigGel' if (j+i)%3 else 'rigBody'
            pt=lantern(x+dx,y,10.613,to,m,j)
            if title:
                api.area(title,pt,W,.194,.194,target=to,color=colour)
    group(LX+'06 Wash')
    for s in (-1,1):
        api.area('LX | Iris',(x+s*3.381,81.793,h+.33),198.,1.92,.183,
                 (x+2.847*s,84.211,h+1.34),(.849,.297,.187) if s==-1 else (.721,.161,.089))
        api.area('LX | Lavender',(x+s*1.467,81.357,h+4.81),185.,2.61,.655,
                 (x+s*.804,84.011,h+2.871),(.391,.41,1.))
        api.area('LX | Apron',(x+s*5.143,72.82,8.39),61.,1.286,3.946,
                 (x+s*5.699,75.373,6.091),(1.,.638,.373))
        api.area('LX | Contour',(x+s*4.95,78.032,h+2.331),93,1.092,3.551,
                 (x,76.297,h+.761),(.672,.729,1.)if s>0 else (1.,.583,.28))
def lighting(s,report=None):
    import bpy
    spots={title:(angle,blend,W)for title,t,W,angle,blend,cc in CUES.values()}
    for l in bpy.data.lights:
        if l.name in spots:
            a,blend,w=spots[l.name]
            if l.type!='SPOT':
                # The old Python wrapper remains typed as AreaLight after conversion.
                name=l.name;l.type='SPOT';l=bpy.data.lights[name]
            l.shadow_soft_size=.117 if l.name.startswith('LX | Mask')else .074
            l.spot_size=radians(a);l.spot_blend=blend
            l.energy=w;l['interior_watts']=w
            l['Recital']=True
        elif l.name.startswith('LX |'):
            l.spread=radians(107. if 'Apron'in l.name else 84.)
    if report is not None:
        report['theatre_cues']=dict(temporary_setting='Recital',piano_width_m=1.60,piano_length_m=2.75,
            lighting=list(CUES.values()),reference='research/Recital.md',musical_frame=1117)
    # The show remains lit for static stills. In shot 15 a slow lift of the
    # warm wash reveals the keys on the piano response in bar seventeen.
    for key,curve in [
       ('Bench',[1.,.924,.61,.627,.786,1.,1.031,1.]),
       ('Copper',[1.,.964,.531,.591,.71,.954,1.,1.]),
       ('Book',[1.,.972,.28,.29,.57,.881,1.,1.]),
       ('Edge',[1.,.944,.591,.671,.88,1.,1.,1.]),
       ('Silk',[1.,1.,.96,1.,1.18,1.104,1.,1.])]:
        l=bpy.data.lights.get('LX | '+key)
        if not l or l.animation_data:continue
        w=l['interior_watts']
        for t,m in zip([1,1094,1114,1119,1131,1149,1187,1224],curve):
            l.energy=w*m
            l.keyframe_insert(data_path='energy',frame=t,group='Recital • Borrowed Light')
    s.frame_set(s.frame_current)

def materials():
    import bpy,finishes
    from masonry import Surface
    for name in [*PALETTE,'weDance']:
        mat=bpy.data.materials.get(name)
        if not mat or not mat.node_tree:continue
        f=Surface(mat)
        c=finishes.rgb(PALETTE.get(name,'363439'))
        f.set(Base_Color=c,Roughness=.52,IOR=1.496)
        if name in ('pianoforte','pianoBlack','pianoBezel','pianoKey','pianoMatte','pianoProp'):
            a=.456 if name in ('pianoMatte','pianoProp') else .267 if name=='pianoKey'else .166
            fine=f.noise(f.p,143.773,3.491,-1413,141,'Lacquer pores',.58)
            clear=f.map(fine,.309,.728,a*.741,a*1.25,-1131,207,'Hand rubbed')
            f.set(Roughness=clear,Coat_Weight=.124 if a>.38 else .429,Coat_Roughness=a*.623,
                  Normal=f.bump(fine,.118,.00015,939,-441,'Polished lacquer'))
        elif name in ('pianoGold','pianoBronze','pianoPin','pianoWire','pianoBass','rigScrew','rigGold'):
            f.set(Metallic=.932,Roughness=.184 if name!='rigScrew'else .327)
        elif name in ('pianoBridge','pianoLiner','pianoCedar'):
            v=f.vector(f.p,(2.3,43.79,7.127),-2008,191,'Spruce cut')
            grain=f.noise(v,5.271,4.32,-1419,129,'Resin',.623)
            band=f.map(grain,.311,.616,.537,1.157,-1213,136,'Sapwood')
            f.set(Base_Color=f.mix(.631,c,band,-975,131,'Spruce','MULTIPLY'),Coat_Weight=.19,
                  Roughness=.321,Normal=f.bump(band,.138,.00041,27,-201,'Grain'))
        elif name in ('rigVelour','rigWing','rigBlack','rigSilk','rigWine','pianoBench','pianoFelt','pianoLace'):
            v=f.vector(f.p,(1.6,1.5,.73),-2284,417,'Warp axis')
            grain=f.noise(v,223.1,3.1,-1659,348,'Velvet pile')
            ply=f.map(grain,.169,.743,.721,1.185,-1347,363,'Twill')
            f.set(Base_Color=f.mix(.672,c,ply,-992,443,'Serge','MULTIPLY'),
                  Roughness=.432 if name=='pianoBench'else .768,Sheen_Weight=.074 if name=='rigBlack'else .183,
                  Sheen_Roughness=.468,Normal=f.bump(ply,.225,.0007,183,117,'Threads'))
        elif name in ('weDance','rigDeck'):
            coarse=f.noise(f.p,3.26,4.849,-1652,-253,'Wear',.638)
            low=f.map(coarse,.28,.668,.629,1.384,-1384,-216,'Black stage paint')
            streak=f.vector(f.p,(1.,.247,.447),-1827,917,'Brush marks')
            high=f.noise(streak,118.917,4.113,-1262,894,'Board texture',.68)
            grain=f.map(high,.162,.715,.91,1.11,-1032,879,'Tooth')
            polish=f.map(coarse,.306,.655,.236,.438,-841,-523,'Glaze')
            base=f.mix(.587,c,low,-739,269,'Undercoat','MULTIPLY')
            f.set(Base_Color=f.mix(.897,base,grain,32,181,'Brush strokes','MULTIPLY'),Roughness=polish,
                  Coat_Weight=.423,Coat_Roughness=.328,Normal=f.bump(grain,.272,.0013,1032,-136,'Paint film'))
        elif name in ('rigWarm','rigCool'):
            f.set(Emission_Color=c,Emission_Strength=9.016 if name=='rigWarm'else 7.337)
            if hasattr(mat,'cycles'):mat.cycles.emission_sampling='NONE'
        elif name=='rigGel':f.set(Metallic=.422,Roughness=.208,Coat_Weight=.336)

