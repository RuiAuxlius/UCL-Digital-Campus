"""Two cloisters from the bicentenary photographs, with high arched windows
opening on to the actual gardens. The double doors and gallery approaches share
one datum with the original north and south entrance steps.
"""
from gallery_common import *
from gallery_timeline import portico,folio,pottery
from gallery_cast import face,cord
ZONE='62 Wilkins / 08 Cloisters / '
KATZ='10 Central Campus / Bernard Katz Building'
SOUTH='03 Wilkins / South Junction'
NORTH='03 Wilkins / North Cloister'
SC='03 Wilkins / South Cloister'
A='glLatex'
TILE=G+.009
def bay(s,i):
    pitch=(38.85 if s<0 else 39.85)/11.
    return s*(12+(i+.5)*pitch)
def install(w):
    # Remove late exhibition walls and the previous Garden Room approximation.
    # Keep the north link's exact published landing so north.connect_wilkins can
    # perforate it in the same way as earlier releases.
    for k in(SOUTH,SC):
        cap.excavate(k,(47.155,6.958,G-.108,56.909,27.998,5.186))
    cap.excavate(KATZ,(47.17,27.387,.553,56.801,44.522,4.086))
    for side,pre,ey in ((-1,NORTH,22.76),(1,SC,23.431)):
        for i in range(1,10):
            if side>0 and i==5:continue
            x=bay(side,i)
            cap.excavate(pre,(x-.933,ey-.13,.982,x+.933,ey+.396,4.121))
    def omit(group,name,mat,center,size):
        x,y,z=center
        if group in(SC,NORTH) and name=='Arched glazing'and y>22.68 and z<4.2:
            return any(abs(x-bay(1 if x>0 else -1,i))<.054 for i in range(1,10))
        return False
    cap.OMIT.append(omit)
    import gallery_prints as prints, gallery_garden as garden, gallery_bentham as jbr
    prints.install()
    drop=('Return of stone lining','Display terminal','Belgian blue inlay','Transverse band','Stone joint','Garden approach','South terminal','Cased opening head')
    slab=w.slab
    def floor(n,*a,**kw):
        if n in drop:return
        return slab(n,*a,**kw)
    w.slab=floor
    # The superseded G08 end panel is now a walkable corridor and two doorways.
    for label in ('panel','sign','downlights','lighting'):
        def sub(*a,_name=label,_fn=getattr(w,label),**kw):
            if _name in ('panel','sign') and abs(a[0].x-49.377)<.02 and abs(a[0].y-14.927)<.022:return
            if _name=='downlights'and a[0]==49.697:return
            if _name=='lighting'and a[0]=='Garden lobby':return
            return _fn(*a,**kw)
        setattr(w,label,sub)
    w.cloisters=cloisters
    w.garden_room=garden.room
    w.jbr=jbr.room
def adapt():
    import gallery_garden as garden,gallery_bentham as jbr
    def rep(k,pts):cap.ROUTES[k]=[[x,y,h+1.62]for x,y,h in pts]
    for s,n in ((-1,'North'),(1,'South')):
        name='Wilkins · '+n+' Cloisters to Octagon'
        q=cap.ROUTES[name]
        y=18.607 if s<0 else 18.997
        p=[(x,b,z-1.62)for x,b,z in q[:6]]
        p.extend([(s*(49.06 if s<0 else 50.043),14.583,G),(s*48.954,15.678,G),(s*48.751,16.78,G),(s*48.146,17.522,G),(s*47.199,17.361,G),(s*46.001,17.611,G),(s*42.061,y,G),(s*25.861,y,G),(s*18.472,y,G),(s*16.276,y-.416,G),(s*14.812,16.534,G),(s*14.047,16.037,G),(s*13.27,15.987,G),(s*12.511,15.934,G),(s*11.393,15.59,G),(s*7.727,15.583,G),(s*3.437,15.581,G),(0,15.581,G)])
        rep(name,p)
    cap.CAMERAS[47].update(eye=(-45.814,18.669,G+1.624),target=(-17.154,18.319,G+2.074),lens=22.736)
    cap.CAMERAS[49].update(eye=(44.773,19.661,G+1.576),target=(15.282,18.629,G+2.073),lens=22.821)
    garden.adapt()
    jbr.adapt()
