"""Upper Refectory • through openings, projecting arches, white ironwork.
Two scales of detail: an interior beaded frame and an external stock brick ring.
"""
from bentham16_parts import *
from bentham16_edit import CROWN

SP=3.976-Z
SILL=1.668-Z
R=1.399
FAN=.815
FACE=.602
MAX=CROWN-Z
BRICK=('Stock','Stock','Honey','Honey','Ochre','Marl','Marl','Pastel','Brown','Wash')
def plinth(f,seed):
    # A new sill is kept off the lower refectory arcade. These ten
    # courses dress the retained basement head below the upper floor.
    rng=Random(541+seed)
    bottom=.159-Z;top=.906-Z
    f.b(0,.652,(bottom+top)*.5,PITCH-.001,.194,top-bottom,'Bedding','Bed below course')
    step=(top-bottom)/10.
    for j in range(10):
        y=-PITCH*.5
        z=bottom+(j+.5)*step
        while y<PITCH*.5-.011:
            w=.112 if (j%2 and y<.02-PITCH*.5)or rng.random()<.132 else .223
            w=min(w,PITCH*.5-y)
            if w>.026:
                col=rng.choice(('Marl','Clinker','Ochre','Stock','Honey','Brown','Stock','Ochre'))
                f.b(y+w*.5,.761+rng.uniform(-.002,.002),z,w-.008,.037,step-.008,col,'Plinth brick')
            y+=w
    f.b(0,.655,.93-Z,PITCH-.004,.277,.052,'Cill','Plinth cap')
    f.b(0,.792,.9-Z,PITCH-.004,.014,.011,'Drip','Drip groove')
def sill_course(f,seed,door):
    rng=Random(9152+seed)
    f.use('Basement stock '+str(seed%2))
    # Wrap the old cornice into this run, under the Donaldson windows.
    for h,z,d,t,m in ((.025,5.549,.572,.132,'Drip'),(.093,5.605,.592,.181,'Cill'),
                      (.031,5.662,.624,.212,'Pale'),(.019,5.687,.661,.25,'LightStone')):
        f.b(0,d,z-Z,PITCH-.003,t,h,m,'Stone string')
    for i in range(7):
        f.b(rng.uniform(-1.75,1.75),.687,5.612-Z,rng.uniform(.059,.237),.012,
            rng.uniform(.021,.065),'Portland'if i%3 else'Bedding','Splice')
    if not door:
        # A shadow lip just behind the bow and an exterior rubber gasket.
        f.arc(0,SP,R-.111,R-.089,.347,.423,'Pipe','Recessed fanlight gasket',steps=31)
        for s in sides():f.b(s*(R-.097),.402,(SP+SILL)*.5,.012,.096,SP-SILL,'Pipe','Weather seal')

