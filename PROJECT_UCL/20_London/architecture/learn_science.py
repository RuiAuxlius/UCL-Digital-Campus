"""DMS Watson: Malet Place arrival, ground-floor gallery, subject collections
and the Research Grid. Metric layout adapted to the original 19 campus frame.
"""
from learn_parts import *
import student_science as sc
from student_science import DZ as Z, ENTRY
PALETTE={'watsonScreen':'12375B','watsonClay':'95321F','watsonRuby':'852827','watsonIvory':'eeebe2'}
angle=atan2(.362,-30.433)
F=Frame(155.049-ENTRY*cos(angle),-11.908-ENTRY*sin(angle),0,angle)
def layer(n):g.group(sc.D+n)
def here(z):return F.sub(z=z)
def prepare():
    def mute(fn):
        def study(x,y,z,*args,**kw):
            silent=((z==Z[0] and y>=20)or(z==Z[1] and ((x<13 and y>24)or(x>16 and 25<y<27)))or(z==Z[3] and x>=17 and y>29))
            if not silent:return fn(x,y,z,*args,**kw)
            old=sc.ins
            try:
                sc.ins=lambda *_,**__:None
                fn(x,y,z,*args,**kw)
            finally:sc.ins=old
        return study
    def g_ins(fn):
        def place(n,x,y,z,*a):
            if n.startswith('stack') and y>18:return
            return fn(n,x,y,z,*a)
        return place
    def up_ins(fn):
        def place(n,x,y,z,*a):
            if z==Z[1] and x>16 and y>17.2 and n.startswith(('stack','planter')):return
            return fn(n,x,y,z,*a)
        return place
    def up_slabs(fn):
        def slab(rect,z,holes=(),m='terrazzo',th=.28):
            if z==Z[1]:holes=[*holes,(16.162,18.386,29.916,24.177)]
            return fn(rect,z,holes,m,th)
        return slab
    def up_sign(fn):
        def label(t,x,y,z,*a):
            if Z[1]<z<Z[2] and x>=16 and 17.2<y<24:return
            return fn(t,x,y,z,*a)
        return label
    def up_boxes(fn):
        def box(t,x,y,z,*a,**kw):
            if t=='Shelf label'and Z[1]<z<Z[2] and x>=16 and 17.2<y<24:return
            return fn(t,x,y,z,*a,**kw)
        return box
    def up_lights(fn):
        def pendant(x,y,z,*a,**kw):
            if (Z[1]<z<Z[2] and x<13 and y>24) or (Z[3]<z<Z[4] and x>17 and y>29):return
            return fn(x,y,z,*a,**kw)
        return pendant
    def short(fn):
        def seminar(x,y,w,d,z,h,t):
            if z==Z[0] or z==Z[3]:
                old=sc.ins
                try:
                    sc.ins=lambda *_,**__:None
                    sc.study(x+w/2,y+d*.545,z,0)
                finally:sc.ins=old
                return
            return fn(x,y,w,d,z,h,t)
        return seminar
    def soffits(fn):
        def emit(t,x,y,z,w,d,h,m,*a,**kw):
            if t=='Exposed concrete rib' and x>=15.1:
                for p,q in ((11.644,18.382),(24.184,33.862)):fn(t,x,(p+q)/2,z,w,q-p,h,m,*a,**kw)
                return
            return fn(t,x,y,z,w,d,h,m,*a,**kw)
        return emit
    def service(fn):
        def rod(n,a,b,*args):
            if n=='Services' and a[0]>16 and 18.35<a[1]<24.201:return
            return fn(n,a,b,*args)
        return rod
    replace_during(sc,'library_ground',study=mute,ins=g_ins,seminar=short,b=soffits,rod=service)
    replace_during(sc,'library_room',study=mute,ins=up_ins,slab=up_slabs,seminar=short,sign=up_sign,b=up_boxes,
                   pendant=up_lights,research_grid=lambda _:engineering)
    def keep(x,y,z):
        if z<Z[1] and x>15.5 and 18.22<y<24.315:return False
        if Z[1]<z<Z[2] and x<13.5 and y>24:return False
        if z>Z[4] and y>18:return False
        return True
    def lit(fn):
        def light(x,y,z,*a):
            if keep(x,y,z):return fn(x,y,z,*a)
        return light
    def pipe(fn):
        def rod(t,p,q,*a):
            if keep(*p):return fn(t,p,q,*a)
        return rod
    def fit(fn):
        def emit(t,x,y,z,*a,**kw):
            if keep(x,y,z):return fn(t,x,y,z,*a,**kw)
        return emit
    replace_during(sc,'library_lighting',strip=lit,c=fit,rod=pipe,b=fit,area=fit)
    # Replace duplicate treads/handrails on the U-shaped stairs with a
    # single continuous rail, period panels, floor nosings and brackets.
    def winding(fn):
        def flight(x,*a,**kw):
            if x<5:return fn(x,*a,**kw)
            rod0,c0=sc.rod,sc.c
            try:
                sc.rod=skip('Oval oak rail','Stringer')(rod0)
                sc.c=skip('Upright')(c0)
                return fn(x,*a,**kw)
            finally:sc.rod,sc.c=rod0,c0
        return flight
    replace_during(sc,'library_stair',flight=winding,rod=skip('Varnished grip'))
    # Existing exterior roof geometry is retained.

def engineering(z,h):
    layer('Level 4 / Engineering and technology')
    for y in (8.978,10.804,12.63):
        for x in (3.803,6.306,8.809,11.312):sc.ins('stack %d'%sc.R.randrange(3),x,y,z)
    for x in (3.91,8.069,12.228):sc.study(x,15.907,z,kind=2)
    for j in range(7):
        x=22.424+j*.537
        sc.b('Charging bay',x,10.851,z+1.022,.531,.64,2.041,'scInk')
        for i in range(8):
            sc.b('Laptop door',x,10.514,z+.147+i*.248,.511,.059,.219,'scAsh')
            sc.b('Keyhole',x+.157,10.473,z+.147+i*.248,.062,.027,.053,'scGunmetal')

