"""Reception, tessellated link, eight steps and glazed-brick gallery."""
from cruciform_parts import *
M=1.746
def paneldoor(f,z,w=.972,h=2.161,opening=True,double=False,m='oakLight'):
    jamb(f,w,z,z+h,.013,.201,'wallIvory')
    for s in ((-1,1)if double else(-1,)):
        a=f.offset(s*w*.5,0,s*1.562 if opening else 0)
        d=w*.5 if double else w
        q=a.offset(-s*d/2)
        for x in (-1,1):q.b(x*(d-.142)*.5,0,z+h/2,.138,.054,h,m,'Stile',.003)
        for x,v in ((.195,.39),(h-.099,.198)):q.b(0,0,z+x,d-.273,.055,v,m,'Door')
        q.b(0,0,z+h/2+.091,d-.282,.014,h-.554,'clearPane','Glazed door')
        relief(q,0,0,z+h/2+.097,d-.252,h-.555,m,.029,.074)
        for i in range(5):
            for j in (.82,1.43):boss(q,(i-2)*(d-.411)/4,.026,z+j,.027,.011,'cuMist',10)
        for t in (-1,1):
            barrel(q,-s*(d/2-.077),t*.032,z+1.243,.061*t,.701)
            boss(q,-s*(d/2-.077),t*.034,z+1.662,.038,.069*t,'cuBlue',14)
        q.b(-s*.112,0,z+h-.066,.26,.105,.061,'cuSilver','Closer')
def paneltext(f,x,t,z,w,h,rows):
    f.b(x,t,z,w,.022,h,'cuInk','Wayfinding')
    v=h/(len(rows)+.4)
    for j,title in enumerate(rows):
        y=z+h*.485-v*(j+.5)
        tone(f,title,x,t+.024,y,min(v*.623,w*1.52/len(title)),'cuSnow')
        f.b(x,t+.018,y-v*.5,w,.011,.006,'cuBlack','Slat')
    f.b(x,t+.014,z-h*.444,w,.016,h*.107,'cuBlue','Stripe')
    tone(f,'UCL',x+w*.396,t+.027,z-h*.392,w*.055,'cuSnow')

def chair(f,w,col,z=G):
    f.b(0,0,z+.441,w,.508,.067,col,'Moulded seat',.023)
    for s in (-1,1):
        for t in (-1,1):
            f.rod((s*(w*.448-.01),t*.258,z+.009),(s*(w*.402-.01),t*.163,z+.44),.014,'brushedMetal',8)
        f.b(s*.5*w,0,z+.527,.034,.479,.178,col,'Arm',.016)
        f.rod((s*w*.49,-.061,z+.583),(s*w*.463,-.204,z+.765),.032,col,9)
        f.rod((s*w*.473,-.175,z+.727),(s*w*.4,-.213,z+.832),.038,col,9)
    f.b(0,-.219,z+.747,w*.925,.061,.197,col,'Back',.028)
    f.b(0,-.192,z+.64,w*.906,.058,.042,col,'Scroll',.019)
    f.b(0,-.226,z+.84,w*.791,.065,.043,col,'Roll',.018)
def radiator(f,u,w,z,t=.076):
    f.b(u,t,z+.427,w,.084,.47,'cuGlaze','Radiator',.007)
    for j in range(5):f.b(u,t+.038,z+.221+j*.087,w-.031,.022,.067,'cuWarm','Fin')
    for i in (-1,1):
        f.rod((u+i*w*.493,t,z+.12),(u+i*w*.493,t,z+.297),.014,'cuSilver')
        f.rod((u+i*w*.493,t,z+.131),(u,t,z+.131),.016,'cuMist')
