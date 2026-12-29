"""The former Chemistry building, Gower Place. See ../research/north.md.
Front frame is the line of the central plinth on OSM way 40269405.
"""
import geo as g
from north_parts import Frame,frame,edge,screen,doorway,lamp,tile
from math import sin,cos,pi,tau,hypot,atan2
from random import Random

K=Frame(-97.74,6.696,atan2(-17.322,-1.837))
G=2.04
UP=7.04
D=UP-G
F=Frame()
GROUP='42 Kathleen Lonsdale / '
stone='nAshlar'
warm='nCast'
rails='nIron'
porch=K.at(-.212)
a0=-8.92
a1=8.49

def motifs():
    # Radial anthemion and paterae modelled as lobes around a central boss.
    with g.prototype('KLB • patera'):
        for r,y,d,m in ((.206,0,.052,'nStone'),(.18,-.034,.055,warm),(.096,-.053,.078,stone),(.047,-.088,.064,warm)):
            F.rod('Medallion',(0,y,0),(0,y-d,0),r,m,20,r*.965)
        for i in range(10):
            a=i*tau/10
            F.rod('Petal',(.06*cos(a),-.102,.06*sin(a)),(.159*cos(a),-.095,.159*sin(a)),.023,stone,6,.037)
    with g.prototype('KLB • palmette'):
        F.b('Pedestal',0,0,.142,.783,.578,.284,'nStone')
        for s in (-1,1):
            for i in range(5):
                w=.38*(1-i/5);z=.43+.185*i
                F.rod('Anthemion',(.02*s,0,.26),(s*w,.0,z),.081,'nStone',7,.045)
                F.rod('Leaf',(.023*s,-.034,.245),(s*w,-.098,z),.037,warm,7,.052)
                F.ball('Lobe',s*w,-.067,z,.057,stone,8,5)
        F.rod('Stem',(0,0,.3),(0,0,1.234),.089,stone,7,.062)
    with g.prototype('KLB • Tower of Winds'):
        # Shallow concave flutes are part of the solid mesh. No disconnected flat strips.
        n=24;vs=[];fs=[]
        for h,r in ((.474,.463),(1.1,.464),(3.46,.439),(7.736,.391),(8.78,.385)):
            for i in range(n):
                for j,k in ((0,1),(.17,.987),(.48,.965),(.79,.987),(.94,1)):
                    a=(i+j)*tau/n
                    vs.append((k*r*cos(a),k*r*sin(a),h))
        k=n*5
        for j in range(4):
            for i in range(k):
                a=j*k+i;b=j*k+(i+1)%k
                fs.append((a,b,b+k,a+k))
        g.mesh('Fluted limestone',vs,fs,stone)
        F.b('Square plinth',0,0,.079,1.193,1.193,.16,warm,.009)
        for z,h,r,R,m in ((.208,.1,.585,.581,stone),(.329,.131,.518,.468,warm),(.458,.125,.473,.46,stone),
          (8.795,.094,.436,.419,stone),(8.918,.166,.42,.438,warm),(9.231,.483,.431,.573,stone),(9.527,.123,.568,.586,warm)):
            F.col('Order',0,0,z,r,h,m,40,R)
        for z,r,t in ((.24,.534,.055),(.404,.475,.041),(8.728,.397,.034),(8.854,.411,.022),(9.135,.471,.022),(9.576,.586,.024)):
            F.tor('Fillet',0,0,z,r,t,warm,40,7)
        for i in range(24):
            f=F.at(0,0,i*tau/24)
            f.shape('Water leaf',[(-.054,8.885),(.054,8.885),(.047,9.297),(0,9.415),(-.047,9.297)],-.48,-.414,warm)
            f.rod('Reed',(0,-.436,8.904),(0,-.574,9.543),.027,warm,6,.056)
            if i%2==0:
                f.rod('Scallop',(0,-.46,9.08),(0,-.565,9.224),.062,stone,8,.025)
                f.ball('Leaf tip',0,-.549,9.171,.042,warm,8,5)
        for z,w,h in ((9.592,1.15,.055),(9.694,1.219,.144),(9.788,1.277,.051)):
            F.b('Abacus',0,0,z,w,w,h,warm,.006)

def sash(f,x,y,z,w,h,n,through=False,m='sash',style=0):
    if not through:
        f.b('Recess',x,y-.011,z,w+.054,.034,h+.048,'nSoot')
        f.b('Recessed glazing',x,y-.046,z,w-.045,.032,h-.048,'glass' if style!=2 else 'darkglass')
        if style==1:
            for i in range(12):f.b('Venetian blind',x,y-.068,z+h*.451-.046*i,w-.098,.031,.021,'nStone')
        if style==2:f.b('Transmitted light',x,y-.069,z+h*.37,w-.11,.02,.048,'glow')
        windowY=y-.075
    else:
        windowY=y
        f.b('Daylit glazing',x,windowY+.012,z,w,.017,h,'clearPane')
    frame(f,x,windowY,z,w,.105,h,.045,m,n='Window casing')
    for i in range(n-1):f.b('Central mullion',x+w*((i+1)/n-.5),windowY-.026,z,.047,.106,h-.02,m)
    if h>1.2:
        f.b('Upper transom',x,windowY-.046,z+h*.224,w,.146,.082,m,.005)
        for i in (.026,-.187,-.361):f.b('Fine lower transom',x,windowY,z+i*h,w,.063,.016,m)
    f.b('Stone sill',x,windowY-.106,z-h*.5-.025,w+.195,.253,.094,warm,.004)

def wing_bay(f,w,style=0,through=False,end=False,high=False):
    # A full-height, recessed bay. Gaps between the dressed blocks retain dark masonry backing.
    W=1.631 if end else 1.516
    wall='nCast' if end else stone
    for bottom,top in ((-.2,.264),(1.487,2.986),(6.11,7.626),(10.51,11.91),(13.224,14.21)):
        if high and top<2.04:continue
        if high:bottom=max(2.04,bottom)
        h=(top-bottom)/max(1,round((top-bottom)/.617))
        for i in range(round((top-bottom)/h)):
            f.b('Ashlar course',0,.268,bottom+(i+.5)*h,w-.004,.53,h-.005,wall)
    for j,(z,Z) in enumerate(((.264,1.487),(2.986,6.11),(7.626,10.51),(11.91,13.224))):
        if high and Z<2.04:continue
        open_here=through and j==1
        w0=W*(.92 if j==0 else 1)
        for s in (-1,1):
            h=(Z-z)/max(1,round((Z-z)/.654));width=(w-w0)/2
            for i in range(round((Z-z)/h)):
                f.b('Course return',s*(w0*.5+width/2),.268,z+(i+.5)*h,width-.005,.529,h-.006,wall)
            f.b('Window reveal',s*(w0*.5+.022),.32,(z+Z)/2,.052,.494,Z-z,warm)
        if not open_here:f.b('Window backing',0,.405,(z+Z)/2,w0+.03,.249,Z-z+.028,'nStone')
        sash(f,0,.281,(z+Z)/2,w0,Z-z,2 if j!=0 else 3,open_here,'sash',style)
    # Pilaster, apron, attic parapet and simulated weathering on the underside of projecting sills.
    for s in (-1,1):
        for z,Z,t,depth,m in ((1.67,2.014,.478,.326,warm),(2.012,2.21,.401,.229,'nStone'),
             (2.21,11.439,.33,.211,stone),(11.44,11.523,.375,.249,'nStone'),
             (11.52,11.813,.381,.238,warm),(11.802,11.938,.421,.285,stone)):
            if high and Z<2.04:continue
            f.b('Pilaster',s*(w-t)/2,-depth/2+.023,(z+Z)/2,t-.003,depth,Z-z,m,.004)
    for z,h,d,m in ((.038,.19,.105,'nStone'),(1.588,.117,.13,'nStone'),(1.786,.176,.194,warm),
        (2.021,.074,.247,warm),(2.741,.04,.045,'nStone'),(6.82,.038,.041,'nStone'),
        (11.851,.146,.312,warm),(12.03,.041,.321,'nSoot'),(13.398,.099,.342,warm),(13.487,.061,.392,'nStone'),
        (13.71,.104,.51,warm),(13.821,.115,.555,stone),(14.244,.132,.251,warm)):
        if high and z<1.967:continue
        f.b('Cornice',0,-d/2+.017,z,w-.003,d,h,m,.003)
    f.b('Lugged apron',0,-.071,7.245,W+.586,.183,.607,stone,.008)
    f.b('Apron lip',0,-.171,7.53,W+.674,.185,.096,warm,.006)
    for s in (-1,1):
        x=s*(W/2+.038)
        f.b('Lug',x,-.103,6.911,.358,.176,.132,warm,.004)
        f.ins('KLB • patera',x,-.168,7.213,0,.919)
        f.b('Parapet pier',s*w*.283,-.286,13.307,.136,.197,.402,'nStone')
    for j in range(8):f.b('Dentil',(j-3.5)*w/8,-.237,13.583,.184,.192,.158,stone)

