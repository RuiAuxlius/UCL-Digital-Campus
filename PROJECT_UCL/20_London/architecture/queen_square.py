"""23 Queen Square. A four-storey library and teaching frontage on the garden."""
from queen_support import *
F=Frame(630.087,471.265,0.,1.23338)
A=Frame(650.066,454.393,0.,1.47058)
K='61 Queen Square / '
G=1.082; H=4.368; L=G+H
plan=Polygon([(-6.43,17.29),(-5.97,11.98),(9.95,11.62),(10.81,0.),(0.,0.),(-11.42,0.),(-12.42,16.97)])
stair=box(-10.754,9.352,-7.344,14.497)
def facade():
    g.group(K+'01 / 23 Queen Square · Queen Square Library')
    f=F
    paving(f,-12.44,12.127,-6.663,.02,'qsStucco',1.342,.095)
    extrude(f,'Stone basement',plan,-.737,G-.035,'qsLime')
    extrude(f,'Upper floors',plan,9.588,18.223,'qsSand')
    extrude(f,'Roof',plan.buffer(.145,join_style=2),18.217,18.404,'qsLead')
    extrude(f,'Parapet',plan.difference(plan.buffer(-.241,join_style=2)),18.346,18.741,'qsWhite')
    block(f,-7.498,6.349,3.662,9.452,18.397,20.029,'qsZinc')
    for j in range(3):air(f,-6.299+j*4.115,6.629,20.017,2)
    extrude(f,'Lining',plan.difference(plan.buffer(-.278,join_style=2)).difference(box(-11.513,-1.083,10.943,.441)),G,9.668,'qsWhite')
    # Five warmly fired centre bays, flanking end piers and a white attic band.
    c=2.824
    for x,X,m in ((-11.44,-7.54,'qsLime'),(-7.54,7.54,'qsFired'),(7.54,10.88,'qsLime')):
        for j,(lo,hi) in enumerate(((.856,G+.965),(G+4.027,L+.838),(L+3.932,10.418),(13.376,18.286))):
            for k in range(4):
                hh=(hi-lo)/4.
                for a,b in ((x,X),) if m=='qsLime'or j else ((x,-1.211),(1.211,X)):
                    block(f,a,b,-.273 if m=='qsLime'else -.141,.286,lo+k*hh+.002,lo+(k+1)*hh-.002,m,'Stone course'if m=='qsLime'else 'Brick spandrel')
    for j,(lo,hi) in enumerate(((G+.964,G+4.033),(L+.833,L+3.936),(10.407,13.399))):
        for x,X,centres,width,mat in ((-11.412,-7.542,(-9.375,),.896,'qsLime'),(-7.55,7.55,tuple(k*c for k in(-2,-1,0,1,2)),1.741,'qsFired'),(7.55,10.88,(9.186,),.897,'qsLime')):
            cursor=x
            for i,u in enumerate(centres):
                a,b=u-width/2,u+width/2
                block(f,cursor,a,-.273 if mat=='qsLime'else -.141,.294,lo,hi,mat)
                cursor=b
                if i==2 and j==0:continue
                f.curtain(u,-.005,width,lo,hi,1 if mat=='qsLime'else 2,'qsDark','qsMirror'if j==2 else 'clearPane',hi-.718,th=.074)
                f.b(u,-.118,lo-.021,width+.159,.392,.073,'qsSand','Window stool')
                f.b(u,-.089,hi+.017,width+.028,.249,.091,'qsInk','Head')
                f.b(u,.223,lo-.031,width+.121,.411,.123,'wallIvory','Interior cill')
                if j<2:
                    for v in (-1,1):f.b(u+v*(width*.5+.023),.114,(lo+hi)/2,.058,.432,hi-lo,'qsLight','Reveal')
                    roller(f,u,.109,width-.031,hi-.173-((i*17+j)%5)*.066,hi)
                if mat=='qsFired':
                    for k in range(23):
                        f.b(u-.914+k*.083,-.166,lo-.322,.079,.095,.275,'qsPink'if k%2 else'qsFired','Soldier course')
            block(f,cursor,X,-.273 if mat=='qsLime'else -.141,.294,lo,hi,mat)
    for x in(-7.528,7.528):
        f.b(x,-.301,7.293,.229,.296,12.314,'qsWhite','Stone arris')
        for i in range(17):f.b(x,-.457,1.282+i*.714,.237,.034,.014,'qsSand','Joint')
    for x,X in ((-11.464,-7.618),(-7.618,7.618),(7.618,10.879)):
        for h,s in ((.947,.205),(13.936,.269),(14.202,.105),(18.176,.234),(18.339,.085)):
            f.b((x+X)*.5,-.307,h,X-x,.391 if h!=14.202 else .62,s,'qsLime','Stone band')
    f.b(0,-.193,16.132,15.181,.166,4.068,'qsLime','Attic ashlar')
    for i in range(-3,4):
        u=(-9.34 if i<0 else 9.21)if abs(i)==3 else i*c
        w=.907 if abs(i)==3 else 2.525
        n=1 if abs(i)==3 else 4
        f.curtain(u,-.311,w,15.213,16.551,n,'qsDark','qsMirror',th=.076)
        f.b(u,-.392,15.183,w+.171,.28,.087,'qsWhite','Sill')
    for j in range(17):
        u=-10.916+1.326*j
        f.b(u,0,.462,.038,.477,.848,'qsSand','Joint')
    for x in(-8.758,-5.646,-2.827,2.827,5.646,8.758):
        f.curtain(x,-.121,1.463,.174,.798,2,'qsInk','qsMirror')
        for i in range(8):f.c(x-.581+.165*i,-.242,.503,.015,.683,'qsSteel','Rail',6)
    for a,b in ((-11.474,-1.759),(1.759,10.949)):rail(f,a,b,-1.243,.997)
    # OSM entrance node 14305943654 at the centre of the stone doorcase.
    for j in range(6):
        h=.095+(G-.095)*(j+1)/6
        f.b(0,-2.741+(j+.5)*.29,h-.144,3.037,.294,.288,'qsLime','Entrance step')
        f.b(0,-2.709+(j+.5)*.29,h+.003,3.022,.035,.009,'qsSoft','Nosing')
    block(f,-1.563,1.563,-1.001,.694,0,G,'qsLime','Landing')
    for v in(-1,1):
        x=v*1.409
        f.b(x,-.296,3.185,.376,.714,4.206,'qsLime','Architrave')
        f.b(x,-.436,1.336,.472,.809,.511,'qsSand','Plinth')
        for i in range(6):f.b(x,-.653,1.729+i*.541,.357,.031,.023,'qsSand','Joint')
        u=v*1.688
        f.b(u,-1.511,.62,.361,2.009,1.239,'qsLime','Side plinth')
        f.b(u,-1.471,1.259,.437,2.152,.104,'qsSand','Cap')
        f.balustrade(v*1.455,-2.665,v*1.455,-.951,.23,G,'qsInk',False,.886)
        for h,s,w in ((1.35,.105,.082),(1.43,.081,.154),(1.517,.168,.093),(1.687,.182,.062),(1.807,.082,.098)):
            f.c(u,-1.986,h,w,s,'qsInk','Lamp base',12)
        f.c(u,-1.986,2.027,.027,.467,'qsDark','Lamp',10)
        f.c(u,-1.986,2.461,.137,.366,'qsInk','Lamp holder',6,.194)
        f.c(u,-1.986,2.496,.154,.301,'opalWarm','Lantern',6,.211)
        for k in range(6):
            a=k*tau/6
            f.rod((u+.151*cos(a),-1.986+.151*sin(a),2.341),(u+.214*cos(a),-1.986+.214*sin(a),2.658),.013,'qsDark','Lamp astragal',6)
        f.c(u,-1.986,2.714,.256,.139,'qsDark','Lamp roof',6,.107)
        f.c(u,-1.986,2.84,.048,.156,'qsInk','Finial',8,.009)
    for h,w,d,t in ((5.013,3.328,.691,.712),(5.367,3.569,.78,.154),(5.554,3.993,.979,.156)):
        f.b(0,-.521,h,w,d,t,'qsLime','Entablature')
    for i in range(11):f.b(-1.627+i*.325,-.897,5.427,.133,.251,.171,'qsWhite','Dentil')
    f.b(0,-.203,3.743,2.484,.478,.259,'qsLime','Lintel')
    f.curtain(0,-.059,2.423,3.84,4.739,4,'qsDark','qsMirror')
    f.text('23',0,-.496,3.757,.185,'qsDark')
    f.sub(0,.186,G).glazeddoor(1.673,2.448,'oakDark')
    for v in (-1,1):
        f.b(v*1.072,.141,2.311,.361,.246,2.438,'oakDark','Door frame')
        f.b(v*1.075,.01,2.489,.207,.047,1.342,'qsMirror','Fanlight')
    f.b(2.048,-.238,2.311,.762,.168,.592,'qsGold','Plate')
    f.text('Queen Square',2.048,-.335,2.391,.093,'qsInk')
    f.text('Library',2.048,-.335,2.224,.122,'qsInk')
    f.light('Landing',(0,-.471,3.476),63,1.677,.872)

