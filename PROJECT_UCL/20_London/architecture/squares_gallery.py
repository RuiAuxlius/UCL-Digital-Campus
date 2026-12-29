"""Neighbouring SOAS. Front Ground Floor Gallery and the first-floor roof garden.
The west-facing entrance, the outline of the raked garden and path centre lines
come from OSM. Display walls use the SOAS GroundPlan2022_0 drawing.
"""
from squares_core import *
K='69 London squares / SOAS / '
EXCLUDE={161195701,161196172,331140098,40768584,875554592}
S=Frame(449.625,103.48,0,-1.52259)
G=1.033;U=5.828;H=U-G
FLOOR=S.sub(z=G)
D='qsInk';M='sqRusset';E='qsWhite';P='qsSand'
def mass():
    g.group(K+'01 · Brunei building')
    pg=shape(161195701)
    def local(x,y,X,Y):return Polygon([S.p(i,j)[:2]for i,j in[(x,y),(X,y),(X,Y),(x,Y)]])
    # Keep separate footprints for the galleries and the taller teaching wing.
    upper=pg.intersection(local(-39,-1.227,-5.832,15.073))
    side=pg.intersection(local(-39,-1.227,-8.831,16.93))
    rear=pg.difference(upper).intersection(local(-39,16.934,10,41.251)).difference(local(-8.948,16.867,-5.531,18.921))
    garden=shape(161196172)
    surface(side,-.219,9.916,M,'Teaching wing')
    surface(upper,9.913,19.711,M,'Seminar range')
    surface(upper,19.698,19.925,'qsLead','Roof')
    surface(rear,-.306,U-.036,M,'Lower galleries')
    surface(rear.difference(garden.buffer(.057)),U-.038,9.986,M,'Rear return')
    surface(rear.difference(garden.buffer(.052)),9.975,10.146,R,'Plant deck')
    surface(pg,-.293,G-.093,P,'Ground storey')
    surface(pg.intersection(local(-8.84,-1.039,5.62,16.994)),9.477,9.837,R,'Roof')
    # A separate circulation strip west of the stair avoids overlap between the two volumes.
    for x,X in [(-8.895,-5.667),(-5.667,-4.426)]:
        block(S,x,X,-.967,.911,G,9.539,M,'Junction')
    f=S.sub(-21.046,-.925)
    f.b(0,0,.367,33.71,.452,.861,'qsSand','Plinth')
    for floor in range(5):
        z=1.043+3.675*floor
        for j in range(9):
            x=(j-4)*3.54
            if not floor and j in (5,6):continue
            f.b(x,-.131,z+1.239,2.295,.094,2.166,'qsSteel','Inset glazing')
            for k in range(4):f.b(x+(k-1.5)*.74,-.244,z+1.24,.063,.173,2.23,D,'Transom')
            for t in(.163,1.693,2.332):f.b(x,-.198,z+t,2.296,.177,.063,D,'Frame')
            f.b(x,-.193,z+.112,2.487,.395,.124,P,'Drip')
        f.b(0,-.129,z+2.912,33.316,.391,.171,P,'String')
    f.b(0,-.133,19.617,33.539,.634,.334,E,'Cornice')
    f.b(6.307,-.192,2.244,6.161,.311,4.011,'qsSteel','Secondary door')
    for j in range(6):f.c(3.473+j*1.142,-.431,2.377,.068,4.123,'qsInk','Frame',8)
    for x in (3.135,9.474):f.c(x,-.891,2.64,.189,5.271,E,'Column',14)
    f.b(6.285,-.891,5.222,7.188,1.943,.326,E,'Canopy')
    f.text('S O A S',6.33,-1.887,5.214,.19,'qsSteel')
    air(S,-32.461,9.361,19.945,4);air(S,-7.227,33.779,10.176,2)
    for k in range(5):
        y=1.022+3.2*k
        S.b(-37.981,y,9.893,.388,.776,19.979,M,'Return')
        if k<4:
            for j in range(4):S.b(-38.256,y+1.495,2.194+4*j,.067,1.79,2.318,'qsSteel','Side window')
    t=FLOOR
    # Six rises. The public access ramp follows the right of the stair.
    for i in range(6):
        y=-1.341-.367*i;z=G-i*.16
        S.b(0,y,z-.582,8.665-.111*i,.399,1.164,'qsWarm','Steps')
        S.b(0,y-.194,z-.031,8.665-.111*i,.039,.073,'qsLime','Nosing')
    S.b(0.,-.373,.417,8.387,1.772,1.23,'qsSand','Landing')
    for j in(-1,1):
        x=j*1.671
        for y,z in[(-.59,1.033),(-1.3,1.033),(-3.194,.178)]:S.c(x,y,z+.457,.021,.925,'qsSteel','Standard',8)
        S.rod((x,-.164,1.947),(x,-1.308,1.947),.031,'qsSteel','Rail',8)
        S.rod((x,-1.308,1.947),(x,-3.422,1.036),.031,'qsSteel','Rail',8)
        t.c(1.944*j,-.279,2.787,.216,5.594,'qsWhite','Column',16)
        t.b(j*3.857,.117,4.183,2.684,.431,8.411,M,'Cheek wall')
        t.curtain(j*1.714,0,1.571,.013,5.312,2,D,mid=2.675)
    t.sub(.0,.0).glazeddoor(1.832,2.661,D)
    t.curtain(0,.0,1.879,2.704,5.342,2,D,mid=3.788)
    t.b(0,.152,6.876,5.714,.381,3.183,M,'Brick fascia')
    t.b(0,-.227,5.429,5.418,.945,.463,E,'Gallery sign')
    t.text('S O A S    G A L L E R Y',0,-.717,5.424,.227,'qsSteel')
    t.b(3.342,-.187,3.861,.717,.109,2.473,'qsCrimson','Sign')
    t.text('SOAS',3.342,-.251,4.765,.186,'qsLight')
    for j,c in enumerate('GALLERY'):t.text(c,3.342,-.251,4.293-j*.212,.144,'qsLight')
    plant(t,4.089,-.853,0.,1.479)
    S.bar((5.202,-.365,G-.124),(5.202,-8.014,-.072),1.522,.228,'qsSand','Ramp')
    for j in range(6):
        y=-.385-j*1.493;z=G-j*.19
        S.b(5.948,y,z+.126,.141,1.497,.294,'qsLime','Ramp kerb')
    S.b(4.379,-.446,.382,1.124,1.186,1.304,P,'Ramp head')
    for i in range(5):
        y=2.111+i*3.084
        S.b(5.359,y,5.184,.257,3.127,8.879,M,'East flank')
        for z in (2.972,7.694):
            S.b(5.51,y,z,.037,1.784,1.528,'qsSteel','Light')
            S.b(5.527,y,z,.099,.063,1.583,D,'Mullion')
            S.b(5.568,y,z-.764,.221,2.131,.087,'qsLime','Sill')
