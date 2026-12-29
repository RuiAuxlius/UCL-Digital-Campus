"""Connected public pavements. The existing eastern Torrington Place ends 95 m from Gower St."""
from torrington_parts import *
R=Random(6805)
BEDS=('tpPavement','tpKerb','tpIvoryStone','sidewalk','sidewalk')
def strip(n,f,a,b,t,T,z,m):
    if b<=a or T<=t:return
    mesh(n,[f.p(a,T,z),f.p(b,T,z),f.p(b,t,z),f.p(a,t,z)],[(0,1,2,3)],m)
def pattern():
    # Kept as a single instanced strip, many little green glass pavement lights.
    with kit('Pavement lights'):
        f=Face(0,0)
        f.b(0,0,.003,1.634,.665,.018,'tpPavement','Precast surround')
        for j in range(11):
            for k in range(4):
                f.b((j-5)*.144,(k-1.5)*.143,.014,.112,.107,.012,'tpCast','Glass block',.002)
    with kit('Cast iron post'):
        f=Face(0,0)
        for z,r,R_,h in ((.428,.119,.098,.849),(.907,.13,.089,.162),(2.718,.078,.057,3.584),(4.591,.079,.069,.161),(4.826,.063,.04,.31)):
            cyl('Lamp post',(0,0,z),r,h,'ironInk',11,R_)
        for z in (.153,.749,.972,2.036,4.219,4.278,4.684,4.761,4.872):cyl('Collar',(0,0,z),.112 if z>1 else .145,.049,'ironInk',10)
        for j in range(15):
            def c(i):
                a=pi-pi*i/15
                return (0,.586+.586*cos(a),4.908+.606*sin(a))
            f.rod(c(j),c(j+1),.044,'ironInk',8)
        for z,r,h,R_,m in ((4.926,.109,.087,.081,'ironInk'),(4.813,.281,.156,.131,'ironInk'),(4.703,.324,.073,.305,'ironInk'),(4.616,.135,.102,.248,'opalWarm')):cyl('Bell',(0,-1.174,z),r,h,m,16,R_)
        for i in (-1,1):
            f.rod((.039*i,.754,5.439),(.041*i,.844,5.319),.012,'ironInk')
    with kit('Sealed cover'):
        for z,w,m in ((.008,.312,'tpGrille'),(.011,.289,'tpBrass'),(.014,.273,'ironInk')):
            cyl('Inspection lid',(0,0,z),w,.0037,m,21)
        for i in range(9):
            box('Lid tread',(.05*(i-4),0,.015),(.019,.512-.044*abs(i-4),.006),'steel')
    with kit('Bicycle post'):
        f=Face(0,0)
        for s in (-1,1):
            post(f,s*.358,0,.001,.713,.029,'steel')
            f.rod((s*.358,0,.714),(s*.301,0,.819),.031,'steel',8)
        f.rod((-.303,0,.819),(.303,0,.819),.032,'steel',8)
        f.rod((-.365,0,.291),(.365,0,.291),.023,'steel',8)
    with kit('Drain'):
        f=Face(0,0)
        f.b(0,0,.002,.516,.348,.009,'ironInk','Gully')
        for j in range(9):f.b((j-4)*.056,0,.011,.028,.334,.014,'steel','Drain')
        f.b(0,0,.018,.513,.047,.004,'tpGrille','Bar')
    with kit('Cycle paint'):
        f=Face(0,0)
        for x in (-.461,.451):
            for j in range(12):
                a=j*pi/6;b=a+pi/6
                f.rod((x+.261*cos(a),.026+.261*sin(a),0),(x+.261*cos(b),.026+.261*sin(b),0),.021,'tpMark',5)
        for x,y in [((-.461,.027),(-.219,.376)),((-.193,.377),(.361,.381)),((.365,.374),(.457,.027)),((.328,.463),(.469,.489)),((.361,.361),(-.049,.002)),((-.036,.002),(-.461,.033)),((-.028,.019),(-.221,.411)),((-.344,.429),(-.129,.429))]:
            f.rod((*x,.011),(*y,.011),.021,'tpMark',5)
