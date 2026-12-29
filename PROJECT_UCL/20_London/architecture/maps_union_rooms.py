"""Fittings in the public support spaces of 25 Gordon Street. The interview
suite stops at opaque closed leaves. No private rooms or records are staged.
"""
from maps_union import *
from maps_life import photocopier
from shapely.geometry import LineString
from shapely.geometry import box as rectangle
from math import atan2
TWO='Volunteering'
ONE='Advice Service'
CASE='suAsh'
GOLDEN='suGold'
AUBERGINE='adDusk'
FIRE='adPeach'
SNOW='adPaper'
LOW=.012
HEAD=3.193
def kit():
    f=O
    for material in (AUBERGINE,FIRE,'adLagoon','suMango','mpFelt'):
        with g.prototype('SU25 | shell '+material):
            # Curved, gently splayed shell back and upholstered seat on a
            # slender tubular base. Keep all table/chair assemblies reusable.
            cushion(f,0,.013,.393,.544,.503,.092,.096,material)
            verts=[];faces=[]
            # Form a complete closed sweep with a small radius at the top.
            N=21;H=9
            for i in range(N):
                t=(i/(N-1)-.5)*pi*1.153
                x=.278*sin(t);y=-.024+.264*cos(t)
                h=.694+.167*cos(t)
                for r,z in ((-.017,.41),(-.034,.469),(-.032,h-.043),(-.021,h-.011),(.001,h),(.026,h-.012),(.031,h-.047),(.023,.433),(.013,.404)):
                    v=(z-.447)*.077
                    verts.append(f.p(x+(r+v)*sin(t),y+(r+v)*cos(t),z))
                if i:
                    n=(i-1)*H
                    faces.extend((n+j,n+H+j,n+H+(j+1)%H,n+(j+1)%H)for j in range(H))
            faces.extend((tuple(range(H-1,-1,-1)),tuple(range((N-1)*H,N*H))))
            g.mesh('Bent shell',verts,faces,material,True)
            for s in(-1,1):
                x=s*.191
                f.path('Sled',[(x,.177,.403),(s*.24,.212,.016),(s*.24,-.209,.016),(x,-.161,.409)],.013,BLACK,8)
                f.rod('Seat rail',(x,-.164,.403),(x,.181,.403),.013,BLACK)
                for k in(-1,1):f.b('Shoe',x*1.252,k*.169,.014,.029,.053,.024,'mpFelt')
    with g.prototype('SU25 | welcome leaflet'):
        f.b('Stand',0,0,.066,.176,.112,.131,'suPaper',.003)
        for i in range(3):
            f.b('Leaflet',0,.032-.033*i,.171-.017*i,.149,.023,.213,('adOrchid',SEAL,'adPeach')[i])
        f.b('Masthead',-.022,-.047,.207,.086,.007,.018,SNOW)
        for j in range(3):f.b('Line',-.011,-.048,.181-.013*j,.089,.006,.005,SNOW)
    with g.prototype('SU25 | pendant'):
        f.col('Ceiling rose',0,0,.761,.061,.046,BLACK,13)
        f.col('Flex',0,0,.418,.008,.671,JADE,7)
        f.col('Holder',0,0,.087,.039,.119,'suBrass',13)
        f.ball('Globe',0,0,-.023,.074,'suOpal',14,10)
    with g.prototype('SU25 | low drum'):
        f.col('Seat foot',0,0,.056,.241,.092,BLACK,18)
        f.col('Upholstery',0,0,.24,.286,.292,'adGrape',23,.292)
        f.col('Seat',0,0,.419,.289,.077,'adDusk',23,.283)
        f.tor('Piping',0,0,.448,.282,.008,'adOrchid',23,6)
    with g.prototype('SU25 | low table'):
        f.col('Top',0,.0,.488,.462,.046,'suAsh',28)
        f.col('Lipping',0,0,.476,.464,.022,'suBrown',28)
        for i in range(3):
            a=f.at(a=i*tau/3)
            a.rod('Leg',(.187,.0,.458),(.334,.0,.019),.023,BLACK)
            a.col('Pad',.337,.0,.013,.023,.026,'mpFelt')
def seat(q,x,y,r,mat):
    q.ins('SU25 | shell '+mat,x,y,.014,r)
def wing(q,w,mat,n=3):
    # Back to the wall along the +Y side of the local frame.
    q.b('Plinth',0,-.364,.157,w-.14,.572,.289,BLACK,.008)
    cushion(q,0,-.354,.237,w,.636,.102,.039,mat)
    for k in range(n):
        p=q.at(w*(k+.5-n*.5)/n,-.401)
        cushion(p,0,-.07,.326,w/n-.015,.569,.117,.054,mat)
        cushion(p,0,.218,.397,w/n-.011,.138,.454,.061,mat,True)
    for s in(-1,1):cushion(q,s*(w/2-.036),-.387,.348,.109,.562,.235,.041,mat)
def pendant(q,c=5):
    for j in range(c):
        t=.294+j*tau/c;r=.294 if j else .047
        x=r*cos(t);y=.821*r*sin(t);z=2.316+.142*sin(t*3)
        q.ins('SU25 | pendant',x,y,z)
        if z<2.424:q.col('Cable',x,y,.5*(HEAD+z+.769),.008,HEAD-z-.769,JADE,5)
    q.light('Union | pendant',0,0,2.159,31.,.534,.497,c=(1.,.806,.584))
