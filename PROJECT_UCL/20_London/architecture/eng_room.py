"""Roberts 106. First floor 108 m² tiered theatre after UCL audit and AccessAble.
Exact room position within the tower and row counts are interpretations.
"""
from eng_lib import *
C=210.37;D=-16.28;P=213.54;Q=ZONE+'Roberts 106 / '
def chair_assets():
    for mat in ('fabricRoyal','fabricBluebell','fabricMidnight','fabricSmoke'):
        with kit('106 tip seat '+mat):
            for s in (-1,1):
                box('Hinge',(.220*s,-.155,.377),(.024,.098,.151),'engRubber',bevel=.006)
                beam('Hinge pin',(.219*s,-.157,.414),(.246*s,-.157,.414),.022,'brushedMetal',8)
                box('Arm tube',(.231*s,-.017,.488),(.021,.286,.022),'engRubber')
            box('Pressed base',(0,0,.411),(.465,.376,.04),'engSlate',bevel=.015)
            box('Seat pad',(0,0,.452),(.481,.381,.066),mat,bevel=.024)
            box('Seat back',(0,-.208,.729),(.484,.063,.568),mat,(.085,0,0),.023)
            box('Shell',(0,-.236,.647),(.469,.027,.341),'engRubber',(.085,0,0),.012)
            box('Back lip',(0,-.235,.989),(.476,.061,.053),mat,(.085,0,0),.015)
    with kit('106 tablet'):
        box('Laminate',(0,0,.756),(.529,.301,.023),'oakMid',bevel=.004)
        box('Writing board',(0,0,.769),(.528,.299,.006),'plasterWhite',bevel=.001)
        box('Power tray',(0,-.036,.635),(.529,.108,.146),'engRubber')
        box('Twin outlet',(0,-.095,.635),(.116,.011,.076),'brushedMetal',bevel=.004)
        for x in (-.026,.026):
            for dx,h in ((0,.017),(-.012,-.008),(.012,-.008)):
                box('Slot',(x+dx,-.101,.635+h),(.005,.003,.008),'engRubber')
        for y in (-.025,.119):
            box('Clip',(-.229,y,.775),(.031,.056,.017),'engRubber',bevel=.004)
        cyl('Floor port',(.123,-.038,.008),.078,.014,'engRubber',12)
    with kit('106 chair'):
        box('Seat',(0,0,.451),(.431,.431,.053),'fabricBluebell',bevel=.015)
        box('Backing',(0,-.201,.677),(.431,.047,.464),'fabricSmoke',(.103,0,0),.016)
        for a in (-1,1):
            for b in (-1,1):
                beam('Leg',(a*.205,b*.207,.013),(a*.162,b*.176,.435),.011,'brushedMetal',7)
def seating():
    group(Q+'Raked seating')
    chair_assets()
    rnd=Random(1006)
    # A continuous centre aisle. Desks span two/three seats each and share their end posts.
    for i in range(10):
        y=D-2.94-.858*i;z=U+.148*(i+1)
        block('Tier',C-4.5,C+4.5,y-.858,y,U-.029,z,'carpetWarm')
        block('Contrast strip',C-.614,C+.614,y-.047,y,z,z+.004,'brushedMetal')
        for s in (-1,1):
            for j in range(6):
                x=C+s*(.619+(j+.5)*.53)
                mat=rnd.choices(('fabricRoyal','fabricBluebell','fabricMidnight','fabricSmoke'),(39,26,17,18))[0]
                put('106 tip seat '+mat,x,y-.584,z)
                put('106 tablet',x,y-.169,z)
            for j in range(4):
                x=C+s*(.626+j*1.057)
                box('Shared leg',(x,y-.175,z+.378),(.037,.081,.744),'engRubber')
                box('Plate',(x,y-.169,z+.018),(.114,.262,.028),'engRubber',bevel=.004)
            if not i:
                box('Modesty apron',(C+2.207*s,y-.025,z+.396),(3.173,.036,.718),'wallIvory',bevel=.009)
    block('Back',C-4.5,C+4.5,D-12,D-11.52,U-.021,U+1.48,'carpetWarm')
    for s in (-1,1):
        for b in (1,2,3):
            y=D-3.42*b;f=Face(C+s*4.49,y,s*-pi/2)
            f.b(0,.025,U+3.561,3.361,.077,.789,'plasterWhite','Acoustic fabric',.009)
            for i in range(3):
                f.b(-1.372+i*1.345,.067,U+3.564,.006,.005,.764,'wallIvory','Fabric seam')
