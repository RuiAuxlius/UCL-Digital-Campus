"""West of Gower Street. Reading the lower-ground plan against the old wards.
Bays laid out from Burwell Architects 494 CRU 012–015. Plan +X is toward
the left in their drawing. Measured registration is approximate."""
from campus_api import area,camera,route,excavate
from geo import box as b,beam,cyl,prism,mesh,instance,prototype,label,sphere,group,torus
from math import *
from random import Random
rng=Random(4271)
H='25 Cruciform Hub / '
F=-2.46;G=.76;C=.515
PALETTE={'hubPaprika':'C64126','hubInk':'202123','hubStone':'D4CDC1','hubChalk':'F0EDE4','hubBirch':'AB8860','hubScreen':'B0CBCE','hubCrimson':'8A2530','hubBottle':'355961','hubStonewall':'947C69','hubPlum':'523A48','hubCoir':'523F37','hubGrey':'85878B','hubGraphite':'30353A','hubSlateCarpet':'56555A','hubSteel':'949EA2','hubDenim':'516480','hubOxide':'C36839','hubSpruce':'46604C','hubLinen':'E8D1AA','hubCard':'BCB9A7','hubRust':'94503C'}
def prepare():
    # Clear buried slabs and the former solid lodge, leaving the sculpted street front in place.
    excavate('01 Site / Datum',(-37.5,-151.,-5.,34.5,-84.72,.72))
    excavate('06 Cruciform / Entrance lodge',(-10,-111.,-1.,9.,-85.,.59))
    excavate('06 Cruciform / Entrance lodge',(-3.95,-92.16,-.26,3.85,-84.61,4.08))
    excavate('06 Cruciform / Entrance lodge',(-1.04,-85.3,-.27,.78,-83.3,3.08))
    excavate('06 Cruciform / Entrance lodge',(-3.74,-104.84,-.2,2.77,-91.1,4.13))
    excavate('06 Cruciform / Entrance lodge',(-6.98,-102.83,-.31,-2.,-96.87,3.62))
    excavate('06 Cruciform / Diagonal ward',(-36.4,-149.7,-.61,33.89,-85.2,.64))
    excavate('06 Cruciform / Diagonal ward',(-5.6,-106.88,-.44,-2.5,-96.7,2.9))
    excavate('06 Cruciform / Entrance lodge',(-5.6,-106.88,-.44,-2.5,-96.7,2.9))
def omit(group,name,mat,center,size):
    x,y,z=center
    if group.startswith('06 Cruciform / Entrance lodge') and abs(x)<1.19 and -84.2<y<-83.61 and z<3.07 and mat in ('brass','door'):return True
    return False
def wall(a,d,m='plasterWhite',z=F,h=C-F,th=.14,name='Partition',bv=.005):
    x,y=a;u,v=d
    b(name,((x+u)/2,(y+v)/2,z+h/2),(hypot(u-x,v-y)+.007,th,h),m,atan2(v-y,u-x),bv)
def chain(points,**kwargs):
    for p,q in zip(points,points[1:]):wall(p,q,**kwargs)
def xy(u,v):
    # Drawing 013 lower-ground registration, two controls at the lodge and west wall
    return (1051-u)*.0464-.54-(1650-v)*.00108, -84.-(1650-v)*.0464+(u-1051)*.00108
def plan(p,mat='plasterWhite',h=C-F,th=.175):
    pts=[xy(*t) for t in p];chain(pts,m=mat,th=th,h=h)
    if mat=='plasterWhite':chain(pts,m='hubGrey',th=th+.026,h=.091,name='Flush skirting')
def lamp(x,y,z,a=0,w=2.25):
    b('Linear diffuser',(x,y,z),(w,.062,.024),'opalGlow',a,.008)
    b('Recessed trim',(x,y,z+.02),(w+.056,.093,.023),'brushedMetal',a)