def balustrades():
    with g.prototype('KLB • iron infill'):
        for z in (.036,.177,1.145,1.284):F.b('Rail',0,0,z,1.694,.053,.032,rails)
        for i in (-1,1):
            for j in (.801,.679):F.b('Pickett',i*j,0,.643,.027,.032,1.267,rails)
            F.rod('Saltire',(-.668,0,.666+.465*i),(.669,0,.666-.465*i),.019,rails,6)
            for z in (.108,1.218):
                F.ball('Rivet',i*.414,0,z,.061,rails,8,4)
        F.path('Rosette',[(.128*cos(t),-.031,.665+.128*sin(t))for t in [tau*i/16 for i in range(17)]],.024,rails)
        F.rod('Boss',(0,-.051,.667),(0,.03,.667),.053,rails,8)
    with g.prototype('KLB • candelabrum'):
        for z,w,h,m in ((.054,.958,.109,'nStone'),(.206,.832,.196,rails),(.379,.733,.11,rails),
                        (2.03,.641,.126,rails),(2.203,.632,.152,rails)):
            F.b('Candelabrum',0,0,z,w,w,h,m,.012)
        for s in (-1,1):
            for k in (-1,1):
                F.rod('Cast upright',(s*.316,k*.316,.166),(s*.215,k*.219,2.212),.063,rails,10,.036)
                F.ball('Acorn',s*.244,k*.246,2.294,.084,rails,10,6)
                F.rod('St Andrew cross',(s*.296,k*.296,.39),(-s*.254,k*.254,1.966),.031,rails)
                F.rod('St Andrew cross',(s*.289,k*.293,.39),(s*.259,-k*.251,1.966),.031,rails)
        for j in range(4):
            f=F.at(0,0,j*pi/2)
            for z in (.564,1.216,1.819):
                f.path('Cast roundel',[(.136*cos(i*tau/12),-.297+.039*z,z+.141*sin(i*tau/12))for i in range(13)],.022,rails)
        for z,h,r,R in ((2.266,.125,.234,.179),(2.453,.286,.141,.215),(2.62,.115,.263,.284),(2.711,.112,.203,.162)):
            F.col('Fitter',0,0,z,r,h,rails,18,R)
        F.ball('Opal glass',0,0,2.871,.202,'nOpal',16,10)

def fence(f,x,X,y,z,bays,posts=True):
    dx=(X-x)/bays
    for i in range(bays):f.ins('KLB • iron infill',x+dx*(i+.5),y,z,0,(dx/1.694,1,1))
    if posts:
        for i in range(bays+1):
            f.b('Cast post',x+i*dx,y,z+.681,.071,.071,1.362,rails,.003)
            f.ball('Finial',x+i*dx,y,z+1.357,.047,rails,7,5)

def porch_steps():
    f=porch
    g.group(GROUP+'02 Gower Place / podium and return flights')
    f.slab('Podium',-5.79,5.79,.096,3.91,-.21,G-.102,stone)
    f.slab('Tread',-5.91,5.91,-.027,3.884,G-.125,G,'nStone',.011)
    for i in range(4):
        z=(i+.5)*.467
        for j in range(9):
            f.b('Podium • joint', (j-4)*1.284,.052,z,1.274,.121,.461,stone)
    for z,h,d,m in ((.08,.173,.17,'nSoot'),(.248,.134,.146,'nStone'),(1.852,.129,.163,warm)):
        f.b('Plinth',0,.028,z,11.59,d,h,m,.007)
    for u in (-1.622,0,1.622):
        f.b('Vent',u,-.019,.945,.668,.034,1.03,'nIron')
        frame(f,u,-.046,.945,.731,.076,1.098,.055,warm,.006)
        # Clipped diamond pattern in cast stone.
        for slope in (-1,1):
            for i in range(-3,4):
                x=i*.243
                p=max(-.305,x-.31);q=min(.305,x+.31)
                if q-p>.006:f.tilt('Pierced grid',(u+p,.943+slope*1.518*(p-x)),(u+q,.943+slope*1.518*(q-x)),-.059,.064,.046,warm)
    fence(f,-5.401,5.401,.097,G,7)
    for s in (-1,1):
        f.ins('KLB • candelabrum',s*5.678,.195,G)
        f.ins('KLB • candelabrum',s*9.496,.239,G)
        f.b('Gate pier',s*9.496,.497,G/2,.925,1.03,G,'nStone',.009)
        f.b('Pier cap',s*9.496,.387,G-.069,1.041,1.165,.143,warm,.009)
        count=11 if s==1 else 12
        dx=3.194/count
        for i in range(count):
            x=5.825+(i+.5)*dx;z=(count-i)*G/count
            f.b('Gower Place stair',s*x,1.929,z/2-.015,dx+.01,2.264,z+.03,'nStone',.005)
            f.b('Projecting nose',s*(x+dx*.49),1.922,z-.036,.068,2.292,.071,warm,.005)
            if i<count-2:f.rod('Cast baluster',(x*s,.75,z-.04),(x*s,.75,z+.97),.015,rails,6)
        f.rod('Rail over steps',(s*5.73,.75,G+1.061),(s*8.465,.75,1.341),.035,rails)
        f.b('Flanking pier',s*7.55,3.33,1.059,3.664,.561,2.201,'nStone')
        f.b('Tier cap',s*7.55,3.257,2.124,3.707,.765,.161,warm,.011)
        f.b('Iron gate',s*9.224,1.831,.667,.052,2.236,.074,rails)
        for i in range(14):f.b('Spindle',s*9.224,.754+.17*i,.704,.031,.023,1.371,rails)
        # Open return at foot of flight. Gate is set against outer pier.
        for x0,x1 in ((10.08,47.89),):
            r=f.at(s*x0,.469,0 if s>0 else pi)
            r.b('Boundary plinth',(x1-x0)/2,0,.108,x1-x0,.351,.241,'nStone',.008)
            fence(r,0,x1-x0,0,.228,22)
        r=f.at(s*47.89,.469,pi/2)
        fence(r,0,2.45,0,.15,2)