def technology():
    group(Q+'Teaching station')
    f=Face(C,D)
    f.b(0,.103,U+2.7,3.467,.048,2.537,'engRubber','Roll-down screen border')
    f.b(0,.129,U+2.7,3.30,.019,2.473,'plasterWhite','Projector screen')
    f.b(0,.201,U+1.369,4.487,.144,1.118,'brushedMetal','Sliding board')
    f.b(0,.289,U+1.369,4.424,.038,1.077,'plasterWhite','Writing surface')
    f.b(0,.325,U+.817,4.416,.147,.029,'brushedMetal','Chalk rail')
    for side in (-1,1):
        f.l(side*2.238,.173,U+.349,U+4.612,.072,.162,'brushedMetal','Guide track')
        f.b(side*2.08,.133,U+.289,.087,.181,.432,'engRubber','Foot bracket')
        f.b(side*2.86,.144,U+4.556,1.317,.114,.595,'concreteFine','Air register')
        for j in range(11):
            f.b(side*2.86,.207,U+4.309+.047*j,1.293,.046,.019,'lead','Slots')
        f.b(side*2.01,.226,U+3.558,.203,.227,.49,'lead','PA')
        for i in range(2):boss(f,side*2.01,.347,U+3.458+i*.222,.083,.02,'engRubber',10)
    f.b(0,.223,U+4.074,3.612,.214,.159,'wallIvory','Screen casing')
    # The projected foil is deliberately original, drawn as vector geometry.
    tone(f,'STRUCTURES     /     01',-.713,.143,U+3.55,.151,'engLake')
    tone(f,'Space frames',-.73,.143,U+3.231,.238)
    for j in range(6):
        a=-1.343+j*.456;b=a+.456
        for p,q in (((a,2.45),(b,2.45)),((a+.228,2.91),(a,2.45)),((a+.228,2.91),(b,2.45)),((a+.228,2.91),(b+.228,2.91))):
            f.rod((p[0],.15,U+p[1]),(q[0],.15,U+q[1]),.009,'engSlate',5)
        for x,y in [(a,2.45),(a+.228,2.91)]:boss(f,x,.164,U+y,.026,.012,'engSunset')
    for side in (-1,1):
        for j in range(2):
            q=Face(C+side*4.425,D-1.144-j*6.878,-side*pi/2)
            z=U+1.523+j*.96
            q.b(0,.012,z,.194,.052,.216,'white','Print')
            for dz,c in ((.03,'signalRed'),(-.034,'teal')):
                q.b(0,.041,z+dz,.135,.007,.045,c,'Symbol')
            q.b(.29,.064,z+.629,.13,.091,.104,'signalRed','Marker')
            q.b(-.524,.042,z-.464,.14,.086,.054,'wallIvory','Switch')
    # Compact lectern with a mobile stool.
    f.b(-3.134,.725,U+.493,1.489,.703,.964,'engSlate','Lectern',.015)
    f.b(-3.134,.732,U+1.,1.578,.769,.06,'oakLight','Desk',.011)
    f.b(-3.134,1.092,U+.589,1.461,.047,.605,'engRubber','Lectern fascia')
    tone(f,'UCL',-2.739,1.122,U+.636,.229,'inkwhite')
    monitor(f,-3.521,.633,U+1.03,.515)
    f.b(-2.674,.683,U+1.038,.328,.273,.018,'white','Lecture notes')
    for p,q in [((-2.625,.813,1.04),(-2.625,.813,1.213)),((-2.625,.813,1.213),(-2.548,.907,1.397))]:
        f.rod((p[0],p[1],U+p[2]),(q[0],q[1],U+q[2]),.009,'engRubber')
    sphere('Lectern mic',f.p(-2.548,.907,U+1.397),(.021,.018,.029),'engRubber',8,5)
    for z,r,h,m in ((.363,.035,.699,'brushedMetal'),(.718,.176,.054,'engSun'),(.039,.217,.031,'engRubber')):
        cyl('Stool',f.p(-3.896,1.399,U+z),r,h,m,14)
    cyl('Round discussion table',f.p(3.087,1.874,U+.752),.526,.046,'oakLight',31)
    cyl('Pedestal',f.p(3.087,1.874,U+.372),.051,.699,'brushedMetal',12)
    cyl('Pedestal',f.p(3.087,1.874,U+.037),.291,.048,'engRubber',14)
    for s in (-1,1):put('106 chair',*f.p(3.087+s*.736,1.84,U),pi/2*s)
    put('106 chair',*f.p(3.087,2.535,U),0)
    box('Projector mount',(C,D-5.55,U+4.995),(.133,.132,.542),'brushedMetal')
    box('Projector',(C,D-5.55,U+4.629),(.579,.421,.189),'engSlate',bevel=.021)
    boss(Face(C,D-5.356,pi),.089,.038,U+4.643,.069,.059,'opalGlow')
