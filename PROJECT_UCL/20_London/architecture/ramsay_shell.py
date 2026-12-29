"""1964 London Block and Maple Street entrance."""
from ramsay_parts import *
D=PRE+'01 Ramsay Hall / '
def bulk():
    group(D+'London • original concrete frame')
    sl(-33.358,-23.113,10.05,37.044,-.294,15.935,'stockMaple','Fitzroy return')
    sl(-23.189,-20.616,26.482,29.509,.177,16.208,'stockMaple','Escape stair')
    sl(-33.337,.002,-.009,10.366,7.118,15.93,'stockMaple','Maple Street')
    sl(-33.336,-23.343,0,10.372,-.25,7.127,'stockMaple')
    sl(-23.504,-20.87,.058,10.303,F,7.169,'stockMaple')
    sl(-11.853,-.005,0,10.323,F,7.163,'stockMaple')
    sl(-17.041,-12.894,10.228,13.79,7.042,16.477,'stockMaple','Court stair')
    sl(-3.546,.969,10.318,13.969,4.049,15.924,'stockMaple','Link')
    for i in (0,1):
        f=face(-16.626 if not i else -33.356,0 if not i else 18.522,H*i*-1)
        w=33.282 if not i else 37.034
        n=13 if not i else 15;d=10.383 if not i else 10.217
        f.b(0,.025,3.963,w,.275,.202,'stoneRim','Band')
        f.b(0,.058,15.874,w,.354,.193,'rhWhite','Fascia')
        r=f.offset(0,-.014 if not i else .01)
        for j in range(4):
            z=5.786+j*2.934
            windows(r,w,n,j+3*i,z,1.394,1.19 if not i else 1.322,1.,(5,6,7) if not j and not i else ())
        if i:
            for j in range(7):
                u=(j-3)*4.799
                f.b(u,.044,1.828,4.714,.14,3.773,'stockBaker','Base')
                grid(f.offset(u),4.13,1.904,2.242,.231,4,2,'rhWhite','windowBed',.084,.06)
                reveal(f.offset(u),4.131,1.904,2.242,.261,'stoneMaple',.066,True)
                if j%2==1:hopper(f.offset(u+2.288),15.919,.04,.162)
        # Set-back upper floor in two tones of buff stock on concrete.
        p=f.offset(0,-1.306)
        p.b(0,-3.898,17.328,w-1.624,7.895,2.91,'stockBaker','Attic')
        p.b(0,-3.751,18.597,w-1.471,8.116,.651,'rhWhite','Attic fascia')
        for j in range(n-1):
            a=(j-(n-2)*.5)*(w-1.812)/(n-1)
            grid(p.offset(a),1.413 if j%4 else 2.113,1.37,17.115,.133,2,2,'sash','windowDorm' if j%6 else 'glowKitchen',.056,.033)
        roof(f.offset(0,-1.182),w-1.426,8.067,18.866)
    # Inner elevations. The courtyard windows have no street mesh.
    for l,r,v in ((-22.98,-17.014,10.375),(-11.341,-3.477,10.383),(-17.041,-12.924,13.836)):
        f=face((l+r)/2,v,pi)
        for i in range(4):
            z=5.753+2.941*i
            if l<-15 and l>-20:
                grid(f,3.102,2.186,z,.082,4,3,'rhGalv','windowDorm',.047,.042)
            else:windows(f,r-l,round((r-l)/2.617),i,z,1.383,1.457)
        f.b(0,.148,15.89,r-l,.342,.269,'rhWhite','Fascia')
        hopper(f.offset((r-l)/2-.247),15.887,3.738,.173)
    for a,b in ((10.433,26.472),(29.611,36.931)):
        f=face(-23.097,(a+b)/2,H)
        for i in range(4):windows(f,b-a,round((b-a)/2.384),i,5.744+i*2.943)
        f.b(0,.131,4.11,b-a,.343,.223,'stoneMaple','Band')
        for i in range(round((b-a)/3.3)):
            u=(b-a)*((i+.5)/round((b-a)/3.3)-.5)
            grid(f.offset(u),2.638,2.184,2.268,.16,3,2,'rhWhite','windowDorm')
    f=face(-20.633,27.969,H)
    grid(f,2.921,13.274,8.986,.119,4,13,'rhWhite','windowGrey',.137,.071)
    # London • the outer sun screen. Green weave, black angle brackets.
    group(D+'London • perforated sun screen')
    for j in range(3):
        z=8.611+j*2.937
        for i in range(13):snap(P,'RH • mesh',-30.111+i*2.271,.847,z,(.993,1,1.081))
        for i in range(14):
            u=-31.246+i*2.271
            P.b(u,.424,z,.051,.864,2.908,'rhMesh','Fin')
        P.b(-16.452,.483,z-1.454,29.618,.861,.077,'rhSteel','Horizontal blade')
    P.b(-16.452,.482,15.943,29.601,.846,.141,'rhMesh','Head')
