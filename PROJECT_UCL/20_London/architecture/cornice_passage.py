"""Two additional ways into the cloisters. These are built only when the new
gallery suite is active. The yard and gallery have different model elevations.
The ramps adjust the interior levels, retaining a shallow exterior threshold.
See research/cornice.md for where this departs from the published site data.
"""
from cornice import *
from math import atan2
PENDING=set()
LINKED=set()
TILES=14.723
BACK=14.744
FOYER=.241
DECK=.704
R1=8.367
R2=14.147
CLEAR=.97
RANGE=1.113
OAK='wcWood';POLISH='wcPolish';FOLD='wcZinc'
FIRST=ARC+'Front lights held open'
SECOND=ARC+'Automatic oak doors'
def install():
    import gallery_exhibition as ex,wilkins_inside as old
    suite=ex.suite
    floor=old.slab
    def cut_floor(name,x,X,y,Y,z,Z,*a,**kw):
        if not RUNS or name not in ('North Cloisters floor','South Cloisters floor'):
            return floor(name,x,X,y,Y,z,Z,*a,**kw)
        s=-1 if name.startswith('North')else 1
        q=RUNS[s]
        xc=q.bays[5]
        # Local slot in the old slab. No points, gallery furniture, lobby
        # floors outside it or other door thresholds are modified.
        a0=xc-1.063;b0=xc+1.063
        for x1,x2,y1 in ((x,a0,y),(b0,X,y),(a0,b0,R2)):
            floor(name,x1,x2,y1,Y,z,Z,*a,**kw)
        PENDING.add(s)
    old.slab=cut_floor
    def link(s):
        if s not in PENDING:return suite(s)
        box,poster=g.box,ex.poster
        name=ex.ZONE+('North' if s<0 else 'South')+' • exhibition'
        tags=set()
        def wall(n,*args,**kw):
            if g.GROUP==name and n=='Link':
                tags.add('wall')
                return
            return box(n,*args,**kw)
        def short(f,k,w,title):
            if g.GROUP==name and abs(f.x-s*30.692)<.034 and abs(w-4.379)<.005:
                tags.add('board')
                return
            return poster(f,k,w,title)
        try:
            g.box=wall;ex.poster=short
            suite(s)
        finally:
            g.box=box;ex.poster=poster
        if tags!={'wall','board'}:raise ValueError('Unrecognised gallery assembly, Wilkins')
        LINKED.add(s)
    ex.suite=link
def level(y):
    if y<3.569:return .019
    if y<6.395:return .019+(FOYER-.019)*(y-3.569)/(6.395-3.569)
    if y<R1:return FOYER
    return FOYER+(DECK-FOYER)*min(1.,(y-R1)/(R2-R1))
def leaf(f,second):
    from cornice_door import sheet
    w=.706 if second else .699
    h=2.442 if second else 2.718
    a=w/2
    m=OAK if second else 'wcPolish'
    for k in (-1,1):
        f.b(k*(a-.046),0,h*.5,.095,.068,h,m,'Stile',.003)
        f.b(k*(a-.093),.021,h*.5,.011,.039,h,'wcWorn','Moulding')
    for z,v in ((.137,.274),(.767,.14),(h-.102,.204)):
        f.b(0,0,z,w-.156,.067,v,m,'Rail',.003)
    f.b(0,0,.478,w-.176,.031,.454,POLISH,'Oak panel',.004)
    f.b(0,0,.479,w-.246,.054,.366,OAK,'Raised field',.008)
    sheet(f,-a+.088,a-.088,.833,h-.195,.003,'wcGlass2')
    n=4 if second else 5
    for i in range(1,n):
        f.b(0,0,.826+(h-1.022)*i/n,w-.147,.057,.022,m,'Horizontal light')
    f.b(0,0,h*.5+.304,.023,.047,h-1.022,m,'Glazing bar')
    if second:
        f.b(0,0,h-.047,w,.097,.082,METAL,'Automatic arm')
        f.b(0,.023,1.021,.214,.025,.153,'wcLinen','Information',.003)
        f.rod((0,.03,1.034),(0,.042,1.034),.038,'wcBlue',12)
        for j in range(3):
            f.b(0,.046,.979-j*.01,.163-j*.031,.006,.006,INK,'Instructions')
    for k in(-1,1):
        tube(f,[(.232,.031*k,.979),(.232,.086*k,1.013),
                (.232,.086*k,1.338),(.232,.031*k,1.373)],.014,'wcGold',6,'D handle')
        f.b(0,.035*k,.105,w-.113,.011,.137,'wcSteel','Kick plate')
