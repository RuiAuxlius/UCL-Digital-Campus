"""The 2008 courtyard insertion, teaching commons and residential garden.
Common-room functions follow the 2026 Estates tour. Room positions are inferred.
"""
from ramsay_parts import *
from ramsay_london import arrival,library,booth
D=PRE+'05 Ian Baker House / '
L=.215
def mass():
    group(D+'Eight storeys • Levitt Bernstein')
    sl(-15.781,16.029,23.244,34.259,3.492,22.482,'stockHouse','Courtyard insertion')
    sl(-15.812,-9.341,20.763,23.438,.06,22.671,'stockBaker','End')
    sl(-15.853,-10.315,23.39,34.239,.046,3.996,'stockBaker','Return')
    sl(9.513,14.387,20.974,24.119,5.721,22.74,'rhWhite','Stair fin')
    sl(14.497,18.41,27.447,34.261,.047,22.113,'stockBaker','Return')
    f=face(-.562,23.212)
    for i in range(3):
        with kit('RH • Baker '+str(i)):
            q=Face(0,0)
            grid(q,1.932,1.829,0,.09,1,4,'rhDark',('windowTeal','windowDorm','glowRoom')[i],.067,.039,.072)
            q.b(-.347,.131,0,.073,.091,1.816,'rhSteel','Meeting stile')
            q.b(.247,.129,.071,1.097,.014,1.514,'windowDorm' if i!=2 else 'glowRoom','Blind')
            if i==1:
                for j in range(6):q.b(0,.158,.789-j*.034,1.827,.029,.019,'rhGalv','Blind slat')
            for s in (-1,1):
                q.b(s*1.019,.142,0,.126,.342,1.979,'stockTruffle','Masonry return')
                q.b(0,.147,s*.989,2.134,.298,.119,'stockTruffle','Cill')
            q.b(0,.167,-.936,1.868,.396,.097,'rhDark','Window pan')
    for i in range(5):
        z=7.235+i*2.929
        for j in range(9):
            if j<2:q=face(-14.164+j*2.973,20.691)
            else:q=face(-8.153+(j-2)*2.695,23.19)
            snap(q,'RH • Baker '+str((j*3+i*2+i*j)%11%3),0,0,z)
        for j in range(10):snap(face(-13.992+j*3.097,34.329,pi),'RH • Baker '+str((i+j)%3),0,0,z)
    for i in range(7):
        q=face(16.037,25.128,H)
        if i>1:grid(q,3.966,1.773,1.657+i*2.906,.124,4,2,'rhDark','windowTeal',.063,.033)
    grid(face(9.962,20.799),1.334,15.764,13.748,.092,2,12,'rhDark','windowTeal')
    grid(face(-.342,23.127),19.365,1.789,21.457,.217,15,2,'rhDark','windowTeal',.119,.073)
    grid(face(-12.692,20.658),6.349,1.789,21.457,.11,5,2,'rhDark','windowGrey')
    sl(-15.926,14.662,20.792,34.274,22.32,23.114,'rhWhite','Rim')
    sl(-15.817,15.89,20.821,34.106,23.121,23.286,'rhGrit','Brown roof')
    for u in (-14.279,-11.034):
        for i in range(2):grid(face(u,20.68),.689,1.4,1.813+2.687*i,.106,1,2,'rhDark','windowGrey')
    p=face(-.171,34.336,pi)
    grid(p,31.006,1.812,21.41,.09,21,2,'rhDark','windowTeal')
    p.b(0,.097,22.747,31.561,.261,.695,'rhWhite','Capping')
    for i in range(10):grid(p.offset((i-4.5)*3.074),1.466,1.102,4.658,.082,2,1,'rhDark','windowBed')
    # Two-storey stone plinth and sheltered arrival.
    for a,b in ((-9.386,5.374),(9.315,15.986)):
        sl(a,b,23.031,23.379,3.377,5.827,'stoneRim','Stone base')
        n=round((b-a)/2.805)
        for j in range(n):grid(face(a+(b-a)*(j+.5)/n,22.978),.772,1.41,4.619,.111,1,2,'rhDark','windowTeal')
        for j in range(5):
            sl(a,b,23.019,23.044,3.518+j*.441,3.528+j*.441,'rhSand','Joint')
    grid(face(7.296,23.002),3.877,2.398,4.634,.131,3,2,'rhDark','windowTeal')
    p=face(7.38,23.197)
    for s in (-1,1):
        p.b(2.107*s,1.061,2.978,.412,2.307,5.767,'stockHouse','Door cheek')
        grid(p.offset(1.44*s),.846,2.803,1.685,.137,1,3,'rhDark','windowDorm')
    p.b(0,1.08,3.352,4.418,2.766,.308,'rhDark','Canopy')
    p.b(0,1.076,5.881,4.971,2.529,.312,'stockHouse','Lintel')
    plaque(p,0,2.477,3.342,3.822,.294,'IAN   BAKER   HOUSE',.147,'rhInk')
    glazed(p,1.891,2.706,L,True,'rhSteel')
    grid(p,3.971,.319,3.033,.08,5,1,'rhDark','windowTeal')
    plaque_board(p,-1.658,.21,L+1.495,.494,.761)
    for j in (-1,1):
        cyl('Downlight',p.p(j,1.364,3.189),.106,.023,'opalWarm',11)
    lamp(7.42,21.769,3.134,63,2.444,1.133)
    shot(752,'Ian Baker House • 2008',(-9.428,11.409,2.617),(1.744,23.119,8.736),16.18)
