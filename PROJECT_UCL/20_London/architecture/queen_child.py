"""Guilford Street. OSM 28226880. Study floor from the official self-guided library plan."""
from queen_support import *
F=Frame(657.741,700.844,-5.64,-1.82443)
K='60 Guilford Street / '
G=1.016;R=3.948;T=G+2*R;D=T+.774
S=F.sub(-6.339,5.397,G)
step=box(-8.044,5.396,-4.634,10.541)
plan=Polygon([(46.23,.01),(0.,0.),(-22.13,-.03),(-22.38,18.08),(-35.57,18.15),(-35.62,38.75),(-6.39,39.48),(2.52,36.82),(11.54,37.15),(14.51,18.05),(27.35,19.16),(26.56,25.17),(46.37,24.47)])
def exterior():
    g.group(K+'01 / Public forecourt')
    f=F
    paving(f,-22.267,46.245,-5.467,.183,'qsSand',1.584,.107)
    for a,b in ((-20.,-4.221),(4.074,27.851),(29.531,45.914)):
        rail(f,a,b,-1.114,1.142)
    # Recessed door underneath the name fascia. The street rises towards Queen Square.
    for j in range(6):
        y=-3.169+.318*(j+.5);h=.139+(G-.139)*(j+1)/6
        f.b(0,y,h-.199,6.019,.321,.398,'qsLead','Step')
        f.b(0,y-.112,h+.003,5.998,.042,.009,'qsSilver','Edge')
    block(f,-3.13,3.13,-1.266,.747,-.343,G,'qsSoft','Landing')
    for v in (-1,1):
        f.b(3.889*v,-1.509,.811,1.767,3.457,1.967,'qsLime','Stone pier')
        f.b(3.883*v,-1.446,1.847,1.831,3.613,.126,'qsSand','Capping')
        f.b(2.957*v,-.672,2.452,.346,.357,2.917,'qsSand','Column')
        for u in (-.234,.019,.29):f.b(2.958*v,-.871,2.879+u,.344,.091,.012,'qsLime','Joint')
        f.b(2.968*v,-2.163,2.431,.023,2.212,1.346,'clearPane','Balustrade')
        f.bar((2.968*v,-3.259,3.122),(2.968*v,-1.081,3.122),.046,.055,'qsSilver','Top rail')
        for y in (-2.332,-.926):
            f.b(2.776*v,y,3.693,.378,.327,.081,'opalGlow','Entrance light')
    f.b(0,-1.411,3.919,8.381,3.831,.331,'qsLight','Canopy')
    f.b(0,-3.321,4.069,8.379,.152,.841,'qsInk','Fascia')
    f.text('30 Guilford Street',-2.641,-3.408,4.001,.283,'qsLight')
    f.text('UCL',3.434,-3.409,4.001,.468,'qsLight')
    f.light('Canopy',(0,-1.748,3.67),127,4.92,2.32)
    directory(f,3.893,-3.259,1.323,1.562,'UCL',('Great Ormond Street','Institute of Child Health'))
    for v in (-1,1):
        f.curtain(v*1.968,.216,1.476,G,3.818,2,'qsSteel','clearPane')
        f.curtain(v*1.946,2.352,1.532,G,3.896,2,'qsSteel','clearPane')
        f.b(v*2.383,1.397,3.681,.723,1.963,.106,'opalGlow','Vestibule')
    for y in (.216,2.348):
        f.b(0,y,3.745,2.502,.142,.256,'qsSteel','Automatic door')
        for v in(-1,1):f.curtain(v*1.791,y+.125,1.195,G,3.683,1,'qsSteel','clearPane')
    # Along the kerb, an offset row of Sheffield stands at cycle parking.
    for i in range(13):
        x=16.418+i*.894;h=z(f,x,-4.639)+.105
        for u in(-1,1):f.c(x+.322*u,-4.36+u*.421,h+.387,.023,.773,'qsSteel','Bike stand',8)
        f.rod((x-.322,-4.781,h+.762),(x+.322,-3.939,h+.762),.024,'qsSteel')
        if i%3!=1:
            a=f.sub(x,-4.521,h,.919)
            for v in(-1,1):
                t=a.sub(v*.543,0,.355)
                for w,c in ((.332,'qsInk'),(.296,'qsSilver')):
                    old=None
                    for j in range(19):
                        p=(w*cos(tau*j/18),0,w*sin(tau*j/18))
                        if old:t.rod(old,p,.026 if c=='qsInk'else .008,c,'Rim',5)
                        if j%2==0:t.rod((0,0,0),p,.004,'qsZinc','Spoke',4)
                        old=p
            m=('qsBlue','qsRed','qsDark','qsOrange','qsInk')[i%5]
            for u,v in [((-.543,0,.355),(-.176,0,.736)),((-.543,0,.355),(0,0,.316)),((0,0,.316),(-.201,0,.846)),((0,0,.316),(.413,0,.731)),((-.176,0,.736),(.413,0,.731)),((.543,0,.355),(.364,0,.942))]:
                a.rod(u,v,.022,m,'Bicycle',6)
            a.b(-.213,0,.88,.214,.122,.071,'qsInk','Saddle')
            a.rod((.37,-.215,.93),(.37,.215,.93),.02,'qsInk','Handlebar',6)
    g.group(K+'02 / Guilford Street • porcelain panels')
    # The unused depth is retained at the rear. The lower stock-brick block to the left and
    # the deep western return follow the measured breaks in the OSM polygon and DSM.
    extrude(f,'Rear wing',plan.difference(box(-11.166,-1.416,46.81,20.037)),-2.891,18.209,'qsBuff')
    extrude(f,'Flank wing',plan.intersection(box(-7.781,17.631,46.801,40.021)),18.167,24.061,'qsRust')
    for x in(-21.324,-17.933,-14.542):
        for i in range(5):
            y=-.079;t=G+.969+i*3.517
            f.curtain(x,y,2.478,t,t+1.883,3,'qsLead','qsMirror',t+1.511)
            f.b(x,y,t-.039,2.631,.411,.113,'qsSand','Cill')
    block(f,-11.493,-11.223,-.18,18.151,-2.283,21.221,'qsBuff')
    block(f,45.921,46.259,-.077,24.131,-2.133,21.217,'qsLime')
    block(f,-11.291,24.572,17.615,18.013,-1.288,21.183,'qsBuff')
    block(f,24.544,46.071,19.76,20.177,-1.288,21.183,'qsBuff')
    block(f,24.514,24.696,17.58,19.858,-1.288,21.183,'qsBuff')
    block(f,-11.29,46.236,-.051,17.819,-1.631,G-.141,'qsBuff','Basement')
    block(f,36.463,46.071,.215,17.612,-.781,19.945,'qsSteel')
    for a,b in ((-11.317,-8.166),(2.691,36.532)):
        f.curtain((a+b)*.5,.181,b-a,G-.058,4.338,max(2,round((b-a)/1.47)),'qsWhite','qsMirror',3.827)
    f.curtain(-5.44,.165,5.455,G,4.388,4,'qsWhite','clearPane',3.79)
    block(f,-11.411,46.354,-.433,17.828,13.563,20.928,'qsSteel')
    block(f,-10.94,45.659,2.371,17.837,20.788,24.405,'qsZinc')
    for t in(4.268,8.277,12.801,16.87,20.876):
        f.b(17.474,-.404,t,57.531,.278,.144,'qsSilver','Sill track')
    # Green vitreous spandrels alternate with silver-framed windows.
    r=Random(2009);w=57.519/40
    for i in range(40):
        x=-11.331+(i+.5)*w
        f.b(x-w*.5,-.538,12.643,.073,.243,16.941,'qsSilver','Mullion')
        f.b(x-w*.5,-.665,12.643,.035,.026,16.941,'qsWhite','Cap')
        for j,(low,high) in enumerate(((4.288,8.282),(8.282,12.781),(12.781,16.869),(16.869,20.924))):
            h=low+1.478 if j!=1 else D+.233
            f.b(x,-.471,(low+h)/2,w-.067,.139,h-low,'qsTeal','Vitreous enamel')
            f.curtain(x,-.457,w-.017,h,high,1,'qsWhite','clearPane' if j<2 and x<36.48 else 'qsMirror',high-.493,th=.053)
            f.b(x,-.589,h,w-.028,.036,.046,'qsWhite','Transom')
            if i%5==2 or j==1 and i%3==1:roller(f,x,-.371,w-.153,high-r.uniform(.373,1.456),high-.04,'qsKhaki')
        f.curtain(x,.11,w,21.166,24.049,1,'qsZinc','qsMirror')
    f.b(17.464,-.063,21.068,57.717,1.425,.407,'qsLime','Coping')
    f.b(17.464,1.172,24.226,57.61,3.415,.397,'qsSilver','Coping')
    for j in range(3):air(f,-7.376+j*15.327,9.841,24.421,4)
    for i in range(8):
        for j in range(4):
            h=2.516+3.891*j
            f.curtain(-9.569+i*4.121,18.079,3.311,h,h+2.069,3,'qsSteel','qsMirror')
    block(f,-11.291,-11.042,-.437,1.4,4.12,21.192,'qsLime')
    block(f,46.014,46.288,-.427,1.4,4.114,21.175,'qsLime')
