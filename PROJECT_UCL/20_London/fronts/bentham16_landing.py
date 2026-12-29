"""The 2026 landing, lift and interpretive display.
Cabinet proportions and white mouldings are taken from UCL Estates.
Small graphic studies of vessels are original and deliberately schematic.
"""
from bentham16_parts import *
from bentham16_hall import alarm,socket,pad
from bentham16_seats import poster

NORTH=29.53
FLANK=1.867
VISITOR=2.042
CABINET=6.328
CASEHEIGHT=2.156
CASEWIDTH=1.204
ARCH=4.773
WALLBACK=6.728

def ellipse(f,u,d,z,r,h,m,n='Stencil',segments=22):
    f.flat([(u+r*cos(tau*j/segments),z+h*sin(tau*j/segments))for j in range(segments)],d,m,n)
def outline(f,path,d,s,m):
    for (u,z),(v,h)in zip(path,path[1:]):
        f.stroke(u,z,v,h,d+.001,s,m)
def jug(f):
    """An original line study on the survey-sized centre panel.
    Widths in section are interpolated at the foot, bowl and lip. Each
    colour stop is a piece of ink, and the negative space of the handle
    belongs to the painted recess behind the jug.
    """
    # A ledge, relief shadow and the darker right-hand reveal.
    f.b(0,.011,-.658,.633,.002,.041,'Earth','Ledge')
    f.b(-.022,.013,-.637,.571,.002,.017,'LightStone','Ledge')
    ellipse(f,.054,.014,-.623,.205,.019,'Umber')
    path=[(.125,-.634),(.121,-.618),(.135,-.588),(.104,-.568),(.079,-.542),
          (.049,-.506),(.037,-.474),(.048,-.454),(.082,-.451),(.087,-.426),
          (.059,-.409),(.068,-.371),(.118,-.339),(.161,-.299),(.182,-.241),
          (.204,-.153),(.208,-.062),(.192,.034),(.188,.061),(.127,.082),
          (.099,.126),(.074,.163),(.063,.219),(.068,.302),(.078,.349),(.094,.367)]
    stops=[(-1.,-.82,'Umber'),(-.82,-.66,'Stone'),(-.66,-.411,'LightStone'),
           (-.411,.226,'Warm'),(.226,.623,'Cill'),(.623,.876,'Endgrain'),(.876,1.,'Earth')]
    for (x,z),(X,t)in zip(path,path[1:]):
        for l,r,m in stops:
            f.flat([(x*l,z),(x*r,z),(X*r,t),(X*l,t)],.016,m)
        for s in sides():f.stroke(s*x,z,s*X,t,.018,.0064,'Earth')
    # In the view through the portal the handle lies on the right.
    line=[(.132,.079),(.158,.142),(.197,.229),(.224,.301),
          (.219,.384),(.194,.437),(.156,.447),(.128,.431),
          (.098,.394),(.115,.369),(.134,.381),(.118,.397)]
    for level,size,m in ((.02,.032,'Earth'),(.022,.02,'Cill'),(.024,.009,'Warm')):
        outline(f,line,level,size,m)
    spout=[(.091,.35),(.113,.373),(.088,.39),(.047,.397),(-.016,.388),
           (-.098,.411),(-.164,.423),(-.124,.393),(-.092,.364)]
    for i in range(1,len(spout)-1):f.flat([(0,.354),spout[i],spout[i+1]],.021,'Cill')
    outline(f,spout,.023,.007,'Earth')
    ellipse(f,-.008,.024,.376,.073,.013,'Umber')
    # Geometric relief on the belly and parallel strokes on the foot.
    for i in range(10):
        t=(i-4.5)/5.1
        f.stroke(t*.114,-.607,t*.043,-.504,.02,.004,'Umber')
        f.stroke(t*.067,.168,t*.063,.333,.02,.003,'Umber')
    for k in (2,3,8,10,14,17,18,20):
        x,z=path[k]
        f.b(0,.02,z,2*x,.0015,.008,'Earth','Raised band')
        f.b(0,.021,z+.009,1.93*x,.0015,.003,'Card','Glint')
    for j in range(5):
        x=(j-2)*.069
        z=-.036+.027*cos(j*1.529)
        ellipse(f,x,.023,z,.012,.015,'Umber',segments=12)
        outline(f,[(x-.018,-.213),(x+.007,-.139),(x-.006,-.084),(x,z-.014)],.022,.007,'Umber')
        outline(f,[(x+.012,-.211),(x-.019,-.13),(x+.013,z-.025)],.023,.006,'Earth')
        outline(f,[(x-.036,z-.018),(x-.022,z-.061),(x+.009,z-.041),(x+.032,z-.078)],.024,.006,'Earth')
    for s in sides():
        for z in(.713,-.669):
            f.b(s*.383,.009,z,.034,.014,.047,'Gold','Panel clamp')
            f.button(s*.383,.019,z,.007,.006,'Bronze','Clamp fixing',8)