def graphic(q,w,h,base,a,b):
    # Diagonal alternate bands. The reference shows changes of direction
    # at the joins between wall panels. Clip the actual curves to each panel.
    q.b('Panel',0,0,0,w,.037,h,base)
    for j in(-1,1):
        for i in(-1,1):
            p=q.at(w*.249*i,-.023,z=h*.249*j)
            W=w*.249-.002;L=h*.249-.002
            clip=rectangle(-W,-L,W,L)
            theta=(-.61 if i*j<0 else .73)*(1 if j==1 else -.86)
            pitch=.184
            for k in range(-24,25):
                z=k*pitch
                shape=clip.intersection(LineString([(-W,z+W*theta),(W,z-W*theta)]).buffer(.047,cap_style='flat'))
                if shape.is_empty or shape.area<.0001:continue
                p.shape('Painted ribbon',list(shape.exterior.coords)[:-1],-.004,.002,a if i*j>0 else b)
def bar(q,x,y,z,d=1.311,a=0.):
    q.b('Linear LED housing',x,y,z,d,.075,.078,'suPearl',r=a)
    q.b('Diffuser',x,y,z-.044,d-.018,.051,.027,'mpGlow',r=a)
    for t in (-1,1):q.col('Wire',x+cos(a)*d*.376*t,y+sin(a)*d*.376*t,.5*(z+HEAD),.004,HEAD-z,CHROME,5)
CHROME='mpRail'
def doors(f,i):
    # Keep the service-facing sign in the old lift lobby and open an adjacent
    # side portal. Approach the front reception or rear waiting area from it.
    name=title(i);m=tint(i)
    f.b('Corner nib',6.116,11.275,1.619,.137,.791,3.244,WHITE)
    f.b('Return to stair',6.116,16.816,1.622,.138,6.071,3.244,WHITE)
    f.b('Transom',6.116,12.725,2.757,.14,2.24,1.003,WHITE)
    q=f.at(6.116,12.747,-T)
    landing(f,i)
    frame(q,0,.0,1.122,2.211,.206,2.267,.089,m,.004,'Reveals',False)
    signs(q.at(y=-.16),name,0,2.264,2.488,m,.167)
    q.b('Sill',0,0,.012,2.107,.21,.026,METAL)
    q.b('Sign',0,.089,2.52,2.13,.046,.323,m)
    q.at(0,.129,pi).txt('Stairs   /   Gordon Street',0,0,2.501,.122)
    f.b('Left return',6.101,8.681,1.653,.153,4.482,3.351,WHITE)
    f.b('Ceiling',7.202,13.354,3.264,2.393,13.675,.131,WHITE)
    f.b('Floor',7.195,13.271,-.014,2.233,13.561,.049,GREY)
    if i==1:f.b('Entry carpet',7.188,6.307,-.014,2.192,.356,.049,GREY)
    for j in (0,1):
        x=6.214 if j==0 else 8.209
        f.b('Dado',x,15.838,.096,.043,3.813,.176,'suAsh')
    a=f.at(6.219,16.625,T)
    notice(a,'Union support'if i==1 else 'Students’ Union',2.687,i+1902,m)
    roomid(f.at(6.198,9.679,T),'01'if i==1 else'02',name,.566,.541,1.744,m)
    for j in range(5):
        y=7.858+j*2.587
        bar(f,7.206,y,3.031,1.374,T)
        f.light(name+' | corridor',7.181,y,2.892,47.,1.707,2.333)
    # Service doors facing the stair.
    a=f.at(8.295,15.246,-T)
    if i==1:a.b('Partition',0,.018,1.628,9.284,.147,3.26,WHITE)
    else:a.wall(-4.642,4.642,.018,.0,3.261,WHITE,[(2.768,1.841,2.294)])
    for x,t in ((-2.614,'WC'),(-.566,'WC'),(2.289,'Staff')):
        if i==2 and x>2:continue
        p=a.at(x,-.128)
        p.b('Flush door',0,0,1.104,1.007,.063,2.182,TIMBER)
        frame(p,0,.0,1.104,1.126,.119,2.249,.073,'suBeech',.003,'Jamb',False)
        p.b('Handle',.365,-.054,1.02,.112,.076,.018,METAL,.003)
        p.b('Protection',0,-.041,.112,.962,.023,.162,METAL)
        roomid(p.at(y=-.045),t,'',.304,.204,1.714,m)
    # Clear corridor at the lift, with a small illustrated wayfinding board.
    q=a.at(.964,-.076)
    q.b('Directory',0,-.032,1.722,1.584,.064,1.511,m)
    q.txt('UCL',.512,-.072,2.226,.187)
    q.txt('Students’ Union',0,-.073,2.002,.148)
    for j,t in enumerate((('Meeting rooms    >','<    Advice Service','<    Reception')if i==1 else ('<    Volunteering','<    Social Impact','<    Meeting area'))):
        q.txt(t,0,-.077,1.672-.177*j,.119,'adPaper'if j else 'mpCorn')
    q.b('Bar',0,-.071,1.853,1.235,.023,.014,MINT)
    for y in(11.69,13.845):
        a=f.at(6.1,y,-T)
        a.b('Column lining',0,0,1.468,.178,.277,2.942,WHITE)
    if i==2:f.b('Corner service',7.192,19.671,1.633,2.373,.162,3.293,WHITE)
def wood(f,x,X,y,Y):
    n=max(1,round((Y-y)/.182));p=(Y-y)/n
    colors=('suBirch','mpBeech','suAsh','suBeech','suBirch','mpBeech','suAsh')
    R=Random(n)
    for j in range(n):
        a=x
        while a<X-.008:
            b=min(X,a+R.uniform(1.574,2.221)*(1. if a>x else R.uniform(.242,1.)))
            if X-b<.327:b=X
            f.b('Board',(a+b)/2,y+p*(j+.5),-.008,b-a-.002,p-.001,.042,R.choice(colors),.00043)
            a=b
