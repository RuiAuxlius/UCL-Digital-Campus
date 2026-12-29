"""The two large basement auditoria.
Fan and long raked section registered against 494 CRU 013. Aisles,
sight lines and numbers of places reconstructed, not capacity data.
"""
from cruciform_parts import *
from cruciform_tiles import paneldoor,paneltext,radiator
from medical_halls import teacher,whiteboard
B=Face(-9.534,-125.969,-pi/4-.019)
CX=-8.371;CY=-119.319
def assets():
    for i,col in enumerate(('cuGreen','cuPistachio')):
        with kit('Cruciform • tip-up '+str(i)):
            g=Face(0,0)
            for s in (-1,1):
                x=s*.184
                g.b(x,-.097,.039,.069,.298,.041,'cuQuarry','Base')
                g.b(x,-.118,.261,.042,.09,.439,'cuInk','Pivot')
                g.rod((x,-.101,.377),(x,-.236,.748),.018,'cuQuarry',7)
                g.b(x,-.374,.349,.038,.042,.632,'cuQuarry','Bench support')
                g.b(x,-.373,.037,.057,.092,.059,'cuQuarry','Shoe')
            g.b(0,.016,.434,.481,.401,.092,col,'Foam',.032)
            g.b(0,.009,.38,.412,.355,.041,'cuBlack','Pan')
            box('Back',g.p(0,-.215,.724),(.47,.104,.571),col,(-.094,0,0),.042)
            for x in (-.224,.224):
                g.rod((x,-.151,.548),(x,-.185,.955),.007,col,6)
            g.b(0,-.275,.733,.34,.032,.275,'cuGreen','Lumbar support',.014)
            g.b(0,-.393,.72,.527,.239,.042,'oakLight','Writing surface',.009)
            g.b(0,-.279,.715,.525,.026,.039,'cuHoney','Lip')
            g.b(0,-.469,.627,.506,.033,.144,'oakLight','Fascia')
            g.b(0,-.381,.684,.429,.042,.037,'cuSilver','Rail')
    with kit('Cruciform • ceiling box'):
        f=Face(0,0)
        f.b(0,0,-.163,.062,.079,.307,'cuMist','Pole')
        f.b(0,0,-.367,.563,.441,.141,'cuSnow','Data projector',.022)
        for j in range(13):f.b(.074+j*.014,.221,-.36,.007,.018,.073,'cuGreige','Vent')
        for r,m,t in ((.077,'cuBlack',.231),(.055,'cuBlue',.237),(.034,'cuDove',.242),(.015,'opalGlow',.247)):
            boss(f,-.116,t,-.365,r,.021,m,14)
    with kit('Cruciform • can'):
        cyl('Inlay',(0,0,-.029),.119,.061,'cuGreige',13)
        cyl('Lamp',(0,0,-.065),.096,.016,'opalGlow',13)