def foyer():
    g.group(K+'03 / Main reception and upper landing')
    f=F
    base=box(-11.278,-.237,36.573,17.747)
    extrude(f,'Entrance',base,G-.225,G,'terrazzo')
    block(f,2.703,36.472,.238,17.708,G,T-.145,'qsLime')
    block(f,-11.279,-8.242,.109,17.704,G,T-.126,'qsWhite')
    block(f,-8.242,2.821,10.621,17.623,G,T-.119,'qsWhite')
    block(f,-8.16,-8.061,2.546,10.658,G,T-.071,'qsLime')
    for j in range(2):
        floor=G+j*R;t=f.sub(0,0,floor)
        extrude(t,'Soffit',base.difference(step),R-.196,R,'qsWhite')
        a=t.sub(-6.339,5.397)
        stairs(a,R,up=j==0)
        a.b(0,5.117,2.851,2.53,.117,2.125,'qsBlue','Stair colour')
        a.text(str(j+1),0,5.033,2.953,.831,'qsWhite')
        t.b(-4.473,7.989,R*.5,.232,5.209,R,'qsWhite','Stair wall')
        fixtures(t,-8.2,.516,10.8,4.621,R-.247,4,2,109)
        t.b(-.271,10.552,2.151,3.793,.177,1.549,'qsBlue','Display')
        t.text('Institute of Child Health',-.273,10.446,2.296,.241,'qsWhite')
        t.text('Great Ormond Street',-.271,10.446,1.969,.194,'qsWhite')
        t.light('Lobby',(-.807,8.477,R-.414),161.,5.631,4.248)
        for k in range(3):poster(t,-3.842+.858*k,10.491,1.556,.723,.931,('qsRed','qsBlue','qsMoss')[k],seed=j+k+89)
        if j:
            t.b(-.112,1.256,1.887,5.728,1.795,3.841,'qsWhite','Return')
            directory(t,0,10.262,1.936,2.601,'Level 1',('Teaching rooms','Staff offices'))
        else:
            t.b(.129,7.268,.562,3.846,.933,1.132,'oakMid','Front desk')
            t.b(.119,7.231,1.127,3.968,1.106,.089,'qsLight','Desktop')
            t.place('QS | terminal',.174,7.296,1.179,pi)
            t.place('QS | seat 1',.196,8.163,.0,pi)
            for i in range(23):t.b(-1.616+.158*i,6.785,.565,.072,.054,1.081,'oakLight','Desk slat')
            t.b(.093,6.755,.723,1.951,.063,.566,'qsBlue','Sign')
            t.text('Reception',.093,6.719,.719,.213,'qsWhite')
            u=t.sub(2.674,4.824,.0,-pi/2)
            directory(u,0,0,1.67,2.147,'Guilford Street',('2   Library','1   Teaching','G   Reception'))
            t.b(-2.625,1.27,1.374,.174,2.088,2.764,'qsWhite','Lobby reveal')
            for i in range(2):poster(t.sub(-4.378,6.122+i*1.669,0,pi/2),0,0,1.623,.677,.947,'qsBlue',seed=i+13)
    w=f.sub(0,0,T)
    block(w,-8.177,-8.044,-.17,10.644,0,4.676,'qsWhite')
    block(w,-4.602,-4.412,4.491,10.716,0,4.676,'qsWhite')
    block(w,-8.133,-4.488,10.526,10.727,0,4.68,'qsWhite')
    fixtures(w,-8.052,.312,6.46,5.247,3.648,2,2,98)
    w.light('Upper landing',(-6.347,8.129,4.096),145,3.,3.747)
    w.b(-6.346,8.12,4.248,2.161,.417,.089,'opalGlow','Stair light')
    u=w.sub(3.429,2.577,.774,-pi/2)
    poster(u,0,0,1.351,.923,.928,'qsBlue','Child Health Library',seed=4)
    for j in range(5):
        w.b(-3.27+(j+.5)*.291,2.418,.1548*(j+1)-.144,.301,1.885,.288,'qsSoft','Library step')
        w.b(-3.217+j*.291,2.418,.1548*(j+1)+.003,.045,1.812,.011,'qsInk','Nosing')
    for v in (-1,1):
        w.balustrade(-3.248,2.421+.879*v,-1.811,2.421+.879*v,.031,.774,'qsSilver',False)
        y=2.421+.974*v
        w.b(-2.423,y,1.941,2.124,.146,3.876,'qsWhite','Reveal')
    block(w,-4.419,-1.45,3.375,10.717,0,4.68,'qsWhite')
    block(w,-4.419,-1.45,.025,1.438,0,4.68,'qsWhite')
    q=w.sub(-1.631,2.415,.774,-pi/2)
    q.glazeddoor(1.723,2.332,'qsSilver')
    q.b(0,0,2.634,1.954,.141,.429,'qsBlue','Name fascia')
    q.text('Library',0,-.088,2.611,.197,'qsLight')
    directory(w,-4.018,4.451,1.719,1.051,'Level 2',('Library','Group room'))