def leaflet(q):
    q.b('Literature stand',0,0,.613,.74,.312,1.21,WHITE)
    for i in range(4):
        t=.367+.225*i
        q.b('Shelf',0,-.19,t,.736,.142,.022,METAL)
        for j in range(3):
            x=.223*(j-1)
            q.b('Flyer',x,-.192,t+.115,.197,.076,.208,(SEAL,MINT,'adPeach','suPaper','suGold')[(j+3*i)%5])
            for k in range(2):q.b('Line',x,-.24,t+.176-k*.019,.128,.011,.008,WHITE)
    q.b('Fascia',0,0,1.32,.699,.121,.156,'suPearl')
    q.txt('Students’ Union',0,-.067,1.319,.073,BLACK)
def deskfront(q):
    q.b('Inset',0,.038,.139,2.341,.622,.255,BLACK)
    q.b('Counter',0,0,.633,2.444,.753,.876,SEAL,.011)
    q.b('Surface',0,0,1.081,2.535,.866,.073,TIMBER,.008)
    q.b('Low return',1.661,-.042,.769,.854,.752,.064,TIMBER,.008)
    q.b('Side',2.051,-.005,.388,.057,.691,.77,SEAL,.004)
    for j in range(16):q.b('Lath',.69+j*.03,-.383,.623,.014,.032,.736,TIMBER)
    q.txt('Advice Service',-.136,-.389,.731,.205,SNOW)
    q.txt('Students’ Union UCL',-.287,-.388,.475,.102,'adOrchid')
    q.ins('SU25 | welcome leaflet',-.887,-.151,1.124)
    q.ins('Tutorial • desktop PC',.427,.091,1.118,pi,.888)
    q.ins('Maths | pencil cup',.842,-.06,1.119)
    taskchair(q,.683,.843,0,'tInk')
    q.ins('Maths | marked notebook',1.596,-.049,.802,.149)
def advice():
    f=floor(1)
    g.group(LOUNGE+'02 Front bay / advice and welcome')
    f.b('West return',6.091,3.338,1.636,.153,6.248,3.273,WHITE)
    f.b('Lift recess',7.178,4.604,1.632,2.272,3.071,3.262,WHITE)
    f.b('Lift return',7.132,1.678,1.651,2.282,2.852,3.291,WHITE)
    q=f.at(8.251,6.951,-T)
    q.wall(-3.882,6.711,0,.0,3.261,WHITE,[(0,1.911,2.281)])
    frame(q,0,0,1.153,1.936,.188,2.327,.077,SEAL,.004,'Foyer',False)
    signs(q.at(y=-.116),ONE,0,2.186,2.531,SEAL,.169)
    a=q.at(0,.112,pi)
    signs(a,'Meeting rooms   /   Stairs',0,2.083,2.527,SEAL,.119)
    q.b('Threshold',0,0,.014,1.854,.184,.036,METAL)
    q.b('Cased end',1.561,-1.181,1.636,1.656,2.118,3.258,WHITE)
    wood(f,8.322,13.629,.276,7.691)
    f.b('Carpet',10.989,9.232,-.014,5.411,3.144,.047,GREY)
    f.b('Ceiling',9.899,5.493,3.254,7.489,10.717,.121,WHITE)
    # The low desk faces the landing return. A clerestory and desk cluster
    # behind it give a second depth beyond the visitor side of the counter.
    deskfront(f.at(10.475,6.546,-T))
    q=f.at(8.345,7.963)
    q.b('Staff screen',1.401,0,.501,2.653,.061,.968,'adDawn')
    frame(q,1.377,.0,1.595,2.739,.084,3.19,.048,SEAL,.003)
    q.b('Glass',1.387,0,2.094,2.701,.025,2.161,'clearPane')
    for t in (.691,1.366,2.021):q.b('Mullion',t,0,2.081,.031,.073,2.158,SEAL)
    q.b('Bar',1.367,.0,1.016,2.714,.104,.067,TIMBER)
    for i in range(29):
        q.b('Dot',.074+.091*i,-.019,1.535,.043,.021,.036,'suPaper')
    for j in range(2):
        a=f.at(10.021+.015*j,8.836+1.261*j)
        desk(a,0,0,2.308,.56,.767,TIMBER,'suSteel')
        for k in(-1,1):
            a.ins('Tutorial • desktop PC',.581*k,-.043,.772,pi,.846)
            taskchair(a,.578*k,.506,.069*k,'tInk',.921)
    notice(f.at(10.364,10.783),'Advice team',2.863,233,SEAL)
    q=f.at(13.583,6.038,-T)
    q.b('Panel',0,-.029,1.809,1.218,.065,2.613,SEAL)
    q.txt('STUDENTS’',0,-.072,2.318,.174)
    q.txt('UNION',0,-.072,2.101,.19)
    q.txt('UCL',0,-.072,1.873,.168,'adOrchid')
    for j in range(7):
        x=-.409+.119*j
        q.b('Ribbon',x,-.071,1.242,.064,.022,.637-.45*abs(x),'adDusk')
    for y in (1.492,4.476,7.463,10.447):
        radiator(f.at(13.569,y,-T),0,1.195)
        a=f.at(13.551,y,-T)
        a.b('Roller',0,-.069,2.963,1.454,.183,.113,'suPearl')
    for x in (11.149,13.348):f.b('Corner trim',x,.305,1.59,.069,.069,3.177,WHITE)
    q=f.at(8.342,2.923,T)
    graphic(q.at(z=1.743),5.018,2.776,'adDawn',AUBERGINE,'adOrchid')
    wing(q.at(.329,-.043),2.777,AUBERGINE,4)
    q.b('Sign back',.179,-.059,2.047,2.651,.072,.666,SEAL)
    q.txt('Welcome',.179,-.103,2.147,.26)
    q.txt('Students’ Union UCL',.179,-.103,1.909,.116,'adOrchid')
    f.ins('SU25 | low table',9.731,3.376)
    f.ins('Maths | journal',9.757,3.349,.515,.397,.881)
    f.ins('SU25 | low drum',9.362,4.261)
    f.ins('Maths | pot plant',8.832,.846)
    # A loose group of three chairs in the corner bay.
    f.ins('SU25 | low table',12.186,2.166)
    f.ins('Maths | mug',12.053,2.251,.515,.677)
    f.ins('Maths | marked notebook',12.335,2.209,.517,.211)
    seat(f,12.89,2.832,-.911,'adLagoon')
    seat(f,11.462,2.012,1.766,AUBERGINE)
    seat(f,12.485,1.298,3.411,FIRE)
    f.ins('Maths | pot plant',12.022,-.058)
    leaflet(f.at(8.561,5.314,T))
    pendant(f.at(12.083,2.276))
    pendant(f.at(10.01,6.99),4)
    for j in range(4):
        y=1.512+j*2.481
        for x in (9.579,12.362):
            bar(f,x,y,3.081,2.562,.232*(-1)**j)
            f.light('Advice | linear lighting',x,y,2.896,61.,2.438,2.063)
    f.light('Advice | Gordon Street',12.211,.247,2.043,111.,2.141,1.889,(10.846,4.736,.575),(.792,.881,1.))
    for y in(2.201,7.794):
        f.light('Advice | return window',13.429,y,1.934,104.,3.691,1.979,(9.316,y,.911),(.79,.853,1.))
