"""25 Gordon Street. From the raised side pavement to the red brick bays and
the exposed staircase visible over the rounded Massey projection booth.
Both ground routes keep the datum of the inherited accessible entrance.
"""
from maps_math import *
from maps_envelope import edgeframe
from maps_massey import F28
BASE='44 No 25 Gordon Street / 07 '
STEEL='nIron'
def rail(q,x,X,y,z,Z,count=12):
    for u in(.493,1.029):q.tilt('Handrail',(x,z+u),(X,Z+u),y,.047,.046,STEEL,.004)
    for j in range(count+1):
        t=j/count
        w=.039 if j%4==0 else .021
        q.b('Guard rail',x+t*(X-x),y,z+t*(Z-z)+.493,w,.037,1.057,STEEL)
def rear():
    g.group(BASE+'Court / staircase above the theatre')
    q,_=edgeframe(6)
    # Two runs between storeys, half landing at the left as seen from the
    # projection box. Flights land just beside the row of high rear windows.
    levels=(10.183,L[4],L[5],L[6],L[7],L[8])
    lo,hi=-1.412,1.338
    x,X=lo-1.088,hi+1.144
    a,b=-2.808,-.462
    for u in(x,X):
        for v in(a,b):
            q.b('Column',u,v,19.311,.126,.126,18.403,STEEL)
            q.b('Base plate',u,v,10.157,.291,.304,.052,METAL)
    for j,h in enumerate(levels):
        u=.775 if j==5 else .131
        q.slab('Stair landing',hi,X,a,u,h-.147,h-.012,'mpSlate')
        q.b('Deck edge',(hi+X)/2,a,h-.091,X-hi,.127,.201,STEEL)
        for v in(a,b):
            q.b('Joist',(hi+X)*.5,v,h-.208,X-hi,.125,.138,STEEL)
            rail(q,hi,X,v,h,h,8)
        rail(q.at(X,0,T),a,b,0,h,h,13)
        # At the return the screen is a closed painted door. Upper floors
        # sit in the corresponding slope of the mansard.
        y=.694 if j==5 else .044 if j==4 else -.023
        t=q.at(1.843 if j<4 else 1.687,y,z=h)
        t.b('Rear door',0,-.017,1.119,1.146,.083,2.197,'mpSlate')
        frame(t,0,-.055,1.136,1.178,.104,2.261,.081,'nWash',.003,bottom=False)
        screen(t,.014,-.087,1.537,.556,.872,1,1,'sash','darkglass')
        t.b('Horizontal bar',-.368,-.141,1.016,.227,.057,.041,'steel')
        t.b('Apron',.0,-.188,.014,1.203,.551,.082,STEEL)
        if j==len(levels)-1:break
        H=levels[j+1]
        c=(h+H)*.5
        q.slab('Return landing',x,lo,a,b,c-.171,c-.014,'mpSlate')
        rail(q.at(x,0,T),a,b,0,c,c,13)
        for v in(a,b):
            q.b('Return joist',(x+lo)*.5,v,c-.132,lo-x,.141,.222,STEEL)
            rail(q,x,lo,v,c,c,8)
        for side,base,top,y in ((-1,h,c,-1.004),(1,c,H,-2.251)):
            x0,x1=(hi,lo) if side<0 else (lo,hi)
            n=12 if j==0 else 10
            run=(x1-x0)/n
            rise=(top-base)/n
            for i in range(n):
                z=base+rise*(i+1)
                q.b('Folded stair pan',x0+(i+.5)*run,y,z-.042,abs(run)+.021,1.081,.066,'mpRail')
                q.b('Nose',x0+(i+.015)*run,y,z-.037,.046,1.082,.044,'nIron')
            for v in (y-.534,y+.534):
                q.tilt('Flanking steel',(x0,base-.061),(x1,top-.061),v,.089,.215,STEEL)
                for sign in (-1,1):
                    q.tilt('Flange',(x0,base-.061+sign*.109),(x1,top-.061+sign*.109),v,.118,.031,STEEL)
                rail(q,x0,x1,v,base+.079,top+.079,17)
        # Angle braces tie the extended frames to four steel posts.
        for u,v in ((x,lo),(X,hi)):
            for t in(a,b):
                q.tilt('Brace',(u,h+.142),(v,h+1.133),t,.084,.113,STEEL)
    # Vent run and multi-course lead flashing over the theatre's flat roof.
    f,_=edgeframe(5)
    for t in (q,f):
        for z in (10.272,10.431):t.b('Roof flashing',0,-.079,z,13.418,.152,.087,'lead')
        for i,xp in enumerate((-3.689,-3.393,3.533)):
            t.col('Soil pipe',xp,-.194,18.036,.058 if i!=1 else .031,15.803,STEEL,10)
            for k in range(9):
                z=10.716+k*1.799
                t.col('Clamp',xp,-.195,z,.076,.061,METAL,8)
                t.b('Support',xp,-.099,z,.055,.217,.067,STEEL)
        for j in range(12):t.b('Vent brick',-5.931+.148*j,-.017,14.126,.121,.047,.117,'nMantel')
    f.b('Duct',2.331,-.399,12.514,.766,.759,4.83,'lead')
    for i in range(7):f.b('Band',2.331,-.406,10.442+.671*i,.817,.818,.055,'mpRail')
    f.b('Weather hood',2.451,-.209,14.733,.985,1.199,.807,'lead')
    for j in range(10):f.b('Louvre',2.451,-.869,14.46+.067*j,.935,.161,.042,METAL)
