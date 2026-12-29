"""Bentham ground floor. Photo-based rooms, reconstructed links.
The moot room uses curves centred on the bench. No backing plates or storage photos.
"""
import math
from north_parts import *
from endsleigh_bentham import B,G,O,S,R,IRON,T,sect
from north_physics import parquet
J='eBeech';K='eChestnut';H='eOxblood';U='eScratched';N='eBrandy'
Q=B.at(-27.47,.573)
def wood_floor(f,a,b,y,Y,z,p=.477):
    f.slab('Parquet underlay',a,b,y,Y,z-.129,z-.021,'nEbon')
    nx=max(1,round((b-a)/p));ny=max(1,round((Y-y)/p));dx=(b-a)/nx;dy=(Y-y)/ny
    rng=Random(791)
    for i in range(nx):
        for k in range(ny):
            for j in range(3):
                x=a+(i+.5)*dx;v=y+(k+.5)*dy
                w=dx;d=dy
                if (k+i)%2:w/=3;x+=(j-1)*w
                else:d/=3;v+=(j-1)*d
                f.b('Block wood',x,v,z-.014,w-.0016,d-.0016,.028,rng.choice((K,N,J,K,N)))
def fruitwood(f,a,b,y,z,Z,n=0,m=J):
    f.slab('Rear frame',a,b,y,y+.108,z,Z,U)
    n=n or max(1,round((b-a)/.794));d=(b-a)/n
    for i in range(n):
        f.b('Bookmatched veneer',a+(i+.5)*d,y-.018,(z+Z)/2,d-.005,.046,Z-z-.004,m,.0013)
    for z0 in (z+.071,Z-.044):f.b('Cap',.5*(a+b),y-.04,z0,b-a,.079,.096,K,.003)
def lamp(f,x,y,z,h=.153):
    f.col('Gallery rose',x,y,z-.022,.126,.051,'eChrome')
    f.col('Stem',x,y,z-.5*h,.021,h,'brass',10)
    f.col('Rim',x,y,z-h-.026,.289,.069,'nEbon',24)
    f.ball('Milky glass',x,y,z-h-.084,(.263,.263,.141),'opalWarm',16,8)
def leather():
    # Tapered legs, rolled arm pads, piping and a slightly splayed buttoned back.
    for tall in (0,1):
        with g.prototype('Law • leather '+str(tall)):
            for i in (-1,1):
                for j in (-1,1):
                    O.rod('Walnut leg',(i*.234,.192*j,0),(i*.212,.171*j,.448),.023,K,6,.034)
                O.b('Wooden arm',i*.251,-.01,.671,.079,.487,.057,N,.015)
                O.rod('Arm post',(i*.241,-.187,.392),(i*.245,-.195,.641),.021,K)
                O.ball('Arm pad',i*.247,-.007,.714,(.042,.225,.034),H,10,5)
            O.b('Rail',0,0,.413,.499,.421,.077,U,.016)
            O.b('Seat cushion',0,-.009,.475,.483,.451,.088,H,.039)
            O.ball('Seat',0,-.03,.493,(.251,.229,.038),'eHide',12,6)
            h=.489+.226*tall
            for i in range(9):
                x=(i-4)*.054;y=.193-.039*(x/.232)**2
                O.rod('Curved leather back',(x,y,.463),(x,y+.061,.456+h),.048,H,8,.054)
                O.rod('Piping',(x-.028,y+.065,.457+h),(x+.029,y+.065,.457+h),.007,'eHide',6)
            for j in range(2+tall):
                for k in (-1,0,1):O.ball('Button',k*.127,.164+.021*j,.641+.162*j,.011,U,6,4)
            for i in (-1,1):
                O.rod('Back post',(.227*i,.206,.44),(.238*i,.257,.439+h),.021,N,7)
def ring(f,R0,R1,a,z,Z,m,n,cy=-3.163,count=24):
    # A closed curved element is segmented radially to keep the strip topology planar.
    vs=[];fs=[]
    for k in range(count+1):
        t=a*(k*2/count-1)
        for q,tz in ((R0,z),(R1,z),(R1,Z),(R0,Z)):vs.append(f.p(q*sin(t),cy+q*cos(t),tz))
        if k:
            j=4*(k-1)
            for h in range(4):
                u=j+h;v=j+(h+1)%4;fs.append((u,v,v+4,u+4))
    fs.extend([(3,2,1,0),(4*count,4*count+1,4*count+2,4*count+3)])
    # d(r)×d(z) points along positive theta here. End sections use the same convention.
    g.mesh(n,vs,fs,m)