def carrier(f,variant):
    # LDUCS-5616.g, A Jug in a Niche. The 811 by 1449 mm central mural
    # is on plaster. The conservator's minimum and maximum depths are
    # 95 and 100 mm. The 1595 mm battens stand proud of both ends.
    if variant==0:
        lo,hi=.023-.7245,.023+.7245
        edge=[f.p(u,d)[:2] for u,d in ((-.4055,.007),(.4055,.007),(.4055,-.093),(-.4055,-.088))]
        g.prism('Painted plaster',edge,f.z+lo,f.z+hi,key('Card'))
    else:
        # Other works are freely interpreted with different silhouettes.
        f.b(0,-.04,.025,.823,.093,1.456,'Cream','Plaster support')
        f.b(-.002,.0065,.023,.809,.002,1.432,'Card','Paint ground')
    for s in sides():
        f.b(s*.256,-.11,.023,.062,.044,1.595,'Walnut','Timber batten')
        for z in(-.745,.794):
            f.b(s*.256,-.084,z,.085,.039,.026,'DarkBronze','Hanging lug')
            f.button(.256*s,-.054,z,.009,.011,'BrushedBronze','Fixing',8)

def vase(f,variant):
    # A few original geometric objects in shaded line. The 2026
    # photograph is a reference for scale and display, not a texture.
    bg,ink,clay,shade,glaze=[
        ('MidGreen','Earth','Card','Umber','Paper'),
        ('Sky','Navy','PaleBlue','Sea','Frost'),
        ('Umber','Ink','Card','Earth','Cream')][variant%3]
    carrier(f,variant)
    f.b(.102,.008,-.118,.474,.002,1.003,bg,'Painted recess')
    ellipse(f,.102,.0095,.371,.237,.237,bg)
    if variant==0:
        jug(f)
        return
    f.b(.002,.011,-.593,.544,.002,.037,ink,'Painted ledge')
    f.b(0,.012,-.564,.463,.002,.024,clay,'Ledge')
    paths=[[(.113,-.552),(.115,-.518),(.084,-.492),(.047,-.468),(.041,-.426),
            (.049,-.403),(.052,-.387),(.078,-.361),(.08,-.326),(.067,-.305),
            (.099,-.263),(.152,-.211),(.181,-.154),(.196,-.056),(.202,.081),
            (.211,.117),(.181,.141),(.102,.167),(.076,.199),(.071,.291),
            (.079,.345),(.122,.367),(.109,.387)],
           [(.121,-.554),(.119,-.536),(.094,-.515),(.065,-.464),(.066,-.391),
            (.074,-.374),(.076,-.341),(.111,-.326),(.181,-.238),(.228,-.126),
            (.221,-.043),(.179,.034),(.111,.089),(.086,.114),(.071,.179),
            (.082,.263),(.101,.282),(.125,.286),(.126,.321)],
           [(.114,-.551),(.121,-.524),(.056,-.499),(.038,-.398),(.069,-.365),
            (.109,-.351),(.157,-.307),(.196,-.197),(.191,-.056),(.16,.043),
            (.113,.135),(.107,.204),(.126,.231),(.151,.252),(.139,.278)]]
    points=paths[variant%3]
    if variant>=3:
        scale={3:.84,4:.91,5:1.13,6:1.16}[variant]
        rise={3:1.158,4:.88,5:1.181,6:.842}[variant]
        points=[(x*scale,z+(rise-1.)*max(0.,z+.453))for x,z in points]
    for s in sides():
        for (x,z),(X,Z0)in zip(points,points[1:]):
            f.flat([(0,z),(x*s,z),(X*s,Z0),(0,Z0)],.013,clay)
            if s==1:
                f.flat([(x*.69,z),(x,z),(X,Z0),(X*.69,Z0)],.014,shade)
                f.flat([(-x*.73,z),(-x*.54,z),(-X*.54,Z0),(-X*.73,Z0)],.014,glaze)
            f.stroke(x*s,z,X*s,Z0,.017,.006,ink)
        # Arched handles with an open middle. Use an oblique witness line.
        a,z=(.176,.105)if variant%3==0 else(.132,-.016)
        path=[(s*a,z),(s*.218,z+.09),(s*.234,z+.178),(s*.221,z+.248),
              (s*.176,z+.266),(s*.108,z+.231),(s*.075,z+.169)]
        if variant==1 or variant==3 and s>0 or variant in (2,5):
            outline(f,path,.016,.018,ink)
            outline(f,[(x-.004*s,t+.002)for x,t in path],.018,.007,clay)
    for x,z in points[1:6]:
        f.b(0,.019,z,2*x,.001,.005,ink,'Hatching')
    ellipse(f,0,.021,.032+points[-1][1]-.023,points[-1][0],.024,ink)
    ellipse(f,-.004,.022,.032+points[-1][1]-.022,points[-1][0]-.012,.015,clay)
    for i in range(7):
        a=-.125+i*.041
        ellipse(f,a,.021,-.078,.014,.017,shade,segments=9)
        outline(f,[(a,-.148),(a-.013,-.131),(a+.006,-.088)],.021,.006,ink)
    if variant in(3,4,6):
        for j in range(14):
            u=(j-7)*.009
            f.stroke(u,.127,u+.019,min(.321,points[-1][1]-.037),.018,.002,shade)
    for s in sides():
        f.b(.387*s,.011,.722,.044,.021,.046,'Gold','Retaining tab')
        f.b(.387*s,.011,-.674,.044,.021,.043,'Gold','Retaining tab')

