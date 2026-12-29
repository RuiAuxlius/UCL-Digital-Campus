"""Corfiato's Roberts tower, and the much later Engineering Front Building.
Front doors face Malet Place, long visor and student café face Torrington Place.
"""
from eng_lib import *
import eng_room as LT
E=ZONE+'Engineering Front Building / '
T=ZONE+'Roberts tower / '
X=222.84;B=-25.534
R=Random(1961)
def tower():
    group(T+'Grey stock and fins')
    # Bearings of the original envelope return to the wing at the Gower end.
    p=WAYS[802236338]['xy']
    prism('Roberts tower above the lecture hall',p,9.52,38.166,'stockHearth')
    prism('Roof terrace',p,38.17,38.31,'lead')
    block('Below teaching room',204.14,220.856,-53.86,-12.227,-.185,3.776,'stockSoot')
    block('West rooms',204.092,220.879,-54.124,-28.354,3.76,9.622,'stockHearth')
    block('North wall',204.098,205.776,-28.554,-12.148,3.76,9.61,'stockHearth')
    block('Spine',214.964,220.942,-29.215,-16.332,3.704,9.579,'stockHearth')
    block('Parapet',205.717,221.086,-13.579,-12.159,3.737,9.578,'stockHearth')
    block('Service deck',205.71,221.066,-16.288,-13.308,7.005,9.579,'stockHearth')
    block('Return',205.766,208.459,-16.201,-13.312,3.68,7.198,'stockHearth')
    for m in ('windowGrey','darkglass','windowAmber','glowCurtain'):
        with kit('Tower light '+m):
            f=Face(0,0)
            f.b(0,.023,0,1.948,.042,1.982,m,'Vision light')
            relief(f,0,.129,0,2.049,2.112,'stoneDoll',.091,.259,'Portland reveal')
            relief(f,0,.078,0,1.832,1.895,'aluminiumNight',.054,.052)
            f.b(0,.133,-.985,2.101,.357,.063,'pale','Stone sill')
            f.b(0,.069,-.503,1.853,.036,.064,'engRubber','Transom')
            if m!='darkglass':
                for j in range(4 if m=='windowGrey' else 11):f.b(0,.053,.822-.076*j,1.791,.018,.036,'metalOld','Horizontal blind')
    for a,b,s in [((220.64,-54.31),(221.17,-12.175),1),((204.115,-12.102),(203.649,-54.227),-1)]:
        f,w=line(a,b)
        # Nine principal bays per elevation, a narrow band of stair windows at each end.
        for i in range(10):
            u=(i-4.5)*3.653
            for j in range(10):
                z=.11+j*3.812
                if s>0 and j<2:continue
                x,y,_=f.p(u,0,z)
                if s<0 and j<3:f.b(u,-.067,z+1.89,3.663,.432,3.814,'stockHearth','Tower skin')
                f.b(u,.113,z+1.896,.437,.332,3.79,'stoneDoll','Structural rib')
                f.b(u,.328,z+1.878,.172,.133,3.794,'trim','Projecting fillet')
                if i!=9:
                    m=R.choices(('windowGrey','darkglass','windowAmber','glowCurtain'),(5,5,2,1))[0]
                    snap(f,'Tower light '+m,u+1.823,.002,z+2.01)
            f.b(u,.285,37.769,.565,.399,.282,'stone','Capital')
            for o in (-.144,0,.144):f.b(u+o,.372,37.598,.089,.256,.246,'stoneDoll','Capital fluting')
        for i in (-1,1):
            u=i*18.883
            f.b(u,-.272,23.189,4.81,.541,29.853,'stockHearth','End return') if s==1 else None
            for j in range(10):
                if s==1 and j<2:continue
                z=1.99+3.812*j
                f.b(u,.038,z,1.134,.103,1.686,'glass','Stair window')
                relief(f,u,.101,z,1.258,1.764,'sash')
                f.b(u,.098,z-.345,1.127,.072,.063,'sash','Transom')
        f.b(0,.218,38.186,w+.38,.677,.161,'stoneDoll','String course')
        f.b(0,.183,38.408,w+.173,.546,.24,'trim','Coping')
    for a,b,side in [((221.17,-12.175),(204.115,-12.102),1),((203.649,-54.227),(220.643,-54.31),-1)]:
        f,w=line(a,b)
        f.l(0,-.196,-.082,38.17,w,.416,'stockHearth','End gable')
        for i in range(1 if side>0 else 4):
            x=-3.57 if side>0 else (i-1.5)*3.653
            for j in range(10):
                z=1.933+3.822*j
                f.b(x,.028,z,1.133,.047,1.737,'darkglass','Stair light')
                relief(f,x,.079,z,1.368,1.962,'stockGold',.122,.163)
                f.b(x,.072,z-.193,1.164,.053,.061,'lead','Rail')
        f.b(0,.2,38.268,w+.381,.681,.316,'stoneDoll','String course')
        if side==1:
            for u in (-5.813,-1.624,4.867):
                f.rod((u,.137,.06),(u,.137,38.155),.057,'iron')
                for i in range(16):f.b(u,.11,.5+2.33*i,.195,.201,.063,'steel','Pipe clip')
            f.b(.873,.081,1.473,2.675,.133,2.946,'lead','Utility door')
            for i in range(24):f.b(.873,.158,.139+i*.111,2.526,.082,.036,'iron','Vent')
            f.b(.873,.109,3.157,3.16,.636,.221,'concreteFine','Lintel')
            f.b(-2.215,.098,1.787,1.255,.093,1.113,'engSlate','Directions')
            for j,(t,r) in enumerate([('UCL',.238),('Engineering',.143),('Reception  <',.129)]):
                tone(f,t,-2.219,.146,2.084-.279*j,r,'inkwhite')
            for u in (3.121,6.727):
                f.b(u,.066,.592,1.694,.091,.88,'iron','Air intake')
                for j in range(8):f.b(u,.128,.22+.104*j,1.631,.086,.038,'steel','Blade')
    group(T+'Recessed upper deck and roof')
    box('Roof rooms',(212.429,-33.022,39.837),(15.581,40.761,3.011),'stockHearth')
    for s in (-1,1):
        f=Face(212.429+s*7.788,-33.022,s*pi/2)
        f.l(0,.096,39.073,40.957,40.354,.158,'glass','Ribbon windows')
        for i in range(29):f.b(1.428*(i-14),.233,40.005,.087,.156,1.948,'sash','Frame')
        for j in range(9):f.b((j-4)*4.579,.51,39.992,.105,1.152,2.988,'stockUmber','Pier')
    box('Cantilever',(212.438,-33.078,41.359),(18.54,43.845,.262),'stoneDamp')
    box('Mansard',(212.427,-33.037,42.349),(15.004,40.039,1.762),'lead')
    for s in (-1,1):
        for i in range(58):
            box('Standing seam',(212.427+s*7.54,-52.757+i*.694,42.35),(.114,.071,1.757),'steel')
    for y in (-23.36,-42.773):plant(212.4,y,43.223,6.741,9.172,1.251)