def brick(f,seed,door):
    # Yellow London stock. The reveals return in white paint. Stretcher
    # and header lengths reduce at each extrados. The lower wall and the
    # Donaldson piers above it stay exactly on the 015 datum.
    sill_course(f,seed,door)
    rng=Random(1091+seed)
    joint=R+.18;bottom=.907-Z
    f.wall(-PITCH/2,PITCH/2,.025,FACE-.043,bottom,SILL-.069,'Bedding','Under window') if not door else None
    jamb=0 if door else SILL-.069
    for side in sides():
        u,v=sorted((R*side,PITCH*.5*side))
        f.wall(u,v,.03,FACE-.044,bottom if door else jamb,MAX,'Bedding','Rebuilt wall')
    for i in range(32):
        a=pi*i/32;b=pi*(i+1)/32
        x,z=R*cos(a),SP+R*sin(a)
        X,Z0=R*cos(b),SP+R*sin(b)
        f.shape([(X,Z0),(x,z),(x,MAX),(X,MAX)],.03,FACE-.044,'Bedding','Spandrel')
    # Formed plaster return, with a deep reveal through the original wall.
    f.arc(0,SP,R-.009,R+.034,-.006,FACE-.04,'Chalk','White reveal',steps=40)
    for s in sides():
        f.b(s*(R+.011),.278,(jamb+SP)/2,.039,.57,SP-jamb,'Chalk','Lined jamb')
        if door:f.b(s*(R+.011),.278,jamb*.5-.091,.039,.57,.182,'Chalk','Jamb heel')
    f.arc(0,SP,R+.003,joint,FACE-.053,FACE-.013,'Rubble','Mortar bed',steps=40)
    for j in range(53):
        a=j*pi/53+.0027;b=(j+1)*pi/53-.0027
        r=R+rng.uniform(.001,.005);t=joint+rng.uniform(-.006,.006)
        f.shape([(r*cos(a),SP+r*sin(a)),(t*cos(a),SP+t*sin(a)),
                 (t*cos(b),SP+t*sin(b)),(r*cos(b),SP+r*sin(b))],
                FACE-.054,FACE+rng.uniform(.011,.022),rng.choice(BRICK),'Radiating stock')
    # Keep the bond aligned with the fanlight impost. Bricks behind
    # the spring are terminated against the string course.
    h=(SP-bottom-.118)/38
    for j in range(62):
        z=SP-.118+(j-38)*h if j<38 else SP+.062+(j-38)*.0739
        if z>=MAX-.008:break
        zt=min(z+.0739 if j>=38 else z+h,MAX)
        r=R if z<SP else sqrt(max(0,joint**2-(z-SP)**2))
        if not door and zt<SILL-.127:r=0.
        if zt-z<.013:continue
        for s in sides():
            u=0
            while u<PITCH*.5:
                w=.111 if (j%2==0 and u<.01) or rng.random()<.076 else .221
                a=max(r+.004,u+.004);b=min(PITCH*.5,u+w)-.004
                if b>a+.017:
                    f.b(s*(a+b)/2,FACE-.022+rng.uniform(-.004,.004),.5*(z+zt),b-a,.047,zt-z-.008,
                        rng.choice(BRICK)if rng.random()>.031 else 'Clinker','Worn stock')
                u+=w
        if z>SP and r>.024:
            inner=sqrt(max(.000001,joint**2-(zt-SP)**2))
            if inner>0.02:
                for s in sides():
                    f.shape([(s*(r+.004),z+.004),(s*(inner+.006),zt-.004),(s*(r+.004),zt-.004)],
                        FACE-.045,FACE-.008,'Bedding','Bed at spring')
    for s in sides():
        dx=PITCH*.5-R
        f.b(s*(PITCH*.5-dx/2),FACE-.012,SP-.031,dx,.123,.18,'Portland','Impost')
        f.b(s*(PITCH*.5-dx/2),FACE+.053,SP-.117,dx,.036,.016,'Drip','Impost shadow')
    if not door:
        f.b(0,.24,SILL-.073,R*2+.104,.75,.138,'Cill','Portland cill')
        f.b(0,FACE+.039,SILL-.059,R*2+.132,.153,.116,'LightStone','Polished cill')
        f.b(0,FACE+.039,SILL-.12,R*2+.1,.085,.012,'Drip','Drip throat')
        for j in range(9):
            f.b(rng.uniform(-1.26,1.26),FACE+.1165,SILL-.099,rng.uniform(.036,.196),.004,rng.uniform(.007,.021),
                rng.choice(('Cill','Pale')),'Worn cill')
    for z,h0,w in ((.067,.201,.093),(.184,.036,.109)):
        if door:continue
        f.b(0,FACE+.018,z,PITCH-.005,w,h0,'Portland' if h0>.1 else 'Pale','Plat band')

def lining(f,exterior,door):
    # Interior surface on the inboard side of the pier. f faces out,
    # positive distance towards the gardens.
    half=PITCH*.5
    for s in sides():
        inner,outer=sorted((s*R,s*half))
        f.wall(inner,outer,-.002,.048,-.013,HEIGHT,'Lime','Lime lining')
        f.wall(inner,outer,.041,.24,MAX,HEIGHT,'Lime','Relieving arch')
        if door:
            f.wall(inner,outer,-.038,.004,-.011,.122,'Chalk','Skirting')
            f.wall(inner,outer,-.039,.006,.119,.139,'Ivory','Bead')
    f.b(0,.024,(HEIGHT+MAX)/2,2*R,.047,HEIGHT-MAX,'Lime','Head')
    for j in range(36):
        a=pi*j/36;b=pi*(j+1)/36
        p=(R*cos(a),SP+R*sin(a));q=(R*cos(b),SP+R*sin(b))
        f.shape([q,p,(p[0],MAX),(q[0],MAX)],-.002,.041,'Lime','Skewback')
    if not door:
        f.b(0,.017,(SILL-.121)*.5,2*R,.056,SILL-.106,'Chalk','Apron')
        f.b(0,-.039,.06,PITCH-.003,.048,.121,'Chalk','Skirting')
        f.b(0,-.041,.13,PITCH-.003,.05,.021,'Ivory','Bead')
        f.b(0,-.091,SILL-.072,2*R+.154,.237,.119,'Ivory','Board')
        f.b(0,-.203,SILL-.038,2*R+.161,.039,.05,'Chalk','Rounded nosing',.006)
    for s in sides():
        entry=.01 if door else SILL-.09
        f.b(s*(R+.024),-.012,(entry+SP)*.5,.057,.039,SP-entry,'Chalk','Staff bead')
        f.b(s*(R+.053),-.011,(entry+SP)*.5,.018,.028,SP-entry,'Bone','Chamfer')
    f.arc(0,SP,R-.003,R+.053,-.031,.007,'Chalk','Radius moulding',steps=36)
    f.arc(0,SP,R+.052,R+.068,-.024,.006,'Bone','Quirk',steps=36)

