"""L-shaped 25 Gordon Street. The common room, quiet room, two small raked theatres
and upper office are representative reconstructions within the former hotel shell.
Lighting, furniture and blackboard diagrams are geometry local to the building.
"""
from teaching_parts import *
from bartlett_ssees import extrude
import unionlife as su
M=Room(su.A.x,su.A.y,su.A.a)
L={3:su.PH,4:15.051,5:18.526,6:21.986,7:25.381}
D='56 Mathematics / 25 Gordon Street / '
def floor(i):return M.at(z=L[i])
def stairs(i):
    f=floor(i);z=L[i];rise=L[i+1]-z;n=11 if i==3 else 10
    d=2.856/n;h=rise/(2*n)
    f.slab('Half landing',1.064,5.347,17.063,19.355,rise/2-.208,rise/2,'nSoot')
    for lane in range(2):
        x=2.157+2.093*lane
        for j in range(n):
            a=14.224+d*(j+.5 if lane==0 else n-.5-j)
            level=(lane*n+j+1)*h
            f.b('Concrete incline',x,a,level-h*.694,2.089,d+.008,h*1.388,'nSoot')
            f.b('Vinyl tread',x,a,level-.015,2.085,d-.005,.033,'nRock',.004)
            f.b('Contrast edge',x,a+(-1 if lane==0 else 1)*(d*.5-.026),level+.004,2.064,.046,.012,'tSun')
        for u in(-1,1):
            y,Y=(14.225,17.079)if not lane else (17.079,14.225)
            X=x+u*.965
            f.rod('Top rail',(X,y,.984+lane*rise/2),(X,Y,.984+(lane+1)*rise/2),.033,'tInk')
            f.rod('Bottom rail',(X,y,.154+lane*rise/2),(X,Y,.154+(lane+1)*rise/2),.017,'tInk')
            for j in range(22):
                t=j/21
                f.col('Spindle',X,y+(Y-y)*t,.507+rise*.5*(lane+t),.021 if not j%7 else .011,.958,'tInk',5)
    f.b('Line light',3.181,18.972,rise+.841,2.06,.094,.163,'opalWarm')
    f.light('Maths | stair',3.18,18.412,rise+1.114,166.,3.371,1.646)
def officewall(f,num):
    # Remote office doors along the return of a long, horizontal sash corridor.
    f.b('Door',0,-.031,1.064,.911,.049,2.143,F,.007)
    frame(f,0,-.068,1.086,1.034,.085,2.21,.062,A,.004,n='Lining',bottom=False)
    f.b('Kick plate',0,-.069,.061,.871,.031,.121,J,.006)
    f.b('Vision',.243,-.079,1.404,.151,.028,.847,'glass')
    f.b('Rose',.325,-.08,.979,.073,.031,.17,J,.007)
    f.rod('Lever',(.318,-.153,.992),(.134,-.153,.992),.019,J)
    f.b('Nameplate',.71,-.061,1.517,.304,.027,.192,I,.005)
    f.txt(str(num),.71,-.08,1.516,.092)
