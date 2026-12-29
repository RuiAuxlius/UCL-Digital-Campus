"""Students' Union UCL. Two linked public interiors in the Bloomsbury frame.
See research/Union.md for the location record, source images and limitations.
The outside of No 25 belongs to north_hotel. Only this module requests its aperture.
"""
from math import pi,tau,atan2,ceil,hypot,cos,sin
from random import Random
from pathlib import Path
import json
import geo as g
from campus_api import excavate, area, camera, route
from bartlett_parts import Frame
from bartlett_ssees import extrude
from shapely.geometry import Polygon,box
from shapely import affinity
from north_physics import P
from north_parts import edge as ledge
import north_hotel

MATH_A=False
EXCLUDE={40269406,847530472,953962864,1073532207}
GH=.081;GL=3.569;PH=GH+3*GL
LH=.084;LB=-3.416;HL=3.65  # 23 Gower Place first floor above Lewis’s entrance datum
door,width=ledge(P,north_hotel.plan[0],north_hotel.plan[1])
A=Frame(door.x,door.y,GH,door.a)
B=Frame(-99.274,-65.424,LH,-.027)
PLAN=Polygon([door.un(*P.xy(*v))for v in north_hotel.plan])
SA=box(1.063,14.223,5.347,19.353)
SB=box(4.071,6.127,6.394,11.798)
U='54 Students’ Union UCL / 25 Gordon Street / '
V='55 Students’ Union UCL / Lewis’s / '
Data=Path(__file__).resolve().parents[2]/'19_Campus/geo/ways.json'
W={a['id']:a for a in json.loads(Data.read_text()) if a['id']in EXCLUDE}
def from_map(k):
    def local(x,y):return ((x-B.x)*B.ca+(y-B.y)*B.s,(B.x-x)*B.s+(y-B.y)*B.ca)
    return Polygon([local(*v)for v in W[k]['xy']]).buffer(0)
LEWIS=from_map(40269406)
PUB=from_map(847530472)
LOWER=from_map(953962864)
FARHA=from_map(1073532207)
assert not SB.intersects(FARHA)
def omit(group,name,mat,center,size):
    return group=='10 Central Campus / Lewis Building'
def prepare():
    north_hotel.UNION_OPEN=True
    # Ground sheets from 008 are cut only within the footprint, over the stairwell.
    for key in ('01 Site / Datum','10 Central Campus / Public realm'):
        excavate(key,(-96.668,-62.001,-4.43,-83.166,-48.461,.214))
PALETTE=dict(suPaper='E7E4DA',suPearl='D8D3C5',suPlaster='C9BEAB',suSlate='4E5157',
    suCloth='BEBEC1',suCloud='B0A796',suLimestone='B5AC96',suCut='CBC3AF',suLime='D4CAB8',
    suLead='696F74',suBlack='24242A',suCoal='303138',suSteel='8C8E90',suAl='A8A7A4',suBrass='C99857',
    suDark='35313A',suGrey='887E74',suPale='D7CCB7',suElm='B58D69',suBrown='775436',
    suOak='A3754C',suBirch='D6A567',suBeech='BB8A60',suAsh='C39974',suToffee='92603E',
    suTobacco='8C482A',suBelt='46312B',suLeather='914F32',suScarlet='B22838',suJade='174943',
    suNavy='213252',suIndigo='263A65',suBlue='304971',suBlueGrey='3D4D65',suPurple='4B345D',
    suRusset='D73B20',suTangerine='DD4D1C',suGold='FFB72B',suMango='E8A71B',suUcl='A658AD',
    suLilac='E359BD',suTeal='10A3A5',suCitrus='E6C33E',suGrass='4F7743',suOlive='38452C',
    suAmber='904028',suWine='672137',suCream='FAEDC8',suSilver='C3C4C3',suGlass='557587',
    suWhiteLamp='E3F1FF',suOpal='FFF1D4',suGoldLamp='FFB96A',suPinkLamp='F853D2',
    suBlueLamp='598BCC',suSky='C8DDF6',suTV='7AD3D9',suGreyLamp='FFEEDA',suViolet='6F3DCA',suMirror='EEEEEA',suTile='D7D6C9')
import union_hearth as hearth_fit
PALETTE.update(hearth_fit.PALETTE)
PALETTE.update(ubBrick='995739',ubClay='B37954',ubHigh='CB976F',ubAsh='94492E',ubDark='754739',
               ubDust='AB8772',ubSlate='505760',ubEtch='ADBFCC',ubGlaze='142639',ubCanary='F7CA44')
def apply_materials():
    import bpy,finishes
    hearth_fit.apply_materials()
    metals={'suBrass','suSteel','suAl','suBlack','suSilver','suLead'}
    woods={'suElm','suBrown','suOak','suBirch','suBeech','suAsh','suToffee','suBelt'}
    fabrics={'suTobacco','suLeather','suJade','suCloth','suScarlet'}
    stone={'ubBrick','ubClay','ubHigh','ubAsh','ubDark','ubDust','ubSlate','suLimestone','suCut','suLime','suCloud','suPlaster','suGrey','suSlate','suPale'}
    lamps=dict(suWhiteLamp=4.2,suOpal=4.9,suGoldLamp=3.25,suPinkLamp=3.14,
               suBlueLamp=2.86,suSky=.884,suTV=1.869,suGreyLamp=1.183)
    for k,col in PALETTE.items():
        if k in hearth_fit.PALETTE:continue
        m=bpy.data.materials.get(k)
        if not m or not m.node_tree:continue
        nt=m.node_tree;n=nt.nodes.get('Principled BSDF')
        if not n or nt.nodes.get('SU • mapping'):continue
        def add(t,n,x,y):
            a=nt.nodes.new('ShaderNode'+t);a.name=a.label=n;a.location=(x,y);return a
        def link(a,b,i=0):nt.links.new(a,b.inputs[i])
        def tone(h):return tuple(min(1.,c*h)for c in finishes.rgb(col)[:3])+(1.,)
        if k in lamps:
            n.inputs['Emission Color'].default_value=tone(1.)
            n.inputs['Emission Strength'].default_value=lamps[k]
        if k=='suMirror':
            n.inputs['Metallic'].default_value=1.;n.inputs['Roughness'].default_value=.052
            n.inputs['Base Color'].default_value=(.934,.946,.91,1);n.inputs['Coat Weight'].default_value=.164
        if k in ('suTile','suTangerine'):
            n.inputs['Coat Weight'].default_value=.35
            n.inputs['Coat Roughness'].default_value=.137
            n.inputs['Roughness'].default_value=.272 if k=='suTile' else .397
        if k=='suGlass':
            n.inputs['Metallic'].default_value=.802;n.inputs['Roughness'].default_value=.157
        if k=='ubEtch':
            n.inputs['Roughness'].default_value=.476
            n.inputs['Transmission Weight'].default_value=.571
            n.inputs['IOR'].default_value=1.454
        if k not in metals|woods|fabrics|stone:continue
        n.inputs['Metallic'].default_value=.667 if k in metals else .016
        n.inputs['Roughness'].default_value=.302 if k in woods|metals else .616 if k in fabrics else .562
        if k in woods|{'suGrey','suPale','suLeather','suJade','suBrass','suBlack'}:
            n.inputs['Coat Weight'].default_value=.272
            n.inputs['Coat Roughness'].default_value=.216
        t=add('NewGeometry','SU • mapping',-1113,319)
        v=add('VectorMath','Grain direction',-912,313);v.operation='MULTIPLY'
        v.inputs[1].default_value=(.093,1.,.576) if k in woods else (1.,1.,.286 if k in ('suLime','suLimestone','suCut')else 1.)
        link(t.outputs['Position'],v)
        h=add('TexNoise','Long grain',-670,323);link(v.outputs[0],h)
        h.inputs['Scale'].default_value=26.77 if k in woods else 3.478 if k in stone else 5.72
        h.inputs['Detail'].default_value=5.8
        l=add('ValToRGB','Surface variation',-424,321);link(h.outputs[0],l)
        d=.334 if k in woods else .232 if k in stone else .127
        for r,x,f in zip(l.color_ramp.elements,(.241,.659),(1-d,1+d*.744)):r.position=x;r.color=tone(f)
        link(l.outputs[0],n,'Base Color')
        h=add('TexNoise','Grain',-591,-97);link(t.outputs['Position'],h)
        h.inputs['Scale'].default_value=221. if k in fabrics else 104.
        h.inputs['Detail'].default_value=3.7
        l=add('Bump','Pores and wear',-327,-84);link(h.outputs[0],l,'Height')
        l.inputs['Distance'].default_value=.00156 if k in stone else .000411
        l.inputs['Strength'].default_value=.42 if k in fabrics else .245
        link(l.outputs[0],n,'Normal')

def panel(q,x,X,y,Y,z,Z,m,n='Panel',r=.0):
    q.b((x+X)/2,(y+Y)/2,(z+Z)/2,X-x,Y-y,Z-z,m,n,r=r)
def window(q,x,y,z,w,h,m='suSteel',day=True,nx=3,ny=2):
    q.b(x,y,z,w,.046,h,'suSky' if day else 'suGlass','Glass')
    for i in range(nx+1):q.b(x+w*(i/nx-.5),y-.013,z,.041 if i not in(0,nx)else .094,.129,h+.078,m,'Mullion')
    for j in range(ny+1):q.b(x,y-.013,z+h*(j/ny-.5),w+.074,.122,.046 if j not in(0,ny)else .097,m,'Transom')
    q.b(x,y-.053,z-h*.5-.074,w+.287,.294,.097,'suLime','Stone sill')
def gate(q,w,name,m='suBlack',h=2.379):
    q.glazeddoor(w,h,m)
    q.b(0,-.037,h+.174,w+.238,.334,.329,m,'Door transom')
    if name:q.text(name,0,-.211,h+.174,.154,'suPaper')
