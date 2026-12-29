"""The timber circle, brass slips, projection booth and technical bridges.

See theatre16.md for the distinction between what is visible in published
photographs and the detailed construction profiles invented for this study.
All shared walk surfaces keep the positions and rake of the 015 geometry.
"""
from theatre16_parts import *
from theatre16_chairs import HEIGHTS,STALLS
FACES=('Grain','Bole','Cedar','Heart','Grain','Alder','Chestnut')
def front(u):
    return X+u,65.228+.026*u*u

def board(f,w,z,h,j,main=False,cap=True):
    # Bent walnut ground, separate hardwood flutes, lower shadow, bronze cap
    # and a pin light. +t points out toward the stalls.
    top=z+h-.238
    base=z-.228
    f.b(0,.083,(top+base)*.5,w+.002,.051,top-base,'Dark','Timber substrate')
    n=max(5,round(w/.046))
    for i in range(n):
        u=((i+.5)/n-.5)*w
        d=.120+.0011*sin(4*i+j)
        shade=FACES[(i*17+j*5+i*j)%len(FACES)]
        f.b(u,d,(top+base)*.5,w*.485/n,.041,top-base-.009,shade,'Timber flutes')
        f.b(u-.008,d+.021,(top+base)*.5,.0022,.001,top-base-.015,'Veneer','Fillet')
    for v,t,b,a,m in [(top,.106,.094,.032,'Cedar'),(top+.017,.148,.028,.019,'Brass'),
                      (base,.099,.088,.034,'Dark'),(base-.016,.124,.046,.018,'Bronze'),
                      (base-.037,.124,.04,.026,'Lacquer')]:
        f.b(0,t,v,w+.006,b,a,m,'Fascia return')
    reduced=main and j in (0,35)
    f.b(0,.043 if reduced else .022,top+.045,w+.006,.19 if reduced else .232,.025,'Gold','Capping')
    f.b(0,-.049 if reduced else -.09,top+.032,w+.004,.031,.038,'Rail','Capping edge')
    if main:
        # A dark warm textured lining below the brass cap, on the audience
        # side. End segments are recessed to preserve the walk at the turn.
        t=-.067 if not reduced else -.059
        f.b(0,t,z+.252,w+.005,.013,.557,'Pepper','Rear lining')
        f.b(0,t-.007,z+.051,w+.002,.009,.109,'Rim','Skirting')
        f.b(0,t-.008,z+.574,w+.003,.008,.065,'Dusk','Rail support')
        f.b(0,t-.006,z+.542,w+.003,.015,.017,'Rim','Shadow')
        for s in (-1,1):
            f.disc(s*w*.442,t-.006,z+.466,.005,-.003,'Rivet','Lining pin',6)
        f.b(0,.052,top+.059,min(w*.434,.096),.067,.003,'Bronze','Inset brass plates')
    if cap:
        f.r((-w/2,0,z+h),(w/2,0,z+h),.0286,'Gold','Brass rail',13)
        if j%2==0:
            f.r((-w/2,0,z+h-.216),(-w/2,0,z+h),.0176,'Brass','Post')
            f.r((-w/2,0,z+h-.211),(-w/2,0,z+h-.192),.032,'Gold','Rose',11)
    if not main or j%3!=1:
        f.disc(0,.133,z+.172,.038,.018,'Brass','Escutcheon',12,.035)
        f.disc(0,.151,z+.172,.026,.0045,'Pearl','Porcelain',12)
        f.disc(0,.155,z+.172,.021,.007,'Glow','Circle pearl',10,.016)

