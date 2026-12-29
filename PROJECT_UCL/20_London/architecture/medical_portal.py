"""The South Quadrangle to Malet Place passage under Simpson's physiology institute."""
from medical_lib import *
AR=1.898
C=ZONE+'01 South Quadrangle / '
def passage():
    group(C+'Inclined way')
    f=Q
    for a,b,h,H in ((85.089,91.229,.024,-.523),(91.229,108.877,-.523,-.523),(108.877,114.471,-.523,.025)):
        slope(a,b,-8.551,-4.629,h,H,'concreteFine')
        for i in range(ceil(b-a)):
            x=a+(i+.45)*(b-a)/ceil(b-a)
            box('Inset paving joint',(x,-6.59,h+(H-h)*(x-a)/(b-a)+.002),(.007,3.88,.006),'stoneDamp')
        for s in (-1,1):
            y=-6.59+s*1.798
            slope(a,b,y-.065,y+.065,h+.009,H+.009,'lead')
            slope(a,b,y-.041,y+.041,h+.01,H+.01,'ironInk')
    for s in (-1,1):
        u=s*(AR+.118)
        for i in range(16):
            f.b(u,3.799+(i+.5)*.369,.072,.245,.367,1.218,'stockLemon','Ramp cheek')
        f.b(u,6.765,.707,.324,5.935,.131,'stoneChalk','Weathered saddleback',.013)
        f.b(u,9.732,.327,.385,.366,.744,'stoneClay','End pier')
        f.b(u,9.732,.711,.432,.414,.136,'stoneChalk','End coping',.014)
        balustrade(f.p(u,3.806,0)[:2],f.p(u,9.709,0)[:2],.751,.751,1.038)
        for i in range(4):
            a=3.791+1.978*i
            cyl('Capped post',f.p(u,a,1.316),.032,1.336,'ironInk',8)
            sphere('Pine finial',f.p(u,a,2.013),(.058,.058,.123),'ironInk',8,6)
        f.b(u,-15.981,.18,.282,5.14,1.52,'stockLemon','Rear ramp cheek')
        f.b(u,-15.981,.959,.329,5.14,.097,'stoneWindow','Coping')
    group(C+'Barrel vault')
    # Smooth intrados and striped brick ribs. The opening is never closed by a box.
    n=31
    def arc(u):return (AR*cos(u),.828+1.686*sin(u))
    for j in range(n):
        a,b=arc(pi*j/n),arc(pi*(j+1)/n)
        f.poly([a,b,(b[0],3.529),(a[0],3.529)],-13.83,3.783,'msLinen','Vault')
    for i in range(6):
        t=3.636-3.442*i
        arch(f,0,t,.834,AR-.077,1.606,.093,.277,'stoneWindow',21)
    for s in (-1,1):
        f.b(s*(AR+.124),-4.988,1.417,.275,17.704,4.088,'stockLemon','Undercroft')
        f.b(s*(AR-.006),-4.988,.179,.04,17.704,1.376,'wallIvory','Glazed bricks')
        f.b(s*(AR-.031),-4.988,-.438,.069,17.704,.173,'stockBlue','Skirting')
        for t in (.18,-3.26,-6.68,-10.12):f.b(s*(AR-.037),t,.166,.085,.278,1.415,'stoneWindow','Vault pier')
        p=f.offset(s*(AR-.093),-4.57,-s*pi/2)
        p.b(0,0,.458,1.072,.065,1.961,'engSlate','Painted door')
        relief(p,0,.068,.495,1.171,2.092,'stoneChalk')
        for i in range(8):p.b((i-3.5)*.126,.041,.466,.008,.011,1.941,'ironInk','Plank')
        for i in range(5):f.rod((s*(1.712-.069*i),-13.58,1.46+.109*i),(s*(1.712-.069*i),3.629,1.46+.109*i),.031 if i>0 else .052,'ironInk',7)
    for i in range(5):
        t=2.42-i*3.393
        f.b(0,t,2.424,.257,1.367,.123,'ironInk','Batten')
        f.b(0,t,2.345,.218,1.288,.079,'opalGlow','Diffuser',.005)
        area('Malet passage • bulkhead',f.p(0,t,2.274),54,.284,1.27,color=(1,.86,.681))
    f.b(0,2.974,1.958,1.43,.085,.423,'ironInk','Tunnel sign')
    for x in (-.598,.598):f.rod((x,2.97,2.14),(x,2.974,2.449),.012,'ironInk')
    tone(f,'Malet Place',0,3.024,1.996,.142,'inkwhite')
    tone(f,'Science Library    /    Petrie Museum',0,3.024,1.848,.058,'inkwhite')
    for s in (-1,1):
        p=f.offset(0,3.941)
        p.l(s*2.276,-.151,-.671,.892,.748,.582,'stoneChalk','Arch base')
        p.b(s*2.341,.146,.876,.964,.182,.147,'stoneChalk','Impost')
        p.b(s*2.279,.052,.312,.214,.044,.348,'msMarine','Posted notice')
        p.b(s*2.279,.078,.309,.141,.008,.045,'inkwhite','Posted notice')
        p.l(s*2.567,-.174,.919,2.488,.731,.515,'stoneChalk')
        walllight(p,s*2.181,.192,1.184)
        p.b(s*2.277,.164,-.359,.914,.241,.349,'stoneClay','Plinth')
    arch(f,0,4.091,.823,AR,1.686,.486,.489,'stoneChalk',19,True)
    arch(f,0,4.121,.817,AR,1.695,.057,.079,'stoneWindow',25)
    f.poly([(-.105,2.527),(-.172,3.128),(.172,3.128),(.105,2.527)],3.877,4.181,'stoneWindow','Keystone')
    # Stone spandrels rising above the crown. 
    path=[(2.433*cos(pi*i/26),.814+2.161*sin(pi*i/26))for i in range(27)]
    f.poly(path+[(-2.437,3.624),(2.437,3.624)],3.59,4.023,'stoneChalk','Spandrel')
    for z in (1.337,1.806,2.275,2.744,3.213):
        e=sqrt(max(0,1-((z-.82)/2.161)**2))*2.433
        for s in (-1,1):f.b(s*(2.428+e)/2,4.026,z,2.428-e,.014,.012,'stoneClay','Stone bed')
    p=f.offset(0,-13.802,pi)
    arch(p,0,.245,.826,AR,1.686,.352,.354,'stockFins',27,True)
    p.b(0,.117,3.267,4.543,.163,.801,'stockArlesey','Head')
    for s in (-1,1):
        p.b(s*2.102,.013,1.374,.441,.314,3.798,'stockArlesey','Rear spring')
        p.b(s*1.982,.147,.815,.612,.093,.131,'stoneWindow','Impost')
    p.poly([(2.21*cos(pi*i/26),.83+1.961*sin(pi*i/26))for i in range(27)]+[(-2.211,3.423),(2.211,3.423)],-.269,.035,'stockArlesey','Rear spandrel')
    plaque(p,0,.34,2.923,1.573,.413,'South Quad',.141,'msCard','inkwhite','Main Quad  •  Gower Street')
    q=p.offset(0,.064)
    lamp(q,0,.165,3.612)
    # The trough is lower than the datum and the ramp pitches are sampled in the route.
    return [(85,-6.59,1.651),(91.231,-6.59,1.112),(99.333,-6.59,1.112),(108.874,-6.59,1.112),(114.534,-6.59,1.658)]
