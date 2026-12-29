"""School of Pharmacy, Brunswick Square. Public frontage and first-floor library."""
from queen_support import *
F=Frame(412.063,665.845,-3.311,1.3374)
K='62 School of Pharmacy / '
G=.939;R=4.926;L=G+R
plan=Polygon([(33.1,.13),(0.,0.),(-26.68,.14),(-26.73,4.96),(-32.79,4.93),(-32.47,38.39),(-22.47,38.41),(-16.38,38.33),(-16.43,33.77),(23.08,33.88),(23.17,31.26),(39.05,31.18),(38.96,6.23),(38.86,4.44),(32.89,4.59)])
void=box(3.932,5.287,7.462,10.996)
def entrance():
    g.group(K+'01 / Brunswick Square · six steps and ramp')
    f=F
    paving(f,-33.034,39.919,-4.648,.347,'qsSand',1.412,.106)
    block(f,-3.217,3.224,-1.604,1.023,-.219,G,'qsLime','Landing')
    for j in range(6):
        h=.106+(G-.106)*(j+1)/6
        f.b(0,-3.374+(j+.5)*.3,h-.137,5.511,.306,.274,'qsLead','Stone tread')
        f.b(0,-3.315+(j+.5)*.3,h+.005,5.508,.063,.011,'qsSteel','Edge')
    for v in(-1,1):
        f.balustrade(v*2.382,-3.245,v*2.382,-1.619,.211,G,'qsSilver',False,.947)
        f.balustrade(v*2.382,-1.622,v*2.382,-.724,G,G,'qsSilver',False,.947)
        f.b(v*2.934,-2.563,.577,.455,1.948,1.108,'qsLime','Cheek')
        f.b(v*2.933,-2.521,1.163,.538,2.103,.113,'qsSand','Capping')
        x=2.934*v
        f.c(x,-2.644,1.315,.215,.225,'qsTeal','Lamp shoe',12)
        f.c(x,-2.644,2.41,.136,2.018,'qsLime','Fluted standard',12,.115)
        f.c(x,-2.644,3.438,.188,.107,'qsTeal','Ring',12)
        f.c(x,-2.644,3.889,.164,.818,'opalWarm','Globe',10)
        for j in range(6):
            a=j*tau/6
            f.c(x+.164*cos(a),-2.644+.164*sin(a),3.893,.014,.809,'qsTeal','Light fins',6)
        f.c(x,-2.644,4.347,.195,.131,'qsTeal','Cap',12,.097)
    h=z(f,-14.317,-.993)+.103
    f.section([(-14.319,h-.143),(-14.319,h),(-3.067,G),(-3.067,G-.213)],-1.641,-.129,'qsSoft','Ramp')
    for y in(-1.596,-.208):
        f.balustrade(-14.311,y,-3.122,y,h,G,'qsSilver',False,.933)
        f.rod((-14.311,y,h+.521),(-3.122,y,G+.521),.024,'qsSilver','Mid rail',8)
    for a,b in ((-25.167,-16.464),(3.479,15.742),(17.687,30.328)):
        rail(f,a,b,-1.086,1.074)
    for x in (-20.692,-9.714,17.571,28.195):
        h=z(f,x,-3.953)+.133
        f.c(x,-3.953,h+3.312,.062,6.638,'qsZinc','Banner pole',10)
        q=f.sub(x,-3.927,h+4.643,pi/2-.392)
        q.b(.612,0,0,1.208,.027,3.416,'qsPurple' if x<0 else 'qsGreen','Banner')
        for y,a in ((-.019,0),(.019,pi)):
            u=q.sub(.613,y,0,a)
            u.text('UCL',0,-.007,.893,.408,'qsWhite' if x<0 else 'qsInk')
            u.text('PHARMACY',0,-.007,-1.022,.139,'qsWhite' if x<0 else 'qsInk')
        for v in(-1,1):q.b(.606,0,1.704*v,1.239,.047,.052,'qsZinc','Rail')
    # Original tall black opening with bronze lattice over the timber leaves.
    for x in (-2.236,2.236):
        f.b(x,.064,5.789,.173,.39,9.895,'qsInk','Black reveal')
        f.b(x,-.139,5.521,.05,.062,9.392,'qsGold','Brass bead')
    f.b(0,.091,3.759,4.46,.337,.314,'qsDark','Transom')
    f.curtain(0,.106,4.357,3.842,10.477,6,'qsDark','clearPane',5.166,th=.051)
    for j in range(6):
        y=4.917+j*.958
        f.b(0,-.033,y,4.425,.139,.065,'qsDark','Transom')
        for k in range(12):
            x=-2.03+.369*k
            f.b(x,-.079,y+.421,.021,.044,.889,'qsGold','Brass fillet')
    f.b(0,-.078,4.36,4.477,.142,.777,'qsInk','Sign')
    f.text('THE  SCHOOL  OF  PHARMACY',0,-.158,4.447,.229,'qsGold')
    f.text('UNIVERSITY   COLLEGE   LONDON',0,-.158,4.193,.111,'qsLime')
    f.sub(0,.159,G).glazeddoor(1.931,2.598,'oakDark')
    for v in (-1,1):
        a=f.sub(1.609*v,.121,G)
        a.curtain(0,0,1.111,0,2.706,2,'oakDark','clearPane',.467)
        a.b(0,-.041,.247,1.091,.086,.467,'oakDark','Kick plate')
        a.b(0,-.131,.276,.962,.042,.294,'qsGold','Brass')
        for j in range(4):
            a.b(0,-.078,.832+j*.447,1.093,.054,.021,'qsGold','Glazing')
        f.b(2.554*v,-.226,2.431,.573,.112,.667,'qsLead','Plaque')
        f.text('UCL',2.552*v,-.286,2.538,.164,'qsGold')
        f.text('Pharmacy',2.551*v,-.286,2.324,.089,'qsLight')
    f.light('Outer threshold',(0,.867,3.293),93,3.416,1.533)
