"""Rehearsal dressing in the full-depth, two-lift orchestra configuration.

All coordinates use the same conductor and keyboard datums as pit_play.
This is a plausible performance setup. It does not identify installed
equipment or house operating procedures. No notes or animation are replaced.
"""
from theatre16_parts import *
def lip(u):
    return X+u,69.742+23.-sqrt(529.-u*u)
def guard():
    group('15 Pit / Rolled rail and lining')
    pts=[lip(-6.384+12.768*k/72.)for k in range(73)]
    for j,(a,b) in enumerate(zip(pts,pts[1:])):
        # Absorbent front, quiet cable chase and folded carpet return.
        q,w=fromline(b,a)
        q.b(0,.004,LOW+.045,w+.001,.033,.085,'Shadow','Shoe')
        q.b(0,.023,LOW+.089,w+.002,.006,.014,'Tin','Fold')
        q.b(0,.013,A-.138,w+.002,.034,.056,'Rack','Cable housing')
        q.b(0,.037,A-.138,w-.002,.019,.031,'Lacquer','Cover')
        q.r((-w*.5-.002,.049,A-.135),(w*.5+.002,.049,A-.135),.006,'PVC','Loom')
        if j%5==2:
            q.b(0,.055,A-.137,.013,.021,.052,'Tin','Grip')
            for h in(-.016,.016):q.disc(0,.065,A-.137+h,.004,.004,'Pewter','Pin',6)
        # Padded banquette facing the band. The return is set below the old
        # cap and has a faint piping line stitched along its full length.
        q.b(0,-.021,A+.358,w+.002,.041,.409,'Felt'if j%4 else 'Dust','Folded fabric')
        for v in(-.058,-.019,.019,.058):
            q.b(v,.001,A+.358,.014,.009,.412,'Mask','Vertical welt')
        q.r((-w*.5,.003,A+.562),(w*.5,.003,A+.562),.006,'Tin','Piping',6)
        q.r((-w*.5,-.057,A+.657),(w*.5,-.057,A+.657),.0037,'PVC','Line',6)
        if j%2==0:q.disc(0,.009,A+.184,.004,.002,'Rivet','Stud',6)
    for i in range(17):
        u=(i-8)*.79;x,y=lip(u)
        f=F(x,y,pi+atan2(u,sqrt(529-u*u)))
        f.b(0,.001,A+.326,.031,.023,.543,'Rack','Removable guard leg')
        f.b(0,.025,A+.145,.058,.028,.168,'Zinc','Plate')
        for h in (.089,.19):
            f.disc(0,.04,A+h,.009,.008,'Tin','Fixing',6)
        # An individual capped XLR socket in alternate wall boxes.
        if not i%2:
            h=LOW+.309
            f.b(0,.029,h,.198,.062,.112,'Rack','Recessed stage box',.003)
            f.frame(0,.063,h,.193,.018,.107,.007,'Tin','Edge')
            for j in range(4):
                v=(j-1.5)*.039
                f.disc(v,.058,h+.009,.016,.011,'Tin','XLR',9)
                f.disc(v,.069,h+.009,.013,.003,'Mesh','Jack',9)
                for k in range(3):
                    a=k*tau/3
                    f.disc(v+.006*sin(a),.072,h+.009+.006*cos(a),.0012,.002,'Palladium','Pin',5)
                f.b(v,.065,h-.023,.026,.014,.007,'Paper' if j!=2 else 'Scarlet','Tape')
            for k in (-1,1):
                f.b(.088*k,.069,h,.005,.013,.018,'Nickel','Tab')
        if i in (2,5,11,14):
            f.b(0,.049,A+.289,.217,.066,.097,'Lacquer','Call point',.004)
            f.b(0,.085,A+.289,.194,.01,.078,'Rim','Plate')
            f.b(0,.09,A+.296,.077,.014,.017,'Mirror','Blank')
            for d in (-.067,.067):
                f.disc(d,.091,A+.289,.013,.009,'Tin','Lamp bezel',10)
                f.disc(d,.1,A+.289,.01,.004,'Indicator' if d<0 else 'Panel','Glass',10,.008)
            f.line([(0,.048,A+.257),(-.009,.056,A+.19),(-.083,.061,A+.024),
                    (-.096,.059,A-.1),(-.087,.048,A-.134)],.004,'Lead','Supply')
    for s in(-1,1):
        y=71.697+.536*s
        for j in range(8):
            x=X+6.384+j*.231
            z=LOW+(j+1)*(A-LOW)/8
            if s<0:
                B(x+.042,71.697,z+.006,.042,1.115,.006,'Tin','Stair tread')
                for n in (-.012,0,.012):
                    B(x+.042+n,71.697,z+.009,.006,1.115,.003,'Gasket','Grip')
            B(x+.101,y,z+.058,.09,.019,.056,'Zinc','Plate')
            if j%2==0:
                B(x+.101,y-s*.012,z+.056,.058,.009,.019,'Honey','Light')
            for u in (-.037,.037):
                R((x+.101+u,y-.011,z+.058),(x+.101+u,y+.011,z+.058),.004,'Nickel','Fixing',6)