R='qsRoof'
def pottery(f,x,y,z,r,h,type):
    # Interpretation of a changing display, no works of art reproduced.
    for i,(a,b,u,v) in enumerate(((0,.081,.57,.61),(.081,.291,.571,.96),(.291,.456,.96,1.),(.456,.727,1.,.633),(.727,.818,.633,.339),(.818,.962,.339,.346),(.962,1.,.346,.431))):
        f.c(x,y,z+h*(a+b)/2,r*u,h*(b-a),type,'Pottery',14,r*v)
        if i in(2,4):f.c(x,y,z+h*b,r*v+.003,.012,'qsGold','Slip',16)
    f.c(x,y,z+h+.001,.294*r,.012,D,'Glaze',11)
def cabinet(f,w=1.432):
    f.b(0,.114,1.305,w,.414,2.607,'qsNavy','Case')
    f.b(0,-.095,1.367,w-.092,.022,2.169,'qsRug','Lining')
    f.b(0,-.628,1.367,w,.019,2.181,'clearPane','Glass')
    for s in(-1,1):f.b(w*.5*s,-.347,1.327,.039,.644,2.509,'qsSteel','Side')
    for z in(.279,1.363,2.432):
        f.b(0,-.347,z,w,.637,.024,D,'Shelf')
        if z>1:f.b(0,-.357,z-.027,w*.668,.066,.035,'opalGlow','Lamps')
        if z<2:
            for j in range(3):
                pottery(f,(j-1)*w*.297,-.297,z+.016,.156,.572+.141*cos(z+j),('sqOchre','qsGold','qsCyan')[j])
                f.b((j-1)*w*.297,-.559,z+.048,.157,.078,.08,'qsWhite','Caption')
