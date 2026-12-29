"""The four internal facades, stone envelope and circular stairs."""
from museum_parts import *
from museum_roof import E,N,S,R,EDGE,roof
from math import tan
F=M.sub(z=G)
STEP=.15;RISE=60*STEP
START=.416
RAD=24.837
RUN=.386/RAD;LAND=3.592/RAD
GROUP=6*RUN+LAND
END=START+GROUP*10-LAND
def polar(r,t,h,v=1):
    return (v*r*sin(t),-r*cos(t),h)
def flagstone():
    g.group(C+'03 / Paved square')
    q=M;r=Random(1999)
    q.b(0,(N-S)*.5,G-.189,E*2+.38,N+S+.12,.339,'bmGrey','Bedding')
    # Continuous floor. Suppress tessellation where the library sits.
    for j in range(64):
        h=(N+S)/64;y=-S+(j+.5)*h
        for i in range(32):
            w=E/16;x=(i-15.5)*w
            if hypot(x,y)<20.62:continue
            q.b(x,y,G-.034+r.uniform(-.00047,.00047),w-.008,h-.008,.068,r.choices(('bmCourt','bmCream','bmSalt'),(82,11,7))[0],'Sawn slab')
    for v in(-1,1):
        for j in range(7):
            x=v*32.79;y=-43.94+j*13.722
            q.b(x,y,G+.006,.449,1.259,.009,'bmBand','Air return')
            for i in range(13):q.b(x,y+(i-6)*.092,G+.011,.376,.029,.004,'bmSeal','Slot')
    for x in(-3.813,3.813):
        for h in range(4):
            for i in range(7):F.b(x+i*.404-.8,-45.799+h*.193,.004,.337,.022,.006,'bmGrey','Inlaid text lines')