def shells():
    for i in (3,4,5,6):
        f=floor(i);h=L[i+1]-L[i]
        g.group(D+'0'+str(i-2)+' Vertical circulation • level '+str(i))
        if i<6:stairs(i)
        if i==3:continue
        a=su.PLAN.buffer(-.202,join_style='mitre')
        lining=su.PLAN.buffer(-.173,join_style='mitre').difference(su.PLAN.buffer(-.286,join_style='mitre'))
        extrude(f,'Inside face',lining,-.117,h-.044,W)
        extrude(f,'Concrete floor',a.difference(su.SA),-.204,-.011,'concreteFine')
        extrude(f,'Carpet',a.difference(su.SA),-.019,0,'carpetGrey')
        extrude(f,'Plaster ceiling',a if i==6 else a.difference(su.SA),h-.243,h-.221,'plasterWhite')
        for x in(.872,5.53):f.b('Stair wall',x,16.805,h/2,.297,5.941,h,W)
        f.b('Stair return',3.197,19.522,h/2,4.926,.325,h,W)
        f.b('Accent',3.197,19.341,1.572,3.863,.067,3.177,'tTeal'if i==4 else'tCivic')
        f.txt(str(min(6,i+1)),3.182,19.289,2.643,.96)
        if i==6:
            f.rod('Rail',(1.117,14.224,1.143),(3.223,14.224,1.143),.036,I)
            for j in range(21):f.col('Bar',1.117+.105*j,14.224,.573,.016,1.142,I,6)
        # Corridors meet at a T junction. The room numbers and their functions
        # correspond to the departmental handbook. Door positions are inferred.
        f.slab('West lobby',-13.647,.013,11.438,11.581,0,h-.201,W)
        f.slab('Core return',-.123,.011,11.536,13.618,0,h-.205,W)
        f.dado(-13.671,.016,11.424)
        f.wall(5.689,13.662,11.502,0,h-.2,W,[(8.112,1.697,2.22)]if i==5 else [])
        f.slab('East return',5.563,5.699,11.421,14.299,0,h-.201,W)
        f.wall(-13.643,13.629,9.306,0,h-.2,W,
               [(-12.387,1.619,2.226),(-1.438,1.618,2.226),(6.712,1.489,2.226)] if i==5 else [(.319,1.729,2.226)] if i==6 else [])
        for x in (-13.539,13.519):
            f.b('Return pier',x,10.339,1.583,.207,2.18,3.198,W)
        for x in (-11.524,-8.721,-5.846,-3.038,.183,3.614,6.121,9.426,12.317):
            strip(f,x,10.376,h-.247,.377,1.321)
        for x in(-9.184,-3.253,3.284,9.728):
            f.light('Maths | hallway '+str(i),x,10.395,h-.42,133,5.563,1.373)
        for x in (1.561,4.328):strip(f,x,12.64,h-.249,.346,1.457)
        f.light('Maths | landing',2.83,12.734,h-.418,98,3.679,1.582)
        f.b('Floor colour',.019,12.461,1.452,.034,1.578,2.891,'tCivic')
        r=f.at(.059,12.453,T)
        r.txt(str(i),0,-.032,2.051,.729)
        r.txt('MATHEMATICS',0,-.032,1.463,.159)
        r.txt('25  GORDON STREET',0,-.032,1.163,.089)
        for x in (-11.271,-7.373,-3.183):officewall(f.at(x,11.432),i*100+int(-x)+1)
        radiator(f.at(-1.454,11.426),0,1.682)
        for x in (-5.061,-9.121):notice(f.at(x,11.424),'DEPARTMENT OF MATHEMATICS'if x<-7 else 'SEMINARS',2.042,11+i)
        for x in(-4.421,4.481):f.b('Door head',x,10.376,h-.309,.258,2.178,.362,W)
        if i==5:
            notice(f.at(-7.323,9.406,pi),'Mathematics   /   Tutorials',2.689,32,'tSage')
            notice(f.at(3.667,9.407,pi),'Office hours',1.791,34,'tRose')
            f.dado(-11.498,-2.319,9.393)
            f.dado(-.555,5.918,9.393)
        if i!=5:
            for x in (-12.027,-8.325,-4.127,5.828,9.294,12.163):officewall(f.at(x,9.376,pi),i*100+int(x)+15)
            notice(f.at(-2.012,9.384,pi),'Lectures',1.867,5)
            notice(f.at(7.522,11.421),'Events',2.933,i)
            for x in(10.431,12.118):officewall(f.at(x,11.419),i*100+17+int(x))
        if i==4:
            f.b('Blue wall',.213,9.391,1.615,2.016,.056,3.211,'tCivic')
            u=f.at(.237,9.425,pi)
            u.txt('UCL',.158,-.023,2.473,.445)
            u.txt('MATHEMATICS',0,-.018,2.023,.189)
            u.txt('5   Lecture theatres 500 + 505',0,-.018,1.535,.114)
            u.txt('5   Common room and study',0,-.018,1.287,.114)
            u.txt('6   Departmental office',0,-.018,1.045,.114)
            # Geometric display suspended at the junction.
            plinth=f.at(2.803,9.682)
            plinth.b('Plinth',0,.049,.516,1.607,.653,1.032,'nWash',.01)
            plinth.b('Top',0,.049,1.071,1.659,.677,.067,'tWire',.006)
            plinth.b('Card',0,.383,.816,.984,.041,.171,I)
            plinth.at(0,.409,pi).txt('A ruled hyperboloid',0,-.009,.817,.092)
            for z in (1.134,2.276):plinth.tor('Ring',0,.059,z,.288,.019,'tGilt')
            for j in range(27):
                for s in(-1,1):
                    al=tau*j/27;be=al+s*2.296
                    plinth.rod('Ruling',(.287*cos(al),.059+.287*sin(al),1.135),(.287*cos(be),.059+.287*sin(be),2.276),.006,'tAqua' if s==-1 else 'tGilt',5)