def fitting():
    with g.prototype('Cloisters • oak fan'):
        # Individual tapering oak fins and slim tie rods inside two trim rings.
        for rr in(.469,.624,1.174,1.505):ring(O,0,0,.047,rr,.013,'glGrey',40)
        for j in range(36):
            f=O.at(a=j*tau/36)
            f.shape('Fin',[(.418,-.062),(1.616,-.091),(1.627,.098),(.446,.081)],-.026,.026,'glWax' if j%3 else 'glWarmTimber',.004)
            f.b('Clip',1.292,0,.142,.087,.076,.053,'glGrey')
            if not j%6:f.col('Hanger',1.119,0,.295,.011,.431,'glGrey',6)
        O.col('Centre',0,0,.026,.446,.088,'glCove',40)
        O.col('Diffuser',0,0,-.022,.419,.021,'glStrip',40)
    with g.prototype('Cloisters • bench'):
        for s in(-1,1):
            O.b('Plinth foot',1.024*s,.008,.198,.186,.628,.397,'glInk',.005)
            O.b('Runner',.198*s,.0,.377,2.193,.072,.06,'glGrey')
        O.b('Apron',0,.0,.384,2.604,.681,.123,'glWalnut',.006)
        for j in range(-1,2):
            O.b('Seat cushion',.853*j,-.04,.475,.837,.584,.137,'glTan',.032)
            O.b('Back cushion',.853*j,.234,.667,.837,.143,.436,'glTan',.034)
            O.b('Piping',.853*j,-.333,.457,.793,.017,.012,'glStone',.003)
        O.b('Back',0,.322,.62,2.599,.071,.462,'glWalnut',.011)
def fan(q,r,sp,h,m,glass=True):
    # Semi-elliptical fanlight and two concentric glazing bows.
    a=[(r*cos(j*pi/24),sp+h*sin(j*pi/24))for j in range(25)]
    if glass:q.shape('Fanlight',a,.0,.019,'clearPane')
    for k in (.55,1.):
        q.path('Fan rib',[(x*k,-.026,sp+(z-sp)*k)for x,z in a],.018 if k<1 else .041,m,6)
    for j in range(1,8):q.rod('Spoke',(0,-.034,sp),(r*cos(j*pi/8),-.034,sp+h*sin(j*pi/8)),.016,m,6)
    q.b('Spring bar',0,-.041,sp,2*r+.026,.063,.079,m)
def entrance(q,w,h,title='',m='glReaders',door=True,half=False):
    frame(q,0,0,.5*h,w+.18,.217,h+.093,.096,m,.005,bottom=False)
    if title:board(q,0,-.12,h+.254,2.135,.229,title,.113,'glBlue')
    for s in(-1,1):
        p=q.at(s*(w/2-.066),-.018,-s*(T if door else 0))
        x=-s*w*.242
        k=w*.481
        for a,b in ((.049,.091),(.309,.445),(h-.093,.184)):
            p.b('Rail',x,0,a,k,.084,b,m,.008)
        for j in(-1,1):p.b('Stile',x+j*(k/2-.056),0,h*.5,.104,.079,h-.095,m,.007)
        if half:
            p.b('Leaf',x,.0,h*.592,k-.119,.058,h-.638,m,.007)
            screen(p,x-s*.114,-.043,h*.618,.154,h*.562,1,2,J,'glass',.018)
        else:
            screen(p,x,.0,.5*h+.168,k-.177,h-.633,2,3,m,'clearPane',.024)
        for v in(-1,1):
            p.rod('Handle',(x-s*(k/2-.123),v*.123,.944),(x-s*(k/2-.123),v*.123,1.363),.018,'glGilt',8)
            for z in (.964,1.349):p.rod('Fixing',(x-s*(k/2-.123),v*.047,z),(x-s*(k/2-.123),v*.129,z),.013,'glGilt',6)
            p.b('Kick plate',x,v*.052,.089,k-.048,.022,.159,J)
