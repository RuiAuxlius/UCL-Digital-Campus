"""Opposite the old hospital. EGA street envelope, canopy and cycle yard.
No clinical interior is represented."""
from cruciform_parts import *
def glazing(f,w,id):
    rng=Random(448+id)
    n=round(w/7.421)
    for i in range(n):
        span=w/n;u=(i+.5)*span-w/2
        q=f.offset(u)
        # Deep curtain wall with separate framing, opaque spandrels and
        # inner blinds at different heights. Wing returns are simplified.
        q.b(0,-.158,13.443,span-.112,.207,17.826,'windowSmoke','Glazed bay')
        q.b(0,-.307,13.512,span,.429,17.872,'cuDenim','Wing bay')
        for j in range(5):
            z=4.127+j*3.661
            q.b(0,-.018,z+.491,span-.08,.184,.981,'cuEga' if (i+j)%4 else 'cuDove','Spandrel')
            q.b(0,.067,z+.041,span-.035,.27,.144,'cuSnow','Nosing')
            for k in range(5):
                x=(k-2)*span/5
                q.b(x,-.016,z+2.237,span/5-.037,.11,2.658,rng.choice(['windowEast','cuJade','windowSmoke','cuForest','windowEast']),'Panel')
                if rng.random()<.617:
                    a=rng.uniform(.287,2.369)
                    q.b(x,.053,z+3.491-a*.5,span/5-.091,.061,a,rng.choice(['cuVerde','cuEga','cuDove']),'Roller blind')
                q.b(x,.069,z+3.009,span/5-.021,.111,.059,'cuSilver','Vent bar')
                q.b(x-span/10,.071,z+1.793,.073,.171,3.605,'cuSnow','Mullion')
            if id in (0,1) and j>0:
                for k in range(2):
                    q.b(0,.344,z+2.671+k*.317,span-.381,.456,.039,'cuDove','Sun fin')
                for s in (-1,1):
                    for k in (-1,1):q.b(s*(span/4+k*.677),.294,z+2.918,.049,.423,.819,'cuSilver','Fin bracket')
        q.b(span*.5,.112,13.35,.323,.536,18.23,'cuSnow','Precast frame')
        if i%3==0:
            for j in range(5):
                q.b(-span*.394,.237,6.021+j*3.661,span*.177,.224,3.539,'cuDove','Return panel')
                q.b(-span*.394,.357,6.021+j*3.661,span*.177,.043,.014,'cuSilver','Panel joint')
        q.b(0,.159,22.518,span+.024,.788,.404,'wallIvory','White capping')
        q.b(0,.192,22.778,span+.02,.876,.121,'cuSilver','Drip')
        q.b(0,.209,4.192,span+.119,.697,.342,'cuSnow','White fascia')
        q.b(0,.192,3.949,span+.007,.736,.078,'cuSilver','Horizontal joint')
        q.b(0,.218,3.694,span+.018,.71,.448,'wallIvory','Portal beam')
        q.b(0,.212,3.689,span+.034,.742,.013,'cuMist','Reveal')
        # Columns stop at the raised deck level.
        cyl('White round pier',q.p(span/2,-.316,1.951),.24,3.904,'wallIvory',17)
        cyl('Stone shoe',q.p(span/2,-.316,.241),.279,.491,'cuGreige',17)
        q.b(0,-.691,1.86,span,.101,3.753,'cuJade','Turquoise lining')
        for k in range(6):q.b((k-2.5)*span/6,-.601,1.838,.061,.119,3.713,'cuSilver','Mullion')
        q.b(0,-.609,2.957,span,.143,.068,'cuSilver','Transom')
        
