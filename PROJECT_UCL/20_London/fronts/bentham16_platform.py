"""A demountable 279 mm rostrum and a public acoustic lecture.
Screen artwork, lectern and set-out are an interpretation for the film.
"""
from bentham16_parts import *
from bentham16_hall import socket,pad,COVERS
from bentham16_seats import book,flask,pen,poster
START=51.614
HALF=5.823
TOP=Z+PLAT

def platform():
    group('14 • Portable stage and step')
    # A thin black skirt is fitted over the platform legs. Top boards,
    # aluminium edges and transport handles are separate in side light.
    box(0,.5*(START+END),.131,HALF*2-.039,END-START-.023,.218,'Carbon','Skirt')
    left=-HALF
    for i in range(6):
        x=left+HALF/3*(.5+i)
        for j in range(3):
            y=START+(END-START)/3*(j+.5)
            box(x,y,.246,HALF/3-.005,(END-START)/3-.006,.061,
                ('Oiled','Silk','Endgrain')[(j+2*i)%3],'Decking')
            box(x,y,.2768,HALF/3-.004,(END-START)/3-.004,.0044,'Silk','Replaceable deck')
        box(x,START-.005,.217,HALF/3-.005,.029,.082,'SatinBlack','Beam')
        box(x,START-.021,.236,HALF/3-.008,.013,.027,'Aluminium','Profile')
        box(x,START-.011,.269,HALF/3-.012,.061,.018,'Ivory','Tape')
        for side in sides():
            xx=x+side*(HALF/6-.014)
            box(xx,START+.003,.121,.026,.025,.19,'Frame','Seam')
            f=Frame(xx,START-.024)
            f.button(0,.002,.241,.008,.005,'PolishedSteel','Rivet',7)
        if i in(0,5):
            f=Frame(x,START-.022)
            f.b(0,0,.118,.193,.023,.086,'SatinBlack','Handle')
            f.b(0,.013,.12,.147,.009,.052,'Black','Recess')
            f.b(0,.022,.128,.121,.007,.016,'Steel','Hand grip')
    for s in sides():
        box(s*(HALF-.016),.5*(START+END),.259,.029,END-START,.04,'Frame','Edge')
    for i in range(5):
        x=(i-2)*1.812
        box(x,START-.175,.068,1.807,.346,.132,'Grommet','Step riser')
        box(x,START-.171,.127,1.809,.347,.022,'Oiled','Step tread')
        box(x,START-.331,.137,1.809,.047,.006,'Ivory','Temporary nosing')
        box(x,START-.083,.14,1.809,.014,.002,'Burr','Non-slip insert')
        box(x,START-.216,.14,1.809,.014,.002,'Burr','Non-slip insert')
    # Free standing acoustic baffles either side of the assembly.
    for side in sides():
        ff=Frame(3.637*side,END-.003)
        for j in range(4):
            for k,h in enumerate((1.574,2.9)):
                pad(ff,(j-1.5)*.757,.001,h,.641,1.226,COVERS[(j+k)%3])
        ff.b(.314*side,.038,.659,5.088,.068,.116,'Ivory','Wall trunking')
        socket(ff,1.069*side,.062,.65)
        socket(ff,.261*side,.062,.65)
    box(0,END-.04,.408,12.609,.087,.196,'Chalk','Rear skirt')