def welcome():
    group(D+'06 • AskUCL')
    f=Face(1.061,-85.911,-H)
    # Desk into which the monitor, reference binders and sliding wicket fit.
    panel(f,3.071,G,3.841,[(-.201,1.062,G+1.052,G+2.083)],.132,-.069,'cuInk')
    for j in range(55):
        x=(j-27)*.056
        for a,b in ([(G,G+1.031),(G+2.115,3.845)]if -.789<x<.37 else [(G,3.845)]):
            f.l(x,.032,a,b,.044,.068,'oakLight','Fin')
    relief(f,-.201,.024,G+1.567,1.154,1.081,'oakLight',.028,.192)
    for x in (-.455,.059):
        f.b(x,-.071,G+1.606,.531,.009,.917,'clearPane','Reception hatch')
        ring(f,x+(.226 if x<0 else -.226),-.049,G+1.406,.023,.004,'cuSilver')
    f.b(-.192,.118,G+1.023,1.642,.609,.057,'oakMid','Reception perch',.009)
    f.b(-.201,.081,G+.891,1.499,.142,.245,'oakCoffee','Apron')
    for j in range(3):
        x=.154-j*.234;m=['cuJade','cuSnow','cuDove'][j]
        f.b(x,.18,G+1.071,.202,.267,.042,m,'Logbook',.007)
        f.b(x,.211,G+1.094,.121,.051,.007,'cuMist','Recording label')
    for j in range(8):
        f.b(-.162,-2.41,G+.63+j*.301,3.106 if j==0 else .947,.318,.073,'oakLight','Bookcase')
        if not j:continue
        for k in range(11):
            f.b(-.519+k*.071,-2.412,G+.787+j*.301,.069,.256,.234,('cuBlue','cuMist','cuForest','cuScarlet')[k*j%4],'Binder')
            f.b(-.519+k*.071,-2.281,G+.801+j*.301,.05,.016,.067,'cuSnow','Spine')
    ucl(f,.972,.077,2.619,.967,'Reception',.295)
    f.b(.881,.07,1.812,.356,.014,.257,'cuSnow','Notice')
    tone(f,'Welcome',.881,.087,1.815,.055,'cuBlue')
    f.b(.572,.066,1.45,.101,.077,.111,'cuSilver','Bell plate')
    boss(f,.572,.122,1.443,.023,.017,'cuScarlet')
    f.b(-.101,-.668,G+.731,2.38,.611,.044,'oakLight','Desktop')
    instance('Hub • monitor',f.p(.632,-.621,G+.76),H)
    instance('Hub • study chair',f.p(-.113,-1.121,G),H)
    block('Rear booth wall',1.141,4.184,-87.451,-87.329,G,3.819,'wallIvory')
    # White lining to the recesses. Leave the return-stair footprint open.
    for f,w,op in [
        (Face(-.151,-84.492),7.576,[(-2.664,.905,.871,2.969),(-.023,1.936,G,3.113),(2.597,.968,.91,2.971)]),
        (Face(-4.218,-88.515,H),6.81,[(-1.982,1.174,1.341,3.179),(.094,1.177,1.341,3.179),(2.166,1.171,1.341,3.179)]),
        (Face(3.988,-88.512,-H),6.901,[(-2.06,1.183,1.393,3.166),(.04,1.199,1.625,3.175)])]:
        panel(f,w,G,3.906,op,.086,-.045,'wallIvory')
        for x,d,v,V in op:
            if v>G+.1:f.b(x,.035,v,d+.146,.185,.047,'wallIvory','Lining')
    # Ribbed entrance mat and white walls round the corner lounge.
    block('Lodge slab',-4.667,4.161,-91.996,-84.174,.348,G-.008,'cuCarpet')
    block('Threshold',-1.151,.93,-84.577,-83.913,G-.043,G,'cuBlack')
    block('Ribbed mat',-4.08,.932,-91.516,-84.833,G-.021,G,'cuBlack')
    for i in range(188):
        box('Aluminium rib',(-4.069+i*.0266,-88.154,G+.002),(.0049,6.637,.004),'cuMist')
    f=Face(-4.172,-88.378,H)
    radiator(f,.725,1.97,G)
    for z,w in ((G+.093,.186),(G+.893,.032),(G+.936,.023)):
        f.b(0,.018,z,6.993,.061,w,'oakMid','Picture rail')
    for j in range(2):
        plaque(f,.798-j*.569,.079,G+1.655,.422,.274,'UCL',.046,'brass','cuBlack',('UNIVERSITY COLLEGE','THE WOLFSON INSTITUTE')[j])
    chair(Face(-3.61,-87.606,H),1.269,'cuScarlet')
    for x,y,a,m in [(-2.787,-86.929,.291,'ochre'),(-2.902,-88.321,pi-.249,'ochre'),(-2.246,-87.482,-H-.173,'cuCoral')]:
        chair(Face(x,y,a),.478,'cuScarlet' if m=='cuCoral'else 'brass')
    for h,w,d,m in ((.042,.188,.034,'brushedMetal'),(.276,.032,.482,'brushedMetal'),(.51,.308,.061,'oakLight'),(.544,.309,.016,'cuSnow')):
        cyl('Coffee table',(-2.957,-87.606,G+h),w,d,m,24)
    block('Leaflet table',-3.924,-2.296,-85.28,-84.678,G+.713,G+.755,'oakLight')
    for x in (-3.843,-2.393):
        for y in (-84.741,-85.217):box('Leg',(x,y,G+.358),(.036,.036,.716),'cuInk')
    for j in range(3):
        for k in range(4):box('Leaflets',(-3.653+j*.453,-84.988,G+.762+k*.012),(.221,.28,.011),('cuInk','cuSnow','cuMist','cuTeal')[j+k&3],rot=.117*j)
    # Double glazed door and illuminated orientation panel.
    f=Face(-.191,-91.84,pi)
    panel(f,8.706,G,3.901,[(0,1.974,G,2.708)],.145,-.041,'wallIvory')
    paneldoor(f,G,1.946,2.212,True,True)
    paneltext(f,0,.061,3.123,1.552,.411,['<  Foyers Seminar Rooms 1, 2 & 3','Cruciform Hub  >','Lecture Theatres & Laboratories'])
    ucl(f,2.545,.082,2.312,.96,'Cruciform Hub',.31)
    f.b(-1.999,.062,2.301,1.256,.051,.737,'cuInk','Display')
    f.b(-1.999,.095,2.301,1.209,.023,.694,'screenBlue','LCD')
    for y,title in ((2.484,'askUCL'),(2.289,'How can we help you?'),(2.161,'Student enquiries')):
        tone(f,title,-1.999,.112,y,.117 if y>2.36 else .069,'inkwhite')
    for x,y in [(-2.15,-86.586),(-1.576,-90.416),(2.338,-85.676),(.447,-88.753),(-3.3,-88.883)]:spot(Face(x,y),0,0,3.789,2.467,3.108,76,.191)
    