def mark(x,y,a,m='Paper'):
    f=F(X+x,y,a)
    f.b(0,0,LOW+.0016,.122,.013,.002,m,'Spike tape')
    f.b(0,-.034,LOW+.0018,.013,.057,.001,m,'Spike tape')

def surface():
    group('16 Pit / Floor and image marks')
    # Service plugs, two different sections of marley, soft scuffs in the
    # texture and unobtrusive stage-management marks around the edges.
    for u,y,a in [(-3.167,71.195,.401),(-1.891,70.95,-1.642),(-5.002,72.652,-.46),
                  (.57,70.69,-.158),(1.698,73.177,-.331),(2.492,71.109,.582),
                  (4.394,72.037,1.372),(5.813,72.413,-.108),(4.978,73.569,.824)]:
        mark(u,y,a,'Chalk'if abs(u)>2 else'WarmGrey')
    for d in(-1,1):
        for j in range(6):
            x,y=lip(d*(.636+j*.969))
            y+=.139
            C(x,y,LOW+.001,.039,.003,'Shadow','Recess',15)
            C(x,y,LOW+.003,.03,.003,'Tin','Fastener',14)
            C(x,y,LOW+.005,.013,.002,'Zinc','Lock',6)
            B(x,y,LOW+.006,.017,.003,.002,'Lacquer','Slit',j*.33)
    rng=Random(2304)
    for i in range(107):
        u=rng.uniform(-6.117,6.117)
        x,start=lip(u)
        y=rng.uniform(start+.224,72.984)
        if abs(u)<.661 and y<71.041:continue
        a=rng.uniform(-pi,pi)
        f=F(x,y,a)
        for j in range(rng.randrange(1,4)):
            f.b(.016*j,.006*j,LOW+.00076+j*.00004,.019+rng.random()**3*.112,
                .0009+rng.random()*.003,.00073,rng.choice(('Lino','Patch','Shadow')),'Heel mark')
    # Soft rubber cable from the first stage box to the conductor pedal.
    q=[(X,69.811,LOW+.321),(X+.016,69.87,LOW+.267),(X-.062,69.854,LOW+.189),
       (X-.31,69.861,LOW+.183),(X-.521,69.868,LOW+.189),(X-.544,69.907,LOW+.186),
       (X-.496,70.262,LOW+.185),(X-.426,70.364,LOW+.185),(X-.319,70.377,LOW+.183),
       (X-.297,70.464,LOW+.191)]
    pipe(q,.0047,'Lead','Rostrum supply',8)
    C(X-.297,70.463,LOW+.193,.008,.021,'Tin','Moulding',8)
    for i in range(2):B(X-.537,69.988+.106*i,LOW+.186,.054,.013,.006,'Tape','Lash')
    # Diagonal binding around the four conductor-rail joints.
    for d in(-1,1):
        for j in range(6):
            x=X+d*(.427+j*.017)
            R((x-.003,69.899,LOW+1.114),(x+.003,69.899,LOW+1.114),.033,'PVC','Wrap',11)
        C(X+d*.537,69.899,LOW+1.061,.024,.036,'Tin','Fixing')
    for d in (-.529,.529):
        B(X+d,70.285,LOW+.178,.014,.676,.003,'Grain','Platform edge')
    f=F(X,75.39)
    f.b(0,.033,LOW+1.301,.251,.026,.106,'Lacquer','Backstage plate')
    f.text(0,.047,LOW+1.301,'STAGE',.049,'WarmGrey',front=True)
    for d in(-1,1):
        f.b(d*.241,.014,LOW+.154,.39,.013,.153,'Tin','Kick')
        for j in(-1,1):f.disc(d*.241+j*.162,.022,LOW+.141,.005,.006,'Nickel','Fixing',6)
        f.b(d*1.856,.004,LOW+.658,2.514,.057,1.247,'Mask','Absorption')
        for j in range(34):
            f.b(d*1.856+(j-16.5)*.073,.046,LOW+.658,.023,.032,1.21,
                'Rack'if j%2 else 'Shadow','Slotted lining')