def elevation(q,w,side):
    r=Random(1731+len(side));base=EDGE-G
    g.group(C+'04 / '+side+' elevation')
    south=side=='South';north=side=='North';through=south or north
    # Leave actual openings in the north and south walls and Smirke porticoes.
    span=24.539 if south else 31.546 if north else 22.74
    depth=6.204 if south else 2.315 if north else 3.256
    offset=-.123 if through else 2.55
    if through:
        for v in(-1,1):q.b(v*(w*.5+6.094)*.5,.225,base*.5,w*.5-6.094,.433,base,'bmLime','Wall')
        q.b(0,.228,(base+6.56)*.5,12.22,.44,base-6.56,'bmShell','Overdoors')
        for v in(-1,1):q.b(v*2.007,.132,3.326,.709,1.343,6.659,'bmLime','Door jamb')
        for x in(-4.219,0,4.219):
            q.b(x,-.274,6.079,3.76,.69,.763,'bmBone','Head')
            q.b(x,-.191,6.54,4.221,.674,.357,'bmShell','Drip')
            q.b(x,-.018,5.269,3.914,.058,1.164,'bmShine','Transom light')
            for a in (-1,1):
                q.b(x+1.765*a,-.095,2.923,.225,.43,5.831,'bmBronze','Bronze pier')
                q.b(x+1.35*a,-.173,2.341,.651,.118,4.669,'bmSeal','Folded door')
            q.b(x,-.118,4.57,3.604,.279,.198,'bmBlack','Transom')
        q.text('G R E A T   R U S S E L L   S T R E E T' if south else 'L I V I N G   A N D   D Y I N G     2 4',0,-.634,6.097,.218,'bmInk')
    else:
        q.b(0,.43,base*.5,w,.841,base,'bmFossil','Gallery return')
    # Discrete headers in restrained stone shades and real inset window architraves.
    for j in range(19):
        z=(j+.5)*.866
        for i in range(round(w/2.618)):
            dx=w/round(w/2.618);x=dx*(i+.5)-w*.5
            if (abs(x)<7.903 and z<7.291 and through):continue
            if r.random()<.54:q.b(x,-.004,z,dx-.011,.013,.853,r.choice(('bmShell','bmLime','bmFossil','bmGrit')),'Ashlar')
    for y,z,h,d in ((-.061,.247,.49,.219),(-.044,.642,.243,.162),(-.076,14.216,.271,.32),(-.054,15.604,.266,.448)):
        for v in(-1,1):
            length=w*.5-6.079 if through and z<7.591 else w*.5
            q.b(v*(w-length)*.5,y,z,length,d,h,'bmLime','Course')
    for i in range(round(w/4.873)):
        x=w*((i+.5)/round(w/4.873)-.5)
        if abs(x)<7.012 and through:continue
        if abs(x)<8.2 and not through:
            q.b(x,-.135,3.228,2.81,.271,5.941,'bmInk','Gallery threshold')
            q.b(x,-.283,3.116,2.358,.067,5.614,'bmSlate','Shadow')
            q.b(x,-.306,5.753,2.862,.257,.356,'bmShell','Lintel')
        z=4.337 if abs(x)>span*.5+1. or through else 6.624
        y=-.139
        q.b(x,y, z+2.356,1.711,.263,4.722,'bmSeal','Window recess')
        q.b(x,y-.163,z+2.347,1.379,.093,4.335,'bmPort' if i%3 else 'bmSlate','Sash')
        for v in(-1,1):
            q.b(x+.907*v,y-.135,z+2.356,.161,.324,4.87,'bmCream','Architrave')
            q.b(x+.218*v,y-.241,z+2.356,.043,.063,4.347,'bmBlack','Light')
        for a in (0,1):q.b(x,y-.203,z+a*4.719,2.133,.431,.183,'bmShell','Stone reveal')
        for j in range(1,6):q.b(x,y-.239,z+.208+j*.708,1.394,.054,.038,'bmBronze','Glazing bar')
        if abs(x)>span*.5+1.5:
            q.b(x,-.51,3.137,.174,.883,.119,'bmBlack','Lamp bracket')
            q.b(x,-.792,3.37,.294,.289,.44,'opalWarm','Lamp')
    cornice(q.sub(0,-.195),w,15.867,1.044)
    q.b(0,-.032,17.183,w,.756,.923,'bmLime','Parapet')
    q.b(0,-.334,17.597,w,.378,.24,'bmZinc','Gutter')
    a=q.sub(0,-depth)
    count=8 if north else 6
    for i in range(count):
        x=(i/(count-1)-.5)*(span-2.079)
        pillar(a,x,0,0,13.674,.675)
        if i in (0,count-1):
            a.b(x,depth*.56,6.765,1.318,.843,13.531,'bmLime','Anta')
    a.b(0,(depth-.611)*.5,14.355,span,depth+1.104,1.423,'bmFossil','Trabeation')
    a.b(0,-.574,14.598,span+.141,.812,.163,'bmCream','Band')
    cornice(a.sub(0,-.812),span,15.04,1.129)
    pediment(a.sub(0,-1.032),span+.103,2.857 if south else 2.437,16.133,depth+1.049)
    for i in range(count-1):
        x=((i+.5)/(count-1)-.5)*(span-2.079)
        a.b(x,depth*.528,13.634,(span-2.079)/(count-1)-.417,depth*.68,.059,'bmBone','Coffer')
    if side in ('West','East'):
        for v in(-1,1):
            a.b(16.628*v,depth-.539,8.311,2.612,.13,12.531,'bmInk','Banner')
            a.text('4' if side=='West' else '1',16.628*v,depth-.614,5.924,.923,'bmCream')
            a.text('Egypt' if side=='West' else 'Enlightenment',16.628*v,depth-.614,4.86,.287,'bmCream')