def foot(f,a,b,t,T,z=.009,width=.694,curb=True):
    """Lightweight raised stone flags with independently shaded mortar joints."""
    if b-a<.1 or T-t<.1:return
    side=1 if t>=0 else -1
    C=t if side>0 else T
    rows=max(1,round((T-t)/width));w=(T-t)/rows
    strip('Mortar bed',f,a,b,t,T,z-.006,'stoneStreak')
    if curb:
        count=max(1,round((b-a)/1.094))
        L=(b-a)/count
        for j in range(count):f.b(a+(j+.5)*L,C+.079*side,z-.057,L-.006,.167,.117,'tpKerb','Kerbstone',.002)
    for j in range(rows):
        A=t+w*j+(0 if j or side<0 or not curb else .167)
        D=t+w*(j+1)-(0 if j<rows-1 or side>0 or not curb else .172)
        x=a
        while x<b-.001:
            X=min(b,x+(R.choice([.943,.998,1.206,1.364,1.076]) if x>a or j%2==0 else .563))
            strip('Sawn flag',f,x+.002,X-.003,A+.002,D-.003,z+R.uniform(-.00054,.00058),R.choice(BEDS))
            x=X
def crossing(f,u,a,b,w,z=.029):
    strip('Raised table',f,u-w*.5,u+w*.5,a,b,z,'asphalt')
    for s in (-1,1):
        n=round((b-a)/.415)
        for j in range(n):strip('Crossing studs',f,u+s*(w*.5-.117)-.044,u+s*(w*.5-.117)+.044,a+(j+.5)*(b-a)/n-.043,a+(j+.5)*(b-a)/n+.043,z+.002,'tpMark')
def post_lamp(f,u,t,s=1):
    p=f.p(u,t,.011);put('Cast iron post',*p,f.a+(pi if s<0 else 0))
def crossing_kit(f,u,t):
    post(f,u,t,.014,3.174,.054,'tpCarbon')
    f.b(u,t,2.714,.464,.218,.827,'ironInk','Signal')
    for j in range(3):
        boss(f,u,t+.129,2.478+j*.232,.094,.062,'tpCoral' if j==2 else 'tpGrille',12)
        f.b(u,t+.155,2.585+.232*j,.248,.208,.023,'tpGrille','Hood')
