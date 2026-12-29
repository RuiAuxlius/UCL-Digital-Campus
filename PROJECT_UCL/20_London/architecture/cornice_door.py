"""Terminal transoms, west exhibition entrances and low grilles.

The terminal stair solids and interior doors still come from the campus
layers. The two central entrances link through to the gallery suite when
it is active. The standalone exterior has the same bridges and shut doors.
"""
from cornice import *
from cornice_sash import architrave,hood
from cornice_stone import field,belt
DOOR=1.514
SILL=.676
HT=4.011
OAK='wcWood';SHELL='wcWorn';POLISH='wcPolish'

def word(f,x,t,z,title,h,m=WHITE):
    g.label('Sign',title,f.p(x,t,z),h,m,(pi/2,0,f.a),extrude=.00056,bevel=.00007)
def sheet(f,l,r,b,t,d,m='wcGlass2'):
    g.mesh('Glazing',[f.p(x,d,h)for x,h in ((l,b),(r,b),(r,t),(l,t))],[(0,1,2,3)],m)
def opening(f,ww,entry):
    landing=.094 if entry else .635
    architrave(f,ww,landing,HT)
    hood(f,HT,1.23 if entry else 1.303,ww,False,entry)
    w=ww*.5-.016
    for s in (-1,1):
        block(f,s*(w-.046),s*(w+.01),landing,4.025,-.241,-.066,POLISH,'Stop')
        block(f,s*(w-.045),s*(w-.007),landing,4.,-.187,-.044,METAL,'Door frame')
        for h in (1.429,1.706):
            f.rod((s*(w+.11),.043,h),(s*(w+.11),.158,h),.012,METAL,9)
            f.rod((s*(w+.11),.042,h),(s*(w+.11),.065,h),.033,METAL,12)
        f.rod((s*(w+.11),.153,1.43),(s*(w+.11),.153,1.711),.015,METAL,10)
    transom=3.047 if landing<.3 else 3.306
    for i in range(4):
        a=w*(i*.5-1)
        sheet(f,a,a+w*.5,transom+.029,3.989,-.127)
        if i:f.b(a,-.114,(4.011+transom)/2,.023,.046,4.011-transom,POLISH,'Transom bar')
    f.b(0,-.115,transom,ww,.141,.091,OAK,'Transom rail')
    f.b(0,-.058,transom-.048,ww,.056,.026,'wcIron','Lip')
    f.b(0,-.119,3.98,ww,.091,.056,OAK,'Head')
    f.rod((0,.241,4.581),(0,.263,4.581),.042,METAL,12)
    f.rod((0,.254,4.581),(0,.277,4.581),.031,'wcSteel',12)
def doors(f):
    # The 2026 view shows a dark transom outside and French doors behind.
    # Recess a full inner set of paired leaves about 1.6 m back.
    for s in(-1,1):
        c=s*.359
        for v in (-1,1):
            f.b(c+v*.307,0,1.922,.096,.109,2.466,OAK,'Oak stile',.003)
            f.b(c+v*.264,.046,2.278,.02,.031,1.401,SHELL,'Reed')
        for z,h in ((.852,.307),(1.511,.141),(3.079,.176)):
            f.b(c,.001,z,.549,.108,h,OAK,'Oak rail',.003)
        f.b(c,.003,1.224,.522,.086,.472,POLISH,'Door panel')
        f.b(c,.054,1.228,.441,.037,.376,OAK,'Recess panel',.007)
        f.b(c,.068,1.228,.369,.018,.29,SHELL,'Raised field',.006)
        sheet(f,c-.264,c+.264,1.579,2.991,.003,'wcGlass')
        f.b(c,.021,2.279,.018,.031,1.426,SHELL,'Bar')
        for i in range(1,4):
            f.b(c,.014,1.582+1.408*i/4,.519,.032,.019,OAK,'Glazing bar')
        f.b(c-s*.308,.062,1.76,.066,.013,.349,'wcGold','Plate')
        tube(f,[(s*.077,.058,1.599),(s*.077,.179,1.63),(s*.077,.189,1.899),(s*.077,.055,1.912)],
             .017,'wcGold',9,'Rounded pull')
        f.b(c,.054,1.818,.273,.014,.183,TRIM,'Notice',.003)
        f.rod((c,.057,1.838),(c,.074,1.838),.043,'wcBoard',12)
        for k in range(2):
            f.b(c,.067,1.783-k*.013,.226-.069*k,.017,.008,'wcIron','Instruction')
    f.b(0,-.016,3.211,1.608,.144,.129,POLISH,'Lining')
    for x in (-.784,.784):
        f.b(x,-.016,1.966,.143,.144,2.588,POLISH,'Lining')
    for x in (-.705,-.35,0,.35,.705):
        f.b(x,.023,3.629,.037,.101,.786,OAK,'Fanlight')
    sheet(f,-.711,.711,3.232,4.001,-.012)

def grate(f):
    f.b(0,0,.03,1.,1.721,.03,'wcFrame','Basement darkness')
    for i in range(18):
        f.b((i-8.5)/18,0,.046,.018,1.696,.027,'wcRain','Grille')
    for j in range(7):
        f.b(0,(j-3)*.271,.053,.999,.029,.026,METAL,'Tie')
    for s in(-1,1):
        f.b(.492*s,0,.047,.023,1.733,.048,'wcSteel','Angle')
        f.b(0,s*.855,.047,1.,.022,.046,'wcSteel','Angle')
