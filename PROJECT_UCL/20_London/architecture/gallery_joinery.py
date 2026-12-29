"""The nave and six fixed tables at reading height.

References https://discovery.ucl.ac.uk/id/eprint/10220500/1/University-College-London.pdf#page=87
and https://commons.wikimedia.org/wiki/File:UCL_Main_library_reading_room.jpg
The paired rows of short apertures, visible from above, the dark outlet
plates and the thin gold and dentil courses over each pier are visible in
both records. Task lighting shows particularly well on Commons. The number
of slots, edge profiles, socket screw details and which lights are on are
interpretations. The six table positions and the sitting and hand datums
used by readers.py stay in place. Only the horizontal working surfaces
of the table prototype receive a separate finish.
"""
from gallery_common import O,Room,g,T,pi,cos,sin,tau,frame
from gallery_law import ZONE,START,PITCH,TABLES,NAVE
from gallery_ornament import ribbon,spiral,scallop

TABLE='Donaldson • pierced brass and oak fillets'
PIER='Donaldson • pilaster and console'
BAY='Donaldson • reeded inner arcade'
LAMP='Donaldson • diffuser ends and suspension'
LIT='Donaldson • task light casting'
OFF='Donaldson • task light shade'
PRESS='Donaldson • brass shelf strip'
LINING='Donaldson • lining of recessed window'

def pierced():
    with g.prototype(TABLE):
        # The 010 timber grille sits immediately underneath. Raised metal webs
        # leave genuine open slots down to a dark ventilated service tray.
        O.b('Tray',0,0,1.226,6.214,.345,.012,'gcSlot',.002)
        for s in(-1,1):
            O.b('Inner fillet',0,s*.159,1.235,6.177,.024,.015,'gcMesh',.002)
            O.b('Lip',0,s*.177,1.226,6.259,.023,.03,'gcBrass',.002)
            O.b('Bead',0,s*.199,1.214,6.293,.028,.04,'glWarmTimber',.004)
            O.b('Lip',0,s*.226,1.209,6.337,.027,.031,'glMaple',.004)
        O.b('Bridge',0,0,1.234,6.184,.018,.017,'gcMesh',.001)
        for i in range(189):
            x=(i-94)*.0326
            w=.019 if i%21 else .027
            # Chamfered return on the exposed edge, in lieu of a modifier per slot.
            O.shape('Web',[(x-w*.5,1.231),(x+w*.5,1.231),(x+w*.5,1.239),
                    (x+w*.5-.002,1.242),(x-w*.5+.002,1.242),(x-w*.5,1.239)],
                    -.15,.15,'gcMesh')
        for s in(-1,1):
            O.b('End cap',s*3.097,0,1.234,.042,.336,.015,'gcBrass',.002)
            O.b('Seal',s*3.144,0,1.215,.054,.421,.037,'glWarmTimber',.003)
            O.b('Fillet',s*3.214,0,1.162,.035,.574,.054,'glMaple',.003)
            y=s*.275
            for d,z,h,w,m in ((.008,1.188,.018,.017,'glMaple'),
                               (.008,1.168,.014,.019,'glAsh'),
                               (.004,1.146,.027,.021,'glWarmTimber'),
                               (.001,1.122,.021,.016,'glWalnut')):
                O.b('Table bead',0,y+d*s,z,6.528,w,h,m,.002)
            for k in range(9):
                x=(k-4)*.743
                O.col('Cap screw',x,s*.157,1.243,.007,.003,'gcBrass',8)
                O.b('Slot',x,s*.157,1.245,.011,.002,.0008,'gcInk',r=.311*k)
            q=O.at(0,s*.148,pi if s>0 else 0)
            for j in range(-4,5):
                x=j*.673
                frame(q,x,-.046,.926,.59,.014,.229,.013,'glWarmTimber',.001)
                if j in(-4,0,4):
                    frame(q,x,-.065,.939,.265,.01,.119,.008,'gcMesh',.001)
                    for t in(-1,1):
                        q.rod('Fixing',(x+t*.115,-.063,.939),
                              (x+t*.115,-.07,.939),.005,'gcBrass',8)
                        u=x+t*.061
                        q.b('Switch',u+.041,-.074,.969,.008,.006,.012,'gcPearl',.001)
                        for dx,dz in ((-.022,0),(.022,0),(0,.024)):
                            q.b('Socket',u+dx,-.072,.928+dz,.0078,.003,
                                .014 if dx==0 else .009,'gcBlack')
            # Do not raise the working surface or move a forearm.
            O.b('Exposed oak',0,s*.914,.741,6.381,.011,.034,'glWarmTimber',.003)
            for t in(-1,1):
                O.b('Corner join',t*3.075,s*.801,.652,.129,.017,.106,'glWarmTimber',.003)
    for lit in(False,True):
        with g.prototype(LIT if lit else OFF):
            O.b('Reflector',0,0,-.004,1.384,.088,.018,'gcMesh',.002)
            O.b('Opal glass',0,0,-.014,1.332,.064,.006,
                'gcTask'if lit else'gcMarl',.001)
            for s in(-1,1):
                O.b('Stop',s*.682,0,-.014,.026,.087,.019,'glWalnut')

