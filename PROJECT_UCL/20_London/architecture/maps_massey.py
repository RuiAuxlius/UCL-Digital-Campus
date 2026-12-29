"""Harrie Massey Lecture Theatre. Middle blue doors under the bow off Gower Court.
The projection box is a strong constraint on both the section and seating orientation.
The old flat shell becomes the outer wall and roof of an independent volume.
"""
from maps_parts import *
import north_hotel as hotel
E28='44 No 25 Gordon Street / 06 E28 / '
F28=P.at(-3.208,-10.623,T,.119)
LOW=3.18
HIGH=9.18
RUN=(HIGH-LOW)/8.
DZ=.317
PITCH=.489
ROWS=(18,17,16,16,15,14,13,12)
def half(i):return PITCH*.5*ROWS[i]
def landing(i):return LOW+i*RUN+bend(half(min(i,7)))
def axis(i):return half(i)+.473
def prepare():
    hotel.theatre=booth
def booth(f):
    g.group(E28+'01 Projection, plant and entrance')
    low=[(-17.82,-17.25),(-5.318,-17.25),(-5.318,-3.254),(-17.82,-3.783)]
    f.poly('Lecture theatre roof',low,9.716,10.047,'stock')
    f.poly('Roof deck',low,10.048,10.136,'lead')
    for a,b in ((0,1),(2,3),(3,0)):
        q,w=edge(f,low[a],low[b])
        q.b('Theatre enclosure',0,.159,4.904,w,.326,9.859,'stock')
        q.b('Flashing',0,.0,10.056,w,.203,.156,'lead')
    a=f.at(-5.237,-10.31,T)
    a.b('Screen wall',0,.123,8.963,13.912,.296,1.877,'stock')
    a.b('Mechanical box',0,3.286,10.911,11.112,2.369,1.667,'lead')
    for j in range(9):a.b('Plant grille',0,2.081,10.272+.146*j,10.913,.134,.042,'steel')
    nodes=[(-1.632-.721*((j/27-.5)*2)**2,-17.209+j*13.082/27)for j in range(28)]
    f.poly('Cantilever',nodes+[(-5.486,-4.133),(-5.486,-17.21)],3.791,8.251,'nCast')
    for z,h,d,m in ((3.637,.113,.177,'nStone'),(3.741,.141,.061,'nCast'),(8.171,.141,.127,'nStone'),(8.339,.126,.184,'lead')):
        f.poly('Curved band',[(x+d,y)for x,y in nodes]+[(-5.52,-4.118),(-5.52,-17.209)],z,z+h,m)
    for j,(u,v) in enumerate(zip(nodes,nodes[1:])):
        b,w=edge(f,u,v)
        b.b('Panel joint',-w/2,-.004,5.994,.009,.007,4.257,'nGrout')
        if j in(1,4,7,10,13,16,19,22,25):
            b.b('Opening',0,-.022,5.913,.569,.129,.598,'nStone')
            screen(b,0,-.141,5.917,.463,.479,1,1,'steel','darkglass')
        for k in range(2):
            b.b('Precast tile',(-.25+.5*k)*w,-.021,5.979,.5*w-.009,.026,4.244,'mpIvory'if(j+2*k)%7 else 'nStone')
    for s in (-1,1):
        f.b('Return',-4.264,-10.665+6.49*s,4.172,2.346,.244,8.114,'nWash')
    # Three banks of doors, with horizontal aluminium railings.
    q=F28
    q.b('Stone fascia',.0,.0,3.197,12.861,.206,.883,'nThreshold')
    q.b('White cornice',0,-.141,2.779,12.881,.154,.084,'nCast')
    for j in range(21):
        q.b('Fascia panel',(j-10)*.609,-.118,3.196,.603,.037,.707,'mpOff' if j%4 else 'nCast')
    for i in range(3):
        d=q.at((i-1)*4.203)
        d.b('Bottom track',0,.0,.028,4.192,.177,.041,METAL)
        for side in(-1,1):
            x=side*1.545
            d.b('Steel reveal',side*2.051,.0,1.398,.14,.252,2.861,INK)
            screen(d,x,0,1.123,.927,2.204,1,1,'mpOxford','clearPane',.047)
            for h in(.173,.413,.653,.897):
                d.b('Safety rail',x,-.029,h,.939,.047,.048,'mpOxford')
            p=d.at(side*.984,.0,-side*1.484 if i==1 else .0)
            u=-side*.497
            screen(p,u,.0,1.128,.997,2.192,1,1,'mpOxford','clearPane',.061)
            for h in(.167,.412,.653,.886):
                p.b('Door rail',u,-.027,h,.937,.062,.055,'mpOxford')
            p.b('Push plate',1.702*u,-.038,1.04,.131,.031,.304,METAL,.006)
            p.b('Kick',u,.0,.107,.942,.078,.115,'mpOxford')
            p.rod('Bar',(1.709*u,.112,.963),(1.709*u,.112,1.295),.016,J)
            if i==1:
                p.b('Push',u,-.038,1.482,.253,.031,.083,'mpBottle')
                p.txt('PUSH',u,-.059,1.483,.058)
        d.b('Threshold rail',0,-.013,2.236,4.119,.126,.089,NAVY)
        screen(d,0,0,2.483,4.13,.502,4,1,NAVY,'clearPane',.043)
        d.b('Lamp',0,.619,3.216,.671,.353,.107,'mpGlow')
        d.light('Massey | vestibule',0,.883,2.891,54.,2.373,1.314)
    q.txt('HARRIE MASSEY LECTURE THEATRE',0,-.153,3.193,.184,'nSoot')
    q.b('Soffit',0,1.095,3.418,12.63,2.549,.174,WHITE)
    for j in range(3):
        q.col('Downlight',(j-1)*3.354,-.529,3.489,.101,.052,'opalWarm',12)
    for j in(-1,1):
        x=2.071*j
        q.b('Pier',x,.014,1.401,.196,.283,2.826,'nIron')
        q.col('Bollard base',x,-.373,.314,.214,.543,'mpCorn',4,.111)
        for k in range(2):
            q.col('Band',x,-.373,.336+.139*k,.162-k*.028,.025,'mpIvory',4)
    q.b('Elevated foyer',0,6.747,-.127,12.566,15.447,.264,'nSlate')
    # Keep both the inherited walk and the Physics handrail approach intact.
    for i in range(23):
        q.b('Paver',(i-11)*.539,-.456,.0,.536,.883,.039,'nRock' if i%4 else 'nThreshold')
    q.b('Apron',0,1.43,.0,12.596,2.851,.041,'mpSmoke')
    q.b('Mat',0,.835,.028,2.394,1.496,.026,'mpCharcoal')
    for i in range(15):q.b('Aluminium strip',0,.211+.091*i,.041,2.356,.014,.008,'nRock')
    q.b('Rear wall',0,2.574,2.334,9.697,.186,4.674,'nCast')
    q.b('Wall finish',0,2.434,1.737,9.706,.112,3.47,'mpIvory')
    q.b('Kick',0,2.363,.082,9.717,.046,.161,'mpFelt')
    for j in range(35):
        q.b('Oak blade',.139*(j-17),2.318,1.711,.066,.112,3.14,'mpHoney')
    q.b('UCL Theatre sign',0,2.21,1.812,4.621,.147,.974,NAVY,.012)
    q.txt('Harrie Massey',0,2.121,1.971,.313)
    q.txt('LECTURE THEATRE     /    E28',0,2.117,1.614,.157,'mpParchment')
    for j in(-1,1):
        d=q.at(3.615*j,2.355)
        d.txt('Stalls',.0,-.07,1.672,.179,INK)
        d.txt('E28',0,-.07,1.923,.107,NAVY)
        d.path('Arrow',[(j*.384,-.071,1.551),(j*.572,-.071,1.705),(j*.384,-.071,1.859)],.023,NAVY)
        d.b('Strip',0,-.082,2.461,1.859,.057,.049,'mpGold')
        d.light('Massey | lamp',0,-.781,2.797,37,1.891,.621,(0,0,1.731))
    for j in(-1,1):
        x=5.538*j
        d=q.at(x)
        d.b('Passage',0,6.621,.021,1.458,11.476,.076,'mpFelt')
        d.b('Wall lining',.752*j,6.682,3.934,.164,13.669,7.869,'mpIvory')
        d.b('Side aisle wall',-.684*j,6.186,1.139,.152,7.283,2.276,'mpIvory')
        d.b('Side return',-.684*j,8.266,2.852,.152,3.126,1.632,'mpIvory')
        d.b('Cladding',-.616*j,6.151,.697,.029,7.143,1.286,'mpSmoke')
        d.b('Soffit',0,4.506,2.292,1.498,5.437,.128,'mpIvory')
        d.b('Inset',0,8.351,2.862,1.498,3.003,.18,'mpIvory')
        d.b('Return',0,7.146,2.569,1.498,.115,.561,'mpIvory')
        for t in(2.721,5.714,8.709):
            cove(d,0,t,2.137 if t<7. else 2.732,.786,.21)
            d.light('Massey | hall',0,t,2.032 if t<7 else 2.496,29.,1.283,2.489)
        # Side-passage signs are fixed to the reveal above eye level, so
        # no part of the plate is cantilevered across the seating aisle.
        class AisleDoor(Room):
            def b(self,n,*a,**k):
                if n!='Name plate':super().b(n,*a,**k)
            def txt(self,t,x,y,z,*a,**k):
                if z>2.:super().txt(t,x,y,z,*a,**k)
        e=d.at(0,9.677)
        hall_door(AisleDoor(e.x,e.y,e.a,e.z),1.402,'Harrie Massey','E28','mpHazel',True)
        d.b('Fascia',0,9.752,2.491,1.516,.192,.584,'mpIvory')
        d.b('Backing',0,9.632,2.503,1.481,.064,.239,'mpOxford')
        d.txt('HARRIE MASSEY',0,9.582,2.528,.114)
        for n in range(3):
            a=d.at(-j*.603,3.51+n*2.263,j*T)
            notice(a.at(z=-.245 if n<2 else 0),('OPTICS','ASTRONOMY','MATERIALS')[n],1.527,11+n,'mpHague')
            a.b('Ledge',0,-.153,.796 if n<2 else 1.041,1.543,.317,.041,'mpHoney',.007)
