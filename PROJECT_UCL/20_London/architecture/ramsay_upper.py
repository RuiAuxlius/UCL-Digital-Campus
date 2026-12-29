"""One interpreted study-bedroom, shared kitchen and courtyard stair."""
from ramsay_parts import *
from ramsay_london import arrival
D=PRE+'03 London / '
def jamb(f,w,z,hand,caption):
    for s in (-1,1):
        f.b(s*w/2,0,z+1.058,.056,.164,2.111,'oakCoffee','Door jamb')
    f.b(0,0,z+2.125,w+.073,.159,.074,'oakCoffee','Header')
    p=f.offset(hand*(w/2-.056),-.084,-H*hand)
    p.b(-hand*w*.441,0,z+1.028,w*.882,.053,2.039,'engBirch','Leaf')
    p.b(-hand*w*.776,.052,z+1.056,.107,.043,.232,'brushedMetal','Escutcheon')
    p.rod((-hand*w*.778,.064,z+1.041),(-hand*w*.642,.089,z+1.041),.017,'ironInk')
    plaque(f,0,.116,z+2.321,1.025,.206,caption,.084,'rhBlue')
def stairs():
    group(D+'London • the courtyard stair')
    z=(F+G)/2
    q=face(-13.092,12.842,H)
    r=face(-15.762,11.186,-H)
    for p,a in ((q,G),(r,z)):
        tread(p,1.491,F-z,a,10,.267,'ironInk','stoneMaple')
        rails(p,1.491,F-z,a,10,.267)
    sl(-16.989,-15.751,10.353,13.736,z-.181,z,'rhSand')
    sl(-17.059,-16.919,10.306,13.77,G,7.158)
    sl(-17.066,-11.503,13.623,13.775,G,F+1.037,'stockMaple')
    sl(-17.041,-11.453,13.643,13.794,F+2.415,7.22,'stockMaple')
    sl(-13.016,-11.442,13.601,13.796,F,7.218,'stockMaple')
    sl(-11.642,-11.478,10.243,12.105,G,7.216,'stockMaple')
    sl(-11.637,-11.467,12.082,13.637,3.283,7.219,'stockMaple')
    sl(-13.107,-11.568,10.214,13.672,F-.188,F,'rhSand')
    sl(-16.988,-11.553,10.263,13.683,6.926,7.221,'rhSand')
    sl(-13.16,-11.973,12.072,12.218,F,F+1.085,'wallIvory')
    sl(-13.136,-11.921,12.044,12.256,F+1.057,F+1.133,'oakMid')
    grid(face(-14.975,13.707,pi),4.213,1.45,F+1.736,.082,5,2,'sash','clearPane',.081,.044)
    f=face(-11.481,12.846,H)
    glazed(f,1.423,2.245,G,True,'rhBlue')
    plaque(f,0,.086,3.462,1.425,.261,'LONDON',.134,'rhInk')
    sl(-16.972,-12.938,10.253,10.418,G,7.136)
    sl(-11.868,-11.436,10.25,10.429,G,7.129)
    sl(-13.019,-11.863,10.226,10.416,G,F)
    sl(-13.013,-11.799,10.254,10.424,6.627,7.22)
    lamp(-12.572,12.923,3.911,63,1.435,1.171)
    lamp(-14.324,12.269,6.76,134,3.544,2.182)
    walllight(face(-16.866,12.344,H),0,.019,4.972)
    # Short upper branch leads to two furnished spaces with full sightlines.
    sl(-21.473,-11.806,.032,10.372,F-.129,F,'carpetGrey')
    sl(-21.479,-11.817,0,10.351,6.844,7.133)
    sl(-20.972,-13.024,10.238,10.417,F,6.998)
    sl(-12.012,-11.831,0,10.415,F,6.992)
    sl(-21.133,-17.234,6.019,10.392,F,6.965)
    sl(-20.944,-12.437,.014,.168,F,5.111,'stockMaple')
    sl(-20.925,-12.424,.012,.158,6.447,7.118,'stockMaple')
    for x in (-20.741,-17.9,-12.486):
        sl(x-.063,x+.065,.112,4.562,F,6.964)
    for i in (5,6,7):
        u=-16.626+33.282*((i+.5)/13-.5)
        f=face(u)
        grid(f,1.26,1.398,5.779,.117,2,1,'sash','clearPane',.084,.054)
        P.b(u,-.075,5.073,1.451,.376,.106,'rhWhite','Sill')
        for s in (-1,1):P.b(u+s*.918,-.116,5.828,.613,.279,1.651,'stockMaple','Pier')
    sl(-20.903,-19.691,4.431,4.574,F,6.883)
    sl(-18.632,-15.151,4.431,4.574,F,6.883)
    sl(-14.028,-12.413,4.431,4.574,F,6.882)
    sl(-20.899,-12.353,4.432,4.574,6.33,6.978)
    jamb(face(-19.156,4.506,pi),1.059,F,-1,'Study bedroom')
    jamb(face(-14.563,4.507,pi),1.08,F,1,'Shared kitchen')
    for i in range(3):
        q=face(-17.253,6.734+i*1.356,H)
        q.b(0,.032,F+1.048,1.034,.053,2.076,'engBirch','Door')
        relief(q,0,.058,F+1.062,1.134,2.135,'oakCoffee',.063,.086)
        barrel(q,.397,.089,F+1.04,.046,.168)
    p=face(-14.93,10.233)
    plaque_board(p,0,.056,F+1.428,.948,.776)
    p.b(0,.146,F+.356,1.37,.216,.643,'rhWhite','Radiator')
    for j in range(28):p.b((j-13.5)*.046,.262,F+.352,.026,.011,.514,'rhSand','Radiator vane')
    lights(-16.893,-12.928,5.674,10.11,6.849,2,2,.601,.244,82)
    lights(-20.593,-16.574,4.69,5.949,6.845,2,1,.693,.246,62)
    shot(749,'London Block • stairs',(-16.304,11.568,4.311),(-12.347,11.426,5.452),19)
