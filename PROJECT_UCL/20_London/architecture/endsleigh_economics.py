"""Accessible interpretation of the departmental hall, reading room and lower-ground teaching.
See the evidence register for the division between measured and conjectural space."""
from north_parts import *
import math
from endsleigh_drayton import D,T,O,G,LG,BR,S,R,P,I
from endsleigh_bentham import sect
from north_physics import strip
E='nEbon';K='oakDark';M='oakMid';V='nMarble'
def panelling(f,x,X,y,z,Z,n=0):
    f.slab('Stone lining',x,X,y,y+.144,z,Z,V)
    n=n or max(1,round((X-x)/1.369))
    for j in range(n):
        w=(X-x)/n;u=x+(j+.5)*w
        frame(f,u,y-.019,(z+Z+.124)*.5,w-.142,.067,Z-z-.53,.045,'nBone',.005,n='Shallow panel')
        f.b('Quirk',u-w/2,y-.021,(z+Z)/2,.014,.046,Z-z,'nStone')
    for a,h,m in ((z+.086,.162,'nSoot'),(z+.232,.099,R),(Z-.078,.132,'nBone')):
        f.b('Stone cornice',.5*(x+X),y-.035,a,X-x,.098,h,m,.003)
def academic(f,x,y,z):
    f.b('Nameplate',x,y,z,1.088,.049,.483,'nIron',.005)
    f.txt('UCL',x+.384,y-.029,z+.079,.142)
    f.txt('Economics',x-.136,y-.029,z-.046,.116)
    f.txt('DRAYTON HOUSE',x-.166,y-.029,z-.151,.049)
def portal(f,y,w=2.047):
    doorway(f.at(0,y),G,w,2.436,K,True,True,K)
    screen(f,0,y,3.443,w+.21,.589,6,1,K,'clearPane')
    f.b('Timber head',0,y,3.918,w+.37,.213,.346,K)
    for x in (-1,1):
        f.b('Side rebate',x*(w/2+.074),y,3.375,.126,.21,.908,K)
