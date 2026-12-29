"""Donaldson Library, looking east. Survey of London monograph 19, plate 38, 2024.
The single-run oak tables cross the central nave between two free side aisles.
"""
from gallery_common import *
ZONE='62 Wilkins / 01 Donaldson / '
START=26.711
PITCH=(54.671-START)/7
NAVE=Room(z=D)
# Six desks and an unoccupied western entrance bay, as in the eastward sight line.
TABLES=[START+PITCH*(j+.5) for j in range(1,7)]
def install(w):
    w.donaldson=room
    original=w.slab
    def floor(n,x,X,y,Y,z,Z,m='wallIvory',b=0):
        if n=='Deep pile carpet':n='Battleship linoleum';m='glFloor'
        if n=='Law stair':m='glWax'
        original(n,x,X,y,Y,z,Z,m,b)
    w.slab=floor
    # The first cross beam and the high lintel of JBR used to extend into
    # the upper flight. Shorten the two returns and carry the landing over them.
    wall=w.sidewall;box=w.box
    def lowered(q,width,z,Z,d,h,*a,**kw):
        if abs(q.y-25.147)<.003 and abs(z-B)<.005:Z=F-.154
        return wall(q,width,z,Z,d,h,*a,**kw)
    def supported(n,pos,size,*a,**kw):
        if n=='Refectory transverse beam' and pos[1]<26.:pos=(0,pos[1],F-.256)
        if n=='Longitudinal beam':
            pos=(pos[0],40.568,pos[2]);size=(size[0],28.189,size[2])
        return box(n,pos,size,*a,**kw)
    w.sidewall=lowered;w.box=supported
def adapt():
    # This runs before 19_Campus/links.py builds its longer routes and before
    # the Euston Square route is assembled. They inherit exactly the same detour.
    k='Wilkins · Portico to Donaldson'
    pts=cap.ROUTES[k]
    assert abs(pts[-1][1]-50.978)<.01
    pts[:]=[p for p in pts if p[1]<28.33]+[[x,y,D+1.62]for x,y in ((.171,28.338),(1.642,28.955),(3.432,29.116),(4.079,29.518),(4.253,30.417),(4.265,35.017),(4.253,43.997),(4.241,49.923),(4.014,50.673),(3.107,50.969),(0,50.978))]
    cap.CAMERAS[43].update(eye=[-3.974,34.84,D+1.597],target=[1.841,41.494,D+1.831],lens=24.164)
