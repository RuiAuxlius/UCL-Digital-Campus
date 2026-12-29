"""Chadwick Building. Room disposition follows Fig. 1 in Aktas et al. (2017).
The portico datum is retained and separate rooms are fitted to that envelope.
"""
from teaching_west import *
C=West(False)
C.street_lights=tuple(C.gx+i*(76.06-18.39)/round((76.06-18.39)/3.3) for i in (-2,-1,1,2))
D='57 Chadwick / '
STAIR=(62.511,-54.347)
HOLE=box(60.875,-54.349,64.145,-48.901)
H7=Room(66.412,-60.565,T,G)
H8=Room(72.142,-64.599,0,G)
LAB=Room(43.464,-56.498,pi,G)
R102=Room(25.317,-56.574,pi,Z[1])
R218=Room(55.441,-51.629,T,Z[2])
R223=Room(75.337,-51.629,T,Z[2])
def closures(f,k):
    # Small studies, on the quadrangle side and beyond the teaching rooms, are closed.
    for j,x in enumerate((31.811,40.918,46.413,55.243,58.343)):
        if k==2 and 43.469<x<55.527:continue
        closed(f.at(x,-54.415),('G0'+str(j+2))if not k else str(100*k+4+j))
    for j,x in enumerate((22.611,29.542,38.667,46.883,54.263,61.17,66.111,71.132)):
        if k==0 and not (50.491<x<58.699):continue
        if k==1 and x<31.584:continue
        closed(f.at(x,-56.378,pi),str(100*k+11+j)if k else 'G06')
    notice(f.at(35.313,-54.421),'Civil, Environmental and Geomatic Engineering',3.341,45+k,'tCivic')
    notice(f.at(26.451,-54.421),'UCL    /    CEGE',2.714,543+k,'tSage')
    for x in(38.809,57.101):radiator(f.at(x,-54.434),0,1.508)