def keys():
    group('17 Pit / Keys and cues')
    # Local -Y faces the pianist. The rear-mounted mixer and the original
    # editable paper score are retained at their actual 015 positions.
    k=F(X+1.457,73.721,pi-.167)
    q=k.turn(-.464,-.21)
    z=LOW+.914
    q.b(0,0,z,.179,.031,.109,'Lacquer','Cue display',.004)
    q.b(0,.017,z,.167,.009,.099,'Zinc','Bezel')
    q.b(-.011,.023,z,.138,.006,.079,'Label','LCD')
    q.text(-.012,.0267,z+.011,'Q 13',.031,'Mint',.049,maxw=.105,front=True)
    q.text(-.011,.0267,z-.018,'STANDBY',.01,'Chalk',.082,maxw=.108,front=True)
    for j in range(3):
        q.disc(.07,.022,z+.022-.022*j,.006,.004,'Indicator'if j==0 else 'Rim','Cue light',9)
    for s in(-1,1):
        q.b(s*.058,0,z-.101,.012,.017,.112,'Rack','Foot')
        q.b(s*.058,.011,z-.145,.043,.035,.017,'Lacquer','Clip')
        q.disc(s*.058,.01,z-.081,.004,.006,'Tin','Fixing',6)
    q.line([(-.029,0,z-.031),(-.044,-.031,z-.201),(-.082,-.047,z-.224),
            (-.097,-.024,z-.229),(-.092,.006,z-.232)],.0029,'Lead','Cue line')
    # Translucent page index tabs and clips on the book. Music and annotation
    # remain linked to the original model's transcription of its score.
    a=.422
    def tab(f,u,h,w,d,m,stretch=1):
        v=.016+sin(a)*h-cos(a)*.01645
        z=LOW+stretch*(.852+cos(a)*h+sin(a)*.01645)
        f.b(u,-v,z,w,d,.001,m,'Cue tab',tilt=pi/2-a)
    book=k.turn(-.085,-.245)
    for i,(u,h) in enumerate(((.21,.072),(.21,.174),(.21,.256),(-.21,.205))):
        tab(book,u,h,.034,.017,('Cyan','Coral','Yellow','Copper')[i])
    for i,(u,h) in enumerate(((-.172,.281),(-.127,.281),(.169,.281))):
        tab(book,u,h,.031,.012,('Coral','Dusty','Cyan')[i])
        tab(book,u,h+.008,.028,.004,'Paper')
    for u in(-.204,.204):
        for j in (-1,1):
            # Spring clips gripping both faces of the book.
            c=book.turn(u+.006*j,0)
            v=.016+sin(a)*.259-cos(a)*.017
            z=LOW+.852+cos(a)*.259+sin(a)*.017
            c.line([(0,-v,z),(0,-v-.017,z+.045),(.002,-v-.018,z+.052),
                    (.003,-v-.029,z+.052),(.004,-v-.031,z+.035)],.0013,'Tin','Page clip')
    # Slimline piano lamp anchored to the existing stand, with a single
    # diffused strip throwing light onto the printed music.
    for u in(-.148,.149):
        book.line([(u,-.149,LOW+1.107),(u,-.163,LOW+1.158),(u,-.159,LOW+1.19),
                   (u,-.13,LOW+1.207),(u,-.012,LOW+1.211)],.004,'Lacquer','Light arm')
        book.b(u,-.151,LOW+1.121,.041,.024,.012,'Rack','Clamp')
    book.b(0,-.005,LOW+1.216,.358,.038,.026,'Lacquer','Piano lamp',.003)
    book.b(0,-.011,LOW+1.201,.338,.019,.006,'Glow','Diffuser')
    for i in range(17):book.b((i-8)*.019,-.013,LOW+1.196,.011,.012,.004,'Opal','Diode')
    # The cue and label strips on the rear bank are separate durable tape.
    for i,(u,v)in enumerate(((-.584,.135),(-.475,.096),(.143,.056),(.428,.067))):
        k.b(u,-v,LOW+.762,.042,.007,.001,'Pale' if i%2 else 'Paper','Tape')
        for j in range(5):k.b(u+(j-2)*.006,-v,LOW+.763,.002,.004,.001,'Tin','Pen')


