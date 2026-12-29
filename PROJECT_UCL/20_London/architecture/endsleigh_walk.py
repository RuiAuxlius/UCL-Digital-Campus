"""Gordon Street as a public thoroughfare in 2026. Oriented walk from 25 Gordon Street
and 22 Gordon Street to the theatre, Student Centre, Gordon House and Institute of Archaeology.
"""
from north_parts import *
from endsleigh_ingold import C,T,O
U=Frame(0,100.81,atan2(-5.603,134.71))
ORANGE='eApricot';I='eIron';WOOD='oakMid';S='nCast';V='nStone'
def vegetation():
    for k in range(3):
        rng=Random(3997+k)
        with g.prototype('Gordon • perennials '+str(k)):
            # Fine stems and leaflets. The high seed heads sit above a low mat of broad leaves.
            for j in range(42):
                a=j*2.399;r=rng.uniform(.094,.403);x=r*cos(a);y=r*sin(a)
                h=rng.uniform(.211,.557)
                z=h*(1-r)*1.18
                w=.042 if k==0 else .064
                dx,dy=w*sin(a),w*cos(a)
                vs=[(x*.53,y*.53,0),(x*.78+dx,y*.78-dy,z*.684),(x*.78-dx,y*.78+dy,z*.684),
                    (x*.84,y*.84,z*.722),(x,y,z)]
                g.mesh('Leaves',vs,[(0,2,3),(0,3,1),(1,3,4),(2,4,3)],'leaf'+str(1+rng.randrange(4)))
            for j in range(12 if k else 21):
                a=j*2.399+.361
                r=rng.uniform(.051,.346)
                x=r*cos(a);y=r*sin(a);z=rng.uniform(.326,.69)
                O.rod('Stalk',(x*.216,y*.214,.012),(x,y,z),.004,'leaf3',4)
                O.rod('Seed head',(x,y,z),(x*1.116,y*1.137,z+.133),.017,('nSand','nGarnet','nPlum')[k],5,.006)
    for k in range(2):
        rng=Random(985+k)
        with g.prototype('Gordon • leaf spray '+str(k)):
            for j in range(42):
                x=rng.uniform(-.331,.332);y=rng.uniform(-.363,.346);z=rng.uniform(-.264,.281)
                a=j*2.397;w=rng.uniform(.059,.126)
                dx=w*cos(a);dy=w*sin(a)
                vs=[(x-dx,y-dy,z-.066),(x+dy*.503,y-dx*.503,z),(x+dx,y+dy,z+.078),(x-dy*.48,y+dx*.48,z),(x,y,z+.044)]
                g.mesh('Leaves',vs,[(i,(i+1)%4,4)for i in range(4)],'leaf'+str(1+rng.randrange(4)))
    for k in range(2):
        rng=Random(9481+k)
        with g.prototype('Gordon • sapling '+str(k)):
            p=(0,0,0)
            for j in range(6):
                q=(.077*sin(j*2.497),.09*cos(j*1.114),.593*(j+1))
                O.rod('Trunk',p,q,.041-.0057*j,'bark',8,.037-.0058*j)
                if j:
                    for i in range(3):
                        a=2.396*(i+3*j);r=rng.uniform(.421,.919)
                        end=(q[0]+r*cos(a),q[1]+r*sin(a),q[2]+rng.uniform(.591,1.076))
                        O.rod('Lateral',p,end,.016,'bark',6,.007)
                        for side in(-1,1):
                            shoot=(end[0]-.191*side,end[1]+.243*side,end[2]+.333)
                            O.rod('Tip',end,shoot,.009,'bark',5,.003)
                            O.ins('Gordon • leaf spray '+str((j+i)%2),*shoot,r=rng.uniform(0,tau))
                p=q
            for i in(-1,1):O.col('Stake',.233*i,0,.583,.029,1.173,'teak',7)
            O.b('Tie',0,0,1.018,.531,.043,.056,I)