def section(f,k,z):
    # Two stair flights from the lower corridor. High-level service ledges and dark skirtings.
    if k<2:
        q=f.at(*STAIR)
        staircase(q,z,wall='tCivic' if k else'tTeal')
        q.txt(str(k+1),0,5.315,z*.5+1.744,.629)
        q.txt('CHADWICK',0,5.314,z*.5+1.148,.148)
    else:
        f.b('Handrail',61.718,-54.329,1.038,1.698,.047,.05,I)
        for j in range(15):f.b('Baluster',60.94+.111*j,-54.329,.51,.021,.022,1.041,I)
    for x in(60.762,64.236):f.b('Stair wall',x,-51.596,z/2,.17,5.434,z,W)
    if k==0:
        # West entrance and two classes. The meeting area on the left opens from the quad.
        for x,door in ((66.412,-58.432),(68.785,-58.723)):
            f.at(x,0,T).wall(C.y,-56.429 if x<67 else -54.293,0,0,z,W,[(door,1.508,2.24)])
        f.wall(25.349,66.398,-56.459,0,z,W,[(37.007,1.843,2.263),(49.493,1.822,2.263)])
        for x in(34.841,52.073,58.773):f.b('Partition',x,-60.523,z/2,.145,8.248,z,W)
        f.wall(C.x,60.766,-54.337,0,z,W,[(C.cx,2.141,2.944)])
        f.wall(64.236,68.789,-54.337,0,z,W)
        for x in(C.cx-1.164,C.cx+1.164):
            f.b('Side lining',x,-51.592,1.734,.164,5.484,3.476,W)
        f.slab('Lobby head',C.cx-1.182,C.cx+1.182,-54.329,-48.868,3.283,3.448,W)
        f.b('Lobby ceiling',67.596,-60.558,3.39,2.238,8.213,.174,W)
        f.slab('Welcome',24.906,25.393,-64.762,-56.408,0,z,W)
        f.b('Information desk',22.219,-60.911,.512,3.198,.807,1.031,'oakMid',.012)
        f.b('Counter',22.219,-60.916,1.045,3.336,.942,.069,'nWash',.012)
        f.ins('Tutorial • desktop PC',21.892,-60.917,1.082)
        taskchair(f,21.905,-61.722,pi)
        q=f.at(22.178,-60.477,pi)
        q.b('Office strip',0,0,.668,2.794,.052,.453,'tTeal')
        q.txt('UCL    /    Student Information',0,-.038,.68,.157)
        q=f.at(22.104,-64.507,pi)
        for x in(-1.651,1.653):daylight(q,x,0,1.984,1.407,2.463)
        q.b('Back panel',0,-.165,2.131,1.652,.071,1.641,'tDeep')
        q.txt('UCL',0,-.219,2.371,.346)
        q.txt('C E G E',0,-.222,1.842,.191)
        for q,l in ((f.at(24.894,-60.614,-T),7.969),(f.at(19.016,-61.374,T),6.611),(f.at(22.052,-64.586,pi),5.586)):
            q.dado(-l*.5,l*.5,-.012,'tDeep',.139)
            q.b('Dado rail',0,-.014,.821,l,.043,.062,'oakMid',.005)
            q.b('Picture rail',0,-.013,3.306,l,.056,.083,'nBone',.004)
        f.light('CEGE | information',22.124,-61.242,3.988,292.,4.933,4.286)
        for x in(20.314,23.908):strip(f,x,-61.384,4.398,.274,3.684)
        notice(f.at(24.844,-58.649,-T),'Civil Engineering',2.767,71)
        notice(f.at(19.121,-60.617,T),'Undergraduates',2.901,29,'tSage')
        for x,y in ((67.581,-60.432),(C.cx,-51.715)):
            strip(f,x,y,3.27,.317,3.651)
            f.light('CEGE | entrance',x,y,3.148,104.,1.756,4.339)
        q=f.at(66.496,-62.812,T)
        q.b('Wall panel',0,0,1.718,1.724,.053,1.554,'tTeal')
        q.txt('Chadwick',0,-.036,2.044,.205)
        q.txt('G07     G08',0,-.036,1.561,.171)
        # Visible beyond the open street door. A separate landing directory sits
        # at typical eye height and the fluted timber lining wraps both returns.
        C.street.b('Fanlight',0,.067,3.666,1.73,.042,.681,'glow')
        for v in(-1,1):
            r=f.at(67.593+v*1.106,-62.251,-v*T)
            r.dado(-2.292,2.292,-.011,'tDeep',.159)
            for j in range(37):r.b('Lining',(j-18)*.1234,-.013,.49,.121,.051,.668,'oakMid',.003)
            r.b('Cap',0,-.025,.833,4.623,.089,.056,'oakLight',.004)
            r.b('Crown',0,-.027,2.738,4.587,.099,.087,'nBone',.007)
        r=f.at(68.699,-63.103,-T)
        r.panel(0,-.046,1.759,1.429,1.394,'tDeep','nCast',.083)
        r.txt('UCL',.391,-.099,2.233,.239)
        r.txt('Chadwick Building',0,-.099,1.951,.123)
        for j,(key,t)in enumerate((('2','2.18    /    2.23'),('1','Classroom 102'),('G','G07    /    G08'))):
            h=1.716-j*.212
            r.b('Directory rule',0,-.091,h+.107,1.269,.008,.009,'nBone')
            r.b('Floor',-.523,-.092,h,.203,.011,.182,'tTeal')
            r.txt(key,-.523,-.109,h,.126)
            r.txt(t,.101,-.102,h,.112)
        r=f.at(68.699,-61.256,-T)
        notice(r,'CEGE   /   News',1.664,13,'tCivic')
        f.b('Entrance trim',67.578,-59.973,2.685,2.012,.074,.377,'tInk')
        f.txt('Civil Engineering    /    UCL',67.577,-60.022,2.666,.124)
        for xx,w in ((37.007,1.843),(49.493,1.822)):hall_door(f.at(xx,-56.462,pi),w,'Structures','G04',colour='tDeep',glazed=True)
        hall_door(H7.at(2.133,0),1.508,'Classroom','G07',colour='nWash',small=True)
        hall_door(f.at(68.785,-58.723,-T),1.508,'Classroom','G08',colour='nWash',small=True)
        basic_corridor(f,19.323,68.444,-56.449,-54.334,z)
    else:
        f.wall(C.x,C.X,-56.466,0,z,W,[(30.092,1.596,2.224)]if k==1 else [])
        openings=[(53.876,1.553,2.229)]if k==2 else []
        f.wall(C.x,60.746,-54.338,0,z,W,openings)
        f.wall(64.187,C.X,-54.338,0,z,W,[(66.541,1.438,2.219)]if k==2 else [])
        if k==1:
            f.slab('102',31.671,31.844,C.y,-56.469,0,z,W)
            hall_door(f.at(30.092,-56.465,pi),1.596,'Classroom','102','nWash')
        else:
            for x in(43.654,55.533,65.212):f.b('Divider',x,-51.607,z*.5,.142,5.506,z,W)
            hall_door(f.at(53.876,-54.338),1.553,'Classroom','2.18','nWash')
            hall_door(f.at(66.541,-54.338),1.438,'Public cluster','2.23','nWash')
        basic_corridor(f,19.249,75.269,-56.45,-54.351,z)
        f.dado(32.073,75.222,-56.384)
    closures(f,k)
    f.b('Route sign',60.489,-55.418,2.694,.091,1.636,.312,'tInk')
    for s in(-1,1):
        q=f.at(60.489+.056*s,-55.418,T*s)
        q.txt(('CEGE    /    Ground','Level 1    /    102','Level 2    /    2.18     2.23')[k],0,-.009,2.706,.121)
    for y in (-55.999,-54.807):f.col('Suspension',60.484,y,(z+2.507)/2,.009,z-2.796,J,6)
    if k==0:
        for x in(-1,1):
            f.b('Metal duct',42.917,-55.432+x*.89,z-.429,39.097,.147,.108,'nCast')