def cabinet(f,variant=0,sidelight=False):
    w=CASEWIDTH
    f.b(0,-.184,.102,w,.387,.204,'SatinBlack','Display plinth',.004)
    f.b(0,-.174,.009,w+.011,.373,.017,'DarkBronze','Level tray')
    f.b(0,-.185,.224,w,.379,.043,'Frame','Raised bed')
    if sidelight:
        f.b(0,-.19,CASEHEIGHT+.135,w,.392,.007,'Float','Glass cover')
        f.b(0,-.19,CASEHEIGHT+.021,w,.374,.009,'Float','Glass support')
        for s in sides():
            f.b(s*(w*.5-.004),-.19,CASEHEIGHT+.076,.008,.367,.122,'Float','Glazed returns')
    else:
        f.b(0,-.19,CASEHEIGHT+.069,w,.392,.138,'DarkBronze','Display head')
        f.b(0,-.19,CASEHEIGHT-.01,w-.036,.349,.024,'Warm','Diffuser')
    for s in sides():
        f.b(s*(w*.5-.011),-.014,(CASEHEIGHT+.232)*.5,.022,.031,CASEHEIGHT-.226,'SatinBlack','Glazing channel')
        f.b(s*(w*.5-.01),-.373,(CASEHEIGHT+.232)*.5,.024,.026,CASEHEIGHT-.221,'DarkBronze','Rear bead')
        f.b(s*(w*.5-.005),-.186,(CASEHEIGHT+.232)*.5,.006,.337,CASEHEIGHT-.242,'Float','Glass return')
        f.b(s*.292,-.179,.388,.021,.031,.293,'DarkBronze','Clamp')
        f.b(s*.286,-.187,.26,.079,.073,.019,'SatinBlack','Stem foot')
        f.post(s*.279,-.249,CASEHEIGHT-.025,.027,.017,'Opal','Pin spot',12)
        for i in range(9):
            f.button(s*(w*.5-.027),.003,.364+.196*i,.0084,.021,'BrushedBronze','Hinge head',9)
    f.b(0,-.019,(CASEHEIGHT+.229)*.5,w-.037,.006,CASEHEIGHT-.238,'Float','Protective glass')
    f.b(0,-.37,(CASEHEIGHT+.229)*.5,w-.047,.008,CASEHEIGHT-.233,'Glass','Inner glass')
    f.b(0,-.18,2.017,.811,.036,.032,'Pewter','Hanging rail')
    for s in sides():
        f.post(s*.342,-.188,1.907,.005,.174,'Steel','Suspension')
        f.b(s*.256,-.226,1.997,.047,.124,.021,'Pewter','Cap bracket')
    vase(f.at(0,-.178,1.202),variant)
    f.b(.448,-.117,.364,.154,.038,.104,'Frame','Caption easel')
    f.b(.447,-.095,.356,.129,.004,.074,'Stone','Label')
    f.lines(.447,-.091,.352,.109,.057,4,'Ink',3)

def courses(f,w,h=3.487,base=True):
    if base:
        for z,t,d,m in ((.071,.148,.044,'Cloud'),(.156,.034,.051,'Ivory'),(.176,.018,.064,'Chalk'),(.194,.021,.043,'Chalk')):
            f.b(0,d/2,z,w,d,t,m,'White skirting')
    for z,t,d,m in ((.135,.05,.036,'Chalk'),(.107,.016,.052,'Cloud'),(.083,.032,.072,'Ivory'),
                      (.053,.031,.089,'Bone'),(.027,.026,.12,'Cloud'),(.009,.02,.159,'Chalk')):
        f.b(0,d*.5,h-z,w,d,t,m,'Cornice')

def framed_door(f,w,h,m='Chalk'):
    # Offset architrave, three proud steps, small shadow recess at the head.
    for k,(t,d,c) in enumerate(((.037,.084,m),(.069,.061,m),(.015,.069,'Ivory'),(.016,.077,m),(.021,.092,m))):
        for side in sides():f.b(side*(w+t)*.5,d*.5,h*.5,t,d,h,c,'Door surround')
        f.b(0,d*.5,h+t*.5,w+2*t,d,t,c,'Head moulding')
        h+=t;w+=t*2

