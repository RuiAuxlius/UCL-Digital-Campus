"""The former Barleycorn, 23 Gower Place • now the Huntley.

See research/Union_23.md for plan and elevation references. Local H x grows
away from the street, y points along it towards the former passageway.
Only the three upstairs pub rooms and ground bar are fitted out.
"""
from math import pi,tau,cos,sin,sqrt,hypot
from random import Random
import geo as g
from bartlett_parts import Frame
from learn_parts import filament
import unionlife as u, union_hearth as h, union_details as d
from unionlife import H,V,HL,panel
S=H.sub(z=HL)
F=H.sub(-.368,3.922,0,-pi/2)    # seen from Gower Place
SASH='Huntley • two sliding boxes'
DRESS='Huntley • cut brick pediment'
SEAT='Huntley • club plywood chair'
RACKET='Huntley • ash and gut'
ROSE='Huntley • terracotta mask'
BOOTH='Huntley • booth'
FACIA='Huntley • stone pilaster'

def detail(title):h.group(title)
def leaf_pose(f,x,z):
    for i in range(5):
        a=(i-2)*pi*.232
        f.bulb(x+.042*sin(a),-.048,z+.038*cos(a),(.018,.024,.031),'ubClay','Floret',6)
    f.bulb(x,-.066,z,.028,'ubHigh','Patera centre',8)
def sculpt():
    r=Frame()
    with g.prototype(ROSE):
        # Hanging swags between small rosettes in the cast terracotta frieze.
        for k in (-1,1):
            r.b(k*.155,-.021,.029,.018,.012,.133,'ubDark','Fillet')
            r.c(k*.155,-.029,-.002,.027,.081,'ubClay','Drop',7,.019)
        for i in range(12):
            t=pi*(i+.5)/12
            r.bulb(-.141*cos(t),-.046,.057-.104*sin(t),(.028,.024,.031),'ubClay'if i%3 else'ubHigh','Bough',7)
        leaf_pose(r,0,.013)
    with g.prototype(DRESS):
        for k in (-1,1):
            r.b(k*.504,-.025,1.593,.134,.166,1.643,'ubClay','Terracotta jamb')
            for x,w,y in ((.463,.019,-.105),(.496,.021,-.111),(.568,.013,-.117)):
                r.b(k*x,y,1.601,w,.026,1.588,'ubHigh','Quirk')
            for z in (.699,.763,2.416,2.484):
                r.b(k*.511,-.063,z,.163,.166,.047,'ubHigh','Impost')
            for z in (.996,1.366,1.759,2.17):r.b(k*.524,-.113,z,.121,.011,.006,'ubDark','Jamb bed')
        for z,w,d0,b,m in ((.636,1.215,.165,.066,'ubDark'),(.691,1.297,.23,.076,'ubHigh'),
                (2.436,1.142,.182,.036,'ubHigh'),(2.532,1.174,.19,.144,'ubClay'),(2.622,1.282,.24,.037,'ubHigh'),
                (2.668,1.303,.268,.073,'ubClay'),(2.711,1.374,.293,.028,'ubSlate')):
            r.b(0,.023-d0*.5,z,w,d0,b,m,'Terracotta cornice')
        for j in range(14):
            r.b((j-6.5)*.077,-.181,2.564,.051,.084,.084,'ubHigh','Modillion')
        r.section([(-.572,2.713),(.568,2.713),(0,3.056)],-.148,.046,'ubClay','Pediment')
        r.section([(-.428,2.74),(.428,2.74),(0,2.987)],-.158,-.149,'ubDark','Recessed tympanum')
        for k in (-1,1):
            for y,z,b,t,m in ((-.168,2.69,.12,.06,'ubHigh'),(-.131,2.723,.214,.062,'ubClay'),(-.103,2.773,.287,.021,'ubSlate')):
                r.bar((.63*k,y,z),(.001*k,y,z+.361),b,t,m,'Raking moulding')
        leaf_pose(r,0,2.799)
    with g.prototype(FACIA):
        for z,Z,w,b,m in ((.001,.092,.405,.37,'suGrey'),(.092,.275,.388,.37,'suLimestone'),(.275,.849,.264,.333,'suCut'),
                   (.849,.929,.274,.377,'suCloud'),(.929,1.013,.335,.386,'suLime'),(1.013,2.319,.234,.34,'suPaper'),
                   (2.319,2.58,.287,.391,'suLime'),(2.58,2.643,.344,.421,'suPaper'),(2.643,2.716,.388,.469,'suLimestone')):
            r.b(0,.096,(z+Z)*.5,w,b,Z-z,m,'Stone pilaster')
        for i in range(5):
            r.c((i-2)*.041,-.089,2.428,.013,.181,'suPaper','Fluting',8,.014)
        for i in (-1,1):
            r.rod((.1*i,-.083,2.53),(.1*i,-.137,2.53),.042,'suCloud','Scroll',10)
        r.bulb(0,-.13,2.32,(.087,.056,.094),'suCut','Pendant',12)
def shopfront():
    e=F
    # 2024 straight-on photograph (Survey ill. 137). The side passage
    # ceased to be a through route. Its four doors stay closed.
    for x in (-3.878,-.856,3.837):e.place(FACIA,x,0)
    e.b(-2.344,.112,1.305,2.848,.131,2.621,'suBlack','Shutter backing')
    for j in range(4):
        a=e.sub(-3.384+j*.683)
        for i in range(7):
            a.b(.087*(i-3),.024,1.281,.085,.071,2.487,'suCoal'if(i+j)%4 else'ubGlaze','Tongue and groove')
        for y,z,w,t in ((-.019,.026,.679,.068),(-.028,2.417,.657,.121),(-.016,.468,.657,.043),
                        (-.027,1.133,.65,.037),(-.019,1.227,.653,.038)):
            a.b(0,y,z,w,.062,t,'suBlack','Folding door')
        for k in (-1,1):
            a.b(k*.321,-.022,1.273,.044,.063,2.45,'suBlack','Edge cleat')
            for z in (.093,.453,1.331,2.084):
                a.b(k*.298,-.053,z,.081,.019,.11,'suSlate','Hinge plate')
                a.c(k*.327,-.071,z,.011,.094,'suAl','Knuckle',8)
        if j in (1,2):
            a.b((2-j)*.321-(j-1)*.321,-.083,.938,.036,.023,.218,'suSteel','Latch')
    e.b(-2.695,-.054,1.161,.233,.03,.297,'suPaper','Notice')
    e.b(-2.695,-.072,1.161,.194,.011,.193,'suScarlet','Notice header')
    for z in (.94,1.12,1.23):u.lines(e,-2.689,-.083,z,.137,2)
    for z,w,b,t,m in ((2.535,2.934,.313,.101,'suGrey'),(2.611,2.989,.345,.074,'suCut'),(2.69,3.001,.41,.063,'suLime')):
        e.b(-2.366,-.011,z,w,b,t,m,'Stone lintel')
    # Painted shopfront seen from outside, honey-coloured stops and rails inside.
    for l,r,door in ((-.712,.106,True),(.114,1.437,False),(1.446,2.337,True),(2.346,3.697,False)):
        a=e.sub(.5*(l+r),.118);w=r-l
        sill=.782 if not door else .609
        for sign in (-1,1):
            a.b(w*.5*sign,0,1.311,.073,.139,2.638,'suBlack','Stile')
            a.b(w*.5*sign,.079,1.311,.072,.048,2.638,'suBeech','Box liner')
            if not door:a.b(w*.5*sign,-.047,1.442,.108,.147,2.365,'suBlack','Cast upright')
        for z,b in ((.12,.113),(sill,.088),(1.956,.096),(2.576,.084)):
            a.b(0,-.011,z,w,.128,b,'suBlack','Shop rail')
            a.b(0,.077,z,w,.056,b-.012,'htHoney','Rebate')
        a.b(0,0,sill*.5,w-.071,.086,sill,'suBlack','Apron')
        a.b(0,.054,sill*.5,w-.084,.031,sill-.063,'suOak','Inner panel')
        for z in (.167,sill-.136):
            a.b(0,-.068,z,w-.219,.051,.038,'suCoal','Panel bead')
        for k in (-1,1):
            a.b(k*(.5*w-.123),-.072,sill*.5+.012,.038,.036,sill-.258,'suCoal','Panel bead')
        for j,(z,Z,n,m) in enumerate(((sill+.017,1.936,2 if door else 4,3),(1.96,2.559,1 if door else 2,1))):
            a.b(0,0,(z+Z)/2,w-.064,.008,Z-z,'clearPane','Street glass')
            for k in range(1,n):
                a.b((k/n-.5)*w,-.026,(z+Z)/2,.032,.057,Z-z,'suBlack','Glazing bars')
                a.b((k/n-.5)*w,.023,(z+Z)/2,.029,.036,Z-z,'htHoney','Glazing bars')
            for k in range(1,m):
                a.b(0,-.026,z+k*(Z-z)/m,w-.031,.057,.03,'suBlack','Glazing bars')
                a.b(0,.023,z+k*(Z-z)/m,w-.031,.034,.028,'htHoney','Glazing bars')
        if door:
            for side in (-1,1):
                for z in (.916,1.238):
                    a.rod((-.355,.021+side*.059,z),(-.355,.021+side*.13,z),.014,'suBrass','Standoff')
                a.c(-.355,.021+side*.131,1.077,.015,.344,'suBrass','Pull',10)
            a.b(0,0,.036,w,.632,.072,'suGrey','Stone sill')
            a.b(0,-.082,.073,w,.161,.018,'suBrass','Threshold')
    for z,w,b,t,m in ((2.614,4.906,.41,.081,'suBlack'),(2.667,4.958,.453,.051,'suSlate'),(2.882,4.893,.423,.395,'suBlack'),
                     (3.117,4.974,.481,.082,'suCoal'),(3.179,5.011,.57,.057,'suLimestone')):
        e.b(1.489,.076,z,w,b,t,m,'Fascia')
    e.b(1.478,-.153,2.871,4.211,.054,.309,'suSlate','Enamelled sign')
    e.text('THE HUNTLEY',2.734,-.185,2.879,.157,'htCream',depth=.005)
    for sign in (-1,1):
        x=1.492+sign*2.056
        e.section([(x-.098,2.721),(x+.091,2.721),(x+.091,3.018)],-.187,-.18,'htBlue'if sign<0 else'htIvory','Corner device')
    for x in (-.497,3.453):
        e.rod((x,-.037,3.247),(x,-.344,3.247),.018,'suBlack','Bracket')
        e.b(x,-.331,3.223,.193,.097,.073,'suBlack','Sign light')
        e.b(x,-.319,3.181,.159,.05,.011,'suOpal','Diffuser')
    e.b(1.492,.318,2.968,4.595,.113,.59,'suNavy','Inside fascia')