def canopy(g,w,d):
    c=round(w/1.356)
    for j in range(c):
        u=w*((j+.5)/c-.5)
        g.b(u,d/2-.091,3.058,w/c-.032,d+.161,.038,'clearPane','Canopy glazing')
        g.b(u+w/(2*c),d/2-.013,3.149,.072,d+.217,.167,'cuDove','Glass support')
        for x in (-1,1):
            for v in (.433,d-.318):boss(g,u+x*w/c*.421,v,3.087,.024,.031,'cuSilver')
        if j%2==1:
            g.rod((u,0,3.949),(u,d-.371,3.187),.023,'cuSilver',7)
            g.rod((u,0,3.517),(u,d-.349,3.138),.038,'cuSnow',6)
    g.b(0,d,3.14,w+.056,.116,.191,'cuDove','Fascia')
    g.b(0,d*.627,3.092,w,.067,.079,'cuSilver','Tie')
def yard(g,w):
    n=max(2,round(w/.116))
    for k in range(n):
        u=w*((k+.5)/n-.5)
        g.b(u,1.129,1.078,.026,.026,2.103,'cuBlack','Yard rail')
        g.rod((u,1.129,2.13),(u,1.129,2.198),.029,'cuBlack',5,.001)
    for h in (.159,1.869,2.084):g.b(0,1.129,h,w,.042,.039,'cuQuarry','Rail')
    for j in range(round(w/2.234)+1):g.b((j/round(w/2.234)-.5)*w,1.129,1.093,.062,.074,2.181,'cuBlack','Post')
    m=round(w/.931)
    for k in range(m):
        u=w*((k+.5)/m-.5)
        for i in (.052,.81):g.rod((u,i,0),(u,i,.743),.027,'cuSilver',8)
        g.rod((u,.052,.743),(u,.81,.743),.027,'cuSilver',8)
        if k%4==1:
            q=g.offset(u+.144,.341,H-.06)
            for s in (-1,1):
                ring(q,s*.519,.021,.334,.334,.019,'cuBlack',19)
                ring(q,s*.519,.021,.334,.304,.011,'cuSilver',19)
                for j in range(6):q.rod((s*.519,.02,.334),(s*.519+.307*cos(j*pi/3),.02,.334+.307*sin(j*pi/3)),.003,'cuMist',4)
            for a,b in [((-.519,.334),(-.119,.813)),((-.519,.334),(-.061,.359)),((-.061,.359),(-.141,.898)),((-.127,.756),(.347,.779)),((-.061,.359),(.319,.767)),((.519,.334),(.29,.948))]:
                q.rod((a[0],0,a[1]),(b[0],0,b[1]),.021,'cuScarlet' if k%3 else 'cuInk',6)
            q.b(-.149,0,.897,.203,.117,.063,'cuBlack','Saddle')
            q.rod((.29,-.244,.948),(.29,.244,.948),.016,'cuSilver')
def entrance(g):
    group(D+'19 • 25 Grafton Way')
    g.b(0,-.531,1.696,7.268,.166,3.427,'windowSmoke','Lobby lining')
    g.b(0,-.416,1.668,6.878,.091,3.334,'cuEga','Tint')
    for s in (-1,1):
        for k in (1.071,2.217,3.444):
            g.b(s*k,-.298,1.687,.07,.14,3.367,'cuSilver','Door lining')
        for h in (.329,.948):
            g.b(s*2.247,-.332,h,2.32,.031,.038,'cuDove','Manifestation')
    glazed(g.offset(0,-.207),2.074,2.359,0,False,'cuSilver')
    g.b(0,-.176,2.492,3.603,.191,.198,'cuSilver','Automatic door beam')
    g.b(0,-.089,2.474,.267,.069,.071,'cuQuarry','Head')
    g.b(0,.03,2.849,6.741,.174,.444,'cuForest','Entry sign')
    tone(g,'Elizabeth Garrett Anderson Wing',-.649,.133,2.853,.251,'cuSnow')
    g.b(2.829,.132,2.862,.691,.025,.37,'cuBlue','NHS')
    tone(g,'NHS',2.831,.151,2.862,.284,'inkwhite')
    for s in (-1,1):cyl('Bollard',g.p(s*1.69,.922,.487),.077,.981,'brushedMetal',15)
    g.b(0,.112,.017,4.571,1.312,.026,'cuCarpet','Mat')
    canopy(g,11.537,2.581)
    for i in range(3):spot(g,3.041*(i-1),.577,2.981,2.762,1.922,62,.114)