def stairs(v):
    q=F
    # 10 flights of six 150 mm risers. Angled solids leave a walkable annular passage.
    for j in range(10):
        for k in range(6):
            z=(j*6+k+1)*STEP
            a=START+j*GROUP+k*RUN;b=a+RUN
            seg=[polar(r,t,0,v)[:2] for r,t in ((22.04,a),(27.08,a),(27.08,b),(22.04,b))]
            q.slab(seg,-.011,z,'bmCream','Fan tread')
            q.slab([polar(r,t,0,v)[:2] for r,t in ((22.28,a),(26.78,a),(26.78,a+.0017),(22.28,a+.0017))],z,z+.006,'bmBand','Nosing')
        # Inner handrail has a short horizontal return on every landing.
        a=START+j*GROUP;b=a+RUN*6;z=(j+1)*6*STEP
        for r in (22.5,26.911):
            q.rod(polar(r,a,z+.161,v),polar(r,b,z+1.049,v),.032,'bmBronze','Handrail',9)
            for t,u in ((a,z-.818),(b,z+.074)):
                q.c(*polar(r,t,u+.429,v),.021,.883,'bmBronze','Standard',8)
        def segment(a,b,h,H):
            # Each piece has radial joints, a level foot, sloped top and outward normals.
            sides=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
            if v<0:sides=[t[::-1]for t in sides]
            n=max(1,round((b-a)/.035))
            for w in range(n):
                ta=a+(b-a)*w/n;tb=a+(b-a)*(w+1)/n
                ha=h+(H-h)*w/n;hb=h+(H-h)*(w+1)/n
                for i,j,d,caption,m in ((26.99,27.193,1.002,'Wall','bmSalt'),(26.958,27.22,1.078,'Coping','bmCream')):
                    ps=((i,ta,ha),(j,ta,ha),(j,tb,hb),(i,tb,hb))
                    vv=[q.p(*polar(r,t,k+d if high else -.019 if d<1.01 else k+1.001,v))for high in(0,1) for r,t,k in ps]
                    g.mesh(caption,vv,sides,m)
        segment(a,b,z-(.775 if j==0 else .83),z+.07)
        if j<9:
            for i in range(4):
                t=b+LAND*i/4;u=t+LAND/4
                q.slab([polar(r,s,0,v)[:2] for r,s in ((22.02,t),(27.08,t),(27.08,u),(22.02,u))],-.011,z,'bmCream','Quarter landing')
                for r in (22.5,26.911):q.rod(polar(r,t,z+1.043,v),polar(r,u,z+1.043,v),.033,'bmBronze','Rail',7)
                segment(t,u,z+.07,z+.07)
            q.bulb(*polar(26.934,b+LAND/2,z+.274,v),.083,'opalWarm','Step light',7)
    # Side terrace wraps around the shop.
    for j in range(9):
        a=END+j*(pi-END)/9;b=END+(j+1)*(pi-END)/9
        q.slab([polar(r,s,0,v)[:2] for r,s in ((21.947,a),(27.16,a),(27.16,b),(21.947,b))],RISE-.394,RISE,'bmLime','North floor')
    # Arc rail on the outside of the upper terrace.
    for i in range(9):
        a=END+i*(pi-END)/9;b=END+(i+1)*(pi-END)/9
        p,t=polar(27.08,a,RISE,v),polar(27.08,b,RISE,v)
        if p[1]<20.71:q.balustrade(*p[:2],*t[:2],RISE,RISE,'bmBronze')
