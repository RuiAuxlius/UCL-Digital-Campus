"""Studio: Gordon Street to the sixty-plus-ten chair black box, via a lower foyer.
Documented envelope, equipment and public approach. Seating is a movable end-on arrangement."""
from westend_parts import *
from westend_lobby import bar
CX=8.531;CY=79.392;Z=P+3.659
def descent():
    group(K+'41 Lower ground / stairs')
    # Turning left just after the street door, before the seven brass-railed steps.
    staircase(13.082,90.002,pi/2,V,P,1.841,.213,17,(-.805,.805),'weCarpet','weBrass')
    block('Stair landing',16.7,17.578,88.55,90.932,P-.164,P,'weCarpet')
    block('Left lobby',14.797,17.571,88.055,89.083,P-.179,P,'weCarpet')
    block('Outer retaining wall',13.053,17.603,90.928,91.067,-4.23,.715,'weCream')
    block('High lining',13.053,17.603,90.942,91.059,V,5.892,'lodgebrick')
    block('Stair return',17.563,17.669,89.018,90.981,P-.166,5.957,'lodgebrick')

    # Door cut into the wall at the bottom of the flight.
    f=Face(15.211,89.121,pi)
    q=Face(15.212,89.094)
    panel(q,4.89,P-.136,5.917,[(1.553,1.426,P-.016,P+2.61)],.123,0,'weCream')
    block('Stair top lining',12.786,13.076,88.217,89.133,V-.012,5.894,'weCream')
    slats(f,3.791,V+.248,4.731,.012,.073,'weTeak','weCedar',.045)
    text(f,'↓     STUDIO',.647,.088,2.462,.224,'weLetter')
    for y in (89.226,90.871):
        beam('Stair runner',(13.119,y,V-.167),(16.692,y,P-.084),.086,'weWear',7)
    for i in range(6):
        x=13.286+i*.655;h=V-.186-i*.556
        walllight(Face(x,90.933),0,.013,h+.512)
    z=(V+P)*.5
    f=Face(17.568,89.989,-pi/2)
    cove(f,.68,P+.091,4.52,.098)
    vertical(f,'STUDIO',1.735,2.139,.121)
    for i in range(4):overhead(13.414+i*1.183,90.037,5.893)
    area('Studio stairs',(15.239,90.071,2.605),84,3.783,1.062)
    for y in (89.682,88.396):
        area('Studio return',(16.913,y,.827),26,.789,.819,color=(1,.753,.527))
