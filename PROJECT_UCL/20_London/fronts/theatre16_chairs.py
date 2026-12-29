"""Measured-in-image chair profiles in the exact 015 seat positions.

Four seating populations are assembled into 497 occupied places. The two
stalls rows that live over the second lift remain clear in the full pit setup.
"""
from theatre16_parts import *
STALLS=(22,26,28,29,30,31,31,31,31,31,31,30,19,19)
HEIGHTS=(A,A,2.477,2.627,2.775,2.932,3.089,3.247,3.398,3.548,3.697,3.847,3.997,M)
CIRCLE=(14,14,13,12,13)
RED=('Opera','Berry','Fraise','Garnet')
def rows():
    """Return ID, first visible number and unmodified XYZ + yaw for each block."""
    for j in range(2,14):
        n=STALLS[j]
        for a,b in ([(0,n)]if j<12 else [(0,9),(9,n)]):
            line=[]
            for i in range(a,b):
                u=.54*(i-(n-1)/2)if j<12 else .54*(i-14 if i<9 else i-4)
                line.append((X+u,70.665-j*.828+.0212*u*u,HEIGHTS[j],pi+atan2(.0424*u,1)))
            yield 'Stalls',chr(65+j),a+1,line
    for j,n in enumerate(CIRCLE):
        for s in (-1,1):
            line=[]
            for i in range(n):
                u=s*(.878+.538*i)
                line.append((X+u,63.777-.937*j+.026*u*u,U+.312*j,pi+atan2(.052*u,1)))
            yield 'Circle',chr(65+j),1 if s<0 else n+1,line[::-1]if s<0 else line
    for s in (-1,1):
        p=[(X+s*9.823,63.662-i*.566,U+1.248,pi+s*.992)for i in range(8)]
        yield 'Upper slips','GS',1,p if s<0 else p[::-1]
        p=[(X+s*9.363,70.716+.582*i+.169*(i//2),U,pi+s*1.281)for i in range(4)]
        for i in [0,2]:
            q=p[i:i+2]
            yield 'Lower slips','CS',1+i,q if s>0 else q[::-1]
def carcase(bag,m,title,smooth=True,off=0.):
    # Cross-section through the rear shell, foam, or face of a folded seat.
    # Heights, half-widths, centre depths, curvature and crown near each end.
    rr=((-1.,-.81,0.,.81,1.) if off or title in ('Velvet armpad','Folding pan','Seat pan') else
        (-1.,-.939,-.62,0.,.62,.939,1.))
    n=len(rr)
    pts=[(off+w*q,y-c*q*q,z-e*q**12)for z,w,y,c,e in bag for q in rr]
    idx=[]
    for j in range(len(bag)):
        for k in range(n-1):
            a=j*n+k;b=(j+1)%len(bag)*n+k
            idx.append((a,a+1,b+1,b))
    # The caps follow concave shell profiles and need a triangulated return.
    import shapely as sh
    for x in (0,n-1):
        coords={pts[i][1:]:i for i in range(x,len(pts),n)}
        outline=sh.Polygon(list(coords))
        assert outline.is_valid,(title,outline)
        for f in sh.get_parts(sh.constrained_delaunay_triangles(outline)):
            tri=tuple(coords[tuple(v)]for v in list(f.exterior.coords)[:-1])
            idx.append(tri if (x==0)!=bool(f.exterior.is_ccw) else tri[::-1])
    g.mesh(title,pts,idx,K(m),smooth)
def profile(i,opened):
    m=RED[i]
    # A glossy narrow returned lip projects above the velvet. The upper
    # edge dips around the two corners and is rolled forward in section.
    carcase([
        (.246,.19,.133,.018,-.008),(.39,.217,.146,.031,0),
        (.748,.23,.189,.041,0),(.877,.233,.214,.047,.009),
        (.899,.232,.219,.046,.013),(.902,.228,.227,.046,.013),
        (.895,.228,.239,.046,.01),(.828,.226,.235,.043,.004),
        (.392,.209,.178,.035,0),(.241,.182,.164,.022,-.013),
        (.236,.18,.147,.022,-.009)],'Shell','Lacquered back')
    carcase([
        (.346,.191,.097,.029,-.009),(.475,.218,.094,.031,.0),
        (.61,.226,.103,.031,0),(.793,.232,.136,.042,.003),
        (.852,.231,.151,.042,.005),(.866,.228,.168,.041,.009),
        (.868,.226,.191,.044,.009),(.862,.225,.218,.044,.01),
        (.814,.223,.224,.042,.004),(.36,.19,.157,.026,-.002)],m,'Velvet back')
    # The return of the black-painted shell picks up the warm auditorium
    # lights above the velvet. This 4 mm edge belongs to the chair profile.
    knots=(-1.,-.939,-.62,0.,.62,.939,1.)
    g.mesh('Rubbed top return',
           [(w*u,d-.046*u*u,z-e*u**12)for w,d,z,e in
            ((.228,.227,.903,.013),(.229,.241,.896,.01),(.228,.24,.891,.01))for u in knots],
           [(j,j+1,j+8,j+7)for i in (0,7)for j in range(i,i+6)],K('Rubbed'),True)
    # Piping is sewn around the front of the top radius.
    welt=[(.227*u,.167-.041*u*u,.866-.009*u**12)for u in knots]
    g.mesh('Top welt',[(x,y+d,z+h)for d,h in ((-.002,-.002),(-.002,.002),(.002,.002))for x,y,z in welt],
           [(j,j+1,j+8,j+7)for i in (0,7)for j in range(i,i+6)],K('Piping'),True)
    if opened:
        carcase([
          (.377,.175,-.23,.005,-.002),(.396,.202,-.251,.008,.003),
          (.423,.209,-.242,.004,.004),(.456,.208,.112,.008,.002),
          (.392,.181,.136,.012,-.012)],'Shell','Seat pan')
        carcase([
          (.398,.194,-.251,.005,-.013),(.418,.219,-.264,.009,-.006),
          (.464,.222,-.256,.009,.003),(.485,.219,-.244,.006,.009),
          (.489,.221,-.199,.006,.01),(.462,.223,.053,.022,.008),
          (.445,.207,.107,.011,.0),(.41,.197,.116,.006,.0)],
          m,'Upholstered seat')
    else:
        carcase([
          (.175,.171,-.068,.006,-.012),(.22,.202,-.086,.006,-.011),
          (.494,.208,-.129,.011,.001),(.572,.205,-.139,.008,.012),
          (.578,.196,-.13,.008,.005),(.573,.193,-.111,.008,.006),
          (.222,.195,-.056,.007,-.005),(.167,.163,-.052,.006,-.012)],'Shell','Folding pan')
        carcase([
          (.174,.182,-.064,.006,-.008),(.508,.209,-.124,.007,.005),
          (.579,.212,-.128,.007,.009),(.606,.211,-.106,.004,.009),
          (.613,.213,-.074,.004,.009),(.607,.213,-.041,.003,.008),
          (.594,.211,-.018,.005,.011),(.229,.205,.038,.004,-.011),
          (.168,.168,.009,.002,-.01)],m,'Upholstered tip-up')
        for s in (-1,1):
            B(.171*s,-.134,.478,.009,.017,.009,'Tin','Shell button')
            B(.175*s,-.094,.246,.009,.014,.009,'Tin','Shell button')
    for s in (-1,1):
        B(s*.21,.109,.373,.024,.099,.135,'Lacquer','Back fixing',(-.167,0,0))
        B(.173*s,.161,.395,.011,.009,.011,'Rim','Button cap')
        B(s*.229,.039,.353,.069,.041,.043,'Rim','Pivot pin')
def arm(i,off=0.):
    m=('Crimson','Garnet','Opera','Crimson')[i]
    B(off,.043,.308,.029,.113,.585,'Lacquer','Cantilever')
    B(off,.029,.016,.047,.318,.026,'Lacquer','Floor shoe')
    for d in (-.098,.151):B(off,d,.033,.015,.018,.009,'Tin','Bolt')
    B(off,-.014,.566,.057,.32,.063,'Shell','Arm mount',(-.041,0,0))
    # Eight rounded corners on a pressed pad. A swept cross-section gives
    # meaningful edge highlights even in the unbevelled native viewer.
    carcase([
        (.574,.023,-.178,.0,-.003),(.587,.033,-.184,.0,.002),
        (.615,.033,-.181,.0,.004),(.628,.031,-.161,.0,.007),
        (.623,.032,-.087,.0,.006),(.619,.031,.119,.0,.008),
        (.607,.031,.138,.0,.007),(.57,.029,.134,.0,-.001),
        (.565,.028,.121,.0,-.003)],m,'Velvet armpad',off=off)

def shield(q,z,s,letter):
    # Single folded plate, row letter on its exposed side. Keep the height
    # and the centre-line of the pre-existing aisle-end letters.
    f=q.turn(s*.248,0,s*pi/2)
    path=[(-.12*s,z+.012),(-.11*s,z+.316),(-.181*s,z+.566),
          (.142*s,z+.566),(.11*s,z+.014)]
    f.poly(path,.002,.022,'Shell','Aisle cheek')
    f.r((-.178*s,.024,z+.564),(.139*s,.024,z+.564),.0032,'Tin','Fold',5)
    if len(letter)==1:
        f.ring(0,.024,z+.424,.048,.0019,'Paper','Transfer',20,4)
        f.text(0,.025,z+.422,letter,.078,'Paper',.03,.001,maxw=.061,front=True)
    else:f.text(0,.024,z+.428,letter,.049,'Paper',maxw=.128,front=True)
    for u in (-.092,.092):f.disc(u,.025,z+.058,.004,.002,'Tin','Fixing',6)

def blocks():
    for i in range(4):
        with g.prototype('BT16 chair %d'%i):
            profile(i,False);arm(i,.258)
    with g.prototype('BT16 aisle arm'):arm(0)
    with g.prototype('BT16 open'):
        profile(2,True);arm(2,.258)
    rng=Random(1666)
    for section,letter,start,q in rows():
        group('09 Curved seating / '+section)
        for j,(x,y,z,a)in enumerate(q):
            # Every tenth tip-up is open in the stalls. The aisle stays free.
            opened=(section=='Stalls'and j>1 and j<len(q)-2 and (j*7+ord(letter)*13)%23==0)
            m=rng.randrange(4)
            g.instance('BT16 open'if opened else 'BT16 chair %d'%m,(x,y,z),a)
            f=F(x,y,a)
            f.b(0,-.215,z+.886,.045,.004,.022,'Shell','Seat number')
            f.text(0,-.212,z+.886,str(j+start),.016,'Paper',.011,.001,.031,front=True)
            if j==0:shield(f,z,1,letter)
            if j==len(q)-1:
                g.instance('BT16 aisle arm',f.p(-.251,0.,z),a)
                shield(f,z,-1,letter)
def build():
    blocks()