def projector(f,j):
    # Front of house lighting bar. The yoke carries a profile lantern with
    # shutter handles, focusing drawtube and safety cable looping back.
    z=U+.036
    f.b(0,.476,z+.413,.073,.063,.097,'Lacquer','Swivel')
    for s in (-1,1):
        f.b(s*.126,.485,z+.173,.026,.038,.314,'Rack','Yoke')
        f.b(s*.066,.485,z+.329,.147,.038,.024,'Rack','Yoke')
        f.r((s*.083,.485,z),(s*.167,.485,z),.026,'Steel','Trunnion bolt',7)
        f.r((s*.154,.485,z-.018),(s*.154,.485,z+.052),.012,'Lacquer','Clamp')
    def p(u,t,up=0):return(u,t+.485,z-.245*t+up)
    def r(a,b,r,m,r2=None,N=10):
        f.r(p(0,a),p(0,b),r,m,'Objective',N,r2)
    r(-.249,-.171,.073,'Rack',.087)
    r(-.176,.032,.093,'Av',.111,14)
    for j0 in range(4):
        a=-.159+j0*.044
        r(a,a+.012,.103+.004*j0,'Rack')
    r(.023,.081,.119,'Lacquer',.082,15)
    r(.074,.237,.081,'Rack',.072,14)
    r(.217,.251,.088,'Rim',.082,13)
    r(.251,.256,.078,'Lacquer',.072,14)
    r(.256,.259,.062,'Baffle',.059,16)
    r(.259,.264,.049,'GlassCoat',.041,16)
    # An open, flocked shroud around a recessed optical element. Never use
    # a luminous flat face as the lens of an unpowered profile spot.
    for i in range(12):
        a=i*tau/12; b=(i+1)*tau/12
        def v(t,angle):
            return f.p(*p(.072*cos(angle),t,.072*sin(angle)))
        g.mesh('Lens hood',[v(.252,a),v(.252,b),v(.299,b),v(.299,a)],[(0,1,2,3)],K('Lacquer'))
        f.r(p(.072*cos(a),.299,.072*sin(a)),p(.072*cos(b),.299,.072*sin(b)),.004,'Rim','Rim',5)
    f.r(p(-.02,.268,.022),p(-.009,.269,.027),.003,'Lens','Lens highlight',6)
    for d in (-1,1):
        f.r(p(.081*d,.111),p(.153*d,.118),.011,'Tin','Shutter handle',6)
    f.r(p(0,.104,.057),p(0,.124,.174),.011,'Tin','Lock',6)
    f.line([p(0,-.235),(-.071,.226,z-.137),(-.135,.272,z-.159),
            (-.214,.329,z-.064),(-.192,.376,z+.203),(-.144,.411,z+.361),
            (-.098,.441,z+.427)],.0068,'Lead','Power')
    f.line([(.057,.345,z+.026),(.164,.374,z+.168),(.105,.475,z+.444),
            (.051,.492,z+.464),(-.094,.462,z+.263),(-.049,.372,z+.028)],.003,'Tin','Bond',5)

