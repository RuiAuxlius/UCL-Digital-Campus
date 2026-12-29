"""2024 Flaxman Gallery. Interior entablature, octagonal drum and circular glass well.
The old octagon roof is opened only inside the drum to retain the roof silhouette.
"""
from gallery_common import *
import gallery_cast as cast
ZONE='62 Wilkins / 02 Flaxman / '
R=6.073;WID=2*R*(sqrt(2)-1)
def install(w):
    import portico
    # The 008 entablature extends all the way to y=17.74. Withdraw its
    # hidden core into the thickness of the drum; retain the street facade.
    cap.excavate('02 Wilkins / 04 Pediment',(-5.937,9.536,14.539,5.937,17.987,16.631))
    tri=portico.triangle
    def arch(n,w,fy,by,z,h,m):
        if n!='Tympanum' or by<17.:return tri(n,w,fy,by,z,h,m)
        r=5.614
        for s in (-1,1):
            O.shape('Tympanum',[(s*r,z),(s*.5*w,z),(s*r,z+h*(1-2*r/w))],fy,by,m)
            for j in range(12):
                a=r*sin(j*T/12);b=r*sin((j+1)*T/12)
                back=Y-sqrt(r*r-a*a)
                pts=[(s*a,z),(s*b,z),(s*b,z+h*(1-2*b/w)),(s*a,z+h*(1-2*a/w))]
                O.shape('Tympanum',pts,fy,back,m)
    portico.triangle=arch
    original=portico.rings_mesh
    def perforate(n,rings,mat,smooth=True,cap=True):
        if n not in ('Drum','Octagon eaves'):return original(n,rings,mat,smooth,cap)
        original(n,rings,mat,smooth,False)
        # Flat annular returns. Resample the six-sided cap at radial changes.
        for k in(0,-1):
            v=[];faces=[]
            loop=rings[k];r=6.067 if n!='Drum' or k==0 else 5.171
            steps=1 if len(loop)>32 else 18
            for a,b in zip(loop,loop[1:]+loop[:1]):
                for i in range(steps):
                    x,y,z=[p+(t-p)*i/steps for p,t in zip(a,b)]
                    angle=atan2(y-Y,x)
                    v.extend(((x,y,z),(r*cos(angle),Y+r*sin(angle),z)))
            for i in range(0,len(v),2):
                j=(i+2)%len(v)
                face=(i,j,j+1,i+1)
                faces.append(face if k else face[::-1])
            g.mesh('Canted annulus',v,faces,mat)
    portico.rings_mesh=perforate
    # The original radial brass pavement remains below the parquet edge.
    w.octagons=rotunda
def base():
    g.group(ZONE+'Herringbone oak')
    from shapely.geometry import box,Polygon
    from shapely import Point
    q=Room(0,Y,pi/4,F)
    edge=box(-6.192,-6.192,6.192,6.192).difference(Point(0,0).buffer(2.364,quad_segs=26))
    rng=Random(972)
    # Parallel offset parquet on a 1:5 grid. The boards are individually
    # clipped to both the octagonal threshold and the seat perimeter.
    u=.158;v=u*5
    for k in range(-12,13):
        for j in range(-63,64):
            x=k*v+j*u;y=k*v-j*u
            for a,b,c,d in ((x,y,x+v,y+u),(x+v,y,x+v+u,y+v)):
                pts=[((a1-b1)*.70710678,(a1+b1)*.70710678) for a1,b1 in ((a+.001,b+.001),(c-.001,b+.001),(c-.001,d-.001),(a+.001,d-.001))]
                if any(abs(t)>7.061 for t in pts[0]):continue
                poly=Polygon(pts).intersection(edge)
                for p in getattr(poly,'geoms',(poly,)):
                    if p.is_empty or p.geom_type!='Polygon' or p.area<.001:continue
                    O.poly('Oak stave',[(x,Y+y) for x,y in list(p.exterior.coords)[:-1]],F+.001,F+.013,rng.choices(('glMaple','glWarmTimber','glReaders','glWax'),(4,2,5,3))[0])
    for radius in(2.362,2.401):ring(q,0,0,.015,radius,.009,'glGilt',96)
