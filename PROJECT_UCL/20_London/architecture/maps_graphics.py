"""Mathematics. Floor directories, paired lift doors and diagram reliefs.
All images, plots and typography here consist of curves and original geometry.
"""
from maps_math import *
def stroke(q,pts,d=-.064,w=.008,m='mpHazel',n='Fine pen'):
    # Joined ribbons in vertical frames, one mesh per continuous stroke.
    lo=[];hi=[]
    for j,p in enumerate(pts):
        a=pts[max(0,j-1)];b=pts[min(len(pts)-1,j+1)];dx=b[0]-a[0];dy=b[1]-a[1]
        length=max(1.e-7,hypot(dx,dy))
        u=-dy*w/(2*length);v=dx*w/(2*length)
        lo.append(q.p(p[0]+u,d,p[1]+v));hi.append(q.p(p[0]-u,d,p[1]-v))
    k=len(pts)
    if k>1:g.mesh(n,lo+hi,[(j,j+k,j+k+1,j+1) for j in range(k-1)],m)
def panel(q,k,width=1.854,z=1.664):
    a=q.at(z=z)
    h=width*.68
    a.b('Frame',0,-.028,0,width,.052,h,INK,.006)
    a.b('Mount',0,-.059,0,width-.051,.027,h-.046,PAPER,.003)
    a.b('Ground',0,-.079,.061,width-.153,.017,h-.286,('mpHague','mpNight','mpParchment','mpOxford')[k%4])
    x=.5*width-.108;y=.5*h-.136
    a.b('Imprint',-.5*width+.209,-.086,-.5*h+.114,.206,.024,.092,'mpSlate')
    a.txt('UCL',-.5*width+.208,-.103,-.5*h+.114,.072)
    a.txt(('Ruled surfaces','Cyclic groups','Wave interference','Tenfold symmetry','Phase shifts','Streamlines','Cycloids','Eigenmodes')[k%8],.083,-.102,-.5*h+.112,.069,INK)
    q=a.at(z=.069)
    if k%8==0:
        for i in range(32):
            t=i*pi/16
            for r,c in ((1,GOLD),(-1,'mpIce')):
                stroke(q,[(x*.77*cos(t),-.756*y),(x*.77*cos(t+r*2.164),.756*y)],-.096-.002*r,.006,c)
    if k%8==1:
        for i in range(39):
            a0=tau*i/39;a1=a0*4
            stroke(q,[(.781*x*cos(t),.782*y*sin(t))for t in(a0,a1)],-.099-.0002*i,.006,('mpBell','mpCorn','mpWave')[i%3])
    if k%8==2:
        for i in range(33):
            t=-1.+i/16
            stroke(q,[(.9*x*k/54,.65*y*t+.109*cos(.186*k+t)*exp(-.0014*k*k))for k in range(-54,55)],-.095-.0002*i,.005,'mpHague'if i%4 else 'mpBell')
    if k%8==3:
        for i in range(10):
            a=tau*i/10
            for n in range(3):
                u=.842-.247*n
                stroke(q,[(u*x*cos(t),u*y*sin(t))for t in(a,a+.4*pi,a+.8*pi)],-.121+.004*n,.009,('mpCorn','mpIce','mpDuck')[n])
    if k%8==4:
        for j in range(12):
            t=j/12*pi
            stroke(q,[(x*.811*sin(2*u),y*.72*cos(3*u+t)) for u in [k*tau/112 for k in range(113)]],-.098-j*.001,.005,'mpGold'if j%3 else 'mpIvory')
    if k%8==5:
        for j in range(-10,11):
            u=.055*j
            if j:
                stroke(q,[(k*x/58,(u+.092*(1 if j>0 else-1)*exp(-.0029*k*k))*1.09*y)for k in range(-52,53)],-.1-.001*j,.007,'mpCorn' if j%4 else 'mpWave')
        q.rod('Cylinder',(.0,-.093,0),(.0,-.111,0),y*.122,WHITE,23)
    if k%8==6:
        for j in range(7):
            t=1.-j*.126
            stroke(q,[((u-t*sin(u))*.836*x/(2*pi),(.457*t*cos(u)-.08)*y)for u in [k*pi/26 for k in range(-52,53)]],-.1-.001*j,.011,('mpRusset','mpAzure','mpOxford')[j%3])
    if k%8==7:
        for j in range(17):
            u=j/16
            stroke(q,[(k*x/44,.682*y*sin(3*pi*k/74)*cos(pi*u))for k in range(-37,38)],-.093-.001*j,.006,'mpIce' if j%4 else 'mpCorn')
