"""Seminars at 25 Gordon Street and an interpreted, unassigned tutorial office.
The seventh floor rooms share an original geometry-themed open-day programme.
The eighth floor stops at a sample academic workspace and a closed office corridor.
"""
from maps_math import *
from maps_graphics import panel,stroke
from maps_life import roundtable,photocopier,blinds
def overhead(f,centres,h=2.776):
    for x,y in centres:
        q=f.at(x,y)
        q.b('Ceiling track',0,0,h,.249,1.781,.096,'mpIvory')
        q.b('Diffuser',0,0,h-.059,.207,1.732,.026,'mpGlow')
        for i in(-1,1):q.b('Side',.119*i,0,h-.028,.02,1.796,.099,'mpRail')
        q.light('Maths | seminar',0,0,h-.187,68.,2.864,2.266)
def knot(q,size,m=GOLD):
    # Trefoil embedded in a torus with slope (2,3).
    def k(a):
        r=.66+.317*cos(3*a)
        return size*r*cos(2*a),size*.58*sin(3*a),size*r*sin(2*a)
    for j in range(96):q.rod('Trefoil knot',k(j*tau/96),k((j+1)*tau/96),size*.081,m,7)
def maths706():
    f=floor(7);g.group(D+'20 Seventh floor / 706')
    # West-facing dormers to one side, the seminar board on the dividing wall.
    hall_door(f.at(F7[0],8.891,pi),1.454,'Classroom','706','tForest',False,True,True)
    f.slab('Divider',-1.147,-.987,.285,8.89,-.019,2.928,'mpWhite')
    f.slab('End lining',-12.394,-12.174,.332,8.834,.0,2.941,'mpIvory')
    f.dado(-12.161,-11.352,8.765,'mpFelt')
    f.dado(-9.713,-1.154,8.761,'mpFelt')
    for x in(-10.544,-7.868,-4.721,-1.573):
        blinds(f,x,.619,2.181,1.311,.725)
        if x!=-1.573:radiator(f.at(x,.638,pi),0,1.43,.497)
    q=f.at(-1.203,4.675,T)
    a=q.at(.114,.0,pi)
    a.b('Board',0,-.068,1.667,5.101,.094,1.754,'boardGreen')
    frame(a,0,-.092,1.657,5.196,.111,1.818,.052,'mpRail',.003)
    a.b('Slider',0,-.144,1.641,.066,.071,1.784,'mpRail')
    a.b('Tray',.0,-.181,.766,5.131,.233,.049,'mpIvory')
    a.txt('Geometry and topology',-1.326,-.122,2.212,.171,PAPER)
    a.txt('Knots and their diagrams',-1.255,-.128,1.891,.129,'mpDisplay')
    a.txt('Trefoil    /    T(2,3)',-1.517,-.127,1.421,.164,'mpCorn')
    a.txt('Crossing number    3',-1.421,-.124,1.129,.143,PAPER)
    points=[]
    for j in range(180):
        t=tau*j/180
        points.append((.07*sin(t)+.248*sin(t)+.583*sin(2*t)+1.249,1.629-.204*cos(t)+.42*cos(2*t)))
    # Break each under-strand where the over-strand passes through.
    for k in range(3):
        stroke(a,[points[(k*60+j+17)%180]for j in range(56)],-.129-.004*k,.029,'mpIce')
    for j in range(7):a.b('Chalk',.238+.114*j,-.221,.801,.089,.031,.024,WHITE if j%3 else GOLD)
    a.b('Duster',-.863,-.184,.826,.212,.153,.076,'mpHoney')
    a.b('Raised screen',0,-.136,2.654,4.618,.183,.147,'mpParchment')
    clock(a.at(-3.026),2.238,.164)
    podium(a,1.737,-1.061,0,'mpHoney')
    taskchair(a,1.842,-.374,-.144,'tCivic',.887)
    q.b('Projector',0,4.343,2.501,.451,.387,.132,'mpWhite',.008)
    q.col('Bracket',0,4.344,2.672,.028,.317,INK,9)
    q.rod('Lens',(.086,4.129,2.491),(.086,4.174,2.491),.061,INK,12)
    q.col('Table base',1.087,1.097,.042,.362,.069,'mpRail',23)
    q.col('Column',1.087,1.097,.43,.123,.768,'mpSlate',16)
    q.col('Plinth',1.087,1.097,.884,.483,.149,'mpIvory',29)
    q.col('Pin',1.087,1.097,1.152,.007,.41,METAL,7)
    knot(q.at(1.087,1.097,z=1.354),.347)
    # Three two-place desks in each of six banks. No camera-only rows.
    for i in range(6):
        for j in(-1,0,1):
            p=q.at(j*1.573,2.498+i*1.166)
            desk(p,0,0,1.571,.529,.742,'mpBeech','tWire')
            for side in(-1,1):
                u=side*.378
                p.ins('Physics • chair '+str(2 if (i+j)%3 else 0),u,.568,0,r=.047*sin(i+j),s=.978)
                if (2*i+3*j+side)%5==0:p.ins('Maths | marked notebook',u,-.052,.768,r=.102,s=.842)
                if (j*2+5*i+side)%11==1:p.ins('Maths | journal',u,.018,.741,r=.098,s=.768)
                if(j*3+i*7+side)%13==3:p.ins('Maths | water bottle',u-.217,-.128,.744,s=.883)
            p.b('Grommet',0,-.196,.749,.114,.087,.019,'mpFelt',.003)
            p.b('Apron',0,-.223,.618,1.497,.051,.171,'mpHoney')
    notice(f.at(-6.551,8.747),'GEOMETRY AND TOPOLOGY',2.965,706,'mpHague')
    panel(f.at(-2.983,8.731),1,1.991)
    f.ins('Maths | backpack',-7.152,7.315,r=.213)
    f.ins('Maths | pot plant',-11.441,1.756)
    p=q.at(.0,10.821)
    p.b('Absorber',0,.074,1.328,5.237,.078,2.312,'mpSlate')
    for j in range(3):panel(p.at((j-1)*1.662,-.047),j+1,1.511,1.49)
    q.light('Maths | teaching',.0,1.793,2.469,78.,4.161,.883,(.0,.173,1.263))
    f.light('Maths | Gordon Street',-6.071,1.059,1.711,201,8.371,1.92,(-6.072,5.372,.676),(.787,.877,1.))
    overhead(f,[(x,y)for y in(2.266,4.986,7.416)for x in(-2.843,-6.286,-9.884)])
    cam(f,1475,'Maths 706 | Geometry and Topology Seminar',(-10.617,7.94,1.641),(-3.514,4.014,1.271),17.813,.026,-.233)
    cam(q,1476,'Maths 706 | from the seminar board',(-.295,.701,1.721),(.031,5.191,1.326),18.315,.038,-.282)
    cam(q,1477,'Maths 706 | trefoil diagram',(-.227,2.028,1.527),(-.156,.078,1.561),13.212,.018,-.347)
    cam(f,1478,'Maths 706 | dormer windows',(-9.493,3.858,1.641),(-7.844,.524,1.569),19.317,.013,-.487)
    cam(q,1479,'Maths 706 | trefoil',(1.574,1.876,1.484),(1.091,1.087,1.315),19.154,.011,-.36)
    f.walk('Mathematics 706 | seminar and trefoil',[(2.364,10.084,0),(-6.699,9.998,0),(-9.642,9.976,0),(-10.221,9.79,0),(-10.471,9.456,0),(-10.493,8.141,0),(-10.216,7.794,0),(-9.684,7.651,0),(-4.781,7.696,0),(-3.496,7.605,0),(-2.977,7.238,0),(-2.864,6.732,0),(-3.056,5.954,0)])
