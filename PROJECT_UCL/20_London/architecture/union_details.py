"""Students’ Union fit-out. Public rooms only. Fine details are grouped by
finish and zone. The floor-to-floor link at Lewis's is an interpretation,
constrained by its measured OSM envelope, not a surveyed route.
"""
from math import pi,tau,cos,sin,atan2,sqrt,hypot,ceil
from random import Random
from shapely.geometry import Polygon,box
from bartlett_parts import Frame
from learn_parts import loft,filament
import geo as g
import unionlife as u, union_hearth as snug
from unionlife import A,B,U,V,GL,H,panel,gate,lamp_grid,plank,cafe_table,menu

# In the Lewis frame, transformed clipping areas keep the original corner,
# stepped skyline and public pavement.
def local(x,y):
    X,Y=H.p(x,y)[:2]
    return ((X-B.x)*B.ca+(Y-B.y)*B.s,(Y-B.y)*B.ca-(X-B.x)*B.s)
def footprint(x,X,y,Y):
    return Polygon([local(a,b)for a,b in ((x,y),(X,y),(X,Y),(x,Y))])
def pub_cut():return footprint(-.591,10.745,-.033,8.054)
def trim(f,w,base=0,top=3.026):
    for y,z,d,h,m in ((.072,.093,.091,.163,'suPaper'),(.061,.191,.07,.024,'suPale'),
                       (.069,top-.602,.036,.026,'suPaper'),(.077,top-.203,.061,.056,'suPearl'),
                       (.117,top-.139,.084,.044,'suPaper'),(.142,top-.096,.073,.053,'suPearl'),
                       (.177,top-.044,.097,.062,'suPaper')):
        f.b(w*.5,-y,base+z,w,d,h,m,'Plaster moulding',r=.005)
def sconce(f,x,y,z,light=False):
    a=f.sub(x,y,z)
    a.b(0,0,0,.172,.084,.276,'suBrass','Wall plate',r=.019)
    a.rod((0,-.018,.017),(0,-.149,.017),.034,'suBrass','Spigot',9)
    for s in (-1,1):
        filament(a,[(0,-.149,.016),(.093*s,-.194,-.036),(.162*s,-.189,-.028),(.181*s,-.19,.03)],.013,'suBrass','Curved arm',8)
        a.c(.181*s,-.19,.062,.043,.088,'suBrass','Fitting',9)
        a.c(.181*s,-.19,.194,.123,.218,'suGreyLamp','Fabric shade',16,.078)
        a.c(.181*s,-.19,.087,.123,.013,'suBrass','Rim',16)
        a.c(.181*s,-.19,.301,.078,.012,'suBrass','Rim',16)
        a.bulb(.181*s,-.19,.092,.058,'suGoldLamp','Lamp',8)
    if light:a.light('SU | Sconce',(0,-.278,.219),9,.384,.164,(0,.043,.414),(1.,.652,.24))
def crest(f,x,y,z,s=1,bicolour=False):
    a=f.sub(x,y,z)
    def shield(t,m,d):
        a.section([(X*t*s,H0*t*s)for X,H0 in ((-.334,.381),(.334,.381),(.334,.097),(.317,-.087),(.249,-.221),(.132,-.314),(0,-.378),(-.132,-.314),(-.249,-.221),(-.317,-.087),(-.334,.097))],d-.014,d,m,'Armorial')
    shield(1,'suBrass',0);shield(.926,'suNavy',-.016)
    if not bicolour:
        a.b(0,-.037,.197*s,.563*s,.015,.302*s,'suJade','Field')
        a.section([(-.292*s,.047*s),(.292*s,.047*s),(.275*s,-.086*s),(.241*s,-.201*s),(0,-.34*s),(-.229*s,-.209*s),(-.291*s,-.084*s)],-.049,-.033,'suScarlet','Field')
        for j in range(3):
            filament(a,[((k-4)*.038*s,-.057,(-.018-j*.084+.032*sin(k*.35))*s)for k in range(9)],.013*s,'suPaper','Charge',5)
    else:
        for k in (-1,1):
            a.b(-k*.141*s,-.038,k*.159*s,.281*s,.014,.269*s,'suBlue','Quarter')
            for o in (-1,1):
                for j in range(3):
                    a.rod(((o*.142+(j-1)*.062)*s,-.054,(.161*k-.046)*s),((o*.142+(j-1)*.062)*s,-.056,(.161*k+.061)*s),.011*s,'suGold','Charge',6)
    a.text('UCL',0,-.069,.204*s,.126*s,'suPaper')
def board(f,x,y,z,w,h,theme):
    a=f.sub(x,y,z)
    a.b(0,0,0,w,.052,h,'suOak','Frame',r=.008)
    a.b(0,-.031,0,w-.061,.013,h-.06,'suCoal','Board')
    a.text(theme,0,-.042,h*.36,w*.126,'suCream')
    for j,word in enumerate(('Union events','Quiz night','Live music','Sports','Societies')):
        a.text(word,0,-.042,(.194-j*.114)*h,w*.073,'suCream' if j%2 else 'suGold')
        a.b(0,-.041,(.147-j*.114)*h,w*.69,.006,.004,'suBelt','Chalk')
def door(f,w,name):
    for x in (-w/2,w/2):
        f.b(x,0,1.183,.104,.236,2.366,'suPaper','Painted frame')
        f.b(x,-.134,1.184,.139,.039,2.372,'suPearl','Rebate')
    f.b(0,0,2.382,w+.166,.261,.116,'suPaper','Head')
    if name:
        f.b(0,-.14,2.632,w*.746,.052,.287,'suNavy','Transom plate')
        f.text(name,0,-.171,2.625,.131,'suPaper')
def mirror(f,x,y,z,w,h):
    f.b(x,y,z,w,.059,h,'suBrass','Mirror frame',r=.018)
    f.b(x,y-.036,z,w-.044,.028,h-.046,'suPaper','Bead')
    f.b(x,y-.057,z,w-.101,.027,h-.102,'suMirror','Mirror')
    for v in (-1,1):f.b(x+v*(w*.5-.029),y-.083,z,.017,.017,h,'suBrass','Chased edge')
def sash(f,x,w,z,h,m='suPaper',nx=4,lintel=True):
    """Two double-hung sash leaves, sill and external stone architrave."""
    for s in (-1,1):
        f.b(x,.092,z+s*h*.5,w+.183,.323,.124,m,'Rebated rail')
        f.b(x+s*w/2,.087,z,.116,.304,h,m,'Lining')
    for a in (-1,1):
        t=f.sub(x,.089+a*.031,z+a*h*.25)
        t.curtain(0,0,w-.037,-h*.25,h*.25,nx,m,'clearPane',0,name='Georgian sash',th=.026)
        t.b(0,0,.001,w-.042,.067,.026,m,'Glazing bar')
    f.b(x,0,z-h*.5-.061,w+.24,.449,.074,'suPaper','Sill')
    if lintel:
        f.b(x,.349,z+h*.5+.089,w+.289,.213,.157,'suCut','Lintel')
        f.b(x,.348,z-h*.5-.047,w+.215,.239,.116,'suCloud','Sill')
