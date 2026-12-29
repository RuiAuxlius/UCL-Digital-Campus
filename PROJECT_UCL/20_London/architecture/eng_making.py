"""Malet Place Engineering, Grimshaw, 2002–04, and Institute of Making.
The Materials Library's case arrangement follows the photographs of the Bloomsbury room.
Aperture opens to the lane at x=176.35. Collection items are representative studies.
"""
from eng_lib import *
from eng_front import clay,curtain
I=ZONE+'Institute of Making / '
M=ZONE+'Malet Place Engineering / '
F=4.813;H=3.574
R=Random(2012)
def ranges():
    group(M+'Malet Place elevation')
    p=WAYS[27703019]['xy']
    roof=F+8*H
    block('Engineering above the workshop',171.956,199.259,-45.28,-12.361,F,roof,'engSlate')
    block('Southern service bay',189.464,199.519,-45.31,-12.188,G,F,'engSlate')
    block('North plant space',171.786,189.58,-45.41,-37.497,G,F,'concreteFine')
    block('Deep central rooms',181.786,189.586,-37.514,-18.219,G,F,'wallIvory')
    with kit('Science window'):
        f=Face(0,0)
        f.b(0,0,0,1.377,.078,1.401,'windowGrey','Tinted glazing')
        relief(f,0,.046,0,1.39,1.411,'aluminiumNight',.059,.069)
        f.b(0,.093,-.669,1.404,.148,.078,'lead','Cill')
        f.b(0,.091,.317,1.347,.042,.047,'aluminiumNight','Casement')
    for j in range(8):
        z=F+j*H
        q=Face(176.707,-12.072,pi)
        # North range of alternate ceramic bands and continuous windows.
        for s in (0,1):
            clay(q,9.919,z+.116+s*2.551,.827,11,2)
        for i in range(7):
            snap(q,'Science window',(i-3)*1.41,0,z+1.807,(1.024,1.231,1.257))
        q.b(0,.105,z,9.956,.239,.184,'aluminiumNight','Edge')
        # Tall solid panels separated from core by an opaque-blue glazed strip.
        q=Face(196.455,-11.914,pi)
        clay(q,6.498,z+.126,H-.221,8,9)
        q.b(0,.071,z,6.557,.331,.224,'aluminiumNight','Edge')
        q=Face(191.261,-11.907,pi)
        q.b(0,0,z+H*.5,3.902,.244,H,'engCyan','Spandrel glass')
        relief(q,0,.156,z+H*.5,3.914,H+.024,'aluminiumNight',.121,.21)
        # Inset lobby visible behind a transparent glazed spine.
        q=Face(185.547,-9.633,pi)
        curtain(q,7.751,z,H,5,'clearPane',False)
        block('Floor',181.739,189.33,-12.496,-9.701,z-.168,z,'terrazzo')
        block('Back panel',181.726,189.38,-12.559,-12.293,z,z+H,'wallIvory')
        for s in (-1,1):
            curtain(Face(185.545+s*3.811,-10.997,s*pi/2),2.625,z,H,2,'clearPane',False)
            q.b(1.88*s,-1.328,z+H-.296,2.869,.074,.052,'opalGlow' if j%3 else 'brushedMetal','Ceiling strip')
        q.b(2.255,-2.608,z+1.622,.834,.094,.938,'engSlate','Floor number')
        tone(q,str(j+1),2.255,-2.549,z+1.624,.457,'inkwhite')
        q.b(-1.345,-1.887,z+.423,2.459,.431,.082,'steel','Bench')
        for x in (-2.268,-.45):q.b(x,-1.887,z+.212,.051,.329,.403,'lead','Leg')
    # Recessed returns and blank rear zones facing the Darwin Walk service passage.
    for a,b,n in [((171.765,-12.062),(171.377,-45.504),24),((171.377,-45.504),(199.312,-45.757),20),((199.312,-45.757),(199.695,-11.968),24)]:
        f,w=line(a,b)
        f.l(0,-.194,0,roof,w,.448,'clayC','Rainscreen return')
        for j in range(8):
            z=F+j*H
            f.b(0,.086,z,w,.229,.182,'aluminiumNight','Floor joint')
            f.b(0,.104,z+1.805,w-.129,.093,1.532,'aluminiumNight','Shadow gap')
            for i in range(n):snap(f,'Science window',((i+.5)/n-.5)*w,.172,z+1.813,(w/n/1.369,1,1.056))
        for i in range(n//2):
            f.b((i*2/n-.5)*w,.078,roof/2,.021,.118,roof,'lead','Vertical joint')
    group(M+'Roof equipment')
    prism('Roof deck',p,roof,roof+.18,'lead')
    for x in (178.354,192.456):
        for y in (-21.289,-36.379):
            plant(x,y,roof+.17,9.353,10.372,2.231)
    for a,b in zip(p,p[1:]+p[:1]):
        f,w=line(a,b)
        if w<1.25:continue
        for z in (roof+.78,roof+1.172):f.rod((-w/2,0,z),(w/2,0,z),.034,'brushedMetal')
        for i in range(ceil(w/1.525)):
            f.rod((-w/2+i*1.525,0,roof+.12),(-w/2+i*1.525,0,roof+1.17),.031,'steel')
def link():
    group(M+'External stair and link')
    # Glazed external metal stair. The upper flights and corridors are visual references only.
    for j in range(9):
        z=G if not j else F+(j-1)*H;h=F-G if not j else H
        if j<8:
            for s in (-1,1):
                x=200.989+s*.601
                dz=h*.5 if s==1 else 0
                n=11 if j else 14
                for i in range(n):
                    y=-14.699+s*(-1.42+(i+.5)*2.84/n)
                    box('Grated tread',(x,y,z+dz+(i+1)*h/(n*2)),(1.028,2.84/n+.005,.052),'steel')
                    if i%2==0:
                        for t in (-1,1):
                            cyl('Guard post',(x+t*.499,y,z+dz+(i+1)*h/(2*n)+.489),.018,.949,'brushedMetal',6)
                for t in (-1,1):
                    X=x+t*.498
                    for delta,r in ((0,.075),(.581,.022),(1.032,.034)):
                        beam('Stair steel',(X,-14.699-s*1.42,z+dz+delta),(X,-14.699+s*1.42,z+dz+h*.5+delta),r,'brushedMetal')
        box('Landing',(200.989,-16.546,z-.023),(2.557,1.164,.192),'lead')
        box('Landing',(200.989,-12.652,z+h*.5-.023),(2.557,1.307,.192),'lead')
        for x in (200.35,201.61):sinklamp(x,-12.662,z+h*.5-.149,.136)
        q=Face(200.992,-11.957,pi)
        curtain(q,2.634,z,h,1,'clearPane',False)
        q.b(0,.186,z,2.769,.282,.241,'aluminiumNight','Transom')
        curtain(Face(202.312,-14.471,pi/2),5.027,z,h,2,'clearPane',False)
        for x in (199.661,202.317):
            for y in (-11.948,-16.955):box('Heavy upright',(x,y,z+h/2),(.148,.172,h+.047),'aluminiumNight')
        if 0<j<8:
            box('Access bridge',(201.873,-17.554,z+.052),(4.46,1.347,.273),'lead')
            for y in (-16.868,-18.201):
                for k in range(15):box('Side',(199.724+.291*k,y,z+.614),(.031,.033,1.107),'steel')
                box('Top rail',(201.873,y,z+1.184),(4.456,.041,.062),'brushedMetal')
    for j in range(79):
        box('Metal screen',(194.523,-11.861,.084+j*.06),(10.112,.224,.039),'aluminiumPewter')
    for x in (189.566,193.265,199.613):box('Post',(x,-11.887,F/2),(.154,.311,F),'aluminiumNight')
    for i in range(3):
        x=196.537+1.658*i
        box('Tub',(x,-10.964,.374),(.965,.93,.732),'oakMid',bevel=.025)
        box('Compost',(x,-10.964,.742),(.891,.858,.047),'stockSoot')
        for n in range(21):
            a=R.uniform(0,tau);r=R.uniform(.055,.471);h=R.uniform(.303,.969)
            q=(x+r*cos(a),-10.964+r*sin(a),.718+h)
            beam('Stem',(x+.58*r*cos(a),-10.964+.58*r*sin(a),.748),q,.008,'leaf2',5)
            sphere('Leaves',q,(.09,.092,.148),'leaf'+str(R.randint(1,4)),6,4)
def core():
    group(M+'Entrance and ground foyer')
    tiles(181.636,189.438,-18.409,-9.672,G)
    for s in (-1,1):curtain(Face(185.547+s*3.834,-10.981,s*pi/2),2.62,G,F-G,2)
    q=Face(185.547,-9.627,pi)
    glazed(q,1.911,2.456,G,True,'aluminiumNight')
    curtain(q,7.676,2.593,F-2.593,5)
    for s in (-1,1):curtain(q.offset(2.431*s),2.868,G,2.543,2)
    q.b(0,.169,2.945,5.462,.121,.539,'engSlate','Entrance name')
    tone(q,'Malet Place Engineering Building',0,.237,2.94,.245,'inkwhite')
    q.b(0,.034,F-.166,7.84,.512,.328,'aluminiumNight','Head')
    q.b(0,.043,.039,2.127,.728,.063,'brushedMetal','Sill')
    block('Return',181.61,181.819,-18.463,-11.996,.01,F,'plasterWhite')
    for x in (182.817,184.725,186.561,188.416):
        for y in (-17.015,-15.14,-13.182,-11.252):
            box('Ceiling tray',(x,y,F-.204),(1.842,1.829,.224),'concreteFine')
            for i in range(4):
                for j in range(4):
                    cyl('Dish',(x+.443*(i-1.5),y+.447*(j-1.5),F-.319),.163,.009,'step',10)
    for x in (182.896,185.477,188.102):
        box('Pendant light',(x,-14.244,F-.431),(.092,6.231,.074),'opalGlow')
    for s in (-1,1):
        f=Face(185.56+2.21*s,-18.104,pi)
        f.b(0,0,1.836,2.487,.222,3.608,'engSun','Lift alcove')
        f.b(0,.126,1.263,1.726,.062,2.487,'engSlate','Lift surround')
        for t in (-1,1):f.b(t*.372,.172,1.224,.733,.057,2.408,'brushedMetal','Lift leaf')
        f.b(0,.152,2.773,.666,.061,.271,'engRubber','Display')
        tone(f,'G',0,.191,2.771,.168,'opalGlow')
    f=Face(181.852,-14.597,pi/2)
    f.b(0,.032,1.644,2.327,.055,1.173,'engSlate','Directory')
    for i,v in enumerate(('UCL ENGINEERING','Malet Place','Institute of Making   >','Roberts   >')):
        tone(f,v,0,.067,2.027-.25*i,.155 if not i else .137,'white')
    f.b(0,.381,.517,2.083,.454,.074,'brushedMetal','Seat')
    for x in (-.885,.885):f.b(x,.381,.272,.067,.344,.489,'steel','Support')
    area('Foyer',(185.612,-14.33,F-.625),236,5.663,4.865)
def shutters():
    group(I+'Malet Place roller entrance')
    f=Face(176.362,-12.065,pi)
    # Mouth of the original loading bay, clerestory, perforated sheet and an open roller.
    for x,w in ((-4.417,1.695),(3.406,2.316)):
        f.b(x,-.095,F*.5,w,.148,F,'engSlate','Back grille')
        for j in range(61):f.b(x,.012,.071+j*.078,w,.157,.031,'aluminiumPewter','Cladding slat')
    f.b(-2.934,.024,1.116,1.441,.137,2.261,'concreteFine','Door')
    f.b(-2.925,.103,1.214,1.243,.044,1.849,'windowGrey','Reading panel')
    relief(f,-2.925,.143,1.219,1.368,2.014,'brushedMetal',.07,.074)
    barrel(f,-2.421,.142,1.108,.079,.42)
    tone(f,'Institute of Making',-2.923,.144,1.886,.083,'inkwhite')
    tone(f,'UCL  /  Bloomsbury',-2.923,.146,1.672,.067,'inkwhite')
    for s in (-1,1):f.b(2.197*s,-.097,2.165,.178,.496,4.347,'engSlate','Jamb')
    for x,w,z,n in ((0,9.942,4.261,8),(-3.011,1.602,2.214,28)):
        for j in range(n):f.b(x,.019,z+j*.073,w,.281,.034,'aluminiumPewter','Upper vent')
    f.b(-3.135,-.03,3.251,1.687,.139,2.091,'engSlate','Intake')
    f.b(-3.293,.271,3.733,1.949,.741,1.569,'lead','Projecting vent')
    for j in range(19):f.b(-3.293,.659,2.975+j*.085,1.962,.196,.039,'brushedMetal','Projecting vent blade')
    f.b(0,.037,4.145,4.847,.231,.358,'engSlate','Head')
    f.b(0,-.193,3.383,4.214,.109,.751,'aluminiumNight','Raised roller')
    for s in (-1,1):
        f.b(s*1.02,-.121,3.386,1.961,.043,.466,'windowGrey','Roller light')
        relief(f,s*1.02,-.075,3.382,2.114,.616,'lead')
    f.b(2.386,.085,2.108,.479,.19,4.232,'engSlate','Sign')
    label('Institute of Making','Institute of Making',f.p(2.382,.189,2.27),.318,'inkwhite',(pi/2,pi/2,pi),extrude=.003)
    f.b(0,.023,.028,4.269,.251,.054,'aluminiumPewter','Threshold')
    for j in range(31):f.b((j-15)*.134,.023,.056,.008,.247,.004,'engSlate','Groove')
def objects():
    # Proportions of individual objects are typological. No embedded photographs or scanned labels.
    bottles=['gBottle','oakCoffee','gScarlet','gCoir','gIvory','lead','gApple','gSun','gold','engLake','engAzure','gCarnation']
    for i,m in enumerate(bottles):
        with kit('Phial %02d'%i):
            r=.033 if i%2 else .037
            cyl('Specimen jar',(0,0,.068),r,.136,'clearPane',8)
            cyl('Sample',(0,0,.038+i%3*.008),r*.909,.057+i%3*.016,m,8)
            cyl('Shoulder',(0,0,.141),r,.021,'clearPane',8,.021)
            cyl('Lid',(0,0,.163),.023,.023,'steel' if i%3 else 'oakMid',8)
            box('Tag',(0,-r+.004,.074),(.039,.007,.035),'wallIvory',bevel=.002)
            for j in range(2):box('Fine rule',(0,-r-.0005,.07+j*.009),(.026,.002,.002),'engSlate')
    library=[]
    for ix in range(32):
        n='Specimen %02d'%ix;library.append(n)
        with kit(n):
            f=Face(0,0)
            m=R.choice(['brass','copper','brushedMetal','oakMid','stockAsh','oakEspresso','gRoyal','terracotta','wallIvory','engLake','gWine'])
            mode=ix%8
            if mode==0:
                # Glazed ceramic vessel, rotational profile with a hollow lip.
                profile=[(0,.082),(.026,.084),(.089,.136),(.177,.147),(.234,.117),(.289,.073),(.317,.072),(.334,.094),(.357,.095),(.357,.081),(.319,.055),(.274,.057)]
                for (z,r),(Z,s) in zip(profile,profile[1:]):
                    cyl('Glazed pitcher',(0,0,(z+Z)/2),r,Z-z,m,15,s)
                cyl('Interior',(0,0,.359),.079,.003,'shadow',15)
                ring(f,.136,0,.242,.072,.014,m,11)
            elif mode==1:
                # A small stepped crystal cluster with a common plinth.
                cyl('Plinth',(0,0,.018),.139,.034,'engSlate',10)
                for j in range(5):
                    a=tau*j/5;r=.085;z=R.uniform(.13,.298)
                    x=r*cos(a);y=r*sin(a)
                    cyl('Prism',(x,y,.034+z/2),.046,z,m,6)
                    cyl('Tip',(x,y,.086+z),.046,.104,m,6,.001)
            elif mode==2:
                # Cast cylindrical nested objects and rolled sheet samples.
                for j in range(3):
                    r=.056+.008*j;h=.165+((j+ix//8)%3)*.066
                    x=.134*(j-1);y=.046 if j==1 else -.042
                    cyl('Spool',(x,y,h*.5),r,h,m,10)
                    for z in (.009,h-.009):cyl('Edge',(x,y,z),r+.008,.019,'gIvory',10)
                    cyl('Core',(x,y,h+.001),r*.51,.004,'engSlate',10)
            elif mode==3:
                # Stacked timber or textile colour swatches.
                for j in range(8):
                    box('Stack',(0,0,.019+j*.037),(.239,.204,.034),m if j%3 else 'gIvory',j*.144,.004)
            elif mode==4:
                # Rock with a chipped, non-spherical silhouette generated in rings.
                vs=[];fs=[];N=9
                for j,r in enumerate((.105,.154,.141,.109,.016)):
                    for i in range(N):
                        a=tau*i/N+j*.271;p=r*R.uniform(.77,1.145)
                        vs.append((p*cos(a)+.017*j,p*sin(a),j*.072+(.022*R.random() if j else 0)))
                        if j:
                            k=(j-1)*N+i;a1=(j-1)*N+(i+1)%N
                            fs.extend([(k,a1,k+N),(k+N,a1,a1+N)])
                fs.extend([tuple(reversed(range(N))),tuple(range(4*N,5*N))])
                mesh('Geological sample',vs,fs,m)
            elif mode==5:
                block('Stand',-.162,.162,-.113,.113,0,.032,'oakDark')
                ring(f,0,0,.205,.159,.019,m,19)
                for j in range(7):
                    u=(j-3)*.042;t=sqrt(.155**2-u*u)
                    f.rod((u,0,.205-t),(u,0,.205+t),.005,'brass',4)
            elif mode==6:
                # Small spatial lattice in steel and ceramic.
                for j in range(3):
                    for k in range(3):
                        p=(-.134+j*.129,0,.06+.122*k)
                        sphere('Bond',p,.029,m,6,4)
                        if j<2:beam('Tie',p,(p[0]+.129,0,p[2]),.007,'brass',5)
                        if k<2:beam('Tie',p,(p[0],0,p[2]+.122),.007,'steel',5)
                box('Support',(0,0,.018),(.309,.165,.036),'engSlate')
            else:
                f.b(0,-.041,.163,.252,.05,.312,m,'Board')
                for s in (-1,1):
                    for j in range(4):
                        x=s*(.042+.038*j)
                        f.rod((x,.026,0),(x+s*.032,.041,.249+j*.033),.011,'oakLight',5)
                        f.rod((x,.021,.015),(-x,.01,.31),.005,'oakMid',4)
    return library
def gloves(f,x,t,z):
    # The twin turquoise gloves and the two yellow boots are landmarks in the published shelves.
    for s in (-1,1):
        u=x+s*.102
        cyl('Cuff',f.p(u,t,z+.083),.067,.161,'gPeacock',9,.048)
        sphere('Mitten',f.p(u,t,z+.231),(.052,.077,.112),'gPeacock',10,6)
        for i in range(4):
            o=(i-1.5)*.035;h=(.075,.115,.119,.097)[i]
            f.rod((u+o,t,z+.283),(u+o*1.18,t,z+.303+h),.019,'gPeacock',7,.014)
            sphere('Finger',f.p(u+o*1.18,t,z+.303+h),.014,'gPeacock',6,4)
        f.rod((u-s*.051,t+.018,z+.217),(u-s*.089,t+.053,z+.304),.024,'gPeacock',7,.018)
def boots(f,x,t,z):
    for s in (-1,1):
        u=x+s*.087
        cyl('Boot',f.p(u,t,z+.216),.053,.336,'engSun',11,.071)
        cyl('Top',f.p(u,t,z+.383),.076,.024,'engMustard',11)
        cyl('Inside',f.p(u,t,z+.397),.061,.004,'engSlate',11)
        sphere('Rounded toe',f.p(u,t+.076,z+.057),(.138,.054,.052),'engSun',10,6)
        f.b(u,t+.063,z+.021,.113,.235,.027,'engRubber','Sole',.009)
def cases():
    group(I+'Materials Library')
    objects()
    f=Face(174.012,-17.157,pi/2)
    # Four illuminated registers. At the threshold the first five bays become narrow glass-fronted doors.
    W=.628;N=14
    for i in range(N):
        x=(i-(N-1)/2)*W
        f.b(x,-.082,1.687,W-.003,.078,3.343,'opalFlax','Illuminated back')
        f.b(x,0,.067,W,.667,.108,'engSlate','Recessed foot')
        f.b(x-W*.5,.447,1.712,.026,.106,3.291,'oakMid','Vertical lipping')
        if i%5==0:f.b(x-W*.5,.123,1.712,.014,.552,3.291,'wallIvory','Partition')
        narrow=i>=9
        if not narrow:
            cabinet(f,x,.223,G,W-.003,.816,.596,'oakMid','oakLight',1)
        else:
            f.b(x,.525,1.132,W-.04,.022,2.088,'clearPane','Sliding panel')
            relief(f,x,.552,1.149,W-.008,2.149,'oakMid',.067,.055,'Door')
            boss(f,x-.242,.599,1.24,.014,.045,'brass')
        for j in range(4 if not narrow else 8):
            if narrow:
                z=[.181,.532,.87,1.194,1.531,1.859,2.209,2.781][j]
                h=.547 if j>5 else .317
            else:
                z=[.887,1.533,2.209,2.781][j];h=.617 if j<2 else .55
            f.b(x,.202,z,W,.56,.027,'oakMid' if h>.5 else 'clearPane','Shelf')
            if h>.5:f.b(x,.201,z-.015,W-.011,.527,.007,'wallIvory','Reflective shelf')
            if h>.5:
                sinklamp(*f.p(x,.211,z+h-.046),.066)
            if (i,j)==(6,0):gloves(f,x,.27,z+.018);continue
            if (i,j)==(12,6):boots(f,x,.237,z+.018);continue
            count=R.choice([1,1,1,2]) if h>.5 else R.choice([2,3])
            for k in range(count):
                u=x+((k+.5)/count-.5)*W
                s=R.uniform(.911,1.269) if count==1 else R.uniform(.51,.672) if count==2 else R.uniform(.346,.477)
                a=R.randrange(32)
                snap(f,'Specimen %02d'%a,u,.194+R.uniform(-.075,.087),z+.019,s)
                if j<2 and not narrow:
                    for a in range(2):
                        snap(f,'Phial %02d'%R.randrange(12),u+(a-.5)*.1,.411,z+.019,.685)
                    f.b(u,.443,z+.032,.063,.039,.012,'white','Tag')
    f.b(W*N/2,.207,1.712,.027,.605,3.291,'oakMid','End rail')
    f.b(0,.196,3.362,W*N,.567,.053,'oakDark','Head')
    for a in (-1,1):
        f.rod((a*.217+1.14,1.038,G+.053),(a*.217+1.14,.486,3.039),.018,'brushedMetal',8)
        boss(f,1.14+a*.217,.537,3.054,.047,.061,'engRubber')
        cyl('Foot',f.p(1.14+a*.217,1.038,G+.041),.044,.058,'engRubber',8)
    for i in range(11):
        v=i/11;t=1.006-.527*v;z=G+.199+2.811*v
        f.rod((.923,t,z),(1.357,t,z),.017,'steel')
    for i in range(5):
        y=-20.769+i*1.815
        area('Shelf glow',(174.616,y,2.905),23,1.008,.21,(174.248,y,1.33),(1,.683,.375))
    # Opposite wall of stoppered glass jars. Deliberate changes in hue, fill, height and alignment.
    f=Face(178.727,-16.396,-pi/2)
    f.b(0,-.021,1.525,6.292,.068,3.038,'wallIvory','Cabinet back')
    f.b(0,.024,1.486,6.247,.017,2.831,'opalFlax','Back film')
    for j in range(10):
        z=.168+j*.267
        f.b(0,.225,z,6.226,.412,.021,'clearPane','Glass shelf')
        f.b(0,.439,z,6.226,.024,.018,'brushedMetal','Silver front')
        for i in range(37):
            if R.random()<.067:continue
            x=(i-18)*.166+R.uniform(-.027,.027)
            snap(f,'Phial %02d'%R.randrange(12),x,R.uniform(.163,.313),z+.011,R.uniform(.701,1.346))
    for i in range(6):
        x=(i-2.5)*1.049
        f.b(x,.481,1.508,1.037,.017,2.869,'clearPane','Doors')
        f.b(x-.519,.393,1.517,.024,.223,2.882,'brushedMetal','Slot')
        sinklamp(*f.p(x,.274,2.908),.075)
    for s in (-1,1):
        f.b(s*3.151,.268,1.516,.055,.558,3.043,'brushedMetal','Reveal')
        f.b(0,.259,1.515+s*1.438,6.351,.562,.129,'brushedMetal','Head')
    for i in range(3):
        y=-18.531+i*2.122
        area('Bottle case',(178.017,y,2.697),24,1.375,.239,(178.626,y,1.037),(1.,.94,.808))
def workshop():
    group(I+'Gantry and workshop')
    block('Power floated slab',171.819,181.719,-37.569,-12.116,-.104,G,'terrazzoAmber')
    block('West return',171.751,171.974,-37.621,-12.123,G,F,'plasterWhite')
    block('East return',181.581,181.736,-37.656,-12.151,G,F,'wallIvory')
    block('Cabinet core',171.848,173.932,-21.814,-12.126,G,3.419,'oakMid')
    block('Cabinet core',178.718,181.634,-19.696,-12.138,G,3.419,'concreteFine')
    block('Wall above cabinets',171.942,181.63,-21.717,-12.128,3.421,3.651,'plasterWhite')
    block('Workshop ceiling',171.84,181.602,-37.722,-21.698,F-.026,F+.016,'wallIvory')
    for i in range(6):box('Seam',(176.791,-12.726-i*1.453,3.421),(9.453,.016,.009),'brushedMetal')
    for x in (175.226,177.532):
        for j in range(4):sinklamp(x,-13.198-j*2.328,3.393,.129)
    for j in range(3):area('Materials Library',(176.742,-13.866-j*3.083,3.277),32,2.879,1.61,color=(1,.842,.674))
    f=Face(175.791,-21.1,pi)
    for i in range(4):
        u=(i-1.5)*.67
        cabinet(f,u,0,.119,.666,.931,.882,'wallIvory','oakLight',2)
        for t in (-1,1):
            for a in (-1,1):cyl('Castor',f.p(u+a*.281,t*.347,.095),.044,.119,'engRubber',7)
    for i in range(3):
        for j in range(2):
            x=175.623+j*1.531;y=-15.727-i*3.063
            for a in range(4):
                angle=pi/2*a
                box('Floor marker',(x+.118*cos(angle),y+.118*sin(angle),G+.002),(.027,.262,.004),'engMustard',angle)
    # Original overhead travelling gantry at the transition to the workbenches.
    for s in (-1,1):
        x=176.771+s*4.248
        box('Runway',(x,-29.619,3.851),(.271,15.853,.274),'engMustard')
        box('Flange',(x,-29.619,3.991),(.301,15.855,.046),'lead')
        for y in (-22.462,-28.775,-35.313):
            box('Stanchion',(x,y,1.923),(.221,.233,3.851),'aluminiumPewter')
            box('Plate',(x,y,.128),(.421,.436,.248),'engSlate')
    f=Face(176.751,-22.135,pi)
    for z,d,h in ((3.027,.507,.083),(3.341,.157,.609),(3.674,.523,.091)):
        f.b(0,0,z,8.855,d,h,'engMustard','Travelling beam',.006)
    f.b(-.674,.121,3.329,1.276,.079,.292,'white','Gantry plaque')
    tone(f,'SWL   10t',-.674,.164,3.324,.247,'black')
    f.b(2.219,.279,3.343,.912,.531,.599,'engSun','Trolley')
    for x in (1.973,2.491):
        boss(f,x,.603,3.385,.113,.091,'lead')
        boss(f,x,.621,3.385,.053,.044,'brushedMetal')
    for j in range(4):
        f.b(1.253+.291*j,.341,2.769,.241,.22,.226,'gScarlet','Bins')
    for j in range(4):
        y=-24.116-j*3.885
        box('Lintel',(176.756,y,4.544),(9.903,.178,.237),'brushedMetal')
        for x in (174.281,178.773):
            box('Batten',(x,y,4.271),(3.567,.142,.094),'opalGlow')
            for s in (-1,1):beam('Wire',(x+s*1.63,y,4.306),(x+s*1.63,y,4.573),.009,'lead')
            area('Workshop',(x,y,4.049),67,3.285,2.662,color=(1,.955,.886))
    for x in (173.247,180.303):
        beam('Spiral duct',(x,-36.501,4.044),(x,-23.257,4.044),.21,'brushedMetal',12)
        for i in range(11):beam('Sleeve',(x,-36.408+i*1.264,4.044),(x,-36.31+i*1.264,4.044),.226,'lead',12)
    # Storage, open worktables and modelling studies. No specialist processes represented.
    for s in (-1,1):
        f=Face(176.776+s*4.378,-29.673,-s*pi/2)
        for i in range(12):
            x=(i-5.5)*1.129
            cabinet(f,x,.028,G,1.121,.937,.676,'oakLight','oakMid',3)
            for j in range(2):
                f.b(x,.025,1.552+j*.658,1.132,.534,.043,'oakMid','Storage shelf')
                for k in range(3):
                    u=x+(k-1)*.324
                    if R.random()<.44:
                        f.b(u,.063,1.732+j*.658,.282,.349,.308,R.choice(['gSky','engSun','gScarlet','engSlate','gSpine']),'Box',.004)
                        f.b(u,.238,1.731+j*.658,.146,.01,.049,'inkwhite','Tag')
                    else:
                        snap(f,'Specimen %02d'%R.randrange(32),u,.103,1.584+j*.658,.661)
    f=Face(171.996,-28.931,pi/2)
    # Small square stock, boxed card and hanging fabric rolls below the runway.
    for j in range(45):
        x=-6.443+j*.291
        h=R.uniform(.148,.609)
        f.b(x,.076,3.339-h*.5,.215,.113,h,R.choice(('gOxford','gPeacock','gCoir','gWine','gApricot','gApple')),'Roll',.011)
        f.b(x,.136,3.279,.101,.021,.032,'white','Label')
    for i in range(3):
        for j in range(2):
            x=174.664+j*4.083;y=-25.136-i*4.282
            for s in (-1,1):
                for t in (-1,1):box('Bench frame',(x+.565*s,y+1.276*t,.536),(.092,.095,.961),'engSlate')
                box('Stretcher',(x+.568*s,y,.195),(.102,2.632,.104),'engSlate')
                cyl('Stool seat',(x+s*1.003,y-.853,.681),.211,.047,'oakLight',17)
                for a in range(3):
                    dx=.142*cos(a*tau/3);dy=.142*sin(a*tau/3)
                    beam('Stool leg',(x+s*1.003+dx*1.247,y-.853+dy*1.247,G),(x+s*1.003+dx,y-.853+dy,.666),.022,'brushedMetal')
            box('Workbench top',(x,y,1.041),(1.344,2.787,.091),'oakLight',bevel=.012)
            box('Cutting mat',(x,y+.641,1.089),(.732,.797,.008),'gFern')
            for k in range(3):put('Specimen %02d'%R.randrange(32),x-.357+.358*k,y+.54,1.094,0,.799)
            for k in range(4):box('Card',(x-.117,y-.716,1.091+.007*k),(.519,.439,.006),'gIvory',k*.079)
            f=Face(x,y-.067)
            f.b(0,0,1.173,1.17,.105,.161,'brushedMetal','Power bar')
            for s in (-1,1):
                f.b(.363*s,.058,1.179,.184,.031,.084,'white','Socket')
                f.rod((.525*s,0,1.257),(.525*s,0,2.188),.016,'steel')
                f.rod((.525*s,0,2.188),(.273*s,.223,2.113),.021,'steel')
                cyl('Work lamp',f.p(.273*s,.223,2.055),.146,.129,'engSlate',10,.062)
                cyl('Work lamp',f.p(.273*s,.223,1.993),.125,.012,'opalWarm',10)
    f=Face(176.791,-37.391,pi)
    f.b(0,.063,2.312,9.608,.131,4.608,'plasterWhite','Back')
    f.b(0,.247,2.393,5.557,.118,1.283,'boardGreen','Workshop board')
    tone(f,'Institute of Making',0,.314,2.534,.357,'inkwhite')
    tone(f,'MATERIALS LIBRARY     /     BLOOMSBURY',0,.314,2.129,.149,'inkwhite')
    for j in range(7):cabinet(f,(j-3)*1.229,.546,G,1.212,.995,.786,'oakMid','oakLight',2)
def shots():
    camera(210,'Grimshaw • Malet Place Engineering',(210.544,-4.478,1.883),(184.18,-12.811,12.461),17)
    camera(211,'Institute of Making • Malet Place entrance',(176.486,-7.307,1.473),(176.328,-13.083,1.964),22)
    camera(212,'Materials Library • from glass to steel',(176.891,-13.01,1.576),(176.081,-20.121,1.63),24)
    camera(213,'Materials Library • the rolling ladder',(177.846,-15.686,1.447),(174.159,-17.093,1.649),22)
    camera(214,'Institute of Making • the workshop',(177.797,-22.963,1.686),(175.826,-29.271,1.747),21)
    z=G+1.63
    route('Institute of Making • Materials Library and worktables',[(180.66,-7.381,1.639),(178.658,-8.337,1.641),(176.719,-10.027,1.652),(176.307,-12.488,z),(175.636,-14.481,z),(175.421,-15.887,z),(175.538,-17.147,z),(176.753,-18.957,z),(177.909,-20.52,z),(177.924,-21.825,z),(177.335,-22.972,z),(176.756,-24.099,z),(176.657,-29.675,z),(176.759,-31.381,z),(177.932,-31.151,z),(179.656,-31.185,z)])
    route('Malet Place • Engineering to the Materials Library',[(185.658,-16.14,z),(185.609,-10.23,z),(185.328,-8.449,1.643),(184.16,-7.343,1.637),(179.646,-7.313,1.637),(177.378,-8.306,1.639),(176.349,-10.219,1.655),(176.355,-13.508,z),(176.077,-17.313,z)])
def build():
    ranges();link();core();shutters();cases();workshop();shots()
