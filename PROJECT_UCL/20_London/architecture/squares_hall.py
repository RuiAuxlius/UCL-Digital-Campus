"""14–15 Gordon Square. Historical view, based on the vendor's pre-sale dossier.
Plan reconstructed from the raised-ground and typical upper diagrams on p. 8,
read together with the two contemporary photographs on pp. 7 and 9.
"""
from squares_core import *
from squares_houses import panel
K='68 London squares / Dr Williams’s Library • historical reconstruction / '
EXCLUDE={224890389}
A=Frame(149.296,86.271,0,pi-.0111)
ELEV=[1.623,5.816,9.946,13.943,17.837,20.664,23.831]
Q=ELEV[0];L=ELEV[2]
M='qsLime';V='sqWineGlass';J='sqRusset';B='oakDark';T='oakMid';P='sqParchment'
def rodloop(f,pts,r,m):
    for a,b in zip(pts,pts[1:]):f.rod(a,b,r,m,'Fillet',6)
def timbers(f,x,X,y,Y,z,Z,w=.072,m=B):
    for a in(x,X):f.b(a,(y+Y)/2,(z+Z)/2,w,Y-y,Z-z,m,'Rail')
    for b in(y,Y):f.b((x+X)/2,b,(z+Z)/2,X-x,w,Z-z,m,'Rail')
def leadlight(f):
    # Leaded glass, including actual diamond cames and a small heraldic motif.
    f.b(0,0,2.241,.974,.021,4.48,'clearPane','Glass')
    for z in(.018,1.892,2.714,4.476):
        f.b(0,0,z,1.049,.207,.093,M,'Transom')
    for s in(-1,1):f.b(.498*s,0,2.238,.087,.211,4.531,M,'Mullion')
    for i in range(1,6):f.b(0,.007,i*.747,.926,.036,.024,'qsInk','Bar')
    panelbox=box(-.461,.05,.461,4.421)
    for k in(-1,1):
        for j in range(-2,22):
            line=LineString([(-.461,j*.241-k*.527),(.461,j*.241+k*.527)]).intersection(panelbox)
            if line.length<.054:continue
            p,q=line.coords[0],line.coords[-1]
            f.rod((p[0],-.011,p[1]),(q[0],-.011,q[1]),.008,'qsLead','Lead came',5)
    for z in(2.326,3.863):
        for m,y,r in [('qsGold',-.024,.276),(V,-.039,.212),('qsNavy',-.051,.118)]:
            f.rod((0,0,z),(0,y,z),r,m,'Stained glass',10)
        for j in range(5):
            a=j*tau/5;f.rod((0,-.065,z),(.164*cos(a),-.066,z+.164*sin(a)),.023,'qsGold','Flower',6,.043)
def armchair(f,blue):
    m='qsBlue'if blue else 'sqOlive'
    for s in(-1,1):
        f.rod((s*.207,.244,0),(s*.202,.279,.916),.021,T,'Stile',6)
        f.b(.192*s,-.196,.214,.043,.044,.433,T,'Leg')
        f.b(.198*s,.012,.382,.039,.393,.064,T,'Rail')
    for z in(.869,.492):f.b(0,.256,z,.424,.039,.054,T,'Cross rail')
    if blue:f.b(0,.259,.682,.384,.054,.36,m,'Back cushion',r=.011)
    else:
        for x in(-.133,-.044,.044,.133):f.b(x,.254,.687,.017,.026,.375,T,'Spindle')
    f.b(0,-.007,.434,.457,.456,.064,m,'Seat',r=.017)
    f.b(0,-.207,.373,.415,.038,.058,T,'Rail')
def panelled(q,w,h=1.969):
    q.b(0,0,h/2,w,.087,h,T,'Wainscot')
    n=round(w/.638)
    for j in range(n):
        x=-w/2+(j+.5)*w/n
        q.b(x,-.052,h*.499,w/n-.119,.032,h-.388,'oakLight','Field')
        q.b(x,-.071,h*.499,w/n-.164,.024,h-.448,T,'Panel')
    for v in(.084,h-.066):q.b(0,-.065,v,w,.135,.126,B,'Dado')