def benches():
    leather()
    f=Q
    f.slab('Bench platform',-3.233,3.233,.12,2.448,G,G+.196,N,.011)
    for x in (-3.421,3.421):f.b('Step',x,1.221,G+.057,.409,2.213,.113,K,.005)
    cy=-3.163
    for k,(r,u,Nchair)in enumerate(((5.41,2.89,5),(7.416,3.63,10),(9.012,4.191,12),(10.598,4.45,13))):
        a=math.asin(u/r)
        z=G+(.196 if k==0 else 0)
        if k==0:
            ring(f,r-.11,r+.079,a,z,z+1.036,N,'Presiding bench')
            ring(f,r-.486,r+.048,a,z+.776,z+.825,J,'Desk inset')
            ring(f,r-.13,r+.095,a,z+1.034,z+1.081,'oakMid','Rolled rail')
            ring(f,r-.057,r+.086,a,z+.227,z+.327,K,'Plinth')
        else:
            for r0,r1,z0,z1,m,n in ((-.445,-.388,.016,.941,N,'Curved modesty panel'),(-.458,-.371,.913,.958,'oakMid','Top rail'),
                    (-.416,.128,.693,.733,J,'Writing ledge'),(.091,.127,.734,.758,N,'Pencil lip'),(-.305,.039,.521,.546,K,'Document shelf'),
                    (-.453,-.373,.013,.107,U,'Foot moulding')):
                ring(f,r+r0,r+r1,a,z+z0,z+z1,m,n)
            for i in range(7):
                t=a*(i/3-1)
                leg=f.at((r-.135)*sin(t),cy+(r-.135)*cos(t),-t)
                leg.b('Dividing panel',0,0,z+.354,.041,.477,.713,N,.004)
                if i in (0,6):
                    leg.b('End cheek',0,-.074,z+.481,.068,.556,.937,N,.005)
                    leg.b('Rail',0,-.074,z+.946,.071,.568,.027,'oakMid',.003)
        for j in range(Nchair):
            rr=r+(.55 if k else -1.011)
            t=(a-.061)*((j*2/(Nchair-1))-1)
            f.ins('Law • leather '+str(int(k==0)),rr*sin(t),cy+rr*cos(t),z,(-t if k else pi-t))
        # Bookmatched strips with a narrow reflected line between adjacent veneers.
        for i in range(13):
            rr=r-.448 if k else r+.088;t=a*(i/6-1)
            f.b('Veneer joint',rr*sin(t),cy+rr*cos(t),z+.497,.008,.018,.766,K,r=-t)
    # Chambers on the side for the speaker and clerk.
    for s in (-1,1):
        d=f.at(4.92*s,1.117,s*T)
        d.b('Clerk desk',0,0,G+.771,1.761,.624,.057,J,.008)
        for a in (-.79,.79):d.b('Knee',a,-.006,G+.383,.054,.551,.767,K,.004)
        d.ins('Law • leather 0',.04,.697,G)
    for i in (-1,0,1):
        t=i*.239;x=5.175*sin(t);y=cy+5.175*cos(t)
        f.col('Gooseneck base',x,y,G+1.041,.057,.05,IRON,12)
        f.path('Microphone',[(x,y,G+1.064),(x,y,G+1.189),(x,y-.193,G+1.304)],.008,IRON,7)
        f.ball('Windscreen',x,y-.194,G+1.303,(.023,.036,.024),IRON,8,5)
def fanlight():
    with g.prototype('Law • chamber light'):
        screen(O,0,.028,0,1.373,.992,3,2,'nEbon','eSky',.029)
        frame(O,0,.006,0,1.517,.167,1.106,.079,K,.007)
        for i in (0,1,2):
            for j in (0,1):
                q=-.639+.426*i;v=-.454+.454*j
                for f in (0,1):O.rod('Diamond leading',(q,-.014,v+.44*f),(q+.42,-.014,v+.44*(1-f)),.009,IRON,5)