def cafe():
    q=F
    g.group(C+'08 / Gallery, bridge and Great Court Restaurant')
    from shapely.geometry import Point
    extrude(q,'Upper landing',rectangle(-17.726,20.394,17.726,40.879).difference(Point(0,0).buffer(26.901,quad_segs=80)),RISE-.448,RISE,'bmLime')
    for v in(-1,1):
        q.balustrade(17.57*v,20.704,17.57*v,40.695,RISE,RISE,'bmBronze')
        q.balustrade(2.118*v,40.751,17.655*v,40.751,RISE,RISE,'bmBronze')
        for j in range(4):q.c(15.895*v,22.229+j*5.891,RISE*.5,.276,RISE,'bmAsh','Bracket',16)
    q.b(0,43.458,RISE-.225,4.342,5.745,.451,'bmLime','Bridge')
    for v in(-1,1):q.balustrade(v*2.146,40.711,v*2.146,45.612,RISE,RISE,'bmBronze')
    # The ground level below is an open-fronted shop.
    q.b(0,29.238,5.026,22.942,10.236,5.431,'bmCream','Gallery')
    q.b(0,26.914,1.427,20.781,.227,2.849,'bmInk','Stock wall')
    r=Random(1773)
    for v in(-1,1):
        for j in range(4):
            x=v*(2.856+j*2.893)
            q.b(x,32.125,.477,1.848,1.319,.954,'bmOak','Shop plinth')
            q.b(x,32.126,.978,1.895,1.349,.043,'bmInk','Desk')
            for a in range(5):
                for b in range(3):q.b(x+(a-2)*.324,32.13+(b-1)*.418,1.092,.271,.361,.191,r.choice(('bmAqua','bmInk','bmSalt','bmMap','bmVelvet')),'Merchandise')
    q.b(0,34.416,3.69,22.939,.217,1.337,'bmInk','Shop sign')
    q.text('G R E A T    C O U R T    S H O P',0,34.551,3.663,.475,'bmCream',pi)
    # Restaurant at the north. Central aisle aligns with the bridge to level 3.
    a=q.sub(z=RISE)
    for i in range(4):
        for j in (-3,-2,-1,1,2,3):
            x=j*4.494;y=26.618+i*3.691
            if i==0 and abs(j)<=2:continue
            a.c(x,y,.371,.068,.739,'bmBlack','Stem',9)
            a.c(x,y,.753,.736,.052,'bmCream','Restaurant table',20)
            a.c(x,y,.034,.338,.065,'bmBlack','Base',12)
            for k in range(3):
                u=r.random()*.372+k*tau/3
                t=a.sub(x+.962*sin(u),y-.962*cos(u),0,u+pi)
                t.b(0,0,.448,.442,.453,.111,'bmSeat','Seat')
                t.b(0,.202,.648,.416,.076,.336,'bmSeat','Back')
                for v in(-1,1):t.b(v*.158,0,.196,.031,.34,.412,'bmBlack','Chair frame')
                t.c(0,-.492,.793,.136,.022,'bmIvory','Plate',14)
                t.c(0,-.497,.808,.089,.014,'bmLime','Saucer rim',12)
                t.c(.241,-.697,.849,.037,.144,'bmHaze','Tumbler',9,.045)
                for sign in (-1,1):t.b(sign*.191,-.517,.788,.024,.183,.018,'bmZinc','Silver')
            a.c(x,y,.913,.043,.27,'bmInk','Bud vase',7,.086)
            for k in range(5):
                u=tau*k/5
                a.rod((x,y,1.032),(x+.117*sin(u),y-.117*cos(u),1.211),.006,'bmMoss','Stem',5)
                a.bulb(x+.117*sin(u),y-.117*cos(u),1.218,.041,'bmWheat'if k%2 else 'bmVelvet','Bloom',5)
    q.light('Museum | shop',(0,37.934,8.349),683,12.15,4.7)