def marble(f,s):
    g.group(ZONE+f'{s:+} • Portland and dark bands')
    xs=[13.544,14.101]+[14.113+7.184*i for i in range(1,5)]+[46.743,47.225]
    yy=22.743 if s<0 else 23.408
    rng=Random(1958+s)
    for i,(a,b) in enumerate(zip(xs,xs[1:])):
        n=max(1,round((b-a)/.614))
        y0=14.723
        dy=(yy-y0)/11
        w=(b-a)/n
        for j in range(n):
            x=s*(a+w*(j+.5))
            band=j==0 or i in(0,6)
            for k in range(11):
                t=band or k in(0,10)
                f.b('Marble tile',x,y0+dy*(k+.5),.006,w-.004,dy-.004,.006,'glSlate' if t else rng.choices(('glTerrazzo','glCeramic'),(14,4))[0])
def lightwell(q,i):
    # The interior lights sit in a genuine opening in the old 008 brickwork.
    old.arch(angle(q),.93,3.16,.991,.126,'glRelief',.18,.106,24,'clearPane',.932)
    for s in(-1,1):
        x=s*.941
        q.b('Rebate',x,-.088,1.41,.118,.254,2.226,'glCove')
        p=q.at(s*1.623,-.148)
        p.b('Pier',0,0,2.126,.332,.344,4.236,'glCove')
        p.b('Dado',0,-.053,.279,.41,.403,.538,'glBone')
        roll(p,0,-.06,3.901,.376,.401,3,'glCove')
    for x in(-.452,0,.452):q.b('Glazing bar',x,-.069,1.372,.046,.067,2.145,'glLatex')
    for z in(.298,1.493,2.456):q.b('Rail',0,-.078,z,1.836,.049,.063,'glLatex')
    q.b('Stone sill',0,-.128,.288,2.287,.473,.113,'glCove',.013)
    fan(q,.935,2.456,.933,'glLatex',False)
    for s in(-1,1):
        pts=[(.946*s,3.423),(.0,3.423)]+[(s*.944*sin(j*T/13),2.459+.937*cos(j*T/13))for j in range(14)]
        q.shape('Spandrel',pts,-.072,.297,'glCove')
    if i%2:q.ins('Cloisters • bench',0,-.574,.012)
    q.light('Cloisters | diffuse window',0,-.394,2.046,117.,1.813,2.655,(0,-5.448,.891),(.79,.878,1.))