def mosaic():
    group(D+'07 • Tessellated link')
    block('Bridge',-3.507,3.147,-103.66,-91.737,.35,G-.004,'cuTile')
    x=-.204;y=-95.842
    for j,(w,h,m) in enumerate([(5.92,7.336,'cuSnow'),(5.816,7.232,'cuTile'),(5.744,7.166,'cuSnow'),(5.529,6.966,'cuTile'),(5.089,6.545,'cuSnow'),(5.012,6.466,'cuTile'),(4.873,6.317,'cuSnow'),(4.77,6.216,'cuTile'),(4.684,6.133,'cuSnow')]):
        box('Mosaic stripe',(x,y,G-.004+j*.00053),(w,h,.001),m)
    def lozenge(u,v,w,z,mat):
        prism('Tesserae',[(u+w,v),(u,v+w),(u-w,v),(u,v-w)],z-.002,z,mat)
    for i in range(-6,7):
        for j in range(-8,9):
            u=x+i*.352;v=y+j*.352
            lozenge(u,v,.173,G+.0028,'cuTile')
            lozenge(u,v,.053,G+.0038,'cuSnow')
            if i<6 and j<8:lozenge(u+.176,v+.176,.039,G+.0027,'cuTile')
    for i in (-1,1):
        for j in range(25):lozenge(x+i*2.658,y+(j-12)*.261,.106,G+.002,'cuSnow')
        for k in range(21):lozenge(x+(k-10)*.251,y+i*3.371,.104,G+.002,'cuSnow')
    for side in (-1,1):
        f=Face(-.189+3.212*side,-96.118,-side*H)
        ys=[-93.07,-95.379,-97.71,-99.994]
        windows=[]
        for i,v in enumerate(ys):
            u=(-96.118-v)*side
            if i==2 and side<0:
                windows.append((u,1.945,G,3.562));continue
            if i==3 and side<0:continue
            windows.append((u,1.809,1.302,3.521))
            g=f.offset(u)
            round_opening(g,2.704,.904,.827,3.557,0,.149)
            grid(g,1.807,1.404,2.003,-.07,3,2,'sash','clearPane',.066,.047)
            barfan(g,.908,.821,2.702,-.042,3,'sash','clearPane')
            dressed(g,.096,2.692,.904,.845,.123,.222,'cuGlaze','cuGold',23)
            curve(g,.119,2.698,.954,.889,.028,.09,'cuWarm',22)
            curve(g,.069,2.698,1.039,.968,.026,.153,'cuHoney',22)
            g.b(0,.021,1.307,1.976,.377,.089,'oakLight','Internal cill')
            for s in (-1,1):
                for j in range(12):
                    col='cuGold' if j%2 else 'cuGlaze'
                    g.b(s*.966,.028,1.394+.114*j,.114,.188,.112,col,'Brick fillet',.0014)
            if i==3:radiator(g,0,1.619,G)
        panel(f,8.767,G,3.912,windows,.148,-.071,'wallIvory')
        for z,h in ((G+.067,.135),(1.273,.024),(1.302,.034)):
            if side>0:f.b(0,.023,z,8.308,.065,h,'oakMid','Dado')
            else:
                for y0,y1 in [(-96.722,-91.98),(-100.43,-98.713)]:f.b((y0+y1)*.5+96.118,.023,z,y1-y0,.064,h,'oakMid','Dado')
    # Counter and seats on the south side. A separate clear route by the door.
    f=Face(2.805,-95.506,-H)
    f.b(0,0,G+.781,6.897,.584,.064,'wallIvory','Writing shelf',.009)
    for i in range(8):
        u=(i-3.5)*.843
        if i%3==0:f.b(u,-.03,G+.381,.039,.469,.732,'oakLight','Gable')
        instance('Hub • study chair',f.p(u,.599,G),-H)
        if i in (1,5):
            g=f.offset(u)
            g.b(0,0,G+.822,.338,.236,.012,'cuForest','Notebook')
            g.b(0,0,G+.832,.302,.216,.008,'cuSnow','Pages')
            g.rod((-.089,.051,G+.844),(.066,.062,G+.844),.006,'cuQuarry')
    for i in (-1,1):
        plaque(f,i*1.147,-.11,2.238,.462,.722,'UCL',.068,'cuBrown','cuGold','Cruciform')
    f=Face(-3.104,-93.535,H)
    for i,m in enumerate(('cuLime','cuQuarry','cuOchre')):
        u=(i-1)*.381
        f.b(u,0,G+.366,.374,.411,.734,'cuMist','Recycling bin',.019)
        f.b(u,0,G+.774,.376,.419,.089,m,'Recycling top',.022)
        f.b(u,0,G+.815,.206,.172,.024,'cuInk','Aperture')
        f.b(u,.213,G+.578,.323,.021,.207,m,'Recycling symbol')
        tone(f,('Mixed','Waste','Food')[i],u,.234,G+.58,.049,'cuSnow')
    paneltext(f,-1.173,-.183,2.122,.473,.498,['Cruciform Hub','Rooms B1–B15','Cluster B1','Cruciform Café'])
    for i in range(4):
        v=-92.075-i*2.251
        box('Cross beam',(-.173,v,3.599),(6.379,.219,.493),'wallIvory')
        for s in (-1,1):
            x=-.176+s*1.345
            cyl('Pendant stem',(x,v-.627,3.735),.069,.228,'cuMarl',12)
            sphere('Milk glass',(x,v-.627,3.54),(.194,.194,.165),'opalWarm',15,8)
            area('Milk glass',(x,v-.627,3.345),62,2.067,2.121)
    f=Face(-.171,-96.451,pi)
    tone(f,'Cruciform Hub',1.392,.019,3.571,.227,'cuScarlet')
    f.poly([(2.25,3.52),(2.54,3.52),(2.54,3.465),(2.691,3.573),(2.54,3.703),(2.54,3.619),(2.25,3.619)],.021,.041,'cuScarlet','Arrow')
    plaque(f,0,-2.259,3.521,1.963,.188,'<  Lift       Main Lifts & Stairs',.092,'cuWarm','cuQuarry')