def seat_kit():
    for i,m in enumerate(('mpPlush','mpDusk')):
        with g.prototype('E28 | seat '+str(i)):
            q=O
            q.b('Chair rail',0,0,.169,.053,.315,.344,INK)
            cushion(q,0,.013,.309,.411,.449,.081,.039,m)
            q.b('Undertray',0,.0,.299,.414,.413,.052,INK,.008)
            cushion(q,0,.202,.385,.472,.114,.68,.045,m,True)
            q.b('Edge',0,.267,1.041,.474,.049,.044,INK,.004)
            q.b('Back plate',0,.279,.714,.462,.042,.62,'mpNight',.017)
            q.b('Finished edge',-.241,.232,.716,.013,.105,.647,METAL)
            q.rod('Pivot',(-.246,.056,.279),(.246,.056,.279),.029,METAL)
            for k in(-1,1):
                x=k*.224
                q.b('Arm',x,.031,.576,.047,.313,.061,INK,.012)
                q.b('Arm pad',x,.026,.609,.048,.315,.016,m,.004)
                q.rod('Arm stay',(x,.034,.266),(x,.053,.562),.017,INK,7)
                q.b('Rib',k*.172,.306,.719,.011,.017,.561,'mpFelt')
            q.b('Number tile',0,.307,.887,.117,.016,.044,METAL,.003)
            q.b('Tile inset',0,.319,.889,.064,.004,.021,'mpCharcoal')
            for j in(-1,1):
                x=j*.198
                q.b('Foot',x,.053,.061,.06,.494,.081,INK)
                q.rod('Support',(x,.189,.053),(x,.244,.709),.027,INK,6)
                q.b('Anchor',x,.107,.017,.092,.258,.031,'mpRail')