def street_kit():
    vegetation()
    with g.prototype('Gordon • round planter'):
        O.col('Container',0,0,.382,.701,.691,'nRock',32,.746)
        O.col('Compost',0,0,.731,.743,.027,'nEbon',32)
        for j in range(20):
            a=tau*j/20
            O.b('Rolled steel',.753*sin(a),.753*cos(a),.398,.224,.057,.757,ORANGE,.006,-a)
        for j in range(8):
            a=j*.7854
            O.ins('Gordon • perennials '+str(j%3),.447*sin(a),.447*cos(a),.731,r=a,s=.673)
    with g.prototype('Gordon • orange table'):
        O.col('Foot',0,0,.018,.157,.036,ORANGE,18)
        O.col('Stem',0,0,.389,.049,.718,ORANGE,12)
        O.col('Apron',0,0,.743,.531,.073,ORANGE,32)
        O.col('Birch worktop',0,0,.786,.509,.021,'oakLight',32)
        for j in range(4):
            a=T*j
            O.col('Resin plug',.092*sin(a),.092*cos(a),.04,.018,.016,'nRock',7)
        for j in range(5):
            y=.161*(j-2)
            O.b('Seam',0,y,.798,2*(.498*.498-y*y)**.5,.005,.004,'nSand')
    with g.prototype('Gordon • orange chair'):
        for s in (-1,1):
            O.path('Powder-coated frame',[(s*.268,.256,.042),(s*.268,.183,.398),(s*.268,-.166,.428),(s*.268,-.226,.385),(s*.268,-.324,.043),(s*.268,-.273,.023),(s*.268,.221,.023),(s*.268,.256,.042)],.016,ORANGE,7)
            O.path('Upright',[(s*.248,.072,.386),(s*.248,.181,.471),(s*.248,.312,.881)],.016,ORANGE,7)
            O.path('Armrest',[(s*.273,-.092,.432),(s*.273,-.128,.602),(s*.273,-.096,.639),(s*.273,.198,.636)],.015,ORANGE,7)
            O.b('Arm pad',s*.274,.031,.646,.058,.303,.026,'oakLight',.006)
        for j in(-1,0,1):
            O.b('Seat slat',0,-.017+.129*j,.441,.504,.117,.031,'oakLight',.004)
            O.b('Back slat',0,.252+.024*j,.758+.084*j,.493,.034,.073,'oakLight',.005)
        O.b('Rear tie',0,.192,.412,.566,.035,.043,ORANGE)
    with g.prototype('Gordon • low pod'):
        O.b('Seat base',0,0,.337,1.178,.864,.628,'nRock',.021)
        for i in range(6):O.b('Slat',0,(i-2.5)*.148,.641,1.206,.143,.048,'oakMid',.009)
        for s in (-1,1):
            for j in range(5):O.b('Fascia',0,.44*s,.106+.11*j,1.23,.052,.101,'oakMid',.005)
    with g.prototype('Gordon • trough'):
        O.b('Container',0,0,.263,2.143,.776,.466,ORANGE,.044)
        O.b('Compost',0,0,.499,2.056,.681,.031,'nEbon')
        for s in (-1,1):
            for j in range(21):
                x=-.946+j*.094;z=.102+.072*((j*7)%5)
                O.rod('Reveal',(x,s*.389,z),(x,s*.403,z),.018+.012*((j*3)%4),'nFossil',7)
        for k in range(5):O.ins('Gordon • perennials '+str(k%3),-.851+k*.424,.063*sin(k),.493,r=k*2.187,s=.911)
    with g.prototype('Gordon • hoop'):
        O.path('Sheffield stand',[(-.431,0,0),(-.431,0,.746),(-.341,0,.828),(.331,0,.828),(.431,0,.741),(.431,0,0)],.026,'brushedMetal',9)
        for x in(-.428,.428):O.col('Foot',x,0,.033,.056,.061,I,8)
    with g.prototype('Gordon • bicycle'):
        for s in (-1,1):
            pts=[(.558*s+.328*cos(i*tau/28),0,.344+.328*sin(i*tau/28))for i in range(29)]
            O.path('Rubber tyre',pts,.021,'nIron',6)
            for i in range(0,28,2):O.rod('Spoke',(.558*s,0,.344),pts[i],.004,'eChrome',4)
        for a,b in (((-.561,0,.344),(-.176,0,.789)),((-.56,0,.344),(.041,0,.291)),((-.176,0,.789),(.043,0,.296)),
                    ((-.149,0,.747),(.357,0,.728)),((.357,0,.728),(.042,0,.306)),((.558,0,.344),(.328,0,.784))):
            O.rod('Frame',a,b,.018,'eCoral',7)
        O.b('Seat',-.217,0,.885,.184,.136,.071,'nIron',.017)
        O.path('Seat post',[(-.174,0,.789),(-.212,0,.876)],.016,'eChrome')
        O.path('Handlebar',[(.367,0,.687),(.287,0,.942),(.354,0,.987)],.019,'eChrome')
        O.rod('Grip',(.333,-.266,.979),(.333,.266,.979),.018,'nGlaze')
        O.rod('Chain wheel',(.042,-.05,.299),(.042,.047,.298),.096,'nRock',10)
        for s in(-1,1):
            O.rod('Crank',(.042,s*.062,.299),(.108*s,s*.073,.299+.091*s),.012,'eChrome')
            O.b('Pedal',.108*s,.112*s,.299+.091*s,.071,.081,.024,'nIron')