def pendant(f,octagonal=False):
    # Local origin at ceiling.
    if octagonal:
        f.c(0,0,-.267,.145,.539,'qsGold','Cup',8,.068)
        f.c(0,0,-1.759,.023,2.613,'qsGold','Rod',8)
        f.c(0,0,-3.347,.321,.829,'opalWarm','Lantern',8)
        for j in range(8):
            a=j*pi/4
            f.c(.32*cos(a),.32*sin(a),-3.351,.016,.843,B,'Metal',6)
        for z in(-2.917,-3.774):f.c(0,0,z,.348,.061,'qsGold','Band',8)
        f.c(0,0,-2.766,.338,.254,'qsGold','Shoulder',8,.054)
        f.c(0,0,-3.887,.117,.188,'qsGold','Foot',8,.294)
    else:
        f.c(0,0,-.054,.365,.134,M,'Rose',18,.427)
        for j in range(4):
            a=.117+j*pi/2
            f.rod((.069*cos(a),.069*sin(a),-.096),(.073*cos(a),.073*sin(a),-1.141),.012,'qsGold','Suspension',6)
            f.rod((.073*cos(a),.073*sin(a),-1.141),(.611*cos(a),.611*sin(a),-2.133),.014,'qsGold','Chain',5)
        for z,r in[(-1.119,.151),(-1.798,.141),(-2.018,.161),(-2.134,.613),(-2.269,.236),(-2.349,.141)]:
            f.c(0,0,z,r,.082,'qsGold','Brass',18)
        f.c(0,0,-1.642,.059,1.04,'qsGold','Centre',9)
        f.c(0,0,-2.209,.171,.166,'qsGold','Dish',18,.613)
        for i in range(8):
            q=f.sub(a=i*pi/4)
            q.rod((.526,0,-2.159),(.78,0,-2.024),.024,'qsGold','Arm',6)
            q.bulb(.799,0,-2.117,.092,'qsGold','Cup',8)
            q.c(.799,0,-2.245,.149,.271,'opalWarm','Shade',12,.056)
            q.bulb(.799,0,-2.357,.059,'qsGlow','Lamp',6)
def brackets(f):
    points=[(1.43-1.43*cos(i*pi/28),.0,-1.43+1.43*sin(i*pi/28))for i in range(15)]
    rodloop(f,points,.118,'sqGilt')
    for k in(-1,1):rodloop(f,[(x,.102*k,z)for x,y,z in points],.036,M)
    f.b(0,0,-.882,.162,.394,1.728,'sqGilt','Console')
    f.c(0,0,-1.559,.249,.178,M,'Capital',10)
    f.c(0,0,-1.709,.076,.146,M,'Pendant',10,.257)
    for j in range(5):
        a=j*tau/5;f.bulb(.249+.089*cos(a),0,-.253+.089*sin(a),.106,'qsGold','Tudor rose',8)
def hall_proto():
    f=Frame()
    if not any(k[0]=='QS | stack 1' for k in g.DATA):library()
    for j in range(2):
        with g.prototype('DW | seat '+str(j)):armchair(f,j)
        with g.prototype('DW | pendant '+str(j)):pendant(f,j)
    with g.prototype('DW | heraldic light'):leadlight(f)
    with g.prototype('DW | arch'):brackets(f)
    with g.prototype('DW | Tudor bay'):
        f.b(0,-.139,1.218,2.503,.139,2.411,'qsSteel','Glass')
        for j in range(4):
            x=j*.765-1.1475
            f.b(x,-.196,1.218,.109,.251,2.448,'qsWhite','Stone mullion')
            if j<3:
                for k in range(3):f.b(x+(k+1)*.193,-.211,1.23,.023,.026,2.32,'qsLead','Bar')
        for j in range(11):f.b(0,-.214,.108+j*.223,2.27,.027,.021,'qsLead','Bar')
        for z in(.027,1.683,2.423):f.b(0,-.211,z,2.471,.281,.12,'qsWhite','Transom')
        f.b(0,-.141,2.551,2.729,.491,.108,'qsLime','Hood')
        f.b(0,-.182,.024,2.517,.291,.143,'qsWhite','Sill')
    with g.prototype('DW | bracket'):panelled(f,.967,1.882)
    with g.prototype('DW | case'):
        f.b(0,.147,.924,.981,.061,1.846,T,'Case')
        for x in(-.486,.486):f.b(x,0,.938,.046,.372,1.876,T,'Stile')
        for j in range(6):f.b(0,-.037,.122+.334*j,.971,.369,.044,T,'Shelf')
        for z in(.088,1.843):f.b(0,-.023,z,1.006,.442,.112,T,'Rail')