def shared():
    group(D+'Common rooms • the library')
    sl(.65,15.972,23.208,34.16,.023,L,'carpetGrey')
    sl(.622,15.969,23.236,34.279,3.327,3.645,'wallIvory')
    sl(.551,.764,23.199,34.316,L,3.51)
    sl(14.439,14.656,23.219,34.331,L,3.51)
    sl(.634,5.526,23.136,23.316,L,3.49,'stoneRim')
    sl(9.335,15.982,23.127,23.324,L,3.487,'stoneRim')
    for i in range(4):
        u=(1.864,4.178,11.081,13.991)[i]
        grid(face(u,23.067),.892,1.518,1.849,.137,1,2,'rhDark','windowTeal')
    sl(.636,14.457,34.106,34.341,L,1.067,'stoneMaple')
    sl(.662,14.456,34.106,34.334,2.961,3.617,'stockBaker')
    for j in range(4):
        u=2.415+j*3.428
        grid(face(u,34.192,pi),3.464,1.929,2.012,.033,4,2,'rhDark','clearPane')
        P.b(u,-33.98,1.033,3.482,.437,.086,'oakLight','Sill')
    sl(7.497,7.746,26.303,34.293,L,3.396)
    for x,X in ((.682,4.271),(6.039,8.765),(10.501,14.493)):
        sl(x,X,26.21,26.401,L,3.545)
        P.b((x+X)/2,-26.181,L+.086,X-x,.083,.151,'oakMid','Base')
    for x,s in ((5.182,'Library'),(9.621,'Computer room')):
        p=face(x,26.282)
        p.b(0,0,2.969,1.866,.178,.891,'wallIvory','Header')
        for i in (-1,1):p.b(i*.817,0,L+1.189,.131,.186,2.378,'oakMid','Jamb')
        plaque(p,0,.183,2.882,1.756,.299,s,.121,'rhBlue')
    library(face(1.037,30.002,H),2.185,L)
    library(face(1.037,27.748,H),2.184,L)
    library(face(2.501,26.686,pi),2.341,L)
    q=face(7.413,31.308,-H)
    q.b(0,.081,1.729,3.783,.112,1.438,'rhGalv','Whiteboard')
    q.b(0,.161,1.727,3.702,.064,1.329,'wallIvory','Board')
    q.b(0,.264,1.047,3.644,.219,.062,'rhGalv','Tray')
    for i in range(3):q.b(.523+i*.188,.311,1.091,.16,.022,.027,('rhBlue','rhCoral','rhDark')[i],'Pen')
    for i in (-1,1):
        for j in (-1,1):
            q=face(3.659+i*.667,30.916+j*.392,0 if j<0 else pi)
            snap(q,'RH • desk',0,0,L)
            for k in (-1,1):snap(q.offset(k*.337,.623,pi),'RH • chair '+('rhCoral' if j>0 else 'rhDusk'),0,0,L)
    booth(face(2.593,33.613),2.374,L,'rhDusk','rhLime',.932)
    snap(face(6.688,33.577),'RH • barrel',0,0,L)
    # Covered lobby, acoustic wall and student machine desks.
    plaque_board(face(1.066,23.84,H),.363,.033,1.851,1.253,.887)
    p=face(5.22,23.376,pi)
    booth(p.offset(1.351,.407),2.497,L,'rhDusk','rhLime',1.083)
    grid(face(14.37,24.65,-H),1.573,1.913,1.793,.033,3,2,'sash','windowGrey')
    for i in range(3):
        for j in (-1,1):
            x=11.014+i*1.333
            q=face(x,29.36+.397*j,0 if j<0 else pi)
            snap(q,'RH • desk',0,0,L)
            snap(q.offset(0,.716,pi),'RH • chair rhOcean',0,0,L)
            monitor(q,.038,-.01,L+.773,.553)
            q.b(.521,.013,L+.299,.236,.436,.521,'rhDark','PC')
        q=face(x,33.47)
        snap(q,'RH • desk',0,0,L)
        monitor(q,0,0,L+.774)
        snap(q.offset(0,.714,pi),'RH • chair rhBottle',0,0,L)
    lights(1.619,14.177,23.613,26.223,3.328,4,1,.767,.239,89)
    lights(1.317,7.337,26.82,33.863,3.328,2,3,.963,.233,181)
    lights(7.882,14.041,26.77,33.844,3.328,2,3,.963,.233,178)
    for x in (4.022,11.083):lamp(x,33.58,2.68,206,4.944,.873,(x,31.317,.937),(.809,.86,1))
    shot(753,'Ian Baker House • entrance lobby',(8.741,23.814,1.763),(5.362,26.28,1.708),18.2)
    shot(754,'Ramsay • the library',(6.873,32.752,1.95),(2.976,29.724,1.284),18.89)
    shot(755,'Ramsay • computer study',(8.468,27.489,1.844),(12.128,30.899,1.251),18.778)