def strings():
    group('18 Pit / String desk and accessories')
    # The string desk is visible almost full-frame in CAM 2090.
    # Block, cap, soft cloth, mute, rubber stop and a concealed drink flask.
    f=F(X-2.784,71.389,-.345)
    f.b(-.017,-.023,LOW+.003,.213,.172,.005,'Burgundy','Cloth',.002)
    f.b(.003,.014,LOW+.008,.212,.165,.006,'Crimson','Fold',.002)
    for i in range(13):
        f.b(.098,.017+(i-6)*.011,LOW+.012,.013,.004,.002,'Piping','Seam')
    p=f.p(.049,-.019,LOW)
    x,y,_=p
    for h,w,m,t in[(.016,.028,'Gold',.008),(.021,.025,'Tin',.007),
                  (.026,.023,'Amberwood',.011),(.033,.022,'Fruit',.004)]:
        C(x,y,LOW+h,w,t,m,'Rosin',20)
    p=f.p(.052,.052,LOW)
    C(p[0],p[1],LOW+.017,.029,.011,'Gold','Lid',20)
    C(p[0],p[1],LOW+.023,.024,.002,'Blue','Label',20)
    C(p[0],p[1],LOW+.025,.013,.002,'Chalk','Label',15)
    for i in (-1,1):
        x,y,_=f.p(-.049+.006*i,.013,LOW)
        C(x,y,LOW+.017,.013,.009,'Tire','Mute',12)
        C(x,y,LOW+.023,.005,.003,'Rim','Mute',10)
    f.b(-.049,.031,LOW+.017,.031,.021,.012,'Rubber','Mute')
    # Lacquered spare pencil, eraser and metal ferrule.
    f.r((-.09,-.069,LOW+.016),(-.069,.071,LOW+.016),.004,'Yellow','Pencil',6)
    f.r((-.09,-.069,LOW+.016),(-.092,-.087,LOW+.016),.004,'Edge','Point',6,.0007)
    f.r((-.069,.065,LOW+.016),(-.068,.076,LOW+.016),.0047,'Palladium','Ferrule')
    f.r((-.068,.076,LOW+.016),(-.067,.084,LOW+.016),.004,'Coral','Eraser')
    for u,y,w in [(-3.812,70.941,.052),(-5.709,71.293,.047)]:
        C(X+u,y,LOW+.007,w,.013,'Gasket','Endpin cup',22)
        C(X+u,y,LOW+.014,w-.005,.009,'Rack','Cup',20,w-.01)
        C(X+u,y,LOW+.019,w*.48,.002,'Tape','Insert',14)
        C(X+u,y,LOW+.021,w*.145,.002,'Nickel','Grip',10)
    # Closed bottle in an open floor patch beneath the front chairs.
    x=X-2.29;y=70.352
    for z,h,r,t,m in[(.005,.01,.042,.043,'Rubber'),(.016,.014,.043,.041,'Steel'),
                      (.097,.164,.041,.041,'Teal'),(.19,.024,.041,.033,'Teal'),
                      (.209,.018,.032,.027,'Tin'),(.221,.008,.027,.027,'Satin'),
                      (.243,.039,.031,.031,'Teal'),(.264,.006,.031,.026,'Tin')]:
        C(x,y,LOW+z,r,h,m,'Flask',20,t)
    for j in range(6):C(x,y,LOW+.23+j*.005,.032,.002,'Bronze','Cap',20)
    r=F(x,y,pi)
    r.b(0,.04,LOW+.144,.022,.005,.018,'Paper','Label')
    r.b(0,.043,LOW+.145,.013,.002,.006,'Ink','Ink')