def oak():
    with g.prototype('Donaldson • desk for twelve'):
        # Two aprons, scalloped solid end boards and a central slatted cable race.
        f=O
        for x in(-3.047,0,3.047):
            for y in(-.707,.707):
                f.b('Shoe',x,y,.061,.152,.162,.122,'glWalnut',.005)
                f.b('Leg',x,y,.351,.124,.133,.564,'glWarmTimber',.007)
                f.b('Block',x,y,.633,.146,.141,.131,'glWarmTimber',.005)
                for h in(.128,.231,.584):f.b('Reed',x,y,h,.142,.143,.024,'glAsh',.003)
            f.b('Bearer',x,0,.654,.142,1.539,.082,'glWalnut')
            f.b('Divider',x,0,.356,.119,.197,.672,'glWarmTimber')
        for s in(-1,1):
            y=s*.47
            f.b('Apron',0,s*.769,.662,6.226,.057,.134,'glWarmTimber',.002)
            f.b('Worktop',0,y,.741,6.39,.849,.069,'glReaders',.008)
            f.b('Bullnose',0,s*.9,.742,6.403,.027,.058,'glReaders',.006)
            f.b('Back board',0,s*.113,.942,6.343,.061,.434,'glWarmTimber',.008)
            f.b('Reed',0,s*.149,1.10,6.341,.023,.051,'glMaple',.003)
            f.b('Foot rail',0,s*.221,.149,6.18,.075,.086,'glWalnut',.004)
            q=f.at(0,s*.148,pi if s>0 else 0)
            for j in range(9):
                x=(j-4)*.673
                q.b('Frame',x,-.013,.916,.626,.026,.258,'glAsh',.005)
                q.b('Field',x,-.032,.916,.592,.024,.221,'glWarmTimber',.004)
                if j in(0,4,8):
                    q.b('Socket strip',x,-.047,.939,.255,.035,.106,'glInk',.006)
                    for dx in(-.061,.061):
                        q.b('Switch',x+dx+.041,-.069,.969,.013,.014,.022,'nIron')
                        for u,t in ((-.022,.0),(.022,.0),(0,.024)):
                            q.b('Socket',x+dx+u,-.068,.928+t,.01,.006,.013,'glGrey')
                else:
                    q.b('Book stop',x,-.054,.787,.264,.039,.036,'glWalnut',.004)
            for j in range(6):
                x=(j-2.5)*1.027
                f.col('Grommet',x,.331*s,.777,.044,.009,J,12)
                f.col('Inset',x,.331*s,.783,.028,.007,'glInk',12)
        for x in(-3.187,3.187):f.b('Cap',x,0,.949,.072,.412,.421,'glWarmTimber',.006)
        f.b('Cornice',0,0,1.155,6.518,.551,.083,'glMaple',.007)
        f.b('Vent',0,0,1.198,6.201,.331,.025,'glWalnut',.005)
        for i in range(13):f.b('Louvre',0,(i-6)*.023,1.214,6.202,.009,.013,'glGalvanized')
        for j in range(7):f.b('Clip',(j-3)*.983,0,1.217,.018,.309,.02,'glGilt')
    with g.prototype('Donaldson • oak chair'):
        for s in(-1,1):
            for t in(-1,1):
                x=s*.208;y=t*.194
                O.b('Shoe',x,y,.02,.036,.045,.04,'glInk')
                O.rod('Leg',(x,y,.028),(x*.941,y*.912,.426),.019,'glWarmTimber',4,.031)
            O.b('Stretcher',s*.205,0,.201,.032,.392,.034,'glWalnut',.003)
            O.rod('Stile',(s*.198,-.173,.399),(s*.219,-.229,.873),.031,'glMaple',4,.027)
        O.b('Seat frame',0,0,.413,.482,.459,.054,'glWarmTimber',.007)
        O.b('Leather seat',0,.011,.452,.442,.419,.044,'glPort',.013)
        O.b('Leather back',0,-.212,.711,.414,.047,.268,'glPort',.008)
        O.b('Rear panel',0,-.242,.717,.398,.019,.23,'glCoffin',.003)
        O.b('Lower rail',0,-.197,.568,.442,.053,.038,'glWarmTimber',.003)
        O.b('Crest rail',0,-.23,.871,.494,.069,.038,'glMaple',.005)
def shelves():
    # Two faces of the tightly bound parliamentary and report series.
    for k in range(5):
        R=Random(4016+k)
        with g.prototype('Donaldson • law press '+str(k)):
            O.b('Oak back',0,.159,1.441,1.689,.055,2.844,'glWalnut')
            for s in(-1,1):
                O.b('Gable',s*.836,0,1.446,.042,.393,2.857,'glAsh')
                O.b('Bead',s*.837,-.204,1.436,.057,.029,2.782,'glWarmTimber')
            O.b('Base',0,0,.062,1.721,.412,.129,'glWalnut',.007)
            O.b('Cornice',0,0,2.884,1.786,.421,.07,'glWarmTimber',.007)
            O.b('Crown',0,0,2.953,1.798,.451,.067,'glAsh',.006)
            for j in range(8):
                y=-.162;z=.132+j*.332
                O.b('Shelf',0,-.011,z,1.677,.389,.032,'glWalnut')
                O.b('Fascia',0,-.209,z+.012,1.64,.022,.036,'glMaple')
                x=-.8
                mat=R.choice((('glMaple','glPaper','glFawn'),('glScarlet','glWine','glRose'),('glBottle','glLake','glPacifica'),('glWax','glAsh','glMaple'),('glBlue','glCoffin','glBottle'))[k])
                while x<.774:
                    w=min(.805-x,R.uniform(.031,.073));h=R.uniform(.208,.296) if k==4 else R.uniform(.244,.281)
                    if k==4 and R.random()<.419:mat=R.choice(old.BOOK)
                    u=x+w*.5;v=y+R.uniform(-.022,.029)
                    O.b('Volume',u,v+.119,z+.019+h*.5,w-.002,.236,h,mat,.001)
                    if R.random()<.91:O.b('Spine',u,v-.003,z+.076,w*.731,.007,.049,'glParchment')
                    O.b('Gilt',u,v-.002,z+h-.039,w*.823,.007,.008,'glGilt')
                    if k!=4:O.b('Register',u,v-.003,z+h-.075,w*.786,.006,.036,'glWalnut')
                    x+=w+.0007