def interviews():
    g.group(LOUNGE+'03 Rear wing / visitor waiting area')
    f=floor(1)
    # Four closed, unsigned-with-names interview rooms. Only reception and
    # seating are modelled beyond the doors of the general circulation.
    f.wall(-.518,12.254,19.938,0,3.261,WHITE,[(7.18,1.79,2.296)])
    q=f.at(7.18,19.938)
    signs(q.at(y=-.126),'Meeting rooms',0,2.02,2.508,SEAL,.154)
    frame(q,0,.0,1.168,1.904,.192,2.36,.085,SEAL,.002,'Opening',False)
    f.b('Carpet',5.858,21.234,-.021,12.851,2.682,.074,GREY)
    f.b('Soffit',5.836,21.192,3.247,12.803,2.827,.151,WHITE)
    f.b('Rear wall',5.813,22.562,1.637,12.912,.132,3.269,'adDawn')
    for j,x in enumerate((.983,3.979,7.044,10.285)):
        a=f.at(x,22.423)
        a.b('Door',0,0,1.119,1.066,.079,2.253,'suAsh')
        frame(a,.0,.0,1.141,1.163,.137,2.271,.068,'suTobacco',.003,'Stile',False)
        a.b('Kick',0,-.047,.141,1.014,.017,.22,METAL)
        a.b('Handle plate',.378,-.06,1.078,.091,.035,.311,METAL)
        a.rod('Lever',(.384,-.103,1.121),(.212,-.103,1.121),.017,CHROME)
        roomid(a.at(.891),str(j+1),'Meeting room',.403,.342,1.671,SEAL)
        a.b('Wall light',-.899,-.063,1.999,.164,.177,.379,'suOpal')
        if j==1:clock(a.at(-.041),2.641,.167)
        x0=x-.114
        bar(f,x0,21.113,3.006,1.974,.0)
        f.light('Advice | waiting area',x,21.22,2.814,68.,2.573,2.041)
    for x,w in ((2.89,3.415),(10.249,2.282)):
        q=f.at(x,20.09,pi)
        wing(q,w,'adDusk',round(w/.694))
        graphic(q.at(z=1.922),w+.165,1.716,'suPaper','adOrchid',AUBERGINE)
    for x in(-.012,5.928,11.877):f.ins('Maths | pot plant',x,20.528)
    leaflet(f.at(5.214,20.287,pi))
