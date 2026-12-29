"""Ground-floor changes inside 25 Gordon Street, x across, y in, z AMSL proxy.
The public photos are read as dimensional and colour references, never decals.
"""
from maths14_parts import *

def _flushed(f,w,h,z,glass,frame,th=.04,name='Door light'):
    f.b(0,0,z,w-.02,.012,h-.02,glass,name)
    f.beadframe(0,0,z,w,h,.078,th,frame,name+' • stile')

def entrance():
    section('20 Number 25 • threshold')
    # Clear 1540 mm between the rebated blacks. Both metal-shod leaves stand
    # open. Individual kickplates and stainless pulls remain visible inside.
    for s in(-1,1):
        rect(s*.821,.048,1.195,.102,.243,2.187,'Blacktrim','Rebated jamb')
        rect(s*.881,-.016,1.166,.046,.242,2.145,'Iron','Weather strip')
        f=Face(s*.77,.061,s*1.569).at(-s*.381)
        f.b(0,0,.445,.761,.063,.676,'Blacktrim','Door leaf')
        for i in(-1,1):f.b(i*.341,0,1.519,.079,.063,1.484,'Blacktrim','Door stile')
        f.b(0,0,2.237,.761,.065,.107,'Blacktrim','Top rail')
        # The opaque lower panel is recessed, upper glazed light punched
        # through by using separate timber rails instead of solid backing.
        f.b(0,0,1.493,.619,.014,1.384,'Toughened','Top light')
        f.beadframe(0,.054,1.485,.675,1.425,.045,.032,'Iron','Glazing bead')
        f.beadframe(0,-.052,1.485,.675,1.425,.045,.032,'Iron','Glazing bead')
        for d in(-1,1):
            f.beadframe(0,d*.039,.512,.672,.478,.031,.033,'Iron','Raised field')
            f.b(0,d*.04,.189,.711,.015,.151,'Steel','Kick plate')
            f.tube((-s*.257,d*.134,.966),(-s*.257,d*.134,1.334),.017,'Nickel','D pull',12)
            for u in(.982,1.321):
                f.tube((-s*.257,d*.039,u),(-s*.257,d*.134,u),.013,'Nickel','Pull boss')
                f.disk(-s*.257,d*.049,u,.025,.022,'Steel','Escutcheon')
        for z in(.28,1.09,2.096):rod(s*.77,.071,z,.021,.114,'Steel','Knuckle',8)
        f.b(0,.058,2.222,.347,.061,.066,'Black','Overhead closer')
        wire(f.p(s*.17,.055,2.259),(s*.848,.126,2.297),.011,'Steel','Closer arm')
    rect(.0,.048,2.339,1.759,.235,.104,'Blacktrim','Fanlight transom')
    rect(.0,.066,.096,1.884,.352,.027,'Nickel','Saddle')
    for j in range(6):rect(0,-.033+j*.037,.112,1.62,.007,.006,'Steel','Anti-slip')
    # Access reader at 1150 mm above finished approach, right as seen on arrival.
    FR.b(1.064,.303,1.255,.215,.071,.215,'Blacktrim','Bottom reader')
    FR.beadframe(1.064,.344,1.255,.175,.186,.011,.009,'Nickel','Hairline frame')
    FR.b(1.064,.357,1.304,.078,.014,.017,'Ready','Status strip')
    for j in range(3):FR.arc(1.046,1.234,.015+.012*j,.018+.012*j,.343,.35,'Nickel',
                          'Contactless',-.72,.72,5)