def projection():
    group('15 • Modes and resonance')
    f=Frame(0,54.268)
    w=4.843;h=w*9/16
    z=2.407
    f.b(0,.018,z,w+.125,.042,h+.191,'Carbon','Screen border')
    f.b(0,.041,z,w,.008,h,'Paper','Diffuse screen')
    f.b(0,.033,z-h*.5-.063,w+.142,.092,.059,'SatinBlack','Tensioning weight')
    f.b(0,.019,4.042,w+.324,.227,.213,'WhiteMetal','Roller housing',.006)
    f.b(0,.046,3.894,w+.134,.027,.159,'Carbon','Black drop')
    f.b(0,.104,3.929,w+.169,.042,.033,'Frame','Brush seal')
    for s in sides():
        f.b(s*2.476,.008,4.296,.063,.085,.483,'Steel','Ceiling strap')
        f.b(s*2.476,-.174,4.216,.047,.404,.055,'Nickel','Wall strap')
        f.b(s*2.548,.005,4.044,.063,.247,.222,'SatinBlack','End cheek')
        f.button(s*2.552,.129,4.035,.014,.008,'Steel','Pivot')
    # Graphic designed for a matt white screen in daylight. The warm
    # paper, subdued ink and unprojected borders keep the slide secondary.
    w-=.113;h=w*9/16
    p=f.at(0,.046,z)
    p.b(0,0,0,w,.002,h,'Frost','Slide')
    p.b(0,.0018,.5*h-.137,w,.0017,.274,'Navy','Banner')
    p.ink('UCL',2.224,.004,1.112,.217,'Frost',tracking=-.016,align=1)
    p.ink('P H Y S I C S',-2.18,.004,1.16,.068,'Sheet',align=-1)
    p.ink('Room',-2.116,.004,.328,.37,'Navy',align=-1)
    p.ink('acoustics',-2.116,.004,-.056,.37,'Navy',align=-1)
    p.b(-1.823,.002,-.24,.587,.002,.018,'OchreInk','Rule')
    p.ink('Modes and resonance',-2.113,.004,-.45,.121,'Ink',align=-1)
    p.ink('Lunchtime lectures',-2.113,.004,-1.102,.067,'Grey',align=-1)
    p.b(0,.002,-.909,4.214,.002,.005,'ShellInk','Rule')
    # Lissajous harmonics. The parametric curves are geometry, including
    # the oblique end of each stroke. No borrowed slide or logo image.
    u,v=1.126,.008
    for j in range(13):
        angle=tau*j/13;offset=.005+j*.0008
        m=('Sky','Turquoise','Cobalt','Navy','Sea','Berry2','Saffron')[j%7]
        def point(i):
            a=tau*i/106
            return (u+.802*cos(2*a+.25*sin(angle))*(1.+.122*sin(angle)),
                    v+.739*sin(3*a+angle*.21)*(.805+.136*cos(angle)))
        for i in range(106):
            x,y=point(i);X,Y=point(i+1)
            if hypot(X-x,Y-y)<.002:continue
            # Each printed stroke has a planar face offset from the
            # previous curve, just as the lettering is printed on the paper.
            r=.0037/hypot(X-x,Y-y);a,b=(y-Y)*r,(X-x)*r
            p.flat([(x+a,y+b),(X+a,Y+b),(X-a,Y-b),(x-a,y-b)],offset,m)
    p.ink('2 : 3',1.144,.006,-1.101,.081,'Grey')
    p.ink('04',2.103,.005,-1.105,.088,'Navy',align=1)

def projector():
    f=Frame(.014,47.813,a=pi)
    f.b(0,0,4.708,.227,.216,.078,'WhiteMetal','Ceiling plate')
    f.post(0,0,4.248,.029,.89,'Aluminium','Drop')
    f.post(0,0,4.05,.043,.445,'Pewter','Telescopic sleeve')
    f.b(0,0,3.825,.356,.131,.053,'SatinBlack','Gimbal')
    f.b(0,0,3.681,.551,.467,.194,'Bone','Projector',.014)
    f.b(0,0,3.602,.558,.46,.043,'WhiteMetal','Lower case',.006)
    for i in range(12):
        f.b(-.229+.016*i,.234,3.707,.008,.01,.107,'Frame','Cooling grille')
    f.button(.121,.252,3.703,.082,.038,'SatinBlack','Lens barrel',24)
    f.button(.121,.265,3.703,.066,.014,'Pewter','Focus ring',24)
    f.button(.121,.272,3.703,.053,.017,'Screen','Coating',24)
    f.button(.121,.276,3.703,.039,.011,'LED','Lens reflection',24)
    f.button(.114,.28,3.712,.012,.006,'Milk','Lens glint',16)
    for i in range(3):f.button(.206+.019*i,.236,3.632,.004,.006,('Green','Warning','Signal')[i],'Status',7)
    f.run([(-.04,-.049,4.71),(-.04,-.049,4.204),(-.071,-.068,3.986),(-.171,-.177,3.888),
        (-.205,-.272,3.817),(-.201,-.313,3.757),(-.15,-.289,3.697),(-.12,-.238,3.704)],
        .008,'Cable','HDMI lead',7)