def fixtures():
    f=Frame()
    for i in range(4):
        with g.prototype('SU | draught '+str(i)):
            f.c(0,0,.013,.047,.026,'suBrass','Base',12)
            f.c(0,0,.151,.029,.261,'suSilver','Chromed font',12,.022)
            f.rod((0,.037,.257),(0,-.109,.273),.029,'suSilver','Shank',11)
            f.c(0,-.104,.218,.013,.11,'suSilver','Tap',10,.021)
            f.c(0,.061,.346,.014,.163,'suBlack','Handle',10)
            f.bulb(0,.061,.428,(.018,.019,.026),'suCoal','Knob',9)
            for y,Y,r,m in ((-.076,-.113,.076,'suBrass'),(-.114,-.118,.071,'suPaper'),(-.12,-.123,.064,('suScarlet','suJade','suGold','suBlue')[i])):
                f.rod((0,y,.332),(0,Y,.332),r,m,'Tap badge',16)
            f.text(('ALE','LAGER','CIDER','IPA')[i],0,-.125,.33,.026,'suPaper')
    for i in range(2):
        with g.prototype('SU | glass '+str(i)):
            loft(f,'Tumbler','clearPane',[(.003,0,0,.032,.032),(.014,0,0,.032,.032),(.113,0,0,.041,.041),(.153,0,0,.043,.043),(.155,0,0,.041,.041),(.145,0,0,.04,.04)],12)
            g.torus('Rim',(0,0,.154),.042,.0017,'suSilver',12,5)
            if i:
                f.c(0,0,.069,.031,.115,'suAmber','Drink',12,.039)
                f.c(0,0,.13,.04,.014,'suCream','Foam',12)
    with g.prototype('SU | club chair'):
        for s in (-1,1):
            f.rod((.213*s,-.195,.031),(.191*s,-.175,.427),.019,'suBlack','Steel leg',6)
            f.rod((.206*s,.216,.031),(.183*s,.176,.728),.018,'suBlack','Steel leg',6)
            f.rod((.18*s,-.18,.287),(.18*s,.188,.287),.011,'suBlack','Tie',6)
        f.b(0,0,.439,.434,.428,.059,'suAsh','Seat',r=.022)
        for k in range(7):
            f.b(.061*(k-3),.227-.004*(k-3)**2,.696,.064,.041,.171,'suBeech','Curved back',a=.127*(k-3))
    with g.prototype('SU | upholstered stool'):
        for s in (-1,1):
            for t in (-1,1):f.rod((s*.139,t*.139,.021),(s*.107,t*.107,.444),.024,'suOak','Leg',8,.031)
            f.b(s*.121,0,.196,.034,.252,.032,'suBeech','Stretcher')
        f.c(0,0,.433,.204,.053,'suOak','Seat',14)
        loft(f,'Seat pad','suBlue',[(.442,0,0,.197,.197),(.455,0,0,.212,.212),(.49,0,0,.203,.203),(.504,0,0,.175,.175)],17)
    with g.prototype('SU | back glass rack'):
        for j in (-1,1):
            f.b(j*.162,0,.244,.018,.394,.496,'suBlack','Return')
        for j in range(2):
            h=.019+j*.237
            f.b(0,0,h,.345,.375,.021,'suBlack','Shelf')
            for i in (-1,0,1):
                for k in (-1,1):
                    f.place('SU | glass 0',i*.096,k*.065,h+.013)
    with g.prototype('SU | twin tap'):
        for x in (-.107,.107):
            f.c(x,.033,.155,.027,.261,'suSilver','Tap body',10)
            f.c(x,.033,.028,.046,.053,'suSteel','Ring',12)
            f.place('SU | draught '+('0'if x>0 else '1'),x,.012,.031)
        filament(f,[(-.109*cos(pi*j/12),.03,.284+.082*sin(pi*j/12))for j in range(13)],.022,'suSilver','Loop',8)
def drip(f,x,y,w):
    f.b(x,y,.995,w,.271,.014,'suSilver','Drip tray')
    for j in range(round(w/.023)):f.b(x-w*.5+.021+j*.023,y,1.004,.011,.207,.007,'suCoal','Perforation')
def bar_details(f,w):
    for j in range(round(w/.74)):
        x=-w/2+.379+j*.742
        f.b(x,.473,.503,.702,.059,.741,'suSteel','Cold drawer')
        f.b(x,.513,.493,.611,.031,.592,'suGlass','Cabinet light')
        f.b(x-.282,.543,.623,.027,.061,.329,'suSilver','Handle')
        for i in range(2):
            f.b(x,.543,.273+.237*i,.541,.009,.025,'suBrass','Rack')
            for k in range(4):f.c(x-.183+.119*k,.558,.387+.237*i,.036,.16,('suScarlet','suBlue','suGold','suOlive')[(j+i)%4],'Can',7)
    for j in range(4):
        f.b((j-1.5)*w*.242,-.748,.18,.042,.501,.047,'suBrass','Footrail stay')
    f.rod((-w*.5,-.71,.184),(w*.5,-.71,.184),.027,'suBrass','Footrail',10)


