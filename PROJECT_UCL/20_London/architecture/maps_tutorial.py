"""The 2019 fourth-floor programme and the sixth-floor departmental rooms."""
from maps_math import *
from maps_graphics import panel,stroke
from maps_life import roundtable,worktop,photocopier,blinds
def strip_grid(f,x,X,k,i=0):
    for j in range(k):
        u=x+(j+.5)*(X-x)/k
        for y in(1.947,4.629,7.416):
            q=f.at(u,y)
            q.b('Housing',0,0,3.145,.339,1.877,.073,'mpIvory')
            q.b('Linear diffuser',0,0,3.104,.269,1.814,.026,'mpGlow')
            for side in(-1,1):
                q.col('Rod',0,side*.781,3.204,.008,.141,METAL,6)
            if i and y==4.629:continue
            f.light('Maths | study',u,y,2.929,60.2 if not i else 72.,(X-x)/k*.796,2.449,c=(1.,.931,.844))
        f.light('Maths | court light',u,.596,1.948,69.,(X-x)/k*.821,1.881,(u,5.477,.398),(.758,.876,1.))
def openings():
    g.group(D+'13 2019 fourth floor / 01 Corridor')
    f=floor(4)
    for x in(-5.895,2.943):
        f.slab('Cross wall',x-.088,x+.088,.294,9.277,-.011,3.255,'mpIvory')
        for s in(-1,1):f.at(x+s*.101,4.737,-s*T).dado(-4.39,4.39,0,'mpFelt')
    for j,x in enumerate(F4):
        q=f.at(x,9.306,pi)
        hall_door(q,1.452,('Research students','Tutorial room','Staff and PhD')[j],('PhD','A V','Social')[j],'mpBeech',False,True,True)
        signs(q.at(0,-.079),('Research desks','Tutorials','Common room')[j],0,1.581,2.541,'mpSlate',.127)
    for x,X in((-13.601,-12.689),(-10.961,-4.997),(-3.292,4.968),(6.701,13.444)):
        f.dado(x,X,9.389,'mpFelt')
    panel(f.at(-8.318,9.399,pi),4,2.631)
    panel(f.at(8.761,9.396,pi),2,2.417)
    photocopier(f.at(12.647,9.429,pi))
    f.ins('Maths | pot plant',11.695,9.683)
    f.ins('Maths | pot plant',-13.147,10.964)
    for z in(2.419,2.507):f.b('Wall rail',11.351,9.451,z,2.723,.071,.017,METAL)
    for j in range(7):
        f.b('Eyelet',10.011+.443*j,9.489,2.442,.035,.088,.094,METAL)
    for left in(-4.721,-1.573,1.573,4.721,7.868,-7.868):radiator(f.at(left,.347,pi),0,1.366,.463)
    f.walk('Mathematics | fourth floor gallery',[(4.245,13.814,0),(4.308,11.401,0),(4.876,10.654,0),(5.448,10.372,0),(8.764,10.377,0),(11.488,10.451,0)])