def chairs():
    with g.prototype('CEGE • seminar chair'):
        for s in(-1,1):
            O.path('Sled',[(s*.213,.159,.456),(s*.248,.219,.044),(s*.239,.178,.026),(s*.239,-.198,.026),(s*.224,-.239,.051),(s*.212,-.167,.424)],.013,J,6)
            O.path('Back support',[(s*.203,-.161,.436),(s*.202,.173,.429),(s*.201,.217,.524),(s*.196,.247,.781)],.015,J,6)
        O.b('Cushion',0,-.011,.463,.442,.455,.062,'tLime',.017)
        O.b('Shell',0,.227,.682,.431,.056,.351,'tChalk',.031)
        O.b('Handhold',0,.218,.847,.359,.042,.046,'tChalk',.015)
        O.b('Spacer',0,.215,.568,.44,.059,.091,'tChalk',.015)
    with g.prototype('CEGE • folding table'):
        O.b('Laminate',0,0,.742,1.381,.512,.046,'nWash',.006)
        O.b('Laminate',0,0,.766,1.372,.508,.009,'tChalk')
        O.b('Tie',0,0,.623,1.28,.079,.088,'eChrome',.007)
        for s in(-1,1):
            O.b('Foot',s*.578,0,.091,.059,.529,.057,'tWire',.004)
            O.b('Leg',s*.579,0,.408,.051,.071,.622,'tWire',.004)
            for j in(-1,1):
                O.rod('Roller',(s*.578-.033,j*.208,.049),(s*.578+.033,j*.208,.049),.047,'nIron',8)