def enamel(f,w,z,rows=28,t=.092):
    """Subway bonds on the spare wall lengths with inset contrasting bands."""
    n=max(2,round(w/.224));rng=Random(405+n)
    f.b(0,t-.045,z+.057*rows,w,.054,.114*rows,'cuSeam','Grouted wall')
    for j in range(rows):
        h=z+j*.114+.056
        for i in range(n+j%2):
            a=max(i-.5*(j%2),0)*w/n;b=min(i+1-.5*(j%2),n)*w/n
            m=('cuBrown' if rng.random()<.84 else 'cuSilt')if j<9 else 'cuGold' if j in (9,11,23,25)else('cuGlaze' if rng.random()<.94 else 'cuWarm')
            f.b((a+b-w)*.5,t-.012+rng.random()*.002,h,b-a-.004,.025,.111,m,'Glazed brick',.0017)

def grating(f,w,z):
    f.b(0,.084,z+.492,w,.052,.984,'cuQuarry','Grille')
    f.b(0,.13,z+.988,w,.163,.074,'oakMid','Oak cap',.008)
    n=round(w/.112)
    for i in range(n):
        x=w*((i+.5)/n-.5)
        f.b(x,.12,z+.5,.019,.032,.964,'ironInk','Spindle')
        for j in (.422,.639):
            ring(f,x,.143,z+j,.047,.007,'cuBlack',9)
            boss(f,x,.149,z+j,.013,.038,'cuSilt')

