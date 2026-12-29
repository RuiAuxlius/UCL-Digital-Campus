"""A registered circuit through Queen Square Gardens. OSM and HE listing 1245488."""
from queen_support import *
from queen_square import A,F,K
from shapely.geometry import LineString,Point
from shapely.ops import unary_union
import json
def prototypes():
    if any(q[0]=='QS | bench'for q in g.DATA):return
    q=Frame()
    with g.prototype('QS | bench'):
        for v in(-1,1):
            x=.774*v
            for j in(-1,1):q.rod((x,.273*j,0),(x,.172*j,.427),.031,'qsInk','Cast legs',7)
            q.rod((x,-.262,.423),(x,.241,.423),.035,'qsInk')
            q.rod((x,.207,.363),(x,.337,.948),.036,'qsInk')
            q.rod((x,-.173,.441),(x,-.226,.628),.026,'qsInk')
            q.rod((x,-.226,.628),(x,.248,.645),.024,'qsInk')
            q.rod((x,-.044,.232),(x,.041,.436),.026,'qsInk')
        for j in range(5):
            q.b(0,-.219+j*.103,.463,1.846,.087,.044,'oakMid','Timber slat',r=.005)
        for j in range(4):
            q.b(0,.219+j*.023,.548+j*.109,1.847,.057,.093,'oakMid','Back slat',r=.005)
        q.b(0,.239,.881,.309,.022,.067,'qsGold','Plaque')
    for j in range(3):
        with g.prototype('QS | roses %d'%j):
            r=Random(197+j)
            for k in range(8):
                a=k*2.431;x=.37*cos(a);y=.37*sin(a);h=r.uniform(.237,.578)
                q.rod((x*.52,y*.5,.01),(x,y,h),.014,'qsLeaf','Stem',5)
                g.sphere('Bough',(x,y,h-.105),(.284,.214,.219),('qsLeaf','qsMoss','qsTeal')[k%3],6,4)
                for l in range(12):
                    u=x+r.uniform(-.193,.193);v=y+r.uniform(-.18,.18);z=h+r.uniform(-.063,.128)
                    q.bar((u,v,z),(u+.093*cos(l),v+.093*sin(l),z+.047),.048,.008,'qsMoss'if l%3 else 'qsLeaf')
                if k%3!=2:
                    for i in range(4):
                        q.bulb(x+.034*cos(i*1.571),y+.034*sin(i*1.571),h+.143,.041,('qsRed','qsLight','qsCoral')[j],'Flowers',5)
                    q.bulb(x,y,h+.179,.021,'qsGold','Flowers',5)
    with g.prototype('QS | fence'):
        for h in (.173,1.082,1.211):q.b(0,0,h,2.409,.041,.035,'qsInk','Cast iron')
        for j in range(16):
            x=-1.2+j*.15
            q.c(x,0,.668,.024 if not j else .012,1.251,'qsInk','Pale',6)
            q.c(x,0,1.317,.05 if not j else .031,.116,'qsInk','Point',6,.004)
        q.b(0,0,.084,2.396,.253,.154,'qsSand','Stone kerb')
    with g.prototype('QS | lantern'):
        for z,Z,r,R in ((0,.137,.137,.124),(.131,.685,.108,.083),(.684,.772,.113,.102),(.763,3.461,.076,.041),(3.418,3.577,.086,.107),(3.584,3.679,.119,.202),(4.211,4.399,.305,.077),(4.391,4.503,.064,.016)):
            q.c(0,0,(z+Z)*.5,r,Z-z,'qsInk','Lamp',10,R)
        q.c(0,0,3.94,.169,.511,'qsGlow','Lamp glass',6,.243)
        for j in range(6):
            a=j*tau/6
            q.rod((.171*cos(a),.171*sin(a),3.673),(.255*cos(a),.255*sin(a),4.225),.016,'qsInk','Astragal',6)
def fence(f,x,y,X,Y,z=.077):
    n=max(1,round(hypot(X-x,Y-y)/2.4));a=atan2(Y-y,X-x)
    for j in range(n):
        h=(j+.5)/n
        f.place('QS | fence',x+(X-x)*h,y+(Y-y)*h,z,a,(hypot(X-x,Y-y)/(n*2.4),1,1))
def statue():
    import queen_statue
    queen_statue.build()