def team_table(q):
    desk(q,0,0,1.741,1.442,m='tBoard')
    for x in(-.479,.461):
        for s in(-1,1):q.ins('CEGE • seminar chair',x,s*.873,.0,r=pi if s<0 else 0)
    q.ins('Tutorial • stack of books',-.156,.277,.769,r=.431,s=.764)
    q.b('Notebook',.446,-.289,.779,.291,.381,.025,'nWash',.002,r=.187)
def media(f,w,white=False):
    for i in range(2):
        f.panel((i-.5)*w*.423,-.047,1.684,w*.402,1.467,'tBoard','eChrome')
    f.b('Tray',0,-.131,.865,w*.846,.137,.059,J,.003)
    f.b('Motor',0,-.099,2.849,w*.559,.214,.153,'nRock',.006)
    f.b('Screen',-.163,-.242,1.882,w*.418,.019,1.783,'eSky' if white else 'nWash')
    f.b('Bottom bar',-.164,-.257,.972,w*.418+.102,.088,.031,I,.004)
    p=f.at(-.166,-.269)
    p.b('Header',0,-.012,2.578,w*.418,.013,.32,'tTeal')
    p.txt('UCL    /    CEGE',0,-.023,2.593,.139)
    p.txt('Analysis of a simple truss',0,-.025,2.209,.131,'tInk')
    for i in range(4):
        x=(i-2)*.429
        p.path('Truss',[(x,-.026,1.476),(x+.214,-.026,1.869),(x+.429,-.026,1.476),(x,-.026,1.476)],.012,'tCivic',5)
    p.rod('Chord',(-.644,-.026,1.869),(.644,-.026,1.869),.011,'tRose',5)
    for x in(-w*.449,w*.449):f.b('Speaker',x,-.156,2.813,.218,.21,.384,I,.016)
