"""Royal Free Hospital Medical Library. Independent reading environments.

Scope: library-only threshold, ground and first floor study spaces. Furniture
and partitions are constrained by room photos, the UCL room catalogue and a
2019 account of the first-floor landing. Neither a hospital nor a survey.
"""
import math,random
from math import pi,tau,sin,cos,hypot,atan2
from l06_joinery import (F,kit,materials,perimeter,desk,seat,pc,printer,sockets,ceiling,
          diffused,vent,tiles,entrance,shelf,seq,curve,placard,pedestal_fan)

TITLE='Royal Free Hospital Medical Library'
ZH='皇家自由医院医学图书馆 · 阅览层与研讨室'
ADDRESS='Rowland Hill Street, Hampstead, London NW3 2PF · library Ground and First'
LONLAT=(-.16629,51.55298)
DATUM='Royal Free library only. Ground-floor threshold z=0. First study level +3.168 m, estimated. Origin is local, location is a postcode centroid.'
PALETTE,STYLE=materials('L10',{
    'Rug':'817666','Rug2':'847868','Rug3':'83796b','Wall':'efe8d4','Soft':'faf6ee',
    'Maple':'e9cfad','Cut':'cba988','Duct':'54504c','Oak':'a37146','Seat2':'252427',
    'DarkRed':('91433a','paint'),'BayRed':('87332c','fabric'),'QCarpet':('6b747c','carpet'),
    'Guard':('435565','metal'),'Warm':('ab8248','metal'),'Tread':('7b7467','rubber'),
    'PodFrame':('555359','metal'),'Iris':('447993','paint'),'Eggshell':('f3f1e6','paint'),
    'Art0':('8d9da1','paper'),'Art1':('b19675','paper'),'Art2':('715954','paper'),
    'Art3':('d6c9ac','paper'),'Art4':('393b40','paper'),'Art5':('726b55','paper'),
    'Art6':('aa6a4b','paper'),'Art7':('606673','paper'),'Art8':('b28b76','paper'),
    'Lightbox':('ebf2fc',('light',2.15)),'Portal':('44515d','metal'),
    'Plinth':'d3ccbb','Tube':('fff7e8',('light',2.42))})
X=11.84
Y=19.3
Z=3.168
H=2.821
A=5.2
T=.277
R=Z/18
B=A+9*T
C=B+1.294
E=C+9*T
RAILS=.991
YQ=12.10
YS=14.163
MEET=((-5.888,5.806),(-.141,5.688),(5.966,6.526))
ROUTES=['L10 • From the library entrance to Pod A',
        'L10 • Up to Meeting Room 1',
        'L10 • Through the book collection to a lamplit desk']
LOOK_END={ROUTES[0]:(11.605,2.774,1.264),ROUTES[1]:(-6.555,19.21,Z+1.633),
          ROUTES[2]:(-7.868,7.193,.883)}

def lectern(q,double):
    q.rnd('Podium cap',0,-.009,1.018,1.086,.62,.043,.041,'Duct',.003)
    q.b('Equipment',0,.03,.513,.899,.494,.954,'Wire',.005)
    q.b('Toe recess',0,.029,.036,.831,.439,.072,'Trim',.003)
    q.b('Sliding door',0,-.221,.51,.863,.016,.91,'Steel',.002)
    for x in (-.261,-.168):
        q.b('Handle lug',x,-.253,.73,.011,.064,.011,'Polish',.001)
    q.b('Pull',-.214,-.278,.73,.116,.014,.012,'Polish',.002)
    for i in range(9):
        for j in range(3):
            x=-.283+.071*i;z=.93-j*.024
            q.tube('Slot',(x,-.229,z),(x,-.231,z),.0067,'Trim',6)
    q.ins('Desktop active',-.123,.023,1.041,0,.846)
    q.b('Teaching screen stand',.341,.073,1.162,.028,.046,.245,'Steel',.002)
    q.b('Preview',.341,.037,1.309,.157,.033,.217,'Frame',.004,(-.218,0,-.312))
    q.b('Preview panel',.338,.019,1.316,.136,.005,.18,'Monitor',.002,(-.218,0,-.312))
    if double:
        q.b('Control deck',.333,-.132,1.056,.246,.166,.034,'Mask',.004)
        for j in range(4):
            q.b('Selector',.286+j*.034,-.154,1.077,.021,.017,.007,'Pearl' if j!=1 else'Cyan',.002)
    q.path('Cable',curve((.237,.016,1.123),(.828,.285,.811),(.411,.364,.394),(.785,.462,.017)),.006,'Lead')

def small_lamp(f):
    f.rnd('Switched base',0,0,.021,.132,.095,.041,.019,'Art4',.003)
    f.b('Front strip',0,-.048,.026,.105,.005,.023,'Steel',.001)
    for x in (-.026,.025):
        f.b('USB port',x,-.051,.026,.014,.002,.006,'Mask')
    f.b('Foot',0,0,.137,.023,.023,.224,'Polish',.002)
    f.path('Lamp neck',curve((0,0,.244),(-.01,0,.415),(-.056,-.107,.478),(-.164,-.129,.481)),.009,'Trim')
    f.b('Reading light',-.221,-.129,.483,.21,.041,.028,'Steel',.005)
    f.b('Reading light opal',-.221,-.129,.468,.187,.024,.003,'Tube')
    f.col('Switch',-.03,-.011,.042,.009,.003,'White')
    f.path('Lead',curve((.011,.038,.018),(.056,.064,.008),(.071,.061,.002),(.076,.077,0)),.0022,'Lead',6)