def envelope():
    g.group(K+'01 · turrets, metalwork and masonry')
    t=A
    # Side wings are closed at the corridor, leaving the central foyer and the
    # two rear halls open over their full height. The rendered voids have no caps.
    for x,X in[(-15.472,-4.098),(4.098,14.642)]:
        pg=box(x,.0,X,12.598)
        if x>0:
            pg=pg.difference(box(4.097,5.079,6.557,12.46))
        extrude(t,'Tudor wing',pg,-.177,ELEV[-1],J)
        extrude(t,'Roof',pg,ELEV[-1]-.042,ELEV[-1]+.143,'qsLead')
        for z in(.874,4.739,9.113,12.687,16.566,20.136,23.121):
            t.b((x+X)/2,-.174,z,X-x,.36,.161,M,'Band')
        for u in( x+(X-x)/4,x+.75*(X-x) ):
            for i,z in enumerate((1.278,5.208,9.407,13.16,17.024,20.579)):
                t.place('DW | Tudor bay',u,0,z,scale=(1.118,1.,1.083 if i in(1,2)else .961))
                for s in(-1,1):t.b(u+1.466*s,-.116,z+1.293,.074,.317,2.646,M,'Reveal')
            t.b(u,6.114,24.161,.822,1.728,.996,'sqStock','Stack')
            t.sub(u,6.114,0).place('SQ | chimney',0,0,24.348)
        for a in(x+(X-x)*.5,X-.078):t.c(a,-.216,11.337,.073,22.681,'qsLead','Downpipe',9)
    t.b(0,4.33,20.918,8.289,10.577,6.294,J,'Upper')
    t.b(0,13.96,20.812,9.052,10.838,6.247,J,'Upper stacks')
    t.b(0,9.164,24.082,8.213,20.251,.221,'qsLead','Roof covering')
    for i in(-1,1):
        x=i*3.637
        t.c(x,-.672,11.972,.799,24.31,J,'Octagonal turret',8)
        for z in(.988,5.172,9.372,16.452,22.787,23.903):t.c(x,-.672,z,.86,.173,M,'String',8)
        t.c(x,-.672,24.692,.782,1.177,M,'Lantern',8,.721)
        t.c(x,-.672,25.281,.918,.173,M,'Cap',8)
        t.c(x,-.672,25.823,.794,.931,M,'Finial',8,.083)
        t.bulb(x,-.672,26.331,.11,'qsLead','Terminal',7)
        for j in range(3):t.b(x,-1.457,6.315+j*4.031,.278,.092,1.336,'qsSteel','Slit')
    # Front oriel above the open door.
    for z,u,h in [(5.477,1.776,4.191),(9.676,1.809,5.891),(16.328,1.79,3.721),(20.243,1.73,3.471)]:
        t.b(0,-.527,z+h*.5,6.572,1.119,h,J,'Bay')
        t.b(0,-1.128,z,6.634,.434,.227,M,'Band')
        for i in(-1,0,1):t.place('DW | Tudor bay',i*1.877,-1.08,z+.267,scale=(.73,.971,(h-.628)/2.416))
    t.section([(-3.54,23.671),(.0,25.931),(3.54,23.671)],-1.243,-.316,J,'Gable')
    for s in(-1,1):t.bar((s*3.773,-1.271,23.784),(0.,-1.271,26.191),.284,.239,M,'Coping')
    t.b(0,-1.126,5.478,6.739,2.782,.389,M,'Canopy')
    for s in(-1,1):
        block(t,min(1.174*s,3.644*s),max(1.174*s,3.644*s),-1.054,-.713,Q,5.452,M,'Portal')
        t.b(1.287*s,-1.137,3.479,.243,.317,3.736,'qsWhite','Jamb')
        t.b(2.688*s,-1.238,3.481,.238,.317,3.569,'qsWhite','Pilaster')
        panel(t.sub(1.166*s,-.918,Q,-s*1.561),-.566*s,.0,.029,1.128,2.964,B,'Panelled door')
    t.b(0,-.886,5.019,2.469,.428,.751,M,'Door head')
    t.b(0,-1.133,4.889,2.552,.117,.348,B,'Name')
    t.text('DR WILLIAMS’S LIBRARY',0,-1.211,4.89,.164,'qsLight')
    for i in range(9):
        y=-2.143-i*.347
        z=Q-.171*i
        t.b(0,y,z-.916,5.151,.358,1.832,'qsSand','Gordon steps')
        t.b(0,y-.158,z-.026,5.172,.104,.061,'qsWarm','Nosing')
        for s in(-1,1):t.b(2.493*s,y,z+.101,.311,.38,.634,M,'Curb')
    for s in(-1,1):
        a,b=(2.651,14.681)if s>0 else (-15.37,-2.651)
        fence(t,a,-3.961,b,-3.961,.117)
        t.b((a+b)/2,-3.971,.212,b-a,.278,.416,M,'Wall')
        t.b(2.673*s,-4.897,.917,.461,.503,1.936,M,'Pier')
        t.c(2.673*s,-4.897,2.183,.362,.546,M,'Cap',4,.033)
        t.b(3.678*s,-4.009,1.196,1.231,.068,.769,'sqOchre','Board')
        t.text('Dr Williams’s Library',3.678*s,-4.062,1.253,.089,'qsWhite')
    t.b(0,-.945,Q-.989,8.195,2.194,1.978,'qsSand','Top step')
    t.b(0,3.422,Q-.988,8.238,7.246,1.971,'qsSand','Underfloor')