def portal():
    g.group(GROUP+'03 Peristyle / vestibule')
    f=porch
    for s in (-1,1):
        f.ins('KLB • Tower of Winds',s*2.493,2.146,G)
        # Narrow sidelights in the antae; cast returns separated from the wall behind.
        ant=f.at(s*4.473,2.336)
        for z,Z in ((2.04,2.922),(5.667,7.773),(9.925,11.862)):
            ant.b('Anta',0,.438,(z+Z)/2,2.039,1.394,Z-z,stone)
        for z,Z in ((2.922,5.667),(7.773,9.925)):
            for a in (-1,1):ant.b('Anta return',a*.669,.404,(z+Z)/2,.699,1.334,Z-z,warm)
            sash(ant,0,.067,(z+Z)/2,.649,Z-z,1)
        for a in (-1,1):
            u=a*.641
            ant.b('Anta pilaster',u,-.047,6.812,.736,.886,9.551,stone,.008)
            for z,w,h,t in ((2.093,.826,.203,.992),(2.261,.796,.133,.94),(11.325,.781,.432,.934),(11.661,.839,.178,1.028),(11.79,.876,.085,1.063)):
                ant.b('Return of capital',u,-.036,z,w,t,h,warm,.005)
            for j in range(8):ant.b('Reeding',u+(j-3.5)*.089,-.519,11.312,.037,.041,.398,'nStone')
        ant.b('Flank',0,1.523,6.897,2.042,1.524,9.788,stone)
        ant.b('Identification',0,-.569,4.159,.492,.053,.688,rails,.005)
        ant.txt('UCL',0,-.601,4.386,.105)
        ant.txt('KATHLEEN',0,-.601,4.107,.049)
        ant.txt('LONSDALE',0,-.601,4.039,.049)
        ant.txt('BUILDING',0,-.601,3.974,.049)
        # Two windows beyond the inner pair of columns.
        f.b('Pavilion',s*6.915,3.593,7.87,3.56,.381,8.074,stone)
        f.b('Podium return',s*6.915,3.41,.989,3.56,.675,2.212,stone)
        wing_bay(f.at(s*6.942,2.901),3.516,1,False,True,True)
    # Behind the colonnade.
    a=f.at(0,3.641)
    for s in (-1,1):a.b('Portal wall',s*2.736,.01,6.955,3.086,.526,9.835,stone)
    a.slab('Surdoor',-1.222,1.222,-.258,.295,5.894,11.897,stone)
    a.b('Stair landing return',0,-.193,G-.029,6.938,1.115,.055,'nStone')
    a.b('Doorstone',0,-.247,G+.038,2.478,.612,.081,warm,.008)
    for s in (-1,1):
        a.b('Jamb',s*1.188,-.338,4.108,.379,.245,3.941,warm,.006)
        a.b('Console',s*1.528,-.432,6.324,.176,.504,.953,warm,.009)
        for j in range(7):a.ins('KLB • patera',s*1.188,-.461,2.748+j*.398,0,.346)
        a.ins('KLB • patera',s*1.529,-.678,6.082,0,.449)
        sash(a,s*.693,-.287,8.897,1.131,2.824,2)
    for i in range(6):a.ins('KLB • patera',(i-2.5)*.418,-.476,6.209,0,.337)
    for z,w,h,d,m in ((6.204,2.824,.332,.232,warm),(6.464,3.135,.156,.267,'nStone'),(6.817,3.404,.52,.452,warm),
        (7.156,3.625,.19,.839,stone),(7.218,3.755,.092,.862,warm)):
        a.b('Lintel',0,-.257-d/2,z,w,d,h,m,.004)
    for i in range(23):a.b('Dentil',(i-11)*.146,-.775,6.947,.084,.149,.127,'nStone')
    for s in (-1,1):a.tilt('Door pediment',(0,7.467),(s*1.951,7.201),-.862,.608,.083,warm)
    a.ins('KLB • palmette',0,-.872,7.456,0,.38)
    # Exterior doors deliberately held open, stationary leaves and decorative fanlight above.
    doorway(a.at(0,-.265),G+.074,1.817,2.646,'nRail',True,True,'nRail')
    screen(a,0,-.273,5.496,2.027,1.017,6,3,'nEbon','clearPane',.024)
    for i in range(5):
        for j in range(2):
            x=(i-2)*.358;z=5.397+j*.351
            a.path('Lead light',[(x+.128*cos(t),-.343,z+.128*sin(t))for t in [tau*k/12 for k in range(13)]],.012,'nIron',5)
    a.b('Recessed mat',0,.369,G+.009,1.94,1.164,.018,'nSlate')
    g.group(GROUP+'04 Pediment / frieze')
    for z,w,h,y,Y,m in ((11.995,17.39,.267,.532,3.646,warm),(12.267,17.407,.33,.55,3.954,stone),
        (12.513,17.44,.124,.47,3.951,warm),(12.649,17.584,.159,.405,3.956,'nStone'),
        (13.113,17.56,.797,.455,3.926,warm),(13.562,17.66,.085,.351,3.992,stone),
        (13.729,17.812,.217,.292,3.991,'nStone'),(13.888,18.038,.093,.211,4.191,warm),
        (14.081,18.364,.315,.114,4.147,stone),(14.325,18.501,.171,.037,4.101,warm)):
        f.slab('Entablature',-w/2,w/2,y,Y,z-h/2,z+h/2,m,.007)
    for i in range(107):f.b('Dentil',(i-53)*.166,.205,13.715,.097,.244,.185,warm)
    for i in (-4.504,-2.582,-.935,.935,2.582,4.504):f.ins('KLB • patera',i,.529,12.203,0,1.024)
    f.txt('VNIVERSITY  OF  LONDON   VNIV. COLL.',0,.438,13.166,.491,'nSoot',.014)
    f.txt('ANNO DOM',-6.962,.436,13.133,.432,'nSoot',.016)
    f.txt('MCMXIII',6.982,.436,13.133,.437,'nSoot',.016)
    f.shape('Tympanum',[(-5.847,14.344),(0,15.964),(5.847,14.344)],.347,3.613,stone)
    for s in (-1,1):
        for z,y,h,d,m in ((15.428,.297,.072,.323,'nStone'),(15.559,.291,.079,.493,warm),(15.756,.199,.225,.649,stone),
                          (15.896,.077,.094,.723,'nStone'),(16.012,.007,.152,.796,warm)):
            f.tilt('Raking cornice',(0,z),(s*5.999,z-1.549),y,d,h,m,.005)
        f.ins('KLB • palmette',s*5.119,.501,14.812,0,.69)
    f.ins('KLB • palmette',0,.489,16.018,0,.957)
    f.shape('Setback attic',[(-4.976,14.017),(-4.976,17.777),(0,18.392),(4.976,17.777),(4.976,14.017)],3.967,7.331,stone)
    f.b('Attic ledge',0,3.988,16.955,10.089,.244,.115,'nStone')

def envelope():
    motifs();balustrades()
    # Two runs in eight bays, projecting bays at the ends. Slight asymmetry of the two returns.
    g.group(GROUP+'01 Gower Place / low wings')
    spans=((-48.04,-44.45,3.612,1),(-44.45,-36.83,1.553,2),
           (-36.83,a0,3.321,8),(a1,37.23,2.836,8),(37.23,45.01,1.472,2),(45.01,48.14,2.673,1))
    rng=Random(1913)
    for i,(x,X,y,bays) in enumerate(spans):
        w=(X-x)/bays
        if bays<8:
            y0=min(y,spans[i-1][2] if i else y);y1=max(y,spans[i-1][2] if i else y)
            if y1>y0:K.b('Return',x,(y0+y1)/2,7.082,.342,y1-y0+.083,14.448,stone)
        for style in range(3):
            if bays<=2:break
            with g.prototype('KLB • bay %d.%d'%(i,style)):wing_bay(F,w,style)
        for j in range(bays):
            u=x+(j+.5)*w;through=8.4<u<22.9
            if bays<8 or through:wing_bay(K.at(u,y),w,rng.randint(0,2),through,bays==2)
            else:K.ins('KLB • bay %d.%d'%(i,rng.randint(0,2)),u,y)
            if j%4==0 or j==bays-1:
                a=u-.43*w
                K.col('Downpipe',a,y-.259,6.711,.057,13.62,'nIron',9)
                for k in range(6):K.col('Pipe clamp',a,y-.259,1.2+2.016*k,.078,.045,'nIron',9)
        K.slab('Base',x,X,y+.483,18.9,-.2,G-.13,'stock')
        if X<0 or x>23:K.slab('Backing',x,X,y+.512,18.875,G-.175,14.012,'stock')
        K.slab('Upper floors',x,X,y+.482,18.675,6.864,14.168,'stock')
    for x,y,X,Y in ((-10.01,2.567,-8.538,3.832),(8.29,2.567,8.868,3.167),(36.84,1.512,37.45,3.447),(-44.613,1.518,-44.202,3.949)):
        K.slab('Return',x,X,y,Y,2.233,14.206,stone)
    porch_steps();portal()
    # Flat lower roof masked by the dormered mansard.
    g.group(GROUP+'05 Roofscape / mansard')
    K.slab('Podium base',a0,a1,3.53,19.087,-.179,G-.088,'stock')
    K.slab('Main deck',-48.032,48.137,3.487,19.076,13.78,14.162,'lead')
    K.slab('First floor backing west',-8.915,-3.514,3.525,19.221,G-.484,13.919,'stock')
    K.slab('First floor backing east',3.548,8.487,3.646,18.874,6.894,13.919,'stock')
    K.slab('First floor backing east',3.548,8.487,3.646,5.235,G-.094,6.894,'stock')
    K.slab('Main roof backing',-3.614,3.553,3.962,19.233,11.71,13.964,'stock')
    # Local section viewed from the east, x = global local y, extrusion follows -x.
    section=K.at(48.077,0,pi/2)
    section.shape('Mansard',[(3.427,14.061),(4.964,16.721),(6.476,17.379),(6.616,20.345),(8.842,21.392),
          (9.51,21.611),(12.25,22.05),(15.28,21.733),(16.75,20.441),(18.856,20.276),(18.88,14.019)],0,96.047,'nAttic')
    for j in range(34):
        x=-46.789+j*2.833
        if abs(x)>4.71:
            f=K.at(x,3.894)
            f.b('Zinc cheeks',0,.552,15.182,1.362,1.021,1.617,'lead',.014)
            f.b('Dormer cap',0,.47,16.064,1.49,1.341,.187,'nAttic',.009)
            sash(f,0,.034,15.222,1.116,1.337,2,False,'sash',j%3)
            f.rod('Standing seam',(1.188,-.512,14.025),(1.188,1.013,16.709),.025,'lead',6)
    for j in range(25):
        f=K.at(-45.349+j*3.801,6.353)
        f.b('Lifted roof fascia',0,.091,18.849,3.789,.313,3.237,'lead')
        screen(f,0,-.107,18.902,3.143,1.886,4,2,'steel','glass',.062)
    K.b('Slab trim',0,6.339,20.28,95.941,.516,.178,'steel')
    for i in range(6):
        w=15.682;x=-39.155+w*i
        cross=K.at(x+w/2,12.139,pi/2)
        sections=[(u,22.821-.053*u*u) for u in [j*.738 for j in range(-5,6)]]
        for j,(a,b) in enumerate(zip(sections,sections[1:])):
            cross.tilt('Curved plant screen',a,b,w/2,w-.092,.103,'lead' if j<3 or j>6 else 'glass')
            for u in range(8):cross.tilt('Raised seam',a,b,u*w/8,.043,.142,'steel')
        for u in (0,w):
            cross.shape('Barrel end',sections+[(3.688,20.901),(-3.688,20.901)],u-.074,u+.074,'lead')
    for u in (-44.1,-36.28,-18.117,-9.616,6.944,16.884,33.451,41.612):
        K.b('Rooftop box',u,16.84,21.343,3.603,2.786,1.982,'steel',.032)
        for i in range(11):K.b('Louvre',u,18.228,20.558+.146*i,3.483,.144,.074,'lead')
        for a in (-.893,.894):
            K.col('Vent cowling',u+a,16.798,22.677,.361,.718,'steel')
            K.col('Vent cap',u+a,16.798,23.089,.502,.161,'lead',16,.391)
    rear()
    # The DTM in the aisle between the outbuildings is ~2 m below Gower Place.
    # Tie upper roof stations to the DSM median over the street, preserving the historic eave.
    datum=14.21
    for (proto,collection,mat,smooth,b),batch in g.DATA.items():
        if proto or not collection.startswith((GROUP+'05 ',GROUP+'06 ')):continue
        heights=batch[0]
        for i in range(2,len(heights),3):
            if heights[i]>datum:heights[i]=datum+(heights[i]-datum)*(21.417-datum)/(22.821-datum)