def ceiling():
    # Curved hexagonal coffers and dark plaster rosettes, each motif lies
    # on the barrel rather than a tangent plane. Two alternating bay modules.
    def point(u,y,d=.0):
        a=u/5.313
        return ((5.313-d)*sin(a),y,12.006+(4.421-d)*cos(a))
    def field(n,points,d0,d1,m):
        for (u,v),(x,y) in zip(points,points[1:]+points[:1]):
            length=hypot(u-x,v-y);cnt=max(1,round(length/.379))
            for i in range(cnt):
                a=i/cnt;b=a+1/cnt
                p=u+(x-u)*a;q=v+(y-v)*a;r=u+(x-u)*b;s=v+(y-v)*b
                g.mesh(n,[point(p,q,d0),point(r,s,d0),point(r,s,d1),point(p,q,d1)],[(0,1,2,3)],m)
    def inlay(points,d,m):
        pts=[point(x,y,d)for x,y in points]
        g.mesh('Inlay',pts,[tuple(range(len(pts)-1,-1,-1))],m)
    def bead(points,d,w,m,n=5):
        for (u,y),(v,z) in zip(points,points[1:]+points[:1]):
            count=max(1,round(abs(u-v)/.48))
            for i in range(count):
                t=i/count
                O.rod('Gesso',point(u+(v-u)*t,y+(z-y)*t,d),point(u+(v-u)*(t+1/count),y+(z-y)*(t+1/count),d),w,m,n)
    def rosette(x,y,r,full=True):
        def pts(s):return [(x+s*cos(i*pi/4+pi/8),y+s*sin(i*pi/4+pi/8))for i in range(8)]
        if full:
            inlay(pts(r),.116,'glCoffin');bead(pts(r*1.031),.129,.033,'glRelief')
        for j in range(8):
            a=j*pi/4
            def p(u,v,z):return point(x+(u*cos(a)-v*sin(a))*r,y+(u*sin(a)+v*cos(a))*r,z)
            q=[p(.097,0,.21),p(.314,-.137,.186),p(.681,-.204,.183),p(.82,-.114,.186),p(.86,0,.204),p(.796,.129,.181),p(.63,.214,.174),p(.34,.163,.202),p(.483,0,.259)]
            g.mesh('Plaster leaf',q,[(8,(i+1)%8,i) for i in range(8)],'glRelief',True)
            O.rod('Midrib',p(.204,0,.237),p(.712,0,.239),.018,'glBone',5)
            O.ball('Bead',*p(.224,.101,.239),.054,'glRelief',6,4)
        O.ball('Sun',*point(x,y,.23),r*.189,'glBone',10,6)
    for j in (0,1):
        with g.prototype('Donaldson • coffer type '+str(j)):
            for i in range(42):
                u=(i/42-.5)*pi*5.313;v=((i+1)/42-.5)*pi*5.313
                g.mesh('Barrel',[point(u,0),point(v,0),point(v,PITCH+.002),point(u,PITCH+.002)],[(3,2,1,0)],'glCove')
                O.rod('Rib',point(u,.011,.068),point(v,.011,.068),.092,'glRelief',7)
                for y in(.184,PITCH-.184):O.rod('Bead',point(u,y,.027),point(v,y,.027),.024,'glBone',5)
            for i in range(-3,4):
                x=i*2.284;mid=PITCH*.5
                hull=[(x+1.169*cos(t*pi/3),mid+1.399*sin(t*pi/3))for t in range(6)]
                bead(hull,.056,.039,'glRelief')
                inner=[(x+1.03*cos(t*pi/3),mid+1.22*sin(t*pi/3)) for t in range(6)]
                bead(inner,.061,.017,'glStone')
                field('Shadow',inner,.0,.059,'glBone')
                if (i+j)%2==1:rosette(x,mid,.858)
                else:
                    bead([(x+.836*cos(t*pi/3),mid+.997*sin(t*pi/3))for t in range(6)],.041,.037,'glRelief')
                for s in(-1,1):
                    oy=.32 if s==1 else PITCH-.32
                    poly=[(x-.718,oy),(x+.716,oy),(x+.492,oy+s*.308),(x-.473,oy+s*.308)]
                    bead(poly,.024,.018,'glBone')
            for i in range(-3,3):
                x=(i+.5)*2.284
                for s in(-1,1):
                    y=.337 if s>0 else PITCH-.337
                    tri=[(x-.339,y+s*.179),(x,y+s*1.096),(x+.339,y+s*.179)]
                    bead(tri,.037,.018,'glRelief')
    for j in range(7):
        ya=START+PITCH*j
        O.ins('Donaldson • coffer type '+str(j%2),0,ya)
        O.light('Donaldson | diffuse vault',0,ya+PITCH*.49,13.994,108.,5.849,3.552,c=(.978,.968,.927))
        O.light('Donaldson | reflected uplight',0,ya+PITCH*.491,11.632,66.,4.063,3.674,(0,ya+PITCH*.493,15.493),(.988,.944,.86))