def class_rows(n):
    g.group(D+('05 Classroom • G07'if n==7 else '06 Classroom • G08'))
    f=H7 if n==7 else H8
    w,d,rows,span=(7.973,7.491,4,4) if n==7 else (6.397,15.548,10,3)
    f.b('Carpet',0,d*.5,.006,w,d,.012,'tFelt')
    for j in range(rows):
        y=1.524+j*(1.103 if n==7 else 1.127)
        for s in(-1,1):
            if (n==8 and s==-1 and j==4)or(n==7 and s==1 and j==0):continue
            a=s*(.61+.358*span)
            for k in range(2):
                x=a+s*(k-.5)*.695*span*.5
                f.ins('CEGE • folding table',x,y,.013,s=(span*.25,1,1))
            for k in range(span):f.ins('CEGE • seminar chair',a+.686*(k-(span-1)*.5),y-.448,.012,r=pi-.03*sin(j+k))
    q=f.at(0,d)
    media(q,w-.091)
    podium(q,-w*.351,-1.263,.013,'tWire')
    taskchair(q,-w*.337,-.631,0,'tInk')
    # Curved intrados, repeated ribs and the change to flat soffit in the larger room.
    if n==7:
        for j in range(4):
            u=-w*.5+(j+.5)*w/4
            if u<.0:f.b('Board',u,.118,1.394,w*.25-.037,.099,1.57,'nSand')
        for s in(-1,1):
            r=f.at(s*(w*.5-.083),4.287,-T*s)
            if s<0:
                r.light('CEGE | Gower Street',0,-.312,2.135,272.,1.671,4.494,(0,-3.681,.867),(.789,.884,1.))
            else:
                r.b('Pale oak pinboard',0,-.038,1.606,6.136,.061,1.432,'nDesk')
                r.b('Service track',0,-.04,.88,6.943,.128,.149,'nLime')
            r.b('Desk rail',0,-.123,.734,6.876,.258,.048,A,.009)
        for k in range(19):
            def profile(j):
                a=(2*j/19-1)*1.22
                return w*.531*sin(a),3.126+1.13*cos(a)
            f.tilt('Plaster vault',profile(k),profile(k+1),d/2,d,.117,A)
            for t in (.266,3.881,7.156):
                f.tilt('Rib',profile(k),profile(k+1),t,.153,.193,'nBone')
        for x in(-2.071,0,2.071):strip(f,x,d*.47,4.012 if x else 4.144,.104,d-.518)
    else:
        a=f.at(.708,.102,pi)
        a.b('Board',0,-.01,1.392,1.596,.044,.924,'nDesk')
        a.b('Panel',0,-.061,1.392,.464,.014,.591,'tCivic')
        a.txt('G08',0,-.073,1.393,.128)
        for j in range(2):
            q=f.at(3.135,3.672+7.659*j,-T)
            notice(q,'CEGE   /   News',1.533,11+j,'nSand')
        for y in(3.226,8.821,13.344):
            f.b('Beam',0,y,3.669,w,.447,.539,'nSoot')
            for s in(-1,1):strip(f,s*1.586,y,3.392,.199,2.733)
        for s in(-1,1):
            r=f.at(s*(w*.5-.093),9.177,-T*s)
            r.b('Side screen',0,-.121,2.317,1.923,.111,1.111,'tInk',.011)
            r.b('LCD',0,-.182,2.317,1.771,.018,.997,'glass')
    for side in(-1,1):
        q=f.at((w*.5-.096)*side,d*.5,-T*side)
        for z in (.129,.941):
            if n==8 and side==-1:
                for x,X in ((-7.689,1.082),(2.791,7.677)):q.dado(x,X,-.027,'nCast' if z<.5 else 'nWash',.166 if z<.5 else .112)
            else:q.b('Service',0,-.066,z,d-.093,.137,.139,'nCast')
        if side==1:
            for j in range(6):q.b('Socket',(j-2.5)*.97,-.141,.948,.172,.023,.099,J,.005)
    for j in range(2 if n==7 else 4):
        f.light('CEGE | classroom',0,d*((j+.5)/(2 if n==7 else 4)),3.223,382.,w-.614,3.341)
    f.col('Hanger',0,d-3.341,3.421,.035,1.173,I)
    f.b('Projector',0,d-3.341,2.866,.366,.297,.169,'nWash',.014)