def study_chair():
    with prototype('Hub • study chair'):
        b('Felt seat',(0,0,.454),(.446,.457,.078),'hubGraphite',bevel=.03)
        b('Curved seat back',(0,-.205,.674),(.444,.064,.394),'hubGraphite',(.175,0,0),.026)
        for t in [-1,1]:
            for j in [-1,1]:beam('Splayed legs',(t*.215,.219*j,.018),(t*.174,.176*j,.442),.014,'brushedMetal',7)
            beam('Back support',(.195*t,-.167,.372),(.195*t,-.245,.75),.012,'brushedMetal',7)
    with prototype('Hub • monitor'):
        b('Foot',(0,0,.019),(.236,.19,.026),'brushedMetal',bevel=.008)
        b('Screen arm',(0,.023,.152),(.075,.048,.25),'brushedMetal')
        b('Unibody monitor',(0,0,.312),(.526,.051,.33),'hubInk',bevel=.012)
        b('Screen',(0,-.028,.331),(.497,.006,.26),'screenBlue')
        b('Silver strip',(0,-.028,.171),(.523,.008,.045),'brushedMetal')
        for j in range(4):b('Open document',(-.07,-.031,.39-j*.03),(.293-j*.018,.001,.015),'hubChalk')
        b('Slim keyboard',(0,-.235,.014),(.322,.132,.021),'brushedMetal',bevel=.006)
        for i in range(5):b('Keys',(0,-.28+.022*i,.027),(.295,.016,.004),'hubChalk')
        sphere('Mouse',(.217,-.235,.021),(.035,.054,.016),'hubChalk',8,4)
    for k in range(4):
        with prototype('Hub • stocked bay %d'%k):
            b('Back liner',(0,.141,1.09),(1.01,.037,2.18),'hubChalk')
            for side in (-.49,.49):b('Powdercoated gable',(side,0,1.092),(.027,.319,2.18),'hubChalk',bevel=.004)
            for row in range(7):
                z=.093+row*.341
                b('Shelf',(0,0,z),(.965,.319,.026),'hubChalk',bevel=.003)
                if row==6:break
                x=-.473
                while x<.418:
                    w=rng.uniform(.018,.054);h=rng.uniform(.207,.304);y=rng.uniform(-.045,-.002)
                    col=rng.choice(['hubBottle','hubInk','hubCrimson','hubPlum','hubGraphite','hubChalk','hubDenim','hubSpruce','hubLinen','hubRust','hubCard'])
                    b('Clinical reference',(x+w/2,y,z+.014+h/2),(w-.001,.218,h),col)
                    b('Spine mark',(x+w/2,y-.110,z+.061),(w*.887,.003,.036),'hubChalk')
                    if rng.random()>.6:b('Gilt title',(x+w/2,y-.11,z+h-.035),(w*.72,.003,.007),'brass')
                    x+=w
