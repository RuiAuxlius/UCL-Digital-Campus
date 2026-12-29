"""Gower Street | photographed joinery, lights and Portland surround.
All ornamental geometry is original. No image planes, alpha stencils or fonts
that need to resolve on the visitor's machine.
"""
from south15_parts import *

# Insets of the three equal leaves within one oak stile.
def fret(x,z):
    # Mid-rail centres 618 mm apart. Two cut arcs and two tracery cusps,
    # with a separate rolled bead catching light on the street face.
    a=.187
    for s in (-1,1):
        u=pi/2 if s>0 else -pi/2
        for r1,r2,y0,y1,m in ((.152,.197,-.022,.019,'rose'),(.151,.16,.018,.028,'edge'),
                (.185,.197,.018,.027,'wine'),(.149,.158,-.028,-.021,'bar')):
            crown(x+s*a,z,r1,r2,u,u+pi,y0,y1,m,'Pierced semi-circle',19)
        # Separate pointed spandrel above and below each opposing pair.
        for j in (-1,1):
            piece(x+s*.111,z+j*.209,x+s*.005,z+j*.115,.031,-.022,.02,'oak','Spandrel')
            piece(x+s*.089,z+j*.199,x+s*.008,z+j*.131,.007,.019,.026,'edge','Raised mitre')
        B(x+s*.204,0,z,.044,.046,.454,'rose','Recess stile',.003)
        B(x,0,z+s*.208,.427,.047,.04,'rose','Recess rail',.002)
        # Deep square mitred chamfer with darker inside line.
        for d0,d1,h,m in ((.017,.026,.216,'wine'),(.026,.035,.23,'edge'),(.034,.041,.238,'oak')):
            solid([(x-h,z+s*h),(x+h,z+s*h),(x+h+.012,z+s*(h+.012)),(x-h-.012,z+s*(h+.012))],d0-.006,d1,m,'Panel bead')
            solid([(x+s*h,z-h),(x+s*h,z+h),(x+s*(h+.012),z+h+.012),(x+s*(h+.012),z-h-.012)],d0-.006,d1,m,'Panel bead')
        for j in (-1,0,1):
            escutcheon(x+j*.147,.039,z+s*.276,.006,.004,'bolt','Clenched pin',8,.004)
            escutcheon(x+s*.267,.036,z+j*.151,.005,.004,'bolt','Clenched pin',8,.004)
    # Actual woven iron screen, left open to backlit views. Slightly
    # enlarged cells prevent moire in the walk-through.
    for j in range(-17,18):
        B(x+j*.0107,-.031,z,.0029,.0022,.383,'wire','Fly wire')
        B(x,-.033,z+j*.0107,.384,.0024,.0026,'umber','Weft')

def finial(x):
    z=2.143
    # Bronze palmette above a cast eye with lateral husks.
    crown(x,z+.024,.018,.025,0,2*pi,-.011,.014,'antique','Palmette eye',13)
    for s in (-1,1):
        solid([(x+s*k,z+t)for k,t in [(0,.043),(.041,.052),(.047,.087),(.016,.072)]],-.007,.008,'antique','Outer spray')
        solid([(x+s*k,z+t)for k,t in [(0,.056),(.028,.087),(.032,.123),(.011,.095)]],-.006,.009,'brass','Inner spray')
        piece(x+s*.009,z+.046,x+s*.031,z+.1,.005,.007,.016,'gilt','Rib')
        crown(x+s*.03,z+.023,.01,.016,0,pi,-.006,.01,'brass','Side volute',7)
    solid([(x-.012,z+.083),(x,z+.047),(x+.012,z+.083),(x,z+.145)],-.009,.013,'antique','Spear')
    piece(x,z+.044,x,z+.127,.006,.01,.019,'gilt','Reed')
    B(x,0,z+.004,.082,.031,.008,'brass','Shoulder',.0014)