def bend(x):return -.01875*x*x
def top(row):return (7-row)*DZ+1.424
def tiers():
    g.group(E28+'02 Curved seating and rake')
    seat_kit()
    f=F28
    # Hawkins/Brown's first-floor drawing shows eight long curved rows,
    # four small two-seat wings at each side and a detached front bench.
    # Combine that plan with the later Lecturecast inventory of 150 places.
    def platform(row,x,X,low,z,offset=None):
        y=LOW+row*RUN if offset is None else offset
        n=max(3,round((X-x)/.216))
        xys=[(v,bend(v))for v in (x+(X-x)*i/n for i in range(n+1))]
        outline=[(v,y+k)for v,k in xys]+[(v,y+RUN+k)for v,k in xys[::-1]]
        f.poly('Rake',outline,low,z-.024,'nSoot')
        f.poly('Carpet',outline,z-.025,z,'mpFelt')
    def seat(x,y,z,row,k):
        a=f.at(x,y+.311+bend(x),atan(-.0375*x),z)
        a.ins('E28 | seat '+str((row*2+k)%3==2 and 1 or 0),0,0,.0,pi)
        q=a.at(0,.364)
        q.b('Counter rail',0,.0,.676,.506,.306,.074,'mpHazel',.005)
        q.b('Writing surface',0,.0,.724,.506,.308,.038,'mpHoney',.007)
        q.b('Lip',0,.162,.697,.506,.028,.049,'mpHazel')
        if not k%2:q.b('Pillar',0,.048,.343,.047,.049,.683,INK)
        if (row*23+k)%17==1:
            u=q.at(0,.021,pi+.081,.746)
            u.b('Notebook',0,0,.012,.189,.239,.026,'mpHague',.004)
            u.b('Paper',0,0,.018,.18,.231,.019,'mpIvory')
            u.rod('Pencil',(-.046,-.113,.034),(.079,-.09,.034),.004,'mpBell',5)
    for row,n in enumerate(ROWS):
        z=top(row)+.057
        y=LOW+row*RUN;w=half(row)
        platform(row,-w,w,.008,z)
        for k in range(n):seat((k-.5*(n-1))*PITCH,y,z,row,k)
        for j in(-1,1):
            # The front stairs narrow with the curved seating. The side bays
            # are supported over the two lower passages from the blue doors.
            if 1<=row<=4:
                x=w+.951
                platform(row,*sorted((x*j,6.226*j)),2.323,z)
                for k in range(2):seat(j*(x+PITCH*(.5+k)),y,z,row,k+1)
                if row==4:
                    a=f.at(5.322*j,y+.215)
                    a.b('Wing edge',0,0,z-.035,1.717,.082,.11,'mpHazel')
                    for u in(-.717,-.221,.718):a.b('Wing post',u,.034,z+.428,.04,.04,.946,INK)
                    a.b('Rail',0,.037,z+.909,1.547,.06,.057,METAL)
            a=f.at(j*axis(row),landing(row))
            d=landing(row+1)-landing(row)
            for i in range(2):
                h=z+.5*DZ*(1-i) if row else z
                a.b('Carpet stair',0,d*(.25+.5*i),h-.198,.963,d*.5+.008,.396,'mpFelt')
                a.b('Stair nose',0,d*(.463+.5*i),h-.014,.966,.061,.036,'mpLine')
                a.b('Aisle light',j*.39,d*(.375+.5*i),h+.024,.042,.073,.034,'mpGlow')
            a.b('Row card',-j*.461,.479,z+.334,.014,.136,.128,METAL)
            a.at(-j*.452,.479,j*T).txt(str(9-row),0,-.009,z+.335,.084,INK)
            if row>4:
                x=j*(w+.932)
                b=f.at(x,y-.12)
                b.b('Raked side wall',j*(4.815-abs(x))*.5,0,z-.063,4.815-abs(x),RUN+.026,.633,'mpIvory')
                for t in (-.31,0,.31):b.b('Post',0,t,z+.484,.024,.024,.997,INK)
                b.rod('Guard',(0,-.412,z+1.069),(0,.413,z+.762),.028,METAL)
    # A detached first row faces the demonstration bench across the front.
    front=9.862
    platform(8,-3.183,3.183,.008,.134,front)
    for k in range(13):seat((k-6)*PITCH,front,.134,8,k)
    for j in (-1,1):
        d=(10.934-landing(8))/8
        a=f.at(j*axis(7),landing(8))
        for i in range(8):
            z=.06+(top(7)-.003)*(7-i)/8
            a.b('Aisle step',0,d*(i+.5),z*.501,.954,d+.004,z,'mpFelt')
            a.b('Nose',0,d*(i+.89),z-.009,.954,.041,.022,'mpLine')
        f.b('Outer reveal',j*6.197,4.276,5.402,.122,4.856,5.998,'mpIvory')
        f.b('Lining',5.482*j,6.764,5.403,1.546,.116,6.119,'mpIvory')
        f.b('Upper lining',j*4.872,8.197,5.742,.224,3.006,5.995,'mpIvory')
        f.b('Rake apron',j*4.346,7.682,.68,.829,3.388,1.359,'mpFelt')
    assert sum(ROWS)+4*4+13==150
    # Close the underside of the rear row without bringing the surface through the foyer.
    f.b('Rear sill',0,2.569,3.654,9.669,.318,.344,'mpFelt')