def marker(q,n):
    q.b('Directory',0,-.027,1.548,.714,.062,1.347,'mpFelt',.007)
    q.txt('25 Gordon Street',-.072,-.063,2.124,.064)
    q.txt('Department of Mathematics',-.071,-.063,2.063,.036)
    q.txt(str(n),.259,-.067,2.106,.154)
    rows=(('8','Offices'),('7','Seminars   706 / 707'),('6','Department   610'),('5','Lectures   500 / 505'),('5','Study   502 / 503'),('4','Tutorials and research'))
    for i,(k,t)in enumerate(rows):
        z=1.904-i*.151
        q.b('Line',0,-.061,z+.059,.611,.004,.004,'mpGrey')
        q.txt(k,-.267,-.067,z,.065,'mpCorn'if str(n)==k else'inkwhite')
        q.txt(t,.049,-.064,z,.039,'mpIvory')
    q.txt('UCL',.217,-.064,1.006,.093)
def symbol(q):
    a=q.at(-.281,-.032,z=1.839)
    # Offset polylines echo the interlaced M on the 2019 opening photograph.
    for n in range(2):
        pts=[(-.451,.0),(-.444,.667),(.0,.271),(.439,.666),(.444,.0)]
        if n:pts=[(x,-z*.777)for x,z in pts]
        stroke(a,pts,-.061-.003*n,.091,'mpOxford'if n==0 else'tPlum','Braided diagram')
    pts=[(.434*cos(t),.391*sin(t*2))for t in (j*tau/100 for j in range(101))]
    stroke(a,pts,-.073,.061,'mpHague')
    q.txt('MATHEMATICS',-.241,-.082,1.118,.141,'mpOxford')
def lifts(i):
    f=floor(i)
    y=11.389 if i<7 else 11.132
    a=f.at(-8.273,y)
    a.b('Landing',0,-.046,1.347,3.373,.141,2.741,'mpIvory')
    a.b('Vinyl',0,-.322,.012,3.382,.633,.024,'mpFelt')
    for s in(-1,1):
        x=.757*s
        a.b('Recess',x,-.122,1.07,1.078,.037,2.148,INK)
        frame(a,x,-.171,1.116,1.153,.139,2.234,.074,METAL,.004,'Lift face',False)
        for k in(-1,1):
            a.b('Door',x+.225*k,-.143,1.066,.446,.045,2.14,'mpRail')
            a.b('Parting line',x+.448*k,-.164,1.064,.025,.018,2.133,'brushedMetal')
        for j in range(3):a.b('Sill',x,-.19-.048*j,.024,1.116,.039,.032,METAL)
    a.b('Indicator',0,-.136,1.706,.276,.069,.309,METAL,.004)
    a.b('Display',0,-.174,1.698,.147,.027,.169,INK)
    a.txt(str(i),0,-.191,1.709,.119,'mpDisplay')
    a.b('Call station',0,-.143,1.174,.147,.064,.412,METAL)
    for j in(-1,1):
        a.rod('Button',(0,-.168,1.172+.068*j),(0,-.195,1.172+.068*j),.041,'mpCharcoal',17)
        a.rod('Centre',(0,-.196,1.172+.068*j),(0,-.207,1.172+.068*j),.029,'mpIvory',14)
    marker(f.at(-6.221,y-.014),i)
def build():
    g.group(D+'12 Mathematical artwork')
    f=floor(4)
    q=f.at(.235,9.434,pi)
    symbol(q)
    marker(q.at(.584,-.021),4)
    for n in range(4,9):
        f=floor(n)
        lifts(n)
        # Keep all the artwork inside the landing, clear of the timber rails.
        for s in(-1,1):
            x=1.064 if s<0 else 5.301
            a=f.at(x,17.723,-s*T)
            if n!=8:
                y=.5*(L[n+1]-L[n])
                panel(a.at(z=y),2*(n-4)+(1 if s>0 else 0),1.797,1.517)
        if n<7:
            if n!=5:
                panel(f.at(11.784,9.454,pi),n,1.726)
        else:
            panel(f.at(-1.614,11.164),n,1.966)
            panel(f.at(4.322,8.986,pi),n+3,1.833)if n==7 else None
        if n in(4,5,6):
            for t in(1.973,4.275):
                a=f.at(t,14.103)
                # Contrasting caps on the first riser and stair post.
                for x in(-.824,.831):a.b('Stair plaque',x,-.032,.972,.092,.084,.111,METAL,.004)
    f=floor(4)
    cam(f,1440,'25 Gordon Street | Mathematics',(1.59,11.653,1.583),(.765,9.341,1.64),19.664,.025,-.386)
    cam(f,1441,'Mathematical artwork | ruled surface',(3.613,11.313,1.694),(2.842,9.741,1.677),22.725,.011,-.37)
    cam(f,1442,'Mathematical artwork | the first half landing',(3.476,17.773,3.184),(.957,17.684,3.107),24.974,.017,-.157)
    f=floor(5)
    cam(f,1454,'25 Gordon Street | Maths lift lobby',(-10.594,9.904,1.649),(-8.477,11.266,1.301),18.61,.044,-.412)
    cam(f,1455,'25 Gordon Street | between lecture theatres',(-4.307,10.399,1.667),(-12.077,10.473,1.509),19.574,.019,-.228)
