"""Upper stairs and experimental teaching floors in the Richardson range.
P is a rotation of the campus grid, +x towards Wilkins and +y into the building.
"""
from maps_parts import *
from shapely.geometry import Polygon,box
from north_parts import Frame,arch,doorway
ph=physics
L=tuple(ph.G+i*ph.H for i in range(5))
R=ph.H
STOREYS=('E','D','C','B','A')
D='43 Physics / '
AREA=[D+'15 E department',D+'16 D lab',D+'17 C laboratory',D+'18 B practical class',D+'19 A lecture and common room']
def floor(n):return P.at(z=L[n])
def prepare():
    if getattr(ph,'maps_enabled',False):return
    ph.maps_enabled=True
    import maps_court
    maps_court.prepare()
    # The only original solid modified is the block above D. Keep the full
    # perimeter and roof, except for the court run where the sashes now open.
    class Range(Frame):
        def at(self,x=0,y=0,a=0):return Range(*self.xy(x,y),self.a+a)
        def b(self,n,x,y,z,w,d,h,m,b=0,r=0):
            super().b(n,x,y,z,w,d,h,'mpCourt'if m=='brick'else m,b,r)
        def poly(self,n,pts,z,Z,m,b=0):
            if n=='Non-enterable upper storeys':
                p=Polygon(pts).difference(box(3.371,-1.,27.194,10.607))
                if p.geom_type!='Polygon' or p.interiors:raise ValueError(p)
                return super().poly('Upper rear ranges',list(p.exterior.coords)[:-1],z,Z,'mpCourt',b)
            return super().poly(n,pts,z,Z,m,b)
    old=ph.exterior;legacy=ph.light_window
    def light(f,x,z,w=1.994,h=2.348,d=.17,m='bronze',inside=False,pattern=0):
        u,v=P.un(f.x,f.y)
        if abs(v)<.001 and u>3.404 and z>L[2] and d==-.011:
            inside=True;d=.181
            for sign in(-1,1):
                t=x+sign*(3.43+w)/4
                f.b('Revealed brick pier',t,.194,z,(3.43-w)/2,.397,R+.009,'brick')
                f.b('Plaster lining',t,.391,z,(3.43-w)/2,.117,R+.006,'mpWhite')
            for lo,hi in ((z-1.933,z-h*.5),(z+h*.5,z+1.85)):
                f.slab('Brick pier',x-w/2,x+w/2,-.006,.412,lo,hi,'brick')
                f.slab('Lining',x-w/2,x+w/2,.373,.449,lo,hi,'mpWhite')
        legacy(f,x,z,w,h,d,m,inside,pattern)
    def exterior():
        f=ph.P
        ph.P=Range(f.x,f.y,f.a);ph.light_window=light
        try:old()
        finally:ph.P=f;ph.light_window=legacy
    ph.exterior=exterior
    oldstair=ph.internal_stair
    def stair():
        class Shaft(Frame):
            def b(self,n,*a,**kw):
                if n in ('Upper landing rail','Picket','Soffit'):return
                super().b(n,*a,**kw)
        old=ph.P;ph.P=Shaft(old.x,old.y,old.a)
        try:oldstair()
        finally:ph.P=old
    ph.internal_stair=stair
def stairs():
    g.group(D+'14a Four flights / cast and timber')
    for n in (1,2,3):
        f=floor(n)
        f.slab('Landings',3.52,7.248,.48,3.844,R*.5-.224,R*.5,'mpSmoke')
        for i in range(6):
            for j in range(6):f.b('Landing tile',3.52+(i+.5)*.62,.48+(j+.5)*.561,R*.5-.009,.616,.557,.022,'nThreshold' if i%3 else 'mpSmoke')
        for lane,x in enumerate((4.381,6.24)):
            y,Y=(7.52,3.844) if lane==0 else (3.844,7.52)
            d=(Y-y)/11;h=R/22
            for j in range(11):
                z=(j+1)*h+lane*R*.5
                v=y+d*(j+.5)
                f.b('Precast tread',x,v,z-.149,1.674,abs(d)+.012,.299,'mpCharcoal')
                f.b('Cork',x,v,z-.017,1.67,abs(d)-.003,.036,'mpFelt')
                f.b('Aluminium nose',x,v-d*.403,z-.018,1.685,.064,.044,'mpLine',.005)
                for s in (-1,1):
                    for t in (-1,1):f.b('Spindle',x+s*.786,v+t*.084,z+.453,.016,.018,.954,'nIron')
            for s in(-1,1):
                u=x+s*.786
                f.rod('Oak handrail',(u,y,R*lane*.5+.996),(u,Y,R*(lane+1)*.5+.996),.038,'mpHazel',10)
                f.rod('Base',(u,y,R*lane*.5+.163),(u,Y,R*(lane+1)*.5+.163),.022,'nIron')
                for t,b in ((y,R*lane*.5),(Y,R*(lane+1)*.5)):
                    f.b('Post',u,t,b+.478,.076,.077,1.081,'nIron',.006)
                    f.b('Cap',u,t,b+1.027,.089,.089,.031,'mpRail',.004)
            a=f.at(x,y,T)
            a.tilt('String',(0,R*lane*.5-.119),(Y-y,R*(lane+1)*.5-.119),0,1.698,.231,'wallIvory')
            f.b('Landing lip',x,7.623,lane*R-.087,1.767,.232,.174,'nThreshold')
        f.light('Physics | stair',5.423,5.022,R+3.084,156,3.333,2.781)
        f.light('Physics | stair east',5.241,.681,R+1.744,134,1.674,1.792,(5.347,5.267,R+.832),(.769,.898,1.))
        for x,a in ((3.494,T),(7.224,-T)):
            q=f.at(x,2.384,a,R*.5)
            m=('mpSlate','mpHazel','mpHague')[n-1]
            q.b('Stair plaque',0,-.014,1.531,1.665,.056,.741,m,.006)
            q.txt(STOREYS[n]+'    /    '+STOREYS[n+1],0,-.049,1.594,.273,WHITE)
            q.txt('P H Y S I C S    /    U C L',0,-.05,1.339,.072,'mpIvory')
        cove(f,5.371,2.94,R+1.077,1.669,.12)
    f=floor(4)
    f.b('Upper landing rail',4.433,7.614,1.017,1.812,.065,.059,'mpHazel')
    for j in range(12):f.b('Picket',3.58+j*.153,7.613,.498,.033,.045,1.016,'nIron')
    f.b('Top landing',5.359,4.013,3.34,3.999,7.199,.201,'mpWhite')