def seating_kit():
    for dark in (0,1):
        with g.prototype('Maths • linked seat '+str(dark)):
            for s in(-1,1):
                O.b('Floor anchor',s*.241,.191,.021,.047,.284,.039,I)
                O.b('Pedestal',s*.241,.171,.349,.049,.061,.691,'nIron')
                O.b('Spring',s*.244,-.016,.374,.042,.391,.063,'tWire')
                O.b('Bracket',s*.241,.171,.719,.047,.053,.247,'nIron')
                O.rod('Hinge',(s*.213,.055,.403),(s*.266,.055,.403),.043,'tWire')
                if dark:
                    O.b('Arm',s*.26,-.046,.649,.049,.349,.046,I,.006)
                    O.b('Pad',s*.26,-.046,.678,.052,.333,.026,'nRock',.004)
            O.b('Seat',0,-.037,.443,.465,.388,.081,'tSoft',.026)
            O.b('Back',0,.198,.693,.472,.087,.294,'tSoft',.021)
            O.b('Bolection',0,.148,.695,.434,.009,.227,'tSoft',.004)
            O.b('Back cover',0,.243,.68,.463,.024,.247,'tParchment',.006)
            O.b('Writing shelf',0,-.428,.73,.581,.297,.046,'oakLight'if not dark else 'tParchment',.005)
            O.b('Metal edge',0,-.576,.72,.581,.016,.037,'tInk')
            O.b('Bar',0,-.48,.68,.581,.069,.048,I)
            for j in range(2):O.b('Plug',-.18+.071*j,-.476,.753,.045,.058,.007,'tWire')