def seat():
    g.group(ZONE+'Oculus and seat')
    q=Room(0,Y,z=F)
    for k in range(4):
        f=q.at(0,0,k*T+pi/4)
        f.b('Glass beam',0,.99,-.093,.069,1.436,.204,'clearPane')
        f.b('Vertical glass',0,.321,.387,.041,.453,.817,'clearPane')
        for x in(-.046,.046):f.b('Laminated edge',x,.374,.366,.009,.357,.751,'glPacifica')
    q.col('Plinth',0,0,.742,.573,.09,'clearPane',56)
    ring(q,0,0,.784,.564,.015,'glGilt',48)
    for i in range(96):
        a=i*tau/96;b=(i+1)*tau/96
        for j in range(5):
            r=1.811+.116*j
            old.linebox('Oak seat',(r*cos(a),Y+r*sin(a)),(r*cos(b),Y+r*sin(b)),F+.409+.009*cos(j*pi/2),.077,.119,'glMaple'if j in (1,3)else 'glWarmTimber',.005)
        if not i%12:
            f=q.at(0,0,a)
            f.b('Steel shoe',2.057,0,.212,.532,.031,.437,'glInk')
            f.b('Rubber foot',2.071,0,.028,.564,.05,.056,'glCoffin')
            for d in(-.041,.041):
                f.col('Post',1.697,d,.501,.019,.996,'glGalvanized',8)
                f.col('Stud',1.697,d,.879,.027,.049,J,8)
    for r,z,h,m in ((1.699,.97,.031,'glInk'),(1.791,.97,.024,'glGalvanized'),(1.741,.901,.017,J),(1.682,.432,.044,'glInk'),(1.681,.292,.013,'glLED')):
        ring(q,0,0,z,r,h,m,88)
    for k in range(8):
        q.at(0,0,k*pi/4).light('Oculus | floor light',1.875,0,.312,2.44,.333,.123,(1.655,0,.03),(1.,.734,.442))
    cast.figure()
def tableaux(f,piece):
    # The illustrated frieze is a small geometrical study of the 1922 installation.
    f.b('Ground',0,-.043,1.344,1.793,.071,2.457,'glInk')
    f.shape('Painted arch',[(.907*cos(j*pi/26),2.412+.964*sin(j*pi/26))for j in range(27)],-.069,.027,'glPacifica')
    for j in range(5):
        w=1.477-.061*j
        f.b('Sky',.034*sin(j),-.099,2.448+.128*j,w,.016,.133,('glBottle','glAsh','glFawn','glStone','glInk')[j])
    for j in range(5):
        f.b('Cloud',.189*sin(j),-.124,2.312-.161*j,1.171+.208*sin(3*j),.018,.167,('glPacifica','glGrey','glFawn','glStone','glAsh')[j])
    for x in(.419,.612,.773):
        f.b('Building',x,-.146,1.387,.081,.019,1.428,'glBone')
    f.b('Cornice',.467,-.154,2.081,.731,.048,.104,'glBone')
    for j in range(5):
        x=(j-2)*.303
        s=.057*sin(j*1.91)
        p=f.at(x,-.19-.014*j,z=.421)
        p.shape('Coat',[(-.176,.012),(.153,.027),(.111,.688+s),(.116,.837+s),(-.081,.839+s),(-.109,.643),(-.131,.493)],-.019,0,('glBlue','glPort','glFawn','glMaple','glWalnut')[j])
        for a in(-1,1):
            p.rod('Silhouette',(a*.067,0,.258),(a*.091,-.027,-.104),.032,'glCoffin',5)
        p.rod('Portrait',(0,-.028,.966+s),(.012,-.04,.966+s),.091,'glMaple',9)
        p.rod('Hair',(-.032,-.039,1.004+s),(-.019,-.051,1.02+s),.07,'glBone',8)
        p.b('Collar',0,-.04,.85+s,.146,.018,.054,'glPaper')
    frame(f,0,-.223,1.352,1.927,.1,2.553,.073,'glWalnut')