def studybench(f):
    desk(f,1.209,.697,m='Maple',mode='four')
    f.b('Divider',0,.326,.847,1.194,.033,.244,'Plinth',.003)
    f.b('Acoustic panel',0,.304,.864,1.18,.011,.188,'QCarpet',.002)
    f.b('Housing',-.343,.233,.752,.288,.117,.036,'Pearl',.003)
    for x in (-.414,-.286):
        f.b('Outlet',x,.234,.772,.09,.086,.004,'White')
        for u,v in ((-.013,-.009),(.013,-.009),(0,.016)):
            f.b('Outlet detail',x+u,.234+v,.776,.007,.005,.004,'Frame')
    f.ins('Anglepoise',.39,.221,.731)

def studybank(f,n,seed):
    rr=random.Random(seed)
    for i in range(n):
        y=(i-(n-1)/2)*1.213
        for j in (-1,1):
            q=f.at(j*.351,y,0,pi/2*j)
            q.ins('Charging desk')
            q.ins('Reader',rr.uniform(-.12,.065),-.744+rr.uniform(-.097,.047),0,pi+rr.uniform(-.19,.18))
            a=rr.random()
            if a>.69:q.ins('Reading',.013,-.008,.732,-.081)
            elif a>.43:q.ins('Pad',.018,-.053,.732,-.124)
            if a>.59:q.ins('Monograph '+str((i+2)%6),-.337,-.048,.732,.065)
    for y in (n*1.213*.5,-n*1.213*.5):
        f.b('Slab end',0,y,.461,1.371,.026,.843,'Plinth',.004)
        f.b('Kick strip',0,y,.076,1.361,.029,.079,'Satin')

def symons(f,j):
    """Painted relief in the documented picture position. Fictional composition."""
    rr=random.Random(507+j*584)
    w,h=2.884,.947
    f.b('Varnished frame',0,-.026,0,w,.052,h,'Art2',.009)
    for s in (-1,1):
        f.b('Gold line',0,-.054,s*(h*.5-.031),w-.032,.009,.01,'Warm',.002)
        f.b('Gold line',s*(w*.5-.031),-.054,0,.01,.009,h-.062,'Warm',.002)
    f.b('Canvas',0,-.056,0,w-.119,.01,h-.12,'Art0' if not j%2 else 'Art3')
    # Architectural silhouettes rather than reproductions of the paintings.
    for i in range(5):
        f.b('Distant light',-.84+.41*i,-.062,.291+rr.uniform(-.06,.06),.616,.003,.027,'Art3')
    for i in range(23):
        x=-1.303+i*.1187
        z=rr.uniform(-.027,.236)
        f.b('Distant block',x,-.064,(z-.15)/2,.117,.003,z+.15,'Art7' if i%2 else'Art2')
        if rr.random()<.29:f.b('Distant stack',x,-.066,z+.025,.022,.003,.068,'Art4')
    for i in range(7):
        x=-1.151+i*.384
        h=.269+rr.uniform(-.048,.098)
        f.b('Facade',x,-.068,(h-.44)/2,.384,.004,h,'Art'+str((i+j*2)%5+3))
        f.b('Cornice',x,-.071,h-.218,.38,.003,.021,'Art1')
        for k in range(4):
            for y in range(3):
                f.b('Fenestration',x-.135+k*.089,-.072,
                    -.192+h*(y+.39)/3.34,.049,.003,.045,'Art3' if rr.random()>.76 else'Art4')
        if i==3:
            f.b('Attic',x,-.072,h-.154,.268,.003,.113,'Art6')
            f.ring('Pediment',x,-.075,h-.139,.036,.005,'Art3',16,5)
        else:
            f.b('Piers',x-.169,-.074,-.077,.023,.004,.242,'Art3')
    f.b('Foreground',0,-.075,-.309,2.747,.004,.192,'Art5')
    for i in range(125):
        x=rr.uniform(-1.313,1.313)
        z=rr.uniform(-.382,-.228)
        f.b('Glaze stroke',x,-.078-rr.uniform(.0,.009),z,rr.uniform(.024,.099),.001,.014,
             rr.choice(('Art3','Art1','Art7','Art5','Art2')),0,(0,rr.uniform(-.3,.3),0))
    for x in (-1.18,-.87,.879,1.124):
        f.b('Tree',x,-.089,-.073,.014,.002,.36,'Art2')
        for i in range(4):
            z=.018+rr.random()*.086
            f.tube('Leaves',(x-.039+.025*i,-.09,z),(x-.039+.025*i,-.092,z),.078,'Art5',13)
    f.b('Wall card',1.267,-.012,-.572,.221,.019,.099,'Paper',.001)
    for i in range(3):
        f.b('Wall card print',1.264,-.022,-.558-.016*i,.167-.016*i,.001,.006,'Art4')