def stage(f,w=4.647,alt=False):
    whiteboard(f,w+.406,F+2.079,2.599)
    # Screens, articulated AV head, suspended speakers, lectern with controls.
    f.b(0,.233,F+3.538,w+.392,.163,.154,'cuSnow','Roller')
    f.b(0,.264,F+2.27,w,.041,2.453,'cuInk','Screen')
    f.b(0,.292,F+2.27,w-.129,.037,2.351,'wallIvory','Acoustic screen')
    f.b(0,.317,F+1.044,w+.098,.073,.044,'cuBlack','Weight')
    f.b(0,.317,F+3.198,w-.136,.017,.359,'cuJade' if alt else 'cuBlue','Slide header')
    tone(f,'UCL    |    FACULTY OF MEDICAL SCIENCES',0,.331,F+3.184,.126,'inkwhite')
    tone(f,'Tissue and organ structure' if alt else 'The human heart',-.414,.318,F+2.611,.211,'cuDenim')
    tone(f,'Cruciform Building    /    B404' if alt else 'Cruciform Building    /    B304',-.604,.318,F+1.319,.114,'cuJade')
    for j in range(7):
        h=F+2.309-.117*j
        f.b(-.543,.313,h,1.139+.172*(j%3),.011,.014,'cuTeal','Typeset line')
        boss(f,-1.37,.322,h,.022,.013,'cuForest')
    if not alt:
        # An original pressure trace drawn as geometry on the slide.
        p=[(.647,.22),(.704,.22),(.742,.299),(.804,.22),(.845,.22),(.873,.17),(.909,.611),(.959,.009),(1.015,.219),(1.172,.222),(1.24,.282),(1.304,.292),(1.41,.223),(1.534,.223)]
        for j in (0.,.606):
            for (x,y),(X,Y)in zip(p,p[1:]):f.rod((x,.326,F+1.674+j+y),(X,.326,F+1.674+j+Y),.009,'cuScarlet' if j==0 else'cuTeal')
    else:
        for i in range(3):
            for j in range(4):
                x=.731+i*.284+.026*j;z=F+1.61+j*.321
                ring(f,x,.346,z,.123,.013,'cuJade' if (i+j)%3 else'cuBole',12)
                boss(f,x+.022,.339,z,.061,.014,'cuTeal')
    for i in (-1,1):
        q=f.offset(i*(w/2+.352),.218)
        q.b(0,.039,F+2.628,.298,.318,.731,'cuBlack','Speaker',.024)
        for h,d in ((.176,.067),(-.12,.118)):
            boss(q,0,.209,F+2.628+h,d,.029,'cuInk',14)
            ring(q,0,.22,F+2.628+h,d,.007,'cuQuarry',16)
    q=f.offset(.761,1.577,pi)
    teacher(q,F,1.517)
    q.b(0,-.354,F+.351,1.462,.022,.655,'cuSilver','Modesty panel')
    g=q.offset(0,-.376,pi)
    g.b(0,0,F+.386,1.377,.017,.227,'cuDenim','Lectern identity')
    tone(g,'University College London',0,.019,F+.393,.078,'cuSnow')
    f.b(-1.169,1.557,F+.752,1.513,.681,.054,'cuSnow','Demonstrator table',.006)
    for s in (-1,1):
        for t in (-1,1):f.b(-1.169+s*.721,1.557+t*.284,F+.371,.043,.053,.712,'cuSilver','Table')
    instance('Hub • study chair',f.p(-1.558,.929,F),f.a+pi)
    area('Screen bounce',f.p(0,2.772,F+3.426),97,2.179,1.121,target=f.p(0,.111,F+2.15),color=(.816,.901,1))
def az(r,a,z):return CX-r*cos(a),CY+r*sin(a),z
def arc(r,R,a,b,z,Z,m='cuCarpet'):
    p=[az(d,t,0)[:2]for d,t in ((r,a),(R,a),(R,b),(r,b))]
    prism('Fan tread',p,z,Z,m)
def longwall(a,b,z,Z,m='cuDenim'):
    f,w=line(a,b)
    f.b(0,0,(z+Z)/2,w+.059,.159,Z-z,m,'Theatre wall')
    f.b(0,0,z+.071,w+.011,.196,.147,'cuInk','Skirting')
    return f,w
