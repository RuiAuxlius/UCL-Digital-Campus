"""East Library, desks, power and borrowing terminals on the skew west grid.
The public library is a study and collection point. It holds no book stacks.
"""
from mg import *
from mg_atrium import stair,stairpts
ZONE='44 Marshgate / 01 East Library / '
LOW=F.at(LIB.x,LIB.y,LIB.a,K[2])
HIGH=LOW.at(z=K[3]-K[2])
SL=8.349
def kit():
    # Hooded single study desks at the atrium and perimeter.
    with g.prototype('East | quiet carrel'):
        q=O
        q.b('Top',0,0,.736,1.323,.826,.053,P,.008)
        q.b('Front',0,.399,.418,1.322,.073,.828,'uBirch')
        for s in(-1,1):
            q.b('Side',s*.686,-.084,.743,.047,1.091,1.488,M,.009)
            q.b('Feet',s*.681,-.079,.036,.071,1.064,.066,B)
        q.b('Back',0,.364,1.142,1.33,.085,.794,'uSaffron',.011)
        q.b('Visor',0,.204,1.528,1.42,.471,.051,'uMaple',.007)
        q.b('LED',0,.063,1.489,1.238,.039,.029,'uOpal')
        q.b('Power rail',0,.275,.861,1.295,.066,.182,'uSteelBlue')
        for s in(-1,1):
            q.b('Socket',s*.373,.231,.867,.132,.031,.082,P)
            for j in(-1,1):q.b('Outlet',s*.373+.024*j,.211,.872,.015,.011,.029,I)
        q.b('Shelf',.0,.037,.342,1.275,.394,.041,'uBirch')
        q.b('Trim',.0,-.394,.723,1.264,.042,.032,'uSteel')
    with g.prototype('East | cantilever'):
        q=O
        q.b('Seat',0,0,.466,.459,.446,.061,'uSmoke',.024)
        q.b('Back',0,.232,.731,.452,.059,.452,'uBlack',.022)
        for i in range(12):q.b('Mesh',0,.198,.556+.029*i,.421,.022,.008,'uPowder')
        for s in(-1,1):
            x=s*.241
            q.path('Chrome',[(x,.188,.04),(x,-.176,.04),(x,-.222,.074),(x,-.202,.432),(x,.109,.497),(x,.229,.768)],.017,J)
            q.path('Arm',[(x,-.176,.429),(x,-.072,.649),(x,.192,.653)],.013,'uSteel')
            q.b('Pad',x,.019,.676,.052,.313,.046,B,.008)
        q.b('Crossbar',0,.178,.043,.493,.037,.041,J)
    with g.prototype('East | quiet booth'):
        q=O
        for s in(-1,1):
            q.b('Side',s*.529,0,.723,.077,1.167,1.421,'uKelp',.036)
            q.b('Lining',s*.484,0,.721,.031,1.081,1.368,'uCoal',.014)
        q.b('Back',0,.519,.756,1.055,.133,1.373,'uKelp',.033)
        q.b('Headrest',0,.423,1.132,.972,.117,.432,'uSteelBlue',.025)
        q.b('Bench',0,.161,.416,.969,.648,.149,'uSmoke',.037)
        q.b('Plinth',0,.218,.197,.96,.537,.381,'uCoal')
        q.b('Table',.213,-.306,.743,.525,.399,.043,B,.007)
        q.col('Post',.414,-.281,.362,.028,.712,J,8)
    with g.prototype('East | MFD'):
        q=O
        q.b('Body',0,0,.52,.696,.739,.961,'uPaper',.021)
        q.b('Track',0,-.036,1.134,.707,.607,.279,B,.016)
        q.b('Scanner',0,0,1.314,.728,.744,.102,'uPowder',.02)
        q.b('Feeder',-.068,.007,1.4,.576,.717,.096,P,.017)
        q.b('Panel',.124,-.362,1.209,.292,.094,.214,B,.011)
        q.b('Screen',.124,-.414,1.211,.262,.013,.176,'screenBlue')
        for j in range(4):
            q.b('Drawer',0,-.371,.196+.19*j,.659,.028,.176,'uMatt')
            q.b('Tab',0,-.389,.231+.19*j,.178,.016,.021,'uPowder')