def cabling():
    group('19 Pit / Looms and backline')
    # Mains and audio drops to the same I/O boxes as pit_play.cables.
    for xx,yy,r,cx,cy in [(-5.843,73.5,.187,-5.844,73.076),
                         (5.82,73.01,.144,5.772,72.711),(4.637,74.761,.178,4.099,74.824)]:
        x=X+xx
        for j in range(3):
            x0=x-.093+.062*j
            y0=yy-.047
            C(x0,y0,LOW+.116,.013,.044,'Tin','Connector',11)
            C(x0,y0,LOW+.141,.013,.014,['Fawn','Red','Ultramarine'][j],'Code',10)
            C(x0,y0,LOW+.162,.012,.031,'Rack','Strain relief',11,.007)
            a=(X+cx+(r-.016*j)*cos(.52*j),cy+(r-.016*j)*sin(.52*j))
            q=[(x0,y0,LOW+.178),(x0+.006,y0-.021,LOW+.227),
               (x0+.015,y0-.07,LOW+.243),(x0+.007,y0-.125,LOW+.206),
               (x0+.022,y0-.133,LOW+.096),(x0+.024,y0-.146,LOW+.023),
               ((x0+a[0])*.5,(y0+a[1])*.5-.087,LOW+.008),(*a,LOW+.009)]
            pipe(q,.004,'Lead','Audio cable',7)
        for s in(-1,1):
            B(x+s*.137,yy,LOW+.033,.006,.192,.043,'Rivet','Box end')
            for d in(-1,1):C(x+s*.126,yy+.081*d,LOW+.084,.006,.006,'Palladium','Bolt',6)
        B(x,yy+.041,LOW+.086,.169,.011,.003,'Print','Write-on tape')
        for j in range(16):B(x+(j-7.5)*.009,yy+.041,LOW+.088,.004,.006,.002,'Tin','Ink')
    for x,y in [(X-5.843,74.034),(X+5.948,73.389)]:
        f=F(x,y,.07)
        f.frame(0,.18,LOW+.258,.301,.023,.506,.016,'Rack','Speaker')
        for j in range(18):
            f.b((j-8.5)*.014,.185,LOW+.257,.004,.012,.464,'Zinc','Grille')
        f.b(0,.198,LOW+.067,.051,.012,.023,'Tin','Brand plate')
        f.b(0,.202,LOW+.071,.029,.009,.009,'Paper','Mark')
        for s in(-1,1):
            f.b(.141*s,.062,LOW+.536,.024,.164,.024,'Slag','Corner')
    # Sleeves around the original vertical seams of the four clear drum
    # panels. All joints sit outside the cymbal sweep.
    for u,y in[(-5.575,73.451),(-5.18,72.845),(-4.39,72.769),
               (-3.591,72.803),(-3.294,73.348)]:
        for h in(.315,1.246):
            for d in(-.061,.061):
                C(X+u,y,LOW+h+d,.015,.027,'Nickel','Hinge',12)
            C(X+u,y,LOW+h,.0115,.104,'Satin','Sleeve',12)
        C(X+u,y,LOW+.017,.043,.033,'Gasket','Foot',14)
def build():
    guard()
    surface()
    keys()
    strings()
    cabling()