def vestibule():
    section('21 Recessed door mat and display cases')
    rect(0,1.244,.094,2.21,2.094,.028,'Mat','Entrance mat')
    for j in range(65):
        y=.225+.031*j
        rect(.0,y,.108,2.134,.012,.007,'Obsidian','Ribbed scraper')
    for y in(.208,2.233):rect(0,y,.109,2.141,.034,.009,'Steel','Mat well')
    for s in(-1,1):
        # Uprights, recessed case and inner corner catches. With the shop on
        # the left, and a small case on the right looking into the lobby.
        rect(s*1.096,1.205,1.407,.108,1.938,2.655,'White','Door return')
        f=Face(s*1.105,1.176,-s*pi/2)
        f.b(0,.008,1.484,1.565,.073,1.789,'Birch','Maple display recess')
        f.b(0,.051,1.488,1.438,.018,1.668,'Ash' if s==1 else 'Grape','Fabric backing')
        for j in range(3):f.b(0,.121,.69+.523*j,1.418,.123,.014,'Nickel','Shelf lip')
        f.beadframe(0,.098,1.485,1.532,1.751,.172,.051,'Edge','Rebated trim')
        for v in(-.354,.354):
            f.b(v,.187,1.486,.709,.009,1.629,'Clear','Case front')
            f.disk(v*.146,.201,1.341,.016,.008,'Steel','Cabinet key')
        # Folded scarves, campus cards and colour swatches. All objects are
        # deliberately generic. No personal notices or names are recreated.
        for j in range(3):
            for i,c in enumerate(('Marine','Grape','Signal','White')):
                u=-.502+i*.335
                if j==2:
                    f.b(u,.09,1.954,.263,.021,.354,c,'College print')
                    f.label(u,.105,1.963,'UCL',.083,'Ivory' if i!=3 else 'Marine',.04,0)
                    for h in range(3):f.b(u,.106,1.849+h*.019,.152,.008,.004,'Egg','Copy')
                else:
                    z=.728+j*.523
                    for l in range(2+i%3):f.b(u,.119,z+l*.052,.287,.090,.048,c,'Folded jersey')
                    f.b(u,.165,z+.04,.047,.008,.091,'Gold','Paper tag')
        f.b(0,.135,2.277,1.383,.065,.016,'Strip','Display LED')
        f.b(0,.1,.355,1.62,.108,.503,'White','Toe panel')
    rect(0,1.206,2.768,2.156,1.941,.126,'White','Low soffit')
    rect(0,1.229,2.695,1.014,.396,.035,'Steel','Tray')
    rect(0,1.229,2.677,.967,.368,.023,'Opal','Diffuser')
    # AccessAble distinguishes a single pull door and its fixed extension
    # leaf. In plan the opened leaf projects back into the vestibule. The
    # leading stile sits off the central passage, with a manual D pull.
    rect(0,2.14,2.498,2.255,.201,.419,'Egg','Transom lining')
    rect(0,2.141,2.331,2.201,.202,.161,'Iron','Door head')
    for s in(-1,1):
        f=Face(s*.795,2.144)
        _flushed(f,.55,2.127,1.18,'Clear','Blacktrim',.037,'Extension leaf' if s>0 else 'Sidelight')
        f.b(0,-.042,.206,.541,.01,.17,'Steel','Brush plate')
        for i in range(4):f.b(-.175+.115*i,.031,1.326,.052,.015,.025,'Ivory','Manifestation')
        rect(s*1.095,2.127,1.264,.064,.241,2.32,'Steel','Stop')
        if s>0:
            f.b(-.216,.044,1.093,.045,.02,.17,'Steel','Thumbturn')
            f.disk(-.216,.076,1.091,.014,.04,'Nickel','Catch')
    q=Face(-.56,1.619,-pi/2)
    _flushed(q,1.043,2.127,1.18,'Clear','Blacktrim',.048,'Open pull door')
    q.b(0,.046,.192,1.025,.018,.154,'Steel','Scuff guard')
    for i in range(8):q.b(-.388+.112*i,.015,1.326,.045,.015,.027,'Ivory','Manifestation')
    for s in(-1,1):
        q.tube((.401,.099*s,.913),(.401,.099*s,1.361),.015,'Nickel','D handle',9)
        for z in(.946,1.336):q.tube((.401,.037*s,z),(.401,.099*s,z),.013,'Steel','Return')
    q.b(-.253,-.057,2.192,.278,.057,.067,'Blacktrim','Closer')
    wire((-.51,1.923,2.212),(-.416,2.072,2.289),.012,'Steel','Hydraulic arm')
    # 'see you' panel at the outside of the entry. The centre remains clear
    # so the inherited first-person approach can continue in a straight line.
    section('22 Hanger to café • tiled public floor')
    # Existing subfloor z=.079. New finishes remain in the same step budget
    # as the adjacent shop and cafe (finished .1055 and .1045 respectively).
    block(-1.109,5.812,2.234,7.943,.078,.093,'Joint','Terrazzo bedding')
    block(1.14,5.786,.171,2.233,.078,.095,'Joint','Reception bedding')
    def tiles(x,X,y,Y,n,m,mat='Terrazzo'):
        for i in range(n):
            for j in range(m):
                rect(x+(i+.5)*(X-x)/n,y+(j+.5)*(Y-y)/m,.098,
                     (X-x)/n-.002,(Y-y)/m-.002,.012,mat,'Ground aggregate')
    tiles(-1.11,5.822,2.234,7.943,9,7)
    tiles(1.14,5.786,.174,2.234,6,3)
    # Entrance rug and dark inlaid border, visible below the lower counter.
    rect(.026,2.827,.108,2.15,1.176,.008,'Band','Barrier mat')
    for x in(-1.009,1.076):rect(x,2.825,.113,.017,1.146,.005,'Iron','Mat frame')
    rect(1.861,3.50,.106,.122,3.232,.005,'Band','Desk floor band')
    rect(2.73,5.112,.106,1.856,.114,.005,'Band','Desk return band')
    # Recessed aluminium trim at adjacent public flooring changes.
    rect(-1.14,3.89,.105,.09,2.518,.008,'Steel','Shop threshold')
    rect(5.809,6.61,.105,.169,2.442,.008,'Steel','Cafe threshold')