def gallery():
    g.group(E28+'03 Acoustic lining and presentation')
    f=F28
    f.b('Stage',0,12.33,-.037,12.388,3.649,.194,'mpSmoke')
    f.b('Projection plane',0,14.086,4.206,12.317,.173,8.419,'mpIvory')
    f.b('Kick rail',0,13.969,.143,12.318,.121,.192,'mpHazel')
    for j in(-1,1):
        q=f.at(j*5.42,13.892)
        for k in range(12):q.b('Timber flute',.098*(k-5.5),0,3.918,.083,.151,7.735,'mpHazel' if k%3 else 'mpHoney')
        q.b('Column speaker',-.742*j,-.123,3.772,.433,.371,1.328,INK,.015)
        q.b('Mesh',-.742*j,-.353,3.778,.363,.186,1.205,'mpFelt',.009)
        q.b('UCL',-.742*j,-.451,3.223,.071,.014,.046,METAL)
        for i in range(23):
            a=f.at(j*(6.066+.031*sin(i*1.513)),2.776+.167*i)
            a.b('Folds',0,0,5.996,.087,.214,4.418,'mpHazel' if i%2 else 'mpSmoke',.018)
        for y in(7.211,9.207):
            a=f.at(4.717*j,y,-j*T)
            a.rod('Sconce',(0,0,4.043),(0,-.111,4.043),.244,WHITE,22)
            a.rod('Centre',(0,-.115,4.043),(0,-.119,4.043),.191,'mpGlow',22)
            a.light('Massey | sconce',0,-.376,4.178,14,.51,.566,(0,.0,4.076))
    f.b('Rear perforated wall',0,2.426,5.899,9.521,.207,5.097,'mpHazel')
    for j in range(62):
        x=(j-30.5)*.151
        f.b('Oak wall flute',x,2.571,5.942,.063,.071,4.714,'mpBeech' if j%3 else 'mpHoney')
    for i in range(3):
        q=f.at((i-1)*1.854,2.719,pi)
        q.b('Projection reveal',0,.0,5.491,1.336,.241,.833,'mpSmoke')
        screen(q,0,-.134,5.491,1.225,.731,1,1,INK,'darkglass')
        if i==1:q.rod('Projection lens',(0,-.012,5.417),(0,-.166,5.417),.111,'mpRail',24)
    f.b('Acoustic ceiling',0,8.512,8.391,12.562,11.935,.297,'mpWhite')
    f.b('Rear plenum',0,5.154,7.966,9.913,5.583,.578,'mpParchment')
    for i in range(8):
        y=3.119+i*1.431
        z=7.559 if y<7.954 else 8.162
        f.b('Acoustic panel',0,y,z,9.671,1.372,.154,'mpIvory' if i%2 else 'mpParchment')
        for k in range(5):
            x=(k-2)*2.191
            f.col('Spot',x,y,z-.084,.118,.071,WHITE,12)
            f.col('Lamp',x,y,z-.121,.086,.017,'mpGlow',12)
        if i%2:
            for j in(-1,1):
                f.light('Massey | white light',j*2.377,y,z-.61,119.,3.216,2.687,(j*2.177,y+.336,1.912),(.957,.976,1.))
                cove(f,j*2.363,y-.267,z-.108,3.246,.064)
                f.b('Diffuser',3.968*j,y+.241,z-.096,1.285,.259,.038,'nRock')
                for n in range(4):f.b('Vent blade',3.968*j,y+.164+n*.049,z-.132,1.215,.027,.031,'mpRail')
    # A small teaching example measured in SI units, rather than a photograph.
    f.b('Projection casing',0,13.643,6.997,8.121,.371,.351,'mpCharcoal')
    f.b('Border',0,13.714,4.689,7.986,.088,4.713,INK,.014)
    f.b('Screen',0,13.644,4.671,7.736,.041,4.401,'mpNight')
    h=f.at(0,13.601)
    h.b('Faculty colour',0,-.005,6.366,7.735,.036,1.024,'mpHague')
    h.txt('UCL',3.126,-.051,6.387,.714,'mpIvory')
    h.txt('Physics & Astronomy',-2.05,-.051,6.443,.308,'mpIvory')
    h.txt('UNDERGRADUATE   /   CLASSICAL MECHANICS',-2.091,-.053,6.138,.132,'mpDisplay')
    h.txt('Angular momentum',-1.866,-.061,5.211,.372,'mpIce')
    h.txt('L  =  I',-2.387,-.076,4.42,.574,'mpWave')
    for i in range(2):
        h.path('Omega',[(-1.652+i*.303+.158*cos(.841*pi+j*1.339*pi/21),-.08,4.439+.183*sin(.841*pi+j*1.339*pi/21))for j in range(22)],.024,'mpWave',6)
    h.txt('Angular speed     /    rad / s',-2.001,-.075,3.417,.198,'mpIce')
    h.txt('E28   ·   HARRIE MASSEY LECTURE THEATRE',-1.917,-.061,2.77,.128,'mpDisplay')
    q=h.at(1.663)
    for n in range(3):
        a=n*.574
        q.path('Orbit',[(1.195*cos(tau*i/55),-.047-.014*n,4.089+.436*sin(tau*i/55+a))for i in range(56)],.012,'mpWave'if n==0 else 'mpDisplay')
    q.rod('Axis',(-.447,-.171,2.876),(.41,-.171,5.448),.022,'mpIce')
    q.shape('Arrow',[(.451,5.596),(.257,5.366),(.468,5.302)],-.184,-.149,'mpIce')
    q.rod('Centre',(0,-.122,4.119),(0,-.17,4.119),.169,'mpGlow',17)
    f.light('Massey | screen',0,13.138,4.666,137.,6.427,2.911,(0,13.771,4.679),(.779,.887,1.))
    for j in(-1,1):
        f.light('Massey | stage',3.182*j,11.428,6.048,155.,3.241,1.448,(2.11*j,12.548,1.281))
    clock(f.at(4.351,13.975),2.459)