def arcade():
    g.group(ZONE+'Bays')
    f=NAVE
    for s in(-1,1):
        a=f.at(s*5.008,START,-s*T)
        # Pedestals, architrave to the approaches, recessed pier panels and consoles.
        for j in range(8):
            y=START+j*PITCH
            q=f.at(5.041*s,y,-s*T)
            q.b('Pier',0,0,2.736,.596,.718,5.473,'glLatex',.009)
            q.b('Base',0,0,.521,.693,.791,1.042,'glFawn',.004)
            q.b('Skirt',0,0,.112,.728,.84,.206,'glAsh',.003)
            q.b('Cap',0,0,1.052,.727,.832,.101,'glBone',.005)
            q.b('Fillet',0,0,1.147,.704,.803,.091,'glStone',.005)
            q.b('Anta',0,-.408,3.262,.388,.193,4.233,'glCove',.009)
            for u in(-.147,.147):q.b('Flute',u,-.516,3.124,.041,.038,3.793,'glRelief',.003)
            for x in(-.246,.246):
                q.rod('Scroll',(x,-.416,5.164),(x,-.571,5.164),.096,'glBone',12)
                q.rod('Eye',(x,-.541,5.164),(x,-.59,5.164),.042,'glStone',10)
            for k in range(5):
                q.rod('Acanthus',((k-2)*.04,-.503,4.956),((k-2)*.084,-.585,5.207),.044,'glBone',5,.016)
            q.b('Abacus',0,-.424,5.264,.651,.352,.091,'glBone',.005)
            if j not in (0,7):
                q.b('Stack sign',0,-.53,1.784,.304,.038,.262,'glWalnut',.003)
                q.txt('LAW',0,-.554,1.836,.078,'glParchment')
                q.txt(str(j+(7 if s>0 else 0)),0,-.554,1.731,.087,'glParchment')
        for j in range(7):
            y=START+(j+.5)*PITCH
            q=f.at(5.041*s,y,-s*T)
            for d,m,t,b in ((.627,'glLatex',.143,.0),(.121,'glRelief',.052,.359)):
                old.arch(angle(q),1.672,D+3.736,D+.029,t,m,d,b,22,rise=1.314)
            # Fill the spandrel above the masonry arch.
            pts=[(-1.73,5.389),(1.73,5.389)]+[(1.733*cos(i*pi/24),3.738+1.371*sin(i*pi/24))for i in range(25)]
            q.shape('Spandrel',pts,-.334,.365,'glLatex')
            q.b('Fascia',0,-.026,5.261,PITCH+.008,.837,.221,'glCove')
            q.b('Gold leaf',0,-.029,5.372,PITCH+.008,.88,.044,'glGilt')
            q.b('Crown',0,-.06,5.494,PITCH+.02,1.071,.114,'glRelief')
            for k in range(19):
                q.b('Dentil',(k-9)*PITCH/19,-.465,5.406,.108,.157,.129,'glBone')
            q.b('Shadow',0,-.026,5.408,PITCH,.812,.066,'glStone')
            r=f.at(s*11.39,y,-s*T)
            old.glazing(angle(r),2.649,D+.543,D+3.489,1.239,'sash',True)
            r.b('Sill',0,-.179,.518,2.891,.511,.081,'glWax',.006)
            r.b('Radiator',0,-.136,.288,2.297,.227,.387,'glBone',.003)
            for i in range(22):r.b('Slat',(i-10.5)*.098,-.244,.281,.044,.091,.321,'glCove')
            # Recessed pairs of open stacks. Offset by the depth of their case backs.
            for sign in(-1,1):
                t=f.at(8.387*s,y+1.791*sign,pi if sign<0 else 0)
                for k in(-1,1):
                    x=k*.907
                    t.ins('Donaldson • law press '+str((j+k+(3 if s>0 else 0))%5),x,0)
            if j%3!=1:
                q.ins('Donaldson • law press '+str((j+s)%5),0,.689,0,s=(1.367,1,1.101))
                q.ins('Donaldson • law press '+str((j+1+s)%5),0,1.034,0,pi,s=(1.367,1,1.101))
            elif j in (1,4):
                p=f.at(9.811*s,y,-s*T)
                desk(p,0,0,1.932,.795,.776,'glMaple','glWarmTimber')
                for k in(-1,1):p.ins('Donaldson • oak chair',k*.537,-.616)
                p.b('Writing surface',0,0,.779,1.883,.751,.015,'glPacifica',.003)
            q.b('Diffuser',0,2.677,3.797,2.739,.196,.058,'glStrip',.004)
            for u in(-.991,.991):q.col('Suspension',u,2.677,4.694,.009,1.858,'tWire',5)
            q.light('Donaldson | aisle',0,2.679,4.637,122.,3.196,2.558)
            q.light('Donaldson | light off the reveal',-.034,-1.892,3.631,81.,2.633,2.227,(0,1.066,1.577),(.871,.912,.987))
            r.light('Donaldson | windows',0,-.412,3.118,227.,2.686,3.737,(0,-6.948,1.744),(.789,.911,.997))
        f.b('Aisle soffit',s*8.381,40.629,5.656,6.562,28.272,.129,'glCove')