def fan():
    group(D+'13 • B304 Lecture Theatre 1')
    top=2.053
    corners=[(-18.517,-122.216),(-18.427,-116.531),(-31.159,-103.481),(-34.778,-105.201),(-34.861,-133.758),(-31.391,-134.004)]
    prism('Acoustic canopy',corners,top,top+.191,'cuSnow')
    prism('Carpet',corners,F-.021,F+.005,'cuCarpet')
    f=Face(-18.581,-119.333,-H)
    stage(f)
    for i,(a,b) in enumerate(zip(corners,corners[1:]+corners[:1])):
        g,w=line(a,b)
        if i==1:
            o=-w/2+2.534
            panel(g,w,F,top,[(o,1.878,F,F+2.311)],.175,0,'cuDenim')
            q=g.offset(o)
            paneldoor(q,F,1.864,2.293,True,True)
            ucl(q,0,.107,F+2.556,1.987,'Lecture Theatre 1',.344,cap='B304')
            inner=q.offset(0,0,pi)
            plaque(inner,0,.109,F+2.591,.451,.191,'EXIT',.089,'cuJade','cuSnow')
            for x in (-1,1):walllight(q,x*1.179,.106,F+2.067)
        else:longwall(a,b,F,top)
        if i in (1,5,3):
            g=g.offset(0,0,pi)
            n=round(w/1.717)
            for j in range(n):
                u=(j+.5)*w/n-w/2
                if i==1 and u>w/2-4.066:continue
                for h,v in ((F+2.611,1.465),(F+3.848,.821)):
                    g.b(u,.103,h,w/n-.046,.084,v,'cuForest' if j%3 else 'cuDenim','Acoustic panel')
                g.b(u,.141,F+3.444,w/n-.003,.099,.045,'cuMist','Picture rail')
                if j%2:walllight(g,u,.144,F+3.153)
    aisle=.224
    start=17.249;pitch=.876
    total=0
    for j in range(10):
        r=start+j*pitch;z=F+.014+j*.173
        amin=asin(.70710678)-asin(8.72/(r*sqrt(2)))
        e=min(.534,amin)
        # Large, gently raked curved rows. Leave a 1.10–1.29 m radial path
        # on each side of the central bank, and a booth at the back.
        for i in range(54):
            a=e*(i/27-1);b=a+e/27
            arc(r-.455,r+.421,a,b,F-.021,z)
            if abs(abs(a)-aisle)<.039:arc(r-.455,r-.391,a,b,z,z+.005,'cuMist')
        gap=.637/r;span=aisle-gap
        groups=[(-e+.015,-aisle-gap),(aisle+gap,e-.015)]
        if j>=7:
            if span-.119>.032:groups.extend([(-span,-.111),(.111,span)])
        else:groups.append((-span,span))
        for left,right in groups:
            n=floor((right-left)*r/.531)
            if not n:continue
            for i in range(n):
                a=(left+right)*.5+(i-(n-1)*.5)*.533/r
                k=1 if i in (0,n-1)or j%4==1 and i in (1,n-2) else 0
                put('Cruciform • tip-up '+str(k),*az(r,a,z),H-a)
                total+=1
        if j in (0,3,6,9):
            for i in range(15):
                a=(i-7)*e/7
                put('Cruciform • can',*az(r,a,top))
    # Glazed projection booth with rear glazing and operator window.
    block('Booth',-34.843,-31.261,-121.202,-117.393,F,top,'cuDenim')
    g=Face(-31.247,-119.302,H)
    grid(g,3.32,1.116,F+3.027,.093,3,1,'cuSilver','windowSmoke',.052,.028)
    g.b(0,.142,F+2.446,3.684,.258,.071,'cuMist','Shelf')
    for u in (-1.697,1.697):g.b(u,.107,F+3.124,.141,.206,2.101,'cuQuarry','Jamb')
    for k in range(4):
        r=13.043+k*3.601
        for j in range(-1,2):
            x,y,z=az(r,j*.276,top)
            if k==0 and j!=0:continue
            area('B304', (x,y,z-.143),213 if k<2 else 177,4.162,4.121,color=(.94,.947,1))
    for x in (-20.262,-23.079,-25.886,-28.703,-31.52):
        w=4.922+(-19.26-x)*1.721
        box('Raft',(x,CY,top-.052),(.781,w,.112),'cuMist')
        for j in range(-3,4):put('Cruciform • can',x,CY+j*w/7,top-.126)
        for j in (-1,1):box('Edge groove',(x+j*.397,CY,top-.039),(.061,w+.041,.061),'cuGreige')
    for j in (-1,1):
        put('Cruciform • ceiling box',-23.907,CY+j*1.067,top,-H)
        for u in (1,2,3):put('Cruciform • can',-21.587,CY+j*(u-.5),top)
    eye=az(22.912,.224,F+1.163+1.646)
    CAMERAS[75].update(name='Cruciform • B304 from the bank',eye=eye,target=(-18.818,CY,F+1.828),lens=21)
    for i,n,p,q,l in [
        (874,'B304 • view from the front',(-20.288,-116.373,F+1.617),(-29.601,-119.441,F+1.738),17),
        (875,'B304 • front row',(-23.401,-119.127,F+1.514),(-18.688,CY,F+2.238),18),
        (876,'B304 • towards the aisle',az(16.287,-.289,F+1.636),az(23.446,.131,F+1.531),20),
        (877,'B304 • tiered seating',az(24.576,-.224,F+3.101),(-19.241,CY,F+1.691),23),
        (878,'B304 • projection booth',(-21.925,-119.55,F+1.719),(-30.771,-119.133,F+1.807),17)]:
        camera(i,n,p,q,l)
    entry=[at(x,y,F)for x,y in [(-9.989,-118.636),(-12.222,-117.809),(-17.832,-113.032),(-19.313,-113.855),(-20.933,-115.451),(-22.951,-116.992),(-23.626,-117.494)]]
    route('Cruciform • B304 from the former wards',entry+[az(16.691,.224,F+1.627),az(17.203,.224,F+1.634),az(24.962,.224,F+3.181)])
    route('Cruciform • B304 across the front',entry[-3:]+[at(-23.684,CY,F),at(-23.257,-123.623,F),az(16.28,-.223,F+1.621),az(17.311,-.224,F+1.643),az(24.826,-.224,F+3.138)])