def nail(x,z):
    escutcheon(x,.038,z,.027,.007,'bolt','Stud plate',13,.026)
    escutcheon(x,.045,z,.022,.011,'bronze','Rivet',12,.015)
    V(x,.055,z,(.013,.007,.013),'bolt','Rivet head',9,4)
    B(x,.062,z,.012,.0015,.0025,'iron','Slot')

def leaf(s):
    # Origin on hinge axis. An animator can close the gate just by rotating
    # the two instances to zero. The walkthrough always ships open.
    q=-s*.348
    for j in (-1,1):
        B(q+j*.298,0,1.083,.11,.079,2.064,'oak' if j>0 else 'wine','Stile',.004)
        B(q+j*.347,.001,1.083,.007,.082,2.064,'edge','Scribed edge')
        B(q+j*.242,.001,1.082,.009,.068,2.025,'bar','Stile rebate')
        B(q+j*.245,-.041,1.082,.014,.014,2.025,'rose','Back bead',.003)
    B(q,0,.143,.488,.078,.184,'rose','Kick rail',.003)
    B(q,0,2.056,.488,.077,.124,'oak','Head rail',.004)
    B(q,0,2.117,.705,.088,.032,'antique','Capping',.002)
    B(q,.003,2.14,.699,.072,.013,'brass','Capping bead',.002)
    B(q,-.042,.114,.68,.009,.12,'bolt','Heel plate',.003)
    for z in (.487,1.106,1.725):
        fret(q,z)
        for j in (-1,1):nail(q+j*.298,z)
    for z in (.796,1.415):
        B(q,0,z,.493,.078,.14,'oak','Lock rail',.003)
        B(q,-.04,z,.489,.013,.104,'rose','Mortise',.003)
    for z in (.18,.796,1.415,2.033):
        for j in (-1,0,1):nail(q+j*.298,z)
    for z in (.188,1.42,2.04):
        B(q+s*.114,-.048,z,.452,.015,.065,'bolt','Hinge strap',.003)
        for j in (-1,0,1):
            R((q+s*(.106+j*.16),-.053,z),(q+s*(.106+j*.16),-.068,z),.013,'bronze','Coach bolt',8,.009)
    for j in range(6):finial(q+(j-2.5)*.1095)
    if s==1:
        B(-.598,-.058,1.103,.109,.032,.163,'iron','Rim cylinder',.01)
        R((-.631,-.072,1.111),(-.631,-.084,1.111),.022,'brass','Cylinder',13)
        B(-.631,-.084,1.11,.0033,.003,.025,'ink','Keyhole')
        for z in (.854,1.012):
            R((-.615,-.03,z),(-.615,-.088,z),.012,'antique','Pull return',10)
        R((-.615,-.088,.853),(-.615,-.088,1.013),.013,'brass','Pull',12)

def oak(open_angle=pi/2):
    grp('02 | Oak leaves and grille')
    for s,key in [(-1,'North'),(1,'South')]:
        ident='SG15 '+key+' hinge'
        with g.prototype(ident):leaf(s)
        g.instance(ident,(s*.708,.445,0),-s*open_angle)
        for z in (.188,1.42,2.04):
            R((s*.709,-.444,z-.084),(s*.709,-.444,z+.087),.028,'bronze','Hinge barrel',13)
            for j in (-1,1):
                R((s*.709,-.444,z+j*.065-.006),(s*.709,-.444,z+j*.065+.006),.033,'brass','Collar',12)
            B(s*.742,-.442,z,.051,.166,.096,'bolt','Wall plate',.005)
        B(s*.742,-.294,1.428,.031,.057,2.781,'bar','Gate stop',.003)
    for j in (-1,1):
        B(0,-.427,2.604+j*.277,1.43,.036,.019,'iron','Transom frame')
        B(j*.709,-.427,2.604,.021,.036,.567,'iron','Transom frame')
    for j in range(-26,27):B(j*.0264,-.425,2.596,.004,.004,.554,'wire','Transom mesh')
    for j in range(-10,11):B(0,-.422,2.602+j*.0265,1.417,.004,.004,'wire','Transom mesh')


