"""Darwin Walk, the publicly documented entrance, split stair and B40 lecture theatre.
Portal position comes from OSM entrance node 510786052. The interior route is inferred.
"""
from eng_lib import *
W=ZONE+'Darwin Walk / '
D=ZONE+'Darwin / '
B=ZONE+'Darwin B40 / '
X=169.184;Y=-53.517;Z=.984
LOW=Z-3.96
FRONT=144.408;CY=-58.894;BACK=164.295
TIER=.16;SEATS=15
BOTTOM=LOW-TIER*SEATS
RY=CY+3.084
S=-56.728;RUN=3.156;LAND=1.212
def paving():
    group(W+'Lane')
    # The original OSM line runs from x=169.448 to x=169.184 as it passes the DMS side wall.
    block('Lane',166.792,171.648,-46.864,-11.726,-.127,.011,'concreteFine')
    f=Face(169.218,-29.079,pi/2)
    for j in range(42):
        u=(j-20.5)*.829
        for k in range(6):
            f.b(u+.15*(k%2),.778*(k-2.5),.015,.824,.774,.011,'paving'+str((k+j)%5),'Flag')
    for s in (-1,1):
        f.b(0,s*2.209,.023,34.907,.155,.021,'iron','Drainage channel')
        for j in range(111):f.b(-17.158+.31*j,s*2.212,.037,.03,.153,.017,'brushedMetal','Bridge')
    # Rear yard without a new overground route through the adjacent library.
    block('Service yard',135.309,166.806,-52.415,-46.822,-.088,.018,'paving2')
    block('Entry court',166.763,171.624,-53.505,-46.774,-.119,.018,'paving3')
    block('Service yard',171.596,203.673,-49.937,-45.506,-.114,.012,'paving2')
    for y in (-17.226,-23.24,-29.228,-35.238,-41.226):
        q=Face(171.179,y,-pi/2)
        q.b(0,.068,2.216,5.992,.249,4.479,'engSlate','Sheet panel')
        for k in range(40):q.b(0,.241,.124+k*.106,5.914,.158,.043,'aluminiumPewter','Louvre')
        q.b(-2.935,.241,2.267,.093,.174,4.524,'lead','Divider')
        q.b(0,.343,3.598,1.021,.339,.173,'engSlate','Lamp')
        q.b(0,.437,3.504,.922,.174,.039,'opalGlow','Strip')
    for y in (-14.246,-33.653,-41.846):
        f=Face(170.963,y,-pi/2)
        f.b(0,.317,1.778,1.22,.133,.649,'engSlate','Darwin Walk')
        tone(f,'Darwin Building',0,.391,1.879,.126,'inkwhite')
        tone(f,'Main entrance    >',0,.391,1.686,.092,'inkwhite')
    # Low bridge on the western service side. The second-floor internal link is documented;
    # its width and exact coordinates within the façades are estimated.
    block('Link',158.86,163.217,-52.419,-46.703,7.531,10.295,'stockGold')
    for s in (-1,1):
        f=Face(161.03+s*2.186,-49.522,s*pi/2)
        for i in range(4):
            f.b((i-1.5)*1.264,.067,8.968,1.224,.189,1.471,'glass','Window')
            relief(f,(i-1.5)*1.264,.161,8.968,1.236,1.531,'sash')
    block('Roof',158.759,163.394,-52.412,-46.681,10.295,10.512,'lead')
    block('Base',135.48,166.123,-52.764,-52.416,-.091,1.223,'stockGold')
    block('Base',172.662,187.741,-50.182,-49.925,-.086,.867,'stockGold')
    # Secondary Malet Place service door. The main route uses the Darwin Walk door.
    f=Face(179.432,-49.918,pi)
    f.b(0,-.036,1.555,2.617,.612,3.156,'pale','Recess')
    f.b(0,.278,1.468,2.173,.074,2.918,'oakDark','Door')
    for i in range(4):
        for j in range(3):
            u=(i-1.5)*.508;z=.823+.632*j
            f.b(u,.336,z,.407,.041,.538,'darkglass','Panel')
            relief(f,u,.377,z,.445,.577,'oakMid',.039,.043)
    for s in (-1,1):barrel(f,.069*s,.366,1.224,.087,.722,'brass')
    f.b(-1.962,.256,1.606,1.012,.099,.403,'engSlate','Name board')
    tone(f,'DARWIN',-1.963,.312,1.605,.139,'inkwhite')
