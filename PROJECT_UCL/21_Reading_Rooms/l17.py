"""Whittington Health Library. Level 1, library spaces only.

A local interior study. The April 2026 Whittington Health strategy cover and
reverse view calibrate the opposed room elevations. Window pitch, bay count
and annex positions are estimates, not survey or wayfinding information.
See research/L17.md for the evidence and dates.
"""
from math import pi,tau,cos,sin,sqrt,exp,atan2
import random
from l06_joinery import (F,kit,materials,seq,shell,curve,tiles,sockets,perimeter,
                          entrance,shelf,seat,desk,pc,placard,ceiling,diffused,vent)

TITLE='Whittington Health Library'
ZH='惠廷顿健康图书馆 · 高门翼一层'
ADDRESS='Level 1, Highgate Wing, Dartmouth Park Hill, London N19 5JG'
LONLAT=(-.14231,51.56662)
DATUM='Local origin at library threshold looking down the main room towards quiet study. Level 1 floor z=0. Postcode centroid, not a doorway coordinate.'
PALETTE,STYLE=materials('L17',{
    'Rug':'686b79','Rug2':'696979','Rug3':'646775','Wall':'e6e3e1','Maple':'e3b87e',
    'Seat':'343f75','Seat2':'252428','Cove':'f9f8f3','Trim':'595b69','Plinth':'cacbcf',
    'Ceiling':'f4f3ee','Mask':'23242a','Satin':'b9bcbb','Monitor':('16212c',('screen',.023)),
    'Offwhite':('f7f4eb','paint'),'Chartreuse':('bfc725',('paint',.34)),'Flex':('c8c749','plastic'),
    'LimeInside':('fff6d4',('light',.5)),'Sunflower':('f3bc18',('paint',.31)),
    'RawEdge':('e4b256','wood'),'Pumpkin':('d98121','plaster'),'Flame':('d12e24','fabric'),
    'Punch':('a72a25','fabric'),'Cord':('e74f31','fabric'),'Velvet':('b9982e','fabric'),
    'Velour':('85702f','fabric'),'TealFelt':('23665f','fabric'),'Petals':('f1e4c1','fabric'),
    'Alabaster':('f4e4af','plaster'),'Concrete':('424144','plaster'),'Spring':('252627','metal'),
    'Graphite':('242529','paint'),'Dove':('cacdd5','fabric'),'Violet':('545272','fabric'),
    'Surf':('9fd6d5','plastic'),'NHS':('005a99','paint'),'Orchid':('e5d7e5','paint'),
    'Flower':('ae688e','paint'),'Leaf':('548246','paint'),'Leaf2':('617a3f','paint'),
    'Loam':('50392c','stone'),'BookCloth':('217a9a','fabric'),'Blind':('8e939d','fabric'),
    'Arch':('7b7986','paint'),'Ash':('acaead','paint'),'Mist':('ced2c9',('window',1.15)),
    'Day':('d4e4f5',('window',1.91)),'Night':('474a72','paint'),'Chrome':('abaead',('metal',.14)),
    'Exit':('40e9bf',('light',1.3)),'Spot':('fff5df',('light',3.7)),'Tube':('fff9ef',('light',3.0))})
X0=-2.204
X1=5.581
Y=19.811
END=32.42
HIGH=3.718
LOW=2.791
DEN=2.726
DOOR=1.164
AB=2.641
BOARD=7.345
MAINBAYS=(6.121,9.797,13.473,17.149)
DW=1.089
DD=.703
ROUTES=['L17 • Main room to quiet study',
        'L17 • Inside the meeting room',
        'L17 • Along the book bays to the Little Room on the Left']
LOOK_END={ROUTES[0]:(2.544,32.32,1.024),ROUTES[1]:(10.83,5.223,1.756),
          ROUTES[2]:(-6.62,21.802,1.075)}

def arcwall(f,length,h=LOW,m='Wall',two=True,width=.14):
    """Origin lies on the wall centreline, with occupied side facing -y."""
    f.b('Partition',0,0,h*.5,length,width,h,m)
    for j in ([-1,1]if two else [-1]):
        f.b('Square skirting',0,j*(width*.5+.009),.052,length,.018,.104,'Plinth',.001)
        f.b('Top arris',0,j*(width*.5+.009),.106,length,.017,.008,'Plinth',.002)
        f.b('Reveal at deck',0,j*(width*.5+.012),h-.022,length,.024,.044,'Cove',.002)

def gap(f,x0,x1,y,head=2.202,h=LOW,m='Wall',d=.14):
    f.b('Door head',(x0+x1)*.5,y,(h+head)*.5,x1-x0,d,h-head,m)

def radiator(f,w=1.113,h=.641,z=.235):
    f.b('Convector',0,-.065,h*.5+z,w,.095,h,'Pearl',.003)
    for x in seq(-w*.481,w*.481,round(w/.031)):
        f.b('Rib',x,-.113,h*.5+z,.023,.009,h-.013,'White',.003)
        f.b('Inlet',x,-.068,h+z,.019,.054,.0013,'Trim')
    for side in [-1,1]:
        x=side*(w*.5+.041)
        f.tube('Tail',(x,0,z-.103),(x,-.076,z-.103),.011,'White')
        f.col('Valve',x,-.076,z+.043,.011,.317,'White')
        f.tube('Union',(x,-.076,z+.067),(side*w*.48,-.076,z+.067),.015,'Steel')
        f.col('Knob',x,-.076,z+.144,.024,.048,'Pearl')

def lightbay(f,w=1.598,s=1.036,h=2.929,t=HIGH,draw=.634,m='Wall',slim=False):
    # High-level windows in the three smaller rooms use a single casement.
    f.b('Under light',0,0,s*.5,w,.223,s,m)
    f.b('Window head',0,0,(h+t)*.5,w,.223,t-h,m)
    f.b('Skirting',0,-.12,.054,w,.017,.108,'Plinth')
    f.b('Sill',0,-.033,s,w+.071,.297,.035,'Soft',.004)
    H=h-s;z=s+H*.5
    for k in (-1,1):
        f.b('Jamb',k*(w*.5-.036),.035,z,.072,.109,H,'Ash',.002)
        f.b('Stop',k*(w*.5-.069),-.017,z,.019,.017,H,'Soft',.001)
    for a in (s+.043,h-.043):
        f.b('Sash rail',0,.038,a,w-.07,.118,.083,'Grey',.001)
    if not slim:
        f.b('Transom',0,.028,s+H*.638,w-.13,.125,.091,'Ash',.002)
        f.b('Lower bead',0,-.032,s+H*.638-.039,w-.13,.012,.022,'Soft')
        f.b('Catch',0,-.053,s+H*.638-.036,.12,.033,.023,'Steel',.003)
        f.b('Upper divider',0,.037,s+H*.828,.058,.089,H*.319,'Ash')
    f.b('Inner pane',0,.064,z,w-.141,.009,H-.144,'Clear')
    # Translucent sky and lower light stop stand in for unmodelled surrounds.
    f.b('Daylight',0,.106,z,w-.114,.006,H-.092,'Day')
    if not slim:
        f.b('Low fill',0,.085,s+.184,w-.157,.008,.259,'Mist')
        f.b('Lower sash',0,-.012,s+.486,w-.135,.089,.052,'Ash',.002)
        f.b('End stop',0,-.065,s+.501,w-.139,.018,.013,'Soft')
        for k in (-1,1):
            f.b('Reveal',k*(w*.5-.042),-.066,z,.042,.106,H,'Offwhite',.002)
            f.b('Lock',k*.312,-.079,s+.492,.108,.023,.021,'Steel',.001)
    if draw>0.:
        f.tube('Roll',(-w*.49,-.093,h-.046),(w*.49,-.093,h-.046),.043,'Blind',14)
        f.b('Solar shade',0,-.128,h-.5*draw-.039,w-.022,.007,draw,'Blind',.001)
        f.b('Edge bar',0,-.131,h-draw-.035,w-.021,.019,.021,'Plinth',.002)
        for k in (1,2):
            f.tube('Cord',(w*.5-.014*k,-.161,h-.02),(w*.5-.014*k,-.161,z-.304),.0014,'Soft',6)