def bridge():
    """A tied, inclined twin arch model. The two decks and all hangers are editable."""
    g.group(D+'07 G04 • Structures room')
    f=LAB
    w=17.061
    for y in(1.273,3.084,4.893,6.711):
        f.b('Service beam',0,y,4.228,w,.167,.433,'nCast')
        for z in (4.01,4.421):
            f.b('Stringer',0,y,z,w,.398,.041,'nRock')
        for x in(-5.538,-1.756,1.756,5.538):strip(f,x,y,3.964,.376,1.506)
    for k in range(5):
        x=(k-2)*3.377
        daylight(f,x,7.948,1.979,1.397,2.467,2,k%2)
        radiator(f.at(x,7.881),0,1.916)
        if k<4:f.b('Pier',x+1.691,7.767,2.08,.341,.744,4.157,'nCast')
    f.light('CEGE | Gower Street',-.119,7.67,2.46,589,15.224,1.283,(.468,1.529,.691),(.747,.845,.968))
    f.slab('Resin',-8.442,8.449,.05,7.974,0,.016,'concreteFine')
    for j in range(15):
        f.b('Joint',(j-7)*1.151,4.032,.018,.008,7.965,.003,'nRock')
        for y in(1.258,5.786):f.b('Floor marking',(j-7)*1.147,y,.019,.653,.036,.005,'tSun')
    q=f.at(0,3.758)
    # Presentation plinth. Feet are outside the display panel.
    for side in(-1,1):
        for j in range(4):
            x=(j-1.5)*2.583
            q.b('Steel trestle',x,.611*side,.428,.077,.089,.857,'tWire',.009)
            q.b('Pad',x,.611*side,.051,.201,.195,.049,'nIron')
            q.rod('Brace',(x,.611*side,.167),(x+(-.417 if j>=2 else .417),.611*side,.801),.027,'tWire')
        q.b('Rail',0,.616*side,.807,9.122,.097,.115,'tWire',.007)
    q.b('Table',0,0,.906,9.35,1.719,.122,'nDesk',.011)
    q.b('River',0,0,.981,8.714,1.564,.032,'tAqua')
    for side in(-1,1):
        q.b('Abutment',4.063*side,0,1.114,.882,1.394,.254,'nStone',.005)
        q.b('Bearing',3.782*side,0,1.259,.483,1.147,.069,'tWire')
    q.b('Deck',0,0,1.307,8.912,.907,.094,'nWash',.012)
    q.b('Strip',0,0,1.366,8.881,.031,.022,'tSun')
    def curve(x,s):
        f=1.-(x/3.842)**2
        return x,s*(.483-.266*f),1.346+1.483*f
    for s in(-1,1):
        for j in range(30):
            a=3.842*(j/15-1)
            b=3.842*((j+1)/15-1)
            q.rod('Arch',curve(a,s),curve(b,s),.064,'eCoral',9)
            if j and j%2==0:
                q.rod('Hanger',curve(a,s),(a,s*.434,1.356),.011,'tWire',6)
                q.rod('Cross bracing',curve(a,s),curve(b,-s),.012,'tInk',6)
            q.col('Deck post',a,s*.423,1.443,.013,.189,J,6)
            q.rod('Guard',(a,s*.422,1.523),(b,s*.422,1.523),.016,J,7)
    for s in(-1,1):
        q.b('Tablet',0,s*.847,.802,2.321,.059,.438,'tDeep',.006)
        h=q.at(0,s*.884,pi if s==1 else 0)
        h.txt('CIVIL ENGINEERING',0,-.003,.881,.124)
        h.txt('Tied arch   /   load paths',0,-.003,.733,.092)
        notice(f.at(s*8.442,4.132,-s*T),'Structural mechanics',3.217,7+s)
    for i,x in enumerate((-6.716,6.727)):
        q=f.at(x,6.413)
        desk(q,0,0,2.426,.888,m='oakMid',colour=I)
        for j in range(4):
            p=q.at((j-1.5)*.547,0,-.061+.053*j,z=.776)
            for z in (.012,.363):p.b('I-profile',0,0,z,.251,.317,.026,('tAqua','eChrome','tWire','eCoral')[j])
            p.b('Web',0,0,.184,.023,.318,.348,'nSoot')
        taskchair(q,.619,-.694,pi-.19)
    for x in(-5.293,0,5.293):f.light('CEGE | G04',x,3.947,3.764,533.,4.831,5.147)
    q=f.at(0,.157,pi)
    q.b('Graphics',0,0,2.163,6.973,.099,1.342,'tDeep')
    q.txt('UCL  /  CIVIL ENGINEERING',0,-.066,2.376,.322)
    q.txt('Structures     ·     Design studio',0,-.064,1.963,.193)