def newel(f,u,t,z,orb=True):
    cyl('Turned newel',f.p(u,t,z+.699),.065,1.416,'ironInk',11)
    for r,o,h in ((.122,.057,.114),(.115,.205,.101),(.097,.31,.051),(.104,1.166,.061),(.117,1.262,.123),(.101,1.408,.09)):
        cyl('Turned collar',f.p(u,t,z+o),r,h,'ironInk',11)
    if orb:
        cyl('Globe support',f.p(u,t,z+1.459),.118,.107,'ironInk',11,.154)
        sphere('Opaline globe',f.p(u,t,z+1.692),(.207,.207,.212),'opalWarm',16,10)
    else:sphere('Pine finial',f.p(u,t,z+1.531),(.065,.065,.111),'ironInk',9,6)
def steps():
    """Double dogleg. Sixteen outer steps, six inward steps and a broad bridge above the arch."""
    group(C+'Double stair and ironwork')
    f=Q
    h=(HALL-.026)/22
    A=.026+h*16
    # The central platform connects the two side flights to the hall.
    f.b(0,1.715,3.539,4.506,4.705,.332,'stoneWindow','Landing')
    for i in range(6):f.b(0,3.75-i*.73,HALL-.047,4.46,.725,.094,'step','Landing flags')
    f.b(0,3.973,HALL-.138,4.871,.298,.242,'stoneChalk','String')
    for s in (-1,1):
        u=4.667*s
        f.b(u,2.981,A/2-.036,2.291,2.196,A+.071,'stockArlesey','Half landing')
        f.b(u,2.981,A-.024,2.312,2.243,.055,'step','Flags')
        # Upper string is carried by the masonry either side of the public way.
        for i in range(6):
            z=A+(6-i)*h;v=(2.229+(i+.5)*.284)*s
            f.b(v,2.975,z/2+.451,.295,2.109,z-.902,'stoneChalk','Upper string')
            f.b(v,2.975,z-.029,.314,2.149,.058,'step','Upper tread',.005)
        for i in range(16):
            z=.026+(16-i)*h;t=4.087+(i+.5)*.291
            f.b(u,t,z/2-.013,1.872,.295,z+.026,'stoneWindow','Stair')
            f.b(u,t,z-.03,1.901,.327,.064,'step','Worn tread',.005)
            f.b(u,t+.136,z+.002,1.865,.025,.005,'stoneChalk','Wear strip')
        f.b(s*4.241,1.036,1.361,3.1,1.771,2.793,'stockArlesey','Substructure')
        for du in (-1.,1.):
            x=u+du*.983
            for i in range(19):
                t=4.132+.257*i;d=min(15.952,(t-4.087)/.291)
                z=.026+(16.-d)*h+.212+.119*max(0,(i-14)/4)**2
                f.b(x,t,z/2-.033,.224,.268,z+.069,'stockLemon','Stair cheek')
                f.b(x,t,z,.353,.283,.112,'stoneChalk','Weathering roll')
            balustrade(f.p(x,4.072,0)[:2],f.p(x,8.735,0)[:2],A+.209,.296,1.013)
            newel(f,x,4.027,A+.14,False)
            newel(f,x,8.804,.367,False)
        for t in (1.996,4.039):
            balustrade(f.p(s*2.108,t,0)[:2],f.p(s*3.998,t,0)[:2],HALL,A,1.047)
            newel(f,s*2.154,t,HALL-.051,False)
        # Coped breast above the course of the down ramp, and a lit newel.
        f.b(s*2.792,3.642,1.558,.692,.906,2.829,'stoneChalk','Globe plinth')
        f.b(s*2.792,3.642,2.991,.784,.983,.129,'stoneWindow','Cap')
        newel(f,s*2.792,3.989,2.979)
        f.b(s*2.387,3.933,2.793,.27,.275,1.179,'stoneWindow','Spandrel return')
        # Rear walls to the entry landing.
        f.b(s*2.711,.987,1.794,1.125,1.835,3.709,'stockArlesey','Return')
        balustrade(f.p(s*2.006,.297,0)[:2],f.p(s*2.006,2.065,0)[:2],HALL,HALL)
    balustrade(f.p(-2.139,4.051,0)[:2],f.p(2.139,4.051,0)[:2],HALL,HALL,1.051)
    # Double diagonal rail picks and rosettes in the centre panel.
    for s in (-1,1):
        for j in range(8):
            f.rod((s*.474,4.055,HALL+.122),(s*(.474+(j+1)*.201),4.055,HALL+1.028),.011,'ironInk',5)
        ring(f,s*.474,4.084,HALL+.593,.171,.014,'brass',12)
    return [fxy(f,-4.657,10.171),fxy(f,-4.657,8.762,.049),fxy(f,-4.657,4.091,A),fxy(f,-4.649,3.379,A),fxy(f,-4.417,3.061,A),fxy(f,-3.988,2.991,A),fxy(f,-2.209,2.991,HALL),fxy(f,-.719,2.991,HALL),fxy(f,-.206,2.752,HALL),fxy(f,-.011,2.147,HALL),fxy(f,.008,.115,HALL),fxy(f,.01,-3.643,HALL)]