def entry():
    group(D+'Entrance court')
    # Six steps with projecting landing and ramps. Handrails omit accessibility guarantees.
    for i in range(6):
        h=.018+.161*(i+1);y=-49.653-.317*i
        box('Step',(X,y,h*.5),(3.49,.321,h),'step',bevel=.004)
        box('Contrast',(X,y+.123,h+.002),(3.492,.049,.004),'stoneDoll')
    block('Right return',164.687,167.486,Y-.104,-53.317,-.029,Z,'stoneDoll')
    block('Left return',171.323,173.217,-51.61,-49.681,-.052,4.959,'stockGold')
    block('Landing',167.423,172.139,Y-.041,-51.384,-.112,Z,'step')
    for s in (-1,0,1):
        x=X+s*1.723
        beam('Handrail',(x,-49.347,1.055),(x,-51.431,1.999),.027,'brushedMetal')
        beam('Return',(x,-51.431,1.999),(x,-51.769,1.999),.026,'brushedMetal')
        for a,b,z in [(-49.356,-49.356,1.05),(-51.329,-51.329,1.94)]:beam('Guard',(x,a,.148 if a>-50 else .931),(x,b,z),.023,'brushedMetal')
    # Ramp from the service court around the corner of the engineering block.
    x0=172.485;x1=187.71;v=[]
    for offset in (-.153,0.):
        for x,y,z in ((x0,-49.514,Z),(x1,-49.514,G),(x1,-48.174,G),(x0,-48.174,Z)):v.append((x,y,z+offset))
    mesh('Entrance ramp',v,geo.CUBE,'step')
    f=Face((x0+x1)/2,-48.175,pi)
    f.poly([(-(x1-x0)/2,0),((x1-x0)/2,0),((x1-x0)/2,Z-.043),(-(x1-x0)/2,G)],-.131,0,'stockSoot','Closed ramp side')
    block('Return',171.116,172.503,-51.741,-48.173,-.17,Z,'step')
    for y in (-49.516,-48.196):beam('Curb',(x0,y,Z+.028),(x1,y,G+.028),.041,'brushedMetal',6)
    f=Face(X,Y,pi)
    glazed(f,1.80,2.39,Z,True,'bronze')
    for a,b in ((-2.205,-.983),(.985,3.029)):
        f.l((a+b)/2,0,Z,4.976,b-a,.24,'stone','Return')
    f.l(0,0,Z+2.469,5.035,2.058,.224,'stone','Head')
    f.b(0,.174,Z+2.593,2.099,.103,.393,'engSlate','Header')
    tone(f,'Darwin Building',0,.239,Z+2.596,.145,'inkwhite')
    f.b(0,.529,3.956,4.765,1.578,.171,'lead','Entrance cover')
    for u in (-1.935,1.935):f.rod((u,.134,4.379),(u,1.143,3.949),.029,'steel')
    f.b(1.562,.186,2.534,.846,.062,1.446,'engSlate','Poster case')
    tone(f,'Darwin',1.566,.221,3.053,.151,'inkwhite')
    tone(f,'Building',1.566,.221,2.871,.135,'inkwhite')
    f.b(1.567,.226,2.631,.752,.019,.064,'engSunset','Red stripe')
    f.b(1.566,.228,2.229,.674,.024,.704,'white','Notice')
    for i in range(8):f.b(1.564,.241,2.484-.059*i,.427+.096*(i%3),.006,.019,'engSlate','Text line')
    f.b(-1.696,.129,2.88,.794,.036,1.625,'darkglass','Fanlight')
    relief(f,-1.696,.156,2.88,.876,1.734,'sash')
