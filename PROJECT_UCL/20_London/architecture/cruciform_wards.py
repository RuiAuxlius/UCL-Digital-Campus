"""Gower-facing ward bays, grilles, balconies and roof silhouettes."""
from cruciform_parts import *
def masks(f,z,w,off=.181):
    # Two rows of tracery in a ventilator panel, cast in terracotta.
    f.b(0,off,z,w,.087,.661,'cuQuarry','Tracery backing')
    relief(f,0,off+.104,z,w+.061,.723,'cuCookie',.083,.143)
    for j in range(4):
        x=(j-1.5)*w/4.17
        for s in (-1,1):
            f.b(x+s*.14,off+.127,z-.029,.044,.108,.511,'cuMarl','Grille bar')
        for v in (-.122,.128):
            r=.109 if v<0 else .124
            for k in range(6):
                a=pi/3*k;b=a+pi/3
                f.rod((x+r*cos(a),off+.145,z+v+r*sin(a)),(x+r*cos(b),off+.145,z+v+r*sin(b)),.026,'cuBole',5)
        f.b(x,off+.143,z,.051,.127,.105,'cuMarl','Billet')
    f.b(0,off+.161,z+.33,w+.168,.157,.087,'cuMarl','Sill')
    for i in range(5):boss(f,(i-2)*.279,off+.203,z+.049,.039,.066,'cuOchre')

def roundel(f,z):
    f.b(0,.136,z,1.474,.267,.775,'stockGlaze','Spandrel')
    boss(f,0,.309,z,.323,.081,'cuBlack',19)
    for r,d,m in ((.321,.047,'cuMarl'),(.348,.022,'cuCookie'),(.403,.019,'cuOchre')):ring(f,0,.324,z,r,d,m,22)
    for i in range(-2,3):
        x=i*.099
        h=sqrt(.294**2-x*x)
        f.b(x,.349,z,.026,.049,2*h,'cuQuarry','Ventilator')
        f.b(0,.355,z+x,2*h,.049,.023,'cuQuarry','Ventilator')
    for s in (-1,1):
        f.b(s*.527,.224,z,.229,.13,.614,'cuMarl','Cartouche')
        f.b(s*.548,.289,z,.139,.069,.441,'cuCookie','Stile')
        for a in (-1,1):boss(f,s*.564,.366,z+.196*a,.038,.048,'cuBole')
    for i in (-1,1):
        p=[(x,z+i*(.377+.132*cos(x*3.82)))for x in [j*.089 for j in range(-9,10)]]
        for (x,h),(u,d)in zip(p,p[1:]):
            f.rod((x,.324,h),(u,.324,d),.037,'cuCookie',6)

