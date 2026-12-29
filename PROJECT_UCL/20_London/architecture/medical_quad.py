"""South Quad Pop Up Learning Hub, public tables and planting."""
from medical_lib import *
K=ZONE+'05 South Quad / '
Z=.792
def public_kits():
    from botanic import leaf
    r=Random(989)
    f=Face(0,0)
    with kit('SQ • creeper'):
        # A one metre length of ivy. Each tile is varied in three dimensions.
        for j in range(5):
            x=(j-2)*.129
            k=(x,.048,0)
            for i in range(10):
                s=(x+r.uniform(-.077,.074),r.uniform(.021,.132),-.081*i)
                if i%2==1:f.rod(k,s,.008,'bark',5);k=s
                for a in (-1,1):
                    xx=s[0]+a*r.uniform(.018,.094);y=s[1]+r.random()*.061;z=s[2]+r.uniform(-.071,.051)
                    w=r.uniform(.065,.129)
                    v=[(0,0),(-.665,-.353),(-.531,-.781),(0,-1.117),(.532,-.647),(.63,-.301),(0,-.469)]
                    pts=[f.p(xx+u*w,y+(r.uniform(-.3,.3) if idx!=6 else .38)*w,z+b*w) for idx,(u,b)in enumerate(v)]
                    mesh('Ivy leaf',pts,[(6,j,(j+1)%6)for j in range(6)],'leaf'+str(r.choice((1,1,2,2,3,4))),True)
    with kit('SQ • crown sprig'):
        for j in range(9):
            a=j*2.4;g=(r.uniform(.31,.641)*cos(a),r.uniform(.31,.64)*sin(a),r.uniform(.27,.749))
            beam('Bud',(0,0,0),g,.014,'bark',5,.004)
            for k in range(15):
                v=r.uniform(.29,1.06);p=tuple(x*v+r.uniform(-.098,.097) for x in g)
                leaf(p,r.uniform(0,tau),r.uniform(-.559,.604),r.uniform(.12,.19),r.uniform(-.85,.85),'leaf'+str(r.randint(1,5)),1)
    with kit('SQ • planter'):
        f.b(0,0,.263,1.464,.729,.509,'ironInk','Planter',.017)
        f.b(0,0,.528,1.378,.662,.028,'oakEspresso','Earth')
        for y in (-.349,.349):f.b(0,y,.529,1.445,.037,.036,'ironInk','Rim')
        for j in range(11):
            pos=((j-5)*.125,r.uniform(-.212,.212),.53)
            for i in range(12):
                a=i*2.4;leaf(pos,a,r.uniform(.778,1.648),r.uniform(.161,.349),.11,'leaf'+str(r.randint(1,5)),1)
    for i in range(4):
        with kit('SQ • armchair'+str(i)):
            for x in (-.199,.199):
                for y in (-.19,.19):f.rod((x,y,.029),(x*.856,y*.81,.423),.017,'ironInk',7)
                f.rod((x,-.18,.307),(x,-.254,.88),.018,'ironInk',7)
            for j in range(4):
                m=('gScarlet','gSun','gPeacock','msGarden')[(i+j)%4]
                f.b(0,(j-1.5)*.094,.449,.436,.091,.032,m,'Painted slat')
                f.b(0,-.196-j*.014,.519+j*.094,.431,.026,.085,m,'Painted slat')
    with kit('SQ • square'):
        for j in (0,.481):cyl('Pedestal',f.p(0,0,j*.67+.039),.233 if not j else .032,.044 if not j else .68,'ironInk',11)
        f.b(0,0,.728,.772,.711,.035,'lead','Outdoor table',.009)
    with kit('SQ • brolly'):
        cyl('Pole',(0,0,1.373),.031,2.727,'ironInk',10)
        cyl('Base',(0,0,.087),.312,.148,'lead',12)
        cyl('Sun shade',(0,0,2.523),1.918,.421,'msCard',8,.057)
        for j in range(8):
            a=pi*j/4
            beam('Stay',(0,0,2.025),(1.191*cos(a),1.191*sin(a),2.449),.013,'ironInk',6)
    with kit('SQ • rack'):
        f.rod((-.424,0,.052),(-.424,0,.743),.027,'brushedMetal',7)
        f.rod((.424,0,.052),(.424,0,.743),.027,'brushedMetal',7)
        f.rod((-.429,0,.742),(.429,0,.742),.027,'brushedMetal',7)
    for k,mat in enumerate(('msMarine','gScarlet')):
        with kit('SQ • bicycle'+str(k)):
            for x in (-.517,.517):
                ring(f,x,0,.356,.327,.021,'ironInk',19)
                ring(f,x,0,.356,.301,.008,'brushedMetal',17)
                for l in range(11):
                    a=tau*l/11
                    f.rod((x,0,.356),(x+.301*cos(a),0,.356+.301*sin(a)),.002,'brushedMetal',3)
            for a,b in [((-.517,.356),(-.101,.305)),((-.101,.305),(.301,.772)),((-.517,.356),(-.202,.779)),((-.23,.904),(-.101,.305)),((-.193,.789),(.313,.813)),((.239,1.039),(.517,.356))]:f.rod((a[0],0,a[1]),(b[0],0,b[1]),.017,mat,6)
            f.b(-.223,0,.909,.203,.123,.049,'ironInk','Saddle',.007)
            f.rod((.239,-.265,1.029),(.239,.265,1.029),.017,'ironInk')