def plinth():
    group(D+'London • white painted base')
    # London wings • light buff plinth, ventilation bands and exposed columns.
    sl(-23.721,-6.656,-.012,.136,-.163,1.976,'stoneMaple','Spandrel')
    sl(-23.621,-6.651,-.009,.139,3.499,4.077,'stoneRim','Upper band')
    for u,U in ((-23.528,-17.061),(-16.994,-12.519),(-12.502,-7.216)):
        f=face((u+U)/2)
        grid(f,U-u,1.59,2.743,.037,round((U-u)/1.201),1,'sash','clearPane',.081,.058)
        f.b(0,.114,2.25,U-u,.039,.041,'sash','Meeting rail')
    for i in range(53):
        u=-23.309+i*.302
        if -17.887<u<-14.809 or -11.86<u<-9.537:continue
        P.b(u,-.217,2.729,.159,.052,1.448,'rhMist' if i%3 else 'rhDusk','Blind')
    for u in (-23.504,-17.015,-12.483,-7.093):
        P.b(u,.047,2.079,.206,.317,4.11,'rhWhite','Post')
    # Ramp to the glazed street door at the western end.
    P.b(-25.126,.113,2.073,3.078,.226,3.806,'stoneRim','Entrance')
    grid(face(-25.126),2.107,2.696,2.317,.245,2,2,'sash','windowGrey',.087,.064)
    barrel(P,-24.935,.316,2.022,.082,.347)
    P.b(-25.163,1.236,.438,2.112,2.278,.976,'rhSteel','Landing')
    # Slope from right to left.
    a=-24.172;b=-8.038
    mesh('Raised access ramp',[pos(u,v,z+h)for h in (-.136,0)for u,v,z in ((a,-.344,G),(b,-.344,.078),(b,-1.669,.078),(a,-1.669,G))],geo.CUBE,'rhGrit')
    for i in range(99):
        t=i/98;P.b(a+t*(b-a),1.002,G+(.078-G)*t,.014,1.26,.008,'rhSteel','Grating')
    for k in (.337,1.684):
        for i in range(10):
            t=i/9;u=a+(b-a)*t;v=G+(.078-G)*t
            P.rod((u,k,v),(u,k,v+.993),.026,'ironInk',6)
        for h in (.136,.831,.993):
            P.rod((a,k,G+h),(b,k,.078+h),.021,'ironInk')
    P.b(-17.791,1.874,.241,16.674,.331,.483,'stockBaker','Area wall')
    P.b(-17.791,1.891,.52,16.757,.374,.074,'stoneRim','Cap')
    rail(face(-17.791),16.681,.543,1.082,1.871)
    for u in (-32.004,-28.644):
        grid(face(u),2.372,1.676,2.136,.125,3,2,'sash','windowDorm')
        reveal(face(u),2.372,1.676,2.136,.167,'stoneRim',.137,True)
    streetname(P,'MAPLE STREET','W1',-32.074,3.562,.25)
    streetname(face(-33.372,1.396,-H),'FITZROY STREET','W1',0,3.554,.31)
