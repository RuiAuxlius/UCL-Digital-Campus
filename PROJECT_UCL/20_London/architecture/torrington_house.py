"""Mullard House. Field-derived stepped silhouette, independently articulated public elevations."""
from torrington_parts import *
def ribbon():
    for i in range(4):
        with kit('Ribbon '+str(i)):
            f=Face(0,0)
            f.b(0,-.106,1.64,6.047,.232,3.28,'brickHall' if i!=1 else 'stockFitz','Brown brick spandrel')
            f.b(0,.014,1.697,5.674,.086,1.894,'tpGrille','Outer gasket')
            for j in range(6):
                x=(j-2.5)*.929
                m=('tpHaze','tpGlass','windowGrey','glowCurtain')[(i*3+j*(j%2+1))%4] if i==3 else ('tpHaze','tpFilter','tpGlass')[(i+j//3)%3]
                f.b(x,.082,1.722,.907,.046,1.744,m,'Ribbon glass')
                f.b(x-.462,.111,1.723,.041,.057,1.78,'tpSilver','Interlock')
                if (j+i)%3!=0:
                    f.b(x,.11,2.385,.917,.06,.044,'sash','Opening light')
                if (j+i)%5==3:
                    for a in range(6):f.b(x,.131,2.288-.069*a,.826,.016,.021,'tpSilver','Blind')
            for j in (-1,1):
                f.b(j*2.824,.071,1.708,.107,.149,1.917,'sash','Thermal break')
                f.b(0,.077,1.719+j*.911,5.739,.151,.084,'tpSilver','Sill')
                f.b(j*2.905,.041,1.632,.089,.24,3.26,'stoneStreak','Mastic')
            f.b(0,.149,.790,5.749,.171,.041,'stoneDoll','Drip')
            f.b(3.022,.106,1.64,.291,.277,3.278,'pale','Projecting rib')
            f.b(3.022,.255,1.64,.266,.036,3.231,'sash','Pale facing')
    group(Z+'01 / Eight rows of ribbon windows')
    # Front 7-bay block starts at a setback of approximately thirteen metres.
    slab(-54.633,-12.43,13.287,25.069,9.213,35.477,'stockFitz','Tower • backspan')
    r=Random(2829)
    for f in (q(-54.633,13.269),q(-12.43,25.089,pi)):
        stride=42.203/7
        for i in range(8):
            for j in range(7):
                snap(f,'Ribbon '+str(r.choices([0,1,2,3],[4,2,3,1])[0]),(j+.5)*stride,0,9.244+3.279*i,(stride/6.044,1,1))
        f.b(0,.091,22.333,.229,.209,26.208,'pale','Return')
        f.b(21.1,.109,35.595,42.282,.622,.178,'tpGranite','Capping')
        for j in range(29):
            t=j*1.5
            f.rod((t,.17,35.52),(t,.917,35.699),.041,'ironInk')
            if j<28:f.rod((t,.917,35.7),(t+1.5,.917,35.7),.046,'ironInk')
    g=q(-12.412,19.185,pi/2)
    # Pale east gable with a sparse row of punched openings.
    for i in range(26):
        for j in range(6):
            g.b((j-2.5)*1.968,.02,9.181+(i+.5)*1.015,1.962,.177,1.008,'stoneDoll' if (i+3*j)%16==2 else 'trim','Ashlar facing')
    for i in range(8):
        for j in range(3):
            x=(j-1)*2.384
            panes(g,x,.129,10.856+i*3.279,1.27,1.51,2,'tpFilter')
            relief(g,x,.192,10.856+i*3.279,1.41,1.69,'stoneDoll',.071,.143)
    g.b(0,.078,35.581,11.95,.487,.191,'lead','Parapet')
    slab(-54.707,-12.391,13.198,25.105,35.471,35.596,'lead','Warm flat roof')
    slab(-54.521,-16.147,14.942,24.413,35.502,38.207,'stockHearth','Upper storey')
    for i in range(12):panes(F,-52.892+i*3.093,-14.933,37.017,2.71,1.637,3,'tpFilter')
    slab(-54.634,-16.05,14.788,24.512,38.189,38.343,'lead','Parapet')
    slab(-54.692,-19.742,17.841,24.572,38.286,40.542,'tpPearl','Equipment deck')
    for i in range(6):plant(*pt(-22.463-i*5.736,20.814,40.516),3.16,4.37,.812 if i in (0,3,4) else 2.83)
    slab(-54.449,-46.934,25.046,29.385,-.081,32.904,'brickHall','Rear projection')
    group(Z+'02 / West wing • stair glazing and canopy')
    slab(-66.05,-54.598,8.459,24.818,-.116,40.941,'stockHearth','West wing')
    slab(-58.702,-54.571,24.78,29.385,.004,32.931,'brickHall','Rear stair')
    for i in range(11):
        g=q(-66.052,16.415,-pi/2)
        for j in range(4):panes(g,(j-1.5)*3.865,.143,i*3.565+2.356,3.35,1.94,3,'tpGlass')
    slab(-66.092,-54.59,8.405,24.864,40.906,41.106,'lead','Plant kerb')
    plant(*pt(-59.12,18.007,41.058),7.81,4.44,2.27)
    # Portland cladding and vertical aluminium fins, projected wing.
    for i in range(27):
        for j in range(5):item('Panel',-61.899+j*1.314,5.31,4.025+(i+.5)*1.354,1.309,.297,1.347,'trim' if (i+9*j)%11 else 'stoneDoll')
    slab(-62.536,-56.089,5.443,8.731,3.572,40.706,'stoneDoll','Stair enclosure')
    for s in (-1,1):
        for i in range(10):panes(F,-59.313+s*2.571,-5.068,5.94+i*3.392,.81,1.192,1,'tpGlass')
    for i in range(22):
        panes(F,-59.358,-5.111,5.047+i*1.584,3.607,1.583,6,('tpSilver','tpGlass','tpFilter')[i%3])
        item('Half landing',-59.336,5.024,5.26+i*1.584,3.605,.092,.104,'steel')
    slab(-62.673,-55.901,4.92,8.594,40.49,40.745,'lead','Lead coping')
    slab(-62.534,-56.107,5.193,8.497,0,3.611,'stockCoal','Porch wall')
    slab(-62.685,-55.476,2.796,5.306,3.498,3.743,'ironInk','Projecting metal canopy')
    slab(-62.605,-55.536,2.891,5.267,3.483,3.507,'sash','Porch soffit')
    for x in (-62.523,-55.649):
        rod((x,2.914,.007),(x,2.914,3.606),.045,'ironInk')
        rod((x,2.917,2.794),(x,3.293,3.587),.037,'ironInk')
    panes(F,-59.041,-5.114,2.031,4.379,2.81,4,'windowGrey','ironInk')
    glazed(q(-58.987,4.941),1.849,2.444,.626,False,'ironInk')
    item('Red rolling door',-64.232,8.383,1.525,3.01,.176,3.052,'tpWine')
    for j in range(14):item('Slat',-64.232,8.277,.113+j*.204,2.981,.042,.048,'tpUmber')
    for j in range(7):
        panes(F,-64.239,-8.353,5.871+3.238*j,2.819,1.909,3,'tpGlass')
    # Public ramp, steps, frosted glass. Entry to west wing remains closed.
    slab(-66.21,-54.51,-.24,8.413,-.109,.005,'tpPavement','Forecourt')
    slab(-62.234,-56.453,3.183,5.186,-.004,.626,'step','Threshold')
    steps(-59.999,-56.455,1.824,.34,4,.006,.155)
    g=q(-60.873,0,pi/2)
    g.poly([(-1.068,.004),(3.244,.004),(3.244,.627),(-1.068,.118)],-.843,.843,'step','West entrance ramp')
    steps(-61.766,-59.999,-1.421,.358,1,.005,.113)
    for x in (-61.636,-60.128):
        rail(x,-1.04,.12,3.209,.628,n=3)
        rail(x,3.209,.628,4.865,.628,n=1)
    rail(-56.615,1.721,.108,3.31,.662,n=1)
    slab(-56.237,-54.427,.226,4.761,-.101,.619,'verdeAntique','Plinth')
    slab(-56.256,-54.401,.185,4.778,.617,.668,'trim','Cap')
    item('Wing sign',-55.302,.763,1.685,.825,.119,2.031,'ironInk',.008)
    tone(F,'UCL',-55.302,-.696,2.434,.171,'inkwhite')
    tone(F,'Torrington Place',-55.302,-.695,2.239,.079,'inkwhite')
    item('Map board',-55.302,.699,1.695,.754,.016,.638,'gCanvas')
    rng=Random(222)
    for i in range(30):
        item('Campus map',-55.561+(i%5)*.133,.686,1.464+(i//5)*.092,rng.uniform(.036,.114),.007,.075,rng.choice(('gSun','gRose','gFern','gSky','gBiscuit')))
    for x in (-65.589,-62.876):
        cyl('Bollard',pt(x,-.233,.453),.074,.905,'gSun',12)
        for z in (.64,.829):cyl('Band',pt(x,-.233,z),.076,.096,'tpCarbon',12)
def podium():
    group(Z+'03 / Serpentinite and dark stock • podium')
    slab(-54.566,.01,1.089,13.966,4.249,8.768,'stockSoot','Podium')
    slab(-54.59,0,1.111,14.017,8.762,8.954,'lead','Flat roof')
    # Open rectangular lights cut into the canopy, alternate with dark brick piers.
    w=54.565/9
    for i in range(9):
        x=-54.573+(i+.5)*w
        slab(x-w/2,x+w/2,-.021,.218,8.656,9.088,'stockCoal','Front parapet')
        slab(x-w/2,x+w/2,.005,.297,9.078,9.143,'stoneStreak','Cap')
        for s in (-1,1):
            slab(x+s*w*.436-.393,x+s*w*.436+.391,.219,1.099,8.616,8.941,'trim','Light well reveal')
        panes(F,x-.797,-1.042,6.571,3.924,3.593,4,'tpFilter')
        item('Meeting rail',x-.796,.978,7.429,3.924,.075,.097,'sash')
        panes(F,x+2.033,-1.045,5.918,.834,1.512,1,'windowGrey','trim')
        relief(F,x+2.033,-.986,5.918,.881,1.642,'stoneDoll')
        slab(x-w/2,x+w/2,.091,1.167,4.105,4.436,'verdeAntique','Balcony edge')
        slab(x-w/2,x+w/2,.031,1.162,4.419,4.477,'step','Balcony coping')
        for j in range(4):
            t=x-w/2+j*w/4
            post(F,t,-.165,4.476,1.081,.024,'ironInk')
            for k in range(1,10):item('Square baluster',t+k*w/40,.164,4.927,.021,.021,.876,'ironInk')
        for z in (4.539,5.396,5.552):item('Balustrade',x,.161,z,w,.049,.041 if z<5.5 else .062,'ironInk')
    slab(-54.574,-54.452,.201,1.112,8.598,8.919,'trim','Sill end')
    for i in range(7):
        for j in range(4):
            item('Lead joint',-54.573+(i+.5)*5.721,3.214+2.687*j,8.953,5.699,.041,.038,'steel')
    item('Handrail',-33.654,12.141,9.868,41.867,.044,.049,'ironInk')
    for x in range(-54,-12,2):post(F,x,-12.141,8.929,.941,.023,'ironInk')
    slab(-54.58,-54.37,.042,13.431,.002,8.96,'stoneDoll','West return')
    g=q(-54.582,0,-pi/2)
    for i in range(3):
        f=-2.507-i*4.412
        panes(g,f,.008,2.576,3.46,2.935,3,'windowGrey','ironInk')
        panes(g,f,.009,6.823,3.481,1.789,4,'tpFilter')
    slab(-54.608,-53.858,-.018,.412,.001,8.93,'verdeAntique','Serpentinite return')
    # Clear out the classroom section for daylight. Only its sides, heads and cills receive solid infill.
    for a,b in [(-54.211,-29.28),(-21.982,-19.418)]:
        slab(a,b,.283,.608,.001,4.154,'stockSoot','Opaque backing')
    for j in range(14):
        x=-54.283+(j+.5)*2.473
        item('Bastite panel',x,.053,.426,2.469,.107,.829,'verdeAntique',.002)
    for j in range(28):
        x=-54.284+(j+.5)*1.2365
        item('Glazing fin',x-.619,.061,2.439,.076,.166,3.199,'ironInk')
        item('Top ventilation panel',x,.093,3.581,1.206,.038,.764,'tpGrille')
        for k in range(4):item('Perforated frame',x-.47+.313*k,.049,3.548,.026,.059,.689,'aluminiumNight')
        m='clearPane' if -29.318<x<-21.884 else 'windowGrey' if j%7 not in (0,4) else 'tpFilter'
        item('Vitrine pane',x,.127,2.374,1.196,.032,1.651,m)
        for z in (.861,1.537,3.225,3.977):item('Black section',x,.053,z,1.246,.139,.084,'ironInk')
        item('Vitrine foot',x,.097,1.195,1.223,.121,.681,'aluminiumNight')
        if j in range(6,14):
            colour=('gSun','engMustard','tpAzure','gCarnation','gApricot','gEnamel','tpAzure','gSun')[j-6]
            item('Event banner',x,.015,1.196,1.125,.025,.576,colour)
            tone(F,('Health','Cities','Research','Society','Design','Climate','Data','UCL')[j-6],x,.003,1.223,.127,'ironInk')
            for k in range(2):item('Banner rule',x+.164,-.004,1.084-.044*k,.533-.21*k,.006,.008,'ironInk')
    item('Return jamb',-19.533,.094,2.032,.229,.219,4.061,'ironInk')
    slab(-19.411,-18.687,.003,3.63,.01,4.194,'tpStone','Entry return')
    slab(-5.716,-3.71,.016,1.226,.01,4.21,'verdeAntique','Entry return')
    for x in (-5.419,-4.657,-3.972):
        for j in range(5):item('Serpentinite slabs',x,.003,(j+.5)*.812,.755,.038,.808,'verdeAntique')
    slab(-3.782,.012,10.161,13.979,-.116,4.339,'stockCoal','Service yard')
    for x in (-3.758,-.143):slab(x-.103,x+.103,.076,10.281,-.081,4.346,'stockCoal','Vehicle access')
    slab(-3.832,-.043,-.139,10.244,-.097,.003,'tpAsphalt','Loading ramp')
    item('Loading shutters',-1.993,2.613,1.757,3.491,.112,3.508,'tpGrille')
    for j in range(24):item('Slat',-1.991,2.526,.084+j*.142,3.481,.036,.056,'steel')
    for s in (-1,1):
        for i in range(7):
            u=-1.991+s*(1.003+i*.103)
            F.b(u,-.278-i*.282,1.76,.126,.092,3.476,'tpFog','Folding gate')
            F.b(u,-.259-i*.282,1.76,.037,.129,3.479,'lead','Fold')
        for h in (.156,.298,2.466):
            rod((-1.99+s*1.62,.209,h),(-1.99+s*1.161,2.218,h),.029,'tpGrille')
    for u in (-18.631,-5.297):
        item('Rail end',u,.118,4.442,.125,.172,.216,'ironInk')
    for i in range(14):
        u=-54.321+i*2.483
        item('Sealed plinth joint',u,.003,.414,.011,.009,.799,'tpGrille')
    item('Loading lintel',-1.99,1.32,3.89,3.56,.247,.732,'tpStone')
    tone(F,'HEAD ROOM   3.4 m',-1.989,-1.171,3.877,.184,'ironInk')
    slab(-54.521,-29.138,.649,13.293,.641,4.262,'stockCoal','Training wing')
    slab(-4.189,-3.777,.586,13.961,-.089,4.241,'stockCoal','East jamb')
    # West return above the rear wing.
    slab(-54.597,-12.351,13.276,25.108,4.217,9.283,'stockFitz','Two floor return')
    slab(-54.554,-25.647,13.271,25.096,.668,4.252,'stockSoot','Rear range')
    slab(-25.664,-12.426,17.214,25.063,.646,4.254,'stockHearth','Rear range')
    for j in range(15):
        for z in (2.42,6.547):panes(q(-13.791-j*2.715,25.11,pi),0,.072,z,2.16,2.237,2,'windowGrey')
def build():
    ribbon();podium()
    view(460,'Mullard House • from the east',(3.144,-11.381,1.75),(-19.457,3.111,9.816),20)
    view(461,'Mullard House • ribbons and west wing',(-65.681,-12.05,1.759),(-45.71,2.88,10.071),18)
    view(462,'Torrington Place • west entrance',(-60.987,-6.323,1.576),(-59.571,4.561,3.207),23)
    view(463,'Mullard House • serpentinite and ironwork',(-43.27,-3.153,1.491),(-34.677,.05,2.542),27)
    view(464,'1–19 Torrington Place • upper floors',(-3.541,-24.617,34.073),(-36.675,13.56,21.672),30)