def circle():
    group('10 Circle / Bent walnut front')
    pts=[front((k-18)*8.345/18)for k in range(37)]
    for j,(a,b)in enumerate(zip(pts,pts[1:])):
        f,w=fromline(b,a)
        board(f,w,U,.831,j,True)
        # Continuous black tube with equal-radius returns at the two ends.
        f.r((-w/2-.004,.465,U+.46),(w/2+.004,.465,U+.46),.029,'Rack','FOH boom',10)
        f.r((-w/2-.004,.486,U+.494),(w/2+.004,.486,U+.494),.011,'Lead','DMX trunk')
        if j%3==0 or j==35:
            f.b(.008,.309,U+.466,.045,.374,.064,'Rack','Cantilever')
            f.b(.008,.142,U+.4,.118,.033,.24,'Lacquer','Plate')
            f.r((.008,.139,U+.336),(.008,.404,U+.437),.016,'Rack','Knee')
            for d in (-.038,.038):f.disc(.008+d,.158,U+.341,.008,.01,'Tin','Bolt',6)
        if j in(2,7,12,16,19,23,28,33):projector(f,j)
    # A small black return monitor, facing the stage, on the centreline.
    tv=F(X,65.228,pi)
    tv.b(0,.514,U+.077,.729,.082,.444,'Rack','Conductor return',.009)
    tv.b(0,.558,U+.077,.688,.013,.387,'Shell','Dark monitor')
    tv.b(.306,.567,U-.126,.005,.005,.004,'Indicator','Ready lamp')
    for s in(-1,1):
        tv.b(s*.231,.439,U+.217,.043,.043,.477,'Rack','Screen bracket')
        tv.b(s*.231,.455,U+.1,.067,.097,.053,'Rim','Mount')
    tv.line([(-.245,.434,U+.264),(-.321,.39,U+.167),(-.338,.338,U+.082),(-.381,.28,U+.292),(-.416,.29,U+.454)],.007,'Lead')
    group('10 Circle / Two plaster arcs')
    def arc(a,b,i,j,z,Z,m):
        x,y=a;u,v=b
        taper((x,y+i),(u,v+i),(u,v+j),(x,y+j),U+z,U+Z,m,'Cast soffit')
    for j,(a,b)in enumerate(zip(pts,pts[1:])):
        # Flush radially continuous plenum, shadow joint and a dropped inner lip.
        arc(a,b,-1.18,.129,-.413,-.305,'Plaster')
        arc(a,b,-1.267,-1.175,-.421,-.311,'Casing')
        arc(a,b,-2.014,-1.264,-.496,-.292,'Plaster')
        arc(a,b,-2.049,-2.007,-.481,-.319,'WarmGrey')
        arc(a,b,.128,.143,-.356,-.271,'Dusk')
        if j%3==1:
            x,y=front((j-17.5)*8.345/18)
            spot(x,y-.493,U-.412,.067,'Opal')
        if j%4==1:
            x,y=front((j-17.5)*8.345/18)
            spot(x,y-1.704,U-.495,.052,'Glow')
    # Return along the lower side slips. The staircase is kept open between
    # the two rails so the descent from the high to the low gallery stays free.
    group('10 Circle / Side slips')
    for s in (-1,1):
        for u,y,p,n,h,z in [(8.337,67.038,.602,11,.849,U),(8.668,59.366,.564,8,.888,U+1.248)]:
            for j in range(n):
                y0=y+p*(j+.5)
                f=F(X+s*u,y0,-s*pi/2)
                if u>8.5:
                    # The high slips have a dark flat face. The lower
                    # galleries keep the fluted walnut of the stage reveal.
                    for k in(-1,0,1):
                        a=k*p/3
                        f.b(a,.108,z+.157,p/3-.004,.066,.946,'Rack' if (j+k)%4 else'Rim','High slip lining')
                        for height in(-.194,.541):
                            f.disc(a,.146,z+height,.011,.006,'Tin','Fixing',7)
                    f.b(0,.117,z+.629,p+.006,.064,.024,'Rail','Top edge')
                    f.r((-p*.5,0,z+h),(.5*p,0,z+h),.021,'Brass','Gallery rail',10)
                else:
                    board(f,p,z,h,j,cap=True)
                if u<8.5:
                    f.b(0,-.459,U-.374,p+.003,1.227,.109,'Pearl','Slips')
                    f.b(0,.115,U-.323,p+.003,.064,.119,'Dusk','Slips edge')
                    if j%3==1:
                        spot(X+s*(u+.494),y0,U-.427,.058,'Opal')
            for j in (0,n):
                y0=y+p*j
                C(X+s*u,y0,z+h-.117,.018,.218,'Brass','End fitting',12)
            if u<8.5:
                for j in range(4):
                    f=F(X+s*(8.335+.594*(j+.5)),73.679)
                    board(f,.594,U,.831,j)
        # A pale cap and a deep, riveted black side wall close the edge of
        # each exposed rake. The gold rail follows breaks between the treads.
        q=F(X+s*8.322,0,-s*pi/2)
        for j in range(25):
            y=59.421+(j+.5)*.282
            h=U+1.248-min(1.248,max(0.,(y-64.235)*.54))
            q.b(-s*y,-.031,(h+U)*.5,.279,.066,h-U+.033,'Rack'if j%4 else'Rim','Gallery edge')
            for z in (U+.089,h-.084):
                if U+.059<z<h-.049:q.disc(-s*y,.005,z,.008,.006,'Tin','Rivet',6)
        rail=[(59.43,U+2.142),(63.914,U+2.142),(64.203,U+2.125),(64.949,U+1.665),
              (65.14,U+1.665),(65.819,U+1.255),(65.985,U+1.255),(66.636,U+.855),(67.038,U+.855)]
        # Transition from the upper parapet to the lower rail.
        qa=[(X+s*8.668,63.878,U+2.136),(X+s*8.648,64.181,U+2.136)]
        qa.extend((X+s*8.337,y,z)for y,z in rail[3:])
        if s>0:
            # The accessible route from the public lobby crosses here.
            # Return onto the step alongside its landing, leaving the
            # forward 1.58 m clear to reach the front of the circle.
            qa=qa[:4]
            qa.append((X+s*8.337,65.445,U+1.581))
        pipe(qa,.025,'Gold','Balustrade',13)
        for x,y,z in qa[1:]:
            h=U+1.248-min(1.248,max(0.,(y-64.242)*.54))
            R((x,y,h-.148),(x,y,z),.017,'Brass','Standard',10)
        for i in range(8):
            y=64.248+i*.289+.262;z=U+1.248-.156*(i+1)
            B(X+s*9.53,y,z+.006,2.312,.053,.006,'Rail','Nosing')
            for dv in (-.01,.003,.016):B(X+s*9.53,y+dv,z+.01,2.31,.004,.003,'Tin','Grip')


