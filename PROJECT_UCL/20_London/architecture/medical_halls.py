"""Three-dimensional lecture fittings. Basis: Pitt et al. LT25–26, UCL Lecturecast
list and AccessAble photographs. The number and spacing of rows are inferred."""
from medical_lib import *
from medical_inside import H,F
import campus_api as api
C=ZONE+'03 Theatres / '
def seatkit(key,w,d,m):
    with kit('MS • '+key):
        f=Face(0,0)
        for side in (-1,1):
            x=side*w*.362
            f.b(x,0,.022,.061,d*.768,.039,'engRubber','Bolt plate')
            f.b(x,-d*.137,.221,.037,d*.181,.409,'iron','Seat bracket')
            f.rod((x,-d*.131,.346),(x,-d*.541,.764),.021,'aluminiumPewter',6)
        f.b(0,0,.407,w,d,.091,m,'Squab',.033)
        # Curved pad with edge piping, pitched slightly aft.
        box('Back rest',f.p(0,-d*.446,.696),(w,.087,.532),m,(-.094,0,0),.034)
        f.b(0,-d*.358,.382,w-.013,.074,.173,m,'Hinge cushion',.02)
        for side in (-1,1):
            x=side*(w/2-.004)
            f.rod((x,-.158,.461),(x,-.216,.911),.005,'msJade',5)
            boss(f,x-.011,-.164,.406,.015,.009,'brushedMetal',7)
def arcdeck(cx,y,r,R,a,b,z,Z,m,n=14):
    def xy(d,j):q=a+(b-a)*j/n;return (cx+d*sin(q),y+d*cos(q))
    # Each segment has a planar top and two smooth arcs, no overlapping clipped squares.
    pts=[xy(r,j) for j in range(n+1)]+[xy(R,j)for j in range(n,-1,-1)]
    if b>a:pts.reverse()
    prism('Swept bench',pts,z,Z,m)
def lecture_lamp(x,y,z,w=.189,d=.189):
    box('Recess',(x,y,z),(w+.057,d+.057,.045),'brushedMetal')
    box('Louver lens',(x,y,z-.029),(w,d,.021),'opalGlow')
def teacher(f,z,w=1.75):
    f.b(0,0,z+.761,w,.767,.037,'engSlate','Demonstration desk',.009)
    f.b(0,-.318,z+.461,w-.075,.081,.461,'msCard','Modesty panel')
    for s in (-1,1):
        u=(w/2-.072)*s
        f.b(u,0,z+.386,.056,.576,.752,'iron','Pedestal')
        f.b(u,0,z+.029,.089,.624,.054,'engSlate','Foot')
    monitor(f,-.171,-.057,z+.784,.411)
    f.b(w*.257,.135,z+.813,.239,.188,.064,'ironInk','Controller',.007)
    f.b(w*.257,.135,z+.848,.187,.147,.014,'screenBlue','Touchscreen')
    f.rod((-w*.322,-.168,z+.791),(-w*.322,-.167,z+1.091),.013,'ironInk')
    f.rod((-w*.322,-.167,z+1.091),(-w*.282,-.044,z+1.144),.011,'ironInk',7,.023)
def projector(x,y,z):
    box('Suspension',(x,y,z-.219),(.107,.061,.416),'brushedMetal')
    box('Projector',(x,y,z-.444),(.461,.327,.152),'concreteFine',bevel=.018)
    beam('Lens',(x-.082,y-.187,z-.445),(x-.082,y-.155,z-.445),.056,'ironInk',14)
    for i in range(8):box('Cooling slot',(x+.071+i*.013,y-.166,z-.446),(.006,.018,.091),'aluminiumPewter')
def whiteboard(f,w,z,h):
    f.b(0,0,z,w,.112,h,'concreteFine','Carriage')
    for s in (-1,1):f.b(s*(w/2+.027),.079,z,.094,.136,h+.064,'brushedMetal','Upright')
    for i in (-1,1):
        b=z+i*(h-.064)/4
        f.b(0,.117,b,w-.042,.06,h/2-.057,'plasterWhite','White enamel')
        relief(f,0,.135,b,w-.022,h/2-.044,'brushedMetal',.032,.046)
        f.b(0,.182,b-h/4+.024,w-.046,.127,.041,'aluminiumPewter','Pen tray')
    for i,m in enumerate(('gScarlet','msBottle','ironInk')):f.b(i*.181,.181,z-h/2+.055,.14,.017,.021,m,'Marker')