def display():
    group('22 • Whistler landing')
    a,b=26.89,32.17
    # Beyond the moulded jambs the landing is kept open around the
    # old 1055 turning arc. The narrow display door is just behind it.
    slab(FLANK,WALLBACK,a,b,3.459,3.566,'Chalk','Landing ceiling')
    slab(FLANK,WALLBACK,a-.17,a,-.01,3.475,'Mushroom','Flank wall')
    slab(FLANK,WALLBACK,b,b+.17,-.01,3.475,'Mushroom','Flank wall')
    slab(WALLBACK,WALLBACK+.164,a-.17,b+.17,-.01,3.488,'Mushroom','End wall')
    for s in sides():
        f=Frame((WALLBACK+FLANK)/2,NORTH+s*2.638,a=0 if s>0 else pi)
        courses(f,WALLBACK-FLANK,3.455)
        # The near, side-on case is clearly visible at the right jamb.
        q=f.at(-.78,.403) if s>0 else Frame(3.291,NORTH-.992,a=pi)
        cabinet(q,1 if s>0 else 2,sidelight=s<0)
        p=Frame(ARCH+.312,NORTH+s*.954,a=0 if s>0 else pi)
        p.b(0,-.129,1.289,.621,.243,2.584,'Chalk','Panel return')
        for u in sides():
            p.b(.263*u,.002,1.273,.029,.015,2.161,'Ivory','Reveal panel')
        p.trim(0,.004,1.273,.546,2.239,.017,.021,'Cloud','Panel return')
    # Front plane placed at the central section through the public
    # photograph. Camera 2646 looks across the preserved walking axis.
    f=Frame(ARCH,NORTH,a=-pi/2)
    for s in sides():
        f.b(s*1.795,-.094,1.73,1.694,.188,3.465,'Mushroom','Arch flank')
        courses(f.at(s*1.877),1.507,3.454)
        f.b(s*1.621,.093,1.731,.107,.186,3.461,'Mushroom','Edge pilaster')
        for z,t,d in ((.067,.134,.029),(.155,.039,.035),(.181,.023,.041)):
            f.b(s*1.621,.189+d*.5,z,.125,d,t,'Chalk','Base return')
    f.b(0,-.094,3.02,1.897,.187,.889,'Mushroom','Lintel')
    f.b(0,-.281,2.608,1.908,.573,.074,'Chalk','Inner soffit')
    framed_door(f,1.899,2.571)
    f.b(0,-.164,3.271,1.904,.525,.067,'Cove','Hidden light')
    gable=Frame(WALLBACK-.002,NORTH,a=-pi/2)
    courses(gable,5.274,3.452)
    for s in sides():
        gable.b(1.225*s,.113,1.394,.593,.213,2.792,'Chalk','Service panel')
        gable.trim(1.194*s,.229,1.301,.354,2.176,.023,.02,'Ivory','Panel moulding')
        gable.button(s*.999,.242,1.006,.016,.027,'Bronze','Escutcheon')
    gable.b(0,.142,2.668,2.821,.245,.323,'Ivory','Header')
    gable.b(0,.237,2.549,2.822,.125,.026,'Cove','Concealed light')
    framed_door(gable.at(0,.227),1.818,2.412,'Ivory')
    group('23 • Vitrine and mural study')
    cabinet(Frame(CABINET,NORTH,a=-pi/2))


def directory(f):
    # A rubbed bronze reveal and dark room directory at the upper stop.
    f.b(0,0,1.708,.431,.02,.749,'Label','Lift directory')
    f.b(0,.011,1.379,.431,.004,.086,'Letter','Footer')
    f.ink('Wilkins Building',-.194,.013,2.016,.039,'Letter',align=-1,limit=.287)
    f.ink('G',.196,.013,1.996,.099,'Letter',align=1)
    f.ink('Upper Level',.194,.013,1.958,.024,'Sheet',align=1)
    # See UCL's May view of the upper landing. Notes follow the older
    # naming convention on the directory beside the central lift.
    for text,z in [('Floor G (Upper Level)',1.895),('Jeremy Bentham Room',1.861),
                   ('Floor G',1.793),('Main Library',1.76),('Main Quad',1.727),
                   ('North Cloister',1.694),('South Cloister',1.661),
                   ('Floor -1',1.593),('Refectory',1.56)]:
        f.ink(text,-.192,.013,z,.023,'Paper',align=-1,limit=.355)
    for z in (1.931,1.835,1.636,1.535,1.494,1.451,1.414):
        f.b(0,.011,z,.397,.003,.0018,'Nickel','Hairline')
    f.ink('UCL',.189,.014,1.354,.058,'Violet',align=1,tracking=-.011)
    f.b(.18,.003,1.16,.089,.027,.242,'BrushedBronze','Call button plate')
    f.b(.18,.02,1.206,.066,.014,.084,'Black','Indicator')
    f.ink('1',.186,.029,1.189,.042,'LED')
    f.b(.164,.029,1.203,.012,.003,.003,'BlueLamp','Lower level')
    f.button(.18,.028,1.107,.021,.015,'PolishedSteel','Call button',16)
    f.button(.18,.032,1.107,.016,.007,'Nickel','Drum',12)
    f.button(.181,.037,1.114,.0021,.003,'Signal','Lamp',8)

def central_lift(f):
    # The front frame is wider than the door leaves. The reveals splay
    # on plan. The folded metal is material geometry, not a printed border.
    f.b(0,-.063,1.253,1.805,.112,2.506,'Carbon','Reveal lining')
    for s in sides():
        q=f.at(s*.2355)
        q.b(0,.016,1.045,.466,.045,2.078,'BrushedBronze','Upper car door')
        q.b(0,.049,1.055,.31,.029,1.721,'DarkBronze','Frame')
        q.b(0,.062,1.055,.299,.01,1.704,'LiftGlass','Door glass')
        q.trim(0,.065,1.055,.305,1.711,.009,.012,'Copper','Glazing bead')
        q.b(s*.199,.039,1.044,.017,.023,2.073,'Copper','Leaf stile')
        # Dark sloped returns meet a lighter folded arris.
        xy=[f.p(s*u,d)[:2]for u,d in((.4635,-.011),(.488,-.014),(.717,.302),(.696,.304))]
        g.prism('Splayed cheek',xy,f.z,f.z+2.119,key('DarkBronze'))
        f.b(s*.865,.125,1.428,.108,.29,2.856,'DarkBronze','Full height surround')
        f.b(s*.789,.119,1.391,.057,.297,2.782,'BrushedBronze','Outer plating')
        f.b(s*.748,.159,1.326,.111,.308,2.652,'DarkBronze','Casing')
        f.b(s*.789,.299,1.334,.019,.038,2.668,'BrushedBronze','Pencil roll')
        f.b(s*.698,.302,1.253,.019,.022,2.506,'Bronze','Frame to reveal')
        for z in(.163,2.112):
            f.b(s*.749,.315,z,.115,.018,.007,'Copper','Casing joint')
            f.b(s*.868,.273,z,.097,.016,.007,'Bronze','Casing joint')
    # The head includes a setback strip and a down-facing pin light.
    f.b(0,.131,2.766,1.838,.278,.18,'DarkBronze','Lift head')
    f.b(0,.149,2.584,1.564,.326,.161,'DarkBronze','Head return')
    f.b(0,.3,2.664,1.592,.032,.018,'BrushedBronze','Raised edge')
    f.b(0,.094,2.288,1.387,.211,.377,'BrushedBronze','Reveal head')
    f.b(0,.227,2.483,1.386,.157,.031,'Chocolate','Soffit')
    f.b(0,.106,2.103,1.366,.236,.017,'Bronze','Track')
    f.post(0,.241,2.459,.032,.021,'Milk','Pin light',16)
    f.b(0,.118,.003,1.303,.239,.008,'Aluminium','Threshold')
    for d in(.078,.114,.159):f.b(0,d,.007,.949,.006,.003,'SatinBlack','Guide rail')
    directory(f.at(1.254,.242))