def rosette(x,z,lo=0,hi=2*pi,side=False):
    # The centre row has four whole rosettes, the boundary rows have
    # smaller half-rosettes and quarter ends that tuck into the reveal.
    if not side:
        escutcheon(x,-.218,z,.062,.036,'ashlar','Rosette ground',22,.06)
        escutcheon(x,-.186,z,.045,.015,'portland','Rosette bevel',22,.038)
        escutcheon(x,-.171,z,.026,.005,'groove','Recess',22)
        escutcheon(x,-.166,z,.023,.012,'pale','Eye',20,.018)
    for r1,r2,d0,d1,m in ((.05,.06,-.196,-.172,'pale'),(.046,.049,-.187,-.177,'drip'),
                            (.033,.041,-.184,-.164,'pale'),(.026,.03,-.174,-.163,'ashlar')):
        crown(x,z,r1,r2,lo,hi,d0,d1,m,'Reeded roundel',max(6,round((hi-lo)*3.8)))
    if side:crown(x,z,.002,.056,lo,hi,-.226,-.184,'ashlar','Cut terminals',12)

def fanlight():
    grp('03 | Stone grille')
    # A 1.176 m by .47 m openwork light under a rebated upper lintel.
    # 16 diagonals in two pitches, each with a bead and two fillets.
    a=.586;bottom=3.044;top=3.51;mid=.5*(bottom+top)
    B(0,-.342,2.973,1.455,.276,.158,'portland','Transom sill',.004)
    B(0,-.349,3.591,1.543,.281,.173,'ashlar','Transom head',.003)
    for s in (-1,1):
        B(.657*s,-.34,3.275,.149,.28,.47,'cool','Transom end',.002)
        B(.613*s,-.193,3.282,.035,.023,.521,'portland','Reveal')
        B(.593*s,-.199,3.28,.008,.018,.477,'ashlar','Return')
        B(0,-.195,3.276+s*.245,1.222,.024,.021,'pale','Reveal')
    for i in range(4):
        x=-a+(i+.5)*a/2
        for s in (-1,1):
            for j in (-1,1):
                xb=x+s*a/4;zb=mid+j*(top-mid)
                piece(x,mid,xb,zb,.065,-.315,-.219,'ashlar','Lattice')
                piece(x,mid,xb,zb,.042,-.223,-.204,'pale','Lattice fillet')
                for u in (-1,1):
                    R((x+.019*u,-.204,mid-s*j*.012*u),(xb+.019*u,-.204,zb-s*j*.012*u),.0054,'cool','Reed',7)
        rosette(x,mid)
    for i in range(5):
        x=-a+i*a/2
        rosette(x,bottom,pi/2 if i==4 else 0,pi/2 if i==0 else pi,True)
        rosette(x,top,pi*1.5 if i==0 else pi,pi*1.5 if i==4 else tau,True)
    for s in (-1,1):
        for i,(z,w)in enumerate(((2.762,.112),(2.787,.126),(2.812,.135),(2.845,.16),(2.885,.172))):
            B(s*(.786-w/2),-.348,z,w,.315,(.027,.026,.03,.046,.041)[i],('grey','pale','ashlar','pale','cool')[i],'Impost',.0026)
    # Open black recess in the upper part of the covered walk.
    B(0,-.715,3.302,1.615,.043,.656,'night','Light well')