def social():
    f=floor(2);g.group(SOCIAL+'02 Shared resources and voluntary work')
    f.b('Wall',1.089,3.422,1.659,.167,6.488,3.327,WHITE)
    f.b('Wall',3.605,6.537,1.672,5.114,.162,3.318,WHITE)
    f.b('Wall',10.961,6.537,1.648,5.489,.162,3.273,WHITE)
    f.b('Wall',8.287,8.816,1.629,.145,4.562,3.292,WHITE)
    f.b('Meeting area',10.929,8.394,1.642,5.414,3.677,3.284,'suPearl')
    f.b('Ceiling',7.429,3.451,3.289,12.466,6.453,.188,WHITE)
    f.b('Header',7.157,6.561,2.764,2.239,.237,.961,WHITE)
    p=f.at(7.179,6.558,pi)
    signs(p.at(y=-.148),'Volunteering',0,2.731,2.617,JADE,.178)
    frame(p,0,0,1.184,2.171,.227,2.388,.079,JADE,.004,'Welcome opening',False)
    p.b('Threshold',0,0,.024,2.063,.219,.034,METAL)
    q=f.at(6.191,8.466,T)
    notice(q,'Student Social Action',2.277,24,JADE)
    q=f.at(8.167,8.927,-T)
    roomid(q,'02','Staff office',.586,.353,1.636,JADE)
    q.b('Door',0,.034,1.116,1.146,.105,2.227,'suAsh')
    frame(q,0,.0,1.131,1.233,.145,2.292,.081,CASE,.005,'Portal',False)
    q.b('Lever',.414,-.097,1.057,.154,.096,.026,METAL)
    wood(f,1.18,13.664,.282,6.474)
    q=f.at(13.576,3.637,-T)
    graphic(q.at(z=1.634),5.407,3.021,WHITE,MINT,'adMint')
    q.b('Band',0,-.058,1.93,3.676,.066,.844,JADE)
    q.txt('Students’ Union UCL',0,-.107,2.168,.131,MINT)
    q.txt('Volunteering',0,-.107,1.847,.322,'adPaper')
    q.b('Low cabinet',0,-.267,.427,4.774,.456,.787,'suBeech')
    for j in range(9):
        x=(j-4)*.522
        q.b('Drawer',x,-.499,.428,.514,.043,.756,TIMBER)
        q.b('Pull',x,-.524,.617,.091,.028,.031,METAL)
    for x in (-1.249,-.79,1.237):q.ins('SU25 | welcome leaflet',x,-.261,.824)
    q.ins('Maths | pot plant',1.896,-.256,.829,0,.529)
    q=f.at(1.201,3.347,T)
    graphic(q.at(z=1.644),5.713,2.978,'suPaper',MINT,JADE)
    q.b('Tall cabinet',0,-.219,1.206,4.961,.427,2.305,TIMBER)
    q.b('Inset',0,-.444,1.044,4.896,.031,1.801,BLACK)
    for x in range(10):q.b('Divider',.541*(x-4.5),-.492,1.04,.022,.216,1.848,'suAsh')
    r=Random(433)
    for k in range(5):
        z=.174+k*.437
        q.b('Adjustable shelf',0,-.517,z,4.904,.237,.029,'suAsh')
        if k==4:continue
        for j in range(9):
            x=.541*(j-4)
            if r.random()<.24:
                q.b('Box',x,-.533,z+.145,.437,.194,.245,'suCloud')
                q.b('Ticket',x,-.636,z+.142,.117,.019,.043,SNOW)
            elif r.random()<.287:q.ins('Tutorial • stack of books',x,-.544,z+.038,0,.681)
            else:
                for m in range(r.randint(3,6)):
                    c=(JADE,'suCloud','adPeach',SNOW,'mpSlate')[r.randint(0,4)]
                    q.b('Folder',x-.214+m*.078,-.516,z+.172,.071,.211,.318,c)
                    q.b('Tab',x-.214+m*.078,-.633,z+.238,.046,.024,.039,'suPaper')
    q.b('Sign',0,-.482,2.176,4.794,.079,.311,JADE)
    q.txt('Shared resources',0,-.532,2.171,.149,SNOW)
    photocopier(f.at(3.074,6.441))
    f.txt('print@UCL',3.158,6.441,1.677,.153,JADE)
    f.ins('Maths | pot plant',4.151,6.015,.0,0,.731)
    a=f.at(4.993,6.406)
    notice(a,'Events',1.461,25,JADE)
    notice(f.at(10.109,6.411),'Volunteer in London',2.739,26,JADE)
    for x in (4.727,7.865):radiator(f.at(x,.302,pi),.0,1.144)
    f.ins('Maths | pot plant',1.927,1.042)
    g.group(SOCIAL+'03 Volunteer welcome and group seating')
    # The published layout pairs one large shared table by the windows with
    # a low sofa group in the corner bay and lockers opposite.
    q=f.at(6.277,2.364)
    q.b('Top',0,0,.749,3.294,1.302,.076,'suBirch',.006)
    q.b('Apron',0,.0,.682,3.173,.196,.089,BLACK)
    for s in(-1,1):
        q.b('Foot',1.321*s,0,.071,.083,1.121,.091,BLACK,.004)
        q.b('Stem',1.321*s,0,.376,.091,.241,.692,BLACK,.004)
        q.b('Recess',s*.754,0,.794,.327,.181,.012,BLACK)
        q.b('Lid',s*.754,0,.801,.311,.166,.009,METAL)
        for j in range(4):
            seat(q,.781*(j-1.5),s*.922+.031*sin(j),pi if s<0 else 0.,('mpFelt','adLagoon',FIRE,'mpFelt')[(j+int(s))%4])
    for j in range(3):
        t=(j-1)*.937
        if j%2:q.ins('Maths | journal',t,-.425,.792,.16)
        else:q.ins('Maths | marked notebook',t,.386,.788,pi+.339*j)
    q.ins('Maths | water bottle',-.516,-.136,.798)
    q.ins('Maths | pencil cup',.261,.117,.796)
    q.ins('SU25 | welcome leaflet',-1.376,-.031,.788)
    q.ins('Maths | backpack',-1.345,-.31,.026,.159)
    a=f.at(11.989,.487,pi)
    wing(a,2.419,'adLagoon')
    q=f.at(10.816,2.634)
    q.ins('SU25 | low table',0,0)
    q.ins('Maths | journal',0,.064,.523,.674,.914)
    q.ins('Maths | mug',.267,-.225,.517)
    seat(q,1.241,.094,-T,FIRE)
    seat(q,.366,1.135,-.339,AUBERGINE)
    seat(q,-.931,-.433,2.154,'suMango')
    f.ins('Maths | pot plant',9.186,.951,.024)
    f.ins('Maths | pot plant',12.322,5.866,.023)
    leaflet(f.at(8.887,6.201))
    # Alternating LED direction and a low pendant cluster at the large table.
    pendant(f.at(6.237,2.346),7)
    pendant(f.at(10.923,2.584),4)
    for i in range(4):
        for j in range(2):
            x=2.975+2.863*i;y=1.832+j*3.101
            bar(f,x,y,3.076,2.907,.287 if (i+j)%2 else -.287)
            f.light(TWO+' | shared tables',x,y,2.892,69.,2.61,2.443)
    for x in (4.741,7.812,12.239):
        f.light(TWO+' | sashes',x,.479,1.933,82.,1.659,1.543,(x,3.739,.761),(.744,.822,1.))