def layout():
    g.group(K+'04 / Gardens · footpaths and flowering borders')
    f=A;prototypes();r=Random(4735)
    # Straightened in the garden's own frame by at most 0.18 m at the perimeter.
    block(f,0,30.627,-108.64,0,-.131,.051,'qsGrass','Turf')
    for x in(0.,30.623):
        for y,Y in ((-.021,-53.201),(-55.878,-108.611)):fence(f,x,y,x,Y)
    for y,a,b in((0.,0.,30.622),(-108.611,0.,14.149),(-108.611,17.072,30.627)):fence(f,a,y,b,y)
    pts=[[(0,-54.59),(30.57,-54.49)],[(15.8,-104.1),(25.8,-104.27),(27.13,-102.5),(27.42,-54.5),(26.97,-10.79)],
         [(15.58,-108.65),(15.8,-104.1),(6.53,-104.09),(4.09,-102.47),(3.8,-54.57),(3.66,-8.),(3.69,-4.84),(26.99,-4.73),(26.97,-10.79)],
         [(26.97,-10.79),(22.11,-10.79),(21.71,-14.4),(20.35,-15.42),(10.3,-15.55),(8.85,-14.85),(5.61,-9.26),(3.66,-8.)]]
    pg=unary_union([LineString(row).buffer(1.226 if not i else .962,cap_style=2,join_style=1,quad_segs=6)for i,row in enumerate(pts)])
    extrude(f,'Path edge',pg.buffer(.143,quad_segs=3),.034,.077,'qsSand')
    extrude(f,'Gravel',pg,.076,.091,'qsOat')
    for x in (0.072,30.558):
        for v in(-1,1):
            y=-54.53+1.337*v
            f.b(x,y,.843,.394,.383,1.564,'qsInk','Gate pier')
            f.c(x,y,1.661,.293,.104,'qsInk','Cap',4)
            f.bulb(x,y,1.802,.146,'qsInk','Ball',8)
        f.place('QS | lantern',x+1.692*(1 if x<2 else -1),-56.986,.051)
    for j,y in enumerate((-14.2,-22.41,-32.88,-42.65,-50.77,-59.13,-69.991,-79.052,-89.283,-99.301)):
        for x in (2.182,28.922):
            f.place('QS | bench',x,y,.065,pi/2 if x<3 else -pi/2)
        if j%3==1:
            f.place('QS | lantern',2.698,y-1.715,.074);f.place('QS | lantern',28.396,y-1.921,.074)
    for x,y,u,v in ((23.832,-7.681,2.623,2.473),(15.342,-9.749,9.634,2.468),(6.639,-31.722,1.92,21.874),
                    (22.676,-35.17,3.782,18.466),(7.59,-70.337,2.219,19.488),(22.694,-87.931,3.216,21.422)):
        f.b(x,y,.091,u,v,.072,'oakDark','Planting bed')
        for i in range(ceil(u*v*1.143)):
            k=r.uniform(.747,1.319)
            f.place('QS | roses '+str(r.randrange(3)),x+r.uniform(-.47,.47)*u,y+r.uniform(-.47,.47)*v,.123,r.random()*tau,(k,k,k))
    statue()
    f.shot(619,'Queen Square Gardens • the long path',(3.695,-22.216,1.725),(3.844,-52.277,2.764),26)
    f.shot(620,'Queen Square • the lead statue',(13.516,-22.211,1.751),(15.213,-16.807,1.997),23)
    f.shot(621,'In the shade of Queen Square House',(21.699,-14.562,1.731),(40.696,5.71,11.839),19)
    # Public-route centreline follows the garden footways, not an arbitrary diagonal.
    circuit=[(15.6,-108.464,.091),(15.787,-105.326,.091),
        (16.011,-104.423,.091),(16.663,-104.133,.091),(24.866,-104.228,.091),(25.879,-103.971,.091),
        (26.915,-102.558,.091),(27.103,-101.629,.091),(27.379,-56.163,.091),(27.268,-55.307,.091),
        (26.911,-54.808,.091),(26.113,-54.555,.091),(5.073,-54.551,.091),(4.392,-54.472,.091),
        (3.948,-54.091,.091),(3.81,-53.446,.091),(3.691,-9.144,.091),(3.716,-5.877,.091),(3.967,-5.287,.091),
        (4.411,-4.861,.091),(6.613,-4.841,.091),(15.114,-4.791,.091),(25.355,-4.804,.091),(26.628,-5.096,.091),
        (26.961,-6.132,.091),(26.984,-9.835,.091),(26.54,-10.562,.091),(25.838,-10.77,.091),(23.429,-10.764,.091),
        (22.445,-11.231,.091),(21.715,-13.997,.091),(20.414,-15.198,.091),(19.433,-15.315,.091),(16.043,-15.423,.091)]
    f.walk('Queen Square Gardens • south gate to the cross path',circuit[:14])
    f.walk('Queen Square Gardens • north circuit',circuit[13:])
    f.walk('Queen Square Gardens • west gate to 23 Queen Square',[(4.392,-54.472,.091),(.677,-54.541,.091),(-1.281,-54.556,.012),
         (-3.512,-54.557,-.049),(-7.89,-54.584,-.052),(-9.624,-54.555,.087),(-10.918,-54.469,.091),(-11.397,-54.022,.091),
         (-11.713,-53.127,.091),(-11.679,-32.316,.091),(-11.594,-18.963,.091),(-11.625,-4.195,.091),
         (-10.921,2.196,.091),(-10.922,12.481,.092),(-10.887,17.618,.091),(-10.633,18.494,.091),(-9.86,19.073,.091),
         (-8.657,19.272,.091),(-3.961,19.318,-.04),(.503,19.069,-.069),(4.167,18.377,.089),(9.967,16.923,.093),(13.47,16.059,.095)])