def clay(f,w,z,h,nx=5,ny=9):
    f.b(0,-.067,z+h/2,w,.111,h,'mortar','Terracotta backing')
    for i in range(nx):
        for j in range(ny):
            f.b(w*((i+.5)/nx-.5),.034,z+h*(j+.5)/ny,w/nx-.013,.107,h/ny-.015,
                R.choices(('clayA','clayB','clayC','clayD','clayE'),(6,9,4,2,2))[0],'Fired clay module',.005)
def curtain(f,w,z,h,n,glass='clearPane',bars=True):
    for i in range(n):
        u=w*((i+.5)/n-.5)
        m=glass if glass else R.choices(('windowGrey','glass','darkglass','glowCurtain'),(5,6,4,2))[0]
        f.b(u,-.008,z+h*.5,w/n-.027,.036,h-.026,m,'Full-height glazing')
        if not glass and i%4==1:
            for j in range(6+i%7):f.b(u,.016,z+h-.234-j*.082,w/n-.096,.027,.036,'metalOld','Blind')
    for k in range(n+1):f.b(w*(k/n-.5),.017,z+h*.5,.066,.187,h,'aluminiumNight','Mullion')
    for Z in ((z,z+h*.819,z+h) if bars else (z,z+h)):f.b(0,.091,Z,w+.044,.141,.07,'aluminiumNight','Transom')