def rooms():
    g.group('47 Drayton House / 08 Stone hall and reception')
    # Entrance and main hallway. Ground and lower decks have an actual stairwell cut out.
    for a,b,y,Y in ((-5.428,5.398,1.865,5.263),(-5.418,1.369,5.259,9.576),(4.728,5.387,5.266,9.609)):
        tile(D,'Terrazzo',a,b,y,Y,G,.72,.71,V,.003)
        D.slab('Ground slab',a,b,y,Y,G-.259,G-.064,'concreteFine')
    for x,X in ((-18.478,-5.391),(5.377,18.491)):
        D.slab('Ground slab',x,X,1.768,9.824,G-.257,G-.046,'concreteFine')
    D.slab('Office wing',-18.524,-11.527,9.82,31.723,G-.219,G,'nLino')
    D.slab('Office wing',11.535,18.514,9.82,31.717,G-.221,G,'nLino')
    D.slab('Bridge head',-12.042,-9.086,9.608,26.261,G-.253,G,'concreteFine')
    D.slab('Side return',-9.168,11.898,9.589,10.216,G-.171,G-.024,'nMantel')
    D.slab('Stone ceiling',-5.334,5.311,1.786,9.729,3.919,4.051,'plasterWhite')
    f=D.at(0,1.926,pi)
    for a,b in ((-5.458,-1.031),(1.031,5.448)):panelling(f,a,b,0,G,3.935)
    doorway(f.at(0,.086),G,1.957,2.512,K,True,False)
    for s in (-1,1):
        q=D.at(s*5.329,4.001,-s*T)
        for a,b in ((-5.586,-1.073),(1.074,2.157)) if s>0 else ((-2.144,-1.073),(1.078,5.516)):
            panelling(q,a,b,0,G,3.938)
        portal(q,0,1.944)
    # Overlooking the courtyard. A glazed pair of screens run up the stair.
    q=D.at(0,9.522)
    for a,b,z in ((-5.421,-1.783,G),(-1.783,1.061,3.455),(1.061,1.677,G),(4.411,5.404,G),(1.677,4.411,3.44)):
        panelling(q,a,b,0,z,3.97)
    screen(q,-.358,.021,1.971,2.868,2.969,4,6,'nIron','clearPane')
    screen(q,3.042,.021,1.458,2.734,4.034,5,7,'nIron','clearPane')
    q.b('Light band',3.042,.013,-.704,2.749,.192,.358,'nCast')
    q.b('Plinth',3.042,.046,-1.707,2.772,.293,1.919,'nSoot')
    # Recessed elevator surround. Only the public landing is modelled here.
    q=D.at(-4.274,7.29,T)
    q.b('Lift enclosure',0,.488,2.226,3.654,.996,3.423,'nMarble')
    frame(q,0,-.118,1.923,1.985,.278,2.85,.241,'nMantel',.004,bottom=False)
    for s in(-1,1):
        q.b('Steel panel',s*.382,-.057,1.836,.759,.142,2.614,'brushedMetal')
        q.b('Quirk',s*.023,-.143,1.818,.014,.033,2.479,'nIron')
    q.b('Indicator',0,-.092,3.499,.615,.091,.198,'nIron',.015)
    q.txt('0',0,-.146,3.495,.131,'nOrange')
    q.b('Buttons',1.296,-.131,1.694,.179,.083,.413,'eChrome',.009)
    # Concierge writing shelf, low cupboards and freestanding directory on the side.
    q=D.at(-2.816,6.419)
    q.b('Reception',0,0,1.013,2.716,.735,.978,'nFossil',.011)
    for k in range(21):q.b('Reeding',(k-10)*.123,-.378,1.079,.093,.038,.762,M,.005)
    q.b('Work surface',0,0,1.556,2.814,.858,.096,'nMarble',.009)
    q.b('Kick',0,0,.601,2.579,.752,.162,'nIron')
    q.b('Service glass',0,-.139,2.283,2.491,.016,1.413,'clearPane')
    for s in(-1,1):q.b('Glass support',s*1.211,-.142,2.277,.047,.056,1.389,'eChrome')
    q.b('Display',-.199,.041,1.936,.557,.074,.337,'nIron',.012)
    q.col('Display stand',-.193,.059,1.669,.024,.144,'eChrome')
    q.b('Terminal',.819,-.307,1.676,.131,.134,.136,I,.016)
    academic(q,0,-.412,1.093)
    q.txt('R E C E P T I O N',-.193,-.159,2.733,.119,K)
    for j,s in enumerate(('Economics reception','Research area','Teaching rooms')):
        q=D.at(4.083,1.991,pi)
        q.b('Directory',0,-.078,2.012-.286*j,1.489,.086,.263,'nGlaze',.008)
        q.txt(s,0,-.128,2.021-.286*j,.102)
    for x in(-2.839,2.717):
        for y in (3.389,7.381):
            D.col('Bronze rose',x,y,3.874,.213,.076,'bronze',16)
            D.col('Brass drop',x,y,3.695,.017,.311,'brass',10)
            D.col('Saucer',x,y,3.537,.282,.071,'bronze',16)
            D.ball('Milk glass',x,y,3.475,(.259,.259,.14),'opalWarm',16,8)
            D.light('Hall lantern',x,y,3.284,58,2.793,2.344)
    D.light('Doors',0,.934,4.843,64,3.517,1.269)
    D.light('Lower landing',3.051,9.109,2.718,57,2.654,1.283,(3.05,7.221,.079),(.796,.88,1))