def lecture(n):
    large=n==500
    x,X=(-13.566,-4.209)if large else(5.638,13.577)
    dx=-12.387 if large else 6.712
    f=floor(5);w=X-x;v=1.619 if large else 1.489
    g.group(D+('05 LT 500'if large else'06 LT 505'))
    H=f.at((x+X)*.5,9.227,pi)
    portal=(x+X)*.5-dx
    hall_door(H.at(portal,-.079),v,'Lecture theatre',str(n),small=not large)
    for x0 in(-4.184,5.622):
        if (x0<0)==large:H.b('Room divider',-.5*w if large else .5*w,4.511,1.627,.149,9.103,3.31,W)
    H.b('Carpet',0,4.455,.002,w-.114,8.96,.011,'tKey')
    H.dado(-w*.5+.16,w*.5-.16,8.912)
    # The far windows sit behind the rake in the AccessAble photographs.
    for j in range(3):daylight(H,(j-1)*(w/3-.068),8.781,1.763,1.473,2.123,2,j==1)
    H.light('Maths %d | sashes'%n,.0,8.489,2.068,302,w-.979,1.686,(0,3.398,.757),(.776,.854,1.))
    for s in(-1,1):
        q=H.at(s*(w*.5-.109),4.182,-T*s)
        radiator(q,0,1.796)
    rows=7;cols=11 if large else 9
    for j in range(rows):
        y=2.132+j*.914;z=.101*j+.024
        H.b('Tier',0,y+.453,.5*z,w-.167,.919,z,'tKey')
        H.b('Pale edge',0,y+.027,z+.004,w-.178,.053,.013,'tParchment')
        for k in range(cols):
            u=.581*(k-(cols-1)/2)
            H.ins('Maths • linked seat '+str(int(not large)),u,y+.627,z+.003)
            if not j:H.b('Modesty panel',u,y+.058,.406,.58,.057,.584,'nLino' if not large else 'tSoft',.005)
    # Low rostrum with a single white-edged step.
    H.b('Rostrum',-.389,.788,.11,w-2.343,1.542,.211,'tKey')
    H.b('Edge',-.389,1.529,.218,w-2.343,.057,.019,A)
    for s in(-1,1):H.b('Riser',-.389+s*(w-2.341)*.5,.782,.204,.057,1.547,.035,A)
    q=H.at(-.279,.054,pi,z=.215)
    for j in(-1,0,1):
        q.panel(j*1.517,0,1.573,1.461,1.183)
        q.b('Pen tray',j*1.517,-.071,.919,1.44,.084,.031,J)
        for k in range(3):q.b('Marker',j*1.517+.163*k,-.076,.947,.142,.021,.021,(I,'tCivic','tRose')[k],.003)
    q.txt('Fourier series',0,-.033,1.957,.157,'tInk')
    q.txt('f(x) = sin x + sin(3x) / 3',0,-.034,1.669,.11,'tCivic')
    q.txt('+ sin(5x) / 5 + ...',0,-.034,1.421,.11,'tCivic')
    q.rod('Axis',(-2.135,-.032,1.479),(-.931,-.032,1.479),.005,'tInk',4)
    q.rod('Axis',(-1.536,-.032,1.151),(-1.536,-.032,1.936),.005,'tInk',4)
    for c,colour in ((1,'tCivic'),(3,'tRose')):
        q.path('Partial sum',[(-2.118+1.16*k/56,-.036,1.479+.257*sum(sin(tau*(k/56-.5)*j)/j for j in range(1,c*2,2)))for k in range(57)],.0056,colour,4)
    podium(q,1.791,-.798,0,'nWash')
    taskchair(q,-1.819,-.884,-.24,'tInk')
    for y in(1.641,4.413,7.187):
        for x0 in (-2.147,0,2.147):strip(H,x0,y,3.203,.248,1.647)
        H.light('Maths %d | fluorescent'%n,0,y,3.018,309.,w-1.164,2.381,c=(1.,.924,.868))
    H.b('Screen housing',0,.228,2.853,4.892,.163,.178,I,.009)
    H.b('Spine',0,3.023,3.127,w-.111,.208,.179,W)
    H.col('Stem',0,4.222,2.986,.033,.387,'nIron')
    H.b('Projector',0,4.223,2.806,.356,.294,.121,'nWash',.011)
    H.rod('Projection lens',(-.101,4.086,2.805),(-.101,4.049,2.805),.046,I)
    # Surface service trunking, pull-down screen and posted content distinguish the theatres.
    for side in(-1,1):
        x0=side*(w*.5-.17)
        H.b('Duct',x0,4.529,2.765,.127,8.92,.074,A)
        H.b('Drop',x0,1.349,1.577,.082,.059,2.326,W)
        H.b('Power',x0,1.349,.433,.119,.266,.167,'nCast')
        for k in range(4):
            y=1.814+1.76*k
            H.b('Fixing',x0,y,2.765,.14,.034,.092,J)
    z0=2.664
    q.rod('Dial',(-2.661,-.025,z0),(-2.661,-.081,z0),.188,I,22)
    q.rod('Glass',(-2.661,-.081,z0),(-2.661,-.095,z0),.171,'nWash',22)
    for j in range(12):
        a=j*tau/12
        q.rod('Minute',(-2.661+.142*sin(a),-.101,z0+.142*cos(a)),(-2.661+.166*sin(a),-.101,z0+.166*cos(a)),.006,I,4)
    q.rod('Hour hand',(-2.661,-.105,z0),(-2.754,-.105,z0+.034),.009,I,5)
    q.rod('Minute hand',(-2.661,-.104,z0),(-2.587,-.104,z0+.116),.006,I,5)
    H.b('Projector casing',-.273,.122,2.386,.259,.144,.088,'tInk')
    u=H.at(w*.5-.102 if not large else -w*.5+.106,4.414,-T if not large else T)
    for j in range(3):
        a=u.at((j-1)*.613,-.033)
        a.panel(0,0,1.827,.486,.605,'tChalk',I)
        a.txt(('Functions','Sequences','Vectors')[j],0,-.037,2.036,.073,I)
        for r in range(2):
            a.path('Sketch',[(.156*sin(tau*k/22),-.04,1.788+.129*cos((r+1)*tau*k/22+j))for k in range(23)],.005,('tAqua','tRose')[r],5)
    return H