def fixtures():
    f=Frame()
    with g.prototype('Watson | all-in-one'):
        f.b(0,.076,.011,.244,.197,.022,'stDark','Foot')
        f.b(0,.117,.164,.102,.049,.289,'stSteel','Stem')
        f.b(0,.052,.329,.536,.062,.336,'stDark','Display bezel',r=.012)
        f.b(0,.017,.337,.503,.011,.296,'stCobalt','Screen')
        f.b(0,.009,.463,.494,.005,.032,'stTeal','Title bar')
        f.b(.064,.008,.335,.289,.005,.194,'stSnow','Document')
        for i in range(7):
            f.b(.046,.003,.391-i*.019,.219 if i%3 else .152,.003,.004,'stPewter','Text line')
        for i in range(3):f.b(-.148,.004,.401-i*.051,.087,.005,.039,'stAqua','Thumbnail')
        f.b(.143,.012,.18,.042,.003,.008,'stPewter','Logo')
        f.b(0,-.226,.011,.413,.137,.017,'stDark','Keyboard')
        for j in range(5):
            for i in range(14):f.b((i-6.5)*.028,-.267+j*.022,.023,.026,.019,.008,'stSteel','Key')
        f.bulb(.302,-.213,.019,(.033,.051,.018),'stDark','Mouse',9)
        filament(f,[(.302,-.177,.019),(.302,-.058,.014),(.29,.053,.011),(.239,.146,.015),(.081,.151,.035),(.079,.105,.225)],.0032,'stShadow','Cable',5)
    with g.prototype('Watson | task chair'):
        for k in range(5):
            x=.272*cos(tau*k/5);y=.272*sin(tau*k/5)
            f.bar((0,0,.149),(x,y,.061),.047,.033,'stShadow')
            f.rod((x-.022,y,.031),(x+.022,y,.031),.03,'stDark','Castor',8)
        f.c(0,0,.263,.038,.321,'brushedMetal','Stem',10)
        f.b(0,0,.438,.479,.443,.083,'stCord','Seat',r=.04)
        f.b(0,-.226,.712,.449,.072,.462,'stCord','Back',r=.032)
        for s in (-1,1):
            filament(f,[(s*.224,-.158,.387),(s*.251,-.181,.521),(s*.253,-.138,.638),(s*.253,.068,.644),(s*.244,.109,.627)],.018,'stDark','Armrest')
    for kind in range(3):
        with g.prototype('Watson | bay '+str(kind)):
            m=('stOak','stSnow','stShadow')[kind]
            f.b(0,0,.737,1.283,1.647,.048,m,'Double-sided workstation',r=.008)
            for s in (-1,1):
                f.b(s*.539,0,.363,.047,1.496,.68,'stSteel','End frame')
                f.b(s*.539,0,.037,.113,1.577,.062,'stShadow','Plinth')
            f.b(0,0,1.049,1.261,.033,.567,('stOcher','stIvory','stCord')[kind],'Dividing panel')
            for s in (-1,1):
                a=pi if s>0 else 0
                f.place('Watson | all-in-one',0,s*.314,.764,a)
                f.place('Watson | task chair',.047*s,s*1.079,0,a+.054*s)
                f.b(.411*s,s*.053,.901,.275,.059,.144,'stSteel','Power strip')
                for j in (-1,1):f.b(.411*s+j*.054,s*.087,.901,.077,.018,.072,'stDark','Socket')
    with g.prototype('Watson | reading bay'):
        f.b(0,0,.742,1.349,1.516,.043,'stIvory','Reading desk')
        f.b(0,0,.934,1.337,.037,.346,'stOcher','Fabric screen',r=.011)
        for s in (-1,1):
            f.b(.561*s,0,.364,.044,1.219,.712,'stSteel','Support')
            f.place('SC • chair charcoal',.025*s,1.015*s,0,pi if s>0 else 0)
            f.place('SC • study kit'if s<0 else 'SC • laptop',0,.368*s,.764,pi if s>0 else 0)
            for t in (-1,1):f.c(.411*t,.173*s,.764,.037,.013,'stBronze','Grommet',8)
    with g.prototype('Watson | recessed pendant'):
        f.c(0,0,0,.164,.084,'stShadow','Shade',12,.154)
        f.c(0,0,-.043,.148,.008,'opalWarm','Lens',12)
        f.c(0,0,.333,.007,.595,'stDark','Cord',6)
    with g.prototype('Watson | orange pod'):
        f.b(0,.115,.743,1.223,.793,.043,'stSalt','Worktop',r=.018)
        f.b(0,.501,.766,1.243,.073,1.526,'watsonClay','Soft back',r=.023)
        for s in (-1,1):
            for h,th,w,m in ((.754,1.494,.073,'watsonClay'),(1.505,.022,.072,'stOcher')):
                f.wall(.613*s,.481,.771*s,.16,h-th/2,h+th/2,w,m)
                f.wall(.771*s,.16,.771*s,-.586,h-th/2,h+th/2,w,m)
                f.wall(.771*s,-.586,.528*s,-.993,h-th/2,h+th/2,w,m)
            f.b(.572*s,.112,.373,.056,.666,.703,'stSteel','Support')
        f.place('Watson | all-in-one',-.02,.148,.77)
        f.place('Watson | task chair',0,-.645)
        f.c(-.414,.067,.775,.095,.022,'stShadow','Reading light base',9)
        filament(f,[(-.414,.067,.778),(-.414,.071,1.032),(-.393,.051,1.127),(-.35,.012,1.144)],.009,'stDark','Flexible stalk')
        f.c(-.351,.008,1.127,.057,.073,'stShadow','Shade',10,.034)
        f.c(-.351,.008,1.09,.051,.008,'opalWarm','Lens',10)


def wall_room(f,x,X,y,Y,door,w,name,colour='stTeal',height=3.247,sides=True):
    for u,v in ((x,door-w/2),(door+w/2,X)):
        if v-u<.035:continue
        f.curtain((u+v)/2,y,v-u,.071,height,ceil((v-u)/1.58),'stSteel',name='Glazed screen',th=.044)
        f.b((u+v)/2,y,.037,v-u,.144,.074,'stSteel','Skirting')
        for h in (.962,1.472):
            for i in range(round((v-u)/.173)):f.b(u+.076+i*.173,y-.017,h,.063,.006,.041,'stSnow','Manifestation')
    if sides:
        for p in (x,X):f.b(p,(y+Y)/2,height/2,.112,Y-y,height,'stSalt','Lining')
    f.sub(door,y).glazeddoor(w-.066,2.341,'stSteel')
    f.b(door,y,(height+2.437)/2,w,.137,height-2.441,'stOak','Header')
    f.b(door,y-.072,2.719,w-.02,.058,.323,colour,'Sign')
    f.text(name,door,y-.107,2.72,min(.163,w*1.359/max(8,len(name))),'stSnow')

