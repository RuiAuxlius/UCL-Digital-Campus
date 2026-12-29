"""Medawar, MRC and the Henry Morley garden range.
Field references: Survey of London 19, figs 107,155–159 and 188, and the
public AccessAble photographs of the G01 approach and its accommodation.
"""
from medical_lib import *
from medical_quad import green
from medical_halls import seatkit,teacher,lecture_lamp
C=ZONE+'07 Medawar / '
A=atan2(-13.056,66.433)
P=Face(148.56,28.333,A)
K=Face(129.074,47.447,pi-.184)
def gate():
    group(C+'Pewterers’ Gate')
    p=K
    # Two side cheeks splay into an arc beneath an oversailing stone cornice.
    p.b(0,.014,.058,2.964,1.283,.119,'step','Threshold')
    p.b(0,-.071,.168,2.79,.859,.117,'step','Threshold')
    for s in (-1,1):
        q=p.offset(s*1.107)
        q.b(0,.027,.282,.621,.664,.543,'stoneClay','Plinth')
        q.b(0,.034,.556,.598,.641,.095,'stoneWindow','Base',.009)
        for i in range(5):
            q.b(0,0,.734+i*.301,.481,.529,.296,'stoneChalk','Ashlar',.003)
        q.b(0,.027,2.113,.529,.607,.103,'stoneWindow','Neck')
        q.b(0,.029,2.246,.541,.615,.188,'stoneChalk','Impost')
        q.b(0,.053,2.369,.601,.644,.081,'stoneWindow','Impost cap')
        for j in (-1,0,1):
            x=j*.152
            ring(q,x,.358,2.25,.048,.012,'stoneWindow',8)
            for a in range(6):
                d=tau*a/6
                q.rod((x,.321,2.249),(x+.066*cos(d),.366,2.248+.07*sin(d)),.012,'stoneChalk',5)
        for i in range(2):q.b(.021*s,0,2.618+.406*i,.476,.524,.398,'stoneChalk','Spandrel')
        # Open graphited gates set back against the inner reveal.
        g=p.offset(.819*s,-.114,-s*pi/2)
        for i in range(8):g.rod((i*.091*s,0,.248),(i*.091*s,0,2.256),.014,'ironInk')
        for z in (.274,1.068,2.139):g.b(.342*s,0,z,.696,.05,.046,'ironInk','Gate rail')
    for i in range(9):
        a=i*pi/9+.003;b=(i+1)*pi/9-.003
        def pt(q,r):
            return r*cos(q),2.393+r*sin(q)
        p.poly([pt(a,.849),pt(b,.849),pt(b,1.311),pt(a,1.311)],-.264,.267+.011*(i%3),'stoneChalk','Splayed stone')
    p.b(0,-.017,3.549,2.738,.488,.387,'stoneWindow','Head')
    for j in range(9):
        a=j*pi/9+.005;b=(j+1)*pi/9-.005
        def rim(q):
            u=min(1.386/max(.0008,abs(cos(q))),1.307/max(.001,sin(q)))
            return u*cos(q),2.398+u*sin(q)
        path=[pt(a,.889),pt(b,.889),rim(b)]
        for ang in (pi-atan2(1.307,1.386),atan2(1.307,1.386)):
            if a<ang<b:path.append(rim(ang))
        p.poly(path+[rim(a)],.242,.315+.008*(j%2),'stoneChalk','Dressed voussoir')
    for s in (-1,1):
        q=p.offset(1.107*s)
        for i in range(5):
            q.b(0,.238,.734+i*.301,.482,.136,.296,'stoneChalk','Polished face')
        q.b(0,.274,.39,.622,.152,.291,'stoneDamp','Splash block')
        q.b(0,.313,1.037,.178,.023,.061,'stoneWindow','Date tablet')
    p.poly([(-.106,3.191),(.106,3.191),(.192,3.779),(-.192,3.779)],.199,.349,'stoneChalk','Key')
    ring(p,0,.359,3.497,.123,.029,'stoneWindow',15)
    boss(p,0,.394,3.486,.083,.078,'stoneClay',15)
    for a in range(11):
        t=a*tau/11
        sphere('Crest',p.p(.148*cos(t),.35,3.479+.185*sin(t)),(.031,.026,.044),'stoneWindow',6,4)
    for z,w,h,d,m in ((3.884,2.809,.223,.621,'stoneChalk'),(4.019,2.937,.071,.751,'stoneWindow'),(4.144,3.104,.17,.818,'stoneClay'),(4.248,3.19,.074,.862,'stoneDamp')):
        p.b(0,0,z,w,d,h,m,'Cornice',.006)
    tone(p,'1668',-1.111,.327,1.039,.057,'stoneDamp')
    tone(p,'1669',1.111,.327,1.039,.057,'stoneDamp')
    for u,w,h in ((-10.437,18.154,4.037),(1.84,.943,3.852)):
        p.b(u,-.01,h/2,w,.313,h,'stockLemon','Screen wall')
        p.b(u,.007,h+.069,w+.034,.427,.161,'stoneClay','Screen coping')
        p.b(u,.171,.643,w,.078,1.287,'stockBlue','Base')
    q=p.offset(0,-1.304)
    q.b(0,0,.551,4.14,.156,1.108,'stockBlue','Glazed plinth')
    q.b(0,-.056,2.476,4.127,.14,2.74,'stockLemon','Yellow stock back')
    plaque(q,0,.034,1.811,.583,.293,'PEWTERERS’ GATE',.048,'stoneWindow','stoneDamp','Re-erected   1932')
    # The wall beyond the gate, not a cut-through into the Henry Morley range.
    f,w=line((148.754,43.951),(154.723,42.87))
    f=f.offset(0,0,pi)
    for j in range(4):
        x=(j-1.5)*1.337
        f.b(x,0,.433,1.321,.147,.861,'stockBlue','Boundary')
        balustrade(f.p(x-.651,0,.8)[:2],f.p(x+.651,0,.8)[:2],.882,.882,1.28)
    camera(594,'Medawar Gardens • Pewterers’ Gate',(130.364,54.389,1.609),(129.073,47.439,2.096),29)