def creeper():
    group(K+'Print Room • ivy')
    r=Random(2012)
    f=Face(67.411,-21.943,pi/2)
    for i in range(10):
        c=(i-3.5)*3.499
        if c>24:continue
        for j in range(16):
            if c>13 and j>=12 and c<17:continue
            if r.random()<.075:continue
            u=c+r.uniform(-.16,.21)
            snap(f,'SQ • creeper',u,r.uniform(.093,.188),12.778-j*.764,(r.uniform(.86,1.653),.831,r.uniform(.976,1.395)))
            if c<17 and j not in (4,9) and r.random()<.37:
                snap(f,'SQ • creeper',u+.602,.153,12.746-j*.764,(.86,.914,r.uniform(.956,1.901)))
        for z in (4.233,7.934,11.723):
            for j in range(4):
                if r.random()<.381:continue
                snap(f,'SQ • creeper',c+(j+.49)*.831,.139,z,(1.431,.591,r.uniform(.634,1.137)))
def green(x,y,r=.911,seed=507,birch=False):
    rng=Random(seed)
    m='stoneClay' if birch else 'bark'
    cyl('Grille',(x,y,.057),.556,.059,'lead',17)
    cyl('Tree pit',(x,y,.088),.412,.021,'oakEspresso',15)
    beam('Trunk',(x,y,.038),(x+.063,y-.042,3.776*r),.128*r,m,9,.044*r)
    for i in range(12):
        a=i*2.39997;d=rng.uniform(.477,1.184)*r;h=(3.891+.171*i)*r
        if birch:h+=1.012*r
        base=(x+.043,y-.038,r*(2.281+.113*i))
        b=(x+d*.68*cos(a-.13),y+d*.681*sin(a-.13),h*.874)
        beam('Leader',base,b,.042*r,m,7,.022*r)
        for j in range(3):
            t=a+(j-1)*.573
            p=(x+d*rng.uniform(.82,1.314)*cos(t),y+d*sin(t),h+rng.uniform(-.146,.391))
            beam('Twig',b,p,.024*r,m,6,.007*r)
            put('SQ • crown sprig',*p,t,(1.22*r,1.287*r,1.146*r))