def portal():
    group('11 Stage / Matched fluted reveals')
    # Keep the clear width at 9.13 m. The closely spaced wood flutes are
    # continuous over their full height, and curl through the corners.
    top=H+7.729
    for s in (-1,1):
        f=F(X+s*5.531,75.29,-s*.129)
        f.b(.001,.154,(A+top)*.5,1.881,.023,top-A,'Heart','Ground')
        n=49
        for j in range(n):
            u=(j-24)*1.875/n
            m=FACES[(j*11+s)%7]
            d=.178+.0028*sin(61*j)
            f.b(u,d,(A+top)*.5,.021,.037,top-A-.063,m,'Slatted door')
            f.b(u+s*.006,d+.019,(A+top)*.5,.005,.002,top-A-.068,'Edge','Rib')
        for j in (-1,1):
            f.b(.943*j,.171,(A+top)*.5,.035,.055,top-A,'Bole','Stile')
            f.b(.943*j,.199,(A+top)*.5,.011,.007,top-A,'Brass','String')
        for z,b,h,d,m in [(A+.064,.075,.113,.281,'Dark'),(H+.058,.065,.091,.247,'Rack'),
                          (H+.139,.029,.016,.265,'Rail'),(top-.02,.109,.05,.218,'Bole')]:
            f.b(0,d,z,1.918,b,h,m,'Toe and cap')
        # Short lighting ladder fixed to the stage jamb.
        for side in (-1,1):
            u=s*.296+.194*side
            f.r((u,.42,H+2.227),(u,.42,H+3.169),.017,'Rack','Bracket')
            for z in(H+2.318,H+3.169):f.r((u,.184,z),(u,.43,z),.016,'Rack','Foot')
        for j in range(4):
            z=H+2.432+.236*j
            f.r((s*.296-.223,.42,z),(s*.296+.223,.42,z),.019,'Lacquer','Boom')
        u=s*.309;z=H+2.731
        f.b(u,.479,z,.286,.216,.169,'Rack','Side light',.009,tilt=.348)
        f.r((u,.531,z-.021),(u,.702,z-.082),.09,'Rim','Lamp head',12,.078)
        f.r((u,.703,z-.082),(u,.724,z-.091),.075,'Mirror','Lens',11,.065)
        f.line([(u,.474,z+.03),(u+.118,.507,z+.217),(u+.176,.474,z+.525),
                (u+.164,.391,z+.617),(u+.116,.29,z+.352),(u+.109,.262,z-.551)],.007,'Lead')
    f=F(X,75.452)
    for z,h,m,t in [(H+7.267,.041,'Brass',.399),(H+7.318,.039,'Dark',.39),
                    (H+7.51,.351,'Grain',.387),(H+7.709,.052,'Bole',.39)]:
        f.b(0,t,z,9.163,.073,h,m,'Portal band')
    for j in range(11):
        f.b(0,.427,H+7.362+j*.031,9.161,.016,.019,FACES[j%7],'Cornice')
    for i in range(65):
        f.b((i-32)*.139,.438,H+7.522,.004,.006,.341,'Bole','Veneer joint')
    group('11 Stage / Flown arrays')
    for s in(-1,1):
        # Dark frames, turnbuckles, hanging line, individual speaker
        # grilles and pin plates at the two existing five-module stacks.
        x=X+s*7.29
        B(x,75.019,10.063,.822,.638,.053,'Zinc','Flying frame')
        for d in (-1,1):
            for t in (-1,1):
                r=x+.331*d
                p=75.019+.247*t
                C(r,p,10.113,.038,.116,'Alloy','Lug')
                R((r,p,10.154),(x+d*.176,p-.227,12.718),.011,'Tin','Grid chain',6)
                C(x+d*.176,p-.227,12.72,.033,.117,'Alloy','Thimble',8)
                R((x+d*.176,p-.227,12.72),(x+d*.176,p-.227,14.633),.015,'Alloy','Tie',7)
            for j in range(5):
                z=9.818-.346*j
                y=74.774+.0069*j
                B(x+d*.348,y,z,.062,.147,.266,'Lacquer','Cheek plate',(.092*j,0,0))
                for q in (-.097,.091):
                    R((x+d*.348,y-.099,z+q),(x+d*.348,y-.06,z+q),.012,'Tin','Coach bolt',6)
        f=F(x,74.69)
        for j in range(5):
            z=9.803-j*.348
            for i in range(27):
                u=(i-13)*.02193
                f.b(u,-.027,z,.008,.009,.237,'Mesh','Transducer grille')
            f.b(0,-.017,z-.105,.058,.008,.017,'Rivet','Data plate')
            f.b(0,-.016,z+.136,.668,.028,.018,'Lacquer','Top edge')
            f.b(0,-.016,z-.132,.668,.028,.018,'Lacquer','Bottom edge')
        rope([(x-s*.399,75.076,8.445),(x-s*.497,75.051,8.376),(x-s*.538,75.118,8.791),
             (x-s*.459,75.144,9.818),(x-s*.357,75.189,10.767),(x-s*.198,75.103,11.119),
             (x,75.125,11.712),(x-.264*s,75.411,12.37)],.013,'Lead','Speaker loom')