def prepare():
    if not LINKED:return
    with g.prototype(FIRST):leaf(ORIGIN,False)
    with g.prototype(SECOND):leaf(ORIGIN,True)
def rise(f,y,z,h,depth,mat):
    z0=level(y);z1=level(y+h)
    mould(f,-1.042,1.042,[(-y,z0+z),(-y-h,z1+z),(-y-h,z1+z-depth),(-y,z0+z-depth)],mat,'Walkway')
def inner_leaf(f):
    from cornice_door import sheet
    for s in (-1,1):
        # Front manual doors pinned to the reveal. The inner automatic
        # leaves open towards the court. Clear reveals ~1.36 and ~1.32 m.
        g.instance(FIRST,f.p(.717*s,-.528,FOYER+.027),-s*pi/2)
        g.instance(SECOND,f.p(.696*s,-1.381,FOYER+.028),s*pi/2)
        p=f.offset(s*.751,-1.746)
        p.b(0,.011,1.961,.116,.13,3.897,OAK,'Post')
        p.b(0,.064,1.366,.064,.029,2.43,'wcWorn','Facing')
        # Both sides of the automatic line have a 900 mm control.
        for face in (-1,1):
            z=FOYER+.90
            d=.085 if face>0 else -.066
            p.b(0,d,z,.114,.03,.214,'wcSteel','Push pad')
            p.rod((0,d,z),(0,d+face*.033,z),.049,'wcBlue',16)
    for z,h in ((2.728,.087),(2.833,.137),(3.84,.124)):
        f.b(0,-1.746,z,1.56,.15,h,OAK,'Inside transom')
    sheet(f,-.703,.703,2.891,3.79,-1.746)
    for x in (-.346,0,.346):
        f.b(x,-1.746,3.327,.032,.058,.961,OAK,'Fanlight')
    f.b(0,-1.673,2.808,1.496,.122,.133,METAL,'Header')
    f.b(0,-1.594,2.731,.228,.097,.064,'wcSteel','Sensor')
    block(f,-.789,.789,3.857,4.118,-1.892,-1.716,TRIM,'Soffit')
def strip(f,x,t,z,h,w=.051):
    f.b(x,t,z,.057,h,.057,'wcIron','Track')
    f.b(x,t,z-.018,w,h-.021,.038,'glStrip','Fitting')
def bridge(f,s):
    # Centre of the thresholds in the 2026 completion photographs 014+031.
    # Shallow Yorkstone landing bridges a grated area. No step is required.
    ht=FOYER
    width=2.956
    a=Y-6.395;b=Y-3.569
    def incline(t): return level(Y-t)
    for j in range(5):
        u=a+(b-a)*j/5;v=a+(b-a)*(j+1)/5
        for k in (-1,0,1):
            x=k*width/3
            # Two millimetre joints with a single continuous backing.
            t0=u+.001;t1=v-.001
            mould(f,x-width/6+.001,x+width/6-.001,[(t0,incline(t0)),(t1,incline(t1)),
                  (t1,incline(t1)-.054),(t0,incline(t0)-.054)],
                  ('wcShell',STONE,TRIM)[(k+j)%3],'Bridge flags',.001)
    mould(f,-width/2,width/2,[(a,ht-.025),(b,.003),(b,-.069),(a,-.027)],BODY,'Bridge')
    for k in (-1,1):
        x=k*(width*.5-.061)
        ts=(.026,.621,1.318,1.936)
        for t in ts:
            z=incline(t)
            f.b(x,t,z+.537,.033,.051,1.084,METAL,'Balustrade',.002)
            f.b(x,t,z+.087,.041,.063,.168,'wcSteel','Shoe')
            f.b(x,t,z+.011,.096,.116,.046,'wcZinc','Base',.003)
            for i in (-1,1):f.rod((x,t+.043*i,z+.03),(x,t+.043*i,z+.051),.011,METAL,6)
        for z,h,d in ((.122,.074,.04),(1.07,.041,.038)):
            mould(f,x-d*.5,x+d*.5,[(t,incline(t)+z+delta)for t,delta in
                       ((.002,-h/2),(1.969,-h/2),(1.969,h/2),(.002,h/2))],METAL,'Rail')
        xx=x-k*.136
        tube(f,[(xx,.128,ht+.741),(xx,.128,ht+.869),(xx,.197,ht+.909),
                (xx,1.992,incline(1.992)+.924),(xx,2.048,incline(2.048)+.892),
                (xx,2.048,incline(2.048)+.703)],.018,METAL,8,'Return')
        for t in (.251,1.121,1.944):
            z=incline(t)+.905
            tube(f,[(xx,t,z),(xx,t,z-.075),(x,t,z-.075)],.011,METAL,6,'Bracket')
            f.rod((x,t,z-.075),(x,t,z+.173),.012,METAL,6)
    block(f,-1.462,1.462,.009,FOYER,-.061,.204,STONE,'Threshold')
    block(f,-.708,.708,FOYER-.008,FOYER+.011,-.311,.089,'wcIron','Metal sill')