def service_lift(f):
    # Closed service car at the older south entrance.
    h=2.137
    f.b(0,-.063,h*.5,1.452,.112,h,'Carbon','Reveal lining')
    for s in sides():
        q=f.at(s*.202)
        q.b(0,.019,h*.5,.395,.047,h-.014,'Steel','Lift leaf')
        q.b(0,.042,.083,.382,.004,.142,'Pewter','Kickplate')
        for i in range(4):q.b((i-1.5)*.052,.048,1.806,.023,.004,.068,'Pewter','Maker mark')
        f.b(s*.509,.103,h*.5,.219,.264,h,'Steel','Return')
        f.b(s*.416,.132,h*.5,.032,.194,h,'Nickel','Lining lip')
        f.b(s*.651,.127,(h+.638)*.5,.076,.287,h+.638,'Steel','Full height casing')
        f.b(s*.677,.269,(h+.638)*.5,.016,.021,h+.638,'Nickel','Pencil roll')
        for z in(.72,h+.014):f.b(s*.653,.272,z,.073,.014,.012,'Pewter','Joint')
    f.b(0,.109,h+.32,1.219,.267,.641,'Steel','Lift overpanel')
    f.b(0,.159,h+.589,1.359,.263,.101,'Steel','Head')
    f.b(0,.122,h+.013,1.277,.208,.022,'Nickel','Panel joint')
    f.b(0,.123,h+.218,.833,.371,.049,'Steel','Door return')
    f.b(0,.151,h+.013,.863,.178,.046,'Nickel','Track')
    f.post(0,.17,h+.016,.031,.044,'Opal','Recessed pin spot',12)
    f.b(0,.143,.003,.8,.214,.006,'Aluminium','Sill')
    for d in(.077,.114,.159):f.b(0,d,.006,.8,.006,.003,'SatinBlack','Door guide')
    f.b(.86,.242,1.307,.162,.018,.518,'Pewter','Lift controls')
    f.b(.86,.254,1.448,.131,.007,.169,'Screen','Floor number')
    f.ink('G',.86,.259,1.418,.079,'Opal')
    f.button(.861,.259,1.217,.022,.008,'Chrome','Call',14)

def bronze_return(f):
    # The curved edge is an elliptical return with an inset timber handrail,
    # front edge and recessed LED strip. There is no opening to the lower
    # floors in the 015 deck and the occupied room below is preserved.
    pts=[]
    for i in range(35):
        a=i*pi/34
        pts.append((-.903-.692*sin(a),1.005-.794*cos(a)))
    pts.extend([(-.721,1.828),(-.604,1.846),(-.918,2.217),(-1.413,2.607)])
    for i,((x,y),(X,Y))in enumerate(zip(pts,pts[1:])):
        length=hypot(X-x,Y-y)
        q=f.at(.5*(x+X),.5*(y+Y),a=atan2(y-Y,X-x))
        q.b(0,0,.536,length+.003,.026,1.073,'DarkBronze','Curved stair guard')
        q.b(0,.002,1.071,length+.003,.03,.009,'Bronze','Upper lip')
        q.b(0,0,.059,length+.002,.044,.115,'BrushedBronze','Foot channel')
        p=-.067
        q.wire((-length*.5-.005,p,.868),(length*.5+.005,p,.868),.031,'Walnut','Handrail',12)
        q.b(0,p,.837,length+.003,.016,.012,'Cove','Concealed LED')
        if i%5==0:q.b(0,p*.5,.82,.025,.078,.021,'Pewter','Clip')
    f.b(-1.866,.117,.482,1.87,.189,.964,'Chocolate','Guard return')