def technology(f,u,z):
    # monitor VESA arm, paper trays and public-facing screen
    f.b(u,-.43,z+.022,.328,.173,.028,'Iron','Foot')
    f.b(u,-.397,z+.195,.051,.045,.341,'Steel','Stand')
    f.b(u,-.36,z+.304,.582,.067,.335,'Blacktrim','Monitor')
    f.b(u,-.396,z+.31,.542,.012,.297,'BlueSign','Monitor glass')
    f.b(u,-.322,z+.265,.243,.019,.093,'Obsidian','Display vent')
    for j in range(9):f.b(u-.094+j*.023,-.31,z+.265,.008,.008,.055,'Iron','Vent slot')
    f.b(u,-.648,z+.019,.429,.138,.029,'Blacktrim','Keyboard')
    for i in range(4):f.b(u,-.651+i*.027,z+.037,.394,.013,.009,'Lathe','Keyboard rows')
    f.path([(u+.03,-.371,z+.187),(u+.038,-.487,z+.05),(u+.13,-.572,z+.031),
            (u+.24,-.776,z+.031),(u+.28,-.814,z-.37)],.006,'Iron','Monitor lead')

def reception():
    section('23 Welcome • birch and orange')
    f=Face(2.17,3.436,-pi/2)
    # Camera facing towards +x. Negative u is the low left end of the counter.
    f.wall(-1.490,1.50,-.735,-.061,.102,.178,'Band','Dark kick')
    f.wall(-.615,1.498,-.721,-.013,.17,1.121,'Birch','Reception counter')
    f.wall(-.595,1.482,-.019,.002,.193,1.092,'Birch','Maple face')
    f.wall(-.642,1.51,-.766,.045,1.097,1.159,'Birch','Hand rail',.005)
    f.wall(-.643,1.511,.041,.052,1.098,1.119,'Edge','Laminated edge')
    f.label(.421,.009,.683,'Welcome',.422,'Marine',-.020,.006,1.e-4,1.899)
    # Deliberately open knee space. Low top is 736 mm above the tile.
    f.wall(-1.512,-.617,-.708,.022,.793,.840,'Birch','Low writing ledge',.004)
    f.wall(-1.504,-1.451,-.683,.001,.107,.805,'Birch','Desk end')
    f.wall(-1.47,-.618,-.737,-.576,.107,.808,'Edge','Spreader')
    f.b(-1.032,.005,.804,.936,.036,.012,'Edge','Low edge')
    # Clip-on receiver and black kiosk unit, as seen on the actual desk.
    f.b(-.757,.003,.965,.211,.092,.241,'Blacktrim','Counter unit')
    f.b(-.757,.059,1.079,.182,.055,.084,'Iron','Counter display')
    f.b(-.757,.088,1.080,.132,.009,.055,'Display','Blue window')
    for i in range(5):f.b(-.758,.052,.903+i*.022,.174,.017,.007,'Steel','Vent')
    for j in range(2):technology(f,-.134+j*.953,1.156)
    # Protective screen with sound slot, top rail, gasket and panel clips.
    for j in range(3):
        f.b(-.56+j*.987,-.158,1.613,.021,.046,.918,'Nickel','Screen upright')
        f.b(-.56+j*.987,-.163,1.208,.074,.095,.095,'Nickel','Clamp')
    f.b(.426,-.158,2.072,2.013,.032,.027,'Steel','Head rail')
    for j in range(2):
        f.b(-.067+j*.987,-.163,1.69,.972,.009,.751,'Clear','Protective screen')
    # Paper trays and a stack of small cards, deliberately no readable data.
    for i in range(4):
        f.b(-1.277+i*.085,-.262,.899,.083,.119,.105,'Green','Leaflet tray')
        for j in range(2):
            f.b(-1.277+i*.085,-.269-.046*j,.956+.036*j,.069,.026,.136,
                ('Ivory','RedSign','BlueSign','Gold')[(i+j)%4],'Coloured insert')
    f.b(1.206,-.053,1.242,.263,.024,.167,'Toughened','Notice stand')
    f.b(1.206,-.038,1.241,.252,.008,.148,'Ivory','Information')
    f.label(1.206,-.031,1.224,'INFO',.061,'Print',.044,0)
    f.b(1.206,-.14,1.167,.26,.177,.009,'Steel','Notice base')
    # Red-orange brand wall, very dark disc and line breaks copied from the
    # measured reception photograph. White surrounds and a real staff gap.
    f.wall(-1.939,1.981,-2.277,-2.122,.08,3.027,'White','Reception wall')
    f.wall(-1.557,1.537,-2.125,-2.070,.089,2.882,'Signal','Painted reveal')
    f.wall(-1.584,1.589,-2.126,-2.065,2.833,2.901,'OrangeSign','Vinyl strip')
    f.disk(.13,-2.044,2.021,.655,.03,'Marine','Union disc',56)
    for i,(txt,sz) in enumerate((('STUDENTS’',.157),('UNION',.180),('UCL',.139))):
        f.label(.13,-2.036,2.184-.192*i,txt,sz,'Ivory',.018,.003)
    f.b(-1.186,-2.054,1.693,.326,.014,.443,'Ivory','A4 pocket')
    f.b(-1.186,-2.04,1.815,.252,.011,.043,'BlueSign','A4 heading')
    for i in range(8):f.b(-1.19,-2.039,1.763-i*.026,.204 if i%3 else .178,.014,.009,'Band','A4 body')
    # Office doors, drawer front, swivel chairs behind the counter.
    for j in range(3):
        u=-.925+j*.921
        f.b(u,-1.875,.516,.895,.381,.764,'Birch','Low back storage')
        for i in range(2):
            f.b(u+(i-.5)*.422,-1.676,.525,.417,.026,.712,'Edge','Cabinet')
            f.b(u+(i-.5)*.156,-1.654,.667,.021,.033,.141,'Steel','Drawer pull')
    f.b(0,-1.89,.929,2.873,.476,.073,'Birch','Back worktop')
    for i in range(3):
        f.b(-1.001+i*.244,-1.918,1.077,.226,.271,.226,'Ply','Archive carton')
        f.b(-1.001+i*.244,-1.779,1.098,.117,.014,.068,'Ivory','Tab')
    for i in range(2):
        u=-.113+i*.996
        f.tube((u,-1.207,.153),(u,-1.207,.603),.035,'Steel','Desk chair stem')
        f.b(u,-1.217,.614,.472,.404,.095,'Slate','Chair seat',.013)
        f.b(u,-1.409,.888,.457,.084,.473,'Blacktrim','Chair back',.02)
        for j in range(5):
            t=j*tau/5
            f.tube((u,-1.2,.203),(u+.277*cos(t),-1.2+.255*sin(t),.16),.018,'Black','Chair leg')
    # White side jambs frame the actual view of the counter, with an access
    # door adjacent and a picture rail returning toward the cafe.
    block(2.12,4.463,1.605,1.84,.089,3.039,'White','Reception return')
    block(2.11,2.289,1.62,1.92,.083,3.018,'White','Reception jamb')
    block(2.11,2.263,1.84,4.987,2.57,3.015,'White','Reception header')
    f.b(0,.062,2.576,2.946,.029,.024,'Skirt','Shadow line')
    block(3.378,4.46,5.009,5.222,.082,3.033,'Egg','Staff return')
    block(2.119,3.392,5.014,5.173,2.28,3.023,'Egg','Staff door head')
    Front=Face(2.744,5.139,pi)
    Front.b(0,0,1.195,1.21,.087,2.184,'Skirt','Office door')
    Front.beadframe(0,.083,1.205,1.281,2.209,.132,.076,'White','Door casing',False)
    Front.b(.387,.057,1.611,.172,.044,.631,'Haze','Vision panel')
    Front.b(.407,.097,1.207,.167,.061,.031,'Steel','Lever')