def stairs():
    g.group('47 Drayton House / 09 Turn stair and lower lobby')
    rise=(G-LG)/20;run=.279;half=(G+LG)/2
    for u in (0,1):
        f=D.at(2.163,5.263) if not u else D.at(3.969,8.053,pi)
        z=(G,half)[u]
        for i in range(10):
            y=run*(i+.5);h=z-rise*(i+1)
            f.b('Stone tread',0,y,h-.068,1.598,run+.007,.136,'nStone')
            f.b('Riser',0,y-run/2+.012,h+rise/2,1.593,.027,rise+.006,'nCast')
            f.b('Anti-slip',0,y+run/2-.034,h+.004,1.597,.041,.011,'nRock')
        for k in (-1,1):
            f.path('Walnut handrail',[(.738*k,-.042,z+.924),(.738*k,run*10,z+.914-rise*10)],.033,K,9)
            for j in range(21):
                a=run*.5*j
                v=z-.5*rise*j
                f.b('Baluster',.742*k,a,v+.393,.022,.025,1.027,'bronze')
        q=f.at(-.78,0,T)
        q.tilt('Carrier',(0,z-.199),(2.831,z-1.808),-.781,1.583,.174,'concreteFine')
    D.slab('Half landing',1.347,4.785,8.051,9.656,half-.19,half,'nStone')
    D.slab('String partition',2.963,3.171,5.229,8.047,LG,half+.834,'nCast')
    for x in(1.333,4.803):
        D.b('Stone capping',x,7.398,G+.069,.146,4.331,.161,'nMantel',.005)
        D.b('Railing',x,7.391,G+.956,.059,4.306,.081,K,.008)
        for j in range(27):D.b('Guard',x,5.323+j*.157,G+.451,.019,.027,.941,'bronze')
    for j in range(12):D.b('Guard',3.008+j*.151,5.283,G+.441,.023,.031,.938,'bronze')
    D.b('Rail',3.871,5.282,G+.949,1.829,.059,.072,K,.008)
    tile(D,'Terrazzo',-11.113,4.875,2.283,5.281,LG,.615,.641,'nCast')
    tile(D,'Terrazzo',-11.122,-9.389,5.144,25.345,LG,.613,.64,'nCast')
    D.slab('Lobby lining',-11.124,4.949,2.11,2.291,LG-.079,G-.207,'wallIvory')
    D.slab('Lower service',-9.396,1.308,5.224,5.416,LG-.017,G-.226,'wallIvory')
    D.slab('Stair side',1.11,1.346,5.232,9.467,LG,G,'nMarble')
    D.slab('Stair side',4.803,4.973,2.201,9.537,LG,G,'nMarble')
    D.slab('Return',-9.519,-9.348,5.315,25.421,LG,G-.154,'plasterWhite')
    D.slab('Back wall',-18.183,-9.303,25.25,25.426,LG,G-.151,'wallIvory')
    D.slab('Suspended ceiling',-11.223,4.839,2.218,5.149,.16,.243,'nCast')
    D.slab('Ceiling over corridor',-11.272,-9.349,5.154,25.42,.184,.236,'plasterWhite')
    for x in (-9.784,-6.371,-2.721,.696,3.732):
        q=D.at(x,3.731,T)
        strip(q,0,0,.166,.093,1.629)
        D.light('Lower corridor',x,3.767,-.092,34,2.218,1.784)
    for y in (6.143,9.812,13.51,17.22,20.946,24.239):
        strip(D,-10.234,y,.19,.102,1.533)
        D.light('Teaching corridor',-10.237,y,-.067,31,1.073,2.434)
        q=D.at(-9.542,y,-T)
        q.b('Notice board',0,-.036,-1.297,2.421,.077,1.066,'nPetrol',.008)
        frame(q,0,-.092,-1.292,2.474,.083,1.121,.061,'eChrome',.004)
        for j in range(4):q.b('Notice',.491*(j-1.5),-.093,-1.276,.359,.038,.612 if j%2 else .511,'nFlor')
    q=D.at(-4.836,5.184)
    q.b('Wayfinding',0,-.019,-.941,2.329,.084,.424,'nIron')
    q.txt('B18     /     B19',0,-.069,-.938,.196)
    for x in (-16.496,-12.891):
        D.b('Rear plinth',x,2.227,-1.084,3.942,.213,3.163,'nSoot')