def front():
    g.group(K+'02 · Foyle Gallery')
    q=FLOOR
    q.b(.0,8.441,-.071,11.167,16.873,.142,'oakLight','Floor')
    for i in range(41):q.b(-5.379+.262*i,8.142,.003,.003,16.418,.004,'oakMid','Board joint')
    q.b(0.,9.463,3.264,11.299,13.121,.228,E,'Ceiling')
    # The drawing is registered to the front door axis. Sizes printed on the
    # plan override proportions read from the brochure image.
    for a,b in[(-5.821,-.869),(.869,5.262)]:
        block(q,a,b,2.989,3.111,.0,3.201,E,'Front')
    q.b(0.,3.05,2.898,1.747,.122,.578,E,'Head')
    q.b(0,12.796,1.591,11.736,.194,3.182,E,'End wall')
    q.b(-5.712,5.692,1.591,.267,11.418,3.182,E,'Case return')
    q.b(5.068,7.983,1.591,.29,9.783,3.182,E,'Wall')
    q.wall(4.986,5.632,5.228,10.518,.0,3.172,.113,'qsLight','Splayed return')
    q.b(.731,5.744,1.453,4.021,.171,2.906,E,'Partition A')
    q.b(-1.27,7.441,1.459,.171,3.503,2.918,E,'Partition A')
    q.b(2.728,6.463,1.446,.159,1.504,2.892,E,'Partition A')
    q.b(.15,11.256,1.214,2.947,.171,2.428,E,'Partition B')
    for i in range(3):cabinet(q.sub(-5.477,6.091+i*1.531,0,pi/2))
    for i in range(5):poster(q.sub(4.902,4.227+i*1.618,0,-pi/2),0,0,1.578,1.161,1.26,('qsTeal','qsCyan','qsGrape')[i%3],'',seed=i+7)
    poster(q,.681,5.64,1.458,2.906,1.843,'qsNavy','SOAS    GALLERY','sqGilt',7)
    poster(q,.059,11.155,1.34,2.364,1.61,'qsWine','',seed=17)
    q.b(-3.062,2.05,.482,2.433,.861,.964,'oakMid','Counter')
    q.b(-3.064,2.049,.982,2.528,.92,.061,'qsLight','Worktop')
    q.place('QS | papers',-2.826,2.041,1.034)
    q.text('GALLERY',-3.116,1.607,.663,.191,'qsWhite')
    # Free-standing exhibition podium and low-level edge lighting.
    q.b(.692,8.349,.117,2.398,1.872,.217,'sqBlueLight','Podium')
    q.b(.692,8.349,.24,2.453,1.974,.107,D,'Deck')
    for j in range(3):
        x=-.031+j*.702;h=.34+.326*j
        q.b(x,8.398,.296+h/2,.512,.534,h,'qsWhite','Plinth')
        pottery(q,x,8.398,.296+h,.202,.538+j*.224,('qsWine','sqBath','qsTeal')[j])
        for i in(-1,1):
            q.b(x+.293*i,8.391,.779+h,.013,.607,.978,'clearPane','Cover')
            q.b(x,8.391+.298*i,.779+h,.578,.012,.978,'clearPane','Cover')
        q.b(x,8.391,1.277+h,.579,.606,.015,'clearPane','Lid')
    for x in(-4.045,-1.516,1.413,3.861):
        q.b(x,7.829,3.114,.054,9.125,.069,'qsSilver','Track')
        for i in range(5):
            y=4.253+1.767*i
            q.c(x,y,2.997,.063,.203,E,'Spot',10)
            q.c(x,y,2.895,.057,.017,'opalGlow','Beam',9)
    for y in(4.221,8.417,11.861):
        for x in(-2.819,2.91):q.light('Gallery',(x,y,2.963),116.,3.61,1.657)
    q.light('Entrance',(-1.041,1.795,3.461),91,3.42,1.975)
    q.shot(685,'Foyle Gallery • the display plinth',(4.001,10.113,1.455),(-.511,8.412,1.071),20)
    q.shot(686,'Foyle Gallery • cabinets',(-2.116,4.489,1.459),(-5.422,7.431,1.23),23)