def tall_window(q,w,z,Z,count,m):
    h=Z-z
    q.b(0,.0,z+.931,w,.338,1.862,m,'Dado')
    q.b(0,.0,Z-.668,w,.338,1.336,m,'Head')
    for s in(-1,1):q.b(s*(w*.5-.158),0,(z+Z)/2,.316,.338,h,m,'Corner')
    for j in range(count):
        u=(j+.5)*(w-.582)/count
        q.place('DW | heraldic light',u-w*.5+.291,.001,z+1.861,scale=((w-.582)/count,1.,(h-3.146)/4.483))
    for t in (z+1.87,Z-1.334):q.b(0.,0.,t,w,.533,.174,M,'Sill')
def side_shell(q,upper):
    h=7.592 if upper else 8.041
    m='qsWarm' if upper else P
    # Side openings start beyond the returns of the main block.
    for k in(-1,1):
        a=q.sub(4.319*k,0.,0,-k*pi/2)
        a.b(-9.871*k,.0,h/2,5.633,.339,h,m,'Papered wall')
        a.b(-9.917*k,-.0,h/2,5.55,.574,h,m,'Lining')
        tall_window(a.sub(-15.624*k),5.953,0,h,4,m)
        a.b(-18.849*k,.0,h/2,.493,.34,h,m,'Corner pier')
        q.b(3.201*k,18.962,h/2,2.241,.342,h,m,'Rear wall')
    tall_window(q.sub(y=20.237),2.677,0,h,2,m)
    for s in(-1,1):
        a=q.sub(1.739*s,19.619,0.,-s*.936)
        tall_window(a,1.627,0,h,1,m)
    q.b(0,13.081,h+.059,9.109,12.187,.154,'qsLight','Ceiling')
    q.b(0,19.442,h+.059,4.642,1.961,.154,'qsLight','Bay ceiling')
    for y in (7.117,12.718,18.812):
        q.b(0,y,h-.189,8.423,.397,.413,'sqGilt'if not upper else B,'Beam')
        for k in(-1,1):q.place('DW | arch',4.027*k,y,h-.278,0 if k<0 else pi)
    timbers(q,-4.119,4.119,7.181,18.969,h-.202,h-.031,.33,'qsBook' if not upper else B)
    for j in range(1,5):
        q.b(0,7.11+j*2.355,h-.022,8.37,.062,.063,'sqGilt','Panel')
    for i in(-1,0,1):q.b(i*2.141,13.037,h-.026,.069,11.934,.067,'sqGilt','Panel')
    for y in(10.202,15.837):
        for x in(-1.94,1.94):
            q.place('DW | pendant '+str(int(upper)),x,y,h)
            q.light('Reading lamp',(x,y,h-(4.05 if upper else 2.61)),188.,2.41,2.41,colour=(1.,.847,.617))
    q.light('Rear glazing',(.0,19.392,4.513),283,2.372,3.792,(.0,11.052,2.203),(.877,.915,1.))
    for k in(-1,1):q.light('High leaded lights',(3.977*k,15.942,4.368),264,4.173,3.427,(1.332*k,14.511,1.432),(.898,.922,1.))