def medawar_mass():
    group(C+'The former zoology department')
    from shapely.geometry import Polygon
    from campus_api import _prism
    foot=Polygon(WAYS[40205769]['xy']).buffer(0)
    def aperture(x,X,y,Y):return Polygon([P.p(u,-v,0)[:2]for u,v in ((x,y),(X,y),(X,Y),(x,Y))])
    tunnel=aperture(-1.189,1.455,-.809,15.933)
    entry=aperture(-5.66,-1.369,-.27,6.841)
    hall=aperture(-18.348,-5.469,1.161,11.608)
    _prism('Medawar ground',foot.difference(tunnel.union(entry).union(hall)),-.211,3.969,'stockLemon',0)
    _prism('Upper return',foot.difference(hall),3.961,6.383,'stockLemon',0)
    _prism('Main body',foot,6.379,12.19,'stockLemon',0)
    _prism('Roof plate',foot,12.19,12.331,'lead',0)
    # Richardson's southern dormers and the later northern infill.
    from wings import hipped
    hipped(P.offset(17.724,-.362),33.262,12.397,12.311,2.373,2.834,'lead')
    for j in range(6):
        p=P.offset(4.067+j*4.861,-3.118)
        p.b(0,-1.061,13.261,1.683,2.277,1.774,'lead','Dormer barrel')
        grid(p,1.397,1.021,13.531,.104,3,1)
        p.b(0,-.911,14.171,1.791,2.707,.153,'lead','Cap')
    P.b(-15.52,-6.949,13.279,31.321,12.569,2.099,'stockFins','Recessed addition')
    P.b(-15.52,-6.949,14.407,31.321,12.591,.172,'lead','Plant deck')
    for j in range(6):
        f=P.offset(-28.462+j*4.241,-7.008)
        f.b(0,0,15.591,3.868,6.466,2.251+.293*(j%3),'aluminiumPewter','Plant screen')
        for i in (0,1):
            k=f.offset(0,0,pi*i)
            for v in range(12):k.b(0,3.288,14.761+.163*v,3.77,.072,.06,'brushedMetal','Louvre')
        for k in (-1,1):cyl('Fan housing',f.p(0,k*1.672,16.891),1.146,.362,'lead',13)
    for i in range(3):
        with kit('MD • pier '+str(i)):
            f=Face(0,0)
            for z,h in ((2.495,2.263),(6.962,2.541),(10.817,1.684)):
                grid(f,2.026,h,z,.092,3,3 if z<9 else 2,'sash','windowGrey' if i!=2 else 'glowCurtain',.069,.034)
                reveal(f,2.026,h,z,.137,'stockFins',.186,True)
                f.b(0,.174,z-h/2-.054,2.247,.313,.118,'stoneWindow','Sill')
            f.b(0,.021,.551,2.924,.184,1.165,'stockBlue','Glazed brick')
            for z in (4.484,8.871):
                f.b(0,.113,z,2.654,.263,.131,'stockCream','Band')
                for j in range(9):f.b((j-4)*.266,.263,z-.263,.151,.078,.123,'stockFins','Header')
            f.b(1.601,.214,6.328,.561,.443,11.428,'stockLemon','Pier')
            f.b(1.601,.239,11.922,.644,.528,.287,'stoneWindow','Pier cap')
    for s in (-1,1):
        for i in range(1,11):
            u=i*3.201*s
            if i==1 and s<0:
                for z in (6.864,10.782):snap(P,'MS • service light',u,.077,z)
                continue
            snap(P,'MD • pier '+str((i%7==1)+int(i%7==1)),u,.033,0)
            if i%3==0:hopper(P.offset(u-.956),12.209,.176,.32)
    # Evidence for a continuous covered footway, with a return towards the garden.
    group(C+'The covered passage')
    P.b(.113,-6.639,.037,2.677,14.262,.056,'step','Passage')
    for s in (-1,1):
        u=.121+s*1.291
        P.b(u,-6.763,1.917,.133,13.616,4.042,'stockLemon','Masonry')
        P.b(u-.089*s,-6.763,.434,.067,13.616,.798,'stockBlue','Dado')
        for j in range(6):P.b(u-.137*s,-j*2.241,1.777,.099,.161,3.586,'stockFins','Pier')
    for j in range(4):
        t=-1.711-j*3.322
        P.b(.118,t,3.56,2.512,.237,.308,'stoneWindow','Header')
        P.b(.118,t,3.323,1.514,.178,.065,'opalWarm','Light')
        area('Medawar • passage',P.p(.118,t,3.216),48,.824,color=(1,.806,.636))
    p=P.offset(.124)
    p.b(0,.197,3.577,2.764,.641,.548,'stoneWindow','Lintel')
    p.b(0,.313,3.884,2.861,.607,.154,'stoneChalk','Course')
    p.b(0,.101,6.392,3.014,.576,4.998,'stockFins','Raised bay')
    grid(p,1.948,2.471,6.747,.397,3,3)
    grid(p,1.949,1.642,10.809,.126,3,2)
    p.b(0,.151,13.349,3.487,.726,2.916,'stockArlesey','Attic')
    grid(p,1.863,1.817,13.406,.583,3,2)
    p.b(0,.273,14.954,3.696,.894,.281,'stoneWindow','Cornice')
    for v in (4.069,8.989,12.264):P.b(.841,.169,v,67.492,.287,.193,'stoneWindow','String')
    # Illuminated Morse inscription interpreted as a row of ceramic cut-outs.
    vals=('..-.','---','...','-','.','.-.','-.-.','---','..-','.-.','-')
    n=sum(sum(.106 if c=='.' else .217 for c in v)+.147 for v in vals)
    z=4.335;u=-n*.5
    P.b(0,.313,z,n+.44,.118,.215,'stockBlue','Morse panel')
    for v in vals:
        for c in v:
            r=.106 if c=='.' else .217
            P.b(u+r/2,.391,z,r-.043,.058,.071,'opalWarm','Foster Court')
            u+=r
        u+=.147
    plaque(p,.023,.529,3.568,1.866,.281,'Medawar Gardens',.088,'msCard')
    q,w=line((155.55,40.81),(126.497,46.492))
    for i in range(8):
        x=(i-3.5)*3.466
        if abs(x+10.298)<1.92 or i==7:continue
        snap(q,'MD • pier '+str(i%2),x,-.028,0,(1,.417,1))
    # The return has no roof over the open service walk.
    f,w=line((184.287,34.803),(155.55,40.435))
    for j in range(8):snap(f,'MD • pier 0',(j-3.5)*3.399,.119,0)
    for z in (4.116,8.793,12.217):q.b(0,.046,z,w,.199,.093,'stoneWindow','Course')