def portal(f):
    # Vestibule arch against the new lift. The plaster return has a
    # semicircular soffit and a narrow painted staff bead.
    r=1.273;z=1.949;h=3.486
    f.arc(0,z,r,r+.073,-.218,.042,'Lime','Soffit',steps=36)
    f.arc(0,z,r+.036,r+.064,.034,.058,'Chalk','Fine bead',steps=36)
    for j in range(36):
        a=j*pi/36;b=(j+1)*pi/36
        x,y=(r+.071)*cos(a),z+(r+.071)*sin(a)
        X,Y=(r+.071)*cos(b),z+(r+.071)*sin(b)
        f.shape([(x,y),(X,Y),(X,h),(x,h)],-.209,.037,'Greige','Arch surround')
    for s in sides():
        f.b(s*(r+.033),-.088,z/2,.076,.261,z,'Lime','Reveal')
        f.b(s*(r+.051),.039,z/2,.031,.033,z,'Chalk','Bead')
        f.b(s*(r+.12),-.088,h/2,.099,.259,h,'Greige','Outer cheek')
        f.b(s*(r+.061),-.099,.123,.107,.305,.246,'Chalk','Base')

def arrival():
    group('20 • Lift and curved balustrade')
    a,b=26.64,32.423
    end=-5.716
    slab(end,-FLANK,a-.148,a,-.01,3.508,'Greige','Reveal')
    slab(end,-FLANK,b,b+.157,-.01,3.508,'Greige','Reveal')
    slab(end,-FLANK,a,b,3.481,3.586,'Chalk','Ceiling')
    slab(end-.114,end,a,b,-.014,3.505,'Stone','Lift lobby return')
    for s in sides():
        f=Frame(.5*(end-FLANK),b if s>0 else a,a=0 if s>0 else pi)
        courses(f,abs(end)-FLANK,3.481)
    portal(Frame(-FLANK,NORTH,a=pi/2))
    liftwall=Frame(end+.005,NORTH+.228,a=pi/2)
    liftwall.b(1.599,.111,1.741,1.621,.227,3.485,'Fog','Door side')
    liftwall.b(-1.536,.011,1.741,1.426,.112,3.485,'Mushroom','Stair return')
    liftwall.b(0,.109,3.165,1.598,.21,.636,'Greige','Lift bulkhead')
    for z,w in ((.106,.211),(.211,.039),(.244,.028)):
        liftwall.b(1.564,.257,z,1.54,.067,w,'Chalk','Skirting')
    central_lift(liftwall)
    bronze_return(liftwall)
    for y in(NORTH-1.219,NORTH+.837):
        q=Frame(-3.722,y)
        q.post(0,0,3.241,.007,.477,'Steel','Pendant wire')
        q.post(0,0,3.018,.306,.081,'Ivory','Recessed drum',28)
        q.post(0,0,2.973,.292,.023,'Opal','Opal lamp',28)
    # Shallow reveals to each side interlock with the new corridor.
    for s in sides():
        box(-2.005,NORTH+s*2.153,1.738,.279,1.47,3.481,'Greige','Landing infill')

def south():
    group('24 • Refectory lift return')
    # The service lobby occupies the final garden bay. The protected
    # stair and car are not traversable. No change to the pit above.
    entry=50.931
    right=Frame(9.232,entry)
    slab(7.235,11.447,entry,END,.0,HEIGHT,'Lime','Existing lift enclosure')
    right.b(.638,.099,1.511,2.85,.211,3.016,'Bone','Reveal')
    right.b(-1.322,.072,1.477,.965,.178,2.956,'Lime','Side panel')
    service_lift(right.at(.322,.241))
    right.b(-1.164,.181,1.337,1.066,.114,2.653,'Chalk','Egress panel')
    right.b(-1.164,.248,1.073,.892,.071,2.128,'Ivory','Door')
    right.b(-1.164,.28,1.489,.326,.009,.814,'Display','Privacy pane')
    right.trim(-1.164,.292,1.489,.365,.867,.021,.028,'WhiteMetal','Bead')
    right.b(-1.164,.291,.132,.813,.016,.211,'Steel','Kickplate')
    right.b(-.844,.287,1.016,.092,.034,.226,'Steel','Escutcheon')
    right.b(-.91,.346,1.027,.191,.041,.024,'PolishedSteel','Lever')
    right.b(-1.164,.24,2.418,.847,.007,.389,'Glass','Overlight')
    right.trim(-1.164,.257,2.418,.929,.462,.049,.046,'WhiteMetal','Fanlight')
    right.b(0,.119,3.216,3.303,.183,.105,'Ivory','Header')
    for i in range(3):
        for j,z in enumerate((1.55,2.874)):
            if i==2 and j==1:continue
            q=Frame(7.226,51.871+i*.91,a=-pi/2)
            pad(q,0,.002,z,.603,1.256,('Acoustic','Acoustic3')[(i+j)%2])
    right.b(-1.166,.304,2.891,.596,.114,.167,'Green','Sign')
    right.ink('EXIT',-1.171,.364,2.858,.094,'Signal')
    alarm(right,-1.718,.191,1.194)