def frontispiece():
    group(C+'1909 Institute of Physiology')
    f=Q.offset(0,.449)
    # Recessed oak doors within rustication. A Portland stone keystone terminates the transom.
    panel(f,6.274,3.577,8.09,[(0,2.276,HALL,HALL+3.063)],.75,-.42,'stoneWindow')
    for s in (-1,1):
        for i in range(10):
            f.b(2.259*s,.004,3.891+i*.447,1.737,.214,.441,'stoneChalk','Channelled ashlar',.005)
            if i<7:
                f.b(1.255*s,.021,3.969+i*.442,.238,.236,.435,'stoneWindow','Rusticated jamb',.004)
                f.b(1.132*s,-.158,3.969+i*.442,.062,.394,.431,'stoneChalk','Return')
        f.b(s*2.163,.082,4.179,1.71,.222,.551,'stoneWindow','Base')
        f.b(s*2.357,.121,3.82,1.404,.297,.117,'stoneClay','Plinth')
        walllight(f,s*2.341,.173,6.248)
        plaque(f,s*2.38,.147,5.424,.848,.307,'Medical Sciences',.075,'ironInk','gSpine','Building')
        boss(f,s*2.381,.136,6.828,.246,.071,'metalOld',23)
        ring(f,s*2.381,.143,6.828,.222,.009,'brass',23)
        tone(f,'U C L',s*2.381,.145,6.852,.076,'inkwhite')
        tone(f,'1 9 0 9',s*2.381,.146,6.751,.042,'inkwhite')
    for j in range(-4,5):
        m=.252;a=.341
        f.poly([((j-.49)*m,6.849),((j+.49)*m,6.849),((j+.49)*a,7.864),((j-.49)*a,7.864)],-.088,.119+.009*(j%2),'stoneChalk','Radiating bed')
    f.poly([(-.173,6.796),(.173,6.796),(.211,7.974),(-.211,7.974)],-.022,.17,'stoneWindow','Key')
    grid(f,2.232,.693,HALL+2.689,-.128,7,2,'oakEspresso','clearPane',.077,.022)
    for s in (-1,1):
        f.b(1.083*s,-.211,HALL+1.183,.133,.268,2.404,'oakEspresso','Door jamb',.005)
        p=f.offset(1.014*s,-.144,s*pi/2)
        p.b(-s*.51,0,HALL+1.154,1.013,.069,2.308,'oakEspresso','Door')
        for h in (.515,1.658):
            relief(p,-s*.51,.041,HALL+h,.782,.858,'oakCoffee',.042,.029)
            relief(p,-s*.51,.064,HALL+h,.664,.736,'oakEspresso',.023,.015)
        barrel(p,-s*.851,.048,HALL+1.123,.078,.544)
    f.b(0,-.159,HALL+2.348,2.218,.204,.112,'oakEspresso','Head')
    # Bronze inscription under a semi-circular fan and the timber casements.
    p=f.offset(0,.041);p.b(0,-.348,10.743,6.271,.553,5.246,'stoneChalk','Portal head')
    for s in (-1,1):
        for j in range(7):
            p.b(s*2.576,.093,8.41+j*.439,1.101,.249,.432,'stoneChalk','Channelled quoins',.003)
        p.b(s*2.621,.018,12.099,1.001,.174,1.521,'stoneChalk','Quoin')
        p.b(s*2.631,.067,11.276,1.199,.289,.173,'stoneWindow','Impost')
    p.b(0,.067,8.093,6.407,.312,.184,'stoneWindow','Window seat',.006)
    p.b(0,.105,8.225,4.272,.384,.095,'stoneChalk','Lip',.004)
    for i in range(-1,2):
        g=p.offset(i*1.302)
        grid(g,1.267,2.249,9.397,.072,3,5,'ironInk','windowGrey',.098,.025)
        g.b(.622,.103,9.406,.14,.094,2.26,'ironInk','Cast mullion')
        g.b(.623,.114,10.436,.202,.198,.135,'ironInk','Capital')
    p.b(0,.117,10.908,3.916,.232,.759,'ironInk','Bronze panel')
    relief(p,0,.232,10.908,3.921,.787,'metalOld',.044,.027)
    tone(p,'INSTITUTE OF PHYSIOLOGY',0,.254,10.928,.201,'metalOld')
    for s in (-1,1):
        for z in (10.606,11.192):boss(p,1.876*s,.272,z,.041,.046,'metalOld',9)
    barfan(p,1.956,1.574,11.278,.093,6,'ironInk','windowGrey',.076)
    for s in (-1,1):p.b(.621*s,.112,11.985,.105,.129,1.417,'ironInk','Mullion')
    for j in range(1,4):p.b(0,.093,11.278+j*.349,3.895*sqrt(1-(j*.349/1.57)**2),.067,.03,'ironInk','Head rail')
    for r,w,m,t in ((1.934,.123,'stoneChalk',.191),(2.041,.071,'stoneWindow',.242),(2.107,.211,'stoneChalk',.184),(2.299,.064,'stoneWindow',.23)):
        arch(p,0,t,11.278,r,r-.378,w,.158,m,27,w>.15)
    p.poly([(-.092,12.857),(.092,12.857),(.165,13.517),(-.165,13.517)],.141,.296,'stoneWindow','Key')
    # Three upper lights, shallow pilasters, segmental attic and individually spaced modillions.
    p.b(0,-.381,14.634,6.24,.676,2.683,'stoneChalk','Attic')
    for w,x in ((1.893,0),(.884,-1.594),(.884,1.594)):
        g=p.offset(x)
        grid(g,w,1.383,14.593,.058,4 if x==0 else 2,3,'sash','windowGrey',.061,.028)
        relief(g,0,.106,14.593,w+.119,1.493,'stoneWindow',.054,.117)
    for s in (-1,1):
        p.b(2.676*s,.042,14.59,.519,.265,2.38,'stoneChalk','Attic pilaster')
        p.b(2.676*s,.091,15.474,.668,.287,.243,'stoneWindow','Panel capital')
        p.b(2.676*s,.143,13.645,.641,.334,.191,'stoneWindow','Base')
    for z,w,d,h in ((13.494,6.414,.363,.103),(15.692,6.479,.447,.187),(15.953,6.751,.679,.131),(16.074,6.896,.817,.111)):
        p.b(0,.061,z,w,d,h,'stoneWindow','Entablature')
    for i in range(36):p.b((i-17.5)*.179,.276,15.831,.091,.169,.095,'stoneChalk','Dentil')
    roundtop(p,0,.084,16.104,3.246,2.435,.724,'stockArlesey',32)
    for j in range(30):
        a=pi*(j+.5)/30
        box('Dentil',p.p(3.084*cos(a),.239,16.148+2.321*sin(a)),(.124,.287,.151),'stoneWindow',(0,pi/2-a,p.a))
    for r,s,t,w in ((3.118,2.356,.251,.115),(3.214,2.424,.312,.132),(3.347,2.547,.378,.098)):
        arch(p,0,t,16.099,r,s,w,t+.344,'stoneWindow',35)
    grid(p,1.827,1.324,16.794,.141,4,3,'sash','windowGrey',.077,.043)
    relief(p,0,.188,16.794,2.081,1.514,'stoneChalk',.119,.153)
    p.b(0,.174,17.598,2.298,.224,.155,'stoneWindow','Flat arch')
    p.b(0,-.992,16.654,5.577,1.031,1.181,'stockArlesey','Parapet back')