def medawar_entry():
    group(C+'Lower vestibule')
    p=P.offset(-3.457)
    p.b(0,-3.443,.201,4.393,6.911,.381,'terrazzo','Lobby floor')
    p.b(0,-3.443,3.892,4.323,6.903,.193,'wallIvory','Lobby top')
    for j in range(2):p.b(0,.213+j*.372,.116*(2-j),2.987,.382,.189*(2-j),'stoneWindow','Step')
    for s in (-1,1):
        p.b(s*1.594,-.044,2.037,1.151,.287,3.987,'stoneClay','Gallery jamb')
        p.b(s*1.071,.109,2.028,.179,.312,3.732,'stoneWindow','Architrave')
        p.b(s*1.297,.106,.602,.659,.367,1.26,'stoneWindow','Base')
        p.b(s*1.752,.167,2.217,.256,.21,.269,'iron','Bracket')
        walllight(p,s*1.76,.244,2.357)
        q=p.offset(.982*s,-.11,-pi*s/2)
        # Simplified cast bronze pulls on black oak doors.
        q.b(-.487*s,0,1.687,.978,.058,2.594,'ironInk','Oak doors')
        for v in (1.108,2.316):relief(q,-.483*s,.057,v,.769,1.051,'oakEspresso',.053,.056)
        u=-.816*s
        for z in (1.309,1.642):q.rod((u,.02,z),(u,.143,z),.018,'brass')
        q.rod((u,.143,1.309),(u,.143,1.642),.03,'metalOld',9)
        boss(q,u,.199,1.61,.042,.084,'brass',9)
        for side in (-1,1):q.rod((u,.169,1.538),(u+side*.038,.161,1.659),.008,'brass')
    p.b(0,.062,3.614,4.213,.389,.941,'stoneWindow','Header')
    p.b(0,.137,3.894,4.367,.494,.168,'stoneChalk','Cornice')
    grid(p,1.968,.314,3.053,-.043,5,1,'ironInk','msJade')
    plaque(p,0,.274,3.554,2.952,.384,'M E D A W A R',.173,'stoneWindow','msBrown')
    # Local u runs into the lecture hall at this level.
    for s in (-1,1):
        q=p.offset(s*2.066,-3.456,-s*pi/2)
        panel(q,6.757,.378,3.961,[(1.021,1.879,.401,2.853)] if s<0 else [],.127,-.061,'plasterWhite')
        if s>0:plaque_board(q,-.195,.058,1.959,.99,1.09)
    p.b(0,-6.772,2.123,4.094,.119,3.428,'plasterWhite','Partition')
    grid(p,1.848,1.794,1.659,-6.691,2,2,'oakDark','msLinen',.083)
    p.b(-1.688,-4.485,.469,.732,1.809,.157,'carpetGrey','Single step')
    for j in (0,1):
        p.b(0,-1.852-3.139*j,3.738,.484,.493,.055,'opalWarm','Diffuser')
        area('Medawar • lobby',p.p(0,-1.852-3.139*j,3.636),78,.669)
    q=p.offset(-2.013,-4.461,pi/2)
    for s in (-1,1):
        q.b(s*.913,0,1.691,.077,.18,2.351,'oakLight','Hinge')
        g=q.offset(.858*s,-.056,-s*pi/2)
        g.b(-s*.416,0,1.684,.842,.061,2.261,'oakMid','Door')
        grid(g.offset(-s*.586),.099,1.771,1.776,.079,1,1,'oakCoffee','clearPane',.018)
        barrel(g,-.765*s,.053,1.556,.046,.617)
        g.b(-s*.409,.077,.646,.852,.018,.157,'brushedMetal','Kick plate')
    plaque(q,0,.071,2.987,1.799,.269,'G01   Lankester',.091)