def exhibition(q):
    from cornice_door import word,sheet
    s=q.s;xc=q.bays[5]
    f=Face(xc,0)
    # The centre wall is divided around the new opening. The original
    # exhibition panel now occupies the wider of the two returns.
    jamb=.94;z0=DECK
    for k in (-1,1):
        edge=28.273 if k==-s else 33.135
        block(f,k*jamb,s*edge-xc,z0,5.013,-14.868,-14.62,'glCove','Cloister return')
        block(f,k*.866,k*1.014,z0,3.966,-14.897,-14.58,'glReaders','Reveal')
        f.b(k*.924,-14.89,2.212,.131,.072,3.001,'glAsh','Oak jamb',.006)
        f.b(k*.924,-14.897,.814,.163,.109,.227,'glGalvanized','Shoe')
    block(f,-jamb,jamb,3.868,5.013,-14.868,-14.62,'glCove','Upper return')
    f.b(0,-14.767,3.277,1.844,.172,.132,'glWalnut','Transom')
    sheet(f,-.88,.88,3.342,3.844,-14.72,'wcGlass2')
    for j in (-.67,-.23,.23,.67):f.b(j,-14.723,3.599,.031,.093,.563,'glReaders','Bar')
    p=Face(xc,14.929,pi)
    p.b(0,.033,4.192,1.93,.113,.269,'glBlue','Wayfinding',.008)
    word(p,0,.094,4.186,'Main Quad     /     Gower Street',.097,'glLatex')
    f.b(0,-14.58,3.526,1.686,.076,.231,'glBlue','Wayfinding',.005)
    word(f,0,-14.537,3.521,('North Cloister' if s<0 else 'South Cloister'),.104,'glLatex')
    # Two Centuries Here. Re-hang part of the old board clear of the arch.
    r=Face(s*29.351,14.934,pi)
    r.b(0,.022,2.88,1.643,.19,2.49,'glCoffin','Poster')
    r.b(0,.119,2.88,1.584,.03,2.417,'glBole','Two centuries')
    for z,h,w,t,m in ((3.76,.153,.0,'UCL   200','glPaper'),(3.341,.103,.031,'Two Centuries Here','wcType'),
                      (2.566,.119,0,'1826   /   2026','glBone'),(2.338,.077,0,'Wilkins Building','glPaper')):
        word(r,w,.158,z,t,h,m)
    for j in range(6):r.b(-.043,.147,2.15-.039*j,1.124-.097*j,.012,.013,'glBone','Print')
    for n in range(9):
        x=.188*(n-4)
        r.b(x*.82,.147,2.918+.117*sin(x*12.7),.106,.011,.157,'wcType','Display')
    for k in (-1,1):
        p=f.offset(k*.953,-14.563)
        p.b(0,.093,1.497,.127,.076,.19,'glAsh','Push plate')
        p.rod((0,.112,1.497),(0,.148,1.497),.029,'wcGold',10)