def courtroom():
    g.group('46 Bentham House / 09 Moot Court • chamber')
    f=Q
    fanlight()
    wood_floor(f,-6.123,6.163,-.136,9.047,G,.664)
    f.slab('Acoustic lining',-6.181,6.19,0,9.122,4.055,4.255,'eSilk')
    for i in range(10):f.b('Ceiling bead',0,i*.982,4.05,12.064,.011,.018,'nSand')
    for k in range(13):f.b('Ceiling bead',(k-6)*.979,4.461,4.051,.011,9.132,.014,'nSand')
    for y,a in ((.189,pi),(8.969,0)):
        q=f.at(0,y,a)
        for x0,x1 in ((-5.985,-.056),(-.056,5.996)):fruitwood(q,x0,x1,0,G,4.09,m=N)
        q.b('Box cornice',0,-.233,3.819,12.114,.447,.417,'eSilk',.017)
        q.b('Uplighter trim',0,-.468,3.981,12.115,.065,.103,K,.005)
        q.b('Skirting',0,-.076,G+.077,11.971,.066,.15,U,.001)
        if not a:
            for x in (-3.746,-2.256,2.256,3.746):
                q.ins('Law • chamber light',x,-.119,3.036)
            q.b('Return casework',0,-.376,G+.511,7.273,.589,.972,K,.007)
            q.b('Return casework',0,-.377,G+1.018,7.329,.642,.056,J,.005)
            for x in range(-4,5):frame(q,x*.789,-.666,G+.548,.762,.071,.853,.044,N,.004)
        else:
            for x in (-3.294,3.294):
                q.ins('Law • chamber light',x,-.093,3.021)
    # West entry through the back of the gallery.
    for s in (-1,1):
        q=f.at(6.047*s,4.503,-s*T)
        if s>0:
            axis=-.199
            for a,b,z in ((-4.58,axis-.94,G),(axis-.94,axis+.94,3.228),(axis+.94,4.55,G)):
                fruitwood(q,a,b,0,z,4.094,m=N)
            doorway(q.at(axis,.016),G,1.713,2.334,K,True,False,None)
            q.b('Lintel',axis,.04,3.184,1.978,.179,.138,K,.007)
            for x in (-2.651,2.582):q.ins('Law • chamber light',x,-.095,3.028)
        else:
            fruitwood(q,-4.553,4.552,0,G,4.086,m=N)
            for x in (-1.788,0,1.788):q.ins('Law • chamber light',x,-.095,3.029)
            for x in (-2.711,-.908,.908,2.711):
                q.b('Wall bracket',x,-.102,3.041,.184,.179,.136,'bronze')
                q.ball('Sconce',x,-.176,3.124,(.182,.11,.081),'opalWarm')
        for x in (-3.861,3.761):q.b('Pilaster',x,-.112,2.431,.411,.287,3.399,J,.012)
    g.group('46 Bentham House / 10 Moot Court • curved seating')
    benches()
    g.group('46 Bentham House / 11 Moot Court • lighting')
    for x in (-4.864,-2.447,0,2.447,4.864):
        for y in (1.637,3.632,5.621,7.617):
            f.col('Downlight',x,y,4.032,.186,.037,'nSoot',16)
            f.tor('Opal rim',x,y,4.008,.135,.031,'opalGlow',16,5)
        if x:
            f.light('Moot Court',x*.717,3.894,3.991,85,2.828,5.332,c=(1,.817,.639))
    for x in (-3.806,3.806):lamp(f,x,4.512,4.049,.18)
    for x in (-5.697,5.697):
        f.light('Chamber fanlights',x,4.06,3.271,66,3.263,.831,(x*.318,4.013,1.499),(.842,.893,1))
    for y in (.662,8.39):f.light('Cove',0,y,3.608,52,7.824,.546,(0,y,1.609),(1,.838,.68))
def vestibule():
    g.group('46 Bentham House / 08 Hall • timber screens')
    wood_floor(B,-5.342,2.427,.405,8.983,G,.472)
    B.poly('Ceiling',[(-5.331,.706),(-.323,.706),(2.296,3.171),(2.265,8.985),(-5.331,8.985)],4.136,4.276,'wallIvory')
    c=B.at(-2.493,2.091)
    doorway(c,G,1.715,2.428,K,True,True,N)
    for k in (-1,1):
        q=c.at(k*1.807,0)
        screen(q,0,0,1.97,1.602,2.446,3,4,'nEbon','clearPane')
        q.b('Side panel',0,0,1.164,1.632,.128,.841,J,.004)
        frame(q,0,-.065,1.154,1.338,.044,.589,.048,K,.006)
        c.b('Jamb',k*2.646,.006,1.974,.167,.198,2.571,K)
    c.b('Beam',0,0,3.666,5.489,.201,.964,N)
    screen(c,0,-.097,3.656,4.946,.624,9,1,'nEbon','glass')
    for a,b,z in ((-5.249,-4.339,G),(-4.339,-.402,3.456),(-.402,2.116,G)):
        fruitwood(B,a,b,8.842,z,4.186,m=N)
    B.b('Desk back',.111,7.138,2.302,.232,3.561,3.17,J)
    f=B.at(.151,4.812,-T)
    for x,y,z,w,d,h,m in ((0,0,1.188,3.181,.861,.963,'nEbon'),(0,0,1.688,3.245,.937,.112,J),(0,-.235,.862,3.224,.646,.206,'nGlaze'),
               (-1.621,.321,2.341,.273,1.961,3.238,'nMarble'),(1.629,.321,2.341,.287,1.961,3.246,'nMarble'),(.036,.211,3.806,3.568,1.713,.636,'nMarble')):
        f.b('Reception',x,y,z,w,d,h,m,.009)
    f.b('Writing shelf',-.112,-.623,1.611,1.813,.466,.064,'nMarble',.004)
    for x in (-.731,.899):f.b('Glazed screen',x,-.124,2.598,1.269,.023,1.923,'clearPane')
    for x in (-.874,.695):
        f.b('Screen',x,.118,2.105,.62,.066,.391,'nIron',.012)
        f.col('Pedestal',x,.169,1.866,.028,.229,'nIron')
        f.b('Foot',x,.136,1.76,.281,.19,.033,'nIron')
    f.b('Directory',1.623,-.686,2.264,.613,.074,.832,'nGlaze',.009)
    f.txt('LAWS',1.619,-.728,2.525,.111)
    for i,t in enumerate(('Main reception','Moot Court','Common room','Student Hub')):f.txt(t,1.608,-.73,2.307-.111*i,.056)
    # Clear circulation aisle along the centre. Flanking metal posts remain stationary.
    for x in (-4.269,-3.419,-1.602,-.724):
        B.b('Turnstile housing',x,7.916,1.241,.176,1.176,1.018,'eChrome',.054)
        B.b('Reader',x,7.911,1.774,.185,1.151,.063,'nGlaze',.027)
        B.b('Indicator',x,7.502,1.807,.118,.169,.011,'nScope')
    B.slab('Landing',-5.4,2.248,8.974,13.039,.393,G,'terrazzo')
    B.slab('Rear switchback',-5.231,2.166,12.658,12.949,G,4.292,'wallIvory')
    screen(B,-2.394,12.61,2.572,2.443,2.076,3,4,'oakMid','eSky')
    B.b('Landing',-2.426,11.844,G+.072,3.246,1.814,.144,'terrazzo')
    B.slab('Landing return',-5.305,-5.027,8.669,12.981,G,4.239,'nMarble')
    # Glazed timber screen west of the lobby.
    q=B.at(-5.191,5.283,T)
    doorway(q,G,2.097,2.518,N,True,False)
    for a,b,z in ((-4.87,-1.11,G),(1.096,3.611,G),(-1.117,1.114,3.322)):
        fruitwood(q,a,b,.001,z,4.191,m=J)
    q.b('Name board',-.041,-.074,3.673,1.752,.041,.254,K)
    q.txt('M O O T   C O U R T',-.039,-.102,3.678,.103,'brass')
    for y in (1.31,4.216,7.234,10.924):lamp(B,-2.558,y,4.111,.282)
    B.light('Entrance',-2.436,4.321,3.852,102,3.887,4.631)
    B.light('Doors',-2.513,1.519,3.681,39,2.174,1.052)
    B.light('Landing',-2.428,10.832,4.033,74,3.457,4.139)
    B.light('Display',-.496,3.678,3.421,42,2.738,1.357,(.569,4.795,1.332))
    B.light('Portal wash',-2.504,-.337,3.836,42,1.31,1.052)
