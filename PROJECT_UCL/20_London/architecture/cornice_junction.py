"""Lanterns above the junction rooms.

Richardson and Houfe's restoration. A square pendentive soffit in the
interior, a broad, low, copper canopy outside, and a ring of glazing.
The old room, stairs, ceiling and lighting all retain their gallery origins.
"""
from cornice import *

PATINA='wcMalachite'
FOLD='wcSeam'
WASH='wcRoof'
BRIGHT='wcCopper'
SOIL='wcOxide'
EAVE='wcGutter'
BRASS='wcGold'
N='North';S='South'
BUILT=set()
PORT=ARC+'Junction • porthole'
DRUM=ARC+'Junction • lantern'

def install():
    # The room method in gallery_tuck imports the name directly. Replace
    # both aliases in memory and touch only the outer shell above the room.
    import gallery_scandinavian as sc,gallery_tuck as gt
    if getattr(sc.shell,'_is_copper',False):return
    original=sc.shell
    def cover(f,dx,dy,spring,crest,offset=0):
        if not RUNS or f not in (sc.TUCK,sc.SCAN_ROOM):
            return original(f,dx,dy,spring,crest,offset)
        s=1 if f is sc.TUCK else -1
        w,d=(dx,dy) if s==1 else (dy,dx)
        a=f.at(0,offset)
        g0=g.GROUP
        try:install_roof(s,Face(a.x,a.y),w,d,f.z+spring,f.z+crest)
        finally:g.group(g0)
    cover._is_copper=True
    sc.shell=gt.shell=cover
def porthole(p):
    # Cast collars. A single shallow plate behind the glazing serves as a
    # dark reveal. Interior decoration is still part of gallery_scandinavian.
    for t,d,r,R,m in ((-.048,.057,.564,.554,FOLD),(.041,.118,.55,.521,WASH),
                      (.113,.137,.52,.497,BRIGHT),(.121,.159,.462,.448,SOIL),
                      (.137,.146,.44,.44,'wcOpen'),(.147,.153,.426,.426,'wcSheet')):
        p.rod((0,t,0),(0,d,0),r,m,28,R)
    for x in (-.141,.141):p.b(x,.163,0,.03,.032,.831,INK,'Muntin')
    p.b(0,.165,0,.846,.029,.034,INK,'Transom')
    for j in range(8):
        u=tau*(j+.5)/8
        p.b(.487*cos(u),.138,.487*sin(u),.031,.012,.031,SOIL,'Rivet')

def lantern(f):
    # Height zero is the uppermost point. The light drum is fully glazed
    # above a raised ventilating kerb, with a band of ribs below the cap.
    R=1.825
    for z,h,r,r2,m in ((-1.628,.245,R+.068,R+.068,SOIL),
        (-1.514,.104,R+.146,R+.146,PATINA),(-1.448,.062,R+.109,R+.119,BRIGHT),
        (-1.381,.083,R+.05,R+.023,FOLD),(-.399,.071,R+.082,R+.082,PATINA),
        (-.318,.105,R+.144,R+.144,SOIL),(-.262,.072,R+.154,R+.166,BRIGHT),
        (-.202,.073,R+.150,.55,WASH),(-.108,.124,.534,.534,'wcSlate'),(-.034,.068,.603,.59,WASH)):
        g.cyl('Roof light • cap',f.p(0,0,z),r,h,m,54,r2)
    a=-1.374;b=-.404
    for i in range(18):
        u=tau*i/18
        v=tau*(i+1)/18
        p=f.offset(R*sin(u),R*cos(u),u)
        p.b(0,.018,(a+b)*.5,.063,.092,b-a,SOIL,'Curb post')
        p.b(0,.061,(a+b)*.5,.029,.023,b-a,WASH,'Post fillet')
        for j in range(3):
            left=u+(v-u)*j/3
            right=u+(v-u)*(j+1)/3
            def at(t,z,r):return f.p(r*sin(t),r*cos(t),z)
            g.mesh('Drum glass',[at(t,z,R-.032)for t,z in
                ((left,a),(right,a),(right,b),(left,b))],[(0,1,2,3)],'wcSheet')
            if j:
                h=f.offset(R*sin(left),R*cos(left),left)
                h.b(0,-.015,(a+b)*.5,.017,.052,b-a,INK,'Bar')
        for j in range(1,4):
            z=a+j*(b-a)/4
            p=f.offset(1.793*sin(.5*(u+v)),1.793*cos(.5*(u+v)),.5*(u+v))
            p.b(0,0,z,.642,.04,.019,INK,'Steel transom')
        p=f.offset(.523*sin(u),.523*cos(u),u)
        p.b(0,0,-.1,.056,.058,.151,PATINA,'Flue')
        p.b(0,0,-.106,.019,.093,.137,BRIGHT,'Flue bead')
        f.rod((.54*sin(u),.54*cos(u),-.167),(1.94*sin(u),1.94*cos(u),-.239),.013,FOLD,4)