def common():
    g.group(D+'07 Student common room • 502')
    f=floor(5)
    hall_door(f.at(8.112,11.502),1.697,'Student common room','502',colour='tForest',glazed=True)
    f.slab('Common room',5.699,12.046,11.574,26.208,.0,.011,'nThreshold')
    f.slab('Reading corner',-.443,5.713,19.742,26.249,.0,.011,'nThreshold')
    f.slab('Stair lining',5.606,5.711,13.711,19.79,.01,3.247,'nWash')
    f.slab('Store',-.589,1.178,19.218,19.755,.0,3.285,W)
    f.slab('Stair back',.014,5.714,19.679,19.767,.0,3.25,W)
    # The cut-back room wraps around the stair. The wall of mail slots is unique to 502.
    shelf=f.at(5.72,16.916,T)
    shelf.b('Mail backing',0,-.024,1.208,3.592,.076,1.661,'oakMid')
    for j in range(10):shelf.b('Pigeonhole',0,-.201,.387+.183*j,3.632,.378,.023,'oakLight')
    for j in range(12):shelf.b('Division',-1.78+.3236*j,-.217,1.204,.018,.362,1.682,'oakMid')
    rng=Random(502)
    for i in range(9):
        for j in range(11):
            if rng.random()<.434:
                shelf.b('Post',-1.616+.3236*j,-.279,.417+.183*i,.228,.193,.029,'nWash',.002,r=rng.uniform(-.141,.141))
    shelf.b('Sign',0,-.111,2.26,3.318,.041,.255,'tCivic')
    shelf.txt('MATHEMATICS    /    Student post',0,-.139,2.251,.138)
    notice(f.at(6.379,11.423),'502   /   Notices',1.168,178,'tTeal')
    for j in range(4):daylight(f,1.299+j*3.049,26.397,1.687,1.368,2.142,2,j==2)
    right=f.at(12.204,20.173,-T)
    for j in(-1,0,1):daylight(right,j*2.876,-.097,1.702,1.333,2.13,2,j==0)
    f.light('Maths | 502 Gower Place',11.818,20.003,1.919,166.,1.333,5.692,(7.366,20.033,.954),(.789,.883,1.))
    # The small sideboard and notice areas are interpreted, not attributable to a particular date.
    q=f.at(2.567,19.784,pi)
    q.b('Base',0,-.322,.479,4.921,.559,.936,'tAqua',.012)
    q.b('Counter',0,-.326,.967,5.102,.692,.058,'nSand',.006)
    for j in range(8):
        x=(j-3.5)*.604
        q.b('Door',x,-.612,.499,.588,.041,.746,'nLino',.005)
        q.b('Pull',x+.196,-.656,.697,.021,.047,.222,J,.004)
    q.panel(0,-.041,1.888,4.046,1.411)
    q.txt('Is there a simple closed geodesic?',0,-.077,2.256,.146,'tCivic')
    for j in range(3):
        q.path('Chalk line',[(.751*cos(tau*k/42)+.772*(j-1),-.078,1.777+.289*sin(tau*k/42)*cos(pi*j*.3)) for k in range(43)],.005,('tCivic','tRose','tInk')[j],5)
    for j in range(5):
        q.ins('Tutorial • stack of books',-1.969+.884*j,-.358,1.002,r=j*.208,s=.77)
    for j,(x,y) in enumerate(((9.871,14.215),(9.996,17.443),(9.86,20.777),(9.428,24.345),(5.93,24.351),(2.693,23.212))):
        q=f.at(x,y,.217*j,z=.013)
        q.col('Round table',0,0,.745,.732,.058,'oakLight',32)
        q.col('Support',0,0,.368,.076,.717,'eChrome',14)
        q.col('Foot',0,0,.029,.391,.054,'tWire',16)
        for k in range(4):
            a=k*T+.14*sin(j+k)
            taskchair(q,.964*sin(-a),.965*cos(-a),a,'tCivic'if (j+k)%2 else'tAqua',.92)
        if j%2:q.ins('Tutorial • stack of books',.332,-.11,.781,r=.351,s=.83)
        q.col('Mug',.171,.342,.833,.042,.119,'nCast',10)
        q.col('Coffee',.171,.342,.895,.035,.004,'tKey',10)
    for x,y in ((8.664,14.392),(8.771,18.484),(8.762,22.111),(8.53,24.949),(2.934,23.461)):
        for dx in(-1.474,1.474):strip(f,x+dx,y,3.208,.521,1.118)
        f.light('Maths 502 | light',x,y,3.006,202.,4.803,2.583)
    notice(f.at(12.148,16.139,-T),'ADM Society',2.534,7,'tPlum')

