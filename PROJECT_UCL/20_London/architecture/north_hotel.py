"""No.25 Gordon Street, former University Hotel, with the Harrie Massey projection.
External architectural context only. See the source and level notes.
"""
import geo as g
from math import pi,sin,cos,tau,atan2
from north_parts import Frame,frame,edge,screen
from random import Random

F=Frame()
G='44 No 25 Gordon Street / '
RED='redbrick';CREAM='nCast'
# In the local frame of Gower Court. The L is the taller part of the OSM shell.
plan=[(-31.48,-4.33),(-31.31,-32.13),(-16.39,-32.04),(-16.38,-30.54),
      (-4.83,-30.71),(-4.42,-17.26),(-17.818,-17.26),(-17.818,-3.771)]
EAVE=25.671
RISE=3.569
MATH_OPEN=False  # teaching.prepare enables the common rooms and lecture theatres above Phineas.
UNION_OPEN=False  # unionlife.prepare opts into the fitted ground and upper floors.

def prototypes():
    for j in range(3):
        with g.prototype('University Hotel • light '+str(j)):
            F.b('Reveal',0,-.024,0,1.487,.066,2.194,'nSoot')
            F.b('Glazing',0,-.071,0,1.31,.039,2.03,'glass'if j else'darkglass')
            if j==1:
                for i in range(14):F.b('Louvre',0,-.099,.877-.052*i,1.227,.01,.023,'nSand')
            elif j==2:F.b('Drapes',-.487,-.102,0,.217,.01,1.928,'nMantel')
            frame(F,0,-.155,0,1.363,.132,2.071,.055,'sash',n='Box sash')
            F.b('Mullion',0,-.199,0,.093,.077,2.03,'sash')
            F.b('Meeting rail',0,-.204,-.061,1.328,.077,.055,'sash')
            for s in (-1,1):
                F.b('Glazing bar',.333*s,-.164,0,.019,.046,2.017,'sash')
                F.b('Transom',0,-.143,.523*s,1.277,.056,.021,'sash')
                F.b('Quoin',.76*s,-.113,0,.159,.263,2.249,'redbrick')
            F.b('Stone cill',0,-.131,-1.112,1.647,.338,.141,CREAM,.006)
            F.b('Hood',0,-.118,1.119,1.691,.271,.186,'redbrick')
            for i in range(11):
                u=(i-5)*.134
                F.shape('Gauged arch',[(u-.063,1.054),(u+.063,1.054),((u+.064)*1.193,1.28),((u-.064)*1.193,1.28)],-.271,-.225,'terracotta')
    with g.prototype('University Hotel • dormer'):
        F.b('Cheeks',0,.541,0,1.627,1.388,2.165,'lead')
        F.b('Capping',0,.522,1.123,1.746,1.591,.163,'nStone',.012)
        F.b('Drip',0,.456,1.202,1.842,1.688,.063,'lead')
        screen(F,0,-.24,0,1.363,1.828,2,3,'sash','glass',.039)
        F.b('Sill',0,-.268,-.992,1.524,.327,.093,'sash')

def roof(f,x,X,y,Y):
    w=X-x;d=Y-y
    rect=[]
    for h,t in ((EAVE,.106),(30.791,1.329),(31.731,3.682)):
        rect.append([f.p(u,v,h)for u,v in ((x+t,y+t),(X-t,y+t),(X-t,Y-t),(x+t,Y-t))])
    for j in (0,1):
        g.mesh('Double mansard',rect[j]+rect[j+1],g.ends(4),'slate')

def bow(f,x):
    # Slender projecting stack near each end of the Gordon Street elevation.
    points=[(-1.297,0),(-.711,-.769),(.711,-.769),(1.297,0)]
    a=f.at(x)
    a.poly('Projecting bay',points,.016,EAVE+.176,RED)
    for y,z in ((.369,.193),(3.76,.138),(4.03,.154),(18.512,.117),(EAVE-.295,.117),(EAVE,.172)):
        a.poly('Band',[(u*1.041,v-.091)for u,v in points],y,y+z,CREAM)
    for i in range(3):
        s,w=edge(a,points[i],points[i+1])
        for j in range(7):
            s.ins('University Hotel • light '+str((i+j)%3),0,0,2.024+RISE*j,0,((w-.133)/1.651,.78,1.))
            for k in range(3):s.b('Brick panel',0,-.036,3.387+j*RISE+k*.216,w,.089,.079,'terracotta')
    a.poly('Bay roof',[(u*1.074,v-.145)for u,v in points],EAVE+.18,EAVE+.293,'lead')