def scholar(f,s):
    f.b('Base',0,0,.067,1.107,.911,.134,'glSlate')
    f.b('Plinth',0,0,.306,.941,.867,.37,'glRelief',.008)
    f.b('Shaft',0,0,.886,.773,.721,.836,'glBone')
    f.b('Capital',0,0,1.353,.826,.741,.124,'glRelief',.009)
    placard(f,0,-.367,.962,.456,.196,'glBone','glGrey','UCL',.033)
    p=f.at(0,0,.226*s,1.412)
    # Seated portrait after the figures between the two fanlights.
    m='glScholar'
    p.b('Seat',0,.083,.363,.536,.469,.641,m,.062)
    for j in(-1,1):
        cord(p,[(j*.108,-.394,.021,.041),(j*.148,-.349,.216,.105),(j*.163,-.273,.603,.121),(j*.119,.022,.58,.116)],m,12)
        p.ball('Foot',j*.114,-.437,.055,(.096,.156,.066),m,10,6)
        p.b('Armchair',j*.288,.092,.614,.078,.513,.397,m,.017)
        cord(p,[(j*.166,.113,1.128,.096),(j*.281,.051,.923,.102),(j*.274,-.107,.853,.095),(j*.099,-.275,.822,.041)],m,11)
        p.ball('Hand',j*.078,-.247,.827,(.07,.104,.041),m)
    cord(p,[(0,.091,.435,.234,.221),(0,.019,.827,.196,.173),(0,.107,1.089,.268,.142),(0,.107,1.142,.226,.153),(0,.113,1.251,.082,.073)],m,13)
    face(p.at(.023,.062,.118*s,1.343),.796,m)
    for i in range(14):
        x=.04*(i-6.5)
        cord(p,[(x,-.174,.763,.023),(x,-.377,.607,.037),(1.093*x+.009,-.419,.526,.041),(1.18*x+.008*sin(i),-.44,.124+.061*cos(i*1.391),.036)],m,6)
    p.b('Book',0,-.247,.756,.394,.296,.073,'glBone',.008)
    p.b('Pages',0,-.276,.776,.364,.272,.061,m,.008)
    f.light('Cloisters | marble portrait',0,-1.022,3.384,12.,1.193,1.443,(0,0,2.181))
def portal(s):
    g.group(ZONE+('North'if s<0 else 'South')+' • glazed doors and figure')
    # Looking along each gallery toward the central Octagon.
    q=Room(s*13.17,18.247,s*T,G)
    for k in(-1,1):
        p=q.at(k*2.224)
        isopen=k==-s
        old.arch(angle(p),1.317,G+2.686,G,.136,'glCove',.198,.113,24,rise=1.301)
        fan(p,1.318,2.689,1.304,'glReaders')
        p.b('Header',0,-.023,2.286,2.597,.079,.142,'glWax')
        screen(p,0,0,2.475,2.593,.361,6,1,'glWax','clearPane',.037)
        entrance(p,1.791,2.27,'','glWax',isopen)
        for side in(-1,1):
            screen(p,1.119*side,-.026,1.113,.387,2.229,1,4,'glWax','clearPane',.027)
        if not isopen:
            p.ins('Cloisters • bench',0,-.513,.015)
            p.b('Backing',0,.396,2.023,2.794,.138,4.276,'glLatex')
        for side in (-1,1):
            pts=[(side*1.32,4.32),(.0,4.32)]+[(side*1.32*sin(i*T/17),2.684+1.3*cos(i*T/17))for i in range(18)]
            p.shape('Spandrel',pts,-.143,.092,'glCove')
    q.b('Arch reveal',s*3.726,-.146,2.144,.397,.166,4.336,'glCove')
    q.b('Central pier',0,.082,2.151,1.839,.242,4.337,'glCove')
    for i in(-1,1):q.b('Reveal',i*3.997,.091,2.148,.929,.242,4.335,'glCove')
    scholar(q.at(0,-.521),s)
    O.light('Cloisters | vestibule',s*9.462,15.746,4.747,74.,2.848,3.873)
def ceiling(s,y):
    g.group(ZONE+('North'if s<0 else 'South')+' • coffers and pendants')
    for i in range(5):
        x=s*(16.598+i*6.637)
        p=Room(x,y,z=G)
        p.ins('Cloisters • oak fan',0,0,3.887)
        for j in(-1,1):
            p.b('Cross beam',j*3.281,0,4.103,.224,7.841,.402,'glCove')
            p.b('String',j*3.222,.0,3.911,.334,7.819,.099,'glLatex',.009)
            q=p.at(0,j*2.559)
            q.b('Track',0,0,4.224,6.358,.051,.049,'glGalvanized')
            q.b('LED',0,0,4.194,3.792,.059,.023,'glStrip')
            for k in(-1,1):
                q.rod('Spot',(k*2.119,0,4.224),(k*2.119,.082*j,4.071),.044,'glInk',8)
                q.rod('Lens',(k*2.119,.082*j,4.071),(k*2.119,.089*j,4.058),.033,'glLED',8)
        p.light('Cloisters | fan wash',0,0,3.636,83.,4.733,3.31)
        p.light('Cloisters | exhibition',0,-1.711,3.676,41.,4.812,.447,(0,-3.153,1.449))