def lifted():
    group(D+'08 • The glazed-brick corridor')
    f=Face(-.837,-100.338,pi)
    step(f,G,M,2.766,.319,8,'cuGreige','cuSilver')
    for s in (-1,1):
        x=-.837+s*1.386
        a=(x,-100.327);b=(x,-102.892)
        balustrade(a,b,G+.156,M,.898,'cuBlack',.015,.009,.164)
        beam('Oak handrail',(*a,G+1.049),(*b,M+.912),.044,'oakMid',10)
        for y,z in [(-100.327,G+.156),(-102.892,M)]:
            cyl('Newel',(x,y,z+.423),.042,.971,'cuBlack',10)
            sphere('Rail turn',(x,y,z+.928),.051,'oakCoffee',12,6)
        for j in range(8):
            v=G+(j+1)*(M-G)/8
            box('Skirt',(x,-100.497-.319*j,(G+v+.19)/2),(.174,.322,v+.19-G),'wallIvory')
            box('Margin',(x,-100.498-.319*j,v+.132),(.187,.352,.062),'cuGlaze')
    # Elevator in the alcove; its doors are fixed to the landing.
    f=Face(1.743,-102.352,pi)
    f.l(0,-.277,G,5.27,2.255,.555,'wallIvory','Lift lobby')
    for j in (-1,1):f.b(j*.31,.021,G+1.085,.615,.065,2.164,'cuSilver','Door')
    relief(f,0,.052,G+1.116,1.422,2.34,'cuGreige',.079,.205)
    f.b(.823,.028,G+1.125,.144,.065,.323,'cuSilver','Indicator')
    boss(f,.821,.081,G+1.171,.032,.024,'cuBlue')
    boss(f,.821,.081,G+1.092,.032,.024,'cuQuarry')
    tone(f,'Lift',0,.051,G+2.548,.138,'cuQuarry')
    block('Window shoulder',-3.489,-2.217,-103.024,-102.712,G,5.228,'wallIvory')
    block('Transom cheek',-3.483,-3.343,-102.984,-100.151,3.238,5.226,'wallIvory')
    block('Lift side',.569,.716,-103.064,-100.51,G,5.292,'wallIvory')
    block('Upper wall',-3.381,-2.287,-103.112,-102.856,G,5.253,'wallIvory')
    # At the turn the surface changes to diagonal buff tile with an inset
    # three-colour mosaic. The landing is one continuous walkable slab.
    block('Main gallery',-4.997,4.268,-113.952,-102.879,M-.211,M,'cuWarm')
    block('Ceiling',-4.994,4.294,-113.956,-99.993,5.229,5.357,'wallIvory')
    block('Transom',-3.541,3.196,-100.376,-100.137,3.848,5.312,'wallIvory')
    block('Gallery edge',-4.977,-2.331,-103.091,-102.884,M,5.295,'wallIvory')
    block('Gallery edge',.581,4.316,-103.093,-102.885,M,5.294,'wallIvory')
    block('North wall',-5.009,-4.794,-113.902,-103.046,M,5.232,'wallIvory')
    block('South wall',4.001,4.306,-113.929,-103.047,M,5.236,'wallIvory')
    block('Rear wall',-4.931,4.213,-113.902,-113.731,M,5.253,'wallIvory')
    f=Face(-.837,-103.014,pi)
    for s in (-1,1):
        enamel(f.offset(1.968*s),1.145,M)
        for j in range(20):
            f.b(s*1.363,.091,M+.056+.114*j,.164,.202,.111,'cuBrown' if j<9 else('cuGold' if j%2 else'cuGlaze'),'Brick bullnose',.005)
    round_opening(f,M+2.226,1.304,.919,5.254,.092,.376,'cuGlaze')
    dressed(f,.171,M+2.23,1.284,.895,.169,.528,'cuGlaze','cuGold',23)
    curve(f,.212,M+2.23,1.293,.905,.04,.557,'cuWarm',22)
    # Gallery branches north at y=-108.4, terminating at signed closed doors.
    f=Face(-.854,-106.48,pi)
    for i in (-1,1):
        x=i*1.497-.854
        b=Face(x,-105.823,-i*H)
        b.b(0,-.084,(M+5.228)/2,5.432,.161,5.228-M,'wallIvory','Gallery cheek')
        for j in (-1,1):enamel(b.offset(j*1.735),1.957,M,30)
        q=b
        enamel(q,1.527,M,27,-.011)
        for j in range(15):
            for v in (-1,1):q.b(v*.649,.096,M+.055+j*.114,.122,.177,.111,'cuBrown' if j<9 else ('cuGold' if j%2 else'cuGlaze'),'Niche tile',.003)
        dressed(q,.204,M+1.646,.589,.565,.163,.235,'cuGlaze','cuGold',15)
        curve(q,.241,M+1.649,.58,.553,.048,.206,'cuGlaze')
        grating(q,1.143,M)
        if i<0:
            paneltext(q,-1.81,.152,M+1.541,.91,.207,['<   Cruciform Hub'])
        else:
            plaque(q,1.705,.153,M+1.577,.583,.407,'UCL',.104,'brass','cuBlack','UNIVERSITY COLLEGE')
        block('Turn',min(x,i*4.12),max(x,i*4.12),-108.633,-108.464,M,5.249,'wallIvory')
    f=Face(-.846,-108.525,pi)
    for j in (-1,1):enamel(f.offset(2.311*j,-.102,pi),1.763,M)
    f=Face(-.846,-110.584,pi)
    f.b(0,-.101,3.491,4.612,.211,3.488,'wallIvory','Half-landing')
    for j in (-1,1):enamel(f.offset(j*1.824),.963,M)
    paneltext(f,0,.071,M+2.198,1.202,.44,['<  Wet Laboratory 1','Wet Laboratory 2  >','Main stairs  >'])
    grating(f,2.499,M)
    # Decorative eye in the rear stair screen.
    boss(f,0,.032,M+1.558,.432,.061,'cuDove',24)
    for n in range(8):
        a=n*pi/4
        f.rod((.011*cos(a),.071,M+1.558+.011*sin(a)),(.411*cos(a),.071,M+1.558+.411*sin(a)),.013,'cuSeam',6)
    for r in (.211,.382,.422):ring(f,0,.074,M+1.558,r,.014,'cuSeam',23)
    for side,x in ((-1,-4.748),(1,3.963)):
        f=Face(x,-109.601,-side*H)
        paneldoor(f,M,1.462,2.168,False,True)
        ucl(f,0,.043,M+2.525,1.509,'Wet Laboratory '+('1' if side>0 else '2'),.29)
        for i in (-1,1):
            walllight(f,i*1.282,.019,M+1.928)
        radiator(f,2.614,1.403,M)
        block('Laboratory',x-1.221,x+1.251,-111.774,-111.62,M,5.253,'wallIvory')
    for x,y,z in [(-1,-101.738,5.076),(-.79,-104.884,5.111),(-.74,-107.428,5.124),(-3.321,-109.833,5.128),(2.801,-109.847,5.123),(-.461,-109.672,5.116)]:
        spot(Face(x,y),0,0,z,2.096,2.359,79,.165)
    # Diagonal grout and square three-colour tesserae around both edges
    for i in range(35):
        for j in range(-8,9):
            x=-.847+.368*j;y=-103.272-.368*i
            if i>29 or (i<15 and abs(j)>3):continue
            if i>21:continue
            for k in (-1,1):beam('Joint',(x,y,M+.001),(x+.368*k,y-.368,M+.001),.00185,'cuSeam',4)
    for s in (-1,1):
        for j in range(103):
            for l in range(3):
                x=-.852+s*(1.127+l*.042)
                box('Tessera',(x,-103.223-.051*j,M+.003),(.041,.05,.006),('cuForest','cuBrown','cuSilver')[(l+j)%3])
    route('Cruciform • eight steps to the tiled gallery',[at(x,y,z) for x,y,z in ((-.19,-87.2,G),(-.19,-91.934,G),(-.728,-96.107,G),(-.834,-100.276,G),(-.839,-102.831,M),(-.85,-107.643,M),(-.859,-109.231,M),(.394,-109.538,M),(3.207,-109.545,M))])

def build():
    welcome();mosaic();lifted()
    for i,title,p,q,l in [
        (856,'Cruciform • reception',(-.784,-87.593,2.063),(1.48,-86.273,1.973),23),
        (857,'Cruciform • red and yellow',(.04,-89.018,2.034),(-2.814,-87.101,1.402),24),
        (858,'Cruciform • black and white',(-.186,-92.661,2.063),(-.413,-99.361,1.901),23),
        (859,'Cruciform • changing levels',(-.994,-97.769,2.113),(-.507,-102.922,2.73),24),
        (860,'Cruciform • from the gallery',(-.756,-104.496,M+1.684),(-.531,-98.457,1.939),21),
        (861,'Cruciform • glazed brick',(-.835,-103.652,M+1.592),(-1.066,-108.553,M+1.428),19),
        (862,'Cruciform • corridor return',(2.574,-109.425,M+1.574),(-3.275,-109.591,M+1.545),22)]:
        camera(i,title,p,q,l)