def room_floor(q,h,mat):
    p=box(-4.412,7.044,4.412,19.214).union(Polygon([(-2.272,18.456),(2.272,18.456),(1.467,20.472),(-1.459,20.472)]))
    extrude(q,'Floor boards',p,h-.217,h,mat)
def stack(q,z=0,sparse=False):
    q.place('DW | case',.0,.0,z)
    for j in range(5):
        if sparse and j%2==0:continue
        q.place('QS | books '+str((j+int(q.x*5))%6),0,-.082,z+.149+j*.334,scale=(.969,.911,.98))
def cabinet_bust(t,x,y):
    q=t.sub(x,y,1.903)
    q.c(0,0,.036,.145,.066,'qsLime','Support')
    q.c(0,0,.12,.069,.109,'qsLime','Support')
    g.sphere('Marble',q.p(0,0,.237),(.174,.124,.149),M,9,6)
    q.c(0,0,.362,.072,.164,M,'Collar',8)
    g.sphere('Marble',q.p(0,0,.488),(.104,.092,.138),M,9,6)
def lecture():
    g.group(K+'02 · raised ground lecture room')
    q=A.sub(z=Q);side_shell(q,False)
    room_floor(q,0,'oakLight')
    for j in range(42):q.b(-4.032+j*.197,13.134,.001,.0028,11.87,.003,'oakMid','Board joint')
    q.place('DW | pendant 0',0,12.69,7.704,.027,(.981,.981,1.112))
    q.light('Lecture room chandelier',(0.,12.69,4.497),117.,1.46,1.46,colour=(1.,.811,.59))
    # The Victorian form of the chamber includes the recessed south-facing bay.
    for s in (-1,1):
        for j in range(11):
            t=q.sub(3.857*s,7.946+j*.974,0,-pi*s/2)
            if j in (0,5):t.place('DW | bracket',0,0.)
            else:stack(t,sparse=j%3==0)
        for y in (12.971,14.223):cabinet_bust(q,3.871*s,y)
        panelled(q.sub(3.106*s,18.733),2.337,1.93)
        q.b(3.137*s,18.733,3.531,1.614,.117,2.219,'qsGold','Gilt frame')
        q.b(3.137*s,18.652,3.531,1.479,.092,2.091,B,'Canvas')
        q.b(3.137*s,18.586,3.531,1.317,.052,1.916,'sqLapis','Oil')
        # Simple oval portrait silhouettes with a lit collar, not copies of paintings.
        g.sphere('Portrait',q.p(3.137*s,18.554,3.136),(.443,.028,.681),'sqWineGlass' if s<0 else 'qsInk',11,6)
        g.sphere('Collar',q.p(3.137*s,18.514,3.646),(.159,.027,.243),'qsWarm',10,6)
        g.sphere('Portrait',q.p(3.137*s,18.526,3.915),(.193,.032,.25),'sqGilt',11,6)
        g.sphere('Portrait',q.p(3.154*s,18.514,4.077),(.182,.02,.161),'oakDark',11,6)
        for k in(-1,1):q.rod((3.137*s+.363*k,18.516,3.538),(3.137*s+.171*k,18.509,3.147),.087,'qsInk','Painting',7,.065)
        q.rod((3.137*s+.194,18.509,3.156),(3.137*s-.174,18.485,3.331),.048,'sqGilt','Painting',7,.041)
        q.b(s*2.772,15.228,.824,1.612,.657,.109,T,'Writing desk')
        for u in(-.689,.689):
            for v in(-.229,.229):q.b(s*2.772+u,15.228+v,.407,.054,.051,.818,B,'Leg')
        q.place('QS | papers',s*2.766,15.217,.899)
    panelled(q.sub(0,20.031),2.668,1.971)
    q.b(0,18.383,.446,3.504,1.428,.892,B,'Dais');q.b(0,18.383,.908,3.614,1.518,.091,T,'Top')
    q.b(2.108,16.672,.589,.785,.614,1.172,T,'Lectern')
    q.b(2.108,16.672,1.192,.89,.694,.106,B,'Desk')
    for k in(-1,1):
        for i in range(5):
            for j in range(6):
                x=k*(.927+i*.567);y=9.021+j*.938
                q.place('DW | seat '+str(int(j in (2,3))),x,y,0,pi+.014*sin(x*271))
    q.shot(680,'Dr Williams’s Library • historical lecture room',(0.,7.483,1.72),(0,17.156,3.831),16)
