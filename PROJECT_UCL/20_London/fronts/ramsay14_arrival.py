"""20 Maple Street. Six risers, screen, tiled passage and return into London."""
from ramsay14_parts import *

def yellow_brick(p,w,base,top):
    n=round((top-base)/.075)
    r=random.Random(round(1000*p.x))
    p.b(0,-.031,(top+base)/2,w,.061,top-base,'granite','Lime joint')
    for j in range(n):
        z=base+(j+.5)*(top-base)/n
        u=-w/2-.112*(j%2)
        while u<w/2-.005:
            l=max(u,-w/2); t=min(w/2,u+.225)
            if t-l>.013:
                m='plinth' if j<2 else r.choice(('sandB','sand','sand','sand','sandC','sand','sandB'))
                p.b((l+t)/2,-.009,z,t-l-.009,.035+r.uniform(-.006,.006),(top-base)/n-.009,m,'Stretcher',.002)
            u+=.225

def main_stair():
    group('01   Maple Street  •  steps, masonry and canopy')
    p=P(-4.722)
    h=(G-.017)/6
    for i in range(6):
        z=.017+(i+1)*h
        d=1.774-i*.286
        p.b(0,d-.143,(z-.039)/2,3.454,.286,z-.039,'deck','Concrete riser')
        p.b(0,d-.143,z-.022,3.458,.285,.043,'terrazzo','Tread',.005)
        p.b(0,d-.014,z-.029,3.466,.039,.057,'rubber','Nosing',.003)
        for a in range(3):p.b(0,d-.002-a*.0145,z+.001,3.452,.008,.003,'tar','Rib')
    # Right cheek and the taller buff brick return framing the end of the ramp.
    for s,w,d,b in [(1,.342,1.804,1.00),(-1,1.121,1.754,1.775)]:
        x=s*(1.729+w/2)
        p.b(x,d/2,(b-.022)/2,w-.08,d-.081,b+.022,'sand','Cheek')
        yellow_brick(p.sub(x,d),w,0,b)
        for u in (-1,1):
            yellow_brick(p.sub(x+u*w/2,d/2,u*pi/2),d-.018,0,b)
        p.b(x,d/2,b+.042,w+.056,d+.062,.084,'cream','Limestone coping',.005)
        p.b(x,d+.026,b+.009,w+.048,.014,.014,'soffit','Drip edge')
        if s>0:
            x=1.794
            p.rod((x,1.748,1.149),(x,.023,1.911),.034,'blue','Painted handrail',14)
            for u in (.025,.871,1.748):
                p.rod((x,u,b+.056),(x,u,1.911-.442*(u-.023)),.021,'blue','Return')
                p.post(x,u,b+.083,b+.102,.045,'blue','Foot flange')
        else:
            x=-1.647
            p.rod((x,1.68,1.116),(x,.061,1.876),.029,'rail','Black return',12)
            for u in (.295,1.533):
                z=1.876-.47*(u-.061)
                p.rod((x,u,z),(x,u,z-.088),.014,'rail')
                p.rod((x,u,z-.088),(x-.09,u,z-.088),.014,'rail')
    p.b(0,.979,3.834,4.073,2.447,.292,'white','Porch')
    p.b(0,.978,3.68,3.875,2.403,.029,'skim','Porch soffit')
    for i in (-1,1):
        p.b(i*1.969,1.054,3.673,.071,2.233,.052,'walnut','Edge batten')
        downlight(-4.722+i*1.127,-1.456,3.666,.152)
    # Position-specific letter sizes measured as fractions of the fascia.
    for q,w,street in ((p.sub(0,2.206),4.14,True),(p.sub(2.033,.947,pi/2),2.45,False),(p.sub(-2.033,.947,-pi/2),2.45,False)):
        q.b(0,0,3.87,w,.077,.389,'ink','Navy fascia',.003)
        q.b(0,.042,3.704,w,.013,.068,'gold','Ochre line')
        q.b(0,.036,4.068,w+.013,.048,.022,'tar','Capping')
        q.title(-w/2+.683,.04,3.899,'Ramsay Hall',.144,'vellum',.013,.006,1.19)
        if street:q.title(w/2-.225,.041,3.769,'UCL',.115,'gold',.012,.006)
    q=P(-7.24,-.048)
    board(q,2.404,.868,.284,'20 Maple Street','ink','vellum',.066)
    q.b(0,.02,2.277,.869,.009,.033,'gold','Lining')
    q=P(-7.157,-1.917,-.033)
    for i in (-1,1):q.b(i*.407,0,.611,.053,.073,1.204,'oak','Movable post',.004)
    for i,t in enumerate(('Welcome','to Ramsay Hall')):
        z=1.1-i*.25
        q.b(0,.068,z,1.271,.069,.228,'sap','Temporary welcome board',.008)
        q.title(0,.104,z,t,.12 if not i else .094,'paper',lim=1.193)