def lankester():
    group(C+'Lankester G01')
    z=.554;f=P.offset(-12.011,-6.387)
    for i,m in enumerate(('fabricRoyal','fabricDenim','fabricSmoke')):seatkit('Lankester '+str(i),.497,.451,m)
    f.b(0,0,z-.149,12.732,10.402,.301,'carpetGrey','Base')
    f.b(0,0,5.747,12.781,10.426,.192,'plasterWhite','Ceiling')
    # The screen is on one of the long walls with level presentation space in front.
    p=f.offset(0,5.056,pi)
    p.b(0,-.017,3.02,12.679,.198,5.213,'plasterWhite','Presentation wall')
    p.b(0,.187,2.526,6.852,.086,3.855,'wallIvory','Screen')
    for j in (-1,1):
        p.b(j*3.461,.191,2.489,.063,.193,3.853,'brushedMetal','Track')
        p.b(0,.247,2.459+j*1.949,7.02,.084,.093,'brushedMetal','Rail')
    p.b(0,.262,1.976,6.909,.062,.073,'brushedMetal','Panel track')
    for s in (-1,1):
        g=f.offset(s*6.264,0,-s*pi/2)
        u=1.912
        panel(g,10.341,z,5.763,[(u,1.966,z,2.907)] if s>0 else [],.096,-.03,'engBirch')
        for i in range(39):
            a=i*.259-4.928
            if s>0 and abs(a-u)<1.077:continue
            for j in range(16):
                h=1.144+j*.233+.348*sin(1.192*a+j*.107)
                g.b(a,.047,h,.263,.039,.026,'oakMid','Acoustic groove')
        g.b(0,.116,5.377,10.35,.177,.07,'opalWarm','Cornice light')
        g.rod((s*.679,.121,1.488),(-s*4.61,.121,2.677),.035,'brushedMetal',8)
        area('G01 • oak grazers',g.p(0,.236,5.328),111,.286,7.166,g.p(0,.371,3.557))
    for j in range(12):
        f.b((j-5.5)*1.037,-4.976,2.981,1.037,.137,5.022,'ironInk','Drape')
        for k in range(4):f.b((j-5.5)*1.037+(k-1.5)*.253,-4.858,3.101,.121,.111,4.788,'msBrown','Pleat')
    for x in (-4.042,4.042):
        cyl('Column',f.p(x,.227,3.018),.134,5.323,'sash',16)
        cyl('Foot',f.p(x,.227,.688),.179,.286,'concreteFine',14)
    rng=Random(408)
    for j in range(8):
        t=2.39-.897*j;h=.16*j;v=z+h
        if j:f.b(0,t-.451,z+h/2,12.374,.908,h,'carpetGrey','Tier')
        for i in range(12):
            u=(i-5.5)*.608+.083*(j%2-.5)
            snap(f,'MS • Lankester '+str(rng.randrange(3)),u,t-.583,v)
        f.b(0,t-.109,v+.735,7.444,.312,.043,'aluminiumPewter','Desk')
        f.b(0,t+.041,v+.462,7.459,.027,.443,'engSlate','Perforated panel')
        for i in range(6):f.b((i-2.5)*1.331,t-.158,v+.366,.076,.133,.713,'ironInk','Leg')
        for s in (-1,1):f.b(5.068*s,t+.011,v+.001,1.919,.058,.007,'wallIvory','Strip')
    q=f.offset(0,3.71,pi)
    q.b(0,0,1.334,2.291,.831,.063,'oakLight','Table',.007)
    for a in (-1,1):
        for b in (-1,1):q.b(a*1.004,b*.321,.941,.059,.064,.777,'iron','Table leg')
    for j in range(3):snap(q,'MS • Rose chair' if j!=1 else 'MS • Hill',(j-1)*.689,-.754,z)
    teacher(f.offset(4.867,4.06,pi),z,1.447)
    for i in range(4):
        x=(i-1.5)*3.101
        for j in range(5):
            u=(j-2.)*2.098
            cyl('Trim',f.p(x,u,5.639),.123,.058,'aluminiumPewter',11)
            cyl('Recessed lamp',f.p(x,u,5.599),.098,.023,'opalGlow',11)
        area('G01 • downlight row',f.p(x,0,5.439),236,2.017,7.112,color=(1,.896,.799))
    camera(592,'Medawar • Lankester lecture theatre',f.p(-4.953,3.889,2.275),f.p(1.839,.631,1.883),18.1)
    camera(593,'Medawar • Foster Quad',(147.313,17.142,1.679),(145.287,29.306,3.347),19)
    route('Foster Quad • Lankester G01',[fxy(P,-3.484,-i,v)for i,v in ((-4.68,.038),(-1.118,.038),(-.801,.052),(-.027,.394),(1.028,.394),(3.327,.394),(3.91,.394))]+[fxy(P,u,-v,z0)for u,v,z0 in ((-3.821,4.276,.394),(-4.359,4.456,.394),(-4.671,4.475,.405),(-5.062,4.475,z),(-6.932,4.482,z),(-7.348,4.143,z),(-7.994,3.283,z),(-9.342,3.241,z))])