def stair():
    g.group(K+'03 · exhibition stair and upper gallery')
    q=FLOOR
    s=q.sub(-7.193,12.974)
    rise=stairs(s,H,15,1.222,.252,'qsLight','qsSteel',False)
    q.b(-7.176,8.414,-.114,3.535,9.154,.229,'qsSoft','Approach')
    q.b(-7.224,8.913,1.712,3.208,.218,3.424,E,'Return')
    q.b(-8.683,13.946,4.043,.317,10.188,8.219,E,'Stair wall')
    q.b(-7.147,18.694,4.033,3.667,.162,8.111,E,'Back')
    q.b(-5.661,15.672,1.922,.206,5.743,3.846,E,'Stair wall')
    q.b(-7.029,10.121,8.223,3.906,17.771,.254,E,'Ceiling')
    top=S.sub(z=U)
    pg=box(-8.801,.361,5.412,16.224).union(box(-8.779,16.18,-5.67,18.729)).difference(box(-8.423,12.965,-5.951,18.526))
    extrude(top,'First floor',pg,-.241,.0,'qsWarm')
    top.b(-1.109,3.779,1.91,14.364,.351,3.911,'qsWhite','Wall')
    top.b(-7.212,6.26,1.91,3.243,5.166,3.914,M,'Service')
    top.b(.121,6.356,1.389,3.579,.172,2.778,E,'Exhibition wall')
    for k in(-1,1):
        for j in range(2 if k<0 else 3):cabinet(top.sub(4.891*k,7.687+2.373*j,0,-k*pi/2),2.12)
    for y in (7.689,12.818):
        for x in(-2.091,2.193):top.light('Upper gallery',(x,y,3.241),166.,3.321,3.401)
    top.curtain(-3.962,15.811,2.394,.01,3.44,2,D)
    top.curtain(1.886,15.811,6.977,.01,3.44,5,D)
    top.sub(-2.193,15.811).glazeddoor(1.666,3.44,D)
    # Staff-only screens block all unsupported wings.
    top.b(-5.652,15.876,1.721,.144,5.987,3.476,E,'Return')
    return [s.p(*a)for a in rise]

def garden():
    g.group(K+'04 · Japanese roof garden')
    q=S.sub(z=U)
    p=shape(161196172)
    surface(p,U-.346,U+.042,'qsSand','Paving')
    # The checked forecourt, median of raked aggregate, bridge stones, granite
    # basin and shaded colonnade follow the public roof-garden photograph.
    for j in range(4):
        for i in range(12):
            x=-4.471+i*.824;y=16.529+j*.813
            q.b(x,y,.084,.801,.789,.088,'qsMoss'if(i+j)%2 else'qsSoft','Chequered planting')
    for i in range(16):q.b(-2.156,16.068+i*.21,.121,1.36,.206,.045,'oakLight','Deck')
    for i in range(45):q.b(-4.293+.206*i,19.923,.117,.198,1.184,.047,'oakMid','Cross deck')
    q.b(.001,25.166,.081,4.33,9.241,.081,'sqGravel','Raked gravel')
    for i in range(37):
        x=(i-18)*.107
        q.b(x,25.121,.124,.041,8.942,.013,'qsWarm','Rake')
    for i in range(19):
        y=20.784+i*.531
        for s in(-1,1):q.b(s*2.248,y,.099,.184,.531,.103,'qsLead','Granite edging')
    rand=Random(1149)
    for j,(x,y,r)in enumerate(((-.952,21.839,.463),(1.046,23.572,.24),(-.618,25.623,.42),(.923,27.154,.513),(-.534,28.646,.332))):
        # Two offset, uneven rings yield individually faceted stones with flat seats.
        pts=[]
        for k in range(2):
            for i in range(9):
                a=tau*i/9;t=r*rand.uniform(.864,1.221)*(.767 if k else 1)
                pts.append(q.p(x+t*cos(a),y+.971*t*sin(a),.11+k*r*rand.uniform(.697,1.033)))
        g.mesh('Granite rock',pts,g.ends(9),'qsLead')
    for x,y,a in ((-.009,22.894,.054),(.224,26.604,-.118)):
        q.b(x,y,.234,2.181,.479,.24,'qsSoft','Bridge',a)
    for j in range(4):
        y=17.626+j*3.65
        q.c(-3.667,y,1.966,.116,3.926,'qsWhite','Post',14)
        q.b(-4.307,y,3.829,2.813,.334,.271,'qsWhite','Spreader')
    q.b(-4.567,23.268,4.043,3.054,14.264,.202,R,'Covered gallery')
    q.b(-4.975,23.187,2.061,.204,14.148,4.308,'sqRusset','Garden wall')
    q.b(5.509,23.673,1.398,.224,15.812,2.796,M,'Parapet')
    q.b(5.526,23.699,2.891,.337,15.872,.151,P,'Capping')
    for i in range(4):
        y=19.372+i*2.861
        q.b(5.344,y,1.533,.137,1.211,.844,'qsSteel','Grille')
        for j in range(7):q.b(5.226,y-.523+j*.174,1.523,.022,.026,.846,'qsInk','Grille')
        for j in range(4):q.b(5.226,y,1.227+j*.197,.021,1.212,.029,'qsInk','Grille')
    q.c(-1.549,32.898,.536,.676,.949,'qsSoft','Basin',17,.773)
    q.c(-1.549,32.898,1.018,.61,.021,'sqWater','Surface',20)
    q.rod((-2.387,33.736,.061),(-2.387,33.736,1.489),.048,'oakMid','Bamboo',8)
    q.rod((-2.415,33.766,1.417),(-1.618,33.171,1.253),.062,'oakLight','Bamboo',9)
    q.rod((-1.618,33.171,1.239),(-1.618,33.171,1.024),.011,'sqWater','Water',5)
    for x,y in((3.513,30.646),(.02,34.703),(-2.597,34.237)):
        plant(q,x,y,.047,1.286)
    for y in(21.378,26.118):q.place('QS | bench',4.506,y,.07,-pi/2)
    q.shot(687,'Japanese roof garden • chequerboard',(-2.343,17.232,1.751),(-.21,24.671,.509),21)
    q.shot(688,'Japanese roof garden • rock and gravel',(3.356,27.412,1.043),(-1.151,21.266,1.046),21)