def entrance():
    group(H+'Gower Street • Waterhouse entrance')
    b('Weather mat',(-.13,-84.375,G-.071),(1.82,1.56,.142),'hubCoir')
    for x in (-.998,.772):
        b('Jamb',(x,-84.06,1.928),(.106,.196,2.31),'oakDark')
        b('Inward door leaf',(x,-84.56,1.886),(.077,.864,2.204),'oakMid',bevel=.012)
        b('Glazing bead',(x+(.043 if x<0 else -.043),-84.56,2.11),(.014,.638,1.43),'darkglass')
        beam('Brass pull',(x*.85,-84.825,1.49),(x*.85,-84.825,2.02),.018,'brass')
    b('Fanlight rail',(-.115,-84.06,3.032),(1.93,.14,.145),'oakDark')
    b('Threshold',(-.13,-83.492,.35),(1.8,.568,.70),'granite',bevel=.011)
    b('Top rise',(-.13,-83.286,.293),(1.8,.348,.586),'granite',bevel=.011)
    b('Lodge floor',(-.046,-88.1,G-.13),(7.91,7.7,.26),'terrazzo')
    b('Corridor floor',(-.49,-98.14,G-.127),(6.5,12.38,.254),'terrazzo')
    b('Lobby ceiling',(-.112,-88.09,4.02),(7.75,7.62,.122),'plasterWhite')
    b('Lodge gallery ceiling',(-.53,-98.22,4.071),(6.47,12.52,.122),'plasterWhite')
    for s in [-1,1]:
        wall((s*3.742,-84.65),(s*3.742,-91.54),'wallIvory',G,3.25,.16)
        wall((s*3.742,-84.65),(s*.98-.115,-84.65),'wallIvory',G,3.25,.16)
        wall((s*3.782,-91.78),(s*3.782,-92.74),'wallIvory',G,3.25,.16)
    for x in (-3.36,2.58):
        for y,t in [(-94.25,4.93),(-100.99,6.97)] if x>0 else [(-94.19,4.92),(-103.22,1.51)]:
            b('Painted gallery',(x,y,2.369),(.12,t,3.235),'wallIvory')
            for z in (.874,1.98,3.773):b('Rail',(x,y,z),(.181,t,.094),'oakMid' if z<3 else 'plasterWhite')
    for y in (-86.25,-90.01,-94.41,-98.6,-102.5):
        area('Entrance softbox',(-.35,y,3.87),145,3.23,1.94)
        for x in (-1.58,.97):lamp(x,y,3.96,pi/2,1.49)
    b('End wall',(-.37,-104.28,2.42),(5.87,.21,3.38),'wallIvory')
    b('Door to crossing',(-.29,-104.148,1.91),(2.52,.061,2.31),'oakDark')
    b('UCL fascia',(2.315,-90.93,2.56),(2.771,.043,.763),'ucl')
    label('Campus name','UCL   CRUCIFORM',(2.315,-90.888,2.555),.23,'inkwhite',(pi/2,0,pi))
    for x in (-2.53,2.21):
        b('Information desk',(x,-88.84,1.237),(2.73,1.03,.953),'oakLight',bevel=.024)
        b('Counter return',(x,-88.84,1.738),(2.79,1.1,.062),'hubStone',bevel=.023)
        instance('Hub • monitor',(x,-88.728,1.777))
    for y in (-93.02,-95.35,-97.68,-100.01,-102.34):
        b('University display',(2.48,y,2.47),(.04,1.422,1.145),'hubBottle')
        for k in range(7):b('Exhibition print',(2.455,y-.106,2.76-.081*k),(.016,.87-.04*k,.018),'hubChalk')
    label('Direction','Cruciform Hub   >',(-3.201,-95.09,2.393),.3,'ucl',(pi/2,0,pi*.5))
def stair():
    group(H+'Glazed stair • split flight')
    # Main axis lies in the old court, beside the historic link.
    cx=-4.588;top=-98.65;end=top-7.137;w=2.03
    b('Turn at foyer',(-4.754,-97.71,G-.138),(3.72,1.899,.276),'terrazzo')
    b('Inner edge',(-3.539,-98.047,.514),(.448,1.542,.54),'terrazzo')
    step=.301;rise=(G-F)/18.;y=top;z=G
    for num,(count,landing) in enumerate(((10,1.717),(8,0.))):
        sy=y;sz=z
        for i in range(count):
            z-=rise;y-=step
            b('Polished concrete tread',(cx,y+step/2,z-.069),(w,step+.013,.138),'concreteFine',bevel=.01)
            b('Contrasting edge',(cx,y+.032,z+.001),(w-.044,.032,.004),'brushedMetal')
            b('Riser',(cx,y+step-.025,z+rise*.5),(w,.055,rise+.014),'wallIvory')
        for side in (-1,1):
            x=cx+side*.922; ang=atan(rise/step)
            b('Plate stringer',(x,(y+sy)/2,(z+sz)/2-.16),(.092,hypot(y-sy,z-sz)+.17,.264),'brushedMetal',(ang,0,0))
            if side>0:b('Glass balustrade',(x,(y+sy)/2,(z+sz)/2+.414),(.021,hypot(y-sy,z-sz),1.08),'clearPane',(ang,0,0))
            beam('Brushed handrail',(x,sy,sz+.916),(x,y,z+.916),.029,'brushedMetal',12)
            for f in (0,.5,1.):
                h=z+(sz-z)*f;v=y+(sy-y)*f;beam('Newel',(x,v,h-.17),(x,v,h+.923),.021,'brushedMetal',10)
            if landing:beam('Landing rail',(x,y,z+.916),(x,y-landing,z+.916),.028,'brushedMetal',12)
        if landing:
            b('Resting platform',(cx,y-landing/2,z-.136),(w,landing,.273),'concreteFine',bevel=.014);y-=landing
    wall((-5.661,-106.9),(-5.661,-96.872),'hubInk',F,5.84,.046)
    b('Lined stair void',(-5.759,-101.181,.472),(.089,9.46,5.878),'hubInk')
    for k in range(98):
        y=-96.52-k*.108
        b('American white oak fin',(-5.507,y,.454),(.092,.064,5.833),'oakLight',bevel=.003)
    for side in (-1,1):
        x=cx+side*.824
        for y,z,Y,Z in [(top,G,top-3.01,G-10*rise),(top-3.01,G-10*rise,top-4.727,G-10*rise),(top-4.727,G-10*rise,top-7.135,F)]:
            beam('Guard rail',(x,y,z+.944),(x,Y,Z+.944),.033,'brushedMetal',12)
            for u in (0,.5,1):beam('Fixing',(x,y+u*(Y-y),z+(Z-z)*u+.944),(x+.119*side,y+u*(Y-y),z+(Z-z)*u+.823),.022,'brushedMetal',8)
    b('Stair head back',(-4.566,-96.68,2.134),(2.331,.114,3.084),'hubInk')
    for k in range(22):b('Back fin',(-5.7+.107*k,-96.79,2.13),(.055,.18,3.073),'oakLight')
    b('Frameless roof',(-4.585,-101.31,3.341),(2.27,9.39,.041),'clearPane')
    for k in range(7):b('Glazed roof shoe',(-4.596,-96.79-1.52*k,3.377),(2.34,.061,.082),'brushedMetal')
    for i in range(2):
        area('High glass court',(-4.5,-99.17-4.154*i,3.20),352,2.06,3.74,color=(.83,.922,1))
    area('Glass reveal',(-4.47,-105.11,.34),104,1.78,1.59)
    for y in (-99.64,-101.45,-103.26,-105.09):
        b('Structural glass',(-3.49,y,1.763),(.024,1.782,3.02),'clearPane')
        b('Glass retaining channel',(-3.491,y+.902,1.761),(.031,.04,3.071),'brushedMetal')