def reception():
    group(D+'Public foyer')
    tiles(164.724,176.227,S,-53.617,Z,'terrazzo',.568)
    block('Mat',168.108,170.329,-55.864,-53.531,Z-.047,Z+.009,'carpetWarm')
    block('Threshold',168.151,170.185,-53.791,-53.461,Z-.144,Z+.004,'step')
    block('Wall',164.618,164.894,-65.355,-53.401,Z,5.159,'plasterWhite')
    block('Wall',175.993,176.311,-65.299,-53.201,Z,5.039,'plasterWhite')
    block('Ceiling',164.636,176.28,-65.342,-53.502,4.958,5.189,'plasterWhite')
    block('Return',171.304,176.328,-53.652,-50.121,Z,5.141,'wallIvory')
    block('Return',164.59,166.313,-53.617,-52.441,Z,5.141,'wallIvory')
    # Visible reception shelf and visitor notices. This is a spatial study, without access systems.
    f=Face(167.072,-55.077,pi/2)
    f.b(0,0,Z+.339,2.315,.165,.706,'plasterWhite','Counter')
    f.b(0,.047,Z+.743,2.496,.409,.089,'oakDark','Lower counter')
    f.b(0,0,Z+2.987,2.315,.176,1.911,'plasterWhite','Head')
    for s in (-1,1):f.b(s*1.211,0,Z+1.941,.209,.176,3.931,'plasterWhite','Jamb')
    f.b(0,0,Z+1.395,2.196,.027,1.232,'clearPane','Screen')
    relief(f,0,.035,Z+1.397,2.211,1.274,'sash',.065,.107)
    f.b(.28,.038,Z+1.401,.053,.067,1.231,'sash','Mullion')
    f.b(0,.169,Z+2.331,2.068,.111,.416,'engSlate','Reception sign')
    tone(f,'Darwin Building       UCL',0,.232,Z+2.331,.137,'inkwhite')
    f.b(0,-1.946,Z+1.992,2.892,.121,4.103,'gWine','Reception wall')
    monitor(f.offset(-.477,-.666,pi),0,0,Z+.766,.451)
    for i in range(6):
        u=-.855+i*.203
        f.b(u,.151,Z+.915,.141,.099,.252,('gSky','gWine','engSlate')[i%3],'Leaflets',.007)
        f.b(u,.199,Z+.972,.106,.009,.026,'inkwhite','Heading')
    for s in (-1,1):
        f=Face(169.184+s*4.546,-55.161,-s*pi/2)
        for k in range(2):
            f.b((k-.5)*1.167,0,Z+1.57,.964,.075,1.332,'engSlate','Frame')
            f.b((k-.5)*1.167,.048,Z+1.57,.924,.031,1.267,'wallIvory','Paper')
    f=Face(171.957,-55.084,-pi/2)
    f.b(0,0,Z+1.783,2.729,.139,3.647,'wallIvory','Directory wall')
    for i,n in enumerate(('Darwin Building','B40   Lecture Theatre','Basement   >')):
        tone(f,n,0,.077,Z+2.17-.323*i,.192 if i==0 else .143,'engLake')
    for y in (-54.331,-55.926):
        for x in (165.885,168.508,170.131,172.466):sinklamp(x,y,4.956)
    for x in (165.739,169.468,173.614):area('Foyer',(x,-55.06,4.711),62,3.121,2.641)