def buildings():
    g.group(K+'05 · Old and Philips buildings')
    soas=shape(331140098);ph=shape(40768584)
    surface(soas,-.312,22.094,'sqStock','Old Building')
    surface(ph,-.281,23.911,'qsSoft','Philips Building')
    surface(shape(875554592).difference(soas.union(ph)),-.318,13.892,'sqSoot','Link')
    for pg,h in[(soas,22.094),(ph,23.911)]:surface(pg,h-.012,h+.137,R,'Roof')
    with g.prototype('SQ | Holden'):
        q=Frame()
        q.b(0.,-.06,0.,1.701,.113,2.693,'qsSteel','Glass')
        for j in range(4):q.b((j-1.5)*.555,-.179,.0,.062,.128,2.732,E,'Mullion')
        for j in range(6):q.b(.0,-.169,(j-2.5)*.531,1.694,.119,.046,E,'Transom')
        q.b(0,-.171,-1.384,1.896,.32,.143,'qsLime','Sill')
    with g.prototype('SQ | Philips'):
        q=Frame()
        q.b(0,-.227,.0,2.331,.319,2.811,'sqSlate','Recess')
        q.b(0,-.355,.016,2.052,.111,2.331,'qsSteel','Metal window')
        for x in(-1.058,.0,1.058):q.b(x,-.453,.036,.073,.117,2.351,'qsInk','Member')
        q.b(0,-.481,.446,2.082,.11,.088,'qsInk','Rail')
        q.b(0,-.427,-1.327,2.64,1.124,.381,'qsSoft','Precast hood')
        q.b(1.163,-.331,.0,.161,.914,2.662,'qsSoft','Fin')
    # Principal frontage of the former College Buildings opposite the gallery.
    f=Frame(428.009,102.738,0,pi/2-.003)
    for j in range(5):
        for i in range(-7,6):
            if not j and abs(i)<2:continue
            f.place('SQ | Holden',3.296*i,-.079,3.309+4.008*j)
    for z,d,h in[(1.019,.27,2.03),(5.587,.466,.566),(6.009,.594,.182),(21.111,.41,.301),(21.607,.64,.321)]:
        f.b(-3.11,-.022,z,44.805,d,h,'qsLime','Band')
    for j in range(10):
        f.b(0,-4.138+j*.324,.163*(j+1)/2,10.816-j*.098,.344,.163*(j+1),'qsSand','Stone steps')
    f.b(0,-.539,.801,9.863,1.084,1.622,'qsLime','Landing')
    for j in(-1,0,1):
        f.b(j*2.648,-.177,3.481,2.201,.224,3.596,'qsInk','Entrance')
        f.sub(2.648*j,-.332,1.643).curtain(0,0,2.062,.0,3.617,2,'qsZinc','qsSteel',mid=2.561)
    for x in(-4.143,-1.391,1.391,4.143):
        f.b(x,-.36,3.457,.489,.824,3.794,'qsLime','Portal')
        f.rod((x,-4.071,1.137),(x,-1.023,2.583),.029,'qsSteel','Rail',8)
        for y,z in[(-4.071,.167),(-1.023,1.603)]:f.c(x,y,z+.481,.024,.98,'qsSteel','Post',7)
    f.text('S C H O O L   O F   O R I E N T A L   A N D   A F R I C A N   S T U D I E S',0,-.361,5.577,.192,'qsSteel')
    for x in(-1.257,1.257):f.b(x,-.855,3.486,.381,.165,3.692,'qsCrimson','Banner')
    f.b(0,-.857,5.187,2.791,.166,.379,'qsCrimson','Welcome')
    f.text('WELCOME TO SOAS',0,-.951,5.177,.199,E)
    for p,q in zip(path(331140098)[15:28],path(331140098)[16:29]):
        b,w=edge(p,q)
        for j in range(5):
            for i in range(max(1,round(w/3.178))):b.place('SQ | Holden',w*(i+.5)/max(1,round(w/3.178)),0,3.309+4.008*j,scale=(.849,1.,1.))
    # Distinct stepped floor bands on the library, with a recessed concrete solar hood.
    for a,b in zip(list(orient(ph,sign=1).exterior.coords)[:-1],list(orient(ph,sign=1).exterior.coords)[1:]):
        t,w=edge(a,b)
        if w<2.453:continue
        for j in range(6):
            z=2.991+j*3.51
            t.b(w/2,-.233,z-1.407,w+.322,.956,.611,'qsSoft','Continuous band')
            n=max(1,round(w/2.396))
            for i in range(n):t.place('SQ | Philips',w*(i+.5)/n,-.056,z,scale=(w/(2.327*n),1.,1.))
        t.b(w/2,-.384,22.806,w+.619,1.843,.769,'qsSand','Cap')
    for x in range(356,387,4):
        for y in range(104,141,6):
            F.b(x,y,24.316,3.721,5.067,.619,'qsLight','Roof monitor')
            F.b(x,y,24.627,3.273,4.637,.12,'qsMirror','Light')