def bed():
    group(D+'Study bedroom • an unoccupied example')
    # Twin-sided study unit facing the bathroom wall on the plan.
    q=face(-20.654,2.479,H)
    q.b(0,.471,F+.181,2.008,.893,.344,'oakMid','Divan',.016)
    q.b(0,.474,F+.401,1.973,.877,.152,'gCanvas','Mattress',.04)
    q.b(-1.026,.453,F+.376,.063,.942,.829,'oakDark','Headboard',.017)
    q.b(-.742,.493,F+.544,.409,.672,.164,'wallIvory','Pillow',.078)
    q.b(.282,.496,F+.516,1.469,.934,.157,'rhSky','Duvet',.073)
    for s in (-1,1):q.b(.271,.492+s*.438,F+.386,1.47,.066,.307,'rhSky','Drape',.038)
    for i in range(27):
        u=-.406+i*.053
        q.b(u,.485,F+.595,.01,.871,.006,'rhWhite','Cotton stripe')
    q.b(.666,.488,F+.619,.528,.904,.053,'rhWhite','Fold',.022)
    for j in range(10):q.b(.486+j*.041,.503,F+.651,.018,.863,.011,'rhDusk','Stripe')
    # Desk, cork pinboard, shelves, blue task chair and reading lamp.
    q=face(-17.996,1.314,-H)
    q.b(0,.348,F+.739,1.882,.701,.057,'engBirch','Desktop',.011)
    cabinet(q,.626,.331,F,.518,.717,.562,'oakLight','engBirch',3)
    q.b(-.874,.326,F+.356,.058,.581,.697,'engBirch','Support')
    q.b(0,.04,F+1.293,1.677,.056,.839,'rhOcean','Pinboard')
    for j in (-1,0,1):
        u=j*.494
        q.b(u,.079,F+1.336,.289,.021,.349,'gCanvas','Print')
        q.b(u,.092,F+1.359,.241,.014,.236,('rhSky','rhMagenta','rhAmber')[j+1],'Artwork')
        sphere('Pin',q.p(u,.108,F+1.469),.011,'brass',6,3)
    q.b(0,.17,F+1.784,1.89,.332,.041,'engBirch','Shelf')
    for j in range(22):q.b(j*.034-.813,.176,F+1.932,.032,.148,.22+(j%4)*.017,('rhBlue','gCanvas','rhCoral','gOxford','oakDark')[j%5],'Book')
    q.b(-.069,.434,F+.788,.418,.263,.027,'rhGalv','Laptop')
    q.b(-.069,.315,F+.906,.418,.023,.257,'rhSteel','Screen')
    q.b(-.067,.331,F+.91,.393,.012,.232,'screenBlue','Display')
    q.rod((.734,.193,F+.767),(.73,.157,F+1.059),.017,'rhBlue')
    q.rod((.73,.157,F+1.059),(.456,.369,F+1.283),.014,'rhBlue')
    cyl('Lamp',q.p(.462,.367,F+1.236),.087,.11,'rhBlue',10,.041)
    snap(q.offset(-.116,.946,pi),'RH • chair rhOcean',0,0,F)
    q=face(-17.995,2.637,-H)
    cabinet(q,0,.267,F,.686,.86,.474)
    q.b(0,.266,F+.896,.601,.456,.068,'rhWhite','Basin',.015)
    q.b(0,.094,F+1.47,.625,.039,.753,'windowGrey','Mirror')
    q.rod((0,.141,F+.937),(0,.141,F+1.129),.019,'brushedMetal',8)
    q.rod((0,.141,F+1.129),(0,.255,F+1.129),.018,'brushedMetal',7)
    q.b(-.991,.327,F+1.054,1.109,.534,2.111,'engBirch','Wardrobe')
    q.b(-.979,.615,F+1.04,.015,.042,2.068,'oakMid','Joint')
    for s in (-1,1):barrel(q,-.979+s*.049,.629,F+1.017,.037,.277)
    q=face(-19.299,.209,pi)
    q.b(0,.076,F+.444,1.298,.134,.523,'rhWhite','Heater')
    for i in range(24):q.b(.048*(i-11.5),.153,F+.431,.023,.023,.448,'rhSand','Grid')
    for s in (-1,1):
        for j in range(6):q.b(s*(.714+.054*j),.11+.036*(j%2),F+1.659,.059,.077,1.889,'rhDusk','Curtain')
    lights(-20.244,-18.336,.62,4.221,6.84,1,1,.567,.326,74)
    lamp(-19.243,.559,6.117,81,1.176,.675,(-19.123,3.338,4.716),(.831,.929,1))
    shot(750,'Ramsay Hall • a study bedroom',(-19.11,4.251,5.77),(-19.291,1.27,5.177),18.08)