def outside(f,width,number,h=HIGH,w=1.57,draw=None,s=1.056,
            head=2.946,m='Wall',slim=False,wl=77):
    step=width/number
    for j in range(number):
        mid=(j+.5)*step-width*.5
        t=f.at(mid)
        lightbay(t,w,s,head,h,draw[j] if draw else 0,m,slim)
        for sign in (-1,1):
            q=t.at(sign*(w+step)*.25)
            arcwall(q,(step-w)*.5,h,m,False,.223)
        if wl:
            z=.47*(s+head)
            t.area('Overcast sky',0,-.167,z,wl,w*.925,min(1.311,head-s-.06),
                (0,-2.84,z-.862),(.748,.85,1.))

def firedoor(f,m='Arch',side=-1):
    """Painted door with narrow vision strip and stainless pull."""
    w=DOOR;h=2.202
    for i in (-1,1):
        f.b('Door lining',i*(w*.5-.024),0,h*.5,.048,.158,h,'Trim',.002)
        for k in (-1,1):
            f.b('Architrave',i*(w*.5-.006),k*.092,h*.5,.086,.028,h+.042,'Arch',.002)
        f.b('Head casing',0,i*.092,h-.012,w+.08,.028,.076,'Arch',.002)
    f.b('Lintel',0,0,h-.026,w-.081,.155,.052,'Trim')
    f.b('Threshold',0,0,.002,w-.102,.139,.004,'Satin')
    r=(w-.107)*.5
    q=f.at(side*r,0,0,-side*1.594).at(-side*r)
    q.b('Lower rail',0,0,.358,r*2,.045,.696,m,.002)
    q.b('Head',0,0,2.006,r*2,.045,.281,m,.002)
    g=-side*(r-.234)
    for l,r0 in ((-r,g-.088),(g+.088,r)):
        q.b('Door leaf',(r0+l)*.5,0,1.286,r0-l,.045,1.16,m,.002)
    q.b('Slit',g,0,1.285,.176,.008,1.164,'Clear')
    for k in (-1,1):
        q.b('Slit bead',g+.087*k,0,1.286,.017,.053,1.167,'Trim',.001)
        q.b('Top bead',g,0,1.286+.578*k,.173,.053,.017,'Trim',.001)
        q.b('Foot plate',0,.023*k,.115,2*r-.017,.002,.205,'Satin')
        u=-side*(r-.078)
        for z in (.96,1.251):
            q.tube('Boss',(u,0,z),(u,.072*k,z),.009,'Polish')
        q.tube('Handle',(u,.072*k,.921),(u,.072*k,1.293),.011,'Polish')
    q.b('Door closer',side*(r-.116),.049,2.071,.232,.053,.065,'Satin',.004)

def door_wall(f,x0,x1,c,h=LOW,hinge=1,other='Wall',m='Pearl'):
    a,b=c-DOOR/2,c+DOOR/2
    arcwall(f.at((x0+a)*.5),a-x0,h,other)
    arcwall(f.at((x1+b)*.5),x1-b,h,other)
    gap(f,a,b,0,h=h,m=other)
    firedoor(f.at(c),m,hinge)


def pendant(f):
    # Hollow frustum with a pale lining. Origin at the lower rolled rim.
    n=52
    def tube(z,Z,r,R,m,flip=False):
        v=[(rad*cos(tau*i/n),rad*sin(tau*i/n),h)
           for h,rad in ((z,r),(Z,R))for i in range(n)]
        t=[(i,(i+1)%n,n+(i+1)%n,n+i)for i in range(n)]
        if flip:t=[k[::-1]for k in t]
        f.mesh('Spun shade',v,t,m,True)
    tube(.002,.424,.202,.171,'Chartreuse')
    tube(.003,.423,.199,.168,'LimeInside',True)
    for z,r in ((.003,.2),(.421,.169)):f.tor('Rolled rim',0,0,z,r,.0035,'Flex',48,8)
    f.col('Cap',0,0,.422,.17,.009,'Chartreuse',44)
    f.col('Holder',0,0,.299,.043,.243,'Offwhite',24,.067)
    f.col('Bell',0,0,.181,.092,.067,'Satin',28,.052)
    f.col('Luminaire',0,0,.14,.093,.02,'Spot',36)
    for i in range(3):
        q=f.at(a=i*tau/3)
        q.tube('Frame',(.042,0,.275),(.174,0,.327),.0022,'Satin',8)
    f.col('Grip',0,0,.435,.013,.026,'Flex')

def raft(f):
    f.b('Acoustic raft',0,0,.105,3.573,2.064,.21,'Ceiling',.008)
    f.b('Mounting frame',0,0,.226,3.186,1.892,.073,'Trim',.002)
    for x in (-1.389,1.389):
        for y in (-.682,.682):
            f.col('Rod',x,y,.498,.011,.534,'Spring')
            f.col('Hanger',x,y,.716,.029,.068,'Trim')
    for x in (-1.13,0,1.13):
        for y in (-.466,.466):
            f.col('Recess',x,y,-.001,.123,.003,'Trim',28)
            f.tor('Recess rim',x,y,-.006,.11,.012,'Satin',28)
            f.col('Opal disc',x,y,-.007,.105,.009,'Tube',36)
    f.col('Sounder',.574,0,-.029,.073,.064,'Pearl',20,.09)
    f.col('Centre plate',.574,0,-.064,.058,.007,'White')
    for i in range(13):
        q=f.at(.574).at(a=tau*i/13)
        q.b('Vent',.044,0,-.069,.018,.01,.003,'Line')
    f.path('Flexible supply',[(1.468,.339,.226),(1.47,.317,.457),(1.419,.278,.624),
            (1.296,.255,.676),(1.156,.255,.71)],.016,'Black')

def greenway(f):
    """A lit two-sided egress sign, abstract directional motif only."""
    f.b('Sign box',0,0,0,.37,.071,.151,'White',.006)
    for j in (0,pi):
        q=f.at(a=j)
        q.b('Lightbox',0,-.037,0,.358,.004,.139,'Exit',.001)
        q.b('Graphic',-.047,-.04,0,.059,.002,.112,'White')
        q.tube('Runner',(-.026,-.042,.037),(-.026,-.039,.037),.013,'Teal',10)
        for a,b in [
             ((-.034,.013),(-.05,-.021)),((-.05,-.021),(-.08,-.044)),
             ((-.046,-.011),(-.021,-.012)),((-.022,-.012),(-.007,-.036)),
             ((-.062,.009),(-.036,.017)),((-.064,.008),(-.071,-.008)),
             ((-.036,.009),(-.01,.002)),((.093,-.04),(.093,.037)),
             ((.067,.01),(.093,.04)),((.093,.04),(.119,.01))]:
            q.tube('Graphic',(a[0],-.041,a[1]),(b[0],-.041,b[1]),.006,
                'White'if a[0]>0 else'Teal',6)
    f.b('Bracket',0,0,.119,.257,.056,.09,'Wire')