def gallery_rail(f,w):
    f.b(0,0,.983,w,.127,.091,B,'Balcony rail')
    f.b(0,0,.131,w,.067,.225,'qsSteel','Fretwork')
    for j in range(round(w/1.143)+1):
        x=-w/2+j*w/round(w/1.143)
        f.b(x,0,.483,.056,.055,.966,'qsSteel','Rail')
        f.bulb(x,0,.917,.043,'qsGold','Finial',7)
    for j in range(round(w/.191)):
        x=-w/2+(j+.5)*w/round(w/.191)
        f.rod((x,-.047,.139),(x,.042,.139),.043,'qsSilver','Quatrefoil',5)
def reading_room():
    g.group(K+'03 · raised library and gallery')
    q=A.sub(z=L);side_shell(q,True)
    room_floor(q,.0,'sqBurgundy')
    h=ELEV[3]-L
    y=7.068
    for s in(-1,1):
        x=s*3.415
        q.b(x,13.821,h-.124,1.725,10.766,.248,B,'Gallery')
        q.b(x,13.821,h-.026,1.686,10.714,.054,'oakMid','Boards')
        gallery_rail(q.sub(2.595*s,13.791,h,pi/2),10.637)
        for j in range(10):
            t=q.sub(3.828*s,8.07+j*.998,0,-s*pi/2)
            stack(t,sparse=True);stack(t,1.892,True)
            if j<5:stack(t,h,True);stack(t,h+1.891,False)
        for j in range(5):
            t=q.sub(3.51*s,8.515+j*2.507)
            t.b(0,0,1.931,1.261,.201,3.796,B,'Case end')
            t.b(-.626*s,0,1.878,.205,.284,3.784,'qsLime','Column')
            t.b(-.626*s,0,3.556,.266,.36,.259,'qsGold','Corbel')
            t.c(-.913*s,0,5.614,.016,3.626,'qsGold','Hanger',6)
            for j in range(7):t.b(0,0,.363+j*.466,1.234,.474,.054,T,'Shelf')
        q.b(1.534*s,15.167,.727,1.364,3.146,.108,T,'Reading table')
        for i in range(4):
            q.place('DW | seat 0',2.371*s,14.022+.816*i,0,pi*s*.5)
            q.place('QS | papers',1.542*s,14.131+.741*i,.796,pi*s*.5)
        for a in(-.539,.539):
            for b in(-1.401,1.401):q.b(1.534*s+a,15.167+b,.354,.082,.081,.702,B,'Leg')
        panelled(q.sub(s*3.146,18.741),1.934)
    q.b(0,7.783,h-.123,8.519,1.43,.247,B,'Bridge')
    gallery_rail(q.sub(0.,8.439,h),5.288)
    for j in range(3):q.b(j*.667-1.644,11.613,.167,.577,.468,.331,'qsOat','Archive box')
    q.shot(681,'Dr Williams’s Library • upper stacks',(1.941,8.638,1.627),(-.829,15.721,2.908),19)
    q.shot(682,'Dr Williams’s Library • gallery',(1.925,7.74,h+1.51),(-.921,15.117,3.728),18)