def facade():
    g.group(K+'02 / Interwar brick and steel windows')
    f=F
    # Building depth and roof shoulders come from the DSM breaks at 6, 18 and 28 m.
    footprint=plan.difference(box(-26.707,-2.,33.13,15.912))
    extrude(f,'Side and rear wings',footprint,-3.156,10.617,'qsBrown')
    extrude(f,'Raised wings',plan.intersection(box(-31.16,5.104,38.778,19.991)),10.578,27.517,'qsBurnt')
    extrude(f,'West return',plan.intersection(box(-29.47,19.938,13.119,28.651)),10.612,25.077,'qsBurnt')
    extrude(f,'Low rear library',plan.intersection(box(-29.993,28.517,-16.127,38.312)),10.612,15.848,'qsBrown')
    block(f,-26.673,33.043,.042,5.213,10.46,21.934,'qsBurnt','Front range')
    block(f,-26.672,33.087,.215,15.942,-2.122,G-.1,'qsBrown','Plinth')
    block(f,-26.696,-26.402,.006,16.062,G-.21,10.747,'qsBrown')
    block(f,32.785,33.036,.056,15.987,G-.176,10.722,'qsBrown')
    for side,x,X,n in ((-1,-26.651,-2.316,7),(1,2.316,33.053,9)):
        block(f,x,X,-.155,.351,-2.21,1.073,'qsLime','Basement')
        block(f,x,X,-.173,.391,.967,1.223,'qsSand','Plinth cap')
        block(f,x,X,-.068,.269,1.219,1.782,'qsBurnt','Dado')
        w=(X-x)/n
        for j in range(n):
            t=x+w*(j+.5)
            if j==(0 if side<0 else n-1):
                block(f,t-.5*w,t+.5*w,-.072,.273,1.764,10.498,'qsBurnt')
                f.b(t,-.148,2.967,.982,.131,1.336,'qsLime','Door surround')
                f.curtain(t,-.221,.772,2.421,3.471,2,'qsInk','qsMirror')
                continue
            for v in(-1,1):
                block(f,t+v*w*.5-(.721 if v>0 else 0),t+v*w*.5+(.721 if v<0 else 0),-.073,.384,1.765,10.641,'qsBurnt','Pier')
                f.b(t+v*(w*.5-.721),-.113,6.147,.123,.373,8.803,'qsLime','Reveal')
            span=w-1.437
            # Eight metre high openings with a single light steel support across the slab.
            for k,h,H in ((0,1.829,L-.23),(1,L+.099,10.286)):
                f.curtain(t,.092,span,h,H,3,'qsLight','clearPane'if t>2.317 or k==0 else 'qsMirror',th=.056)
                for a in range(1,4):
                    f.b(t,.024,h+(H-h)*a*.25,span,.067,.037,'qsWhite','Glazing bar')
            f.b(t,.076,L-.064,span,.195,.338,'qsTeal','Transom')
            for h in (1.806,10.29):f.b(t,-.112,h,span+.273,.409,.137,'qsLime','Window trim')
        for j in range(n):
            t=x+w*(j+.5)
            f.b(t,-.019,13.171,1.691,.211,2.683,'qsLime','Architrave')
            f.curtain(t,-.131,1.444,11.991,14.351,3,'qsLight','qsMirror',13.435,th=.046)
            f.b(t,-.166,11.924,1.711,.263,.104,'qsLime','Cill')
    block(f,-26.724,33.217,-.094,.247,10.332,10.691,'qsBurnt','Lintel')
    for j in range(36):
        t=-25.036+j*1.606
        f.curtain(t,-.074,1.361,16.181,19.241,2,'qsLight','qsMirror',18.269,th=.056)
        f.b(t+.754,-.011,17.648,.139,.264,3.246,'qsLime','Stone separator')
    for h,d,t in ((16.091,.355,.137),(19.314,.194,.143),(21.348,.844,.26),(21.586,.913,.158),(21.91,.518,.114)):
        f.b(3.175,-.061,h,60.131,d,t,'qsSand'if h<21.4 else'qsLime','Setback cornice')
    for x in(-26.727,33.063):
        f.b(x,.565,12.634,2.232,1.571,25.293,'qsBrown','Stair tower')
        for sign in (-1,1):
            f.b(x+sign*.353,-.263,13.673,.324,.241,19.121,'qsInk','Flute')
            f.b(x+sign*.353,-.421,13.672,.081,.023,18.171,'qsGold','Vertical grille')
        f.b(x,-.228,3.42,1.411,.23,3.681,'qsDark','Lobby door')
    for j in range(32):
        f.curtain(-27.944+j*2.103,4.956,1.924,22.961,26.177,2,'qsLight','qsMirror',25.332)
    f.b(3.718,4.971,27.431,70.187,.918,.228,'qsLime','Attic cap')
    for i in range(5):
        air(f,-26.971+i*12.428,9.923,27.511,4)
    block(f,-2.111,11.034,11.582,19.744,27.506,29.131,'qsZinc','Plant')
    for x in(-32.588,38.911):
        v=f.sub(x,5.138 if x>0 else 30.71,0,-pi/2 if x<0 else pi/2)
        for j in range(5):
            for k in range(7):
                if k>4 and j>1:continue
                u=1.716+k*3.371
                h=G+.983+j*4.96
                v.curtain(u,-.191,1.597,h,h+2.624,3,'qsLight','qsMirror',h+1.796,th=.057)
                v.b(u,-.147,h,1.834,.376,.123,'qsLime','Cill')
    # Decorative double-sided street banner, inferred current lettering.
    for x in(-26.943,33.186):
        a=f.sub(x-1.172 if x<0 else x+1.179,2.668,0,pi/2 if x>0 else -pi/2)
        a.b(0,-.036,8.88,2.281,.081,9.252,'qsGreen','Faculty banner')
        a.text('UCL',0,-.099,12.383,.731,'qsDark')
        for h,t in ((7.54,'School of'),(6.94,'Pharmacy')):a.text(t,0,-.102,h,.341,'qsInk')