def truss(f,x,X,y,Y):
    d=(X-x)/2;h=3.215;count=round((Y-y)/2.414)
    for j in range(count+1):
        z=2.558;v=y+j*(Y-y)/count
        f.bar((x,v,z),(X,v,z),.041,.046,'stDark','Steel tie')
        for u,s in ((x,1),(X,-1)):
            f.bar((u,v,z),(x+d,v,h),.056,.061,'stDark','Rafter')
            f.bar((u+d*.633*s,v,z),(u+d*.474*s,v,z+.326),.034,.038,'stDark','Diagonal')
            f.bar((u+d*.633*s,v,z),(x+d,v,h),.028,.032,'stDark','King post')
            f.b(u+s*.051,v,z-.081,.109,.148,.317,'stSteel','Wall plate')
            f.b(u+d*.633*s,v,z,.124,.051,.082,'stSteel','Gusset')
            if j<count:
                f.b(u+d*.336*s,v+.893,2.835,.064,1.642,.038,'opalGlow','Concealed uplight')
        f.b(x+d,v,h-.38,.032,.032,.733,'stShadow','King post')
    for s in (-1,1):
        f.bar((x+d,y-.14,h+.059),(x+d,Y+.123,h+.059),.153,.104,'plasterWhite','Peak')
        f.b(x+d+s*d*.729,(y+Y)/2,3.219,.161,Y-y,.125,'stIvory','Purlin')

def conference(f,x,y,w,d,small=False):
    n=3 if small else 6
    f.b(x,y,.733,w,d,.066,'stDark' if not small else 'stIvory','Boardroom table',r=.012)
    f.b(x,y,.771,.143,d-.042,.009,'stSteel','Cable spine')
    for j in range(n):
        v=y+d*((j+.5)/n-.5)
        if j:f.b(x,v-d*.5/n,.767,w,.008,.004,'stSteel','Module joint')
        for s in (-1,1):
            f.place('Watson | task chair',x+s*(w*.5+.333),v,0,s*pi/2+.032*s)
            f.c(x+s*.212,v,.777,.045,.02,'stPewter','Cable grommet',9)
            f.c(x+s*.212,v,.788,.031,.005,'stDark','Slot',9)
            if j%2==0:f.b(x+s*(w*.5-.115),v,.364,.057,.077,.703,'stSteel','Leg')
            if j in (0,3) and ((j==0 and s<0)or(j==3 and s>0)):f.place('SC • laptop',x+s*.542,v,.768,s*pi*.5)

def upholstered(f,x,y,z,w,h,n,monitor=True):
    for j in range(n):
        f.b(x,y+j*.008,z+(j+.5)*h/n,w,.161,h/n-.017,'watsonRuby','Channel upholstery',r=.052)
    if monitor:
        f.b(x,y-.099,z+h*.605,2.187,.121,1.224,'stDark','Screen',r=.026)
        f.b(x,y-.164,z+h*.605,2.114,.022,1.158,'stCobalt','Standby display')
        f.b(x,y-.179,z+h*.605-.565,.049,.008,.007,'stSnow','Logo')
        f.b(x+.966,y-.179,z+h*.605-.565,.005,.007,.005,'opalWarm','Status')

def research():
    f=here(Z[4])
    layer('Level 4 / Graduate PC cluster')
    wall_room(f,3.426,12.933,18.714,34.47,8.491,2.326,'Postgraduate cluster','stCobalt')
    f.b(8.087,26.598,.013,9.388,15.638,.026,'carpetBlue','Carpet inset')
    f.b(8.108,26.596,3.134,9.473,15.679,.12,'stSnow','Acoustic ceiling')
    for i in range(5):
        for j in range(7):
            x=4.131+i*1.93;y=19.989+j*2.124
            f.c(x,y,3.034,.109,.051,'stSteel','Recessed trim',9)
            f.c(x,y,3.008,.084,.01,'opalGlow','LED spot',9)
    for v in (22.09,29.516):
        f.b(8.129,v,3.054,.891,.896,.058,'stPewter','Ceiling cassette')
        for i in range(16):f.b(7.749+i*.051,v,3.014,.024,.761,.037,'stShadow','Air slot')
        f.light('Graduate computing suite',(8.13,v,2.912),488,6.836,5.617)
    rng=Random(58071)
    for j in range(8):
        for i in range(31):
            f.b(3.505,19.179+i*.484,.222+j*.352,.071,.472,.342,
                rng.choice(('stAqua','stRust','stOcher','stBurgundy','stCobalt','stSalt')),'Acoustic mosaic')
    for j in range(4):
        for side,x in enumerate((5.889,10.651)):
            for u in (-1,0,1):f.place('Watson | bay 1',x+u*1.287,21.174+j*3.784,.022)
    layer('Level 4 / Research Grid · gables and room for graduates')
    wall_room(f,13.04,30.009,18.714,34.484,14.472,2.267,'Research Grid','stRust')
    f.b(16.564,18.653,1.768,1.749,.117,.957,'stRust','Entrance ID')
    f.text('Research Grid',16.564,18.588,1.933,.194,'stSnow')
    f.text('Postgraduate study',16.564,18.588,1.557,.125,'stIvory')
    f.b(13.156,26.67,.123,.084,15.549,.233,'stSteel','Skirting')
    f.b(29.791,29.89,.125,.106,8.964,.229,'stPewter','Skirting')
    f.b(21.451,26.528,.005,16.906,15.624,.011,'carpetGrey','Carpet insert')
    # Gabled tie-rods follow the 2016 suite photos. Roof shell above retained.
    truss(f,13.143,23.109,24.897,34.179)
    truss(f,23.317,29.816,25.197,34.319)
    for y in (26.292,30.705,33.08):
        for x in (15.604,20.571,26.616):
            f.light('Grid • indirect',(x,y,2.517),157,3.013,1.84,None,(1,.938,.869))
    wall_room(f,23.149,29.903,25.085,34.477,26.427,1.916,'Meeting room','stRust')
    conference(f,26.51,29.762,1.87,5.566)
    b=f.sub(26.551,34.061)
    b.b(0,.129,1.273,4.791,.131,2.479,'stOak','AV bay')
    upholstered(b,0,0,.169,4.568,2.321,12)
    for x in (-.837,.837):
        b.rod((x,-4.482,2.269),(x,-4.482,3.17),.019,'stSteel','Monitor pole',7)
        b.b(x,-4.482,2.116,.998,.067,.477,'stShadow','Repeater display')
        b.b(x,-4.521,2.116,.949,.014,.432,'stCobalt','Monitor face')
    # Individual felt work pods facing tall steel windows.
    for j in range(5):f.place('Watson | orange pod',15.135,25.956+1.676*j,.011,pi/2)
    for j in range(5):
        v=26.253+j*1.365
        for x in (18.644,21.617):f.place('Watson | bay 2',x,v,.011,pi/2)
    # Tall dark lockers framed in oak and a recessed water point.
    layer('Level 4 / Research Grid · kitchenette, lockers and lounge')
    f.b(18.127,19.398,1.228,3.048,.759,2.448,'oakLight','Locker surround')
    f.b(18.127,19.81,1.141,2.443,.111,1.907,'stInk','Locker back')
    for i in range(5):
        for j in range(5):
            x=17.166+i*.48;z=.394+j*.377
            f.b(x,19.889,z,.465,.051,.365,'stInk','Graduate locker')
            f.b(x-.145,19.928,z,.041,.024,.133,'stPewter','Key barrel')
            f.b(x+.075,19.918,z+.128,.132,.015,.023,'stIvory','Number card')
    f.b(21.641,19.058,1.194,3.592,.169,2.357,'oakLight','Kitchen lining')
    for x in (20.008,23.219):f.b(x,19.983,1.23,.107,1.999,2.456,'oakLight','Return')
    f.b(21.61,19.976,2.475,3.251,2.018,.161,'oakLight','Tea point canopy')
    f.b(21.618,19.525,.456,3.183,.753,.912,'stSteel','Kitchen unit')
    f.b(21.616,19.567,.943,3.222,.878,.054,'stShadow','Countertop')
    for i in range(5):f.b(20.402+.605*i,19.92,.453,.584,.039,.797,'stTrim','Door')
    f.b(20.706,19.629,.972,.728,.539,.012,'brushedMetal','Sink')
    f.b(20.706,19.629,.98,.596,.427,.012,'stTrim','Bowl')
    filament(f,[(20.71,19.314,.975),(20.71,19.315,1.249),(20.71,19.352,1.286),(20.71,19.495,1.286),(20.71,19.532,1.223)],.017,'brushedMetal','Tap')
    f.b(22.543,19.573,1.174,.69,.548,.402,'stSteel','Hot water dispenser')
    for x in (21.526,21.772,22.059):f.c(x,19.783,1.044,.054,.143,'stSnow','Mug',10)
    for x in (20.722,22.481):f.c(x,20.075,2.374,.085,.058,'opalWarm','Light')
    f.light('Water point',(21.659,20.121,2.23),44,2.181,.841)
    b=f.sub(26.589,19.184,0,pi)
    b.b(0,.154,1.347,5.971,.296,2.672,'oakLight','Sofa enclosure')
    upholstered(b,0,-.021,.166,5.426,2.194,11)
    for s in (-1,1):b.b(s*2.799,-.516,1.316,.184,1.308,2.652,'oakLight','End return')
    b.b(0,-.479,2.561,5.714,1.489,.184,'oakLight','Header')
    b.b(0,-.361,.414,5.348,.598,.193,'watsonRuby','Cushion',r=.048)
    b.b(0,-.376,.18,5.338,.586,.369,'stShadow','Seat base')
    for i in range(4):
        x=(i-1.5)*1.323
        b.place('SC • cafe table',x,-1.127,.013)
        b.place('SC • chair teal',x,-1.946,.013,.062)
        b.c(x,-.67,2.452,.076,.024,'opalWarm','Downlight',8)
    b.light('Red alcove',(0,-.816,2.41),107,4.833,.859)
    f.place('SC • printing station',15.976,19.497,.013,pi)
    for x in (17.692,24.498):
        f.light('Grid hall',(x,22.845,2.885),396,5.615,3.291)
        for i in range(3):f.place('Watson | recessed pendant',x+(i-1)*2.316,22.743,2.624)
    for x in (15.911,18.346,20.772,23.151,26.545,29.263):f.b(x,34.462,.5,1.993,.089,.716,'stSalt','Radiator')
    layer('Level 4 / Engineering group study')
    wall_room(f,22.767,29.448,11.835,17.672,26.212,2.072,'Engineering','stCobalt')
    f.b(26.09,17.682,1.632,6.764,.146,3.265,'stIvory','Rear wall')
    conference(f,26.171,14.948,1.669,2.883,True)
    f.b(26.098,17.576,1.609,2.904,.078,1.266,'stSnow','Whiteboard')
    f.b(26.098,17.516,1.723,1.614,.076,.846,'stShadow','Monitor')
    f.b(26.098,17.473,1.723,1.523,.033,.796,'screenBlue','Image')