def ends():
    g.group(ZONE+'Clock and reading room entrances')
    f=NAVE
    old.sidewall(old.A(0,26.744,pi),23.37,D,12.238,3.72,D+4.598,'glLatex',.243)
    O.slab('Soffit above refectory',-8.812,8.812,24.266,26.479,F-.182,F-.142,'glLatex')
    O.slab('Tympanum',-5.458,5.458,26.669,27.093,12.021,16.714,'glLatex')
    O.slab('Portal cornice',-5.436,5.436,26.934,27.16,12.006,12.162,'glBone')
    f.b('Terminal soffit',0,54.669,5.941,10.398,.348,.843,'glCove')
    for a in(old.A(0,26.636),old.A(0,26.859,pi)):
        old.arch(a,1.846,D+3.083,D,.167,'glRelief',.167,.071,28,rise=1.47)
    old.doorway(old.A(0,26.917,pi),3.383,3.031,D,'glWalnut')
    a=f.at(0,26.921,pi)
    board(a,0,-.039,4.852,2.97,.317,'DONALDSON LIBRARY',.151,'glWalnut','glParchment')
    q=f.at(0,54.779)
    q.b('End',0,.114,3.012,23.433,.231,6.281,'glLatex')
    q.b('End',0,.117,8.176,10.231,.26,4.47,'glCove')
    for s in(-1,1):
        for x in (6.392,8.204,10.011):
            q.ins('Donaldson • law press '+str((int(x)+s)%5),s*x,-.161)
        q.ins('Donaldson • law press '+str((1+s)%5),s*2.487,-.248,0,s=(.767,1,.836))
        articulated_column(q.at(3.274*s,-.395),5.446,.268,'glRelief')
        q.b('Pilaster',s*1.234,-.151,1.627,.277,.314,3.284,'glWarmTimber')
    for a,b,c,d,m in ((.94,.026,4.214,.159,'glStone'),(.726,.092,4.214,.163,'glGilt'),(.659,.183,4.214,.126,'glInk'),(.598,.214,4.214,.11,'glParchment')):
        q.rod('Clock',(0,-b-.19,c),(0,-b-.19-d,c),a*.633,m,48)
    for k in range(60):
        a=k*tau/60
        q.rod('Tick',(.349*sin(a),-.543,4.214+.349*cos(a)),((.301 if k%5==0 else .338)*sin(a),-.544,4.214+(.301 if k%5==0 else .338)*cos(a)),.012 if k%5==0 else .007,'glInk',5)
    q.path('Hands',[(-.165,-.558,4.344),(0,-.561,4.214),(.243,-.558,4.387)],.021,'glInk',6)
    q.b('Cornice',0,-.233,3.279,2.979,.423,.146,'glWax',.013)
    q.shape('Pediment',[(-1.432,3.351),(1.432,3.351),(0,3.678)],-.398,-.149,'glWarmTimber',.006)
    for s in (-1,1):
        x=s*.554
        q.b('Door',x,-.16,1.613,1.094,.128,3.283,'glWarmTimber',.008)
        q.b('Panel',x,-.229,1.78,.773,.067,2.376,'glBottle')
        frame(q,x,-.269,1.78,.841,.062,2.443,.052,'glMaple')
        for j in range(5):q.b('Cross rail',x,-.279,.758+.476*j,.822,.028,.041,'glAsh')
        q.b('Plate',s*.087,-.279,1.212,.083,.035,.284,'glGilt',.006)
    old.arch(angle(q),3.164,D+5.467,D+.006,.149,'glCove',.262,.073,28,rise=3.715)
    for z,w,m in ((5.263,6.658,'glBone'),(5.341,6.815,'glGilt'),(5.41,7.114,'glRelief')):
        q.b('Entablature',0,-.296,z,w,.689,.063,m,.007)
    # Subtle raised fan in the tympanum; no invented lettering.
    q.b('Cartouche',0,-.156,6.851,2.271,.221,1.364,'glBone',.013)
    q.b('Tablet',0,-.289,6.851,2.114,.116,1.226,'glCove',.006)
    for s in(-1,1):q.rod('Flourish',(s*.671,-.372,6.984),(s*.141,-.448,6.711),.086,'glBone',7,.026)
    q.rod('Shield',(0,-.348,6.83),(0,-.389,6.83),.311,'glRelief',9)
    for j in range(31):
        a=(j/30)*pi
        q.rod('Ray',(.849*cos(a),-.229,5.746+.961*sin(a)),(2.743*cos(a),-.227,5.746+2.932*sin(a)),.009,'glBone',5)
    q.light('Donaldson | clock',0,-1.773,6.366,113.,4.416,2.812,(0,-.179,3.129))