def music():
    group(D+'Music room • upright piano')
    sl(-10.497,-2.601,23.122,34.248,.026,L,'carpetGrey')
    sl(-10.591,-2.581,23.109,34.17,3.261,3.648)
    sl(-10.637,-10.255,23.234,34.251,L,3.433)
    sl(-2.819,-2.552,23.224,34.369,L,3.481,'stoneMaple')
    sl(-10.506,-2.651,34.043,34.304,L,3.59)
    sl(-10.452,-7.549,23.104,23.407,L,3.469,'stoneMaple')
    sl(-6.114,-2.724,23.097,23.397,L,3.495,'stoneMaple')
    sl(-7.673,-6.006,23.124,23.406,2.453,3.49,'stoneMaple')
    f=face(-6.858,23.151)
    glazed(f,1.36,2.23,L,True,'rhDark')
    plaque(f,0,.154,2.704,1.259,.241,'Music Room',.106)
    for i in (-1,1):grid(f.offset(i*1.763),.719,1.61,1.791,.193,1,2,'rhDark','windowDorm')
    for i in range(11):
        for s in (-1,1):
            f=face(-6.546+s*3.619,24.094+.897*i,-s*H)
            f.b(0,.044,1.774,.812,.091,2.338,'rhDusk' if i%4 else 'rhCoral','Acoustic panel',.016)
            for j in range(9):f.b((j-4)*.084,.102,1.733,.036,.026,2.347,'oakMid','Timber lath')
    for i in range(13):P.b(-6.525+(i-6)*.521,-33.942,1.763,.349,.248,2.947,'rhBottle','Heavy drape')
    p=face(-8.317,31.59,H-.39)
    # 52 white keys and five black keys per octave, plus the short lower octave.
    p.b(0,0,L+.623,1.576,.391,1.246,'oakEspresso','Case',.022)
    p.b(0,.388,L+.692,1.541,.544,.078,'oakDark','Key bed')
    p.b(0,0,L+1.237,1.617,.436,.058,'oakCoffee','Lid')
    for s in (-1,1):
        p.b(s*.724,.479,L+.364,.084,.146,.724,'oakEspresso','Front leg')
        p.b(s*.718,.377,L+.765,.131,.537,.101,'oakEspresso','Cheek')
        p.b(s*.719,.224,L+.041,.132,.716,.073,'oakDark','Base')
        cyl('Castor',p.p(s*.724,.491,L+.033),.055,.057,'brass',9)
    for i in range(52):
        x=(i-25.5)*.02442
        p.b(x,.474,L+.748,.0231,.191,.036,'wallIvory','Ivory key')
        if i<51 and (i+5)%7 in (0,1,3,4,5):p.b(x+.0121,.442,L+.779,.0138,.122,.032,'ironInk','Ebony key')
    tone(p,'PIANOFORTE',0,.206,L+.986,.021,'brass')
    p.b(0,.259,L+.883,.587,.123,.019,'oakLight','Desk')
    for j in (-1,1):
        p.b(j*.113,.241,L+1.03,.207,.018,.277,'sash','Score')
        for k in range(5):
            for l in range(5):p.b(j*.113,.253,L+1.124-.041*k-l*.004,.184,.004,.001,'iron','Stave')
    for j in (-1,0,1):p.b(j*.072,.409,L+.067,.029,.193,.023,'brass','Pedal')
    p.b(0,1.086,L+.489,.781,.497,.087,'ironInk','Stool',.026)
    for i in (-1,1):
        for j in (-1,1):p.b(i*.313,1.093+.175*j,L+.217,.054,.041,.483,'oakDark','Leg')
    for k in range(4):
        q=face(-3.77,26.525+1.496*k,-H)
        snap(q,'RH • chair rhCoral',0,0,L)
        q.rod((0,.727,L+.029),(0,.727,L+1.108),.017,'ironInk',6)
        q.b(0,.734,L+1.163,.421,.027,.294,'ironInk','Music stand')
        for a in (0,2.094,4.188):q.rod((0,.727,L+.194),(.208*cos(a),.727+.208*sin(a),L+.023),.009,'ironInk',5)
    lights(-9.318,-3.432,23.809,33.775,3.263,2,4,.947,.191,218)
    lamp(-7.931,30.984,2.898,49,1.449,.811,(-8.046,31.392,1.083))
    shot(756,'Ramsay • music room',(-5.607,32.089,1.597),(-8.15,31.454,1.14),25)