def brickwork():
    # Courses are solid. Openings are cut in the backing wall as well.
    e=F;rng=Random(23)
    windows=(-2.102,0,2.102)
    sill,lintel=HL+.699,HL+2.466
    def part(x,X,z,Z):
        panel(e,x,X,.032,.37,z,Z,'ubDust','Lime bed')
        N=round((Z-z)/.075);step=(Z-z)/N
        for j in range(N):
            v=x
            while v<X-.015:
                b=.113 if (j%2==1 and v==x) else .227
                b=min(b,X-v)
                if X-v-b<.047:b=X-v
                e.b(v+b*.5,.007+rng.uniform(-.003,.003),z+(j+.5)*step,b-.008,.081,step-.009,
                    rng.choices(('ubBrick','ubAsh','ubDark','ubClay'),weights=(45,28,15,6))[0],'Red stock')
                v+=b
    part(-3.995,-.878,2.707,3.184)
    part(-3.995,3.995,3.184,sill)
    for l,r in zip((-3.995,)+tuple(x+.521 for x in windows),tuple(x-.521 for x in windows)+(3.995,)):part(l,r,sill,lintel)
    part(-3.995,3.995,lintel,7.057)
    for x in windows:
        e.place(DRESS,x,0,HL)
        # Exterior painted face is thinner than the white interior section.
        for k in (-1,1):
            e.b(x+k*.469,.048,HL+1.569,.046,.126,1.634,'suBlack','Outer face of box')
        for z in (HL+.782,HL+1.66,HL+2.381):e.b(x,.055,z,.948,.114,.024,'suBlack','Outer face of rail')
        H.place(SASH,-.172,3.922-x,HL,pi/2,(.665,1.,.907))
    for z,t,b,m in ((HL+.631,.043,.117,'ubDark'),(HL+2.476,.047,.116,'ubHigh'),(HL+2.69,.042,.108,'ubClay'),
                     (6.907,.076,.153,'ubDark'),(6.967,.064,.201,'ubHigh'),(7.048,.078,.231,'ubSlate')):
        e.b(0,-.045,z,8.04,b,t,m,'String course')
    for x,X in ((-3.98,-2.75),(-1.45,-.646),(.646,1.45),(2.75,3.98)):
        n=round((X-x)/.339)
        for i in range(n):e.place(ROSE,x+(i+.5)*(X-x)/n,-.072,HL+2.573)
    for j in range(46):
        x=(j-22.5)*.17
        e.b(x,-.075,6.828,.083,.135,.139,'ubClay','Lombard corbel')
        e.b(x,-.054,6.746,.049,.12,.047,'ubHigh','Dentil')


def roof():
    # Mansard section fits the street profile and EA ridgeline. No attic rooms.
    e=F
    section=[(-.34,HL+3.055),(-.339,7.032),(.845,9.969),(3.789,11.365),(6.224,10.12),(7.056,7.428),(7.056,HL+3.055)]
    H.section(section,-.084,7.932,'ubSlate','Slated mansard')
    for k,(a,b) in enumerate(zip(section[1:-2],section[2:-1])):
        x,z=a;X,Z=b;L=hypot(X-x,Z-z);m=round(L/.185)
        for j in range(m):
            t=(j+.5)/m
            xx=x+(X-x)*t-(Z-z)*.017/L
            zz=z+(Z-z)*t+(X-x)*.017/L
            H.b(xx,3.922,zz,.029,7.979,.028,'suSlate' if k%2 else 'suLead','Tail of slate')
            for l in range(7):
                y=.33+1.126*l+.533*(j%2)
                H.bar((xx-(X-x)*.431/m,y,zz-(Z-z)*.431/m),
                      (xx+(X-x)*.431/m,y,zz+(Z-z)*.431/m),.009,.011,'suSlate','Broken bond')
    H.rod((3.789,-.059,11.358),(3.789,7.919,11.358),.092,'suLead','Roll ridge',12)
    for k in (-1,1):
        y=3.922+k*3.918
        for (x,z),(X,Z)in zip(section[1:-2],section[2:-1]):
            H.bar((x,y,z+.07),(X,y,Z+.07),.203,.16,'ubDark','Party wall')
            H.bar((x,y,z+.169),(X,y,Z+.169),.239,.063,'suLimestone','Coping')
        x=1.588 if k==1 else 1.268
        H.b(x,y,10.146,.993,.462,1.369,'ubBrick','Chimney stack')
        for j in range(11):
            H.b(x,y,9.447+j*.114,1.006,.468,.009,'ubDust','Mortar')
        for z,w,v,h0 in ((10.743,1.097,.501,.084),(10.811,1.171,.527,.092),(10.918,1.221,.573,.136)):
            H.b(x,y,z,w,v,h0,'ubClay','Corbel')
        for j in (-1,0,1):
            xp=x+j*.354
            H.c(xp,y,11.192,.143,.452,'ubAsh','Clay pot',14,.115)
            H.c(xp,y,11.418,.141,.057,'ubClay','Lip',14)
            H.c(xp,y,11.449,.106,.007,'htCarbon','Opening',14)
    # Scalloped parapet and five groups of raised piers.
    for k in (-1,1):
        p=[(k*(1.138+2.843*i/25),7.119+.487*(.5+.5*cos(tau*i/25))) for i in range(26)]
        e.section([(k*1.138,7.039)]+p+[(k*3.981,7.039)],-.013,.319,'ubBrick','Swept parapet')
        for (x,z),(X,Z)in zip(p,p[1:]):
            e.bar((x,.128,z),(X,.128,Z),.399,.055,'ubClay','Terracotta crest')
            e.bar((x,.128,z+.041),(X,.128,Z+.041),.418,.019,'suSlate','Drip')
            if z>7.288:e.b((x+X)*.5,-.014,(z+7.152)*.5,.011,.013,z-7.15,'ubDust','Joint')
        for shift in (1.034,3.102):
            x=k*shift
            for side in (-1,1):
                a=e.sub(x+side*.233,-.064)
                for z,Z,w,v,m in ((6.229,6.332,.078,.099,'ubDark'),(6.332,6.382,.111,.171,'ubHigh'),
                     (6.382,6.681,.123,.201,'ubClay'),(6.681,6.806,.167,.279,'ubHigh'),(6.806,6.903,.188,.312,'ubDark'),
                     (6.903,7.027,.211,.361,'ubHigh'),(7.027,7.495,.131,.317,'ubBrick'),(7.495,7.677,.208,.377,'ubClay')):
                    a.b(0,.022,(z+Z)*.5,w,v,Z-z,m,'Terracotta corbel')
            e.b(x,.015,7.356,.515,.271,.571,'ubDark','Merlon')
            e.b(x,-.109,7.479,.391,.143,.337,'ubBrick','Cartouche')
            e.b(x,-.124,7.689,.437,.267,.061,'ubClay','Table')
            e.section([(x-.259,7.708),(x+.259,7.708),(x,7.924)],-.232,.186,'ubClay','Miniature pediment')
            for sign in (-1,1):
                e.bar((x+sign*.307,-.04,7.717),(x,-.04,7.928),.459,.041,'ubHigh','Hood')
            e.c(x,-.038,7.963,.082,.109,'ubDark','Pedestal',10,.098)
            e.bulb(x,-.038,8.081,.101,'ubClay','Ball finial',12)
        # Paired flanking dormers with turned lead cheeks.
        a=e.sub(k*1.962,.36)
        a.b(0,.68,7.945,1.317,1.216,1.434,'suLead','Dormer')
        a.b(0,.034,7.994,1.144,.054,1.016,'ubGlaze','Shadow')
        a.b(0,-.013,7.985,.933,.026,.823,'suGlass','Attic reflection')
        for z in (7.509,7.967,8.442):a.b(0,-.041,z,1.087,.089,.052,'suCoal','Transom')
        for i in range(6):
            a.b((i-2.5)*.194,-.038,8.168,.018,.062,.424,'suLead','Attic bars')
        for z in (8.091,8.272):a.b(0,-.041,z,.986,.045,.022,'suLead','Attic bars')
        for sign in (-1,1):
            a.b(sign*.532,-.026,7.978,.066,.13,1.019,'suBlack','Box')
            a.b(sign*.606,-.04,7.978,.087,.151,1.134,'suLead','Lead cheek')
        a.b(0,.542,8.596,1.438,1.446,.119,'suLead','Lead cap')
        a.b(0,-.183,8.565,1.512,.055,.076,'suSlate','Fascia')
    a=e.sub(0,-.057)
    a.b(0,.762,7.975,1.815,1.509,1.861,'ubBrick','Central dormer')
    a.b(0,-.035,7.925,.954,.061,1.412,'ubGlaze','Attic')
    a.b(0,-.076,7.895,.844,.034,1.294,'suGlass','Sky')
    for z in (7.185,7.868,8.588):a.b(0,-.101,z,.93,.054,.069,'suCoal','Rail')
    for k in range(1,5):a.b((k-2.5)*.164,-.103,8.209,.019,.019,.601,'suCoal','Glazing bar')
    for z in (8.112,8.319):a.b(0,-.104,z,.826,.021,.019,'suCoal','Glazing bar')
    for k in (-1,1):
        a.b(k*.649,-.091,8.08,.327,.263,1.064,'ubClay','Brick pier')
        for j in range(9):
            a.b(k*.649,-.223,7.634+.104*j,.324,.014,.007,'ubDust','Bed')
    for z,w,d0,t,m in ((8.584,1.718,.24,.063,'ubHigh'),(8.742,1.784,.279,.253,'ubClay'),(8.877,1.854,.312,.052,'ubHigh'),
                  (8.934,1.929,.373,.073,'ubDark'),(8.99,2.011,.412,.054,'ubClay'),(9.033,2.067,.427,.036,'suSlate')):
        a.b(0,-.066,z,w,d0,t,m,'Frieze')
    for j in range(5):a.place(ROSE,(j-2)*.319,-.224,8.741,0,.97)
    a.section([(-.878,9.06),(-.683,9.267),(-.521,9.328),(-.434,9.614),(.434,9.614),(.521,9.328),(.683,9.267),(.878,9.06)],-.043,1.294,'ubBrick','Raised gable')
    a.section([(-.559,9.56),(0,9.948),(.559,9.56)],-.193,.956,'ubDark','Gable')
    for k in (-1,1):
        a.bar((k*.576,-.154,9.569),(0,-.154,9.945),.312,.065,'ubHigh','Pitched hood')
        a.bar((k*.576,-.139,9.617),(0,-.139,9.995),.364,.032,'suSlate','Flashing')
        a.c(k*.765,-.052,9.183,.114,.228,'ubClay','Shoulder',8,.084)
        a.bulb(k*.765,-.052,9.373,.102,'ubHigh','Ball finial')
    a.b(0,-.154,9.531,1.059,.231,.073,'ubClay','Cornice')
    for j in range(3):a.place(ROSE,(j-1)*.265,-.121,9.398,0,.76)