def stair():
    group(D+'Imperial stairs')
    # Clear centre flight descends to basement. Upper return flights are seen from the foyer.
    for j in range(2):
        y=S-j*(RUN+LAND);z=Z-1.98*j
        for i in range(12):
            v=y-(i+.5)*RUN/12;r=z-.165*(i+1)
            box('Stair',(X,v,r-.12),(2.432,RUN/12+.003,.235),'terrazzo')
            box('Contrast',(X,v-.102,r+.002),(2.422,.037,.004),'lead')
        for s in (-1,1):
            x=X+s*1.214
            for k in range(5):
                box('Newel',(x,y-RUN*k/4,z+.37-.495*k),(.045,.059,1.035),'brushedMetal')
            for h,m,r in ((.196,'steel',.023),(.643,'steel',.019),(.947,'oakMid',.039)):
                beam('Handrail',(x,y,z+h-.087),(x,y-RUN,z-1.98+h-.087),r,m,8)
                if not j:beam('Return',(x,y-RUN,z-1.98+h-.087),(x,y-RUN-LAND,z-1.98+h-.087),r,m,8)
    block('Intermediate landing',X-1.212,X+1.212,S-RUN-LAND,S-RUN,Z-2.192,Z-1.98,'terrazzo')
    block('Basement floor',BACK,175.978,-65.064,-52.758,LOW-.168,LOW,'carpetWarm')
    for s in (-1,1):
        x=X+2.145*s
        for i in range(11):
            y=S-(i+.5)*.279;h=Z+.155*(i+1)
            box('Upper stair',(x,y,h-.117),(1.644,.281,.244),'oakLight')
            box('Tread',(x,y,h+.006),(1.638,.28,.019),'oakMid')
            cyl('Baluster',(x-.743*s,y,h+.5),.024,.978,'brass',7)
        beam('Rail',(x-.743*s,S,Z+1.069),(x-.743*s,S-3.063,Z+2.774),.042,'oakDark')
        v=X+3.021*s
        block('Stair wall',v-.097,v+.097,-62.631,S,LOW,4.956,'plasterWhite')
        f=Face(v,-59.006,-s*pi/2)
        for i in range(3):
            f.b((i-1)*1.521,.146,3.212,1.077,.126,.791,'oakMid','Frame')
            f.b((i-1)*1.521,.214,3.21,.969,.026,.689,'wallIvory','Paper')
            for j in range(9):
                u=(i-1)*1.521
                a=j*.72
                f.rod((u,.241,3.212),(u+.306*cos(a),.241,3.212+.216*sin(a)),.006,'teal',4)
    # Glazed end wall at the return. Upper storeys stop above the visible landing.
    block('Upper landing',166.127,172.191,-61.396,S-3.063,2.467,2.689,'oakLight')
    f=Face(X,-61.458,pi)
    f.b(0,0,3.746,6.268,.189,2.815,'wallIvory','Landing wall')
    f.b(0,.129,3.861,3.393,.046,1.863,'screenBlue','Light well')
    relief(f,0,.206,3.861,3.554,1.993,'oakDark',.092,.172)
    for i in range(5):f.b((i-2)*.561,.23,3.854,.062,.086,1.819,'oakMid','Glazing bar')
    f.b(0,.236,3.347,3.377,.119,.081,'oakMid','Glazing rail')
    for k in range(15):cyl('Baluster',(X+(k-7)*.171,S-3.115,3.173),.019,.945,'brass',7)
    box('Rail',(X,S-3.115,3.643),(2.478,.071,.084),'oakDark')
    area('Stair window',(X,-61.188,3.933),59,2.887,1.456,(X,-56.287,2.58),(.773,.886,1))
    # Basement lobby: teal accents and light timber panels per UCL accessibility guide.
    block('Landing apron',166.146,172.274,-61.661,-61.391,.936,2.596,'wallIvory')
    f=Face(X,-61.381,pi)
    f.b(0,.054,1.594,3.886,.091,.723,'engLake','Directional band')
    tone(f,'B40      Darwin Lecture Theatre       >',0,.107,1.606,.183,'white')
    area('Stair glow',(X,-61.093,2.209),19,1.236,.446,(X,-61.391,1.572),(.956,.969,1))
    block('Basement ceiling',BACK,166.174,-65.04,-52.817,.558,.882,'plasterWhite')
    block('Vestibule ceiling',166.059,172.253,-65.04,-61.417,.875,1.081,'plasterWhite')
    block('Return soffit',166.24,172.169,-56.704,-52.875,.693,.861,'wallIvory')
    for x,X1 in ((BACK,175.977),):
        block('Basement rear wall',x,X1,-52.873,-52.722,LOW,.928,'wallIvory')
        block('Basement front wall',x,X1,-65.067,-64.957,LOW,1.094,'wallIvory')
    block('End wall',172.17,172.377,-64.983,-61.934,LOW,1.15,'engLake')
    block('Wall on basement landing',166.089,166.305,-62.74,-52.736,LOW,.763,'plasterWhite')
    for k in (165.21,169.113):
        box('Ceiling batten',(k,-63.574,.546),(1.416,.147,.117),'opalGlow')
        area('Lower lobby',(k,-63.474,.224),69,3.123,1.943)
    for k in (0,1,2):
        sinklamp(165.141,-54.117-3.243*k,.534)
        area('Theatre entrance',(165.052,-54.647-3.284*k,.353),39,1.172,2.512)
    area('Half landing',(X,-59.467,2.191),38,1.848,1.157)