def place():
    with g.prototype('Economics • operator chair'):
        O.col('Lift',0,0,.283,.028,.381,'eChrome',10)
        for k in range(5):
            a=k*tau/5;x,y=.306*cos(a),.306*sin(a)
            O.rod('Star foot',(0,0,.168),(x,y,.079),.026,I,7)
            O.rod('Wheel',(x-.016,y,.047),(x+.016,y,.047),.039,I,8)
        O.b('Moulded seat',0,-.006,.471,.501,.482,.096,'nIndigo',.041)
        for s in (-1,1):
            O.path('Arm',[(s*.212,.084,.449),(s*.251,.134,.673),(s*.251,-.16,.673)],.018,I,7)
            O.b('Rest',s*.254,-.037,.697,.071,.32,.052,'nGlaze',.019)
        O.rod('Back support',(0,.126,.434),(0,.272,.744),.039,I,7)
        for i in range(7):
            x=.071*(i-3);y=.219-.046*(x/.221)**2
            O.rod('Mesh back',(x,y,.573),(x,y+.069,.991),.045,'nIndigo',8)
    with g.prototype('Economics • task station'):
        O.b('Writing desk',0,.021,.737,1.326,.758,.041,'oakLight',.008)
        for u in (-1,1):
            O.b('Side rail',.618*u,.017,.683,.056,.692,.057,'eChrome')
            for v in (-1,1):O.b('Desk leg',.608*u,.312*v,.357,.045,.044,.713,'eChrome')
        O.b('Cable trough',0,.264,.598,1.16,.131,.093,'nAttic')
        O.b('Felt division',0,.397,.878,1.333,.031,.444,'nLino',.012)
        O.b('Pedestal',.38,.133,.335,.362,.451,.661,'nCast',.01)
        for j in range(3):
            O.b('Drawer',.379,-.1,.134+.21*j,.356,.018,.194,'ePearl')
            O.b('Pull',.379,-.119,.198+.21*j,.186,.031,.021,'eChrome')
        O.b('Foot',-.071,.169,.78,.241,.161,.028,I,.006)
        O.b('Pedestal',-.061,.197,.946,.069,.048,.323,'nAttic')
        O.b('Monitor',-.071,.176,1.147,.63,.05,.384,I,.012)
        O.b('Screen',-.071,.147,1.152,.591,.012,.332,'nPetrol')
        O.b('Menu bar',-.071,.139,1.302,.581,.006,.017,'nAqua')
        for j in range(4):O.b('Icons',-.34,.135,1.257-.049*j,.022,.008,.019,('nBone','nAqua','nOrange','nMine')[j])
        O.b('Keyboard',-.07,-.136,.779,.443,.153,.032,'nIron',.007)
        for j in range(4):O.b('Keys',-.075,-.184+j*.033,.797,.417,.025,.009,'nRock',.003)
        O.ball('Mouse',.32,-.146,.787,(.034,.061,.023),I,8,5)
        O.path('Lead',[(.32,-.084,.773),(.289,.003,.776),(.233,.164,.776),(.259,.31,.759)],.004,I,5)
    with g.prototype('Economics • carrel'):
        O.b('Side panel',-.572,0,.571,.031,.684,1.154,'oakMid',.004)
        O.b('Side panel',.573,0,.571,.028,.684,1.154,'oakMid',.004)
        O.b('Desk',0,.006,.748,1.16,.716,.055,'oakLight',.007)
        O.b('Back',0,.344,.867,1.167,.039,.568,'oakMid',.004)
        O.b('Reading ledge',0,.28,1.144,1.165,.187,.036,'oakLight',.007)
        O.b('Warm lamp',0,.213,1.116,.817,.038,.024,'opalWarm')
    with g.prototype('Economics • reference case'):
        O.b('Lining',0,.139,1.149,1.007,.03,2.278,'oakMid')
        for s in (-1,1):O.b('Stile',s*.486,0,1.153,.044,.34,2.306,'oakLight')
        rng=Random(1748);mats=['nSoot','nIndigo','nBlue','nFossil','nOrange','nCast','nGarnet','nAqua']
        for j in range(7):
            O.b('Shelf',0,0,.086+j*.362,.948,.334,.035,'oakLight')
            if j==6:break
            for i in range(11 if j%2 else 14):
                h=rng.uniform(.232,.315);x=-.43+i*.063
                O.b('Volume',x,-.011,.104+j*.362+h*.5,.062,.234,h,rng.choice(mats))
                O.b('Shelfmark',x,-.132,.139+j*.362,.045,.009,.024,'inkwhite')
def bench_seat():
    with g.prototype('Economics • lecture seat'):
        for x in (-.249,.249):
            O.b('Steel leg',x,.051,.282,.033,.071,.519,I,.004)
            O.b('Foot',x,.024,.014,.053,.351,.027,'nGlaze',.003)
            O.b('Arm pad',x,.022,.629,.058,.361,.038,'oakLight',.009)
            O.b('Riser',x,.077,.577,.029,.064,.123,'nIron')
        O.b('Seat pad',0,0,.428,.474,.419,.081,'nBlue',.026)
        O.b('Moulded back',0,.194,.674,.48,.089,.484,'nBlue',.043)
        O.b('Beech back',0,.243,.685,.46,.033,.414,'oakMid',.011)
    with g.prototype('Economics • fixed table'):
        O.b('Continuous ledge',0,-.406,.731,.593,.263,.048,'oakLight',.006)
        O.b('Lip',0,-.522,.764,.594,.02,.02,'oakMid',.004)
        for s in(-1,1):
            O.b('Bracket',s*.254,-.414,.351,.034,.058,.698,'nIron')
        O.b('Document tray',0,-.404,.591,.58,.226,.03,'nAttic')
