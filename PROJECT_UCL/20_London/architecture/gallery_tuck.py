"""Gustave Tuck Lecture Theatre. Curved oak benches on a raked floor,
two-step speaker's platform, lantern, projection booth and plaster vault."""
from gallery_common import *
from gallery_scandinavian import shell,soffit,TUCK
ZONE='62 Wilkins / 07 Gustave Tuck / '
def oakdoor(f,open=True):
    frame(f,0,0,1.191,2.082,.208,2.399,.087,'glAsh',.007,bottom=False)
    for s in(-1,1):
        p=f.at(s*.928,0,-1.517*s if open else 0)
        x=-s*.465
        p.b('Veneer',x,0,1.127,.921,.084,2.266,'glWax',.008)
        frame(p,x,-.047,1.117,.778,.029,2.017,.037,'glReaders',.007)
        p.rod('Porthole',(x,-.073,1.546),(x,.068,1.546),.169,'glInk',20)
        p.rod('Glazing',(x,-.101,1.546),(x,.076,1.546),.131,'glass',20)
        p.b('Kick',x,-.059,.12,.854,.049,.212,J,.002)
        p.rod('Pull',(x-.32*s,-.109,1.078),(x-.32*s,-.109,1.524),.021,J)
        for z in(1.072,1.53):p.rod('Return',(x-.32*s,-.116,z),(x-.32*s,.063,z),.019,J)
def shell_room():
    f=TUCK
    g.group(ZONE+'Entry and dais')
    shell(f,6.218,7.637,7.223,9.971,7.588)
    f.slab('Floor',-6.306,6.249,-.011,15.299,-.491,.0,'glGrey')
    f.b('Back',0,15.183,3.702,12.478,.17,7.451,'glLatex')
    f.b('Front',0,.051,3.701,12.478,.187,7.449,'glLatex')
    f.b('Side',6.137,7.631,3.702,.217,15.439,7.491,'glLatex')
    p=f.at(-6.168,3.485,-T)
    p.wall(-11.711,3.607,0,0,7.262,'glLatex',[(0,1.914,2.353)],.187)
    oakdoor(p)
    for j in range(3):
        y=-1.331+.319*j
        p.b('Landing steps',0,y,.157*(j-2)-.078,2.194,.324,.157,'glWax')
        p.b('Contrast',0,y-.149,.157*(j-2),2.219,.034,.008,'glGilt')
    p.b('Threshold',0,-.248,-.123,2.191,.636,.249,'glWax')
    for s in(-1,1):
        p.rod('Step rail',(s*1.046,-1.489,.63),(s*1.046,-.412,1.021),.041,'glAsh')
        for i in range(3):p.col('Newel',s*1.046,-1.365+.44*i,.157*(i-2)+.484,.024,.97,'glInk')
        p.b('Light fitting',s*1.522,-.133,2.043,.397,.137,.072,J)
        p.b('Sconce',s*1.522,-.14,2.088,.359,.094,.076,'glStrip')
    board(p,0,-.137,2.49,2.764,.259,'Gustave Tuck Lecture Theatre',.119,'glWalnut')
    p.light('Tuck | landing',0,-1.388,2.348,27.,1.816,1.613,(0,0,1.144))
    q=f.at(0,.334,pi)
    q.b('Screen',0,-.129,2.112,4.517,.246,3.291,'glCoffin')
    frame(q,0,-.143,2.161,4.989,.361,3.76,.257,'glReaders',.016)
    q.b('Canopy',0,-.314,4.064,5.221,.433,.244,'glWalnut',.011)
    q.b('Fascia',0,-.396,3.911,5.011,.171,.159,'glAsh')
    q.txt('GUSTAVE    TUCK    LECTURE    THEATRE',0,-.49,3.912,.096,'glParchment')
    for s in(-1,1):
        f.b('Dado',s*4.088,.217,.127,3.607,.14,.259,'glAsh')
        oakdoor(f.at(s*4.689,.239,pi),False)
        f.b('Vent',s*5.13,.227,3.39,.718,.143,.744,'glGalvanized')
        for j in range(11):f.b('Louvre',s*5.13,.317,3.096+j*.058,.642,.031,.019,J)
        f.ins('W · chair 0',s*2.576,1.416,.319,-.32*s)
    # Scalloped ends and two 16 cm steps, as in the published accessibility guide.
    for i in range(2):
        r=3.738-.349*i
        pts=[(-r,.143),(r,.143)]+[(r*(1-2*j/40),2.463+.374*sin(j*pi/40))for j in range(41)]
        f.poly('Dais',pts,.16*i,.16*(i+1),'glReaders')
        p=[(x,y-.041) for x,y in pts[2:]]
        f.poly('Dais covering',[(-r+.054,.186),(r-.054,.186)]+p,.16*(i+1),.16*(i+1)+.01,'glGrey')
    p=f.at(0,2.274,pi,.329)
    p.b('Lectern',0,0,.496,3.631,.792,.963,'glWax',.02)
    p.b('Desktop',0,0,.981,3.689,.843,.061,'glCoffin',.012)
    p.b('Infill',0,-.403,.763,3.658,.105,.431,'glReaders')
    for x in(-1.632,-.636):
        frame(p,x,-.463,.46,.91,.063,.72,.026,'glAsh')
    p.ins('Tutorial • desktop PC',1.146,-.041,1.009,pi)
    p.rod('Gooseneck',(-.499,0,1.009),(-.497,.136,1.362),.014,'glInk')
    p.rod('Microphone',(-.499,.134,1.379),(-.499,.236,1.424),.027,'glInk')
    f.light('Tuck | lectern wash',0,3.279,4.319,181.,4.246,2.089,(0,1.937,.951))