def hall():
    group(B+'Timber acoustic shell')
    block('Teaching floor',FRONT,BACK,CY-6.091,CY+6.091,BOTTOM-.171,BOTTOM,'carpetOlive')
    block('Ceiling',FRONT,BACK,CY-6.121,CY+6.121,.601,.74,'plasterWhite')
    for side in (-1,1):
        y=CY+side*6.091
        f=Face((FRONT+BACK)/2,y,0 if side>0 else pi)
        f.b(0,0,-2.213,19.859,.111,6.629,'oakMid','Acoustic backing')
        for i in range(18):
            u=(i-8.5)*1.101
            for j in range(3):
                f.b(u,.066,-4.381+j*1.977,1.093,.038,1.965,'oakLight' if (i+j)%5 else 'engBirch','Acoustic panel')
            if i%3==1:
                f.b(u,.169,-.691,.434,.215,.173,'brushedMetal','Uplighter')
                f.b(u,.174,-.599,.391,.213,.024,'opalWarm','Lens')
                f.b(u,.174,-.776,.391,.213,.024,'opalWarm','Lens')
                area('Sconce',f.p(u,.289,-.537),7,.437,.271,f.p(u,.038,.575))
    f=Face(BACK,CY,-pi/2)
    for lo,hi in ((CY-6.139,RY-1.012),(RY+1.012,CY+6.138)):
        block('Rear wall',BACK-.046,BACK+.062,lo,hi,LOW-.108,.775,'oakLight')
    block('Rear partition',BACK-.044,BACK+.073,RY-1.015,RY+1.015,LOW+2.447,.778,'engLake')
    p=Face(BACK,RY,pi/2)
    glazed(p,1.781,2.41,LOW,True)
    p.b(0,.107,LOW+2.81,2.481,.196,.667,'engLake','Entrance lintel')
    for x in (-1.213,1.211):p.b(x,.079,LOW+1.365,.341,.183,3.342,'engLake','Reveal')
    tone(p,'Darwin Lecture Theatre',0,.218,LOW+2.816,.174,'brushedMetal')
    p.b(1.64,.129,LOW+1.535,.446,.079,.609,'engSlate','Room number')
    tone(p,'B40',1.64,.18,LOW+1.609,.143,'white')
    f.b(.102,.097,-.126,4.617,.199,1.166,'oakMid','Projection booth')
    f.b(.102,.228,-.21,4.244,.099,.649,'engRubber','Viewing glass')
    for j in (-1,1):f.b(.102+j*.786,.283,-.207,.037,.04,.653,'brushedMetal','Mullion')
    for side in (-1,1):
        f.b(side*4.896,.103,-1.264,1.084,.13,2.459,'oakMid','Door')
        f.b(side*4.896,.184,-1.12,.211,.061,1.571,'darkglass','Vision panel')
    for i in range(8):
        for j in range(6):sinklamp(FRONT+1.101+i*2.379,CY+(j-2.5)*1.907,.588,.104)
    for x in (146.827,152.931,159.075):
        for y in (CY-2.974,CY+2.974):
            area('B40 overhead',(x,y,.387),125,4.753,4.658,color=(1,.952,.872))
    for y in (CY-3.047,CY+3.047):
        area('B40 back row',(162.538,y,.407),76,2.619,4.658,color=(1,.955,.891))
def chair_library():
    for mat in ('fabricDenim','fabricPear','fabricRoyal','fabricSmoke','fabricTeal'):
        with kit('B40 '+mat):
            # Forward = local -Y. Folding seat, contoured exposed back, black arm frame.
            box('Seat',(0,0,.451),(.458,.394,.058),mat,bevel=.021)
            box('Lower shell',(0,.023,.412),(.427,.354,.041),'engRubber',bevel=.018)
            box('Seat back',(0,.198,.718),(.471,.062,.553),mat,(-.111,0,0),.024)
            box('Back plate',(0,.225,.629),(.441,.029,.367),'engSlate',(-.111,0,0),.011)
            for s in (-1,1):
                box('Arm',(s*.223,-.013,.591),(.026,.281,.026),'engRubber')
                box('Link',(s*.219,.125,.358),(.027,.046,.441),'engRubber')
            box('Standard',(0,.081,.218),(.054,.078,.404),'engRubber')
            box('Anchor',(0,.061,.028),(.164,.202,.038),'engRubber')