def union(f):
    prototypes()
    g.group(G+'01 Gordon Street / Union')
    head=25.383 if MATH_OPEN else 15.05
    f.poly('University Hotel • upper mass',plan,head if UNION_OPEN else -.226,EAVE,RED)
    if UNION_OPEN:
        # The separate Union interiors use the same edge basis and supply their own door frame.
        # Rails above the aperture are part of the original front elevation.
        for j,(p,q) in enumerate(zip(plan,plan[1:]+plan[:1])):
            side,span=edge(f,p,q)
            if j:
                side.slab('Hotel enclosure',-span*.5,span*.5,0,.18,-.226,head,RED)
            else:
                side.slab('Hotel enclosure',-span*.5,2.141,0,.18,-.226,head,RED)
                side.slab('Hotel enclosure',4.221,span*.5,0,.18,-.226,head,RED)
                side.slab('Door head',2.141,4.221,0,.18,2.65,head,RED)
    roof(f,-31.449,-17.809,-32.088,-4.314)
    roof(f,-31.161,-4.768,-30.567,-17.354)
    a,w=edge(f,plan[0],plan[1])
    for side in (-1,1):bow(a,side*(w/2-1.658))
    for i in range(6):
        x=(i-2.5)*3.147
        for j in range(1,7):a.ins('University Hotel • light '+str((i+j*2)%3),x,0,2.074+j*RISE)
    for i in range(7):
        x=(i-3)*3.181
        if i==4:
            if not UNION_OPEN:
                a.b('Entrance',x,-.122,1.617,2.613,.283,3.263,'nIron')
                screen(a,x,-.341,1.451,2.198,2.782,2,2,'steel','darkglass')
                a.b('Push bar',x,-.436,1.143,2.132,.057,.076,'steel')
            a.b('Portal',x,-.302,3.129,2.751,.211,.571,'nEbon')
            a.txt('Students’ Union UCL',x,-.427,3.128,.217)
            a.b('25',x+1.412,-.278,1.781,.539,.201,.573,'nIron')
            a.txt('25',x+1.413,-.389,1.802,.326)
        else:
            screen(a,x,-.166,1.817,2.371,2.423,4,3,'sash','glass' if i%3 else 'darkglass',.041)
            a.b('Stall',x,-.166,.424,2.558,.216,.387,RED)
        for s in (-1,1):
            a.b('Shop pier',x+s*1.359,-.089,1.864,.304,.247,3.797,RED)
            for k in range(6):a.b('Stripe',x+s*1.359,-.149,.343+.573*k,.331,.281,.097,CREAM)
    for z,h,d,m in ((.206,.431,.154,'nStone'),(3.744,.212,.413,CREAM),(4.113,.137,.399,'nStone'),
                    (18.514,.121,.193,CREAM),(25.324,.124,.296,'nStone'),(25.589,.371,.496,'terracotta'),(25.801,.128,.568,'lead')):
        if UNION_OPEN and z<1:
            for u,v in ((-.5*w-.0865,2.141),(4.221,.5*w+.0865)):
                a.b('Cornice',(u+v)*.5,-d/2,z,v-u,d,h,m,.004)
        else:a.b('Cornice',0,-d/2,z,w+.173,d,h,m,.004)
    for i in range(82):a.b('Dentil',(i-40.5)*.337,-.441,25.476,.173,.189,.273,RED)
    for i in range(8):
        x=(i-3.5)*3.014
        for z,y in ((27.319,.146),(29.993,.784)):a.ins('University Hotel • dormer',x,y,z)
        if i%2==0:a.col('Stack',x,-.253,14.676,.069,21.145,'nIron',9)
    a.b('Canopy',.004,-.946,3.774,22.802,1.987,.142,'nIron',.01)
    for i in range(12):a.b('Brass knuckle',(i-5.5)*1.968,-1.958,3.782,.102,.094,.229,'brass')
    for x in (-6.747,7.879):
        a.rod('Banner arm',(x,0,5.71),(x,-2.482,6.431),.056,'nIron')
        a.b('Banner',x,-1.487,5.483,.017,1.611,1.378,'ucl')
        a.at(x+.011,-1.432,pi/2).txt('UCL',0,-.017,5.591,.445)
    g.group(G+'02 Gower Place / rear elevation')
    for i,j,n in ((1,2,5),(3,4,4),(4,5,4),(5,6,4),(6,7,4)):
        a,w=edge(f,plan[i],plan[j])
        for k in range(n):
            x=((k+.5)/n-.5)*w
            for t in range(7):
                if i==1 and k<3 and t in (2,3,4,5):continue
                a.ins('University Hotel • light '+str((t+k+i)%3),x,0,2.066+t*RISE)
            for z,y in ((27.428,.163),(29.912,.734)):a.ins('University Hotel • dormer',x,y,z)
        for z,h,d,m in ((.283,.579,.211,'nStone'),(3.822,.195,.332,CREAM),(4.146,.095,.263,'nStone'),
                        (18.482,.117,.184,CREAM),(25.371,.154,.288,'nStone'),(25.612,.236,.432,'terracotta'),
                        (25.781,.113,.555,'lead')):
            a.b('Band',0,-d/2,z,w+.114,d,h,m)
        a.col('Downpipe',w*.411,-.261,12.857,.066,25.71,'nIron',9)
        if i in (1,3):
            for t in range(6):a.b('Stone stripe',0,-.078,.333+.566*t,w,.205,.091,CREAM)
    for x,y,r in ((-30.63,-31.303,pi/2),(-30.182,-17.571,pi/2),(-29.993,-5.137,pi/2),(-25.433,-30.62,0),
                  (-17.87,-30.62,0),(-9.546,-29.838,0),(-7.072,-20.541,0),(-19.921,-19.835,0)):
        a=f.at(x,y,r)
        lower=25.427 if MATH_OPEN else 24.665
        a.b('Stack',0,0,(lower+32.393)*.5,2.112,.637,32.393-lower,RED)
        for z in (32.044,32.336):a.b('Corbel',0,0,z,2.318,.812,.117,'terracotta')
        for t in range(5):a.col('Pot',(t-2)*.414,0,32.621,.104,.469,'terracotta',10,.143)
    for i in range(7):
        f.b('Plant',-27.681+i*3.139,-22.76,32.245,2.682,1.272,1.723,'lead')
    theatre(f)