def commons():
    g.group('46 Bentham House / 12 Study bays and common room')
    # Facing high-backed upholstery. The walnut passage links the moot court and reception.
    wood_floor(B,-21.393,-5.136,.324,6.889,G,.568)
    B.slab('Ceiling',-21.471,-4.999,.263,6.957,4.087,4.277,'wallIvory')
    q=B.at(-13.189,6.757)
    for a,b,z in ((-8.279,-3.345,G),(-3.345,-1.086,3.369),(-1.086,8.007,G)):
        fruitwood(q,a,b,0,z,4.188,m=N)
    doorway(q.at(-2.207,0),G,2.094,2.493,N,True,False)
    q.txt('STUDENT   HUB',-2.204,-.07,3.673,.127,'brass')
    q=B.at(-13.217,3.791)
    for a,b,z in ((-8.26,-6.322,G),(-6.322,-4.662,3.25),(-4.662,4.619,G),(4.619,6.271,3.25),(6.271,8.052,G)):
        fruitwood(q,a,b,0,z,4.207,m=J)
    for x in (-5.501,5.439):doorway(q.at(x,0),G,1.544,2.369,K,True,False)
    screen(q,0,.095,3.632,8.661,.681,11,1,K,'glass')
    with g.prototype('Law • study booth'):
        for s in (-1,1):
            O.b('Raised plinth',s*.859,.076,.151,.592,1.149,.302,U,.014)
            O.b('Seat',s*.859,.076,.391,.602,1.167,.188,'eHide',.04)
            O.b('Back panel',s*1.165,.066,.746,.139,1.289,1.451,'eOxblood',.039)
            for k in range(5):O.b('Padded roll',s*1.046,.083,.583+k*.186,.224,1.153,.18,'eHide',.049)
            for u in (-1,1):O.rod('Support',(s*.981,.521*u,.016),(s*.981,.521*u,.279),.021,'eChrome')
        O.b('Upholstered rear',0,.661,.783,2.367,.075,1.354,'eOxblood',.021)
        O.b('Work top',0,0,.742,.786,1.331,.053,'nCast',.015)
        O.col('Pedestal',0,0,.376,.066,.726,'eChrome')
        O.col('Base',0,0,.016,.304,.032,'nIron',16)
        O.b('Book',-.073,.116,.783,.234,.162,.029,'nBlue',.003,.16)
        O.b('Paper',-.074,.116,.801,.207,.135,.006,'inkwhite',.002,.16)
    for x in (-17.387,-14.664,-11.941,-9.218):B.ins('Law • study booth',x,2.923,G)
    for x in (-20.628,-6.212):
        B.b('Upholstered settee',x,1.674,1.036,1.224,.833,.452,'nIndigo',.094)
        B.b('Back rest',x,1.234,1.371,1.239,.216,.746,'nIndigo',.079)
    for x in (-19.512,-15.829,-12.141,-8.447):
        lamp(B,x,5.298,4.087,.086)
        lamp(B,x,2.021,4.082,.256)
    for x in (-18.248,-12.938,-7.619):
        B.light('Passage',x,5.197,3.917,61,4.739,2.146)
        B.light('Common room',x,1.987,3.899,43,4.717,2.294)
    for x in (-19.14,-17.272,-13.213,-10.864,-9.471,-7.542):
        B.b('Fascia',x,6.639,2.512,.438,.082,.589,'nIron',.006)
        B.b('Notice',x,6.593,2.512,.398,.019,.548,'nBone')
        B.b('Heading',x,6.573,2.687,.28,.034,.026,'nAqua')
        for l in range(4):B.b('Type',x,6.572,2.563-.064*l,.296-.043*(l%3),.025,.014,'nSoot')