def chevron(f,z,w,t):
    # Real, paired book-matched veneer fields radiating from the centre of a
    # split oval push plate. Cut each leaf in four with the grain at ±42°.
    width=w*.5-.008
    centre=z+1.141
    shades=('Alder','Chestnut','Grain','Heart','Cedar','Grain','Chestnut','Alder','Cedar')
    bands=(0.,.169,.326,.495,.661,.822,1.002,1.193,1.371,1.565,1.858)
    def clip(poly,c,sign):
        def side(p):return sign*(p[0]*.903+p[1]-c)
        out=[]
        for p,q in zip(poly,poly[1:]+poly[:1]):
            a=side(p);b=side(q)
            if a>=0:out.append(p)
            if a*b<0:out.append(tuple(x+(y-x)*(a/(a-b))for x,y in zip(p,q)))
        return out
    for s in(-1,1):
        f.b(s*width*.502,t+.006,centre,width-.008,.012,2.254,'Dark','Lipped leaf')
        for d in(-1,1):
            quadrant=[(.005,.0006),(width,.0006),(width,1.128),(.005,1.128)]
            for i,(a,b)in enumerate(zip(bands,bands[1:])):
                pts=clip(clip(quadrant,a,1),b-.00075,-1)
                if len(pts)<3:continue
                path=[(s*u,centre+d*h)for u,h in pts]
                f.poly(path,t+.01,t+.017,shades[(i+3+(s*d<0))%len(shades)],'Veneer lay')
        f.b(s*(width*.5),t+.022,z+.101,width-.016,.02,.135,'Rail','Kickplate')
        for i in range(11):f.b(s*width*((i+.5)/11),t+.035,z+.102,.003,.006,.129,'Brass','Ribbed kick')
        f.b(s*(width-.173),t+.036,z+2.157,.289,.039,.058,'Bronze','Closer')
        f.b(s*(width-.173),t+.057,z+2.164,.281,.004,.036,'Brass','Face plate')
        f.r((s*(width-.072),t+.05,z+2.184),(s*(width-.369),t+.061,z+2.235),.009,'Tin','Link')
        # Two halves abut. Nothing bridges the meeting stile.
        for radius,height,off,m in [(.223,.151,.018,'Bronze'),(.215,.144,.027,'Rail')]:
            points=[(s*(.004+radius*sin(j*pi/14)),centre+height*cos(j*pi/14))for j in range(15)]
            f.poly(points,t+off,t+off+.009,m,'Brass push')
        for j in(-1,1):f.disc(s*.129,t+.037,centre+j*.079,.006,.002,'Brass','Countersunk',6)
    f.b(0,t+.022,z+1.146,.005,.006,2.251,'Dark','Meeting shadow')

def exitlight(f,z,t):
    # Cabinet, shroud, pictogram and narrow luminous marks.
    f.b(0,t,z,.366,.052,.165,'Rack','Emergency sign')
    f.b(0,t+.027,z,.317,.005,.126,'Teal','Green lens')
    f.b(.037,t+.032,z,.042,.003,.091,'Mint','Opening')
    f.disc(-.007,t+.032,z+.033,.012,.004,'Mint','Pictogram',9)
    for points in [[(-.016,-.029),(.007,.018),(.028,.003)],
                   [(-.03,.011),(.002,.019),(-.002,-.006),(.018,-.032)],
                   [(.076,0),(.129,0)],[(.099,.025),(.129,0),(.099,-.025)]]:
        f.line([(u,t+.035,z+v)for u,v in points],.0053,'Mint','Pictogram',6)
    for x in (-.111,-.075):
        f.disc(x,t+.03,z,.009,.004,'Mint','Status',8)

def undercroft():
    group('12 House / Rear sound position')
    # The low stage-facing black skirt is important to the silhouette.
    q=F(X,60.913,pi)
    q.b(0,-.035,M+.486,4.804,.067,.942,'Black','Sound desk cloth')
    for j in range(73):
        u=(j-36)*.065
        q.b(u,.001+.004*sin(j),M+.456,.026,.016,.881,'Mask','Gather')
    q.b(0,.018,M+.943,4.844,.094,.039,'Rack','Top line')
    for s in(-1,1):
        q.b(s*2.381,-.49,M+.476,.039,.943,.925,'Black','Side curtain')
        q.b(s*2.219,-.159,M+1.079,.302,.247,.238,'Rack','Nearfield')
        q.disc(s*2.22,-.034,M+1.072,.092,.017,'Rim','Nearfield',14,.086)
        q.disc(s*2.22,-.017,M+1.072,.047,.011,'Mesh','Cone',9)
    for i in range(6):
        f=F(X+(i-2.5)*1.193,56.527,pi)
        f.b(0,.159,10.068,1.161,.032,1.209,'Mirror','Booth window')
        f.b(0,.312,9.461,1.198,.074,.039,'Casing','Shadow')
        for j in range(4):
            f.b((j-1.5)*.102,.197,9.836,.068,.067,.008,'Panel'if (j+i)%3==0 else'Lens','Monitor reflection')
    for d in(-1,1):
        f=F(X+d*5.153,56.527,pi)
        f.frame(0,.274,U+2.287,1.597,.138,2.229,.086,'Teak','Control door')
        chevron(f,U+1.238,1.443,.199)
        exitlight(f,U+3.718,.199)