def maths707():
    f=floor(7);g.group(D+'21 Seventh floor / 707')
    hall_door(f.at(F7[1],8.89,pi),1.432,'Classroom','707','tForest',True,True,True)
    f.slab('End wall',8.839,8.991,.416,8.926,-.014,2.931,'mpWhite')
    f.dado(-.941,1.653,8.748,'mpFelt')
    f.dado(3.341,8.797,8.748,'mpFelt')
    for x in(1.573,4.721,7.868):
        radiator(f.at(x,.653,pi),0,1.573,.527)
    a=f.at(8.821,4.721,-T)
    frame(a,0,-.102,1.622,5.175,.123,1.794,.051,METAL,.003)
    a.b('Projection field',.0,-.057,1.624,5.089,.119,1.694,'mpWhite')
    a.b('Pen tray',0,-.196,.767,5.124,.224,.056,METAL)
    a.txt('Fluid mechanics',-1.162,-.127,2.146,.251,'mpOxford')
    a.txt('Flow past a cylinder',-1.119,-.127,1.779,.186,'mpBell')
    a.txt('Potential flow',-1.302,-.127,1.126,.163,'mpHague')
    # Conformal image of streamlines, sampled with non-intersecting upper/lower branches.
    for i in range(-7,8):
        u=i*.086
        if not i:continue
        v=[]
        for j in range(-60,61):
            a0=complex(j*.019,u)
            discr=(a0*a0-.43)**.5
            z=a0+discr if abs(a0+discr)>abs(a0-discr) else a0-discr
            v.append((1.101+.485*z.real,1.561+.485*z.imag))
        stroke(a,v,-.126-i*.001,.008,'mpSlate'if i%2 else 'mpAzure')
    a.rod('Flow section',(1.101,-.132,1.561),(1.101,-.142,1.561),.303,'mpHague',32)
    a.b('Screen',0,-.231,2.651,4.927,.186,.163,'mpGrey')
    for j in range(4):a.b('Pens',-.754+.144*j,-.189,.814,.133,.031,.029,('mpHague',NAVY,INK,'mpBell')[j])
    clock(a.at(-2.912),2.122,.168)
    podium(a,-2.183,-1.019,.0,'mpIvory')
    f.b('Projector',5.191,4.367,2.544,.337,.461,.129,'mpIvory',.016)
    f.col('Drop',5.152,4.451,2.683,.029,.319,INK,9)
    f.rod('Lens',(5.336,4.421,2.533),(5.383,4.423,2.533),.059,'nIron',14)
    # Four islands with six chairs each. Recessed outlets in shared table spines.
    for i,(x,y)in enumerate(((1.627,2.659),(4.981,2.661),(1.571,5.959),(4.944,5.948))):
        q=f.at(x,y)
        desk(q,0,0,1.256,2.315,.753,'mpBeech')
        q.b('Service spine',0,0,.764,.186,2.103,.031,METAL)
        for j in(-1,0,1):
            q.b('Power',0,.716*j,.781,.163,.223,.022,'mpCharcoal')
            for s in(-1,1):
                q.ins('Physics • chair '+str((i+j+(s>0))%3),.933*s,.738*j,0,r=-s*T+.077*cos(i+j))
                if(i+s+j)%3==1:q.ins('Maths | marked notebook',s*.359,j*.718,.756,r=s*T)
                if(i*3+j+s)%4==0:q.ins('Maths | pencil cup',.166*s,.722*j+.21,.756)
        if i%2:q.ins('Maths | backpack',.158,1.285,r=-.771)
    q=f.at(-.909,4.661,T)
    notice(q,'POSTGRADUATE SEMINARS',3.04,707,'mpDuck')
    for side in(-1,1):panel(q.at(side*2.721),5,1.644)
    f.ins('Maths | pot plant',8.059,1.276)
    overhead(f,[(x,y)for y in(2.096,4.814,7.516)for x in(.76,3.994,7.016)])
    f.light('Maths | Gordon Street',4.346,.914,1.824,179,7.554,1.713,(4.47,4.792,.421),(.781,.831,1.))
    cam(f,1480,'Maths 707 | group work',(2.676,8.101,1.678),(4.896,4.05,1.38),16.416,.038,-.284)
    cam(f,1481,'Maths 707 | from the board',(7.662,5.931,1.677),(2.251,4.009,1.297),18.374,.036,-.26)
    cam(f,1482,'Maths 707 | potential flow',(6.237,4.457,1.581),(8.688,4.563,1.549),17.041,.037,-.361)
    cam(f,1483,'Maths 707 | dormers and seminar tables',(.006,4.515,1.641),(4.994,2.763,1.273),18.227,.019,-.351)
    cam(f,1484,'Mathematics 7 | lecture corridor',(-4.427,10.546,1.632),(4.466,10.053,1.542),18.881,.021,-.246)
    f.walk('Mathematics 707 | postgraduate group work',[(2.364,10.084,0),(2.499,9.429,0),(2.546,8.781,0),(2.696,8.074,0),(3.206,7.51,0),(3.361,6.391,0),(3.364,4.977,0),(3.592,4.579,0),(4.121,4.356,0),(5.893,4.372,0),(6.699,4.401,0)])
    f.walk('Mathematics | between 706 and 707',[(-10.493,8.101,0),(-10.476,9.295,0),(-10.177,9.804,0),(-9.653,10.021,0),(-1.018,10.127,0),(1.733,10.098,0),(2.357,9.881,0),(2.514,9.482,0),(2.536,8.079,0)])