def study():
    f=floor(5)
    g.group(D+'08 Quiet study • 503')
    hall_door(f.at(-1.438,9.305,pi),1.618,'Quiet study room','503',colour='tForest',glazed=True)
    f.slab('Floor',-4.103,5.546,.29,9.23,.001,.016,'carpetGrey')
    # Small reference collection beside the study tables.
    q=f.at(-4.018,4.728,T)
    bookcase(q,0,-.224,5)
    f.b('Strip',-3.957,4.726,2.273,.085,3.193,.33,'tDeep')
    q.txt('Departmental library',0,-.127,2.269,.191)
    for i in range(3):daylight(f.at(.476,.425,pi),(i-1)*3.094,0,1.747,1.395,2.217,2,i==0)
    for d in (-2.604,.498,3.607):radiator(f.at(d,.422,pi),0,1.471)
    f.light('Maths 503 | daylight',.443,.692,1.932,286.,6.745,1.244,(.879,4.438,.861),(.787,.885,1.))
    for j in range(3):
        q=f.at(2.631,1.865+j*2.348,pi,z=.016)
        desk(q,0,0,4.69,.893,m='nWash')
        for k in (-1,0,1):
            a=k*1.517
            q.ins('Tutorial • desktop PC',a,.123,.77)
            taskchair(q,a+.049,-.639,pi+.074*j,'tInk')
            if (j+k)%2:q.ins('Tutorial • stack of books',a-.633,.143,.769,r=.168,s=.686)
        for k in(-1,1):q.b('Divider',k*.736,0,.937,.033,.854,.398,'nLino',.006)
    for k in range(3):
        q=f.at(-2.693,2.194+k*2.151,T,z=.016)
        desk(q,0,0,1.672,.762)
        q.ins('Tutorial • stack of books',-.519,.183,.762,r=.22)
        q.b('Notebook',0,-.052,.773,.253,.301,.023,'tBoard',.003)
        taskchair(q,.036,-.667,pi-.119,'tCivic')
    for x in (-2.381,.584,3.983):
        for y in (1.878,4.118,6.338,8.233):strip(f,x,y,3.205,.571,1.215)
        f.light('Maths | reading',x,4.677,2.961,322.,2.712,6.779)
    notice(f.at(2.771,9.19),'Reading list',2.778,502,'tSage')
