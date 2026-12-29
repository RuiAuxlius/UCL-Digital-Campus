"""Public catering at IOE. The green food market on the raised concourse
and the oak reception cafe are separate venues on different levels."""
from learn_parts import *
import ioe_arch as io
from ioe_arch import L4

A=Frame(z=.064);F=Frame()
C=Frame(362.547,227.553,.064,pi)
def layer(name):io.edu('08 • '+name)

def goods():
    f=Frame()
    for j,m in enumerate(('bwGrape','bwBottle','bwUmber','bwSky')):
        with g.prototype('IOE | drink '+str(j)):
            f.c(0,0,.088,.039,.176,m,'Bottle',10)
            f.c(0,0,.185,.039,.034,m,'Shoulder',10,.016)
            f.c(0,0,.224,.016,.044,m,'Neck',9)
            f.c(0,0,.25,.019,.015,'bwHoney','Cap',9)
            f.c(0,0,.104,.04,.083,('stLinen','bwTangerine','bwHoney','bwWool')[j],'Label',10)
            for z in(.088,.098):f.c(0,0,z,.041,.006,'stIvory','Lettering',10)
    with g.prototype('IOE | wedge'):
        f.section([(-.062,0),(.062,0),(-.062,.137)],-.074,.074,'bwPale','Rye bread')
        f.section([(-.068,0),(.061,0),(-.068,.122)],-.038,-.018,'bwPine','Salad')
        f.section([(-.064,0),(.062,0),(-.064,.152)],-.02,.024,'bwCanvas','Sleeve')
        f.b(-.067,-.006,.083,.008,.088,.099,'stSnow','Ingredient card')
    with g.prototype('IOE | breakfast'):
        f.b(0,0,.022,.213,.147,.044,'bwUmber','Salad carton')
        for i in range(8):
            f.bulb((i%4-1.5)*.043,(i//4-.5)*.042,.051,(.03,.031,.019),('bwPine','bwGreen','bwColour','bwTangerine')[i%4],'Salad',5)
        f.b(0,0,.037,.056,.149,.074,'bwCanvas','Sleeve')
        f.b(0,-.071,.038,.042,.009,.036,'stSnow','Ticket')
    with g.prototype('IOE | prep tray'):
        f.b(0,0,.018,.641,.351,.036,'stPewter','Breakfast tray',r=.006)
        for i in range(6):
            for j in(-1,1):
                x=(i-2.5)*.099
                f.c(x,j*.078,.084,.042,.095,'bwCaramel'if i%3 else'bwUmber','Cake',9,.054)
                f.bulb(x,j*.078,.125,(.054,.053,.033),'bwPale' if i%3 else'bwWalnut','Crust',7)
    with g.prototype('IOE | espresso machine'):
        f.b(0,0,.065,.762,.453,.102,'bwIron','Machine base',r=.013)
        f.b(0,.162,.277,.752,.128,.334,'bwPewter','Steel back')
        f.b(0,0,.398,.796,.461,.151,'bwIron','Chrome surround',r=.023)
        for i in range(3):
            x=(i-1)*.204
            f.c(x,-.113,.281,.048,.097,'stPewter','Group',9)
            f.rod((x,-.132,.254),(x+.086,-.289,.277),.017,'bwIron','Handle',8)
            f.c(x,-.125,.166,.044,.096,'stSnow','Cup',10,.053)
            f.c(x,-.125,.219,.043,.008,'bwUmber','Coffee',10)
            for s in range(3):f.b(x+(s-1)*.046,-.235,.41,.035,.011,.03,'bwArc','Key')
            f.c(x,.066,.529,.043,.102,'stSalt','Cup',10,.05)
            for z in range(3):f.c(x,.066,.576-.022*z,.051,.006,'stSnow','Rim',10)
        for j in range(16):f.b(-.364+j*.048,-.104,.122,.019,.231,.011,'stPewter','Drainer')
    with g.prototype('IOE | pie'):
        f.c(0,0,.019,.166,.038,'bwPale','Dough',14)
        f.c(0,0,.041,.144,.009,'bwTangerine','Tomato',14)
        for i in range(14):
            t=tau*i*.617;r=.036+.087*(i%5)/5
            f.c(r*cos(t),r*sin(t),.049,.024,.012,('stPaper','bwLeaf','bwColour','bwPale')[i%4],'Topping',8)
    with g.prototype('IOE | cafe chair'):
        for s in(-1,1):
            for v in(-1,1):f.bar((s*.202,v*.218,.02),(s*.199,v*.196,.426),.031,.037,'bwBeech','Leg')
            f.bar((s*.198,.197,.4),(s*.212,.235,.836),.033,.041,'bwBeech','Back')
        f.b(0,.224,.718,.432,.044,.219,'bwBeech','Backrest',r=.016)
        f.b(0,0,.416,.451,.44,.047,'bwBeech','Frame')
        f.b(0,0,.452,.424,.418,.044,'bwTweed','Seat pad',r=.023)
    with g.prototype('IOE | chiller'):
        f.b(0,.316,1.152,1.584,.091,2.312,'bwIron','Black backing')
        for s in(-1,1):f.b(s*.767,0,1.144,.049,.667,2.317,'stSteel','Upright')
        for j in range(7):f.b(0,-.282,.054+j*.037,1.511,.137,.023,'stPewter','Vent')
        f.b(0,-.012,2.181,1.545,.706,.204,'bwAluminium','Header')
        f.b(0,-.287,2.069,1.437,.073,.026,'opalGlow','Recess light')
        for j in range(5):
            z=.391+j*.337
            f.b(0,0,z,1.515,.629,.027,'stSteel','Shelf')
            f.b(0,-.304,z+.043,1.509,.037,.087,'bwAluminium','Label strip')
            for i in range(6):f.b((i-2.5)*.238,-.329,z+.045,.146,.014,.046,'stSalt','Price ticket')
            if j<2:
                for i in range(13):f.place('IOE | drink '+str((i//3+j)%4),(i-6)*.107,-.184,z+.022)
            elif j<4:
                for i in range(8):f.place('IOE | wedge',(i-3.5)*.175,-.164,z+.026,pi/2)
            else:
                for k in range(3):
                    for i in range(6):f.place('IOE | breakfast',(i-2.5)*.229,-.143,z+.018+k*.079)
    with g.prototype('IOE | terminal'):
        f.b(0,0,.029,.215,.237,.052,'bwIron','Base')
        f.c(0,.034,.179,.025,.239,'stSteel','Stand')
        f.b(0,.031,.296,.417,.062,.228,'bwBlack','Register',r=.012)
        f.b(0,-.009,.297,.375,.024,.197,'bwDoor','LCD')
        for i in range(4):f.b(0,-.024,.352-i*.038,.263-.024*i,.009,.008,'stIvory','Display')

def cafe():
    layer('IOE Café / blond ash service counter')
    # Enter from Bedford Way, then turn right. Hot drinks on the return,
    # stainless chilled cabinets and terracotta banquettes by the windows.
    f=C
    A.b(362.374,229.046,.009,13.827,8.473,.019,'bwFloor','Mottled terrazzo')
    f.b(0,2.847,1.754,13.224,.135,3.49,'stIvory','Wall')
    f.b(6.385,.731,1.724,.184,4.292,3.45,'bwBeech','Side')
    f.b(0,2.679,.568,9.91,.651,1.057,'bwBeech','Backbar')
    f.b(0,2.642,1.121,10.034,.732,.063,'bwBlack','Worktop')
    for j in range(13):
        f.b((j-6)*.742,2.328,.539,.737,.045,.941,'bwBeech','Slab doors')
        f.b((j-6)*.742+.315,2.282,.862,.021,.053,.18,'bwIron','Handle')
    for k in (-1,1):f.place('IOE | espresso machine',-.731+k*1.439,2.537,1.155)
    for i in range(4):
        x=1.488+i*.223;f.c(x,2.572,1.317,.082,.308,('bwBeech','bwTangerine','bwOcean','bwWool')[i],'Tea tin',10)
        f.c(x,2.572,1.471,.086,.018,'bwPewter','Lid',10)
    for i in(-1,1):
        x=4.102+i*.798
        f.place('IOE | chiller',x,-.295,.023)
    for x in(2.432,5.767):f.b(x,-.295,1.311,.101,.814,2.625,'bwBeech','Reveal')
    f.b(4.098,-.292,2.452,3.423,.832,.312,'bwBeech','Recess')
    # Planed oak counter with the off-square nose shown in the survey photos.
    p=[(-5.264,-.783),(.856,-.783),(1.792,-.127),(1.792,.41),(-5.264,.409)]
    f.slab(p,.067,.979,'bwBeech','Servery')
    f.slab([(x*1.008,y*1.059)for x,y in p],.976,1.037,'bwBlack','Black laminate')
    for i in range(9):f.b(-5.169+.735*i,-.792,.519,.009,.011,.889,'bwWalnut','Joint')
    f.b(-2.362,-.699,1.234,4.433,.128,.403,'bwGraphite','Raised rail')
    f.b(-2.356,-.713,1.441,4.48,.191,.036,'bwBlack','Shelf')
    f.place('IOE | terminal',-.754,-.212,1.044)
    for x in(.209,.912):f.place('IOE | prep tray',x,-.354,1.039)
    for x in(-.309,.631,1.198):
        f.c(x,-.016,1.13,.148,.079,'stSnow','Footed stand',14,.102)
        f.c(x,-.016,1.189,.167,.038,'stSnow','Cake plate',14)
        f.c(x,-.016,1.263,.138,.137,'bwCaramel','Cake',14)
        f.c(x,-.016,1.346,.142,.026,'stPaper','Icing',14)
        f.bulb(x,-.016,1.286,(.165,.166,.189),'clearPane','Dome',9)
    for x in (-4.329,-2.854):
        f.place('Institute • trailing ivy',x,-.689,1.437,.136,.74)
        for j in range(4):
            f.c(x+.231+.072*j,-.717,1.536,.041,.137,'stSnow','Cup',8,.049)
    # Woven snack basket and labels at the handover end.
    a=f.sub(.007,-.669,1.044)
    a.b(0,0,.018,.518,.172,.032,'bwWalnut','Basket base')
    for j in range(9):
        a.b((j-4)*.063,-.085,.064,.014,.014,.102,'bwWalnut','Stake')
    for j in range(4):
        a.b(0,-.092,.032+j*.021,.522,.014,.016,'bwCaramel','Wicker')
        q=a.sub((j-1.5)*.118,-.007,.107,(j-.5)*.054)
        q.b(0,0,.025,.109,.051,.178,('bwTweed','bwSky','bwFir','bwHoney')[j],'Snack bag')
        q.b(0,-.028,.056,.083,.009,.035,'stSalt','Label')
        q.b(0,-.029,.018,.061,.006,.009,'bwBlack','Line')
        q.b(0,0,.127,.111,.026,.027,'bwWalnut','Fold')
    for x in (-.941,.528,1.185):
        a=f.sub(x,-.581 if x<.965 else -.372,1.044)
        a.b(0,0,.005,.132,.044,.011,'bwPewter','Foot')
        a.b(0,0,.049,.114,.009,.082,'bwIron','Card')
        for z in(.048,.071):a.b(0,-.006,z,.084,.004,.005,'stSalt','Lettering')
    for j,t in enumerate(('Morning','Hot drinks','Lunch','Bakery')):
        x=-4.287+j*1.807
        a=f.sub(x,2.756,2.336)
        a.b(0,0,0,1.79,.052,.793,('bwHoney','stSalt','stIvory','bwTweed')[j],'Menu')
        a.text(t,0,-.032,.212,.143,'bwOcean'if j!=3 else'stSnow')
        for k in range(4):a.b(-.238,-.038,.031-k*.089,.598+k%2*.179,.007,.012,'bwWalnut','Menu line')
        a.c(.477,-.091,-.131,.119,.247,'stIvory'if j%2==0 else 'bwOcean','Cup icon',10,.154)
    f.b(-2.121,-1.016,2.754,5.414,.157,.409,'bwBeech','Pendant')
    f.text('IOE    /    Café',-2.118,-1.101,2.764,.244,'bwBlack')
    for x in(-4.517,.277):f.c(x,-1.012,3.213,.012,.549,'bwIron','Wire',6)
    f.light('IOE • cake counter',(-1.146,-1.327,2.94),97,3.614,.716,(-1.19,-.127,1.089),(1,.872,.729))
    layer('IOE Café / window banquettes')
    f=A
    for j,x in enumerate((358.006,361.757,365.454,368.813)):
        if j<3:
            f.b(x,232.835,.224,3.613,.615,.413,'bwBeech','Bench')
            f.b(x,232.837,.462,3.589,.613,.084,'bwTweed','Cushion',r=.031)
            f.b(x,233.114,.694,3.582,.107,.649,'bwTweed','Backrest',r=.038)
        a=f.sub(x,231.848,.021)
        a.b(0,0,.746,2.661,.799,.047,'bwBeech','Table',r=.012)
        for s in (-1,1):
            a.c(s*.736,0,.374,.053,.718,'bwIron','Pedestal')
            a.c(s*.736,0,.022,.244,.035,'bwIron','Foot',12)
        for i in (-1,0,1):a.place('IOE | cafe chair',i*.772,-.759,.0,pi)
        if j==3:
            for i in(-1,0):a.place('IOE | cafe chair',i*.772,.759)
        if j==2:
            a.b(0,0,.801,.351,.219,.037,'bwTangerine','Tray')
            a.place('IOE | wedge',.06,0,.819);a.place('IOE | drink 2',-.123,0,.819)
    for x in (358.035,362.682,366.494):
        A.light('IOE • windows',(x,231.197,3.081),58,2.225,1.542,None,(1,.94,.894))
    f.shot(960,'IOE Café | collection and drinks',(360.163,230.469,1.616),(363.149,227.397,1.553),20)
    f.shot(961,'IOE Café | chilled breakfast',(359.932,230.725,1.608),(358.982,227.572,1.318),22)
    f.shot(962,'IOE Café | window seats',(363.71,229.621,1.621),(367.569,232.221,1.075),23)
    f.walk('IOE Café | Bedford Way to the café',[(372.374,241.037,.021),(372.374,235.077,.009),
        (372.373,231.287,.01),(371.775,229.829,.02),(370.331,229.577,.02),(366.818,229.716,.02),
        (362.637,229.734,.02),(359.084,229.681,.02),(357.536,229.878,.02),(356.172,230.147,.02)])


START=160.98;END=207.465
def grade(y):return .094+(L4-.094)*min(1,max(0,(y-START)/(END-START)))
def ramp(x,X,y,Y,m='bwPavement'):
    base=-.084
    g.mesh('Paved deck',[(u,v,h)for top in (False,True) for u,v in ((x,y),(X,y),(X,Y),(x,Y))for h in (grade(v) if top else base,)],g.CUBE,m)
    n=round((X-x)/.633);q=round((Y-y)/.625)
    for i in range(n+1):
        a=x+i*(X-x)/n
        F.bar((a,y,grade(y)+.002),(a,Y,grade(Y)+.002),.009,.004,'bwTrim','Joint')
    for i in range(q+1):
        p=y+i*(Y-y)/q
        F.b((x+X)/2,p,grade(p)+.002,X-x,.008,.004,'bwTrim','Joint')
    # Slightly different slabs across the sloping plane without a staircase.
    for i in range(n*q//8):
        j=(i*13+17)%n;k=(i*11+j*13)%q
        u=x+(j+.5)*(X-x)/n;v=y+(k+.5)*(Y-y)/q
        f=F.sub(u,v)
        r=(Y-y)/q*.482
        f.bar((0,-r,grade(v-r)+.004),(0,r,grade(v+r)+.004),(X-x)/n*.974,.004,'bwUmber' if i%3 else 'bwFloor','Repair')

def market_case(f,w,i):
    f.b(0,.29,.428,w,.636,.856,'bwGreen','Counter')
    f.b(0,.273,.902,w,.692,.079,'bwIron','Top')
    f.b(0,.001,.575,w,.086,.558,'bwFir','Front')
    for j in range(17):f.b((j-8)*w*.058,-.056,.518,.014,.016,.679,'bwGreen','Groove')
    for k in range(4):
        x=(k-1.5)*w*.219
        f.b(x,.059,1.002,.633,.311,.151,'bwAluminium','Serving pan',r=.014)
        f.b(x,.051,1.078,.596,.276,.021,'bwCopper','Gratin')
        for n in range(6):
            f.bulb(x+(n-2.5)*.093,.052,1.101,(.056,.099,.035),('bwTangerine','bwPine','stOcher','bwPale')[(i+k+n)%4],'Food',5)
    f.b(0,-.112,1.206,w,.012,.497,'clearPane','Guard')
    for j in(-1,0,1):
        f.c(j*w*.483,-.115,1.201,.013,.526,'bwPewter','Stanchion',7)
    f.b(0,.033,1.442,w,.317,.02,'clearPane','Service guard')
    f.b(0,.283,1.454,w,.029,.048,'bwAluminium','Lamp housing')
    f.b(0,.282,1.425,w-.201,.016,.021,'opalWarm','Lamp')
def outlet(f,i):
    w=(4.537,3.819,4.418)[i];h=w*.5
    m=('bwGreen','bwOlive','bwFir')[i]
    f.b(0,1.199,-.262,w+.144,2.692,.538,'bwTrim','Support')
    f.b(0,1.232,.023,w,2.541,.093,'bwLinoleum','Inside floor')
    f.b(0,2.415,1.247,w,.131,2.485,'bwSlab','Back wall')
    for s in (-1,1):
        u=h*s
        f.b(u,1.194,2.365,.096,2.591,.581,m,'Head')
        f.b(u,1.981,1.021,.094,.984,2.112,m,'Return')
        f.b(u,.169,1.044,.094,.457,2.102,m,'Return')
        f.b(u,1.006,1.044,.037,1.167,2.084,'bwIron','Door surround')
        f.b(u+.026*s,1.006,1.123,.016,.909,1.796,'bwGlass','Inset')
        f.b(u+.072*s,.616,1.112,.041,.089,.278,'bwAluminium','Pull')
        f.b(s*(h-.173),-.021,1.256,.396,.208,2.476,m,'Corner post')
        for q in range(12):f.b(s*(h+.05),.101+q*.205,.976,.026,.016,1.879,'bwFir','Panel seam')
    f.b(0,1.18,2.631,w+.184,2.672,.112,'bwIron','Cap')
    f.b(0,.019,2.358,w+.152,.191,.641,m,'Fascia')
    f.b(0,.009,.571,w,.176,1.047,m,'Panel')
    market_case(f,w-.729,i)
    # Two canvas folds and the projecting aluminium hatch.
    f.bar((0,-.101,2.194),(0,-1.197,2.001),w-.411,.066,'bwPine','Hatch')
    # bar() uses the first local dimension perpendicular to the run.
    for s in(-1,1):
        x=s*(h-.282)
        f.rod((x,-.109,1.662),(x,-1.092,2.014),.017,'bwPewter','Stay')
    for j in range(25):
        f.b((j-12)*(w-.494)/25,-1.206,1.946,(w-.49)/25,.037,.115,'bwFir','Valance')
    f.b(0,-.127,.811,w-.822,.064,.321,m,'House name')
    f.text('canteen on the concourse',0,-.175,.808,.162,'stIvory')
    f.text('canteen on the concourse',-.197,-.092,2.394,.204,'stIvory')
    f.b(h-.277,-.111,2.418,.466,.029,.302,'bwLight','Sign')
    f.text('UCL',h-.274,-.136,2.416,.151,'bwPine')
    f.b(0,2.048,.569,w-.279,.626,1.021,'bwPewter','Prep')
    f.b(0,2.043,1.072,w-.223,.732,.051,'bwIron','Counter')
    f.b(0,2.372,1.712,w-.391,.096,1.174,'bwIron','Back board')
    f.text(('Street food','Lunch','Fresh today')[i],0,2.286,1.943,.196,'stSnow')
    for q in range(3):
        f.b(0,2.304,1.729-.109*q,1.483+.184*q,.056,.019,'stSnow','Rule')
    f.place('IOE | terminal',h-.571,.139,1.145)
    f.place('IOE | prep tray',-.367,2.032,1.105)
    for u in range(4):f.place('IOE | drink '+str(u),1.103+u*.11,1.98,1.102)
    for s in(-1,1):
        x=s*(h+.309)
        f.b(x,-.316,.239,.577,.524,1.146,'bwPewter','Timber bin',r=.011)
        for k in range(7):f.b(x-.245+k*.08,-.583,.242,.051,.019,1.116,'bwSlab','Slat')
        f.b(x,-.308,.838,.632,.581,.041,'bwWalnut','Top')
        f.b(x,-.306,.859,.29,.249,.021,'bwIron','Slot')
    f.b(0,1.864,2.481,w-.588,.176,.054,'opalWarm','Task strip')
    f.light('IOE • food preparation',(0,1.696,2.426),57,2.568,.42,(0,2.213,1.463),(1,.886,.714))
    f.light('IOE • market hatch',(0,.417,1.964),44,2.393,.462,(0,-.114,.871),(1,.857,.677))

def concourse():
    layer('Thornhaugh Street / inclined pedestrian concourse')
    ramp(375.956,380.988,START,172.543)
    ramp(358.854,385.222,172.543,END)
    F.b(371.986,208.253,L4-.238,35.498,1.672,.476,'bwPavement','Arrival')
    F.b(371.998,208.249,1.671,35.469,1.599,3.477,'bwSlab','Fascia')
    # The west return has two short flights and a connection to the lower walk.
    for x,y,Y in ((375.977,START,172.523),(380.946,START,172.523),(358.893,175.579,202.17),(385.161,175.639,207.477)):
        F.balustrade(x,y,x,Y,grade(y),grade(Y),'bwIron')
        F.bar((x,y,grade(y)+.096),(x,Y,grade(Y)+.096),.139,.191,'bwSlab','Curb')
    for x,X in ((358.89,375.924),(380.977,385.221)):
        F.balustrade(x,172.61,X,172.61,grade(172.61),grade(172.61),'bwIron')
    for x,X in ((355.029,358.837),(385.214,388.128)):
        N=7
        for i in range(N):
            u=x+(X-x)*(i+.5)/N;h=(i+1 if x<360 else N-i)*grade(174.001)/N
            F.b(u,174.074,h/2,(X-x)/N,2.965,h,'bwSlab','Side access')
        for s in (-1,1):F.balustrade(x,174.063+1.446*s,X,174.063+1.446*s,0 if x<360 else grade(174),grade(174) if x<360 else 0,'bwIron')
    for j in range(12):
        y=202.264+j*.439
        for x,z in ((359.463,(j+1)*L4/24),(361.129,(23-j)*L4/24)):
            F.b(x,y,z*.5,1.636,.438,z,'bwSlab','Return stair')
    # Stone benches at two mapped positions, with open space to either side.
    for x,y in ((360.571,177.293),(360.406,179.026),(375.549,195.203),(371.732,195.076)):
        a=F.sub(x,y,grade(y))
        a.b(0,0,.176,2.971,.549,.437,'bwSlab','Bench')
        for j in range(5):a.b(0,(j-2)*.11,.434,3.015,.096,.061,'bwWalnut','Seat',r=.007)
        for s in(-1,1):a.b(s*1.371,0,.473,.049,.597,.037,'bwIron','Tie')
    layer('Canteen on the Concourse / three food huts')
    for i,y in enumerate((184.244,192.497,200.66)):
        a=F.sub(382.153,y,grade(y)+.214,-pi/2)
        outlet(a,i)
        # Walk-up menu board and a small pot. The graphics are interpretive,
        # without real-time menus, prices or current occupancy claims.
        b=F.sub(379.509,y+1.983,grade(y+1.983),-pi/2)
        b.b(0,0,.625,.816,.073,1.183,'bwPewter','Sign frame')
        b.b(0,-.046,.623,.772,.034,1.139,'bwOlive','Sign')
        b.text('open',0,-.082,.743,.222,'stSnow')
        b.text('canteen on the concourse',0,-.074,.475,.05,'stSnow')
        for s in (-1,1):
            b.bar((s*.375,0,1.177),(s*.375,.631,-.04),.036,.053,'stSteel','Folding leg')
            b.bar((s*.375,0,1.177),(s*.375,-.161,-.034),.036,.053,'stSteel','Folding leg')
        if i<2:
            c=F.sub(383.247,y+4.218,grade(y+4.218),-pi/2)
            c.b(0,0,.961,1.834,1.882,2.232,'bwTrim','Service store')
            c.section([(-1,2.024),(0,2.573),(1,2.024)],-1.006,.994,'bwBlack','Pitched roof')
            for s in(-1,1):
                c.b(.404*s,-.964,1.017,.787,.063,1.924,'bwIron','Door')
                c.b(.063*s,-1.031,1.085,.058,.099,.218,'bwAluminium','Handle')
    F.shot(963,'IOE | Canteen on the Concourse',(377.161,178.189,grade(178.189)+1.608),(381.473,191.926,grade(191.926)+1.559),21)
    F.shot(964,'IOE | market stall',(378.896,183.646,grade(183.646)+1.579),(382.611,184.134,grade(184.134)+1.621),23)
    F.shot(965,'IOE | Level 4 entrance',(368.469,198.437,grade(198.437)+1.668),(364.756,209.521,5.938),22)
    F.walk('IOE | Thornhaugh Street to Canteen on the Concourse',[(x,y,grade(y) if y>=START else .068) for x,y in (
        (378.857,158.156),(378.753,161.071),(378.749,172.528),(378.118,175.453),(377.712,179.678),
        (379.144,182.694),(380.096,183.976),(380.924,184.309))])
    F.walk('IOE | market to Level 4 and Newsam entrance',[(x,y,grade(y))for x,y in (
        (380.924,184.309),(380.273,184.841),(378.408,185.388),(377.718,186.014),(377.115,187.438),
        (373.414,191.019),(369.767,193.083),(368.479,194.773),(368.238,196.418),(365.474,204.513),(365.014,207.224),
        (365.018,209.397),(364.961,211.228),(364.217,212.138),(358.783,212.178),(351.703,212.173))])
def build():goods();cafe();concourse()