def carving():
    grp('04 | Portland, frieze and lettercutting')
    # Outer square-moulded architrave and dadoed lower blocks.
    for s in (-1,1):
        B(s*.843,-.272,.165,.269,.798,.33,'grey','Dwarf block',.011)
        B(s*.844,.077,.331,.249,.102,.021,'ashlar','Scotia',.003)
        for j,(z0,z1) in enumerate(((.344,1.509),(1.513,2.287),(2.291,2.958),(2.962,3.748))):
            run(.838*s,-.271,z0,z1,.244,.644,['cool','ashlar','portland','cool'][j],'Dress jamb',.002)
        B(s*.859,-.396,2.69,.173,.783,1.944,'ashlar','Return')
        for d,x0,x1,m in ((.069,.72,.753,'pale'),(.057,.754,.817,'portland'),(.083,.817,.838,'ashlar'),
                          (.087,.839,.884,'portland'),(.101,.886,.899,'cool'),(.093,.9,.944,'ashlar'),(.111,.944,.964,'pale')):
            run(s*.5*(x0+x1),d-.025,.348,3.688+(x1-.716),x1-x0,.052,m,'Stepped stile',.001)
            if s>0:run(0,d-.029,3.688+(x0-.716),3.688+(x1-.716),2*x0,.06,m,'Stepped head',.001)
            # Square mitre continuation.
            solid([(s*x0,3.688+x0-.716),(s*x1,3.688+x1-.716),(s*x0,3.688+x1-.716)],d-.059,d+.001,m,'Mitre')
        for x,d in ((.766,.062),(.832,.084),(.898,.101)):
            R((x*s,d,.464),(x*s,d,3.68+x-.716),.0054,'cool','Fluting',7)
        B(s*.843,.073,.409,.184,.053,.023,'pale','Fillet',.002)
    B(0,-.29,3.787,1.932,.679,.219,'ashlar','Undercut lintel',.004)
    # inscription copied from the photographed portal, including V and stops
    from south15_lettering import inscription
    inscription()
    for s in (-1,1):
        B(.864*s,.0677,4.094,.038,.006,.228,'groove','Quirk')
        for i in range(5):
            B(.864*s,.077,4.006+i*.043,.023,.019,.017,'pale','Stop',.002)
    # Masonry face projects either side. Profile follows the real angled
    # interruption of the basement cornice at the inscription tablet.
    for s in (-1,1):
        x=1.102*s
        run(x,-.35,-.055,4.32,.297,.701,'grey','Relieving masonry')
        for j in range(12):
            z0=.294+j*.348
            run(x,.016,z0+.009,z0+.344,.284,.075,['ashlar','portland','cool','ashlar'][j%4],'Rustic reveal',.003)
        run(x,.005,.012,.296,.309,.086,'plinth','Granite foot',.005)
        B(s*1.335,.039,.147,.274,.279,.307,'grey','Rusticated return',.004)
        for j in range(11):
            z0=.3+j*.37
            run(s*1.356,.012,z0+.01,z0+.362,.293,.35,('cool','portland','ashlar')[j%3],'Return course',.004)
        # Metal rain conductor on the Anatomy reveal.
        for j,(h,d,m) in enumerate(((.038,.089,'grey'),(.036,.116,'pale'),(.07,.122,'ashlar'),(.031,.14,'pale'),
                                      (.083,.212,'portland'),(.02,.22,'grey'),(.043,.228,'flint'),(.016,.225,'lead'))):
            z0=4.288+sum((.038,.036,.07,.031,.083,.02,.043,.016)[:j])
            if s==1:run(0,d-.235,z0,z0+h,2.23+d,.476,m,'Portal crown',.002)
            run(1.395*s,d-.09,z0,z0+h,.36,.384,m,'Portal crown return',.002)
    for z0,z1,r in ((.16,.74,.026),(.741,4.478,.012),(4.478,5.03,.018)):
        R((1.683,.16,z0),(1.683,.16,z1),r,'copper','Conductor',11)
    for i in range(6):
        z=.445+i*.749
        R((1.683,.09,z),(1.683,.16,z),.014,'bronze','Clamp',8)
        R((1.683,.16,z-.013),(1.683,.16,z+.013),.024,'antique','Clamp',10)
    # Chiselled laurel over the end dentil on the Chadwick return.
    x=-1.74;z=4.282
    crown(x,z,.109,.136,0,2*pi,.161,.189,'clunch','Carved wreath',26)
    for i in range(22):
        a=i*tau/22
        for s in (-1,1):
            aa=a+s*.055
            tip=(x+(.12+.025*s)*cos(aa),z+(.12+.025*s)*sin(aa))
            xx=x+.115*cos(a-.12);zz=z+.115*sin(a-.12)
            solid([(xx,zz),(tip[0]+.012*sin(a),tip[1]-.012*cos(a)),(tip[0]-.012*sin(a),tip[1]+.012*cos(a))],.181,.207,'pale' if s>0 else 'ashlar','Laurel leaves')
    # Narrow lime runnels under coping and rust-coloured stone repairs.
    for i in range(71):
        x=RAND.uniform(-1.118,1.136)
        z=4.535;h=RAND.uniform(.008,.076)
        w=RAND.uniform(.002,.011)
        solid([(x-w,z),(x+w*.4,z),(x,z-h)],.213,.216,RAND.choice(('grey','drip','cool')),'Rainwash')