def theatre(f):
    g.group(G+'03 Harrie Massey / projection booth')
    low=[(-17.82,-17.25),(-5.318,-17.25),(-5.318,-3.254),(-17.82,-3.783)]
    f.poly('Lecture theatre',low,-.071,10.047,'stock')
    f.poly('Roof deck',low,10.048,10.136,'lead')
    a=f.at(-5.237,-10.31,pi/2)
    a.b('Mechanical box',0,3.286,10.911,11.112,2.369,1.667,'lead')
    for j in range(9):a.b('Plant grille',0,2.081,10.272+.146*j,10.913,.134,.042,'steel')
    # Chord coordinates from way 40205767, with additional stations for the shallow bow.
    nodes=[]
    for j in range(28):
        t=(j/27-.5)*2
        nodes.append((-1.632-.721*t*t,-17.209+j*13.082/27))
    f.poly('Cantilever',nodes+[(-5.486,-4.133),(-5.486,-17.21)],3.791,8.251,'nCast')
    for z,h,d,m in ((3.637,.113,.177,'nStone'),(3.741,.141,.061,'nCast'),(8.171,.141,.127,'nStone'),(8.339,.126,.184,'lead')):
        f.poly('Curved band',[(x+d,y)for x,y in nodes]+[(-5.52,-4.118),(-5.52,-17.209)],z,z+h,m)
    for j in (1,4,7,10,13,16,19,22,25):
        b,w=edge(f,nodes[j],nodes[j+1])
        b.b('Opening',0,-.022,5.913,.569,.129,.598,'nStone')
        screen(b,0,-.141,5.917,.463,.479,1,1,'steel','darkglass')
    for i in range(7):
        x=(i-3)*1.791
        screen(a,x,-2.072,1.886,1.794,3.077,2,2,'steel','glass')
        a.b('Post',x-.874,-2.189,1.874,.090,.197,3.689,'nIron')
        a.b('Louvers',x,-2.142,3.419,1.731,.076,.352,'lead')
    a.b('Theatre sign',0,-2.304,3.116,5.061,.063,.647,'navy')
    a.txt('Harrie Massey Lecture Theatre',0,-2.342,3.191,.227)
    a.txt('25   GORDON   STREET',0,-2.343,2.973,.103,'nSand')
    a.b('Soffit',0,-1.612,3.531,12.537,1.811,.141,'nStone')
    for s in (-1,1):
        y=-10.665+6.49*s
        f.b('Return',-4.264,y,4.101,2.346,.244,8.293,'nWash')
        f.col('Pier',-2.669,y-s*.131,1.826,.146,3.653,'nStone')
        for i in range(3):f.col('Strip light',-2.889,-10.478+s*(1.018+1.766*i),3.457,.091,.057,'opalWarm')