def entrance(f,s):
    # Closed variant for a geometry-only exterior without gallery.
    from cornice_passage import bridge,FOYER
    bridge(f,s)
    g.instance(PORTAL,f.p(0,0,0))
    g.instance(SHUT,f.p(0,-1.644,FOYER-SILL))
    block(f,-.942,.942,4.009,4.237,-2.994,-.104,'wcBone','Inner passage')
    block(f,-.914,.914,.021,FOYER,-2.996,.035,'wcSlate','Mat')
    block(f,-.934,.934,.201,4.077,-2.999,-2.961,'wcWarm','Inner shadow')
    block(f,-.872,.872,3.557,4.069,-1.712,-1.598,'wcBone','Soffit')
    for k in (-1,1):
        block(f,k*.775,k*.984,.123,4.067,-2.998,-.099,'wcBone','Vestibule')
        block(f,k*.747,k*.81,.214,.418,-2.897,-.083,POLISH,'Dado')
        f.b(.754*k,-.784,2.134,.043,.549,1.008,'wcBoard','Door notices')
        for j in range(5):
            f.b(.729*k,-.749,2.404-j*.137,.016,.372,.011,'wcType','Direction')
def wayfinding(f,s):
    # Simplified orientation board, in the proportions and colour family
    # of the Two Centuries Here board in Michael Hall's photograph 031.
    p=f.offset(s*2.022,1.752)
    p.b(0,0,.316,.978,.351,.516,'wcZinc','Plinth',.008)
    p.b(0,0,1.473,.978,.122,1.827,METAL,'Case',.008)
    p.b(0,.068,1.477,.909,.039,1.743,'wcBoard','Exhibition panel')
    p.b(-.174,.091,2.113,.432,.008,.178,'wcBlue','Dates')
    word(p,-.161,.104,2.119,'UCL  200',.113)
    for i,(title,a) in enumerate((('Two',-.234),('Centuries',-.046),('Here',-.214))):
        word(p,a,.11,1.941-i*.133,title,.131,'wcType')
    word(p,-.057,.109,1.454,'Wilkins Building',.068)
    word(p,-.081,.109,1.377,'1826   /   2026',.051)
    for i in range(3):
        p.b(-.091,.097,1.248-i*.031,.549-i*.041,.012,.009,'wcType','Programme')
    for i in (-1,1):
        p.b(.177*i,.094,.904,.313,.013,.021,'wcType','Diagram')
        p.b(.311*i,.094,.954,.025,.013,.119,'wcType','Diagram')
        p.b(.311*i,.094,.864,.094,.013,.035,TRIM,'Room')
    p.b(0,.094,.904,.021,.013,.172,'wcType','Corridor')
    p.rod((0,.097,.875),(0,.115,.875),.058,'wcType',16)
    p.b(.079,.096,.77,.121,.008,.058,'wcBlue','Legend')
    p=f.offset(-1.361*s,.044)
    p.b(0,0,2.155,.651,.068,.238,METAL,'Wilkins plaque',.004)
    p.b(0,.037,2.155,.633,.017,.221,'wcShale','Patinated plaque')
    word(p,-.055,.052,2.127,'Wilkins Building',.052)
    word(p,.229,.052,2.219,'UCL',.052)

def prepare():
    import cornice_passage as hall
    hall.prepare()
    with g.prototype(PORTAL):opening(ORIGIN,DOOR,True)
    with g.prototype(JAMB):opening(ORIGIN,1.73,False)
    if set(RUNS)-hall.LINKED:
        with g.prototype(SHUT):doors(ORIGIN)
    with g.prototype(GRATING):grate(ORIGIN)
def build(q):
    q.group('21 · Exhibition entrances and terminal hoods')
    f=q.front(q.bays[5])
    import cornice_passage as hall
    if q.s in hall.LINKED:
        hall.passage(q)
        q.group('21 · Exhibition entrances and terminal hoods')
    else:entrance(f,q.s)
    wayfinding(f,q.s)
    g.instance(JAMB,q.front(q.door).p(0,0,0))
    # Allow a true interruption at the base of the sign.
    for a,b in ((16.193,abs(f.x)-1.579),
                (abs(f.x)+2.578,abs(q.door)-2.441)):
        count=max(1,round(b-a));dx=(b-a)/count
        for i in range(count):
            x=q.s*(a+(i+.5)*dx)
            g.instance(GRATING,(x,5.517,0),0,(dx,1,1))
        for s in (-1,1):
            x=q.s*(a+b)/2
            g.box('Grate surround',(x,5.517+s*.907,.034),(b-a,.092,.061),'wcZinc')
    if q.s>0:
        # Tie the newly exposed last bay to the original South Wing. No
        # change to the corridor with G17, or to the graduate-room walls.
        q.group('22 · Return to the South Wing')
        p=Face(51.872,5.406,-pi/2);a=-1.192;b=1.198
        block(p,a,b,.081,13.23,-.122,.015,STONE,'Junction return')
        belt(p,a,b)
        for i in range(10):
            block(p,a,b,.608+i*.402,.983+i*.402,-.017,.034,STONE,'Channels')
        for i in range(14):
            block(p,a,b,5.635+i*.403,6.034+i*.403,-.016,.042,BODY if i==10 else STONE,'Ashlar')
        block(p,a,b,6.336,6.441,.034,.126,CARVE,'Sill band')
        block(p,a,b,6.437,6.549,.032,.175,TRIM,'Sill band')
        g.instance(DENTIL,p.p(0,.012,12.824),p.a,((b-a)/BAY,1,1))
        g.instance(WREATH,p.p(0,.019,4.97),p.a)
BAY=3.58