def exterior():
    detail('1896 · red stock, stone pilasters and dressings')
    with g.prototype(SASH):h.sash(Frame(),0)
    sculpt();shopfront();brickwork()
    detail('slate and terracotta · roof and dormers')
    roof()
    # Low extension behind the pub, not the former six-metre-high box
    # running through the window wall of 111B.
    H.b(8.885,3.948,3.475,3.725,8.005,.21,'suSlate','Flat roof')
    for y in (.072,7.815):
        H.b(8.883,y,3.641,3.706,.197,.281,'ubBrick','Upstand')
        H.b(8.883,y,3.792,3.706,.212,.048,'suLead','Capping')
    for k in range(8):
        H.b(8.878,.629+k*.944,3.592,3.71,.018,.023,'suLead','Roll joint')


def cut_header(f,x,X,y,Y,u,v,h,Ht,m='suNavy',title='Lining'):
    if abs(x-X)>abs(y-Y):
        panel(f,x,u,y,Y,0,Ht,m,title)
        panel(f,v,X,y,Y,0,Ht,m,title)
        panel(f,u,v,y,Y,h,Ht,m,title)
    else:
        panel(f,x,X,y,u,0,Ht,m,title)
        panel(f,x,X,v,Y,0,Ht,m,title)
        panel(f,x,X,u,v,h,Ht,m,title)
def open_door(f,w,n,sign=1):
    # Painted leaf opened back into the room. Stops are separate from the jamb.
    d.door(f,w,n)
    a=f.sub((w*.5-.063)*sign,-.082,0,pi*.624*sign)
    c=-sign*(w-.142)*.5
    a.b(c,0,1.149,w-.142,.058,2.261,'suPaper','White door',r=.005)
    for side in (-1,1):
        for k in (-1,1):
            for z in (.507,1.579):
                center=c+k*(w-.179)*.224;W=(w-.171)*.381;ht=.693 if z<1 else 1.158
                a.b(center,.034*side,z,W,.031,ht,'suPale','Panel')
                a.b(center,.051*side,z,W-.066,.016,ht-.066,'suPaper','Raised field')
                for j in (-1,1):
                    a.b(center,.063*side,z+j*(ht-.037)*.5,W-.024,.018,.018,'htRail','Panel bead',r=.004)
                    a.b(center+j*(W-.037)*.5,.063*side,z,.018,.018,ht-.039,'htRail','Panel bead',r=.004)
    x=-sign*(w-.236)
    a.rod((x,-.107,1.092),(x,.107,1.092),.017,'suBrass','Handle spindle')
    for side in (-1,1):
        a.b(x,side*.033,1.09,.062,.017,.245,'suBrass','Plate')
        a.rod((x,side*.103,1.094),(x+.093*sign,side*.103,1.094),.02,'suBrass','Lever')
    for z in (.169,.972,1.999):a.c(0,.026,z,.014,.134,'suBrass','Hinge',8)
    a.b(c,.061,2.194,.244,.078,.068,'suBrass','Door closer')
    a.bar((c,.09,2.224),(c+.142,.227,2.248),.022,.021,'suBrass','Closer arm')
    a.bar((c+.142,.227,2.248),(.013,.081,2.344),.019,.021,'suBrass','Closer arm')
def stairs():
    """Three short flights fitted inside the public link. The plan establishes
    both ends and the turning direction. Treads are an architectural fit.
    """
    detail('G08 to landing 114 · painted stringers and oak rails')
    R=HL/21
    y1,y2=5.753,3.762
    x0,x1=4.239,5.917
    y0,y3=5.263,4.252
    # Light from stair sash, dark painted foot wall and closed side beyond.
    for x,X,y,Y in ((3.077,3.236,4.496,6.421),(3.22,7.017,6.246,6.423),(4.245,5.91,4.872,5.263)):
        panel(H,x,X,y,Y,0,HL+.052,'suPaper','Stair enclosure')
    # Side behind the lounge retained above the bottom of the public stair.
    panel(S,4.105,6.78,6.244,6.395,0,3.033,'suPaper','Top wall')
    panel(S,4.11,4.254,4.422,6.314,0,3.028,'suPaper','Recess')
    panel(S,4.254,5.94,4.351,4.491,0,3.028,'suPale','Landing return')
    # Rear wall on the courtyard: a single vertical stair light.
    for y,Y,z,Z in ((3.16,3.355,2.281,6.717),(4.174,4.49,2.284,6.717),(4.49,6.362,.0,6.717),
                    (3.355,4.174,2.284,4.469),(3.355,4.174,6.187,6.717)):
        panel(H,6.898,7.056,y,Y,z,Z,'suPlaster','Rear masonry')
    d.sash(H.sub(6.867,0,0,-pi/2),-3.767,.841,5.327,1.717,'suPaper',2,False)
    # Align the first landing to the finished boards in G08.
    panel(H,3.228,x0,4.478,6.239,-.012,.025,'suOak','Half landing')
    panel(H,x1,6.905,y0,6.244,9*R-.128,9*R,'suPaper','Quarter landing')
    panel(H,x1,6.905,3.263,y3,14*R-.13,14*R,'suPale','Quarter landing')
    # Handrails carried continuously around the outside of the turns.
    def guard(a,b):
        H.rod(a,b,.031,'suBrown','Turned oak handrail',12)
        for p in (a,b):
            H.bulb(*p,.034,'suBrown','End cap',8)
    def flight(x,y,t,start,N,run,w):
        a=H.sub(x,y,0,t);step=run/N
        for i in range(N):
            z=(start+i+1)*R;x=(i+.5)*step
            a.b(x,0,z-R*.789-.026,step+.001,w,1.578*R,'suPaper','Closed riser')
            a.b(x-.005,0,z-.017,step+.021,w,.034,'suOak','Tread')
            a.b(x+.007,0,z+.002,step-.043,w-.173,.006,'suScarlet','Runner')
            a.b(x-step*.5+.007,0,z,.023,w-.167,.011,'suBrass','Anti-slip nosing')
        a.bar((.0,0,start*R-.085),(run,0,(start+N)*R-.085),w,.133,'suPaper','Soffit')
        for k in (-1,1):
            y=k*(w*.5-.034)
            a.bar((0,y,start*R-.05),(run,y,(start+N)*R-.05),.065,.191,'suPaper','White string')
            yy=y-k*.03
            a.rod((.0,yy,start*R+.97),(run,yy,(start+N)*R+.97),.031,'suOak','Handrail',12)
            for j in range(N+1):
                z=(start+j)*R
                a.c(step*j,yy,z+.477,.02,.952,'suPaper','Baluster',8)
                if j in (0,N):
                    a.b(j*step,yy,z+.465,.071,.071,1.119,'suPaper','Newel',r=.007)
                    a.bulb(j*step,yy,z+1.036,.047,'suOak','Finial',8)
                else:
                    a.c(step*j,yy,z+.708,.026,.073,'suBeech','Turning',8)
                    a.c(step*j,yy,z+.311,.025,.223,'suPlaster','Turned spindle',8,.03)
    flight(x0,y1,.0,0,9,x1-x0,.98)
    flight(6.407,y0,-pi/2,9,5,y0-y3,.98)
    flight(x1,y2,pi,14,7,x1-x0,.98)
    for y,Y,z in ((6.18,5.263,9*R),(3.336,4.252,14*R)):
        guard((x1,y,z+.97),(6.825,y,z+.97))
        guard((6.825,y,z+.97),(6.825,Y,z+.97))
    H.b(3.635,6.234,1.313,.443,.029,.644,'suIndigo','Direction plate')
    H.text('UPSTAIRS',3.635,6.213,1.419,.056,'suPaper')
    H.text('→',3.635,6.213,1.211,.13,'suPaper')
    d.prints(H.sub(5.176,6.221),.654,2.818,1)
    # Seal non-public volume rather than modelling behind staff walls.
    panel(H,4.242,5.881,4.512,4.95,0,3.345,'suPale','Core')
    panel(H,5.881,6.902,4.512,5.261,0,1.31,'suPale','Core')
    panel(H,4.24,5.898,4.241,4.495,HL-.044,HL+3.021,'suLime','Core wall')
    panel(H,4.263,5.903,4.502,5.257,HL,HL+3.021,'suLime','Light shaft')
    panel(H,4.087,7.047,6.385,7.908,.074,HL+3.027,'ubBrick','Blank side beyond')
    panel(H,-.067,3.153,4.691,7.901,-.018,HL-.092,'suCoal','Behind passage')
    panel(H,7.025,10.736,4.555,7.979,0,3.394,'ubDark','Low rear wing')
    # Tread-line key points follow both landings, not a chord across the newels.
    path=[(3.621,2.416,0),(3.651,3.393,0),(3.672,4.309,0),(3.674,5.157,0),
          (3.701,5.533,0),(3.878,5.731,0),(4.239,y1,0),(x1,y1,9*R),(6.217,y1,9*R),
          (6.401,5.581,9*R),(6.407,y0,9*R),(6.407,y3,14*R),(6.4,3.934,14*R),(6.221,y2,14*R),
          (x1,y2,14*R),(x0,y2,HL),(3.583,3.813,HL)]
    for x,y,z,m in ((3.691,5.231,HL-.069,18),(5.921,5.642,HL+2.975,38),(3.672,3.774,HL+2.98,18)):
        H.c(x,y,z-.122,.159,.162,'suOpal','Opal light',16)
        H.light('SU | stair',(x,y,z-.236),m,.583,.504,colour=(1.,.892,.766))
    return path