def schild():
    group(C+'G46 / Lobby and walls')
    cx,y=100.462,14.87;w=10.591;d=7.933;z=H+1.246
    high=9.222
    f=Face(cx,y,pi)
    block('Floor',cx-w/2,cx+w/2,y,y+d,z-.539,z,'engRubber')
    block('Ceiling',cx-w/2,cx+w/2,y,y+d,high,high+.154,'wallIvory')
    for q in (Face(cx,y,pi),Face(cx,y+d)):
        q.l(0,-.089,z,high,w,.187,'plasterWhite','Acoustic lining')
        q.b(0,.031,z+.091,w,.061,.182,'msCard','Skirting')
    s=Face(cx-w/2,y+d/2,pi/2)
    s.l(0,-.091,z,high,d,.192,'plasterWhite','Plaster')
    q=Face(cx+w/2,y+d/2,-pi/2)
    u=d/2-1.232
    panel(q,d,z,high,[(u,1.061,z,z+2.135)],.132,-.064,'plasterWhite')
    g=q.offset(u)
    for k in (-1,1):g.l(k*.559,-.02,z,z+2.197,.076,.179,'concreteFine','Jamb')
    g.b(0,-.017,z+2.168,1.174,.199,.064,'concreteFine','Jamb')
    g=g.offset(.529,-.03,pi/2)
    g.b(-.535,0,z+1.056,1.058,.046,2.101,'plasterWhite','Leaf')
    grid(g.offset(-.418),.194,.573,z+1.57,.031,1,1,'brushedMetal','windowGrey',.022)
    plaque(q,1.703,.064,z+1.508,.692,.258,'G46   H O Schild',.061,'msCard','inkwhite','Lecture Theatre')
    plaque(q.offset(u,0,pi),-.899,.11,z+1.543,.659,.289,'G46   H O Schild',.064,'msCard','inkwhite','Lower entrance')
    for x in (-4.561,4.561):
        for j in range(3):
            f.b(x,.071,z+.591+j*.757,.911,.149,.686,'plasterWhite','Panel')
    for i in range(4):
        xx=cx+(i-1.5)*2.504
        box('Rib',(xx,y+d/2,high-.134),(.187,d,.274),'wallIvory')
        for j in range(3):lecture_lamp(xx+.274,y+1.01+j*2.456,high-.016,.149,.203)
    for i in range(3):
        area('G46 • recessed panel',(cx+(i-1)*3.111,y+d*.55,high-.4),186,2.494,4.722,color=(1,.958,.934))
    projector(cx+.233,y+4.571,high-.078)
    whiteboard(f.offset(0,.137),3.412,z+1.958,2.241)
    teacher(Face(cx,y+1.164,pi),z,1.694)
    for j in range(4):
        x=cx+(j-1.5)*.677
        put('MS • Rose chair',x,y+.469,z,pi)
    for side in (-1,1):
        f.b(side*2.419,.027,z+3.402,.154,.145,.325,'wallIvory','Wall speaker')
        f.rod((side*2.403,.312,z+.88),(side*4.526,.312,z+.88),.037,'oakCoffee',9)
        for i in range(5):f.rod((side*(2.419+.526*i),.311,z+.017),(side*(2.419+.526*i),.311,z+.887),.025,'iron',8)
    area('G46 • chalkboard',(cx,y+1.006,high-.451),78,3.51,.422,(cx,y,z+1.81),(.87,.951,1))
    for s in (-1,1):
        g=Face(cx+s*4.822,y+4.436,-s*pi/2)
        g.b(0,.063,z+3.008,1.093,.114,.733,'engSlate','Monitor shell',.015)
        g.b(0,.127,z+3.005,1.026,.021,.652,'ironInk','Monitor')
        g.b(0,.012,z+3.593,.146,.174,.555,'brushedMetal','Hanger')
        g.b(0,.169,z+3.536,.588,.227,.098,'wallIvory','Speaker')
        for h in (3.886,3.751):
            f.b(s*2.714,.051,z+h,4.601,.103,.081,'wallIvory','Service rib')
        for v in range(4):
            f.b(s*3.171,.166,z+1.116+v*.446,1.336,.061,.412,'wallIvory','Absorber')
    plaque(f,-2.212,.122,z+1.57,.542,.227,'G46',.082,'msCard')
    group(C+'G46 / Concentric rows')
    # 72 fixed positions plus a flexible place. Radii follow the fan of the front furniture.
    n=0;rise=.309
    for i,places in enumerate((4,6,8,9,9)):
        r=2.723+i*.925;R=r+.563;level=z+rise*(i+1)
        start=asin(.542/r)
        end=start+places*.504/R
        for side in (-1,1):
            a,b=start*side,end*side
            aa=a*.939;bb=b+side*.062
            arcdeck(cx,y,r-.078,r+.855,aa,bb,z+.003,level,'engRubber',19)
            arcdeck(cx,y,r-.021,r+.286,a,b,level+.719,level+.765,'oakLight',24)
            arcdeck(cx,y,r-.023,r+.007,a,b,level+.695,level+.726,'engBirch',24)
            for j in range(places):
                t=a+(b-a)*(j+.5)/places
                put('MS • Schild',(cx+R*sin(t)),y+R*cos(t),level,-t)
                n+=1
                if not j%2:
                    p=Face(cx+(r+.134)*sin(t),y+(r+.134)*cos(t),-t)
                    p.b(0,0,level+.363,.062,.155,.717,'aluminiumPewter','Knee support')
                    p.b(0,0,level+.693,.182,.179,.041,'aluminiumPewter','Bracket')
                if j in (0,places-1):
                    cyl('Desk socket',(cx+(r+.129)*sin(t),y+(r+.129)*cos(t),level+.768),.057,.007,'msBottle',10)
            # Side guards are fitted to the taller tiers.
            if i>=1:
                for radius in (r,r+.791):
                    xx=cx+radius*sin(bb);yy=y+radius*cos(bb)
                    cyl('Steel post',(xx,yy,level+.39),.018,.87,'iron',7)
                beam('Oak rail',(cx+r*sin(bb),y+r*cos(bb),level+.82),(cx+(r+.791)*sin(bb),y+(r+.791)*cos(bb),level+.82),.031,'oakCoffee',8)
        for k in (0,1):
            v=y+r-.166+k*.4625
            zz=level-(1-k)*rise/2
            block('Aisle step',cx-.502,cx+.502,v,v+.465,z,zz,'engRubber')
            box('Contrast nose',(cx,v+.038,zz+.004),(.976,.065,.011),'concreteFine')
    assert n==72
    block('Back landing',cx-2.391,cx+2.391,y+7.187,y+d,z+.003,z+rise*5,'engRubber')
    put('MS • Schild',cx-1.717,y+d-.431,z+rise*5)
    q=[at(104.831,16.082,z),at(103.296,15.918,z),at(102.668,15.918,z),at(102.183,16.163,z),at(101.862,16.446,z),at(101.545,16.726,z),at(101.079,16.921,z),at(100.691,17.049,z),at(cx,17.246,z+.008),at(cx,17.451,z+.103),at(cx,21.958,z+rise*5),at(cx,22.298,z+rise*5)]
    api.ROUTES['Medical Sciences • from the ground gallery to G46'] +=[list(pt)for pt in q]
    camera(577,'G46 • curved oak benches',(99.958,22.311,z+rise*5+1.77),(100.739,16.919,z+1.321),15.1)
    camera(578,'H O Schild • at the lower entrance',(104.25,16.227,z+1.655),(99.33,19.45,z+1.451),19)