def lower_shell():
    g.group(ZONE+'02 Reception and entrance')
    q=LOW
    # Entrance alignment by the route from the escalator. Depth and desk
    # arrangement inferred from the UCL and AccessAble photographic guides.
    q.wall(-7.41,5.186,3.414,0,3.763,M,[(-3.122,3.24,3.233)],.228)
    p=q.at(-3.122,3.403)
    shopfront(p,3.333,3.248,[(0,2.158,2.733)],B,1.086,.047,.091)
    door(p,2.158,2.734,True,True)
    # Black half disc, occupying the concrete reveal to the right of the glass.
    p=q.at(-1.503,3.287)
    pts=[(0,1.683+1.298*cos(pi*j/36))for j in range(37)]
    p.shape('Roundel',[(1.293*sin(j*pi/36),h)for j,(_,h)in enumerate(pts)],-.049,-.006,I)
    g.label('Library','Library',p.p(.514,-.061,1.704),.403,P,(T,T,p.a),extrude=.004)
    p=q.at(2.682,3.259)
    for j,title in enumerate(('Library','Project Space','Design Studio')):
        p.txt(title,0,-.031,2.052-j*.233,.176,I,.003)
    p=q.at(-7.348,1.833,T)
    p.b('Lobby',0,.021,1.879,3.377,.218,3.762,M)
    p=q.at(-.566,.577)
    boarding(p,12.113,5.481,3.563,M)
    for j in(-1,1):pendant(q.at(-3.121,1.691+j*1.123),4.377,3.394,.091)
    q.light('Library | lobby',-3.157,1.819,3.212,123.,4.231,3.188)
    # A staffed help point and lowered section, rear collection trays and
    # three combined printers. No permanent shelves for holding collections.
    q.slab('Floor finish',-13.519,5.257,3.521,20.031,-.069,.012,'uWalnut')
    plank(q.at(-5.087,7.225),16.863,7.411)
    q.light('Library | welcome',-1.821,-.181,3.172,86.,3.664,2.412,(-1.423,3.443,1.341))
    wall=q.at(4.963,11.959,-T)
    wall.b('Service wall',0,.133,1.855,16.903,.233,3.716,M)
    wall.b('Inner lining',0,-.038,1.224,7.674,.132,2.449,B)
    r=q.at(1.474,9.243,-T)
    r.b('Counter',0,0,.546,7.073,.864,1.092,'uMaple',.009)
    r.b('Skirt',0,-.369,.07,6.981,.171,.137,'uMalt')
    r.b('Cap',0,0,1.092,7.109,.912,.033,'uBirch',.005)
    r.b('Low return',-4.201,0,.411,1.381,.841,.811,M,.008)
    r.b('Low top',-4.201,0,.832,1.413,.912,.041,'uBirch')
    r.txt('Hello',2.552,-.442,.671,.349,I)
    for i in(-1,0,1):
        r.ins('Tutorial • desktop PC',i*1.937,.111,1.106,pi,s=.803)
        r.ins('Tutorial • chair tInk',i*1.937,1.277,.012)
        for j in range(2):
            r.b('Card',i*1.937+.571,-.162-.089*j,1.216+.047*j,.173,.021,.216+.096*j,P)
            r.b('Mark',i*1.937+.571,-.176-.089*j,1.257+.047*j,.116,.012,.035,'uGreen')
    for i in range(3):
        for j in range(7):
            wall.b('Pickup shelf',i*1.157+.682,-.187,.291+.281*j,1.107,.297,.037,'uBirch')
            if j<5 and (i+j)%2:wall.ins('Tutorial • stack of books',i*1.157+.696,-.211,.312+.281*j)
    for i in range(3):
        a=q.at(4.273,15.713+i*1.023,-T);a.ins('East | MFD',0,0,.016)
    wall.txt('Print    /    Scan',-4.894,-.151,2.524,.181,I)
    q.b('Barrier wall',-13.613,11.289,.116,.146,18.101,.228,'uPowder')
    for j in range(3):
        p=q.at(1.332,6.498+j*4.795,T)
        utilities(p,4.81,6.722,3.671)
        p.light('Library | desk',0,0,2.543,151.,3.667,4.914)
    q.b('Service wall',-9.742,.839,3.943,7.767,.144,8.049,'uDry')