def cases():
    g.group(C+'09 / Book islands, information and café')
    q=F;r=Random(1764)
    for v in (-1,1):
        for i in range(5):
            x=30.815*v;y=-9.271+i*4.441
            t=q.sub(x,y,0,pi/2 if v<0 else -pi/2)
            t.b(0,0,.636,3.373,1.439,1.27,'bmOak','Map counter',r=.009)
            for u in (-1,1):
                t.b(0,.753*u,.642,3.018,.14,1.053,'bmChestnut','Case')
                for j in range(3):
                    z=.158+j*.338
                    t.b(0,.834*u,z,3.13,.296,.037,'bmOak','Shelf')
                    for k in range(9):
                        t.b((k-4)*.325,.848*u,z+.161,.289,.194,.244,r.choice(('bmMap','bmInk','bmBlue','bmIvory','bmWheat','bmVelvet')),'Cover')
            if i==2:
                t.b(0,0,2.41,3.345,.17,.959,'bmInk','Shop directory')
                for u in(-1,1):t.c(1.519*u,0,1.681,.026,.99,'bmBlack','Support',7)
                t.text('BOOK SHOP' if v>0 else 'COLLECTIONS',0,-.098,2.407,.246,'bmCream')
        for x,y,name in ((14.548,-30.193,'Reading Room'),(27.627,-37.502,'Information'),(18.681,29.792,'Great Court Shop')):
            x*=v
            q.b(x,y,1.463,.887,.158,2.926,'bmInk','Sign')
            q.b(x,y,2.156,.837,.175,.114,'bmWheat','Band')
            q.text(name,x,y-.083,1.932,.092,'bmCream')
            q.text('i',x,y-.083,2.584,.387,'bmCream')
    for side in (-1,1):
        x=side*30.545;y=-28.093
        q.b(x,y,.542,4.891,1.718,1.07,'bmGrit','Visitor desk',r=.014)
        q.b(x,y,1.119,4.993,1.837,.1,'bmBronze','Counter')
        q.text('Guide Desk' if side<0 else 'Information',x,y-.878,.624,.174,'bmInk')
    # Single-sided gallery plans, entrance ropes and a low, narrow stone seat.
    # Offset every item from the walkway to the central door.
    for v in(-1,1):
        a=q.sub(4.408*v,-23.492,0,.153*v)
        a.b(0,0,.027,.802,.713,.058,'bmBronze','Plan base')
        a.b(0,0,.983,.724,.181,1.931,'bmInk','Reading Room information')
        a.text('Reading Room',0,-.103,1.741,.096,'bmIvory')
        a.text('1857',0,-.103,1.597,.058,'bmIvory')
        a.b(0,-.091,1.193,.592,.023,.616,'bmOxford','Plan')
        for k in range(20):
            aa=k*tau/20;bb=aa+tau/20
            a.rod((.232*cos(aa),-.127,1.211+.232*sin(aa)),(.232*cos(bb),-.127,1.211+.232*sin(bb)),.007,'bmGilt','Plan',4)
            a.rod((.105*cos(aa),-.127,1.211+.105*sin(aa)),(.207*cos(aa),-.127,1.211+.207*sin(aa)),.004,'bmIvory','Plan',4)
        for k in range(6):a.b(0,-.103,.749-.031*k,.525,.013,.011,'bmShell','Text')
        for x in (1.838,3.481):
            q.c(v*x,-23.726,.037,.169,.07,'bmSeal','Barrier',12)
            q.c(v*x,-23.726,.541,.032,1.013,'bmSeal','Stanchion',7)
            q.c(v*x,-23.726,1.077,.057,.11,'bmBronze','Cap',8)
        q.b(v*2.648,-23.726,1.045,1.628,.041,.069,'bmInk','Belt')
        for j in (-1,1):
            a=q.sub(v*18.191,j*39.314,0,-.146*v*j)
            for k in(-1,1):a.b(1.082*k,0,.228,.217,.552,.456,'bmGrey','Foot')
            a.b(0,0,.462,3.471,.696,.138,'bmCourt','Stone seat',r=.021)
    # The Knidos Lion is much larger than the two entrance lions.
    q.b(-21.72,-31.43,.699,4.086,2.814,1.389,'bmBone','Knidos plinth')
    q.place('BM • marble lion',-21.72,-31.43,1.388,-.419,(1.174,1.369,1.279))
    for i in range(3):
        for j in range(4):
            if i==2 and j==0:continue
            x=-31.855+i*3.662;y=18.019+j*4.639
            q.c(x,y,.368,.104,.714,'bmBlack','Café pedestal',9)
            q.c(x,y,.751,.631,.056,'bmCourt','Café table',16)
            for v in (-1,1):
                q.b(x,y+.967*v,.427,.463,.457,.117,'bmSeat','Seat')
                q.b(x,y+1.174*v,.67,.462,.106,.544,'bmSeat','Back')
                for k in (-1,1):q.b(x+.172*k,y+.963*v,.18,.047,.354,.386,'bmBronze','Leg')
def build():
    flagstone()
    roof(M)
    for q,w,n in ((F.sub(0,-S,0,pi),E*2,'South'),(F.sub(0,N),E*2,'North'),
                  (F.sub(-E,(N-S)*.5,0,pi/2),N+S,'West'),(F.sub(E,(N-S)*.5,0,-pi/2),N+S,'East')):
        elevation(q,w,n)
    g.group(C+'07 / Curved public stairs')
    for v in(-1,1):stairs(v)
    cafe();cases()
    # Restrained warm reflected light under the side porticoes.
    for v in (-1,1):
        M.light('Museum | side wall',(v*28.047,-2.992,10.836),794,8.25,11.,(v*36.126,-1.411,8.449),(1.,.771,.467))
        M.light('Museum | lamp wash',(v*24.062,-34.849,7.829),383,4.33,8.,(v*34.401,-33.411,5.553),(1.,.818,.586))
    # Broad roof bounce for overcast weather.
    for x,y in ((0,-37.),(0,34.),(-29.,0),(29.,0)):
        M.light('Museum | court bounce',(x,y,17.414),1221,13.7,13.7,colour=(.84,.895,1.))