def whiteboard():
    group('16 • Mobile whiteboard')
    f=Frame(-3.791,53.46,TOP,a=.1)
    for s in sides():
        f.b(s*.808,0,1.141,.038,.061,2.133,'Aluminium','Post')
        f.b(s*.808,0,.116,.057,.607,.044,'Nickel','H foot')
        for t in sides():
            f.wire((s*.834,t*.248,.046),(s*.781,t*.248,.046),.044,'Cable','Castor',12)
            f.post(s*.808,t*.248,.081,.021,.084,'Steel','Swivel')
        f.button(s*.808,.061,1.432,.042,.068,'Navy','Clutch')
    f.b(0,0,.454,1.604,.043,.048,'Aluminium','Brace')
    f.b(0,0,1.432,1.555,.043,1.069,'Whiteboard','Enamel')
    f.trim(0,.012,1.432,1.602,1.12,.055,.026,'Nickel','Silver edge')
    f.b(0,.084,.885,.983,.114,.017,'Steel','Pen tray')
    f.b(0,.133,.889,.98,.016,.031,'WhiteMetal','Tray')
    for i,col in enumerate(('Navy','Red','Black')):
        f.wire((-.374+i*.231,.094,.906),(-.262+i*.231,.094,.906),.009,col,'Marker',8)
    # Faint residual sketch left by the speaker.
    for i in range(2):
        f.b(-.053,.023,1.269+.312*i,1.003,.002,.004,'Grey','Datum')
        for j in range(68):
            x=(j/68-.5)*.984-.053;X=x+.984/68
            z=1.269+.312*i+.103*sin(j*(i+1)*pi/34)
            Z0=1.269+.312*i+.103*sin((j+1)*(i+1)*pi/34)
            f.stroke(x,z,X,Z0,.025,.006,'Cobalt'if i else'Green')
        for k in range(1+i*2):f.button(-.053+(k-i)*.246,.027,1.269+.312*i,.012,.004,'Berry','Node')
    f.ink('220',.584,.026,1.249,.062,'Green')
    f.ink('440',.584,.026,1.561,.062,'Cobalt')
    f.ink('Hz',.584,.026,1.102,.053,'Cobalt')
    for s in sides():
        for t in sides():f.button(s*.693,.035,1.432+t*.441,.019,.014,('Navy'if s*t>0 else'Red'),'Magnet',10)

def cabinet():
    with kit('PA cabinet'):
        q=P
        q.post(0,0,.774,.023,1.326,'SatinBlack','Tripod')
        for k in range(3):
            u,d=cos(k*tau/3),sin(k*tau/3)
            q.wire((0,0,.529),(.342*u,.342*d,.029),.018,'SatinBlack','Foot',8)
            q.wire((0,0,.214),(.21*u,.21*d,.224),.011,'Pewter','Stay',8)
            q.post(.342*u,.342*d,.028,.026,.053,'Grommet','Rubber foot',8)
        q.post(0,0,.641,.039,.061,'Rim','Clutch')
        q.post(0,0,1.292,.061,.079,'Carbon','Flange')
        q.b(0,0,1.695,.397,.351,.752,'Carbon','Cabinet',.012)
        q.b(0,.178,1.698,.366,.014,.705,'Scrim','Speaker cloth')
        q.button(0,.191,1.557,.157,.014,'SatinBlack','Driver',28)
        q.button(0,.194,1.557,.121,.007,'Rim','Cone',28)
        q.button(0,.195,1.557,.078,.007,'SatinBlack','Cap',22)
        q.b(0,.191,1.893,.286,.009,.128,'Black','Horn')
        q.b(0,.196,1.892,.186,.008,.053,'Frame','Horn')
        for i in range(36):q.b((i-17.5)*.0096,.203,1.696,.004,.006,.682,'Carbon','Grille')
        for i in range(16):q.b(0,.205,1.377+.042*i,.349,.005,.003,'Carbon','Grille')
        q.b(0,.21,1.356,.052,.005,.026,'Pewter','Nameplate')
        q.b(0,-.174,1.614,.173,.017,.262,'Black','Input')
        q.run([(0,-.184,1.552),(.019,-.224,1.415),(.043,-.172,1.256),(.041,-.087,.99),
           (.017,-.035,.427),(.073,-.099,.148),(.181,-.226,.008),(.389,-.413,.004)],
           .0055,'Cable','Feeder')
    group('17 • PA and signal chain')
    for s in sides():
        position('PA cabinet',s*5.144,53.009,PLAT,-.064*s)
        f=Frame(s*5.144,53.009,TOP,-.064*s)
        f.run([(.389,-.413,.004),(.371,-.771,.007),(.079,-1.343,.007),(-s*.434,-1.445,.011),
            (-s*.437,-1.584,.109),(-s*.439,-1.611,.392)],.0056,'Cable','Cable')
    projector()