def project_room():
    f=floor(2)
    g.group(SOCIAL+'04 Social Impact / collaboration area')
    f.b('Return wall',10.947,14.397,1.636,5.383,.191,3.279,WHITE)
    f.b('Soffit',11.023,12.564,3.217,5.524,3.716,.165,WHITE)
    f.b('Accent carpet',11.059,12.566,-.024,5.422,3.577,.073,GREY)
    q=f.at(8.293,12.478,-T)
    frame(q,.0,.0,1.169,1.961,.211,2.372,.074,JADE,.003,'Portal',False)
    q.b('Sill',0,.0,.016,1.881,.231,.031,METAL)
    signs(q.at(y=-.112),'Social Impact',0,2.037,2.554,JADE,.154)
    a=f.at(10.985,14.252)
    graphic(a.at(z=1.621),4.799,2.944,'suPearl',MINT,JADE)
    a.b('Display',0,-.083,1.732,2.067,.103,1.165,BLACK,.009)
    a.b('Active',0,-.141,1.737,1.932,.019,1.043,'mpHague')
    a.txt('Social impact',0,-.162,1.923,.181)
    a.txt('Student-led volunteering',0,-.162,1.666,.122,MINT)
    a.txt('UCL',.741,-.163,1.357,.086,SNOW)
    q=f.at(10.762,10.996,pi)
    wing(q,3.327,'adLagoon',4)
    q.b('Panel',0,-.067,2.074,3.192,.062,1.391,'suPaper')
    q.b('Rim',0,-.012,2.074,3.238,.067,1.439,BLACK)
    q.txt('Ideas',.978,-.103,2.552,.199,JADE)
    for j in range(3):
        for k in range(6):
            x=(k-2.5)*.414+.083*sin(j+k)
            z=1.616+j*.269+.034*sin(k-j)
            if k==3 and j==2:continue
            q.b('Card',x,-.109,z,.203,.012,.167,(GOLDEN,FIRE,MINT,'adOrchid')[(k+j)%4])
            for t in range(3):q.b('Ink',x,-.122,z+.046-t*.033,.129-.016*t,.006,.011,BLACK)
    for i,x in enumerate((10.384,11.706)):
        f.ins('SU25 | low table',x,12.396,.027)
        f.ins('Maths | mug',x-.211,12.357,.54)
        if i:f.ins('Maths | journal',x+.087,12.42,.541,.448)
    seat(f,9.654,13.257,.674,'suMango')
    seat(f,12.452,12.915,-.793,FIRE)
    f.ins('Maths | pot plant',13.076,11.398,.016)
    radiator(f.at(13.541,13.44,-T),0,1.319)
    for i in(-1,1):
        x=11.022+1.151*i
        bar(f,x,12.674,3.047,2.031,-i*.254)
        f.light('Social Impact | breakout',x,12.517,2.952,85.,2.143,2.379)
    f.light('Social Impact | sash',13.376,13.328,2.197,49.,1.152,1.27,(10.451,11.965,.614),(.761,.892,1.))
def views():
    for i in(1,2):
        arr=(
            (1740,'First floor / stair lobby',(2.671,12.032,1.562),(6.918,12.622,1.533),18.727),
            (1741,'Reception from the entrance',(7.253,7.105,1.628),(10.668,6.567,1.413),18.951),
            (1742,'Low desk and printed information',(8.709,7.061,1.528),(10.455,6.154,1.213),21.391),
            (1743,'Waiting area',(9.361,5.681,1.589),(11.729,2.241,1.132),20.333),
            (1744,'From the window seat',(12.554,.772,1.487),(9.246,4.133,1.286),19.782),
            (1745,'Gordon Street bay',(10.142,4.312,1.572),(12.131,.833,1.212),21.62),
            (1746,'Visitor corridor',(7.153,9.891,1.671),(7.273,17.238,1.557),24.73),
            (1747,'Waiting area by the consultation suite',(7.178,20.701,1.558),(10.102,21.703,1.351),20.745),
            (1748,'Public side of the four meeting rooms',(11.715,21.296,1.58),(6.313,21.301,1.34),20.35),
            (1749,'Visitor seating and publications',(.762,21.812,1.612),(4.176,20.349,1.151),24.334)
        ) if i==1 else (
            (1750,'Second floor / lift lobby',(2.672,13.553,1.584),(6.751,12.539,1.595),18.531),
            (1751,'Public welcome and shared worktable',(7.179,6.973,1.631),(7.722,1.244,1.184),17.83),
            (1752,'Student led projects',(3.885,4.954,1.647),(7.876,2.141,1.202),21.819),
            (1753,'Resources and desk power',(8.632,2.476,1.271),(4.796,2.327,1.093),22.965),
            (1754,'Shared library',(4.761,4.346,1.639),(1.452,3.551,1.414),17.642),
            (1755,'Corner lounge',(8.837,4.554,1.659),(12.196,2.979,1.234),17.449),
            (1756,'Return from the bay',(12.672,.799,1.614),(8.963,4.235,1.171),18.516),
            (1757,'Social Impact',(7.361,12.374,1.655),(11.513,12.46,1.153),19.468),
            (1758,'Collaboration area',(8.873,11.682,1.518),(11.041,13.726,1.221),17.143),
            (1759,'Session board',(11.868,13.814,1.685),(10.493,11.168,1.472),21.351)
        )
        for j,t,u,v,l in arr:cam(floor(i),j,title(i)+' | '+t,u,v,l,.029,-.308)