def lobby():
    g.group(K+'03 / Entrance hall and stair')
    f=F.sub(z=G)
    rect=box(-26.581,.195,33.006,15.978)
    extrude(f,'Terrazzo',rect,-.242,0,'terrazzo')
    cut=rect.difference(void).difference(box(-2.857,-.231,2.792,6.654))
    extrude(f,'Library slab',cut,R-.25,R-.031,'qsWhite')
    extrude(f,'Landing',cut,R-.043,R,'terrazzo')
    block(f,-26.619,-6.653,.398,15.98,.052,9.741,'qsWarm','Wing')
    block(f,8.099,33.021,.565,15.986,.012,R-.161,'qsStucco','Return')
    block(f,-6.671,8.273,11.188,16.01,.0,9.627,'qsLime','Shaft')
    for x in (-2.873,2.842):
        f.b(x,3.458,.003,.164,6.2,.004,'qsDark','Border')
        for y in(1.043,6.631):
            f.b(x,y,4.607,.546,.537,9.214,'qsLime','Pier')
            for h,w in ((.167,.634),(.304,.572),(4.476,.621),(8.977,.688)):
                f.b(x,y,h,w,w,.186,'qsSand','Base')
    for x in(-3.878,-4.793,-5.709):
        f.b(x,5.482,.003,.005,9.931,.006,'qsDark','Joint')
    for j in range(12):
        y=.815+j*.831
        for i in range(7):
            x=(i-3)*.82
            f.b(x,y,.001,.813,.826,.007,'qsSoft'if (i+j)%2 else'qsLime','Checker tile')
    for y in(1.176,6.654,10.876):f.b(0,y,9.091,15.611,.563,.683,'qsStucco','Transverse beam')
    for y in(2.155,4.831):
        f.c(0,y,7.439,.021,2.907,'qsGold','Pendant wire',8)
        for j,(z,r,h,m) in enumerate(((6.258,.623,.207,'qsGold'),(6.067,.512,.313,'opalWarm'),(5.867,.438,.092,'qsGold'),(5.766,.371,.107,'opalWarm'))):
            f.c(0,y,z,r,h,m,'Deco pendant',20)
        f.light('Main entrance',(0,y,5.572),224,3.829,3.027,colour=(1.,.836,.623))
    block(f,-3.377,3.493,8.991,11.316,0,4.633,'qsStucco','Rear')
    f.b(-.413,7.405,.577,3.991,.846,1.162,'oakDark','Reception')
    f.b(-.413,7.38,1.163,4.091,.963,.083,'qsSand','Cap')
    for i in range(21):f.b(-2.302+i*.19,6.976,.568,.042,.062,1.064,'qsGold','Bead')
    f.b(-.391,6.927,.664,1.53,.077,.421,'qsInk','Desk sign')
    f.text('Reception',-.391,6.88,.661,.162,'qsGold')
    f.place('QS | terminal',-.951,7.38,1.213,pi)
    f.place('QS | seat 2',-.905,8.417,.003,pi)
    directory(f,-.139,8.908,2.321,3.347,'School of Pharmacy',('1   Library','G   Reception'))
    # Bronze rails and a terrazzo flight turn towards the reading floor.
    s=f.sub(5.697,5.288)
    stairs(s,R,sides=14,width=1.764,material='terrazzo',metal='qsTeal',up=False)
    for x in(3.802,7.618):
        f.b(x,8.198,4.723,.201,5.766,9.444,'qsWhite','Stair wall')
        f.b(x,8.139,.486,.284,5.687,.972,'oakMid','Panelling')
    s.b(0,5.83,4.091,2.441,.059,2.666,'qsDark','Stair panel')
    s.text('1',0,5.761,4.518,1.149,'qsGold')
    s.text('LIBRARY',0,5.768,3.609,.239,'qsLight')
    for v in(-1,1):
        f.b(2.801*v,3.514,R+.011,.062,6.333,.201,'qsGold','Curbs')
        f.balustrade(2.821*v,1.273,2.821*v,6.471,R,R,'qsTeal')
    f.balustrade(-2.689,6.693,2.581,6.693,R,R,'qsTeal')
    for z0 in (0.,R):
        for i in range(3):poster(f.sub(-6.583,3.149+i*2.462,z0,pi/2),0,0,1.749,.868,1.197,('qsNavy','qsGreen','qsGold')[i],'Pharmacy',seed=71+i)

    f.light('Staircase',(5.643,7.816,9.163),236,3.148,4.173)
    f.light('Lower entry',(4.765,3.119,4.315),118,4.91,3.327)
    f.light('Upper landing',(5.712,3.356,9.122),192,4.652,3.797)
    for x in (-4.831,-1.745,1.52):
        f.light('Lobby',(x,8.49,4.192),102,2.595,3.631)
        f.light('Upper lobby',(x,8.49,9.115),127,2.595,3.632)
    for j in range(2):
        q=f.sub(4.029+.792*j,11.007,5.632)
        poster(q,0,0,1.04,.642,.913,'qsNavy','Pharmacy',seed=219+j)
    for i in range(9):
        f.b(-3.217+i*.756,8.985,2.347,.072,.073,4.269,'oakMid','Beading')
    f.b(8.104,3.462,2.267,.179,6.028,4.571,'qsWhite','Return')
    a=f.sub(8.017,3.501,0,-pi/2)
    directory(a,0,0,1.791,1.966,'UCL',('1   School Library','G   Reception'))
