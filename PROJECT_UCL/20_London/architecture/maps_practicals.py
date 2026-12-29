"""Teaching floors in Physics. The subject matter and selection of laboratory
objects follow the public 2023-24 annual review. Fittings are illustrative.
"""
from maps_physics import *

def apparatus():
    with g.prototype('Physics | CM4 lock-in'):
        f=O
        f.b('Case',0,0,.132,.457,.332,.231,INK,.006)
        f.b('Anodised panel',0,-.176,.128,.466,.042,.236,'mpRail',.004)
        f.b('Read-out',-.132,-.204,.162,.108,.016,.057,'mpNight')
        f.txt('0.347',-.132,-.214,.168,.032,'mpWave')
        f.txt('CM4    /    LOCK-IN',-.106,-.203,.224,.019,'mpWhite')
        for i in range(3):
            for j in range(2):
                x=.041+.069*i;z=.083+.098*j
                r=.032 if j else .024
                f.rod('Bezel',(x,-.192,z),(x,-.216,z),r+.004,INK,14)
                f.rod('Knob',(x,-.212,z),(x,-.236,z),r-.002,'mpHazel'if not j else'brushedMetal',12)
                f.rod('Index',(x,-.241,z),(x-.011,-.241,z+.017),.002,'mpWhite',4)
        for k in range(4):
            x=-.181+.037*k
            f.rod('Socket',(x,-.194,.078),(x,-.222,.078),.014,'mpBell'if k%2 else'glass',9)
            f.rod('Tip',(x,-.216,.078),(x,-.225,.078),.007,INK,8)
        for i in(-1,1):
            for j in(-1,1):f.col('Foot',i*.163,j*.128,.017,.024,.032,INK,7)
        for i in range(15):
            f.b('Vent',(i-7)*.024,.051,.251,.01,.099,.011,'nIron')
        f.b('Equipment label',.13,-.123,.253,.127,.058,.012,'mpCorn',.003)
    with g.prototype('Physics | E5 thermometer'):
        q=O
        q.b('Feet',0,0,.015,.381,.272,.026,'mpRail')
        q.b('Experimental board',0,0,.031,.372,.262,.022,'mpBottle')
        for k in range(8):
            for j in range(2):
                x=-.143+.031*k;y=(.067 if j else -.088)
                q.b('Circuit trace',x,y,.044,.003,.071,.003,'mpHoney')
                if k%3:
                    q.rod('Lead',(x,y-.029,.045),(x,y+.033,.045),.002,METAL,4)
                    q.rod('Component',(x,y-.011,.048),(x,y+.019,.048),.006,'mpCeramic',6)
                    q.rod('Mark',(x,y-.001,.049),(x,y+.004,.049),.007,'mpBell',6)
        q.b('Component',-.047,.0,.061,.184,.053,.036,INK)
        for i in range(12):
            for s in(-1,1):q.b('Pin',-.121+i*.014,s*.033,.059,.006,.022,.011,METAL)
        q.b('Display',.119,.023,.092,.102,.041,.108,INK)
        q.b('LCD',.119,.002,.112,.089,.006,.035,'mpBottle')
        q.txt('20.8',.119,-.004,.114,.026,'mpWave')
        for s in(-1,1):
            for t in(-1,1):
                q.col('Post',.176*s,.121*t,.045,.006,.062,'brass',7)
        for j in range(3):
            x=.094+.028*j
            q.col('Pad',x,-.069,.049,.011,.013,INK,8)
            q.col('Key',x,-.069,.062,.007,.012,'mpBell',8)
    with g.prototype('Physics | resistance box'):
        q=O
        q.b('Instrument',0,0,.072,.512,.278,.144,'mpHazel',.005)
        q.b('Bakelite',0,0,.151,.503,.269,.021,'mpCharcoal',.003)
        for i in range(4):
            x=(i-1.5)*.118
            q.col('Wiper',x,.037,.181,.039,.049,'mpRail',10)
            q.b('Pointer',x,.037,.213,.073,.024,.024,'mpBlack',.002,r=.499+i*.727)
            for j in range(10):
                a=(j/9)*1.58*pi-1.114
                q.col('Scale',x+.046*cos(a),.037+.046*sin(a),.164,.003,.009,'mpIvory',4)
            q.col('Terminal',x,-.078,.181,.014,.053,'mpBell' if i%2 else 'mpOxford',9)
            q.col('Screw',x,-.078,.211,.009,.014,'brass',7)
    with g.prototype('Physics | optical table'):
        q=O
        q.b('Breadboard',0,0,.048,1.816,.576,.094,'mpRail',.004)
        for i in range(27):
            for j in range(8):q.col('Locating hole',(i-13)*.066,(j-3.5)*.066,.096,.009,.002,INK,6)
        for i in range(5):
            x=(i-2)*.332;y=.041 if i%2 else -.023
            q.b('Mount',x,y,.119,.178,.213,.042,INK,.006)
            q.col('Post',x,y,.236,.019,.242,METAL)
            q.col('Collar',x,y,.236,.038,.069,INK,9)
            if i==0:
                q.b('Cabinet',x,y,.411,.236,.172,.176,'mpCeramic',.009)
                q.rod('End cap',(x+.116,y,.413),(x+.167,y,.413),.051,INK,14)
            elif i==4:
                q.b('Frame',x,y,.397,.046,.372,.334,INK)
                q.b('Surface',x-.028,y,.397,.016,.347,.314,'mpWhite')
                for j in range(14):
                    q.b('Fringe',x-.041,y+.017*(j-6.5),.4,.011,.005,.194,'mpBell')
            else:
                for j in range(22):
                    a=j*tau/22;b=(j+1)*tau/22;r=.112
                    q.rod('Holder',(x,y+r*cos(a),.414+r*sin(a)),(x,y+r*cos(b),.414+r*sin(b)),.016,INK,6)
                q.rod('Lens',(x-.009,y,.414),(x+.009,y,.414),.101,'clearPane',22)
            q.b('Lock',x+.068,y+.103,.153,.033,.047,.086,'brass')
        q.b('Experiment card',.636,-.227,.136,.276,.021,.077,'mpOxford')
        q.txt('INTERFERENCE',.636,-.243,.139,.026,'mpWhite')
    with g.prototype('Physics | feedback study'):
        # Articulated hand maquette, display model only.
        f=O
        f.b('Platform',0,0,.048,.321,.287,.096,INK,.006)
        f.col('Wrist',0,0,.154,.061,.155,'mpIvory',9,.074)
        f.ball('Palm',0,0,.305,(.138,.058,.135),'mpIvory',10,7)
        for i in range(4):
            x=(i-1.5)*.061
            q=(x,0.,.392)
            for j in range(3):
                h=.064-.009*j+(1.5-abs(i-1.5))*.006
                u=(x+(i-1.5)*.009*(j+1),-.011*(j+1)**1.18,q[2]+h)
                f.rod('Phalanx',q,u,.024,'mpIvory',7,.021)
                f.rod('Joint',(q[0]-.024,q[1],q[2]),(q[0]+.024,q[1],q[2]),.014,'mpRail',7)
                q=u
        f.rod('Thumb',(-.069,-.017,.261),(-.174,-.044,.328),.036,'mpIvory',8,.027)
        f.rod('Thumb',(-.174,-.044,.328),(-.191,-.079,.383),.029,'mpIvory',8,.024)
        f.txt('FEEDBACK',0,-.149,.052,.037,'mpIvory')
    with g.prototype('Physics | discharge series'):
        f=O
        f.b('Case',0,0,.042,.776,.317,.084,INK,.005)
        for k in(-1,1):f.b('Rod',k*.32,0,.447,.041,.051,.799,METAL)
        f.b('Canopy',.0,.0,.831,.707,.136,.081,INK)
        for i,m in enumerate(('mpWave','mpGlow','mpDisplay','mpBell','mpCorn')):
            x=(i-2)*.108
            for j in(.121,.759):f.col('Base',x,0,j,.036,.114,'mpCeramic',9)
            f.col('Discharge',x,0,.443,.016,.537,m,9)
            f.col('Tube',x,0,.439,.026,.541,'clearPane',9)