def rear():
    g.group(GROUP+'06 Rear light wells / link')
    # Rear service bays and secondary elevations. The centre window spans the half landing.
    for x,X,y,n in ((-48.043,-33.278,20.35,4),(-33.278,-5.81,19.522,8),(-5.81,-3.561,19.954,1),
                    (3.273,29.909,19.054,8),(29.909,36.311,20.018,2),(36.311,45.18,20.829,3),(45.18,48.119,17.898,1)):
        K.slab('Stock brick backing',x,X,18.188 if y>18 else 17.24,y,-.21,19.52,'stock')
        K.b('Rear coping',(x+X)/2,y-.433,19.71,X-x+.146,1.142,.247,'nStone')
        secondary(K.at((x+X)/2,y,pi),X-x,n)
    for x,s,y,Y in ((-48.047,1,3.589,20.32),(48.137,-1,2.671,17.917)):
        f=K.at(x,(y+Y)/2,-pi/2*s)
        f.b('End elevation',0,.243,9.861,Y-y,.53,20.118,'stock')
        secondary(f,Y-y,4)
    # Historic elevated copper tube from the laboratory to the Wilkins north range.
    f=Frame(-72.049,16.953)
    f.b('Elevated link',0,0,7.561,10.74,3.046,2.857,'copper',.067)
    f.b('Stringer',0,0,6.178,10.778,3.113,.184,'lead')
    for s in (-1,1):
        for i in range(6):
            x=(i-2.5)*1.648
            f.rod('Oculus',(x,s*1.491,7.561),(x,s*1.542,7.561),.401,'darkglass',20)
            f.path('Gasket',[(x+.401*cos(k*pi/10),s*1.563,7.561+.401*sin(k*pi/10))for k in range(21)],.046,'lead')
        for i in range(15):f.b('Standing seam',(i-7)*.741,s*1.536,7.541,.034,.056,2.618,'patina')
    f.b('Skylight',0,0,9.134,8.361,2.244,.254,'glass')
    for i in range(11):f.b('Bar',.814*(i-5),0,9.279,.064,2.298,.083,'lead')

def secondary(f,w,n,upper=False):
    for z in (.34,2.076,7.031,11.766,15.804,19.729):
        f.b('String course',0,-.064,z,w,.166,.149,'nStone')
    for i in range(n):
        x=w*((i+.5)/n-.5)
        for j,(z,h) in enumerate(((1.198,1.26),(4.643,3.041),(9.36,2.923),(13.867,2.094),(17.747,2.006))):
            if upper and j<=2:continue
            size=w/n*.581
            f.b('Lintel',x,-.062,z+h/2+.115,size+.332,.15,.194,'nStone')
            f.b('Cill',x,-.119,z-h/2-.052,size+.249,.263,.121,'nCast')
            screen(f,x,-.124,z,size,h,3,2,'steel','glass' if (i+j)%3 else 'darkglass',.041)

def outside_views():
    porch.cam(131,'Gower Place • 1913 frontispiece',(0,-9.162,8.261),(0,3.277,8.174),9.44)
    porch.cam(132,'Kathleen Lonsdale • street return',(19.7,-5.77,1.724),(-4.133,3.333,6.187),21.5)
    porch.cam(133,'Tower of Winds • doorway',(-1.721,.437,G+1.56),(.087,3.293,G+2.272),17.5)