def pub_bar(f):
    a=f.sub(6.752,2.691)
    u.food_counter(a,3.164,'suOak','suBirch')
    for i in range(20):
        a.b((i-9.5)*.156,-.480,.511,.149,.029,.831,'suOak'if i%4 else 'suBeech','Vertical board')
    a.b(0,-.47,.964,3.222,.061,.061,'suElm','Rounded lip',r=.023)
    a.b(0,.921,.008,2.986,.526,.014,'suBlack','Rubber mat')
    # Open left return, glass washer bay and brass foot rail.
    bar_details(a,3.164);drip(a,0,-.147,1.993)
    for i in range(8):
        x=(i-3.5)*.246
        a.place('SU | draught '+str(i%4),x,-.145,1.006)
        a.place('SU | glass '+str(int(i%3==2)),x,.228,.987)
    for i in range(3):a.place('SU | glass '+str(i%2),-1.39+.119*i,.011,.989)
    u.till(a,1.148,.048,.991)
    a.b(0,1.501,.496,3.558,.551,.976,'suBeech','Rear counter')
    a.b(0,1.505,1.002,3.694,.598,.057,'suBrown','Rear top')
    # Only three racks fit on this wall below the return stair.
    b=a.sub(0,1.454,1.064);r=Random(2391)
    b.b(0,.203,.544,3.516,.084,1.108,'suGlass','Rear of shelving')
    for j in range(3):
        b.b(0,.037,.365*j,3.501,.298,.038,'suBrown','Shelf')
        b.b(0,-.106,.365*j-.019,3.419,.012,.014,'suGoldLamp','Warm edge')
        for i in range(18):
            if i in (1,7,15) and j!=1:continue
            b.place('SU bottle '+str(r.randrange(4)),(i-8.5)*.184,.027,j*.365+.019,0,r.uniform(.819,1.017))
    for k in (-1,1):b.b(k*1.728,.031,.522,.061,.314,1.097,'suOak','Side')
    for i in range(9):
        x=(i-4)*.377
        a.b(x,1.37,.504,.344,.028,.709,'suCoal','Cold shelf')
        for j in (0,1):
            for k in range(4):a.c(x+(k-1.5)*.076,1.321,.291+j*.249,.034,.132,('suGold','suAmber','suWine','suGlass')[(i+j)%4],'Bottle',6)
    # Realistic timber quarter-turn at the till.
    for z,Z,rad,m in ((.038,.937,.818,'suOak'),(.938,.985,.864,'suBirch')):
        a.slab([(-1.573,.355)]+[(-1.573-rad*cos(pi*j/32),.355-rad*sin(pi*j/32))for j in range(17)],z,Z,m,'Curved return')
    a.b(-1.975,.963,.499,.787,1.244,.932,'suBeech','Return')
    a.b(-1.989,.947,.966,.879,1.268,.062,'suBirch','Worktop')
    for j in range(10):
        t=pi*j/20
        a.b(-1.573-.822*cos(t),.355-.822*sin(t),.513,.014,.007,.851,'suBrown','Board joint',a=t)
    board(a,-1.911,1.622,1.733,.732,1.057,'Today')
    board(a,1.974,1.649,1.877,.664,.939,'Drinks')
    # Lit optics. Bottle glass, offset necks, registers and mounts.
    for i in range(4,10):
        x=(i-4.5)*.307
        a.c(x,1.246,2.014,.046,.213,('suAmber','suGlass','suOlive','suWine')[i%4],'Optic',10)
        a.c(x,1.246,1.909,.031,.042,'suSilver','Valve',9)
        a.c(x,1.246,1.862,.011,.049,'suSteel','Outlet')
        a.c(x,1.246,2.047,.0468,.071,'suCream','Label')
        a.rod((x,1.201,1.881),(x,1.399,1.878),.016,'suBrass','Lever')
    for x in (-.416,.311,.891):
        a.place('SU | back glass rack',x,1.224,.026)
    for x in (-1.441,1.437):
        a.b(x,-.513,.453,.042,.029,.873,'suBeech','Pilaster')
    a.b(0,-.502,.073,3.181,.027,.079,'suBrown','Base')
    for x in (-1.369,1.289):
        a.b(x,-.314,1.129,.183,.038,.266,'suNavy','Table notice')
        a.text('UCL',x,-.341,1.18,.041,'suPaper')
        u.lines(a,x,-.343,1.129,.129,2,'suPaper')
    a.light('SU | Huntley counter',(.137,.932,2.651),77,2.617,.623,(.137,1.676,1.251),(1.,.682,.337))
    a.light('SU | warm draught',(.086,-.827,2.292),43,2.311,.658,(.086,-.027,1.049),(1.,.71,.418))

def huntley():
    # The licensed plans and SU photos establish a different set of rooms
    # than the former outline-based construction. Keep the public entry.
    import union_twenty_three
    union_twenty_three.build()

def script_word(f):
    """Original joined strokes for the stage's handwritten venue name."""
    f.b(0,-.121,1.897,3.397,.026,.878,'clearPane','Acrylic panel')
    for x in (-1.649,1.649):
        for h in (1.531,2.279):f.rod((x,-.104,h),(x,-.163,h),.016,'suSilver','Mount',8)
    def stroke(points):
        pts=[]
        for (x,z) in points:pts.append([x-1.315,-.174,1.746+z+.066*x])
        # Corner cutting keeps joins flowing at a small projected stroke width.
        for _ in range(2):
            arr=[pts[0]]
            for p,q in zip(pts,pts[1:]):
                arr.extend([[v*p[j]+(1-v)*q[j] for j in range(3)]for v in (.73,.27)])
            pts=arr+[pts[-1]]
        filament(f,pts,[.007+.012*min(1,i/4,(len(pts)-i)/4) for i in range(len(pts))],'suNavy','Ink',6)
    stroke([(-.25,-.244),(.019,.061),(.232,.39),(.137,.086),(-.032,-.249),(.148,.093),(.407,.393),(.619,.421),(.521,.197),(.246,.046),(.149,.127),(.278,.161),(.542,.074)])
    stroke([(.494,.061),(.741,.281),(.886,.518),(.943,.652),(.821,.531),(.516,-.052),(.739,.199),(.904,.273),(.799,.014),(.967,.095),(1.121,.294),(.949,.008),(1.066,.032),(1.263,.214),(1.336,.266),(1.221,.012),(1.418,.221),(1.577,.269),(1.461,.024),(1.562,.039),(1.821,.211),(1.797,.267),(1.663,.183),(1.554,.057),(1.677,-.033),(1.913,.113),(2.028,.238),(2.174,.216),(2.049,.275),(1.876,.128),(1.899,.005),(1.996,.017),(2.212,.241),(2.087,-.018),(2.255,.089),(2.492,.285),(2.391,.217),(2.484,.048),(2.379,-.023),(2.22,.016),(2.409,.027),(2.765,.188)])
    f.rod((-.16,-.162,2.197),(-.16,-.188,2.197),.023,'suNavy','Dot',8)

def console(f):
    a=f.sub(0,0,1.127)
    for s in (-1,1):
        x=s*.471
        a.b(x,0,-.012,.414,.604,.069,'suCoal','Deck')
        for h,r,m in ((.053,.161,'suSilver'),(.071,.139,'suBlack'),(.086,.067,'suLead')):
            a.c(x,-.041,h,r,.021,m,'Jog wheel',25)
        for j in range(18):
            t=tau*j/18
            a.b(x+.148*cos(t),-.041+.148*sin(t),.065,.008,.025,.004,'suPaper','Cue ring',a=t)
        a.b(x,.189,.034,.156,.072,.017,'suTV','LCD')
        for y in (-.214,-.261):
            for j in range(7):a.b(x-.148+j*.041,y,.04,.03,.029,.018,'suGold'if j%2 else 'suSilver','Transport')
        for j in range(3):
            for t in (-1,1):
                a.c(x+.141*t,.157+j*.047,.048,.016,.055,'suBlack','Knob',7)
                a.c(x+.141*t,.157+j*.047,.076,.014,.011,'suGrey','Top',7)
        filament(a,[(x,.306,.053),(x-.071,.371,.132),(x-.147,.419,-.026),(x-.163,.446,-.426),(x-.261,.429,-.786),(x-.187,.481,-1.112)],.009,'suBlack','Patch cable',6)
    for j in range(7):
        x=(j-3)*.059
        for k in range(5):
            a.c(x,.038+.045*k,.031,.016,.037,'suBlack','EQ',8)
            a.b(x,.038+.045*k,.051,.004,.019,.006,'suSky','Index',a=sin(j+k))
        for k in range(7):a.b(x-.016,-.127+k*.018,.028,.008,.011,.006,'suGrass'if k<5 else 'suGold','Meter')
    a.b(0,.326,.143,1.611,.093,.57,'suCoal','Protective screen')
    for s in (-1,1):
        a.b(s*.771,.128,.131,.067,.652,.487,'suBlack','Wing')
    a.b(-.327,.152,.456,.24,.164,.069,'suSlate','Interface')
    f.light('SU | console',(.146,.135,2.214),33,1.214,.691)