def shell():
    group(Q+'Room')
    block('Lecture room carpet',C-4.5,C+4.5,D-12,D,U-.119,U,'carpetWarm')
    for a in (-1,1):
        cleanwall(Face(C+4.541*a,D-6,-a*pi/2),12.09,U,5.34,'plasterWhite')
    cleanwall(Face(C,D-12.035,pi),9.16,U,5.313,'wallIvory')
    for x,X in ((C-4.59,P-.46),(P+.46,C+4.59)):cleanwall(Face((x+X)/2,D),X-x,U,5.3,'plasterWhite')
    block('Door head',P-.46,P+.46,D-.062,D+.062,U+2.144,U+5.3,'plasterWhite')
    f=Face(P,D)
    for a in (-1,1):
        f.l(a*.458,0,U,U+2.16,.056,.164,'oakDark','Frame')
    f.b(0,0,U+2.149,.964,.166,.06,'oakDark','Header')
    p=f.offset(.432,0,pi/2)
    for x,w in ((-.141,.282),(-.675,.362)):p.l(x,0,U+.011,U+2.124,w,.055,'oakMid','Door leaf')
    p.l(-.385,0,U+.01,U+.648,.231,.053,'oakMid','Door')
    p.l(-.385,0,U+1.878,U+2.124,.231,.053,'oakMid','Door')
    p.l(-.385,0,U+.642,U+1.888,.223,.012,'clearPane','Vision panel')
    p.l(-.43,0,U+.004,U+.134,.849,.063,'steel','Kick plate')
    for t in (-1,1):
        barrel(p,-.745,t*.027,U+1.076,t*.061,.331)
    f.b(0,.093,U+2.334,.428,.082,.155,'engLake','Exit panel')
    tone(f,'EXIT',0,.137,U+2.334,.116,'inkwhite')
    # Diffuse batten lights over the rake and a line of teacher spots.
    block('Acoustic ceiling',C-4.6,C+4.6,D-12.11,D+.017,U+5.3,U+5.461,'plasterWhite')
    for i in range(5):
        y=D-1.054-2.342*i
        for j in range(5):sinklamp(C+(j-2)*1.784,y,U+5.285,.129)
        if i>0:
            box('Transfer beam',(C,y+.751,U+5.057),(9,.473,.478),'plasterWhite')
            box('Recess light',(C,y+.999,U+5.005),(8.522,.047,.138),'opalGlow')
    for x,y in [(-2.12,2.64),(2.12,2.64),(-2.12,8.97),(2.12,8.97)]:
        area('106 overhead',(C+x,D-y,U+4.695),125,3.7,3.78,color=(1.,.95,.9))
    area('Projection',(C,D-2.2,U+3.081),19,3.,2.,(C,D,U+2.75),(.84,.93,1.))
def corridor():
    group(Q+'First floor approach')
    tiles(208.5,221.133,D+.03,-13.763,U)
    cleanwall(Face(214.806,-13.721),12.75,U,3.06)
    cleanwall(Face(208.461,-14.996,pi/2),2.61,U,3.06)
    cleanwall(Face(218.017,D,pi),6.14,U,3.06)
    block('Corridor ceiling',208.4,221.18,D,-13.66,U+2.886,U+3.077,'wallIvory')
    for x in (209.95,212.551,215.045,217.555,220.112):
        f=Face(x,-13.784)
        f.b(0,.014,U+1.563,1.364,.052,.961,'engSlate','Frame')
        f.b(0,.043,U+1.563,1.324,.019,.924,'plasterWhite','Print')
        for j in range(17):
            a=j*.054
            f.rod((-.46+a,.057,U+1.216),(.429-a*.354,.057,U+1.888),.005,'engLake',4)
        sinklamp(x,-14.993,U+2.881)
    for x in (211.4,218.317):
        area('106 corridor',(x,-15.,U+2.694),101,4.81,1.27,color=(1,.921,.854))
    f=Face(P+.872,D,pi)
    f.b(0,.098,U+1.612,.651,.061,.718,'engSlate','Room number')
    tone(f,'106',0,.136,U+1.773,.215,'inkwhite')
    tone(f,'LECTURE THEATRE',0,.133,U+1.54,.062,'inkwhite')
    tone(f,'Roberts Building',0,.133,U+1.409,.048,'inkwhite')
    f=Face(216.719,D+.084,pi)
    f.b(0,.03,U+1.554,1.731,.051,.448,'engSlate','Visitor sign')
    tone(f,'Lecture Theatre    106    >',0,.061,U+1.554,.114,'inkwhite')
def build():
    shell();seating();technology();corridor()
    camera(206,'Roberts 106 • first floor lecture theatre',(C,D-11.302,U+3.18),(C,D-.15,U+1.07),23)
    camera(207,'Roberts 106 • view from the platform',(C-1.163,D-.934,U+1.691),(C+.364,D-7.11,U+1.933),19)
    route('Roberts 106 • climbing the central aisle',[(C,D-1.03,U+1.63),(C,D-2.79,U+1.63),(C,D-10.95,U+1.63+1.48),(C,D-11.471,U+1.63+1.48)])