def dino(f):
    """Didactic cast study from the entrance photograph, beneath a suspended vitrine canopy.
    Y runs along the tail. Small joints get progressively narrower away from the hips.
    """
    g.group(GROUP+'12 Collections / Deinonychus cast')
    base=G+.431
    f.b('White plinth',0,0,G+.198,1.018,3.443,.402,'nWash',.014)
    f.b('Shadow gap',0,0,G+.117,1.029,3.456,.021,'nSoot')
    f.b('Baseboard',0,0,base-.023,1.061,3.501,.051,'nFlor',.004)
    f.b('Canopy',0,0,6.204,1.059,3.499,.215,'plasterWhite',.009)
    for s in (-1,1):
        f.b('Vitrine',s*.517,0,(base+6.175)/2,.012,3.471,6.168-base,'clearPane')
        f.b('Vitrine',0,s*1.738,(base+6.175)/2,1.042,.011,6.168-base,'clearPane')
        for j in range(5):f.col('Spot',s*.304,(j-2)*.646,6.087,.024,.013,'opalGlow',8)
        for k in (-1,1):f.b('Joint',s*.518,k*1.739,(base+6.128)/2,.009,.009,6.152-base,'steel')
        f.b('Support',s*.216,-.357,base+.022,.042,1.304,.047,'nIron')
        f.b('Support',0,-.357+s*.636,base+.022,.417,.047,.047,'nIron')
    f.b('Rail',0,-.339,base+.025,.044,1.308,.046,'nIron')
    f.rod('Stand',(0,-.313,base),(0,-.313,base+1.551),.0145,'nIron')
    z=base+1.432
    def bone(a,b,r,t=None,m='nFossil',joint=True):
        t=t if t else r
        f.rod('Fossil',a,b,r,m,7,t)
        if joint:f.ball('Articulation',*b,t*1.37,m,8,5)
    def spine(y):
        return (.058*sin(y*3.72),y,z-.393*(y+.704)**2 if y<-.68 else z-.057+.049*cos(3*y)-.017*y)
    last=spine(-1.277)
    for i in range(55):
        y=-1.216+.052*i
        radius=.034 if i<24 else .034-(i-24)*.000947
        pt=spine(y)
        bone(last,pt,radius,radius*.97)
        for s in (-1,1):
            tx,ty,tz=pt
            bone(pt,(tx+s*radius*.949,ty+.036,tz+radius*1.92),radius*.414,radius*.307,'nFossil',False)
            if -.951<y<-.286:
                lateral=.089+.071*sin((y+.951)*pi/.665)
                mid=(tx+s*lateral,ty+.081,tz-.126)
                bone(pt,mid,.0088,.0072,joint=False)
                bone(mid,(tx+s*lateral*.642,ty+.164,tz-.266),.0071,.0043,joint=False)
        last=pt
    # Broad orbital joints, curved skull bars and pelvis.
    f.ball('Braincase',0,-1.297,z-.153,(.098,.088,.075),'nFossil',10,6)
    for side in (-1,1):
        f.path('Orbit',[(side*.092,-1.311+.055*cos(j*pi/7),z-.184+.061*sin(j*pi/7))for j in range(15)],.013,'nFossil')
        bone((side*.099,-.522,z-.094),(side*.127,-.087,z-.052),.023,.041)
        bone((side*.124,-.337,z-.224),(side*.099,-.487,z-.084),.019,.031)
    # Open skull with mandible, cheek bars and maxillary teeth.
    for s in (-1,1):
        a=(-.031+s*.061,-1.274,z-.128)
        b=(-.031+s*.039,-1.532,z-.216)
        c=(-.031+s*.037,-1.543,z-.276)
        d=(-.031+s*.072,-1.287,z-.244)
        e=(-.031+s*.067,-1.35,z-.199)
        for A,B,r in ((a,b,.026),(b,c,.011),(d,c,.016),(a,d,.022),(a,e,.017),(d,e,.012),(e,b,.009)):
            bone(A,B,r,joint=False)
        for i in range(7):
            ty=-1.519+i*.021;tz=z-.211+.00357*i
            bone((-.031+s*.046,ty,tz),(-.031+s*.046,ty+.004,tz-.033),.0061,.001,'nBone',False)
        bone(spine(-1.205),a,.034)
        # Shoulder blade, forearm, manus and claws.
        q=(s*.144,-.868,z-.118);e=(s*.167,-.707,z-.289);w=(s*.129,-.967,z-.397)
        bone(spine(-.755),q,.021)
        bone(q,e,.018)
        bone(e,w,.014,.009)
        bone((e[0]+s*.027,e[1],e[2]),w,.008,.007)
        for i in range(3):
            u=(w[0]+s*(i-1)*.039,w[1]-.061-.015*i,w[2]-.052+i*.013)
            bone(w,u,.009,.007)
            bone(u,(u[0],u[1]-.014,u[2]-.044),.009,.003)
        hip=(s*.142,-.296,z-.095);knee=(s*.184,-.588+s*.128,z-.405)
        ankle=(s*.193,-.253+s*.307,z-.726)
        foot=(s*.15,-.336+s*.402,z-.969+s*.088)
        bone(spine(-.346),hip,.041,.034)
        bone(hip,(s*.107,-.101,z-.296),.025,.016)
        bone(hip,knee,.034,.025)
        bone(knee,ankle,.027,.021)
        bone((knee[0]+s*.041,knee[1],knee[2]),ankle,.014,.008)
        bone(ankle,foot,.025,.016)
        for i in (-1,0,1):
            u=(foot[0]+s*i*.046,foot[1]-.073,foot[2]-.025+(.128 if i==-1 else .01*i))
            v=(u[0],u[1]-.089,u[2]-.017)
            bone(foot,u,.016,.011)
            bone(u,v,.013,.01)
            bone(v,(u[0],v[1]-.031,v[2]-(.106 if i==-1 else .042)),.012,.002)
        f.rod('Mount',(foot[0],foot[1],base),foot,.007,'nIron',6)
    f.b('Caption',0,-1.408,base+.112,.304,.036,.216,'nBone',.005)
    f.txt('Deinonychus',0,-1.429,base+.148,.031,'nIron')
    for i in range(6):f.b('Caption',0,-1.432,base+.111-i*.011,.249-i*.018,.004,.003,'nSoot')
    f.light('Display case',0,-.274,5.924,38,.754,1.781,(0,-.34,z),(.869,.926,1))

def cabinet(f):
    g.group(GROUP+'12 Collections / stones and fossils')
    z=G+.812
    f.b('Cabinet',0,0,G+.39,.835,2.441,.791,'nWash',.021)
    f.b('Shadow gap',0,0,G+.157,.849,2.446,.032,'nGrout')
    f.b('Landing',0,0,z-.044,.942,2.508,.106,'nFlor',.009)
    f.b('Glass top',0,0,z+.469,.922,2.488,.009,'clearPane')
    for s in (-1,1):
        f.b('Top rail',s*.451,0,z+.477,.013,2.476,.021,'brushedMetal')
        f.b('Glass side',s*.449,0,z+.235,.013,2.471,.469,'clearPane')
        f.b('Glass end',0,s*1.227,z+.235,.887,.011,.463,'clearPane')
        for k in (-1,1):f.b('Corner',s*.451,k*1.229,z+.24,.012,.012,.479,'steel')
    geological(f,z,4,5,('nGarnet','nFossil','nSpecimen','nStone'),0)

def geological(f,z,count,seed,colors,y=0):
    r=Random(seed)
    for i in range(count):
        a=f.at(0,y+(i-(count-1)/2)*.528)
        for j in range(14):
            q=a.at(.116*r.uniform(-1,1),.125*r.uniform(-1,1),r.uniform(0,pi))
            if i%2:
                q.ball('Mineral',0,0,z+.074+r.random()*.046,(.066+r.random()*.05,.064+r.random()*.071,.066+r.random()*.081),colors[(i+int(j%5==0))%len(colors)],7,4)
            else:
                v=.095+r.random()*.126
                q.rod('Crystal',(0,0,z),(.042,.017,v+z),.047,colors[(i+int(j%4==0))%len(colors)],6,.063)
                q.rod('Pyramid',(.042,.017,v+z),(.063,.023,v+z+.077),.063,colors[(i+int(j%4==0))%len(colors)],6,.004)
        a.b('Accession',-.292,0,z+.026,.127,.191,.047,'nBone')
        for k in range(4):a.b('Caption',-.332+.021*k,0,z+.053,.005,.134-.017*k,.006,'nSoot')

def ionic(f,x,y):
    f.b('Plinth',x,y,G+.042,.681,.681,.084,'plasterWhite',.009)
    for z,r,h,R in ((.115,.33,.096,.313),(.193,.298,.071,.256),(.256,.254,.097,.223),
                    (2.174,.224,3.781,.198),(4.089,.209,.067,.203),(4.169,.211,.124,.301),
                    (4.241,.312,.052,.314)):
        f.col('Painted column',x,y,G+z,r,h,'plasterWhite',32,R)
    for z,r in ((.165,.301),(.245,.258),(4.069,.198),(4.173,.239)):
        f.tor('Torus',x,y,G+z,r,.026,'plasterWhite')
    for s in (-1,1):
        u=x+s*.277
        f.rod('Bolster',(u,y-.265,G+4.179),(u,y+.265,G+4.179),.132,'plasterWhite',24)
        for j in (-1,1):
            path=[]
            for i in range(37):
                a=tau*i/18;r=.125-.00288*i
                path.append((u+s*r*cos(a),y+j*.269,G+4.179+r*sin(a)))
            f.path('Volute',path,.012,'nWash')
    for i in range(23):
        a=tau*i/23
        f.ball('Egg and dart',x+.242*cos(a),y+.242*sin(a),G+4.125,(.022,.022,.044),'nWash',7,5)
    f.b('Abacus',x,y,G+4.344,.838,.668,.112,'plasterWhite',.004)

def stair_rail(f,x,y,z,Y,Z):
    # Cast iron rectangular lattice and a continuous moulded timber handrail.
    for t,h,d,m in ((.135,.044,.023,rails),(.891,.026,.027,rails),(.976,.066,.039,'nEbon'),(1.018,.052,.031,'nRail')):
        q=f.at(x,y,pi/2)
        q.tilt('Balustrade',(0,z+t),(Y-y,Z+t),0,2*d,h,m,.005)
    for j in range(29):
        u=j/28;v=y+(Y-y)*u;b=z+(Z-z)*u
        if j%14==0:
            f.b('Newel',x,v,b+.461,.091,.091,1.108,rails,.008)
            f.ball('Turning',x,v,b+.994,.067,'nRail')
            for k in (.174,.824):
                f.b('Gilt boss',x,v,b+k,.105,.109,.109,'brass',.005)
                f.ins('KLB • patera',x,v-.056,b+k,0,.201)
        else:
            f.b('Spindle',x,v,b+.537,.021,.021,.828,rails)
    for i in (1,6,10,15,20,24):
        y0=y+(Y-y)*i/28;z0=z+(Z-z)*i/28
        y1=y+(Y-y)*(i+3)/28;z1=z+(Z-z)*(i+3)/28
        for t,T in ((.163,.857),(.857,.163)):
            f.rod('Diamond',(x,y0,z0+t),(x,y1,z1+T),.011,rails,5)
        f.rod('Rosette',(x-.024,(y0+y1)/2,(z0+z1)/2+.515),(x+.025,(y0+y1)/2,(z0+z1)/2+.515),.037,'brass',12)
        for t in (.248,.779):
            f.path('Gold ring',[(x,(y0+y1)/2+.051*cos(k*pi/6),(z0+z1)/2+t+.059*sin(k*pi/6))for k in range(13)],.008,'brass',5)