def paving_and_paths():
    g.group(K+'06 · Thornhaugh Street and Torrington Square')
    surface(shape(868435449),-.103,.037,'qsSoft','Pedestrian precinct')
    for a,b,w in [((336.873,158.452),(419.296,157.322),4.512),((420.383,157.335),(421.105,144.098),3.011),
            ((421.105,144.098),(435.815,144.498),3.106),((435.815,144.498),(440.542,141.063),3.032),
            ((440.542,141.063),(446.111,141.23),3.126),((446.111,141.23),(449.453,146.544),3.066)]:
        groundstrip(a,b,w,.059,'qsSand','Flags')
    # Banded stone paving and flush iron tree trenches registered to the SOAS rows.
    q,w=edge((439.215,74.8),(440.493,139.816))
    for i in range(55):
        x=(i+.5)*w/55
        for j in range(7):
            q.b(x,(j-3)*2.021,.04,w/55-.007,2.015,.052,'qsSand' if (i+j)%6 else 'qsSoft','Flag')
    for p in N:
        x,y=p['xy']
        if p.get('natural')!='tree'or not 436<x<445 or not 74<y<141:continue
        F.b(x,y,.051,1.579,1.367,.057,'qsLead','Tree grille')
        for i in range(13):F.b(x-.719+i*.117,y,.081,.046,1.307,.023,'qsSteel','Bar')
    for x,y in[(435.011,96.176),(445.913,109.494),(434.158,128.443),(433.131,114.404)]:
        F.place('QS | bench',x,y,.043,pi/2 if x<440 else -pi/2)
    for x,y in[(435.334,88.373),(435.942,122.133),(444.843,129.761),(435.814,79.84),(446.231,95.75)]:
        F.c(x,y,2.888,.062,5.767,D,'Banner mast',8,.042)
        F.b(x-.394,y,4.411,.762,.046,1.839,'qsRug','Banner')
        F.text('SOAS',x-.394,y-.031,4.713,.179,E)
        F.text('LONDON',x-.394,y-.031,4.237,.122,'qsCoral')
    for i in range(15):
        F.b(345.344+i*4.777,154.684,.319,3.945,.833,.486,'qsSoft','Bench')
        for j in range(4):F.b(345.344+i*4.777,154.407+j*.187,.583,3.949,.156,.059,'oakMid','Seat')