def sidewalls():
    group('12 House / Walnut doors and slats')
    # Model the folding return behind the black fins. Preserve the garden
    # side of the older brick screen and offset the back of its blind return
    # so that neither escape door, white column nor high slip is bricked up.
    W(-12.4725,-12.2435,55.44,56.434,.794,14.168,'BackStock','Garden return')
    W(-13.089,-12.4725,56.205,56.434,.794,14.168,'BackStock','Fold')
    W(-13.089,-12.86,56.434,61.508,.794,14.168,'BackStock','Side return')
    W(-12.795,-12.19,56.592,61.525,14.121,14.156,'Black','Joint')
    for s in (-1,1):
        for y,z,w in [(69.521,2.775,1.483),(66.965,3.247,1.347),
                      (62.162,M,1.355),(68.854,U,1.438),(59.121,U+1.248,1.438)]:
            extra=s<0 and y==66.965
            f=F(X+s*(10.606 if extra else 10.756),y,-s*pi/2)
            if extra:
                # Closed, as on the venue's reverse photograph. The fluted
                # acoustic backing and continuous envelope behind are kept.
                f.b(0,.021,z+1.26,w+.218,.128,2.615,'Mask','Closed recess')
                f.frame(0,.108,z+1.181,w+.182,.132,2.485,.091,'Chestnut','Outer door frame')
            exitlight(f,z+2.556,.176)
            for d in(-1,1):
                for j in(0,1):
                    u=d*(w*.5+.027+.051*j)
                    f.b(u,.192,z+1.161,.024,.018,2.325,'Amberwood'if j else'Veneer','Lining')
                f.b(d*(w*.5+.081),.202,z+2.309,.012,.011,.016,'Tin','Stop')
            if s<0 or y==59.121:
                chevron(f,z,w,.076)
            else:
                for r in(-1,1):
                    h=f.turn(r*(w*.5-.038),-.06,pi/2)
                    # Part-open leaves retain their exact path clearance.
                    h.b(-.344,-r*.042,z+1.97,.244,.027,.081,'Brass','Door closer')
                    h.b(-.453,-r*.052,z+1.121,.108,.009,.521,'Bronze','Handle plate')
                    h.b(-.606,-r*.055,z+1.12,.027,.012,.716,'Grain','Veneer line')
                    for k in range(22):h.b(-.023-k*.029,-r*.036,z+.098,.005,.011,.149,'Gold','Ribbed kick')
        for y in (60.311,66.14):
            x=X+s*10.55
            # Pale round nibs visibly interrupt the upper wall fins.
            z0=U+1.248 if y<61 else U+.131
            C(x,y,(14.51+z0)/2,.174,14.51-z0,'Ecru','Column',28)
            C(x,y,z0+.036,.184,.148,'Casing','Foot',23)
            C(x,y,14.421,.195,.158,'Pewter','Head',24)
    group('12 House / Black acoustic side panels')
    for s in (-1,1):
        # Vertically rebated sheets hanging above the lower slips and ending
        # clear of both escape doors. Leave the black fins exposed at the top.
        f=F(X+s*10.566,0,-s*pi/2)
        start=62.892
        n=58
        step=.211
        for j in range(n):
            y=start+(j+.5)*step
            base=U+1.211 if y<64.214 else U+max(.142,1.221-(y-64.214)*.584)
            if abs(y-68.854)<.959:base=U+2.792
            top=U+2.941+.207*cos(.409*max(0,y-68.13))
            if top<base+.127:continue
            u=-s*y
            m=('Rack','Rack','Casing','Rack','Rack','Rim','Rack')[j%7]
            f.b(u,-.003,(base+top)*.5,step-.005,.111,top-base,m,'Acoustic facing')
            f.b(u,.055,top-.053,step,.014,.017,'Lacquer','Rim')
            for z in(base+.117,top-.137):
                f.disc(u,.054,z,.009,.004,'Tin','Acoustic pin',6)
            if base+.298<U+1.462<top-.127:
                f.b(u,.059,U+1.462,step,.017,.073,'Rack','String')
                f.disc(u,.069,U+1.458,.009,.009,'Tin','Stud',6)
            f.r((u-step*.5,.081,top+.01),(u+step*.5,.081,top+.01),.014,'Rivet','Bullnose')
        # Upper gallery handrail with sloped lengths and landings.
        rail=[(63.511,U+2.113),(64.303,U+2.113),(65.126,U+1.691),(65.349,U+1.691),
              (66.214,U+1.068),(66.417,U+1.068),(66.787,U+.861),(67.805,U+.861)]
        f.line([(-s*y,.182,z)for y,z in rail],.024,'Gold','Wall rail',11)
        for y,z in rail:f.r((-s*y,.043,z-.082),(-s*y,.185,z),.013,'Rail','Bracket')