def hatch(x,d,w,t,z,nx,nz):
    B(x,d,z-.009,w+.045,t+.045,.018,'flint','Cover haunch',.004)
    B(x,d,z-.001,w+.018,t+.018,.009,'oxide','Cast rim',.002)
    B(x,d,z+.0038,w,t,.006,'drain','Recess')
    for i in range(nx+1):
        B(x+w*(i/nx-.5),d,z+.0079,.013,t,.006,'oxide','Cover grid')
    for i in range(nz+1):
        B(x,d+t*(i/nz-.5),z+.0085,w,.011,.006,'bronze','Grid')
    for s in (-1,1):
        B(x+s*(w*.5-.033),d,z+.009,.026,.061,.007,'iron','Lifting hole')
        B(x+s*(w*.5-.033),d,z+.012,.01,.035,.005,'black','Key')

def rail(x,d,u,f,n,spikes=False):
    dist=math.hypot(u-x,f-d)
    th=math.atan2(d-f,u-x)
    def p(i,z,j=0):
        return (x+i*(u-x)+sin(th)*j,d+i*(f-d)+cos(th)*j,z)
    g.box('Area curb',loc(*p(.5,.123)),(dist,.259,.21),M('grey'),th,.006)
    g.box('Coping',loc(*p(.5,.228)),(dist,.282,.045),M('mud'),th,.006)
    top=1.313 if spikes else 1.212
    for z,r in ((.33,.02),(top-.091,.017),(top,.023)):
        R(p(0,z),p(1,z),r,'iron','Area rail',9)
    for i in range(n+1):
        R(p(i/n,.218),p(i/n,top+.014),.024 if spikes else .031,'iron','Post',8)
        R(p(i/n,top-.057),p(i/n,top-.037),.034,'black','Collar',9)
        if spikes:
            for j in range(2):
                if i==n and j==1:continue
                a=(i+j*.5)/n
                if j:R(p(a,.221),p(a,top+.005),.013,'iron','Bar',7)
                R(p(a,top-.018),p(a,top+.044),.018,'iron','Neck',8)
                R(p(a,top+.044),p(a,top+.143),.022,'iron','Pike',8,.005)
        elif i<n:
            V(*p(i/n,top-.085,.034),(.048,.032,.048),'black','Cast roundel',11,5)
            R(p((i+.5)/n,.641),p((i+.5)/n,.763),.042,'lead','Spindle',11)
            for s in (-1,1):
                a=(i+.5+s*.446)/n;b=(i+.5+s*.05)/n
                R(p(a,.359),p(b,.755),.013,'iron','Diagonal',8)
                R(p(a,1.041),p(b,.646),.013,'iron','Diagonal',8)
            # Ring at the centre of each crossed panel.
            g.mesh('Railing rondel',[
                loc(*p((i+.5)/n+(.143+cos(tau*k/6)*.016)*cos(tau*j/18)/dist,.704+(.143+cos(tau*k/6)*.016)*sin(tau*j/18),sin(tau*k/6)*.016))
                for j in range(18)for k in range(6)],
                [(j*6+k,((j+1)%18)*6+k,((j+1)%18)*6+(k+1)%6,j*6+(k+1)%6)for j in range(18)for k in range(6)],M('iron'))