def cycle_row(f,n=7):
    for i in range(n):
        a=.756*(i-(n-1)/2)
        q=f.offset(a,0,pi/2)
        snap(q,'SQ • rack',0,0,.026)
        if i%4!=1:snap(q,'SQ • bicycle'+str(i%2),.011,.149,.027)
    for a in (-1.,1.):
        u=a*(n*.386+.017)
        f.rod((u,-.961,.044),(u,-.961,2.203),.047,'lead')
        f.rod((u,-.961,2.002),(u,.881,2.092),.043,'lead')
    for j in range(10):
        y=(j-4.5)*.234
        z=2.376-.146*y*y
        f.b(0,y,z,n*.835,.237,.033,'aluminiumPewter','Cycle shelter')
        for s in (-1,1):f.b(s*n*.382,y,z-.085,.067,.234,.123,'lead','Rib')
def external():
    group(K+'Print Room • terrace')
    r=Random(2114)
    creeper()
    for i,x in enumerate((76.986,79.643)):
        for j,y in enumerate((-13.209,-15.535,-17.912,-20.243)):
            put('SQ • square',x,y,.023)
            for a in (-1,1):put('SQ • armchair'+str((i+j+2*a)%4),x+.606*a,y+r.uniform(-.115,.169),.026,a*pi/2+r.uniform(-.074,.157))
    for y in (-14.388,-19.101):put('SQ • brolly',78.272,y,.026)
    for x in (76.907,79.381):
        put('SQ • planter',x,-11.923,.049)
        tone(Face(x,-11.531,pi),'UCL',0,.042,.309,.187,'inkwhite')
    for y in (-14.678,-16.178,-17.678,-19.178,-20.678):
        put('SQ • planter',75.6,y,.046,pi/2)
    green(79.734,-11.014,.833)
    green(77.319,-.142,.93,2012)
    green(73.923,.54,1.016,1952)
    cycle_row(Face(81.065,1.014),7)
    for x in (87.438,88.925):
        put('SQ • planter',x,.368,.046)
    for i,y in enumerate((-10.82,-1.903)):
        f=Face(84.996 if i==0 else 83.111,y,pi/2)
        f.b(0,0,.519,.671,.681,1.004,'ironInk','Bin',.074)
        f.b(0,0,1.011,.702,.711,.157,'iron','Hood',.032)
        f.b(0,.356,.777,.42,.019,.151,'shadow','Slot')
        tone(f,'Mixed recycling',0,.37,.589,.061,'inkwhite')
    # Bespoke central dining path and a shallow concrete expansion-joint grid.
    for i in range(20):
        for j in range(11):
            x=68.958+i*.795;y=-9.749+j*.653
            if 68.958==x and -11<y<-4:continue
            box('Campus flag',(x,y,.023),(.789,.648,.018),('concreteFine','stoneWindow','sidewalk','stoneChalk')[r.choices(range(4),(43,26,11,7))[0]])
    # A grit finish below the rest of the temporary building and café court.
    block('Site apron',67.299,94.973,-27.803,-10.187,-.067,.018,'sidewalk')
    block('Side return',67.192,75.896,-29.802,-27.485,-.037,.017,'paving')
    block('Café apron',67.298,68.985,-11.634,-3.334,-.021,.019,'stoneDamp')