def desk(x,y,ang=0,count=4,pc=True,depth=1.25):
    def p(a,v,h):return (x+cos(ang)*a-sin(ang)*v,y+sin(ang)*a+cos(ang)*v,F+h)
    w=count*1.111
    b('Study bench',p(0,0,.735),(w,depth,.052),'wallIvory',ang,.015)
    for u in (-w*.45,w*.45):
        for v in (-1,1):b('Table frame',p(u,v*depth*.384,.356),(.059,.059,.712),'hubGrey',ang)
    b('Power rail',p(0,0,.811),(w-.051,.081,.104),'brushedMetal',ang)
    for i in range(count):
        for j in (-1,1):
            d=(i-(count-1)*.5)*1.11
            instance('Hub • study chair',p(d,j*(depth*.5+.272+rng.uniform(-.09,.078)),0),ang+(pi if j>0 else 0)+rng.uniform(-.087,.087))
            if pc:instance('Hub • monitor',p(d,.217*j,.761),ang+(pi if j>0 else 0))
            elif rng.random()<.59:
                b('Course reader',p(d,j*.345,.797),(.218,.283,.052),rng.choice(['hubPlum','hubBottle','hubOxide','hubCrimson','hubCard']),ang+.132,.006)
def booth(x,y,ang=0,w=3.4):
    def p(u,v,z):return x+cos(ang)*u-sin(ang)*v,y+sin(ang)*u+cos(ang)*v,F+z
    for side in (-1,1):
        b('Return cushion',p(side*.5*w,-.21,.411),(.57,1.1,.16),'hubPaprika',ang,.05)
        for k in range(7):b('Wraparound bolster',p(side*(w*.5+.19),-.31,.632+.246*k),(.214,1.456,.237),'hubPaprika',ang,.058)
    b('Upholstered plinth',p(0,0,.20),(w,.708,.40),'hubGraphite',ang,.045)
    b('Seat pad',p(0,0,.438),(w,.728,.127),'hubPaprika',ang,.048)
    for k in range(7):b('Upholstered roll',p(0,.294,.632+.246*k),(w,.223,.237),'hubPaprika',ang,.064)
    for t in (-1,1):
        b('Notebook',p(t*w*.245,-.812,.794),(.35,.228,.024),'hubGraphite',ang+.14,.008)
        b('Screen shell',p(t*w*.245,-.69,.901),(.351,.019,.224),'brushedMetal',ang+.14,.006)
        cyl('Ceramic cup',p(t*w*.245+.287,-.711,.816),.047,.119,'hubChalk',14,.054)
        cyl('Coffee',p(t*w*.245+.287,-.711,.876),.048,.002,'hubCoir',14)
        b('Cafe table',p(t*w*.245,-.733,.744),(w*.424,.735,.052),'hubStone',ang,.02)
        cyl('Table pedestal',p(t*w*.245,-.733,.361),.048,.729,'brushedMetal',10)
        cyl('Pedestal disc',p(t*w*.245,-.733,.022),.274,.039,'hubInk',18)