def open_deck(f):
    f.group('02 Highgate Wing / Open deck and suspended fittings')
    f.slab('Exposed concrete',X0,X1,0,Y,HIGH,HIGH+.147,'Concrete')
    f.slab('Dark soffit',X0,X1,0,Y,HIGH-.035,HIGH,'Graphite')
    for i,y in enumerate(seq(.771,Y-.771,7)):
        f.b('Beam',(X0+X1)*.5,y,HIGH-.197,X1-X0,.268,.396,'Concrete',.004)
        f.b('Beam edge',(X0+X1)*.5,y,HIGH-.381,X1-X0,.284,.044,'Duct',.003)
        for x in (X0+.115,X1-.115):
            f.b('Haunch',x,y,3.124,.252,.267,.699,'Ceiling')
    # Concealed return behind floating acoustic panels.
    f.b('Return',4.728,Y*.5,3.155,.459,Y,.271,'Graphite',.009)
    for i in range(13):
        f.b('Collar',4.728,.635+1.538*i,3.155,.478,.039,.292,'Duct',.003)
    for x,z,r,m in ((-.77,3.213,.017,'Steel'),(1.676,3.173,.026,'Duct'),
        (1.783,3.165,.026,'Black'),(2.569,3.141,.055,'Spring'),(2.741,3.182,.038,'Duct')):
        f.tube('Long run',(x,0,z),(x,Y,z),r,m,14)
    for x in (-.17,.17):
        f.b('Galvanised tray',x,Y*.5,3.003,.026,Y,.058,'Steel',.002)
    for y in seq(.041,Y-.041,161):
        f.b('Cable tray bridge',0,y,2.982,.334,.024,.013,'Steel',.001)
    for i,x in enumerate(seq(-.137,.137,8)):
        f.tube('Cable',(x,0,3.005),(x,Y,3.005),.013,'Trim'if i%3 else'Ash',8)
    for y in seq(.193,Y-.193,11):
        f.b('Unistrut channel',0,y,2.959,.501,.038,.031,'Black')
        for k in (-1,1):
            f.col('Suspension',k*.22,y,3.318,.009,.711,'Steel',8)
    for y in (1.136,9.301,Y-1.262):f.ins('Lit plate',0,y,2.805)
    xf=3.389
    for j,y in enumerate((2.41,)+MAINBAYS):
        f.ins('Raft',xf,y,2.689)
        f.area('Six recessed lights',xf,y,2.643,54.2,3.125,1.49,c=(.956,.976,1.))
    for i,y in enumerate(seq(1.298,Y-1.314,8)):
        f.b('Lighting feed',-.166,y,3.113,2.806,.019,.02,'Spring')
        for k,x in enumerate((-1.366,.979)):
            z=2.135+(i%2)*.021
            f.ins('Shade',x,y,z)
            f.col('Ceiling rose',x,y,3.089,.045,.051,'Chartreuse')
            f.tube('Textile cord',(x,y,z+.441),(x,y,3.082),.0034,'Flex')
        f.area('Lamps',-.223,y,2.098,21.4,2.64,.433,c=(1.,.894,.753))

def ply(q):
    # Bent birch, rather than a flat slab. The upper shell curls back at
    # the shoulders. A rolled edge is revealed round the yellow laminate.
    s=seq(-1,1,19)
    def xyz(i,j):
        v=(j+1.)*.5
        return (.217*i*(1-.087*abs(j)**6),.202*j-.025,.464-.009*v+.013*i*i-.027*max(0,-j)**8)
    shell(q,'Seat','Sunflower',[[xyz(i,j)for i in s]for j in s],.012,2)
    for i in (-1.,1.):
        q.path('Exposed seat edge',[(x,y,z+.005)for x,y,z in [xyz(i,j)for j in s]],.0051,'RawEdge')
    p=seq(0.,1.,17)
    def xyz2(i,t):
        j=2*t-1
        return (.202*i*(1+.08*t-.123*abs(j)**6),
                .176+.094*t-.032*i*i-.011*sin(pi*t),
                .481+.346*t+.017*(1-i*i)*t)
    shell(q,'Back','Sunflower',[[xyz2(i,j)for i in s]for j in p],.012)
    for i in (-1.,1.):
        q.path('Back edge',[(x,y+.005,z)for x,y,z in [xyz2(i,j)for j in p]],.005,'RawEdge')
    for sign in (-1,1):
        a=.192*sign;b=.152*sign
        q.path('Sled',[(a,.19,.017),(a,-.179,.017),(a,-.194,.019),(a,-.206,.029),
                 (a,-.211,.059),(a,-.202,.38),(a,-.192,.407),(a,-.171,.421),
                 (a,-.143,.428),(a,.12,.428),(b,.17,.445),(b,.185,.471),
                 (b,.216,.655)],.009,'Chrome',11)
        for y in (-.142,.156):
            q.b('Glide',a,y,.006,.023,.062,.012,'Trim',.002)
        for y in (-.1,.111):
            q.b('Cleat',a,y,.444,.024,.062,.041,'Trim',.003)
        for z in (.537,.634):
            y=.164+.258*(z-.48)
            q.tube('Rivet',(b,y-.007,z),(b,y+.028,z),.007,'Satin')
    for y in (-.127,.119):
        q.tube('Tie',(-.192,y,.429),(.192,y,.429),.008,'Polish')
    q.tube('Foot tie',(-.192,.19,.017),(.192,.19,.017),.009,'Polish')

def disc_table(f):
    f.rnd('White oval',0,0,.72,.953,.676,.029,.332,'Offwhite',.003,k=14)
    f.rnd('Underside',0,0,.702,.814,.596,.012,.25,'Pearl',.001,k=9)
    f.col('Satin post',0,0,.362,.043,.673,'Polish')
    f.col('Shoulder',0,0,.685,.127,.031,'Steel',28,.151)
    f.col('Base',0,0,.014,.253,.021,'Satin',36,.234)
    f.col('Glide',0,0,.004,.235,.008,'Neoprene',32)

def paperbin(q):
    q.col('Basket',0,0,.142,.096,.277,'Surf',20,.134)
    q.tor('Rolled edge',0,0,.275,.132,.006,'Surf',22)
    q.col('Insert',0,0,.282,.128,.003,'Teal',20)
    q.tor('Bag',0,0,.273,.137,.004,'Pearl',23)
    for i in range(12):
        a=i*tau/12
        q.tube('Crinkle',(.138*cos(a),.138*sin(a),.271),(.128*cos(a+.043),.128*sin(a+.043),.239),.002,'Pearl',6)
    for i in range(3):
        q.ball('Paper',(i-1)*.049,.057*cos(i*5),.282,(.033,.043,.015),'Paper',7,4)


def orchid(f,flowers=True):
    r=random.Random(33 if flowers else 88)
    f.col('Pot',0,0,.061,.062,.121,'Soft'if flowers else 'Satin',26,.078)
    f.col('Compost',0,0,.122,.074,.007,'Loam',24)
    f.tor('Ring',0,0,.121,.078,.005,'White'if flowers else'Chrome',26)
    for j in range(12):
        q=f.at(a=j*2.4)
        length=r.uniform(.105,.204);z=r.uniform(.069,.153)
        v=[];t=[]
        for i in range(10):
            u=i/9;w=.031*(.12+.88*sin(u*pi))
            for k in (-1,0,1):
                v.append((length*u,w*k,.117+z*sin(u*1.98)-length*u**4*.569+.009*abs(k)))
            if i:
                a=3*i-3;t.extend([(a,a+3,a+4,a+1),(a+1,a+4,a+5,a+2)])
        q.mesh('Blade',v,t,'Leaf2' if j%3 else'Leaf',True)
        q.path('Midrib',v[1::3],.001,'Leaf2',5)
    if not flowers:return
    for side in (-1,1):
        q=f.at(a=side*1.412)
        t=curve((0,0,.12),(.01,-.05,.341),(-.021,-.031,.587),(.147,.018,.487))
        q.path('Stem',t,.0021,'Leaf')
        q.col('Stake',0,-.026,.268,.0016,.34,'Liner',7)
        for j in range(6,13):
            a,b,c=t[j]
            u=q.at(a,b,c,a=(-1)**j*1.157)
            u.tube('Stalk',(0,0,0),(0,-.031,.012),.001,'Leaf',6)
            for k in range(5):
                ang=k*tau/5
                u.ball('Sepal',.013*cos(ang),-.031,.011+.013*sin(ang),(.011,.004,.011),
                        'Flower' if k==4 else'Orchid',7,4)
            u.ball('Lip',0,-.037,.012,.0051,'Mustard',7,4)