def assets():
    for i,glass in enumerate(('windowEast','windowSmoke','windowCharcoal','glowEast')):
        with kit('Cruciform • moulded sash '+str(i)):
            f=Face(0,0)
            f.b(0,.153,1.38,1.501,.179,2.841,'cuQuarry','Back reveal')
            f.b(0,.257,1.394,1.215,.022,2.736,glass,'Window')
            if i in (1,3):
                f.b(0,.274,2.416,1.166,.013,.721,'cuMist' if i==1 else 'cuHoney','Blind')
                f.b(0,.291,2.044,1.18,.041,.036,'cuIvory','Blind bar')
            for j in (0,1):
                d=.302+j*.028
                f.b(0,d+.004,1.373+j*.063,1.231,.078,.059,'sash','Meeting rail')
                f.b(0,d,2.737*j+.019,1.211,.091,.067,'sash','Stool')
                if j==1:f.b(0,d,2.623,1.19,.033,.029,'cuSilver','Vent')
                for a in (-1,1):
                    f.b(a*.581,d,.731+1.354*j,.049,.083,1.456,'sash','Sash upright')
                    f.b(a*.642,d,.731+1.354*j,.069,.125,1.456,'cuGreige','Weight box')
            for s in (-1,1):
                f.b(s*.767,.201,1.373,.205,.396,2.876,'cuBole','Jamb')
                f.b(s*.736,.402,1.365,.109,.054,2.639,'cuCookie','Reeded edge')
                for side in (-1,1):
                    f.b(s*(.742+side*.078),.403,1.521,.029,.047,2.48,'cuRusset','Quirk')
                for z in (.043,2.297,2.594,2.806):
                    f.b(s*.768,.358,z,.243,.168,.074,'cuCookie','Crossette')
                boss(f,s*.771,.479,2.429,.072,.079,'cuMarl',14)
                ring(f,s*.771,.478,2.429,.064,.014,'cuOchre',12)
            for z,d,h,w,m in [(-.091,.259,.114,1.779,'cuMarl'),(-.018,.422,.081,1.885,'cuCookie'),(2.849,.369,.163,1.837,'cuBole'),(2.977,.387,.08,1.93,'cuMarl'),(3.041,.461,.072,1.96,'cuCookie')]:
                f.b(0,d*.571+.09,z,w,d,h,m,'Moulded head')
            for j in range(15):
                f.b((j-7)*.114,.478,2.919,.063,.061,.047,'cuOchre','Dogtooth')
    with kit('Cruciform • pierced apron'):masks(Face(0,0),-.564,1.357,.262)
    with kit('Cruciform • ocular grille'):roundel(Face(0,0),-.706)
    with kit('Cruciform • beaded strip'):
        g=Face(0,0)
        for i in range(146):
            z=2.837+i*.119
            g.b(0,.068,z,.453,.196,.117,'cuBole' if i%3 else 'cuRusset','Brick')
        for s in (-1,1):
            g.b(s*.19,.196,11.416,.032,.119,17.586,'cuCookie','Fillet')
        for z in (2.758,6.489,6.903,10.596,10.908,15.021,15.47,18.953,19.322,19.752,20.14):
            g.b(0,.187,z,.484,.137,.104,'cuMarl' if z<18 else 'cuIvory','Springing')
        g.b(0,.202,20.371,.422,.191,.263,'cuMarl','Impost')
    with kit('Cruciform • balcony'):
        g=Face(0,0)
        for s in (-1,1):
            g.poly([(s*1.043,.021),(s*1.354,.051),(s*1.354,-.677),(s*1.197,-.469)],.169,1.058,'cuCookie','Corbel')
            g.b(s*1.281,.749,.502,.076,1.433,1.043,'cuBlack','Return railing')
        g.b(0,.713,.027,2.791,1.495,.142,'cuMarl','Balcony')
        g.b(0,1.419,.99,2.821,.115,.086,'cuQuarry','Rail')
        for x in (-1.293,0,1.293):g.b(x,1.427,.506,.062,.083,.986,'cuBlack','Post')
        for j in range(22):g.b((j-10.5)*.122,1.42,.531,.019,.033,.867,'cuBlack','Bar')
        for j in range(6):ring(g,(j-2.5)*.422,1.447,.487,.197,.017,'cuBlack',11)
        g.b(0,1.419,.887,2.622,.058,.057,'cuBlack','Rail')

def wards():
    group(D+'11 • Ward lights and grilles')
    outline=next(w['xy']for w in json.load(open(ROOT/'02_GIS/campus_context.json'))['polygons']if w['id']==27432119)
    for j,(a,b) in enumerate(zip(outline,outline[1:]+outline[:1])):
        f,w=line(b,a)
        if w<2.9 or max(a[1],b[1])<-98.34 or min(a[0],b[0])>25.7 or max(a[0],b[0])<-30.7:continue
        front=j in (3,113)
        count=2 if front else max(1,round(w/3.31))
        for i in range(count):
            x=(i-.5*(count-1))*w/count*(.79 if front else 1.)
            u,v,_=f.p(x,.11,0)
            if not(v>-98.34 and -30.7<u<25.67):continue
            for k,z in enumerate((2.86,7.25,11.71,16.11)):
                snap(f,'Cruciform • moulded sash '+str(3 if (17*j+11*i+3*k)%10==0 else (i+k+j)%3),x,0,z)
                if j in (9,105):snap(f,'Cruciform • balcony',x,.116,z)
                elif k==3:snap(f,'Cruciform • ocular grille',x,.148,z)
                elif k in (1,2):snap(f,'Cruciform • pierced apron',x,.122,z)
                if front and k==3:
                    g=f.offset(x,.442)
                    curve(g,.029,z-.008,.951,.174,.071,.158,'cuCookie')
            if j not in (9,105):
                for s in (-1,1):snap(f,'Cruciform • beaded strip',x+s*.964,.072,0,(.722,1,1))
        # Paired chimney stacks flanking the lodge from the opposite gates.
        for z,d,h,m in [(10.898,.096,.045,'cuGold'),(15.332,.135,.073,'cuIvory'),(18.966,.101,.073,'cuIvory'),(19.366,.119,.073,'cuIvory'),(19.791,.119,.072,'cuIvory'),(20.161,.168,.105,'cuCookie'),(20.512,.279,.126,'cuCookie'),(20.719,.443,.093,'cuMarl')]:
            f.b(0,.082,z,w,d,h,m,'Band')
        for i in range(round(w/.314)):
            f.b((i+.5)*w/round(w/.314)-w/2,.212,20.335,.146,.184,.171,'cuMarl','Corbel')
        for s in (-1,1):
            for z in (6.641,10.791,15.413,20.048):
                f.b(s*(w/2-.2),.189,z,.262,.162,.069,'cuQuarry','Drain collar')
            if front:
                snap(f,'Cruciform • beaded strip',s*(w/2-.524),.067,0)
                for z in (3.277,7.469,11.922,16.443):
                    g=f.offset(s*(w/2-.789),.081)
                    grid(g,.479,1.688,z+1.063,.096,1,2,'sash','windowSmoke',.047,.034)
                    reveal(g,.512,1.778,z+1.063,.117,'cuMarl',.066,True)
        if front:
            g=f.offset(0,.282)
            g.b(0,.038,21.056,w*.519,.191,.142,'cuCookie','Outsill')
            curve(g,.041,21.048,w*.242,2.167,.103,.145,'cuMarl')
            curve(g,.063,21.048,w*.25,2.25,.09,.126,'cuCookie')
            for i in (-2,-1,1,2):
                boss(g,i*1.373,.097,23.263,.109,.167,'cuBole',12)
            for i in range(-6,7):g.b(i*.325,.042,23.812,.172,.194,.156,'cuBole','Dentil')
            for s in (-1,1):
                for i in range(17):
                    u=(i+.3)*w*.397/17
                    g.b(u*s,.071,26.004-u*2.674/(w*.41),.099,.122,.182,'cuMarl','Raking tooth')
                for z,h,d in ((23.379,.204,.278),(23.569,.132,.356),(26.346,.141,.221)):
                    g.b(0,.064,z,w*.931 if z<26 else .41,d,h,'cuBole','Band')
            g.poly([(-.277,25.733),(.277,25.733),(.212,25.323),(0,25.131),(-.212,25.323)],-.066,.157,'cuMarl','Device')