def courts():
    group(D+'Hertford Place • garden courts')
    # Front garden, raised colonnade, and treads down to the granite path.
    sl(-23.163,22.669,10.207,34.681,-.163,L-.027,'rhGrit','Yard substrate')
    for i in range(34):
        for j in range(8):
            u=(i-16.5)*1.321;v=14.666+j*1.049
            if u< -9.4 and v>20.4:continue
            a=Random(i*123+j*611)
            P.b(u,-v,L-.018,1.311,1.041,.036,a.choice(('rhTablet','rhSand','rhSand','rhKerb')),'Granite flag')
    sl(-23.013,-2.705,14.172,14.336,L-.135,G,'stockBaker','Retaining wall')
    f=face(-6.886,15.593,pi)
    tread(f,3.047,G-L,L,5,.267,'rhWhite','rhSand')
    rails(f,3.062,G-L,L,5,.267,'rhDark')
    for u,w in ((-15.718,14.393),(-4.014,2.681)):rail(face(u,14.19),w,G,1.082,0,'rhSteel')
    for x in (-9.187,-3.731):snap(face(x,13.738),'RH • barrel',0,0,G)
    sl(-3.594,.928,13.713,14.009,.031,3.998,'stockMaple')
    # Tree beds and light bollards below the main façade.
    for i,(u,v,w,d) in enumerate(((-16.022,17.978,8.727,3.944),(1.724,19.947,4.884,2.577),(15.931,17.653,6.877,4.733))):
        p=face(u,v)
        p.b(0,0,.247,w,d,.111,'rhSand','Curb')
        p.b(0,0,.317,w-.161,d-.163,.041,'rhMoss','Turf')
        gx,gy,_=p.p(-.235,.042,.02);green(gx,gy,1.148,169+i,True)
        for j in (-1,1):
            a=w*.412*j
            cyl('Bollard light',p.p(a,d/2+.294,.546),.104,.553,'rhDark',9)
            cyl('Diffuser',p.p(a,d/2+.294,.851),.099,.079,'opalWarm',9)
            cyl('Cap',p.p(a,d/2+.294,.942),.107,.137,'rhDark',9)
    for i in range(2):
        q=face(14.684+i*2.809,14.687,pi)
        for k in (-1,1):q.b(.831*k,0,L+.199,.093,.494,.391,'ironInk','Leg')
        for j in range(7):q.b(0,(j-3)*.062,L+.411,2.277,.055,.041,'oakMid','Seat slat')
    sl(-2.588,.611,23.018,34.602,L-.124,L,'rhGrit','Hertford Place')
    sl(-2.572,.589,23.127,34.424,3.327,3.651,'concreteFine','Soffit')
    for j in range(4):
        v=23.991+j*2.91
        P.b(-1.024,-v,3.299,1.691,.088,.048,'opalGlow','Light')
        lamp(-1.023,v,3.226,31,1.431,.387)
    # Quiet central courtyard facing the older Rome block.
    sl(-8.644,22.687,34.438,61.721,-.136,L,'rhSand','Rear court')
    sl(-6.374,17.393,37.537,58.861,L,.299,'rhMoss','Lawn')
    for u,U,v,V in ((-2.519,.703,34.416,52.717),(-7.022,19.069,50.619,53.275),(15.574,18.259,34.311,61.449)):
        sl(u,U,v,V,L,.326,'rhTablet','Path')
    for i,(x,y) in enumerate(((-4.332,41.952),(4.379,46.764),(11.177,39.307),(-4.223,54.881),(9.398,55.61))):
        green(*pos(x,y,0)[:2],1.437,i+823,i%2!=0)
    for j in range(5):
        p=face(4.087+j*2.029,48.641)
        snap(p,'SQ • square',0,0,.315)
        for i in (-1,1):snap(p.offset(.613*i,0,-i*H),'SQ • armchair'+str((i+j)%4),0,0,.316)
    cycle_row(face(8.998,59.719),9)
    shot(762,'Hertford Place • northern court',(12.774,42.684,1.988),(10.364,61.149,7.447),20)