def desks():
    g.group(ZONE+'Reading places • table fittings')
    # Separate the darker mottled work surface from its oak edge. No overlay
    # to flicker at a low angle or lift the books and hands resting at .7757.
    for key,item in tuple(g.DATA.items()):
        prototype,group,mat,smooth,bevel=key
        if prototype=='Donaldson • desk for twelve' and mat=='glReaders' and item[3]=='Worktop':
            renamed=prototype,group,'gcWriting',smooth,bevel
            assert renamed not in g.DATA
            g.DATA[renamed]=g.DATA.pop(key)
    pierced()
    for i,y in enumerate(TABLES):
        f=NAVE.at(0,y)
        f.ins(TABLE,0,0)
        for s in(-1,1):
            for k in range(4):
                active=(i,s,k) in ((0,1,0),(1,-1,1),(1,1,1),(2,-1,3),(3,-1,0),
                                   (3,-1,2),(4,1,0),(5,-1,1),(5,-1,2))
                x=(k-1.5)*1.508
                f.ins(LIT if active else OFF,x,s*.213,1.114)
                if active:
                    f.light('Donaldson | shaded task light',x,s*.231,1.09,
                        1.286,1.324,.064,(x,s*.546,.767),(1.,.715,.399))

def arcade_prototypes():
    with g.prototype(PIER):
        # None of the fittings below head height extends beyond the old
        # pilaster arris. Its clearance to the existing walk is unchanged.
        O.b('Skirt',0,-.401,.104,.736,.087,.161,'gcRim',.003)
        O.b('Raised panel',0,-.419,.633,.592,.047,.77,'gcMarl',.004)
        frame(O,0,-.444,.629,.63,.028,.789,.057,'gcTorus',.002)
        frame(O,0,-.466,.629,.531,.019,.684,.016,'gcRim',.002)
        for z,w,h,y in ((.218,.699,.049,-.438),(.966,.627,.038,-.444),
                         (1.113,.698,.052,-.427),(1.174,.689,.028,-.423)):
            O.b('Dado bead',0,y,z,w,.052,h,'gcPearl',.003)
        for s in (-1,1):
            O.b('Inner fillet',s*.116,-.503,3.255,.014,.014,3.364,'gcMarl',.001)
            O.b('Reed',s*.197,-.476,3.012,.029,.058,3.562,'gcMarl',.002)
            O.b('Outer line',s*.272,-.367,2.479,.018,.042,2.517,'gcTorus',.002)
        for z,w,d,h,m in ((4.913,.419,.062,.034,'gcTorus'),(4.947,.447,.092,.034,'gcPearl'),
                (5.239,.632,.109,.053,'gcMarl'),(5.289,.661,.18,.053,'gcGilt'),
                (5.341,.683,.207,.055,'gcPutty'),(5.393,.728,.217,.036,'gcTorus'),
                (5.454,.811,.231,.087,'gcPutty'),(5.518,.839,.234,.036,'gcGilt')):
            O.b('Console',0,-.528,z,w,d,h,m,.003)
        for j in range(7):
            x=(j-3)*.067
            p=O.at(x,-.527,-T+.104*(j-3))
            scallop(p,'Acanthus tip',.0,.181,.041,4.933,.093,6,'gcMarl',True)
        for s in(-1,1):
            O.rod('Return',(s*.218,-.519,5.137),(s*.217,-.594,5.139),.103,'gcTorus',12)
            spiral(O,s*.217,-.601,5.135,.087,s)
            O.rod('Caulis',(s*.027,-.605,5.103),(s*.105,-.611,5.206),
                   .021,'gcPearl',7,.009)
        O.ball('Palmette',0,-.614,5.179,(.053,.036,.078),'gcPearl',8,5)
    with g.prototype(BAY):
        # Continuous architrave and deep modelled returns. x is the transverse
        # direction of the individual opening here, not the width of the nave.
        for m,perfil in (
                ('gcTorus',((.186,.323),(.168,.406),(.137,.411))),
                ('gcPutty',((.137,.411),(.123,.422),(.102,.429),(.078,.421))),
                ('gcMarl',((.078,.421),(.064,.443),(.052,.443))),
                ('gcPearl',((.052,.443),(.026,.426),(.013,.413),(.0,.424),(-.013,.425)))):
            ribbon('Archivolt',[[O.p((1.672+r)*cos(k*pi/34),-d,
                      3.736+(1.314+r)*sin(k*pi/34))for k in range(35)]
                      for r,d in perfil],m,smooth=False)
        # Keep the new inner skin front-facing even in a one-sided export.
        # Its nose follows the same 34 intervals as the facing above.
        ribbon('Plaster soffit',[[O.p(1.659*cos(k*pi/34),d,
                         3.736+1.301*sin(k*pi/34)) for k in range(35)]
                         for d in (-.425,-.319,.316)],'gcPutty')
        for s in(-1,1):
            for z,w,d,h,m in ((3.639,.184,.721,.049,'gcMarl'),(3.681,.203,.811,.033,'gcPearl'),
                    (3.756,.239,.892,.042,'gcMarl'),(3.807,.212,.891,.039,'gcPutty')):
                O.b('Impost',s*1.753,-.019,z,w,d,h,m,.003)
            O.b('Quirk',s*1.746,-.391,2.413,.017,.051,2.409,'gcMarl',.002)
        for y,z,h,d,m in ((-.439,5.191,.031,.065,'gcTorus'),(-.447,5.226,.039,.082,'gcMarl'),
                   (-.467,5.257,.021,.046,'gcGilt'),(-.483,5.304,.076,.061,'gcPutty'),
                   (-.494,5.355,.021,.05,'gcRim'),(-.557,5.406,.084,.038,'gcSlot'),
                   (-.574,5.466,.031,.077,'gcMarl'),(-.598,5.511,.023,.043,'gcGilt'),
                   (-.592,5.549,.036,.054,'gcPearl')):
            O.b('Stringcourse',0,y,z,PITCH-.321,d,h,m,.002)
        for k in range(-12,13):
            O.b('Dentil',k*.129,-.594,5.408,.067,.057,.083,'gcMarl')
        for j in(-1,1):
            O.b('Concealed uplighter',j*.967,-.551,5.578,1.335,.092,.063,'glBone')
            O.b('Glass lens',j*.967,-.557,5.615,1.291,.083,.026,'gcSky')
    with g.prototype(LAMP):
        for s in(-1,1):
            O.b('End',s*1.376,0,0,.029,.207,.077,'gcMesh',.004)
            O.b('Rail',0,s*.093,.017,2.754,.023,.019,'gcBrass')
            O.col('Coupling',s*.991,0,.064,.023,.094,'gcMesh',10)
            O.col('Ceiling rose',s*.991,0,1.779,.054,.037,'glGalvanized',12)
        O.b('Cover',0,0,.038,2.763,.194,.026,'gcBrass',.004)
    with g.prototype(PRESS):
        for z in (1.151,2.143):
            O.b('Caption',0,-.221,z,.132,.013,.044,'gcBrass',.001)
            O.b('Slip',0,-.229,z,.117,.004,.029,'glParchment')
            O.b('Print',0,-.232,z,.063,.002,.008,'glInk')
        for s in (-1,1):
            O.b('Nosing',s*.804,-.205,1.459,.025,.039,2.783,'glMaple',.002)
            O.b('Foot',s*.804,-.199,.079,.064,.041,.097,'glWalnut',.003)
    with g.prototype(LINING):
        # The exterior brickwork starts at abs(x)=11.5535. Line it with a
        # wall starting behind the pane and ending before the outer wythe.
        # The luminous pane remains in the old timber window. The hood covers
        # the underside of the old arch as seen from a seat below the spring.
        O.b('Dry lining',0,.107,2.805,PITCH,.086,5.621,'gcStucco')
        for s in(-1,1):
            O.b('Recess',s*1.478,-.038,2.011,.194,.176,2.997,'gcPutty',.004)
            O.b('Frame edge',s*1.412,-.124,2.012,.035,.049,3.036,'gcMarl',.002)
            O.b('Staff bead',s*1.313,-.073,2.026,.035,.057,2.932,'gcPearl',.003)
            O.b('Lift',s*.746,-.105,.631,.131,.026,.019,'gcBrass',.002)
            for u in (-1,1):
                O.b('Lug',s*.746+u*.055,-.086,.628,.019,.043,.032,'gcBrass',.002)
            O.rod('Pipe',(s*1.225,-.131,.013),(s*1.225,-.131,.327),.017,'gcMarl',8)
            O.rod('Spigot',(s*1.093,-.131,.338),(s*1.249,-.131,.338),.021,'gcMarl',8)
            O.col('Thermostat',s*1.225,-.131,.356,.041,.094,'gcPearl',10,.035)
        O.b('Skirting',0,-.012,.064,PITCH,.194,.119,'gcRim',.003)
        O.b('Lower fillet',0,-.161,.446,2.973,.167,.042,'glAsh',.004)
        O.b('Upper fillet',0,-.423,.535,2.943,.031,.047,'glWarmTimber',.003)
        O.b('Rail',0,-.089,3.48,2.675,.088,.044,'gcPearl',.002)
        for m,prof in (('gcTorus',((.246,.0),(.173,-.112),(.157,-.128))),
                       ('gcPearl',((.157,-.128),(.128,-.151),(.098,-.132))),
                       ('gcMarl',((.098,-.132),(.077,-.115),(.021,-.092))),
                       ('gcPutty',((.021,-.092),(-.024,-.097),(-.024,.031)))):
            ribbon('Lunette reveal',[[O.p((1.3245+r)*cos(k*pi/32),y,
                   3.489+(1.239+r)*sin(k*pi/32)) for k in range(33)]
                   for r,y in prof],m,smooth=False)