def surface():
    group('19 • Black limestone borders')
    # Paving at the new lift, interlocking with the light middle field.
    rng=Random(1828)
    slab(-FLANK,FLANK,24.639,ENTRY,-.014,-.011,'Putty','Bed')
    for i in range(7):
        width=2*FLANK/7;x=(i-3)*width;y=24.645
        for j in range(23):
            length=min(.603 if j or i%2 else .374,ENTRY-y)
            if length>.012:
                dark=i in(0,6)or j in(0,1,7,8,9,21,22)
                m=rng.choice(('Basalt','Basalt2','Basalt3','Dark')if dark else ('Crema','Crema2','Crema3','Crema4'))
                box(x,y+.5*length,-.005,width-.002,length-.003,.011,m,'Cut stone')
                y+=length
        if ENTRY-y>.014:box(x,(y+ENTRY)*.5,-.005,width-.002,ENTRY-y-.003,.011,'Basalt','Threshold')
    for side in sides():
        l,r=sorted((side*FLANK,WALLBACK if side>0 else -5.716))
        lo,hi=(26.89,32.17) if side>0 else (26.64,32.423)
        slab(l,r,lo,hi,-.014,-.011,'Putty','Tiles')
        # The pale rectangle within the two dark thresholds is visible
        # in the 2026 photograph. Near and far joints land at y=644/572 px.
        if side>0:
            cuts=[l+(5.178-l)*i/10 for i in range(11)]+[5.492,5.807,6.121,6.424,r]
            count=16
        else:
            cuts=[l+(r-l)*i/8 for i in range(9)]
            count=10
        for i,(start,finish)in enumerate(zip(cuts,cuts[1:])):
            for j in range(count):
                w=finish-start;h=(hi-lo)/count
                dark=side<0 or i in (0,1,8,9,13,14)or j in (0,1,14,15)
                m=rng.choice(('Basalt','Basalt2','Basalt3','Dark')if dark else ('Crema','Crema2','Crema3','Crema4'))
                box((start+finish)*.5,lo+(j+.5)*h,-.005,w-.0027,h-.003,.011,m,'Threshold tiles')
    for y in (25.114,38.347):
        box(0,y,.004,1.66,.079,.009,'Bronze','Threshold')
        for i in range(9):O.post((i-4)*.186,-y,.011,.005,.003,'Gold','Pin',7)
    for s in sides():
        x=s*1.537
        for y,z in ((23.719,-.496),(24.489,-.123),(24.818,-.009)):
            O.post(x,-y,z+.45,.018,.924,'BrushedBronze','Stair rail')
            O.post(x,-y,z+.023,.057,.043,'DarkBronze','Shoe')
        O.run([(x,-23.413,.428),(x,-23.681,.428),(x,-24.653,.954),(x,-24.937,.954)],
              .032,'Walnut','Rail',12)
        O.run([(x,-23.413,.399),(x,-23.681,.399),(x,-24.653,.925),(x,-24.937,.925)],
              .006,'Cove','LED',7)

def doors(f,w,h,opening,first):
    # Open paired leaves. Access guide dimensions refer to clear widths
    # between projecting handles. Both remain wider than the camera rig.
    framed_door(f,w,h)
    framed_door(f.at(0,-.123,a=pi),w,h)
    for s in sides():
        t=(w-opening)*.5
        f.b(s*(w*.5-t*.5+.076),-.062,h*.5,t-.136,.236,h,'Chalk','Lining')
        f.b(s*(w*.5-t*.5+.079),.052,h*.5,t-.149,.05,h,'Ivory','Closure')
        f.b(s*(w*.5-t*.5+.063),-.174,h*.5,t-.151,.043,h,'Ivory','Closure')
    f.b(0,-.031,2.364,w-.006,.106,.061,'Chalk','Lower rail')
    f.b(0,-.03,(h+2.373)/2,w-.024,.007,h-2.382,'Float','Glazed transom')
    f.b(0,-.03,(h+2.374)/2,.041,.105,h-2.38,'Ivory','Bar')
    # Size between the nearest points of the handles, including
    # the 14 mm bar radius and the small over-rotation of each leaf.
    x=(opening*.5+.104*abs(cos(1.611))+.121*abs(sin(1.611))+.014)/(1+.981*abs(cos(1.611)))
    for s in sides():
        # Folded alongside the reveals. The heel is fixed, each leaf is
        # operable in principle and the central passage at floor level is open.
        q=f.at(s*x,-.072,a=s*(-1.611 if first else 1.611)).at(-s*x*.49)
        width=x*.982
        q.b(0,0,1.171,width,.067,2.268,'Ivory','Door blank')
        q.trim(0,.033,1.242,width-.133,1.937,.019,.028,'Chalk','Front panel')
        q.trim(0,-.033,1.242,width-.133,1.937,.019,.028,'Chalk','Reverse panel')
        q.b(0,0,1.587,.211,.081,.754,'Display','Vision panel')
        q.trim(0,0,1.587,.258,.823,.088,.023,'Cloud','Glazing bead')
        q.b(0,0,.137,width-.081,.078,.186,'BrushedBronze','Kickplate')
        for t in sides():
            a=-s*(width*.5-.104)
            q.b(a,.05*t,1.126,.069,.036,.459,'BrushedBronze','Pull plate')
            q.wire((a,.121*t,.944),(a,.121*t,1.311),.014,'DarkBronze','Pull')
            for h0 in (.962,1.296):q.wire((a,.034*t,h0),(a,.121*t,h0),.015,'Bronze','Pull ends')
        for h0 in(.24,1.291,2.206):q.post(s*(width*.5-.011),.031,h0,.013,.134,'Steel','Hinge')
        q.b(0,0,2.29,.416,.113,.091,'Aluminium','Closer')
    q=f.at(0,.031,2.746)
    q.b(0,.039,0,2.037,.058,.246,'Label','Room name')
    q.ink('Jeremy Bentham Room',0,.072,-.038,.122,'Letter',tracking=.014,limit=1.903)
    if not first:
        p=f.at(0,-.169,2.873,a=pi)
        p.b(0,.013,0,.479,.062,.174,'Green','Exit sign')
        p.ink('EXIT',.031,.047,-.029,.087,'Signal')
        p.b(-.14,.048,0,.081,.004,.019,'Frost','Arrow')
        p.flat([(-.189,0),(-.147,-.044),(-.147,.044)],.051,'Frost')