def lobby():
    group(K+'42 Lower ground / lobby and bar')
    # Under the box office, below the passage to TeamUCL.
    block('Entry',14.783,20.83,76.913,88.193,P-.186,P,'weCarpet')
    block('Bar landing',5.191,14.815,84.324,88.074,P-.186,P,'weCarpet')
    block('Studio passage',12.496,14.822,76.917,84.369,P-.19,P,'weCarpet')
    block('Lobby ceiling',14.794,20.963,76.826,88.169,Z,Z+.127,'weCream')
    block('Lower ceiling',5.087,14.798,84.375,88.13,V-.39,V-.285,'weCream')
    block('Lower ceiling',12.499,14.898,76.881,84.41,Z,Z+.111,'weCream')
    block('End wall',12.497,20.907,76.791,76.943,P-.171,Z+.041,'weCream')
    block('Return',20.737,20.936,76.855,88.225,P-.169,Z+.07,'weCream')
    block('Entry',17.551,20.823,88.139,88.324,P-.167,Z+.072,'weCream')
    block('Return',14.848,15.032,88.042,89.12,P-.167,Z+.306,'weCream')
    block('Bar wall',5.054,5.225,84.301,88.117,P-.148,V-.163,'weCream')
    block('Bar wall',5.137,14.846,88.028,88.212,P-.153,V-.193,'weCream')
    f=Face(14.831,82.632,pi/2)
    panel(f,11.347,P-.153,Z+.114,[(-1.162,2.382,P-.038,P+2.45),(3.289,2.331,P-.038,P+2.412)],.112,-.022,'weCream')
    for k,n in [(-1.162,'STUDIO'),(3.289,'BAR')]:
        f.b(k,.059,P+2.442,2.741,.229,.349,'weWalnut','Studio header')
        tone(f,n,k,.181,P+2.436,.206,'weLetter')
        for s in (-1,1):f.l(k+s*1.178,.057,P,P+2.497,.135,.212,'weTeak','Studio jamb')
        for j in range(3):overhead(*f.p(k+(j-1)*.739,.343,Z-.018),.051)
    for j in (0,1,2):flyer(f.offset(.532+j*.949),P+1.637,j+1,.621,.877)
    # Washrooms and lift indicated by closed doors. Do not model private spaces.
    for i,title in enumerate(('LIFT','WC','WC','CLOAKROOM')):
        q=Face(20.693,78.418+2.617*i,-pi/2)
        q.b(0,.022,P+1.104,1.526,.093,2.236,'weBronze' if i else 'brushedMetal','Door')
        q.b(0,.072,P+1.083,.016,.013,2.137,'weNearBlack','Joint')
        for s in (-1,1):barrel(q,s*.118,.071,P+1.134,.086,.499)
        plaque(q,0,.021,P+2.426,1.074,.216,title,.108,'weUmber','weLetter')
    for i in range(3):flyer(Face(14.472+2.012*i,76.947,pi),P+1.523,6-i,.91,1.315)
    # Foyer seating beside the bar.
    bar(Face(5.231,86.165,pi/2),2.794,P,'STUDIO')
    for j in range(6):
        f=Face(8.211+1.039*j,88.016)
        flyer(f,P+1.742,j,.598,.828,.044)
        f.b(0,.242,P+.215,1.041,.413,.423,'weTeak','Booth')
        f.b(0,.39,P+.462,1.043,.622,.127,'weCherry','Bench',.023)
        f.b(0,.321,P+.914,1.038,.216,.789,'weRuby','Back',.026)
        if j%2==0:
            roundtable(f.x,86.796,P,.705,.347)
            barstool(f.x+.315,86.291,P,.44)
    q=Face(9.244,84.548,pi)
    slats(q,7.744,P+.019,P+.814,.032,.073,'weCedar','weWalnut')
    cornice(q,7.744,P+.847)
    for i in range(6):flyer(q.offset((i-2.5)*1.212),P+1.612,9-i,.763,1.012)
    for x,y,z,t in ((16.937,86.968,Z,138),(17.14,82.57,Z,171),(17.732,78.687,Z,122),(13.661,80.148,Z,93),
                    (13.028,85.682,V-.39,68),(8.493,85.652,V-.39,72)):
        overhead(x,y,z-.031)
        area('Lower foyer',(x,y,z-.176),t,2.437,1.928,color=(1,.827,.679))