def canopy(x,X,y,z,cycles):
    w=X-x
    f=C.at(.5*(x+X),y)
    # CLT roof beams with diagonal timber struts. Front supports are clear of the ramp.
    f.b('Soffit',0,1.829,z,w,3.711,.112,'nDesk')
    f.b('Sedum mat',0,1.821,z+.129,w-.087,3.59,.147,'nRock')
    for a in (0,3.653):f.b('Copper edge',0,a,z+.091,w+.126,.104,.272,'nSand',.006)
    for s in (-1,1):f.b('Rim',s*w*.5,1.838,z+.081,.109,3.744,.263,'nSand',.006)
    n=max(2,round(w/4.49))
    for i in range(n+1):
        x=(w-.912)*(i/n-.5)
        f.col('Steel post',x,.349,z*.5,.072,z-.02,'nCast',10)
        f.col('Foot',x,.349,.215,.11,.286,'nRock',10)
        f.b('Timber beam',x,1.851,z-.146,.142,3.659,.213,'oakLight')
        for s in(-1,1):
            if i==0 and s<0 or i==n and s>0:continue
            f.rod('Diagonal',(x,.276,z-.656),(x+s*1.861,2.762,z-.188),.084,'nDesk',5)
        f.b('Spot',x,2.102,z-.279,.113,.796,.045,'opalWarm')
    for j in range(n*3):f.b('Joist',(w-.266)*((j+.5)/(n*3)-.5),1.792,z-.116,.083,3.611,.168,'oakLight')
    for j in range(n*5):f.ins('Gordon • perennials '+str((j*2)%3),(w-.399)*((j+.5)/(n*5)-.5),.264,z+.189,r=.117*j,s=.31)
    for j in range(cycles):
        u=(w-2.162)*((j+.5)/cycles-.5)
        f.ins('Gordon • hoop',u,2.371,.078,T)
        if j%3!=2:f.ins('Gordon • bicycle',u+.137,2.341,.073,T+.043*(j%3))