def gridart(f,seed=243):
    r=random.Random(seed)
    f.b('Ash frame',0,0,0,.919,.038,.742,'Satin',.002)
    f.b('Window mount',0,-.02,0,.895,.003,.718,'Paper')
    f.b('Grid',0,-.022,0,.617,.002,.466,'Dark')
    for i in range(4):
        for j in range(3):
            m=r.choice(['Velour','Fern','Night','Olive','Surf','Plum','Navy','Teal','Amber','Mustard','Rose'])
            f.b('Colour study',.152*(i-1.5),-.024,.152*(j-1),.1517,.002,.1517,m)
            f.b('Lamina',.152*(i-1.5)+r.uniform(-.055,.055),-.0253,.152*(j-1),.017,.0007,.147,
                r.choice(('Olive','Night','Violet','Rose','Fern','Blue','Amber')))
    f.b('Glazing',0,-.028,0,.891,.003,.702,'Clear')

def folders(f):
    for x in (-.304,.304):
        f.path('Rack frame',[(x,-.238,.067),(x,.201,1.542),(x,.211,1.576),
               (x,.231,1.568),(x,.239,.052)],.017,'Satin')
        for y in (-.238,.239):
            f.tube('Wheel',(x-.015,y,.044),(x+.015,y,.044),.044,'Mask',12)
            f.tube('Axle',(x-.016,y,.044),(x+.016,y,.044),.021,'Steel')
    for i in range(4):
        j=f.at(0,-.193+.091*i,.255+.307*i)
        j.b('Pocket',0,-.015,0,.596,.134,.017,'Trim',.003)
        j.b('Back',0,.058,.132,.596,.01,.267,'Clear',.001,(-.25,0,0))
        j.b('Lip',0,-.078,.036,.596,.013,.073,'Trim',.001)
        for n in range(3):
            x=(n-1)*.183
            j.b('Leaflet',x,-.011,.129,.169,.054,.241,'White',.002,(-.278,0,0))
            j.b('Banner',x,-.027,.174,.159,.002,.071,('Teal','Blue','Amber','Navy','Rose')[(n+i*2)%5],0,(-.278,0,0))
            for h in range(3):
                j.b('Leaflet print',x-.019,-.044-.004*h,.119-.014*h,.106,.003,.006,'Greyblue',0,(-.278,0,0))

def advert(f):
    f.b('Roller housing',0,0,.06,.811,.081,.114,'Satin',.008)
    for x in (-.241,.241):f.b('Toe',x,0,.014,.063,.321,.022,'Satin',.002)
    f.col('Staff',0,.026,.994,.009,1.984,'Steel')
    f.tube('Roller',(-.399,0,2.017),(.399,0,2.017),.017,'Steel')
    f.b('Vinyl',0,-.011,1.056,.782,.002,1.919,'NHS')
    f.b('Panel',0,-.013,1.675,.782,.002,.676,'Paper')
    f.b('Band',0,-.016,1.416,.744,.002,.094,'BookCloth')
    for i,(name,size,ink,z)in enumerate([('Health Library',.084,'Navy',1.831),
             ('Library services',.066,'Rose',1.663),('Study spaces',.063,'Rose',1.578),
             ('Find a book',.061,'White',1.211),('Online resources',.053,'White',.876),
             ('Training',.057,'White',.562)]):
        f.txt(name,0,-.019,z,size,ink)
        if i>2:
            for j in range(3):
                f.b('Details',-.02-.04*(j%3),-.015,z-.086-.033*j,.55-.08*(j%3),.002,.011,'Surf')

def portal(f,w=1.983,h=2.471):
    a=w*.5
    for s in (-1,1):
        f.b('Cheek',a*s,0,1.142,.079,.228,2.284,'Arch',.002)
        for k in (-1,1):
            f.b('Architrave',s*a,.12*k,1.16,.127,.033,2.322,'Trim',.002)
    f.b('Aluminium square head',0,0,2.293,w+.112,.251,.123,'Trim',.001)
    f.b('Edge',0,0,.003,w,.18,.006,'Steel')
    f.b('Header',0,0,(2.354+h)*.5,w+.021,.141,h-2.354,'Pumpkin')
    for side in (-1,1):
        q=f.at(side*(a-.044),0,0,-side*1.61).at(-side*.466)
        q.b('Glass door',0,0,1.123,.914,.013,2.177,'Clear')
        for k in (-1,1):
            q.b('Stile',k*.446,0,1.118,.04,.048,2.217,'Arch',.002)
            q.b('Rail',0,0,1.128+k*1.049,.891,.051,.107,'Arch',.002)
            x=-side*.384
            for z in (.901,1.258):
                q.tube('Spigot',(x,0,z),(x,k*.069,z),.012,'Polish')
            q.tube('Handle',(x,k*.069,.839),(x,k*.069,1.307),.015,'Polish')
            for x in seq(-.387,.387,8):
                q.tube('Dots',(x,-.008,1.218+k*.257),(x,.008,1.218+k*.257),.016,'Soft')

def shell_main(f):
    f.group('01 Highgate Wing / Main room')
    tiles(f,X0,X1,-.07,Y)
    portal(f,h=HIGH)
    # Limit the model at the interior face of an indicative library lobby.
    tiles(f,-1.275,1.275,-1.893,-.07,mats=('Rug','Rug2'))
    q=f.at(0,-1.823,0,pi)
    arcwall(q,2.558,2.803,'Wall',False)
    for k in (-1,1):
        arcwall(f.at(k*1.259,-.911,0,-k*pi/2),1.822,2.813,'Wall',False)
    f.b('Lantern head',0,-.953,2.835,2.612,1.843,.066,'Ceiling')
    diffused(f.at(0,-.887,2.799),power=11)
    q.ins('Colour study 0',-.419,-.09,1.461,s=.891)
    placard(q.at(.416,-.074,1.473),.426,.606,'Blue','LIBRARY')
    arcwall(f.at((X0-.99)*.5),-.99-X0,HIGH,'Pumpkin')
    arcwall(f.at((X1+.99)*.5),X1-.99,HIGH,'Pumpkin')
    q=f.at(X0,Y*.5,0,pi/2)
    outside(q,Y,6,draw=[.731,.61,.824,.625,.558,.698],wl=51)
    for i in range(6):
        y=Y*(i+.5)/6
        f.ins('White radiator',X0+.117,y,0,pi/2)
        if i in (0,2,3,5):
            f.ins(('Orchid'if i==3 else'Sill plant'),X0+.031,y+.51,1.074,pi/2+i*.531)
    sockets(f.at(X0+.112,Y/2,0,pi/2),Y-.141,.927,0,9)
    east=f.at(X1,0,0,-pi/2)
    door_wall(east,-AB,.0,-1.545,HIGH,1)
    door_wall(east,-BOARD,-AB,-3.754,HIGH,-1,m='Arch')
    east.at(-4.978,-.121,0).ins('Folder stand',0,-.194)
    east.sign('Meeting Room',-4.602,-.071,1.567,.404,.154,'Blue')
    east.sign('Wellbeing',-.726,-.071,1.567,.371,.151,'Teal')
    outside(east.at(-(Y+BOARD)*.5),Y-BOARD,3,w=1.72,draw=[.767,.609,.661],wl=68)
    for i in range(3):
        y=BOARD+(i+.5)*(Y-BOARD)/3
        f.ins('White radiator',X1-.117,y,0,-pi/2)
        f.ins('Orchid' if i==0 else'Sill plant',X1-.026,y-.472,1.074,-pi/2)
        if i<2:f.ins('Colour study '+str(i),X1-.133,y+(Y-BOARD)/6,1.63,-pi/2)
    east.at(-7.998,-.327).ins('Resources')
    east.at(-6.818,-.277).ins('Resources',a=.063,s=.93)
    for i in range(2):
        y=(i+1)*(Y-BOARD)/3+BOARD
        sockets(f.at(X1-.114,y,0,-pi/2),2.414,.804,0,2)
    # Orange end aperture and the high-level presentation display.
    for x0,x1,m in [(X0,-.991,'Pumpkin'),(.991,1.177,'Pumpkin'),(1.177,X1,'Wall')]:
        arcwall(f.at((x0+x1)*.5,Y),x1-x0,HIGH,m)
    portal(f.at(0,Y),h=HIGH)
    f.sign('Quiet Study',0,Y-.071,2.603,1.216,.162,'Pumpkin','White')
    f.at(0,0,0,pi).sign('Whittington Health Library',0,-.071,2.635,1.947,.194,'Pumpkin','White')
    q=f.at(3.288,Y-.07)
    display(q,1.619,1.75)
    q.ins('Multifunction',1.586,-.428)
    q.b('Low cupboard',0,-.229,.416,1.802,.436,.782,'Soft',.003)
    q.b('Plinth',0,-.245,.044,1.722,.351,.088,'Arch')
    for j in range(4):
        x=.444*(j-1.5)
        q.b('Door',x,-.453,.428,.44,.019,.754,'Pearl',.003)
        q.tube('Pull',(x-.076,-.486,.72),(x+.076,-.486,.72),.005,'Steel')
    q.b('Top',0,-.242,.829,1.865,.48,.041,'Maple',.002)
    for i in range(6):q.ins('Monograph '+str(i),-.743+.283*i,-.283,.851,-.042*i)
    q0=f.at(1.624,Y-.072,1.408)
    placard(q0,.379,.465,title='COLLECTION')