def elevators():
    section('25 Mathematics • lift lobby')
    # The third lift faces the two stair starters. It is provided by the
    # separate circulation retrofit beyond y=13.28. Only the pair is here.
    rect(3.39,10.602,.094,4.796,5.319,.024,'Carpet','Blue floor')
    rect(3.39,7.937,.105,4.798,.041,.009,'Nickel','Reducer')
    block(-1.108,1.068,7.837,8.023,.081,3.061,'White','End wall')
    block(5.642,5.801,7.836,13.279,.081,3.058,'Egg','Stair lobby lining')
    block(5.557,5.649,7.956,13.278,.109,1.256,'Ash','Impact lining')
    block(5.516,5.665,8.027,13.275,.092,.232,'White','Base board')
    block(5.570,5.661,8.025,13.276,1.246,1.269,'Skirt','Panel cap')
    x=1.056
    f=Face(x,0,pi/2)
    # The plain frame adjacent to the stairs carries the floor index. The
    # bespoke three-panel identification intentionally leaves out office data.
    f.wall(7.934,10.759,-.172,.0,.081,3.038,'Lift','Return lining')
    f.wall(7.949,10.722,-.003,.039,.104,.205,'Egg','White skirting')
    f.b(8.673,.023,1.201,1.019,.073,2.181,'Skirt','Service leaf')
    f.beadframe(8.673,.065,1.231,1.073,2.261,.098,.063,'White','Liner',False)
    f.b(8.673,.078,.257,.939,.036,.183,'Steel','Scuff guard')
    f.b(8.994,.063,1.652,.137,.043,.571,'Frost','Vision glass')
    f.beadframe(8.994,.104,1.652,.175,.524,.045,.026,'Nickel','Glass stop')
    f.b(8.364,.095,1.116,.069,.043,.201,'Steel','Lock')
    f.b(8.437,.134,1.125,.175,.062,.024,'Steel','Lever')
    f.b(8.686,.128,2.225,.384,.071,.077,'Steel','Closer')
    # Typography seen on the approach to the lift pair.
    def vertical(u,z,txt,size,color,dist):
        f.label(u,dist,z,txt,size,color,.004,.002,pi/2)
    vertical(9.594,1.426,'UCL Mathematics',.204,'Marine',.012)
    for j in range(7):
        f.b(9.56+.014*j,.021,2.463,.009,.021,.271-abs(j-3)*.047,'Grape','Strip motif')
    f.b(10.21,.029,1.536,.681,.044,1.052,'Blacktrim','Floor index')
    f.b(10.20,.055,1.972,.625,.009,.012,'Gold','Header line')
    f.label(10.202,.065,1.908,'25 Gordon Street',.060,'Ivory',.018,0)
    for i,(a,b) in enumerate((('8','Mathematics'),('7','Mathematics'),('6','Office 610'),
                              ('5','Teaching'),('4','Mathematics'),('3','Phineas'),
                              ('2','Volunteering'),('1','Advice'),('G','Welcome'))):
        z=1.801-.087*i
        f.label(9.972,.062,z,a,.063,'Gold',.017,0)
        f.label(10.280,.064,z,b,.048,'Ivory',.018,0,limit=.423)
        f.b(10.204,.055,z-.016,.589,.006,.003,'Lead','Divider')
    for u in(9.914,10.513):
        for z in(1.063,2.012):f.disk(u,.067,z,.012,.022,'Nickel','Fixing',8)
    # Double landing fronts, with flush stainless steel reveals, alert
    # light, dark coin-rubber floor and a *physical* open 1.10 x 1.20 car.
    f.wall(10.739,13.273,-.198,0,2.329,3.038,'Lift','Lift lintel')
    for a,b in ((10.74,10.808),(11.762,12.085),(13.034,13.273)):
        f.wall(a,b,-.21,.009,.079,2.345,'Lift','Lift pier')
    for i,u in enumerate((11.285,12.56)):
        q=f.at(u)
        for s in(-1,1):
            q.b(.438*s,.007,1.219,.076,.184,2.243,'Steel','Steel landing jamb')
            q.b(.399*s,.056,1.211,.017,.051,2.179,'Nickel','Polished arris')
        q.b(0,.008,2.309,.966,.188,.073,'Steel','Lintel')
        q.b(0,.056,2.267,.795,.042,.019,'Nickel','Inner lip')
        q.b(0,-.054,.104,.957,.209,.017,'Nickel','Floor saddle')
        for j in range(3):q.b(0,-.109+j*.046,.115,.838,.009,.006,'Black','Sill track')
        q.b(0,-.081,.114,.928,.102,.008,'Steel','Car sill')
        q.b(0,.009,2.542,.233,.036,.103,'Blacktrim','Storey indicator')
        q.label(0,.031,2.558-.052,'G',.073,'OrangeSign',.015,0)
        if i:
            for s in(-1,1):
                q.b(s*.201,-.028,1.203,.398,.069,2.172,'Steel','Sliding leaf')
                q.b(s*.39,.009,1.203,.019,.014,2.167,'Nickel','Joggled return')
            q.b(0,-.044,1.209,.82,.017,2.164,'Black','Light seal')
        else:
            q.wall(-.557,.557,-1.376,-.151,.075,.111,'Black','Rubber car floor')
            q.wall(-.577,.577,-1.411,-1.361,.107,2.443,'Steel','Car back')
            q.wall(-.541,.541,-1.356,-1.336,1.154,2.16,'Nickel','Mirror')
            q.beadframe(0,-1.328,1.643,1.115,1.061,.038,.026,'Steel','Mirror frame')
            for s in(-1,1):
                q.b(s*.574,-.742,1.243,.041,1.294,2.267,'Steel','Car side wall')
                q.b(s*.554,-.742,.242,.021,1.285,.246,'Nickel','Car skirting')
                q.b(s*.482,-.142,1.181,.168,.043,2.14,'Lead','Door pocket')
                q.b(s*.398,-.135,1.166,.009,.016,2.041,'Ready','Light curtain')
                q.tube((s*.475,-1.275,1.023),(s*.475,-.294,1.023),.029,'Nickel','Car handrail',10)
                for h in(-1.186,-.353):
                    q.tube((s*.477,h,1.023),(s*.55,h,1.023),.019,'Steel','Saddle')
            q.tube((-.496,-1.25,1.023),(.496,-1.25,1.023),.029,'Nickel','Mirror rail',10)
            for r in range(13):
                for j in range(11):
                    q.tube((-.476+.094*j,-.247-r*.086,.112),
                           (-.476+.094*j,-.247-r*.086,.115),.023,'Mat','Raised penny',6)
            q.b(0,-.767,2.379,1.138,1.242,.063,'Steel','Cassette')
            for v in(-.422,-1.11):
                for sign in(-1,1):q.tube((.32*sign,v,2.347),(.32*sign,v,2.329),.071,'Strip','Downlight',12)
    p=f.at(11.932)
    p.b(0,.037,1.674,.268,.077,.314,'Steel','Annunciator')
    p.b(0,.082,1.692,.164,.019,.072,'Black','LED')
    p.label(0,.094,1.677,'G  G',.049,'OrangeSign',.02,0)
    p.b(0,.054,1.187,.147,.069,.278,'Steel','Call strip')
    for i in(0,1):
        p.disk(0,.096,1.142+i*.106,.038,.028,'Iron','Button bezel')
        p.disk(0,.107,1.142+i*.106,.029,.012,'Nickel','Call')
    p.b(0,.021,.899,.137,.038,.142,'Blue','Lift icon')
    p.label(0,.045,.871,'i',.103,'Ivory',.02,0)
    # Return wall, shallow-framed programme and a black handrail.
    q=Face(5.55,11.34,-pi/2)
    q.b(.671,.042,1.854,1.872,.07,.929,'BlueSign','Department frame')
    q.beadframe(.671,.093,1.854,1.893,.96,.091,.047,'Black','Notice trim')
    for j in range(5):
        u=-.032+j*.349
        q.b(u,.085,1.863,.308,.017,.525,'Ivory','Student posting')
        q.b(u,.096,2.054,.282,.009,.074,('Signal','Marine','Mint','Wine','Gold')[j],'Top banner')
        for h in range(8):q.b(u,.099,1.944-h*.031,.181 if h%3 else .201,.006,.008,'Ash','News')
    q.tube((-1.841,.12,1.063),(3.3,.12,1.063),.026,'Iron','Rail',9)
    for i in range(6):
        u=-1.801+1.012*i
        q.tube((u,.033,.975),(u,.118,1.055),.014,'Steel','Lift lobby bracket')