def health(f):
    """No. 3 Gower Place. Preserve the street passage under the FGP building.
    The public footway is offset to the left of the service lane in the Gower Court frame.
    """
    g.group('44 No 25 Gordon Street / 04 No 3 Gower Place • glazed bridge')
    plan=[(-4.669,-28.511),(8.907,-28.833),(9.144,-17.58),(-4.423,-17.26)]
    f.poly('Suspended four storeys',plan,5.968,17.318,'nSlate')
    f.poly('Beam',plan,5.71,5.971,'nThreshold')
    f.poly('Roof',plan,17.331,17.457,'lead')
    for j in (0,2):
        p,w=edge(f,plan[j],plan[j+1])
        for i in range(4):
            z=6.035+i*2.789
            for t in range(12):
                x=(t-5.5)*w/12
                p.b('Spandrel panel',x,-.096,z+.521,w/12-.033,.078,1.016,'nIndigo')
                p.b('Glazing',x,-.087,z+1.833,w/12-.011,.06,1.742,'darkglass' if (t+i*2)%5 else 'glass')
                if (t+i*3)%5==0:
                    for k in range(8):p.b('Blind',x,-.164,z+2.657-k*.064,w/12-.114,.015,.023,'nMantel')
            for h in (.058,1.037,2.756):p.b('Capping',0,-.181,z+h,w+.069,.194,.064,'steel')
        for i in range(13):p.b('Mullion',w*(i/12-.5),-.187,11.624,.068,.213,11.296,'brushedMetal')
        p.b('Roof margin',0,-.111,17.376,w+.086,.338,.216,'steel')
        p.b('Soffit strip',0,-.133,5.894,w+.083,.396,.272,'nCast')
    # Round the low podium away from the pedestrian connection.
    x=4.144;y=-27.163;r=1.51
    arc=[(x+r*cos(pi+j*pi/32),y+r*sin(pi+j*pi/32))for j in range(17)]
    base=arc+[(8.875,-28.785),(9.117,-17.614),(2.696,-17.454)]
    f.poly('White concrete drum',base,-.271,5.751,'nCast')
    for z,h,m in ((.089,.193,'nStone'),(2.82,.107,'nGrout'),(5.321,.116,'nStone')):
        f.poly('Curved course',[(u-.062,v-.064)for u,v in base],z,z+h,m)
    a,w=edge(f,(4.144,-28.676),(8.864,-28.791))
    screen(a,-.667,-.183,1.227,1.812,2.437,2,1,'steel','darkglass')
    screen(a,1.338,-.179,1.562,1.437,1.653,2,1,'steel','glass')
    for t in range(3):screen(a,(t-1)*1.449,-.163,4.117,1.444,1.566,2,1,'steel','glass')
    a.b('Entrance sign',-.437,-.232,2.671,2.996,.104,.447,'nPetrol',.004)
    a.txt('UCL   /   3 Gower Place',-.427,-.294,2.684,.181)
    for i in range(3):
        y=-27.316+i*4.463
        for v in (-3.763,1.961):
            f.col('Bridge column',v,y,2.826,.264,5.809,'nStone',17)
            f.col('Footing',v,y,.285,.331,.559,'nThreshold',16)
            f.col('Cap',v,y,5.522,.368,.386,'nCast',16)
        f.b('Split beam',-.697,y,5.464,7.452,.467,.544,'nWash')
        f.b('Light',-.784,y,5.186,1.586,.213,.051,'opalWarm')
        f.light('Underpass',-.852,y,4.983,68,1.928,2.558)
    # Plant enclosures on the two outer thirds are visible in the 1 m DSM.
    for i in (-2.74,7.031):
        f.b('Rooftop plant',i,-22.462,18.728,3.072,6.224,2.699,'lead')
        for k in range(11):
            for t in (-1,1):f.b('Vent',i,-22.467+3.14*t,17.639+.226*k,2.936,.097,.082,'steel')
    # Court opening and pedestrian edge. Restrict solid elements to fixed street furniture.
    f.b('Pedestrian strip',-1.71,-22.467,.032,1.681,11.993,.079,'sidewalk',.008,-.067)
    f.b('Kerb',-.87,-22.469,.056,.139,11.994,.116,'nStone',.006,-.067)
    f.b('Court name',-1.022,-28.769,4.789,4.145,.159,.644,'navy')
    f.txt('Gower Court',-1.459,-28.857,4.809,.304)
    f.txt('UCL',.561,-28.858,4.833,.366,'nOrange')
    for i in range(3):
        q=f.at(2.441+.658*i,-29.723)
        q.path('Cycle rack',[(0,-.521,.009),(0,-.521,.739),(0,-.443,.811),(0,.411,.811),
                 (0,.483,.746),(0,.483,.014)],.026,'steel')