def kits():
    for side in (0,1):
        with kit('MS • broad arch '+str(side)):
            f=Face(0,0)
            # A tripartite range with a large elliptical fanlight at first floor.
            for z,w,h,k in ((1.314,2.66,1.252,1),(6.003,2.819,3.099,2),(10.012,2.85,2.557,2),(14.683,2.28,2.296,2)):
                g=f.offset(0,.019)
                grid(g,w,h,z,.057,4 if w>2.3 else 2,k,'sash','glowCurtain' if side and z>13 else 'windowGrey',.078,.06)
                reveal(g,w,h,z,.098,'stoneWindow',.047)
                if z in (1.314,10.012):
                    barfan(g,w/2,1.197,z+h/2,.081,4)
                    arch(g,0,.142,z+h/2,w/2,1.188,.079,.141,'stoneWindow',19)
                    arch(g,0,.114,z+h/2,w/2+.088,1.286,.211,.087,'stockFins',25,True)
                    g.poly([(-.094,z+h/2+1.237),(.094,z+h/2+1.237),(.152,z+h/2+1.669),(-.152,z+h/2+1.669)],.061,.161,'stoneWindow','Key')
            patina(f,0,8.017,.091,.914)
    with kit('MS • narrow return'):
        f=Face(0,0)
        for z,h in ((1.802,1.903),(5.964,2.986),(10.091,3.038),(14.634,2.458)):
            grid(f,1.61,h,z,.073,2,2)
            reveal(f,1.61,h,z,.114,'stoneWindow',.053)
            f.b(0,.072,z+h/2+.139,1.722,.131,.267,'stockFins','Brick header')
            if z>4:patina(f,0,z-h/2-.372,.091,.483)
    with kit('MS • chimney'):
        f=Face(0,0)
        f.b(0,-.216,.538,.461,.665,1.307,'stockArlesey','Flue')
        for z in (.228,1.091,1.182):f.b(0,-.217,z,.596,.827,.073,'stoneClay','Band')
        for s in (-1,1):cyl('Pot',f.p(0,-.217+s*.161,1.403),.131,.393,'metalOld',8,.108)
        f.b(0,-.217,1.659,.486,.638,.104,'stoneWindow','Cowl')
    with kit('MS • service light'):
        f=Face(0,0);grid(f,1.791,2.661,0,.069,2,2);reveal(f,1.791,2.661,0,.121,'stoneChalk',.063,True)
        f.b(0,.126,.691,1.791,.058,.051,'sash','Transom')