def display(q,w,z,on=False):
    h=w*.576
    q.b('Bracket',0,-.055,z,w*.419,.112,h*.563,'Black')
    q.b('TV',0,-.127,z,w,.054,h,'Mask',.009)
    q.b('Panel',0,-.155,z+.005,w-.043,.003,h-.048,'Glow' if on else'Monitor')
    if on:
        q.b('Tool bar',0,-.158,z+h*.393,w-.044,.003,h*.123,'Navy')
        for i in range(6):
            q.b('App blocks',(i-2.5)*w*.142,-.158,z+h*.119,w*.127,.003,h*.197,
                   ('Teal','Amber','Plum','Navy','Blue','Olive')[i])
            q.b('App text',(i-2.5)*w*.142,-.158,z-.116,w*.091,.003,h*.031,'Paper')
    q.b('Standby lamp',w*.446,-.156,z-h*.473,.008,.004,.004,'Diode')

def reception(f):
    f.group('04 Main room / Enquiry counter and window roundels')
    # Enquiry desk runs crosswise to the PC bands.
    q=f.at(1.796,2.415,0,-pi/2)
    q.b('Carcase',0,0,.484,2.245,.669,.914,'Graphite',.006)
    q.b('Recess',0,-.342,.504,1.718,.018,.667,'Offwhite',.002)
    q.b('Base',0,0,.042,2.092,.596,.084,'Black')
    q.rnd('Laminate',0,0,.958,2.272,.681,.042,.023,'Offwhite',.003)
    q.at(a=pi).ins('Desktop active',-.514,.01,.98)
    q.ins('Monograph 5',.578,-.076,.98)
    q.ins('Pad',.822,-.075,.98,.044)
    q.ins('Task',.143,.76)
    q.at(a=pi).ins('Reading',-.187,.014,.98)
    q.sign('Library enquiries',0,-.357,.52,.829,.13,'Soft','Navy')
    q.area('Counter',0,0,2.305,24,1.972,.81)
    f.ins('Folder stand',4.23,.373,0,pi)
    for i,y in enumerate((2.105,4.192,8.982,11.103,13.224,15.345,17.466)):
        q=f.at(-1.519,y)
        q.ins('Roundel')
        q.ins('Yellow chair',.029,-.534,0,pi+.045*(i%4-1.5))
        q.ins('Yellow chair',-.011,.51,0,-.266 if i==0 else .023*(i%3))
        if i==0:q.ins('Pad',-.027,.041,.735)
        if i in (2,6):q.ins('Reading',.043,.012,.735,.065)
        if i==3:q.ins('Monograph 5',-.136,-.036,.735,-.05)
    for i,y in enumerate((5.959,7.052)):
        q=f.at(X0+.541,y,0,pi/2)
        q.ins('Worktop')
        q.ins('UCL terminal',0,0,.731)
        q.ins('Task blue' if i==1 else'Task',.051,-.586,0,pi+.127)

def terminal(q,name,live=False):
    q.ins('Desktop active'if live else'Desktop')
    m='Blue' if name=='UCL'else'NHS'
    q.b('Account card',-.339,.093,.108,.143,.003,.21,'Paper',.001,(-.25,0,0))
    q.b('Information',-.339,.1,.159,.131,.003,.069,m,0,(-.25,0,0))
    q.b('Foot',-.339,.091,.008,.155,.128,.011,'Clear',.001)
    q.b('Identifier',.173,.027,.473,.129,.007,.025,m,.001)
    q.txt(name,.173,.022,.473,.018,'White')
    for j in range(4):
        q.b('Leaflet',-.339,.081-.0033*j,.073-.013*j,.094-.009*j,.002,.006,'Greyblue')
    q.b('Laminated card',.435,-.138,.001,.162,.214,.0012,'White')
    q.b('Logo',.435,-.058,.002,.143,.029,.0012,m)
    for i in range(5):q.b('Notes',.431,-.105-.024*i,.003,.105-i*.005,.004,.0007,'Greyblue')

def workstations(f):
    f.group('05 Main room / Networked desks')
    r=random.Random(72)
    for row,y in enumerate(MAINBAYS):
        for sign in (-1,1):
            for i in range(3):
                q=f.at(3.253+(i-1)*(DW+.003),y+sign*(DD/2+.007),0,0 if sign<0 else pi)
                q.ins('Worktop')
                live=(i+row*2+sign)%5==0
                q.ins(('UCL' if row%2==0 else'WH')+' terminal'+(' lit'if live else''),
                      -.009,.001,.731,.047*sin(3*i+.431*row+.4*sign))
                q.ins('Tower',.341,.056)
                q.ins('Task blue' if (i+row+sign)%5==2 else'Task',r.uniform(-.087,.033),
                      -.628+r.uniform(-.119,.033),0,pi+r.uniform(-.219,.236))
                if i==1:
                    q.path('Power',[(0,.348,.736),(.069,.366,.693),(.063,.336,.362),
                                  (.137,.269,.092),(.218,.157,.046)],.007,'Lead')
        f.ins('Surf bin',1.437,y+(-.466 if row%2 else.72))
        f.b('Service cover',3.317,y,.011,.36,.319,.021,'Steel',.001)
        f.b('Cable gland',3.316,y-.19,.028,.344,.044,.038,'Trim',.001)


def hinged(q,w=.743,h=.957):
    # Easel and large hinged paper pad.
    for sign in (-1,1):
        x=.413*w*sign
        q.path('Leg',[(x,-.294,.009),(x,.013,1.768),(x,.343,.008)],.013,'Steel')
        for y in (-.294,.343):q.col('Ferrule',x,y,.023,.015,.044,'Mask')
    q.b('Easel',0,-.08,1.373,w,.021,h,'Satin',.003,(-.171,0,0))
    q.b('Paper pad',0,-.11,1.372,w-.034,.022,h-.054,'Paper',.001,(-.171,0,0))
    q.b('Clamp',0,-.041,1.821,w+.014,.061,.054,'Frame',.003)
    q.b('Tray',0,-.206,.896,w+.002,.106,.021,'Trim',.001)
    for j,m in enumerate(['Red','Black','Blue']):
        q.tube('Pen',(-.237,-.174-.021*j,.916),(-.113,-.174-.021*j,.916),.009,m)

def phone(q):
    q.rnd('Phone',0,0,.017,.208,.161,.034,.023,'Mask',.003)
    q.rnd('Receiver',-.067,0,.058,.048,.216,.036,.022,'Frame',.006)
    for k in (-1,1):
        q.rnd('Receiver',-.067,.068*k,.042,.054,.059,.03,.02,'Frame',.003)
    for i in range(4):
        for j in range(3):
            q.b('Button',.026+(j-1)*.024,-.051+.018*i,.037,.019,.014,.007,'Trim',.001)
    q.b('LCD',.019,.046,.037,.092,.039,.004,'Diode')
    q.path('Handset cord',[(-.068,-.106,.053),(-.118,-.137,.015),(-.154,-.046,.006),
                            (-.161,.023,.007),(-.104,.032,.018)],.003,'Lead')