def pavement(p,k):
    """Keep pedestrian edges level with the existing 008 yard.
    The stepped frontage at the former Health Centre is the most important opening here.
    """
    from north_parts import tile
    g.group('44 No 25 Gordon Street / 05 Streets • Gower Place and Court')
    rng=Random(307)
    def course(f,u,U,v,V,z,mats=('paving1','paving3','paving5','sidewalk'),pitch=.921):
        f.slab('Bedding',u,U,v,V,z-.137,z-.023,'nGrout')
        nj=max(1,round((V-v)/.594));d=(V-v)/nj
        for j in range(nj):
            x=u
            while x<U-.009:
                w=min(U-x,pitch*(.5 if x==u and j%2 else 1))
                if .01<U-x-w<.196:w=U-x
                f.b('York flag',x+w/2,v+(j+.5)*d,z-.028-rng.random()*.003,w-.006,d-.006,.056,rng.choice(mats))
                x+=w
    def kerb(f,u,U,v,z=.074):
        n=round((U-u)/.985);d=(U-u)/n
        for i in range(n):
            f.b('Granite kerb',u+(i+.5)*d,v,(z-.036)/2,d-.005,.199,z+.036,'nThreshold',.004)
        f.b('Channel',.5*(u+U),v-.214,.001,U-u,.268,.018,'nGrout')
        for i in (0,1):f.b('Double yellow',.5*(u+U),v-.448-.129*i,.014,U-u,.061,.009,'ochre')
        for j in range(int((U-u)/13.721)):
            x=u+(j+.479)*13.721
            f.b('Gully',x,v-.216,.016,.541,.199,.019,'nIron')
            for i in range(12):f.b('Drain',x+(i-5.5)*.042,v-.216,.028,.014,.191,.018,'steel')
    course(k,-47.99,48.195,-1.332,.447,.068)
    kerb(k,-47.99,48.195,-1.429)
    course(p,-31.518,-4.782,-33.598,-30.413,.063)
    kerb(p,-31.518,-4.788,-33.677)
    course(p,-4.794,8.862,-32.42,-28.443,.062)
    kerb(p,-4.787,-2.949,-32.516,.062)
    kerb(p,1.924,8.872,-32.516,.061)
    a=p.at(-31.398,-4.312,-pi/2)
    course(a,-18.813,28.415,-5.891,.328,.052)
    kerb(a,-18.819,28.331,-5.99,.059)
    # Portal steps, restored curb and iron posts set outside the clear walking line.
    for t in (-1,1):
        a.col('Bollard',17.106+t*1.964,-2.108,.561,.085,1.013,'nIron',10)
        a.col('Reflector',17.106+t*1.964,-2.108,.877,.088,.052,'nWash',10)
        a.ball('Finial',17.106+t*1.964,-2.108,1.079,.097,'nIron',9,6)
    # The public entrance is on the left of the vehicle bay.
    for x in (-2.941,1.821):
        p.col('Bollard',x,-29.143,.532,.069,.984,'nIron',10)
        p.col('Band',x,-29.143,.842,.072,.044,'nWash',10)
        p.ball('Finial',x,-29.143,1.034,.082,'nIron',9,5)
    # A service lane with a pedestrian margin along the inner edge of the theatre.
    p.slab('Gower Court',-2.627,9.339,-17.739,.124,-.153,-.006,'nThreshold')
    p.slab('Drive behind the podium',-3.431,3.199,-28.879,-17.297,-.153,-.008,'nThreshold')
    course(p,-2.653,-1.123,-17.622,-3.543,.043,('paving5','paving2','nThreshold'),.697)
    p.b('Court drain',-.937,-10.826,-.002,.163,11.649,.044,'nGrout')
    for i in range(73):p.b('Slot',-.937,-16.521+.157*i,.026,.123,.037,.018,'nIron')
    p.slab('Threshold return',-1.886,2.527,-4.488,-2.139,-.133,.028,'paving2')
    course(p,2.341,9.121,-17.363,-8.468,.042,('paving1','paving5','paving2'),1.687)
    for j in range(4):
        x=4.846+j*1.161
        p.b('Service line',x,-14.689,.051,.054,2.766,.014,'ochre')
    p.b('Service line',6.591,-13.307,.051,3.533,.063,.014,'ochre')
    for j in range(2):
        x=4.849+j*3.465
        p.col('Stand',x,-12.911,.548,.062,.99,'steel')
        p.col('Reflective stripe',x,-12.911,.913,.071,.087,'ochre')