def paving():
    g.group('50 Gordon Street / 01 Common surface')
    f=U
    f.slab('Urban sub-base',-88.553,69.901,-5.264,5.321,-.126,.023,'nStone')
    # Alternating yellow and dark geometric crossings, then a stretch of unpainted carriageway.
    for a,b,z,pattern in ((-89.227,-53.414,.033,False),(-53.414,-34.103,.034,True),(-34.103,-7.63,.033,False),
                           (-7.63,4.233,.037,True),(4.233,17.296,.034,False),(17.296,47.874,.033,True),(47.874,68.767,.035,False)):
        f.slab('Wearing course',a,b,-4.593,4.583,-.086,z,'asphalt')
        if pattern:
            n=max(1,round((b-a)/3.872))
            for j in range(n):
                x=a+(b-a)*(j+.5)/n;w=(b-a)/n
                if a>5:f.b('Striped crossing',x,0,z+.004,w-.031,9.172,.007,'eMark'if j%2 else 'asphalt')
                else:
                    s=1 if j%2 else -1
                    f.b('Checker',x,2.279*s,z+.004,w-.023,4.564,.007,'eMark')
                    f.b('Interruption',x-.342,-2.109*s,z+.005,w*.311,4.968,.009,'asphalt')
    mats=['paving5','paving2','paving4','paving5','paving3','paving5']
    for x,X,y,Y in ((-87.481,-57.972,-8.736,-4.595),(-57.97,-22.314,-8.337,-4.592),
                    (-22.304,5.995,-7.361,-4.591),(5.997,16.102,-5.327,-4.598),
                    (16.106,53.592,-6.207,-4.591),(53.595,68.726,-7.338,-4.596),
                    (-56.271,27.556,4.582,10.468),(27.565,52.84,4.581,6.112),(52.846,67.624,4.583,8.763)):
        tile(f,'London flagstone',x,X,y,Y,.061,1.031,.693,mats,.006,.041)
    for i in range(173):
        x=-87.95+.904*i
        for y in(-4.617,4.627):
            f.b('Kerb',x,y,.027,.899,.191,.078,'nThreshold',.003)
            if i%7==0:
                f.b('Gully',x,y*.931,.044,.394,.321,.033,'nIron',.005)
                for k in range(6):f.b('Slot',x+(k-2.5)*.056,y*.931,.063,.025,.266,.019,'lead')
    # The northernmost little stretch of road remains vehicular.
    for i in range(5):f.b('Street line',-85.347+6.791*i,0,.039,2.913,.096,.009,'nBone')
    for y in(-4.174,4.161):f.b('Edge',-71.982,y,.038,32.342,.083,.009,'ochre')
    for x,y in ((-70.724,1.133),(-49.667,-3.828),(-19.091,3.883),(1.418,-2.982),(14.135,4.133),(49.363,1.2)):
        f.col('Manhole',x,y,.044,.331,.029,'nIron',16)
        f.col('Lid',x,y,.063,.294,.01,'lead',16)
        for j in range(5):f.b('Grip',x+.081*(j-2),y,.07,.019,.396,.013,'nRock')
def planters():
    g.group('50 Gordon Street / 02 Planted wedges and bench seats')
    # Tapered timber-edged dune planters, clear of the middle crossing.
    for j,(x,y,w,r)in enumerate(((-39.732,-2.82,8.711,.081),(-27.477,2.683,6.719,-.017),(-13.157,-2.94,7.748,.114),
                                (1.997,3.044,6.176,-.07),(13.861,2.861,5.627,.082),(27.799,2.764,6.171,-.097),(46.711,2.836,5.648,-.09))):
        f=U.at(x,y,r)
        pts=[(-w/2,-.344),(-w*.36,-.914),(w*.307,-.948),(w/2,-.489),(w/2-.067,.473),(w*.343,.881),(-w*.34,.868),(-w/2,.362)]
        f.poly('Retaining edge',pts,.049,.493,'nRock')
        f.poly('Topsoil',[(u*.978,v*.918)for u,v in pts],.483,.549,'nFossil')
        for a,b in zip(pts,pts[1:]+pts[0:1]):
            q,d=edge(f,a,b)
            q.b('Beam',0,0,.508,d+.028,.146,.093,'oakMid',.005)
            for k in range(4):q.b('Board',0,-.016,.129+.094*k,d-.008,.079,.083,'teak',.004)
        for k in range(15):
            u=(w-.874)*(k/14-.5)
            for s in(-1,1):
                f.ins('Gordon • perennials '+str((k+1+j)%3),u,.348*(1-k%2*.29)*s,.532,r=k*2.39,s=.655+.111*(k%4))
        for k in range(8):
            u=(k-3.5)*w*.067
            f.b('Bench',u,-1.072,.496,w*.066,.431,.061,'oakLight',.007)
        if j not in (0,4):f.ins('Gordon • sapling '+str(j%2),-.214*w,0,.53,r=j*.636,s=.81)
    g.group('50 Gordon Street / 03 Orange tables')
    for i,(x,y,t)in enumerate(((20.267,2.39,.218),(23.861,2.613,.672),(32.366,2.339,-.334),(42.881,2.277,.619),
                                 (52.613,2.491,.699),(55.958,1.112,.299),(-5.451,3.272,.681))):
        f=U.at(x,y,t)
        f.ins('Gordon • orange table',0,0,.042)
        for j in range(3):
            v=tau*j/3+.109*i
            f.ins('Gordon • orange chair',.898*sin(v),.896*cos(v),.045,r=-v)
    for i,(x,y)in enumerate(((18.296,2.874),(21.797,3.699),(33.932,3.086),(49.984,2.87),(58.122,3.007),(-20.874,2.782))):
        U.ins('Gordon • round planter',x,y,.053)
        U.ins('Gordon • sapling '+str(i%2),x,y,.768,r=2.18*i,s=.853+.036*(i%3))
    for x,y in ((19.673,.471),(25.202,.648),(32.003,.449),(51.467,.21),(55.743,3.497)):
        U.ins('Gordon • trough',x,y,.041,r=.112)
    for x,y in ((23.623,4.303),(31.783,4.383),(53.346,4.018)):U.ins('Gordon • low pod',x,y,.046)