Y0=10.526;Y1=14.678
MID=G+D/2
def flight(f,x,w,z,y,Y):
    dy=(Y-y)/14;dz=D/28
    for i in range(14):
        v=y+(i+.5)*dy;top=z+(i+1)*dz
        f.b('Basalt tread',x,v,top-.134,w,abs(dy)+.007,.268,'nSlate',.004)
        f.b('Pale safety nosing',x,v-dy*.458,top-.018,w+.024,.069,.037,'nWash',.003)
    q=f.at(x,y,pi/2)
    q.tilt('Raking soffit',(0,z-.191),(Y-y,z+D/2-.191),0,w,.236,'plasterWhite',.005)
    for s in (-1,1):
        q.tilt('Timber string',(0,z-.119),(Y-y,z+D/2-.119),s*(w*.5-.01),.096,.352,'nRail',.005)
        stair_rail(f,x+s*(w*.5-.051),y,z+.106,Y,z+D/2+.086)

def stairs():
    f=porch
    g.group(GROUP+'10 Main stair / imperial flights')
    flight(f,0,2.016,G,Y0,Y1)
    for s in (-1,1):
        flight(f,s*2.196,1.823,MID,Y1,Y0)
        ionic(f,s*1.493,10.073)
        f.b('Landing pier',s*1.552,15.309,6.82,.486,.64,9.47,'plasterWhite',.006)
        for z,h,w,d in ((4.691,.197,.614,.743),(4.894,.086,.549,.695),(10.734,.124,.583,.725),
                        (10.922,.234,.641,.799),(11.103,.099,.706,.867)):
            f.b('Pier base and capital',s*1.552,15.309,z,w,d,h,'plasterWhite',.003)
        f.b('Side return',s*3.306,12.576,6.691,.433,4.654,9.545,'wallIvory')
        f.b('Return at side',s*3.135,16.903,6.653,.845,3.873,9.511,'wallIvory')
        f.b('Base at landing',s*3.082,16.924,4.646,.909,3.806,.227,'nEbon')
        f.b('Architrave',s*1.496,10.107,6.602,.862,.624,.365,'plasterWhite',.006)
        for a in (1.04,1.336):
            for t,m in ((.135,'nIron'),(.986,'nRail')):f.rod('Return',(s*a,Y1,MID+t+.096),(s*1.481,15.045,MID+t+.082),.031,m)
    f.slab('Landing',-3.317,3.317,Y1,19.008,MID-.246,MID,'nSlate')
    f.slab('Landing • ivory soffit',-3.317,3.317,Y1,19.008,MID-.327,MID-.242,'wallIvory')
    # Illuminated lower and upper sash windows.
    for x,w in ((0,2.619),(-2.176,1.234),(2.176,1.234)):
        screen(f,x,18.733,7.871,w,5.741,4 if x==0 else 2,6,'sash','clearPane',.055)
        f.b('Diffusing glass',x,18.877,7.892,w-.039,.013,5.734,'nOpal')
        f.b('Stone stool',x,18.622,4.962,w+.136,.343,.072,'nWash',.004)
    for s in (-1,1):
        f.b('Fenestration return',s*1.426,18.871,8.267,.282,.433,6.892,'plasterWhite')
        f.b('Fenestration return',s*3.171,18.871,8.267,.784,.433,6.892,'plasterWhite')
    f.b('Back landing',0,18.863,4.708,6.796,.472,.518,'nPanel')
    f.b('Overhead',0,18.873,11.196,6.885,.48,1.086,'wallIvory')
    f.b('Upper mat',0,18.888,15.78,7.103,.579,8.247,'stock')
    secondary(f.at(0,19.179,pi),6.846,2,True)
    f.b('Landing panel',0,17.732,5.093,2.567,.127,1.137,'nIron')
    for s in (-1,1):
        x=s*.612
        f.b('Sink panel',x,17.658,5.115,1.172,.053,.944,'nPanel')
        frame(f,x,17.627,5.123,1.112,.029,.864,.039,'nWash')
    f.b('Rail',0,17.669,5.683,2.639,.209,.118,'nEbon',.004)
    # Lower sash and radiator behind the side returns.
    tile(f,'Limestone',-3.177,3.177,14.477,18.879,G,.597,.624,'nFlor')
    f.b('Apron',0,18.761,1.194,7.081,.319,2.523,'nStone')
    for i in (-1,0,1):
        screen(f,i*2.091,18.708,3.391,2.13,1.987,3,3,'sash','clearPane',.046)
        f.b('Diffuser',i*2.091,18.844,3.391,2.113,.018,1.992,'nOpal')
    for j in range(13):f.b('Radiator fin',2.972,10.849+j*.077,2.512,.221,.043,.881,'nIron',.009)
    for z in (2.193,2.84):f.rod('Radiator header',(2.982,10.81,z),(2.982,11.791,z),.046,'nIron')
    # Top landing with open connection to both side flights.
    tile(f,'Landing stone',-3.343,3.393,4.031,Y0,UP,.646,.636,'nFlor')
    f.slab('Upper slab',-3.603,3.618,3.869,Y0,6.62,UP-.072,'wallIvory')
    for i in range(13):f.b('Landing spindle',(i-6)*.198,Y0-.031,UP+.487,.03,.028,1.008,'nIron')
    f.b('Upper handrail',0,Y0-.041,UP+1.024,2.411,.078,.071,'nRail',.007)
    for i in range(2):
        side=(-1,1)[i];p=f.at(3.231*side,7.273,-pi/2*side)
        p.b('Gilded surround',0,0,8.948,2.851,.182,3.681,'plasterWhite')
        doorway(p.at(0,-.107),UP,1.71,2.644,'oakDark',True,False,'oakMid')
        p.b('Obscure pane',0,-.082,UP+1.372,1.711,.023,2.668,'glass')
    f.b('Landing backing',0,4.042,9.329,6.873,.216,4.58,'wallIvory')
    f.b('Landing designation',0,4.213,UP+1.881,3.142,.079,1.31,'nPetrol')
    a=f.at(0,4.268,pi)
    a.txt('EARTH SCIENCES',0,-.012,UP+2.143,.249)
    a.txt('Kathleen Lonsdale Building',0,-.012,UP+1.778,.123)
    a.txt('01    /    Gower Place',0,-.012,UP+1.517,.105,'nSand')
    f.light('Landing • daylight',0,17.394,8.153,361,3.874,3.586,(0,10.195,3.592),(.794,.887,1))
    f.light('Stair well',0,12.889,10.717,286,3.108,3.025)
    f.light('Upper entrance',0,7.18,10.791,138,2.621,3.02)