def study():
    g.group(ZONE+'Readers and furniture')
    rng=Random(652)
    f=NAVE
    for j,y in enumerate(TABLES):
        f.ins('Donaldson • desk for twelve',0,y)
        for s in (-1,1):
            for i in range(6):
                x=(i-2.5)*1.047
                f.ins('Donaldson • oak chair',x+rng.uniform(-.051,.049),y+s*rng.uniform(1.087,1.251),0,(pi if s>0 else 0)+rng.uniform(-.071,.074))
            if (j+2*s)%3:
                old.deskarticles(rng.choice((-.45,-1.557,.55,1.45)),y+.291*s,D+.777,pi if s>0 else 0)
        for t in(-1,1):
            f.b('Power strip',t*3.266,y,.981,.031,.291,.084,'glWalnut')
def room():
    oak();shelves()
    g.group(ZONE+'Glazed side aisles and coffered barrel')
    ceiling();arcade();ends();study()
def views():
    f=NAVE
    f.cam(690,'Donaldson · Survey of London fig. 38  [1 × 1]',(0,27.529,1.968),(0,46.314,1.968),24.446)
    cap.CAMERAS[690].update(shift=.226,ratio=1.)
    f.cam(691,'Donaldson · clock beyond the reading places',(-.164,34.639,1.621),(.037,51.668,2.625),38.812)
    f.cam(692,'Donaldson · the fitted desks',(3.914,37.557,1.424),(.973,36.381,.961),31.291)
    f.cam(693,'Donaldson · law collection',(-8.522,32.624,1.642),(-4.078,33.651,1.706),24.787)
    f.cam(694,'Donaldson · facing the entrance',(3.797,52.988,1.686),(-1.537,32.731,3.746),23.911)
    f.walk('Main Library • Donaldson to the law collection',[(0,27.664,0),(-.816,28.361,0),(-3.481,28.956,0),(-4.108,29.251,0),(-4.329,30.764,0),(-4.359,32.343,0),(-4.778,32.548,0),(-6.419,32.674,0),(-7.874,32.699,0),(-8.547,33.161,0)])