def public():
    f=here(Z[0]);m=here(Z[1]);h=Z[1]-Z[0]
    layer('Ground / Computing hall and galleries')
    f.b(22.317,26.783,.006,15.154,14.717,.012,'carpetBlue','Blue carpet')
    f.b(30.076,26.226,h*.5,.1,16.332,h,'stAqua','Colour wall')
    m.b(30.077,21.243,1.701,.12,6.281,3.421,'plasterWhite','Atrium lining')
    for x in (16.216,29.82):m.b(x,21.281,-.155,.177,5.938,.409,'plasterWhite','Trim beam')
    for y in (18.396,24.171):m.b(23.044,y,-.162,13.771,.161,.396,'plasterWhite','Edge beam')
    for x in (16.214,20.301,24.427,29.754):
        for y in (18.369,24.112):
            f.c(x,y,h-.014,.132,2*h-.268,'plasterWhite','Cast column',16)
            f.c(x,y,h-.062,.162,.291,'stSalt','Collar',14)
            for j in range(2):f.c(x,y,h-.119+j*.125,.171,.019,'stSteel','Tie band',12)
    # Raised mezzanine edge and an exposed flight alongside the cluster area.
    for x,y,X,Y in ((16.267,18.436,29.797,18.436),(16.267,18.436,16.267,24.104),(16.267,24.104,27.723,24.104)):
        length=hypot(X-x,Y-y);n=round(length/1.7)
        a=m.sub(x,y,0,atan2(Y-y,X-x))
        for j in range(n+1):a.b(j*length/n,0,.541,.043,.062,1.082,'stPewter','Guard')
        for z in (.104,.526,1.068):a.b(length/2,0,z,length,.057,.041,'stPewter','Rail')
        a.b(length/2,0,.566,length,.014,.953,'clearPane','Infill')
    for j in range(21):
        r=h/21;t=5.773/21
        f.b(28.701,18.404+(j+.5)*t,r*(j+1)-.04,1.823,t+.016,.08,'stPewter','Open tread')
        f.b(28.701,18.412+(j+.5)*t,r*(j+1)+.004,1.836,t-.022,.013,'stIvory','Tread finish')
    for s in (-1,1):
        x=28.704+s*.888
        f.bar((x,18.405,-.008),(x,24.177,h-.025),.069,.217,'stPewter','Stair carriage')
        for z in (.154,.398,.621,.852,.962):
            f.rod((x,18.407,z),(x,24.177,h+z),.027 if z>.9 else .011,'brushedMetal','Handrail',9)
        for i in range(6):
            d=i/5;f.b(x,18.407+d*5.77,h*d+.482,.046,.055,1.009,'stPewter','Post')
    for p in (18.372,24.119):
        for i in range(2):
            m.b(22.864,p,.035+i*.072,13.205,.113,.027,'stSteel','Toe rail')
    m.b(24.297,18.421,.557,2.926,.081,.578,'stCobalt','Deck sign')
    m.text('Computing gallery',24.286,18.469,.561,.186,'stSnow',pi)
    f.b(29.996,21.056,1.823,.028,2.769,.571,'stTeal','Gallery sign')
    f.text('1  /  Study',29.968,21.055,1.824,.253,'stSnow',-pi/2)
    for x in (18.803,22.114,25.81):
        f.light('Computing gallery',(x,21.341,5.993),193,2.651,3.754)
    for y in (21.328,26.445,31.778):
        for x in (17.759,22.45,27.077):
            if y<24 and x>26:continue
            for j in range(-1,2):f.place('Watson | bay 0',x+1.293*j,y,.011)
    for x in (16.211,20.302,24.429,29.759):
        for y in (18.369,24.112):
            f.c(x,y,.062,.154,.094,'stSteel','Column shoe',14)
            f.c(x,y,3.397,.154,.025,'stBronze','Collar shadow',14)
            m.c(x,y,.018,.171,.037,'stPewter','Collar',14)
    for y in (18.385,24.179):
        m.b(23.032,y,-.358,13.802,.174,.024,'stPewter','Recessed bead')
    m.b(29.987,21.173,.132,.113,5.73,.253,'stPewter','Perimeter trim')
    for j in range(5):
        m.b(30.003,18.911+j*1.123,1.642,.041,.009,2.862,'stPutty','Board joint')
    # White grid over the mezzanine. Keep all lamps clear of the walking line.
    for y in (19.308,22.803):
        m.b(22.484,y,2.981,12.337,.146,.101,'stSnow','Suspended rail')
        m.b(22.484,y,2.926,12.28,.102,.021,'opalGlow','Diffuser')
    for j in range(3):
        x=16.442+2.706*j
        m.b(x,24.703,.768,2.59,.824,.054,'stIvory','Gallery bench')
        for i in (-1,1):
            m.b(x+i*1.07,24.71,.366,.081,.731,.705,'stPewter','Support')
            m.place('SC • chair charcoal',x+i*.612,25.462,0,pi)
    layer('Ground / Social study and glass pods')
    for i in range(3):
        x=2.874+i*3.549
        wall_room(f,x,x+3.483,19.731,23.698,x+1.757,1.464,'Study pod '+str(i+1),'stAqua',2.49)
        f.b(x+1.741,23.688,1.259,3.481,.139,2.524,'stTeal','Lining')
        f.b(x+1.741,23.598,1.493,1.446,.117,.811,'stDark','Screen')
        f.b(x+1.741,23.521,1.497,1.362,.04,.742,'screenBlue','Display')
        f.b(x+1.741,21.741,2.536,3.491,4.014,.121,'stIvory','Canopy')
        f.c(x+1.739,21.73,2.453,.457,.066,'opalWarm','Ring light',18)
        f.light('Study pod',(x+1.74,21.654,2.322),64,1.823,1.832)
        f.b(x+1.764,21.776,.73,1.389,1.64,.077,'stSalt','Table')
        f.c(x+1.764,21.776,.351,.089,.705,'stPewter','Support')
        for x1 in (-1,1):
            for y1 in (-1,1):f.place('SC • chair teal',x+1.763+x1*1.045,21.822+y1*.451,0,x1*pi/2)
    # Single study booths retained beside the cafe but now furnished.
    for i,x in enumerate((1.873,3.251,4.629,6.007)):
        f.place('SC • laptop',x,11.322,.789)
        f.b(x,10.024,2.196,1.307,.081,.172,'stCobalt','Booth crest')
        f.text('Single Study   '+chr(65+i),x,9.978,2.196,.094,'stSnow')
    layer('Ground / Postgraduate study')
    wall_room(f,3.428,12.913,25.116,34.411,8.337,2.167,'Postgraduate study','stAqua')
    for k,x in enumerate((5.772,10.584)):
        for y in (27.471,31.89):
            for i in (-1,0,1):f.place('Watson | reading bay',x+1.359*i,y)
    for i in range(9):f.b(3.529,25.76+i*.95,1.783,.096,.914,2.431,'stTeal' if i%2 else 'stLinen','Wall absorber')
    # Ground floor training cluster and self-service.
    f.b(22.551,33.956,1.964,5.203,.112,.441,'stAqua','Cluster ID')
    f.text('DMS Watson   /   Training Cluster',22.56,33.885,1.966,.201,'stSnow')
    for x in (6.146,11.394):
        f.b(x,13.174,2.659,4.676,.611,.319,'stTeal','Counter blade')
        f.text('ISD Service Desk'if x<10 else 'Library Help',x,12.859,2.657,.201,'stSnow')
        for s in (-1,1):f.c(x+s*2.123,13.177,2.997,.012,.453,'stTrim','Hanger',6)