def shell():
    group(E+'Fired clay and glazing')
    # Vertical structure left open behind the first two floors of the Malet Place lobby.
    block('Upper classroom floors',221.12,230.892,-43.858,-12.492,7.917,18.816,'aluminiumNight')
    block('Meeting rooms',225.462,235.944,-43.677,-17.321,U+.054,7.92,'wallIvory')
    for j in range(5):
        z=G+j*3.96
        H=3.96 if j<4 else 3.22
        q=Face(229.026,-12.294,pi)
        if j==0:
            curtain(q.offset(-4.407),6.688,z,H,4)
            curtain(q.offset(6.932),1.896,z,H,1)
            clay(q.offset(-.707),1.781,z,H,3,11)
            # Across x=222.13 .. 227.4 the lobby entrance comprises three door pairs.
            for i in range(3):
                u=3.341+(i-1)*1.79
                glazed(q.offset(u),1.64 if i==1 else 1.616,2.371,z,i==1)
            curtain(q.offset(3.347),5.348,z+2.477,H-2.477,3)
        else:
            clay(q.offset(.548),9.323,z,H,10,10)
            curtain(q.offset(-5.976),3.744,z,H,2,None if j>=2 else 'clearPane')
            curtain(q.offset(6.594),2.719,z,H,2,None if j>=2 else 'clearPane')
        x=236.726 if j<4 else 235.831
        q=Face(x,-28.189,pi/2)
        curtain(q,31.776,z,H,20,None if j in (1,3) else 'clearPane')
        if j: q.b(0,.145,z,31.864,.231,.324,'aluminiumNight','Floor line')
        else:
            q.l(0,-.07,z-.163,z+.57,31.788,.476,'clayA','Pavement plinth')
            for k in range(28):q.b((k-13.5)*1.132,.192,.305,1.121,.087,.529,'clayB','Clay panels')
            for u in (-11.876,11.734):
                tone(q,'UCL',u,.063,z+1.961,.719,'inkwhite')
                tone(q,'ENGINEERING',u,.063,z+1.407,.149,'inkwhite')
        q=Face(228.736,-44.053)
        clay(q.offset(.021),8.099,z,H,9,10)
        curtain(q.offset(-5.901),3.657,z,H,2,None if j>=2 else 'clearPane')
        curtain(q.offset(5.911),3.874,z,H,2,None if j>=2 else 'clearPane')
        if j==4:
            for y in (-12.307,-44.019):box('Return',(236.228,y,17.417),(.945,.193,3.18),'aluminiumNight')
    office()
    group(E+'Suspended terracotta sunbreakers')
    q=Face(236.726,-28.189,pi/2)
    # Tight spacing at floor zones and wide spacing at seated eye level. Modular slats on galvanized outriggers.
    with kit('Visor'):
        f=Face(0,0)
        for j in range(3):
            for i,a in enumerate((.026,.204,.389,.589,.801,1.043,1.359,1.734,2.139,2.546,2.908,3.193,3.423,3.628,3.807)):
                z=j*3.96+a
                f.b(0,0,z,2.642,.196,.108,'clayB' if i%4 else 'clayC','Extruded louvre',.007)
                for s in (-1,1):f.b(s*1.249,-.113,z,.096,.096,.108,'aluminiumNight','Fixing')
    for j in range(12):snap(q,'Visor',2.656*(j-5.5),.895,4.092)
    for k in range(7):
        u=(k-3)*5.311
        q.l(u,1.052,3.888,16.174,.109,.247,'aluminiumNight','Visor frame')
        for j in range(4):
            z=4.044+j*3.946
            q.b(u,.571,z,.117,1.284,.108,'aluminiumNight','Outrigger')
            q.rod((u,.13,z+.762),(u,1.038,z),.031,'steel')
        q.b(u,.237,19.205,.121,2.981,.158,'aluminiumNight','Projecting rafter')
        q.rod((u,-.858,19.443),(u,1.359,19.218),.029,'steel')
    for i in range(14):q.b(0,-1.096+i*.211,19.249,32.514,.064,.06,'lead','Sun blade')
    q.b(0,1.773,19.232,32.83,.157,.214,'aluminiumNight','Coping')
    q.b(0,.821,15.998,31.834,.042,.063,'brushedMetal','Balustrade')
    q.b(0,-.019,15.872,31.845,1.937,.138,'lead','Terrace')
    q.b(0,-1.23,19.033,32.354,1.617,.336,'lead','Roof edge')
    block('Flat roof',220.983,235.884,-44.13,-12.103,18.873,19.114,'lead')
    plant(228.64,-28.7,19.117,9.833,22.761,1.607)
    for sx in (221.608,235.14):
        for j in range(18):
            y=-43.012+j*1.734
            cyl('Railing',(sx,y,19.632),.029,1.146,'brushedMetal',6)
        for h in (19.682,20.198):
            beam('Handrail',(sx,-43.023,h),(sx,-13.507,h),.031,'brushedMetal')
    group(E+'Entrance canopy')
    q=Face(225.685,-12.278,pi)
    q.b(0,.798,3.176,7.152,2.089,.186,'aluminiumNight','Flat canopy')
    for j in range(7):q.b(j-3,.783,3.076,.069,1.815,.116,'engSlate','Rafter')
    for s in (-1,1):q.rod((s*2.433,1.649,3.246),(s*2.433,.017,4.314),.029,'aluminiumNight')
    q.b(0,1.855,3.136,7.239,.126,.329,'engSlate','Fascia')
    tone(q,'UCL   ENGINEERING',0,1.923,3.135,.178,'inkwhite')
    for s in (-1,1):
        cyl('Approach bollard',q.p(s*1.509,1.697,.491),.073,.979,'brushedMetal',12)
        cyl('Cap',q.p(s*1.509,1.697,.979),.084,.021,'steel',12)
    for x in (-1.794,0,1.794):sinklamp(*q.p(x,1.44,3.069))