def fanlight(f):
    for inner,outer,d0,d1,col in ((R-.073,R+.005,.334,.461,'Cloud'),
            (R-.086,R-.059,.358,.432,'Bone'),(FAN-.036,FAN+.035,.353,.469,'Cloud'),
            (FAN-.045,FAN-.027,.358,.448,'Bone')):
        f.arc(0,SP,inner,outer,d0,d1,col,'Iron fanlight',steps=48)
    # The restrained three spokes and concentric semicircle come from the
    # 2024 view across Wilkins Terrace. Iron profiles sit astride one pane.
    for j in (1,2,3):
        a=pi*j/4
        f.slat(FAN*cos(a),SP+FAN*sin(a),(R-.049)*cos(a),SP+(R-.049)*sin(a),
               .367,.432,.027,'Chalk','Fan bar')
    rr=R-.036
    f.shape([(rr*cos(i*pi/48),SP+rr*sin(i*pi/48))for i in range(49)],.396,.403,'Glass','Fanlight pane')
    f.b(0,.404,SP-.008,2*R,.144,.068,'Cloud','Impost rail')
    f.b(0,.341,SP-.042,2*R,.063,.019,'Bone','Putty fillet')
    f.b(0,.459,SP-.046,2*R,.04,.016,'Ivory','Weather bar')
    for s in sides():
        f.b(s*(R-.036),.4,(SP+SILL)*.5,.079,.14,SP-SILL,'Chalk','Frame')
        f.b(s*(R-.084),.398,(SP+SILL)*.5,.017,.115,SP-SILL,'Putty','Seal')
    f.b(0,.386,SILL+.029,2*R,.124,.058,'Cloud','Sill rail')
    f.b(0,.42,SILL+.012,2*R,.212,.024,'Ivory','Water bar')
    f.b(0,.3995,(SP+SILL)*.5,2*R-.083,.007,SP-SILL-.054,'Glass','Low iron plate')
    h=SP-SILL
    for s in sides():
        for x,w in ((.814,.061),(.271,.024)):
            f.b(s*x,.4,SILL+h*.5,w,.102 if w>.04 else .061,h-.075,'Cloud','White mullion')
            if x>.5:f.b(s*(x+.041),.398,SILL+h*.5,.015,.081,h-.071,'Bone','Bed')
        for z in (SILL+h*.343,SILL+h*.67):
            f.b(s*1.089,.398,z,.51,.049,.027,'Chalk','Short bar')
        f.b(s*.75,.358,SILL+h*.491,.032,.048,.102,'Pewter','Espagnolette')
        f.b(s*.724,.318,SILL+h*.52,.061,.029,.016,'PolishedSteel','Crank')
    for i in (1,2):
        z=SILL+h*(.343 if i==1 else .67)
        f.b(0,.403,z,1.596,.051,.024,'Cloud','Muntin')
        for s in sides():
            f.button(s*.809,.471,z,.014,.024,'Pewter','Hinge pin',8)
    for u in (-1.377,1.377):
        for j in range(3):f.post(u,.342,.672+j*.859,.017,.114,'Pewter','Hinge',8)

def radiator(q):
    # Recessed cast sections occupy the space below the projecting sill.
    f=q.at(0,-.108,a=pi)
    f.b(0,.012,.219,2.01,.087,.2,'Bone','Back plate')
    for k in range(41):
        x=(k-20)*.049
        f.b(x,.059,.22,.034,.076,.231,'Ivory' if k%4 else 'Chalk','Enamel section')
        f.b(x,.098,.219,.017,.006,.224,'Chalk','Face rib')
    for z in (.145,.303):
        f.wire((-1.102,.019,z),(1.119,.019,z),.02,'Bone','Supply pipe',8)
    for s in sides():f.post(s*1.084,.019,.079,.017,.154,'Chalk','Tail',8)
    f.post(1.057,.019,.336,.032,.063,'Ivory','Thermostat')
    f.post(1.057,.019,.317,.032,.008,'Red','Setting')

def clerestory(f):
    rr=R-.024
    f.shape([(rr*cos(i*pi/46),SP+rr*sin(i*pi/46)) for i in range(47)],.354,.361,'Glass','Overlight')
    f.arc(0,SP,rr-.071,R+.005,.293,.43,'Cloud','Radial steel',steps=42)
    f.arc(0,SP,FAN-.038,FAN+.039,.312,.41,'Ivory','Arch',steps=36)
    for j in (1,2,3):
        v=j*pi/4
        f.slat(FAN*cos(v),SP+FAN*sin(v),(R-.037)*cos(v),SP+(R-.037)*sin(v),
              .332,.39,.035,'Chalk','Radial steel')