def fittings():
    g.group(ZONE+'03 Two storeys of individual study')
    q=LOW
    # Straight internal stair with a central level change corresponding to
    # the published measurements of risers, going and continuous handrails.
    q1=F.at(LIBSTAIR.x,LIBSTAIR.y,LIBSTAIR.a,K[2]+.014)
    stair(q1,1.728,SL,K[3]-K[2],24,False,True,.651)
    for s in (-1,1):
        q1.b('Landing rail',.812*s,3.943,1.903,.071,2.174,.102,B)
    for j in range(5):
        p=q.at(-11.728,4.421+j*2.813)
        p.ins('East | quiet carrel',0,0,.016,T)
        p.ins('East | quiet carrel',0,1.406,.016,T)
        for k in(0,1):p.ins('East | cantilever',.836,k*1.406,.018,T)
        if j%2:p.ins('East | book',.019,.117,.783,T)
        p.light('Library | carrels',.631,.0,2.613,37.,1.941,2.377)
    p=q.at(-5.652,13.627,T)
    for j in range(4):
        a=p.at(1.583*(j-1.5),0)
        desk(a,1.553,.83,'uPaper')
        a.ins('East | cantilever',0,-.863,.018,pi)
        if j%2:a.ins('East | laptop',.0,.0,.759)
        a.b('Acoustic partition',0,.367,1.001,1.522,.104,.611,'uOlive',.019)
        a.b('Mount',.587,.219,1.172,.048,.097,.791,J)
        a.b('Swing',.417,.163,1.543,.391,.051,.044,J)
        a.b('Lamp',.14,.156,1.524,.248,.099,.098,'uOpal',.01)
    for j in range(3):q.ins('East | quiet booth',-.021,14.801+1.328*j,.021,-T)
    q.slab('East carpet',-6.814,.599,10.136,18.861,.014,.033,'uCoal')
    q.slab('North wall',-9.153,5.281,19.818,20.048,.0,4.096,'uDry')
    r=q.at(-.683,19.784)
    desk(r.at(0,-.514),2.417,.716,'uSteel')
    for x in(-.59,.59):
        r.b('Touch terminal',x,-.352,1.211,.562,.126,.878,'uSmoke',.013)
        r.b('Touchscreen',x,-.419,1.318,.511,.021,.464,'screenBlue')
        r.b('Slot',x,-.444,.94,.322,.031,.032,I)
        r.path('Cable',[(x,-.341,.761),(x+.217,-.293,.416),(x+.04,-.297,.237),(x,-.113,.376)],.008,B)
    notice(r.at(2.721,-.084),'Collect and return',2.066,3,I)
    # Long low wing overlooking the park. Straight desk with power and lamp
    # rails, seats spaced along the glazing and high-backed study niches opposite.
    r=q.at(-9.329,31.837,-T)
    r.b('Spine',0,.202,1.861,23.942,.295,3.727,'uMilk')
    for j in range(13):
        a=q.at(-12.788,20.573+1.579*j,T)
        desk(a,1.546,.73,'uWalnut')
        a.ins('East | cantilever',0,-.862,.021,pi)
        a.b('Rail',0,.32,.892,1.531,.064,.252,M)
        a.b('Socket',0,.275,.896,.147,.043,.094,B)
        if j%3:a.ins('East | book',0,.061,.761)
        if j%3==1:
            p=q.at(-11.593,20.592+1.579*j)
            boarding(p,4.593,4.733,3.489)
            pendant(p,2.617,3.313)
            p.light('Library | north room',0,0,2.957,101.,3.337,3.717)
    q.b('End',-11.506,41.902,1.839,4.765,.247,3.702,M)
    # Glazing bay and lifted work surfaces above the double-height study zone.
    s=HIGH
    guard(s.at(-8.723,3.967,T),6.237,glass=True)
    guard(s.at(-8.733,17.806,T),4.268,glass=True)
    guard(s.at(-11.143,1.001),5.052,glass=True)
    guard(s.at(-11.143,19.919),5.052,glass=True)
    for x in (-6.877,-8.761):
        p=s.at(x,11.358,T)
        guard(p,8.677,1.113,'uSteel',True)
    guard(s.at(-7.866,7.712),1.934,1.112,'uSteel',True)
    s.slab('Carpet',-8.651,5.405,1.261,7.072,.0,.014,'uCoal')
    s.slab('Carpet',-6.863,5.405,7.057,19.917,.0,.014,'uCoal')
    s.slab('Border',-13.573,4.926,19.891,20.126,.02,3.936,'uMilk')
    s.b('Side',4.917,10.621,1.984,.171,18.283,3.932,C)
    s.b('Rear',-6.379,1.117,1.972,4.742,.17,3.923,'uMilk')
    s.wall(-4.263,5.077,1.171,0,3.867,'uBirch',[(1.799,1.924,2.517)])
    door(s.at(1.799,1.133),1.892,2.514,True,True,B)
    plate(s.at(-.284,.997),'Library   /   3',1.579,.142)
    for k in range(4):
        p=s.at(-1.433,4.42+4.316*k)
        utilities(p,12.284,4.291,3.881)
        p.light('Library | upper',0,0,2.989,241.,8.396,3.296)
    for j in range(2):
        for k in range(7):
            q1=s.at(-4.113+j*4.626,6.117+k*1.366,T)
            for sign in (-1,1):
                p=q1.at(0,.411*sign,0 if sign<0 else pi)
                desk(p,1.327,.782,'uPaper')
                p.ins('East | cantilever',0,-.783,.014,pi)
                p.b('Power',0,.279,.827,.332,.064,.124,'uSteel')
                if (j+k+sign)%3==0:p.ins('East | book',.038,.147,.763)
            q1.b('Divider',0,.0,1.037,1.341,.064,.527,'uKelp',.013)
    for j in range(7):s.ins('East | quiet booth',3.973,6.231+j*1.493,.013,-T)
    for x in(-4.57,.99):
        for j in range(3):
            s.b('Service trunk',x,16.729-4.98*j,3.14,.239,4.977,.161,'uPowder')
    for j in range(3):
        f=q.at(-11.177,4.111+j*6.125)
        boarding(f,5.347,6.222,7.533)
        for side in(-1,1):pendant(f.at(1.248*side,0,T),5.77,7.363,.163)
        f.light('Library | double-height bay',0,0,6.983,159.,4.241,4.915)
        f.light('Library | light from the Lea Valley',-2.219,0,3.179,219.,2.888,4.376,(4.917,0,1.311),(.733,.867,1.))
    for f in (q,HIGH):
        for j in range(3):
            x=-10.076 if f is q else -4.718
            f.light('Library | study wash',x,7.031+4.746*j,3.097,103.,3.872,3.586)