def pool(f):
    # Full mesh cushions, six pockets, apron, chromed edges and two colours of balls.
    for s in (-1,1):
        for t in (-1,1):
            f.c(.838*s,.396*t,.312,.091,.599,'suCoal','Leg',10,.105)
            f.c(.838*s,.396*t,.042,.106,.064,'suAl','Levelling foot',10)
    f.b(0,0,.573,2.189,1.267,.359,'suBelt','Table cabinet',r=.061)
    f.b(0,0,.756,2.136,1.139,.032,'suJade','Baize')
    for s in (-1,1):
        f.b(0,.614*s,.768,2.138,.112,.116,'suBrown','Timber rail',r=.029)
        f.b(0,.671*s,.764,2.163,.016,.042,'suSteel','Rail trim')
        f.b(1.044*s,0,.756,.109,1.198,.098,'suBrown','End rail',r=.024)
        f.b(.986*s,0,.788,.051,.891,.052,'suJade','Cushion')
        for t in (-1,1):f.b(.505*t,.532*s,.788,.864,.056,.054,'suJade','Cushion')
        for j in (-1,0,1):
            f.c(j*.993,s*.529,.821,.073,.021,'suSteel','Pocket rim',12)
            f.c(j*.993,s*.529,.834,.062,.017,'suBlack','Pocket',12)
        for j in range(8):f.c((j-3.5)*.239,s*.617,.831,.008,.008,'suPaper','Diamond',5)
    for i in range(5):
        for j in range(i+1):
            f.bulb(.371+i*.048,(j-i/2)*.055,.805,.027,'suBlack' if i==2 and j==1 else 'suScarlet'if(i+j)%2 else 'suGold','Ball',9)
    f.bulb(-.441,-.161,.805,.027,'suPaper','Cue ball',9)
    f.b(-.205,-.649,.542,.304,.032,.161,'suSteel','Coin plate')
    f.b(-.205,-.673,.546,.17,.013,.034,'suCoal','Slot')
    for i in (-1,0,1):
        f.c(i*.546,0,2.034,.236,.186,'suJade','Billiard lamp',15,.081)
        f.c(i*.546,0,1.943,.226,.017,'suGreyLamp','Lens',15)
        f.c(i*.546,0,2.303,.018,.414,'suBrass','Support')
    for s in (-1,1):f.c(.638*s,0,3.188,.009,1.388,'suBlack','Suspension',6)
    f.b(0,0,2.489,1.39,.041,.042,'suBlack','Spreader')
    f.light('SU | pool',(0,0,1.896),66,1.731,.746,(0,0,.803),(1,.843,.638))
def cabinet(f):
    for s in (-1,1):
        x=s*.374
        f.section([(x-.024,0),(x+.024,0),(x+.024,1.891),(x-.024,1.891)],-.369,.393,'suBlack','Side')
        f.b(x,-.382,.981,.021,.031,1.863,'suTangerine','Bumper')
    f.b(0,-.019,.471,.748,.754,.937,'suCoal','Pedestal')
    f.b(0,-.413,.657,.271,.081,.314,'suBlack','Coin mechanism')
    f.b(0,-.458,.719,.133,.011,.041,'suRusset','Slot')
    f.b(0,-.309,.947,.793,.436,.081,'suViolet','Control panel')
    f.b(0,.0,1.317,.727,.145,.689,'suBlack','Screen')
    f.b(0,-.081,1.347,.631,.023,.526,'suNavy','Arcade screen')
    for i in range(4):
        for j in range(8):
            f.b((j-3.5)*.069,-.101,1.389+i*.052,.049,.012,.029,('suTeal','suPinkLamp','suGold','suBlueLamp')[i],'Pixel')
    f.b(0,-.103,1.163,.119,.01,.026,'suCream','Paddle')
    f.bulb(.121,-.109,1.284,.014,'suGoldLamp','Ball',7)
    for s in(-1,1):
        f.c(s*.179,-.329,1.043,.013,.11,'suSteel','Joystick')
        f.bulb(s*.179,-.329,1.104,.035,'suScarlet','Ball grip',8)
        for i in range(3):f.c(s*.179+.062*i,-.427,.991,.018,.014,'suGold','Button',9)
    f.b(0,-.101,1.797,.756,.569,.257,'suCoal','Marquee')
    f.b(0,-.391,1.798,.654,.026,.169,'suPurple','Backlit panel')
    f.text('ARCADE',0,-.409,1.801,.091,'suPinkLamp')

def pub_notice(a):
    a.b(0,0,0,1.833,.173,1.338,'suBelt','Notice board')
    a.b(0,-.101,0,1.769,.076,1.275,'suElm','Cork')
    for i in range(5):
        for j in range(2):
            u0=a.sub((i-2)*.33,-.142,j*.545-.291)
            u0.b(0,0,0,.297,.018,.49,('suNavy','suUcl','suBlue','suRusset','suTeal')[(i+j)%5],'Flyer')
            u0.text(('LIVE','QUIZ','UCL','TEAM','SOCIAL')[(i+j)%5],0,-.019,.147,.056,'suPaper')
            u0.b(0,-.016,.013,.169,.011,.137,'suGold','Graphic')
            u.lines(u0,0,-.032,-.132,.214,2)
            u0.rod((0,-.015,.221),(0,-.026,.221),.008,'suSteel','Pin',6)