def collection_rooms():
    layer('Level 1 / Graduate reading room')
    f=here(Z[1])
    wall_room(f,3.47,12.979,24.648,34.445,8.268,1.9,'Postgraduate study','stCobalt')
    f.b(8.218,29.508,3.08,9.543,9.749,.091,'stIvory','Grid ceiling')
    for i in range(16):
        f.b(3.654+i*.6,29.567,3.029,.015,9.672,.014,'stPewter','Ceiling grid')
        f.b(8.198,25.052+i*.6,3.028,9.443,.015,.014,'stPewter','Ceiling grid')
    for x in (4.863,8.46,11.461):
        for y in (26.255,29.252,32.251):f.b(x,y,3.014,.566,.558,.018,'opalGlow','Opal panel')
    f.light('Postgraduate study',(8.19,29.553,2.935),713,7.45,6.839)
    for y in (26.733,29.427,32.528):
        for u in (5.718,10.752):
            for j in (-1,0,1):f.place('Watson | reading bay',u+1.355*j,y)
    f.b(8.219,34.335,.174,9.492,.19,.343,'stSteel','Perimeter trim')
    for s,x in ((1,3.573),(-1,12.867)):
        f.b(x,29.561,.329,.103,9.723,.629,'stShadow','Kick panel')
        for i in range(3):
            a=f.sub(x+s*.069,26.633+2.944*i,1.711,s*pi/2)
            a.b(0,0,0,2.339,.051,1.387,'stSteel','Art frame')
            a.b(0,-.032,0,2.236,.024,1.281,'stGreen' if i!=1 else 'stSalt','Print')
            for j in range(11):
                a.bar((-.993,-.049,-.467+j*.071),(.988,-.049,.487-j*.041),.006,.011,'stOcher'if i==1 else 'stMoss','Abstract line')
    layer('Level 2 / Health sciences and anthropology')
    f=here(Z[2])
    for x in (10.677,11.583):
        f.b(x,6.613,.553,.653,.501,1.023,'brushedMetal','Bottle filler')
        f.b(x,6.548,1.074,.68,.596,.084,'stPewter','Basin')
        f.b(x,6.546,1.114,.499,.403,.014,'stSteel','Bowl')
        filament(f,[(x,6.717,1.101),(x,6.717,1.368),(x,6.634,1.381),(x,6.601,1.348)],.014,'brushedMetal','Spout')
    for k,title in ((1,'Life Sciences'),(2,'Medicine'),(3,'Physical Sciences')):
        a=here(Z[k])
        a.b(16.493,8.851,1.607,.12,4.994,3.217,'stIvory','Stair core lining')
        a.b(16.326,8.935,1.723,.184,3.151,1.125,sc.SUBCOLOUR[k],'Subject index')
        a.text(title,16.217,8.935,1.91,.284,'stSnow',-pi/2)
        a.text('Collections and reading',16.218,8.935,1.524,.137,'stIvory',-pi/2)
    layer('Level 3 / De Morgan and Massey group study')
    f=here(Z[3])
    for j,(x,X,u,name) in enumerate(((15.925,21.514,18.722,'De Morgan'),(21.569,29.929,25.757,'Massey'))):
        wall_room(f,x,X,29.637,34.455,u,2.077,name,'stCobalt')
        f.b(u,34.265,1.665,3.117,.119,1.872,'stSnow','Dry wipe board')
        f.b(u,34.166,1.751,1.513,.098,.909,'stDark','Screen')
        f.b(u,34.104,1.751,1.445,.012,.829,'screenBlue','Presentation')
        d=(2.302,4.267)[j]
        f.b(u,32.134,.729,d,1.357,.065,'oakLight','Discussion table')
        for s in (-1,1):
            f.b(u+s*(d*.5-.357),32.134,.354,.076,1.139,.695,'stSteel','Trestle')
            for i in range(2+2*j):
                f.place('Watson | task chair',u+d*((i+.5)/(2+2*j)-.5),32.134+s*1.031,0,pi if s>0 else 0)
        if j:f.place('Watson | task chair',u+d/2+.39,32.134,0,pi/2)
        f.b(u,32.118,2.616,d,.144,.074,'opalGlow','Light')
        f.light('Study group',(u,32.07,2.528),86,2.631,1.648)