def aisle():
    g.group(ZONE+'Nave • gilded orders')
    arcade_prototypes()
    for s in(-1,1):
        q=NAVE.at(5.041*s,0,-s*T)
        for i in range(8):
            y=START+i*PITCH
            q.ins(PIER,-s*y,0)
        for i in range(7):
            y=START+(i+.5)*PITCH
            q.ins(BAY,-s*y,0)
            q.ins(LAMP,-s*y,2.677,3.797)
            q.ins(LINING,-s*y,11.39-5.041)
            if i%3!=1:
                q.ins(PRESS,-s*y,.689,0,s=(1.367,1,1.101))

def recess_lamps():
    """The UCL Main Library Review, 17 November 2023, shows a pair of lit
    tubular heads on a metal standard, a dark work surface and lighter oak
    edge. The 2016 Library Committee report §5.2 mentions reading positions
    in recesses. Put this assembly at the secondary window seats. Its exact
    location is inferred. The 2024 axial view still shows uninterrupted
    grilles on the six central desks.
    https://www.ucl.ac.uk/library/news/2023/nov/main-library-review
    https://bpb-eu-w2.wpmucdn.com/blogs.ucl.ac.uk/dist/b/209/files/2016/03/New-Report-from-the-Director-of-UCL-Library-Services-to-Library-Committee-on-the-implementation-of-the-UCL-Library-Services-Strategy.pdf#page=16
    """
    g.group(ZONE+'Reading places • side lights')
    label='Donaldson • twin window desk lamp'
    with g.prototype(label):
        O.b('Mat',0,0,.79,1.837,.727,.009,'gcInk',.003)
        for s in(-1,1):
            O.b('Fillet',0,s*.372,.791,1.867,.012,.009,'glMaple',.002)
            O.b('Fillet',s*.924,0,.791,.012,.741,.009,'glMaple',.002)
            O.b('Socket lid',s*.116,.284,.798,.131,.082,.009,'glGalvanized',.002)
            O.b('Finger notch',s*.116,.253,.803,.049,.013,.002,'gcSlot',.001)
        O.col('Foot',0,.263,.801,.058,.019,'gcSteel',20,.052)
        O.col('Stem',0,.263,1.033,.014,.469,'gcSteel',12)
        O.col('Collar',0,.263,1.259,.022,.079,'gcSteel',14)
        for s in(-1,1):
            p=O.at(0,.263,-s*.192)
            p.rod('Radius arm',(0,0,1.27),(s*.793,0,1.27),.012,'gcSteel',10)
            p.rod('Shade',(s*.031,0,1.245),(s*.793,0,1.245),.027,'gcSteel',16)
            p.rod('Glass',(s*.067,-.009,1.226),(s*.779,-.009,1.226),.011,'gcSky',8)
            p.rod('Stop',(s*.786,0,1.245),(s*.806,0,1.245),.031,'gcSteel',12)
            p.b('Rocker switch',s*.713,-.027,1.247,.019,.009,.012,'gcInk',.002)
    for side in(-1,1):
        for j in(1,4):
            u=NAVE.at(9.811*side,START+(j+.5)*PITCH,-side*T)
            u.ins(label,0,0)
            u.light('Donaldson | window lamp',0,.121,1.204,
                    1.839,1.298,.121,(0,-.046,.792),(1.,.892,.774))