def morley():
    from wings import hipped
    group(C+'Henry Morley / The garden front')
    skydeck('Old stock',224890376,-.208,10.658,'stockLemon')
    f,w=line((155.75,53.799),(140.386,55.046))
    hipped(f,w,8.169,10.755,2.611,.339,'slate')
    for s in (-1,1):
        mesh('Slate cheek',[f.p(u,t,z)for u,t,z in ((s*2.618,.277,10.825),(0,.277,13.438),(0,-4.265,13.438),(s*2.618,-4.265,10.825))],[(0,1,2,3)],'slate')
    for s in (-1,1):
        u=2.543*s
        f.b(u,-3.138,12.783,.782,1.039,5.686,'stockFins','Stack')
        for i in range(4):
            d=.08*i
            f.b(u,-3.138,15.351+i*.128,.837+d,1.066+d,.137,'stockLemon','Corbel')
        for i in (-1,1):cyl('Clay pot',f.p(u,-3.138+.253*i,16.041),.133,.578,'stockRust',9,.119)
    for v in (-2.502,0,2.502):
        if v:f.b(v,.141,5.443,.256,.326,10.844,'stockLemon','Corner')
    f.b(0,.133,5.467,4.966,.316,10.913,'stockLemon','Central bay')
    f.poly([(-2.585,10.848),(0,13.472),(2.586,10.848)],-.711,.296,'stockLemon','Gable')
    for s in (-1,1):
        for t,z,r,m in ((.206,10.823,.159,'stoneWindow'),(.26,10.924,.06,'stoneChalk')):
            f.rod((s*2.629,t,z),(0,t,z+2.688),r,m,6)
    f.b(0,.325,11.298,.367,.078,.692,'sash','Attic light')
    grid(f,.243,.586,11.297,.382,1,2,'stoneWindow','lead',.026,.025,.046)
    f.b(0,.399,11.647,.484,.262,.115,'stoneWindow','Cornice')
    for i in (-1,0,1):
        g=f.offset(i*5.099,0 if i else .291)
        for k,(z,h) in enumerate(((2.142,1.963),(5.488,1.935),(8.965,1.911))):
            if k==2 and i:
                grid(g,1.461,1.706,8.961,.137,2,4,'sash','windowGrey',.079,.034,.077,3)
                reveal(g,1.461,1.706,8.961,.146,'stockFins',.08)
                continue
            for s in (-1,1):
                door=(k==0 and i==-1 and s==-1)
                a=.829*s;u=1.322 if door else 1.067
                q=g.offset(a)
                if door:
                    q.b(0,.056,1.806,u,.131,2.682,'ironInk','Garden door')
                    grid(q,1.073,1.088,2.483,.137,4,3,'ironInk','windowGrey',.07,.039)
                    for j in (-1,1):relief(q,.263*j,.153,1.203,.459,.849,'oakEspresso',.053,.034)
                    barrel(q,.48,.145,1.663,.077,.234,'brass')
                    plaque(q,1.394,.187,1.723,1.011,.277,'Henry Morley',.097,'msCard')
                    q.b(0,.276,.573,1.491,.566,.113,'step','Stone step')
                else:
                    grid(q,u,h,z,.113,1,4,'sash','windowGrey' if (k+s+i)%5 else 'glowCurtain',.064,.034,.077,3)
                    reveal(q,u,h,z,.137,'stockFins',.063)
                v=z+h/2
                for j in range(13):
                    x=j/13-.5
                    q.poly([(x*(u+.059),v),((x+.076)*(u+.059),v),((x+.076)*(u+.368),v+.269),(x*(u+.368),v+.269)],.006,.196+.004*(j%3),'stockRust' if j%3==0 else 'msBrick','Gauged brick')
        for v in (1.028,3.649,7.379):
            g.b(0,.061,v,5.109,.283,.087,'stockFins','String')
        if i:
            g.b(0,.117,10.493,5.114,.242,.511,'stoneChalk','Cornice fascia')
            g.b(0,.24,10.754,5.192,.283,.226,'lead','Eaves')
            hopper(g.offset(-1.878*i),10.748,.394,.217)
        patina(g,1.854,.917,.154,.413)
    # The early C20 return steps out towards the garden.
    for a,b in [((140.386,55.046),(138.123,56.052)),((138.123,56.052),(135.228,55.481))]:
        p,w=line(a,b)
        for j in range(3):
            d=1.511+j*3.152
            grid(p,w*.563,1.743,d+.648,.113,2,4,'sash','windowGrey',.073,.028,.076,2)
            reveal(p,w*.563,1.743,d+.648,.159,'stockFins',.058,True)
        p.b(0,.153,10.489,w+.022,.31,.156,'stoneWindow','Parapet')
    for a,b in [((134.594,47.681),(135.228,55.481)),((155.75,53.799),(154.757,42.866))]:
        p,w=line(b,a)
        for i in (-1,0,1):
            for v in (2.127,5.673,8.958):
                g=p.offset(w*.297*i)
                grid(g,1.114,1.817,v,.107,1,4,'sash','windowGrey',.061,.038,.086,3)
                reveal(g,1.114,1.817,v,.117,'stockFins',.113,True)
    # Paved garden walk. Relative levels are normalised to the modelled campus plane.
    f.b(0,2.871,.187,15.541,5.761,.612,'aggregate','Gravel court')
    f.b(0,.893,.234,15.639,1.849,.567,'step','Raised paving')
    block('Garden return',134.218,140.633,55.268,60.747,-.156,.494,'aggregate')
    block('First step',133.837,134.267,55.624,57.825,-.133,.338,'step')
    block('Lower step',133.507,133.861,55.624,57.825,-.131,.179,'step')
    for s in (-1,1):
        for j in range(4):
            x=149.974+s*(2.463+1.584*j)
            if 135<x<156:put('SQ • planter',x,59.729-(x-148)*.074,.498,0)
    for j in (0,1):
        green(136.463+j*18.129,59.881-j*1.337,.966,j+211)
    camera(595,'Henry Morley • garden front',(153.727,63.357,2.143),(147.477,54.094,5.708),15.73)