def nosings():
    group('13 House / Ash and brass tread edges')
    # Sightline-corrected stall rake. Keep the curved leading edge and
    # return the contrast nosings at the two perimeter gangways only.
    for j,z in enumerate(HEIGHTS):
        if j<2:continue
        y=70.665-.828*j+.533
        for s in (-1,1):
            start=.27*STALLS[j]+.08 if j<12 else 7.966
            a=start
            for i in range(5):
                b=start+(10.57-start)*(i+1)/5.
                f,w=fromline((X+s*a,y+.0212*a*a),(X+s*b,y+.0212*b*b))
                f.b(0,.034*s,z+.0062,w+.001,.059,.004,'Rail','Nosing')
                for t in (.014,.029,.045):f.b(0,t*s,z+.009,w+.001,.006,.003,'Tin','Grip')
                f.b(0,-s*.003,z-.018,w+.002,.011,.046,'Brass','Contrast')
                if j<6 and not i:
                    ur=s*(start+.035)
                    yr=y+.0212*ur*ur-.336
                    B(X+ur,yr,z+.011,.041,.601,.004,'Yellow','Vinyl edge')
                a=b
    for j in range(5):
        z=U+.312*j
        y=63.777-.937*j
        if j:
            for t,h in ((.555,z),(.904,z-.156)):
                B(X,y+t,h+.006,1.044,.06,.005,'Rail','Return')
                for q in (-.014,0,.014):
                    B(X,y+t+q,h+.01,1.044,.006,.003,'Tin','Grip')
        if j%2:continue
        for s in (-1,1):
            x=X+.524*s
            r=.116
            path=[(x,y-.403,z-.027),(x,y-.403,z+.846-r)]
            for i in range(1,9):
                a=pi/2*i/8
                path.append((x,y-.403+r*(1-cos(a)),z+.846-r*(1-sin(a))))
            for i in range(9):
                a=pi/2*i/8
                path.append((x,y+.398-r*(1-sin(a)),z+.846-r*(1-cos(a))))
            path.append((x,y+.398,z-.022))
            pipe(path,.024,'Gold','Formed handrail',13)
            for t in (-.403,.398):
                C(x,y+t,z+.017,.051,.034,'Brass','Foot',16)
                C(x,y+t,z+.039,.035,.017,'Gold','Collar',12)
                for d in(-1,1):C(x+d*.037,y+t,z+.035,.004,.006,'Tin','Stud',6)
        # Concealed row lights in the edge of each landing.
        for d in (-1,1):
            f=F(X+d*.578,y+.51,-d*pi/2)
            f.b(0,0,z-.058,.128,.033,.071,'Lacquer','Riser light')
            f.b(0,.018,z-.067,.094,.009,.023,'Honey','Diffuser')