def projector(f):
    for j in (-1,1):
        f.b('Ceiling plate',.107*j,0,-.013,.059,.179,.026,'Satin',.002)
        f.tube('Suspension strut',(.107*j,0,-.021),(0,0,-.128),.011,'Steel')
    f.rnd('Projector',0,0,-.184,.35,.282,.108,.032,'Pearl',.002)
    f.tube('Lens',(-.088,.135,-.186),(-.088,.177,-.186),.039,'Trim',18)
    f.tube('Glass',(-.088,.174,-.186),(-.088,.179,-.186),.03,'Glow',18)
    for j in range(13):
        f.b('Vent slot',.019+.01*j,.142,-.184,.005,.004,.063,'Greyblue',.001)

def three_rooms(f):
    # The annexes have no hospital circulation. Two short high windows
    # expose each of the small rooms to diffuse outdoor light.
    aw=AB
    q=f.at(X1,aw*.5,0,-pi/2)
    dw=4.053
    tiles(q,-aw*.5,aw*.5,.0,dw+.087)
    ceiling(q,-aw*.5,aw*.5,.081,dw,DEN)
    arcwall(q.at(aw*.5,dw*.5,0,pi/2),dw,DEN,'Alabaster')
    arcwall(q.at(-aw*.5,dw*.5,0,-pi/2),dw,DEN,'Alabaster')
    outside(q.at(0,dw),aw,2,DEN,.792,None,1.411,2.483,'Alabaster',True,0)
    radiator(q.at(0,dw-.112),1.113,.654,.192)
    for x in (-.648,.648):
        q.ins('Sill plant',x,dw-.033,1.43,2*x)
    q.area('Diffuse window pair',0,dw-.142,1.884,69,2.096,1.02,(0,1.177,1.047),(.803,.899,1.))
    sockets(q.at(-aw*.5+.072,dw*.5,0,pi/2),dw-.264,.823,0,2)
    sockets(q.at(aw*.5-.072,dw*.5,0,-pi/2),dw-.264,.823,0,2)
    diffused(q.at(0,1.418,DEN),power=24)
    vent(q.at(.632,2.239,DEN))
    wellbeing(q,dw)
    f.group('07 Meeting room / Ten places')
    bw=BOARD-AB
    q=f.at(X1,(AB+BOARD)/2,0,-pi/2)
    db=6.113
    tiles(q,-bw*.5,1.0*bw*.5,0,db+.077)
    ceiling(q,-bw*.5,bw*.5,.078,db,LOW)
    arcwall(q.at(-bw*.5,db*.5,0,pi/2),db,LOW)
    # Party wall shared by short and long annexes.
    q.b('Wall extension',bw*.5,dw*.5,(LOW+DEN)*.5,.14,dw,LOW-DEN,'Wall')
    q.b('Wall lining',bw*.5-.075,dw*.5,LOW*.5,.011,dw,LOW,'Wall')
    outside(q.at(bw*.5,(dw+db)*.5,0,-pi/2),db-dw,1,LOW,1.141,None,1.111,2.526,
            'Wall',False,41)
    radiator(q.at(bw*.5-.113,(dw+db)*.5,0,-pi/2),1.024,.611,.221)
    arcwall(q.at(0,db),bw,LOW)
    for x in (-1.117,1.117):
        for y in (1.609,4.393):diffused(q.at(x,y,LOW),power=0)
    for y in (1.6,4.337):
        q.area('Meeting room',0,y,LOW-.07,34,2.983,1.124)
    projector(q.at(-.139,2.77,LOW))
    vent(q.at(1.692,2.764,LOW))
    sockets(q.at(0,db-.072),bw-.27,1.076,0,4)
    sockets(q.at(-bw*.5+.074,db*.5,0,pi/2),db-.263,1.076,0,3)
    display(q.at(.117,db-.07),1.526,1.733,True)
    hinged(q.at(-1.54,db-.64,0,-.037))
    q0=q.at(-bw*.5+.089,3.82,1.683,pi/2)
    q0.b('Whiteboard',0,0,0,1.784,.031,.962,'Steel',.003)
    q0.b('Writing surface',0,-.019,0,1.756,.009,.933,'White',.002)
    q0.b('Pen tray',0,-.051,-.46,1.698,.075,.021,'Ash',.002)
    for k in range(2):
        placard(q.at(-bw*.5+.078,2.22-.551*k,1.581,pi/2),.277,.345,
                'Blue' if k==0 else'Amber','LIBRARY'if k==0 else'STUDY')
    control=q.at(.415,db-.563)
    desk(control,1.794,.756,modesty=True)
    control.ins('Desktop active',-.233,.033,.731)
    control.ins('Phone',.522,-.163,.732)
    control.ins('Task',.559,-.531,0,pi-.428)
    for j in range(2):
        q.ins('Meeting slab',-.248,1.683+1.685*j)
    for j in range(5):
        for k in (-1,1):
            q.ins('Visitor',-.25+1.023*k,1.184+.661*j,0,-k*pi*.5+.051*(j%3-1))
    q.ins('Pad',-.575,2.791,.731,-pi/2-.097)
    q.ins('Monograph 0',.138,1.807,.731,pi/2+.044)
    # Little Room on the Left. Separate from the main-room PC count.
    f.group('09 Little Room / Two shared terminals')
    sw=3.226
    q=f.at(X0,Y+sw*.5,0,pi/2)
    ds=4.78
    tiles(q,-sw*.5,sw*.5,0,ds+.101)
    ceiling(q,-sw*.5,sw*.5,.0,ds,DEN)
    for sign in (-1,1):
        arcwall(q.at(sign*sw*.5,ds*.5,0,-sign*pi/2),ds,DEN)
    outside(q.at(0,ds),sw,2,DEN,.828,None,1.327,2.46,'Wall',True,0)
    q.ins('Sill plant',-.812,ds-.046,1.346)
    radiator(q.at(-.221,ds-.116),1.112,.688,.247)
    q.area('Soft window',0,ds-.154,1.895,72,2.248,.862,(0,2.519,1.078),(.81,.908,1.))
    diffused(q.at(0,1.582,DEN),power=25)
    vent(q.at(-.619,3.087,DEN))
    for i in (-1,1):
        g=q.at((sw*.5-.077)*i,2.882,0,-i*pi/2)
        sockets(g,3.344,.983,0,3)
        for j in (-1,1):desk(g.at(j*.843,-.386),1.682,.717,'White')
        g.ins('Desktop',.068,-.406,.731)
        for j in (-1,0,1):
            g.ins('Visitor',.073+j*.743,-.902,0,pi+.135*j)
        if i<0:
            g.ins('Phone',.708,-.402,.732)
            placard(g.at(.538,0,1.699),.276,.357,'Teal','STUDY')
        else:g.ins('Monograph 1',-.963,-.342,.732)
    q.ins('Surf bin',-.791,ds-.527)

def drum(q,n,m,rings,K=44,Z=.0):
    """Asymmetric sewn shell. Sections run from foot to crown."""
    P=[];T=[]
    for j,section in enumerate(rings):
        z,rx,ry,y,peak,*other=section
        for i in range(K):
            a=i*tau/K
            seam=(1-.032*(.5+.5*cos(a*8))**6)if other else 1.
            P.append((seam*rx*cos(a),y+seam*ry*sin(a),z+peak*sin(a)+Z))
            if j:
                a=(j-1)*K+i;b=(j-1)*K+(i+1)%K
                T.append((a,b,b+K,a+K))
    T.extend((tuple(range(K))[::-1],tuple(range(len(P)-K,len(P)))))
    q.mesh(n,P,T,m,True)