def longroom(f=B):
    group(D+'14 • B404 Lecture Theatre 2')
    top=1.862
    w=7.63;d=25.275
    f.b(0,0,.5*(F+top),w+.132,.154,top-F,'wallIvory','Front')
    f.b(0,d,.5*(F+top),w+.132,.154,top-F,'cuGreige','Back')
    f.b(0,d*.5,top+.087,w,d,.174,'wallIvory','Ceiling')
    f.b(0,d*.5,F-.019,w,d,.063,'cuCarpet','Carpet')
    stage(f,3.653,True)
    for s in (-1,1):
        g=f.offset(s*w/2,d/2,-s*H)
        x0=d*.5-2.747
        if s<0:
            panel(g,d,F,top,[(x0,1.714,F,F+2.216)],.151,0,'wallIvory')
            q=g.offset(x0,0,pi)
            paneldoor(q,F,1.687,2.196,True,True,'oakMid')
            ucl(q,0,.092,F+2.518,1.914,'Lecture Theatre 2',.322,cap='B404')
        else:g.l(0,0,F,top,d,.153,'wallIvory','Theatre flank')
        for j in range(14):
            t1=5.294+j*1.458
            u=-s*(d*.5-t1)
            for k in range(2):
                z=F+1.293+k*1.224+(t1-5.297)*.0617
                g.b(u,.106,z,1.384,.077,1.13,('cuMist','cuDove','cuSilver','cuGlaze','cuTeal','cuDove')[(j*3+k if s<0 else j+k*3)%6],'Acoustic tile',.009)
            if j%4==2:g.b(u,.224,F+3.379,.298,.204,.503,'cuInk','Speaker')
        for z in (top-.363,top-.227):g.b(0,.108,z,d,.116,.057,'cuSilver','Cornice')
    start=5.013;pitch=.866
    for j in range(20):
        t=start+pitch*j
        h=F+.021+.092*j
        f.l(0,t,F-.019,h,w-.113,pitch+.0003,'cuCarpet','Raked floor')
        f.b(0,t-.398,h,.993,.063,.008,'cuSilver','Tread marker')
        for s in (-1,1):
            for i in range(6):
                u=s*(.793+i*.532)
                snap(f.offset(u,t,pi),'Cruciform • tip-up '+str(int(i in (0,5) or j%4==0 and i==1)),0,0,h)
        if j%3==1:
            f.b(0,t,top-.053,w,.328,.117,'cuMist','Louvre')
            f.b(0,t,top-.117,w-.248,.144,.018,'opalGlow','Strip')
            for a in range(-8,9):f.b(.387*a,t,top-.13,.019,.238,.061,'cuSilver','Division')
    f.l(0,(start+pitch*19.5+d)/2,F,1.812+F,w-.098,d-start-pitch*19.5,'cuCarpet','Landing')
    for j in range(7):
        t=1.717+j*3.44
        area('B404',f.p(0,t,top-.193),196 if j<4 else 161,4.912,3.479,color=(.923,.948,1))
        for s in (-1,1):snap(f,'Cruciform • can',s*2.516,t,top)
    for u,t in ((-1.349,4.425),(1.343,4.425),(0,13.033)):
        snap(f.offset(u,t,pi),'Cruciform • ceiling box',0,0,top)
    g=f.offset(0,d,pi)
    grid(g,3.034,.686,F+3.435,.116,3,1,'cuSilver','windowSmoke',.053,.038)
    for s in (-1,1):
        g.b(s*2.817,.148,F+2.901,1.03,.105,2.034,'oakMid','Rear door')
        ucl(g,s*2.817,.239,F+3.294,.473,'Exit',.219)
    pts=[at(-9.989,-118.636,F),at(-10.26,-120.812,F)]
    pts+=[fxy(f,u,t,z)for u,t,z in ((-5.47,2.746,F),(-3.814,2.749,F),(-2.293,2.753,F),(-.522,3.323,F),(-.012,4.469,F),(0,5.016,F+.019),(0,21.458,F+1.764),(0,23.584,F+1.813))]
    route('Cruciform • B404 centre aisle',pts)
    for i,s,u,t,h,x,y,z,l in [
        (879,'B404 • at the doors',-3.246,2.862,1.668,.616,8.872,1.197,20),
        (880,'B404 • central rake',.069,20.316,3.186,.089,1.036,1.93,27),
        (881,'B404 • lectern',.03,4.281,1.556,0,0,2.066,19),
        (882,'B404 • acoustic panels',2.648,23.149,3.467,-.576,14.861,2.038,23)]:
        camera(i,s,f.p(u,t,F+h),f.p(x,y,F+z),l)
        