def walks():
    # Join the same stair curves that serve Phineas and the mathematics floors.
    entry=su.to_three()[:9]+su.union_stairs(0)
    root=M.at(z=G)
    turn=[(4.193,13.176),(4.527,12.866),(4.916,12.733),(5.789,12.747),(6.478,12.743)]
    def w(i,t,p):floor(i).walk(t,[(x,y,.017)for x,y in p])
    c1=[(6.867,12.493),(7.147,11.988),(7.169,8.076),(7.251,7.485),(7.611,7.116),(8.461,6.985),(9.299,6.863)]
    root.walk(ONE+' | Gordon Street to reception',entry+[(x,y,H+.017)for x,y in turn+c1])
    w(1,ONE+' | visitor seating by the corner bay',[c1[-1],(9.253,6.107),(9.411,5.471),(9.679,4.978),(9.928,4.533),(10.056,4.134),(10.311,3.819),(10.962,3.594),(11.074,3.199),(11.439,2.914)])
    w(1,ONE+' | waiting area and meeting room doors',[c1[-1],(8.344,6.936),(7.853,6.983),(7.447,7.199),(7.233,7.627),(7.174,8.477),(7.174,19.489),(7.148,20.426),(6.879,20.908),(6.418,21.137),(5.992,21.235),(3.489,21.267),(1.943,21.305)])
    root.walk(TWO+' | one flight from the Advice Service',[entry[-1]]+su._turn(1)+su.union_stairs(1))
    w(2,TWO+' | shared resources and briefing table',[(4.246,13.823)]+turn+[(6.814,12.552),(7.092,12.121),(7.135,11.438),(7.168,7.126),(7.156,5.532),(6.816,4.995),(6.262,4.666),(4.215,4.381),(3.852,4.175),(3.637,3.694),(3.587,2.684)])
    w(2,TWO+' | between the tables and the corner bay',[(6.242,4.537),(7.311,4.638),(8.282,4.556),(8.741,4.299),(8.992,3.844),(9.302,3.351),(9.811,3.106),(10.164,3.036)])
    w(2,TWO+' | Social Impact and volunteering sessions',[(4.246,13.823)]+turn+[(7.752,12.653),(8.473,12.486),(9.151,12.455),(9.413,12.444),(9.663,12.536)])
def build():
    kit()
    for i in (1,2):
        g.group(zone(i)+'01 Landing and visitors')
        doors(floor(i),i)
    advice()
    interviews()
    social()
    project_room()
    finish()
    views();walks()
def finish():
    for i in(1,2):
        g.group(zone(i)+'05 Lighting, notices and small fittings')
        f=floor(i)
        for x,y in (((7.242,10.839),(7.256,16.621),(10.747,5.479),(11.901,8.261),(5.01,21.604)) if i==1 else ((7.268,10.437),(7.267,17.471),(3.737,3.313),(8.876,4.812),(11.539,13.782))):
            f.col('Sensor rim',x,y,3.153,.098,.078,'suPaper',17)
            f.col('Housing',x,y,3.111,.088,.027,METAL,17)
            f.col('Face',x,y,3.088,.072,.024,SNOW,17,.083)
            f.col('Indicator',x,y+.053,3.072,.007,.009,'mpBell',6)
        for x,y in ( [(8.912,4.115),(12.364,7.444),(8.146,21.19)] if i==1 else [(10.82,11.663),(3.991,2.315),(11.554,3.257)] ):
            f.b('Air diffuser',x,y,3.159,.416,.298,.052,SNOW)
            for j in range(9):f.b('Slot',x,y+.026*(j-4),3.131,.364,.012,.009,'suSteel')
        # Hand-height details. The plates are original graphics.
        for x,y,t in ((6.184,14.259,T),(6.177,10.259,T),(8.234,14.091,-T),(8.234,11.191,-T)):
            switch(f.at(x,y,t),0,1.117,SNOW)
        q=f.at(8.137,16.84,-T)
        q.b('Service plate',0,-.032,1.594,.426,.067,.489,tint(i))
        q.txt('LEVEL',0,-.068,1.731,.087)
        q.txt(str(i),0,-.068,1.509,.277)
        for j in(0,1):
            # Roller blinds inside rather than painted-on dark glass.
            u=FRONT+(.486 if j else -.49)
            f.rod('Cord',(u,-.296,2.842),(u,-.296,1.441),.0035,BLACK,5)
            f.col('Toggle',u,-.296,1.405,.014,.067,WHITE,6)
        for n in(-1,1):
            a=f.at(FRONT+.901*n,.184,n*(-.61)+pi)
            a.b('Splayed trim',0,0,1.893,.053,.052,2.268,'suPaper',.003)
        # Sloping bracket and lamp in the lateral visitor entrance.
        a=f.at(5.826,12.758,-T)
        for n in(-1,1):
            a.b('Stair door kick',n*1.087,0,.124,.121,.292,.194,'suAsh')
        for k in range(2):a.b('Accent',0,-.043,2.677+.019*k,2.281,.161,.016,METAL)
    g.group(LOUNGE+'06 Public information')
    f=floor(1)
    a=f.at(8.349,5.334,T)
    a.b('Panel',0,-.026,1.949,.846,.053,.931,SNOW)
    a.b('Border',0,.001,1.952,.881,.041,.97,SEAL)
    a.txt('Advice Service',0,-.057,2.256,.091,SEAL)
    for j,label in enumerate(('Academic','Housing','Money','Employment')):
        a.b('Dot',-.292,-.059,2.088-.133*j,.031,.009,.047,(MINT,AUBERGINE,'adPeach','suMango')[j])
        a.txt(label,.041,-.061,2.086-.133*j,.079,BLACK)
    a=f.at(.158,21.294,T)
    graphic(a.at(z=1.655),2.018,1.98,'adOrchid','adDusk',SEAL)
    a.b('Plaque',0,-.084,1.691,1.328,.101,.723,SEAL)
    a.txt('Students’ Union',0,-.147,1.793,.126)
    a.txt('UCL',0,-.146,1.554,.197)
    f.b('End wall',12.234,21.289,1.644,.184,2.718,3.295,WHITE)
    a=f.at(12.154,21.311,-T)
    a.b('Mount',0,-.054,1.624,1.29,.095,.831,'suBirch')
    a.b('Card',0,-.111,1.624,1.192,.033,.728,SEAL)
    a.txt('Advice',0,-.132,1.735,.195)
    a.txt('Service',0,-.131,1.518,.198)
    for j in(-1,1):
        p=f.at(10.38+.741*j,10.181)
        p.ins('Maths | pencil cup',0,0,.79)
    f.ins('Maths | backpack',8.735,1.792,.024,.313)
    g.group(SOCIAL+'05 Shared desk fittings')
    f=floor(2)
    # Behind the worktable are small hooks, a low shelf and exercise books.
    p=f.at(6.182,.319,pi)
    p.b('Board',0,0,1.679,1.254,.059,1.411,'adPaper')
    frame(p,0,-.013,1.679,1.302,.098,1.466,.041,TIMBER)
    p.txt('Volunteer',0,-.048,2.209,.151,JADE)
    for i in range(10):
        a=p.at(0,-.047,z=1.579)
        r=.377;t=tau*i/10
        a.rod('Diagram',(0,0,0),(.381*cos(t),0,.381*sin(t)),.008,AUBERGINE,5)
        a.rod('Mark',(r*cos(t),.0,r*sin(t)),(r*cos(t),-.011,r*sin(t)),.053,JADE if i%2 else MINT,11)
    q=f.at(12.364,6.395)
    q.b('Shelving',0,-.126,.393,1.294,.321,.776,TIMBER)
    for j in(-1,1):
        q.b('Door',.318*j,-.301,.447,.623,.063,.681,'suBeech')
        q.b('Handle',.092*j,-.352,.521,.038,.052,.086,'suBrass')
    q.ins('Tutorial • stack of books',-.217,-.177,.784,.153,.885)
    q.ins('SU25 | welcome leaflet',.222,-.182,.774)
    clock(q.at(y=-.079),2.036,.19)
    q=f.at(10.099,14.179)
    q.b('Duct',.836,-.063,.318,4.103,.153,.181,WHITE)
    for x in (-.451,.961,2.171):switch(q.at(x,-.152),0,.341,SNOW)
    # Leaflet rack by Social Impact.
    leaflet(f.at(9.341,13.966))