def skin(p,a,d,low,high,tuck):
    # Die the four banks of rolled joints into the lantern. The west and
    # east sides of the theatre rise into a shallow segmental arch. Curved
    # outer bays have their own longitudinal rolled sheet and cowl.
    core=4.832 if tuck else 4.509
    meet=1.849
    k=18
    n=9
    material=(WASH,BRIGHT,BRIGHT,WASH,WASH,BRIGHT,WASH,BRIGHT)
    for i in range(4):
        angle=i*.5*pi
        f=p.offset(0,0,angle)
        half=core if i%2 else a
        depth=a if i%2 else core
        edge_rise=.842 if i%2 and tuck else .175 if i%2 else .336
        foot=[(half*(2*j/k-1),depth,low+edge_rise*(1-(2*j/k-1)**2)) for j in range(k+1)]
        bank=[]
        for j,(x,y,z) in enumerate(foot):
            u=.25*pi*(2*j/k-1)
            row=[]
            for q in range(n+1):
                t=q/n
                row.append((x*(1-t)+meet*sin(u)*t, y*(1-t)+meet*cos(u)*t,
                           z+(high-z)*(1-(1-t)**1.81)))
            bank.append(row)
            if j<k:
                tube(f,[(x,y,z+.012)for x,y,z in row],.016,FOLD,4,'Standing seam')
        for j in range(k):
            panel(f,'Worked sheets',[bank[j],bank[j+1]],material[(i+j)%8],rev=True)
        for j in range(k):
            x,y,z=foot[j];X,Y,Z=foot[j+1]
            g.mesh('Drip',[f.p(*a)for a in((x,y,z-.113),(X,Y,Z-.113),(X,Y,Z),(x,y,z))],[(0,1,2,3)],FOLD)
        if i%2:
            # Curved heads visible over the terminal bays on the aerial.
            f.poly([(-half,low-.133),(half,low-.133)]+[(x,z-.066)for x,y,z in reversed(foot)],
                   a-.127,a-.021,PATINA,'Lunette')
            for j,(x,y,z) in enumerate(foot[1:-1]):
                f.b(x,a-.02,.5*(low+z)-.082,.016,.031,z-low+.067,FOLD,'Lunette seam')
            tube(f,foot,.027,'wcMint',6,'Weathermould')
            continue
        def h(x):return low+.336*(1-(x/half)**2)
        for j in range(k):
            x,X=foot[j][0],foot[j+1][0]
            panel(f,'Terminal sheets',[[(x,y,h(x)-.023),(X,y,h(X)-.023)]for y in (d,core)],
                  material[(i+j)%8])
            f.b(x,.5*(d+core),h(x)-.019,.024,d-core,.04,FOLD,'Standing roll')
        f.poly([(-half,low-.153),(half,low-.153)]+[(x,z-.067)for x,y,z in reversed(foot)],
                    d-.113,d-.003,PATINA,'End panel')
        tube(f,[(x,d,z-.033)for x,y,z in foot],.048,FOLD,5,'Rolled trim')
        # Shallow lift-off cowls with translucent grey hoods.
        x0=1.51
        for a0 in (-x0,x0):
            lo=a0-1.174;hi=a0+1.174;y=(d+core)*.5
            f.b(a0,y,low+.283,2.332,.956,.291,EAVE,'Hatch')
            shell=[(y-.5,low+.405),(y+.5,low+.405),(y+.47,low+.493),
                    (y+.15,low+.566),(y-.15,low+.566),(y-.47,low+.493)]
            mould(f,lo,hi,shell,'wcRoofLead','Cowl')
            for j in (-1,0,1):
                x=a0+.719*j
                mould(f,x-.017,x+.017,[(t,z+.021)for t,z in shell],EAVE,'Strap')
        for s in (-1,1):f.b(half*s-.024*s,(d+core)*.5,low-.039,.111,d-core,.167,FOLD,'Edge roll')