def av_hill():
    group(C+'131 / Historic envelope')
    cx,y,z,w,d=100.944,-.047,F,10.453,10.054
    top=z+4.485
    p=Face(cx,y+d)
    block('Ceiling',cx-w/2,cx+w/2,y,y+d,top,top+.098,'plasterWhite')
    p.l(0,-.098,z,top,w,.203,'wallIvory','Rear wall')
    p=Face(cx,y,pi)
    panel(p,w,z,top,[(0,1.872,z,z+2.342)],.179,-.055,'wallIvory')
    f=p.offset(0,-.127,pi)
    for s in (-1,1):
        f.b(.938*s,0,z+1.192,.089,.172,2.443,'oakDark','Jamb')
        g=f.offset(.891*s,0,pi/2*s)
        g.b(-.439*s,0,z+1.154,.874,.072,2.277,'msMarine','Blue door')
        grid(g.offset(-.459*s),.152,.628,z+1.442,.043,1,1,'iron','msLinen',.027,.019,.026)
        barrel(g,-.72*s,.032,z+1.016,.064,.276)
    f.b(0,0,z+2.345,1.944,.132,.114,'oakDark','Door head')
    for s in (-1,1):
        q=Face(cx+s*w/2,y+d/2,-s*pi/2)
        q.l(0,-.092,z,top,d,.178,'wallIvory','Lecture wall')
        for j in range(3):
            g=q.offset((j-1)*3.524)
            g.b(0,.021,z+1.517,2.019,.128,2.677,'msJade','Felt')
            roundtop(g,0,.091,z+2.854,1.009,.877,.144,'msJade',19)
            arch(g,0,.138,z+2.854,1.005,.873,.095,.122,'stoneChalk',19)
            for v in (-1,1):
                g.b(v*1.054,.09,z+1.571,.099,.135,2.607,'stoneChalk','Frame')
                g.b(v*1.056,.132,z+2.862,.161,.234,.076,'stoneWindow','Impost')
            g.b(0,.103,z+1.736,.066,.059,3.53,'wallIvory','End post')
            g.b(0,.105,z+2.636,1.985,.059,.068,'wallIvory','Rail')
            walllight(g,1.408,.144,z+3.154)
        whiteboard(p.offset(s*2.826,.127),3.169,z+1.972,2.285)
        p.b(s*4.653,.078,z+3.684,.221,.163,.392,'engSlate','Speaker')
    for i in range(5):
        x=cx+(i-2)*2.329
        box('Ceiling beam',(x,y+d/2,top-.164),(.319,d,.296),'plasterWhite')
        for j in range(2):lecture_lamp(x,y+2.301+4.914*j,top-.324,.181,3.836)
    for x in (cx-2.351,cx+2.351):
        for v in (2.123,7.469):
            area('AV Hill • louvred fitting',(x,y+v,top-.414),181,2.571,3.871,color=(1,.954,.842))
    teacher(Face(cx+2.442,y+1.251,pi),z,1.768)
    projector(cx,y+5.387,top-.378)
    group(C+'131 / Eleven tiers')
    n=0
    for j in range(11):
        v=y+2.193+j*.704;level=z+.143*j
        block('Rake',cx-w/2,cx+w/2,v,v+.709,z-.059,level,'carpetGrey')
        for s in (-1,1):
            box('Step edge',(cx+s*.202,v+.031,level+.003),(.429,.058,.009),'concreteFine')
            box('Step edge',(cx+s*4.883,v+.031,level+.003),(.564,.058,.009),'concreteFine')
            box('Writing ledge',(cx+s*2.557,v+.081,level+.731),(4.016,.224,.04),'gCanvas',bevel=.006)
            for i in range(8):
                u=s*(.777+i*.504)
                put('MS • Hill',cx+u,v+.452,level)
                n+=1
                if i%2:box('Arm',(cx+u,v+.087,level+.354),(.049,.105,.704),'iron')
        if j in (3,8):
            for s in (-1,1):
                q=Face(cx+s*(w/2-.217),v,-s*pi/2)
                q.b(0,0,level+2.097,.465,.103,.287,'engSlate','Wall-mounted grille')
                for i in range(6):q.b(0,.058,level+1.993+.041*i,.384,.029,.017,'ironInk','Grille')
    assert n==176
    block('Threshold',cx-1.044,cx+1.044,y-.216,y+.328,z-.011,z+.006,'engRubber')
    route('A V Hill • 131 to the upper benches',[at(cx,-1.476,z),at(cx,.737,z),at(cx,2.236,z),at(cx,9.462,z+1.43)])
    camera(579,'A V Hill • raked desks',(96.448,1.346,z+2.243),(102.566,6.817,z+1.291),19.7)
def build():
    seatkit('Rose chair',.462,.421,'msRose');seatkit('Schild',.43,.45,'msLagoon');seatkit('Hill',.48,.45,'msLagoon')
    schild();av_hill()