def views():
    B.cam(241,'Bentham House · reception',(-3.938,3.393,2.278),(.219,5.491,2.31),18.91)
    Q.cam(242,'Moot Court · body of the court',(5.614,6.719,G+1.583),(-1.327,4.521,G+1.311),18.239)
    Q.cam(243,'Moot Court · from the bench',(-2.467,1.008,G+1.704),(.939,6.961,G+1.251),21.326)
    B.walk('Faculty of Laws • portico to Moot Court',[(-6.218,-5.767,.065),(-3.211,-3.765,.065),(-2.524,-2.709,.065),(-2.518,-1.531,G),(-2.531,.621,G),(-2.519,3.418,G),(-2.793,4.954,G),(-5.242,5.295,G),(-19.319,5.284,G),(-21.691,5.279,G),(-22.441,5.348,G),(-22.426,7.793,G),(-22.701,8.419,G)])
    B.walk('Bentham House • study booths',[(-5.692,5.278,G),(-7.717,5.196,G),(-7.655,3.778,G),(-7.665,2.032,G),(-8.179,1.515,G),(-11.432,1.533,G),(-15.412,1.498,G)])
def cafe_prototype():
    # Four-legged shell per UCL's photograph of the atrium. Curvature varies along the seat.
    with g.prototype('Law • pale blue shell'):
        for s in(-1,1):
            for t in(-1,1):
                O.rod('Chrome leg',(.232*s,.234*t,.022),(.149*s,.128*t,.409),.011,'eChrome',6)
                O.col('End plug',.232*s,.234*t,.021,.015,.023,IRON,6)
            O.rod('Bracket',(.163*s,-.149,.399),(.163*s,.161,.441),.014,'eChrome',6)
        prof=[(-.246,.413,.192),(-.239,.439,.23),(-.129,.432,.239),(.018,.423,.237),(.136,.441,.228),(.174,.466,.229),(.197,.491,.244),(.216,.582,.247),(.241,.71,.237),(.248,.762,.224),(.252,.79,.19),(.251,.804,.153)]
        vs=[];fs=[]
        for k,(y,z,w)in enumerate(prof):
            for j in range(11):
                s=(j-5)*.2;t=s*s
                vs.append((w*s,y-.097*t*min(1,k/8),z+.036*t*min(1,k/5)))
                if j and k:
                    u=k*11+j;fs.append((u-12,u-11,u,u-1))
        g.mesh('Bent shell',vs,fs,'eNordic',True)
        O.path('Lip',vs[:11],.008,'eNordic',6)
        O.path('Lip',vs[-11:],.009,'eNordic',6)
        for q in(0,10):O.path('Lip',vs[q::11],.008,'eNordic',6)
    with g.prototype('Law • cafe table'):
        O.col('Laminate top',0,0,.736,.547,.039,'ePearl',32)
        O.col('Stem',0,0,.374,.053,.704,'eChrome',16)
        for i in range(4):
            a=i*.5*pi
            O.rod('Cross foot',(0,0,.087),(.373*cos(a),.373*sin(a),.033),.024,'eChrome',7)
            O.col('Pad',.373*cos(a),.373*sin(a),.022,.024,.027,IRON,7)
    with g.prototype('Law • ray chair'):
        for s in (-1,1):
            for k in (-1,1):
                p=(s*.199,k*.203,.019)
                for h in (-1,1):
                    O.rod('Crossed stays',p,(s*.071,k*h*.144,.413),.006,'eChrome',5)
                    O.rod('Crossed stays',p,(s*h*.138,k*.087,.413),.005,'eChrome',5)
                O.b('End cap',*p,.029,.029,.027,IRON,.004)
        # Open wire side-chair backs retain their silhouette and transparency from either side.
        for u in range(17):
            t=(u-8)/8
            O.path('Wire',[(.24*t,-.238,.432+.038*t*t),(.237*t,.094,.423+.045*t*t),(.246*t,.182,.508+.051*t*t),(.241*t,.26-.078*t*t,.822-.079*t**4)],.0045,'eChrome',5)
        for k in range(14):
            z=.508+.023*k
            O.path('Weft',[(.246*t,.182+.006*k-.006*k*t*t,z+t*t*(.038-.0083*k))for t in (-1,-.666,-.333,0,.333,.666,1)],.0045,'eChrome',5)
        O.b('Seat pad',0,-.052,.469,.431,.369,.05,'nGlaze',.023)