def pod(f,index):
    """Surface details taken from the UCL calendar photograph of pods A/B."""
    w=3.071;d=3.018;h=2.372
    f.b('Acoustic ceiling',0,d/2,h-.059,w,d,.117,'Plinth',.014)
    f.b('Pod ceiling',0,d/2,h-.125,w-.154,d-.044,.027,'Eggshell')
    f.b('Threshold',0,.033,.009,w-.139,.119,.018,'Satin',.004)
    f.b('Rear wall',0,d-.045,h/2,w,.081,h,'DarkRed',.003)
    for s in (-1,1):
        f.b('End wall',s*(w/2-.04),d/2,h*.5,.079,d,h,'Plinth',.003)
        for k in range(3):
            f.b('Fabric panel',s*1.449,.576+k*.945,1.151,.021,.939,2.18,
                'BayRed' if k>0 else'Rug2',.003)
        f.b('Foot',s*1.445,d/2,.041,.032,d-.089,.064,'Trim')
        f.b('Column',s*(w/2-.06),.026,h/2,.071,.081,h,'PodFrame',.004)
    for x in (-.719,0,.719):
        f.b('Back rail',x,d-.096,1.141,.008,.011,2.18,'PodFrame')
    f.b('Magnetic board',0,d-.107,1.443,1.464,.025,1.292,'White',.002)
    f.b('Joint',0,d-.121,1.443,.006,.003,1.29,'Frame')
    f.b('Marker tray',0,d-.144,.793,1.465,.065,.018,'Steel',.002)
    for i,m in enumerate(('Amber','Blue','Red')):
        x=.452+i*.045
        f.tube('Magnet',(x,d-.119,1.653),(x,d-.134,1.653-.007*i),.014,m,14)
        f.tube('Pen',(-.48+.186*i,d-.14,.809),(-.348+.186*i,d-.14,.809),.006,m)
    for side in (-1,1):
        q=f.at(-1.458*side,d*.5,0,pi/2*side)
        border=[(.874*cos(a),-.045-.508*sin(a))for a in seq(0,pi,33)]
        q.prism('Curved table',border,.712,.744,'Pearl',.003)
        q.prism('Top',border,.744,.751,'White',.0018)
        for k in (-1,1):
            q.col('Column',k*.526,-.205,.362,.036,.705,'Satin',16)
            q.b('Shoe',k*.526,-.155,.021,.389,.279,.029,'Satin',.004)
            q.ins('Four seat',.436*k,-.849,0,pi+k*.11)
        sockets(q.at(y=-.027),1.467,.891,n=1)
        if index==1 and side==1:q.ins('Pad',.437,-.318,.752,.07)
    for x in (-.961,.961):
        f.b('Side glass',x,.026,1.147,.929,.009,2.213,'Clear')
        f.b('Meeting post',x*.511,.026,1.143,.037,.051,2.249,'PodFrame',.003)
        for z in (.091,2.216):
            f.b('Frame',x,.024,z,.909,.035,.051,'PodFrame')
        for z in (.873,1.394):
            for j in range(11):
                f.tube('Manifestation',(x-.414+.081*j,.019,z),(x-.414+.081*j,.033,z),
                       .014,'White',10)
    f.b('Transom',0,.016,2.243,2.897,.052,.078,'PodFrame',.004)
    q=f.at(-.469,.022,0,-1.55 if index==0 else 0).at(.462)
    q.b('Pivot leaf',0,0,1.123,.921,.009,2.164,'Clear')
    for x in (-.452,.452):
        q.b('Vertical rail',x,0,1.123,.025,.029,2.166,'PodFrame',.002)
    for z in (.058,2.19):q.b('Rail',0,0,z,.921,.033,.042,'PodFrame',.002)
    for sign in (-1,1):
        for z in (.912,1.221):
            q.tube('Stand off',(.394,0,z),(.394,.063*sign,z),.009,'Satin')
        q.tube('Tubular pull',(.394,.067*sign,.863),(.394,.067*sign,1.264),.013,'Satin')
    f.sign('Study Pod   '+'ABC'[index],-.947,.012,1.61,.539,.123,'DarkRed')
    f.sign('4 places',-.947,.012,1.513,.267,.055,'Soft','DarkRed',.8)
    diffused(f.at(0,1.542,2.232),.565,.565,25.25,(.972,.964,1.))
    for x in (-.754,.754):
        f.col('Vent',x,1.481,2.224,.094,.018,'Pearl')
        for r in (.064,.077,.089):f.tor('Vent grille',x,1.481,2.213,r,.002,'Liner',18,5)