def classrooms():
    g.group(D+'08 First floor • 102')
    f=R102
    f.b('Floor',0,3.974,.007,12.455,7.897,.014,'tFelt')
    for x in (-4.844,-1.619,1.634,4.916):
        daylight(f,x,7.914,2.561,1.413,2.792,2)
        radiator(f.at(x,7.862),0,1.667)
        for y in(1.42,4.141,6.743):strip(f,x,y,4.092,.261,2.198)
        f.light('CEGE | 102',x,4.087,3.883,269.,2.964,6.188)
    for x in(-4.188,-1.163,1.786):
        for y in(2.536,5.556):team_table(f.at(x,y))
    q=f.at(6.201,3.993,-T)
    media(q,7.331)
    podium(q,1.97,-1.682,.016)
    q=f.at(-6.184,3.853,T)
    notice(q,'UCL    /    CEGE',3.927,16,'tSage')
    g.group(D+'09 Second floor • 2.18')
    f=R218
    f.b('Floor',0,5.814,.009,5.18,11.536,.018,'tFelt')
    q=f.at(0,11.598)
    media(q,5.108,True)
    q.b('Dais',0,-.721,.098,4.979,1.335,.189,'nRock')
    q.b('Nosing',0,-1.376,.198,5.009,.059,.012,'nWash')
    desk(q,0,-1.142,2.683,.662,.99,m='oakLight')
    q.b('Front',0,-1.442,.548,2.548,.081,.724,'oakMid')
    taskchair(q,1.448,-1.717,.173,'tCivic')
    for j in range(4):
        q=f.at(.531 if j%2==0 else -.364,1.458+j*2.406,.026*(-1)**j)
        team_table(q)
    for y in(1.489,4.366,7.237,9.971):
        for x in(-1.163,1.163):strip(f,x,y,3.017,.083,2.588)
        f.b('Rail',0,y,2.992,4.983,.071,.051,J)
        f.light('CEGE | 218',0,y,2.848,209.,4.526,2.474)
    q=f.at(-2.593,6.247,T)
    notice(q,'Projects',2.443,102,'nSand')
    for x in(-2.269,2.612):q.b('Whiteboard',x,-.055,1.643,1.595,.117,1.559,'nWash',.009)
    q=f.at(2.571,5.611,-T)
    radiator(q,0,2.412)
    q.b('Service rail',0,-.041,1.121,10.642,.082,.167,'nWash')
    for j in range(11):q.b('Socket',(j-5)*.949,-.087,1.121,.093,.029,.088,J,.003)
    g.group(D+'10 Second floor • 2.23')
    f=R223
    f.b('Carpet',0,4.99,.012,5.176,9.895,.018,'tFelt')
    for j in range(5):
        y=1.511+j*1.279
        for s in(-1,1):
            x=s*1.562
            desk(f,x,y,1.875,.611,m='oakLight')
            for t in(-1,1):
                u=x+t*.458
                f.ins('Tutorial • desktop PC',u,y-.047,.763,r=pi,s=.811)
                taskchair(f,u,y+.51,0,'tInk',.784)
                f.b('Tower',u+.324,y-.04,.384,.168,.451,.534,I,.006)
    for s in(-1,1):
        r=f.at(s*2.518,4.238,-s*T)
        r.b('Trunking',0,-.076,.939,7.332,.121,.168,A)
        for k in range(5):r.b('Data socket',-2.696+1.289*k,-.142,.942,.166,.017,.095,J,.005)
        if s>0:notice(r,'Computing',2.164,724,'tTeal')
    q=f.at(0,10.007)
    q.panel(0,-.038,1.571,4.244,1.384)
    q.b('Screen housing',0,-.177,2.543,4.378,.281,.18,'nRock',.006)
    podium(q,1.596,-1.002,-.074,'tWire')
    taskchair(q,1.561,-.39,.044,'tRose')
    for j in(-1,0,1):
        for i in range(9):
            f.b('Tile',j*1.669,.565+i*1.106,2.949,1.66,1.098,.111,'nCast')
            if not i%2 and j:strip(f,j*1.568,.565+i*1.106,2.893,.589,.586)
    for y in(1.731,4.752,8.182):f.light('CEGE | cluster',0,y,2.731,233.,4.461,2.591)
    f.light('CEGE | return window',0,.278,1.889,147.,3.663,.676,(0,4.116,.794),(.808,.868,1.))
    f.at(0,.01,pi).panel(0,-.081,1.876,4.043,1.883,'eSky')