def research():
    g.group(D+'14 Fourth floor / 02 Doctoral reading desks')
    f=floor(4)
    for i,x in enumerate((-10.768,-7.506)):
        q=f.at(x,4.377,T)
        desk(q,0,0,6.343,1.467,.739,'mpBeech','mpFelt')
        q.b('Divider',0,0,1.018,6.315,.066,.551,'mpDuck'if not i else 'mpSlate',.011)
        q.b('Rail',0,0,1.306,6.341,.074,.029,'mpRail')
        q.b('Wiring',0,0,.649,6.269,.161,.139,'nIron')
        for a in (-1,1):
            for j in range(5):
                u=(j-2)*1.26;v=-.282*a
                k=j+5*i+10*(a>0)
                p=q.at(u,v,0 if a>0 else pi,.745)
                p.ins('Tutorial • desktop PC',.074,.017,r=.056*sin(j),s=.939)
                taskchair(q,u+.096*cos(1.6*k),-.989*a,(pi if a>0 else 0)+.196*cos(k+.451),'tInk' if k%4 else 'tCivic',.87)
                p.b('Station',-.433,.204,.453,.236,.016,.089,'mpIvory')
                p.txt(str(k+1).zfill(2),-.431,.189,.453,.059,'mpOxford')
                if k%2==0:p.ins('Maths | marked notebook',-.426,-.214,.0,r=.176)
                if k%3!=1:p.ins('Maths | mug',.464,.064,.003,r=.413)
                if k%4==3:p.ins('Maths | pencil cup',-.493,.021,.001)
                if k%5==2:p.ins('Tutorial • stack of books',-.468,-.004,r=.249,s=.859)
                if k%3==0:p.ins('Maths | water bottle',.472,-.218,.001)
                for s in(-1,1):
                    if s<0 and j>0:continue
                    p.b('Compartment',.631*s,-.06,.159,.032,.632,.328,'mpFelt')
                p.b('Pedestal',.462,.0,-.432,.296,.426,.613,'mpIvory')
                for l in range(3):
                    p.b('Drawer',.462,-.226,-.239-.184*l,.29,.024,.177,'mpWhite')
                    p.b('Pull',.462,-.253,-.217-.184*l,.117,.028,.015,METAL)
            for j in(-1,0,1):q.b('Post',j*1.846,a*.637,.391,.043,.044,.682,METAL)
    shelf=f.at(-13.343,4.243,T)
    bookcase(shelf,0,0,4,4,'mpHoney')
    signs(shelf,'Research notes',0,2.011,1.996,'mpHague',.127)
    panel(f.at(-13.44,7.576,T),6,2.089)
    panel(f.at(-6.021,4.466,-T),1,2.227)
    f.ins('Maths | pot plant',-12.252,.123,.009,r=.132,s=1.114)
    f.ins('Maths | backpack',-10.152,7.678,.012,r=.171)
    f.ins('Maths | backpack',-7.401,1.031,.014,r=2.775)
    notice(f.at(-8.306,9.172),'DOCTORAL STUDENTS',2.613,441,'mpSlate')
    strip_grid(f,-13.471,-6.109,3)
    cam(f,1443,'Mathematics | doctoral desks',(-12.451,8.143,1.649),(-8.811,3.139,1.362),17.361,.027,-.281)
    cam(f,1444,'Mathematics | research library alcove',(-12.377,2.461,1.466),(-13.466,4.479,1.147),19.674,.01,-.234)
    cam(f,1445,'Mathematics | doctoral workstation',(-9.013,4.898,1.399),(-7.608,4.384,.984),21.799,.016,-.309)
    cam(f,1446,'Mathematics | from the bay',(-12.319,.648,1.604),(-8.024,6.131,1.447),18.117,.046,-.317)
    f.walk('Mathematics | twenty PhD desks',[(3.132,10.659,0),(1.296,10.51,0),(-6.643,10.31,0),(-10.963,10.288,0),(-11.546,10.148,0),(-11.822,9.733,0),(-11.839,8.733,0),(-12.278,8.188,0),(-12.607,7.441,0),(-12.641,2.027,0),(-12.42,1.183,0),(-12.229,.58,0)])