def terrace(f):
    clerestory(f)
    f.b(0,.337,SP-.027,R*2,.18,.089,'Chalk','Transom')
    f.b(0,.369,2.337,R*2,.136,.107,'Ivory','Header')
    f.b(0,.366,(SP+2.339)*.5,R*2-.064,.007,SP-2.335,'Glass','Overlight')
    for s in sides():
        f.b(s*.475,.357,(SP+2.339)*.5,.044,.079,SP-2.363,'Chalk','Bar')
        for x in (1.016,1.343):f.b(s*x,.357,SP*.5,.102,.145,SP,'Chalk','Door stile')
        f.b(s*1.181,.358,1.144,.272,.007,2.274,'Glass','Side light')
        for z in (.171,.976):f.b(s*1.18,.342,z,.24,.134,.079,'Chalk','Rail')
        p=f.at(1.009*s,.423,a=1.605*s).at(-.493*s)
        p.b(0,0,1.144,.941,.008,2.124,'Glass','Terrace door')
        p.trim(0,0,1.153,.981,2.264,.081,.079,'Cloud','Metal glazing bar')
        for z,h in ((.127,.207),(.939,.103),(1.416,.041)):
            p.b(0,0,z,.844,.073,h,'Ivory','Rail')
        p.b(0,.039,.115,.864,.005,.159,'Steel','Kick plate')
        p.wire((-.323*s,.109,.845),(-.323*s,.109,1.367),.0165,'Steel','Return pull',10)
        for z in (.867,1.336):
            p.wire((-.323*s,.027,z),(-.323*s,.109,z),.014,'Steel','Standoff')
        p.b(.015,-.069,.914,.824,.036,.048,'SatinBlack','Panic bar')
        for z in (.191,1.041,2.094):
            p.post(s*.47,.004,z,.013,.109,'Steel','Pin')
        p.b(0,.0,2.244,.596,.131,.075,'Nickel','Closer')
        f.b(s*1.198,.287,1.022,.271,.145,.191,'Bone','Notice rail')
        q=f.at(s*1.192,.367)
        q.b(0,.006,1.026,.247,.034,.148,'Label','Door sign')
        for j in range(3):q.b(0,.0237,1.071-.034*j,.182,.002,.008,'Paper','Notice')
        # These handrails follow the three published floor transitions.
        u=1.157*s
        for d,z in ((1.026,-.008),(1.722,-.285)):f.post(u,d,z+.43,.025,.865,'Bronze','Handrail post')
        f.run([(u,.786,.907),(u,.953,.88),(u,1.811,.56),(u,2.006,.56)],.026,'DarkBronze','Handrail')
    f.b(0,.525,-.026,1.944,1.086,.042,'Tread','Threshold')
    for d in (.21,.549):f.b(0,d,-.002,1.966,.058,.012,'Steel','Threshold bar')
    for i in range(3):
        d=1.846-i*.359
        f.b(0,d-.18,-.444+.07*(i+1),2.409,.36,.14*(i+1),'Tread','Terrace step')
        f.b(0,d-.018,-.443+.14*(i+1),2.402,.044,.009,'Ivory','Inset nosing')
    f.b(0,.595,-.285,2.769,.911,.532,'Portland','Side threshold')
    for s in sides():
        f.b(s*1.322,.459,.17,.303,.824,.335,'Cill','Plinth')
    for ff,t in ((f.at(0,.497),'Jeremy Bentham Room'),(f.at(0,.227,a=pi),'Wilkins Terrace')):
        ff.b(0,0,2.518,1.726,.058,.212,'Label','Nameplate')
        ff.ink(t,0,.031,2.483,.099,tracking=.013,limit=1.591)
    f.b(0,.073,2.832,.476,.082,.19,'Green','Emergency light')
    f.at(0,.031,a=pi).ink('EXIT',0,.001,2.80,.09,'Signal')

def build():
    for i in (0,1):
        with kit('Basement stock '+str(i)):plinth(P,i)
    group('10 • Arched openings and linings')
    for s in sides():
        box(s*11.471,(BAY0+ENTRY)/2,(HEIGHT-.014)/2,.16,BAY0-ENTRY,HEIGHT+.014,'Lime','End return')
        for i,y in enumerate(WINS):
            f=Frame(s*WALL,y,a=s*pi/2)
            door=s<0 and i==2
            group('11 • Terrace and garden stock')
            brick(f,100+s*5+i,door)
            group('10 • Arched openings and linings')
            lining(f,s,door)
            if door:
                group('12 • Wilkins Terrace door')
                terrace(f)
            else:
                group('13 • Inner and outer fanlights')
                fanlight(f)
                if not(s>0 and i==3):radiator(f)