def offices():
    g.group('47 Drayton House / 10 Economics and student research')
    place()
    for s in(-1,1):
        a,b=sorted((5.43*s,18.368*s))
        D.slab('Carpet',a,b,1.827,9.694,G-.059,G,'carpetBlue' if s>0 else 'carpetGrey')
        D.slab('Soffit',a,b,1.748,9.851,3.884,4.047,'wallIvory')
        f=D.at(s*11.87,9.678)
        sect(f,-6.451,6.478,-.017,G,3.98,[(j*2.394,1.178,1.222,3.459)for j in range(-2,3)],'wallIvory',.204,'Court wall')
        for j in range(-2,3):screen(f,j*2.394,.037,2.338,1.178,2.254,3,4,'sash','clearPane')
        f.b('Radiator',0,-.111,.908,9.312,.19,.445,'nPanel',.012)
        for j in range(56):f.b('Fin',.164*(j-27.5),-.22,.899,.024,.046,.397,'nCast')
        for i in range(3):
            x=s*(7.698+i*4.231)
            for y in (3.402,5.731,8.062):
                strip(D.at(x,y,T),0,0,3.894,.102,2.971)
            D.light('Office',x,5.663,3.591,69,3.799,5.603)
        f=D.at(18.321*s,5.686,-s*T)
        f.slab('Gable lining',-3.828,3.863,.001,.167,G,4.016,'nBone')
    for x in (7.583,8.928,10.274,11.62,12.966,14.312):
        for s in (-1,1):
            D.ins('Economics • task station',x,5.392+.431*s,G,pi if s>0 else 0)
            D.ins('Economics • operator chair',x,5.397+1.263*s,G,.08+.041*(x%3)+(0 if s>0 else pi))
    for j in range(5):
        D.ins('Economics • carrel',17.838,3.29+1.187*j,G,-T)
        D.ins('Economics • operator chair',17.048,3.281+1.187*j,G,-T+.156)
    for j in range(7):
        D.ins('Economics • carrel',7.314+1.186*j,2.343,G,pi)
        D.ins('Economics • operator chair',7.313+1.186*j,3.067,G,.165*(j%3))
    for j in range(5):
        D.ins('Economics • reference case',7.87+1.02*j,9.432,G)
        D.ins('Economics • reference case',-17.859,7.42-1.023*j,G,T)
    f=D.at(6.621,2.026,pi)
    f.b('Label',0,-.017,2.594,1.448,.069,.302,'nEbon',.004)
    f.txt('STUDENT   RESEARCH',0,-.064,2.589,.102)
    q=D.at(18.232,5.674,-T)
    q.b('Felt board',0,.007,2.651,5.759,.053,1.28,'nPetrol')
    frame(q,0,-.009,2.652,5.834,.056,1.354,.05,'eChrome')
    q.txt('ECONOMICS',-1.911,-.027,2.716,.201)
    q.txt('Student research  /  30 Gordon St',-1.906,-.026,2.479,.081)
    for j in range(6):
        x=-.851+.613*j
        q.b('Research notice',x,-.034,2.691,.511,.033,.846,'nFlor')
        q.b('Heading',x,-.068,2.949,.416,.022,.077,('nIndigo','nAqua','nOrange')[j%3])
        for i in range(6):q.b('Type',x,-.068,2.81-.068*i,.37-.053*((i+j)%3),.019,.011,'nSoot')
    for x in(8.96,12.993,14.416):
        for k in range(4):D.b('Report',x+.331,4.775,1.287+.016*k,.223,.176,.014,('nGarnet','nLino','nSoot','nPetrol')[k],.003,.021*k)
    # Department reception and waiting area, framed by a simple oak/glass screen.
    f=D.at(-10.084,5.369,T)
    f.b('Counter',0,0,1.06,4.608,.709,1.091,'oakMid',.016)
    f.b('Worktop',0,0,1.606,4.728,.788,.087,'nCast',.012)
    screen(f,0,.093,2.591,4.58,1.924,3,1,'nGlaze','clearPane')
    f.b('Fascia',0,.133,3.718,4.694,.249,.279,'oakDark')
    f.txt('D E P A R T M E N T   O F   E C O N O M I C S',0,-.018,3.723,.148)
    academic(f,.033,-.369,1.224)
    for s in(-1,1):
        f.ins('Economics • task station',1.154*s,.801,G,pi)
        f.ins('Economics • operator chair',1.127*s,1.587,G)
        f.ins('Economics • carrel',1.082*s,4.944,G)
        f.ins('Economics • operator chair',1.072*s,4.168,G,pi)
    for j in range(4):D.ins('Economics • operator chair',-7.074-j*1.243,8.668,G,.11)
    for z in (.749,1.234,2.919):f.b('Trim',0,.111,z,4.597,.129,.034,'oakDark')