def vestibule():
    f=porch
    g.group(GROUP+'11 Vestibule / restored plasterwork')
    tile(f,'Honed stone',-3.531,3.518,3.765,14.478,G,.584,.598,'nFlor')
    f.slab('Gallery slab',-3.714,3.789,4.01,18.682,G-.241,G-.069,'stock')
    f.b('Entrance mat',0,4.542,G+.011,1.768,1.053,.015,'nSlate')
    # Double depth coffers, egg and dart over the old stair.
    for y,z,h,m in ((4.091,6.38,.474,'plasterWhite'),(7.655,6.567,.253,'plasterWhite'),
                    (10.071,6.54,.243,'plasterWhite'),(15.302,11.443,.511,'plasterWhite')):
        f.b('Coffer',0,y,z,6.972,.478,h,m,.008)
        f.b('Coffer lip',0,y,z+h*.413,7.061,.562,.054,'nWash',.004)
        f.b('Fascia',0,y,z+h*.591,7.091,.677,.062,'plasterWhite',.004)
    for s in (-1,1):
        for z,x,h,t in ((6.355,3.282,.252,.331),(6.499,3.186,.092,.483),(6.566,3.156,.098,.596),
                        (6.348,1.501,.146,.492),(6.446,1.504,.072,.526),(6.534,1.503,.074,.619)):
            f.b('Cornice',s*x,7.117,z,t,5.977,h,'plasterWhite',.005)
        # Sidewall. A real opening sits on the west side of the lobby.
        w=f.at(3.382*s,0,pi/2*s)
        ranges=[(3.923,18.698)]if s<0 else [(3.923,6.42),(8.429,18.698)]
        for y,Y in ranges:
            f.slab('Internal lining',3.343*s-.087,3.343*s+.087,y,Y,G,6.801,'wallIvory')
            for z,h,d,m in ((.113,.226,.227,'nRail'),(.27,.062,.231,'nWash'),(.991,.066,.271,'plasterWhite'),
                           (1.058,.031,.289,'nWash'),(4.014,.067,.251,'plasterWhite')):
                f.b('Dado band',3.306*s,(y+Y)/2,G+z,d,Y-y,h,m,.007)
        f.slab('Stair wall',3.342*s-.126,3.342*s+.126,3.993,19.246,6.721,11.755,'wallIvory')
        for y,w in ((5.239,1.947),(8.982,.743)):
            a=f.at(3.218*s,y,-pi/2*s)
            frame(a,0,0,G+2.504,w,.079,2.574,.054,'plasterWhite',.006)
            frame(a,0,-.032,G+2.504,w-.126,.032,2.443,.029,'nWash',.003)
        for i in range(57):f.b('Dentil',3.052*s,4.061+.105*i,6.468,.067,.053,.073,'nWash')
    f.b('Passage lintel',3.337,7.43,5.765,.252,2.101,1.975,'wallIvory')
    doorway(f.at(3.243,7.425,-pi/2),G,1.926,2.718,'oakMid',True,True,'oakMid')
    f.b('Return over entrance',0,3.946,6.164,6.794,.081,.743,'wallIvory')
    for s in (-1,1):f.b('Entrance return',2.147*s,3.936,3.98,2.251,.079,3.919,'wallIvory')
    f.b('Plaster soffit',0,11.656,11.615,6.723,15.348,.229,'plasterWhite')
    # Memorial tablet from the stair photograph.
    a=f.at(-3.195,7.031,pi/2)
    a.b('Ramsay plaque',0,0,3.946,.985,.071,.673,'nRock',.012)
    a.b('Tablet',0,-.06,3.946,.841,.072,.533,'nBone',.023)
    for i,(t,size) in enumerate((('THE',.029),('WILLIAM RAMSAY',.064),('INORGANIC AND PHYSICAL',.037),('CHEMISTRY LABORATORY',.037),('SIR WILLIAM RAMSAY',.032))):
        a.txt(t,0,-.098,4.129-i*.089,size,'nIron')
    # Minimal white reception plinth, inside and to the left of the entrance.
    a=f.at(-2.53,5.21,pi/2)
    a.b('Reception desk',0,0,G+.594,1.778,.656,1.181,'plasterWhite',.014)
    a.b('Desk shadow line',0,-.018,G+.064,1.726,.667,.126,'nIron')
    a.b('Reception top',0,-.037,G+1.193,1.836,.714,.052,'nWash',.007)
    a.b('Monitor stand',0,0,G+1.318,.071,.07,.231,'nIron')
    a.b('Display',0,0,G+1.521,.487,.039,.298,'nIron',.009)
    a.b('Desktop plate',.58,-.209,G+1.284,.45,.039,.136,'nPetrol',.004)
    a.txt('Reception',.58,-.231,G+1.283,.061)
    lamp(f,0,5.954,6.591,.741,1.039)
    f.light('Foyer • ceiling',0,6.085,5.611,124,3.623,2.173)
    f.light('Cast • fill',.141,9.267,5.986,84,3.34,1.086,(0,9.721,2.839),(.885,.927,1))
    f.light('Vitreous daylight',0,4.218,4.518,65,1.82,1.841,(0,8.124,3.074),(.768,.861,1))
    f.light('Portal return',0,1.691,7.441,41,2.018,2.891,(0,3.366,3.161),(.836,.897,1))
    dino(f.at(-2.453,8.482));cabinet(f.at(-.837,6.763))

def tub():
    for j,m in enumerate(('fabricTeal','nGrass','nPlum')):
        with g.prototype('KLB • lounge tub ' + str(j)):
            F.col('Upholstered seat',0,0,.446,.246,.096,m,22,.264)
            F.tor('Piping',0,0,.486,.245,.011,m,22)
            for s in (-1,1):
                F.path('Sled',[(.143*s,.146,.412),(.231*s,.196,.018),(.231*s,-.214,.018),(.157*s,-.156,.411)],.01,'nIron')
            # Closed wraparound back, bulged in section, sloping down to the armrests.
            V=[];P=[];rows=6
            for i in range(21):
                a=pi*(i/20*1.26-.13)
                for r,t in ((.206,0),(.279,.65),(.309,.956),(.278,1),(.241,.636),(.186,.023)):
                    V.append((r*cos(a),r*sin(a),.456+t*(.232+.155*sin(a))))
            for i in range(20):
                for q in range(rows):
                    a=i*rows+q;b=i*rows+(q+1)%rows;P.append((a,a+rows,b+rows,b))
            P += [tuple(range(6)),tuple(range(125,119,-1))]
            g.mesh('Moulded backrest',V,P,m,True)

def lounge():
    # The furniture is informed by the architect's photographs. The plan within the west wing
    # remains a study. It does not encode measured room boundaries or room numbers.
    tub()
    f=porch
    g.group(GROUP+'13 Learning spaces / west wing study')
    x0=3.384;x1=22.986
    f.slab('Base',x0,x1,3.348,18.569,G-.104,G-.05,'nGrout')
    f.slab('Base',x0,8.777,5.145,18.504,G-.107,G,'nFlor')
    f.slab('Base',8.745,x1,3.349,18.504,G-.107,G-.028,'nGrout')
    for i in range(44):
        for j in range(8):
            f.b('Oak strip',8.736+(i+.5)*.3234,3.383+(j+.5)*.806,G-.021,.322,.804,.044,'oakLight'if (i+5*j)%4 else'nDesk')
    f.slab('Soffit',x0,x1,3.281,18.41,6.556,6.887,'plasterWhite')
    f.slab('End lining',22.891,23.263,3.321,18.385,G,6.612,'plasterWhite')
    f.slab('Splayed wall',3.41,8.77,5.193,5.437,G,6.674,'wallIvory')
    f.slab('Splayed return',8.676,8.879,3.302,5.31,G,6.648,'wallIvory')
    f.slab('Cross wall',3.312,8.649,9.823,10.042,G,6.617,'plasterWhite')
    f.slab('Cross wall',10.68,23.17,9.823,10.042,G,6.693,'plasterWhite')
    f.slab('Entrance head',8.61,10.834,9.823,10.042,G+2.699,6.657,'plasterWhite')
    doorway(f.at(9.661,9.885),G,1.863,2.612,'sash',False,True,'oakMid')
    for j in range(16):
        f.b('Acoustic fin',12.027+j*.449,6.33,6.114,.052,4.278,.529,'nWash',.003)
        for y in (4.604,8.142):f.col('Suspension',12.027+j*.449,y,6.446,.008,.209,'steel',6)
    for j in range(4):
        u=10.472+j*3.591
        f.b('Window counter',u,3.706,G+.754,3.354,.625,.056,'sash',.006)
        for s in (-1,1):
            f.b('Counter return',u+1.57*s,3.728,G+.371,.056,.552,.74,'sash')
            f.ins('KLB • lounge tub '+str((j+1)%3),u+s*.728,4.403,G,0,.881)
        if j!=2:
            f.b('Computer',u,3.688,G+1.083,.643,.051,.398,'nIron',.009)
            f.b('Stand',u,3.66,G+.864,.078,.081,.239,'steel')
        f.light('Gower Place • study',u,3.575,4.93,115,1.437,1.923,(u,7.407,2.919),(.76,.862,1))
    for i,(x,y) in enumerate(((12.481,7.256),(15.476,7.147),(18.665,7.224))):
        f.col('Study top',x,y,G+.762,.818,.053,'plasterWhite',32)
        f.col('Table stem',x,y,G+.384,.079,.727,'steel',12)
        f.col('Pedestal',x,y,G+.021,.391,.042,'steel')
        for j in range(5):
            a=j*tau/5+i*.226
            f.ins('KLB • lounge tub '+str((i+j)%3),x+1.032*cos(a),y+1.032*sin(a),G,a-pi/2)
        f.b('Notebook',x+.207,y+.206,G+.799,.212,.306,.018,'nChalk',.002,.174)
        f.b('Laptop',x-.214,y-.291,G+.799,.337,.231,.018,'nIron',.003)
        f.b('Laptop lid',x-.214,y-.177,G+.913,.337,.016,.224,'nIron',.003)
        f.b('Screen',x-.214,y-.192,G+.913,.306,.012,.207,'screenBlue')
        f.col('Cable',x,y,5.829,.008,1.547,'steel',6)
        f.col('Pendant',x,y,5.071,.311,.172,'plasterWhite',20)
        f.col('Diffuser',x,y,4.982,.296,.021,'opalGlow',20)
        f.light('Table',x,y,4.916,62,1.443,1.557)
    # Recessed mail slots and pen ledge along the wall of the common room.
    a=f.at(15.676,9.689)
    a.b('Notice board',0,-.084,G+1.928,4.124,.092,1.579,'nWash',.026)
    a.b('Porcelain writing surface',0,-.143,G+1.931,4.041,.046,1.491,'plasterWhite')
    a.b('Marker trough',0,-.182,G+1.165,4.148,.116,.046,'steel')
    for i in range(11):
        t=i*.61
        a.rod('Lineation',(-1.72+t*.293,-.169,G+1.951+.305*sin(t)),(-1.72+(t+.61)*.293,-.169,G+1.951+.305*sin(t+.61)),.0061,'nIndigo',5)
    a.txt('EARTH  SCIENCES',.899,-.171,G+2.356,.112,'nPetrol')
    for i in range(6):a.b('Marker',1.155-i*.126,-.21,G+1.211,.099,.019,.017,'nIron' if i%2 else 'nOxide')
    c=f.at(12.037,9.628)
    c.b('Pigeonholes',0,0,G+1.298,2.481,.282,.793,'oakLight')
    for j in range(9):
        for i in range(4):
            c.b('Slot',.264*(j-4),-.145,G+1.017+.191*i,.243,.02,.153,'nSoot')
            if (i+j)%3==1:c.b('Envelope',.264*(j-4),-.164,G+.982+.191*i,.211,.047,.041,'nBone')
    c.b('Shelf',0,0,G+.837,2.624,.537,.09,'sash')
    # Specimen bays and geology captions, reference to KLB public collections.
    a=f.at(20.874,9.318)
    a.b('Display backing',0,.369,G+1.232,3.401,.164,2.441,'oakLight')
    for i in range(5):a.b('Bay',i*.837-1.674,0,G+1.232,.039,.697,2.427,'oakLight')
    for j in range(4):
        z=G+.623+j*.561
        a.b('Shelf',0,0,z-.022,3.413,.708,.042,'nBone')
        geological(a.at(0,.02,pi/2),z,6,621+j,('nSpecimen','nGarnet','nRock','nMine','nSalt','nCopper'))
        a.b('Strip',0,.046,z+.477,3.22,.022,.018,'opalWarm')
    a.b('Panel',0,-.352,G+1.46,3.312,.012,1.687,'clearPane')
    a.b('Collection sign',0,-.363,G+.342,3.343,.041,.539,'nPetrol')
    a.txt('EARTH SCIENCES    /    Mineral collection',0,-.387,G+.361,.112)
    a.light('Samples',0,-.594,4.532,116,2.17,.64,(0,0,G+1.124))
    for j in range(2):
        x=4.621+2.146*j
        f.light('Study passage',x,7.438,6.219,131,1.746,1.422)
        f.col('Lighting',x,7.44,6.519,.141,.04,'opalWarm')
    f.b('Study notice',5.981,9.736,3.936,3.993,.081,1.731,'nPetrol',.005)
    f.txt('UCL   /   EARTH SCIENCES',5.981,9.68,4.389,.202)
    f.txt('Study  commons',5.981,9.68,3.921,.358)
    f.txt('K A T H L E E N   L O N S D A L E',5.981,9.68,3.479,.109,'nBone')
    seminar()