def benches(n):
    f=floor(n);c=n==2
    g.group(AREA[n]+' / 02 Practical benches')
    for i,x in enumerate((11.31,15.132,19.026,22.981)):
        q=f.at(x,3.843,T)
        q.b('Bench',0,0,.852,4.257,1.417,.093,'mpHoney'if c else'mpFelt',.006)
        q.b('Rim',0,0,.791,4.226,1.402,.047,'mpHazel')
        for s in(-1,1):
            q.b('Pair of cupboards',1.831*s,0,.448,.496,1.256,.778,'mpSlate')
            for t in(-1,1):
                for j in range(4):
                    u=1.832*s;v=.631*t;z=.178+.176*j
                    q.b('Drawer',u,v,z,.468,.041,.163,'mpIvory')
                    q.b('Pull',u,v+t*.044,z+.039,.19,.047,.026,INK)
                    q.b('Index',u,v+t*.026,z-.032,.114,.017,.041,'mpSlate')
            for j in range(3):
                q.ins('Physics • lab stool',(j-1)*1.189,s*1.008)
        q.b('Under-tray',0,0,.697,3.336,.16,.189,'mpHague')
        q.b('Service rail',0,0,2.534,4.193,.263,.192,'mpRail')
        for s in(-1,1):
            q.b('Drop',1.867*s,0,2.946,.082,.183,.765,METAL)
            for j in range(6):
                p=q.at((j-2.5)*.621,-.14*s,0 if s>0 else pi)
                switch(p,0,2.513)
                p.b('Number',.172,-.024,2.534,.124,.027,.069,'mpOxford')
                p.txt(str(i+1)+'.'+str(j+1),.172,-.043,2.534,.044)
        cove(q,0,0,2.429,3.947,.086)
        base=q.at(z=.9)
        base.ins('Tutorial • stack of books',1.776,-.454,0,.074)
        base.ins('Physics • oscilloscope',1.287,.122,0,pi)
        if c:
            base.ins('Physics | CM4 lock-in',-.313,.094)
            base.ins('Physics | resistance box',.497,-.242,0,.126)
            base.ins('Physics | E5 thermometer',-.399,-.424,0,.026)
            base.ins('Physics | E5 thermometer',.044,.419,0,pi)
            base.ins('Tutorial • desktop PC',-1.267,-.038)
            for j in range(3):
                x=-.391+j*.037
                base.path('Lead',[(x,-.108,.079),(x,-.13,.101),(x+.025,-.196,.156),(x+.082,-.31,.111),(x+.052,-.47,.054)],.007,('mpBell',INK,GOLD)[j],5)
            base.b('Service label',.0,.686,-.047,1.138,.043,.081,NAVY)
            base.at(.0,.717,pi).txt('CM4     /     BAND GAP',0,-.006,-.043,.044,WHITE)
        else:
            base.ins('Physics | optical table',-.62,.011)
            base.ins('Physics | feedback study',.775,-.264,-.0,.213)
            base.ins('Physics | resistance box',1.444,-.324)
            base.ins('Physics | CM4 lock-in',-1.784,.144,0,pi)
        for j in range(2):
            p=base.at(1.856,-.076+j*.367,.151+j*.046)
            p.b('Laboratory book',0,0,.019,.226,.298,.037,'mpParchment',.003)
            p.b('Margins',-.082,0,.039,.002,.298,.002,'mpBell')
            p.b('Pencil',.069,.023,.048,.009,.141,.008,'mpHazel',r=.214)
            for k in range(12):p.b('Notes',-.009,.109-.015*k,.039,.111-.007*(k%5),.002,.002,'mpSlate')
    d=f.at(26.643,4.332,-T)
    d.b('Graphic',0,0,1.961,4.771,.078,2.364,'mpHague')
    d.txt('Teaching Lab '+str(n),-.993,-.05,2.673,.251)
    d.txt('Electronics and materials'if n==2 else'Optics and project work',-.687,-.05,2.252,.158,'mpDisplay')
    for j in range(23):
        u=2.14-j*.159
        h=.427*(cos(j*.42)**2 if c else abs(sin(j*1.697)))
        d.b('Harmonic',u,-.067,1.397+h/2,.033,.043,h+.014,'mpWave'if j%2 else'mpGold')
    a=f.at(7.513,3.963,T)
    notice(a,'PHYSICS  |  EXPERIMENTAL METHODS',4.312,41+n,'mpSlate')
    a.b('Display cabinet',0,-.263,.471,4.463,.526,.915,'mpCeramic',.006)
    a.b('Surface',0,-.261,.974,4.567,.607,.091,INK,.008)
    if c:a.ins('Physics | discharge series',0,-.288,1.028)
    else:
        for j in range(2):a.ins('Physics | feedback study',(j-.5)*.614,-.263,1.027,j*.256)
    for i in range(8):
        q=f.at(13.427+.994*i,7.487)
        if 15.31<13.427+.994*i<17.527:continue
        q.b('Cupboard',0,-.237,1.061,.998,.438,2.079,'mpIvory')
        for h in range(4):
            q.b('Shelf',0,-.263,.274+.49*h,.962,.466,.061,'mpBeech')
            for j in range(4):
                q.b('Box',(j-1.5)*.208,-.321,.399+.49*h,.193,.227,.197,'mpSlate'if (j+h+i)%3 else 'mpHague')
                q.b('ID',(j-1.5)*.208,-.431,.387+.49*h,.127,.026,.064,'mpIvory')
    title='Physics | '+('C teaching lab and electronics' if c else 'B teaching lab and project work')
    f.walk(title,[(7.467,9.083,.0),(8.633,8.939,.0),(9.228,8.694,0),(9.367,8.334,0),(9.37,7.59,.0),(9.33,6.327,.0),(9.342,2.193,.0),(9.694,1.414,0),(10.177,1.141,0),(12.748,1.091,0),(13.061,1.318,0),(13.214,1.761,0),(13.247,3.549,0)])
    f.walk(title+' | from the west aisle',[(23.83,9.123,0),(23.819,7.698,0),(23.887,6.988,0),(24.62,6.435,0),(25.079,5.734,0),(25.109,3.486,0)])