def hub():
    g.group('46 Bentham House / 13 Student Hub • timber lounge')
    cafe_prototype()
    # South-facing lounge between the historic spine and the infill. The doorways line up with
    # two widened former rear window openings, as seen from the new covered court.
    tile(B,'Terrazzo',-21.391,-5.194,6.777,11.878,G,.978,.936,'nFlor')
    B.slab('Gypsum',-21.393,-5.191,6.812,11.903,4.135,4.256,'plasterWhite')
    B.slab('Study divider',-21.391,-21.164,6.866,12.227,G,4.212,'oakMid')
    B.slab('Solid casing',-5.371,-5.116,6.738,12.19,G,4.238,'oakMid')
    for x in(-20.019,-17.343,-12.444,-8.433):
        B.col('Large drum pendant',x,9.253,3.371,.719,.276,'nGlaze',28)
        B.col('Diffuser',x,9.253,3.237,.696,.019,'opalWarm',28)
        B.col('Flex',x,9.253,3.864,.014,.529,IRON,6)
        B.light('Pendant',x,9.253,3.162,59,2.632,2.682)
    for s in(-1,1):
        x=-14.974+4.498*s;f=B.at(x,9.342,-s*T)
        for k in (-1,1):
            for j in(-1,0,1):
                f.b('Sofa',.799*j,1.251*k,1.021,.796,.802,.407,'eNordic',.094)
                f.b('Cushion',.799*j,1.251*k,1.164,.796,.783,.181,'nPanel',.071)
                f.b('Back',.799*j,1.657*k,1.381,.796,.183,.812,'eNordic',.074)
        f.b('Coffee table',0,.033,G+.446,1.602,.861,.069,'oakLight',.009)
        for i in(-1,1):
            for j in(-1,1):f.rod('Leg',(.742*i,.337*j,G),(.686*i,.311*j,G+.406),.019,'nIron')
    for j in range(6):B.b('Oak fin',-8.139+j*.482,9.394,2.388,.159,3.817,3.32,'oakLight',.009)
    B.slab('Back partition',-33.716,-21.333,9.689,11.872,.057,4.321,'stock')
    g.group('46 Bentham House / 14 Atrium • roof lights and bridge')
    tile(B,'Limestone',-24.942,-12.189,11.868,16.984,G,.842,.834,'nFlor')
    tile(B,'Limestone',-16.825,-12.191,16.94,20.954,G,.883,.886,'nFlor')
    tile(B,'Lower deck',-24.941,-16.787,16.969,20.857,.072,.823,.834,'nCast')
    tile(B,'Seminar passage',-27.763,-24.972,11.947,20.861,G,.887,.878,'nFlor')
    for k in range(4):
        B.b('Brief flight',-17.043-.296*k,18.961,G-.159*k-.081,.311,3.414,.17,'nCast',.005)
    for x,X,y,Y in ((-28.766,-19.217,11.784,12.297),(-17.396,-16.421,11.784,12.297),(-14.338,-5.141,11.784,12.297)):
        B.slab('Stock brick',x,X,y,Y,G,4.295,'stock')
    for x,w in ((-18.313,1.814),(-15.371,2.072)):
        B.b('Revealed head',x,12.045,3.917,w+.034,.547,.699,'stock')
        for s in (-1,1):B.b('Reveal',x+.5*w*s,12.051,2.132,.154,.635,2.942,'nCast',.004)
        B.b('Head',x,12.056,3.619,w+.174,.652,.147,'nCast',.004)
        B.b('Threshold',x,12.054,G+.009,w,.652,.018,'oakMid')
    for x in (-23.372,-21.178,-12.993):
        q=B.at(x,12.351,pi)
        screen(q,0,0,2.62,1.352,2.209,3,4,'sash','glass')
        frame(q,0,-.011,2.653,1.603,.328,2.438,.118,S,.011)
    for i in range(48):
        z=G+.076*(i+.5)
        for a,b in ((-24.97,-19.218),(-17.406,-16.427),(-14.31,-12.208)):
            B.b('Pointing',.5*(a+b),12.299,z,b-a,.005,.004,'nMantel')
        B.b('Pointing',-24.979,16.753,z,.007,8.793,.004,'nMantel')
    for x in (-20.204,-14.011):
        q=B.at(x,12.299,pi)
        q.b('Plaque',0,-.041,2.313,.54,.074,.158,IRON,.004)
        q.txt('Student Hub',0,-.084,2.313,.073)
    for x in(-20.214,-16.949,-13.614):
        B.col('Uplighter',x,12.456,3.404,.131,.376,IRON)
        B.col('Lens',x,12.456,3.221,.119,.018,'opalWarm',10)
    for a,X in ((-24.954,-1),(-12.223,1)):
        q=B.at(a,16.709,-X*T)
        q.slab('Return',-4.539,4.323,.028,.379,.016,14.652,'stock')
        for x in(-2.929,.062,2.918):
            for z in(2.891,6.216,9.664,12.619):
                q.ins('Law • rear sash',x,-.059,z)
                frame(q,x,-.019,z,1.579,.241,2.175,.109,'nCast',.004)
    # The high-level glazed link and the lower landing handrail are separate structures.
    B.slab('Bridge slab',-25.41,-12.113,18.986,21.338,4.076,4.346,'plasterWhite')
    B.slab('Oak bridge',-25.406,-12.119,18.958,21.321,4.347,4.409,'oakLight')
    for j in range(12):
        x=-24.762+.172+1.067*j
        B.b('Balustrade',x,18.944,4.954,1.055,.042,1.163,'clearPane')
        B.b('Chrome fin',x-.526,18.944,4.949,.017,.056,1.156,'eChrome')
    B.b('Hand rail',-18.621,18.931,5.551,12.938,.084,.078,K,.009)
    B.b('Bridge beam',-18.637,18.961,4.22,12.979,.127,.351,S)
    f=B.at(-18.668,16.895)
    for x0,x1,z in ((-6.31,1.812,G),):
        for j in range(8):
            w=(x1-x0)/8;x=x0+w*(j+.5)
            f.b('Clear guard',x,0,z+.53,w-.018,.018,1.03,'clearPane')
            f.b('Stanchion',x-w*.5,0,z+.527,.043,.082,1.113,'ePearl')
        f.b('Timber cap',.5*(x0+x1),0,z+1.106,x1-x0,.091,.069,K,.011)
    for i in range(6):
        x=-22.921+1.89*i
        B.col('Spot',x,20.202,4.009,.084,.063,'opalWarm')
    B.slab('Rear closure',-24.931,-12.162,20.873,21.153,4.046,15.32,'stock')
    for i in range(4):
        for z in (6.082,9.715,13.176):B.ins('Law • rear sash',-23.472+3.221*i,20.826,z)
    # Sloping roof, structurally independent of the bridge and supported at each bay.
    q=B.at(-24.907,0,T)
    for k in range(9):
        a=-.019-(k+.5)*(12.696/9)
        q.tilt('Double glazing',(12.232,13.791),(21.084,11.943),a,1.41,.044,'clearPane')
        q.tilt('Rafter',(12.204,13.718),(21.082,11.877),a+.694,.098,.179,'nGlaze')
    for j in range(6):
        y=12.287+1.75*j
        B.b('Purlin',-18.543,y,13.709-.365*j,12.763,.076,.129,'nGlaze')
    g.group('46 Bentham House / 15 Cafe • movable furniture')
    for i,(x,y,n)in enumerate(((-23.073,14.531,3),(-20.434,15.212,3),(-17.563,14.833,3),(-13.524,15.151,2))):
        B.ins('Law • cafe table',x,y,G)
        for j in range(n):
            u=2*pi*j/n+(i*.918 if n==3 else .15)
            B.ins('Law • pale blue shell',x+.796*sin(u),y+.796*cos(u),G,-u+.064*i)
        if i%2:
            B.b('Grey folio',x-.191,y+.163,G+.768,.291,.21,.022,'nGlaze',.006,.136)
            B.b('Text block',x-.194,y+.161,G+.783,.269,.186,.009,'inkwhite',.002,.136)
            B.col('Cup',x+.172,y-.118,G+.815,.039,.119,'ePearl',12,.057)
            B.col('Tea',x+.172,y-.118,G+.876,.046,.006,K,12)
    B.light('Atrium daylight',-18.556,16.284,9.456,863,9.471,5.937,c=(.875,.934,1))
    B.light('Interior bridge',-20.779,19.986,3.846,82,6.714,1.284)
    B.light('Seminar lobby',-14.839,19.819,3.871,37,3.832,1.221)