def gfloor(f):
    f.group('01 Ground / Foyer')
    tiles(f,-X,X,0,Y,s=.5)
    tiles(f,-2.043,2.043,-2.096,0,s=.6,mats=('Lobby',))
    for x in (-X,X):perimeter(f.at(x,Y*.5,0,-pi/2 if x>0 else pi/2),Y+.1,H)
    perimeter(f.at(0,Y),2*X+.26,H)
    for side in (-1,1):
        perimeter(f.at(side*(X+1.118)*.5,0,0,pi),X-1.118,H)
        perimeter(f.at(side*2.012,-1.053,0,pi/2 if side<0 else -pi/2),2.112,H)
        f.b('Mullion cover',side*1.116,-.067,1.064,.052,.141,2.128,'Portal',.002)
    f.b('Crown',0,-.064,(H+2.132)/2,2.242,.141,H-2.132,'Wall')
    f.sign('Royal Free Hospital Medical Library',0,-.136,2.449,3.528,.269,'Navy','White',.886)
    f.sign('Ground floor',1.55,-.137,1.56,.759,.137,'Blue')
    # Long cutout with a visible thickness at the upper landing.
    for x,X1,y,y1 in [(-X,-1.087,0,Y),(1.087,X,0,Y),(-1.087,1.087,0,A-.054),
                     (-1.087,1.087,E,Y),(-2.04,2.04,-2.14,0)]:
        ceiling(f,x,X1,y,y1,H)
        f.slab('Slab',x,X1,y,y1,H+.13,Z-.104,'Slab')
    for x in (-1.085,1.085):
        f.b('Apron',x,(A+E)/2-.027,(H+Z)/2,.027,E-A+.054,Z-H,'Soft',.002)
    for y in (A-.054,E):
        f.b('Apron',0,y,(H+Z)/2,2.147,.029,Z-H,'Soft',.002)
    f.group('01 Ground / Telephone-free reading')
    for x,y,n,k in ((-7.462,6.907,6,3),(-4.074,6.907,6,4),(4.191,7.576,4,7)):
        studybank(f.at(x,y),n,116+k)
    # Four wall banks of three devices, eight UCL and four NHS.
    f.group('01 Ground / Symons wall')
    q=f.at(-X+.015,8.734,0,pi/2)
    for j,x in enumerate(seq(-6.621,6.621,12)):
        q.ins('Ground terminal'+(' live' if j in (1,4,7,8,10)else''),x,-.448)
        q.ins('Task',x-.024,-1.163,0,pi+(-1)**j*.173)
        q.sign('UCL' if j<8 else'NHS',x,-.003,1.499,.203,.069,'Navy' if j<8 else'Blue')
    for j,x in enumerate(seq(-5.432,5.432,4)):
        q.ins('Interpretive panel '+str(j),x,-.003,2.165)
    sockets(q.at(y=-.003),14.454,.883,n=11)
    f.group('01 Ground / Pod A B C')
    for j,y in enumerate((2.741,5.911,9.081)):pod(f.at(8.726,y,0,-pi/2),j)
    f.group('01 Ground / Print and borrowing')
    for j,x in enumerate((-9.043,-8.098,-5.46,-4.503)):
        f.ins('Multifunction',x,.514,0,pi)
        q=f.at(x,.016,0,pi)
        q.sign('Print   /   '+('UCL' if j>1 else 'NHS'),0,0,1.671,.776,.123,'Blue'if j<2 else'Navy')
    q=f.at(4.098,1.815,0,pi)
    q.b('Counter plinth',0,0,.061,3.429,.759,.122,'Dark',.007)
    q.rnd('Welcome desk',0,0,.449,3.487,.782,.713,.081,'Maple',.003)
    q.rnd('Top',0,0,.826,3.526,.855,.046,.096,'Eggshell',.004)
    q.b('Text panel',-.038,-.391,.487,2.939,.016,.446,'Navy')
    q.txt('Library  /  Enquiries',0,-.405,.473,.137,'White')
    q.ins('Desktop',.77,0,.85,pi-.13)
    q.ins('Task',.74,.744,0,.124)
    q.ins('Monograph 1',-.406,-.012,.85,.032)
    q.ins('Monograph 2',-.374,-.013,.874,-.11)
    q.ins('Pad',.044,-.097,.85,-.049)
    # Self-service station with a separate low return shelf.
    q.b('Return cabinet',-2.218,-.014,.411,.792,.643,.818,'Guard',.007)
    q.b('Slot',-2.218,-.34,.632,.571,.018,.106,'Black',.004)
    q.b('Slot liner',-2.218,-.348,.604,.49,.008,.043,'Mask')
    q.b('Processing top',-2.218,-.014,.819,.841,.669,.027,'Pearl',.004)
    q.b('Mount',-2.218,.183,1.051,.067,.064,.458,'Wire')
    q.b('Touch terminal',-2.218,.081,1.241,.458,.052,.339,'Frame',.009,(-.267,0,0))
    q.b('Information',-2.218,.053,1.249,.427,.009,.304,'Glow',.003,(-.267,0,0))
    q.txt('Returns',-2.218,-.343,.388,.071,'Soft')
    f.group('01 Ground / Books')
    for i,y in enumerate((12.628,14.393,16.158,17.923)):
        for side in (-1,1):
            x=side*4.97
            shelf(f.at(x,y),507+side*31+i*5,8,levels=5,pitch=.339,base=.108,cap='Plinth',m='Pearl')
            for j in (-1,1):
                q=f.at(x+j*3.578,y,0,j*pi/2)
                q.sign(('Medicine','Health','Nursing','Reference')[i],0,0,1.514,.484,.123,'Navy')
                q.sign('%02d'%(1+i*2+int(side>0)),0,-.002,1.321,.293,.217,'White','Art7')
                q.b('Subject list',0,-.009,.988,.211,.008,.293,'Paper')
                for u in range(12):
                    q.b('Index line',-.007,-.016,1.086-u*.017,.161-.008*(u%4),.002,.004,'Greyblue')
    f.at(0,Y-.008).sign('Medical Library    /    Collections',0,0,1.847,2.66,.273,'Navy')
    for i in (-1,1):
        sockets(f.at(i*6.434,Y-.008),6.736,.9,n=5)
        for x in (-2.138,-.783,.667,2.062):
            placard(f.at(i*6.434+x,Y-.014,1.693),.472,.716,'Iris' if x<0 else 'Navy','LIBRARY',abs(x)>1.)
        for j,y in enumerate((16.993,18.456)):
            q=f.at(X*i-.012*i,y,0,-pi/2*i)
            q.sign('Royal Free   /   Library',0,0,1.991,1.054,.121,'Navy')
            placard(q.at(0,0,1.366),.617,.811,'Iris' if j else 'DarkRed','BOOKS'if j else 'JOURNALS',j)
        if i==1:
            for j,y in enumerate((11.291,13.481,15.247)):
                q=f.at(X-.013,y,0,-pi/2)
                placard(q.at(0,0,1.574),.694,.986,'Iris','LIBRARY',j)
    # Light from the library's fixtures only. Hospital façades and adjacent
    # rooms are not part of this cut.
    f.group('01 Ground / Lighting')
    for j,x in enumerate((-10.117,-6.279,-2.661,1.96,5.444,8.933)):
        for k,y in enumerate((1.212,3.412,5.811,8.051,10.451,12.817,14.978,17.53)):
            if x>8.6 and y<10.501:continue
            diffused(f.at(x,y,H),.569,1.124,0)
            if k in (1,4,7) and j!=5:
                f.area('Ground batten group',x,y,H-.05,94.,2.414,4.514,c=(1.,.924,.834))
    for y in (2.882,6.441,9.693,15.161,18.046):
        for x in (-8.097,-3.22,3.902,6.943):vent(f.at(x,y,H))
    f.area('Outer threshold',0,-1.051,H-.042,27.,1.94,.727)
    diffused(f.at(0,-1.051,H),1.193,.527,0)