def reception():
    group(H+'Loans gallery • collection cases')
    # One continuous slab with an upstand on the boundary. The reserved service spaces are closed off.
    b('Foundation mat',(-1.0,-117.96,F-.14),(71.2,63.7,.278),'concreteFine')
    b('Interface carpet',(-1.,-117.96,F-.005),(71.1,63.63,.011),'hubSlateCarpet')
    # Leave the 2.1 m wide slot for both flights. Lantern edge aligns to the gallery.
    for x0,x1,y0,y1 in [(-36.64,-5.674,-150.,-85.9),(-3.491,34.6,-150.,-85.9),(-5.675,-3.49,-150.,-105.98),(-5.675,-3.49,-96.72,-85.9)]:
        b('Suspended rafts',((x0+x1)/2,(y0+y1)/2,C+.042),(x1-x0,y1-y0,.084),'plasterWhite')
    chain([(-36.3,-86.56),(34.1,-86.56),(34.1,-148.88),(-36.3,-148.88),(-36.3,-86.56)],th=.241)
    # Central welcome desk is on the line of old sash windows. Openings between cases extend towards the teaching wing.
    plan([(916,1064),(956,1064),(956,1174),(985,1174),(985,1068),(1112,1068)])
    plan([(1147,1133),(1147,1404),(1214,1404)])
    plan([(1278,1402),(1454,1402),(1512,1464),(1608,1464)])
    plan([(885,1436),(1021,1436),(1021,1543),(888,1543),(888,1481)])
    for k in range(8):
        x=-3.12+k*.947
        b('Reference service fascia',(x,-99.11,F+.493),(.946,.718,.986),'oakLight',bevel=.018)
        b('Toe recess',(x,-99.11,F+.06),(.884,.752,.112),'hubGraphite')
        b('Laminated worktop',(x,-99.11,F+.999),(.953,.793,.048),'hubChalk',bevel=.014)
        if k in (0,3,6):instance('Hub • monitor',(x,-99.095,F+1.025),pi)
        if k%3==0:instance('Hub • study chair',(x,-98.26,F),pi)
    wall((-3.54,-97.572),(4.16,-97.572),'wallIvory',F,C-F,.18)
    for j in range(5):instance('Hub • stocked bay %d'%(j%4),(-1.826+j,-97.841,F))
    b('Fascia',(.21,-97.781,F+2.51),(7.56,.098,.543),'hubCrimson')
    label('Hub identity','UCL   |   Cruciform Hub',(.21,-97.845,F+2.527),.323,'inkwhite')
    for x in (-3.02,.156,3.12,7.24):
        cyl('Mushroom stanchion',(x,-104.334,F+1.458),.114,2.93,'plasterWhite',24)
        for k in range(6):cyl('Flared capital',(x,-104.334,C-.19+k*.031),.117+k*k*.005,.035,'plasterWhite',20)
    for x in (.58,4.96,-2.218):
        for y in (-101.416,-106.651,-111.07):
            lamp(x,y,C-.035,.427,2.04)
    for x,y in [(1.76,-100.987),(-1.193,-106.171),(5.693,-105.245),(4.459,-112.8),(-1.83,-111.8)]:
        area('Loan gallery',(x,y,C-.09),249,4.98,4.4,color=(1,.901,.814))
    for j in range(5):
        x=-2.606+j*1.046
        b('Fin pedestal',(x,-109.31,F+.495),(.124,1.22,.99),'brushedMetal',bevel=.01)
        b('Reader',(x,-109.41,F+.984),(.158,.231,.034),'hubGraphite',bevel=.012)
        b('Glass fin',(x+.122,-109.38,F+.606),(.074,.56,.764),'clearPane')
    # Glass cases, timber backing, exhibits and labels along the diagonal study strip.
    for i in range(6):
        where=(6.4+i*1.15,-106.69-i*1.144)
        x,y=where
        ang=-pi/4
        def p(a,v,z):return (x+cos(ang)*a-sin(ang)*v,y+sin(ang)*a+cos(ang)*v,F+z)
        b('Museum plinth',p(0,0,.253),(1.593,.485,.506),'hubInk',ang,.006)
        b('Showcase',p(0,0,1.32),(1.542,.454,1.61),'clearPane',ang)
        for u in (-.79,.79):b('Post',p(u,0,1.353),(.047,.49,1.79),'brushedMetal',ang)
        for k in range(3):
            z=.521+.551*k;b('Glass shelf',p(0,0,z),(1.533,.443,.021),'brushedMetal',ang)
            for j in range(3):
                u=(j-1)*.459;h=rng.uniform(.189,.324)
                cyl('Porcelain form',p(u,0,z+h/2+.03),.079,h,rng.choice(['hubChalk','hubBottle','hubRust','hubLinen']),16,.096)
                cyl('Specimen neck',p(u,0,z+h+.048),.052,.076,'hubLinen',16)
                b('Caption',p(u,.206,z+.063),(.143,.021,.066),'hubChalk',ang)
        b('Cabinet light',p(0,0,2.174),(1.588,.484,.087),'opalWarm',ang)
    for i in range(4):
        instance('Hub • stocked bay %d'%i,(4.08+i*.71,-106.934-i*.71,F),-pi/4)
    booth(5.641,-100.25,.785,2.68)
    booth(-7.188,-101.967,pi/2,3.83)