def lining(a,width,windows=(),cap=True):
    # Front face toward negative local Y. Keep picture rails out of clear
    # glazing and run the shaped plaster continuously over the reveals.
    for y,z,b,t,m in ((.027,.107,.072,.148,'htPlaster'),(.034,.182,.055,.019,'htRail'),(.031,.203,.027,.021,'htSash')):
        a.b(width*.5,-y,z,width,b,t,m,'Skirting')
    segments=list(zip([0]+[x+w*.5 for x,w in windows],[x-w*.5 for x,w in windows]+[width]))
    for x,X in segments:
        a.b(.5*(x+X),-.005,2.724,X-x,.021,.579,'htNavy','Upper band')
        a.b(.5*(x+X),-.03,2.426,X-x,.043,.037,'htRail','Picture rail')
        a.b(.5*(x+X),-.039,2.453,X-x,.023,.014,'htPlaster','Picture rail')
    for x,w in windows:a.b(x,-.005,2.793,w+.01,.021,.449,'htNavy','Above the sash')
    if cap:h.cove(a,width)
def old_floor(f,x,X,y,Y,seed):
    f.b(.5*(x+X),.5*(y+Y),.012,X-x,Y-y,.024,'htBoard','Dark joints')
    rng=Random(seed)
    n=round((X-x)/.163);w=(X-x)/n
    for i in range(n):
        lo=y
        while lo<Y-.013:
            hi=min(Y,lo+rng.uniform(1.427,3.441))
            if hi>Y-.312:hi=Y
            u=x+(i+.5)*w
            f.b(u,(lo+hi)*.5,.022,w-.002,hi-lo-.0017,.008,
                  rng.choices(['htFloor','htOak','htPale','htSap','htHoney'],weights=[14,19,4,6,3])[0],'Worn plank')
            # Short, directionally worn edges keep the boards from looking
            # freshly sawn. Grain and broad rubbing come from the material.
            scuff=Random(seed+97*i+int(1000*lo))
            for j in range(scuff.randint(1,5)):
                side=scuff.choice((-1,1));size=min(scuff.uniform(.026,.179),(hi-lo)*.41)
                v=scuff.uniform(lo+.5*size,hi-.5*size)
                f.b(u+side*(.5*w-scuff.uniform(.008,.023)),v,.0263,scuff.uniform(.002,.006),
                    size,.0007,scuff.choice(('htEnd','htAsh','htBeech')),'Worn arris',a=scuff.uniform(-.027,.021))
            if i%3==2:
                for k in (-1,1):f.c(u+k*.043,lo+.027,.0262,.0028,.001,'htBurnish','Sunk nail',7)
            lo=hi

def lights(f,x,y,watts):
    a=f.sub(x,y,3.017)
    a.c(0,0,-.026,.123,.044,'htSash','Ceiling mount',20)
    a.c(0,0,-.06,.092,.041,'htLamp','Diffuser',24,.101)
    a.light('Huntley | ceiling glow',(0,0,-.14),watts,.482,.499,colour=(1.,.846,.628))
def flank(f,x,y,z,orientation):
    h.sconce(f.sub(x,y,z,orientation))
def central_ceiling():
    detail('111 · openings and ceilings')
    for x,X,y,Y in ((-.161,4.237,-.064,7.926),(4.235,7.051,-.064,3.264),(4.232,7.051,6.238,7.938)):
        panel(H,x,X,y,Y,3.046,HL,'suPaper','Floor over pub')
    panel(H,7.04,10.745,-.077,8.003,3.046,3.376,'suPaper','Over back bar')
    panel(S,-.223,7.056,-.05,7.933,3.018,3.077,'htPlaster','Plaster ceiling')
    panel(H,4.24,6.981,3.182,3.274,2.277,3.292,'suNavy','Raking stair apron')
    panel(H,6.902,7.037,3.181,4.581,2.266,3.101,'suNavy','Stair return')
    panel(H,4.172,4.239,3.178,4.539,2.283,3.234,'suNavy','Stair return')
    panel(H,4.174,6.974,3.195,4.48,2.272,2.302,'suBlueGrey','Under stair')
    for z in (2.273,2.987):
        H.b(5.552,3.157,z,2.834,.079,.036,'suBlue','Rail')
    # H-front masonry is already pierced in brickwork().
    for y,Y in ((.023,1.292),(2.35,3.392),(4.45,5.491),(6.553,7.565)):
        panel(S,-.016,.035,y,Y,0,3.02,'htSmoke','Sash pier')
    for z,Z in ((0,.682),(2.457,3.026)):
        panel(S,-.016,.035,.025,7.541,z,Z,'htSmoke','Front reveal')
    panel(S,.018,7.055,-.072,.189,0,3.037,'htSmoke','West party wall')
    panel(S,.017,7.054,7.548,7.922,0,3.037,'ubBrick','East return')
    panel(S,.021,4.119,7.515,7.551,0,3.023,'htSmoke','Chimney wall')
    panel(S,4.052,4.141,4.493,7.528,0,3.023,'htPigment','East alcove')
    # A to C is a broad opening, whereas A to B has a single passage.
    cut_header(S,.024,4.087,4.491,4.627,.367,2.724,2.65,3.023,'htPigment','Lounge arch')
    cut_header(S,2.998,3.126,.167,3.16,1.817,2.842,2.362,3.025,'htSmoke','Side room opening')
    cut_header(S,2.998,3.124,3.155,4.541,3.269,4.356,2.367,3.025,'htPigment','114 to 111A')
    panel(S,3.114,6.922,3.119,3.267,0,3.02,'htSmoke','Dining room return')
    open_door(S.sub(3.052,3.816,0,-pi/2),1.055,'',1)
    # Stained ash jambs at the wider lounge opening.
    for x in (.357,2.731):
        S.b(x,4.566,1.346,.061,.182,2.676,'htSash','Stop')
        for y in (4.451,4.664):
            S.b(x,y,1.344,.091,.038,2.684,'htRail','Rebate')
    for y in (4.474,4.653):S.b(1.548,y,2.642,2.468,.06,.102,'htRail','Head')
    for side in (-1,1):
        a=S.sub(3.059,2.325,0,side*pi/2)
        for x in (-.493,.493):
            a.b(x,-.073,1.189,.058,.053,2.373,'htSash','Stop')
            a.b(x,-.105,1.202,.11,.039,2.391,'htRail','Rebate')
        a.b(0,-.087,2.36,1.118,.066,.081,'htRail','Head')
    old_floor(S,.011,2.999,.108,4.548,6384)
    old_floor(S,.017,4.084,4.548,7.542,95203)
    old_floor(S,2.999,6.866,.131,3.138,3159)
    old_floor(S,2.999,4.229,3.239,4.515,17845)
    # Floor finish extends to the edge of the landing. Actual tread tops
    # remain visible at the door threshold.
    S.b(3.059,3.809,.03,.243,1.014,.022,'suBrass','Landing threshold')
    w=S.sub(.036,.139,0,pi/2)
    lining(w,7.374,((1.681,1.137),(3.783,1.137),(5.885,1.137)))
    for j,(y,watts) in enumerate(((1.82,43),(3.922,29),(6.024,38))):
        S.light('Huntley | panel daylight',(.166,y,1.573),watts,.876,1.453,(3.164,y+.263,1.128),(.688,.809,1.))
    for x,y in ((.898,5.561),(2.94,5.561),(1.454,1.995),(1.624,3.957),(5.262,1.617)):
        lights(S,x,y,10.73)
    S.b(1.153,4.907,3.003,.42,.199,.018,'htSash','Return air')
    for j in range(11):S.b(1.153+(j-5)*.032,4.907,2.99,.014,.157,.008,'htBurnish','Slot')
    S.c(2.243,5.168,2.993,.062,.044,'htRail','Ceiling cap',17)
    for i in range(12):
        S.c(2.243+.039*cos(i*pi/6),5.168+.039*sin(i*pi/6),2.969,.004,.004,'htFilm','Vent',6)