def curved_rows():
    group(B+'Staggered lecture seating')
    chair_library();rng=Random(1839)
    # Arc segments share a construction radius. Geometric seating and tablet tops
    # follow the radius; the two access aisles retain straight lines of travel.
    rad=22.4
    def bend(u):return sqrt(rad*rad-u*u)-rad
    def piece(f,name,l,r,d0,d1,z0,z1,m,n=10):
        p=[]
        for t,row in ((d0,range(n+1)),(d1,range(n,-1,-1))):
            for i in row:
                u=l+(r-l)*i/n
                p.append(f.p(u,t+bend(u),0)[:2])
        prism(name,p,z0,z1,m)
    for i in range(SEATS):
        t=3.879+i*.863;z=BOTTOM+TIER*(i+1)
        f=Face(FRONT+t,CY,pi/2)
        piece(f,'Tier',-6.061,6.061,0,.872,z-.321,z,'carpetOlive',32)
        for s in (-1,1):
            piece(f,'Aisle marking',s*3.093-.516,s*3.093+.516,.006,.05,z,z+.006,'brushedMetal',4)
            piece(f,'Riser',s*3.093-.516,s*3.093+.516,-.008,.008,z-.162,z,'carpetGrey',4)
        for n,u in ((5,-4.831),(10,0),(5,4.831)):
            pitch=.475 if n==5 else .505
            for j in range(n):
                x=u+pitch*(j-(n-1)*.5)
                m=rng.choices(('fabricDenim','fabricPear','fabricRoyal','fabricSmoke'),(43,14,24,19))[0]
                put('B40 '+m,*f.p(x,.588+bend(x),z),-pi/2-asin(x/rad))
            l=u-.5*n*pitch;r=u+.5*n*pitch
            piece(f,'Birch writing surface',l,r,.015,.348,z+.719,z+.762,'oakLight',n)
            piece(f,'Lip',l,r,.016,.044,z+.712,z+.768,'oakMid',n)
            piece(f,'Cable tray',l,r,.088,.158,z+.584,z+.708,'engSlate',n)
            if i==0:piece(f,'Front modesty',l,r,.039,.083,z+.053,z+.735,'oakMid',n)
            for j in range(4 if n==10 else 3):
                q=l+.033+j*(r-l-.066)/(3 if n==10 else 2)
                f.b(q,.163+bend(q),z+.374,.037,.115,.708,'engRubber','Desk standard')
                f.b(q,.139+bend(q),z+.052,.086,.289,.086,'engRubber','Foot')
    # Flat back cross aisle and extra space for accessible seating at either end.
    f=Face(FRONT+3.879+SEATS*.863,CY,pi/2)
    shape=[f.p(-6.038+i*12.076/30,bend(-6.038+i*12.076/30)-.004,0)[:2] for i in range(31)]
    shape+=[(BACK+.012,CY+6.036),(BACK+.012,CY-6.036)]
    prism('Back cross aisle',shape,LOW-.211,LOW,'carpetOlive')
    for q in (-4.819,4.819):
        f.b(q,.389,LOW+.751,1.689,.544,.031,'plasterWhite','Rear writing table',.006)
        for side in (-1,1):
            f.b(q+side*.722,.387,LOW+.38,.036,.041,.744,'brushedMetal','Leg')
            f.b(q+side*.722,.397,LOW+.046,.038,.541,.036,'brushedMetal','Foot')
        put('B40 fabricTeal',*f.p(q-.401,.926,LOW),-pi/2)
    # A pair of slim rails frame the open aisle rather than cutting across it.
    for q in (-2.463,2.471):
        f.b(q,.016,LOW+.461,.037,.054,.914,'aluminiumPewter','Post')
    f.b(0,.016,LOW+.901,4.931,.051,.031,'aluminiumPewter','Upper rail')