def phineas():
    f=A.sub(z=3*GL)
    g.group(U+'04 / Phineas · stage, club seating and mixing booth')
    q=f.sub(-13.303,6.462,.277,pi/2)
    script_word(q)
    dj=q.sub(-2.134,-.817)
    console(dj)
    for v in (-1,1):
        a=q.sub(v*2.363,-.548,2.273)
        a.b(0,-.025,0,.488,.067,.827,'suCoal','Loudspeaker grille')
        for i in range(13):
            a.b(-.221+i*.037,-.068,0,.009,.014,.762,'suBlack','Grille')
        for z in (-.181,.197):
            a.rod((0,-.078,z),(0,-.091,z),.146,'suBlack','Cone',16)
            a.rod((0,-.091,z),(0,-.094,z),.091,'suCoal','Suspension',15)
            a.rod((0,-.094,z),(0,-.102,z),.049,'suBlack','Dust cap',11)
    # Stage access at one end, a powder-coated light rail and small stage riser.
    q.b(0,-2.327,-.137,5.703,.112,.247,'suOak','Stage fascia')
    q.b(0,-2.391,-.011,5.801,.021,.047,'suBrass','Nosing')
    q.b(1.911,-2.498,-.203,1.361,.298,.146,'suBirch','Lower step')
    q.b(0,-2.357,2.936,4.961,.084,.104,'suBlack','Spot rail')
    for j in range(6):
        x=(j-2.5)*.792
        q.place('SU theatre lamp',x,-2.355,2.881)
        q.rod((x,-2.363,2.92),(x+.093,-2.364,3.435),.012,'suBlack','Clamp',6)
    for x,y in ((-10.112,8.44),(-10.177,7.608),(-9.015,8.187),(-7.921,8.202)):
        f.place('SU | club chair',x,y,.016,-pi/2)
    # Acoustic panels, framed notices and a high drinking ledge opposite the bar.
    a=f.sub(-6.514,.361,0,pi)
    pub_notice(a.sub(.161,-.057,1.873))
    for x in(-1.737,1.771):a.place('SU poster',x,-.031,1.846)
    a.b(.016,-.247,1.071,5.76,.438,.082,'suBirch','Drinking rail')
    for i in range(6):
        x=-2.111+i*.818
        a.b(x,-.242,.839,.057,.132,.386,'suBlack','Knee')
        # The podium tables have matching high coloured seats.
        a.c(x,-.741,.793,.173,.067,('suMango','suRusset','suGrass','suTeal')[i%4],'Stool',9)
        for j in (-1,1):
            for k in (-1,1):
                a.rod((x+j*.163,-.745+k*.171,.015),(x+j*.117,-.745+k*.121,.777),.014,('suMango','suRusset','suGrass','suTeal')[i%4],'Frame',5)
    g.group(U+'04 / Phineas · canopy, back bar and cellar joinery')
    q=f.sub(-5.488,9.089)
    bar_details(q,5.168)
    drip(q,0,-.194,2.176)
    for j in range(7):q.place('SU | draught '+str((j+2)%4),-.84+j*.278,-.191,1.011)
    for j in range(4):q.place('SU | glass 0',-.562+j*.244,.268,.993)
    for x in (-1.782,1.306):q.place('SU | twin tap',x,-.169,.991)
    for x in (-2.189,2.284):q.place('SU | glass 1',x,-.18,.989)
    for s in (-1,1):
        b=q.sub(s*3.558,1.734,0,s*pi/2)
        for j in range(3):
            b.place('SU | draught '+str(j),-.749+.276*j,-.213,.993)
        for k in (-1,1):b.place('SU | glass 0',k*.313,.287,.986)
        b.b(.207,-.086,1.017,.713,.211,.029,'suBlack','Rubber mat')
        b.b(.206,-.086,1.043,.664,.181,.024,'suLead','Rail')
        b.b(.223,-.133,1.263,.295,.068,.223,'suBlack','Cash display')
        b.b(.223,-.171,1.263,.266,.018,.184,'suTV','Payment screen')
        for i in range(6):b.b(.191,-.183,1.327-.024*i,.156,.007,.007,'suPaper','Line')
        for j in range(4):b.c(.016+.061*j,-.033,1.137,.019,.173,'suSteel','Stem',8)
        filament(q,[(s*(2.574+1.628*sin(pi*i/30)),.971-1.628*cos(pi*i/30),.186)for i in range(16)],.029,'suBrass','Turned foot rail',9)
        q.rod((s*4.201,.971,.186),(s*4.201,3.262,.186),.029,'suBrass','Foot rail',9)
        for k in range(4):
            x=s*(2.574+1.497*sin(pi*k/8));y=.971-1.497*cos(pi*k/8)
            q.rod((x,y,.122),(s*(2.574+1.622*sin(pi*k/8)),.971-1.622*cos(pi*k/8),.186),.017,'suBrass','Stay',7)
    # Coved mesh return, red lattice, glasses above the shelving and hanging bulbs.
    for j in range(16):
        x=-3.619+j*.481
        q.b(x,.039,2.824,.034,.609,.026,'suRusset','Canopy rail')
        for k in range(3):
            q.place('SU | glass 0',x-.117+k*.117,.159,2.849)
    for x in (-2.787,2.841):
        q.b(x,.029,2.04,.381,.307,.547,'suBlack','Booth monitor',r=.023)
        q.rod((x,-.132,2.012),(x,-.159,2.012),.116,'suCoal','Cone',13)
        q.b(x,.039,2.383,.063,.067,.321,'suBlack','Drop bracket')
    # Stock bottles in a pair of open return racks and fluorescent white tile wall.
    for j in range(7):
        q.b((j-3)*.817,2.782,.541,.731,.417,.943,'suBlack','Glass cabinet')
        for h in (.078,.56):
            for i in (-1,1):q.place('SU | back glass rack',(j-3)*.817+i*.168,2.641,h)
    for j in range(18):
        for i in range(15):
            q.b(-3.621+i*.49+(j%2)*.192,4.019,.161+j*.177,.482,.064,.17,'suPaper' if i%4 else 'suPearl','Glazed tile')
    q.b(0,4.117,1.707,7.854,.143,3.457,'suPaper','Tile backing')
    for x in (-3.397,3.429):
        b=q.sub(x,3.31)
        b.b(0,0,1.643,.671,.396,1.287,'suBlack','Underbar refrigeration')
        b.b(0,-.214,1.61,.571,.056,1.133,'suGlass','Door')
        for j in range(16):b.c((j%4-1.5)*.124,-.287,1.203+(j//4)*.256,.048,.178,('suScarlet','suGold','suTeal','suAmber')[j%4],'Can',8)
        b.b(0,-.214,2.204,.566,.077,.168,'suWhiteLamp','Header')
    q.light('SU | back bar',(0,2.472,2.728),109,5.115,.642,(0,3.576,1.579),(1.,.754,.553))
    # Duct joints, spiral seams and red twin services.
    g.group(U+'04 / Phineas · sports lounge')
    for y in (3.114,11.307):
        for i in range(38):
            x=-4.649+.464*i
            f.b(x,y,3.366,.017,.742,.038,'suLead','Duct joint')
        for i in range(4):
            x=-3.862+i*4.547
            for k in range(13):f.b(x-.316+k*.053,y,3.339,.028,.398,.04,'suBlack','Vent')
    for i,x in enumerate((7.574,8.821)):
        pool(f.sub(x,17.273+4.77*i,0,pi/2))
    cabinet(f.sub(11.793,16.01,0,-pi/2))
    cabinet(f.sub(11.85,17.423,0,-pi/2))
    a=f.sub(6.114,23.156,0,pi/2)
    a.b(0,0,1.766,.959,.121,1.253,'suNavy','Backboard')
    a.rod((0,-.068,1.78),(0,-.089,1.78),.355,'suDark','Dartboard',32)
    for i in range(20):
        for j,(r,R) in enumerate(((.03,.159),(.16,.183),(.184,.291),(.292,.311))):
            t=i*tau/20;T=(i+1)*tau/20-.009
            a.section([(p*sin(h),1.78+p*cos(h))for p,h in ((r,t),(R,t),(R,T),(r,T))],-.112,-.094,
                      ('suPaper','suBlack')[i%2] if j%2==0 else ('suJade','suScarlet')[i%2],'Segment')
    a.rod((0,-.117,1.78),(0,-.123,1.78),.023,'suRusset','Bull',11)
    pub_notice(f.sub(8.958,26.141,1.953))
    for y in(18.966,23.994):
        cafe_table(f,11.069,y,0,2,pi/2)
    f.light('SU | arcade',(10.921,17.128,2.913),139,1.556,2.873)
    f.light('SU | sports hall',(9.016,23.911,2.855),164,4.351,2.591)
    for i,n,e,t,l in [
        (1510,'Red corner',(1.672,7.296,1.559),(-5.388,9.378,1.673),21),
        (1511,'Turn of the counter',(-9.733,8.132,1.414),(-5.688,9.352,1.426),21),
        (1512,'Twin fonts',(-7.027,7.755,1.398),(-6.151,9.039,1.352),28),
        (1513,'The mixing booth',(-11.673,4.256,2.225),(-12.421,4.286,1.344),22),
        (1514,'Stage lettering',(-9.986,6.635,1.889),(-13.131,6.393,2.243),25),
        (1515,'Across the floor',(-11.434,6.338,1.912),(-3.019,7.135,1.719),21),
        (1516,'Games room',(10.611,14.886,1.611),(8.519,20.191,1.198),23),
        (1517,'Billiard lights',(7.727,19.636,1.536),(8.849,22.262,1.021),23),
        (1518,'Amusements',(9.303,16.728,1.469),(11.858,16.612,1.081),22),
        (1519,'End of the bar',(-.622,10.528,1.716),(-3.812,11.453,1.581),19),
        (1520,'Bar side of the stage',(-10.539,7.467,1.693),(-6.184,9.109,1.584),19)]:
        f.shot(i,'Phineas | '+n,e,t,l)
    f.walk('Phineas • stage to sports lounge',[(x,y,.016)for x,y in ((-9.92,6.74),(-8.87,6.928),(-6.842,6.858),(-3.69,6.913),(-1.124,6.937),(2.658,6.917),(5.817,6.784),(9.213,6.579),(9.816,6.971),(9.964,11.543),(10.534,12.564),(10.711,13.571),(10.374,16.395),(9.733,17.619),(9.264,18.985),(9.654,20.117),(10.16,21.529),(10.199,22.294),(10.573,23.406))])


def prints(f,w,z,variant=0):
    """Small original line engravings of the UCL rotunda and terraces."""
    a=f.sub(0,-.045,z);h=w*.69;ink='suNavy' if variant%2 else 'suBelt'
    a.b(0,.018,0,w+.061,.054,h+.065,'suBelt','Frame',r=.008)
    a.b(0,-.013,0,w,.021,h,'suPaper','Mount')
    a.b(0,-.031,0,w*.89,.015,h*.844,'suCream','Print')
    def line(x,y,X,Y,t=.005):
        a.bar((w*x,-.042,w*y),(w*X,-.042,w*Y),.006,t*w,ink,'Engraved line')
    for i in range(3):line(-.409,-.17-i*.008,.409,-.17-i*.008)
    for s in (-1,1):
        for j in range(4):
            x=s*(.211+j*.051)
            for v in (-.011,.011):line(x+v,-.163,x+v,.019)
            for t in (-.051,.024,.041):line(x-.018,t,x+.018,t)
        for t in (.058,.067,.092):line(s*.198,t,s*.414,t)
        line(0,.135,s*.233,.037,.01);line(0,.112,s*.202,.041)
        for j in range(5):
            x=s*(.02+j*.038)
            for u0 in (-.006,.006):line(x+u0,-.164,x+u0,.009)
            line(x-.011,.014,x+.011,.014,.011);line(x-.011,-.16,x+.011,-.16,.009)
        for i in range(8):
            t=i*pi/16;T=(i+1)*pi/16
            line(s*.104*cos(t),.114+.094*sin(t),s*.104*cos(T),.114+.094*sin(T))
        line(.015*s,.208,.015*s,.243)
    line(-.195,.022,.194,.022,.012);line(-.024,.243,.024,.243)
    a.text(('BLOOMSBURY','UCL','GOWER STREET','LONDON')[variant],0,-.042,-h*.357,.036*w,ink)
    a.b(0,-.056,0,w,.007,h,'clearPane','Frame glass')


def food_range():
    f=Frame()
    for i,m in enumerate(('suTangerine','suMango','suGrass','suJade','suPurple','suBlue')):
        with g.prototype('SU | crisps '+str(i)):
            loft(f,'Pack',m,[(.002,0,0,.056,.014),(.013,0,0,.055,.024),(.066,0,.001,.051,.034),
                (.121,0,.003,.056,.028),(.149,0,.012,.059,.013),(.163,0,.014,.058,.008)],10)
            f.b(0,-.033,.084,.078,.011,.048,'suCream','Product label')
            f.b(0,-.042,.086,.058,.008,.014,m,'Graphic')
            for k in range(2):f.b(0,-.027,.123+.009*k,.084,.007,.005,'suPaper','Header')
            f.b(0,.014,.161,.122,.022,.01,m,'Seam')
    with g.prototype('SU | panini'):
        f.b(0,0,.014,.109,.214,.027,'suPaper','Sleeve')
        for h,m in ((.031,'suElm'),(.055,'suGrass'),(.062,'suCream'),(.068,'suScarlet'),(.087,'suBeech')):
            f.b(0,0,h,.116,.219,.026 if m in ('suElm','suBeech') else .007,m,'Panini',r=.008)
        for i in range(6):f.b(0,-.087+i*.034,.101,.097,.008,.002,'suOak','Toast mark',a=.122)
        f.b(0,0,.105,.117,.079,.007,'suPaper','Wrapper')
    with g.prototype('SU | basket'):
        for y in (-.142,.142):
            for z in (.029,.124):f.b(0,y,z,.488,.009,.009,'suTangerine','Basket rail')
            for k in range(16):f.b((k-7.5)*.031,y,.077,.006,.007,.098,'suTangerine','Wire')
        f.b(0,0,.018,.486,.285,.023,'suTangerine','Tray')
        for j in range(3):
            for k in range(4):f.place('SU | crisps '+str((k//2+j)%6),-.181+k*.121,-.092+j*.081,.032,.041*j,.934)
    with g.prototype('SU | trailing vine'):
        r=Random(741)
        f.c(0,0,.102,.113,.194,'suOak','Pot',10,.143)
        f.c(0,0,.201,.133,.019,'suBelt','Soil',10)
        for j in range(6):
            x=.18*sin(j*3.18);y=-.224+r.random()*.139;h=r.uniform(.218,.677)
            filament(f,[(0,0,.18),(x,-.041,.309),(x+.031,y,.191),(x-.014,y,.003),(x+.018,y-.079,-h)],.004,'suGrass','Vine',5)
            for i in range(9):
                k=i/9;px=x+.062*(-1)**i;py=y-.079*k;z=.161-h*k
                a=r.random()*tau
                f.rod((x,py,z+.071),(px,py,z+.061),.003,'suGrass','Leaf stem',5)
                g.mesh('Leaf',[(px,py,z+.087),(px+.034*cos(a),py+.038*sin(a),z+.034),
                        (px-.022,py,z-.017),(px-.042*cos(a),py-.036*sin(a),z+.037),
                        (px,py-.023,z+.029)],[(u,(u+1)%4,4)for u in range(4)],r.choice(('suGrass','suJade','suOlive')))
    with g.prototype('SU | grinder'):
        f.b(0,0,.053,.236,.302,.104,'suBlack','Foot',r=.022)
        f.b(0,.079,.262,.187,.164,.347,'suLead','Motor',r=.037)
        f.c(0,.056,.467,.123,.129,'suBlack','Collar',14)
        f.c(0,.057,.659,.106,.251,'clearPane','Hopper',16,.182)
        f.c(0,.057,.612,.099,.158,'suBelt','Beans',14,.141)
        for k in range(11):f.bulb(.111*cos(k*2.4),.057+.117*sin(k*2.4),.693,(.022,.014,.007),'suBrown','Bean',6)
        f.c(0,.057,.799,.19,.029,'suBlack','Lid')
        f.b(0,-.073,.394,.16,.151,.135,'suBlack','Chute')
        f.c(0,-.128,.296,.046,.09,'suSteel','Nozzle',9,.054)
        for k in (-1,1):f.b(k*.047,-.098,.188,.023,.169,.019,'suSilver','Fork')

def gordons():
    g.group(U+'03 / Gordon’s Café · chilled food, retail island and tiles')
    food_range()
    f=A
    # Slatted grab-and-go shelves at standing height leave a two-sided queue.
    a=f.sub(8.817,5.642,.026)
    for y in (-.279,.279):
        for z in (.062,1.102):a.b(0,y,z,4.027,.033,.031,'suTangerine','Island rail')
        for i in range(9):a.b(-1.99+i*.497,y,.573,.027,.034,1.058,'suTangerine','Return')
    for k in range(8):
        x=(k-3.5)*.492
        a.place('SU | basket',x,.046,.044,.0)
        a.b(x,0,.414,.479,.448,.026,'suAsh','Slanted shelf')
        a.b(x,0,.721,.479,.448,.028,'suAsh','Shelf')
        for b in range(3):
            a.place('SU | panini',x+(b-1)*.133,.064,.429,.012*b)
            a.place('SU | crisps '+str((k+b//2)%6),x+(b-1)*.126,.043,.737,-.037*b)
        a.b(x,.224,.738,.481,.019,.042,'suTangerine','Price rail')
        a.b(x,.239,.741,.137,.011,.031,'suPaper','Shelf ticket')
    a.b(0,-.236,.678,3.924,.023,.716,'suPaper','Island backing')
    a.b(0,0,1.102,4.013,.579,.037,'suTangerine','Top')
    for i in range(10):a.b(-1.998,-.248+i*.056,.56,.014,.006,.989,'suTangerine','Mesh')
    for i in range(20):a.b(-1.995,0,.067+i*.053,.009,.519,.008,'suTangerine','Mesh')
    for i in range(4):
        # Chiller reveal and grilles, graphics above each bay.
        x=6.942+i*1.859
        b=f.sub(x,8.043)
        for k in range(9):b.b(0,.001,.049+k*.028,1.777,.037,.014,'suBrown','Louvre')
        b.b(0,.003,2.633,1.813,.073,.483,'suTeal' if i==3 else 'suTangerine','Crown')
        b.text(('Food and Drink','Sandwiches','Fresh today','Meal Deals')[i],0,-.041,2.603,.132,'suPaper')
        for x0 in(-.91,.91):b.b(x0,.01,1.738,.036,.054,3.073,'suTangerine','Powder-coated rail')
        for k in range(4):
            for h in (.0,.417):
                b.b(0,.067,.358+.354*k+h*.041,1.689,.011,.04,'suSilver','Fridge edge')
        # Illustration panels above the chilled strip use modelled enamel inlay.
        for j in range(2):
            c=b.sub((j-.5)*.873,.004,2.979)
            c.b(0,.031,0,.824,.05,.278,('suCream','suBlack','suPale')[(i+j)%3],'Graphic panel')
            for k in range(4):
                a=(k-1.5)*.185
                c.rod((a,-.002,.004),(a,-.017,.004),.087,('suMango','suGrass','suScarlet','suOak')[(k+i)%4],'Fruit',12)
                c.rod((a,-.019,.004),(a,-.026,.004),.059,('suCitrus','suJade','suCream','suElm')[(k+i)%4],'Slice',11)
                c.b(a,-.037,.004,.014,.009,.084,'suPaper','Core')
        if i in (0,2,3):b.place('SU | trailing vine',-.226,-.059,2.893)
    # White tile counter with return to the rear menu wall.
    b=f.sub(12.412,5.893,0,-pi/2)
    u.food_counter(b,3.966,'suBlack','suPaper')
    b.b(0,-.083,1.165,2.056,.499,.359,'clearPane','Food case')
    b.b(0,-.089,1.362,2.119,.537,.028,'suSilver','Top')
    for t in(-1,1):b.b(1.036*t,-.321,1.169,.029,.029,.394,'suSilver','Front stile')
    for i in range(11):
        b.place('SU | panini',(i-5)*.174,-.134,.999)
        b.b((i-5)*.174,-.269,1.037,.103,.012,.066,'suPaper','Ticket')
    for i in range(4):b.place('SU | crisps '+str(i),1.201+i*.159,-.061,1.003)
    u.till(b,-1.491,.029,.989)
    g.group(U+'03 / Gordon’s Café · coffee equipment and service wall')
    c=f.sub(13.546,5.107,0,-pi/2)
    c.b(0,.067,1.617,7.879,.112,3.241,'suPaper','Ceramic wall')
    for i in range(28):
        for j in range(6):c.b((i-13.5)*.277,-.012,.263+.213*j, .27,.047,.206,'suTile','Glazed tile',r=.005)
    c.b(.424,-.061,2.249,4.496,.066,1.231,'suBlack','Dark board')
    c.text('GORDON’S  /  COFFEE',.407,-.108,2.676,.196,'suPaper')
    for j,(t,k) in enumerate((('Espresso','suGold'),('Americano','suBlue'),('Flat white','suCitrus'),('Filter','suTangerine'))):
        a=c.sub(-1.159+j*1.061,-.108,2.128)
        a.text(t,0,-.022,-.252,.104,'suPaper')
        a.section([(-.116,.137),(.116,.137),(.089,-.101),(-.089,-.101)],-.024,-.01,k,'Cup graphic')
        a.b(0,-.023,.149,.26,.022,.038,'suPaper','Lid')
        for n in range(3):a.b(0,-.037,.028-.024*n,.138-n*.012,.014,.009,'suPaper','Pattern')
        for side in (-1,1):
            for r in range(3):
                xp=side*.313;h=.106-r*.087
                a.b(xp,-.038,h,.216-.039*(r%2),.01,.009,'suPaper','Chalk')
        for r in range(5):
            t=tau*r/5
            a.rod((.32+.042*cos(t),-.013,-.197+.042*sin(t)),(.32+.042*cos(t),-.025,-.197+.042*sin(t)),.019,'suCream','Bloom',7)
    b=f.sub(9.546,.747,0,pi)
    b.b(0,0,.479,7.038,.645,.867,'suAsh','Low cabinet')
    b.b(0,.016,.918,7.076,.712,.067,'suPaper','Worktop')
    for i in range(10):
        x=(i-4.5)*.689
        b.b(x,-.33,.482,.682,.026,.793,'suBirch','Cabinet facing')
        b.b(x+.227,-.358,.801,.138,.021,.021,'suSteel','Handle')
    for v in(-1,1):
        b.c(v*.294,0,1.14,.127,.373,'suSilver','Vacuum urn',13)
        b.c(v*.294,0,1.328,.131,.049,'suBlack','Lid',13,.089)
        b.b(v*.294,-.14,1.169,.117,.027,.16,'suNavy','Label')
    for i in range(5):
        x=-1.955+i*.213
        b.b(x,0,1.082,.147,.128,.248,('suDark','suTeal','suGold','suBlue','suScarlet')[i],'Tea tin')
        b.b(x,-.071,1.091,.106,.017,.098,'suCream','Artwork')
    c=f.sub(9.506,3.418,0,pi)
    for x in(1.831,.762):
        c.b(x,.66,.941,.543,.402,.083,'suPaper','Service wing')
        c.b(x,.594,.469,.374,.281,.906,'suCoal','Base')
        c.place('SU | grinder',x,.552,.991,pi)
        for sign0 in (-1,1):
            d=c.sub(x+.185*sign0,.571,.979)
            d.c(0,0,.067,.054,.119,'suSilver','Milk jug',12,.047)
            d.c(0,0,.126,.039,.004,'suPaper','Milk',12)
            filament(d,[(.035*sign0,.002,.112),(.074*sign0,.003,.101),(.077*sign0,.004,.044),(.043*sign0,.006,.044)],.005,'suSteel')
    # Facing the counter, a pair of illustrated coffee cards and a tiled dado.
    d=f.sub(5.939,2.943,0,pi/2)
    for j in range(15):
        for i in range(6):
            d.b(-2.123+j*.297,-.009,.109+i*.221,.29,.042,.214,'suTile','Crackle tile',r=.004)
    d.b(-.04,-.016,1.344,4.527,.056,.044,'suSilver','Tile bead')
    for i in range(3):
        v=d.sub(-1.379+i*1.196,-.034,2.079)
        v.b(0,0,0,.862,.061,1.138,'suBlack','Print frame')
        v.b(0,-.032,0,.811,.018,1.085,'suCream','Paper')
        v.b(0,-.043,.073,.751,.006,.867,('suNavy','suTangerine','suGrass')[i],'Ink')
        for j in range(5):
            h=.288-.092*j
            x=-.22+j*.077
            v.rod((x,-.049,h),(x,-.055,h),.123,'suCitrus'if j%2==0 else 'suCream','Coffee cherry',19)
            filament(v,[(x-.041,-.058,h+.092),(x-.031,-.058,h+.042),(x+.016,-.058,h-.03),(x+.039,-.058,h-.086)],.007,'suBelt')
        v.text(('Gordon’s','Coffee','Tea')[i],0,-.062,-.443,.106,'suBlack')
    for x in(-1.951,1.599):
        d.b(x,-.025,.48,.067,.111,.967,'suSilver','Guard')
    # Original house graphics. A stamped paper band holds small baskets.
    d=f.sub(8.829,5.642,1.154,pi)
    for j in range(4):
        x=(j-1.5)*.959
        d.b(x,.031,.008,.83,.357,.024,'suAsh','Birch tray')
        for k in range(6):
            d.place('SU | crisps '+str((j+k//3)%6),x-.304+.121*k,.027,.025,.01*k)
        d.b(x,-.135,.048,.813,.016,.062,'suTangerine','Tray fascia')
        d.b(x,-.147,.047,.246,.011,.053,'suCream','Ticket')
        d.text(('Sea salt','Chilli','Pepper','Paprika')[j],x,-.155,.047,.039,'suBlack')
    c.b(2.373,.629,.616,.588,.411,1.185,'suSilver','Cup dispenser')
    for j in range(3):
        for i in range(j+4):c.c(2.194+j*.151,.536,1.281+.031*i,.045,.119,'suPaper','Nested cup',9,.056)
    c.b(3.351,0,.462,.438,.548,.886,'suGrey','Recycling')
    c.b(3.351,0,.911,.462,.556,.063,'suBlue','Trim')
    c.b(3.351,0,.946,.293,.397,.011,'suBlack','Slot')
    # Lightweight overhead orange mesh with trailing planting and black lamps.
    a=f.sub(9.508,3.322,0,pi)
    for j in range(10):
        a.b(0,-.229,2.285+j*.068,6.257,.006,.009,'suTangerine','Mesh')
    for i in range(97):a.b(-3.108+i*.064,-.229,2.59,.009,.009,.629,'suTangerine','Mesh')
    a.b(.732,-.251,2.605,1.454,.047,.622,'suTangerine','Fascia')
    a.text('Collect',.732,-.281,2.585,.242,'suBlack')
    for x in (-2.511,-.367,2.545):a.place('SU | trailing vine',x,-.278,2.44)
    for x in (-2.246,.086,2.247):
        f.b(9.66+x,4.51,3.292,.123,7.614,.139,'suPaper','Soffit rib')
        f.c(9.716+x,4.119,3.145,.074,.212,'suBlack','Track light')
    for y in (5.255,6.737):
        f.b(9.634,y,3.247,6.47,.123,.106,'suBlack','Track')
        for j in range(5):f.place('SU theatre lamp',6.438+1.56*j,y,3.103)
    f.light('SU | Gordon chiller',(9.733,7.404,2.841),89,5.741,.542,(9.406,8.409,1.017),(.821,.914,1))
    f.light('SU | Gordon counter',(9.056,4.41,2.561),84,3.732,.74,(9.087,3.114,1.332),(1,.92,.759))
    for i,n,e,t,l in (
        (1521,'Food and Drink',(6.222,6.101,1.594),(11.913,5.452,1.712),20),
        (1522,'Coffee service',(10.458,4.661,1.558),(7.917,3.368,1.333),26),
        (1523,'Fresh counter',(10.081,6.983,1.553),(12.411,5.731,1.62),23),
        (1524,'Refrigerated shelves',(11.399,6.994,1.526),(8.169,8.303,1.595),22),
        (1525,'Coffee grinders',(9.518,1.911,1.538),(7.899,3.094,1.314),26),
        (1526,'Retail island',(10.962,7.387,1.341),(8.242,5.862,.794),24)):
        f.shot(i,'Gordon’s Café | '+n,e,t,l)
    f.walk('Gordon’s Café • browse, order and collect',[(x,y,.022)for x,y in ((6.889,6.522),(9.566,6.595),(11.289,6.415),(11.409,5.464),(11.348,4.872),(10.621,4.611),(8.258,4.603),(6.568,4.637),(6.312,5.348),(6.275,6.376),(5.135,6.557))])