def bench():
    g.group(E28+'04 Demonstration bench and momentum wheel')
    f=F28.at(.0,12.039,z=.06)
    f.b('Plinth',0,0,.088,5.124,.793,.167,'mpCharcoal')
    f.b('Demonstration desk',0,0,.534,5.421,.901,.831,'mpHoney',.007)
    for j in range(4):
        p=f.at((j-1.5)*1.332)
        p.b('Front panel',0,-.463,.54,1.308,.032,.732,'mpBeech',.005)
        for i in range(3):
            p.b('Drawer',0,.461,.299+.237*i,1.308,.042,.221,'mpHazel')
            p.b('Pull',0,.491,.326+.237*i,.196,.039,.024,METAL)
    f.b('Worktop',0,0,1.027,5.562,1.032,.128,INK,.009)
    s=f.at(0,-.492)
    s.b('Tablet',0,-.041,.576,1.892,.078,.704,'mpOxford')
    s.txt('UCL',.431,-.086,.579,.543,'mpIvory')
    s.txt('Physics',-.474,-.087,.651,.142)
    s.txt('& Astronomy',-.473,-.087,.476,.106)
    podium(F28,-3.61,12.213,.061,'mpRail')
    f.ins('Tutorial • stack of books',-1.774,.033,1.096,.105)
    f.b('Turntable',-.683,.023,1.133,.541,.489,.079,METAL,.018)
    f.col('Bearing',-.683,.023,1.193,.084,.143,J)
    for j in(-1,1):
        x=-.683+j*.156
        f.rod('Yoke',(x,.023,1.221),(x,.034,1.732),.026,J)
        f.rod('Fork',(-.683,.023,1.224),(x,.025,1.223),.027,INK)
    f.rod('Axle',(-.987,.036,1.738),(-.398,.036,1.738),.022,METAL)
    for s in range(28):
        a=s*tau/28;b=(s+1)*tau/28
        def k(t,r):return (-.683,.036+r*cos(t),1.738+r*sin(t))
        f.rod('Rim',k(a,.357),k(b,.357),.036,'mpBell',8)
        f.rod('Metal rim',k(a,.32),k(b,.32),.013,METAL,6)
        f.rod('Spoke',k(a,.319),(-.684+(-1)**s*.053,.033,1.738),.003,METAL,4)
    f.b('Phone',1.932,-.171,1.113,.091,.174,.029,INK,.006,.31)
    f.ins('Physics • oscilloscope',1.119,.0,1.098,.177)
    f.path('Cable',[(1.046,.178,1.284),(.821,.267,1.148),(.561,.281,1.103),(.272,.228,1.1),(.055,.137,1.104)],.008,'mpBell')
    f.rod('Gooseneck',(-2.319,.111,1.079),(-2.356,.336,1.493),.012,INK)
    f.rod('Microphone',(-2.356,.336,1.493),(-2.358,.439,1.569),.026,INK)