def cloisters():
    import gallery_exhibition as ex
    fitting()
    g.group(old.P+'10 Cloisters / North Cloisters')
    old.slab('Entry passage',-50.588,-50.493,6.97,22.776,G,5.024,'wallIvory')
    for s in(-1,1):
        north=s<0
        g.group(ZONE+('North'if north else 'South')+' • openings')
        f=Room(z=G)
        yy=22.743 if north else 23.408
        for i in range(1,10):
            if not north and i==5:continue
            lightwell(Room(bay(s,i),yy,0,G),i)
        if not north:
            p=Room(31.34,23.547,z=G)
            board(p,0,-.161,3.151,2.616,.246,'Japanese Garden',.153,'glWalnut')
            p.light('Cloisters | garden door',0,-1.016,2.939,47.,2.137,1.919)
        marble(f,s)
        y=18.671 if north else 18.987
        ceiling(s,y);portal(s)
        ex.suite(s)
    g.group(ZONE+'North hall')
    O.light('North | entry',-48.638,11.557,4.683,81.,2.356,5.137)
    O.light('North | window',-48.119,19.175,4.61,72.,2.981,4.961)
    strip(O,-48.73,11.523,4.96,.187,2.781,'glStrip')
    w=Room(-50.384,10.926,T,G)
    notice(w,'What’s on at UCL',2.746,6,'glUCL')
    board(w,0,-.069,2.718,2.667,.376,'North Cloisters   >',.185,'glBlue')
    f=Room(-48.531,22.167,0,G)
    old.glazing(angle(f),2.363,G+.362,3.446,1.089,'glCove',True)
    f.ins('Cloisters • bench',0,-.573,.015)
    for s in(-1,1):
        w=Room(9.326*s,14.782,pi,G)
        if s>0:
            w.b('Lining',0,.639,2.186,5.114,.185,4.369,'glCove')
            notice(w.at(0,.493),'UCL Museums & Collections',2.986,3,'glUCL')
            w.b('Dado',0,.485,.265,4.976,.153,.526,'glBone')
            w.b('Return',0,-3.344,2.146,4.798,.191,4.301,'glCove')
            w.b('Dado',0,-3.224,.277,4.811,.128,.561,'glBone')
            board(w.at(0,-3.178,pi),0,-.059,2.418,3.566,.291,'South Cloisters   /   Japanese Garden',.139,'glBlue')
            O.light('Cloisters | south approach',9.306,15.617,4.677,112.,3.84,2.943)
def extension():
    import gallery_prints
    gallery_prints.south()
def views():
    import gallery_exhibition as e,gallery_garden as garden,gallery_bentham as jbr,gallery_prints as prints
    for s,key in ((-1,'North'),(1,'South')):
        y=18.607 if s<0 else 18.997
        path('Wilkins • '+key+' Cloister exhibition',[(s*x,Y,G)for x,Y in ((47.573,17.451),(46.448,17.544),(41.356,y),(34.368,17.672),(30.409,17.533),(25.797,y),(20.042,y),(17.293,18.47),(16.037,18.272))])
    O.cam(703,'North Cloister • towards Wilkins Terrace',(-15.262,17.429,2.281),(-43.782,19.046,2.614),23.119)
    O.cam(704,'North Cloister • fanlights and marble',(-18.481,18.217,2.217),(-13.372,18.212,2.372),21.289)
    O.cam(705,'South Cloister • Japanese Garden', (16.472,18.715,2.297),(42.404,20.487,2.684),23.318)
    O.cam(706,'South Cloister • oak fins',(24.69,16.932,2.332),(20.881,19.093,4.371),19.446)
    e.views();garden.views();jbr.views();prints.views()