def passage():
    section('24 Welcome area • corridor')
    # Framed opening and shallow lintel from the terrazzo floor through to
    # the blue carpet. Open leaves are parked *outside* the camera track.
    block(1.057,2.234,7.932,8.096,.094,2.52,'White','Left nib')
    block(4.486,5.771,7.931,8.096,.094,2.52,'White','Right nib')
    block(1.044,5.781,7.923,8.102,2.498,3.027,'White','Double lobby lintel')
    f=Face(3.356,7.932)
    for t in(-1,1):
        f.b(1.105*t,.041,1.249,.078,.225,2.287,'Blacktrim','Door jamb')
        u=f.at(1.077*t,-.094,-t*pi/2).at(-t*.489)
        _flushed(u,.974,2.196,1.221,'Toughened','Iron',.068,'Lobby door')
        for s in(-1,1):
            u.b(0,s*.045,.253,.943,.024,.235,'Steel','Kickplate')
            u.b(0,s*.044,1.269,.932,.012,.041,'Skirt','Contrast marking')
            u.tube((-.329*t,.112*s,.857),(-.329*t,.112*s,1.386),.017,'Nickel','Pull',10)
            for z in(.886,1.359):u.tube((-.329*t,.034*s,z),(-.329*t,.114*s,z),.011,'Steel','Pull end')
        u.b(0,.058,2.236,.278,.111,.093,'Steel','Overhead closer')
    f.b(0,.011,2.386,2.247,.216,.117,'Blacktrim','Head stop')
    f.b(0,.062,2.679,2.161,.061,.343,'Marine','Upper floors')
    f.label(0,.101,2.644,'Mathematics',.152,'Ivory',.014,.003)
    f.label(.813,.101,2.648,'4 – 8',.093,'Gold',.014,0)
    f.shape([(-.891,2.712),(-.831,2.792),(-.775,2.712)],.104,.112,'Ivory','Up')
    f.b(-.833,.109,2.678,.027,.011,.091,'Ivory','Arrow stem')
    # Cafe-edge infill and a low notice gallery complete the turn to the
    # right after the reception. The Hanger entrance remains at y=3.86.
    u=Face(-1.097,6.43,pi/2)
    u.b(0,.027,1.856,1.964,.061,1.048,'Slate','Events')
    u.beadframe(0,.065,1.855,1.966,1.052,.058,.035,'Birch','Notice surround')
    for j,c in enumerate(('Grape','Teal','Signal','BlueSign')):
        q=u.at(-.69+j*.462,.067)
        q.b(0,.008,1.877,.399,.016,.68,c,'Student print')
        q.disk(.019,.034,1.821,.14,.013,'Gold'if j!=2 else 'Print','Graphic')
        q.label(0,.036,2.057,('ART','UCL','SU','LIVE')[j],.111,'Ivory',.014,0)
        q.b(.021,.034,1.625,.285,.006,.017,'Ivory','Line')
        q.b(-.018,.034,1.593,.21,.006,.014,'Ivory','Line')
    # Two compact tub chairs parked in a bay, away from the path to the lifts.
    for i,(x,y,a)in enumerate(((-.378,5.82,.26),(-.294,7.086,-.37))):
        q=Face(x,y,pi/2+a)
        c=('Teal','Slate')[i]
        q.b(0,0,.432,.689,.666,.227,c,'Waiting chair',.039)
        q.b(0,-.288,.714,.736,.146,.516,c,'Back cushion',.033)
        q.b(0,.046,.565,.592,.537,.079,'Slate' if i==0 else 'Teal','Seat pad',.022)
        for s in(-1,1):
            q.b(.319*s,.004,.606,.106,.635,.264,c,'Armrest',.022)
            for d in(-1,1):q.tube((.261*s,.235*d,.347),(.286*s,.264*d,.116),.019,'Seat','Leg')
    # Framed wall-mounted route panel, with no made-up named rooms.
    q=Face(4.437,4.029,pi/2)
    q.b(0,.023,1.751,1.362,.057,.956,'Ivory','What’s on')
    q.beadframe(0,.057,1.751,1.361,.944,.043,.027,'Skirt','Frame')
    q.b(0,.062,2.013,1.298,.011,.339,'Signal','Union colour')
    q.label(0,.073,1.946,'Students’ Union UCL',.11,'Ivory',.01,0,limit=1.216)
    for i in range(8):q.b(-.052,.067,1.756-i*.047,.938-.085*(i%3),.014,.014,'Band','Schedules')