def lecture():
    g.group('47 Drayton House / 11 B19 • teaching theatre')
    bench_seat()
    # Side entrance on the inner wall of the former offices. The platform is level with the lobby.
    f=D.at(-14.611,15.324)
    f.slab('Basement slab',-3.601,3.59,-6.944,9.948,LG-.317,LG-.039,'concreteFine')
    f.slab('Carpet',-3.633,3.516,.012,9.994,LG-.057,LG,'carpetGrey')
    f.slab('Suspended ceiling',-3.676,3.524,.064,9.968,.133,.289,'plasterWhite')
    f.slab('Return',-3.726,-3.532,-6.926,9.984,LG,.241,'wallIvory')
    f.slab('Front wall',-3.633,3.503,-.039,.098,LG,.261,'wallIvory')
    f.slab('Acoustic panels',-3.546,-3.486,.218,9.737,LG+.181,.097,'nLino')
    for i in range(12):f.b('Panel seam',-3.473,.267+i*.841,-1.228,.019,.024,2.612,'nStone')
    for x in (-2.977,2.977):f.b('Service route',x,5.018,-.019,.893,9.982,.316,'nCast')
    for j in range(16):f.b('T bars',.029,.661*j,.121,5.121,.021,.036,'nCast')
    for j in range(9):f.b('T bars',.636*(j-4),4.921,.116,.02,9.728,.038,'nCast')
    # Two groups leave a clear central aisle.
    for k in range(7):
        y=3.254+.914*k
        for x in(-2.309,-1.714,-1.119,-.524,.524,1.119,1.714,2.309):
            f.ins('Economics • lecture seat',x,y,LG)
            f.ins('Economics • fixed table',x,y,LG)
    for x in (-1.895,1.895):
        for k in range(4):
            y=1.694+2.246*k
            f.b('LED luminaire',x,y,.084,.591,1.187,.061,'nIron',.004)
            f.b('Diffuser',x,y,.045,.55,1.143,.018,'opalGlow')
        f.light('B19',x,5.468,-.116,121,2.407,6.799)
    # An original, small demand graph and regression plot. No web content appears in the render.
    t=f.at(0,.217,pi)
    t.b('Projection housing',0,-.139,-.109,3.814,.213,.227,I,.007)
    t.b('Projection surface',0,-.134,-1.017,3.572,.063,1.737,'eSky')
    frame(t,0,-.171,-1.013,3.661,.068,1.787,.051,'nIron',.005)
    t.txt('ECONOMICS',-1.111,-.173,-.355,.172,'nPetrol')
    t.txt('Demand   and   equilibrium',.927,-.173,-.372,.094,'nAqua')
    for x in (-1.389,.401):
        t.path('Axes',[(x,-.171,-.616),(x,-.171,-1.597),(x+1.133,-.171,-1.597)],.009,I,5)
    t.path('Elasticity',[(-1.348+j*.093,-.173,-1.519+.89*math.exp(-.29*j))for j in range(12)],.014,'nBlue',6)
    t.path('Supply',[(-1.328,-.176,-1.529),(-.31,-.176,-.723)],.012,'nGarnet',6)
    t.path('Regression',[(.468,-.176,-1.486),(1.464,-.176,-.769)],.012,'nGarnet',6)
    rnd=Random(2026)
    for j in range(29):
        x=.484+rnd.random()*.952;z=-1.413+.707*(x-.511)+rnd.uniform(-.132,.132)
        t.ball('Data point',x,-.177,z,.019,'nPetrol',6,4)
    for x in(-2.488,2.516):
        t.b('Writing board',x,-.123,-1.154,1.256,.099,1.576,'boardGreen')
        frame(t,x,-.152,-1.141,1.311,.093,1.621,.046,'eChrome')
        t.b('Loudspeaker',x,-.19,-.134,.257,.27,.399,I,.016)
    # Visualiser, lectern and restrained audiovisual details.
    f.b('Lectern',-1.913,1.39,LG+.533,.957,.614,1.032,'oakMid',.014)
    f.b('Top',-1.897,1.381,LG+1.089,1.127,.786,.078,'nEbon',.007)
    f.b('Touch panel',-1.681,1.387,LG+1.218,.361,.091,.231,I,.007)
    f.path('Microphone',[(-2.147,1.457,LG+1.134),(-2.147,1.454,LG+1.358),(-2.092,1.332,LG+1.428)],.009,I)
    u=f.at(-1.906,1.71,pi);u.txt('UCL',0,-.008,LG+.71,.183)
    f.col('Projector drop',0,4.621,-.054,.028,.307,'nIron')
    f.b('Projector',0,4.621,-.22,.431,.369,.138,'ePearl',.016)
    f.rod('Lens',(-.132,4.396,-.222),(-.132,4.496,-.222),.057,'nIron',12)
    f.light('Speaker',0,1.616,-.162,54,4.633,1.707)
    # Adjacent B18 common room and B19 doorway are opposite the courtyard side.
    q=D.at(-11.066,0,T)
    for a,b,z in ((2.21,10.051,LG),(10.053,11.469,-.345),(11.47,16.062,LG),(16.063,17.717,-.327),(17.717,25.363,LG)):
        q.slab('Wall',a,b,0,.183,z,.271,'wallIvory')
        if z==LG:q.slab('Skirting',a,b,-.018,.177,LG,LG+.116,'nGlaze')
    for y,w,v in ((10.762,1.321,'B18'),(16.889,1.543,'B19')):
        doorway(q.at(y,.063),LG,w,2.272,'nPetrol',False,False)
        q.b('Door label',y,-.059,-.044,.617,.083,.21,'nAqua',.004)
        q.txt(v,y,-.106,-.038,.129)
        q.b('Sign',y+w*.5+.324,-.052,-1.228,.426,.076,.219,'nGlaze',.004)
        q.txt(v,y+w*.5+.325,-.096,-1.227,.108)
        q.b('Threshold',y,.067,LG-.037,w+.093,.487,.076,'nRock')
    g.group('47 Drayton House / 12 B18 • common room')
    f.slab('Floor',-3.66,3.541,-6.913,.015,LG-.063,LG,'nLino')
    f.slab('End wall',-3.651,3.602,-7.061,-6.891,LG,.327,'wallIvory')
    f.slab('Ceiling',-3.651,3.61,-7.041,.194,.141,.312,'nBone')
    for i in range(3):
        x=-2.315+i*2.281
        strip(f,x,-3.43,.137,.087,3.327)
        f.light('Common room',x,-3.486,-.107,52,1.922,3.927)
    f.b('Splashback',-.033,-6.791,-1.062,5.925,.157,1.188,'nAqua')
    for i in range(8):
        x=(i-3.5)*.734
        f.b('Base cabinet',x,-6.521,LG+.443,.721,.659,.856,'oakLight',.01)
        f.b('Handle',x+.251,-6.171,LG+.744,.117,.031,.019,'eChrome')
    f.b('Work surface',0,-6.472,LG+.896,5.964,.848,.055,'nGlaze')
    f.b('Basin',-1.229,-6.452,LG+.933,.613,.512,.031,'eChrome',.009)
    f.path('Spout',[(-1.237,-6.643,LG+.95),(-1.237,-6.643,LG+1.249),(-1.237,-6.433,LG+1.251),(-1.237,-6.421,LG+1.199)],.014,'eChrome')
    for j in range(4):f.b('Coffee mug',j*.176+.263,-6.392,LG+.993,.111,.114,.144,'nCast',.031)
    m=f.at(-3.472,-3.769,T)
    m.b('Cork board',0,0,-1.096,3.462,.098,1.226,'nMine')
    frame(m,0,-.067,-1.098,3.526,.091,1.287,.051,'oakMid')
    for j in range(5):
        m.b('Student notices',.656*(j-2),-.071,-1.119,.552,.031,.823,('nAqua','nCast','nLino','nBlue','nCast')[j])
        for i in range(4):m.b('Type',.656*(j-2),-.101,-.989-.075*i,.436-.044*(i%3),.013,.017,'nSoot')
    m.txt('B18',-1.314,-.092,-.859,.121)
    m=f.at(0,-.075)
    m.b('Fabric panel',0,0,-1.181,4.971,.116,1.216,'nAqua')
    m.txt('E C O N O M I C S',0,-.067,-1.169,.241,'nFlor')
    for j in range(5):
        m.b('High back',.928*(j-2),-.178,-1.991,.923,.264,.973,'nIndigo',.088)
        m.b('Lounge seat',.929*(j-2),-.539,-2.311,.923,.685,.32,'nIndigo',.072)
    for j in range(4):
        f.b('Kitchen wall unit',-.904+1.042*j,-6.611,-.536,1.024,.337,.919,'oakLight',.011)
        f.b('Cabinet pull',-.431+1.042*j,-6.429,-.77,.036,.036,.29,'eChrome')
    f.b('Kettle base',1.496,-6.447,-1.706,.313,.251,.08,I,.009)
    f.col('Kettle',1.498,-6.454,-1.542,.109,.277,'eChrome',12,.086)
    f.b('Appliance',-2.442,-6.448,-1.567,.621,.446,.375,'nCast',.026)
    f.b('Glass door',-2.497,-6.214,-1.559,.434,.029,.277,'nIron',.021)
    for k in range(2):
        x=-1.777+k*3.059
        f.col('Tabletop',x,-2.597,LG+.72,.724,.054,'nCast',20)
        f.col('Pedestal',x,-2.597,LG+.348,.081,.689,'eChrome',10)
        for i in range(4):
            a=i*T+.046*k
            f.ins('Economics • operator chair',x+1.033*sin(a),-2.597+1.033*cos(a),LG,-a+.092)