def build():
    import campus_api
    from shapely.geometry import Polygon
    group(D+'17 • Elizabeth Garrett Anderson')
    p=next(q['xy'] for q in json.load(open(ROOT/'02_GIS/campus_context.json'))['polygons']if q['id']==37982218)
    campus_api._prism('Recessed lower storey',Polygon(p).buffer(-.893),-.28,4.539,'cuJade',0.)
    campus_api._prism('Clinical block',Polygon(p).buffer(-.642),3.528,22.488,'cuMist',0.)
    prism('Roof',p,22.486,22.618,'cuSlate')
    g=Face(-75.416,-107.774,-.031)
    g.l(0,0,22.616,26.919,31.879,30.229,'cuGreige','Screen')
    g.b(0,0,26.977,32.127,30.446,.179,'cuSnow','Crown')
    for j in range(4):
        q=g.offset(0,0,j*H)
        d=15.958 if j%2 else 15.153;w=30.222 if j%2 else 31.974
        for k in range(25):q.b(0,d,22.704+k*.167,w,.184,.084,'cuSlate','Louvre')
        for k in range(15):q.b(w*(k/14-.5),d+.117,24.667,.106,.248,4.321,'cuSilver','Rib')
    for x in range(-1,2):
        for j in range(-1,2):
            q=g.offset(x*8.398,j*8.298)
            q.b(0,0,27.296,6.167,5.174,.493,'cuMist','Extract housing')
            for s in (-1,1):
                cyl('Cowl',q.p(s*1.598,0,27.578),1.141,.176,'cuRoof',16)
                geo.torus('Cowl',q.p(s*1.598,0,27.681),1.021,.061,'cuSilver',16,6)
    for i,(a,b) in enumerate([(p[7],p[4]),(p[10],p[8]),(p[0],p[10]),(p[4],p[0])]):
        f,w=line(a,b);glazing(f,w,i)
        if i==0:
            yard(f.offset(-9.11),19.436)
            for z in range(10):f.b(10.271,.242,.417+z*.272,18.28,.214,.128,'cuSilver','Lower louvres')
            for j in range(12):f.b(2.673+1.507*j,.218,1.56,.084,.116,3.215,'cuSnow','Post')
            streetname(f,'GOWER STREET','WC1',-19.772,2.147,.201,1.799)
        if i==1:
            # Looking toward the EGA wing from the Grafton carriageway,
            # positive local u follows the street back to Gower.
            for k in range(54):
                for h in range(3):
                    f.b(w*((k+.5)/54-.5),.288+h*.529,-.042,w/54-.006,.524,.092,'paving','Apron')
            f.b(0,1.784,-.062,w,.498,.127,'paving','Apron return')
            yard(f.offset(11.39),20.116)
            canopy(f.offset(11.39),20.127,2.018)
            streetname(f,'GRAFTON WAY','WC1',23.711,2.187,.041,1.831)
            entrance(f.offset(-8.508))
    for i,title,p,q,l in [
        (892,'Grafton Way • EGA and Cruciform',(-43.661,-69.199,1.671),(-45.646,-91.271,8.473),18),
        (893,'Gower Street • EGA and UCH',(-33.391,-72.784,2.357),(-69.163,-85.239,9.049),23),
        (894,'25 Grafton Way • covered entrance',(-41.649,-112.566,1.691),(-52.931,-118.917,3.628),24),
        (895,'The cycle yard • Grafton Way',(-48.667,-91.692,1.691),(-52.461,-102.613,2.104),25)]:
        camera(i,title,p,q,l)