def reading():
    # The published diagram is read with its entrance on the left of this local frame.
    # Conversion of the drawing to a metric plan fits the width of the façade.
    g.group(K+'04 / UCL GOS ICH Library')
    f=F.sub(0,0,D)
    qx=lambda u:.054*(692-u)-1.616
    qy=lambda v:.051*v+.546
    main=box(-1.85,-.283,36.327,17.656).union(box(24.671,17.356,36.291,19.769))
    unit=box(qx(249),-.313,36.331,qy(208)).union(box(3.523,-.29,qx(249),qy(57)))
    service=box(qx(598),qy(88),qx(439),qy(179))
    back=box(qx(693),qy(295),qx(177),19.76)
    tail=box(qx(177),qy(372),36.451,19.847)
    ext=main.intersection(unit.union(back).union(tail))
    extrude(f,'Study carpet',main,-.573,0,'qsRug')
    extrude(f,'Upper return',ext.difference(box(4.008,-.5,16.354,3.729)),0,3.898,'qsWhite')
    f.curtain(10.186,3.377,12.391,0,3.223,9,'qsWhite','clearPane',2.712)
    for x in(5.444,8.518,13.375):roller(f,x,.094,2.612,2.347,3.083)
    f.light('Window wash',(10.149,1.463,2.856),334,10.336,2.783,colour=(.744,.874,1.))
    extrude(f,'Acoustic ceiling',main,3.126,3.421,'qsLight')
    for i in range(30):
        f.b(-1.647+1.291*i,9.003,3.118,.014,18.131,.026,'qsSilver','T bar')
    for i in range(29):f.b(17.381,.662+i*.644,3.117,37.957,.014,.024,'qsSoft','T bar')
    for y,Y in ((-.261,1.389),(3.407,16.112)):
        block(f,-1.884,-1.733,y,Y,0,3.882,'qsWhite','Corridor wall')
    block(f,34.441,36.317,9.841,19.691,0,3.533,'qsWhite')
    block(f,-1.877,3.566,-.14,1.362,0,3.865,'qsWhite')
    for x in (3.634,14.673,22.073):
        f.b(x,9.686,1.526,.327,.34,3.117,'qsWhite','Column')
    f.b(1.896,4.825,1.526,3.241,.17,3.117,'qsWhite','Return')
    for i in range(3):
        x=.968+i*.886
        for j in range(3):
            h=.372+j*.611
            f.b(x,4.571,h,.851,.425,.596,('qsRed','qsOrange','qsWhite')[j],'Lockers')
            f.b(x+.307,4.34,h,.076,.041,.11,'qsSteel','Latch')
    f.b(3.547,3.146,1.563,.154,3.407,3.124,'qsWhite','Entry return')
    # Entry jog in the official map. This short corridor opens to the long reading room.
    # Keep an open return against the outer wall of the lockers.
    for i in range(4):poster(f,4.286+i*.816,5.006,1.534,.699,.919,'qsBlue','GOS ICH',seed=i)
    # Staff office spans the central service spine, beyond the glazed counter.
    a,b=qx(598),qx(519);y,Y=qy(88),qy(179)
    block(f,a,b,y,Y,0,3.191,'qsWhite','Staff room')
    block(f,b,qx(439),y,y+.153,0,3.188,'qsWhite','Counter wall')
    f.b((a+b)/2,Y+.04,1.431,b-a-.612,.226,1.919,'qsLime','Bulletin board')
    for i in range(4):poster(f,a+.903+.794*i,Y+.174,1.606,.592,.826,'qsBlue',seed=i+105)
    x=qx(439)
    f.b(x,7.434,.559,.76,4.293,1.099,'qsCrimson','Enquiry desk')
    f.b(x,7.449,1.092,.796,4.381,.074,'qsWhite','Solid surface')
    f.b(x-1.093,Y-.194,.563,2.141,.627,1.107,'qsWhite','Return')
    # Clear side screen, worktop and small reading lamp.
    f.curtain(x-1.097,Y-.163,2.183,1.067,2.246,2,'qsSilver','clearPane')
    f.place('QS | terminal',x-.121,7.588,1.138,pi/2)
    f.place('QS | seat 0',x-1.327,7.464,.003,pi/2)
    v=f.sub(x+.389,7.446,0,pi/2)
    v.b(0,.109,.6,2.356,.164,.618,'qsLight','Service panel')
    v.text('Enquiry desk',0,.018,.621,.176,'qsBlue')
    v.b(0,0,2.427,2.41,.169,.438,'qsBlue','Overhead sign')
    v.text('Enquiry desk',0,-.101,2.447,.227,'qsWhite')
    for u in(-.831,.83):v.c(u,0,2.856,.008,.556,'qsSilver','Suspension',6)
    for i in range(2):
        a=f.sub(b+.064,6.36+i*1.074,0,pi/2)
        poster(a,0,0,1.639,.735,.938,'qsBlue' if i else 'qsMoss','Library',seed=85+i)
    for i in range(5):
        f.b(x+0.121,6.166,1.148+i*.009,.273,.191,.009,'qsLight' if i<4 else 'qsBlue','Leaflets',a=.068*i)
    for i in range(2):
        a=f.sub(x+.106,8.711+i*.403,1.139,pi/2)
        a.b(0,0,.164,.25,.067,.316,'qsBlue' if i else 'qsRed','Notice')
        a.text('UCL',0,-.043,.266,.066,'qsLight')
        for j in range(5):a.b(0,-.039,.063+.029*j,.188,.009,.007,'qsWhite','Rule')
    v.b(0,-.074,.599,2.351,.091,.498,'qsLight','Panel')
    v.text('Enquiry desk',0,-.125,.618,.185,'qsBlue')
    for i in range(3):
        f.place('QS | copier',14.079+i*.811,3.922,.004,pi)
    # A small planter and a rounded screen soften the end of the enquiry desk.
    a=f.sub(x+.073,5.862,1.121)
    a.c(0,0,.118,.081,.236,'qsWhite','Plant pot',12,.139)
    for j in range(14):
        r=.071+.022*(j%4);u,v=r*cos(j*1.21),r*sin(j*1.21)
        a.rod((0,0,.181),(u,v,.4+.058*(j%6)),.016,'qsMoss'if j%2 else 'qsLeaf','Leaf',5,.027)
    for i in range(6):
        a=f.sub(34.372,11.801+i*1.211,0,-pi/2)
        a.b(0,0,1.816,1.099,.081,1.869,'qsGlow','Frosted window')
        a.curtain(0,-.072,1.174,.843,2.813,1,'qsSilver','clearPane',2.239)
        a.b(0,-.087,.827,1.211,.263,.073,'qsWhite','Cill')
    # Central glazed study pod, with the red curved spandrel around the PC desks.
    x,y=qx(470),qy(213);r=1.727
    for j in range(21):
        a=-.026+j*pi/21;b=-.026+(j+1)*pi/21
        u,v=x+r*cos(a),y+r*sin(a);X,Y=x+r*cos(b),y+r*sin(b)
        if j in (13,14,15,16):continue
        f.wall(u,v,X,Y,0,2.721,.036,'qsCrimson' if j in(3,4,5,6,7,8)else 'clearPane','Curved study screen')
        for h in(.057,2.729):f.wall(u,v,X,Y,h-.051,h+.051,.087,'qsSilver','Frame')
        if j%3==0:f.c(u,v,1.364,.042,2.715,'qsSilver','Fin',8)
    for sign in (-1,1):
        f.b(x+sign*r,10.656,1.371,.048,1.957,2.764,'clearPane','Screen')
        f.b(x+sign*r,9.829,1.371,.066,.071,2.764,'qsSilver','Post')
    table(f,x,y-.214,2,pi/2,1,False,True,'qsWhite',.884)
    # The study table blocks and the two computer clusters follow the library diagram.
    for i,px in enumerate((634,582,531,407,355,304)):
        table(f,qx(px),qy(211),3,pi/2,1,True,True,'qsWhite',.806)
    table(f,qx(631),qy(132),4,0,1,False,True,'qsWhite',.83,active=True)
    table(f,qx(360),qy(133),7,0,0,True,True,'qsWhite',.829)
    table(f,qx(278),qy(133),6,pi/2,0,True,True,'qsWhite',.823)
    # A break in the books at the bottom of the drawing opens to the long computer suite.
    f.b(18.137,7.039,.006,8.509,6.828,.009,'qsCrimson','Computer area')
    for j in range(2):
        table(f,qx((128,79)[j]),qy(268),8,pi/2,0,True,True,'qsWhite',.798)
    table(f,qx(178),qy(238),3,pi/2,1,True,True,'qsWhite',.812)
    table(f,33.721,qy(284),9,-pi/2,1,True,False,'qsWhite',.793)
    f.b(29.735,15.187,.006,9.366,8.015,.009,'qsCrimson','Cluster carpet')
    # Full shelves at the long wall and right-angled returns.
    for x,n in ((-1.184,11),(9.733,9),(18.648,7)):
        stacks(f,x,15.327,n,0)
    for j,(tx,subject) in enumerate(((3.86,'Global Health and Development'),(14.326,'Paediatrics'),(21.673,'Allied Health'))):
        f.b(tx,15.298,2.309,5.896,.078,.401,'qsWhite','Subject')
        f.text(subject,tx,15.248,2.316,.17,'qsNavy')
    stacks(f,25.784,19.27,9,0)
    stacks(f,22.019,4.186,6,0,pi/2)
    stacks(f,21.376,3.722,4,0,pi)
    # The main white casework, fire-red pod and blue carpet are directly visible in
    # the self-guided tour. The landscape through the windows comes from geometry.
    for j in range(3):
        f.b(1.322,6.12+j*.57,2.942,.741,.408,.081,'opalGlow','Welcome strip')
    fixtures(f,-1.26,5.147,22.972,9.992,3.051,8,4,103,(.896,.934,1.))
    fixtures(f,22.892,11.394,11.521,7.62,3.043,4,3,118,(.92,.942,1.))
    f.light('Return',(.749,2.54,2.938),141,3.913,1.94)
    f.light('Counter',(12.623,5.126,2.966),186,4.521,2.284)