def stall(x,y,blue):
    # Removable market shelter as in UCL's September opening photographs.
    f=U.at(x,y,pi)
    m='nPetrol' if blue else 'nIron'
    for i in (-1,1):
        for j in (-1,1):
            f.b('Pier',i*1.527,j*1.421,1.252,.054,.054,2.414,'eChrome')
            f.b('Weight',i*1.527,j*1.421,.158,.269,.244,.217,'nIron',.011)
        f.b('Valance',i*1.603,0,2.299,.031,3.014,.262,m)
        f.b('Valance',0,i*1.493,2.299,3.234,.037,.262,m)
    p=[f.p(x,y,2.425)for x,y in ((-1.628,-1.513),(1.628,-1.513),(1.628,1.513),(-1.628,1.513))]
    g.mesh('Taut fabric',p+[f.p(0,0,3.162)],[(i,(i+1)%4,4)for i in range(4)],m)
    for i in range(4):f.rod('Truss',((1 if i%3 else -1)*1.528,(1 if i>1 else -1)*1.417,2.356),(0,0,3.118),.022,'eChrome',6)
    f.b('Counter',0,-.952,.588,2.714,.633,1.089,m,.019)
    f.b('Counter',0,-.952,1.149,2.762,.654,.061,'oakMid',.003)
    f.b('Shelves',.841,.978,.443,1.192,.431,.72,'oakMid')
    if blue:
        for j in range(6):
            f.b('Jacket',-.945+.366*j,-1.042,1.249,.29,.346,.152,('ePearl','eApple','nPetrol','eLime')[j%4],.01)
            f.b('Leaflet',-.945+.366*j,-1.054,1.333,.277,.337,.016,'ePearl')
        f.txt('UCL   |   Information',0,-1.272,.672,.181)
    else:
        for j in (-1,1):
            f.col('Urn',.763+j*.219,-.871,1.471,.163,.591,'eChrome',17)
            f.col('Cap',.763+j*.219,-.871,1.792,.173,.057,'nRock',17)
            f.b('Tap',.763+j*.219,-1.063,1.283,.064,.112,.075,'nIron')
        for j in range(4):
            f.col('Cups',-.153-.178*j,-1.026,1.283,.047,.213,'nWash',11,.058)
            for i in range(11):f.col('Rim',-.153-.178*j,-1.026,1.289+.009*i,.061,.005,'ePearl',11)
        f.b('Sign',-1.033,-.894,1.443,.394,.043,.534,'nRock',.007)
        f.txt('Coffee',-1.033,-.92,1.557,.084)
        f.txt('Tea',-1.033,-.92,1.39,.081)
        f.txt('ESPRESSO   /   TEA',0,-1.273,.688,.118)
    for s in(-1,1):
        f.ins('Gordon • low pod',s*1.03,.21,.061,r=T,s=.61)