def interval(f,sign):
    """A half-played quiz, not permanent furnishings. Top of the elm boards at 460 mm."""
    def mat(x,y,shade,drink=-1):
        a=f.sub(x,y)
        a.c(0,0,.00115,.052,.0023,'htWeb','Pressed board',36)
        a.c(0,0,.0025,.051,.0004,'htPot','Beer mat border',36)
        a.c(0,0,.00282,.0478,.00026,shade,'Beer mat print',36)
        a.c(0,0,.00306,.043,.00025,'htIvory','Mat inner rim',36)
        a.c(0,0,.00334,.041,.00032,shade,'Mat ground',36)
        if drink<0:
            for i in range(8):
                v=a.sub(a=i*pi/4)
                v.b(0,.031,.0037,.0018,.009,.00035,'htPot','Dial on board')
            a.b(0,.011,.00376,.002,.029,.00037,'htPot','Minute hand')
            a.sub(a=2.11).b(0,.008,.00396,.0026,.017,.00037,'htPot','Hour hand')
        else:
            a.place('SU | glass '+str(drink),.002,-.002,.00055)
    if sign==-1:
        mat(.403,.054,'htRed',1)
        mat(.247,.079,'htBlue')
        note=f.sub(-.096,.017,.0017,.093)
        note.b(0,0,-.00075,.152,.212,.0018,'htPot','Folded answer slip')
        note.b(0,.078,.00029,.138,.038,.00021,'htTeal','Header')
        note.text('Q U I Z',0,.079,.00042,.019,'htPot',angle=0,depth=.00014)
        for k in range(6):
            v=.038-.024*k
            note.b(.005,v,.00033,.113,.00082,.0003,'htLightBlue','Answer line')
            note.c(-.062,v+.003,.00033,.0024,.00027,'htRuby','Index',10)
        pen=f.sub(-.242,.017,.0045,1.281)
        for x,X,r,R,m in ((-.087,-.073,.00036,.0044,'htHoney'),(-.073,.059,.0044,.0044,'htIris'),(.059,.068,.0044,.0044,'htSilver'),(.068,.076,.0044,.0044,'htRuby')):
            pen.rod((x,0,0),(X,0,0),r,m,'Pencil',6,R)
    else:
        mat(-.461,.053,'htTeal',0)
        mat(-.283,-.053,'htRed',1)
        mat(.376,.102,'htBlue')
        # A slightly fanned stack of events programmes, each with its own spine.
        for k in range(3):
            q=f.sub(.083,.007,.0065*k,pi-.178+.103*k)
            q.b(0,0,.0032,.159,.218,.0064,'htPot','Rag page block')
            q.b(0,0,.00631,.164,.223,.00037,('htMint','htIris','htBlue')[k],'Programme')
            q.b(-.081,0,.0032,.002,.223,.0064,'htBlue','Stitched spine')
            if k==2:
                q.c(.007,.014,.00672,.053,.00038,'htIris','Stage print',36)
                for j in range(8):
                    q.b((j-3.5)*.014,-.021+.006*sin(j*.7),.007,.006,.074+.009*j,.00022,'htRed','Stage print')
                q.text('T H E A T R E',0,.084,.00671,.016,'htPot',angle=0,depth=.00018)
                q.b(-.011,-.089,.00676,.099,.0025,.00033,'htPot','Imprint')
                q.b(.055,-.089,.00676,.013,.0025,.00033,'htPot','Imprint')


def black_room():
    # 111C. Looking towards the chimney, the sole sash is on the left.
    q=S.sub(2.074,7.519)
    detail('111C · hearth and mantelpiece')
    h.fireplace(q)
    detail('111C · glazed trophy cases')
    h.cabinets(q)
    detail('111C · plaster and wall lamps')
    east=S.sub(4.048,7.516,0,-pi/2)
    lining(east,2.899)
    lining(S.sub(.032,7.514),4.013)
    h.cove(q.sub(-.748,-.264),1.496)
    h.cove(q.sub(-.735,0,0,-pi/2),.258,False)
    h.cove(q.sub(.735,-.263,0,pi/2),.258,False)
    flank(S,.073,6.912,1.955,pi/2)
    flank(S,3.997,5.964,1.875,-pi/2)
    a=east.sub(.851,-.041,1.731)
    for r,y,d0,m in ((.401,0,.052,'htDarkWood'),(.388,-.045,.021,'htGold'),(.37,-.05,.029,'htBlack'),(.333,-.067,.023,'htBurnish')):
        a.rod((0,y,0),(0,y-d0,0),r,m,'Round shield mount',48)
    h.escutcheon(a.sub(0,-.094))
    for x in (1.206,2.583):
        east.b(x,-.038,.35,.142,.028,.084,'htBlack','Recessed socket')
        for k in (-1,1):east.b(x+k*.032,-.053,.35,.036,.008,.024,'htFilm','Plug')
    detail('111C · channel-backed settees')
    for sign in (-1,1):
        a=S.sub(2.04+1.422*sign,5.799,0,-sign*pi/2)
        a.place(h.SETTEE,0,0,-.0075,0,(.781,1.,1.))
        a.place(h.TABLE,-.066*sign,-.735,-.009,0,(.727,1.,1.))
        interval(a.sub(-.066*sign,-.735,.460),sign)
    S.place('SU | upholstered stool',2.817,4.884,.018)
    S.light('Huntley | from 111A',(2.21,4.387,2.099),21,1.468,1.219,(2.069,7.037,1.377),(1.,.889,.764))

def rackets():
    q=Frame()
    with g.prototype(RACKET):
        # A vintage squash racket with distinct rim and crossed string bed.
        q.c(0,0,.193,.021,.361,'htDarkWood','Ash handle',9,.017)
        q.c(0,0,.107,.028,.207,'htWeb','Leather grip',9,.024)
        for j in range(12):q.c(0,0,.013+j*.016,.028-j*.00022,.003,'htAshes','Bound grip',9)
        for sign in (-1,1):
            q.bar((.004*sign,0,.313),(.106*sign,0,.415),.023,.021,'htHoney','Fork')
        for yr,r0,m in ((0,.014,'htAsh'),(-.009,.006,'htDarkWood')):
            filament(q,[(.131*cos(i*tau/32),yr,.526+.188*sin(i*tau/32)) for i in range(33)],r0,m,'Racket rim',6)
        for k in range(-5,6):
            x=k*.021;half=.184*sqrt(1-(x/.13)**2)
            q.rod((x,-.003,.526-half),(x,-.003,.526+half),.0018,'htIvory','Gut',4)
        for k in range(-7,8):
            z=k*.023;half=.128*sqrt(1-(z/.184)**2)
            q.rod((-half,0,.526+z),(half,0,.526+z),.0019,'htIvory','Gut',4)
        q.c(0,0,.228,.024,.035,'htGold','Band',9)
def crest(q,x,y,z,size=1.):
    a=q.sub(x,y,z)
    t=size
    # Quartered blue and gold shield. Graphic devices modelled as relief.
    poly=[(-.318,.373),(.318,.373),(.318,-.019),(.276,-.19),(.168,-.311),(0,-.399),(-.168,-.311),(-.276,-.19),(-.318,-.019)]
    for k,d0,m in ((1.,.0,'htDarkWood'),(.953,-.035,'ubCanary')):
        a.section([(v*k*t,w*k*t)for v,w in poly],d0-.025,d0,m,'Quartered badge')
    a.section([(-.304*t,0),(0,0),(0,.361*t),(-.304*t,.361*t)],-.067,-.064,'suBlue','Field')
    a.section([(0,0),(.304*t,0),(.254*t,-.18*t),(.153*t,-.294*t),(0,-.366*t)],-.068,-.064,'suBlue','Field')
    for k in (-1,1):
        for l in (-1,1):
            v=a.sub(k*.15*t,-.079,l*.158*t)
            m='suBlue' if k==l else 'ubCanary'
            if k<0 and l<0:
                for j in range(3):
                    filament(v,[((i-4)*.027*t,0,t*((j-1)*.057+.018*sin(i*pi*.36)))for i in range(9)],.011*t,m,'Wave',5)
            else:
                for j in range(6):
                    ang=(j+1)*tau/6
                    v.rod((0,0,0),(.079*t*cos(ang),0,.086*t*sin(ang)),.018*t,m,'Charge',6,.012*t)
                v.bulb(0,0,0,.031*t,m,'Badge centre',7)
def circular(f,x,y,w=.696):
    # Butler's table, three boards, chamfered edge and foot with adjustable pads.
    a=f.sub(x,y)
    a.c(0,0,.786,w*.5,.056,'htOak','Round table',32)
    a.c(0,0,.813,w*.49,.003,'htHoney','Worn top',32)
    a.c(0,0,.754,w*.426,.012,'htEnd','Edge',32)
    for j in (-1,1):a.b(0,j*w*.136,.815,w*.93,.002,.001,'htDarkWood','Joint')
    a.c(0,0,.41,.041,.677,'suBlack','Pedestal',12)
    a.c(0,0,.072,.083,.061,'suBlack','Flange',12,.062)
    for i in range(4):
        t=tau*i/4+.553
        b=a.sub(a=t)
        b.bar((.018,0,.069),(.261,0,.055),.043,.026,'suBlack','Foot')
        b.c(.235,0,.044,.021,.036,'suBlack','Glide',9)