def ramp():
    g.group(BASE+'Ribbed footbridge and kerb')
    q=M
    # The existing interior threshold is only 81 mm above model datum. Preserve
    # the lateral order and texture, compress the steps and horizontal landing.
    a,b=4.366,10.421
    y,Y=-1.849,-.328
    h,H=.132,.064
    q.slab('Stone flags',2.002,a,y,-.683,.024,h,'nStone',.004)
    for x in(2.038,2.914,3.752):q.b('Joint',x,-1.255,.133,.007,1.113,.003,'nGrout')
    for j in range(3):
        x=1.141+.287*j
        z=.081+.023*j
        q.b('Lateral step',x+.143,(y+Y)/2,z-.049,.289,Y-y,.098,'nCast',.004)
        q.b('Anti-slip insert',x+.052,(y+Y)/2,z,.031,Y-y-.027,.006,STEEL)
    q.tilt('Galvanised ramp',(a,h-.036),(b,H-.036),(y+Y)/2,Y-y,.069,METAL,.004)
    for i in range(125):
        t=(i+.5)/125
        q.b('Transverse grip',a+(b-a)*t,(y+Y)/2,h+(H-h)*t+.001,.016,Y-y-.059,.011,'mpCharcoal')
    for v in(y,Y):
        q.tilt('Mild steel channel',(a,h),(b,H),v,.066,.136,STEEL)
        for i in range(9):
            t=i/8
            q.b('Guard support',a+t*(b-a),v,h+t*(H-h)+.538,.041,.047,1.103,STEEL)
            q.b('Mounting plate',a+t*(b-a),v,h+t*(H-h)+.077,.106,.111,.053,STEEL)
        for z in(.173,1.078):
            q.rod('Handrail',(a,v,h+z),(b,v,H+z),.027,STEEL,8)
    for j in range(48):
        t=j/48;x=a+t*(b-a)
        q.b('Infill',x,y,h+t*(H-h)+.576,.017,.021,.958,STEEL)
    # The glass return belongs to the three side treads at the left.
    q.b('Coping',1.628,y,.135,1.147,.161,.172,'nStone',.005)
    q.b('Clear side',1.628,y,.696,1.126,.015,.959,'clearPane')
    for x in(1.082,2.171):q.b('Glazing stop',x,y,.667,.034,.069,1.068,STEEL)
    q.b('Handrail',1.628,y,1.173,1.164,.087,.052,STEEL,.006)
    q.rod('Wall rail',(.88,-.391,.988),(2.049,-.391,1.135),.027,STEEL,8)
    for x in(1.038,1.915):q.rod('Bracket',(x,-.389,1.041),(x,-.195,.969),.019,STEEL)