def range_walls():
    group(C+'Arlesey brick and Portland stone')
    f=Q
    # Main cast extends down both sides of the tunnel. Voids continue into the reception and teaching areas.
    for u,w in ((-12.102,17.94),(12.053,17.847)):
        f.b(u,-.292,8.204,w,.569,16.578,'stockArlesey','Front outer wall')
        for z,h,d,m in ((.183,.442,.264,'stoneWindow'),(3.723,.135,.291,'stoneWindow'),(3.839,.04,.334,'stoneChalk'),(11.264,.092,.301,'stoneChalk'),(16.061,.267,.333,'stoneWindow'),(16.253,.118,.44,'stoneChalk')):
            f.b(u,.021,z,w,d,h,m,'Bed course')
        s=copysign(1,u)
        for j,x in enumerate((4.704,8.791,12.719,16.493,19.734)):
            q=s*x
            if j in (1,3):snap(f,'MS • broad arch '+str(int(s<0)),q,.069,0)
            else:snap(f,'MS • narrow return',q,.024,0)
        for j,x in enumerate((3.243,6.336,11.015,14.388,18.625)):
            q=s*x
            if j in (0,3):
                hopper(f.offset(q),15.914,.273,.259)
                f.b(q+.236,.162,8.032,.081,.137,15.702,'ironInk','Branch pipe')
            snap(f,'MS • chimney',q,-.117,16.318)
        for j in range(30):
            x=(3.289+j*.602)*s
            if not j%5:f.rod((x,-.031,16.181),(x,-.031,17.199),.021,'ironInk')
        for z in (16.678,17.16):f.rod((3.303*s,-.043,z),(20.967*s,-.043,z),.018,'ironInk')
    for i in range(3):
        v=7.969+i*.389
        f.rod((-3.044,.381,v),(-5.87-i*.258,.267,v+.137),.054,'ironInk',8)
        f.rod((-5.87-i*.258,.267,v+.137),(-5.87-i*.258,.267,11.736+i*1.67),.053,'ironInk',8)
    for x in (-12.37,-9.761,-7.669,-3.987,3.871,8.009,13.387):
        walllight(f,x,.171,4.722)
    # Under the occupied floors, keep the barrel open to Malet Place.
    block('Basement',95.071,108.819,-27.594,-8.683,-.18,3.537,'stockArlesey')
    block('Basement',95.071,108.803,-4.495,14.459,-.18,3.537,'stockArlesey')
    block('Façade return',94.918,95.603,-4.682,-3.455,.003,3.543,'stockArlesey')
    block('Façade return',94.918,95.603,-9.766,-8.481,.003,3.543,'stockArlesey')
    # Upper rear, terminal ranges and mezzanine above the rear porter lodge.
    p=f.offset(0,-13.827,pi)
    p.b(0,-.201,10.001,42.021,.431,13.216,'stockArlesey','Malet Place wall')
    for z in (3.67,7.883,12.319,16.394):p.b(0,.021,z,42.087,.243,.15,'stoneWindow','String')
    for i in (-5,-4,-3,-2,-1,1,2,3,4,5):
        for j,z in enumerate((5.743,10.331,14.308)):
            snap(p,'MS • service light',3.732*i,.078,z)
        if i%2:snap(p,'MS • chimney',i*3.732,-.035,16.509)
    for s in (-1,1):
        for z,h in ((4.537,1.438),(7.207,1.566),(10.997,1.734),(14.832,2.088)):
            q=p.offset(s*.996)
            grid(q,1.263,h,z,.093);reveal(q,1.263,h,z,.144)
        hopper(p.offset(s*2.464),15.89,.501,.169)
    p.b(0,.354,5.409,5.678,.747,.153,'stoneWindow','Steel landing')
    balustrade(p.p(-2.787,.621,0)[:2],p.p(2.787,.621,0)[:2],5.476,5.476,.981)
    # Follow DSM plateaus. The outer parts are disjoint from the entrance and the hall.
    block('Rear infill',108.574,116.307,-1.896,26.312,-.146,13.51,'stockFins')
    block('Anatomy return',95.537,108.671,-48.518,-27.449,-.114,21.869,'stockArlesey')
    block('Service projection',108.638,110.379,-29.137,-27.245,-.027,17.931,'stockFins')
    block('Eastern range',93.196,95.165,14.397,27.078,-.179,18.3,'stockArlesey')
    block('East first floor',95.159,108.811,14.408,27.161,9.286,18.283,'stockArlesey')
    block('East ground',95.121,108.788,14.406,27.161,-.131,3.61,'stockArlesey')
    block('East return',95.093,108.836,24.792,27.162,3.575,9.408,'stockArlesey')
    block('North west return',95.211,108.671,-27.559,-9.632,3.515,16.471,'stockArlesey')
    block('Top floor',95.157,108.728,-10.087,14.573,13.027,16.537,'stockArlesey')
    block('Upper east return',95.191,108.751,13.437,14.607,8.787,13.284,'stockArlesey')
    p=Face(93.176,20.707,-pi/2)
    for j in range(-1,2):
        if j!=1:snap(p,'MS • broad arch '+str(int(j==1)),j*4.063,.021,.03)
        else:
            for z in (1.848,6.031,14.841):snap(p,'MS • service light',j*4.063,.021,z)
            p.b(3.832,.025,11.82,2.208,.077,2.86,'engSlate','Glazed bridge return')
        for i in (1,2,3):grid(p.offset(j*4.069+(i-2)*.742),.637,1.27,17.31,.081)
    for z in (3.99,12.97,16.23,18.22):p.b(0,.111,z,12.763,.391,.181,'stoneChalk','Bed course')
    p=Face(101.997,-27.432,pi)
    for j in range(4):
        snap(p,'MS • service light',(j-1.5)*3.122,.035,19.159)
    p.b(0,.062,21.698,13.138,.333,.252,'stoneWindow','Parapet')
    p=Face(95.505,-38.409,-pi/2)
    for i in range(5):
        for z in (2.317,6.473,10.475,14.837,19.098):
            snap(p,'MS • service light',(i-2)*3.934,.069,z)
        if not i%2:hopper(p.offset((i-2)*3.934-1.55),20.881,.142,.132)
    for z in (4.105,8.445,12.724,17.423,21.771):p.b(0,.061,z,20.773,.254,.19,'stoneWindow','Band')
    p=Face(108.68,-38.409,pi/2)
    for i in range(5):
        for j in range(5):snap(p,'MS • service light',(i-2)*3.674,.016,1.743+4.099*j)
    group(C+'Ridges and flues')
    from wings import hipped
    hipped(Face(94.998,-6.68,-pi/2),42.36,13.844,16.468,2.704,2.511,'lead')
    hipped(Face(95.45,-37.887,-pi/2),21.089,13.525,21.857,2.181,1.186,'lead')
    hipped(Face(93.078,20.89,-pi/2),12.717,15.791,18.232,2.876,2.012,'lead')
    from central import barrel as ridge
    for y in (-21.306,-13.999,-5.87,3.07,10.719):
        ridge(Face(101.831,y,-pi/2),5.631,2.774,18.91,.521,7)
    plant(112.405,5.376,13.563,4.038,8.719,1.251)
    plant(112.519,16.836,13.556,5.112,11.417,1.086)
    for i in range(6):
        snap(f,'MS • chimney',23.021+i*3.217,-.733,21.841)
        snap(f,'MS • chimney',23.021+i*3.217,-13.276,21.841)
def build():
    kits();p=passage();frontispiece();range_walls();q=steps()
    route('South Quadrangle • through the barrel vault to Malet Place',[at(76.971,-7.279),at(82.427,-6.597)]+p+[at(121.408,-6.491),at(128.498,-6.214)])
    route('Medical Sciences • up the double stair',[at(79.819,-6.681),at(82.932,-4.822),at(84.34,-2.438)]+q+[at(101.632,-6.58,HALL)])
    camera(570,'South Quadrangle • Institute of Physiology',(73.315,-6.562,1.726),(94.418,-6.592,7.458),21.6)
    camera(571,'South Quadrangle • arch and ironwork',(81.233,-6.513,1.637),(94.422,-6.799,4.963),20)
    camera(572,'Malet Place • return elevation',(127.551,-6.699,1.678),(108.524,-6.61,7.442),21)
    camera(573,'Malet Place • vaulted passage',(91.916,-6.914,1.167),(104.961,-6.653,1.19),19)
    camera(574,'Medical Sciences • the double flight',(83.872,-1.519,1.691),(93.142,-4.298,4.322),21)