def bridge():
    group('14 Roof / Catwalks and looms')
    for j in range(4):
        y=59.811+4.148*j
        B(X,y,12.813,21.134,.722,.083,'Rack','Access deck')
        for s in(-1,1):
            t=y+s*.347
            B(X,t,12.897,21.116,.028,.113,'Lacquer','Toe guard')
            for h,r in ((13.321,.016),(13.803,.023)):
                R((X-10.54,t,h),(X+10.54,t,h),r,'Zinc','Bridge rail')
            for i in range(15):
                x=X+(i-7)*1.473
                R((x,t,12.798),(x,t,13.802),.018,'Zinc','Upright')
                C(x,t,12.869,.029,.042,'Tin','Clamp',8)
                if i%3==1:
                    R((x,t,13.796),(x,t,14.552),.014,'Steel','Truss tie',6)
            for i in range(9):
                x=X+(i-4)*2.339
                q=[(x-1.169+.29225*k,t+.056*s,12.708-.217*sin(pi*k/8)**.734)
                    for k in range(9)]
                rope(q,.016,'Lead','Hook-up',6)
                B(x-1.169,t,12.703,.127,.107,.147,'Rack','Socket')
                B(x-1.169,t+.054*s,12.731,.034,.005,.026,'Casing','Switch')
            for i in range(7):
                x=X+(i-3)*2.764
                B(x,t,12.148,1.613,.092,.094,'Lacquer','Strip batten')
                B(x,t+s*.048,12.136,1.546,.019,.046,'QuartzLamp'if (i+j)%3==1 else 'Mirror','Work lamp')
                for d in(-1,1):
                    B(x+d*.766,t,12.138,.036,.135,.114,'Rim','End')
            if j==3:continue
            # A continuous access rail and black edge above each reflector.
            t=y+2.067+s*1.107
            xx=X-9.667
            for i in range(24):
                p=xx+.806*i
                h=lambda x:11.275+.058*((x-X)*.36)**2+.159*j
                R((p,t,h(p)+.157),(p+.806,t,h(p+.806)+.157),.026,'Rim','Cloud trim')
    group('14 Roof / Dead hung sound cabinets')
    # The photograph from row E shows a run of five black directional
    # cabinets between the second and third acoustic rafts.
    y=68.721
    for j in range(5):
        x=X+(j-2)*3.527
        z=11.064+.072*abs(j-2)
        for s in(-1,1):
            R((x+s*.253,y,z+.1),(x+s*.253,68.441,12.106),.021,'Tin','Hanger')
            B(x+s*.334,y,z+.116,.037,.325,.423,'Zinc','Yoke')
            R((x+s*.309,y,z),(x+s*.377,y,z),.029,'Steel','Pivot',9)
        B(x,y,z+.327,.701,.354,.056,'Rim','Hung frame')
        # Splayed pentagonal cabinet seen from the circle.
        f=F(x,y,-pi/2)
        f.poly([(-.195,z+.249),(.16,z+.249),(.263,z+.133),(.346,z-.144),
                (.266,z-.243),(-.165,z-.243),(-.239,z-.026)],-.305,.305,'Rack','Cabinet')
        for i in range(20):
            u=(i-9.5)*.028
            B(x+u,y-.306,z-.011,.015,.013,.279,'Mesh','PA grille',(-.291,0,0))
        for i in(-1,1):
            B(x,y-.304+i*.033,z-.009+i*.138,.57,.013,.016,'Tin','Grille edge')
        R((x+.356,y-.112,z+.16),(x+.398,y-.112,z+.16),.018,'Tin','Input')
        rope([(x+.397,y-.112,z+.16),(x+.429,y-.15,z+.019),
              (x+.464,y-.125,z+.114),(x+.493,y-.013,z+.359),
              (x+.476,68.436,12.13)],.008,'Lead','PA cable')

def acoustic_clouds():
    # Work on the measured 015 centres so all original hanging bars,
    # suspensions and downlights line up with this plaster skim. A dark seam
    # at the rim makes the curved profile readable against the fly space.
    group('14 Roof / Curved plaster reflectors')
    for j in range(3):
        y=61.878+4.148*j
        def z(u):return 11.275+.058*(.36*u)**2+.159*j
        f=F(X,y)
        for k in range(32):
            a=(k-16)*.606; b=a+.606; za=z(a); zb=z(b)
            zmin=-.013-(.001 if k%3==1 else 0.)
            f.poly([(a,za+zmin),(b,zb+zmin),(b,zb-.001),(a,za-.001)],-1.138,1.138,'Cloud','Float coat')
            for s in (-1,1):
                t=s*1.138
                f.r((a,t,za-.006),(b,t,zb-.006),.009,'Plaster','Rolled edge',8)
                f.r((a,t,za+.122),(b,t,zb+.122),.013,'Bullnose','Edge band',8)
            if k and k%8==0:
                f.r((a,-1.136,za-.014),(a,1.136,za-.014),.0035,'Pewter','Break',5)
            if k%3==1:
                for d in(-.777,.777):
                    x=X+.5*(a+b); h=.5*(za+zb)
                    C(x,y+d,h-.025,.081,.018,'Bullnose','Snoot',14)
                    C(x,y+d,h-.034,.071,.009,'Casing','Black rim',14)
                    C(x,y+d,h-.043,.059,.008,'QuartzLamp','Opal point',14)
    # The undersides of the central deck and high side slips.
    group('10 Circle / Ceiling shadow')
    for i in range(69):
        u=(i-34)*.241
        a,b=56.63,front(u)[1]-2.041
        B(X+u,(a+b)/2,U-.336,.24,b-a,.024,'Bullnose','Stalls soffit')
        if not i%5:
            B(X+u,(a+b)/2,U-.35,.011,b-a,.011,'Rim','Cover strip')
    for s in(-1,1):
        B(X+s*9.517,61.49,U-.34,2.347,9.753,.049,'Bullnose','Slips ceiling')
        for i in range(4):
            x=X+s*9.562; y=59.248+1.929*i
            B(x,y,U-.412,2.291,.102,.129,'Plaster','Cantilever')
            spot(X+s*9.916,y+.203,U-.362,.046,'Opal')

def build():
    acoustic_clouds()
    circle()
    portal()
    undercroft()
    sidewalls()
    nosings()
    bridge()