def arrival():
    layer('Malet Place / Ovolo, window reveals and continuous guard')
    f=F
    for i in range(10):
        x=i*30.446/9
        for z in (4.13,7.532,11.147,14.764,18.272):
            f.b(x+.079,-.211,z,.339,.117,.142,'stBronze','Projecting string')
        for j in range(7):
            f.b(x+.109,-.198,4.557+1.935*j,.261,.044,.03,'stEarth','Tuck pointing')
    # Square panes are subdivided with putty bars; lower sashes open in staggered pairs.
    for j in range(9):
        x=(j+.5)*30.446/9
        for k,z in enumerate(Z[:-1]):
            if not k and j==3:continue
            w=1.831 if not k else 2.125 if k==1 else 1.59
            a=z+(.884 if not k else .624 if k==1 else .765)
            b=Z[k+1]-(.809 if not k else .382 if k==1 else .676)
            for u in (-1,1):
                f.b(x+u*(w*.5+.034),.105,(a+b)/2,.051,.179,b-a,'stBronze','Rebated return')
                f.b(x+u*(w*.5-.017),.172,(a+b)/2,.061,.055,b-a,'stIvory','Inner lining')
            for h in (a,b):
                f.b(x,.116,h,w,.184,.062,'stIvory','Sash liner')
            for i in (1,3,5):
                f.b(x,.165,a+(b-a)*i/6,w,.059,.019,'stIvory','Putty bar')
            if k:
                for i in range(13):
                    f.b(x+(i-6)*(w+.22)/13,-.049,b+.086,.008,.021,.157,'stGrout','Gauged arch')
                if (j+k)%3==0:
                    f.b(x,.308,b-.233,w-.117,.039,.426,'stLinen','Roller blind')
                    f.b(x,.32,b-.454,w-.118,.03,.022,'stSteel','Weight')
            else:
                for h in (.709,3.119):f.b(x,-.018,h,3.357,.019,.014,'stGrout','Bed joint')
    for z in (4.218,4.588,5.445):
        f.b(15.175,-.399,z,30.086,.057,.051,'stDark','Gallery rail')
    for j in range(10):
        u=j*3.369+.084;f.b(u,-.413,4.837,.043,.083,1.302,'stDark','Newel')
        if j<9:
            for k in range(6):
                v=u+(k-2.5)*.114
                if v>.01:f.b(v,-.404,4.824,.017,.029,1.22,'stDark','Links')
    f.b(15.221,-.229,4.179,30.465,.491,.086,'stSteel','Gallery deck')
    # Lead collars, shoes and rodding points.
    for x in (3.461,23.725,30.027):
        for h in range(5,18,2):
            f.c(x,-.293,h,.067,.112,'stSteel','Socket',9)
            f.b(x,-.214,h,.151,.128,.052,'stShadow','Clamp')
    for s in (-1,1):
        x=ENTRY+s*.966
        f.b(x,-.053,1.669,.118,.193,2.708,'trim','Stone reveal')
        f.b(x,-.094,2.969,.157,.223,.109,'pale','Springing')
        f.b(x,-.056,.631,.193,.221,.551,'pale','Base')
        for h in (.987,1.706,2.481):f.b(x,-.154,h,.118,.012,.013,'stGrout','Rustication')
        f.b(ENTRY+s*.867,.068,1.571,.061,.091,2.517,'stBronze','Frame return')
        for y in (-1.373,-.132):
            f.b(ENTRY+s*1.107,y,.337,.092,.117,.012,'stSteel','Mat well')
    f.b(ENTRY,-.049,3.269,2.246,.165,.386,'trim','Portal soffit')
    f.text('SCIENCE   LIBRARY',ENTRY,-.141,3.253,.151,'stShadow')
    for k in range(18):f.b(ENTRY,-1.123+k*.062,.353,1.737,.012,.013,'stGrey','Ribbed scraper')
    layer('Stairs / Double returns and glazed lobby doors')
    for k in range(4):
        a,b=Z[k:k+2];mid=(a+b)/2
        for u,v,V,z,Z1 in ((17.682,6.196,9.426,a,mid),(19.816,9.426,6.196,mid,b)):
            for s in (-1,1):
                x=u+s*.939
                d=1 if V>v else -1
                f.bar((x,v,z+.169),(x,V,Z1+.169),.072,.074,'stSteel','Panel shoe')
                f.bar((x,v,z+.868),(x,V,Z1+.868),.062,.11,'stSteel','Rail core')
                f.rod((x,v,z+.924),(x,V,Z1+.924),.047,'oakDark','Rounded grip',11)
                for r in (.016,.33,.654,.994):
                    y=v+(V-v)*r;h=z+(Z1-z)*r
                    f.b(x,y,h+.43,.062,.072,.921,'stSteel','Newel')
                    for t in (.289,.698):f.rod((x-.035,y,h+t),(x+.035,y,h+t),.012,'brushedMetal','Panel stud',7)
            for i in range(10):
                h=z+(Z1-z)*(i+1)*.1;y=v+(V-v)*i*.1
                for r in (.022,.052):f.b(u,y+r*d,h+.005,1.785,.012,.004,'stIvory','Edge strip')
        filament(f,[(18.749+.128*cos(pi*j/9),9.426+.128*sin(pi*j/9),mid+.925)for j in range(10)],.047,'oakDark','Bending rail',11)
        for x in (16.773,20.746):
            f.rod((x,9.415,mid+.944),(x,10.953,mid+.944),.036,'oakMid','Landing grip',9)
            for y in (9.639,10.863):f.rod((x,y,mid+.917),(x+(.118 if x>19 else -.118),y,mid+.851),.012,'brushedMetal','Bracket')
        for x in (16.697,20.804):
            for j in range(13):
                f.b(x,6.472+j*.348,a+(b-a)/2,.043,.338,b-a-.032,'stOak','Lining panel')
        for x in (17.657,19.847):
            f.b(x,6.219,b+2.553,2.113,.162,.177,'stOak','Landing frame')
            for s in (-1,1):f.b(x+s*.991,6.221,b+1.238,.121,.191,2.479,'stOak','Door jamb')
        f.b(18.742,6.229,b+2.951,4.382,.123,.692,'clearPane','Fanlight')
        f.b(18.762,6.136,b+2.724,2.846,.11,.341,'stCobalt','Floor name')
        f.text(str(k+1)+'   '+sc.SUBJECTS[k+1],18.761,6.076,b+2.719,.2,'stSnow')
    for k in range(1,4):
        layer('Level '+str(k)+' / Location marks and ranges')
        f=here(Z[k])
        cats=(('Biology','Biochemistry','Botany','Genetics','Geography','Zoology'),('Anthropology','Anatomy','Medicine','Psychology','Pharmacology','Physiology'),('Mathematics','Statistics','Physical Sciences','Physics','Chemistry','Periodicals'))[k-1]
        for j,cat in enumerate(cats):
            y=13.964+1.867*j
            for x,s in ((12.667,1),(16.337,-1)):
                if k==1 and j>1 and s<0:continue
                a=f.sub(x,y,0,s*pi/2)
                a.b(0,-.009,1.191,.466,.053,.417,'stPaper','Shelf guide')
                a.b(0,-.041,1.348,.446,.021,.077,sc.SUBCOLOUR[k],'Title strip')
                a.text(cat,0,-.046,1.256,min(.057,.679/len(cat)),'stDark')
                for i in range(4):a.b(-.034+(i%2)*.026,-.046,1.171-i*.033,.291+(i%2)*.06,.014,.01,'stGrey','Index')
        for y in (12.674,22.028):
            f.b(14.45,y,2.512,1.783,.074,.346,sc.SUBCOLOUR[k],'Directional panel')
            for x in (13.856,15.046):f.c(x,y,2.801,.004,.263,'stSteel','Drop rod',5)
            f.text(('Books'if y<15 else 'Reading room'),14.45,y-.042,2.516,.179,'stSnow')