def hub():
    group(K+'Pop-Up Learning Hub / Lime cladding')
    p=Face(89.369,-12.734,pi)
    coords=WAYS[848060317]['xy']
    prism('Podium',coords,-.111,Z-.003,'oakBoardC')
    prism('Seminar rooms',coords,3.792,7.126,'msLinen')
    prism('Soffit',coords,3.673,3.798,'wallIvory')
    prism('Roof',coords,7.13,7.223,'lead')
    block('Seminar block',75.959,83.994,-26.41,-22.64,Z-.114,4.001,'msLinen')
    p.b(0,-.113,2.313,10.887,.216,3.196,'msLinen','Sandwich panel')
    p.b(0,.046,.379,10.887,.152,.819,'oakBoardA','Base')
    for j in range(15):p.b(0,.128,.055*j+.013,10.899,.023,.022,'oakBoardB','Board')
    for z in (3.806,7.046):p.b(0,.119,z,10.987,.31,.334,'msLinen','Cap')
    for i in range(8):p.b(-5.414+i*1.356,.039,3.783,.015,.046,5.912,'concreteFine','Vertical joint')
    for poly in (((-3.49,Z),(-.944,7.223),(1.535,7.223),(-.89,Z)),((1.558,7.22),(3.135,7.223),(5.433,3.144),(5.433,Z),(3.018,Z),(1.119,5.82))):
        p.poly(poly,.046,.084,'msLime','Lime graphic')
    for z,x,w in ((3.806,-.968,2.432),(3.806,2.148,2.152),(7.046,1.1,4.091)):
        p.b(x,.296,z,w,.063,.344,'msLime','Cap band')
    q=p.offset(-3.437)
    grid(q,2.204,1.273,5.552,.186,2,1,'ironInk','msLinen',.071,.06)
    tone(q,'TRANSFORMING',0,.158,2.805,.245,'ironInk')
    plaque(q,.518,.154,2.458,.892,.276,'UCL',.21)
    for s in (-1,1):
        p.b(s*5.43,.017,3.992,.082,.168,6.168,'msLinen','Trim')
    q=Face(83.934,-17.692,-pi/2)
    panel(q,9.935,Z,3.768,[(0,1.857,Z,Z+2.213)],.179,-.075,'msLinen')
    q.b(0,.113,3.816,9.934,.256,.31,'msLinen','Lip')
    q.b(0,.091,7.061,10.013,.216,.33,'msLinen','Lip')
    for i in range(4):
        u=(i-1.5)*2.395
        grid(q.offset(u),1.872,1.311,5.534,.069,2,1,'ironInk','windowGrey',.081,.051)
        if i in (0,3):grid(q.offset(u),1.871,1.247,2.361,.078,2,1,'ironInk','windowGrey',.076,.061)
    q.poly([(2.086,7.187),(4.973,7.187),(4.973,4.562)],.022,.049,'msLime')
    q.poly([(-3.211,Z),(-4.978,1.641),(-4.978,Z)],.023,.037,'msLime')
    q.b(0,.113,Z+2.25,1.994,.191,.095,'wallIvory','Lintel')
    for s in (-1,1):
        q.b(s*.952,.041,Z+1.104,.069,.178,2.236,'wallIvory','Jamb')
        g=q.offset(s*.918,0,-s*pi/2)
        g.b(-s*.451,0,Z+1.085,.895,.068,2.184,'aluminiumPewter','Grey door')
        grid(g.offset(-s*.432),.206,1.197,Z+1.133,.041,1,1,'ironInk','windowGrey',.033,.023)
        barrel(g,-s*.738,.046,Z+1.117,.053,.19)
    tone(q,'Lecture',1.414,.047,Z+2.052,.117,'ironInk')
    tone(q,'Theatre 01',1.501,.051,Z+1.876,.114,'ironInk')
    f=Face(79.935,-22.662,pi)
    f.b(0,.067,3.908,8.032,.164,6.546,'msLime','Cladding')
    for j in range(4):f.b((j-1.5)*1.993,.161,3.917,1.973,.033,6.532,'msLime' if j in (0,3)else 'msGarden','Panel')
    f.b(-2.734,.21,Z+1.111,1.086,.076,2.217,'aluminiumPewter','Seminar entrance')
    grid(f.offset(-2.734),.203,1.222,Z+1.161,.26,1,1,'ironInk','windowGrey',.041)
    for i,t in enumerate(('Seminar','Rooms','1.1 – 1.3')):tone(f,t,-1.727,.239,Z+1.929-i*.169,.129,'ironInk')
    # Raised timber access decking.
    block('Deck frame',81.969,83.954,-22.688,-12.71,-.046,Z-.051,'oakDark')
    for i in range(90):box('Decking',(82.963,-12.777-i*.11,Z-.024),(1.989,.106,.048),'oakLight')
    for i in range(5):
        h=.023+(i+1)*(Z-.023)/5
        box('Tread',(82.983,-11.312-i*.315,h*.5),(1.922,.321,h),'oakMid')
        box('Nosing',(82.974,-11.269-i*.315,h-.018),(1.939,.244,.045),'oakLight')
    for i in range(9):box('Post',(81.956,-12.711-i*1.219,.894),(.089,.097,1.821),'oakMid')
    box('Top rail',(81.954,-17.588,1.819),(.124,9.865,.087),'oakLight')
    for i in range(65):box('Guard',(81.957,-12.78-i*.149,1.276),(.041,.053,1.004),'oakMid')
    block('Rear wall',83.905,94.777,-26.42,-26.221,Z,3.742,'msLinen')
    block('East wall',94.536,94.766,-26.27,-12.886,Z,3.742,'msLinen')
    block('West return',83.889,84.144,-26.27,-22.613,Z,3.742,'msLinen')
    for sx in (81.993,83.937):beam('Rail',(sx,-11.186,1.006),(sx,-12.737,1.799),.044,'oakLight',7)