def office():
    # Use two real glazed rooms so an interior camera can look BETWEEN the ceramic blades.
    # Room and furniture positions are illustrative. Grimshaw publishes both looks.
    group(E+'Torrington Place meeting rooms')
    for j in (2,4):
        z=G+j*3.96;h=3.784 if j==2 else 3.058
        X=236.701 if j==2 else 235.784
        block('Upper floor',230.851,X,-44.088,-12.246,z-.204,z,'carpetGrey')
        block('Office ceiling',230.851,X,-44.088,-12.246,z+h,z+h+.204,'plasterWhite')
        block('Backing',230.84,231.042,-44.088,-12.246,z,z+h,'plasterWhite')
        for k in range(6):
            y=-44.055+k*6.354
            block('Partition',231.04,X,y-.049,y+.038,z,z+h,'wallIvory')
            if k==5:continue
            y+=3.176
            for dx in (232.238,234.274):
                box('Office light',(dx,y,z+h-.072),(.125,3.375,.078),'opalGlow')
            box('Table',(233.636,y,z+.76),(1.135,3.311,.055),'oakLight',bevel=.014)
            for s in (-1,1):
                box('Leg',(233.636,y+s*1.296,z+.361),(.721,.064,.732),'brushedMetal')
                for m in (-1,0,1):
                    x=233.611+s*.957
                    box('Seat',(x,y+m*.928,z+.479),(.475,.487,.069),'fabricSmoke',bevel=.022)
                    box('Back',(x+s*.217,y+m*.928,z+.789),(.061,.476,.53),'fabricBluebell',bevel=.017)
                    cyl('Pedestal',(x,y+m*.928,z+.232),.035,.461,'brushedMetal',6)
                    cyl('Foot',(x,y+m*.928,z+.034),.212,.065,'engSlate',8)
            if j==2:
                box('Desk',(236.131,y-2.727,z+.749),(1.071,.747,.047),'oakLight',bevel=.011)
                for s in (-1,1):box('Desk end',(236.131+s*.473,y-2.727,z+.362),(.041,.651,.732),'aluminiumPewter')
                f=Face(236.13,y-2.772,pi)
                f.b(0,0,z+.799,.351,.244,.024,'brushedMetal','Laptop')
                f.b(0,-.109,z+.916,.356,.019,.231,'engRubber','Screen')
                f.b(0,-.096,z+.916,.332,.008,.206,'screenBlue','Desktop')
                for a in range(4):f.b(0,.027+a*.031,z+.814,.281,.019,.005,'engSlate','Keys')
                f.rod((-.343,0,z+.808),(-.343,0,z+1.148),.011,'brushedMetal',8)
                f.rod((-.343,0,z+1.148),(-.077,0,z+1.284),.011,'brushedMetal',8)
                cyl('Lamp base',f.p(-.343,0,z+.801),.099,.038,'aluminiumNight')
                cyl('Lamp shade',f.p(-.077,0,z+1.256),.127,.084,'aluminiumPewter',14,.056)
                cyl('Bulb',f.p(-.077,0,z+1.21),.096,.016,'opalWarm',14)
        area('Meeting room daylight',(233.677,-27.96,z+h-.408),124,3.942,4.776)
    block('Third floor',230.791,236.663,-44.011,-12.382,11.856,15.709,'engSlate')