def flag(p):
    p.b(0,0,G+.051,.39,.37,.103,'rubber','Weighted foot',.016)
    p.post(0,0,G+.102,G+.381,.032,'rail')
    p.post(0,0,G+.261,G+1.947,.013,'rail')
    for a,b,m in ((0,.29,'cyan'),(.29,.475,'rose')):
        # A folded, tensioned fabric edge, with curved upper hem.
        div=6
        for i in range(div):
            l=a+(b-a)*i/div; r=a+(b-a)*(i+1)/div
            def pt(t,h):
                return p.p(t,.041*sin(11*t)+.025*h,G+(.72-.72*t+(.047*sin(11*t))) if h==0 else G+1.968-.269*(t/.475)**4)
            g.mesh('Fabric pennant',[pt(l,0),pt(r,0),pt(r,1),pt(l,1)],[(0,1,2,3)],'ra14'+m)
    for i,c in enumerate('UCL'):
        p.title(.142,.073,G+1.74-i*.224,c,.159,'white')
    for z in (G+.749,G+1.918):p.post(0,0,z,z+.039,.024,'nickel')

def foldgate(f,w,h,b=.054,m='blue'):
    f.frame(0,.001,b+h*.5,w,h,.064,.068,m,'Gate frame')
    n=round((w-.08)/.126)
    for i in range(n-1):f.b((i+1-n/2)*(w-.08)/n,0,b+h/2,.026,.03,h-.128,m,'Vertical steel pale')
    for i in (0,1):f.b(0,.014,b+h*(.294+.428*i),w-.127,.047,.051,m,'Intermediate rail')
    for i in (-1,1):
        f.rod((-w/2+.04,.039,b+(.5+i*.477)*h),(w/2-.04,.039,b+(.5-i*.477)*h),.019,m,'Diagonal brace')

def floorgrid(x0,x1,y0,y1,z):
    # Real shallow cast tiles. Seam runs across both halves of the passage.
    n=round((x1-x0)/.152); m=round((y1-y0)/.152)
    dx=(x1-x0)/n; dy=(y1-y0)/m
    sl(x0,x1,y0,y1,z-.071,z-.002,'bead','Grout')
    r=random.Random(282)
    for i in range(n):
        x=x0+(i+.5)*dx
        for j in range(m):
            y=y0+(j+.5)*dy
            mat=r.choice(('quarry','quarry','quarry','quarryB','quarryC','darkTile'))
            # The tile edges are sunk two millimetres into the mortar.
            g.mesh('Quarry tiles',[(x+u*(dx-.0035)/2,y+v*(dy-.0035)/2,z)for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))],[(0,1,2,3)],'ra14'+mat)