def passage(q):
    from cornice_door import word
    s=q.s;x=q.bays[5]
    q.group('23 · Passage to the Cloisters')
    f=Face(x,0);n=q.front(x)
    g.instance(PORTAL,n.p(0,0,0))
    bridge(n,s)
    inner_leaf(n)
    block(n,-.967,.967,4.004,4.151,-1.873,-.14,'glCove','Porch ceiling')
    block(n,-.899,.899,.021,FOYER,-(R1-Y),.032,'wcSlate','Entry mat')
    for k in (-1,1):
        # Allow the brass pulls to clear the wall behind both open leaves.
        block(n,k*.826,k*.997,.013,4.052,-1.949,-.157,'glBone','Lobby reveal')
        n.b(.815*k,-.94,2.134,.029,.832,1.115,'wcBoard','Notice')
        for j in range(4):n.b(.793*k,-.943,2.501-j*.083,.019,.511,.029,'wcType','Text')
    n.b(0,-1.011,3.996,.543,.115,.038,'glStrip','Light')
    api.area('Wilkins | threshold',n.p(.0,-.993,3.956),39.,.821,.363)
    g.group(q.root+' / 24 · Inclined hall')
    rise(f,R1-.006,0.,R2-R1+.006,.12,'glCove')
    for i in range(10):
        y=R1+i*(R2-R1)/10
        rise(f,y+.002,.005,(R2-R1)/10-.004,.017,'glTerrazzo' if i not in (0,9)else 'glSlate')
    # Bypass opening at y14.744. Given the fixed campus wall and floor
    # origins, the lost portion of the exterior rise is taken up inside.
    for k in (-1,1):
        x0=k*(CLEAR+.079)
        block(f,x0-.079,x0+.079,.013,5.034,-14.631,-8.308,'glCove','Lining')
        def slope(a,b,z,h):
            return [(-a,level(a)+z),(-b,level(b)+z),(-b,level(b)+z+h),(-a,level(a)+z+h)]
        mould(f,x0-.119,x0+.11,slope(R1,R2,.007,.159),'glStone','Skirting')
        xx=k*.823
        for y in (8.672,10.211,11.989,13.922):
            z=level(y)
            f.rod((k*.976,-y,z+.757),(xx,-y,z+.757),.017,'glGalvanized',8)
            f.rod((xx,-y,z+.756),(xx,-y,z+.904),.012,'glGalvanized',6)
        tube(f,[(xx,-R1+.013,FOYER+.803),(xx,-R1,FOYER+.939),(xx,-R2,DECK+.939),
                (xx,-R2-.212,DECK+.939),(xx,-R2-.217,DECK+.776)],.023,'glWax',9,'Handrail')
        strip(f,.566*k,-11.481,4.167,5.376)
        p=Face(x+k*.952,11.496,-k*pi/2)
        p.b(0,.016,2.466,2.541,.068,1.266,'glReaders','Frame',.008)
        p.b(0,.061,2.466,2.457,.025,1.188,'glBlue' if k<0 else 'glUCL','Orientation')
        text='Main Library   /   Octagon' if k<0 else 'UCL     Bloomsbury'
        word(p,0,.08,2.834,text,.118,'glPaper')
        for i in range(8):
            p.b((i-3.5)*.235,.077,2.418,.063,.015,.44,'glBone','Order')
        for z,w in ((2.173,1.887),(2.674,1.915),(2.097,2.017)):
            p.b(0,.075,z,w,.014,.041,'glBone','Lintel')
    # Draw actual leaf bars, the access sensor and board, no flat image.
    block(f,-1.095,1.095,4.173,4.333,-14.688,-8.342,'glLatex','Lobby ceiling')
    for y in (9.618,12.756):
        api.area('Wilkins | hall',f.p(0,-y,4.069),75.,1.19,2.529)
    exhibition(q)
def guides():
    for s in sorted(LINKED):
        q=RUNS[s];x=q.bays[5]
        title='North' if s<0 else 'South'
        points=[(x+.244*s,2.338,1.638),(x+.038*s,3.517,1.638)]
        points += [(x,y,level(y)+1.62) for y in (3.61,5.427,6.38,7.236,8.365,10.939,13.993,14.183,14.998,16.441)]
        points += [(x-.438*s,17.171,2.331),(x-1.918*s,17.953,2.331),(x-4.1*s,18.294,2.331)]
        api.route('Wilkins • Main Quad to '+title+' Cloister via the exhibition doors',points)
        eye=(x-.033*s,8.682,1.89)
        api.camera(1857 if s<0 else 1858,title+' Cloister · from the Quad',eye,
                   (x+.138*s,14.921,2.102),19.785)