def paths():
    q=arrival()+[(-6.738,12.442,G),(-6.851,13.728,G),(-6.893,14.182,G),(-6.891,15.53,L),(-6.882,16.316,L)]
    common=pts(q+[(-6.319,16.951,L),(-4.866,17.351,L),(3.981,17.431,L),(6.045,17.806,L),(7.06,18.478,L),(7.341,19.821,L),(7.373,22.634,L),(7.389,23.327,L),(7.387,24.578,L)])
    route('Ian Baker House • the courtyard and library',common+pts([(7.041,24.915,L),(5.641,25.317,L),(5.274,25.718,L),(5.219,26.174,L),(5.217,28.063,L),(5.433,28.616,L),(5.826,29.042,L)]))
    route('Ramsay Hall • computer study',common[-3:]+pts([(7.659,24.983,L),(9.026,25.361,L),(9.492,25.617,L),(9.624,26.107,L),(9.612,27.243,L),(9.324,28.107,L),(9.059,29.052,L),(9.348,30.648,L),(9.874,31.193,L),(11.063,31.58,L)]))
    route('Ramsay Hall • the music room',pts(q+[(-6.861,21.628,L),(-6.844,23.381,L),(-6.843,28.132,L),(-6.711,29.882,L),(-6.669,30.716,L)]))
    route('Hertford Place • the old quadrangle',pts([(-5.526,17.114,L),(-2.649,17.324,L),(-2.031,17.865,L),(-1.582,18.766,L),(-1.388,20.478,L),(-1.213,23.512,L),(-1.134,34.13,L),(-1.141,37.419,.297),(-.949,46.112,.326),(-.567,50.91,.326),(.249,51.571,.326),(1.374,51.834,.326),(12.561,51.963,.326)]))
def build():mass();shared();music();courts();paths()