def kitchen():
    group(D+'Shared kitchen')
    # A U of worktops. Fridge, hot plates, cupboards, oven and microwave.
    q=face(-17.804,2.362,H)
    for j in range(5):
        u=(j-2)*.667
        cabinet(q,u,.346,F,.665,.916,.653,'rhWhite','rhDark',2 if j%2 else 3)
        if j==1:continue
        q.b(u,.224,F+1.821,.659,.409,.647,'rhWhite','Wall cupboard')
        barrel(q,u+.211,.429,F+1.754,.046,.134)
    for j in range(4):
        u=-.667+(j%2-.5)*.271
        cyl('Ring',q.p(u,.356+(j//2-.5)*.282,F+.944),.12,.024,'ironInk',16)
    q.b(-.667,.68,F+.478,.628,.042,.764,'rhSteel','Cooker')
    q.b(-.667,.711,F+.432,.55,.029,.445,'ironInk','Oven door')
    q.b(-.667,.759,F+.692,.541,.063,.033,'brushedMetal','Handle')
    for j in range(5):boss(q,-.851+j*.095,.755,F+.803,.029,.056,'lead',9)
    # Cooker hood and splashback.
    q.b(-.667,.273,F+1.705,.786,.54,.158,'rhSteel','Extractor')
    q.b(-.667,.121,F+2.137,.436,.249,.714,'rhGalv','Flue')
    q.b(1.306,.38,F+1.093,.55,.435,.319,'rhSteel','Microwave')
    q.b(1.241,.612,F+1.096,.331,.043,.212,'ironInk','Microwave door')
    for j in (-1,0,1):boss(q,1.499,.631,F+1.103+.06*j,.013,.023,'rhWhite')
    p=face(-15.111,.239,pi)
    for j in range(6):cabinet(p,(j-2.5)*.657,.274,F,.648,.913,.533,'rhWhite','rhDark',1)
    p.b(.247,.241,F+.932,1.067,.441,.032,'brushedMetal','Sink')
    for j in (-1,1):
        p.b(.247+j*.243,.247,F+.951,.43,.372,.022,'rhSteel','Basin')
    p.rod((.165,.121,F+.941),(.165,.121,F+1.19),.017,'brushedMetal',8)
    p.rod((.165,.121,F+1.191),(.165,.329,F+1.19),.016,'brushedMetal',8)
    for x in (-1.499,-1.237):
        cyl('Kettle',p.p(x,.267,F+1.097),.097,.316,'rhGalv'if x< -1.3 else 'rhWhite',11,.06)
    for j in range(2):
        p=face(-12.59,1.201+.843*j,-H)
        p.b(0,.397,F+.962,.811,.706,1.932,'rhWhite','Fridge',.021)
        for v,h in ((.362,.589),(1.296,1.169)):
            p.b(0,.782,F+v,.803,.061,h,'rhWhite','Door',.012)
            barrel(p,.299,.823,F+v,.064,.326)
    p=face(-15.902,2.773,pi/2)
    snap(p,'RH • desk',0,0,F)
    for j in (-1,1):
        for s in (-1,1):
            q=p.offset(s*.301,j*.628,pi if j>0 else 0)
            snap(q,'RH • chair '+('rhAmber' if j>0 else 'rhBottle'),0,0,F)
    lights(-17.428,-13.121,.402,4.134,6.835,2,2,.796,.218,103)
    lamp(-15.424,.447,5.946,76,2.267,.762,(-15.482,2.897,5.043),(.779,.871,1))
    shot(751,'Ramsay Hall • shared kitchen',(-13.896,3.663,5.791),(-16.623,1.587,5.403),18.5)
def paths():
    z=(F+G)/2
    start=arrival()+[(-8.273,12.221,G),(-9.857,12.614,G),(-10.812,12.819,G),(-11.491,12.845,G),(-13.036,12.823,G),(-15.744,12.835,z),(-16.279,12.629,z),(-16.341,12.142,z),(-16.342,11.593,z),(-16.122,11.309,z),(-15.784,11.188,z),(-13.091,11.191,F),(-12.661,11.121,F),(-12.504,10.755,F),(-12.527,10.361,F),(-12.918,9.689,F),(-13.556,9.216,F),(-14.267,8.982,F),(-15.317,8.726,F),(-15.659,8.016,F),(-15.612,6.371,F),(-16.073,5.763,F),(-16.924,5.37,F)]
    route('London Block • from Maple Street to a study bedroom',pts(start+[(-18.531,5.179,F),(-18.984,4.999,F),(-19.122,4.678,F),(-19.15,3.943,F),(-19.189,3.077,F)]))
    route('Ramsay Hall • shared kitchen',pts([(-13.121,8.754,F),(-14.257,7.774,F),(-14.536,6.241,F),(-14.537,4.607,F),(-14.412,3.261,F),(-14.334,2.465,F),(-14.379,1.567,F)]))
def build():stairs();bed();kitchen();paths()