def mrc():
    group(C+'MRC / A laboratory range')
    skydeck('Main range',875290551,-.147,18.349,'stockArlesey')
    f=Face(95.627,40.604,-pi/2)
    for side in (-1,1):
        g=f.offset(side*8.391)
        for j in (-1,0,1):
            q=g.offset(3.366*j,.156 if side>0 else .023)
            for i,(z,h) in enumerate(((1.821,2.144),(6.227,2.563),(10.341,2.177),(13.846,2.176),(16.719,1.426))):
                arch_top=(not j and i in (0,2))
                w=1.179 if j else 2.628
                if arch_top:h-=.812;z-=.406
                grid(q,w,h,z,.11,3 if not j else 2,3,'sash','windowGrey' if (i+side+j)%4 else 'glowCurtain',.072,.044)
                reveal(q,w,h,z,.136,'stoneChalk',.082,not arch_top)
                if arch_top:
                    barfan(q,w/2,1.247,z+h/2,.079,5)
                    arch(q,0,.172,z+h/2,w/2+.122,1.362,.19,.211,'stoneWindow',15,True)
            if j:q.b(0,.176,.431,1.284,.238,.826,'stoneWindow','Base')
        for z in (3.616,15.428,18.231):g.b(0,.178,z,10.204,.45,.19,'stoneWindow','Course')
        for u in (-1.743,1.743):
            for j in range(7):
                g.b(u,.169,4.137+j*1.673,.414,.282,.104,'stockFins','Header')
    p=Face(92.693,40.575,-pi/2)
    for z,h,k in ((5.687,1.276,1),(8.482,3.891,2),(14.511,3.662,2)):
        grid(p,3.807,h,z,.092,4,k,'sash','windowGrey')
        if k>1:
            barfan(p,1.904,1.389,z+h/2,.109,4)
            arch(p,0,.161,z+h/2,2.011,1.521,.199,.235,'stoneWindow',23,True)
        reveal(p,3.807,h,z,.114,'stoneWindow',.102,False)
    for s in (-1,1):
        p.b(s*2.593,.336,8.911,.759,.728,17.819,'stockFins','Corner pier')
        for z in (3.713,10.371,15.437,17.816):p.b(s*2.593,.396,z,.924,.798,.197,'stoneWindow','Impost')
        q=p.offset(s*2.391,.493)
        q.b(0,.163,1.68,.499,.486,3.37,'stoneChalk','Doorcase')
        walllight(q,0,.467,2.662)
        hopper(f.offset(s*4.694),18.572,.496,.298)
    grid(p,3.878,2.697,1.436,.263,6,4,'brushedMetal','windowGrey',.082,.064)
    barfan(p,1.941,1.636,2.774,.273,6)
    arch(p,0,.324,2.774,2.021,1.719,.214,.263,'stoneChalk',17,True)
    for i in range(1,10):
        a=i*pi/10
        p.rod((.991*cos(a),.287,2.805+.733*sin(a)),(1.874*cos(a),.293,2.809+1.581*sin(a)),.021,'stoneWindow')
    arch(p,0,.297,2.805,1.013,.744,.044,.049,'stoneChalk',21)
    for s in (-1,1):
        barrel(p,.126*s,.311,1.146,.089,.676)
        snap(p,'SQ • planter',3.691*s,.953,.031)
    plaque(p,0,.399,2.758,2.879,.326,'M R C    B u i l d i n g',.121)
    plaque_board(p,2.396,.947,1.534,.609,.766)
    p.b(0,.263,.061,5.999,1.868,.121,'step','Plinth')
    for a,b in [((113.501,54.785),(95.582,54.105)),((95.623,37.165),(92.663,37.269)),((92.724,43.873),(95.679,43.999)),((113.844,50.116),(113.501,54.785))]:
        g,w=line(a,b)
        nx=max(1,round(w/3.157))
        for i in range(nx):
            k=g.offset((i-(nx-1)/2)*w/nx)
            for z in (1.992,6.267,10.694,14.206,16.977):
                grid(k,1.797,1.943 if z<15 else 1.371,z,.143,2,3,'sash','windowGrey')
        for d in (3.614,15.441):g.b(0,.162,d,w,.318,.173,'stoneWindow','Course')
    for j in range(3):
        g=Face(104.733,33.575+j*6.837)
        g.b(0,0,18.94,11.094,4.633,1.101,'lead','Plant screen')
        for i in range(4):cyl('Air handling',g.p((i-1.5)*2.413,0,19.467),.982,.243,'aluminiumPewter',11)
    camera(596,'MRC • entrance court',(76.776,48.119,1.681),(94.109,40.76,8.101),18.4)