def classrooms():
    group(H+'Ward range • teaching spaces')
    plan([(733,940),(601,1059),(327,1333),(290,1344),(390,1444),(481,1514),(500,1531),(500,1601),(740,1601),(740,1482)])
    plan([(772,992),(890,1100),(860,1127)])
    plan([(766,1168),(845,1243),(775,1302),(673,1199)])
    plan([(711,1294),(786,1359),(764,1381)])
    plan([(692,1385),(735,1426),(890,1335)])
    plan([(622,1326),(477,1472),(389,1380),(619,1150)])
    plan([(545,1178),(691,1037)])
    # Open polygonal cluster desks in the former ward.
    for i,(x,y) in enumerate([(25.32,-98.123),(21.87,-101.26),(18.67,-104.37),(15.55,-107.665)]):
        cyl('Collaboration hexagon',(x,y,F+.74),1.198,.064,'hubChalk',6)
        cyl('Central support',(x,y,F+.357),.155,.718,'hubGrey')
        for q in range(5):
            a=tau*q/5+.419
            vx,vy=cos(a),sin(a)
            instance('Hub • study chair',(x+vx*1.378,y+vy*1.378,F),a+pi/2)
            instance('Hub • monitor',(x+vx*.617,y+vy*.617,F+.78),a+pi/2)
        lamp(x,y,C-.034,.785,3.24)
        area('Computing suite',(x,y,C-.1),248,3.75,4.25)
    for i in range(2):
        x=12.845+i*1.261;y=-106.22+i*1.261
        desk(x,y,pi*.75,3,False,.81)
    for i in range(3):
        x=-10.03-i*5.35;y=-90.758
        for j in (-1,1):wall((x+j*2.58,-86.5),(x+j*2.58,-93.228),th=.15)
        wall((x-2.574,-93.2),(x+.81,-93.2),'clearPane',th=.029)
        wall((x-2.574,-93.2),(x+.81,-93.2),'brushedMetal',h=.081,th=.067)
        b('Writing board',(x,-86.7,F+1.575),(3.87,.058,1.429),'boardGreen')
        desk(x,y,pi/2,3,False)
        area('Seminar wash',(x,y+.12,C-.12),316,3.57,4.5)
        for v in (-1.475,1.475):lamp(x+v,y,C-.024,pi/2)
    for x,y in [(-10.14,-96.268),(-17.13,-96.12),(16.43,-93.3),(10.23,-96.92),(10.91,-103.64),(13.443,-108.572),(9.325,-110.93),(15.429,-113.17),(20.642,-115.27)]:
        area('Studios',(x,y,C-.113),300,4.126,4.26);lamp(x,y,C-.04,pi*.25,2.14)
    booth(20.37,-87.388,0,4.434);booth(14.5,-87.375,0,4.61)
    for x,y in [(15.412,-91.7),(20.751,-91.88),(18.168,-94.473)]:
        cyl('Round discussion desk',(x,y,F+.745),1.00,.068,'hubChalk',24)
        cyl('Single column',(x,y,F+.369),.116,.676,'hubGraphite',16)
        for k in range(5):instance('Hub • study chair',(x+1.31*cos(k*tau/5),y+1.31*sin(k*tau/5),F),k*tau/5+pi*.5)