def eaves():
    g.group(D+'22 Eighth floor / office study')
    f=floor(8)
    hall_door(f.at(F8,8.884,pi),1.45,'Tutorial','Maths','mpHazel',False,True,True)
    for x in(-3.232,3.281):
        f.b('Office partition',x,4.855,1.392,.156,8.117,2.786,'mpIvory')
        a=f.at(x+(.101 if x<0 else-.101),4.737,T if x<0 else-T)
        a.dado(-3.607,3.821,0,'mpFelt')
        a.b('Picture rail',0,-.014,2.437,6.513,.043,.059,WHITE)
    for side in(-1,1):
        u=side*1.573
        radiator(f.at(u,1.198,pi),0,1.35,.424)
        blinds(f,u,1.338,2.077,1.334,.436)
    shelf=f.at(-3.079,4.163,T)
    bookcase(shelf,0,-.236,4,5,'mpBeech')
    shelf.b('Cabinet light',0,-.622,1.999,3.843,.099,.083,'mpFelt')
    shelf.b('Strip',0,-.622,1.951,3.751,.071,.024,'mpGlow')
    shelf.light('Maths | books',0,-.813,2.116,17.9,3.594,.254,(0,-.327,1.001))
    q=f.at(3.145,4.722,-T)
    q.panel(.0,-.021,1.407,3.627,1.477,'boardGreen','mpHazel',.071)
    q.txt('Variational methods',-.447,-.074,1.797,.167,'mpIvory')
    q.txt('Minimum paths',-.681,-.075,1.415,.136,GOLD)
    for j in range(7):
        stroke(q,[(.069+k*.024,1.184+.009*k+.043*j*sin(pi*k/58))for k in range(59)],-.079-j*.002,.008,'mpDisplay'if j else 'mpCorn')
    for i in(0,1):q.rod('Endpoint',(.069+1.392*i,-.092,1.184+.522*i),(.069+1.392*i,-.101,1.184+.522*i),.029,GOLD,9)
    q.b('Tray',0,-.154,.742,3.543,.122,.039,'mpHoney')
    desk(f,-.334,2.627,2.861,.934,.751,'mpHoney',INK)
    f.ins('Tutorial • desktop PC',.147,2.691,.754,r=-.162)
    f.ins('Tutorial • stack of books',-1.268,2.738,.753,r=.11)
    f.ins('Maths | journal',-.707,2.538,.756,r=.251)
    f.ins('Maths | mug',.756,2.563,.755)
    taskchair(f,.038,1.878,pi-.208,'tInk')
    for j in(-1,1):
        f.ins('Physics • chair 2',j*.644-.286,3.459,r=-.145*j)
    roundtable(f.at(1.023,6.411,.089),.69,3)
    f.ins('Maths | lounge chair',-2.364,6.939,r=1.292)
    f.ins('Maths | pot plant',2.456,2.224)
    f.ins('Maths | backpack',1.764,3.671,r=-1.273)
    notice(f.at(1.931,8.716),'WORKING GROUPS',1.849,802,'mpHague')
    panel(f.at(-2.921,7.322,T),2,1.667)
    panel(f.at(3.119,7.471,-T),7,1.391)
    overhead(f,[(x,y)for x in(-1.638,1.63)for y in(3.084,6.933)],2.58)
    f.light('Maths | upper dormers',.0,1.617,1.632,136.,4.557,1.316,(0,4.893,1.144),(.743,.861,1.))
    cam(f,1485,'Mathematics 8 | upper landing',(4.274,13.836,1.639),(2.051,10.342,1.396),18.73,.036,-.164)
    cam(f,1486,'Mathematics 8 | under the eaves',(-.449,8.041,1.616),(.043,3.366,1.411),16.568,.028,-.261)
    cam(f,1487,'Mathematics 8 | by the dormers',(1.934,2.186,1.626),(-1.449,4.643,1.269),17.887,.021,-.202)
    cam(f,1488,'Mathematics 8 | reading chair',(-.607,5.536,1.487),(-2.488,6.57,1.092),21.37,.017,-.289)
    cam(f,1489,'Mathematics 8 | tutorial board',(.517,3.997,1.441),(3.133,4.409,1.502),21.581,.027,-.221)
    cam(f,1490,'Mathematics 8 | view towards the Bartlett',(-1.382,2.052,1.678),(-1.143,-6.399,-1.581),20.621,-.014,-.737)
    cam(f,1491,'Mathematics 8 | gallery',(1.921,10.158,1.616),(-7.996,10.006,1.531),18.801,.029,-.251)
    f.walk('Mathematics | tutorial under the eaves',[(2.364,10.084,0),(.741,10.016,0),(.024,9.84,0),(-.288,9.559,0),(-.326,8.364,0),(-.516,7.986,0),(-.893,7.302,0),(-1.016,5.683,0),(-.536,4.644,0),(.923,4.217,0),(1.66,3.973,0)])
    f.walk('Mathematics | top-floor study to the dormer',[(-1.016,5.683,0),(-1.953,4.591,0),(-2.144,3.661,0),(-2.157,2.692,0),(-2.079,2.12,0),(-1.745,1.872,0)])
def build():
    maths706();maths707();eaves()