def prototypes():
    q=Frame()
    for col,w in enumerate(('suJade','suBrown','suCloth','suScarlet','suBirch')):
        with g.prototype('SU seat '+str(col)):
            q.b(0,0,.438,.429,.437,.062,w,'Upholstery',r=.013)
            q.b(0,.206,.707,.453,.034,.199,'suOak'if col in(2,4)else w,'Ply back',r=.012)
            for i in(-1,1):
                q.rod((i*.184,-.184,.407),(i*.201,-.22,.023),.016,'suBlack','Foot',6)
                q.rod((i*.183,.222,.794),(i*.197,.201,.018),.015,'suBlack','Frame',6)
                q.b(i*.18,.018,.387,.026,.406,.026,'suBlack','Support')
    for col,m in enumerate(('suWine','suOlive','suAmber','suGlass')):
        with g.prototype('SU bottle '+str(col)):
            q.c(0,0,.096,.042,.187,m,'Bottle',9)
            q.c(0,0,.207,.042,.044,m,'Shoulder',9,.018)
            q.c(0,0,.271,.017,.085,m,'Neck',9)
            q.c(0,0,.311,.021,.031,'suBrass','Cap',9)
            q.c(0,0,.109,.0426,.092,('suPaper','suTangerine','suBlack','suCitrus')[col],'Label',9)
    with g.prototype('SU coffee'):
        q.c(0,0,.062,.031,.121,'suPaper','Cup',11,.047)
        q.c(0,0,.074,.039,.061,'suTangerine','Sleeve',11,.044)
        q.c(0,0,.129,.049,.016,'suBlack','Cap',11,.046)
    with g.prototype('SU stool'):
        q.c(0,0,.764,.194,.081,'suBlack','Seat',16)
        q.c(0,0,.402,.034,.716,'suBlack','Post',8)
        q.c(0,0,.026,.213,.051,'suBlack','Base',12)
        g.torus('Footrest',q.p(0,0,.247),.167,.012,'suBrass',12,5)
        q.b(0,0,.247,.324,.029,.018,'suBrass','Bar')
    with g.prototype('SU tap'):
        q.c(0,0,.152,.034,.306,'suSteel','Font',9)
        q.rod((0,0,.286),(0,-.076,.269),.022,'suSteel','Spout',7)
        q.c(0,-.076,.242,.011,.072,'suSteel','Nozzle',7)
        q.c(0,0,.369,.014,.135,'suBlack','Handle',8)
        q.rod((0,-.04,.305),(0,.04,.305),.066,'suBrass','Plaque',12)
        q.rod((0,-.045,.305),(0,-.043,.305),.054,'suScarlet','Badge',12)
    with g.prototype('SU espresso'):
        q.b(0,0,.054,.897,.519,.091,'suBlack','Tray',r=.012)
        q.b(0,.113,.217,.827,.291,.353,'suSteel','Steam box',r=.019)
        q.b(0,.0,.372,.889,.484,.145,'suCoal','Housing',r=.022)
        for j in range(3):
            x=(j-1)*.217
            q.c(x,-.173,.266,.057,.093,'suSilver','Group head',9)
            q.rod((x,-.161,.241),(x+.127,-.324,.263),.019,'suBlack','Handle',7)
            q.c(x,-.156,.146,.043,.092,'suPaper','Cup',8,.052)
            q.c(x,.027,.516,.045,.145,'suPaper','Cup stack',9,.052)
            q.c(x,.027,.592,.039,.004,'suCoal','Cup hollow',9)
            for m in range(4):
                q.c(x,.027,.59-.016*m,.054,.006,'suPaper','Lid',10)
            q.c(x,-.156,.195,.039,.007,'suBelt','Brew',10)
            q.c(x,-.156,.197,.035,.006,'suElm','Crema',10)
            q.c(x,-.173,.268,.061,.021,'suBlack','Gasket',10)
        for d in (-1,1):
            from learn_parts import filament
            x=d*.377
            q.rod((x,-.249,.358),(x,-.282,.358),.04,'suSteel','Pressure dial',14)
            q.rod((x,-.28,.358),(x,-.286,.358),.034,'suCream','Gauge',14)
            q.bar((x,-.288,.358),(x-.021,-.288,.371),.003,.003,'suBlack','Indicator')
            q.rod((x,-.191,.279),(x,-.212,.252),.025,'suBlack','Steam valve',9)
            filament(q,[(x,-.19,.276),(x,-.221,.253),(x+.094*d,-.233,.206),(x+.109*d,-.241,.107)],.007,'suSilver','Steam wand')
        for j in range(23):
            for y in (-.108,.104):q.b(-.39+j*.035,y,.105,.019,.184,.008,'suSilver','Drainer')
        q.b(0,-.233,.323,.708,.038,.017,'suSilver','Trim')
        q.b(0,-.243,.419,.796,.029,.012,'suSilver','Lip')
        q.b(0,0,.452,.86,.45,.013,'suSilver','Cup warmer')
        q.b(0,.261,.219,.736,.016,.206,'suBlack','Service panel')
        for i in range(12):q.b((i-5.5)*.056,.273,.219,.029,.013,.179,'suLead','Louvre')
        for i in range(11):q.b((i-5)*.052,-.247,.385,.034,.012,.021,'suTV','Selector')
    with g.prototype('SU pendant'):
        q.c(0,0,.486,.012,.944,'suBlack','Flex',7)
        q.c(0,0,.017,.162,.236,'suBlack','Shade',12,.072)
        q.bulb(0,0,-.086,.077,'suOpal','Lamp',8)
    with g.prototype('SU theatre lamp'):
        q.b(0,0,.103,.262,.158,.106,'suBlack','Yoke')
        q.c(0,0,-.059,.083,.312,'suCoal','Spot',8,.113)
        q.c(0,0,-.219,.068,.016,'suOpal','Lens',10)
    with g.prototype('SU poster'):
        q.b(0,0,0,.514,.021,.783,'suBlack','Frame')
        q.b(0,-.011,0,.468,.011,.737,'suUcl','Print')
        for i in range(10):q.b(0,-.018,.271-i*.034,.407 if i%3 else .249,.004,.014,'suPaper','Text')
        for i in range(4):q.b((i-1.5)*.096,-.021,-.191,.071,.011,.124+.134*abs(sin(1.41*i)),'suGold','Graphic')

def cafe_table(f,x,y,i=0,variant=2,rot=0):
    a=f.sub(x,y,0,rot)
    a.c(0,0,.377,.051,.731,'suBlack','Pedestal',9)
    a.c(0,0,.027,.244,.053,'suBlack','Foot',12)
    if i%2:a.b(0,0,.747,.977,.81,.056,'suElm','Table',r=.012)
    else:a.c(0,0,.747,.543,.056,'suElm','Table',17)
    for v in(-1,1):
        a.place('SU seat '+str(variant),0,.778*v,0,0 if v>0 else pi)
        if i%3!=2:a.place('SU coffee',v*.128,.26*v,.778)
    if i%4==1:a.place('SU seat '+str(variant),.829,0,0,-pi/2)
    if i%4==2:
        a.b(-.137,0,.793,.297,.215,.036,'suTeal','Notebook')
        a.b(-.127,0,.815,.265,.204,.011,'suPaper','Page')
def lamp_grid(f,x0,x1,y0,y1,nx,ny,h,watts,tint=(1.,.858,.705),title='Union',style='track'):
    w=(x1-x0)/nx;d=(y1-y0)/ny
    for i in range(nx):
        x=x0+(i+.5)*w
        if style=='track':f.b(x,(y0+y1)*.5,h+.191,.046,y1-y0,.069,'suBlack','Track')
        for j in range(ny):
            y=y0+(j+.5)*d
            if style=='track':f.place('SU theatre lamp',x,y,h)
            elif style=='panel':f.b(x,y,h,.163,min(d*.63,1.725),.055,'suGreyLamp','Linear')
            elif style=='bulb':f.c(x,y,h,.154,.068,'suOpal','Opal',12)
            if watts:f.light('SU | '+title,(x,y,h-.246),watts,w*.691,d*.68,colour=tint)
def lines(f,x,y,z,w,n,m='suPaper'):
    for j in range(n):
        f.b(x-.031 if j%4 else x+.063,y,z-j*.051,w*(.87 if j%4 else .58),.008,.021,m,'Copy')
def menu(q,x,y,z,items,w=2.466,title='COFFEE'):
    d=len(items)*.113+.339
    q.b(x,y,z,w,.063,d,'suBlack','Chalkboard',r=.006)
    q.text(title,x,y-.041,z+d*.5-.121,.141,'suGold')
    for i,item in enumerate(items):
        q.text(item,x,y-.041,z+d*.5-.291-i*.113,.093,'suPaper')
def plank(q,x0,x1,y0,y1,z,pitch=.174,oak=False):
    r=Random(1988)
    for i in range(ceil((y1-y0)/pitch)):
        x=x0;y=y0+pitch*i;d=min(pitch,y1-y)
        while x<x1-.01:
            X=min(x1,x+r.uniform(1.491,2.101))
            q.b((X+x)/2,y+d*.5,z-.019,X-x-.003,d-.002,.038,r.choice(('suAsh','suElm','suBirch','suBeech')if oak else ('suOak','suBrown','suToffee','suElm')),'Board')
            x=X


def seating(q,w=2.491,m='suJade',high=True):
    q.b(0,.018,.212,w,.691,.419,'suBrown','Timber base')
    q.b(0,-.052,.447,w,.651,.129,m,'Cushion',r=.053)
    q.b(0,.299,.811,w,.172,.797 if high else .674,m,'Seat back',r=.044)
    q.b(0,.286,1.247 if high else 1.185,w+.046,.237,.084,'suOak','Trim',r=.012)
    for j in range(round(w/.131)):
        q.c((j+.5)*w/round(w/.131)-w*.5,.202,.834,.013,.641,m,'Piping',6)
    for v in (-1,1):q.b(v*w*.5,.033,.621,.093,.791,1.26 if high else .793,'suOak','Side',r=.012)