def stairs(f):
    f.group('02 Connection / Two open flights')
    hrail=.942
    # Straight-run stair with an intermediate landing. The gap between
    # nosing and handrail is kept constant through the two runs.
    for i in range(2):
        y0=(A,C)[i];h0=i*Z/2
        for k in range(9):
            z=h0+(k+1)*R;y=y0+k*T
            f.b('Tread',0,y+T*.5,z-.031,1.941,T+.002,.062,'Tread',.001)
            f.b('Riser',0,y+.022,z-.121,1.941,.044,R-.047,'Plinth',.001)
            f.b('Metal trim',0,y+.024,z-.006,1.945,.05,.01,'Steel',.001)
            for d in (.008,.019,.03):
                f.b('Anti-slip',0,y+d,z-.0013,1.936,.005,.003,'Trim')
        an=atan2(R,T)
        f.b('Reinforced waist',0,y0+4.5*T,h0+4.5*R-.161,1.934,hypot(T*9,R*9)+.075,.18,'Plinth',.002,(an,0,0))
        for sign in (-1,1):
            x=sign*.983
            f.b('Stringer',x,y0+4.5*T,h0+4.5*R-.048,.041,hypot(T*9,R*9),.33,'Guard',.005,(an,0,0))
            for k in range(19):
                y=y0+T*.5*k;z=h0+R*.5*k
                f.col('Stair spindle',x,y,z+hrail*.5,.013 if k%6 else .021,hrail+.02,'Guard',12)
                if not k%6:
                    f.col('Base washer',x,y,z+.102,.031,.027,'Steel')
            for ht,rad,m in [(hrail,.031,'Oak'),(hrail-.061,.012,'Black'),(.122,.013,'Guard')]:
                f.tube('Pitch rail',(x,y0,h0+ht),(x,y0+9*T,h0+Z*.5+ht),rad,m,18)
            if not i:
                f.tube('Handrail lead',(x,A-.215,hrail),(x,A,hrail),.031,'Oak',16)
                f.tube('End support',(x,A-.215,0),(x,A-.215,hrail),.019,'Steel',10)
            else:
                f.tube('Handrail return',(x,E,Z+hrail),(x,E+.217,Z+hrail),.031,'Oak',16)
                f.tube('End support',(x,E+.217,Z),(x,E+.217,Z+hrail),.019,'Steel',10)
    f.b('Half landing',0,(B+C)*.5,Z*.5-.086,1.973,C-B,.172,'Tread',.002)
    for side in (-1,1):
        x=side*.983
        for y in seq(B+.131,C-.131,9):f.col('Post',x,y,.5*(Z+hrail),.013,hrail,'Guard')
        for z,rad,m in [(hrail,.031,'Oak'),(.875,.014,'Guard'),(.121,.014,'Guard')]:
            f.tube('Landing rail',(x,B,Z/2+z),(x,C,Z/2+z),rad,m,16)
    # Projected stair zone below the landings. No speculative route beneath.
    for side in (-1,1):
        x=side*.967
        f.b('Stair dado',x,(B+E)/2,.747,.037,E-B,1.479,'Plinth')
        pts=[(x-.016,y,z)for y,z in [(A,.0),(B,.0),(B,1.439),(A,.018)]]
        f.mesh('Closure',pts+[(xx+.032,y,z)for xx,y,z in pts],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'Plinth')
        for y in seq(B+.069,E-.127,11):
            h=1.449+max(0,y-C)*R/T
            f.b('Screen',x,y,h*.5,.087,.069,h,'Oak',.004)
    f.b('Landing wall',0,E-.034,1.388,1.957,.064,2.785,'Wall',.004)
    f.at(0,E,0,pi).sign('Collections',0,0,1.624,1.385,.217,'Navy')
    for x in (-1.142,1.142):
        for j,y in enumerate(seq(A-.106,E-.115,45)):
            f.col('Baluster',x,y,Z+.535,.017 if j%5 else .024,1.07,'Guard',12)
        for h,rad,m in [(1.073,.032,'Oak'),(.99,.018,'Steel'),(.129,.013,'Guard')]:
            f.tube('Guard',(x,A-.106,Z+h),(x,E-.107,Z+h),rad,m,16)
    for x in seq(-1.09,1.09,18):
        f.col('End guard',x,A-.106,Z+.535,.015,1.07,'Guard')
    for h,rad,m in [(1.073,.032,'Oak'),(.99,.018,'Steel'),(.129,.013,'Guard')]:
        f.tube('Guard',(-1.146,A-.106,Z+h),(1.146,A-.106,Z+h),rad,m,16)


def wall_door(q,width,opening,name,center,side=1,open_angle=89,frame='Satin'):
    """Partition with a real aperture and flush rail. Interior extends in +Y."""
    height=2.129
    for x,X1 in ((-width*.5,center-opening*.5),(center+opening*.5,width*.5)):
        if X1-x<=.0003:continue
        q.b('Partition',(x+X1)*.5,0,H/2,X1-x,.114,H,'Wall')
        for k in (-1,1):
            q.b('Skirting',(x+X1)*.5,k*.062,.043,X1-x,.013,.086,'Plinth')
    q.b('Lintel',center,0,(height+H)*.5,opening,.114,H-height,'Wall')
    entrance(q.at(center),opening,height,.118,frame,'Maple',side,open_angle=open_angle)
    q.sign(name,center,-.059,2.393,min(width-.06,1.528),.171,'Navy','White',.85)
    q.at(0,0,0,pi).sign('Library',-center,-.059,2.393,.916,.16,'Navy')
    q.sign(name,center-side*(opening*.5+.424),-.061,1.573,.674,.116,'Blue','White',.784)