def reading():
    group(H+'Quiet study • timber lantern')
    plan([(282,427),(506,649),(473,678),(354,554)])
    plan([(342,1302),(497,1179),(462,1127),(536,1031),(590,1058)])
    plan([(639,1030),(674,993),(773,919)])
    plan([(764,864),(645,799),(598,844),(523,766),(601,692),(661,762)])
    plan([(744,904),(906,740),(763,589),(930,428)])
    plan([(637,779),(552,783),(552,933),(666,933)])
    # Deep daylight reveals. The lower court is below street level.
    for k in range(18):
        y=-101.033-k*2.329
        b('Light well',(33.945,y,F+1.741),(.082,1.41,2.127),'opalGlow')
        for dy in (-.751,0,.751):b('Window bars',(33.855,y+dy,F+1.732),(.157,.084,2.21),'plasterWhite')
        b('Window sill',(33.796,y,F+.671),(.396,1.737,.078),'hubChalk')
        b('Transom',(33.867,y,F+2.08),(.16,1.623,.085),'plasterWhite')
        if k%3==1:
            area('Court fill',(33.645,y,F+1.776),99,2,2.25,(31.1,y,F+1.2),(.813,.91,1.0))
    for i,y in enumerate((-108.95,-112.24,-115.53,-118.82,-122.11,-125.4,-128.69)):
        desk(30.268,y,0,4,i in [0,1,4,5])
        for x in (28.317,32.321):lamp(x,y,C-.032,pi/2,2.5)
        area('Library indirect',(30.526,y,C-.141),254,4.22,2.71,color=(1,.933,.83))
        if i%2==0:cyl('Round columns',(27.329,y-1.554,F+1.485),.128,2.985,'plasterWhite',24)
    for i in range(4):
        x=24.161;y=-114.72-i*3.51
        desk(x,y,-.243-i*.111,3,False,.95)
        area('Bench wash',(x,y,C-.127),201,3.28,3.064)
    # Timber-lined raft, triangulated in plan, surrounding an opal light well.
    for j in range(128):
        y=-131.88+j*.196
        length=min(11.059,3.627+min(j,127-j)*.297)
        x=33.82-length*.5
        b('Acoustic shadow gap',(x,y,C-.031),(length,.196,.061),'hubCoir')
        b('Oak ceiling blade',(x,y,C-.113),(length,.096,.168),'oakLight',bevel=.006)
        if j%13==6:lamp(29.25,y-.065,C-.207,0,2.71)
    for x,y in [(24.7,-118.0),(24.3,-126.474),(29.956,-129.111)]:
        b('Roof lantern',(x,y,C-.219),(2.937,1.898,.028),'opalGlow',bevel=.009)
        for v in (-1,1):b('Lantern frame',(x+v*1.503,y,C-.204),(.09,2.036,.20),'hubInk')
        for v in (-1,1):b('Lantern frame',(x,y+v*.996,C-.204),(3.091,.09,.20),'hubInk')
    for k in range(10):
        instance('Hub • stocked bay %d'%(k%4),(18.471+k*.73,-121.462-k*.725,F),-pi*.25)
    for y in (-134.762,-105.11):booth(30.01,y,pi if y<-115 else 0,4.515)
    for x,y in [(28.912,-134.09),(30.723,-104.871),(20.11,-121.402),(20.787,-116.11),(26.34,-129.427)]:
        area('Reading nooks',(x,y,C-.228),215,3.523,3.15)
        lamp(x,y,C-.105,.45)
    # Suspended pendants
    for y in (-134.,-105.80):
        for x in (28.8,31.25):
            beam('Flex',(x,y,C-.1),(x,y,F+2.11),.008,'hubInk',6)
            cyl('Pendant light',(x,y,F+2.011),.259,.396,'opalWarm',24,.191)