def seminar():
    g.group('46 Bentham House / 16 Seminars • Gideon Schreier Wing')
    q=B.at(-15.841,21.041)
    for a,b,z in ((-9.367,-.396,.056),(1.344,3.799,.126),(-.429,1.369,3.344)):
        q.slab('Former offices',a,b,0,.241,z,4.166,'wallIvory')
    q.slab('Flush timber threshold',-.481,1.363,-.142,.208,G-.057,G+.002,'oakMid')
    doorway(q.at(.461,.061),G,1.636,2.553,'eChrome',False,False)
    q.b('Room plaque',1.739,-.041,2.319,.614,.101,.203,'nIron',.006)
    q.txt('SEMINAR',1.739,-.103,2.327,.084)
    for x in(-7.883,-5.325,-2.749):
        screen(q,x,-.051,2.33,1.885,2.667,2,3,'nGlaze','glass')
    parquet(q,-4.931,3.7,.146,7.359,G,.557)
    q.slab('Room ceiling',-4.923,3.721,.191,7.347,4.076,4.176,'plasterWhite')
    q.slab('End wall',-4.969,3.793,7.204,7.46,G,4.18,'plasterWhite')
    q.slab('Teaching wall',3.599,3.839,.079,7.739,G,4.204,'wallIvory')
    q.slab('Partition',-5.284,-4.886,.05,7.442,G,4.205,'wallIvory')
    q.slab('Screened meeting',-3.437,-3.396,.109,7.489,G,4.188,'clearPane')
    for i in range(6):q.b('Joint',-3.422,.271+1.368*i,2.378,.056,.037,3.339,'eChrome')
    q.b('Articulated whiteboard',-.187,7.051,2.598,3.264,.069,1.417,'ePearl',.009)
    q.b('Pen tray',-.192,6.987,1.879,3.271,.141,.073,'eChrome',.007)
    q.b('Work table',0,4.711,G+.744,4.163,1.599,.081,'ePearl',.028)
    for s in(-1,1):
        for k in(-1,1):q.b('Aluminium leg',s*1.841,4.711+k*.629,G+.376,.061,.061,.743,'eChrome',.005)
        for j in range(3):q.ins('Law • ray chair',(j-1)*1.192,4.711+s*1.148,G,pi if s<0 else 0)
        q.ins('Law • ray chair',s*2.424,4.731,G,-s*T)
    tile(q,'Rug',-2.896,2.893,2.889,6.577,G+.015,.588,.622,'carpetGrey',.001,.009)
    for y in (2.853,6.597):q.b('Rug tape',0,y,G+.01,5.793,.068,.018,'ochre')
    r=q.at(3.542,4.278,-T)
    for k in (-1,0,1):
        r.b('Yellow storage',1.269*k,-.236,G+.514,1.256,.537,.853,'ochre',.004)
        r.b('Latch',1.269*k+.526,-.517,G+.826,.037,.029,.079,'eChrome')
    r.b('Monitor',0,-.167,2.403,2.321,.109,1.382,'nIron',.022)
    r.b('Dark screen',0,-.226,2.421,2.227,.015,1.295,'nGlaze')
    q.b('Service bulkhead',0,6.518,3.679,7.102,1.519,.802,'plasterWhite')
    for x in (-2.421,-.889,.889,2.421):
        q.col('Wall washer',x,5.674,3.623,.081,.342,'ePearl')
        q.col('Lens',x,5.678,3.448,.071,.011,'opalGlow')
        q.col('Spot',x,6.674,3.274,.089,.017,'nGlaze')
    for i in range(3):
        q.rod('Dry marker',(-1.473+i*.151,6.929,1.928),(-1.344+i*.151,6.929,1.928),.011,('nGarnet','nBlue','black')[i])
    for i in range(4):
        q.b('Seminar papers',-.879+.021*i,5.243,G+.797+.014*i,.289,.21,.013,('ePearl','nAqua','ePearl','nPetrol')[i],.002,(-1)**i*.142)
    q.b('Notebook',.022,5.334,G+.805,.361,.239,.046,'nEbon',.004,.142)
    q.b('Strip',.118,5.346,G+.829,.015,.229,.006,'nDesk',.002,.142)
    for x in (-1.699,.55):
        q.col('Carafe',x,4.597,G+.909,.051,.247,'eChrome',12,.041)
        q.col('Lid',x,4.597,G+1.036,.044,.024,IRON,10)
        q.col('Glass',x+.144,4.639,G+.843,.034,.114,'clearPane',12,.041)
    for y in (1.79,4.971):
        q.b('Line light',0,y,4.047,4.134,.087,.073,'opalGlow',.007)
        q.light('Seminar',0,y,3.947,102,4.733,2.878)
    for k,(x,y,rot)in enumerate(((-1.153,4.198,.148),(.97,5.139,-.116),(.022,4.187,.422))):
        q.b('Textbook',x,y,G+.798,.266,.188,.034,('nPetrol','eHide','nAqua')[k],.003,rot)
        q.b('Text',x,y,G+.817,.249,.174,.005,'nBone',.001,rot)
    B.cam(244,'Bentham House · student hub',(-14.476,16.411,2.137),(-19.419,13.514,2.37),18.95)
    q.cam(245,'Gideon Schreier Wing · seminar',(-1.515,.673,2.178),(.451,5.472,2.105),19.217)
    B.walk('Laws • common room to Student Hub and seminar',[(-9.496,5.217,G),(-14.171,5.217,G),(-15.271,5.543,G),(-15.403,7.258,G),(-15.411,10.671,G),(-15.368,12.162,G),(-15.417,14.544,G),(-15.429,18.823,G),(-15.381,21.083,G),(-15.362,23.581,G)])
def build():
    vestibule();commons();courtroom();hub();seminar();views()