def tours():
    for i,n,e,t,l in [
        (920,'Malet Place windows',(22.184,-6.262,2.151),(10.796,-.081,4.889),23),
        (921,'Entrance canopy',(13.619,-4.136,1.741),(11.441,.266,1.93),20),
        (922,'The help point',(12.473,9.916,1.881),(7.283,13.436,1.816),22),
        (923,'Glass group pods',(13.614,17.932,1.934),(7.326,20.277,1.791),20),
        (924,'Social study and computer cluster',(15.211,18.75,1.951),(24.352,23.44,2.465),21),
        (925,'Mezzanine above computing',(28.63,24.866,5.543),(18.371,21.241,2.733),19),
        (926,'Oak and vermilion',(17.675,5.066,5.589),(18.161,10.138,6.932),21),
        (927,'First floor graduate study',(8.25,25.611,5.561),(6.011,30.855,5.019),21),
        (928,'Second floor • medicine',(14.443,16.66,9.133),(19.383,19.523,8.947),21),
        (929,'Third floor • physics and chemistry',(6.267,7.446,12.773),(10.225,10.421,12.367),22),
        (930,'Periodicals and mathematics',(13.924,13.145,12.499),(11.904,19.409,12.349),27),
        (931,'Massey group study',(25.767,30.141,12.854),(26.728,33.073,12.343),20),
        (932,'Postgraduate cluster',(8.297,20.026,16.367),(4.367,25.793,16.084),23),
        (933,'Research Grid • felt enclosures',(16.801,24.366,16.317),(16.848,31.389,16.134),21),
        (934,'Meeting room truss',(26.411,25.694,16.354),(26.586,33.675,16.427),24),
        (935,'Social alcove',(23.274,23.456,16.371),(26.537,19.356,16.111),24),
        (936,'Tea point',(21.146,22.691,16.262),(21.544,19.606,15.976),23),
        (937,'Subject reading • engineering',(13.884,13.507,16.363),(7.865,10.411,16.031),24),
        (938,'Looking up from the gallery stairs',(28.667,17.137,1.978),(27.84,23.751,4.332),20),
        (939,'Research Grid • the entrance',(15.171,15.137,16.33),(14.49,19.794,16.633),22)]:
        F.shot(i,'Science Library | '+n,e,t,l)
    def walk(n,pts,z):F.walk('Science Library | '+n,[(x,y,z)for x,y in pts])
    t=[(ENTRY,4.89),(13.964,5.322),(14.782,7.026),(14.168,10.613),(14.221,11.537),(14.842,12.874),(14.805,14.982),(14.904,17.918),(16.011,18.96),(20.223,19.344),(24.879,18.982),(26.593,18.145),(27.341,17.625),(28.667,17.649)]
    F.walk('Science Library | atrium and computing gallery',[(x,y,Z[0])for x,y in t]+[(28.668,18.407,Z[0]),(28.668,24.177,Z[1]),(28.668,25.43,Z[1]),(27.174,26.325,Z[1]),(20.633,27.637,Z[1])])
    walk('Pods and postgraduate study',[(14.804,12.381),(14.578,16.929),(14.436,20.291),(14.18,23.533),(13.319,24.414),(9.272,24.443),(8.284,25.122),(8.258,29.462)],Z[0])
    walk('Graduates • first floor reading',[(19.816,5.063),(14.428,5.032),(14.426,23.614),(13.539,24.062),(9.128,24.163),(8.272,24.591),(8.235,31.314)],Z[1])
    walk('Medicine and anatomy',[(19.816,5.062),(14.438,5.074),(14.423,14.53),(15.138,14.906),(22.337,14.876),(27.526,14.931),(27.551,19.314)],Z[2])
    walk('De Morgan and Massey',[(14.433,25.238),(14.438,28.639),(15.182,28.966),(20.111,28.959),(24.83,28.934),(25.733,29.334),(25.773,30.595)],Z[3])
    walk('Graduate computing suite',[(14.427,14.629),(14.427,17.239),(13.407,17.943),(9.554,17.981),(8.404,18.546),(8.345,28.84)],Z[4])
    walk('Graduate seminar room',[(19.826,23.635),(24.655,23.65),(26.354,24.126),(26.409,25.682),(26.404,26.355)],Z[4])
    walk('Research Grid • booths',[(14.435,19.706),(14.39,23.253),(15.193,23.882),(16.609,24.055),(16.961,25.299),(16.976,32.411)],Z[4])