def tutorial():
    g.group(D+'15 Fourth floor / 03 AV room')
    f=floor(4)
    q=f.at(2.843,4.644,T)
    q.b('Acoustic wall',0,-.021,1.582,7.515,.061,3.181,'mpSlate')
    for i in range(44):
        x=.168*(i-21.5)
        q.b('Oak batten',x,.051,1.582,.082,.124,3.182,'mpHoney')
    t=q.at(y=.213,a=pi)
    t.b('AV unit',0,0,1.731,3.359,.201,1.965,INK,.014)
    t.b('Glass',0,-.104,1.728,3.257,.013,1.841,'mpNight')
    t.b('Header',0,-.116,2.461,3.243,.013,.314,'mpHague')
    t.txt('Mathematics',-.973,-.128,2.488,.154,'mpIvory')
    t.txt('UCL',1.347,-.129,2.46,.209,'mpWhite')
    t.txt('Saddle surfaces',-.839,-.153,2.017,.159,'mpIce')
    t.txt('z = x² - y²',-.972,-.143,1.631,.168,'mpWave')
    t.txt('GAUSSIAN CURVATURE',-.925,-.157,1.037,.079,'mpDisplay')
    # Orthographic projection of the saddle, drawn as two families of curves.
    for s in(0,1):
        for j in range(17):
            points=[]
            for k in range(37):
                x,y=k/18-1,j/8-1
                if s:x,y=y,x
                points.append((.793+.351*(x-y),1.615+.341*(x*x-y*y)+.163*(x+y)))
            stroke(t,points,-.135-s*.004,.008,'mpWave' if s else 'mpIce')
    for s in(-1,1):
        t.b('Speaker',s*2.174,-.141,1.976,.218,.141,.744,INK,.014)
        t.b('Mesh',s*2.174,-.22,1.977,.211,.036,.711,'mpFelt')
        for i in(-1,1):
            t.rod('Cone',(s*2.174,-.237,1.973+.183*i),(s*2.174,-.247,1.973+.183*i),.073,'mpBlack',14)
    t.b('Bar',0,-.119,.637,.977,.143,.096,INK)
    t.rod('Conference camera',(0,-.183,.633),(0,-.207,.633),.041,'glass',13)
    for i in range(2):
        a=q.at(0,3.011+i*2.336)
        desk(a,0,0,2.361,2.328,.749,'mpIvory',INK)
        a.b('Data gutter',0,0,.748,.227,2.211,.021,'mpRail')
        for j in(-1,0,1):
            b=a.at(0,.762*j,z=.759)
            for s in(-1,1):
                taskchair(a,1.419*s,.762*j,-s*T+.071*sin(i+j),'tAqua' if not i else 'tInk',.953)
                if j or s<0:b.ins('Maths | marked notebook',s*.839,.0,r=-s*T+.12)
                if (j+s+i)%2:b.ins('Maths | mug',s*.513,.229,r=.31)
                if j==0 and s<0:b.ins('Maths | pencil cup',s*.392,-.248)
            b.b('Socket plate',0,0,.006,.166,.307,.018,INK)
            for s in(-1,1):b.b('Outlet',0,.087*s,.018,.116,.081,.016,METAL)
    rear=q.at(0,8.611)
    rear.panel(0,-.134,1.699,4.466,1.733,WHITE,INK,.046)
    rear.txt('Curvature at the origin',-.704,-.168,2.191,.174,NAVY)
    rear.txt('K(0,0) = -4',-1.113,-.172,1.673,.203,'mpBell')
    rear.txt('Tangent plane    z = 0',-.958,-.171,1.283,.16,INK)
    for i in range(11):
        stroke(rear,[(.183+.096*k,1.612+.0053*(k-9)**2-.0133*(i-5)**2)for k in range(19)],-.176-i*.001,.009,'mpSlate')
    rear.b('Tray',0,-.218,.868,4.413,.129,.064,METAL)
    clock(rear.at(2.879),2.203)
    f.ins('Maths | pot plant',1.989,1.103,.004)
    f.ins('Maths | backpack',-.982,6.549,.019,r=.54)
    strip_grid(f,-5.644,2.782,3,1)
    q.light('Maths | display',0,1.418,2.738,74,3.133,1.183,(0,3.246,.741),(.721,.819,1.))
    cam(q,1447,'Mathematics | AV tutorial',(2.809,6.975,1.626),(.173,1.559,1.346),18.311,.027,-.3)
    cam(q,1448,'Mathematics | Gaussian curvature',(.269,2.678,1.609),(.11,.347,1.671),21.942,.011,-.354)
    cam(q,1449,'Mathematics | the tutorial table',(-2.671,1.013,1.678),(.388,4.331,1.342),16.497,.027,-.267)
    f.walk('Mathematics | AV tutorial and the saddle surface',[(3.132,10.659,0),(.997,10.369,0),(-3.306,10.341,0),(-3.913,10.084,0),(-4.109,9.711,0),(-4.111,8.358,0),(-3.792,7.801,0),(-2.988,7.557,0),(.07,7.501,0),(1.111,7.218,0),(1.617,6.713,0),(1.654,5.912,0),(1.657,4.947,0)])