def climb():
    g.group(K+'04 · return stair and lobby')
    legs=[]
    for i in range(5):
        z0,z1=ELEV[i:i+2];a=A.sub(z=z0);h=z1-z0
        a.b(1.141,6.421,-.127,10.921,2.008,.253,'oakMid','Passage floor')
        a.b(0.,2.324,-.127,8.239,6.599,.254,'oakLight'if not i else'qsFelt','Floor')
        if not i:
            a.b(5.347,9.775,-.131,2.329,4.951,.262,'oakMid','Stair foot')
            a.b(0.,1.137,.012,2.37,3.53,.024,'sqBurgundy','Runner')
        if i>=4:a.b(5.397,9.851,-.131,2.381,4.968,.263,'oakMid','Head')
        a.b(0.,2.244,h-.274,8.211,6.662,.047,'qsLight','Ceiling')
        a.b(.946,6.031,h-.273,10.817,2.552,.049,'qsLight','Ceiling')
        a.b(0.,5.12,h-.451,8.2,.407,.342,M,'Lintel')
        for x in(-2.491,2.491):
            a.c(x,4.89,h*.5,.149,h,M,'Pier',8)
            a.c(x,4.89,h-.491,.239,.278,'qsGold','Capital',8)
        for s in(-1,1):
            q=a.sub(s*4.031,2.354,0,-s*pi/2)
            panelled(q,5.69,1.339)
            for j in(-1,1):poster(q,1.387*j,-.142,2.209,1.097,1.284,'sqBurgundy','',seed=7+j)
        a.place('DW | pendant 0',0,2.271,h-.258,0,(.658,.658,.716))
        a.light('Lobby',(.0,2.284,h-2.103),133,2.644,1.517)
        a.light('Passage',(1.677,6.123,h-.316),112,3.339,.847)
        if i in (0,2,3):
            for s in(-1,1):a.b(s*2.576,7.083,h/2,3.161,.197,h,'qsWarm','Return')
            a.b(0.,7.083,(h+2.69)/2,2.233,.197,h-2.69,'qsLight','Header')
            for s in(-1,1):
                a.b(s*.981,7.087,1.284,.127,.284,2.616,B,'Jamb')
                panel(a.sub(s*.969,7.013,0,-s*(2.819 if i==3 else 1.527)),-.446*s,0.,.011,.892,2.548,B,'Open leaf')
            a.b(0.,6.981,2.668,2.158,.276,.215,B,'Door head')
        else:a.b(0,7.089,h*.5,8.561,.217,h,'qsWarm','Partition')
        if i<3:
            s=a.sub(5.391,7.424,0)
            ways=stairs(s,h,13,1.099,.247,'oakMid','qsInk',i<2)
            legs.append([s.p(*p)for p in ways])
    t=A.sub(z=Q)
    t.shot(679,'14–15 Gordon Square • historical frontage',(-5.653,-15.184,1.983),(0.,-.643,8.817),13)
    start=[(147.294,100.897,.061),(147.566,96.988,-.012),(148.841,94.71,-.011),(149.416,92.317,.041)]
    start.extend(t.p(0,-2.143-i*.347,-.171*i) for i in range(8,-1,-1))
    start.extend(t.p(0,y,.0)for y in(-1.69,-.334,1.191,4.229,6.233,8.291,12.313,15.374,16.522))
    walk('Dr Williams’s Library • historical reconstruction • from Gordon Square to the lecture hall',start)
    u=[t.p(0.,y,0.)for y in(1.191,4.713,5.721)]+[t.p(x,y,0)for x,y in((.634,6.201),(1.371,6.419),(3.981,6.419),(4.651,6.478))]
    def turn(i):
        s=A.sub(z=ELEV[i])
        return [s.p(x,y,0)for x,y in((5.948,6.418),(5.728,6.064),(5.231,6.041),(4.971,6.322))]
    u+=legs[0]+turn(1)+legs[1]
    def inward(i):
        s=A.sub(z=ELEV[i])
        return [s.p(x,y,0)for x,y in((5.865,6.401),(5.349,6.154),(4.387,6.157),(.943,6.201),(.22,6.401),(.011,6.822),(.0,7.447),(.0,7.961))]
    walk('Dr Williams’s Library • historical reconstruction • the reading room',u+inward(2)+[A.p(0,11.832,L),A.p(0,16.317,L)])
    walk('Dr Williams’s Library • historical reconstruction • the gallery',u[-2:]+turn(2)+legs[2]+inward(3)+[A.p(2.972,7.914,ELEV[3]),A.p(3.191,8.674,ELEV[3]),A.p(3.191,15.914,ELEV[3])])