def torrington():
    import streets
    group(Z+'17 / Protected cycle lane and kerbs')
    y=streets.centre(243.1)-95
    a=(240.44,y);b=(236.639,-278.417)
    K,L=line(a,b)
    f=K.offset(-L/2)
    # t is negative on the side of the pub and Heal’s, positive outside Mullard House.
    half=4.758
    strip('Running lane',f,-.097,L,-half,half,-.001,'asphalt')
    for s in (-1,1):
        for j in range(52):
            x=j*2.037
            if j%11==2:
                snap(f,'Drain',x,s*4.494,.003)
            if not 11<=j<=17 and j%2==0:
                strip('Cycle stripe',f,x,x+1.802,s*2.629-.038,s*2.629+.038,.002,'tpMark')
        for j in (0,1):
            t=s*(4.464+j*.109)
            strip('No waiting',f,.723,L-.947,t-.029,t+.029,.0017,'tpYellow')
        for j in (7,32,71,96):
            p=f.p(j,3.648*s,.013);put('Cycle paint',*p,f.a+(pi if s>0 else 0))
    # Short raised separators, with breaks by crossing and service entrances.
    for x,X in ((3.41,18.693),(26.3,40.277),(44.12,64.629),(71.35,81.621),(90.28,101.216)):
        n=max(1,round((X-x)/1.144))
        for j in range(n):f.b(x+(j+.5)*(X-x)/n,2.594,.038,(X-x)/n-.01,.288,.086,'tpKerb','Cycle separator',.008)
        for u in (x+.13,X-.126):
            f.rod((u,2.594,.037),(u,2.594,.763),.043,'tpYellow',8)
            cyl('Reflector',f.p(u,2.594,.737),.048,.129,'sash',8)
    foot(f,.021,L,-9.656,-half)
    foot(f,.021,L,half,8.662)
    for k in range(34):snap(F,'Pavement lights',-53.673+1.632*k,.298,.005)
    for x in (-52.142,-31.791,-6.096):post_lamp(F,x,2.477)
    for x in (9.832,33.671,54.24,79.448):post_lamp(f,x,-5.51)
    for i in (35.8,60.6,77.11,91.089):
        snap(f,'Sealed cover',i,6.513,.005)
    for i in range(6):snap(f,'Bicycle post',61.13+i*.912,-5.577,.013)
    for k in (-39.965,-24.632):
        post(F,k,2.451,.006,2.478,.031,'ironInk')
        item('Cycle sign',k,-2.463,2.321,.285,.056,.422,'tpPetrol')
        tone(F,'P',k,2.507,2.357,.146,'inkwhite')
    item('Litter bin',-49.581,-2.163,.513,.737,.593,1.011,'tpCarbon',.031)
    item('Opening',-49.573,-2.47,.832,.481,.073,.166,'ironInk')
    F.b(-49.56,2.484,.607,.272,.028,.081,'tpGold','Band')
    for v in (27.581,93.266):
        for j in range(7):strip('Zebra',f,v-1.534,v+1.528,-2.254+j*.689,-1.948+j*.689,.0027,'tpMark')
    # TCR flagstones terminate at the real two corners.
    a=Face(170.87,-268.557,atan2(-4.375,58.092))
    foot(a,-.893,61.161,.017,4.972,.01,.669,False)
    foot(a,60.29,63.772,-1.67,5.111,.012,.762,False)
    g=Face(245.464,-274.486,atan2(-2.329,29.388))
    foot(g,-3.362,31.141,.063,4.777,.0117,.692,False)
    for x in (11.041,42.831,54.923):post_lamp(a,x,4.187,-1)
    for x in (4.11,27.811):post_lamp(g,x,3.875,-1)
    crossing_kit(g,-2.37,3.182)
    crossing_kit(a,60.641,3.112)
    for x in (14.69,16.11,17.63):snap(a,'Bicycle post',x,4.348,.011)
    # Secondary crossing pavement at the start of the existing street.
    crossing(f,-8.373,-9.637,9.62,6.685)
    for u in (-3.403,-12.745):
        for t in (-5.551,5.709):crossing_kit(f,u,t)
    for s in (-1,1):
        t=s*5.916
        strip('Kerb return',f,-4.987,.224,t-1.273,t+1.269,.022,'sidewalk')
        strip('Kerb return',f,-17.833,-11.678,t-1.279,t+1.28,.0219,'sidewalk')