def social():
    g.group(D+'16 Fourth floor / 04 Staff and PhD common room')
    f=floor(4)
    q=f.at(9.973,9.174)
    worktop(q,9)
    f.b('Cupboard',13.186,8.723,1.166,.637,.744,2.311,'mpIvory',.016)
    f.b('Edge',13.173,8.341,1.394,.626,.037,.039,METAL)
    f.b('Pull',12.917,8.321,1.376,.019,.076,.591,METAL)
    for i in range(2):
        q=f.at(5.888+i*3.889,3.816,i*.353)
        roundtable(q,.821,5)
    q=f.at(12.303,1.607,.0)
    for i in(-1,1):
        q.ins('Maths | lounge chair',i*.767,.309,.006,r=-i*1.143+.021)
    q.col('Tea table',0,-.237,.451,.391,.057,'mpBeech',21)
    q.col('Column',0,-.237,.211,.094,.431,INK)
    q.ins('Maths | journal',0,-.241,.481)
    q.ins('Maths | pot plant',-.078,-1.561,.011,s=.983)
    f.ins('Maths | pot plant',3.531,1.236)
    f.ins('Maths | lounge chair',3.618,6.381,r=1.443)
    f.ins('Maths | lounge chair',3.582,7.624,r=1.732)
    f.ins('Maths | backpack',3.774,5.677)
    q=f.at(13.412,5.693,-T)
    panel(q,7,2.396)
    f.b('Bar top',10.612,6.871,1.008,3.995,.779,.087,'mpBeech',.011)
    f.b('Divider',10.612,6.874,.508,3.656,.496,.981,'mpHague')
    for k in range(4):
        u=9.464+.791*k
        f.ins('Physics • lab stool',u,6.266,.018,s=1.087)
        f.ins('Maths | mug',u,6.727,1.056,r=.12*k)
    f.ins('Tutorial • stack of books',10.767,7.074,1.058,r=.214)
    for i in range(7):
        u=8.93+i*.559
        f.col('Drop',u,6.84,2.691,.009,1.053,INK,6)
        f.col('Shade',u,6.841,2.146,.151,.237,'mpHoney'if i%2 else'mpFelt',18,.06)
        f.col('Bulb',u,6.841,2.019,.129,.026,'mpGlow',17)
    notice(f.at(3.063,3.351,T),'STAFF AND RESEARCH STUDENTS',3.331,447,'mpHague')
    strip_grid(f,3.156,13.241,4,1)
    f.light('Maths | tea table',10.51,6.719,2.004,87,3.712,.782,c=(1.,.824,.618))
    cam(f,1450,'Mathematics | fourth floor social room',(6.251,8.077,1.615),(9.136,3.977,1.325),17.791,.021,-.318)
    cam(f,1451,'Mathematics | common room by the bay',(10.732,1.159,1.586),(8.792,6.496,1.361),18.671,.029,-.253)
    cam(f,1452,'Mathematics | tea counter',(7.771,5.14,1.629),(10.193,7.279,1.276),19.719,.064,-.298)
    cam(f,1453,'Mathematics | over Gordon Street',(11.894,1.157,1.578),(12.818,-5.395,1.033),21.243,.015,-.831)
    f.walk('Mathematics | staff and PhD common room',[(4.245,13.814,0),(4.301,11.236,0),(4.889,10.648,0),(5.383,10.389,0),(5.774,10.136,0),(5.833,9.641,0),(5.851,8.449,0),(6.347,7.406,0),(7.444,6.521,0),(7.875,5.837,0),(7.899,3.691,0),(7.832,2.433,0),(8.451,1.839,0),(9.486,1.426,0),(10.749,1.302,0)])
def build():
    openings();research();tutorial();social()