def linkwall(a,b,m='wallIvory',z=F,Z=C):
    g,w=longwall(a,b,z,Z,m)
    for t in (-.108,.108):g.b(0,t,F+1.009,w,.062,.041,'oakLight','Dado')
    return g
def links():
    group(D+'15 • The lower gallery')
    # Infill in the wedge between the tall lecture hall and lower corridor,
    # over the entry vestibule. A shallow border around the diagonal door.
    prism('Infill', [(-17.763,-109.723),(-17.677,-116.446),(-21.735,-112.955),(-24.161,-110.293)],C+.101,C+.276,'wallIvory')
    # Folded central corridor corresponding to the long clear strip of
    # 494 CRU 013, with a cross vestibule approached through one opening.
    for x,y,X,Y in [(-8.882,-117.215,-2.475,-117.215),(-2.475,-117.215,-2.475,-114.157),(-2.475,-114.157,-2.474,-112.316),(1.102,-112.386,1.102,-117.221),(1.102,-117.221,12.262,-117.221),(-8.731,-120.428,13.111,-120.428),(-2.475,-112.312,-4.48,-110.241),(1.101,-112.378,3.288,-110.285),(-13.103,-119.591,-18.178,-116.266),(-8.731,-120.428,-8.063,-122.73),(-9.138,-117.223,-16.893,-110.597),(-16.893,-110.597,-20.49,-113.079),(-13.103,-119.589,-16.856,-123.536)]:
        linkwall((x,y),(X,Y))
    # Close the north end of the routing junction, keeping 1.95 m for the
    # B304 portal. The B404 door lies on the south-east flank.
    linkwall((-8.063,-122.73),B.p(-3.806,.067,0)[:2])
    linkwall((-16.856,-123.536),B.p(-3.803,5.319,0)[:2])
    f=Face(-.694,-120.301,pi)
    paneltext(f,0,.031,F+1.651,1.484,.465,['<  Quiet study','Lecture Theatre 1     B304  >','Lecture Theatre 2     B404  >'])
    for i in range(3):
        x=-.629-i*3.618
        box('False ceiling',(x,-118.87,C-.063),(3.641,3.063,.113),'cuMist')
        box('Grid',(x,-118.87,C-.141),(.332,2.749,.028),'opalGlow')
        for k in range(9):box('Baffle',(x,-118.87+.282*(k-4),C-.162),(.364,.023,.047),'cuSilver')
    for j in range(3):
        f=Face(-2.388,-113.171-j*1.295,H)
        matte(f,0,.043,F+1.634,.609,.819,.032)
        f.b(0,.063,F+1.638,.537,.011,.738,'cuSnow','Mount')
        f.b(0,.072,F+1.673,.476,.013,.547,('cuDenim','cuJade','cuBole')[j],'Print')
        for i in range(7):
            a=i*pi/7
            f.rod((cos(a)*.168,.093,F+1.676+sin(a)*.214),(-cos(a)*.168,.093,F+1.676-sin(a)*.214),.004,'cuGold')
        tone(f,['University College','The medical school','Gower Street'][j],0,.081,F+1.353,.039,'cuQuarry')
    for i in range(5):
        x=-7.003+i*3.979
        f=Face(x,-120.299,pi)
        radiator(f,0,1.845,F)
        matte(f,0,.036,F+1.647,1.245,.719,.031) if i!=2 else None
    f=Face(-13.101,-119.625,H)
    paneltext(f,0,.073,F+1.591,1.367,.465,['B304   Lecture Theatre 1  >','<  B404   Lecture Theatre 2'])
    for x,y in ((-.838,-113.618),(-.631,-116.522),(-1.081,-118.826),(-5.737,-118.826),(-9.798,-118.873),(-11.158,-122.061),(-13.665,-115.988),(-16.461,-113.755),(-12.769,-123.748)):
        spot(Face(x,y),0,0,C-.182,3.414,3.042,114,.136)
    p=[(1.281,-102.382),(.367,-106.987),(-.906,-108.624),(-.891,-111.314),(-.815,-117.462),(-1.194,-118.643),(-3.766,-118.685),(-9.989,-118.636)]
    route('Cruciform • from the Hub to the theatres',[at(x,y,F)for x,y in p])
    for i,title,p,q in [
        (883,'Cruciform • the lower gallery',(-.761,-111.962),(-.721,-118.989)),
        (884,'Cruciform • theatre approach',(-11.816,-117.532),(-17.433,-113.441)),
        (885,'Cruciform • LT2 foyer',(-15.702,-123.413),(-13.982,-125.138))]:
        camera(i,title,at(*p,F),(*q,F+1.501),21)
def build():
    assets();fan();longroom();links()