def service(f):
    f.b(0,.041,1.204,1.32,.08,2.407,'Ivory','Service door')
    framed_door(f.at(0,.012),1.249,2.373,'Ivory')
    f.trim(0,.094,1.169,1.006,1.923,.023,.022,'Chalk','Recessed service panel')
    f.b(.46,.112,1.031,.067,.021,.163,'Steel','Pull plate')
    f.b(.414,.163,1.034,.155,.027,.027,'Pewter','Lever')
    f.b(.479,.134,1.034,.031,.064,.028,'Pewter','Rose')
    f.b(0,.087,.121,1.152,.017,.193,'BrushedBronze','Scuff plate')
    f.b(0,.093,1.71,.27,.014,.122,'Label','Service')
    f.ink('Staff',0,.102,1.691,.05,'Paper')

def corridor():
    group('21 • From the Octagon')
    # Wall at the landing of the three inherited steps.
    for s in sides():
        x,X=sorted((.875*s,11.56*s))
        slab(x,X,25.141,25.291,-.018,3.792,'Lime','Entrance return')
        for y0,y1 in ((25.281,28.094),(30.963,38.397)):
            x,X=sorted((FLANK*s,(FLANK+.163)*s))
            slab(x,X,y0,y1,-.019,3.545,'Greige' if s<0 else'Mushroom','Lobby side')
            face=Frame(s*FLANK,.5*(y0+y1),a=-s*pi/2)
            courses(face,y1-y0,3.485)
        p=Frame(FLANK*s,34.236,a=-s*pi/2)
        service(p)
        for y in(27.98,31.211,33.343,35.148,37.948):
            q=Frame(FLANK*s,y,a=-s*pi/2)
            q.b(0,.037,1.724,.13,.063,3.426,'Mushroom','Pier')
            q.b(0,.067,.11,.164,.078,.216,'Chalk','Block')
            q.b(0,.072,3.313,.151,.077,.098,'Ivory','Stop')
    slab(-.877,.877,25.141,25.291,2.608,3.814,'Chalk','Doorhead')
    slab(-2.174,2.174,25.144,38.486,3.485,3.606,'Ceiling','Ceiling')
    # Display entrance. The rear opening (y=38.465) shares the hall lining.
    q=Frame(FLANK,NORTH,a=-pi/2)
    framed_door(q,2.71,3.123)
    q.b(0,-.047,3.318,2.916,.207,.383,'Mushroom','Head return')
    framed_door(q.at(0,-.177,a=pi),2.712,3.123)
    for s in sides():q.b(s*1.394,-.074,1.565,.081,.206,3.136,'Chalk','Portal lining')
    doors(Frame(0,25.141),1.749,2.608,1.22,True)
    doors(Frame(0,ENTRY-.116),1.744,2.586,1.36,False)
    f=Frame(-1.189,25.135)
    f.b(0,0,1.406,.35,.026,.415,'Label','Directory')
    f.ink('Wilkins',-.117,.017,1.521,.052,'Paper',align=-1)
    f.ink('G',.123,.017,1.519,.068,'Paper',align=1)
    f.lines(-.014,.016,1.379,.228,.178,7,'Letter')
    alarm(Frame(1.241,25.141),0,0,1.271)
    # Continuous warm-white light grazing the new taupe walls.
    for s in sides():
        box(s*1.724,31.862,3.404,.105,12.766,.042,'Chalk','Cove')
        box(s*1.742,31.862,3.427,.051,12.764,.012,'Cove','LED strip')
    for i in range(5):
        p=Frame(0,26.599+i*2.514)
        p.post(0,0,3.475,.219,.039,'WhiteMetal','Drum',24)
        p.post(0,0,3.452,.201,.028,'Milk','Lens',24)
    for s in sides():
        for i,y in enumerate((26.643,32.127,36.512)):
            q=Frame(s*FLANK,y,a=-s*pi/2)
            if i in (0,2):
                cabinet(q.at(0,.421),(3+i if s>0 else 4+i))
            elif i==1 and s>0:
                q.b(0,.031,1.578,.551,.069,.786,'Label','Case caption')
                q.ink('Whistler',-.219,.069,1.777,.089,'Paper',align=-1)
                q.lines(.002,.068,1.547,.426,.265,11,'Paper')
                q.b(0,.068,1.248,.545,.004,.106,'Letter','Footer')
                q.ink('UCL',.221,.071,1.226,.057,'Violet',align=1)
            else:
                q.b(0,.027,1.649,.717,.042,1.117,'DarkBronze','Frame')
                q.b(0,.056,1.649,.691,.023,1.092,'Paper','Mount')
                poster(q.at(.0,.073,1.649),(i+s+2)%4)
                q.b(0,.103,1.649,.701,.005,1.093,'Float','Protective glass')

def build():
    surface()
    corridor()
    arrival()
    display()
    south()