def entrance():
    group(D+'Main entrance • 20 Maple Street')
    p=face(-4.722)
    p.b(0,-5.248,.478,3.977,10.621,.921,'rhGrit','Lobby floor')
    p.b(0,-5.32,3.852,4.087,10.902,.432,'wallIvory','Soffit')
    p.b(-1.978,-5.269,2.177,.218,10.727,3.889,'wallIvory','Lobby wall')
    p.b(0,.978,3.772,4.106,2.47,.167,'rhWhite','Porch')
    # Six stone steps, dark anti-slip strips and projecting UCL nameboard.
    tread(p.offset(0,1.774),3.498,G-.017,.017,6,.286,'ironInk','concreteFine')
    for side in (-1,1):
        u=side*1.826
        p.b(u,.927,.693,.302,1.797,1.373,'stockBaker','Retaining wall')
        p.b(u,.927,1.421,.353,1.849,.106,'stoneMaple','Cap')
        p.rod((u,.004,G+.991),(u,1.751,1.434),.035,'rhBlue',8)
        p.rod((u,.027,1.398),(u,.027,G+.991),.028,'rhBlue',8)
    p.b(-2.472,.786,.892,1.149,1.468,1.748,'stockBaker','Retaining wall')
    p.b(-2.47,.789,1.788,1.208,1.547,.072,'stoneWindow','Cap')
    for k in range(3):
        q=p.offset(0,2.206) if k==0 else p.offset((1 if k==1 else -1)*2.035,.982,(1 if k==1 else -1)*H)
        w=4.14 if not k else 2.479
        q.b(0,0,3.865,w,.089,.358,'rhInk','Enamel fascia')
        q.b(0,.049,3.719,w,.017,.057,'rhAmber','Gold lining')
        tone(q,'Ramsay Hall',-.281*w,.058,3.901,.155,'inkwhite')
        if not k:tone(q,'UCL',1.728,.059,3.845,.181,'rhAmber')
    plaque(p,-2.296,.145,2.379,.804,.288,'20   Maple Street',.075,'rhInk')
    for j in range(6):
        v=.248+j*1.846
        for u in (-1.02,1.026):
            cyl('Light housing',p.p(u,-v,3.632),.117,.104,'rhGalv',11)
            cyl('Glass',p.p(u,-v,3.576),.11,.019,'opalFlax',11)
        if j%2==0:area('London • passage',p.p(0,-v,3.513),56,1.023,2.765)
        for i in range(14):p.b(0,-v-.131*i,G+.003,3.969,.005,.005,'rhDark','Joint')
    for j in range(13):p.b((j-6)*.307,-5.181,G+.003,.006,10.341,.005,'rhDark','Joint')
    for y in (0,4.841,9.93):
        cyl('Exposed column',p.p(1.468,-y,2.241),.219,2.791,'wallIvory',15)
        cyl('Painted stripe',p.p(1.468,-y,3.177),.225,.073,'rhBlue',15)
    f=p.offset(2.021,-5.174,H)
    for i in range(66):f.b((i-32.5)*.155,.015,2.177,.032,.041,3.045,'rhBlue','Fin')
    for z in (.819,2.089,3.618):f.b(0,0,z,10.389,.077,.068,'rhBlue','Rail')
    p.b(2.02,-5.241,.42,.168,10.391,.88,'stockMaple','Base')
    # A pair of steel gate leaves across the adjoining Hertford Place arch.
    f=face(-.893)
    for s in (-1,1):
        q=f.offset(.883*s,.021)
        relief(q,0,.019,1.881,1.739,3.762,'rhBlue',.081,.107,'Gate')
        q.rod((-.811,.029,.074),(.813,.028,3.694),.037,'rhBlue')
        for j in range(12):q.b((j-5.5)*.137,.01,1.884,.035,.039,3.717,'rhBlue','Pale')
    sl(-2.652,1.016,.038,14.108,-.079,.037,'rhRoad','Hertford Place')
    sl(-2.661,.983,.004,11.462,3.748,F,'wallIvory','Canopy')
    sl(-2.659,1.011,11.579,13.906,-.015,4.153,'stockMaple','Court wall')
    grid(face(-.864,13.947,pi),3.209,2.321,2.297,.091,3,2,'rhSteel','windowDorm')
    # Movable welcome placard like the first-week photographs.
    k=face(-7.289,-1.627,-.021)
    for s in (-1,1):k.b(.431*s,0,.527,.048,.06,1.053,'oakMid','Post')
    for j,name in enumerate(('Welcome','to Ramsay Hall')):
        k.b(0,.057,.976-.249*j,1.297,.069,.211,'oakBoardD','Sign')
        tone(k,name,0,.097,.976-.249*j,.157 if not j else .112,'wallIvory')
    for i in range(2):
        q=face(-6.113 if i==0 else -2.891,1.111+i*7.492,.413 if not i else -.624)
        q.b(0,0,G+.073,.392,.314,.092,'iron','Banner base')
        q.rod((0,0,G+.081),(0,0,G+1.979),.014,'rhBlue')
        seam=[(0,1.079),(0,1.97),(.331,1.91),(.522,1.735),(.523,.499),(.316,.761)]
        q.poly([(u,z+G)for u,z in seam],-.008,.008,'rhSky','Flag')
        for j,s in enumerate('UCL'):tone(q,s,.259,.016,2.663-j*.288,.238,'sash')
    shot(740,'Ramsay Hall • arrival',(-1.428,-9.33,1.722),(-6.19,0,2.818),20)
    shot(741,'Maple Street • London Block',(-18.908,-11.294,1.724),(-10.222,0,6.578),16.71)
    shot(742,'London Block • the entrance stair',(-4.378,-5.895,1.647),(-4.747,.042,2.058),19)
    shot(743,'20 Maple Street • the colonnade',(-4.849,.384,2.492),(-4.602,9.775,2.212),20.7)
    shot(744,'Fitzroy Street • the painted band',(-44.128,-8.313,1.634),(-31.017,7.977,6.572),18.7)
def build():samples();bulk();plinth();entrance()