def meeting(f,w,j):
    # q.origin is on the inner rear wall under the projection screen.
    zc=1.878
    f.group('03 First / Meeting Room '+str(j+1))
    n=4 if j<2 else 6
    for y in (-3.31,-2.529):
        for i in range(n//2):
            width=1.321 if n==4 else 1.316
            x=width*(i-(n//2-1)*.5)
            f.ins('Conference slab',x,y)
    for i in range(n):
        x=.658*(i-(n-1)*.5)
        for k in (-1,1):
            f.ins('Seminar',x+.022*sin(i*1.3),-2.917+k*(1.084+.02*sin(i)),a=0 if k>0 else pi)
    f.ins('Pad',-.278,-3.31,.731,-.057)
    if j<2:
        f.ins('Reading',.731,-2.638,.731,pi)
    if j==2:
        f.b('Display frame',-.567,-.112,1.624,1.492,.142,.911,'Mask',.006)
        f.b('Screen',-.567,-.189,1.632,1.389,.021,.807,'Monitor',.004)
        f.b('Indicator',-.538,-.201,1.178,.015,.005,.005,'Diode')
        f.b('Flex',-.383,-.078,1.096,.022,.013,.185,'Lead')
    else:
        f.b('Black return',-.321,-.099,zc,2.519,.068,1.419,'Mask',.004)
        f.b('White board',-.321,-.136,zc,2.362,.009,1.283,'White',.001)
        f.b('Pelmet',-.321,-.099,2.599,2.619,.122,.084,'Plinth',.005)
        f.tube('Pull',(-.32,-.181,1.182),(-.32,-.181,1.118),.004,'Lead')
        f.b('Projector plate',-.32,-3.069,H-.018,.331,.276,.032,'Satin',.001)
        f.col('Projector stem',-.32,-3.069,H-.147,.027,.271,'Steel',16)
        f.rnd('Projector',-.32,-3.069,H-.339,.356,.289,.124,.031,'Pearl',.005)
        f.tube('Projector lens',(-.229,-2.927,H-.346),(-.229,-2.903,H-.346),.042,'Mask',20)
        for i in range(11):f.b('Vents',-.468+.009*i,-2.921,H-.343,.006,.004,.051,'Liner')
    sockets(f.at(y=-.007),w-.072,.974,n=5)
    for s in (-1,1):
        q=f.at(s*(w/2-.063),-2.537,0,-pi/2*s)
        sockets(q,4.999,.974,n=3)
    if j in (1,2):
        f.ins('Lectern',1.538 if j==1 else 1.437,-.758,0,.107)
    else:
        desk(f.at(1.743,-.569),1.623,.727,mode='four')
        f.ins('Desktop',1.42,-.53,.731,0,.841)
        f.ins('Desktop',2.141,-.53,.731,0,.841)
        f.ins('Task',1.681,-1.106,0,-.279)
    if j in (0,2):
        f.ins('Fan',-1.926 if not j else .43,-.49,0,.226 if not j else -.455)
    f.b('Trunk riser',w*.5-.168,-.046,1.42,.145,.102,2.741,'Pearl',.004)
    for ix,x in enumerate((-1.384,.16,1.738)):
        for y in (-1.38,-3.861):diffused(f.at(x,y,H),.573,.573,0)
    vent(f.at(-.265,-.791,H))
    f.area('Room luminaires',-.19,-2.343,H-.076,112.,2.76,2.379,c=(1.,.932,.849))
    f.area('Projection return',-.2,-1.127,H-.069,24.,2.019,.484,(0,-.064,1.501),c=(1.,.918,.84))

def computing(f):
    # Quiet computers at the landing's left, 4+4 in the smaller room.
    f.group('03 First / QESA')
    for u in (-1,1):
        y=1.824+u*.342
        for j in range(4):
            x=-10.021+j*1.366
            f.ins('Station'+(' live' if j==2 else''),x,y,0,0 if u<0 else pi)
            f.ins('Task',x,y+u*.728,0,(pi if u<0 else 0)+.143*sin(j+u))
    f.at(-X+.012,1.853,0,pi/2).sign('Quiet Electronic Study Area',0,0,1.821,2.428,.176,'Navy')
    f.b('Partition',-(X+3.61)*.5,3.603,H*.5,X-3.61,.121,H,'Wall')
    sockets(f.at(-7.711,3.537),7.626,.974,n=5)
    f.group('03 First / Quiet Study Area')
    for j,n in enumerate((6,7,7,6)):
        y=5.141+j*2.067
        for i in range(n):
            x=-11.095+i*.931
            f.ins('Station'+(' live'if(i+2*j)%7==3 else ''),x,y,0,0)
            f.ins('Task',x,y-.704,0,pi+.055*cos(i-j))
            if (j*2+i)%5==3:f.ins('Monograph 1',x-.334,y-.036,.731,.076)
    for i,y in enumerate((4.939,7.011,9.081,11.169)):
        f.at(-X+.018,y,0,pi/2).sign('Quiet  /  %02d'%(i+1),0,0,1.719,1.121,.129,'Navy')
    f.at(-7.241,YQ-.068).sign('Quiet Study Area',0,0,1.813,2.42,.22,'Navy')
    # Training and electronic study, 6 x 7 seats, free aisle at the west.
    f.group('03 First / Training and Electronic Study Area')
    for j in range(6):
        y=1.669+j*1.794
        for i in range(7):
            x=5.435+i*.931
            f.ins('Station'+(' live' if (i+j)%5==0 else''),x,y,0,0)
            f.ins('Task',x-.023*cos(j-i),y-.644,0,pi+.063*sin(i*j))
            if (j*2+i)%5==3:f.ins('Pad',x+.346,y-.075,.731,.043)
    q=f.at(8.031,YQ-.064)
    q.b('Pull-down',0,-.041,1.772,3.264,.056,1.655,'Mask',.002)
    q.b('Projection surface',0,-.071,1.772,3.162,.009,1.553,'White')
    q.b('Wall rail',0,-.093,2.628,3.392,.112,.085,'Pearl',.004)
    q.b('Stop',0,-.103,.932,3.201,.045,.024,'Steel')
    q.sign('TESA',-2.24,0,1.698,.751,.172,'Blue')
    q.ins('Lectern',2.795,-.631,0,.16)
    f.at(X-.002,6.631,0,-pi/2).sign('Training and Electronic Study Area',0,0,1.731,3.746,.207,'Blue')
    for y in (1.361,4.717,8.129,11.138):
        placard(f.at(X-.009,y,1.781,-pi/2),.387,.536,'Navy' if y<6. else 'Blue','TRAINING',y<6.)
    for x in (-7.64,7.64):
        q=f.at(x,.011,0,pi)
        sockets(q,7.868,.926,n=6)
        for j in (-2,0,2):placard(q.at(j,-.044,1.775),.526,.755,'Blue' if j else'Art6','LIBRARY',j)

def upper(f):
    f.group('03 First / Landing and circulation')
    for x,u,y,v in [(-X,-1.087,0,YQ),(1.087,X,0,YQ),
          (-1.087,1.087,0,A-.054),(-1.087,1.087,E,YQ),(-X,X,YQ,YS),(-8.833,9.298,YS,Y)]:
        tiles(f,x,u,y,v)
    ceiling(f,-X,X,0,YS,H)
    ceiling(f,-8.833,9.298,YS,Y,H)
    perimeter(f.at(0,0,0,pi),2*X+.084,H)
    for side in (-1,1):
        perimeter(f.at(side*X,YS/2,0,-pi/2*side),YS,H)
        # No adjacent hospital spaces opened.
        if side>0:
            wall_door(f.at(3.622,YQ*.5,0,-pi/2),YQ,1.198,'TESA',-3.893,-1)
        else:
            wall_door(f.at(-3.622,1.753,0,pi/2),3.51,1.051,'QESA',-.137,-1)
            wall_door(f.at(-3.622,7.806,0,pi/2),8.605,1.198,'Quiet Study Area',2.19,1)
        f.b('Soffit partition',side*(X+3.62)/2,YQ,H*.5,X-3.62,.125,H,'Wall')
        f.b('Soffit foot',side*(X+3.62)/2,YQ+.068,.048,X-3.62,.014,.096,'Plinth')
        q=f.at(side*10.053,YQ+.066,0,pi)
        q.sign('Reading Rooms',0,0,1.831,1.776,.195,'Blue')
        q.sign('First floor',0,0,1.601,.981,.141,'Wall','Blue')
    f.b('West return',-10.321,YS,H*.5,3.038,.124,H,'Wall')
    f.b('East return',10.57,YS,H*.5,2.54,.124,H,'Wall')
    for x in (-8.829,-2.985,2.723,9.26):
        f.b('Room partition',x,(YS+Y)/2,H*.5,.101,Y-YS,H,'Wall')
    perimeter(f.at(.216,Y),18.189,H)
    for j,(x,w) in enumerate(MEET):
        wall_door(f.at(x,YS),w+.032,1.078,'Meeting Room '+str(j+1),
                  (1.648 if j==0 else .671 if j==1 else -1.437),1 if j!=2 else -1,86)
        meeting(f.at(x,Y-.022),w,j)
    f.group('03 First / Details above the stairs')
    for i in range(3):
        placard(f.at(-1.036+i*1.033,.022,1.665,pi),.655,.966,'Navy'if i%2 else 'Blue',
               ('LEARN','SEARCH','LIBRARY')[i],i%2)
    for side in (-1,1):
        q=f.at(side*3.544,6.393,0,-side*pi/2)
        q.b('Landing rub rail',0,-.032,.918,4.958,.051,.111,'Oak',.004)
        for j in range(3):placard(q.at(-1.407+j*1.405,-.032,1.612),.574,.758,
              'DarkRed'if j==1 else'Navy',('WORKSHOPS','BOOKING','PRINT')[j],j==1)
    computing(f)
    f.group('03 First / Lighting')
    for ix,x in enumerate((-10.121,-5.764,-2.131,1.83,5.514,10.008)):
        for j,y in enumerate((1.914,4.343,6.871,9.231,11.348,13.412)):
            diffused(f.at(x,y,H),1.091,.558,0)
    for x in (-8.121,-.263,7.781):
        for y in (1.601,6.078,10.561,13.054):
            if abs(x)<1:power=89 if y>12 else 72
            else:power=139 if y<12 else 51
            f.area('First floor grid',x,y,H-.063,power,4.952 if abs(x)>1 else 4.286,2.974 if y<12 else 1.148,c=(1.,.942,.852))
            vent(f.at(x+1.203,y,H))
    # Keep branch interiors independent. Position switches and services by use.
    f.at(-.32,YS-.078).sign('First floor',-1.07,0,1.669,.916,.111,'Navy')


def glass_pair(f):
    f.b('Overhead rail',0,-.05,2.084,2.211,.13,.077,'Portal',.004)
    f.b('Sill',0,-.024,.005,2.178,.135,.01,'Steel')
    for s in (-1,1):
        q=f.at(s*1.048,-.018,0,-s*1.538).at(-s*.515)
        for x in (-.495,.495):q.b('Vertical rail',x,0,1.024,.039,.062,2.006,'Portal',.004)
        for h,t in ((.095,.157),(2.005,.083)):
            q.b('Cross rail',0,0,h,.954,.062,t,'Portal',.004)
        q.b('Clear pane',0,0,1.066,.967,.012,1.799,'Clear')
        for j in (-1,1):
            for z in (.829,1.271):
                q.tube('Pull fitting',(-.406*s,0,z),(-.406*s,j*.1,z),.012,'Steel')
            q.tube('Grab',(-.406*s,j*.1,.739),(-.406*s,j*.1,1.366),.016,'Satin',12)
        for z in (.831,1.516):
            q.b('Frosted band',0,0,z,.965,.015,.041,'Frost')
        q.b('Closing edge',s*.49,0,2.035,.069,.066,.031,'Black')

def build():
    f=F('L10')
    kit(f,conference=True)
    with f.asset('Reader'):seat(f,False,'Seat2',False)
    with f.asset('Four seat'):seat(f,False,'BayRed',True,True)
    with f.asset('Anglepoise'):small_lamp(f)
    with f.asset('Fan'):pedestal_fan(f)
    with f.asset('Charging desk'):studybench(f)
    with f.asset('Lecture desk'):desk(f,.927,.668)
    with f.asset('Ground desk'):desk(f,1.196,.755)
    for status in (False,True):
        with f.asset('Station'+(' live' if status else'')):
            f.ins('Lecture desk')
            f.ins('Desktop active' if status else 'Desktop',0,0,.731)
            f.b('Riser',0,.277,.664,.639,.068,.068,'Trim',.002)
        with f.asset('Ground terminal'+(' live' if status else'')):
            f.ins('Ground desk')
            f.ins('Desktop active' if status else 'Desktop',0,0,.731)
            f.b('CPU',-.424,.053,.196,.132,.361,.363,'Frame',.004)
            f.b('Grille',-.423,-.134,.183,.107,.009,.284,'Mask',.002)
            f.b('Power',-.416,-.14,.297,.009,.003,.009,'Diode')
    with f.asset('Conference slab'):desk(f,1.31,.772)
    with f.asset('Lectern'):lectern(f,True)
    for j in range(4):
        with f.asset('Interpretive panel '+str(j)):symons(f,j)
    gfloor(f)
    glass_pair(f)
    stairs(f)
    top=f.at(z=Z)
    upper(top)
    f.cam(1001,'Ground-floor reading hall',(-.278,1.747,1.589),(-4.087,8.189,1.193),21.5)
    f.cam(1002,'Pod A', (7.573,2.971,1.398),(11.264,2.61,1.114),24.1)
    f.cam(1003,'Under the picture rail',(-9.267,2.591,1.536),(-11.225,7.216,1.437),25.8)
    f.cam(1004,'The book stacks',(-1.211,16.981,1.42),(-6.856,16.961,1.337),37.3)
    f.cam(1005,'From the intermediate landing',(.112,8.782,Z*.5+1.612),(-.903,14.277,Z+1.444),23.1)
    top.cam(1006,'Meeting Room 1',(-4.747,14.859,1.466),(-5.934,18.138,1.224),23.5)
    top.cam(1007,'Projector and teaching desk',(-1.913,14.995,1.497),(.311,18.066,1.126),22.1)
    top.cam(1008,'Meeting Room 3',(3.224,15.575,1.337),(6.127,18.454,1.238),24.4)
    top.cam(1009,'Training room',(3.992,1.803,1.678),(8.545,8.346,1.064),22.7)
    top.cam(1010,'Quiet study',(-4.353,4.087,1.591),(-8.546,9.19,1.104),24.3)
    f.route(ROUTES[0],[(.04,-1.714),(.038,1.687),(.047,2.54),(.767,3.524),(2.585,3.639),
            (5.601,3.707),(6.711,3.407),(7.116,2.941),(7.729,2.78),(8.901,2.746),(9.579,2.736)])
    climb=[(0,-1.704),(0,2.193),(-.182,4.079),(-.191,A-.063)]
    # Use eye heights a half-step above the riser transition, keeping the
    # support ray on either adjacent step through the cut.
    for y,z in ((A,0),(C,Z/2)):
        for i in range(9):
            climb.append((-.186,y+T*(i+.499),1.58+z+(i+1)*R))
        climb.append((-.186,y+9*T+.109,1.58+z+Z/2))
        if y==A:climb.append((-.186,C-.168,1.58+Z/2))
    f.route(ROUTES[1],climb+[(x,y,Z+1.58)for x,y in ((-.135,12.276),(-.728,13.081),(-2.403,13.182),
       (-3.638,13.206),(-4.174,13.497),(-4.246,14.365),(-4.257,14.912),(-4.179,15.418),
       (-4.096,16.811))])
    f.route(ROUTES[2],[(0,-1.749),(0,.648),(-.813,1.836),(-1.812,2.515),(-1.893,3.647),
        (-1.892,9.879),(-1.793,11.664),(-1.362,11.979),(-.487,12.029),(-.341,12.649),(-.443,13.391),(-1.277,13.527),
        (-3.454,13.527),(-7.466,13.516),(-8.811,13.46),
        (-9.247,13.026),(-9.286,11.33),(-9.166,9.415),(-9.062,7.158)])