def motif(f,i):
    f.b('Bole',0,.005,2.314,WID+.123,.249,4.616,'glWall')
    f.b('Skirting',0,-.139,.361,WID,.164,.751,'glBone')
    roll(f,0,-.213,.733,WID,.088,3,'glRelief')
    for h,w,t in ((.103,.267,.117),(.246,.216,.103),(3.405,.178,.122),(3.553,.221,.081)):
        f.b('String',0,-.171,h,WID,w,t,'glRelief')
    count=0
    for u,v,b,m in ((1.419,.816,1.281,0),(1.356,1.332,2.427,1),(1.416,.832,4.044,0)):
        for k in(-1,0,1):
            x=k*1.437
            p=f.at(x,-.144,z=b)
            c=bool(m and k!=0)
            if not k and b<2 and i in(3,7):
                p.rod('Medallion',(0,.016,0),(0,-.101,0),.471,'glBone',24)
                p.rod('Medallion',(0,-.093,0),(0,-.134,0),.392,'glRelief',24)
                cast.relief(p.at(0,-.129),.593,.593,100+i,True)
            else:
                w=u-.151
                p.b('Recess',0,-.018,0,w,.14,v,'glRelief')
                frame(p,0,-.079,0,w+.084,.084,v+.084,.039,'glGilt',.003)
                cast.relief(p.at(0,-.073),w*.867,v*.891,i*41+count,c)
            count+=1
    for k in(-1,1):
        p=f.at(k*1.528,-.732)
        p.ins('Donaldson • oak chair' if 'Donaldson • oak chair' in {a[0] for a in g.DATA}else 'W · chair 0',0,0,.018,pi+.093*k)
def elevation():
    g.group(ZONE+'Lower pilasters and plaster casts')
    for i in range(8):
        a=i*pi/4;q=Room(-R*sin(a),Y+R*cos(a),a,F)
        if i%2:motif(q,i)
        else:
            old.sidewall(angle(q),WID+.126,F,10.108,3.367,F+3.917,'glLatex',.247)
            old.arch(angle(q),1.669,F+2.382,F,.156,'glBone',.251,.144,28,rise=1.472)
            old.arch(angle(q),1.693,F+2.401,F,.072,'glRelief',.117,.279,28,rise=1.479)
            if i==4:
                q.shape('Tympanum',[(-1.655,2.396),(1.654,2.396)]+[(1.653*cos(j*pi/28),2.397+1.473*sin(j*pi/28))for j in range(29)],-.149,.035,'glLatex')
                cast.relief(q.at(0,-.143,z=3.017),2.159,1.208,157)
                q.b('Oak head',0,-.036,2.48,3.373,.209,.171,'glWalnut')
                for j in range(3):
                    h=2.493+.041*j
                    q.shape('Moulded gable',[(-1.731,h),(0,h+.234),(1.731,h)],-.228+.037*j,.046,'glWarmTimber' if j!=1 else 'glWalnut')
                for s in (-1,1):
                    q.rod('Rake',(s*1.732,-.267,2.496),(0,-.267,2.738),.051,'glWalnut',8)
                    q.b('Oak leaf',s*1.418,-.109,1.259,.157,.246,2.537,'glWax',.009)
                    q.b('Capital',s*1.418,-.109,2.397,.317,.347,.162,'glWalnut',.012)
                    q.b('Tall plinth',s*1.418,-.109,.243,.237,.345,.507,'glWalnut',.008)
                    q.b('Brass line',s*1.401,-.234,1.462,.022,.027,1.641,'glGilt')
                for s in (-1,1):
                    q.b('Glazed return',s*1.521,.026,1.271,.311,.058,2.468,'clearPane')
                    q.b('Jamb',s*1.651,-.037,1.271,.099,.201,2.468,'glWalnut')
            if i==0:
                q.b('Name strip',0,-.143,4.193,3.282,.094,.254,'glWine',.009)
                q.txt('DONALDSON    READING    ROOM',0,-.196,4.19,.136,'glPaper')
            for s in(-1,1):
                q.b('Plinth',s*2.084,-.173,.342,.718,.163,.711,'glBone',.004)
                roll(q,2.084*s,-.201,.711,.771,.196,2,'glRelief')
        # Shared corner shafts. Modillions articulate every entablature.
        p=q.at(WID*.5-.145,-.382)
        articulated_column(p,4.511,.214,'glRelief')
        for z,r,h in ((.684,.304,.102),(4.138,.244,.043),(4.239,.288,.098),(4.481,.354,.091)):
            p.col('Capital ring',0,0,z,r,h,'glStone',24)
        for s in(-1,1):
            p.rod('Volute',(s*.241,-.176,4.221),(s*.241,-.293,4.221),.109,'glBone',16)
            p.rod('Volute eye',(s*.241,-.293,4.221),(s*.241,-.316,4.221),.051,'glStone',12)
        for h,w,z,m in ((.146,.476,4.534,'glBone'),(.114,.574,4.648,'glRelief'),(.128,.673,4.787,'glBone'),(.054,.693,4.891,'glGilt')):
            q.b('Cornice',0,-.147,z,WID+.083,w,h,m)
        for j in range(29):q.b('Dentil',(j-14)*.171,-.436,4.706,.081,.148,.114,'glRelief')
        for j in(-1,1):
            u=q.at(j*1.348,-.626,z=4.728)
            u.rod('Light',(0,0,0),(0,-.112,-.154),.067,'glGalvanized',10)
            u.rod('Lens',(0,-.113,-.154),(0,-.121,-.166),.052,'glStrip',10)
        if i%2:
            q.light('Flaxman | plaster grazing',0,-1.373,4.205,34.,2.76,1.324,(0,-.124,1.698),(1.,.913,.789))
        else:q.light('Flaxman | lantern',0,-2.696,4.168,29.,3.809,2.71,(0,-4.891,.837),(.861,.928,1.))