def soffit():
    section('26 Corridor coffers • opal strips')
    # Ceiling is stepped from the shop lobby down to the lift approach.
    for x,X,y,Y,z in ((-1.145,5.783,2.246,7.933,3.084),
                       (1.115,5.792,.179,2.245,3.084),(1.034,5.772,7.94,13.28,2.974)):
        block(x,X,y,Y,z,z+.055,'White','Plaster ceiling')
        n=round((X-x)/.6096);m=round((Y-y)/.61)
        for i in range(1,n):rect(x+i*(X-x)/n,(y+Y)/2,z-.006,.009,Y-y,.013,'Skirt','T runner')
        for i in range(1,m):rect((x+X)/2,y+i*(Y-y)/m,z-.006,X-x,.009,.011,'Skirt','T cross')
        for j in range(2):
            u=x+.541+j*.458
            rect(u,Y-.467,z-.016,.345,.304,.034,'Egg','Vent')
            for i in range(11):rect(u-.121+.024*i,Y-.468,z-.034,.009,.218,.007,'Shade','Vent slot')
        rod(X-.613,Y-.716,z-.034,.091,.048,'Egg','Smoke head',16)
        rod(X-.613,Y-.716,z-.064,.067,.013,'Ash','Smoke head',16)
    for x,y,w,t,z in ((3.49,3.32,.51,1.24,2.932),(1.57,4.31,.49,.49,2.98),
                      (3.11,6.36,1.398,.36,2.953),(1.99,11.63,.39,1.39,2.813),
                      (4.31,10.128,.37,1.27,2.854),(4.27,12.298,.37,1.27,2.854),
                      (.355,5.373,.31,1.261,2.978),(4.808,4.783,.29,.991,2.949)):
        rect(x,y,z+.097,w+.084,t+.084,.069,'Skirt','LED tray')
        rect(x,y,z+.054,w,t,.024,'Strip','Opal sheet')
        for s in(-1,1):rect(x+s*w*.451,y,z+.159,.021,.036,.153,'Steel','Clip')
    # Close the returns across the low vestibule and the lift threshold.
    block(-1.118,1.127,2.066,2.258,2.672,3.123,'White','Doorhead face')
    block(1.036,5.773,7.907,8.052,2.964,3.188,'Egg','Lift transition')
def build():
    entrance()
    vestibule()
    reception()
    passage()
    elevators()
    soffit()