def white_room():
    # 111A faces back in the opposite direction to the dark fireplace.
    detail('111A · pale stone chimneypiece, rackets and blue quarterings')
    a=S.sub(1.612,.184,0,pi)
    a.b(0,-.131,1.522,1.568,.278,3.025,'htPigment','Chimney breast')
    a.b(0,-.139,2.719,1.59,.283,.548,'htNavy','Band')
    lining(a.sub(-.781,-.275),1.565)
    lining(S.sub(2.991,.19,0,pi),2.957)
    a.b(0,-.308,.517,.956,.108,.982,'htIron','Insert')
    a.b(0,-.397,.486,.692,.082,.684,'htCarbon','Dark iron back')
    a.b(0,-.579,.06,1.51,.753,.062,'htBurnish','Hearth')
    for sign in (-1,1):
        b=a.sub(.589*sign,-.418)
        b.b(0,0,.573,.238,.231,1.023,'suCut','Marble jamb')
        for x in (-.094,.094):
            b.b(x,-.113,.574,.026,.036,1.031,'htRail','Quirk')
        for j in range(5):b.b(.031*(j-2),-.123,.573,.011,.028,.731,'htPlaster','Fluting')
        for z,w,d0,t,m in ((.114,.297,.284,.115,'suLime'),(.205,.274,.247,.052,'suCloud'),(.945,.271,.286,.064,'suPaper'),
                        (1.029,.306,.308,.137,'suCut'),(1.123,.342,.341,.064,'suPaper')):
            b.b(0,0,z,w,d0,t,m,'Capital')
        b.rod((0,-.141,1.03),(0,-.17,1.03),.059,'suPale','Patera',13)
        b.rod((0,-.153,1.03),(0,-.181,1.03),.032,'suPaper','Patera',12)
        for k in range(5):a.place(h.TILE,sign*.409,-.368,.233+k*.14,0,.992)
        a.place(RACKET,sign*.562,-.325,1.516)
    for z,w,d0,t,m in ((.992,1.036,.157,.177,'suCut'),(1.084,1.364,.183,.058,'suCloud'),
                      (1.177,1.493,.314,.112,'suLime'),(1.251,1.538,.354,.044,'suPaper')):
        a.b(0,-.411,z,w,d0,t,m,'Mantel')
    for i in range(11):a.b((i-5)*.077,-.47,.998,.039,.078,.093,'suPaper','Frieze')
    for i in range(9):
        a.b(.058*(i-4),-.549,.301,.017,.026,.287,'htBurnish','Iron grate')
    for z in (.169,.321,.445):
        a.b(0,-.559,z,.563,.022,.019,'htNickel','Grate')
    crest(a,0,-.291,1.871,1.17)
    flank(S,.074,.929,1.929,pi/2)
    flank(S,2.962,.915,1.924,-pi/2)
    # Two shorter chestnut seats by the opposite fire.
    for k in (-1,1):S.place(h.SETTEE,1.589+1.061*k,1.129,-.007, -k*pi/2,(.54,.875,.949))
    S.place(h.TABLE,1.597,1.448,-.009,pi*.5,(.524,1.19,1.))
    for y,Y in ((.197,1.778),(2.911,3.258),(4.405,4.496)):
        lining(S.sub(2.986,Y,0,-pi/2),Y-y,cap=False)
    h.cove(S.sub(2.985,4.472,0,-pi/2),4.275)
    # The long rowing blade over the side-room opening.
    a=S.sub(2.947,2.277,2.712,-pi/2)
    a.rod((-1.186,0,0),(1.276,0,0),.028,'htDarkWood','Ash shaft',10,.042)
    a.section([(-1.195,.011),(-.956,.079),(-.496,.078),(-.359,.013),(-.513,-.076),(-1.132,-.078)],-.041,.035,'htEnd','Oar blade')
    a.text('UNIVERSITY   •   ROWING',.048,-.046,0,.053,'htIvory')
    circular(S,.562,3.674,.707)
    for x,y in ((.492,3.114),(.514,4.249),(1.022,3.337)):
        S.place('SU | upholstered stool',x,y,.014)
    # Black mug and folded paper on the street-window table.
    b=S.sub(.519,3.493,.817)
    b.c(0,0,.052,.041,.104,'htBlack','Stoneware mug',21,.046)
    b.c(0,0,.104,.043,.002,'htDarkWood','Coffee',21)
    b.c(0,0,.105,.034,.001,'htEnd','Crema',21)
    filament(b,[(.039+.033*sin(i*pi/11),0,.056+.032*cos(i*pi/11))for i in range(12)],.006,'htBlack','Handle',7)
    b=S.sub(.618,3.813,.82,-.489)
    b.b(0,0,0,.142,.193,.007,'suPaper','Folded sheet')
    b.b(0,.061,.004,.124,.032,.002,'suBlue','Masthead')
    for k in (-1,1):
        for i in range(9):b.b(k*.033,.033-i*.013,.004,.052,.003,.002,'suSlate','Letterpress')
    S.b(.387,2.517,.462,.463,.781,.868,'htBlack','Cupboard')
    S.b(.396,2.51,.91,.492,.817,.059,'htDarkWood','Top')
    S.b(.387,2.588,.949,.423,.53,.021,'suJade','Felt mat')
    S.light('Huntley | bookend',(1.491,3.079,2.502),15,1.062,.942,(1.577,.211,1.316),(1.,.881,.726))


def plywood():
    # Bent plywood over two hoops, with wrap-around back and visible edge
    # veneers. Feet bear on the finish rather than the subfloor.
    f=Frame()
    with g.prototype(SEAT):
        for k in (-1,1):
            x=k*.196
            f.rod((x,-.206,.029),(x,-.169,.435),.014,'htBlack','Front leg',8)
            f.rod((x,.209,.029),(x,.163,.433),.014,'htBlack','Back leg',8)
            f.rod((x,.163,.411),(x,.233,.819),.012,'htBlack','Upright',8)
            f.rod((x,-.166,.397),(x,.164,.397),.013,'htBlack','Side rail',8)
            for j in (-1,1):
                f.c(x,j*.209,.032,.017,.019,'htCarbon','Glide',8)
                f.rod((x,.188*j,.413),(-x,.188*j,.413),.012,'htBlack','Tie rod',8)
        f.b(0,0,.43,.403,.391,.027,'htEnd','Veneers',r=.011)
        f.b(0,0,.447,.405,.391,.013,'htHoney','Seat',r=.005)
        for y,z in ((.198,.584),(.226,.775)):f.rod((-.193,y,z),(.193,y,z),.012,'htBlack','Back tie',8)
        for i in range(13):
            x=.032*(i-6)
            y=.207-.87*x*x
            f.b(x,y,.705,.034,.026,.147,'htAsh','Steam-bent back',a=-1.65*x)
            f.b(x,y,.781,.034,.026,.009,'htEnd','Laminated edge',a=-1.65*x)
        for k in (-1,1):
            for z in (.659,.749):f.rod((k*.184,.159,z),(k*.184,.184,z),.006,'htGold','Screw',7)
def dining_room():
    detail('111B · back room, paddles and mismatched sashes')
    # The two courtyard windows have different stool heights, visible in
    # Huntley.JPG. Their clear glazing opens onto the low wing, not a wall.
    a=S.sub(6.759,0,0,-pi/2)
    for y,Y in ((.173,.625),(1.638,1.971),(2.791,3.208)):
        panel(S,6.766,7.057,y,Y,0,3.03,'ubBrick','Rear masonry')
        panel(S,6.729,6.779,y,Y,0,3.03,'htSmoke','Masonry lining')
    for i,(y,w,z) in enumerate(((1.128,1.014,.781),(2.381,.824,1.247))):
        Z=2.655
        for low,high in ((0,z),(Z,3.021)):
            panel(S,6.75,7.056,y-w*.5,y+w*.5,low,high,'ubBrick','Rear masonry')
            panel(S,6.729,6.771,y-w*.5,y+w*.5,low,high,'htSmoke','Masonry lining')
        b=a.sub(-y)
        for k in (-1,1):
            b.b(k*.5*w,.101,(Z+z)*.5,.087,.419,Z-z,'htSash','Box')
            b.b(0,.105,(Z+z)*.5+k*.5*(Z-z),w+.133,.398,.102,'htRail','Painted head')
            b.b(k*.5*w,-.067,(Z+z)*.5,.139,.066,Z-z+.174,'htRail','Lining')
        for k in (0,1):
            lo=z+(Z-z)*.5*k;hi=lo+(Z-z)*.5
            leaf=b.sub(0,.059+.064*k)
            for sgn in (-1,1):
                leaf.b(sgn*(w*.5-.053),0,(lo+hi)*.5,.048,.073,hi-lo,'htSash','Stile')
                leaf.b(0,0,(lo+hi)*.5+sgn*(hi-lo-.049)*.5,w-.073,.069,.049,'htSash','Rail')
            if not i:leaf.b(0,0,(lo+hi)*.5,.026,.066,hi-lo-.052,'htSash','Vertical bar')
            if i and k:leaf.b(0,0,(lo+hi)*.5,w-.087,.062,.025,'htSash','Horizontal bar')
            leaf.b(0,0,(lo+hi)*.5,w-.111,.008,hi-lo-.049,'clearPane'if k else 'ubEtch','Sash glass')
        b.b(0,.332,Z+.086,w+.239,.093,.125,'suCut','Lintel')
        b.b(0,.336,z-.076,w+.267,.189,.116,'suCloud','Stone sill')
        for k in (-1,1):
            b.b(k*w*.508,-.081,(z+Z)*.5,.064,.036,Z-z+.148,'htRail','Cut lining')
            b.b(k*w*.54,-.101,(z+Z)*.5,.019,.017,Z-z+.149,'htSash','Lamb’s tongue')
        b.b(0,-.102,z-.074,w+.191,.206,.046,'htSash','Window board')
        b.b(0,-.047,.389,w*.682,.074,.472,'htPlaster','Radiator')
        for j in range(14):b.b((j-6.5)*w*.0456,-.091,.389,.026,.028,.418,'htRail','Pressed fin')
        S.light('Huntley | back court',(6.526,y,1.947),27 if i else 33,w*.833,1.27,(4.762,y+.201,.773),(.727,.851,1.))
    # Shallow pilaster and interior battery.
    S.b(4.697,.254,1.518,1.647,.159,3.036,'htPigment','Pilaster')
    S.b(4.702,.264,2.717,1.653,.171,.566,'htNavy','Band')
    lining(S.sub(6.763,.197,0,pi),3.619)
    lining(S.sub(3.126,3.111),3.607)
    lining(S.sub(6.729,3.109,0,-pi/2),2.917,((.729,.862),(1.982,1.053)))
    lining(S.sub(3.141,.209,0,pi/2),1.591)
    a=S.sub(4.682,.344,0,pi)
    d.mirror(a,0,-.034,1.681,1.043,.787)
    for side in (-1,1):
        b=a.sub(side*.683,-.052,1.127)
        b.section([(-.075,0),(.075,0),(.076,.732),(.022,.842),(.022,1.196),(-.026,1.196),(-.026,.842),(-.075,.73)],
                  -.064,-.013,'htAsh' if side<0 else 'htDarkWood','Paddle')
        b.c(0,-.036,1.131,.034,.263,'htBlack','Grip',9)
        b.text('S C',0,-.068,.588,.052,'htBlue'if side<0 else'htIvory')
    a=S.sub(6.704,1.808,1.398,-pi/2)
    a.place(RACKET,0,-.032,.0,0,.874)
    flank(S,6.145,.226,1.962,pi)
    flank(S,3.614,.217,1.991,pi)
    flank(S,4.677,3.085,1.991,0)
    # Deliberate circulation gap between the two pairs of tables.
    for x,y,chairs in ((3.811,.791,((-.321,.416,2.47),(.413,.27,-1.15))),
                       (5.903,.849,((-.463,.237,1.287),(.246,.471,-.381))),
                       (5.943,2.529,((-.473,-.217,1.89),(.196,-.451,3.512))),
                       (3.789,2.705,())):
        circular(S,x,y,.657)
        for X,Y,t in chairs:S.place(SEAT,x+X,y+Y,.002,t)
    S.place('SU | upholstered stool',4.297,2.668,.021)
    S.place('SU | glass 0',5.858,.849,.816)
    S.place('SU | glass 1',3.848,.741,.816)
    S.b(4.691,1.982,2.992,.535,.232,.037,'htSash','Vent frame')
    for i in range(14):S.b(4.691+(i-6.5)*.034,1.982,2.969,.019,.198,.014,'htBurnish','Vent')