def desk610():
    g.group(D+'09 Departmental office • 610')
    f=floor(6)
    hall_door(f.at(.319,9.306,pi),1.729,'Departmental office','610',glazed=True)
    f.slab('Side',-4.763,-4.631,.287,9.36,0,3.172,W)
    f.slab('Side',5.546,5.662,.287,9.361,0,3.172,W)
    f.slab('Visitor desk',-4.531,-1.013,6.717,7.296,.014,1.031,'oakMid',.007)
    f.slab('Visitor desk',1.111,4.719,6.717,7.296,.014,1.031,'oakMid',.007)
    for x in (-2.777,2.962):
        f.b('Ledge',x,7.023,1.038,3.663,.841,.059,'nWash',.011)
        q=f.at(x,7.327,pi)
        q.b('Front',0,0,.631,3.317,.053,.603,'tCivic')
        q.txt('MATHEMATICS'if x<0 else 'UCL',0,-.046,.634,.216 if x<0 else .31)
        f.ins('Tutorial • desktop PC',x,7.047,1.071)
        taskchair(f,x,6.267,pi,'tInk')
        desk(f,x,2.641,2.563,1.398)
        f.ins('Tutorial • desktop PC',x+.411,2.881,.766)
        f.ins('Tutorial • stack of books',x-.486,2.453,.766,r=-.186)
        taskchair(f,x+.289,1.727,pi-.164,'tInk')
        f.light('Maths | office',x,4.821,2.91,465,4.911,6.673)
        for y in (1.668,4.435,7.932):
            for u in (-1.,1.):strip(f,x+u,y,3.149,.462,1.287)
    for j in range(3):daylight(f.at(.249,.454,pi),(j-1)*3.117,0,1.67,1.411,2.101,2)
    q=f.at(.266,7.064,pi)
    q.b('Desk number',0,-.019,2.732,2.334,.082,.376,'tDeep',.004)
    q.txt('610   Departmental Office',0,-.066,2.728,.156)
    for s in (-1,1):q.col('Rod',.987*s,0,3.033,.011,.267,J,6)
    bookcase(f.at(5.253,4.866,-T),0,0,5)
    notice(f.at(-4.56,5.11,T),'Term dates',2.623,616,'tPlum')
    for k in range(4):
        q=f.at(.247,4.172,z=.763)
        u,v=.377*cos(k*T),.377*sin(k*T)
        p,r=.377*cos((k+1)*T),.377*sin((k+1)*T)
        q.rod('Wire pyramid',(u,v,0),(.0,.0,.744),.014,'tGilt')
        q.rod('Base',(u,v,0),(p,r,0),.013,'tGilt')
    f.col('Pedestal',.247,4.172,.364,.318,.728,'tCivic',20)
    f.col('Plinth',.247,4.172,.742,.519,.041,'nWash',20)

def ascent(i,turn=True):
    a=L[i];b=L[i+1];h=(a+b)/2
    n=11 if i==3 else 10
    q=[(x,y,a)for x,y,z in su._turn(3)]if turn else []
    return q+[(2.161,13.981,a),(2.158,14.352,a+(h-a)/n),(2.157,16.956,h),(2.186,17.784,h),(2.332,18.096,h),(2.691,18.334,h),(3.661,18.317,h),(4.097,18.143,h),(4.233,17.674,h),(4.242,17.089,h),(4.244,16.94,h+(b-h)/n),(4.244,14.359,b),(4.245,13.814,b)]