def gardens():
    group(C+'Medawar Gardens')
    p=[(126.779,47.912),(120.058,49.136),(113.844,50.116),(113.501,54.785),(113.521,56.788),(118.018,56.787),(118.048,64.076),(134.183,63.209),(133.993,57.954),(133.948,57.119),(133.137,55.95),(132.699,46.857),(129.074,47.447)]
    prism('Garden',p,-.162,.027,'aggregate')
    for b in ((126.491,50.618,1.163,92),(131.761,49.955,.832,166),(121.884,59.676,1.611,872),(130.066,61.332,1.5,167)):
        green(*b)
    for x,X,y,Y in ((114.281,124.385,50.533,54.188),(118.781,127.846,56.982,63.28),(131.28,132.641,48.126,53.976),(129.119,133.472,58.232,62.772)):
        block('Raised bed',x,X,y,Y,.011,.269,'stockBlue')
        block('Soil',x+.129,X-.129,y+.129,Y-.129,.26,.302,'oakEspresso')
        r=Random(round(x*41))
        for j in range(round((X-x)*(Y-y)*.968)):
            u=r.uniform(x+.221,X-.223);v=r.uniform(y+.212,Y-.212)
            a=r.uniform(.451,1.217)
            put('SQ • crown sprig',u,v,.281,r.random()*tau,(1.3,1.129,a))
    for k in (-1,1):
        q=Face(128.151+2.237*k,53.091,k*-pi/2)
        snap(q,'SQ • planter',0,0,.022)
    g=Face(122.557,54.526,pi)
    for j in range(2):
        q=g.offset(4.892*j)
        for u in (-1,1):
            q.b(.699*u,0,.232,.069,.563,.413,'iron','Bench leg')
        for k in range(4):
            q.b(0,(k-1.5)*.117,.465,1.932,.104,.052,'oakMid','Seat slat')
            q.b(0,-.211-k*.037,.608+k*.094,1.932,.063,.082,'oakMid','Back')
    # The narrow dog-leg runs on the north side of the Medawar range.
    q,w=line((151.939,42.482),(128.642,46.593))
    q.b(0,0,-.037,w,1.219,.141,'step','Setts')
    for i in range(5):
        u=(i-2)*4.737
        walllight(q,u,-.718,2.387)
        area('Garden • passage lamps',q.p(u,-.443,2.289),27,.224,.163,q.p(u,.312,.489),(1,.771,.492))
    area('Pewterers • soffit',K.p(0,-.047,3.104),31,.175,.149,K.p(.184,-1.047,.628),(1,.779,.511))
    camera(597,'Medawar Gardens • the covered passage',(146.618,22.128,1.644),(145.217,29.641,2.574),23)
    route('Medawar • the passage to Henry Morley',[at(x,y,z)for x,y,z in (
        (149.436,17.662,.043),(148.312,23.566,.043),(148.431,26.581,.035),(148.704,28.442,.066),(151.239,41.104,.068),(151.358,41.973,.047),(151.137,42.414,.037),(150.116,42.677,.037),(130.643,46.287,.037),(129.54,46.482,.037),(129.083,46.747,.073),(129.075,47.142,.222),(129.139,47.671,.222),(129.27,48.025,.121),(129.361,48.249,.03),(129.53,53.569,.03),(129.719,55.224,.03),(131.149,56.093,.03),(132.817,56.58,.03),(133.515,56.643,.123),(134.321,56.532,.506),(137.949,56.919,.503),(141.271,56.116,.503),(150.589,55.253,.519),(153.552,54.959,.519))])