def hub_inside():
    group(K+'Pop-Up Learning Hub / Lecture theatre 01')
    block('Floor',84.035,94.589,-26.281,-12.932,Z-.022,Z+.009,'carpetGrey')
    a=Face(89.335,-12.98)
    a.b(0,0,Z+1.408,10.615,.126,2.892,'plasterWhite','Front wall')
    a.b(0,.094,Z+1.661,3.522,.087,1.96,'ironInk','Projection surround')
    a.b(0,.147,Z+1.666,3.415,.027,1.853,'sash','Screen')
    for x in (-3.429,3.429):
        g=a.offset(x)
        g.b(0,.096,Z+1.467,2.733,.082,1.076,'plasterWhite','Dry wipe')
        relief(g,0,.142,Z+1.471,2.744,1.087,'brushedMetal',.037,.042)
        g.b(0,.162,Z+.943,1.622,.071,.036,'lead','Rail')
    import medical_halls as t
    t.teacher(Face(88.476,-14.416),Z+.01)
    t.projector(89.338,-16.203,3.61)
    for i in range(3):
        x=85.868+i*3.423
        for j in range(8):t.lecture_lamp(x,-14.087-j*1.525,3.644,.633,.216)
        area('Temporary theatre • panel',(x,-19.479,3.514),188,1.738,10.573,color=(1,.965,.946))
    for j in range(10):
        y=-16.001-j*.966
        for s in (-1,1):
            x=89.405+s*2.053
            box('Work table',(x,y+.338,Z+.749),(2.96,.436,.049),'oakLight')
            box('Rail',(x,y+.343,Z+.68),(2.919,.067,.065),'msCard')
            for i in (-1,1):box('Leg',(x+i*1.388,y+.342,Z+.368),(.044,.341,.719),'brushedMetal')
            for i in range(5):put('MS • Hill',x+(i-2)*.578,y-.109,Z+.011,pi)
    route('South Quad • Learning Hub theatre 01',[at(80.71,-7.003),at(81.623,-8.76),at(82.793,-10.247),at(82.973,-11.168,.069),at(82.974,-12.702,Z),at(82.987,-16.926,Z),at(83.216,-17.444,Z),at(83.765,-17.662,Z),at(84.594,-17.679,Z),at(85.298,-17.372,Z),at(85.303,-16.234,Z),at(85.037,-14.834,Z),at(85.452,-14.514,Z),at(86.928,-14.452,Z)])
    camera(599,'Lecture theatre 01 • the temporary teaching building',(93.861,-24.808,2.375),(88.296,-14.119,1.968),20)
    camera(580,'South Quad • Pop-Up Learning Hub',(75.765,-7.413,1.592),(85.928,-16.135,3.482),20)
def build():
    public_kits();external();hub();hub_inside()