def routes():
    z=K[2];h=K[3];f=LIB
    start=[(40.364,29.143,z),(38.627,29.077,z),(35.269,28.641,z),(32.748,28.611,z),(30.391,29.116,z)]
    approach=[(-.436,1.13,.0),(-2.131,1.357,.0),(-2.905,1.971,.0),(-3.121,2.617,.0),(-3.127,4.432,.018),(-3.24,5.812,.018)]
    path(F,'Marshgate | East Library and the help point',start+[f.p(*p)for p in approach+[(-3.331,6.679,.021),(-3.081,7.811,.018),(-2.118,8.778,.018),(-.076,9.339,.018)]])
    path(F,'Marshgate | between the library levels',[f.p(*p)for p in approach[-2:]+[(-3.625,6.268,.018),(-4.447,6.401,.018),(-6.181,6.128,.018),(-7.019,6.177,.018),(-7.536,6.446,.018)]]+
        stairpts(LIBSTAIR,SL,h-z,24,.651)+[f.p(x,y,h-z+.016)for x,y in ((-7.693,16.809),(-7.141,17.593),(-5.492,17.977),(-3.361,17.855),(-2.172,17.096),(-1.834,16.316),(-1.832,6.048),(-1.299,4.454),(-.489,3.541),(.708,3.216),(1.599,2.829),(1.782,2.206),(1.791,.012),(1.798,-.427))])
    path(F,'Marshgate | the quiet study carrels',[f.p(x,y,.022)for x,y in ((-3.154,5.991),(-4.373,6.101),(-7.887,5.736),(-8.957,5.831),(-9.576,6.32),(-9.851,7.527),(-9.632,14.941),(-9.818,17.771),(-10.401,18.995),(-10.791,20.156),(-10.856,25.986),(-10.611,33.218),(-11.136,36.523))])
def views():
    cam(LOW,20,'East Library • entrance from the escalator',(1.677,-3.741,1.643),(-2.571,3.849,1.643),22.917,.039)
    cam(LOW,21,'East Library • Help Desk',(-4.232,5.028,1.627),(.798,9.328,1.627),21.767,.031)
    cam(LOW,22,'East Library • timber carrels',(-9.409,5.646,1.698),(-11.344,12.214,1.698),21.128,.062)
    cam(LOW,23,'East Library • two-storey reading room',(-7.916,4.222,1.581),(-8.173,11.521,1.581),17.671,.118)
    cam(HIGH,24,'East Library • looking to the park',(-8.06,16.699,1.571),(-11.77,11.487,-2.811),20.12)
    cam(HIGH,25,'East Library • quiet desks',(-1.861,15.887,1.604),(-1.847,7.741,1.604),22.21,.037)
def build():
    kit();lower_shell();fittings();routes();views()