def booth():
    with g.prototype(BOOTH):
        f=Frame()
        # Timber end screens, piped pads, button studs and loose stools.
        u.seating(f,1.458,'suJade')
        for k in (-1,1):
            f.b(k*.707,-.221,.631,.068,1.179,1.222,'suOak','Booth end')
            f.b(k*.654,-.228,.76,.061,1.057,.827,'suJade','Padded panel',r=.026)
            f.b(k*.701,-.225,1.237,.087,1.198,.062,'suBeech','Cap',r=.011)
            for j in range(3):
                for z in (.816,1.038):
                    f.bulb(k*.616,.071-.299*j,z,.012,'suBrass','Stud',7)
            f.b(k*.614,-.729,.411,.016,.071,.118,'suBlack','Socket')
            for i in range(2):f.b(k*.604,-.728,.387+i*.045,.009,.041,.029,'suSlate','Outlet')
        for i in range(7):f.bulb((i-3)*.178,.198,1.038,.011,'suBrass','Stud',7)
        for x in (-.624,.624):f.b(x,-.134,.644,.087,.841,.147,'suJade','Return',r=.023)
        circular(f,0,-.819,.619)
        for k in (-1,1):
            f.c(k*.095,-.84,.819,.053,.004,'htIvory','Beer mat',15)
            f.c(k*.095,-.84,.822,.037,.003,'suBlue','Beer mat',15)
        f.place('SU | glass 0',-.095,-.84,.824)
        f.place('SU | upholstered stool',-.132,-1.317,.014)
        f.b(.404,.191,1.402,.171,.062,.196,'suCream','Table notice')
        f.b(.404,.154,1.445,.129,.011,.047,'htRuby','Notice')
        u.lines(f,.403,.152,1.387,.117,4,'suNavy')
def ground():
    detail('G08 · entrance and public bar')
    f=H
    cut_header(f,-.008,10.74,-.173,.053,2.196,4.217,2.622,3.652,'suNavy','Entrance wall')
    u.gate(f.sub(3.209,-.053),1.867,'The Huntley','suBrown')
    f.b(3.207,-.036,.016,1.919,.429,.027,'suBeech','Threshold')
    # The public link through Lewis’s at the side stays walkable. The
    # Gower Place frontage is seen as a closed, glazed door assembly.
    cut_header(f,-.161,5.894,4.429,4.572,3.103,4.239,2.369,3.035,'suNavy','Stair wall')
    # The flight turns across this part of the back bar. Its lowest
    # soffit here is 2.14 metres. Terminate the partition below the flight.
    panel(f,5.894,6.918,4.429,4.572,0,2.021,'suNavy','Lowered back wall')
    panel(f,6.918,10.74,4.429,4.572,0,3.035,'suNavy','Back wall')
    panel(f,-.092,3.178,4.574,4.768,.04,3.053,'suNavy','Booth wall')
    panel(f,-.071,3.148,7.87,7.936,.001,3.046,'ubBrick','East wall')
    cut_header(f,8.883,9.056,.048,4.474,.389,2.047,2.442,3.028,'suNavy','Rear opening')
    panel(f,10.549,10.744,.039,4.59,.0,3.126,'suNavy','Rear end')
    u.plank(f,-.096,10.631,.047,4.541,.023,.143)
    for t,w in ((f.sub(.023,4.422),3.055),(f.sub(4.294,4.422),1.591),(f.sub(6.919,4.422),1.947),(f.sub(9.037,4.422),1.468),
                (f.sub(2.141,.061,0,pi),2.224),(f.sub(8.85,.06,0,pi),4.556),
                (f.sub(8.881,4.388,0,-pi/2),2.305),(f.sub(10.547,4.428,0,-pi/2),4.396)):
        d.trim(t,w,0,3.036)
    # White reused door open in the stair lobby (cupboard wall beyond).
    a=f.sub(3.671,4.502)
    d.door(a,1.102,'Upstairs')
    b=a.sub(-.449,.481)
    b.b(0,0,1.128,.054,.923,2.239,'suPaper','Painted return')
    b.b(.034,.021,1.283,.029,.323,1.276,'suPale','Inset panel')
    b.b(.059,.021,1.283,.027,.276,1.244,'htSash','Glazing bead')
    b.b(.062,.372,1.078,.037,.093,.294,'suBrass','Lever plate')
    b.rod((.132,.363,1.129),(.132,.251,1.129),.018,'suBrass','Latch')
    # Pub equipment grouped by use. Brass downstands read separately in
    # the plate-glass reflections.
    detail('G08 · upholstered bays and polished high shelf')
    booth()
    for x in (.791,2.287):f.place(BOOTH,x,3.975,.018)
    f.place(BOOTH,1.129,.531,.018,pi)
    d.mirror(f,1.572,4.389,1.977,1.015,.776)
    for x in (.492,2.548):d.sconce(f,x,4.35,1.915,True)
    d.sconce(f.sub(.826,.118,0,pi),0,0,1.931,True)
    crest(f.sub(1.623,.092,0,pi),0,-.037,1.871,.715)
    d.mirror(f.sub(10.502,1.841,0,-pi/2),0,0,1.741,1.038,.831)
    # Rear bay, bench and stools. No access to any non-public room.
    a=f.sub(9.816,3.976)
    u.seating(a,1.289,'suJade')
    circular(a,0,-.856,.684)
    a.place(SEAT,.147,-1.397,0,pi+.183)
    d.sconce(f,9.829,4.299,2.056,True)
    d.prints(f.sub(9.786,.081,0,pi),.691,1.684,1)
    a=f.sub(6.567,.093,0,pi)
    a.b(0,-.109,.538,4.151,.176,1.097,'suPaper','Wainscot')
    for j in range(31):a.b((j-15)*.133,-.21,.536,.008,.026,1.009,'suPale','Panelling')
    a.b(0,-.216,1.091,4.173,.397,.061,'suBeech','Shelf',r=.019)
    for i in range(5):
        x=(i-2)*.787
        a.b(x,-.307,.989,.035,.265,.13,'suBlack','Corbel')
        a.place(SEAT,x,-.708,.011,pi,(.981,.981,1.451))
        if i%2==1:
            a.b(x,-.254,1.256,.113,.057,.244,'suPaper','Notice')
            a.b(x,-.289,1.31,.106,.016,.11,'suTobacco','Notice header')
            u.lines(a,x,-.303,1.205,.091,3,'suCoal')
    for x in (-1.303,1.378):d.sconce(a,x,-.05,1.951,True)
    crest(a,.25,-.035,1.904,.879)
    d.board(a,1.914,-.019,1.815,.548,.847,'The Huntley')
    d.prints(a.sub(-1.937,-.015),.46,1.819,0)
    for x in (2.281,5.739,7.592):
        f.c(x,2.038,2.998,.073,.104,'suBrass','Ceiling rose',10)
        f.c(x,2.038,2.823,.014,.282,'suBrass','Pendant drop')
        f.c(x,2.038,2.65,.141,.158,'suBrass','Pendant shade',18,.107)
        f.c(x,2.038,2.563,.134,.019,'suGreyLamp','Opal',16)
    u.lamp_grid(f,.022,10.468,.181,2.995,4,2,2.967,24,(1.,.794,.585),'Huntley','bulb')
    for y in (1.127,2.644):d.sconce(f.sub(10.407,y,0,-pi/2),0,0,1.982,True)
    f.light('SU | window wash',(.212,2.116,1.714),91,3.779,1.638,(3.978,2.723,1.284),(.751,.882,1.))
    detail('G08 · curved return and back bar')
    d.pub_bar(f)