def views(h,j):
    f=floor(5)
    floor(4).cam(530,'Mathematics · ruled surface',(1.692,13.212,1.624),(1.357,9.471,1.623),20.961)
    f.cam(531,'Mathematics · student floor',(-9.777,10.081,1.61),(-1.476,10.759,1.374),21.398)
    h.cam(532,'Maths 500 · lecture theatre',(4.052,1.817,1.597),(.673,4.599,1.301),18.695)
    h.cam(533,'Maths 500 · Fourier series',(-3.732,7.796,2.195),(.041,.474,1.441),23.984)
    j.cam(534,'Maths 505 · tutorial',(-3.366,2.168,1.587),(.043,4.874,1.294),18.574)
    f.cam(535,'Mathematics · study room 503',(-1.551,8.143,1.684),(.646,4.123,1.328),17.711)
    f.cam(536,'Mathematics · common room 502',(6.484,13.677,1.673),(9.274,19.994,1.464),19.139)
    f.cam(537,'Mathematics · window tables',(11.713,25.772,1.499),(5.133,21.348,1.441),20.882)
    floor(6).cam(538,'Mathematics · general office 610',(-.206,8.659,1.655),(.291,5.11,1.333),16.246)
    M.cam(539,'25 Gordon Street · upper landing',(2.159,15.076,17.613),(3.731,18.417,17.843),17.836)
    for i,v in enumerate((-.265,-.347,-.677,-.671,-.667,-.418,-.471,-.436,-.432,-.172),530):api.CAMERAS[i]['ev']=v
    z=L[5]
    third=[(x,y,z+su.GH)for x,y,z in su.to_three()]
    M.walk('Mathematics • Gordon Street to the fourth floor',third+ascent(3)+[(4.165,12.172,L[4]),(3.132,10.659,L[4])])
    M.walk('Mathematics • fourth floor to the lecture corridor',[(4.219,13.771,L[4])]+ascent(4)+[(4.037,12.686,z),(3.261,11.216,z),(2.551,10.389,z)])
    cross=[(2.551,10.389,z),(.27,10.397,z),(-4.776,10.417,z),(-10.91,10.342,z),(-11.894,10.227,z),(-12.338,9.983,z),(-12.379,9.53,z)]
    M.walk('Mathematics • lecture theatre 500',cross+[(-12.378,8.201,z),(-12.662,7.477,z),(-12.693,7.168,z),(-12.713,1.149,z+.623)])
    M.walk('Mathematics • lecture theatre 505',[(4.272,12.635,z),(4.611,10.976,z),(5.413,10.437,z),(6.32,10.27,z),(6.688,9.939,z),(6.71,8.093,z),(6.279,7.452,z),(6.292,6.997,z),(6.307,2.134,z+.526)])
    M.walk('Mathematics • quiet study and computing',[(3.213,10.463,z),(-.468,10.383,z),(-1.298,10.078,z),(-1.428,9.339,z),(-1.411,8.329,z),(-.621,7.654,z),(-.422,6.912,z),(-.413,3.544,z)])
    M.walk('Mathematics • common room and post',[(4.244,12.396,z),(4.705,11.018,z),(5.889,10.359,z),(7.413,10.371,z),(8.059,10.721,z),(8.117,11.357,z),(8.116,12.373,z),(7.177,13.662,z),(7.029,18.634,z),(7.049,20.945,z),(5.422,21.78,z),(3.897,21.874,z)])
    M.walk('Mathematics • to the sixth floor office',[(4.253,13.759,z)]+ascent(5)+[(4.15,12.251,L[6]),(3.264,10.781,L[6]),(2.23,10.402,L[6]),(.94,10.319,L[6]),(.379,10.042,L[6]),(.324,9.112,L[6]),(.274,6.25,L[6])])

def build():
    shells();seating_kit()
    h=lecture(500)
    j=lecture(505)
    common();study();desk610();views(h,j)