def cap():
    # Add to a shared prototype. Existing corners retain their footprint,
    # but acquire individual lead courses, secondary ribs and lancet hoods.
    with prototype('UCH | pavilion tower'):
        for i in range(4):
            f=Face(0,0,i*H)
            for k in range(9):
                f.b(0,2.224,26.377+k*.144,4.312,.082,.074,'cuSlate','Rain louvre')
            for k in range(10):
                z=28.902+k*.331;w=2.943-(z-28.86)*.82
                f.b(0,w/2,z,w+.037,.042,.034,'cuRoof','Slate coursing')
            for j in (-1,1):
                for a,b in ((26.141,27.828),(23.524,26.15)):
                    f.rod((j*(2.177 if a>25 else 3.766),2.173 if a>25 else 3.766,a),(j*2.178,2.178,b),.043,'lead',6)
                for x in (1.497,2.837):
                    f.b(j*x,3.598,11.237,.106,.19,17.513,'cuBole','Rib')
                for z in (2.709,7.122,11.581,16.069):
                    g=f.offset(j*2.118,3.602)
                    g.b(0,.148,z-.092,1.298,.226,.114,'cuMarl','Cill')
                    for x in (-.58,.58):g.b(x,.108,z+1.082,.108,.146,2.359,'cuBole','Jamb')
                    g.b(0,.207,z+2.374,1.394,.15,.108,'cuCookie','Head')
                    for q in (-1,1):boss(g,q*.563,.269,z+2.221,.051,.116,'cuOchre')
                for j1 in range(4):
                    g=f.offset(j*2.104,3.757)
                    g.b(0,.015,5.71+j1*4.404,1.023,.093,.048,'cuMarl','Band')
            for s in (-1,0,1):
                g=f.offset(s*1.634,3.641)
                curve(g,.046,22.304,.658,.617,.081,.177,'cuCookie')
                g.b(0,.101,20.968,1.463,.18,.128,'cuMarl','Sill')
            for k in range(13):
                f.b((k-6)*.541,3.68,20.144,.187,.162,.112,'cuMarl','Corbel')
        for j in (1,2):
            sphere('Copper knop',(0,0,32.363+j*.191),.137/j,'cuSilver',12,7)

def stage(x,y,h,r,H_,R,m):
    def poly(z,d):return [(x+d*cos((k+.5)*pi/4-.021),y+d*sin((k+.5)*pi/4-.021),z) for k in range(8)]
    a=poly(h,r);b=poly(H_,R);mesh('Octagonal lantern',a+b,geo.ends(8),m)
    return a,b