def tub(q):
    for x in (-.207,.207):
        for y in (-.166,.198):
            q.col('Splayed foot',x,y,.059,.019,.113,'Polish',14,.025)
            q.col('Pad',x,y,.006,.02,.012,'Mask',14)
    drum(q,'Deep cushion','Velvet',[(.097,.297,.306,0,0),(.117,.319,.321,0,0),(.29,.321,.309,-.009,0),
         (.335,.313,.301,-.019,0),(.354,.263,.278,-.018,0),(.347,.18,.196,0,0)])
    pts=[];T=[];k=53
    # Horseshoe back with rounded front returns and folded over edge.
    cross=((.347,.355,.1),(.363,.36,.152),(.351,.365,.596),(.342,.353,.671),
           (.317,.327,.694),(.293,.291,.689),(.267,.279,.668),(.25,.27,.574),
           (.252,.256,.347),(.254,.275,.101))
    for i in range(k):
        a=-.776+i*(pi+1.552)/(k-1)
        for j,(x,y,z) in enumerate(cross):
            pts.append((x*cos(a),y*sin(a),z+max(0.,z-.31)*.293*sin(a)))
            u=10*i+j;v=10*i+(j+1)%10
            if i:T.append((u-10,u,v,v-10))
    T.extend((tuple(range(10)),tuple(range(len(pts)-1,len(pts)-11,-1))))
    q.mesh('Crescent back',pts,T,'Punch',True)
    q.path('Piping',pts[4::10],.004,'Cord',6)
    # Reversible geometric cushion and stitched edging.
    c=q.at(-.086,.135,.485,.222)
    s=seq(-1,1,15)
    def p(a,b,k):
        return (.133*a*(1-.131*abs(b)**7),.052*b+k*(.011+.057*(1-a*a)*(1-b*b)),
                .141*b*(1-.173*abs(a)**6))
    for k in (-1,1):
        shell(c,'Cushion','TealFelt',[[p(a,b,k)for a in s]for b in s],.005)
    for a in seq(-.639,.639,3):
        for b in seq(-.68,.68,3):
            l=[p(a+.147*cos(i*tau/12),b+.197*sin(i*tau/12),-1)for i in range(13)]
            c.path('Block print',[(x,y-.001,z)for x,y,z in l],.002,'Petals',5)
    q.rnd('Throw',.197,.218,.681,.144,.184,.041,.04,'Velvet',.014)
    q.rnd('Fold',.197,.137,.588,.143,.034,.201,.016,'Velvet',.008)
    for j in range(8):
        q.tube('Fringe',(.137+.017*j,.128,.493),(.14+.017*j,.123,.467),.003,'Velour')

def bean(q):
    drum(q,'Beanbag','Flame',[(.024,.317,.345,.013,0,1),(.057,.39,.391,0,0,1),
         (.134,.421,.424,-.006,.051,1),(.348,.465,.446,0,.211,1),
         (.434,.416,.391,.014,.269,1),(.398,.363,.339,.023,.26,1),
         (.247,.229,.163,-.037,.119,1),(.213,.136,.107,-.01,.063,1),
         (.217,.076,.072,-.012,.027,1),(.214,.026,.023,-.011,.002,1)],80)
    for i in range(8):
        a=i*tau/8;c=.972*cos(a);s=.972*sin(a)
        q.path('Seam',[(.393*c,.392*s,.059),(.424*c,.424*s-.006,.134+.051*sin(a)),
             (.466*c,.447*s,.351+.211*sin(a)),(.417*c,.392*s+.014,.438+.269*sin(a)),
             (.365*c,.341*s+.022,.403+.26*sin(a)),(.226*c,.162*s-.037,.249+.119*sin(a)),
             (.14*c,.11*s-.01,.219+.063*sin(a))],.003,'Punch',6)

def reading_lamp(q):
    q.col('Base',0,0,.021,.141,.041,'Steel',32,.114)
    q.col('Standing lamp',0,0,.879,.011,1.698,'Polish')
    for z,a,up in ((1.674,.516,-1),(1.241,3.639,1),(.896,1.198,1)):
        g=q.at(0,0,z,a)
        g.ball('Joint',0,0,0,.022,'Satin',12,6)
        g.tube('Arm',(0,0,0),(.143,0,-.064*up),.009,'Steel')
        g.tube('Shade',(.137,0,-.061*up),(.239,0,-.143*up),.031,'Satin',22,.077)
        g.tube('Reading light',(.238,0,-.143*up),(.24,0,-.145*up),.069,'Spot',22)
        g.col('Control',.04,0,-.019*up,.01,.039,'Trim',12)

def wellbeing(q,dw):
    q.group('06 Mike Clift Wellbeing Room / Quiet reflection')
    c=q.at(-.479,dw-.974,0,.228)
    tub(c)
    bean(q.at(.506,dw-.904,0,-.291))
    reading_lamp(q.at(-.913,dw-.421))
    q.ins('Colour study 1',-AB*.5+.103,2.551,1.621,pi/2,s=.766)
    # Low dark shelf near the orange chair.
    h=q.at(-.994,1.962,0,pi/2)
    for z in (.084,.573):h.b('Bookbox',0,0,z,1.107,.298,.037,'Graphite',.002)
    for x in (-.533,0,.533):h.b('Divider',x,0,.292,.031,.296,.575,'Graphite',.003)
    h.ins('Books 04',-.266,-.125,.103,s=(.57,1.,1.23))
    h.ins('Books 09', .266,-.125,.103,s=(.57,1.,1.21))
    h.ins('Monograph 1',.301,-.007,.593)
    h.rnd('Daylight lamp',-.232,-.02,.608,.173,.155,.033,.032,'White',.003)
    h.b('Reflector',-.234,0,.759,.23,.034,.303,'White',.007,(-.19,0,0))
    h.b('Diffuser',-.234,-.019,.759,.211,.011,.272,'Pearl',.003,(-.19,0,0))
    t=q.at(.153,1.788)
    t.col('Pedestal',0,0,.213,.052,.394,'Steel')
    t.col('Foot',0,0,.017,.227,.033,'Graphite',33)
    t.col('Coffee table',0,0,.409,.37,.031,'Offwhite',42)
    t.ins('Monograph 3',.123,.086,.425,-.11)
    t.ins('Pad',-.153,-.036,.425,-.172)
    t.col('Cup',.087,-.184,.472,.042,.094,'Surf',24,.049)
    for i in range(7):
        t.tube('Pencil',(.077,-.184,.428),(.078+.042*cos(i),-.184+.043*sin(i),.597+.01*sin(2*i)),
               .0036,('Red','Mustard','Teal')[i%3],6)


def carrel(q):
    # Independent acoustic carrels. No measured booth dimensions available.
    q.rnd('Carrel deck',0,0,.714,1.033,.714,.032,.014,'Maple',.002)
    for sign in (-1,1):
        x=.513*sign
        q.b('Panel',x,.001,.414,.024,.701,.646,'Ash',.003)
        q.b('Foot',x,.012,.051,.019,.626,.102,'Trim',.002)
        q.b('Screen',x,.087,1.011,.026,.552,.552,'Dove',.006)
        q.b('Edge',x,-.192,1.009,.027,.01,.549,'Violet',.001)
    q.b('Rear',0,.335,1.001,1.018,.042,.593,'Violet',.005)
    q.b('Pinboard',0,.31,1.023,.917,.013,.397,'Dove',.004)
    sockets(q.at(0,.298),.899,.831,0,1)
    q.b('Raceway',0,.259,.616,1.022,.084,.088,'Ash',.002)
    q.b('Surface plate',-.243,.293,1.113,.244,.014,.157,'Card',.001)
    for j in range(3):
        q.b('Text',-.261,.281,1.14-.021*j,.148-.018*j,.002,.007,'Greyblue')