def fridge(q,w,h=2.232,brand='Grab & Go',accent='suTangerine',seed=42):
    r=Random(seed)
    q.b(0,0,h*.5,w,.631,h,'suBlack','Cooler',r=.016)
    q.b(0,-.321,h*.508,w-.092,.066,h*.774,'suPaper','Inside')
    q.b(0,-.493,h-.112,w,.521,.234,accent,'Header')
    q.b(0,-.488,.168,w,.535,.334,accent,'Kick plate')
    q.text(brand,0,-.769,h-.122,.117,'suPaper')
    for v in (-1,1):q.b((w-.067)*.5*v,-.491,h*.5,.061,.474,h-.081,accent,'Upright')
    for j in range(5):
        z=.342+j*(h-.604)*.2
        q.b(0,-.538,z,w-.07,.408,.049,'suSteel','Shelf')
        q.b(0,-.742,z+.022,w-.054,.042,.094,accent,'Ticket rail')
        q.b(0,-.674,z-.031,w-.233,.016,.025,'suWhiteLamp','LED')
        n=round(w/.137)
        for k in range(n):
            a=(k-(n-1)/2)*(w-.165)/n
            if k%2==0:
                q.b(a,-.772,z+.019,.097,.009,.042,'suPaper','Price')
                for p in range(2):
                    q.b(a-.014+p*.01,-.779,z+.027-p*.014,.052-p*.017,.004,.005,'suDark','Ticket type')
                q.b(a+.032,-.778,z+.019,.015,.005,.029,'suTeal','Mark')
            if r.random()<.15:continue
            if j<2:q.place('SU bottle '+str((k//2+j)%4),a,-.612,z+.031,0,.802)
            elif j==2:
                q.c(a,-.607,z+.112,.045,.183,r.choice(('suTangerine','suGrass','suJade','suGold')),'Drink',8)
                q.c(a,-.607,z+.202,.046,.011,'suSilver','Pull top',8)
                q.c(a,-.607,z+.047,.046,.011,'suPaper','Band',8)
                q.c(a,-.607,z+.174,.046,.009,'suPaper','Top band',8)
                q.rod((a,-.648,z+.112),(a,-.655,z+.119),.026,'suCream','Roundel',9)
                for l in (-1,1):q.b(a,-.663,z+.116+.006*l,.032,.006,.005,'suNavy','Mark')
            else:
                c=r.choice(('suElm','suPale','suAsh'))
                q.b(a,-.55,z+.106,.112,.193,.169,c,'Lunch')
                q.b(a,-.651,z+.113,.095,.016,.074,'suPaper' if k%2 else 'suTeal','Label')
                q.b(a,-.649,z+.168,.111,.008,.011,'suJade'if k%2 else 'suOak','Strip')
                q.b(a,-.645,z+.059,.11,.011,.009,'suCream','Cheese')
                q.b(a,-.649,z+.046,.109,.013,.008,'suScarlet'if k%3 else 'suGrass','Filling')
                q.b(a,-.664,z+.129,.073,.01,.017,'suTobacco'if k%2 else 'suCream','Mark')
                for l in range(2):q.b(a,-.664,z+.106-.015*l,.062-l*.016,.009,.007,'suBlack','Print')
def pastry(q,x,y,z):
    a=q.sub(x,y,z)
    for j in range(3):
        a.b(0,0,.144*j,1.01,.436,.024,'suOak','Tray')
        for u in range(6):
            a.b(.156*(u-2.5),-.192,.144*j+.051,.126,.041,.064,'suPaper','Label')
            for w in (-1,1):
                a.c(.156*(u-2.5),w*.086,.144*j+.047,.055,.082,'suBrown','Cake',8,.064)
                a.bulb(.156*(u-2.5),w*.086,.144*j+.077,.063,'suElm'if j==0 else 'suToffee','Muffin',7)
    a.b(0,-.259,.218,1.083,.015,.425,'clearPane','Bakery cabinet')
    a.b(0,0,.441,1.109,.554,.022,'suSteel','Top')
    for v in (-1,1):a.b(.532*v,-.268,.214,.021,.033,.432,'suBlack','Side')
def till(q,x,y,z):
    a=q.sub(x,y,z)
    a.b(0,0,.046,.343,.319,.077,'suBlack','Register',r=.006)
    a.c(0,.04,.144,.034,.191,'suSteel','Stem',7)
    a.b(0,.042,.277,.431,.052,.247,'suBlack','Display',r=.011)
    a.b(0,.011,.274,.38,.011,.201,'suBlue','Display')
    lines(a,0,.001,.32,.28,2,'suSky')
    a.b(.321,-.178,.043,.119,.157,.081,'suBlack','Card reader',r=.009)
    a.b(.321,-.214,.089,.084,.061,.009,'suTV','LCD')
def food_counter(q,w,m='suBlack',top='suPaper'):
    q.b(0,0,.476,w,.916,.948,m,'Counter',r=.013)
    q.b(0,0,.941,w+.052,.974,.086,top,'Counter top',r=.012)
    q.b(0,-.469,.071,w,.027,.141,'suSteel','Toe rail')
    for j in range(round(w/.071)):q.b((j+.5)*w/round(w/.071)-w*.5,-.462,.515,.031,.023,.767,m,'Fluting')
def cash_bar(q,w,night=False):
    food_counter(q,w,'suCoal'if night else 'suElm','suBelt' if night else 'suOak')
    for j in range(6):
        q.place('SU tap',-.637+j*.261,-.143,.989,pi if j%2 else 0)
        q.c(-.637+j*.261,.149,1.059,.043,.156,'suGlass','Glass',7,.048)
    q.b(0,-.272,.997,2.004,.134,.016,'suSteel','Drip tray')
    till(q,w*.334,.038,.989)
def section_shelf(f,x,y,w,z=1.125,cols=16,m='suOak'):
    q=f.sub(x,y,z);r=Random(1957)
    q.b(0,.201,.608,w,.154,1.64,'suGlass','Backing')
    for j in range(4):
        q.b(0,0,j*.397,w,.375,.044,m,'Shelf')
        q.b(0,-.162,j*.397-.033,w-.031,.019,.019,'suGoldLamp','Backlight')
        for i in range(cols):
            if i%7==1:continue
            x=(i-(cols-1)*.5)*(w-.177)/cols
            q.place('SU bottle '+str(r.randrange(4)),x,-.066,j*.397+.026,0,r.uniform(.82,1.129))
    for u in (-1,1):q.b((w-.071)*.5*u,0,.609,.068,.399,1.479,m,'Bookend')
def tv(q,x,y,z,w,caption='TEAM UCL',large=False):
    h=w*.5625;t=q.sub(x,y,z)
    t.b(0,0,0,w+.071,.089,h+.071,'suBlack','Monitor',r=.009)
    t.b(0,-.049,0,w,.021,h,'suBlue'if not large else 'suNavy','Screen')
    t.b(0,-.063,-.348*h,w,.011,.157*h,'suViolet','Ticker')
    t.text(caption,0,-.079,.091*h,.185*h,'suWhiteLamp')
    t.text('SPORT    /    SOCIETIES    /    UCL',0,-.078,-.35*h,.069*h,'suPaper')
    for k in range(5):t.b((.236+k*.049)*w,-.071,(.29+k*.022)*h,.021*w,.007,(.087+.044*k)*h,'suTV','Level')
def booth(q,w,stage=False):
    a=q.sub(0,0,0)
    a.b(0,0,.511,w,.718,1.022,'suBlack','DJ booth')
    a.b(0,0,1.046,w+.103,.722,.067,'suSlate','Worktop')
    for v in(-1,1):
        a.c(v*.477,.042,1.105,.19,.059,'suSteel','Deck',16)
        a.c(v*.477,.042,1.142,.144,.031,'suBlack','Record',16)
        for i in range(4):a.b(.471*v+i*.047,-.227,1.106,.023,.035,.029,'suTV','Control')
    for i in range(6):
        a.b((i-2.5)*.06,.011,1.102,.021,.491,.039,'suAl','Slider')
        a.b((i-2.5)*.06,.147*sin(i),1.126,.044,.067,.029,'suBlack','Fader')
    if stage:a.text('UCL',0,-.368,.649,.228,'suPaper')
def spot(f,x,y,z,w=2.23):
    a=f.sub(x,y,z)
    for t in (-1,1):a.b(0,t*.117,0,w,.047,.063,'suAl','Boom')
    n=max(2,round(w/.586))
    for k in range(n):a.place('SU theatre lamp',(k+.5)*w/n-.5*w,0,-.111)
def triangle_paint(f,x,y,z,w,h,colour):
    f.section([(x,z),(x+w,z),(x+w,z+h)],y-.006,y+.006,colour,'Graphic')
def stackwindow(f,x,y,z,w,h):
    window(f,x,y,z,w,h,'suPaper',True,3,3)
    for a in(-1,1):
        f.b(x+(w+.144)*.5*a,y-.033,z,.141,.247,h+.411,'suPaper','Reveal')
        f.b(x,y-.037,z+(h+.177)*.5*a,w+.219,.244,.162,'suPaper','Trim')

def gordon_shell():
    g.group(U+'01 / Hotel lining and stair')
    q=A
    for i in range(4):
        z=GL*i
        s=q.sub(z=z)
        extrude(s,'Floor slab',PLAN if i==0 else PLAN.difference(SA),-.224,-.002,'suPale'if i==0 else 'suGrey')
        inner=PLAN.buffer(-.185,join_style='mitre')
        skin=inner.difference(PLAN.buffer(-.268,join_style='mitre'))
        if i==0:skin=skin.difference(box(2.154,-1.,4.208,.48))
        extrude(s,'Lining',skin,-.151,GL+.03 if i<3 else 4.19,'suPaper' if i!=3 else 'suNavy')
        if i in (1,2):
            panel(s,-.873,12.341,10.793,10.932,0,3.397,'suPaper')
            panel(s,-.852,.152,11.181,26.426,0,3.387,'suPaper')
            panel(s,6.292,12.461,11.076,26.188,0,3.374,'suPaper')
            s.b(3.146,11.041,1.178,2.044,.141,2.361,'suBeech','Closed lobby')
            for v in(-1,1):s.b(3.146+.481*v,11.114,1.592,.421,.032,.736,'suGlass','Vision panel')
            s.text('Advice Service' if i==1 else 'Social Impact',3.146,11.128,2.582,.191,'suNavy',pi)
            lamp_grid(s,.282,6.171,10.971,14.231,1,1,3.223,98,title='landing',style='panel')
        if i==3:
            extrude(s,'Acoustic ceiling',PLAN.difference(SA) if MATH_A else PLAN,3.893,4.052,'suCoal')
        if i<3:
            panel(s,1.064,5.347,17.064,19.358,.5*GL-.186,.5*GL,'suGrey','Half landing')
            for lane in range(2):
                cx=2.157+lane*2.093
                for j in range(10):
                    z=(lane*10+j+1)*GL/20
                    y=14.221+(.5+j if lane==0 else 9.5-j)*.286
                    s.b(cx,y,z-.112,2.084,.297,.224,'suGrey','Tread')
                    s.b(cx,y+(-.114 if lane==0 else .114),z+.002,2.031,.043,.009,'suCitrus','Edge')
                for v in(-1,1):
                    x=cx+.961*v
                    s.balustrade(x,14.223 if lane==0 else 17.08,x,17.08 if lane==0 else 14.223,lane*GL*.5+.109,(lane+1)*GL*.5,'suBlack',True,.941)
        for x in(.872,5.53):s.b(x,16.805,GL/2,.297,5.941,GL,'suPaper','Stair wall')
        s.b(3.197,19.521,GL/2,4.926,.325,GL,'suPaper','Rear wall')
        s.b(3.194,19.313,1.847,3.716,.122,3.085,'suMango'if i%2 else 'suBlue','Landing colour')
        s.text(str(i+1)if i<3 or MATH_A else '3',3.184,19.243,2.788,1.071,'suPaper')
        if i==3 and not MATH_A:s.balustrade(1.104,14.221,3.211,14.221,0,0,'suBlack',True,1.043)
        if i<3:
            t=q.sub(z=i*GL)
            t.light('SU | stair',(3.169,17.987,GL+1.143),116,3.242,1.739)
            t.b(3.191,19.214,GL+1.171,2.196,.061,.136,'suOpal','Wall light')
        if i==3 and not MATH_A:s.balustrade(3.186,14.237,3.186,17.132,0,0,'suBlack',True,1.047)
    q.sub(3.181,.032).glazeddoor(1.958,2.465,'suBlack')
    q.b(3.181,-.032,.006,2.096,1.321,.042,'suSlate','Mat')
    for i in range(24):q.b(3.181,-.646+.053*i,.029,2.031,.011,.005,'suBlack','Aluminium rib')
    q.b(-.277,3.204,.051,1.538,.984,.092,'suCoal','Mat')
    a=q.sub(3.191,13.285)
    a.text('3    PHINEAS',0,.589,2.674,.213,'suPaper')
    a.b(0,.608,2.658,2.811,.029,.408,'suNavy','Sign')
    for x in(-1.264,1.264):a.c(x,.607,3.093,.011,.46,'suCoal','Rod',5)
    # Graphic reception wall aligned with the newly enlarged Hanger store.
    panel(q,-1.016,1.583,6.412,6.718,.0,3.378,'suMango','Welcome wall')
    q.text('Students’ Union',.257,6.399,2.313,.242,'suBlack')
    q.text('UCL',.257,6.394,1.896,.493,'suBlack')
    q.b(.199,5.569,.504,2.362,.837,1.007,'suPaper','Reception')
    q.b(.199,5.565,1.024,2.42,.881,.058,'suElm','Counter')
    till(q,.239,5.635,1.058)
    q.b(2.153,8.836,2.665,3.242,.124,.604,'suNavy','Guide')
    q.text('Phineas    /    3',2.149,8.764,2.741,.156,'suPaper')
    q.text('Gordon’s    /    G',2.149,8.762,2.548,.127,'suPaper')
    for x in (.913,3.404):q.c(x,8.833,3.161,.012,.406,'suBlack','Cable',5)
    # Counter detailing and printed material at reception.
    q.b(.187,5.133,.583,2.173,.076,.657,'suPearl','Desk panel')
    q.text('Reception',.167,5.088,.627,.203,'suNavy')
    for j in range(3):
        x=-.876+.178*j
        q.b(x,5.388,1.118,.153,.219,.111,'suBlue' if j%2 else 'suUcl','Leaflet')
        q.b(x,5.388,1.176,.129,.133,.006,'suPaper','Print')
    q.b(.979,5.373,1.177,.254,.094,.27,'suBlack','Sign')
    q.text('i',.979,5.312,1.178,.192,'suPaper')
    q.b(4.841,9.374,1.23,.824,.201,2.438,'suNavy','Directory')
    q.b(4.841,9.268,2.069,.763,.041,.579,'suUcl','Band')
    q.text('UCL',4.841,9.244,2.072,.232,'suPaper')
    for j,s in enumerate(('Phineas    3','Social Impact    2','Advice    1','Gordon’s    G','The Hanger    G')):
        q.text(s,4.841,9.269,1.579-j*.159,.077,'suPaper')
    for i in range(6):
        u=q.sub(5.731,1.431+i*.711,1.737,-pi/2)
        u.place('SU poster',0,0,0)
    lamp_grid(q,-.942,5.467,.166,11.729,2,3,3.266,63.,title='25 lobby',style='panel')
    lamp_grid(q,.643,5.918,11.849,14.208,1,1,3.124,87.,title='25 stairs',style='panel')


def shop():
    g.group(U+'02 / The Hanger • merchandise')
    f=A
    r=Random(2011)
    for u,v in ((.171,2.602),(5.148,12.012)):
        panel(f,-1.342,-1.103,u,v,-.01,3.44,'suPaper')
    panel(f,-13.834,-1.102,11.387,11.617,-.01,3.44,'suPearl')
    a=f.sub(-1.259,3.864,0,pi/2)
    a.b(0,0,2.969,2.804,.323,.776,'suBlack','Fascia')
    a.text('THE HANGER',0,-.177,2.951,.257,'suPaper')
    for x in (-1.223,1.223):a.b(x,0,1.337,.114,.364,2.676,'suMango','Jamb')
    for k in range(1,5):stackwindow(f.sub(0,.414,0,pi),3.181*k,0,1.817,2.169,2.247)
    for j in range(9):
        for i in range(9):
            f.b(-13.072+1.313*i,.896+1.205*j,.011,1.307,1.2,.027,r.choice(('suCloud','suGrey','suPearl')),'Retail tile')
    colours=('suBlack','suNavy','suPaper','suScarlet','suUcl','suGrey','suBlue')
    for i,col in enumerate(colours):
        with g.prototype('SU jersey '+str(i)):
            u=Frame()
            u.section([(-.214,0),(-.211,.348),(-.327,.269),(-.423,.442),(-.225,.617),(-.121,.649),(0,.589),(.12,.649),(.219,.611),(.398,.421),(.312,.272),(.211,.337),(.211,0)],-.029,.029,col,'T-shirt')
            u.b(0,-.03,.013,.419,.009,.021,'suGrey','Hem')
            u.rod((0,0,.648),(.011,0,.722),.008,'suSteel','Hook',5)
            u.rod((0,0,.679),(.249,0,.569),.011,'suElm','Hanger',5)
            u.rod((0,0,.679),(-.249,0,.569),.011,'suElm','Hanger',5)
            u.text('UCL',0,-.037,.388,.132,'suBlack'if col=='suPaper'else 'suPaper')
    def display(q,n):
        q.b(0,0,.116,2.078,.748,.208,'suBlack','Plinth')
        for x in(-.977,.977):q.b(x,0,1.116,.037,.037,2.194,'suBlack','Upright')
        q.b(0,0,2.182,2.012,.046,.043,'suBlack','Rail')
        q.b(0,0,.653,1.979,.728,.054,'suElm','Shelf')
        for j in range(3):
            for k in range(4):
                q.b(.519*(j-1),.017,.722+k*.069,.373,.532,.062,colours[(j+k+n)%7],'Hoodie',r=.015)
        for j in range(9):q.place('SU jersey '+str((j//2+n)%7),-.841+.209*j,0,1.467,.827 if j%3 else .074)
    for i in range(5):
        x=-12.416+2.249*i
        display(f.sub(x,10.879),i)
    for i in range(4):
        display(f.sub(-13.189,1.68+i*2.486,0,pi/2),7-i)
    for i in range(2):
        for j in range(2):
            x=-8.889+3.815*i;y=2.584+j*4.549
            q=f.sub(x,y,0,.0)
            for v in(-1,1):
                for s in(-1,1):q.b(v*1.119,s*.458,.433,.058,.061,.857,'suBlack','Leg')
            for k in range(2):
                q.b(0,0,.266+.593*k,2.341,1.016,.062,'suBlack','Rack')
                for v in range(4):
                    for t in range(3):
                        q.b((v-1.5)*.512,.073,.34+k*.591+t*.074,.394,.521,.069,colours[(i*3+j*2+k+v+t)%7],'Stack',r=.021)
                    q.b((v-1.5)*.512,-.333,.345+k*.587,.187,.072,.089,'suPaper','Label')
            if (i+j)%2==0:
                q.b(0,.063,1.477,.592,.047,.562,'suMango','Display')
                q.text('UCL',0,.033,1.545,.171,'suBlack')
                q.text('THE HANGER',0,.033,1.377,.068,'suBlack')
    for x in (-11.151,-4.183):
        f.b(x,6.349,1.694,.432,.438,3.384,'suPaper','Column')
        f.b(x,6.126,2.234,.338,.025,.358,'suBlack','Badge')
        f.text('UCL',x,6.108,2.242,.142,'suPaper')
    q=f.sub(-2.631,8.879,0,-pi/2)
    food_counter(q,2.734)
    till(q,.186,0,.983)
    lamp_grid(f,-13.691,-1.471,.071,11.314,4,3,3.153,69,(.967,.932,.887),'Hanger','panel')
def gordons():
    g.group(U+'03 / Gordon’s Café')
    f=A
    panel(f,5.776,5.921,.153,5.364,.0,3.364,'suPaper')
    panel(f,5.776,5.921,7.824,9.845,.0,3.364,'suPaper')
    panel(f,5.779,13.712,9.212,9.453,.0,3.378,'suPaper')
    panel(f,5.746,13.709,9.524,12.304,.0,3.378,'suSlate','Back of house')
    a=f.sub(5.788,6.594,0,-pi/2)
    a.b(0,0,2.942,2.525,.291,.844,'suTangerine','Sign')
    a.text('Gordon’s Café',0,-.164,2.917,.241,'suPaper')
    s=f.sub(0,.411,0,pi)
    for x in (6.362,9.543,12.628):
        w=2.163 if x<12 else 1.451
        stackwindow(s,-x,0,1.846,w,2.136)
        from learn_parts import filament
        # Fanlight trim on the interior face. The masonry is owned by north_hotel.
        filament(s,[(-x+w*.493*cos(t*pi/18),-.161,2.182+.719*sin(t*pi/18))for t in range(19)],
            .034,'suPaper','Fanlight',7)
        for t in range(1,6):
            s.rod((-x,-.158,2.182),(-x+w*.493*cos(t*pi/6),-.157,2.182+.719*sin(t*pi/6)),.016,'suPaper','Glazing bar',6)
    r=Random(1736)
    f.b(9.68,4.77,.009,7.536,8.876,.029,'suPale','Resin')
    for i in range(4):fridge(f.sub(6.937+1.859*i,8.857),1.852,2.371,('Fresh salads','Sandwiches','Cold drinks','Grab & Go')[i],seed=i)
    for j in range(4):
        x=7.132+1.914*j
        f.b(x,8.591,2.742,1.761,.651,.248,'suTangerine','Header')
        for k in range(2):
            f.c(x-.46+k*.719,8.427,2.984,.084,.176,'suElm','Pot',9,.131)
            for l in range(8):
                t=l*tau/8;px=x-.46+k*.719;py=8.427
                f.rod((px,py,3.064),(px+.252*cos(t),py+.248*sin(t),3.161+r.uniform(-.243,.12)),.033,'suGrass','Foliage',5,.071)
    q=f.sub(9.506,3.418,0,pi)
    food_counter(q,6.317)
    q.place('SU espresso',1.87,.104,.989)
    q.place('SU espresso',.731,.106,.989)
    pastry(q,-1.47,-.083,.991)
    till(q,-.368,.041,.99)
    till(q,2.634,.016,.989)
    for j in range(3):q.place('SU coffee',-.267+j*.215,.293,.996)
    # Suspended copper rack with mesh, strip lights, menus, planters and exposed cable trays.
    for y in (3.029,3.669):
        for z in (2.287,2.976):f.b(9.509,y,z,6.237,.027,.036,'suTangerine','Rail')
        for j in range(7):
            x=6.442+j*1.023
            f.b(x,y,2.805,.034,.031,1.056,'suTangerine','Hanger')
        f.b(9.509,y,2.251,6.239,.062,.034,'suOpal','Lamp')
    for j in range(7):f.b(6.442+j*1.023,3.349,2.287,.022,.648,.027,'suTangerine','Rung')
    for k in range(4):
        a=f.sub(6.552+k*.995,2.053,0,pi/2)
        a.place('SU pendant',0,0,2.317)
    for j in range(3):f.b(9.571,2.632+j*2.46,3.139,7.687,.094,.094,'suBlack','Cable tray')
    lamp_grid(f,6.007,13.541,.672,8.425,3,3,3.014,43.,(.987,.886,.743),'Gordon’s','track')

def herringbone(q,x,X,y,Y):
    # True plank courses. Each orthogonal pair advances by one board width.
    # A fixed clip is used at the bar, the aisle and the non-rectangular plan.
    d=.151;w=d*5;r=Random(1989);rect=box(x,y,X,Y)
    for k in range(-18,19):
        for n in range(-67,68):
            # In a rotated basis, the repeat u=(w,w), v=(d,-d) tiles without overlaps.
            u=n*d+k*w;v=-n*d+k*w
            if not x-1.53<(u-v)*.707106781< X+1.53 or not y-1.53<(u+v)*.707106781<Y+1.53:continue
            for bl in (box(u+.002,v+.002,u+w-.002,v+d-.002),box(u+w+.002,v+.002,u+w+d-.002,v+w-.002)):
                p=affinity.rotate(bl,45.,origin=(0,0)).intersection(rect)
                if not p.is_empty and p.area>.0001:extrude(q,'Parquet',p,-.012,.016,r.choice(('suElm','suBirch','suAsh','suBeech')))
def phineas():
    g.group(U+'04 / Phineas • sports and live stage')
    f=A.sub(z=3*GL)
    for j in range(6):
        x=(j-2.5)*3.147;z=2.033
        u=f.sub(x,.512,0,pi)
        window(u,0,0,z,1.321,2.114,'suBlack',False,2,3)
        u.b(0,-.111,2.768,1.541,.121,.509,'suNavy','Blind')
    # The dark ceiling breaks into a cream bay over the performance stage.
    f.b(-6.132,6.743,3.789,15.033,12.811,.115,'suPearl','Ceiling')
    for y in (1.456,5.708,9.944,13.125):
        f.b(.033,y,3.459,27.018,.428,.453,'suBlueGrey','Beam')
        f.b(.033,y-.228,3.383,27.019,.066,.068,'suBlack','Tray')
        for k in range(2):f.rod((-13.196,y+.443,3.57+k*.117),(13.273,y+.443,3.57+k*.117),.028,'suRusset','Pipe',6)
    for y in (3.114,11.307):
        f.b(4.307,y,3.513,18.644,.732,.279,'suAl','Ventilation')
        for j in range(18):f.b(-4.673+1.046*j,y,3.505,.043,.817,.314,'suSteel','Strap')
    for x in (-9.323, .206,6.677):
        for y in (5.721,9.967):
            f.b(x,y,1.817,.386,.456,3.623,'suNavy','Post')
            for z in(.086,3.306):f.b(x,y,z,.513,.517,.163,'suElm','Cap')
    # Corner banquettes leave a clear aisle at y=7.22.
    for i in range(3):
        x=5.013+2.863*i
        seating(f.sub(x,1.162,0,pi),2.656,'suBlue')
        f.c(x,2.072,.405,.067,.746,'suBlack','Leg',9)
        f.b(x,2.089,.759,1.395,.787,.077,'suElm','Top',r=.014)
        for v in(-1,1):f.place('SU seat 2',x+v*.468,2.916,0)
    for i in range(4):
        for k in range(2):
            if k==1 and i==3:continue
            x=-7.313+i*2.464;y=2.284+k*2.496
            cafe_table(f,x,y,i+k,2,.081*(i-1))
    # Visually continuous wood floor under the bar, stage and meeting room.
    f.b(0,6.872,.002,27.043,13.027,.018,'suElm','Oak')
    herringbone(f,-13.461,13.356,.418,13.275)
    panel(f,-13.456,-10.993,3.188,9.566,.0,.287,'suBrown','Stage')
    q=f.sub(-13.303,6.462,.277,pi/2)
    q.b(0,0,1.539,5.078,.187,3.047,'suPaper','Stage')
    # The joined lettering is added after the lighting rig.
    for v in(-1,1):
        q.b(2.363*v,-.341,2.27,.486,.394,.834,'suBlack','Speaker')
        for j in range(2):q.rod((2.363*v,-.536,2.084+.382*j),(2.363*v,-.572,2.084+.382*j),.147,'suCoal','Speaker cone',12)
    spot(q,0,-1.341,2.864,4.118)
    booth(q.sub(-2.134,-.817),1.556)
    q.c(.086,-1.533,.712,.012,1.409,'suBlack','Mic',8)
    q.c(.086,-1.533,.013,.136,.022,'suBlack','Base',9)
    q.rod((.086,-1.533,1.4),(.166,-1.628,1.544),.023,'suBlack','Microphone',7,.042)
    # Curved ribbed dark counter with a bright red mesh bottle canopy.
    q=f.sub(-5.488,9.089)
    food_counter(q,5.161,'suCoal','suBelt');till(q,1.848,.024,.99)
    q.b(-.05,3.369,.499,6.047,.791,.979,'suBlack','Back bar')
    section_shelf(q,0,3.212,5.9,1.05,24,'suRusset')
    for v in(-1,1):
        # Concentric annular slabs. The top is a single closed sector, avoiding
        # coplanar intersections at the inside radius.
        def arc(r,j):return (v*(2.573+r*sin(j*pi/42)),.972-r*cos(j*pi/42))
        for low,high,material,ra,rb in ((.021,.914,'suBlack',.524,1.429),(.914,.984,'suBelt',.472,1.456)):
            pts=[arc(ra,j)for j in range(22)]+[arc(rb,j)for j in range(21,-1,-1)]
            extrude(q,'Curved counter',Polygon(pts),low,high,material)
        for i in range(21):
            x,y=arc(1.434,i)
            q.b(x,y,.501,.043,.021,.786,'suSlate','Reed',v*i*pi/42)
        b=q.sub(v*3.545,2.078,0,v*pi/2)
        food_counter(b,2.161,'suBlack','suBelt')
        for j in range(3):b.place('SU coffee',-.688+.561*j,.138,.998)
    for a in (q.sub(0,-.269),q.sub(-3.883,1.478,0,-pi/2),q.sub(3.883,1.478,0,pi/2)):
        w=7.789 if abs(a.a-q.a)<.002 else 3.477
        for h in (2.235,2.918):a.b(0,0,h,w,.055,.054,'suRusset','Red rack')
        for j in range(10):a.b(0,0,2.261+.071*j,w,.012,.009,'suTangerine','Wire')
        for j in range(round(w/.091)):a.b((j+.5)*.091-w*.5,0,2.566,.008,.014,.65,'suTangerine','Wire')
        for j in range(5):
            a.b((j-2)*w*.246,0,2.807,.042,.041,1.139,'suRusset','Hanger')
            a.bulb((j-2)*w*.188,0,2.142,.062,'suGoldLamp','Filament',7)
    q.b(0,.087,2.974,5.867,.417,.029,'suRusset','Rack top')
    for i in range(5):
        q.bulb((i-2)*1.217,.361,2.272,.068,'suGoldLamp','Filament',7)
    q.light('SU | Phineas bar',(0,1.491,2.838),227,5.711,2.31,colour=(1.,.554,.257))
    # Sociable high tables in the east lounge. Keep the western centre clear for live events.
    for j,(x,y,a0) in enumerate(((7.842,5.037,0),(7.937,8.216,0),(3.092,4.951,pi/2))):
        t=f.sub(x,y,0,a0)
        t.b(0,0,1.054,2.252,.783,.081,'suElm','High table',r=.013)
        for v in(-1,1):
            for w in(-1,1):
                t.b(v*.961,w*.253,.51,.061,.062,1.023,'suBlack','Leg')
                t.place('SU stool',v*.632,w*.707,.017)
            t.b(v*.963,.014,.278,.042,.603,.046,'suBlack','Stretcher')
            t.place('SU coffee',v*.452,.171*v,1.097)
        t.b(0,0,1.227,.213,.053,.254,'suNavy','Tent card')
        t.text('UCL',0,-.032,1.261,.071,'suPaper')
        for i in range(2):t.place('SU pendant',-.588+i*1.176,0,2.246)
    for v in(-1,1):
        a=f.sub(-12.361 if v==-1 else 12.92,10.969,0,pi/2 if v<0 else -pi/2)
        tv(a,-.119,-.098,2.246,2.88,'PHINEAS',True)
    for x in(-4.669,1.494,7.766):
        a=f.sub(x,.804,0,pi)
        tv(a,0,0,2.346,1.581,'TEAM UCL')
    tv(f,8.568,13.332,2.158,1.847,'SPORTS NIGHT')
    f.b(8.106,13.591,1.977,4.441,.263,3.962,'suNavy','Meeting room')
    f.b(12.054,13.59,1.983,1.745,.247,3.97,'suNavy','Return')
    for j in range(3):
        q=f.sub(11.938,4.584+3.296*j,0,-pi/2)
        seating(q,2.884,'suJade')
        for i in range(2):
            q.c(-.616+i*1.292,-.886,.378,.065,.719,'suBlack','Leg',9)
            q.c(-.616+i*1.292,-.886,.738,.384,.069,'suOak','Top',16)
    # Confirmed pool and games room at the lounge end.
    panel(f,.108,5.911,20.132,26.323,.0,3.942,'suBlack')
    lamp_grid(f,-13.38,11.993,1.246,12.974,5,3,3.017,64,(1.,.773,.564),'Phineas')
    lamp_grid(f,6.214,11.847,14.13,24.428,1,2,3.221,83,title='social')
    f.light('SU | Phineas stage',(-10.453,6.313,2.777),147,4.16,1.399,(-13.217,6.449,2.163),(1.,.852,.664))


def union_stairs(i):
    """One full ascent. Coordinates in the A frame, feet relative to Gordon's."""
    h=GL*i;r=GL/20
    return [(2.16,13.986,h),(2.154,14.377,h+r),(2.15,16.955,h+10*r),
            (2.195,17.747,h+10*r),(2.324,18.154,h+10*r),(2.763,18.373,h+10*r),
            (3.683,18.374,h+10*r),(4.078,18.152,h+10*r),(4.245,17.658,h+10*r),
            (4.252,17.124,h+10*r),(4.251,16.94,h+11*r),(4.249,14.365,h+20*r),(4.246,13.823,h+GL)]
def _turn(i):
    h=GL*i
    return [(4.231,12.763,h),(4.012,12.403,h),(3.691,12.231,h),(2.746,12.18,h),
            (2.332,12.386,h),(2.183,12.815,h)]
def to_three():
    pts=[(2.881,-4.679,-.029),(3.104,-2.611,-.029),(3.181,-1.704,-.029),(3.18,.252,.02),
         (3.212,2.673,0),(3.473,5.063,0),(3.312,9.342,0),(2.518,11.861,0),(2.21,12.691,0)]
    for i in range(3):
        if i:pts+=_turn(i)
        pts+=union_stairs(i)
    return pts
def gordon_views():
    f=A
    f.shot(501,'25 Gordon Street • Students’ Union UCL',(4.809,-4.417,1.681),(2.103,1.778,2.137),19)
    f.shot(502,'Union reception',(2.993,.899,1.59),(1.424,6.873,1.621),19.5)
    f.shot(503,'The Hanger • University colours',(-1.944,3.873,1.639),(-9.133,5.098,1.462),17)
    f.shot(504,'Gordon’s Café • all-day servery',(5.466,5.946,1.579),(12.747,5.384,1.587),20)
    f.shot(505,'Gordon’s Café • coffee and cakes',(11.109,4.663,1.483),(8.026,3.362,1.329),25)
    f.shot(506,'Stairs • Students’ Union',(2.371,13.092,1.62),(3.029,18.419,2.549),19)
    a=f.sub(z=3*GL)
    a.shot(507,'Phineas • red canopy',(-1.287,5.513,1.629),(-5.081,9.448,1.594),18)
    a.shot(508,'Phineas • the stage',(-8.946,7.391,1.617),(-12.897,6.432,1.608),17.5)
    a.shot(509,'Phineas • sports lounge',(9.312,3.578,1.623),(-4.263,6.209,1.486),22.5)
    pts=to_three()[:5]+[(3.061,3.408,0),(2.376,3.749,0),(1.012,3.841,0),(-2.33,3.869,0),
                        (-4.922,4.396,0),(-6.932,4.554,0),(-9.933,4.623,0),(-11.463,5.787,0)]
    f.walk('Students’ Union • 25 Gordon Street to The Hanger',pts)
    pts=to_three()[:6]+[(3.793,6.022,0),(4.329,6.434,0),(5.135,6.557,0),(6.889,6.522,0),
                        (9.566,6.595,0),(11.431,6.483,0)]
    f.walk('Students’ Union • main entrance to Gordon’s Café',pts)
    h=GL*3
    pts=to_three()+[(4.228,12.533,h),(4.023,11.937,h),(3.038,10.961,h),(2.758,9.207,h),
        (2.552,8.205,h),(1.846,7.562,h),(-1.059,6.943,h),(-4.242,6.879,h),(-6.963,6.828,h),
        (-8.883,6.93,h),(-9.92,6.74,h)]
    f.walk('Students’ Union • Gordon Street to Phineas on level 3',pts)
def build(which='all'):
    import union_details
    prototypes();union_details.fixtures()
    if which in ('all','G'):
        gordon_shell();shop();gordons();union_details.gordons();phineas();union_details.phineas();gordon_views()
    if which in ('all','L'):
        lewis_shell();farha();huntley();mullys();lewis_views()


def tangent(f,p,q):
    x,y=p;X,Y=q
    return f.sub(x,y,0,atan2(Y-y,X-x)),hypot(X-x,Y-y)
def mould(q,x,X,y,z):
    w=X-x
    for offset,d,h,t,m in ((.068,.176,.117,-.112,'suCut'),(.131,.298,.098,.014,'suCloud'),(.191,.404,.089,.107,'suLime')):
        q.b((x+X)*.5,y-offset,z+t,w+d*.211,d,h,m,'Course')
def portal(q,x,live,name,w=1.952):
    a=q.sub(x,0)
    for v in (-1,1):
        a.b(v*(w*.5+.136),-.159,1.531,.272,.451,3.053,'suCut','Portal jamb')
        a.b(v*(w*.5+.136),-.177,2.937,.412,.512,.211,'suLime','Capital')
        a.b(v*(w*.5+.136),-.171,.202,.387,.521,.404,'suCloud','Foot')
        a.b(v*(w*.5+.163),-.397,1.561,.073,.041,2.417,'suLimestone','Fillet')
    a.b(0,-.135,3.074,w+.485,.547,.252,'suLimestone','Head')
    a.section([(-w*.5-.301,3.221),(w*.5+.301,3.221),(0,3.847)],-.361,.037,'suLime','Pediment')
    for v in(-1,1):
        a.bar((0,-.35,3.879),((w*.5+.352)*v,-.35,3.209),.307,.121,'suCut','Cornice')
        a.bar((0,-.407,3.802),((w*.5+.191)*v,-.407,3.248),.083,.071,'suCloud','Drip')
    a.b(0,-.212,2.778,w+.016,.202,.343,'suBlack','Fascia')
    a.text(name,0,-.32,2.769,.167,'suPaper')
    if live:a.glazeddoor(w-.071,2.483,'suBlack')
    else:
        a.b(0,-.108,1.272,w,.192,2.544,'suGlass','Street door')
        a.b(0,-.222,1.398,w*.79,.029,1.782,'suMango','Poster')
        a.text('Grab',0,-.241,1.781,.254,'suBlack')
        a.text('& Go',0,-.241,1.457,.248,'suBlack')
        lines(a,0,-.242,1.129,.814,6,'suBlack')
def lewis_front(q,w,openings,bays,side):
    # The upper band projects beyond a solid rusticated street wall.
    p=box(0,-.117,w,4.391)
    for x,b,z,Z in openings:p=p.difference(box(x-b*.5,z,x+b*.5,Z))
    extrude(q,'Street wall',p,0,.304,'suLimestone',True)
    for i in range(9):
        z=.461*i
        r=p.intersection(box(0,z+.016,w,z+.459))
        extrude(q,'Rusticated course',r,-.041,-.003,'suCut'if i%4 else 'suLime',True)
    for i,(x,b,z,Z) in enumerate(openings):
        if i==0:
            portal(q,x,not side,'LEWIS BUILDING'if not side else 'Grab & Go',b)
            continue
        # Steel frames, transom and the café's scalloped yellow window band.
        c=q.sub(x,.114)
        c.curtain(0,0,b,z,Z,4 if b>2.45 else 2,'suBlack','clearPane',2.994,name='Shop window',th=.058)
        c.b(0,-.17,z-.117,b+.17,.365,.228,'suCloud','Stool')
        c.b(0,-.156,Z+.012,b+.18,.291,.211,'suSlate','Lintel')
        for v in(-1,1):c.b((b*.5-.037)*v,-.056,(z+Z)/2,.109,.308,Z-z+.18,'suBlack','Reveal')
        if b>1.65:
            n=round(b/.467)
            for j in range(n):
                a=(j+.5)*b/n-.5*b
                c.rod((a,-.043,z+.147),(a,-.029,z+.147),b/n*.473,'suMango','Yellow scallop',14)
            c.b(0,-.046,z+.069,b,.016,.174,'suMango','Vinyl')
            for j,text in enumerate(('George','Farha','Café')):c.text(text,0,-.083,2.645-j*.346,.359,'suPaper')
        if b>3:
            c.b(0,-.014,-.142,b-.273,.083,.692,'suGlass','Cellar lights')
            for j in range(14):c.b((j-6.5)*(b-.336)/14,-.077,.019,.036,.079,.344,'suBlack','Grille')
    for z in(4.184,13.987,14.574):mould(q,0,w,0,z)
    q.b(.5*w,-.116,4.358,w,.257,.176,'suBlack','String')
    q.b(.5*w,-.027,14.331,w,.216,.356,'suLime','Frieze')
    for j in range(round(w/.277)):q.b((j+.5)*w/round(w/.277),-.318,14.456,.172,.121,.184,'suCut','Dentil')
    for j,x in enumerate(bays):
        for k,z in enumerate((6.438,10.453,13.143)):
            h=2.491 if k<2 else 1.024
            width=1.617 if not k else 1.487
            u=q.sub(x,-.113)
            window(u,0,0,z,width,h,'suBlack',False,3,5 if k<2 else 2)
            if k==0 or j==0:
                u.b(0,-.074,z+h*.5+.168,width+.323,.271,.243,'suLime','Lintel')
                for v in(-1,1):u.b(.5*(width+.152)*v,-.083,z,.146,.198,h+.301,'suCut','Window reveal')
        if not side or j==len(bays)-1:
            x=x+(1.644 if not side else 1.513)
            if x<=w:
                q.b(x,-.136,8.984,.438,.414,9.169,'suLime','Pilaster')
                q.b(x,-.178,4.736,.671,.607,.543,'suCut','Base')
                for z,d,h in((13.226,.611,.336),(13.549,.734,.146),(13.722,.57,.194)):
                    q.b(x,-d*.43,z,d,d,h,'suLime','Order')
                for v in(-1,1):q.rod((x+.166*v,-.531,13.332),(x+.166*v,-.395,13.332),.133,'suCloud','Volute',12)
    q.b(w*.5,.019,15.033,w,.162,.697,'suCut','Parapet')
    q.b(w*.5,-.047,15.414,w,.465,.156,'suCloud','Cap')
    q.balustrade(.074,.957,w-.139,.957,15.363,15.363,'suSteel',True,.924)
def lewis_shell():
    q=B
    g.group(V+'01 / Portland stone • 134–136 Gower Street')
    # OSM outlines are clipped into upper ranges at the steps in the EA DSM.
    extrude(q,'Cellar floor',LOWER,-3.782,-3.505,'suSlate')
    extrude(q,'Cellar perimeter',LOWER.difference(LOWER.buffer(-.267,join_style='mitre')),-3.644,-.084,'suCoal')
    extrude(q,'Ground floor',LEWIS.difference(SB),-.234,-.003,'suPale')
    cut=LEWIS.difference(LEWIS.buffer(-.291,join_style='mitre')).difference(box(-5,-2,16.924,15.966))
    import union_details
    extrude(q,'Rear enclosure',cut.difference(union_details.pub_cut()),-.03,4.427,'suLime')
    # The Lewis office range meets the former Barleycorn at a skewed junction.
    # Trim in H, not B. Otherwise a wedge blocks the back sash of 111B.
    room23=union_details.footprint(-.591,10.745,-.033,8.054)
    top=LEWIS.intersection(box(-5,-1,21,15.997)).difference(room23)
    extrude(q,'Upper floors',top,4.172,15.19,'suLime')
    extrude(q,'Lead sheet',top,15.19,15.306,'suLead')
    for x,X,h in ((-5,5.161,11.788),(5.161,9.138,6.538),(9.138,20.,9.451)):
        p=LEWIS.intersection(box(x,15.968,X,25)).difference(room23)
        extrude(q,'Stepped back wing',p,4.183,h,'suCut')
        extrude(q,'Roof',p,h,h+.229,'suLead')
    front=q.sub(-1.984,-.005)
    lewis_front(front,19.313,((1.984,1.978,-.146,3.148),(6.729,4.184,.791,3.542),(12.066,4.199,.788,3.532),(16.836,2.568,.783,3.514)),
                (1.942,5.126,8.313,11.493,14.681,17.845),False)
    side,w=tangent(q,(-2.82,16.),(-4.45,2.48))
    lewis_front(side,w,((11.72,1.724,.019,2.994),(6.735,5.491,.762,3.512),(1.75,1.181,1.865,3.118)),
                (1.726,5.011,8.325,11.625),True)
    # Corner follows the short arcs of the footprint, with plaque, garland and bust.
    for p,b in zip(list(LEWIS.exterior.coords),list(LEWIS.exterior.coords)[1:]):
        if max(p[0],b[0])>-1.971 or max(p[1],b[1])>2.503:continue
        a,w=tangent(q,p,b) if b[0]>p[0]else tangent(q,b,p)
        a.b(w*.5,.126,2.098,w+.121,.299,4.39,'suLimestone','Corner')
        for j in range(9):a.b(w*.5,-.016,.229+j*.461,w+.043,.148,.437,'suCut','Course')
        a.b(w*.5,-.117,4.359,w+.109,.227,.177,'suBlack','String')
        for h in (4.177,13.988,14.565):mould(a,0,w,0,h)
        a.b(w*.5,.037,14.996,w+.109,.271,.873,'suLime','Parapet')
    a=q.sub(-3.744,.522,0,-.827)
    a.b(0,-.093,10.864,2.483,.507,7.269,'suCut','Tower')
    window(a,0,-.454,10.656,1.452,2.672,'suBlack',False,3,5)
    a.text('LEWIS’S',0,-.578,12.924,.391,'suSlate',depth=.009)
    a.b(0,-.254,7.264,2.313,.653,.287,'suCloud','Cornice')
    a.b(0,-.328,5.127,1.716,.728,.335,'suCloud','Niche')
    a.b(0,-.356,5.487,.692,.672,.371,'suBlack','Plinth')
    a.bulb(.0,-.495,5.846,.366,'suBelt','Portrait base',11)
    a.c(.0,-.514,6.163,.11,.396,'suBelt','Neck',9)
    a.bulb(0,-.583,6.412,.231,'suBelt','Portrait',12)
    a.bulb(0,-.611,6.547,.218,'suBlack','Hair',11)
    a.bulb(0,-.801,6.383,.049,'suBelt','Nose',7)
    a.b(0,-.321,4.341,2.676,.212,.307,'suBlack','Name band')
    a.text('UNIVERSITY COLLEGE LONDON',0,-.433,4.343,.117,'suPaper')
    a.b(0,-.281,2.514,.549,.219,.903,'suLimestone','Shield')
    for j in range(20):
        t=tau*j/20
        a.bulb(.457*cos(t),-.281,2.531+.626*sin(t),.103,'suCloud','Garland',7)
    for j in range(2):
        a.b((2*j-1)*.847,-.136,2.138,.791,.183,.081,'suCloud','Mantling')
        a.bulb((2*j-1)*1.101,-.168,2.156,.116,'suLime','Scroll',7)
    # Modest curved junction and roof-level services visible from Gordon Street.
    for x in (3.31,14.017):
        q.b(x,9.433,17.179,6.376,7.147,3.855,'suLead','Upper storey')
        q.b(x,9.451,19.211,6.736,7.43,.209,'suSteel','Roof')
        for i in range(11):q.b(x,5.791,15.617+.293*i,6.494,.199,.105,'suAl','Louvre')
        for u in(-1,1):
            q.c(x+1.328*u,9.681,19.52,.837,.552,'suLead','Air handling',10)
            for k in range(3):g.torus('Fan ring',q.p(x+1.328*u,9.681,19.811),.22*(1+k),.017,'suCoal',16,5)
    panel(q,8.127,10.621,5.117,11.896,15.31,19.816,'suPlaster','Plant housing')
    # Approach grading confined to the threshold.
    q.b(0,-.227,-.071,2.361,1.207,.134,'suGrey','Threshold')
    q.b(0,.721,.017,2.163,1.18,.039,'suBlack','Mat')
    for j in range(19):q.b(0,.208+.056*j,.039,2.12,.022,.008,'suSteel','Strip')
    # Small tall, paired wayfinding totem.
    a=q.sub(3.136,-.514)
    a.b(0,0,1.184,.827,.189,2.456,'suCoal','Totem')
    a.b(0,-.106,2.123,.731,.047,.399,'suUcl','Band')
    a.text('UCL',0,-.132,2.13,.227,'suPaper')
    a.text('Lewis’s',0,-.1,1.693,.152,'suPaper')
    a.text('Building',0,-.1,1.51,.153,'suPaper')
    lines(a,0,-.107,1.323,.611,8)
    # Solid ceiling under the original 008 ground shell. Only the stair opening reaches grade.
    extrude(q,'Exposed soffit',LOWER.difference(SB),-.873,-.734,'suCoal')
    descent()


RSTEP=3.5/19.
def depth_step(i):
    return 6.127+i*.237+(.0 if i<9 else 1.168)
def descent():
    g.group(V+'04 / Basement entrance')
    q=B.sub(-4.6,0)
    # Open planar cut through the ground slab and the old city datum.
    for j in range(19):
        y=depth_step(j)+.1185;z=-(j+1)*RSTEP
        q.b(9.832,y,z-.106,2.331,.246,.211,'suSlate','Tread')
        q.b(9.832,y-.083,z,2.298,.043,.012,'suGold','Nosing')
    q.b(9.832,8.844,-9*RSTEP-.121,2.348,1.187,.242,'suSlate','Landing')
    for v in (-1,1):
        x=9.836+v*1.194
        q.b(x,8.996,-.983,.152,5.887,4.93,'suCoal','Cheek wall')
        q.b(x,8.918,1.479,.212,5.882,.087,'suElm','Capping')
        for y0,y1,z0,z1 in ((6.121,8.262,-.069,-9*RSTEP),(8.262,9.423,-9*RSTEP,-9*RSTEP),(9.423,11.812,-9.53*RSTEP,-3.5)):
            q.balustrade(x-v*.181,y0,x-v*.181,y1,z0,z1,'suSteel',False,.962)
        for j in range(8):
            y=6.276+j*.767;z=-3.499*(y-6.127)/5.669
            q.b(x-.088*v,y,z+.191,.036,.239,.061,'suBlueLamp','Marker')
    q.b(9.832,11.919,.708,2.537,.173,1.418,'suCoal','Guard')
    q.b(9.832,11.918,1.454,2.626,.228,.109,'suElm','Rail')
    q.b(9.833,6.044,2.483,2.714,.216,.584,'suBlack','Header')
    q.text('Mully’s',9.833,5.923,2.481,.281,'suPaper')
    for x in (8.608,11.052):
        q.b(x,6.034,2.061,.168,.219,1.475,'suCoal','Jamb')
        q.b(x,6.038,3.478,.063,.071,1.392,'suBlack','Support')
    q.b(9.773,14.981,-2.2,3.743,.086,2.487,'suPurple','Landing')
    q.text('MULLY’S',9.773,14.916,-1.966,.455,'suPinkLamp')
    q.text('LIVE    /    UCL',9.773,14.914,-2.397,.174,'suPaper')
    q.light('SU | basement stairs',(9.85,8.127,2.133),74,1.421,3.228)
    q.light('SU | lower stair',(9.81,12.92,-1.007),29,1.819,2.334,colour=(.681,.257,.977))

H=B.sub(-2.811,16.092,0,-.096)
def farha():
    g.group(V+'02 / George Farha Café')
    q=B
    import union_details
    extrude(q,'Soffit',LEWIS.difference(union_details.footprint(-.59,10.745,-.033,8.054)),3.943,4.241,'suPaper')
    # Yellow servery, central café seating and the takeaway corner by Gower Place.
    q=B.sub(5.866,0)
    panel(q,2.844,8.167,10.301,10.497,-.09,3.994,'suMango','Yellow wall')
    q.b(5.481,9.933,.466,5.267,.818,.941,'suBeech','Prep')
    q.place('SU espresso',4.21,9.826,.947)
    for j in range(5):q.place('SU coffee',5.426+j*.188,9.774,.946)
    q.b(5.524,10.239,1.917,5.24,.147,.292,'suRusset','Header')
    q.text('GEORGE FARHA CAFÉ',5.535,10.145,1.919,.204,'suPaper')
    menu(q,4.104,10.151,2.834,('TEA    /    ESPRESSO','FLAT WHITE   /   LATTE','MOCHA    /    FILTER','MILK ALTERNATIVES'),2.254,'COFFEE')
    menu(q,6.751,10.151,2.834,('TERIYAKI   /   KATSU','NOODLES   /   RICE','VEGAN SPECIAL','SOUP OF THE DAY'),2.184,'HOT  LUNCH')
    a=q.sub(5.472,7.583);food_counter(a,5.188,'suBeech','suCoal')
    pastry(a,-1.237,-.079,.994)
    till(a,-2.163,0,.992)
    till(a,-.238,.007,.994)
    a.b(1.304,0,1.428,2.231,.889,.033,'suAl','Pickup shelf')
    for v in(-1,1):a.b(1.301+1.043*v,-.391,1.199,.034,.041,.448,'suSteel','Stand')
    for j in range(5):
        a.b(.546+j*.371,.051,1.025,.312,.411,.06,'suSteel','Pan',r=.006)
        a.b(.546+j*.371,.051,1.06,.257,.365,.029,('suTangerine','suGrass','suCream','suRusset','suMango')[j],'Filling')
    a.b(-.513,0,.472,.373,.911,.896,'suMango','Till strip')
    a.text('George Farha',0,-.481,.628,.218,'suBlack')
    a.text('CAFÉ',0,-.482,.328,.246,'suBlack')
    q=B
    for i in range(5):
        cafe_table(q,3.238+i*2.818,1.694,i,4,.018*i)
        q.place('SU pendant',3.342+i*2.819,1.776,2.671,0,(1.,1.,1.32))
    for j in range(3):
        cafe_table(q,15.766,4.704+3.103*j,j,2,.013*j)
    for u in range(2):
        cafe_table(q,8.859+2.299*u,12.714,4,4,pi*.5)
    for x in(2.023,7.872,14.439,16.97):
        for y in(5.133,10.875):
            q.b(x,y,2.027,.381,.404,4.084,'suPaper','Column')
            q.b(x,y,.096,.397,.418,.194,'suSlate','Base')
            if x>2.1:q.place('SU poster',x,y-.216,1.67)
    panel(q,11.531,18.043,14.131,14.321,0,3.959,'suPaper','Screed')
    a=q.sub(14.755,14.108)
    triangle_paint(a,-3.167,-.02,.041,6.341,3.796,'suMango')
    a.text('George',.131,-.047,2.417,.463,'suBlack')
    a.text('Farha',.171,-.047,1.928,.472,'suBlack')
    a.text('Café',.188,-.048,1.438,.472,'suBlack')
    for x in(13.138,15.647):seating(q.sub(x,13.367),2.295,'suNavy')
    # The L-shaped takeaway area on the Gower Place side.
    a=q.sub(-1.096,8.696,0,pi/2+.082)
    for j in range(3):fridge(a.sub((j-1)*2.131,0),2.068,2.152,('Snack','Grab & Go','Fresh')[j],'suMango',35+j)
    a.b(0,-.113,2.922,5.567,.188,1.229,'suMango','Fascia')
    a.text('Grab & Go',0,-.219,2.941,.512,'suBlack')
    n=q.sub(1.251,14.923)
    n.b(0,0,3.226,2.694,.173,.389,'suNavy','Fascia')
    n.text('The Huntley',0,-.101,3.241,.226,'suPaper')
    for v in(-1,1):n.c(v*.974,0,3.708,.015,.636,'suSteel','Hook',5)
    for j in range(3):
        y=3.832+j*5.284
        q.b(6.363,y,3.712,21.697,.439,.433,'suPaper','Beam')
    lamp_grid(q,-2.181,16.69,.108,14.428,4,3,3.347,108,(1.,.9,.792),'George Farha','panel')
    q.light('SU | servery',(11.327,8.569,3.316),91,4.684,1.389)
    panel(q,4.695,12.359,15.018,15.202,0,3.982,'suGrey')
    q.b(6.871,14.947,1.248,1.216,.152,2.47,'suBeech','Door')
    q.b(6.871,14.873,1.645,.541,.033,.672,'suGlass','Glass')
def huntley():
    import union_details
    union_details.huntley()

def mullys():
    g.group(V+'05 / Richard Mully’s Basement Bar')
    q=B.sub(z=-3.5)
    # Within the mapped basement irregularity, build a rectangular public room.
    # Secondary recesses are closed off at the edges of the fitted space.
    panel(q,-2.276,-2.11,1.022,14.691,0,2.691,'suBlack')
    panel(q,-2.32,17.093,.524,.746,0,2.691,'suBlack')
    panel(q,-2.136,7.124,14.712,14.934,0,2.674,'suCoal')
    panel(q,16.871,17.117,.377,15.037,0,2.676,'suBlack')
    panel(q,11.294,16.975,14.651,14.849,0,2.689,'suBlack')
    for z,col in ((.137,'suSteel'),(2.073,'suBlueLamp')):
        q.b(3.161,14.675,z,10.559,.042,.061,col,'Wall strip')
        q.b(16.881,7.376,z,.044,13.69,.055,col,'Wall strip')
    # Industrial canopy, acoustic baffles and cable tray structure.
    for j in range(4):
        y=2.411+j*3.687
        spans=((-2.107,4.007),(6.452,16.839)) if 5.76<y<12.217 else ((-2.107,16.839),)
        for lo,hi in spans:
            q.b((lo+hi)*.5,y,2.499,hi-lo,.221,.202,'suBlack','Soffit rib')
            q.b((lo+hi)*.5,y+.286,2.542,hi-lo,.194,.137,'suSlate','Cable tray')
            for i in range(2):
                q.rod((lo,y-.299,2.473+.067*i),(hi,y-.299,2.473+.067*i),.027,'suSteel','Pipe',6)
    for x in(1.847,6.741,12.292):
        for y in(3.351,10.947):
            q.b(x,y,1.301,.341,.354,2.621,'suPaper','Column')
            q.b(x,y,.114,.412,.44,.224,'suBlack','Foot')
            q.place('SU poster',x,y-.207,1.516)
    for y in(2.374,7.978,12.262):
        tv(q.sub(16.816,y,0,-pi/2),0,-.059,1.868,1.549,'MULLY’S')
    # Purple illuminated grid, PA, dedicated mixer and two live microphones.
    f=q.sub(-1.928,7.634,0,pi/2)
    f.b(.0,-.864,.129,6.117,2.292,.249,'suBlack','Stage')
    f.b(0,0,1.427,4.123,.181,1.958,'suViolet','Performance wall')
    for k in range(15):
        for j in range(7):
            f.b((k-7)*.264,-.103,.628+j*.254,.249,.041,.237,'suLilac'if k not in (1,13)else 'suPinkLamp','Glass brick')
    for v in(-1,1):
        f.b(2.302*v,-.147,1.172,.083,.107,2.167,'suPinkLamp','Light')
        f.b(2.581*v,-.557,.876,.571,.583,1.163,'suBlack','PA cabinet')
        for k in range(2):f.rod((2.581*v,-.847,.661+.424*k),(2.581*v,-.875,.661+.424*k),.172,'suCoal','Cone',13)
        f.c(.629*v,-1.454,.977,.014,1.477,'suBlack','Microphone',8)
        f.c(.629*v,-1.454,.29,.142,.067,'suCoal','Base',10)
        f.rod((.63*v,-1.453,1.691),(.767*v,-1.596,1.782),.024,'suBlack','Mic',7,.051)
    spot(f,0,-1.646,2.519,4.687)
    f.light('SU | live',(0,-.763,2.067),52,3.284,.683,(0,-.117,1.006),(.862,.035,.891))
    f.light('SU | uplight',(1.51,-.784,.459),42,.61,.446,(-.636,-1.589,1.906),(.282,.112,1.))
    booth(q.sub(-.915,2.976,0,pi/2),1.847,True)
    q.b(-1.817,2.889,1.492,.237,2.05,1.22,'suSlate','Mixer')
    for i in range(6):q.b(-1.689,2.901,1.042+i*.163,.039,1.876,.103,'suBlack','Unit')
    # Rectangular light panels run around a separate white corner bar.
    f=q.sub(5.782,3.285,0,pi)
    cash_bar(f,5.468,True)
    section_shelf(f,.034,2.168,4.968,.662,19,'suBlack')
    for q2,w in ((f,5.476),(f.sub(-2.229,1.282,0,pi/2),1.473)):
        n=round(w/.827)
        if q2 is not f:food_counter(q2,w,'suBlack','suBlack')
        for j in range(n):
            x=w*((j+.5)/n-.5)
            q2.b(x,-.492,.483,w/n-.117,.067,.697,'suGreyLamp','Light box')
            for k in range(9):q2.b(x+(.079*(k-4)),-.528,.484,.021,.009,.679,'suPaper','Fluting')
    # Seating and grouped café furniture, central axis reserved for the performance.
    for i,x in enumerate((-.391,1.327,9.127,11.227)):
        seating(q.sub(x,14.031),1.679,'suScarlet',False)
        q.b(x,12.961,.734,1.331,.697,.074,'suElm','Table',r=.012)
        for v in(-1,1):
            q.b(x+v*.576,12.98,.362,.032,.512,.737,'suBlack','Foot')
            q.place('SU seat 4',x+v*.424,12.298,0,pi)
    for j in range(2):
        for i in range(3):
            x=8.213+i*1.816;y=5.883+j*4.003
            cafe_table(q,x,y,i+j,3 if (j+i)%2 else 4,.0)
    for i in range(4):
        a=q.sub(15.518,2.432+i*3.463,0,-pi/2)
        seating(a,2.587,'suScarlet')
        a.b(0,-1.019,.783,1.491,.676,.054,'suOak','Table',r=.01)
        for v in(-1,1):
            a.b(v*.633,-1.019,.391,.065,.456,.762,'suBlack','Leg')
            a.place('SU seat 1',v*.429,-1.721,0,pi)
    # Leave the stair aperture and arriving line clear of suspended elements.
    for x in (.772,3.116,7.537,13.119):
        for y in(3.928,8.191,12.643):
            q.place('SU theatre lamp',x,y,2.397)
            q.light('SU | basement',(x,y,2.172),32 if x>2 else 18,3.339,2.553,colour=(1.,.786,.562)if x>2 else (.923,.659,.789))
    q.light('SU | bar',(5.32,2.148,2.129),78,4.449,1.429,colour=(.637,.761,1.))
def lewis_views():
    f=B
    f.shot(510,'Lewis’s • junction of Gower Street and Gower Place',(-14.969,-11.196,2.462),(-1.518,1.688,7.929),17.6)
    f.shot(511,'134–136 Gower Street',(-2.914,-5.445,1.576),(1.567,.229,1.916),20)
    f.shot(512,'George Farha Café • hot counter',(9.357,3.462,1.588),(11.483,8.446,1.443),18.5)
    f.shot(513,'Gower Place • Grab & Go',(2.742,6.234,1.558),(-.918,8.999,1.427),21)
    H.shot(514,'The Huntley • study in walnut',(2.781,2.403,1.525),(6.69,2.718,1.386),18.6)
    H.sub(z=HL).shot(515,'The Huntley • hearth',(1.937,4.096,1.413),(2.076,7.139,1.289),15.3)
    f.shot(516,'Down to Richard Mully’s',(5.084,3.571,1.52),(5.334,9.429,1.025),18.7)
    a=f.sub(z=-3.5)
    a.shot(517,'Mully’s • from the stage',(.369,7.349,1.794),(4.817,3.056,1.419),18)
    a.shot(518,'Mully’s • open mic',(3.506,7.617,1.371),(-1.414,7.439,1.241),22)
    a.shot(519,'Mully’s • the light box bar',(10.423,11.583,1.553),(8.713,4.666,1.267),17.3)
    start=[(-.862,-3.966,-.081),(-.401,-2.883,-.081),(-.044,-1.593,-.08),
           (.03,-.554,-.001),(.06,.922,.037),(.347,2.187,0)]
    f.walk('Students’ Union • George Farha Café and takeaway counter',start+[(1.187,3.194,0),(2.932,3.746,0),(8.198,3.76,0),(9.573,4.088,0),(10.421,4.947,0),
        (10.688,5.793,0),(11.486,6.283,0),(12.443,6.017,0),(12.864,5.376,0),(12.549,4.172,0),
        (11.636,3.649,0),(9.535,3.518,0),(3.339,3.534,0),(1.252,3.993,0),(.781,4.586,0),(.78,7.168,0),(.854,8.461,0),(.831,10.493,0)])
    coords=[f.p(x,y,z+1.617)for x,y,z in start+[(.729,3.979,0),(.762,8.177,0),(.716,12.332,0),(.583,14.673,0)]]
    coords.extend([H.p(x,y,1.641) for x,y in ((3.207,-.385),(3.189,.818),(3.174,1.623),(3.319,2.017),(3.621,2.416))])
    route('Students’ Union • Gower Street to the Huntley',coords)
    pts=start+[(1.294,3.081,0),(2.631,3.659,0),(3.856,3.832,0),(4.701,4.278,0),(5.116,4.898,0),
        (5.243,6.038,0),(5.237,6.244,-RSTEP),(5.238,8.141,-9*RSTEP),(5.238,9.362,-9*RSTEP),
        (5.242,9.537,-10*RSTEP),(5.233,11.677,-3.5),(5.199,12.47,-3.5),(4.864,12.829,-3.5),
        (4.084,12.918,-3.5),(3.503,12.512,-3.5),(3.272,11.762,-3.5),(3.279,10.818,-3.5),
        (3.187,8.652,-3.5),(2.976,7.779,-3.5),(2.059,7.469,-3.5),(1.171,7.609,-3.5)]
    f.walk('Students’ Union • Gower Street to Mully’s basement stage',pts)