def staircase():
    group(E+'Twin flights and the bridge')
    # Ground +0.028, 24 equal risers, an intermediate platform 1.29m long.
    # Stair width and position scaled from Grimshaw photographs and AccessAble.
    for k in range(2):
        y0=B+k*4.95;z0=G+k*1.98
        for i in range(12):
            y=y0+(i+.5)*.305;z=z0+.165*(i+1)
            box('Tread',(X,y,z-.036),(1.979,.309,.072),'concreteFine',bevel=.006)
            box('Riser',(X,y-.123,z-.089),(1.982,.053,.173),'aluminiumPewter')
            box('Anti-slip',(X,y-.121,z+.002),(1.961,.049,.005),'lead')
            for a in range(3):box('Groove',(X,y-.103+a*.015,z+.005),(1.962,.006,.003),'brushedMetal')
        for s in (-1,1):
            f=Face(X+s*.973,y0,pi/2)
            def run(lo,hi,t,d,mat):
                f.poly([(0,z0+lo),(3.661,z0+1.98+lo),(3.661,z0+1.98+hi),(0,z0+hi)],t,t+d,mat,'Stringer')
            run(-.175,.062,-.051,.113,'aluminiumPewter')
            run(.168,.927,-.011,.029,'steel')
            for i in range(4):
                f.b(1.22*i,0,z0+.481+.66*i,.066,.069,1.042,'aluminiumPewter','Stanchion')
                f.rod((i*1.22,0,z0+.971+.66*i),(i*1.22,-s*.086,z0+1.045+.66*i),.017,'steel')
            f.rod((0,-s*.086,z0+1.045),(3.66,-s*.086,z0+3.025),.029,'brushedMetal',10)
            for i in range(11):
                h=.183+i*.072
                f.rod((0,s*.026,z0+h),(3.66,s*.026,z0+h+1.98),.006,'aluminiumPewter',4)
            if not k:
                f.b(4.305,0,z0+2.529,1.285,.04,.753,'steel','Perforated guard')
                f.rod((3.66,-s*.086,z0+3.025),(4.95,-s*.086,z0+3.025),.029,'brushedMetal',10)
            else:
                f.rod((3.66,-s*.086,z0+3.025),(4.046,-s*.086,z0+3.025),.029,'brushedMetal',10)
    block('Half landing',X-1.044,X+1.044,B+3.656,B+4.956,G+1.817,G+1.98,'terrazzo')
    for s in (-1,1):
        for j in range(5):box('Contrast strip',(X,B+3.743+s*.012+j*.037,G+1.984),(1.858,.013,.006),'brushedMetal')
    tiles(221.058,225.575,B+8.61,-12.408,U)
    tiles(224.711,225.629,-42.467,B+8.61,U)
    for side in (-1,1):
        x=X+side*1.422
        block('Landing extension',x-.421,x+.421,-17.589,-16.924,U-.189,U,'terrazzo')
    # Open two-storey void and the original exposed brick north side of the slot.
    for i in range(8):
        y=-41.323+i*3.638
        f=Face(221.063,y,pi/2)
        if i==7:
            f.l(0,-.127,G,U-.211,3.661,.298,'stockHearth','Wall')
            f.l(0,-.136,U+2.533,7.917,3.656,.344,'stockHearth','Portal')
            for s in (-1,1):
                f.l(.862+s*1.057,.086,U,U+2.694,.132,.332,'pale','Jamb')
            f.b(.862,.188,U+2.61,2.241,.411,.18,'trim','Lintel')
            f.b(.863,.123,U+2.976,2.11,.091,.43,'engSlate','Direction')
            tone(f,'106   Lecture Theatre',.863,.174,U+2.976,.131,'inkwhite')
        else:
            f.l(0,-.148,G,7.96,3.683,.323,'stockHearth','Original brickwork')
            for j in range(2):
                z=G+j*3.96
                if j==0:
                    f.b(0,.095,z+1.414,2.102,.115,2.827,'wallIvory','Inset panel')
                    relief(f,0,.191,z+1.448,2.261,2.924,'stone',.121,.158,'Reveals')
                    if i in (0,2,4):
                        f.b(0,.167,z+1.152,1.576,.091,2.297,'oakMid','Side door')
                        f.b(-.409,.218,z+1.434,.262,.025,.943,'darkglass','Vision panel')
                        f.b(0,.227,z+2.499,.764,.023,.223,'engSlate','Room plaque')
                        tone(f,['G06    Lecture Theatre','G12','G15'][i//2],0,.242,z+2.504,.064,'inkwhite')
                else:
                    f.b(0,.078,z+2.105,1.975,.141,1.969,'darkglass','Old tower light')
                    relief(f,0,.166,z+2.105,2.128,2.093,'stone',.085,.224)
                    for h in range(16):f.b(0,.151,z+2.984-h*.11,1.857,.033,.036,'lead','Slat')
        y+=1.818
        box('Stone pilaster',(221.294,y,3.967),(.477,.392,7.936),'stone')
        box('Projecting rib',(221.53,y,3.994),(.133,.149,7.969),'trim')
        for j in range(6):box('Course',(221.525,y,.47+j*1.202),(.041,.4,.018),'stoneDamp')
        x=221.724
        cyl('Up-down light',(x,y,3.036),.117,.455,'engRubber',16)
        for s in (-1,1):cyl('Beam',(x,y,3.036+s*.231),.084,.018,'opalGlow',14)
        if i<6:
            area('Pilaster wash',(x+.066,y,2.755),11,.26,.21,(x-.464,y,.67))
            area('Pier light',(x+.043,y,3.337),12,.26,.21,(x-.377,y,5.241))
    # Last bay and crosswall either side of theatre link.
    block('Reveal',220.871,221.146,-14.067,-12.166,G,7.96,'stockHearth')
    block('Roberts reveal',220.889,221.142,-17.791,-16.058,U,7.96,'stockHearth')
    block('Void at old wall',220.876,221.116,-44.06,-43.119,G,7.96,'stockHearth')
    for i in range(5):
        y=-41.968+5.373*i
        f=Face(224.713,y,pi/2)
        for side in (-1,1):
            f.poly([(-.205,0),(.204,0),(1.375,7.971),(.96,7.971)],side*.146-.023,side*.146+.023,'aluminiumPewter','Raking strut')
        f.poly([(-.205,0),(.204,0),(1.375,7.971),(.96,7.971)],-.017,.017,'aluminiumPewter','Web')
        f.b(.494,0,U-.134,.573,.419,.482,'lead','Connection')
        if i in (2,3):
            for s in (-1,1):
                f.rod((3.234,0,4.139),(3.234+2.585*s,0,7.776),.023,'steel',8)
    box('Bridge edge',(224.766,-29.422,U-.184),(.23,25.11,.426),'aluminiumPewter')
    for j in range(17):
        y=-41.901+j*1.552
        box('Post',(224.795,y,U+.502),(.071,.069,1.058),'aluminiumPewter')
        if j<16:
            box('Mesh',(224.771,y+.771,U+.507),(.029,1.477,.828),'steel')
            for k in range(6):box('Joint',(224.749,y+.771,U+.138+k*.135),(.021,1.474,.012),'lead')
    beam('Handrail',(224.776,-41.971,U+1.065),(224.776,-16.973,U+1.065),.043,'brushedMetal')
    with kit('Slot ceiling'):
        box('Ceiling tile',(0,0,0),(.866,.886,.051),'plasterWhite')
        vs=[];fs=[]
        for a in range(10):
            for b in range(9):
                x=(a-4.5)*.077;y=(b-4)*.089;n=len(vs)
                vs.extend([(x+dx,y+dy,-.0268) for dx,dy in ((-.011,-.012),(.011,-.012),(.011,.012),(-.011,.012))])
                fs.append((n+3,n+2,n+1,n))
        mesh('Acoustic perforations',vs,fs,'stoneDamp')
    for i in range(4):
        for j in range(35):
            put('Slot ceiling',221.737+i*.87,-43.463+j*.891,7.901)
    area('Western end of the slot',(222.962,-43.513,4.108),227,2.593,5.984,(223.,-34.412,2.481),(.85,.936,1.))
    for y in (-38.543,-31.991,-25.291,-18.947,-14.267):
        sinklamp(222.889,y,7.869,.157)
        area('Bridge top light',(223.116,y,7.683),103,2.661,4.197)
    for x in (222.173,223.648):
        box('Ceiling seam',(x,-28.267,7.903),(.016,30.969,.036),'steel')
    # Landing front edge remains free of a gate or balustrade across the walking path.
    f=Face(222.93,-12.55)
    f.b(0,0,U+1.396,2.313,.034,.042,'aluminiumNight','Landing rail')
def motif(f,u,t,z,r,m='engMustard'):
    f.poly([(u-r,z),(u,z-r),(u+r,z),(u,z+r)],t,t+.012,m,'Enamel lozenge')
    for s in (-1,1):
        for k in (-.5,0,.5):
            f.rod((u-r*(.5+k),t+.015,z-s*r*(.5-k)),(u+r*(.5-k),t+.015,z+s*r*(.5+k)),.005,'inkwhite',4)
def lobby():
    group(E+'Faculty foyer')
    tiles(221.064,236.677,-43.91,-12.294,G)
    # Main path x=225.685, inner pair x=225.794. Reception sits on the right as seen from Malet Place.
    block('First floor',224.711,236.677,-44.043,-12.388,U-.46,U,'wallIvory')
    block('Foyer ceiling',221.19,224.714,-16.925,-12.389,U-.46,U-.21,'wallIvory')
    block('Mat',223.036,228.329,-16.058,-12.485,G+.001,G+.009,'engSlate')
    f=Face(223.231,-15.399,pi/2)
    f.b(0,0,.512,2.335,.572,.969,'engRubber','Reception counter',.014)
    f.b(0,.01,1.06,2.39,.63,.133,'oakLight','Counter cap',.019)
    f.b(1.419,0,.364,.563,.568,.691,'engSlate','Accessible counter')
    f.b(1.431,.01,.74,.594,.636,.059,'oakLight','Countertop',.011)
    tone(f,'UCL',.676,.293,.861,.188,'brushedMetal')
    tone(f,'FACULTY OF ENGINEERING',0,.293,.599,.114,'brushedMetal')
    monitor(f.offset(0,-.541,pi),0,0,.743,.468)
    f=Face(221.13,-15.258,pi/2)
    boss(f,0,.393,2.884,.265,.108,'brushedMetal',18)
    boss(f,0,.401,2.884,.24,.016,'sash',24)
    for i in range(12):
        a=i*pi/6
        f.rod((.185*cos(a),.423,2.884+.185*sin(a)),(.225*cos(a),.423,2.884+.225*sin(a)),.007,'engSlate',4)
    for x,z in ((.063,.153),(-.105,.034)):f.rod((0,.423,2.884),(x,.423,2.884+z),.011)
    f=Face(225.785,-18.176,pi)
    for u in (0,-1.868):
        q=f.offset(u)
        opened=u==0
        glazed(q,1.704,2.429,G,opened)
        if not opened:
            for side in (-1,1):motif(q,side*.419,.035,1.28,.38,'engSunset' if side<0 else 'engMustard')
    f.b(-.91,0,3.031,3.737,.126,1.025,'wallIvory','Header')
    f.b(-.931,.091,2.806,2.731,.059,.338,'engSlate','Café sign')
    tone(f,'Engineering Café    /    Lecture Theatres',-.931,.129,2.806,.107,'inkwhite')
    cleanwall(Face(223.021,-18.166,pi),3.718,G,3.524)
    cleanwall(Face(232.614,-18.166,pi),8.119,G,3.524)
    f=Face(230.185,-18.079,pi)
    for j,s in enumerate(('UCL  ENGINEERING','Roberts Building','Engineering Front Building')):
        tone(f,s,0,.008,2.304-j*.269,.173 if j==0 else .138,'engSlate')
    for i in range(5):
        for j in range(3):motif(f,-3.201-.61*i,.009,1.197+.61*j,.289,('engLake','engMustard','engSunset','engSlate')[(2*i+j)%4])
    # Lightweight exhibition framing and a pedagogical truss model.
    f=Face(231.711,-14.589,pi)
    f.b(0,0,.436,2.852,.723,.802,'engSlate','Display plinth',.013)
    f.b(0,0,.855,2.886,.745,.054,'plasterWhite','Display top')
    for s in (-1,1):
        for i in range(6):
            x=(i-3)*.426
            for a,b in [((x,.98),(x+.213,1.54)),((x+.213,1.54),(x+.426,.98)),((x,.98),(x+.426,.98))]:
                f.rod((a[0],s*.255,a[1]),(b[0],s*.255,b[1]),.019,'engMustard')
        f.rod((-1.065,s*.255,1.54),(1.065,s*.255,1.54),.022,'engMustard')
        for i in range(6):
            x=(i-2.5)*.426
            f.rod((x,s*.255,1.54),(x,-s*.255,1.54),.014,'brushedMetal',5)
    for i in range(3):f.b((i-1)*1.01,0,.948,.121,.615,.146,'concreteFine','Abutment')
    tone(f,'STRUCTURAL ENGINEERING',0,.368,.602,.11,'inkwhite')
    for x in (222.569,225.949,229.439,233.433,235.982):
        for y in (-14.322,-16.833):sinklamp(x,y,U-.484,.126)
    for x in (223.26,228.376,233.347):
        area('Entrance daylight',(x,-15.487,3.42),101,3.589,3.626)
def canteen():
    group(E+'Engineering Café')
    # White laminate benches, welded trim, and low bins line the curtain wall.
    for mat in ('metallicBlue','engSunset','engLime','engSlate'):
        with kit('Refectory '+mat):
            for s in (-1,1):
                for r in (-1,1):
                    for x in (.346,.796):
                        box('Welded leg',(s*x,r*.839,.231),(.03,.033,.419),mat)
                    box('Welded leg',(s*.346,r*.839,.529),(.032,.033,.444),mat)
                    box('Stretcher',(s*.565,r*.839,.065),(.455,.036,.042),mat)
                box('Bench',(s*.598,0,.456),(.385,1.838,.036),'wallIvory',bevel=.009)
                box('Bench lip',(s*.598,0,.421),(.391,1.844,.037),mat,bevel=.004)
            box('Table top',(0,0,.771),(.778,1.849,.039),'plasterWhite',bevel=.006)
            box('Table trim',(0,0,.726),(.792,1.862,.054),mat,bevel=.005)
    for i in range(4):
        x=236.148;y=-26.663-2.347*i
        f=Face(x,y,-pi/2)
        f.b(0,0,1.103,2.31,.624,.057,'engMustard','High table',.008)
        for side in (-1,1):
            f.b(side*1.104,0,.574,.064,.629,1.08,'engMustard','End panel',.01)
            a=side*.537
            f.b(a,.575,.707,.337,.324,.046,'engRubber','Bar stool',.014)
            f.b(a,.753,.875,.339,.024,.357,'engRubber','Backrest',.011)
            for sign in (-1,1):
                f.b(a+sign*.157,.574,.058,.018,.309,.02,'brushedMetal','Sled')
                for yy in (.429,.722):f.b(a+sign*.157,yy,.385,.018,.019,.659,'brushedMetal','Stool leg')
            f.b(a,.434,.33,.326,.019,.019,'brushedMetal','Footrest')
    for i in range(3):
        for j in range(4):
            x=228.29+2.883*i;y=-21.033-j*3.01
            if i==2 and j<2:continue
            mat=('metallicBlue','engSunset','engLime','engSlate')[(i+3*j)%4]
            put('Refectory '+mat,x,y,G,0)
            if j in (1,3):
                box('Magazine',(x-.041,y+.4,.835),(.231,.278,.032),'engLake',.36)
                cyl('Coffee cup',(x-.219,y-.333,.884),.043,.124,'engRubber',12,.053)
                cyl('Lid',(x-.219,y-.333,.951),.057,.011,'sash',12)
    f=Face(236.012,-21.934,-pi/2)
    for j in range(3):
        u=(j-1)*1.555
        f.b(u,0,.921,1.517,.704,1.786,'aluminiumPewter','Refrigerated cabinet',.009)
        f.b(u,.409,1.061,1.46,.163,1.42,'engRubber','Display backing')
        for k in range(4):
            z=.342+.343*k
            f.b(u,.653,z,1.462,.338,.026,'brushedMetal','Rack')
            f.b(u,.821,z+.028,1.464,.026,.061,'gIvory','Prices')
            f.b(u,.715,z+.287,1.456,.038,.014,'opalWarm','Cabinet light')
            for a in range(9):
                x=u+(a-4)*.147
                m=R.choice(('gSky','gScarlet','gWine','gFern','gIndigo','gPeacock','engMustard'))
                if j!=1:
                    f.poly([(x-.046,z+.051),(x+.082,z+.051),(x-.046,z+.224)],.519,.743,m,'Sandwiches')
                    f.b(x,.746,z+.087,.088,.011,.048,'sash','Label')
                else:
                    cyl('Can',f.p(x,.711,z+.121),.047,.221,m,8)
                    cyl('Top',f.p(x,.711,z+.235),.046,.009,'brushedMetal',8)
                    cyl('Band',f.p(x,.711,z+.143),.048,.048,'wallIvory',8)
        f.b(u,.683,1.812,1.529,.372,.154,'engSlate','Header')
        tone(f,['Sandwiches','Cold drinks','Snacks'][j],u,.876,1.813,.121,'inkwhite')
        f.b(u,.675,.173,1.539,.359,.292,'lead','Bottom tray')
    # Servery on the western side of the café, leaving the stair and corridor open.
    f=Face(231.173,-35.25,pi)
    for j in range(6):
        u=(j-2.5)*1.332
        cabinet(f,u,0,G,1.329,.97,.789,'oakLight','wallIvory',2)
        cabinet(f,u,-2.879,G,1.329,.94,.651,'engSlate','brushedMetal',2)
        if j<2:
            f.b(u,0,1.318,1.316,.716,.634,'clearPane','Food cover')
            for k in range(3):
                f.b(u,0,1.018+.206*k,1.291,.701,.029,'brushedMetal','Tray')
                for i in range(6):cyl('Pastry',f.p(u-.513+i*.203,.114,1.072+.206*k),.076,.071,'gBiscuit',8,.089)
        if j==3:
            monitor(f.offset(u,0,pi),0,0,1.012,.345)
        if j==5:
            f.b(u,0,1.378,.901,.549,.733,'engRubber','Espresso machine',.016)
            f.b(u,.312,1.493,.944,.114,.284,'brushedMetal','Espresso fascia')
            for i in range(3):
                x=u+(i-1)*.241
                boss(f,x,.386,1.504,.069,.042,'engRubber')
                f.b(x,.26,1.307,.03,.234,.106,'lead','Coffee spout')
                for m in range(4):cyl('Cup',f.p(x,.16,1.778+.059*m),.051,.064,'sash',10,.048)
    for x in (-2.504,-.101,2.391):
        f.b(x,0,2.76,2.117,.111,.996,'engRubber','Menu',.018)
        f.b(x,.062,2.76,2.047,.016,.933,'engLake','Menu background')
        tone(f,'Engineering Café',x,.079,3.059,.154,'inkwhite')
        for k,s in enumerate(('Coffee    /    Tea','Cold drinks','Pastries and cakes','Lunch')):
            tone(f,s,x,.078,2.883-.136*k,.088,'inkwhite')
        for i in (-1,1):f.rod((x+i*.815,0,3.229),(x+i*.815,0,3.555),.014,'engRubber')
    block('Back rooms',225.142,236.529,-43.903,-38.545,G,3.544,'wallIvory')
    for x in (226.333,229.475,232.728,235.921):
        for y in (-21.617,-27.754,-33.565,-39.841):
            box('Batten',(x,y,3.408),(.107,5.508,.143),'plasterWhite')
            box('Strip light',(x,y,3.331),(.084,5.411,.032),'opalGlow')
    for y in (-21.954,-27.749,-33.973):
        for x in (227.82,233.31):
            area('Café ambient',(x,y,3.111),149,4.22,4.064,color=(1,.955,.897))
    for i in range(4):
        y=-18.537-i*5.322
        box('Column',(235.838,y,1.778),(.281,.324,3.511),'plasterWhite')
        box('Plinth',(235.838,y,.142),(.31,.356,.211),'concreteFine')
    # Vertical return from lobby to café at the stair-side.
    block('Panel',221.205,224.719,-18.087,-17.901,G,1.321,'concreteFine')
    f=Face(221.216,-30.332,pi/2)
    for i in range(3):
        x=-6.858+i*3.637
        f.b(x,.317,1.413,.808,.164,.817,'engSlate','Direction')
        for j,name in enumerate(('Engineering','Café','Roberts   >')):tone(f,name,x,.405,1.598-.168*j,.09,'sash')
def shots():
    camera(200,'Grimshaw • Torrington Place',(260.626,-6.935,1.875),(230.773,-28.744,15.331),19)
    camera(201,'UCL Engineering • reception',(229.938,-7.548,1.721),(225.087,-12.929,2.005),21)
    camera(202,'Engineering Café • the student tables',(225.965,-19.653,1.672),(232.938,-28.391,1.285),23)
    camera(203,'EFB • original Roberts brick arcade',(222.511,-32.229,1.644),(222.967,-23.061,2.674),22)
    camera(204,'EFB • steel stair and double-height slot',(222.84,-16.005,U+1.512),(223.672,-23.684,2.552),20)
    camera(205,'Roberts • first floor wayfinding',(220.421,-15.074,U+1.618),(213.424,-15.348,U+1.546),22)
    camera(208,'Torrington Place • over the visor',(254.516,-22.923,20.93),(225.238,-33.591,15.189),20)
    camera(209,'Engineering • through the brise-soleil',(235.021,-29.297,9.37),(237.411,-30.736,8.966),25)
    import campus_api as api
    if 172 in api.CAMERAS:
        # The additional façade lies across the former isolated study viewpoint.
        api.CAMERAS[172].update(eye=[238.455,-33.26,2.081],target=[256.229,-40.876,8.441],lens=18)
    H=G+1.63
    p=[(230.5,-7.523,1.633),(227.19,-8.396,1.635),(225.756,-10.37,1.636),(225.68,-12.606,H),(225.74,-17.763,H),(225.74,-21.855,H),(225.782,-24.905,H),(225.431,-26.324,H),(224.305,-27.008,H),(223.401,-26.976,H),(222.84,-26.499,H)]
    # Twelve 165 mm risers at a 305 mm going, a landing and twelve more risers.
    for k in range(2):
        y=B+4.95*k;z=H+1.98*k
        p.extend([(X,y-.147,z),(X,y+3.509,z+1.98)])
    p.extend([(X,-15.798,U+1.63),(222.429,-15.134,U+1.63),(221.041,-15.028,U+1.63),(214.819,-15.034,U+1.63),(213.882,-15.253,U+1.63),(LT.P,-15.759,U+1.63),(LT.P,-16.954,U+1.63),(213.192,-17.162,U+1.63),(211.319,-17.522,U+1.63),(LT.C,-17.937,U+1.63),(LT.C,-19.006,U+1.63),(LT.C,-27.23,U+1.63+1.48),(LT.C,-27.64,U+1.63+1.48)])
    route('Engineering • Malet Place to Roberts 106',p)
    route('Engineering Café • between the benches',[(225.772,-14.644,H),(225.783,-18.871,H),(226.541,-19.389,H),(232.63,-19.319,H),(233.393,-19.789,H),(233.522,-22.691,H),(233.084,-23.321,H),(232.656,-23.898,H),(232.584,-31.583,H),(231.328,-32.996,H),(228.4,-33.053,H),(226.376,-32.683,H),(223.129,-32.404,H),(222.822,-31.683,H),(222.841,-27.036,H)])
def build():
    tower();shell();staircase();lobby();canteen();shots()