def high():
    g.group(ZONE+'Drum and upper arches')
    for i in range(8):
        a=i*pi/4
        q=Room(-R*sin(a),Y+R*cos(a),a,10.313)
        span=2.446 if i!=4 else 2.094
        op=span*.5
        # Shaped spandrel with a fitted semicircular clerestory.
        for s in(-1,1):
            q.b('Drum wall',s*(WID+span)*.25,0,2.115,(WID-span)*.5+.067,.242,4.277,'glPutty')
        p=[(-op,4.241),(op,4.241)]+[(op*cos(k*pi/24),2.647+op*sin(k*pi/24))for k in range(25)]
        q.shape('Spandrel',p,-.12,.129,'glPutty')
        old.arch(angle(q),op,12.96,10.31,.119,'glBone',.191,.156,24,'clearPane' if i!=4 else 'glWalnut')
        if i==4:
            tableaux(q.at(0,-.137),i)
            q.path('Framed reveal',[(.921*cos(j*pi/24),-.291,2.475+.953*sin(j*pi/24))for j in range(25)],.054,'glWalnut',8)
        elif i in(1,3,5,7):
            # A subdued backing in the blind lunettes. Their glazing catches the room.
            old.arch(angle(q),op-.022,12.945,10.36,.039,'glLatex',.058,-.04,22,'tCurtain')
        elif i in(2,6):
            old.arch(angle(q),op-.034,12.945,10.36,.024,'glLatex',.041,-.097,22,'glLit')
        if i!=4:
            q.b('Spring',0,-.193,2.562,span,.071,.072,'glRelief')
            for x in(-.639,0,.639):
                h=2.619+sqrt(op*op-x*x)
                q.b('Bar',x,-.181,h*.5,.031,.061,h,'glRelief')
            for j in range(3):q.b('Cross bar',0,-.188,.644*(j+1),span,.043,.039,'glRelief')
            q.path('Radial bar',[(.649*cos(k*pi/16),-.184,2.586+.649*sin(k*pi/16))for k in range(17)],.024,'glRelief',5)
        q.b('Key',0,-.183,2.76+op,.157,.293,.262,'glBone')
        articulated_column(q.at(WID*.5-.093,-.453),4.043,.217,'glRelief')
        for j in range(4):q.b('Roof cove',0,-.134-j*.077,4.029+j*.086,WID+.125,.358+j*.067,.097,'glBone'if j in(0,2)else 'glLatex')
        if i in(2,6):q.light('Flaxman | high window',0,-.596,2.208,172.,1.441,3.041,(0,-6.102,-2.854),(.772,.883,1.))
        elif i==4:q.light('Flaxman | lunette',0,-1.448,3.472,37.,1.619,.729,(0,-.379,1.446))
    for z,r,d,m in ((14.491,5.733,.161,'glBone'),(14.633,5.708,.112,'glRelief'),(14.779,5.756,.079,'glDomeLine')):
        ring(O,0,Y,z,r,d,m,96)