def quiet(f):
    f.group('08 Quiet study / Print collection')
    tiles(f,X0,X1,Y,END+.072)
    ceiling(f,X0,X1,Y+.081,END,LOW)
    mid=Y+3.226
    door_wall(f.at(X0,Y,0,pi/2),0,3.226,1.554,LOW,1,'Wall','Arch')
    f.at(X0+.071,Y,0,pi/2).sign('Little Room on the Left',2.635,0,1.645,.786,.136,'Navy')
    arcwall(f.at(X0,(mid+END)*.5,0,pi/2),END-mid,LOW)
    arcwall(f.at(X1,(Y+END)*.5,0,-pi/2),END-Y,LOW)
    outside(f.at((X0+X1)*.5,END),X1-X0,3,LOW,1.377,(.314,.428,.222),1.38,2.552,'Wall',False,42)
    for x in (-.686,1.721,4.128):
        for y in (21.171,23.56,25.947,28.334,30.721):
            diffused(f.at(x,y,LOW),power=0)
    for x in (.436,2.909):
        for y in (22.056,26.239,30.424):
            f.area('Quiet study',x,y,LOW-.074,47,2.736,2.628)
            vent(f.at(x+.641,y+.327,LOW))
    for i,y in enumerate((22.859,24.748,26.637,28.526)):
        # Five levels of double-sided shelving in each free-standing unit.
        q=f.at(1.721,y)
        shelf(q,seed=319+853*i,bays=3,levels=5,sides=2,cap='Maple',m='Soft')
        for k in (-1,1):
            n=q.at(k*1.354,0,1.422,k*pi/2)
            n.sign('Print collection',0,0,.067,.425,.083,'Soft','Navy')
            n.sign('%02d'%(i+1),0,0,-.062,.162,.157,'Navy')
    h=f.at(-1.584,Y+.277,0,pi)
    # Single, plain display case is a small focal point from the main room.
    h.b('End',0,0,.82,.839,.182,1.64,'Offwhite',.002)
    for i in range(4):
        h.ins('Books %02d'%i,0,-.221,.26+.323*i,s=(.94,1.,1.))
        h.b('Display shelf',0,-.15,.247+.323*i,.861,.33,.026,'Soft')
    f.group('08 Quiet study / Twenty-three booths')
    f.at(X0+.071,26.328,0,pi/2).sign('Quiet study',0,0,1.881,1.161,.167,'Navy','White')
    f.at(X1-.071,26.174,0,-pi/2).sign('Quiet study',0,0,1.881,1.161,.167,'Navy','White')
    for i,y in enumerate((24.661,28.917)):
        placard(f.at(X0+.074,y,1.769,pi/2),.284,.38,'Blue'if i else'Teal','STUDY')
        placard(f.at(X1-.074,y,1.771,-pi/2),.282,.379,'NHS'if i else'Teal','LIBRARY')
    rows=[
        [(X0+.484,23.624+1.06*i,pi/2)for i in range(7)],
        [(X1-.489,20.579+1.06*i,-pi/2)for i in range(10)],
        [(1.686+(i-2.5)*1.06,END-.501,0)for i in range(6)]]
    n=0
    for row in rows:
        for x,y,a in row:
            n+=1
            q=f.at(x,y,0,a)
            q.ins('Carrel')
            q.ins('Task blue',.063*sin(n*2.77),-.621-.072*(n%4)*.4,0,pi+.148*cos(n))
            q.sign('%02d'%n,.287,.303,1.095,.141,.078,'Blue')
            if n%7==2:q.ins('Pad',-.056,-.094,.731,.134)
            if n%6==1:q.ins('Reading',.045,-.114,.731,-.031)
            if n%7==5:q.ins('Monograph %d'%(n%6),.327,.004,.731,.071)
    assert n==23

def assets(f):
    kit(f)
    with f.asset('Shade'):pendant(f)
    with f.asset('Raft'):raft(f)
    with f.asset('Lit plate'):greenway(f)
    with f.asset('White radiator'):radiator(f)
    with f.asset('Worktop'):desk(f,DW,DD,modesty=True)
    with f.asset('Meeting slab'):desk(f,1.395,1.682)
    with f.asset('Task blue'):seat(f,True,'Seat',False)
    with f.asset('Visitor'):seat(f,False,'Seat',False)
    with f.asset('Carrel'):carrel(f)
    with f.asset('Yellow chair'):ply(f)
    with f.asset('Roundel'):disc_table(f)
    with f.asset('Surf bin'):paperbin(f)
    with f.asset('Phone'):phone(f)
    with f.asset('Folder stand'):folders(f)
    with f.asset('Resources'):advert(f)
    with f.asset('Sill plant'):orchid(f,False)
    with f.asset('Orchid'):orchid(f)
    for j in range(2):
        with f.asset('Colour study '+str(j)):gridart(f,913+j)
    for n in ('UCL','WH'):
        for live in (False,True):
            with f.asset(n+' terminal'+(' lit' if live else'')):terminal(f,n,live)
    with f.asset('Tower'):
        f.b('Chassis',0,0,.401,.118,.317,.326,'Mask',.005)
        for z in (.279,.533):
            f.b('Underdesk bracket',0,0,z,.126,.319,.017,'Trim',.001)
        f.b('Bracket back',0,.171,.481,.135,.027,.416,'Trim',.001)
        f.b('Clip',0,.163,.692,.209,.056,.025,'Black',.002)
        for a in seq(-.038,.038,7):f.b('Fin',a,-.16,.394,.004,.006,.155,'Frame')
        f.b('Status',.035,-.161,.493,.012,.005,.005,'Diode')

def visits(f):
    f.cam(1701,'Under the chartreuse lights',(.124,6.614,1.734),(2.221,14.148,1.383),19.67)
    f.cam(1702,'Looking back to the library desk',(.585,18.628,1.534),(1.713,8.928,1.312),19.7)
    f.cam(1703,'Library enquiries',(-.663,4.699,1.498),(2.463,1.719,1.276),20.4)
    f.cam(1704,'Study at the sill',(.273,9.701,1.517),(-1.43,13.013,1.142),27.6)
    f.cam(1705,'Mike Clift Wellbeing Room',(6.443,1.386,1.411),(8.742,1.428,.789),21.3)
    f.cam(1706,'Networked workstations',(.751,8.034,1.568),(3.128,9.53,1.124),29.1)
    f.cam(1707,'Meeting Room',(6.132,3.645,1.567),(10.644,4.981,1.233),22.5)
    f.cam(1708,'Quiet Study Room',(-.27,21.306,1.588),(1.155,27.649,1.112),21.6)
    f.cam(1709,'By the study booths',(3.717,24.095,1.472),(4.063,28.596,1.194),21.6)
    f.cam(1710,'Little Room on the Left',(-3.229,21.398,1.381),(-6.573,21.516,1.08),19.5)
    f.route(ROUTES[0],[(0,-1.392),(0,2.49),(.247,4.277),(.463,6.504),(.421,8.387),
            (.123,10.121),(.031,13.745),(.216,16.43),(.017,18.78),(.002,20.576),
            (-.306,21.79),(-.332,24.045),(-.346,27.252),(-.246,29.181),(.285,29.93),
            (1.218,30.184),(2.009,30.454)])
    f.route(ROUTES[1],[(0,.201),(.047,2.437),(.213,3.49),(.815,4.083),(1.414,4.14),
           (2.46,4.137),(3.692,4.017),(4.438,3.776),(5.795,3.766),(6.546,3.789),
           (7.177,3.466),(8.135,3.432),(9.288,3.497)])
    f.route(ROUTES[2],[(3.708,27.797),(3.727,24.292),(3.714,22.741),(3.603,21.98),
             (2.823,21.432),(1.202,21.379),(-.136,21.342),(-1.492,21.37),
             (-2.89,21.354),(-3.523,21.405),(-4.63,21.443)])

def build():
    f=F('L17')
    assets(f)
    shell_main(f)
    open_deck(f)
    reception(f)
    workstations(f)
    f.group('06 Mike Clift Wellbeing Room / Annex envelope')
    three_rooms(f)
    quiet(f)
    visits(f)