def path():
    p=[(-8.718,-4.452,z(F,-8.718,-4.452)+.107),(-2.386,-4.408,z(F,-2.386,-4.408)+.104),(-.609,-4.264,.109),
       (-.217,-4.058,.117),(-.029,-3.484,.119),(-.013,-3.184,.139),(0,-1.299,G),(0,.655,G),(0,3.409,G),
       (-.166,4.027,G),(-.773,4.329,G),(-1.642,4.371,G),(-5.867,4.159,G),(-6.807,4.278,G),(-7.079,4.468,G)]
    for j in range(2):
        u=G+j*R;h=u+R*.5
        if j:p.extend([(-5.479,4.398,u),(-5.687,4.094,u),(-6.03,4.003,u),(-6.677,4.003,u),(-7.029,4.14,u),(-7.189,4.491,u)])
        p.extend([(-7.192,5.315,u),(-7.192,5.526,u+R/24),(-7.19,8.716,h),(-7.185,9.274,h),(-6.949,9.59,h),
         (-6.646,9.71,h),(-6.061,9.71,h),(-5.73,9.59,h),(-5.494,9.26,h),(-5.489,8.84,h),(-5.489,8.667,h+R/24),
         (-5.489,5.473,u+R),(-5.491,5.058,u+R)])
    return p+[(-5.461,3.141,T),(-5.274,2.736,T),(-4.855,2.442,T),(-3.349,2.403,T),(-1.899,2.403,D),
       (-1.331,2.418,D),(-.625,2.563,D),(-.386,3.147,D),(-.441,4.123,D),(-.684,4.738,D),(-.785,8.288,D),(-.788,13.676,D),
       (-.566,14.058,D),(.073,14.229,D),(5.971,14.233,D),(10.116,14.306,D),(13.214,14.386,D)]