def mews():
    group(Z+'18 / Chenies Mews • carriageway and gutters')
    # Align north and south sections on the measured street axis.
    def section(a,b,half,t0,t1,cart=False):
        g,L=line(a,b);f=g.offset(-L/2)
        strip('Street',f,-.083,L+.06,-half,half,-.001 if not cart else .001,'asphalt')
        foot(f,0,L,half,t0,.008,.668)
        foot(f,0,L,-t1,-half,.0085,.717)
        for s in (-1,1):
            t=s*(half-.196)
            strip('Line',f,.011,L-.04,t-.029,t+.029,.003 if not cart else .004,'tpYellow')
            if not cart:strip('Line',f,.066,L-.05,t-.156,t-.104,.003,'tpYellow')
            for j in range(8,int(L),19):snap(f,'Drain',j,t,.005)
        return f,L
    # Through passage under the corner of Paul O'Gorman, then the narrow mews.
    c,M=section((116.517,-158.42),(116.392,-128.973),1.781,1.963,3.116,True)
    a,L=section((114.184,-126.447),(236.082,-126.702),2.602,4.417,4.991,True)
    crossing(a,123.447,-4.035,4.567,4.895,.029)
    for u in (8.857,27.69,57.646,83.84,111.546):
        snap(a,'Sealed cover',u,1.228,.002)
        post_lamp(a,u,3.179,-1)
    for u in (9.536,10.332,11.25,62.71,63.671,64.548):snap(a,'Bicycle post',u,-3.229,.01)
    group(Z+'19 / Huntley Street • public route')
    f,M=section((43.679,-160.603),(235.728,-163.092),3.083,6.043,7.086)
    g,N=section((245.308,-163.118),(304.62,-163.129),3.264,7.081,7.07)
    for j in range(2,191,6):
        if abs(j-72)>5:strip('Lane',f,j,j+2.032,-.046,.046,.002,'tpMark')
    for j in range(4,58,6):strip('Lane',g,j,j+2.05,-.046,.046,.002,'tpMark')
    for u in (16.84,42.162,63.11,82.44,102.73,133.667,157.53,179.28):
        post_lamp(f,u,-3.438,1)
        if abs(u-102.73)>1:post_lamp(f,u,4.241,-1)
    crossing(f,72.704,-6.418,3.021,4.507,.016)
    crossing(f,1.734,-5.414,5.102,3.756,.015)
    # Existing University Street cross street extends to y -172. Add no duplicate road there.
    for t in (3.711,-3.741):
        for u in (14.171,121.615,166.278):snap(f,'Sealed cover',u,t,.008)
    # Recessed telephone kiosk on the store side of the street, as seen from the junction.
    group(Z+'20 / Street furniture')
    k=Face(243.57,-267.772,-pi/2)
    k.b(0,0,.069,1.088,1.095,.138,'tpGrille','Kiosk base')
    for j in range(4):
        a=k.offset(0,0,j*pi/2)
        for s in (-1,1):a.b(s*.456,.454,1.18,.099,.114,2.187,'tpRed','Kiosk post')
        a.b(0,.442,1.142,.837,.037,1.817,'tpFilter','Glazing')
        for z in range(9):a.b(0,.469,.209+z*.233,.873,.053,.032,'tpRed','Glazing bar')
        for x in (-.253,.253):a.b(x,.471,1.139,.037,.061,1.911,'tpRed','Glazing bar')
        a.b(0,.446,2.205,.924,.107,.273,'tpRed','Head')
        a.b(0,.514,2.225,.824,.039,.161,'opalFlax','Opal')
        tone(a,'TELEPHONE',0,.538,2.232,.095,'ironInk')
    k.b(0,0,2.412,1.159,1.175,.176,'tpRed','Head')
    sphere('Crown',k.p(0,0,2.489),(.542,.547,.119),'tpRed',16,5)
def paths():
    import campus_api as api
    start=[(235.784,-87.151,1.64),(236.104,-98.755,1.64),(235.717,-110.479,1.64),(235.618,-120.709,1.643),(235.739,-126.578,1.653),(235.654,-132.064,1.64),(235.271,-144.961,1.64),(235.296,-152.169,1.64),(234.821,-155.418,1.64),(234.461,-158.438,1.64),(234.332,-163.014,1.661),(234.391,-167.483,1.649),(234.681,-169.076,1.649),(235.483,-171.121,1.643),(235.657,-174.245,1.643),(235.186,-183.693,1.643),(235.113,-191.634,1.643),(234.892,-194.299,1.643),(234.076,-196.264,1.643),pt(-5.819,-1.579,1.643)]
    target='Mullard House • street to lecture theatre B17'
    if target in api.ROUTES:
        route('Torrington Place • Gower Street to B17',start+api.ROUTES[target])
    else:route('Torrington Place • Gower Street to Huntley Street',start)
    p=[(229.183,-275.638),(231.575,-274.328),(231.716,-267.096),(232.088,-259.095),(231.834,-250.038),(231.346,-246.847),(231.505,-242.76),(231.734,-239.119),(231.888,-234.66),(232.051,-231.747),(232.192,-225.192),(232.18,-220.925),(232.114,-218.014),(232.67,-211.614),(232.887,-208.245),(232.823,-205.13),(232.91,-201.29)]
    tail=api.ROUTES[target][:11] if target in api.ROUTES else []
    route('Mullard House • Tottenham Court Road to reception',[(x,y,1.645)for x,y in p]+tail)
def build():
    R.seed(6805);pattern();torrington();mews();paths()