def dome():
    g.group(ZONE+'Recessed sectors and floral bosses')
    # Circular dome above an octagonal drum, below the lead and glass outer dome.
    # Each panel follows the rise of the shell. Profile mouldings are concentric.
    def point(a,u,d=0.0):
        return ((5.837-d)*cos(u)*cos(a),Y+(5.837-d)*cos(u)*sin(a),14.736+(4.284-d)*sin(u))
    def panel(a,b,u,v,d,w,m):
        n=5;k=max(1,round((v-u)*12))
        points=[(a+(b-a)*j/n,u)for j in range(n)]+[(b,u+(v-u)*j/k)for j in range(k)]+[(b+(a-b)*j/n,v)for j in range(n)]+[(a,v+(u-v)*j/k)for j in range(k)]
        V=[point(x,y,z)for x,y in points for z in(d,d+w)]
        faces=[(i*2,((i+1)*2)%len(V),((i+1)*2+1)%len(V),i*2+1) for i in range(len(points))]
        g.mesh('Recess',V,faces,m)
        for (x,y),(X,Z) in zip(points,points[1:]+points[:1]):
            O.rod('Plaster bead',point(x,y,d+w),point(X,Z,d+w),w*.42,m,5)
    for j in range(16):
        a=j*tau/16;b=a+tau/16
        for x,X in ((a-.047,a+.047),(a+.047,b-.047)):
            n=4;k=18
            pts=[point(x+(X-x)*i/n,1.388*t/k) for i in range(n+1)for t in range(k+1)]
            faces=[(i*(k+1)+t,i*(k+1)+t+1,(i+1)*(k+1)+t+1,(i+1)*(k+1)+t) for i in range(n)for t in range(k)]
            g.mesh('Dome segment',pts,faces,'glDome',True)
            for u,v in ((.043,.247),(.294,.947),(.991,1.214)):
                panel(x+.008,X-.008,u,v,.012,.029,'glDomeLine')
                if X-x>.221:panel(x+.032,X-.032,u+.041,v-.041,.02,.023,'glCove')
        for u in(.147,1.108):
            r=.241 if u<.38 else .137
            pts=[point(a+d*(.033 if r>.2 else .043),u+.061*v,.034)for d,v in ((-1,-1),(-1,1),(1,1),(1,-1))]
            g.mesh('Red square',pts,[(0,1,2,3)],'glWine')
            for k in range(7):
                h=tau*k/7
                p=point(a+r*.111*cos(h)/max(cos(u),.52),u+r*.154*sin(h),.071)
                O.ball('Petal',*p,r*.248,'glRelief',7,4)
            O.ball('Patera',*point(a,u,.121),r*.226,'glBone',8,4)
    O.col('Crown',0,Y,18.915,1.089,.063,'glLit',64)
    ring(O,0,Y,18.889,1.034,.11,'glBone',64)
    for j in range(16):
        a=tau*j/16
        O.rod('Glazing bar',(0,Y,18.850),(.984*cos(a),Y+.984*sin(a),18.850),.02,'glGilt',6)
    O.light('Flaxman | diffuse skylight',0,Y,18.657,278.,2.11,2.11,c=(.807,.911,1.))
    O.light('Flaxman | ceiling bounce',0,Y,13.886,148.,3.914,3.819,(.031,Y,18.375),(.993,.913,.77))
def rotunda():
    import gallery_timeline
    base();seat();elevation();high();dome();gallery_timeline.octagon()
def views():
    import gallery_timeline
    gallery_timeline.views()
    O.cam(695,'Flaxman · towards the portico  [1 × 1]',(.0,21.961,F+1.542),(0,Y,F+1.542),24.268)
    cap.CAMERAS[695].update(shift=.216,ratio=1.)
    O.cam(696,'Flaxman · glazed pedestal',(-4.861,16.946,F+1.614),(.0,15.263,F+1.749),29.434)
    O.cam(697,'Flaxman · casts in low relief',(-.089,12.873,F+1.527),(-4.732,11.729,F+2.122),27.028)
    O.cam(698,'Flaxman · the drum',(-1.378,12.794,F+2.414),(.284,15.927,15.39),16.771)
    O.cam(699,'Flaxman · across the oculus',(3.186,18.019,F+1.648),(-2.348,13.651,F+1.313),20.926)
    path('Flaxman • the gallery circuit',[(3.661*cos(i*tau/28),Y+3.661*sin(i*tau/28),F)for i in range(29)])