def tiers():
    g.group(ZONE+'Curved oak benches')
    f=TUCK
    # Seating runs on broad arcs. Both aisles use two shallow risers per row.
    for j in range(10):
        y=4.979+.941*j;z=.304*j
        f.b('Terrace',0,y+.331,.5*z-.028,12.017,.946,.056+z,'glGrey')
        for a,b in ((-4.521,4.521),):
            def p(u,t):return (u,y+t-.033*(u*u))
            def curved(n,u,v,t,d,h,H,m,k=32):
                pts=[p(u+(v-u)*j/k,t)for j in range(k+1)]
                f.poly(n,pts+[(x,y+d)for x,y in pts[::-1]],h,H,m)
            curved('Curved dais',a,b,-.28,.948,z-.413,z,'glAsh')
            curved('Seat',a,b,.274,.406,z+.412,z+.487,'glInk')
            curved('Bench back',a,b,.665,.097,z+.012,z+.968,'glWax')
            curved('Rail',a-.014,b+.014,.636,.166,z+.957,z+1.004,'glReaders')
            curved('Writing ledge',a,b,-.245,.217,z+.739,z+.787,'glMaple')
            curved('Apron',a,b,-.217,.112,z+.016,z+.739,'glWax')
            curved('Book trough',a,b,-.172,.191,z+.477,z+.519,'glAsh')
            for n in range(52):
                x=a+(n+.5)*(b-a)/52
                xx,yy=p(x,.663)
                f.b('Panelling',xx,yy,z+.614,.015,.025,.682,'glAsh',r=-.066*x)
                f.b('Panelling',xx,yy-.888,z+.394,.017,.025,.677,'glAsh',r=-.066*x)
                if n%4==0:
                    f.b('Seat bracket',xx,yy-.188,z+.217,.06,.384,.415,'glAsh',r=-.066*x)
                    f.b('Fascia',xx,yy-.899,z+.372,.092,.046,.711,'glReaders',r=-.066*x)
            for s in(-1,1):
                x=4.498*s;k=y-.033*x*x
                f.b('Armrest',x,k+.311,z+.364,.093,.748,.728,'glWax',.007)
                f.b('Scroll',x,k+.331,z+.756,.116,.802,.089,'glMaple',.013)
                for v in(0,1):
                    t=z+.152*v
                    S=k-.161+.4705*v
                    f.b('Stair',s*5.274,S,t-.218,1.359,.471,.436,'glGrey')
                    f.b('Nosing',s*5.274,S-.208,t,1.348,.056,.018,'glMaple')
    f.b('Rear landing',0,14.546,1.52,12.21,1.241,3.041,'glGrey')