def routes(legs):
    end=(439.957,103.427,.07)
    wroute=[(336.821,152.811,.073),(336.884,156.815,.041),(337.494,157.911,.047)]+path(49934803)[1:]+path(970347263)[1:]+[(440.362,135.931),(440.132,118.679),end]
    walk('Thornhaugh Street • from Woburn Square past SOAS to the gallery',wroute,.067)
    a=FLOOR
    entry=[end,(442.243,103.557,.086),(444.562,103.738,.071),a.p(0,-3.583,-.962)]
    for i in range(5,-1,-1):entry.append(a.p(0,-1.341-i*.367,-.16*i))
    entry+=[a.p(0,y,.0)for y in(-.459,.421,2.773,3.841)]
    walk('SOAS Gallery • front entrance and Foyle Gallery',entry+[a.p(x,y,0)for x,y in[(-.814,4.157),(-2.637,4.416),(-3.134,5.345),(-3.403,8.216),(-3.433,10.298),(-3.488,11.824)]])
    u=[a.p(x,y,0)for x,y in[(-3.488,11.824),(-3.876,12.033),(-5.91,12.038),(-7.252,12.008),(-7.736,12.098)]]
    t=S.sub(z=U)
    walk('SOAS Gallery • the Japanese roof garden',u+legs+[t.p(x,y,.0 if y<16 else .139)for x,y in[(-6.526,11.997),(-6.117,11.676),(-4.584,11.753),(-2.748,12.512),(-2.239,14.071),(-2.013,15.273),(-2.051,16.41),(-2.171,18.711),(-2.172,19.621),(-2.589,20.37),(-2.878,22.621),(-2.932,24.663),(-2.886,27.98)]])
    walk('SOAS • Torrington Square, Malet Street to the British Museum turn',[end,(439.95,102.603),(439.918,97.936),
        (439.2,73.785),(439.062,69.04),(439.379,66.287,.001),(439.264,42.447,.0),(438.567,4.881,.0),
        (438.841,2.369,.0),(440.299,.289,.0),(444.969,.051,.0),(473.119,.16,.0),
        (509.173,.647,.0),(511.034,.67,.0),(569.99711,.049646,.004)],.064)
    walk('Thornhaugh Street • SOAS to Russell Square',[end,(440.132,118.679),(440.362,135.931)]+path(970347264)+
        [(453.374,151.217),(462.134,157.901),(477.812,159.365),(482.603,163.131),(487.833,167.783),(493.151,174.806),(498.622,173.143),(500.856,172.617),(502.631,172.598),(503.917,172.844),(505.544,173.509,.074)],.063)
    for i,n,e,t,l in [
      (683,'SOAS • Old Building',(441.259,106.838,1.687),(428.022,103.628,5.512),19),
      (684,'SOAS • Gallery entrance',(441.346,105.321,1.667),(449.467,103.693,3.129),17),
      (689,'From Woburn Square to SOAS',(340.337,159.243,1.676),(352.621,151.411,6.491),19)]:camera(i,n,e,t,l)
def build():
    if not any(k[0]=='QS | papers'for k in g.DATA):library()
    mass();front();legs=stair();garden();buildings();paving_and_paths();routes(legs)
def materials():
    import bpy
    mat=bpy.data.materials.get('sqBlueLight')
    if mat and mat.node_tree:
        s=mat.node_tree.nodes.get('Principled BSDF')
        if s:
            s.inputs['Emission Color'].default_value=(.012,.047,1.,1.)
            s.inputs['Emission Strength'].default_value=3.62