def blackbox():
    group(K+'43 Studio / 10 × 8 black box')
    x=CX;y=CY
    block('Sprung dance floor',x-4,x+4,y-5,y+5,P-.215,P,'weDance')
    block('Studio ceiling',x-4.074,x+4.081,y-5.011,y+5.032,Z,Z+.12,'weMask')
    block('North wall',x-4.116,x+4.002,y-5.154,y-5,P-.283,Z+.128,'weMask')
    block('Rear wall',x-4.116,x+4.019,y+5,y+5.153,P-.158,Z+.127,'weMask')
    block('Stage right',x-4.129,x-4,y-5,y+5,P-.182,Z+.123,'weMask')
    f=Face(x+4.063,y,pi/2)
    panel(f,10,P-.154,Z+.123,[(.565,1.282,P-.015,P+2.422)],.126,0,'weMask')
    egress(f,P+2.548,.083)
    q=Face(x+3.997,y+.565,-pi/2)
    egress(q,P+2.542,.087,'→')
    for j in range(8):box('Floor tape',(x-3.5+j,y,P+.001),(.024,9.835,.002),'weSlate')
    for j in range(6):
        q=Face(x-3.973,y-4.41+j*1.11,pi/2)
        grid(q,1.101,2.404,P+1.234,.047,1,1,'weCharcoal','weMirror',.026)
    for s in (-1,1):
        drape(x+s*3.813,y+3.241,P+.06,3.607,3.137,'weMask',.072,pi/2)
        if s==1:drape(x+s*3.843,y-2.569,P+.059,4.695,3.147,'weMask',.076,pi/2)
    drape(x,y-4.819,P+.04,7.786,3.183,'weMask',.073)
    drape(x,y+4.891,P+.038,7.651,1.829,'weMask',.051)
    # 6 × 4.5 m nominal performance rectangle with corner tape.
    for s in (-1,1):
        for a in (-1,1):
            x1=x+s*3;y1=y-2.372+a*2.25
            box('Stage corner',(x1-s*.085,y1,P+.004),(.17,.021,.004),'weAsh')
            box('Stage corner',(x1,y1-a*.091,P+.004),(.021,.182,.004),'weAsh')
    # 3.2 m to underside of grid.
    for j in range(9):beam('Grid',(x-3.645+.91*j,y-4.941,P+3.229),(x-3.645+.91*j,y+4.941,P+3.229),.029,'weWear',8)
    for j in range(10):
        v=y-4.561+j*1.021
        beam('Grid',(x-3.974,v,P+3.276),(x+3.987,v,P+3.276),.025,'weWear',8)
        if j%2:continue
        for i in range(6):
            u=x+(i-2.5)*1.237;s=1 if j<3 else -1
            beam('Bracket',(u,v,P+3.257),(u,v,P+3.091),.019,'weWear',7)
            beam('PAR',(u,v,P+3.108),(u,v+.143*s,P+2.934),.086,'weCharcoal',11,.122)
            beam('Lamp',(u,v+.143*s,P+2.934),(u,v+.149*s,P+2.926),.073,'weBlue' if i%3==2 else 'weGlow',10)
    for s in (-1,1):
        area('Studio wash',(x+s*1.638,y-.467,P+2.91),141,2.318,.974,target=(x+s*.532,y-2.21,P+.469),color=(1,.69,.49))
        area('Studio backlight',(x+s*.826,y-4.126,P+.253),73,1.919,.319,target=(x+s*.708,y-4.769,P+1.531),color=(.164,.458,1))
        area('Studio seating',(x+s*1.862,y+2.41,P+2.931),96,2.943,2.823,color=(.723,.879,1))
    group(K+'44 Studio / flexible seating')
    with kit('WE studio chair'):
        box('Seat',(0,.009,.429),(.437,.388,.056),'weBlackBox',bevel=.016)
        box('Back',(0,.195,.664),(.435,.048,.297),'weWear',(-.111,0,0),.011)
        for s in (-1,1):
            beam('Scissor',(s*.197,-.152,.006),(s*.197,.207,.801),.015,'weNearBlack',7)
            beam('Scissor',(s*.197,.214,.006),(s*.197,-.164,.424),.017,'weWear',7)
            beam('Link',(s*.197,-.141,.41),(s*.197,.161,.41),.019,'weNearBlack',7)
    for j in range(7):
        v=y+.719+.563*j;h=P+.103*j
        block('Portable riser',x-2.989,x+2.992,v-.32,v+.251,P-.082,h,'weSlate')
        for i in range(10):
            u=x+(.511*(i-4.5))+.169*(1 if i>=5 else -1)
            put('WE studio chair',u,v,h)
        for s in (-1,1):box('Riser edge',(x+s*2.893,v-.307,h+.003),(.161,.021,.006),'weGolden')
    # Raised operators’ shelf and fixed ladder. Rear rig and projector are scenic details only.
    block('Ops shelf',x-2.098,x+2.163,y+3.987,y+4.937,P+1.802,P+1.916,'weCharcoal')
    for k in (-.865,.612):monitor(Face(x,y+4.241),k,-.101,P+1.916,.519)
    for a in (-1,1):
        beam('Ladder stile',(x+3.354+a*.241,y+4.347,P),(x+3.354+a*.241,y+4.347,P+2.451),.024,'weWear',8)
    for j in range(8):
        beam('Rung',(x+3.113,y+4.347,P+.224+j*.224),(x+3.595,y+4.347,P+.224+j*.224),.021,'weWear',8)
    box('Projector',(x,y+3.938,P+2.694),(.497,.386,.173),'weWear')
    boss(Face(x,y+3.731),0,.038,P+2.688,.064,.058,'weBlue',12)
    group(K+'45 Studio / upright piano')
    f=Face(x-2.241,y-3.544,pi-.441)
    f.b(0,0,P+.641,1.41,.352,1.231,'weNearBlack','Upright')
    f.b(0,.272,P+.695,1.454,.265,.081,'weWalnut','Key shelf')
    for i in range(52):
        u=(i-25.5)*.024
        f.b(u,.276,P+.751,.023,.175,.037,'weCream','Ivory')
        if i%7 in (0,2,3,5,6) and i<51:f.b(u+.011,.241,P+.78,.016,.104,.034,'weNearBlack','Ebony')
    barstool(*f.p(0,.836,P),.516)
    for s in (-1,1):f.b(s*.651,.26,P+.371,.09,.126,.709,'weWalnut','Leg')
    x+=.71
    cyl('Stand',(x,y-1.961,P+.031),.193,.061,'weCharcoal',18)
    cyl('Microphone stand',(x,y-1.961,P+.732),.014,1.412,'brushedMetal',8)
    beam('Mic',(x,y-2.021,P+1.434),(x,y-1.864,P+1.487),.023,'weWear',10,.041)
    sphere('Mesh',(x,y-1.86,P+1.489),.042,'weAsh',10,6)
    barstool(x+1.141,y-2.603,P,.78,'weWalnut')