def entry():
    g.group(BASE+'Students’ Union portal')
    q=M.at(3.181)
    for s in(-1,1):
        f=q.at(1.326*s)
        f.b('Ashlar reveal',0,-.177,1.532,.503,.279,2.941,'nStone')
        for j in range(9):
            h=.209+.302*j
            w=.481 if j%2 else .573
            f.b('Stone pier',s*(w-.481)*.5,-.262,h,w,.179,.298,'nCast'if j%3 else 'nStone',.004)
        for z,d,h in((.278,.423,.097),(.413,.387,.073),(2.589,.381,.093),(2.727,.459,.121),(2.829,.433,.059)):
            f.b('Collar',s*.03,-d*.5,z,.669,d,h,'nStone'if z<1. else 'nCast',.003)
        f.b('Bolection',-s*.237,-.229,1.491,.073,.231,2.316,'nStone',.007)
        f.b('Black lining',-s*.251,-.092,1.416,.085,.269,2.702,'nEbon')
    q.b('Key pad',1.291,-.381,1.147,.167,.061,.207,INK,.007)
    frame(q,1.291,-.411,1.147,.152,.019,.199,.009,METAL,.001)
    q.b('Status',1.291,-.427,1.207,.055,.014,.008,'signalGreen')
    q.b('Lintel',0,-.173,2.718,2.159,.327,.189,'nIron',.005)
    q.b('Portal capping',0,-.309,3.463,3.092,.349,.094,'nStone',.006)
    q.b('Outer bead',0,-.376,3.514,3.184,.413,.057,'nCast',.005)
    q.b('Lower bead',0,-.418,2.836,2.804,.053,.047,METAL,.003)
    # Upright timber chalk board set to the right of the door.
    f=q.at(1.572,-.707,.132)
    f.b('Timber back',0,0,.588,.681,.126,.942,'mpHazel',.003)
    f.b('Chalk board',0,-.067,.588,.626,.017,.893,'mpCharcoal')
    for s in(-1,1):f.b('Foot',s*.274,-.012,.15,.068,.352,.062,'wood')
    for words,z,size in(('STUDENTS’  UNION',.934,.055),('OPEN',.774,.169),('TODAY',.607,.129),('GORDON’S  CAFÉ',.414,.062),('THE  HANGER',.284,.078)):
        f.txt(words,0,-.079,z,size,'mpWhite'if z>.47 else 'mpCorn')
    # Glazed canopy panels, iron outriggers, small lamps and shopfront fascia.
    f=M
    for i in range(12):
        x=(i-5.5)*1.968
        f.b('Canopy web',x,-1.032,3.719,.051,1.862,.169,STEEL)
        f.b('Canopy flange',x,-1.045,3.646,.111,1.874,.038,METAL)
        f.rod('Tie rod',(x,-.024,4.913),(x,-1.892,3.856),.022,'nIron',7)
        f.rod('Clevis plate',(x,-.06,4.919),(x,.021,4.919),.093,'nIron',7)
        f.b('Turnbuckle',x,-1.852,3.874,.123,.116,.159,METAL,.006)
        if i<11:
            f.b('Glazed shelter',x+.984,-1.154,3.707,1.887,1.371,.029,'glass')
            if i%2:
                f.col('Lamp',x+.984,-1.494,3.666,.167,.078,STEEL,15)
                f.col('Lamp lens',x+.984,-1.494,3.622,.137,.019,'mpGlow',15)
    f.b('Gutter',0,-1.953,3.834,22.898,.131,.131,'lead',.006)
    for i in(-3,-2,-1,0,2,3):
        u=f.at(i*3.181)
        u.b('Architrave',0,-.247,3.137,2.525,.109,.133,'nCast',.004)
        u.b('Cill',0,-.238,.582,2.551,.272,.084,'nStone',.003)
        u.b('Drip edge',0,-.353,.531,2.493,.056,.033,'nGrout')
        for j in range(15):
            a=(j-7)*.161
            u.shape('Rubbed brick',[(a-.076,3.229),(a+.076,3.229),((a+.076)*1.077,3.53),((a-.076)*1.077,3.53)],-.101,.026,'terracotta'if(j+i)%4 else 'redbrick')
        if i in(-2,2):
            u.b('Shop header',0,-.265,2.751,2.272,.046,.437,'nEbon')
            u.txt('THE   HANGER'if i<0 else 'GORDON’S   CAFÉ',0,-.293,2.754,.176,PAPER)
    f.light('Gordon Street | doorway',3.156,-1.236,3.459,38.,2.282,1.501,c=(1.,.824,.66))
def walks():
    path=cap.ROUTES['Gower Place • Kathleen Lonsdale to Physics']
    start=cap.ROUTES['Mathematics • Gordon Street to the fourth floor'][0]
    # Join directly to the two pre-existing walks, including the existing
    # Gower Court step treads and the sill before the SU entrance.
    stem=list(reversed(path[7:]))
    turn=[(-1.774,-30.167,.055),(-1.937,-31.488,.052),(-2.515,-32.471,.055),
          (-3.604,-32.849,.053),(-7.341,-32.943,.057),(-14.388,-32.989,.062),
          (-29.634,-32.958,.057),(-31.106,-32.937,.052),(-32.131,-32.612,.049),
          (-33.005,-31.866,.052),(-34.414,-29.526,.052),(-35.483,-25.071,.052)]
    cap.route('Physics | Gower Court to 25 Gordon Street',stem+[P.p(x,y,h+1.62)for x,y,h in turn]+[start])
    path=cap.ROUTES['Physics • Gower Court through the E gallery']
    cap.route('Physics | from the E gallery to Harrie Massey',list(reversed(path[1:13]))+[P.p(.517,-9.637,1.66),cap.ROUTES['Harrie Massey | middle doors to the front row'][0]])
def views():
    cam(M,1492,'25 Gordon Street | former University Hotel',(19.312,-14.172,4.604),(6.763,-.472,8.715),15.574,.177,-.072,.853)
    cam(M,1493,'25 Gordon Street | student entrance',(1.379,-5.062,1.692),(3.071,-.486,1.781),19.784,.058,-.127)
    cam(F28,1494,'The stairs above the projection booth',(.198,-13.841,1.653),(-.797,6.524,7.224),16.486,.177,-.049,.833)
    cam(F28,1495,'Gower Court | between chimneys',(4.158,1.552,20.742),(.314,13.112,19.847),16.195,.045,-.091,1.)
    cam(M,1496,'25 Gordon Street | dormers and sashes',(-8.841,-11.312,26.437),(-2.814,.052,25.381),23.329,.007,-.183)
    cam(M,1497,'Gordon Street | under the two flags',(8.192,-3.137,1.672),(2.632,-1.022,1.453),19.491,.078,-.118)
    cam(P,1498,'Mathematics | turning into Gower Place',(-33.474,-36.682,1.669),(-19.959,-31.531,3.778),18.576,.104,-.081)
    cam(P,1499,'Harrie Massey | looking towards Physics',(.206,-16.111,1.693),(-1.646,-6.384,2.079),18.213,.043,-.167)
def build():
    rear();ramp();entry();walks();views()