def cheeks(s,f,a,d,base,low):
    tuck=s>0
    # Long side facings and cast lights. Window disposition outside the
    # quadrangle is typological, not an assertion of a measured survey.
    for j in range(4):
        edge,depth=(a,d) if j%2==0 else (d,a)
        q=f.offset(0,0,j*pi*.5).offset(0,depth)
        block(q,-edge+.032,edge-.032,base,low-.022,-.258,-.069,PATINA,'Copper cheeks')
        n=round(2*edge/.617)
        for k in range(1,n):
            q.b(edge*(2*k/n-1),-.064,(base+low)*.5,.022,.024,low-base,FOLD,'Joint')
        for l,r,m in ((base+.072,.136,SOIL),(base+.165,.065,BRIGHT),
                      (low-.211,.186,SOIL),(low-.095,.106,PATINA),(low-.036,.073,BRIGHT)):
            q.b(0,-.003,l,2*edge+.072,.207,r,m,'Coping')
        if j==3 and tuck:
            # West service upstand projecting over the lower valley.
            for x in (-6.273,6.273):g.instance(PORT,q.p(x,-.064,low-1.223),q.a)
            q.b(0,.145,low-1.011,9.67,.488,1.412,FOLD,'Upstand')
            q.b(0,.375,low-.392,9.754,.218,.125,BRIGHT,'Lip')
            q.b(0,.472,low-.465,9.759,.066,.047,EAVE,'Drip')
            for k in range(-5,6):q.b(k*.856,.402,low-.943,.018,.044,.896,SOIL,'Joint')
            q.b(-.234,.411,low-1.225,.609,.067,.681,'wcGutter','Access')
            mould(q,-3.673,3.673,[(.141,low-1.751),(1.622,low-2.128),
                  (1.622,low-2.054),(.141,low-1.635)],WASH,'Apron')
            q.b(0,1.536,low-2.491,7.305,.117,.812,SOIL,'Screen')
            for k in range(-7,8):q.b(k*.471,1.613,low-2.447,.023,.037,.801,PATINA,'Return')
        else:
            for n in range(-2,3):
                g.instance(PORT,q.p(n*edge*.363,-.064,low-1.304),q.a)
        for x in (-edge+.371,edge-.371):
            q.rod((x,.04,base+.046),(x,.04,low-.226),.057,SOIL,8)
            q.b(x,.022,low-.315,.277,.219,.262,FOLD,'Hopper')
        # Long brick fascia, mostly hidden behind the raised junction.
        q.b(0,-.126,base-.109,2*edge,.284,.263,'wcRoofLead','Underflashing')
    # At the end of each clerestory a narrow connector and paired folds
    # return to the terminal. Clear the full theatre wall and the stacks.
    x0=51.779 if tuck else 50.779
    x1=abs(f.x)-a+.091
    u=.5*(x0+x1);w=x1-x0
    pl=Face(s*u,f.y)
    pl.b(0,0,13.667,w,15.684,.139,'wcRoofLead','Return to vault')
    for i in (-1,1):
        pl.b(0,i*7.422,13.997,w,.2,.569,SOIL,'Parapet')
        pl.b(0,i*7.422,14.301,w+.081,.273,.119,BRIGHT,'Weathering')
    for i in (-1,1):pl.b(0,5.8*i,13.854,w,.041,.245,EAVE,'Gutter')
    for i in range(11):pl.b(0,(i-5)*1.325,13.747,w,.025,.029,'wcGutter','Seam')

def install_roof(s,f,w,d,spring,crest):
    if not any(k[0]==PORT for k in g.DATA):
        with g.prototype(PORT):porthole(ORIGIN)
        with g.prototype(DRUM):lantern(ORIGIN)
    q=RUNS[s]
    q.group('22 · '+('Gustave Tuck' if s>0 else 'Scandinavian Library'))
    # Keep the original high point. The Tuck walls rise to 17.715 and the
    # gallery lantern seats sit at 18.54 and 17.84. Allow a separate cavity.
    a=w+.373;d=d+.394
    low=spring+(.364 if s>0 else .127)
    seat=crest-1.532
    cheeks(s,f,a,d,13.637,low)
    skin(f,a,d,low,seat,s>0)
    g.instance(DRUM,f.p(0,0,crest))
    BUILT.add(s)
def complete():
    # In the small exterior build gallery is absent. Resolve exactly the
    # same dimensions here, without running the lecture theatre or library.
    fallback={
       -1:(Face(-60.407,14.885),6.303,7.643,16.714,20.428),
        1:(Face(60.483,14.779),6.218,7.637,17.511,20.259)}
    for s in sorted(set(RUNS)-BUILT):
        install_roof(s,*fallback[s])