def lectern():
    group('18 • Height-adjustable desk')
    # Audience is at negative Y. Operative side is reached by walk 1056.
    f=Frame(4.344,52.055,TOP)
    for s in sides():
        f.b(.404*s,0,.063,.114,.664,.052,'Steel','Pedestal foot',.004)
        for t in sides():f.post(.405*s,t*.27,.027,.033,.049,'Grommet','Adjuster')
        f.b(.404*s,.007,.338,.095,.124,.521,'WhiteMetal','Outer sleeve')
        f.b(.404*s,.007,.684,.081,.099,.507,'Nickel','Inner sleeve')
        f.b(.404*s,.01,.605,.097,.134,.035,'Grommet','Collar')
        f.b(.404*s,.007,.911,.083,.563,.054,'WhiteMetal','Desk support')
    f.b(0,.185,.611,.852,.079,.592,'Frame','Equipment skirt')
    f.b(0,.231,.62,.788,.025,.516,'Label','Lectern face')
    f.b(0,.246,.402,.783,.007,.035,'Violet','Binding')
    f.ink('UCL',.197,.25,.642,.152,'Paper',tracking=-.016)
    f.ink('LONDON',.202,.25,.563,.039,'Paper')
    for j in range(27):
        f.b(-.306+.012*j,.247,.627,.006,.005,.326,'Carbon','Vents')
    f.b(0,0,.961,1.233,.726,.062,'Birch','Desk edge',.007)
    f.b(0,0,.992,1.228,.721,.011,'Shell2','Laminate',.002)
    f.b(0,.342,1.018,1.231,.041,.062,'Nickel','Front lip')
    # Monitor, document flap and a power control return are visible on
    # the lectern camera and when crossing from the aisle.
    q=f.at(0,0,a=pi)
    q.b(.002,-.118,1.0095,.261,.151,.024,'SatinBlack','Monitor foot')
    q.b(.003,-.169,1.233,.054,.059,.429,'Carbon','Stand')
    q.b(.003,-.129,1.299,.531,.057,.331,'Carbon','Monitor',.006)
    q.b(.003,-.095,1.299,.503,.012,.289,'Screen','Display')
    # The current slide echoes the stage projection. Modest differences
    # in line count keep the thin vector traces legible at lectern scale.
    p=q.at(-.073,-.088,1.303)
    p.fill(0,0,.304,.171,0,'Frost')
    p.fill(0,.076,.304,.019,.0003,'Navy')
    p.ink('UCL',.142,.0007,.071,.014,'Frost',tracking=-.016,align=1)
    p.ink('Room',-.134,.0007,.021,.026,'Navy',align=-1)
    p.ink('acoustics',-.134,.0007,-.005,.026,'Navy',align=-1)
    p.fill(-.114,-.016,.04,.0017,.0008,'OchreInk')
    p.fill(-.09,-.027,.088,.0028,.0008,'Grey')
    p.fill(0,-.061,.269,.0009,.0008,'Grey')
    for j in range(6):
        angle=tau*j/6
        m=('Sky','Turquoise','Cobalt','Sea','Berry2','Saffron')[j]
        def point(i):
            a=tau*i/52
            return (.072+.052*cos(2*a+.25*sin(angle))*(1.+.122*sin(angle)),
                    .0005+.047*sin(3*a+angle*.21)*(.805+.136*cos(angle)))
        for i in range(52):
            p.stroke(*point(i),*point(i+1),.0004+j*.00015,.0013,m)
    p.fill(-.12,.106,.064,.0035,.0002,'Frost')
    p.fill(.134,.106,.029,.003,.0002,'Signal')
    p.fill(.231,.106,.103,.003,.0002,'PaleBlue')
    p.fill(.225,.081,.117,.013,.0002,'Cobalt')
    for j in range(3):
        for i in range(4):
            w=.114-.009*(i%3)-.031*(i==3)
            p.fill(.167+w/2,.057-.049*j-i*.0083,w,.0021,.0002,'PaleBlue')
    for i in range(7):p.fill(-.142+.025*i,-.112,.018,.009,.0002,'Sky' if i!=2 else 'Warning')
    p.fill(.109,-.111,.139,.0028,.0002,'Grey')
    p.fill(.065,-.111,.051,.0028,.0006,'Signal')
    q.button(.211,-.092,1.143,.003,.011,'Signal','On')
    for j in range(43):
        q.b(-.198+.0093*j,-.16,1.399,.004,.01,.047,'Black','Vents')
    q.b(-.083,.159,.9987,.639,.252,.0025,'Slate','Desk mat',.001)
    q.b(-.083,.282,.9999,.621,.002,.0008,'Sky','Overlock stitch')
    q.b(-.009,.166,1.009,.422,.147,.018,'Frame','Keyboard',.002)
    for j in range(6):
        for i in range(21):
            if j==5 and 4<=i<=8:continue
            q.b(-.2+i*.019,.109+.019*j,1.02,.015,.016,.006,'Grommet','Keycap')
            if j!=5:q.b(-.202+i*.019,.109+.019*j,1.023,.002,.003,.0005,'Stone','Legend')
    q.b(-.086,.204,1.021,.093,.015,.005,'Trim','Space bar')
    q.dot(-.316,.169,1.023,(.037,.062,.023),'SatinBlack','Mouse',12,5)
    q.b(-.318,.149,1.045,.009,.019,.007,'Trim','Scroll')
    q.run([(-.317,.121,1.012),(-.341,.059,1.003),(-.326,-.069,1.001),(-.241,-.149,1.001),
           (-.213,-.193,1.001),(-.204,-.232,1.002)],.0033,'Cable','Signal cord',6)
    q.post(-.204,-.234,1.002,.039,.007,'Grommet','Brush port',12)
    q.b(.405,-.051,1.027,.196,.213,.063,'Pewter','AV touchpad')
    q.b(.406,-.051,1.061,.178,.189,.008,'Screen','Control')
    for i in range(3):
        for j in range(3):
            q.b(.352+.053*i,-.117+.057*j,1.066,.044,.046,.003,
                ('Grey','Sky','Berry','MidGreen')[min(3,(i+3*j)//2)],'Cue')
            # A planar label and status dot on each capacitive button.
            q.b(.352+.053*i,-.113+.057*j,1.0677,.027-.002*j,.003,.0007,'Sheet','Button caption')
            q.post(.352+.053*i,-.125+.057*j,1.0678,.004,.0008,'Label','Status',8)
    q.b(.474,.344,.939,.143,.059,.044,'Carbon','Height switch')
    for s in sides():q.button(.472+.039*s,.375,.942,.012,.005,'Ivory','Actuator')
    q.b(.382,.191,1.003,.176,.224,.011,'Paper','Notes')
    for j in range(12):q.b(.376,.112+.009*j,1.009,.138-.018*(j%4),.0025,.001,'Ink','Handout')
    pen(q.at(.485,.171,.9975,a=1.44),'Violet')
    flask(q.at(-.495,.031,.9975),'Navy')
    # Shock mount and a gooseneck microphone.
    q.post(.357,-.238,1.0195,.042,.044,'Carbon','Shock mount')
    q.run([(.357,-.238,1.041),(.357,-.229,1.129),(.355,-.218,1.271),
        (.345,-.174,1.351),(.324,-.087,1.393),(.299,.072,1.417)],.007,'SatinBlack','Gooseneck',8)
    q.wire((.299,.072,1.417),(.29,.139,1.425),.015,'Scrim','Microphone',9,.021)
    q.wire((.302,.047,1.413),(.301,.059,1.415),.009,'Warning','Live',10)
    q.run([(-.471,-.002,.944),(-.468,-.075,.777),(-.481,-.077,.533),(-.47,-.091,.244),
           (-.518,-.021,.086),(-.588,.019,.014),(-.634,.279,.011),(-.658,.687,.008),
           (-.469,1.032,.007),(-.478,1.332,.006),(-.706,1.483,.005)],.009,'Cable','Desk loom')
    for j in range(13):
        q.post(-.473,-.075,.264+j*.038,.017,.011,'Cable','Conduit spiral',7)

def build():
    platform()
    projection()
    whiteboard()
    cabinet()
    lectern()