def teach():
    group(B+'Lecture platform')
    f=Face(FRONT,CY,pi/2)
    f.b(0,0,-2.315,12.207,.191,6.317,'oakMid','Wall')
    for i in range(12):f.b((i-5.5)*1.011,.115,-2.338,1.002,.096,6.077,'oakLight','Panelling')
    f.b(0,.216,-2.272,8.046,.123,4.589,'brushedMetal','Projection casing')
    f.b(0,.329,-2.104,7.968,.159,4.179,'plasterWhite','Screen')
    f.b(0,.325,-4.671,8.101,.143,.684,'oakMid','Skirting')
    f.b(0,.418,-4.264,8.11,.194,.149,'sash','Rail')
    for k in range(8):f.b(0,.201+k*.058,.318,8.241,.038,.284,'lead','Vent')
    for side in (-1,1):
        f.b(side*4.478,.204,-4.031,.911,.187,1.353,'engSlate','Panel')
        f.b(side*4.478,.391,-1.216,.724,.487,.933,'engRubber','Speaker',.026)
        for h in (-.176,.176):boss(f,side*4.478,.651,-1.216+h,.144,.041,'lead',16)
        for i in range(2):
            u=side*(2.159+i*1.403)
            f.b(u,1.424,BOTTOM+.777,1.339,.702,.043,'plasterWhite','Platform table')
            for t in (-1,1):
                f.b(u+t*.597,1.422,BOTTOM+.391,.033,.039,.761,'brushedMetal','Leg')
                f.b(u+t*.597,1.422,BOTTOM+.051,.039,.671,.037,'brushedMetal','Foot')
    for j in range(3):
        f.b((j-1)*.732,1.495,BOTTOM+.517,.775,.869,.981,'brushedMetal','Lectern')
        f.b((j-1)*.732,1.495,BOTTOM+1.034,.787,.923,.064,'plasterWhite','Counter')
    for s in (-1,1):
        cyl('Rounded end',f.p(s*1.083,1.491,BOTTOM+.511),.423,.983,'brushedMetal',19)
        cyl('Rolled lip',f.p(s*1.083,1.491,BOTTOM+1.036),.458,.074,'plasterWhite',19)
        cyl('Skirt',f.p(s*1.083,1.491,BOTTOM+.071),.399,.133,'engRubber',19)
    f.b(0,1.933,BOTTOM+.819,2.179,.069,.223,'engRubber','Lectern stripe')
    tone(f,'UCL',.802,1.981,BOTTOM+.824,.139,'inkwhite')
    monitor(f.offset(.337,1.52,pi),0,0,BOTTOM+1.078,.518)
    f.b(-.715,1.558,BOTTOM+1.152,.441,.304,.154,'engSlate','Control panel',.018)
    for k in range(5):f.b(-.864+k*.074,1.582,BOTTOM+1.235,.044,.139,.009,'screenBlue','Control')
    for z,y in ((BOTTOM+1.084,1.096),(BOTTOM+1.616,1.336)):
        f.rod((1.067,y,z),(1.066,y+.124,z+.268),.014,'engRubber')
    area('Lectern',(146.325,CY,-.187),97,3.849,2.144)
    area('Wide screen',(146.712,CY,-1.971),83,5.647,3.344,(144.621,CY,-2.403),(.812,.906,1.0))
def shots():
    camera(410,'Darwin Walk • entrance court',(169.138,-42.785,1.679),(169.367,-53.173,2.832),24)
    camera(411,'Darwin • the split stair',(169.331,-54.346,Z+1.544),(169.149,-60.526,1.625),20)
    camera(412,'Darwin B40 • lecture theatre entrance',(165.76,RY-.128,LOW+1.633),(164.302,RY+.006,LOW+1.898),13)
    camera(413,'Darwin B40 • auditorium',(161.274,RY-.087,LOW+1.586),(145.116,CY+.365,-3.751),22)
    camera(414,'Darwin B40 • from the platform',(146.141,CY-2.279,BOTTOM+1.738),(155.38,CY+1.014,-3.311),18)
    # Programme is one continuous public study. The lower theatre door stands open.
    z=Z+1.63;b=LOW+1.63
    p=[(169.463,-7.471,1.639),(169.406,-16.041,1.649),(169.188,-34.448,1.65),(168.759,-43.125,1.65),(168.417,-47.47,1.647),(168.414,-49.562,1.647),(168.422,-51.388,z),(168.637,-52.004,z),(X,-52.608,z),(X,-55.922,z)]
    for j in range(2):
        y=S-j*(RUN+LAND)
        p.extend([(X,y+.096,z-1.98*j),(X,y-RUN+.099,z-1.98*(j+1))])
    p.extend([(X,-64.487,b),(168.633,-64.615,b),(166.212,-64.612,b),(165.479,-64.274,b),(165.624,-63.52,b),(165.626,RY-1.252,b),(165.587,RY-.387,b),(164.573,RY,b),(163.271,RY,b),(161.912,RY,b)])
    route('Darwin Walk • Malet Place to B40',p)
    a=FRONT+3.879+SEATS*.863
    route('Darwin B40 • down the stepped aisle',[(162.953,RY,b),(a-.826,RY,b),(FRONT+3.783,RY,BOTTOM+1.63),(147.783,RY,BOTTOM+1.63),(147.05,CY+2.423,BOTTOM+1.63),(147.337,CY+.248,BOTTOM+1.63),(147.306,CY-2.555,BOTTOM+1.63)])
def build():
    paving();entry();reception();stair();hall();curved_rows();teach();shots()