def foyer():
    g.group(K+'02 / Lobby • stone stair')
    f=F.sub(z=G)
    extrude(f,'Tile',plan,-.069,0.,'terrazzo')
    extrude(f,'Library floor',plan.difference(stair),H-.245,H,'carpetGrey')
    extrude(f,'Soffit',plan.difference(stair),H-.298,H-.222,'qsLight')
    for i in range(26):f.b(-6.969+i*.594,5.818,.001,.005,11.036,.003,'qsSand','Joint')
    for j in range(19):f.b(.451,.619+j*.587,.001,14.991,.005,.003,'qsSand','Joint')
    for x in(-5.748,3.349):
        block(f,x,x+.18,.254,5.827,0,4.193,'wallIvory')
        block(f,x,x+.18,7.897,11.827,0,4.193,'wallIvory')
        u=f.sub(x+.093,6.844,0,pi/2)
        u.glazeddoor(1.97,2.438,'oakMid',x<0)
        u.b(0,0,3.29,2.134,.178,1.638,'wallIvory','Lintel')
    for x in (-4.012,4.038):
        f.b(x,5.661,2.062,.448,.451,4.113,'qsSand','Pier')
        for y in(.212,3.842,4.062):f.b(x,5.661,y,.612,.592,.174,'qsLime','Band')
    f.b(-.16,6.989,.527,3.122,.764,1.069,'oakMid','Reception')
    f.b(-.16,6.969,1.076,3.216,.858,.088,'qsSand','Cap')
    for j in range(14):f.b(-1.631+j*.224,6.604,.535,.11,.062,.915,'oakLight','Flute')
    f.b(-.163,6.559,.678,1.452,.06,.462,'qsBlue','Reception')
    f.text('Reception',-.16,6.524,.691,.196,'qsWhite')
    f.place('QS | terminal',.463,7.027,1.125,pi)
    f.place('QS | seat 1',.49,7.773,.003,pi)
    block(f,-5.587,3.434,9.528,11.846,0,4.23,'qsLight')
    for i in range(3):poster(f,-3.978+i*1.081,9.476,1.731,.779,1.136,('qsBlue','qsCyan','qsGold')[i],'Queen Square',seed=618+i)
    directory(f,.213,9.483,2.021,2.683,'23 Queen Square',('3   Offices','2   Teaching','1   Library and Archives','G   Reception'))
    # The spatial relation is constrained by the library occupying the first floor
    # and by the stair on the left of the reception. No measured stair plan is known.
    f.b(-4.337,7.82,2.111,2.411,.177,4.172,'qsWhite','Lobby pier')
    f.b(-4.244,7.723,2.04,1.748,.114,.389,'qsNavy','Lobby sign')
    f.text('Library   1',-4.243,7.653,2.056,.217,'qsWhite')
    a=f.sub(-9.049,9.353)
    stairs(a,H,up=False)
    for x in (-10.812,-7.284):
        f.b(x,11.94,4.153,.113,5.369,8.319,'qsWhite','Stair lining')
        f.b(x,11.966,.091,.176,5.283,.182,'oakMid','Skirt')
    f.b(-9.032,14.56,4.078,3.724,.181,8.186,'qsLime','Half landing')
    f.b(-9.041,14.432,3.697,1.604,.123,.671,'qsBlue','Landing sign')
    f.text('1   Library',-9.041,14.368,3.672,.219,'qsWhite')
    f.light('Stair',(-9.076,10.837,8.184),152,3.416,3.275)
    for j in range(3):
        q=f.sub(-10.729,10.37+1.157*j,1.288+.587*j,pi/2)
        poster(q,0,0,.897,.785,1.022,('qsNavy','qsWine','qsSteel')[j],seed=881+j)
    fixtures(f,-10.927,.313,8.211,8.694,3.991,3,2,95)
    fixtures(f,-2.693,.473,11.276,10.347,3.977,4,3,82)
    for i in range(4):
        for j in range(2):
            x=4.507+i*1.482;y=2.741+j*4.226
            f.place('QS | seat 2',x,y,0)
    f.b(7.191,3.732,.782,5.139,1.472,.096,'oakMid','Table')
    for v in(-1,1):f.b(7.191+v*2.04,3.682,.369,.314,1.063,.743,'oakDark','Leg')
    for x in(-7.099,-1.472,1.542):f.b(x,.399,.559,1.619,.197,.776,'qsLime','Radiator')