def bottle(f,x,y,z,r,h,m):
    f.c(x,y,z+h*.356,r,h*.714,m,'Glass vessel',12)
    f.c(x,y,z+h*.779,r,h*.142,m,'Shoulder',12,r*.428)
    f.c(x,y,z+h*.874,r*.428,h*.082,m,'Neck',10)
    f.c(x,y,z+h*.934,r*.551,h*.105,'qsGold','Cap',10)
    f.b(x,y-r-.001,z+h*.348,1.341*r,.006,h*.369,'qsBook','Label')
    for i in range(3):f.b(x,y-r-.005,z+h*(.252+.089*i),r,.002,.004,'qsInk','Script')
def cabinet(q):
    # JEAHIL 19(1) fig. 4. Timber stiles, glass, bottles, books, mortars and balance.
    r=Random(1959)
    for v in(-1,1):
        for w in(-1,1):q.b(v*.698,w*.236,1.167,.049,.034,2.301,'oakMid','Stile')
        q.b(v*.695,0,1.174,.014,.471,2.268,'clearPane','End pane')
        q.b(0,v*.229,1.174,1.353,.008,2.265,'clearPane','Glass')
    for i in range(6):
        z=.105+i*.441
        q.b(0,0,z,1.446,.493,.054 if i in (0,5) else .021,'oakMid'if i in(0,5)else'clearPane','Shelf')
        for v in(-1,1):q.b(0,.236*v,z,1.456,.033,.037,'oakMid','Lipping')
    for i in range(8):
        x=(i-3.5)*.164
        bottle(q,x,-.043,1.892,r.uniform(.041,.069),r.uniform(.236,.373),r.choice(('qsTeal','qsWine','qsMirror','oakDark')))
    for i in range(4):bottle(q,-.563+i*.143,-.025,1.449,.051,.333 if i!=1 else .274,'qsMirror')
    for i in range(8):
        h=r.uniform(.167,.327);x=.082+i*.071
        q.b(x,0,1.449+.5*h,.064,.268,h,'oakMid'if i%2 else 'oakDark','Bound volume')
        for j in range(2):q.b(x,-.135,1.449+h-.04-j*.011,.056,.005,.004,'qsGold','Gilt')
    for i in range(5):
        x=-.503+i*.251
        q.c(x,0,1.122,.065,.222,('qsBook','qsLight','qsTeal','qsWarm','oakDark')[i],'Ceramic vessel',14,.105)
        q.c(x,0,1.245,.116,.037,'qsLime','Lip',14)
        q.rod((x,.019,1.201),(x+.104,.034,1.374),.024,'qsBook','Pestle',8)
    for i in range(9):bottle(q,-.559+i*.139,-.004,.569,.044,.169 if i<4 else .189,'qsWhite')
    q.b(-.341,.055,.174,.47,.261,.057,'oakDark','Plinth')
    q.c(-.341,.038,.328,.016,.257,'qsGold','Balances',8)
    q.b(-.341,0,.464,.432,.021,.026,'qsGold','Balance beam')
    for v in(-1,1):
        x=-.341+v*.186
        q.c(x,-.021,.313,.044,.038,'qsGold','Pan',10,.068)
        for t in(-1,1):q.rod((x+t*.062,-.024,.317),(x,0,.451),.003,'qsGold','Hanger',4)
    q.place('QS | papers',.227,-.008,.146,.224)
    for x in(-.379,.248):
        q.c(x,0,2.409,.066,.167,'oakMid','Pot',10,.107)
        for j in range(16):
            a=j*2.44;rr=r.uniform(.092,.29)
            q.rod((x,0,2.477),(x+rr*cos(a),rr*sin(a),2.497+r.uniform(.073,.379)),.021,'qsLeaf'if j%3 else'qsMoss','Leaf',5,.006)