def build():
    if not any(k[0]=='SQ | chimney'for k in g.DATA):
        import squares_houses as houses
        houses.proto()
    hall_proto();envelope();lecture();reading_room();climb()
def damask():
    import bpy,finishes
    mat=bpy.data.materials.get(P)
    if not mat or not mat.node_tree:return
    nt=mat.node_tree;bs=nt.nodes.get('Principled BSDF')
    if not bs or nt.nodes.get('DW • damask'):return
    def make(type,x,y,label):
        a=nt.nodes.new('ShaderNode'+type);a.location=x,y;a.name=a.label=label;return a
    def bind(a,b):nt.links.new(a,b)
    def op(kind,a,b,x,y):
        n=make('Math',x,y,kind);n.operation=kind;bind(a,n.inputs[0])
        if isinstance(b,(float,int)):n.inputs[1].default_value=b
        elif b:bind(b,n.inputs[1])
        return n.outputs[0]
    pt=make('NewGeometry',-2162,32,'DW • damask').outputs['Position']
    xyz=make('SeparateXYZ',-1951,301,'Paper roll');bind(pt,xyz.inputs[0])
    u=op('ADD',xyz.outputs[0],xyz.outputs[1],-1721,652)
    s=op('MULTIPLY',xyz.outputs[2],15.72,-1724,191)
    c=op('COSINE',s,None,-1514,68)
    stem=op('MULTIPLY',u,21.313,-1527,671)
    phase=op('ADD',stem,c,-1325,485)
    leaf=op('COSINE',phase,None,-1138,473)
    detail=make('TexNoise',-1508,-276,'Pigment');bind(pt,detail.inputs[0]);detail.inputs['Scale'].default_value=21.;detail.inputs['Detail'].default_value=4.11
    seed=op('MULTIPLY',detail.outputs[0],2.427,-1127,-211)
    centre=op('ADD',leaf,c,-913,349)
    cut=op('ADD',centre,seed,-679,161)
    mix=op('MULTIPLY',cut,.273,-445,118)
    ramp=make('ValToRGB',-228,286,'Printed gold and cream')
    rr=ramp.color_ramp
    for i,(v,hexkey)in enumerate(((0,'755732'),(.205,'A78755'),(.267,'DBCA9A'),(.491,'E3D3AA'),(.57,'8D6D4A'),(.645,'D2B88C'),(.788,'8B704D'),(.836,'E5D5A6'))):
        a=rr.elements[i]if i<2 else rr.elements.new(v)
        a.position=v;a.color=finishes.rgb(hexkey)
    bind(mix,ramp.inputs[0]);bind(ramp.outputs[0],bs.inputs['Base Color'])
    bump=make('Bump',-159,-141,'Surface');bind(mix,bump.inputs['Height']);bump.inputs['Distance'].default_value=.00133;bump.inputs['Strength'].default_value=.456
    bind(bump.outputs[0],bs.inputs['Normal'])