def libraryfloor():
    g.group(K+'03 / Queen Square Library and Archives')
    f=F.sub(z=L)
    f.b(-6.907,3.786,2.065,.144,6.981,4.163,'qsWhite','Library wall')
    f.b(-6.907,10.879,2.065,.144,2.403,4.163,'qsWhite','Library wall')
    f.b(-6.907,8.42,3.345,.144,2.547,1.662,'qsWhite','Lintel')
    q=f.sub(-6.921,8.486,0,-pi/2)
    q.glazeddoor(1.402,2.376,'oakMid')
    for v in(-1,1):q.b(v*.928,0,1.261,.386,.121,2.546,'oakMid','Reveal')
    q.b(0,-.093,2.779,2.257,.114,.428,'qsBlue','Library')
    q.text('Queen Square Library',0,-.167,2.779,.159,'qsWhite')
    for v in (-1,1):
        q.b(v*.691,1.842,.588,.117,.433,1.178,'qsSilver','Sensor')
        q.b(v*.693,1.83,.968,.076,.479,.662,'clearPane','Glass fin')
        q.b(v*.692,1.817,1.303,.08,.454,.045,'qsCyan','Band')
    block(f,-11.743,-6.956,4.78,5.003,.0,4.103,'qsLight')
    block(f,-11.744,-6.97,5.017,5.472,.0,2.071,'oakDark','Panel')
    directory(f.sub(-8.597,5.533,0,pi),0,0,1.719,1.961,'Level 1',('Queen Square Library','Archives'))
    table(f,-9.274,2.337,2,0,2,False,True,'oakLight',1.076,True)
    f.b(-9.252,4.689,1.576,2.097,.104,1.301,'qsWhite','Study board')
    # The counter lies to the right of the arrival, approximately four metres inside.
    f.b(-2.994,6.74,.571,3.187,.787,1.126,'oakLight','Library counter')
    f.b(-2.993,6.731,1.142,3.283,.864,.083,'qsDark','Top')
    f.b(-1.547,5.707,.528,.572,1.487,1.032,'oakLight','Return')
    f.b(-1.547,5.699,1.042,.633,1.556,.065,'qsDark','Top')
    v=f.sub(-2.997,7.157,0,pi)
    v.b(0,-.054,.636,2.032,.069,.433,'qsBlue','Sign')
    v.text('Library desk',0,-.094,.636,.168,'qsWhite')
    f.place('QS | terminal',-3.158,6.665,1.191,0)
    f.place('QS | seat 1',-3.076,5.827,.0)
    f.place('QS | copier',-5.891,5.013,.0,pi/2)
    f.place('QS | papers',-2.153,6.775,1.187,.131)
    f.b(-2.986,4.681,1.687,6.183,.162,3.345,'qsWhite','Staff screen')
    for i in range(4):
        u=-5.562+i*1.442
        poster(f.sub(u,4.781,0,pi),0,0,1.948,.946,1.332,('qsBlue','qsFelt','qsPurple','qsWine')[i],'Archives',seed=101+i)
    for x in(-5.246,-2.56,.29,3.063,5.677):
        table(f,x,1.064,2,pi,2,False,False,'oakLight',1.115,True,x<-.5)
        f.b(x,.42,.519,1.672,.147,.599,'qsWhite','Radiator')
        for a in range(15):f.b(x-.727+a*.104,.507,.522,.05,.038,.536,'qsLime','Rib')
    for x in(-5.355,4.858):
        f.b(x,.311,3.889,3.944,.197,.136,'qsSteel','Rail')
    stacks(f,-6.096,11.56,16,1)
    for i in range(4):
        a=f.sub(-4.617+i*3.453,11.44)
        a.b(0,0,2.278,2.717,.116,.357,'oakDark','Category')
        a.text(('NEUROLOGY','NEUROSURGERY','NEUROSCIENCE','JOURNALS')[i],0,-.072,2.278,.151,'qsLight')
        # Portraits are original monochrome reliefs, without identifying sitters.
        a.b(0,.043,3.236,.911,.141,1.191,'oakMid','Portrait frame')
        a.b(0,-.032,3.24,.787,.037,1.044,'qsBook','Mount')
        a.b(0,-.055,3.234,.631,.023,.912,'qsOat','Print')
        a.rod((.016,-.072,3.368),(.016,-.083,3.368),.139,'qsSteel','Silhouette',15)
        a.section([(-.233,2.871),(-.224,3.048),(-.096,3.137),(-.046,3.256),(.041,3.226),(.181,3.121),(.229,2.863)],-.08,-.065,'qsSteel','Portrait')
    table(f,2.89,5.729,4,0,2,True,True,'oakLight',1.122,True)
    # Plaster between the window reveals. The stone stool projects into the reading bay.
    for x,X in ((-7.06,-6.532),(-4.765,-3.711),(-1.931,-.883),(.883,1.931),(3.711,4.765),(6.532,7.378)):
        block(f,x,X,.28,.375,0.,4.091,'qsWhite','Plaster pier')
    block(f,-7.02,7.377,.28,.375,0.,.772,'qsWhite','Plaster sill')
    for i in range(5):
        v=f.sub(6.9-(i//3)*.02,4.647+(i%3)*.811,1.764 if i<3 else 2.568,-pi/2)
        poster(v,0,0,0,.553,.704,('qsGrape','qsGreen','qsNavy')[i%3],'Collections',seed=211+i)
    for x in(.809,4.966):
        f.b(x,6.842,2.396,.461,.096,.288,'qsBlue','Notice')
        f.text('Quiet study',x,6.772,2.394,.062,'qsLight')
        for v in(-1,1):f.c(x+v*.123,6.838,3.379,.009,1.699,'qsSilver','Wire',6)
    # Two separated study positions at the ends and a single raised journal shelf.
    block(f,6.999,7.155,.412,3.082,0,4.131,'qsWhite')
    block(f,6.999,7.155,4.179,6.808,0,4.131,'qsWhite')
    f.b(7.042,3.651,3.194,.162,1.174,1.893,'qsWhite','Head')
    f.sub(7.073,3.643,0,-pi/2).glazeddoor(.989,2.171,'oakMid')
    f.curtain(8.631,6.862,3.171,0,3.898,3,'oakMid','clearPane')
    table(f,8.924,1.423,2,pi,2,False,False,'oakLight',1.142,False,True)
    stacks(f,9.785,5.839,3,1,-pi/2)
    block(f,6.719,9.736,6.99,11.077,.0,.164,'oakMid','Journal step')
    f.b(6.756,9.02,.165,.061,4.076,.012,'qsGold','Step band')
    stacks(f.sub(z=.165),9.61,10.506,4,1,-pi/2)
    # An archive case with folios and open books.
    a=f.sub(-6.306,3.069,0,pi/2)
    a.b(0,0,.416,2.017,.692,.821,'oakMid','Archive case')
    a.b(0,0,1.166,2.031,.707,.693,'clearPane','Cover')
    for k in range(3):a.place('QS | papers',-.673+.67*k,0,.827,.161*k)
    for v in(-1,1):a.b(0,.339*v,1.51,2.037,.043,.045,'qsGold','Rail')
    fixtures(f,-10.886,.536,20.817,8.459,4.008,7,3,99)
    fixtures(f,-5.971,8.811,15.222,2.472,4.018,5,1,171)
    for x in (-4.214,1.582,7.165):
        f.light('South daylight',(x,1.282,3.361),174,4.146,1.142,to=(x,3.653,.723),colour=(.792,.875,1.))

def views():
    F.shot(610,'23 Queen Square',(-2.348,-18.774,2.308),(0,0,8.331),18.9)
    F.shot(611,'Queen Square • archive entrance',(2.782,-6.273,1.797),(0,0,3.03),22)
    F.shot(612,'Queen Square • porter',(-1.323,2.014,G+1.631),(.245,7.797,G+1.597),22)
    F.shot(613,'The Library on the first floor',(-8.729,8.468,L+1.62),(-4.067,8.458,L+1.631),18)
    f=F.sub(z=L)
    f.shot(614,'Queen Square • library counter',(.666,9.663,1.627),(-3.579,6.756,1.407),20)
    f.shot(615,'Neurology • archive portraits',(-4.927,8.939,1.732),(4.162,9.136,1.651),21)
    f.shot(616,'Overlooking Queen Square Gardens',(-4.667,3.069,1.652),(4.918,.713,1.563),18)
    f.shot(617,'The history of the square',(4.687,8.836,1.553),(-1.934,11.432,1.844),24)
    f.shot(618,'The reading room',(5.96,8.479,1.583),(.936,3.438,1.481),19)
    q=G+H*.5
    F.walk('23 Queen Square • Library and Archives',[(.019,-5.667,.098),(.012,-3.749,.094),(.013,-2.806,.093),(.012,-1.064,G),
        (0,-.126,G),(.018,2.526,G),(-.171,3.619,G),(-.793,4.261,G),(-1.984,4.92,G),(-2.769,5.489,G),
        (-3.411,6.286,G),(-3.938,6.607,G),(-4.679,6.781,G),(-5.787,6.837,G),(-8.713,6.857,G),
        (-9.416,7.092,G),(-9.784,7.491,G),(-9.9,8.226,G),(-9.899,9.296,G),(-9.899,9.473,G+H/24),
        (-9.898,12.671,q),(-9.869,13.367,q),(-9.675,13.609,q),(-9.426,13.731,q),(-8.756,13.729,q),
        (-8.412,13.615,q),(-8.219,13.387,q),(-8.197,12.836,q),(-8.197,12.565,q+H/24),
        (-8.197,9.418,L),(-8.172,9.016,L),(-7.949,8.621,L),(-7.62,8.482,L),(-6.717,8.483,L),(-4.577,8.466,L),
        (-3.623,8.523,L),(-2.323,8.737,L),(-.301,8.833,L),(3.936,8.884,L),(5.526,8.864,L)])
    f.walk('Queen Square Library • desks overlooking the garden',[(5.526,8.864,0),(5.991,8.542,0),(6.121,8.139,0),
        (6.155,5.749,0),(6.153,4.122,0),(5.907,3.527,0),(5.518,3.306,0),(4.751,3.164,0),(1.976,3.178,0),
        (-.765,3.192,0),(-4.599,3.172,0),(-5.032,3.194,0)])
def build():
    facade();foyer();libraryfloor();views()