def build():
    fixtures();public();collection_rooms();research();arrival();media();tours()
    # Large pre-existing emitters beneath the old solid slab were flattening
    # the new void. Scale these by zone and concentrate the direct pool.
    for i,(name,xyz,watts,w,d,target,tint,collection) in enumerate(api.AREAS):
        if not collection.startswith(sc.D):continue
        if name.startswith('Reading lamps'):
            scale=.63 if name[-1] in '01' else .75
            if name[-1]=='0' and xyz[1]<-32 and xyz[0]<153:scale=.38
            api.AREAS[i]=(name,xyz,watts*scale,w*.877,d*.842,target,tint,collection)
        elif name in ('Graduate computing suite','Postgraduate study','Computing gallery'):
            api.AREAS[i]=(name,xyz,watts*.72,w*.82,d*.82,target,tint,collection)


def graphic():
    # A live presentation in the Grid, authored from a finite Fourier sum.
    # Its content is independent of any real lecture or room reservation.
    f=Frame()
    with g.prototype('Watson | Fourier slide'):
        f.b(0,0,0,1.993,.006,.992,'watsonScreen','Backlight')
        for i in range(17):
            f.b(-.884+.11*i,-.005,-.043,.004,.002,.577,'stTeal','Graph paper')
        for i in range(6):
            f.b(-.004,-.005,-.316+.11*i,1.762,.002,.006,'stTeal','Graph paper')
        f.b(-.004,-.006,-.042,1.798,.002,.008,'stAqua','Graph paper')
        f.b(-.003,-.006,.318,1.803,.002,.009,'stOcher','Keyline')
        f.text('Fourier series',-.581,-.009,.409,.106,'stSnow')
        f.text('09   /   SIGNALS',.616,-.009,.408,.069,'stSnow')
        f.text('1',-.74,-.009,-.413,.056,'stSnow')
        f.text('3',-.41,-.009,-.413,.056,'stSnow')
        f.text('9',-.08,-.009,-.413,.056,'stSnow')
        for j,n in enumerate((1,3,9)):
            m=('stAqua','stOcher','stSnow')[j]
            f.b(-.837+j*.33,-.01,-.407,.103,.003,.015,m,'Legend')
            pts=[]
            for k in range(91):
                t=(k/45-1)*pi*1.73
                y=sum(sin(l*t)/l for l in range(1,n+1,2))
                pts.append((-.89+1.78*k/90,-.009-.003*j,-.043+.241*y))
            filament(f,pts,.009 if n==9 else .006,m,'Plot',4)
    # Stretched canvas, non-coplanar colours and linework. A balanced palette
    # for the previously blank flank of the graduate reading room.
    for i in range(3):
        with g.prototype('Watson | Study '+str(i)):
            f.b(0,0,0,1.758,.055,1.313,'stSteel','Print frame',r=.012)
            f.b(0,-.03,0,1.726,.012,1.291,'stSalt','Mount')
            f.b(0,-.037,.091,1.526,.008,.939,('stTeal','stCobalt','stBurgundy')[i],'Ink')
            for j in range(12):
                a=tau*j/12
                pts=[]
                for k in range(51):
                    t=k*tau/50
                    x=.31*cos(a)+.35*cos(t)
                    z=.085+.162*sin(a)+.22*sin(t*(1+i)+a*.37)
                    pts.append((x,-.046-.0003*j,z))
                filament(f,pts,.0055,'stOcher' if j%3 else 'stSnow','Locus',4)
            f.text(('I    /    Orbit','II    /    Locus','III    /    Period')[i],0,-.043,-.491,.092,'stDark')

def media():
    layer('Learning spaces / Drawings and displays')
    graphic()
    f=here(Z[4])
    f.place('Watson | Fourier slide',26.551,33.879,.169+2.321*.605)
    for t in (-.837,.837):f.place('Watson | Fourier slide',26.551+t,29.522,2.116,0,(.466,.37,.428))
    for x in (18.722,25.757):here(Z[3]).place('Watson | Fourier slide',x,34.092,1.751,0,(.719,.751,.776))
    for i in range(3):here(Z[0]).place('Watson | Fourier slide',4.615+3.549*i,23.494,1.497,0,(.673,.697,.724))
    for k in (0,1):
        f=here(Z[k])
        x=13.066 if k==1 else 13.005
        for i in range(3):f.place('Watson | Study '+str((i+k)%3),x,26.408+2.954*i,1.729,pi/2)
        f.b(x,29.751,.161,.042,9.23,.295,'stPewter','Conduit')
        f.b(x+.009,29.751,.314,.056,9.23,.023,'stSnow','Cap')
        f.b(x,29.751,2.898,.042,9.23,.046,'stTrim','Head')
        for j in range(5):
            f.b(x+.024,25.787+1.825*j,.16,.021,.229,.103,'stSnow','Faceplate')
    # Miniature task items to break the regular bench rhythm.
    f=here(Z[1])
    for i in (0,2):
        x=16.442+2.706*i
        f.place('SC • laptop',x-.542,24.691,.799,pi)
        f.b(x+.684,24.735,.809,.212,.317,.023,'stBurgundy' if i else 'stAqua','Notebook',a=.093)
        f.b(x+.684,24.735,.824,.205,.306,.011,'stPaper','Leaves',a=.093)
        f.b(x+.684,24.735,.832,.212,.317,.005,'stInk','Notebook',a=.093)
        f.rod((x+.722,24.643,.849),(x+.647,24.774,.849),.008,'stOcher','Pen')
    # Add diffused bounce aimed at the illustrated wall, preserving contrast.
    f.light('Mezzanine art',(15.115,27.805,2.677),44,1.115,2.216,(13.119,27.672,1.489),(1,.929,.884))

def apply_materials():
    import bpy
    m=bpy.data.materials.get('watsonScreen')
    if m and m.node_tree:
        n=m.node_tree.nodes.get('Principled BSDF')
        if n:
            n.inputs['Emission Color'].default_value=(.022,.063,.134,1.)
            n.inputs['Emission Strength'].default_value=.42
            n.inputs['Roughness'].default_value=.34
            n.inputs['Coat Weight'].default_value=.21