def access(path):
    # Names and order are deliberately retained for existing bookmarks.
    common=[(2.958,3.816,HL),(2.146,3.814,HL),(1.862,3.851,HL)]
    H.walk('The Huntley • booths to upstairs lounge',path+common+[(1.804,4.252,HL),(1.935,4.938,HL),(2.015,5.629,HL),(2.08,6.023,HL)],1.641)
    H.walk('The Huntley • upstairs tables',path[-2:]+common+[(1.689,3.565,HL),(1.703,2.781,HL),
         (1.921,2.499,HL),(2.302,2.362,HL),(2.861,2.317,HL),(3.204,2.267,HL),(3.484,2.029,HL),
         (3.839,1.888,HL),(4.47,1.727,HL),(4.912,1.662,HL)],1.641)
    H.walk('The Huntley • snug and main bar',[(3.207,-.242,0),(3.219,.971,0),(3.257,1.904,0),(3.512,2.261,0),
         (3.798,2.284,0),(4.157,1.966,0),(4.616,1.77,0),(5.231,1.659,0),(6.781,1.617,0),(7.867,1.611,0),
         (8.343,1.562,0),(8.863,1.226,0),(9.439,1.17,0)])
    for i,n,e,t,l in (
        (1500,'Under the brass lights',(.677,2.267,1.482),(5.911,2.371,1.379),19),
        (1501,'Curved oak counter',(2.567,2.847,1.507),(5.449,2.917,1.277),21),
        (1502,'The snug',(3.674,1.731,1.434),(1.351,3.671,1.219),19.5),
        (1503,'Draught',(5.227,1.395,1.421),(6.621,2.686,1.263),31),
        (1504,'Back bar',(7.937,3.634,1.546),(4.599,2.142,1.241),18),
        (1505,'Gower Place window',(6.42,1.623,1.444),(.185,2.329,1.429),21)):
        H.shot(i,'The Huntley | '+n,e,t,l)
    for i,n,e,t,l in (
        (1506,'Lounge',(1.739,4.252,1.342),(2.074,7.282,1.167),15.66),
        (1507,'Cups and tiles',(2.061,5.685,1.343),(.981,7.417,.923),25),
        (1508,'The side room',(3.356,2.288,1.483),(6.524,1.721,1.359),18),
        (1509,'Channel-stitched leather',(2.101,4.787,1.271),(.682,5.711,.794),21.25),
        (1990,'Both cabinets',(2.076,4.335,1.392),(2.072,7.22,1.171),18),
        (1991,'Enamel and iron',(2.143,5.451,.978),(2.056,7.021,.552),25.7),
        (1992,'Silver behind glass',(1.824,6.173,1.215),(.842,7.37,1.098),36),
        (1993,'Seams in leather',(2.122,4.783,.914),(.746,5.887,.533),32),
        (1994,'Gold shade',(2.503,5.507,1.678),(2.071,7.161,2.119),36),
        (1995,'A view of the windows',(2.383,6.649,1.46),(.071,5.676,1.562),22),
        (1996,'The shield',(1.685,5.166,1.489),(3.941,6.421,1.733),36),
        (1997,'Reading towards the hearth',(1.911,3.91,1.469),(2.077,7.14,.968),21),
        (1998,'The hearth room',(1.818,4.212,1.281),(2.084,7.227,1.221),13.41),
        (1999,'Trestle and oak',(1.817,4.579,1.096),(2.832,5.739,.447),25),
        (2018,'111A · the pale fireplace',(.918,4.143,1.422),(1.522,.464,1.226),14.8),
        (2019,'111B · the courtyard windows',(2.956,2.422,1.413),(6.329,1.178,1.291),16.97)):
        S.shot(i,'The Huntley | '+n,e,t,l)
    H.shot(2017,'The Huntley | 23 Gower Place',(-9.936,3.733,2.578),(-.093,3.921,4.647),13.35)
def build():
    exterior()
    detail('public bar · fittings library')
    h.lamps();h.ornament();h.urns();h.settee();h.trestle()
    rackets();plywood()
    central_ceiling()
    path=stairs()
    ground();pumps();black_room();white_room();dining_room()
    access(path)


def pumps():
    """Hand pulls on the short end and a collection of painted tap clips.
    Silhouettes and lettering are original, not brands or real offerings.
    """
    detail('G08 · enamel rounds, pulls and tap clips')
    for i,(m,ink) in enumerate((('htRed','suPaper'),('suTeal','htIvory'),('htHoney','htCarbon'),('suBlue','htIvory'))):
        f=Frame()
        with g.prototype('Huntley • clip '+str(i)):
            f.rod((0,0,0),(0,-.011,0),.069,'htGold','Pressed brass',18)
            f.rod((0,-.009,0),(0,-.014,0),.063,'htIvory','Fillet',18)
            f.rod((0,-.012,0),(0,-.018,0),.056,m,'Enamel',18)
            if i in (0,2):
                for k in (-1,1):
                    f.section([(k*.033,.012),(k*.016,.034),(0,.042),(k*.019,.018)],-.024,-.019,ink,'Leaf')
                f.b(0,-.021,.028,.005,.006,.036,ink,'Stem')
            else:
                for k in (-1,1):
                    f.rod((k*.033,-.021,.011),(0,-.021,.037),.004,ink,'Pediment',5)
                    f.b(k*.018,-.021,.011,.005,.004,.017,ink,'Arch')
            f.b(0,-.022,-.026,.056,.006,.004,ink,'Rule')
            f.text(('ALE','LAGER','CIDER','IPA')[i],0,-.025,-.009,.022,ink,depth=.001)
    # Eight real draught positions matched to d.pub_bar().
    a=H.sub(6.752,2.691)
    for i in range(8):
        # A narrow metallic dividing ring and the old collar are retained.
        x=(i-3.5)*.246
        a.place('Huntley • clip '+str(i%4),x,-.272,1.338)
        a.c(x,-.083,1.409,.021,.096,('htRuby','htBlack','suBlue','htCream')[i%4],'Lever',8,.016)
        a.c(x,-.083,1.461,.022,.013,'htGold','End stop',8)
    # Short return viewed from the stair door.
    q=H.sub(4.825,3.705,1.001,-pi/2)
    q.b(0,-.217,.008,.721,.237,.022,'suSilver','Drip pan')
    for i in range(25):q.b((i-12)*.027,-.217,.021,.014,.202,.006,'suBlack','Perforation')
    for j in (-1,1):
        a=q.sub(.212*j,.032)
        a.b(0,0,.034,.178,.233,.068,'htDarkWood','Beer engine')
        a.b(0,0,.077,.162,.213,.038,'htBlack','Housing')
        a.c(0,.031,.13,.056,.089,'htBurnish','Socket',11,.042)
        a.c(0,.031,.178,.05,.014,'htGold','Socket collar',11)
        a.rod((0,.03,.126),(0,-.048,.488),.021,'htBurnish','Pump bar',10,.014)
        a.rod((0,-.033,.419),(0,-.084,.704),.028,'htRed'if j==1 else 'suBlack','Handle',11,.039)
        a.bulb(0,-.084,.719,(.042,.042,.052),'htIron' if j==-1 else 'suScarlet','End',9)
        for b in (.459,.673,.69):
            a.c(0,.044-.177*b,b,.038,.011,'htGold','Ferrule',11)
        a.place('Huntley • clip '+str(0 if j==-1 else 3),0,-.034,.313,0,1.113)
        a.rod((0,-.095,.079),(0,-.191,.139),.017,'htNickel','Spout',9)
        a.rod((0,-.191,.139),(0,-.245,.124),.017,'htNickel','Spout',9)
        a.c(0,-.244,.081,.014,.089,'htNickel','Nozzle',9)
    # A loose collection of circular and shield-shaped clips above the pumps.
    b=H.sub(5.696,3.982,1.644)
    b.b(0,.016,0,1.201,.045,.638,'htDarkWood','Clip board')
    for i in range(7):
        for j in range(3):
            x=(i-3)*.165;z=(j-1)*.18
            if (i+j)%3==0:
                c=b.sub(x,-.021,z)
                c.section([(-.065,.075),(.065,.075),(.062,-.026),(.038,-.058),(0,-.082),(-.061,-.035)],-.014,.011,
                          ('htIvory','suTangerine','suOlive')[j],'Pennant')
                c.b(0,-.018,.025,.088,.01,.046,'suBlack','Panel')
                c.text(('U','C','L')[i%3],0,-.025,.025,.034,'htIvory')
                c.b(0,-.032,-.021,.056,.006,.009,'suBlack','Rule')
            else:b.place('Huntley • clip '+str((i+j*3)%4),x,-.017,z,0,1.107 if i%2 else 1.)
    for k in (-1,1):
        b.rod((k*.473,.01,.24),(k*.473,.214,.24),.014,'suBrass','Fixing',8)
    # Two grilles and a smaller menu break up the pilaster by the rear bay.
    a=H.sub(8.879,2.392,0,-pi/2)
    for x in (-.557,1.063):
        a.b(x,-.039,2.636,.852,.069,.251,'suPaper','Return grille')
        for j in range(14):
            a.b(x+(j-6.5)*.054,-.079,2.636,.037,.016,.188,'suSlate','Vent')
    d.board(a,.08,-.059,1.845,.373,.707,'Today')