def views():
    D.cam(249,'Drayton House · entrance hall',(.174,2.779,2.123),(-1.147,7.284,2.164),17.651)
    D.cam(250,'Economics · student research area',(6.742,8.728,2.191),(12.522,4.557,1.733),19.671)
    D.cam(251,'Drayton House · B19',(-12.134,24.883,-1.089),(-14.883,16.938,-1.427),20.806)
    D.cam(252,'Economics · B18',(-11.573,10.786,-1.139),(-15.813,11.841,-1.468),15.88)
    start=[(-.181,-5.383,.066),(-.012,-2.831,.066),(0,-1.388,G),(0,1.756,G),(.027,3.458,G)]
    D.walk('Economics • portico to research area',start+[(.921,3.986,G),(5.347,3.996,G),(6.633,4.053,G),(6.661,6.193,G),(6.686,7.499,G),(9.772,7.597,G),(13.927,7.526,G)])
    D.walk('Economics • departmental reception',start+[(-.481,3.954,G),(-5.296,4.015,G),(-7.138,4.067,G),(-8.342,5.127,G)])
    half=(G+LG)/2
    D.walk('Drayton House • lower-ground teaching',[(.173,3.921,G),(1.536,4.126,G),(2.13,4.781,G),(2.154,5.226,G),(2.148,8.076,half),(2.278,8.674,half),(3.744,8.724,half),(3.98,8.29,half),(3.966,8.061,half),(3.963,5.241,LG),(3.912,3.819,LG),(.019,3.713,LG),(-9.81,3.717,LG),(-10.261,4.399,LG),(-10.263,10.762,LG),(-10.269,16.366,LG),(-10.506,16.846,LG),(-11.487,16.893,LG),(-13.122,17.168,LG),(-14.638,17.291,LG)])
    D.walk('Economics • common room',[(-10.271,11.572,LG),(-10.393,10.798,LG),(-11.573,10.749,LG),(-13.766,10.68,LG)])
def build():
    rooms();stairs();offices();lecture();views()