def views():
    F.shot(600,'Guilford Street • Institute of Child Health',(-15.874,-14.983,1.958),(7.126,0,10.376),17.3)
    F.shot(601,'30 Guilford Street',(-3.566,-9.698,2.202),(.085,.304,3.092),22)
    F.shot(602,'GOS ICH • reception',(-1.738,3.393,G+1.573),(.612,7.419,G+1.692),18)
    F.shot(603,'GOS ICH • second floor',(-5.048,2.371,T+1.625),(-1.311,2.477,D+1.234),18)
    f=F.sub(0,0,D)
    f.shot(604,'GOS ICH • study pod',(.083,14.493,1.592),(11.458,11.613,1.338),21)
    f.shot(605,'GOS ICH • the reading room',(19.481,14.416,1.727),(9.724,10.253,1.363),19)
    f.shot(606,'GOS ICH • enquiry point',(13.757,9.847,1.711),(11.283,7.424,1.267),17)
    f.shot(607,'GOS ICH • cluster PCs',(24.059,14.246,1.608),(30.994,16.379,1.366),18)
    f.shot(608,'GOS ICH • book collection',(4.148,14.275,1.548),(11.731,15.133,1.248),27)
    F.shot(609,'GOS ICH • green spandrels',(38.401,-15.891,3.043),(15.638,.646,9.811),17.5)
    F.walk('Guilford Street • Institute of Child Health and library',path())
    f.walk('Child Health Library • shelves, study pod and PC cluster',[(13.214,14.386,0),(18.183,14.316,0),(21.837,14.191,0),
        (23.471,14.332,0),(24.415,14.56,0),(26.721,14.942,0),(27.087,15.553,0),(27.092,16.469,0),
        (27.093,17.77,0),(27.616,18.257,0),(28.871,18.446,0),(31.878,18.46,0)])
def build():
    exterior();foyer();reading();views()