def porch():
    group('02   London  •  covered passage')
    p=P(-4.722)
    sl(-6.687,-2.706,-.058,10.391,-.06,G-.071,'deck','Passage floor')
    floorgrid(-6.674,-2.738,-.058,10.386,G)
    sl(-6.672,-2.651,-.064,10.392,3.64,4.032,'skim','Passage soffit')
    sl(-6.854,-6.635,-.031,10.392,.034,3.642,'skim','Passage wall')
    heel(P(-6.635,5.166,pi/2),10.392,G,'tar')
    for k in range(5):
        A.b(-6.634,-(.853+2.113*k),2.267,.005,.008,2.546,'pale','Form joint')
    for y in (0.,4.841,9.93):
        for a,b,r,m in ((G,3.141,.216,'warm'),(3.141,3.224,.217,'blue'),(3.224,3.554,.216,'warm'),(3.554,3.643,.223,'navy')):
            A.post(-3.254,-y,a,b,r,m,'Painted concrete pier',26)
    for y in (2.183,4.875):
        A.b(-4.716,-y,3.577,3.853,.039,.054,'rail','Transverse tie')
        for x in (-6.584,-4.971,-2.841):A.b(x,-y,3.572,.079,.088,.128,'rail','Plate')
    for y in (1.425,3.789,6.141,8.472):
        downlight(-4.862,y,3.639,.107)
    # The opening of the two end leaves is maintained throughout the tour.
    for x,s in [(-6.585,1),(-3.586,-1)]:
        A.post(x,-9.648,G,3.64,.044,'navy')
        for z in (G+.111,G+1.436,3.531):
            A.post(x,-9.648,z,z+.073,.059,'blue')
        foldgate(P(x,9.648,-s*pi/2).sub(s*.671),1.318,2.521,G+.033,'navy')
    # Curved blue end screens flank the opening. Stationary, simplified
    # return bars are kept on each side, clear of the central path.
    for x,s in [(-6.265,1),(-3.775,-1)]:
        f=P(x,9.763)
        f.post(0,0,G+.009,3.452,.044,'blue','End standard',14)
        for z in (G+.044,G+.954,3.336):
            for i in range(8):
                a=pi*i/8; b=pi*(i+1)/8
                f.rod((.307*cos(a),-.293*sin(a),z),(.307*cos(b),-.293*sin(b),z),.012,'blue','Curved guard')
        for i in range(9):
            t=pi*i/8
            f.post(.307*cos(t),-.293*sin(t),G+.044,3.387,.012,'navy','Panel upright',8)
        for j in range(9):
            z=G+.194+j*.216
            f.rod((0,0,z),(s*.331,.044,z),.014,'blue','Side bar')
    # Fixed strip across the top of the arch, away from the head clearance.
    p.b(-.316,-9.65,3.549,3.044,.078,.159,'navy','Transom')
    p.b(2.013,-5.16,.438,.156,10.472,.874,'stock','Kerb wall')
    p.b(2.017,-5.162,.902,.183,10.473,.067,'cream','Coping')
    for j in range(69):p.b(2.017,-j*.151,2.297,.028,.031,2.703,'blue','Railing')
    for z in (.999,2.194,3.587):p.b(2.017,-5.148,z,.064,10.404,.058,'blue','Continuous steel rail')
    flag(P(-6.227,.44,.196))
    flag(P(-2.994,7.126,1.184))
    # The neighbouring gate sits in what was once Hertford Place.
    sl(-2.654,.986,.024,13.697,-.126,.036,'grit','Service strip')
    sl(-2.658,.98,.012,11.573,3.742,4.054,'white','Service canopy')
    sl(-2.655,.981,11.576,13.718,.028,4.058,'stock','Service court')
    q=P(-.84)
    for s in (-1,1):foldgate(q.sub(s*.895),1.778,3.661)
    q.b(0,.014,1.887,.057,.094,3.719,'blue','Gate closing stile')
    board(q.sub(-.638,.041),2.367,.548,.243,'UCL','signal','white',.107)
    for y in (2.373,7.921):downlight(-.892,y,3.742,.101)
    # Covered walk outside the reception, beyond the inner gate.
    sl(-23.019,-2.679,10.388,14.216,G-.389,G-.073,'kerb','Raised court edge')
    sl(-23.019,-11.48,10.388,14.216,G-.074,G,'kerb','Raised court edge')
    floorgrid(-11.48,-2.679,10.388,13.868,G)
    sl(-11.48,-2.679,13.868,14.216,G-.072,G,'kerb','Edge')
    sl(-11.48,-3.445,10.369,13.728,3.735,4.021,'soffit','Overhang')
    A.b(-7.472,-13.638,3.948,8.065,.193,.423,'white','Edge beam')
    A.b(-7.472,-13.742,3.799,8.09,.047,.052,'steel','Fillet')
    for x in (-9.978,-7.962,-5.978):
        downlight(x,11.718,3.734,.124)

def ramp():
    group('03   Maple Street  •  western ramp')
    a,b=-24.172,-8.038
    def h(x):return G-(G-.078)*(x-a)/(b-a)
    def slope(x0,x1,d,w,l,b0,m,n):
        m0=atan2(h(x0)-h(x1),x1-x0)
        x=(x0+x1)/2
        g.box(n,(x,-d,h(x)+b0),((x1-x0)/cos(m0),w,l),'ra14'+m,(0,m0,0))
    slope(a,b,.999,1.358,.109,-.055,'steel','Galvanised ramp')
    for i in range(29):
        slope(a,b,.348+i*.046,.008,.009,.002,'zinc','Folded grid')
    for i in range(161):
        x=a+(b-a)*(i+.5)/161
        A.b(x,1.0,h(x)+.001,.012,1.312,.008,'bead','Grating')
    for d in (.331,1.674):
        for hand in (.594,.905):
            A.rod((a,d,h(a)+hand),(b,d,h(b)+hand),.022,'rail','Ramp rail',10)
        for i in range(10):
            x=a+(b-a)*i/9
            A.post(x,d,h(x)-.083,h(x)+.932,.033,'rail','Ramp stanchion',10)
            A.post(x,d,h(x)+.012,h(x)+.034,.064,'rail','Flange',10)
    A.b(-25.161,1.133,G-.102,1.978,2.224,.204,'deck','Raised landing')
    sl(-26.128,-9.454,-2.036,-1.718,-.083,.533,'buff','Retaining wall')
    sl(-26.165,-9.417,-2.063,-1.691,.533,.594,'cream','Coping',.006)
    sl(-26.141,-9.439,-2.05,-1.706,.012,.143,'plinth','Plinth')
    for i in range(121):A.b(-26.045+i*.137,1.878,1.097,.02,.023,1.009,'rail','Picket')
    for z in (.66,1.579):A.b(-17.811,1.878,z,16.512,.054,.056,'rail','Top rail')
    for x in (-26.072,-9.507):A.b(x,1.878,1.108,.074,.077,1.066,'rail','Post')