def views():
    s=C.street
    s.cam(540,'Chadwick · Gower Street entrance',(-3.172,-4.778,1.763),(.211,.178,2.778),19.826)
    O.cam(541,'Chadwick · Student Information',(23.823,-56.942,2.266),(21.241,-60.789,2.248),17.949)
    H7.cam(542,'Chadwick · G07 vault',(-2.819,.701,1.711),(.483,4.338,1.749),15.828)
    H8.cam(543,'Chadwick · G08',(-1.536,13.855,1.785),(.177,6.371,1.349),19.997)
    LAB.cam(544,'Chadwick · tied arch bridge',(6.348,1.424,1.698),(-.478,3.889,1.536),22.837)
    R102.cam(545,'Chadwick · first floor studio',(-5.452,1.226,1.722),(1.223,4.511,1.441),18.811)
    R218.cam(546,'Chadwick · classroom 2.18',(1.717,.829,1.726),(-.191,5.331,1.333),16.897)
    R223.cam(547,'Chadwick · computer room 2.23',(-1.421,8.947,1.676),(.273,4.683,1.268),18.516)
    for i,ev in ((541,-.569),(542,-.574),(543,-.488),(544,-.552),(545,-.679),(546,-.538),(547,-.286)):api.CAMERAS[i]['ev']=ev
    W=O.walk
    z=Z[1];u=Z[2]
    def up(i):return flight(Room(*STAIR,z=Z[i]),Z[i+1]-Z[i])
    def entry():return C.front_path()+[(67.55,-62.627,G),(67.587,-60.003,G)]
    W('Chadwick • from the Quad to G04',C.quad_path()+[(23.45,-52.122,G),(23.612,-54.204,G),(24.118,-55.162,G),(25.664,-55.427,G),(34.774,-55.449,G),(36.185,-55.494,G),(36.973,-56.013,G),(37.021,-57.431,G),(37.273,-59.137,G),(38.431,-59.453,G)])
    W('Chadwick • from the gate to Student Information',C.arc_path()+[(20.355,-56.822,G),(21.343,-57.422,G),(22.032,-58.97,G),(22.101,-59.442,G)])
    W('Chadwick • Gower Street to G07',entry()+[(67.462,-58.973,G),(67.138,-58.541,G),(66.526,-58.436,G),(65.537,-58.421,G),(65.181,-59.268,G),(64.708,-60.499,G),(62.491,-60.576,G),(60.673,-60.483,G)])
    W('Chadwick • Gower Street to G08',entry()+[(67.86,-59.073,G),(68.306,-58.752,G),(68.833,-58.721,G),(69.965,-58.749,G),(71.665,-58.782,G),(72.1,-58.373,G),(72.15,-53.116,G),(72.084,-51.343,G)])
    approach=entry()+[(67.589,-56.631,G),(67.128,-55.791,G),(66.331,-55.347,G),(62.328,-55.276,G),(61.852,-55.097,G)]
    W('Chadwick • south stair to 102',approach+up(0)+[(63.147,-55.134,z),(62.534,-55.243,z),(31.874,-55.39,z),(30.429,-55.612,z),(30.086,-56.228,z),(30.193,-57.476,z),(30.653,-58.01,z),(30.634,-59.112,z)])
    top=[(63.239,-54.877,z),(62.586,-55.482,z),(61.928,-55.423,z)]+up(1)
    W('Chadwick • second floor 2.18',top+[(63.073,-55.131,u),(62.363,-55.43,u),(55.146,-55.404,u),(54.155,-55.043,u),(53.883,-54.678,u),(53.878,-53.624,u),(53.914,-52.93,u)])
    W('Chadwick • computer teaching 2.23',[top[-1],(63.713,-55.281,u),(64.292,-55.377,u),(65.887,-55.408,u),(66.453,-54.941,u),(66.547,-54.316,u),(66.561,-53.34,u),(66.932,-52.451,u),(67.253,-51.649,u),(69.831,-51.609,u),(72.496,-51.668,u)])
def build():
    C.shell(D,HOLE,section)
    chairs();class_rows(7);class_rows(8);bridge();classrooms();views()