def seminar():
    f=porch
    g.group(GROUP+'14 Learning spaces / practical teaching room')
    tile(f,'Teaching room',8.742,22.994,10.034,18.231,G,.874,.853,'nLino')
    f.slab('Partition',8.523,8.741,10.013,18.821,G,6.627,'plasterWhite')
    f.slab('Rear lining',8.582,23.083,18.166,18.478,G,6.662,'plasterWhite')
    for i in range(38):
        f.b('Acoustic timber',8.966+i*.361,18.074,4.297,.345,.103,4.471,'oakLight' if i%3 else 'nDesk')
    a=f.at(22.683,14.031,-pi/2)
    a.b('Teaching wall',0,0,4.233,7.861,.201,4.471,'nIndigo')
    frame(a,0,-.177,4.203,4.494,.101,2.478,.084,'nIron')
    a.b('Projector screen',0,-.18,4.212,4.331,.071,2.309,'nOpal')
    a.b('Projected diagram',0,-.223,4.213,4.128,.012,2.119,'nPetrol')
    a.txt('Earth materials',-.771,-.235,4.619,.271)
    a.txt('Symmetry  /  texture',-.822,-.235,4.223,.176)
    for i in range(3):
        r=.412+i*.121
        a.path('Unit cell',[(.979+r*cos(t),-.239,4.199+r*sin(t))for t in [j*pi/3+i*.314 for j in range(7)]],.012,'nOpal')
        for j in range(6):a.ball('Atom',.979+r*cos(j*pi/3+i*.314),-.249,4.199+r*sin(j*pi/3+i*.314),.047,'nOrange',8,5)
    for i in range(4):
        x=12.112+i*2.105
        f.b('Teaching bench',x,14.082,G+.759,.92,5.196,.097,'nDesk',.008)
        f.b('Modesty panel',x+.301,14.081,G+.462,.084,5.121,.536,'nGrout')
        for s in (-1,1):f.b('End',x,14.082+s*2.527,G+.377,.813,.052,.751,'nGrout')
        for j in range(6):
            y=14.083+(j-2.5)*.864
            f.ins('KLB • lounge tub '+str((j+i)%2),x-.644,y,G,pi/2,.87)
            f.b('Tray',x,y,G+.832,.32,.426,.043,'nChalk',.008)
            if j%3==0:
                f.ball('Sample',x,y,G+.92,(.09,.092,.065),'nGarnet'if i%2 else'nMine',8,6)
        f.b('Joist',x,14.131,6.393,.217,8.194,.394,'nWash')
        for y in (12.117,16.167):
            f.b('Fitting',x+.274,y,6.137,.173,2.787,.124,'nIron')
            f.b('Tube',x+.274,y,6.074,.137,2.701,.031,'opalGlow')
        f.light('Teaching bench',x,14.083,5.832,232,1.593,5.838)
    f.b('Projector mount',16.779,14.19,6.102,.059,.061,.837,'nIron')
    f.b('Projector',16.779,14.19,5.639,.442,.573,.218,'nWash',.016)
    f.rod('Lens',(16.96,14.06,5.623),(17.031,14.06,5.623),.079,'nIron',14)

def inside():
    stairs();vestibule();lounge()
    f=porch
    f.cam(134,'Earth sciences • reception',(1.485,4.63,G+1.711),(-.534,9.738,G+1.901),18.8)
    f.cam(135,'Deinonychus • Ramsay memorial',(.883,7.761,G+1.665),(-1.651,9.451,G+1.675),15.91)
    f.cam(136,'KLB • stair and gilt ironwork',(-2.144,9.157,UP+1.56),(.436,15.218,5.682),18)
    f.cam(137,'KLB • study commons',(9.523,8.962,G+1.555),(16.081,6.223,G+1.683),21)
    f.cam(138,'KLB • practical classroom',(9.451,11.273,G+1.623),(17.73,14.784,G+1.796),19)
    f.cam(236,'KLB • collections and Gower Place',(.684,10.742,G+1.966),(-.981,6.733,G+1.741),16.16)
    # The front gate stands open. Follow the east return to the porch and walk up the middle flight.
    f.walk('KLB • Gower Place to the returning stair',[(13.232,-.646,.032),(9.483,-.669,.041),(8.715,-.368,.03),
        (8.779,.653,.122),(8.779,1.219,.21),(5.943,1.219,G),(3.326,1.194,G),(.147,1.425,G),
        (0,3.296,G+.069),(0,4.389,G),(.222,6.674,G),(.034,8.974,G),(0,Y0-.119,G),
        (0,Y1-.129,MID),(0,15.771,MID),(1.262,16.145,MID),(2.14,15.851,MID),(2.218,Y1+.114,MID),
        (2.218,Y0+.106,UP),(2.217,9.261,UP),(.086,7.253,UP)])
    f.walk('KLB • Earth Sciences teaching spaces',[(0,4.918,G),(.299,6.812,G),(1.306,7.375,G),(3.495,7.375,G),
        (5.421,7.375,G),(8.123,7.375,G),(9.638,8.193,G),(9.663,10.507,G),(10.332,11.064,G),
        (13.201,10.865,G),(16.253,10.828,G),(19.909,10.992,G),(20.269,13.934,G)])
    f.walk('KLB • study commons to mineral cases',[(5.442,7.408,G),(8.682,7.398,G),(9.783,6.298,G),
        (11.308,5.415,G),(14.511,5.469,G),(17.868,5.457,G),(20.308,5.489,G),(20.983,7.451,G)])
