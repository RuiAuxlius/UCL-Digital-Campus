"""KLB 126, Teaching Laboratory 1. Right from the top of the returning stair.
Modelled as a lightly raked room with long worktops per the architect's images.
"""
from maps_earth import *
from maps_earth_link import wooddoor
Q=L.at(-33.537,10.761,T)
ENTER=-3.488
RISE=.924
TREAD=.301
DEPTH=2.073
def entrance():
    f=Q
    # The independent, short flight and an adjacent platform lift coexist.
    # Only the six-step route participates in animation.
    f.slab('Overhead',-5.684,1.686,-3.849,-.018,3.867,4.134,W)
    f.slab('Base',-5.738,1.811,-4.014,-2.925,-.182,.003,FLOOR)
    f.slab('Upper platform',-5.638,1.637,-1.318,.061,-.126,RISE,FLOOR)
    for j in range(6):
        u=-3.124+(j+.5)*TREAD;z=RISE*(j+1)/6
        f.b('Tread',ENTER,u,z*.5,2.376,TREAD+.003,z,S)
        f.b('Nosing',ENTER,u-.121,z-.017,2.377,.064,.035,'erGrain')
    for s in(-1,1):
        x=ENTER+s*1.096
        for j in(0,3,5):
            y=-3.124+(j+.5)*TREAD;z=RISE*(j+1)/6
            f.rod('Rail upright',(x,y,z-.03),(x,y,z+.927),.023,IRON)
        f.path('Railing',[(x,-3.367,.94),(x,-3.104,1.031),(x,-1.343,1.928),(x,-.948,1.928)],.038,INK)
    f.b('Return',-4.853,-1.496,1.985,.163,3.149,4.022,W)
    f.b('Partition',1.473,-1.581,1.989,.186,3.164,4.011,W)
    f.b('Cabin',-.931,-2.093,.498,1.572,1.654,1.027,IRON)
    f.b('Platform',-.924,-2.097,.946,1.378,1.551,.114,S)
    for x in(-1.704,-.173):
        f.b('Glass',x,-2.092,1.491,.053,1.677,1.587,PANE)
        f.b('Trim',x,-2.093,2.294,.071,1.688,.081,IRON)
        for i in(-1,1):f.b('Stile',x,-2.095+.801*i,1.381,.093,.108,1.893,IRON)
    f.b('Rail',-.934,-2.871,2.293,1.542,.074,.086,IRON)
    f.b('Back',-.949,-2.877,1.659,1.507,.021,1.178,PANE)
    f.b('Sign',-.86,-2.914,1.819,1.099,.064,.411,BLUE)
    f.txt('Platform lift',-.86,-2.956,1.812,.123)
    f.b('Lobby return',.641,-3.006,1.809,1.499,.247,3.714,W)
    f.b('Lobby corner',-5.703,-3.061,1.991,1.897,.291,4.137,W)
    f.b('Lobby header',-2.544,-3.124,3.544,5.247,.311,.709,W)
    f.slab('Outer backing',1.597,7.461,-3.014,-.061,-.131,4.369,W)
    f.slab('Window lining',-6.932,-4.895,-3.101,.093,-.092,4.37,W)
    f.wall(-6.982,7.228,0,.0,4.341,'erPaper',[(ENTER,1.674,RISE+2.443)])
    q=f.at(ENTER,-.036,z=RISE)
    wooddoor(q,.0,1.564,2.309,'mpHoney')
    q.b('Mount',0,-.14,2.67,3.431,.131,.411,BLUE)
    q.txt('126    /    Teaching Laboratory 1',0,-.217,2.667,.164)
    f.b('Lamp',ENTER,-2.024,3.779,.244,1.811,.142,GLOW)
    f.light('KLB | lecture room approach',ENTER,-2.211,3.553,93.,2.082,2.079)
    # Folding oak partition. Repeated shadow gaps continue across the rear
    # so the inner face remains legible behind the students.
    for j in range(68):
        x=-6.614+j*.203
        if abs(x-ENTER)<.956:continue
        f.b('Fold',x,.109,2.426,.198,.111,3.038,('mpHoney',ASH,'mpBeech',ASH)[(3*j+j//7)%4])
    f.b('Rail',.079,.113,3.878,13.767,.293,.144,W)
    for j in range(8):f.b('Door joint',-.989+j*.918,.171,2.381,.012,.023,2.939,WO)
def hall():
    f=Q
    # Wall finishes and actual sash recesses towards Gower Place.
    f.b('Backing',7.241,6.967,2.085,.269,13.981,4.736,W)
    f.b('End',.0,13.866,2.163,14.368,.286,4.489,'erPaper')
    # The east wing projects twice. Use a separate reveal depth at each
    # window. The sash at its outer end belongs to north_klb, and first
    # floor infills are removed in Bay only where this room is lit.
    last=.0
    for j,(y,depth,w) in enumerate(((1.5486,.45,1.512),(5.198,2.193,1.63),(9.008,2.194,1.629),(12.708,.151,1.516))):
        q=f.at(-6.551,y,T)
        end=y-w*.5
        f.b('Reveal',-6.663,.5*(last+end),2.126,.224,end-last,4.367,W)
        last=y+w*.5
        bot=max(.637,1.08-.217*j)
        for t in (-1,1):
            q.b('Plaster cheek',t*(w*.5+.062),depth*.5,2.057,.128,depth+.066,4.279,W)
        q.b('Lining',0,depth*.5,bot*.5-.034,w+.049,depth+.166,bot+.09,W)
        q.b('Lining',0,depth*.5,3.856,w+.061,depth+.162,.881,W)
        q.b('Sill',0,depth*.5-.113,bot,w+.116,depth+.319,.071,PAPER)
        q.b('Top',0,-.081,3.417,w+.133,.171,.179,ASH)
        q.light('KLB | high daylight',0,-.404,2.298,108.,1.614,2.441,(0,-4.841,.942),(.776,.886,1.))
    f.b('Reveal',-6.663,.5*(last+13.943),2.126,.224,13.943-last,4.367,W)
    # Head of the seating and the broad front teaching platform.
    floor=[(-.107,2.958,RISE)]+[(2.958+j*DEPTH,2.958+(j+1)*DEPTH,RISE-(j+1)*.231) for j in range(4)]
    for i,(a,b,h) in enumerate(floor):
        if i==4:b=13.73
        start=a+(.253 if i else .0)
        f.slab('Deck',-6.577,7.15,start,b,-.128,h,FLOOR)
        if i:
            f.slab('Step',-6.577,7.15,a,start,-.129,h+.1155,FLOOR)
            for x,w in ((-5.653,1.249),(.17,1.354),(6.227,1.363)):
                for y,z in((a,h+.231),(start,h+.1155)):
                    f.b('Nosing',x,y-.023,z-.009,w,.049,.024,'erGrain')
def bench(q,r):
    # Broad finger-jointed worktop assembled from individual cut lengths.
    q.b('Panel',0,-.031,.351,4.504,.638,.688,'erSlate')
    q.b('Shadow line',0,0,.637,4.54,.697,.076,INK)
    q.b('Block',0,0,.716,4.608,.746,.126,'mpHoney')
    for i in range(9):
        x=-2.293
        while x<2.293:
            d=r.uniform(.691,1.394)
            if x+d>2.036:d=2.294-x
            q.b('Strip',x+.5*d,(i-4)*.081,.782,d-.003,.08,.044,r.choice((ASH,ASH,'mpBeech','mpHoney',ASH)))
            x+=d
    q.b('Bullnose',0,-.362,.752,4.621,.034,.106,'mpBeech')
    for j in(-2,-1,0,1,2):
        x=j*.889
        # A deep knee recess faces each chair.
        q.b('Recess',x,-.361,.349,.823,.035,.539,S)
        q.b('Pull',x,-.399,.617,.189,.042,.023,IRON)
        if r.random()>.63:
            q.b('Field book',x,-.076,.823,.301,.391,.027,PAPER,r=.173*j)
            q.rod('Pencil',(x-.082,-.28,.843),(x+.041,-.184,.843),.006,WO,5)
        a=q.at(x+r.uniform(-.052,.052),-.731,-pi+r.uniform(-.213,.179))
        m='mpSeat' if r.random()>.5 else W
        for i in(-1,1):
            for t in(-1,1):a.rod('Leg',(.232*i,.212*t,.02),(.183*i,.182*t,.425),.014,S,6)
            a.rod('Back stay',(.176*i,.149,.401),(.196*i,.249,.788),.014,IRON,6)
        cushion(a,0,0,.431,.508,.462,.079,.069,m)
        # Rounded shell with a nearly semicircular shoulder.
        a.shape('Moulded back',[(.249*cos(t*pi/12),.649+.241*sin(t*pi/12)) for t in range(13)]+[(-.241,.534),(.241,.534)],.209,.254,m)
def roof():
    f=Q
    f.slab('Soffit',-6.793,7.236,.037,13.833,4.182,4.268,W)
    for i in range(6):
        y=1.223+i*2.14
        f.b('Truss',0,y,4.051,13.761,.196,.277,'erPaper')
        f.b('I flange',0,y,3.926,13.718,.279,.057,W)
        for j in(-1,1):
            f.b('Air duct',3.214*j,y+.649,3.991,3.29,1.096,.224,SILL)
            f.b('Return',3.214*j,y+.647,3.884,2.511,.859,.038,W)
            for k in range(9):f.b('Grille',3.214*j,y+.371+.068*k,3.864,2.316,.026,.023,IRON)
    for i in(-2,-1,0,1,2):
        x=i*2.739
        f.b('Conduit',x,.0+6.895,3.821,.091,13.346,.073,SILL)
        for j in range(7):f.col('Rod',x,.667+j*1.961,3.736,.01,.463,IRON,5)
        f.b('Lamp',x,6.875,3.517,.171,12.769,.107,W)
        f.b('Lamp glass',x,6.875,3.451,.153,12.755,.026,GLOW)
    for j in range(4):
        for i in (-1,0,1):f.light('KLB | laboratory row',i*3.6,2.263+3.317*j,3.367,74.,3.772,2.689)
    a=f.at(.221,7.784)
    a.b('Cradle',0,0,3.141,.166,.141,.69,IRON)
    a.b('Projector',0,0,2.811,.551,.462,.189,W,.008)
    a.rod('Lens',(.133,.233,2.846),(.133,.271,2.846),.061,BLACK,16)
    a.rod('Lens',(.133,.271,2.846),(.133,.288,2.846),.052,'mpIce',16)
    for i in range(13):a.b('Grille',-.179,.229,2.756+.0096*i,.138,.021,.005,S)
def teaching():
    f=Q
    q=f.at(0,13.654)
    q.b('Perimeter',0,-.081,1.961,5.043,.176,3.001,INK)
    q.b('Screen',0,-.191,1.974,4.882,.074,2.803,'mpIce')
    q.b('Graphic',0,-.248,1.933,4.654,.049,2.566,BLUE)
    q.txt('Earth Sciences',-.913,-.277,2.718,.286)
    q.txt('UCL',1.698,-.277,2.743,.29)
    q.txt('Plate boundaries',-.852,-.281,2.331,.138,'erGrain')
    for j in range(13):
        a=[(-1.921+.133*k,-.281,1.089+.069*j+.511*exp(-.39*(k-16)**2)*(.461+j/19)-.142*exp(-.141*(k-20)**2))for k in range(30)]
        q.path('Ridge section',a,.009,'erGrain' if j%2 else PAPER,4)
    for s in(-1,1):
        q.b('Board',s*4.449,-.099,1.797,3.437,.163,2.126,IRON)
        q.b('Surface',s*4.449,-.197,1.797,3.341,.081,2.013,W)
        q.b('Shelf',s*4.449,-.228,.812,3.414,.233,.049,IRON)
        q.b('Speaker',s*2.703,-.231,3.101,.293,.271,.487,INK)
    q=f.at(-3.131,11.895,pi)
    q.b('Lectern',0,0,.522,1.641,.548,1.036,S)
    q.b('Edge',0,0,1.063,1.707,.669,.084,ASH)
    q.b('Monitor',-.179,.058,1.412,.617,.067,.401,INK)
    q.b('Display',-.179,.014,1.412,.571,.024,.349,'mpDisplay')
    q.b('Stand',-.179,.078,1.194,.127,.089,.247,IRON)
    q.path('Microphone',[(.611,.103,1.088),(.608,.114,1.386),(.549,-.087,1.411)],.012,BLACK)
    q.at(0,.276,pi).txt('UCL',.0,-.029,.583,.216)
def views():
    for i,t,a,b,l in (
        (1840,'Six steps',(-3.438,-6.177,1.651),(-3.191,-.818,2.043),19.963),
        (1841,'Way in',(-3.476,-1.168,2.55),(-3.257,3.962,1.997),19.876),
        (1842,'Desks from the rear',(-1.166,.839,2.581),(.561,9.265,1.568),19.885),
        (1843,'Side aisle',(6.407,2.041,2.569),(-2.501,6.841,1.741),20.226),
        (1844,'Board and front row',(.121,6.053,2.217),(.0,12.171,1.269),19.596),
        (1845,'Projection from the floor',(-5.719,8.864,1.808),(-.238,13.028,1.529),20.368),
        (1846,'Thinking at the bench',(5.769,6.287,2.092),(.442,4.669,1.143),22.638),
        (1847,'View from the lectern',(-2.159,12.442,1.647),(.093,3.171,2.214),22.613),
        (1848,'Looking up the central aisle',(.121,11.581,1.638),(-.077,3.256,2.062),20.487),
        (1849,'Joinery and suspended rails',(5.754,10.739,1.669),(-.894,5.244,2.109),21.323)):
        shot(Q,i,'KLB | Teaching Laboratory 1 / '+t,a,b,l)
    a=[(ENTER,y,h) for y,h in ((-4.219,.0),(-3.193,0),(-1.261,RISE),(.361,RISE))]
    a += [(-3.399,.796,RISE),(-3.191,1.051,RISE),(-2.731,1.104,RISE),(-.613,1.11,RISE),(-.107,1.234,RISE),(.116,1.571,RISE)]
    Q.walk('KLB | 126 via the six steps',a)
    a=[(.116,1.571,RISE)]
    for j in range(4):
        y=2.958+DEPTH*j;h=RISE-.231*j
        a+=[(.117,y-.074,h),(.131,y+.369,h-.231)]
    a.extend([(.144,10.553,.0),(.338,11.477,.0),(1.053,11.726,.0),(1.714,11.769,.0)])
    Q.walk('KLB | teaching laboratory to lecturer position',a)
    Q.walk('KLB | return from the front to the side aisle',a[-1:]+[(4.237,11.653,.0),(5.541,11.308,.0),(5.974,10.731,.0)]+[(6.036,y,z)for x,y,z in a[-5::-1]])
def build():
    group(LAB)
    entrance();hall()
    r=Random(2018)
    for j in range(4):
        for x in(-2.91,3.178):bench(Q.at(x,2.473+j*DEPTH,z=RISE-.231*j),r)
    roof();teaching();views()
BLACK='erObsidian'