def cupola():
    group(D+'12 • Stair projection and belfry')
    x=-1.669;y=-113.31
    for a,b,c,d,m in [(5.33,5.093,21.816,5.093,'stockGower'),(21.814,5.095,21.952,5.351,'cuBole'),(21.953,5.35,22.205,5.341,'cuMarl'),(22.203,5.411,26.965,2.098,'slate'),(26.964,2.098,27.363,2.255,'cuRoof'),(27.361,2.255,29.646,.202,'stockGlaze')]:
        low,high=stage(x,y,a,b,c,d,m)
        if a>22:
            for p,q in zip(low,high):beam('Hip roll',p,q,.055,'lead',7)
    for j in range(8):
        f=Face(x,y,pi-.021+j*pi/4).offset(0,4.736)
        for h,w,d,m in [(8.947,.082,.129,'cuCookie'),(9.294,.16,.246,'cuBole'),(14.553,.096,.206,'cuIvory'),(15.876,.163,.195,'cuCookie'),(21.392,.131,.234,'cuMarl'),(21.591,.147,.352,'cuCookie')]:
            f.b(0,.034,h,3.94,d,w,m,'Course')
        for i in (-1,0,1):
            g=f.offset(i*1.218)
            for z,h in ((9.799,3.773),(16.151,4.098)):
                grid(g,.934,h,z+h/2,.107,2,3,'sash','windowEast',.043,.022)
                reveal(g,.962,h,z+h/2,.082,'cuBole',.087)
                barfan(g,.481,.632,z+h,.143,2,'sash','windowEast')
                dressed(g,.188,z+h,.503,.674,.087,.168,'cuMarl','cuCookie',9)
                g.b(0,.161,z-.103,1.128,.206,.114,'cuCookie','Sill')
        for a in range(7):f.b((a-3)*.531,.149,21.225,.221,.269,.23,'cuMarl','Dog tooth')
    cyl('Finial',(-1.669,-113.31,29.876),.041,.663,'brass',8)
    sphere('Finial',(-1.669,-113.31,29.823),.104,'cuMarl',12,8)
    x=-1.57;y=-118.081
    for a,b,c,d,m in [(20.941,4.238,27.62,4.238,'stockGlaze'),(27.617,4.237,27.992,4.412,'cuBole'),(27.991,4.445,28.134,4.457,'lead'),(28.126,4.461,29.416,3.122,'slate'),(29.41,3.126,32.721,3.126,'cuQuarry'),(32.716,3.28,33.054,3.288,'lead'),(33.05,3.298,35.138,2.106,'cuSlate'),(35.136,2.126,35.451,2.303,'lead'),(35.45,2.334,40.331,.133,'cuSlate')]:
        low,high=stage(x,y,a,b,c,d,m)
        if a>27:
            for p,q in zip(low,high):beam('Lead flashing',p,q,.049,'lead',8)
    for j in range(8):
        f=Face(x,y,pi-.021+j*pi/4).offset(0,2.871)
        for u in (-1.164,-.386,.386,1.164):
            f.b(u,.089,31.066,.117,.151,3.433,'lead','Louvre stile')
            f.b(u,.13,29.564,.199,.192,.114,'cuSilver','Foot')
        for k in range(15):f.b(0,.048,29.639+k*.201,2.391,.143,.071,'cuRoof','Louvre')
        for z in (28.221,29.355,32.704):
            f.b(0,.117,z,2.454,.233,.13,'cuSlate','Rail')
        for i in range(9):
            z=33.293+i*.564
            v=3.305-.567*(z-33.059) if i<4 else 2.344-.446*(z-35.451)
            f.b(0,v*.924-2.87,z,v*.771,.074,.031,'lead','Lead welt')
    for z,r,h in ((40.747,.059,1.342),(41.497,.027,1.551)):cyl('Conductor',(x,y,z),r,h,'ironInk',9,r*.51)
    sphere('Pinnacle',(x,y,40.879),.221,'brass',12,8)
    for s in (-1,1):
        for u,v,a in ((8.194,-107.67,.77),(17.443,-100.29,.76),(22.511,-126.908,-.76),(12.75,-135.563,-.75)):
            instance('UCH | stack',(x+s*u,v,20.776),s*a)

def build():
    assets();wards();cap();cupola()
    for n,title,p,q,l in [
        (868,'Gower Street • from the gate',(1.912,-64.771,1.679),(-.614,-99.125,14.011),20),
        (869,'Cruciform • northern wing',(-19.446,-70.391,1.611),(-13.252,-90.856,10.267),24),
        (870,'Waterhouse • pierced grilles',(4.194,-78.093,7.969),(9.455,-93.114,11.288),29),
        (871,'Cruciform • at parapet level',(-1.346,-72.192,14.749),(-1.77,-108.546,16.958),23),
        (872,'Waterhouse • chimneys and belfry',(14.477,-81.341,28.819),(-2.931,-110.53,27.016),30),
        (873,'Cruciform • oriel and corner tower',(-17.374,-72.15,3.214),(-33.915,-86.29,14.088),22)]:
        camera(n,title,p,q,l)