def views():
    g.group(E28+'05 Walks')
    f=F28
    cam(P,1400,'Gower Court | three banks of blue doors',(1.191,-15.286,1.661),(-3.382,-9.436,1.714),17.946,.047,-.118)
    cam(f,1401,'Gower Court | central entrance',(.0,-4.394,1.623),(.0,.247,1.618),19.827,.013,-.175)
    cam(f,1402,'Harrie Massey | inside the west door',(.004,.086,1.688),(.003,2.206,1.679),13.846,.013)
    cam(f,1403,'E28 | into the theatre',(-5.508,11.074,1.712),(.072,11.518,2.596),15.036,.067,-.235)
    cam(f,1404,'E28 | inclined blue seating',(-4.193,11.059,1.713),(.489,5.709,2.506),17.479,.016,-.397)
    cam(f,1405,'E28 | back row',(.013,3.694,5.306),(.0,12.03,2.93),18.432,.021,-.329)
    cam(f,1406,'E28 | angular momentum',(-2.889,10.838,1.729),(-.37,12.029,1.581),29.617,-.016,-.282)
    cam(f,1407,'E28 | projector',(1.332,13.083,1.809),(.0,4.134,3.077),18.874,.036,-.195)
    cam(f,1408,'E28 | lateral aisle',(4.591,3.356,5.029),(1.886,12.351,2.06),17.328,.082,-.277)
    cam(f,1409,'E28 | lecturer at the bench',(-.138,10.649,1.702),(1.871,12.174,1.457),27.392,.016,-.341)
    approach=[(.0,-4.135,-.073),(.0,-1.139,-.079),(.0,-.752,.008),(.0,-.037,.027),(.0,.958,.019),(-.658,1.432,.019),(-3.928,1.476,.019),(-4.914,1.681,.019),(-5.443,2.011,.021),(-5.551,2.864,.044),(-5.555,6.591,.052),(-5.541,9.712,.053),(-5.52,10.34,.057),(-5.329,10.818,.058),(-4.91,11.119,.06),(-4.297,11.153,.06)]
    f.walk('Harrie Massey | middle doors to the front row',approach)
    f.walk('Harrie Massey | demonstration and momentum wheel',[approach[-1],(-3.219,11.071,.06),(-1.917,10.963,.06),(-.75,10.961,.06),(.422,10.968,.06),(2.881,11.097,.06),(3.237,11.571,.06),(3.314,12.438,.06),(2.964,13.136,.06),(1.79,13.256,.06),(.137,13.243,.06)])
    up=[approach[-1],(-3.658,11.071,.06),(-axis(7),10.918,.068),(-axis(7),landing(8),top(7)+.001)]
    up.extend((-axis(i),landing(i)+RUN*.507,top(i)+.057)for i in range(7,-1,-1))
    f.walk('Harrie Massey | up the curved tiers',up)
def build():
    tiers();gallery();bench();views()