def views():
    c=floor(2);b=floor(3)
    cam(c,1420,'Physics | Lab 2 electronics',(9.341,6.176,1.633),(18.616,3.592,1.452),18.691,.017,-.29)
    cam(c,1421,'Physics | CM4 lock-in and E5 board',(16.396,3.359,1.435),(15.302,3.521,1.022),27.711,-.014,-.363)
    cam(c,1422,'Physics | discharge tubes',(9.366,3.564,1.534),(7.789,3.921,1.474),23.688,.023,-.559)
    cam(b,1423,'Physics | year three project benches',(24.997,5.937,1.615),(16.715,3.853,1.534),18.478,.014,-.276)
    cam(b,1424,'Physics | interferometry',(20.673,2.562,1.443),(18.954,3.392,1.173),23.451,-.044,-.311)
    cam(b,1425,'Physics | articulated feedback model',(24.341,4.613,1.396),(23.254,4.583,1.187),23.671,.008,-.29)
    cam(c,1426,'Physics | between C and B',(5.934,8.753,1.677),(3.792,3.37,2.31),17.119,.063,-.327)
    cam(b,1427,'Physics | upper gallery',(7.149,9.326,1.641),(18.416,9.149,1.449),19.614,.062,-.319)
def build():
    apparatus();benches(2);benches(3);views()