def slabs(n):
    f=floor(n);g.group(AREA[n]+' / 01 Shell and teaching threshold')
    f.slab('Gower return',3.378,3.558,.313,10.503,-.082,3.717,WHITE)
    f.slab('End pier',26.782,27.214,.307,10.612,-.031,3.666,'mpIvory')
    f.slab('Side wall',7.197,7.461,.409,7.813,-.093,3.648,WHITE)
    f.slab('Far range',3.387,27.171,10.451,10.653,-.131,3.624,WHITE)
    f.slab('Classroom',7.257,27.223,.237,7.691,-.192,-.018,'nCast')
    f.slab('Teaching floor',7.32,26.862,.295,7.691,-.027,0,'carpetGrey'if n==4 else 'nLino')
    f.slab('Upper landing',3.405,27.214,7.609,10.654,-.19,-.023,'nCast')
    f.slab('Gallery floor',3.462,26.856,7.612,10.491,-.024,.0,'mpOxford' if n in(2,3) else 'mpSlate')
    f.slab('Ceiling',7.237,27.138,.381,7.794,3.373,3.551,'plasterWhite')
    f.slab('Gallery ceiling',3.361,27.101,7.72,10.553,3.374,3.562,'plasterWhite')
    f.dado(3.556,26.784,10.421,'nIron')
    xs=(9.371,16.491,23.823)
    f.wall(7.337,26.887,7.669,0,3.581,WHITE,[(x,1.591,2.279)for x in xs],.195)
    for j,x in enumerate(xs):
        title=[('Laboratory II','Laboratory II','Laboratory II'),('Laboratory III','Laboratory III','Laboratory III'),('Common Room','Seminars','Lecture theatre')][n-2][j]
        num=[('C','C','C'),('B','B','B'),('A13','A','A1 / 3')][n-2][j]
        q=f.at(x,7.679,pi)
        if n==4 and j==2:
            georgian(q,num)
        else:hall_door(q,1.485,title,num,'mpHazel'if n==4 else 'mpOxford',False,j!=1,True)
    for a,b in ((7.492,8.492),(10.239,15.632),(17.351,22.963),(24.663,26.731)):
        f.dado(a,b,7.783,'nIron')
    for j in range(7):
        u=4.862+j*3.412
        p=f.at(u,10.41)
        if j%2:
            doorway(p.at(y=-.096),0,1.323,2.186,'mpHoney' if n==4 else 'mpOxford',True,False,'mpHazel')
            p.b('Backing',0,-.026,1.103,1.421,.069,2.196,'glass')
            roomid(p.at(.965),STOREYS[n]+str(14-j),w=.396,h=.18,m=INK)
        if j%2==0:
            notice(p.at(0,-.04),('UCL PHYSICS','OPPORTUNITIES','SEMINARS','PHYSICS AND ASTRONOMY')[j//2],1.846,n*31+j,'mpHague' if n==4 else 'mpSlate')
        for y,a in ((10.417,0),(7.747,pi)):
            q=f.at(u,y,a)
            if y<8 and u<7.952:continue
            screen(q,0,-.062,2.916,2.667,.617,4,1,'mpHazel'if n==4 else WHITE,'glass' if(j+n)%2 else 'nOpal',.042)
            q.b('Head',0,-.094,3.259,2.724,.13,.077,WHITE)
    for i in range(7):
        x=4.833+i*3.341
        if x>26.791:continue
        q=f.at(x,9.073)
        q.b('Transverse beam',0,0,3.276,.287,2.726,.237,WHITE)
        for j in(-1,1):
            q.b('Knee bracket',0,j*1.249,2.897,.237,.191,.761,WHITE)
            q.b('Reveal',0,j*1.218,2.513,.247,.234,.082,'mpWhite')
        strip(f,x+.648,9.075,3.312,.225,1.62)
        f.light('Physics | floor '+STOREYS[n],x+.648,9.078,3.033,78.,2.686,1.465)
    d=f.at(26.761,9.123,-T)
    d.b('Colour field',0,0,1.429,2.177,.088,2.808,('mpSlate','mpDuck','mpHague')[n-2])
    d.txt(STOREYS[n],0,-.059,1.996,.972)
    d.txt('P H Y S I C S',0,-.054,1.383,.146)
    d.txt('UCL    /    FLOOR    '+str(n),0,-.054,1.057,.117)
    for j in range(6):
        x=(j+2.5)*3.43
        q=f.at(x,.49,pi)
        radiator(q,0,1.711,.511)
        for k in range(3):
            q.b('Blind',0,-.107,3.05-.036*k,1.952,.056,.027,'nWash')
        if n==4 and j>2:
            q.b('Roller',0,-.077,2.714,1.988,.043,.785,'mpFelt')
            q.b('Aluminium bar',0,-.118,2.31,2.018,.077,.056,METAL)
            q.path('Pull',[(1.062,-.076,3.036),(1.071,-.077,1.131),(1.118,-.081,1.132),(1.108,-.077,3.009)],.004,'nIron',4)
        f.light('Physics | window',x,.686,2.101,81. if n==4 else 103.,1.824,1.877,(x,4.473,.91),(.789,.884,1.))
        f.b('Crossbeam',x+1.284,4.017,3.266,.223,7.138,.213,WHITE)
        for y in(2.195,5.697):
            strip(f,x+.117,y,3.339,.195,2.116)
            f.light('Physics | overhead',x+.1,y,3.086,44.7 if n==4 else 58.1,.579,2.196)
def georgian(f,num):
    frame(f,0,0,1.167,1.759,.266,2.351,.093,'mpHazel',.006,'Oak lining',False)
    for side in(-1,1):
        q=f.at(.763*side,.0,side*1.47)
        x=-side*.378
        q.b('Panel',x,.0,.449,.764,.075,.897,'mpHazel',.005)
        q.b('Field',x,-.043,.453,.581,.038,.695,'mpHoney',.009)
        screen(q,x,0,1.557,.753,1.356,2,3,'mpHazel','clearPane',.046)
        for s in(-1,1):
            q.b('Plate',x,s*.053,.95,.463,.029,.138,'mpIvory')
            q.rod('Pull',(1.721*x,s*.129,1.077),(1.721*x,s*.129,1.458),.016,'brass')
    roomid(f.at(1.239,-.114),num,'Physics')
    roomid(f.at(-1.286,-.103),'NO FOOD','NO DRINK',.341,.336,1.527,'mpBell')
def ascent(n,turn=True):
    # Stair surface levels, sampled independently of the old room routes.
    h=L[n];u=L[n+1];m=.5*(u+h)
    pts=[(6.139,8.571,h),(5.849,8.897,h),(5.051,8.999,h),(4.588,8.747,h)] if turn else []
    return pts+[(4.386,8.092,h),(4.384,7.585,h),(4.383,7.363,h+R/22),(4.381,4.015,m),(4.388,3.134,m),(4.533,2.793,m),(4.842,2.616,m),(5.684,2.622,m),(6.077,2.772,m),(6.224,3.124,m),(6.238,3.819,m),(6.239,4.011,m+R/22),(6.238,7.369,u),(6.234,7.951,u)]
def routes():
    for n in(2,3,4):
        P.walk('Physics | level '+STOREYS[n-1]+' to level '+STOREYS[n],[(6.224,8.151,L[n-1])]+ascent(n-1)+[(6.487,8.808,L[n]),(7.467,9.083,L[n])])
    P.walk('Physics | through the teaching floors to A1/3',[(2.123,9.103,L[0]),(3.527,9.074,L[0]),(4.115,8.931,L[0])]+sum((ascent(n,n>0)for n in range(4)),[])+[(6.322,8.453,L[4]),(6.625,8.901,L[4]),(7.467,9.083,L[4]),(23.108,9.089,L[4]),(23.648,8.987,L[4]),(23.817,8.444,L[4]),(23.82,7.418,L[4]),(23.822,6.433,L[4])])
def build():
    stairs()
    for i in (2,3,4):slabs(i)
    routes()
    import maps_lecture
    maps_lecture.build()
    import maps_practicals
    maps_practicals.build()
    import maps_case
    maps_case.build()
    import maps_court
    maps_court.build()