def theatre():
    group(H+'Raked lecture theatre • lower level study')
    ox=-33.36;oy=-118.01
    for i in range(8):
        r=4.07+i*1.033;h=i*.111;n=9+i
        for k in range(n):
            a=-.941+(k+.5)/n*1.882;x=ox+r*cos(a);y=oy+r*sin(a)
            b('Raked deck',(x,y,F+h*.5-.03),(1.13,r*1.91/n,.074+h),'hubCoir',a)
            if k in (n//2,):continue
            b('Lecture seat',(x,y,F+h+.439),(.447,.52,.096),'hubCrimson',a,.031)
            b('Upholstered back',(x+.199*cos(a),y+.199*sin(a),F+h+.663),(.134,.52,.55),'hubCrimson',a,.039)
            b('Swing desk',(x-.392*cos(a),y-.392*sin(a),F+h+.716),(.251,.566,.049),'oakLight',a,.012)
            cyl('Seat post',(x,y,F+h+.209),.053,.452,'hubInk',8)
    b('Screen wall',(-34.501,oy,F+1.611),(.22,19.661,3.281),'oakDark')
    b('Lecture screen',(-34.35,oy,F+1.594),(.035,4.79,2.517),'plasterWhite')
    for j in range(2):
        b('Projection speaker',(-34.155,oy+(-1 if j==0 else 1)*3.53,F+2.122),(.286,.491,.816),'hubInk',bevel=.031)
    label('Lecture','UNIVERSITY COLLEGE LONDON',(-34.292,oy,F+1.66),.211,'ucl',(pi/2,0,pi*.5))
    for j in range(5):
        area('Banks of seating',(-27.721,oy+(j-2)*3.71,C-.12),185,5.,2.88)
        lamp(-27.71,oy+(j-2)*3.71,C-.067,0,4.712)
    chain([(-34.6,-104.791),(-20.2,-111.419),(-20.12,-122.94),(-34.6,-132.224)],m='oakMid')
def build():
    study_chair();entrance();stair();reception();classrooms();reading();theatre()
    camera(70,'Cruciform • from Gower Street',(9.12,-69.261,1.76),(-1.1,-91.1,6.257),23)
    camera(71,'Cruciform • oak and glass',(-4.525,-107.822,F+1.51),(-4.626,-100.46,.622),24)
    camera(72,'Cruciform • loans and objects',(1.767,-103.413,F+1.61),(.142,-98.92,F+1.38),22)
    camera(73,'Cruciform • quiet study',(27.875,-108.015,F+1.58),(31.093,-117.701,F+1.387),21)
    camera(74,'Cruciform • reading lamps',(27.544,-107.465,F+1.47),(30.46,-105.26,F+1.12),22)
    camera(75,'Cruciform • lower theatre',(-21.53,-115.99,F+2.385),(-33.919,-118.144,F+1.323),22)
    camera(76,'Cruciform • glazed descent',(-4.399,-97.399,G+1.63),(-4.656,-105.191,F+1.99),22)
    camera(77,'Cruciform • computers and lantern',(31.64,-123.867,F+1.64),(26.017,-119.461,F+1.3),23)
    route('Cruciform • lodge to collection',[(-.19,-80.86,1.62),(-.19,-82.1,1.67),(-.19,-82.896,2.039),(-.19,-83.66,G+1.61),(-.19,-87.2,G+1.61),(-.19,-96.71,G+1.61),(-.866,-97.714,G+1.61),(-4.53,-97.71,G+1.61),(-4.588,-98.65,G+1.61),(-4.588,-101.66,G+1.61-(G-F)*10/18),(-4.588,-103.377,G+1.61-(G-F)*10/18),(-4.588,-105.785,F+1.61),(-4.588,-107.576,F+1.61),(-2.54,-107.78,F+1.61),(.331,-107.056,F+1.61),(1.281,-102.382,F+1.61)])
    route('Cruciform • silent reading wing',[(27.736,-106.922,F+1.61),(27.736,-118.5,F+1.61),(27.736,-127.2,F+1.61),(27.736,-131.764,F+1.61),(30.0,-132.091,F+1.61)])