def landing(f,i):
    # The existing Union lobby gets an acoustic ceiling, a pair of framed
    # signs facing the landing, wall-mounted information and a shadow reveal.
    m=tint(i)
    p=f.at(5.108,10.931,pi)
    p.b('Backing',0,-.033,1.569,1.311,.074,1.612,'suPearl',.011)
    p.b('Border',0,.006,1.565,1.366,.046,1.663,TIMBER,.007)
    p.b('Direction',0,-.08,1.982,1.207,.027,.679,m)
    p.txt('Students’ Union',0,-.098,2.178,.104)
    p.txt('UCL',.398,-.098,1.921,.171)
    p.txt('0'+str(i),-.342,-.098,1.907,.391)
    for j,label in enumerate((('<  Advice Service','<  Meeting rooms','Stairs  >') if i==1 else ('<  Volunteering','<  Social Impact','Stairs  >'))):
        p.txt(label,0,-.076,1.494-.188*j,.102,m)
    p.b('Line',0,-.073,.91,1.087,.012,.027,MINT)
    # Vision slots, handles and corner guards, on the landing side only.
    v=f.at(3.146,11.121,pi)
    for n in (-1,1):
        v.b('Edge seal',n*1.009,-.008,1.177,.037,.047,2.362,'suAsh')
        v.b('Skirt guard',n*.511,-.007,.118,.974,.021,.208,METAL)
        v.rod('Handle',(n*.153,-.083,.902),(n*.153,-.083,1.293),.017,METAL,10)
        frame(v,n*.481,.016,1.592,.483,.061,.794,.043,'suAsh',.004)
        for z in(.943,1.254):v.rod('Mount',(n*.153,-.081,z),(n*.153,.019,z),.012,METAL,8)
    v.b('Seal',0,-.01,1.184,.017,.024,2.33,BLACK)
    v.b('Skirting',2.028,.166,.101,1.959,.053,.202,TIMBER)
    v.b('Skirting',-1.911,.166,.101,1.811,.053,.202,TIMBER)
    f.b('Stair lining',6.004,12.751,2.862,.393,2.203,.651,WHITE)
    # Shadow lines around a 600 mm suspended ceiling and a pair of recessed
    # downlights. Leave the existing central luminaire and footway untouched.
    f.b('Grid backing',3.096,12.562,3.328,5.954,3.239,.117,'suSteel')
    for j in range(10):
        for k in range(5):
            x=.452+.59*j;y=11.264+.65*k
            f.b('Tile',x,y,3.263,.584,.644,.064,'suPaper')
    for y in(11.749,13.719):
        f.col('LED ring',5.169,y,3.211,.103,.053,METAL,16)
        f.col('Recessed lamp',5.169,y,3.186,.083,.015,'mpGlow',16)
    f.light(title(i)+' | stair and portal',5.08,12.746,3.149,49.,1.318,2.371)
    a=f.at(5.535,13.865,T)
    a.b('Corner guard',0,0,.738,.158,.329,1.503,'suAsh')
    f.b('Portal heel',5.991,11.669,1.196,.276,.206,2.401,WHITE)
    f.b('Portal heel',5.991,13.833,1.196,.276,.206,2.401,WHITE)
    a=f.at(5.803,12.759,-T)
    a.txt('25    GORDON  STREET     /     0'+str(i),0,-.005,2.954,.111,m)
    a.b('Rule',0,-.005,2.829,1.864,.011,.017,m)