def views():
    route('Bloomsbury Studio • street to the black box',points(front[:6]+[
        (11.879,90.873,V),(12.042,90.697,V),(12.259,90.531,V),(12.537,90.372,V),(12.889,90.218,V),
        (13.197,90.112,V-.174),(16.601,89.989,P),(16.876,89.841,P),(17.117,89.625,P),
        (17.139,89.193,P),(17.008,87.792,P),(16.917,84.176,P),(16.759,82.748,P),
        (16.487,82.073,P),(16.116,81.677,P),(15.657,81.512,P),(14.521,81.47,P),
        (14.04,81.366,P),(13.762,81.174,P),(13.588,80.622,P),(13.421,80.243,P),
        (13.069,80.018,P),(12.552,79.951,P),(11.982,79.939,P),(11.687,79.72,P),
        (11.515,79.367,P),(11.263,79.168,P),(10.821,79.124,P),(9.822,79.105,P),(8.462,79.141,P)]))
    camera(1340,'Studio • from the door',(11.866,79.864,P+1.624),(8.027,77.441,P+1.172),20.3)
    camera(1341,'Studio • end-on arrangement',(7.348,75.842,P+1.671),(8.583,81.16,P+1.191),21.4)
    camera(1342,'Studio • the house',(5.163,82.716,P+1.741),(9.097,78.794,P+1.275),18.9)
    camera(1343,'Studio • foyer and bar',(14.195,85.592,P+1.593),(8.524,86.667,P+1.372),19.4)
    camera(1344,'Studio • down to lower ground',(12.441,90.087,V+1.582),(16.472,90.039,.704),16.2)
    camera(1345,'Studio • curtain up',(9.632,77.65,P+1.42),(7.813,80.286,P+.862),29.1)
def build():
    descent();lobby();blackbox();views()