def build():
    medawar_mass();medawar_entry();lankester();gate();morley();mrc();gardens();court()
def court():
    """An open paved court, following the arc of OSM 849005542."""
    group(C+'Huxley Court • crescent paving')
    block('Gordon walk',69.421,72.47,-3.094,57.713,-.098,.017,'paving')
    for i in range(75):
        box('Joint',(70.994,-2.682+i*.791,.019),(2.972,.009,.004),'stoneDamp')
    verts=[(77.389,38.53),(67.386,38.456),(67.328,56.693),(73.482,58.41),(76.552,56.652),(79.641,56.283),(84.871,56.093),(87.687,56.331),(95.522,56.523),(95.582,54.105),(95.679,43.999),(92.724,43.873),(92.687,40.739),(92.677,38.276),(89.808,38.552),(87.097,38.545)]
    prism('MRC apron',verts,-.087,.024,'sidewalk')
    cx=81.919;cy=46.756
    cyl('Circular space',(cx,cy,-.046),9.626,.154,'paving',64)
    r=Random(1969)
    for ring0,material in ((9.541,'stoneClay'),(9.281,'stoneWindow'),(8.992,'stoneClay'),(4.009,'stoneDamp')):
        for j in range(74):
            a=(.5+j)*tau/74
            box('Arc',(cx+ring0*cos(a),cy+ring0*sin(a),.021),(ring0*.084,.119,.028),'granite' if r.random()<.16 else material,a+pi/2)
    # Recessed line of setts and a concrete path to the rear of the MRC.
    p,d=line((87.649,54.677),(116.343,55.878))
    p.b(0,0,-.047,d,1.477,.138,'paving','Garden connection')
    for j in range(39):p.b((j-19)*.733,0,.023,.009,1.456,.004,'stoneDamp','Joint')
    for i in range(2):
        p=Face(92.183,47.088+4.97*i,-pi/2)
        for j in (-1,1):
            snap(p,'SQ • planter',1.621*j,0,.03)
            for s in (-1,1):
                p.b(j*.685,s*.194,.246,.077,.079,.412,'ironInk','Bench frame')
            p.rod((.689*j,-.217,.209),(.689*j,-.308,.891),.023,'iron')
            p.rod((.689*j,-.152,.687),(.689*j,.176,.686),.026,'iron')
            p.rod((.689*j,.175,.434),(.689*j,.175,.68),.025,'iron')
        for j in range(5):
            p.b(0,(j-2)*.084,.467,1.916,.078,.048,'oakMid','Seat slat')
            p.b(0,-.265-j*.015,.611+j*.081,1.916,.037,.072,'oakMid','Seat back')
    p=Face(74.467,38.679,pi)
    p.b(0,.062,1.003,.778,.147,1.946,'msCard','Campus directory')
    for j,s in enumerate(('Huxley Court','MRC  Building','Medawar Gardens','Gordon Square')):
        tone(p,s,.004,.139,1.558-j*.181,.069 if j else .102,'sash')
    tone(p,'UCL',.158,.142,.419,.16,'sash')
    p.b(0,.139,1.479,.761,.008,.022,'msGarden','Strip')
    route('Huxley Court • South Quad to the MRC',[at(x,y,.03)for x,y in ((71.348,-6.166),(71.24,-1.485),(71.18,10.363),(71.201,19.408),(71.241,28.811),(71.09,37.552),(71.238,39.618),(72.46,43.361),(76.501,46.523),(82.681,46.216),(86.993,44.172),(89.821,42.22),(90.641,41.142),(90.932,40.631))])
    route('Huxley Court • MRC and the garden gate',[at(x,y,.03)for x,y in ((76.833,46.376),(82.396,46.383),(85.919,48.652),(87.64,52.791),(88.964,54.506),(91.269,54.872),(111.019,55.657),(116.346,55.854),(118.982,55.749),(127.483,55.278),(128.43,55.229),(129.199,54.952),(129.463,54.338),(129.489,51.713),(129.346,49.663))])