def ceiling():
    f=TUCK;g.group(ZONE+'Lantern and coves')
    c=7.607;r=4.936;z=6.516
    for x,X in ((-6.271,-r),(r,6.271)):f.slab('Border',x,X,.01,15.331,z,z+.126,'glCove')
    for a,b in ((0,c-r),(c+r,15.264)):f.slab('Cove',-r,r,a,b,z,z+.196,'glCove')
    p=f.at(0,c)
    soffit(p,r,z,1.736,True)
    from gallery_cast import face
    # A continuous arcaded cornice in front of the passages. The wall
    # medallion in the guide spans the centre of the high, rear opening.
    r=4.793
    for i in range(4):
        q=p.at(a=i*T);u=q.at(0,r)
        arc=[(r*(j/24-1.),5.192+.571*(1.-(j/24-1.)**2))for j in range(49)]
        u.shape('Plaster spandrel',arc+[(r,6.473),(-r,6.473)],-.087,.188,'glCove')
        for off,k,m in ((.084,.038,'glBone'),(.008,.036,'glGalvanized'),(.199,.023,'glStrip')):
            u.path('Architrave',[(a,-.106,b+off)for a,b in arc],k,m,8)
        for j in range(-4,5):
            x=j*1.066;h=5.191+.571*(1.-(x/r)**2)
            u.b('Cap',x,0,h-.041,.192,.244,.048,'glGalvanized')
            for t in(-1,1):
                u.col('Light',x+t*.052,-.019,h-.075,.037,.028,'glLED',10)
        for sign in (-1,1):
            u.b('Impost',sign*r,.024,5.046,.278,.322,.179,'glBone')
            u.b('Pier',sign*r,.017,2.519,.227,.257,5.038,'glCove')
            if i==2:u.b('Skirting',sign*r,.017,.096,.257,.327,.191,'glWalnut')
        if i==0:
            u.rod('Medallion',(0,0,6.029),(0,-.129,6.029),.234,'glGilt',33)
            u.rod('Relief',(0,-.125,6.029),(0,-.139,6.029),.214,'glGrey',33)
            face(u.at(0,-.156,.629,6.051),.839,'glGalvanized',False)
            u.b('Pedestal',0,-.187,5.938,.177,.057,.051,'glGalvanized')
            u.b('Beam',0,1.239,5.923,9.691,2.584,.274,'glCove')
        u.light('Tuck | seats',0,-.353,5.391,96.,4.372,2.691,(0,-1.213,1.273))
        u.light('Tuck | archlight',0,-.626,5.626,21.,4.883,.254,(0,.0,6.212),(1.,.671,.331))
    # Shallow panelled canopy at the head of the theatre.
    q=f.at(0,2.251,pi)
    q.b('Overstage',0,.97,5.444,9.661,2.523,1.402,'glCove')
    q.b('Overstage moulding',0,-.362,4.764,9.723,.161,.154,'glBone')
    for j in range(13):
        frame(q,(j-6)*.701,-.334,5.247,.669,.074,.749,.055,'glBone',.005)
    for side in(-1,1):
        q=f.at(side*5.913,12.717,-side*T)
        daylight(q,0,0,4.479,1.217,1.238,2)
        q.light('Tuck | side window',0,-.209,4.326,39.,1.186,1.104,(0,-2.807,3.673),(.589,.751,1.))
        q.b('Upper landing post',-.671*side,.064,3.173,.161,.168,2.118,'glCove')
    q=f.at(0,14.831)
    q.b('Reflector',0,-.123,4.797,5.089,.264,.146,'glBone')
    q.b('Light',0,-.278,4.873,4.983,.083,.058,'glStrip')
    q.light('Tuck | rear strip',0,-.557,4.799,22.,4.434,.328,(0,.061,5.167))
    for i in range(3):
        f.light('Tuck | woodwork',0,3.42+3.031*i,2.132+.819*i,58.,4.138,1.529,(0,5.914+3.031*i,.612+.818*i),(1.,.819,.636))
    for s in(-1,1):
        p=f.at(s*5.876,6.597,-s*T)
        for i in(-1,1):
            a=i*3.934
            p.b('Speaker',a,0,4.719,.309,.331,.571,'glInk',.017)
            p.b('Foot',a,.101,4.066,3.503,.403,.082,'glGrey')
            p.b('Lamp',a,-.118,4.061,3.376,.074,.059,'glStrip')
            p.light('Tuck | wall light',a,-.452,4.061,69.,3.447,1.064,(a,-3.194,2.191),(.804,.887,1.))
        p.b('Pier',0,.053,3.141,.501,.392,6.447,'glCove')
        f.b('Skirting',s*5.972,2.169,.094,.174,4.151,.19,'glWalnut')
        f.b('Ventilation',s*5.969,1.211,1.674,.099,1.493,.589,'glBone')
        for i in range(8):f.b('Slat',s*5.891,1.203,1.419+.067*i,.05,1.422,.024,'glGrey')
def theatre():
    shell_room();tiers();ceiling()
def views():
    f=TUCK
    f.cam(725,'Gustave Tuck · oak benches beneath the lantern',(1.041,12.283,4.312),(.085,3.477,4.252),16.017)
    f.cam(811,'Gustave Tuck · the entrance',(-9.324,3.614,1.161),(-4.112,3.516,1.408),18.123)
    f.cam(812,'Gustave Tuck · from the platform',(.326,1.437,1.948),(.136,9.618,4.388),17.817)
    f.cam(813,'Gustave Tuck · aisle',(-5.236,5.839,1.969),(1.356,8.429,2.712),19.728)
    f.walk('Gustave Tuck • from the History corridor',[(-10.026,8.31,-.471),(-9.119,8.16,-.471),(-8.642,7.691,-.471),(-8.573,4.648,-.471),(-8.443,3.873,-.471),(-8.11,3.521,-.471),(-7.707,3.488,-.471),(-6.738,3.485,0),(-6.146,3.485,0),(-5.224,3.485,0),(-4.691,3.534,0),(-3.271,3.796,0),(-.006,3.803,0)])