def pavement():
    grp('01 | Area railings and pavement')
    B(0,.828,-.053,2.79,2.41,.157,'seam','Paving bed')
    for j in range(5):
        d=.043+j*.471;cols=(-1.274,-.78,-.235,.415,1.27) if j%2 else (-1.274,-.616,.03,.69,1.27)
        for k,(x,u) in enumerate(zip(cols,cols[1:])):
            v=RAND.choice(('york','flag','tile','grit','buffstone'))
            B((x+u)/2,d,.0206+RAND.uniform(-.0008,.0009),u-x-.006,.466,.034,v,'York stone',.002)
    hatch(.256,.81,.471,.514,.04,13,14)
    hatch(-.447,1.589,.403,.308,.04,12,10)
    # A three-course flush connection to the 014 York flags. The outer
    # courses almost meet their 4 mm datum. The mature plane tree stays
    # outside the cut, at (-2.09,-3.416) relative to this threshold.
    B(0,2.749,-.013,2.486,1.233,.043,'seam','Street bed')
    for j in range(3):
        d=2.371+j*.397
        for i in range(4):
            B((i-1.5)*.619,d,.005-.005*j,.613,.391,.043,
              ('grit','grey','kerb','flag')[(i+j)%4],'Street joint',.002)
    # Threshold is a worn, continuous stone saddle, slightly recessed.
    B(0,-.309,.023,1.542,.375,.045,'grey','Worn saddle',.006)
    for j in (-1,1):
        x=1.243*j;d=1.949
        # Lower return rail against the pavement, terminating in paired
        # stone dies. Mouldings are stepped in both horizontal directions.
        for w,z0,z1,m in ((.537,-.023,.112,'grey'),(.489,.113,.203,'drip'),(.467,.202,1.128,'ashlar'),
                         (.481,1.128,1.174,'grey'),(.514,1.172,1.226,'cool'),(.522,1.225,1.276,'ashlar'),
                         (.543,1.272,1.317,'flint'),(.566,1.316,1.398,'grey'),(.493,1.394,1.423,'cool')):
            run(x,d,z0+.205*(z0>1.),z1+.205*(z1>1.),w,w,m,'Area pier',.005)
        # Four pitched weatherings over the die.
        g.mesh('Coping weathering',[(x+a*w,-d+b*w,z)for w,z in [(.252,1.624),(.113,1.669)]
                for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]],g.CUBE,M('ashlar'))
        for i in range(19):
            offset=RAND.uniform(-.193,.193)
            w=RAND.uniform(.002,.025);h=RAND.uniform(.021,.413)
            solid([(x+offset-w*.5,1.334),(x+offset+w*.5,1.334),(x+offset-.018,1.334-h)],
                   d+.233,d+.235,RAND.choice(('drip','cool','grey')),'Rain mark')
        # Lateral return bars directly visible between gate piers.
        rail(x,.16,x,1.773,5,True)
        for k in range(5):
            B(j*1.028,.379+k*.193,.046,.045,.087,.011,'moss','Joint growth',.004)
    rail(1.41,1.682,5.812,1.651,3)
    rail(-1.413,1.682,-1.719,1.682,2,True)

    # A short return joins the new lower ironwork to the surviving rail
    # facing Gower Street. The old rail and coping stop inside this square.
    rail(-1.719,1.699,-1.719,2.129,3,True)
    for z,h,t,m in [(.117,.228,.211,'grey'),(.846,1.409,.087,'black'),
                    (1.495,.066,.128,'iron'),(1.573,.067,.108,'black')]:
        B(-1.719,2.129,z,t,t,h,m,'Junction post',.004)
    R((-1.719,2.129,1.587),(-1.719,2.129,1.735),.069,'black','Corner pike',7,.007)