def details():
    g.group('50 Gordon Street / 04 Timber canopies')
    canopy(-39.426,-25.671,-9.78,3.224,12)
    canopy(-19.613,-3.229,-9.721,3.626,0)
    g.group('50 Gordon Street / 05 Temporary stalls')
    stall(-2.318,-2.643,False)
    stall(6.879,-2.688,True)
    g.group('50 Gordon Street / 06 Fittings and flags')
    for x,y in ((-54.87,4.198),(-23.163,4.118),(-5.616,-4.032),(17.188,4.138),(53.272,-4.189)):
        f=U.at(x,y,T if y>0 else -T)
        f.col('Standard',0,0,3.142,.079,6.218,'nIron',12,.045)
        f.col('Boot',0,0,.492,.131,.887,'eIron',12,.087)
        f.col('Collar',0,0,.869,.127,.134,'nRock',12)
        f.b('Upper crossbar',-.471,0,5.941,1.108,.067,.068,'eChrome')
        f.b('Lower crossbar',-.471,0,3.537,1.108,.063,.057,'eChrome')
        f.b('Cloth',-.537,0,4.737,.831,.027,2.381,'ucl')
        for a in (0,pi):
            h=f.at(-.536,0,a)
            h.txt('UCL',0,-.017,5.576,.289)
            h.txt('200',0,-.017,5.249,.343)
            h.txt('1826',0,-.017,4.051,.136)
            h.txt('2026',0,-.017,3.867,.136)
        f.rod('Neck',(0,0,6.188),(-.27,0,6.42),.058,'nIron')
        f.b('Lantern',-.542,0,6.434,.667,.278,.102,'nIron',.03)
        f.b('Diode',-.594,0,6.379,.463,.206,.021,'opalWarm')
    for x,y in ((-50.452,4.147),(-34.152,4.144),(-6.604,4.667),(11.231,4.152),(60.452,4.123)):
        f=U.at(x,y)
        f.col('Bin',0,0,.51,.31,.932,'nGlaze',16)
        f.col('Band',0,0,.831,.322,.036,'nCopper',16)
        f.col('Lid',0,0,1.166,.332,.117,'nIron',16,.28)
        for s in(-1,1):f.b('Canopy',s*.29,0,1.012,.043,.239,.21,'nGlaze')
        f.txt('LITTER',0,-.312,.682,.078)
    for x in (-52.521,-49.967,-47.489,-45.027):
        U.ins('Gordon • hoop',x,-5.138,.067)
    U.ins('Gordon • bicycle',-49.88,-5.294,.066,r=pi-.095)
    U.ins('Gordon • bicycle',-45.137,-5.271,.075,r=.117)

def views():
    U.cam(491,'Gordon Street · 25 opposite 22',(-83.565,-.119,1.719),(-64.309,.868,7.134),16.134)
    U.cam(492,'Gordon Street · university and city',(-54.316,-2.314,2.216),(-68.542,1.146,6.573),18.144)
    U.cam(493,'Gordon Street · timber cycle shelter',(-37.122,3.582,1.627),(-48.224,7.274,2.717),22.837)
    U.cam(494,'Gordon Street · UCL 200',(-46.392,-7.462,18.78),(-15.143,3.118,7.658),22.495)
    U.cam(495,'Gordon Street · covered walk',(-25.342,5.49,1.748),(-14.134,4.142,1.96),21.355)
    U.cam(496,'Gordon Street · between lectures',(-8.813,-.351,1.705),(2.371,-.96,2.422),21.35)
    U.cam(497,'Gordon Street · planted commons',(15.66,-1.79,1.391),(21.38,2.937,1.473),27.634)
    U.cam(498,'Gordon Street · lunch tables',(36.431,.941,1.177),(26.982,3.713,1.949),26.413)
    U.cam(499,'Gordon Street · into the Student Centre',(37.977,5.698,1.717),(33.513,-10.148,3.556),19.621)
    for i,ev in ((493,.382),(495,.364),(497,.346),(498,.208)):api.CAMERAS[i]['ev']=ev
    # Endpoints link existing street walks, with head and shoulder clearances checked separately.
    def line(title,ps):
        U.walk('Gordon Street • '+title,[(x,y,.061 if abs(y)>4.63 else .041) for x,y in ps])
    line('from the Union to the Bartlett',[(-78.69,-9.418),(-78.68,-7.236),(-78.017,-5.664),(-75.403,-2.562),(-69.46,2.483),(-67.9,4.981)])
    line('from the Bartlett to Chemistry',[(-67.9,4.981),(-65.613,3.312),(-61.332,1.116),(-56.714,.513),(-49.39,.257),(-35.38,.449),(-30.682,.148),(-22.382,.469),(-17.019,1.335),(-15.44,3.342),(-14.822,4.883),(-14.56,6.901)])
    line('Chemistry to the Student Centre',[(-14.56,6.901),(-13.193,4.366),(-11.269,1.233),(-9.464,.496),(-3.397,.346),(4.836,.36),(10.342,.088),(16.263,-.477),(21.316,-.789),(29.833,-.864),(33.919,-1.334),(35.507,-2.437),(35.469,-6.175)])
    line('crossing to Gordon House',[(35.469,-6.175),(35.513,-3.422),(36.294,-1.378),(38.22,.744),(38.818,2.596),(38.81,5.766)])

def build():
    street_kit();paving();planters();details();views()