def reading():
    g.group(K+'04 / School of Pharmacy Library')
    f=F.sub(z=L)
    block(f,8.102,32.782,.222,15.915,-.041,.004,'qsMocha','Reading room carpet')
    block(f,8.041,8.202,.219,2.528,0,4.721,'qsWhite')
    block(f,8.041,8.202,4.472,15.923,0,4.73,'qsWhite')
    block(f,8.041,8.202,2.515,4.497,2.529,4.73,'qsWhite','Head')
    block(f,8.046,32.849,15.801,16.012,0,4.778,'qsWhite','Return')
    block(f,8.097,32.831,.219,15.996,3.655,3.816,'qsWhite','Ceiling')
    block(f,8.223,32.796,.171,.408,0,.496,'qsLight','Window bench')
    f.sub(8.132,3.506,0,-pi/2).glazeddoor(1.647,2.429,'oakMid')
    q=f.sub(7.989,3.517,0,-pi/2)
    q.b(0,0,2.811,2.223,.079,.424,'qsPurple','Library sign')
    q.text('School of Pharmacy Library',0,-.051,2.817,.131,'qsLight')
    # Form a long welcoming corridor with the feedback board, origami and jigsaw table.
    block(f,8.173,17.731,4.489,4.642,0,3.651,'qsLight')
    block(f,8.174,14.703,2.168,2.321,0,3.656,'qsLight')
    q=f.sub(11.46,4.471)
    q.b(0,0,1.429,2.693,.077,1.249,'qsSilver','Frame')
    q.b(0,-.041,1.43,2.624,.021,1.171,'qsLight','Feedback board')
    q.text('Student voices',0,-.061,1.824,.181,'qsBlue')
    r=Random(1799)
    for j in range(23):
        q.b(r.uniform(-1.127,1.12),-.068-j*.0006,r.uniform(.991,1.616),.178,.009,.164,
            r.choice(('qsSky','qsGreen','qsCoral','qsCedar','qsOrange','qsLavender')),'Message',a=.025)
    for j in range(16):
        u=13.282+j*.274;v=4.365;t=2.147+.271*sin(j*.633)
        # Folded paper birds modelled as separate triangular facets.
        p=[(u-.128,v,t+.156),(u,v-.121,t-.058),(u+.129,v,t+.141),(u,v-.069,t+.024),(u+.062,v-.229,t+.136)]
        g.mesh('Origami',[f.p(*a)for a in p],[(0,1,3),(1,2,3),(3,1,4)],('qsOrange','qsCyan','qsRed','qsPurple')[j%4])
    f.b(14.819,4.066,.78,2.209,.71,.069,'oakLight','Puzzle table')
    for x in(13.931,15.658):f.b(x,4.066,.376,.128,.477,.734,'qsSilver','Leg')
    for i in range(15):
        for j in range(5):
            if r.random()<.627:
                f.b(14.151+i*.093,3.874+j*.092,.822,.087,.089,.011,('qsBlue','qsSky','qsGold','qsGreen')[(i+j*j//3)%4],'Puzzle')
    for v in(-1,1):
        f.b(16.741,3.262+.778*v,.726,.476,.107,1.421,'clearPane','Entry leaf')
        f.b(16.753,3.262+.778*v,.156,.568,.133,.311,'qsLead','Entry shoe')
        f.b(16.657,3.262+.778*v,1.066,.127,.144,.859,'qsSilver','Fitting')
    # Rounded open reception island and its two workstations.
    u=f.sub(21.133,4.814)
    u.b(0,0,.434,2.021,1.293,.832,'qsWhite','Service counter')
    u.b(0,0,.891,2.178,1.404,.085,'qsLime','Worktop')
    for i in range(4):u.c(-1.062,0,.149+i*.247,.636,.046,'qsWhite','Curved shelving',24)
    for j in range(3):
        for k in range(4):u.b(-1.381,-.378+k*.241,.251+j*.246,.242,.197,.161,'qsGreen'if j==1 else 'qsBook','Library guides')
    for x in(-.499,.457):u.place('QS | terminal',x,.061,.938,pi)
    u.place('QS | seat 1',.038,1.012,0,pi)
    u.b(0,-.677,.529,1.446,.062,.369,'qsWhite','Desk panel')
    u.text('Enquiries',0,-.721,.541,.182,'qsBlue')
    for j in range(3):bottle(u,-1.23,j*.182-.134,.921,.055,.222,('qsTeal','qsTeal','qsCoral')[j])
    f.place('QS | copier',22.966,5.344,0)
    f.b(23.758,5.271,.445,.694,.567,.891,'qsWhite','Self check')
    f.b(23.758,5.258,1.223,.528,.116,.734,'qsSteel','Self-service machine')
    f.b(23.758,5.194,1.246,.442,.012,.529,'screenBlue','Display')
    f.text('Library',23.758,5.18,1.246,.092,'qsBlue')
    # Freestanding case on the open floor. Window study alcoves one shallow step above.
    cabinet(f.sub(17.711,5.916,0,pi/2))
    cabinet(f.sub(27.113,6.227,0,-pi/2))
    block(f,15.083,32.774,.269,1.962,0,.139,'carpetGrey','Alcove step')
    f.b(23.891,1.925,.143,17.738,.077,.016,'qsOat','Edge')
    for i in range(5):
        t=f.sub(17.428+3.431*i,.926,.141)
        table(t,0,0,2,pi,1,False,False,'qsWhite',1.064,False,i%2==0)
        f.b(15.998+i*3.423,1.069,1.796,.378,1.494,3.621,'qsWhite','Pier')
    # Mint-green bookcase end panels and red acoustic screens, as in AccessAble.
    for j in range(4):
        x=17.286+j*2.461
        for v in(-1,1):
            a=pi/2 if v>0 else -pi/2
            stacks(f,x+v*.176,7.857 if v>0 else 14.717,8,2,a)
        for y in (7.344,15.216):
            f.b(x,y,1.064,.749,.067,2.116,'qsMint','Library end panel')
            f.b(x,y-.041,1.559,.443,.056,.248,'qsLight','Shelfmark')
            f.text(('A – D','E – M','N – R','S – Z')[j],x,y-.079,1.553,.083,'qsNavy')
    # Recessed runners and display bays to either end of the A–Z block.
    f.b(8.218,10.043,.106,.041,10.68,.201,'oakDark','Skirt')
    for a,b,y,Y in ((9.56,15.983,6.504,13.381),(24.382,32.774,7.803,13.835),(8.161,10.628,2.442,4.434)):
        block(f,a,b,y,Y,.002,.013,'qsPlum','Carpet insert')
    for i in range(6):
        x=9.549+i*3.981
        f.b(x,9.722,3.496,.163,11.551,.198,'qsLight','Lintel')
    for x in (10.638,13.671,27.551,30.494):
        f.b(x,10.659,3.221,2.336,.062,.088,'opalWarm','Task light')
        for v in(-1,1):f.c(x+v*.841,10.659,3.456,.008,.471,'qsZinc','Drop',6)
    for i in range(6):
        a=f.sub(8.297,6.042+i*1.606,0,pi/2)
        if i in (2,3,4):
            a.curtain(0,0,1.374,.895,3.014,2,'qsWhite','qsGlow',2.473)
            a.b(0,-.068,.889,1.516,.282,.074,'qsLime','Cill')
        else:poster(a,0,0,1.711,.911,1.149,'qsTeal','Pharmacy Library',seed=i+91)
    for x in(11.215,14.381):
        table(f,x,9.762,5,pi/2,0 if x<12 else 1,True,True,'qsWhite',1.19)
        f.b(x,9.762,.953,.056,5.831,.432,'qsCrimson','Red panel')
    for x in (25.023,28.382,31.641):
        table(f,x,10.728,5,pi/2,1,False,x<31,'qsWhite',1.149,False,True)
    for i in range(2):
        q=f.sub(27.882+3.172*i,2.192)
        # Two meeting rooms with display, a white conference table and six places.
        q.b(0,.0,2.031,3.161,.107,3.934,'qsWhite','Group study partition')
        q.b(1.546,1.751,1.849,.091,3.593,3.723,'qsWhite','Meeting room')
        q.curtain(0,3.451,3.111,.0,3.59,3,'qsWhite','clearPane')
        table(q,.041,1.812,3,0,1,False,True,'qsWhite',.81)
        a=q.sub(0,.053,.0,pi)
        a.b(0,0,1.725,1.411,.123,.91,'qsDark','Display')
        a.b(0,-.066,1.726,1.334,.021,.793,'qsInk','Screen')
    v=f.sub(26.274,3.863,0,-pi/2)
    v.b(0,0,.518,3.43,.109,1.036,'qsLight','Meeting partition')
    v.curtain(0,0,3.427,1.018,3.51,3,'qsSilver','clearPane',2.785)
    v.b(0,-.097,1.519,3.429,.013,.242,'qsMint','Frosted band')
    v.b(0,-.063,3.486,3.443,.194,.454,'qsWhite','Head')
    v.b(0,-.137,1.863,1.362,.051,.397,'qsSteel','Room name')
    v.text('Group study',0,-.172,1.871,.162,'qsLight')
    for j in range(5):
        x=16.122+j*2.461
        f.curtain(x,15.71,1.619,.76,3.177,3,'qsLight','qsGlow',2.736)
        f.b(x,15.611,.748,1.897,.272,.092,'qsWhite','Cill')
        f.b(x,15.637,.314,1.216,.188,.538,'qsLime','Radiator')
        for i in range(12):f.b(x-.502+.091*i,15.533,.322,.045,.04,.492,'qsWhite','Fin')
    f.b(27.757,6.012,2.584,2.231,.147,.429,'qsBlue','Name')
    f.text('Study rooms',27.761,6.099,2.59,.151,'qsLight',pi)
    for j in range(4):poster(f.sub(11.329+j*1.397,15.674),0,0,1.686,.911,1.213,'qsBlue' if j else 'qsRed','Pharmacy',seed=321+j)
    for j in range(4):
        f.b(20.561,3.489+j*3.354,3.512,24.659,.123,.184,'qsLight','Ceiling joint')
    fixtures(f,8.224,.469,24.472,14.823,3.484,7,4,102)
    for x in(11.296,15.393):f.light('Passage',(x,3.448,3.176),41,2.884,1.524)
    for x in(16.612,22.463,28.834):
        f.light('Square windows',(x,.897,3.411),202,4.684,1.039,to=(x,4.791,1.142),colour=(.841,.93,1.))

def views():
    f=F
    f.shot(625,'Brunswick Square • UCL School of Pharmacy',(-25.582,-14.826,2.434),(-7.118,-.148,8.246),17)
    f.shot(626,'School of Pharmacy • six steps',(1.272,-10.541,1.816),(0,-.237,5.046),17.5)
    f.shot(627,'Pharmacy • bronze lattice',(-4.339,-4.031,2.043),(0,0,2.973),22)
    f.shot(628,'Interwar lobby',(1.166,1.718,G+1.873),(-.357,6.921,G+2.354),18)
    f.shot(629,'School of Pharmacy • west stair',(4.757,4.316,G+1.655),(5.739,10.262,G+3.253),19)
    q=f.sub(z=L)
    q.shot(630,'First floor • the glazed staircase',(6.711,3.992,1.954),(-.228,2.072,.391),18)
    q.shot(631,'Library • main entrance',(6.044,3.523,1.666),(8.768,3.405,1.747),19)
    q.shot(632,'Library • messages and paper birds',(9.71,3.146,1.513),(14.736,4.111,1.862),21)
    q.shot(633,'Pharmacy • the library desk',(18.149,3.027,1.638),(21.022,4.451,1.081),19)
    q.shot(634,'School of Pharmacy • teaching collection',(19.229,4.428,1.394),(17.589,5.876,1.246),16)
    q.shot(635,'School of Pharmacy • the bookcases',(18.553,6.469,1.552),(18.492,11.412,1.316),18)
    q.shot(636,'Study spaces • open plan',(16.116,5.434,1.617),(11.839,10.916,1.286),18)
    q.shot(637,'Study spaces • quiet study',(24.497,6.456,1.611),(29.786,10.218,1.14),19)
    q.shot(638,'Brunswick Square • frontal reading bays',(24.679,2.984,1.621),(18.216,1.082,1.442),20)
    f.shot(639,'Pharmacy • north-east oblique',(32.022,-10.162,2.414),(7.564,.042,8.645),20)
    h=G+R*.5
    f.walk('Brunswick Square • School of Pharmacy and first-floor library',[(-7.997,-3.935,z(f,-7.997,-3.935)+.107),(-4.047,-4.014,z(f,-4.047,-4.014)+.106),
        (-1.216,-4.066,.16),(-.487,-3.923,.129),(-.121,-3.743,.126),(-.037,-3.426,.108),(0,-1.616,G),
        (.018,-.438,G),(.035,1.849,G),(.171,2.547,G),(.54,3.049,G),(1.031,3.431,G),(1.948,3.591,G),
        (3.881,3.731,G),(4.427,3.884,G),(4.781,4.346,G),(4.814,5.236,G),(4.816,5.429,G+R/28),
        (4.815,9.178,h),(4.826,9.739,h),(5.041,10.019,h),(5.397,10.176,h),(5.958,10.173,h),
        (6.343,10.018,h),(6.577,9.703,h),(6.579,9.269,h),(6.579,9.104,h+R/28),(6.579,5.363,L),
        (6.599,4.224,L),(6.817,3.719,L),(7.188,3.523,L),(8.253,3.487,L),(10.187,3.511,L),
        (12.779,3.334,L),(15.743,3.211,L),(17.492,3.251,L),(18.393,3.371,L),(18.844,3.772,L)])
    q.walk('School of Pharmacy • archive exhibit and book aisles',[(18.844,3.772,0),(18.927,4.188,0),(18.924,5.559,0),(18.885,6.115,0),
       (18.603,6.764,0),(18.515,7.392,0),(18.523,10.973,0),(18.508,13.781,0)])
def build():
    entrance();facade();lobby();reading();views()
