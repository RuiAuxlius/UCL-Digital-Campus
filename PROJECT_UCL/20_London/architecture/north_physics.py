"""Gower Court and the Physics Building. The 2023 E corridor, exhibits, a reading
studio and an upstairs teaching suite connect to the North Cloisters.
"""
import geo as g
import campus_api as api
from north_parts import Frame,edge,screen,frame,doorway,arch,tile
from math import atan2,pi,cos,sin,tau,hypot
from random import Random

P=Frame(-60.282,60.679,atan2(-27.348,-2.238))
F=Frame()
G=1.544;H=3.782;U=G+H
C=9.094
A=P.at(0,C,-pi/2)
GROUP='43 Physics / '
IRON='nIron'
M='nStone'
STEEL='brushedMetal'
GLASS='clearPane'
front=[(0.,0.),(27.44,0.),(27.41,1.67),(32.11,1.4),(31.14,13.68),(31.,15.1),(28.,15.06),(26.99,16.16),(4.13,16.55),(-.53,16.57),(-.83,15.35),(-4.5,15.65),(-8.69,15.48),(-8.69,.261),(-3.8,.33),(-.03,.51)]
ramsay=[(-8.69,15.48),(-30.48,14.53),(-29.62,-4.3),(-18.57,-3.83),(-5.3,-3.25),(-5.46,.26),(-8.69,.261)]

def light_window(f,x,z,w=1.994,h=2.348,d=.17,m='bronze',inside=False,pattern=0):
    if not inside:
        f.b('Spandrel',x,d-.031,z,w+.184,.065,h+.132,'nSoot')
        f.b('Recess',x,d-.075,z,w+.079,.065,h+.068,'shadow')
    y=d if inside else d-.156
    screen(f,x,y,z,w,h,3,4,m,GLASS if inside else ('glass' if pattern%3 else 'darkglass'),.038)
    for s in (-1,1):
        f.b('Mullion',x+s*w/6,y-.026,z,.048,.089,h,m)
        f.b('Return',x+s*(w/2+.048),y-.035,z,.097,.236,h+.097,M)
        f.b('Hopper',x,y-.021,z+s*h*.248,w,.089,.054,m)
    f.b('Cill',x,y-.083,z-h/2-.058,w+.274,.413,.124,'nStone',.004)
    f.b('Lintel',x,y-.037,z+h/2+.062,w+.261,.304,.143,'nCast',.004)
    if pattern%4==1:
        for j in range(7):f.b('Blind',x,y-.037,z+h*.421-j*.048,w-.108,.012,.022,'nMantel')
    if inside:
        f.b('Inside stool',x,.369,z-h/2-.026,w+.227,.406,.064,'nWash',.005)
        for s in (-1,1):f.b('Inside lining',x+s*(w/2+.061),.338,z,.082,.219,h+.094,'wallIvory')

def ramsay_end():
    f=P
    g.group(GROUP+'01 Ramsay Laboratory / Gordon Street')
    f.poly('1931 range',ramsay,-.18,20.664,'brick')
    f.poly('Roof',ramsay,20.665,20.786,'lead')
    # The 1931 compromise omitted the proposed sculptural frieze and clads the base in Portland stone.
    a,w=edge(f,(-30.48,14.53),(-29.62,-4.30))
    for j in range(9):
        z=.242+j*.541
        a.b('Portland stone course',0,-.063,z,w-.061,.158,.536,'nAshlar')
        for i in range(13):a.b('Bed joint',(i-6+j%2*.5)*1.381,-.144,z,.006,.009,.534,'nSoot')
    for j in range(5):
        x=(j-2)*3.577
        for k in range(5):
            h=2.668 if k==0 else 2.462 if k<4 else 1.93
            z=(2.584,6.678,10.534,14.411,18.828)[k]
            light_window(a,x,z,2.335 if k<4 else 2.684,h,-.184 if k==0 else -.039,'bronze',False,k+j*2)
        for k in (-1,1):
            a.b('Brick quoin',x+1.364*k,-.101,10.539,.19,.261,11.458,'stock')
        a.b('Basement grille',x,-.294,.511,2.467,.057,.707,IRON)
        for k in range(20):a.b('Grille',x+.119*(k-9.5),-.359,.498,.019,.087,.671,'steel')
        if j%2==0:a.b('Glazed fanlight',x,-.374,3.586,2.15,.021,.017,'glow')
    for z,h,d,m in ((.087,.184,.311,'nSoot'),(.945,.133,.349,'nCast'),(4.501,.132,.291,'nStone'),
          (4.729,.194,.382,'nCast'),(4.85,.064,.425,'lead'),(16.286,.181,.198,'nStone'),(16.508,.242,.331,'nCast'),
          (16.697,.092,.374,'lead'),(20.373,.227,.289,'nStone'),(20.813,.224,.326,'nCast')):
        a.b('String course',0,-d/2,z,w+.029,d,h,m,.005)
    a.b('Parapet',0,-.032,20.678,w,.217,.348,'brick')
    for j in range(22):
        x=(j-10.5)*.817
        a.b('Iron fence',x,-.665,.661,.044,.048,1.299,'nIron')
        for i in range(5):a.b('Picket',x+i*.156,-.655,.601,.015,.015,1.181,'nIron')
    for z in (.232,1.122,1.298):a.b('Iron rail',0,-.662,z,18.006,.052,.034,'nIron')
    a.b('Department plaque',0,-.237,4.326,3.747,.086,.574,'navy',.008)
    a.txt('UCL    /    PHYSICS  &  ASTRONOMY',0,-.284,4.332,.169)
    # Roof services, one taller headhouse at the inserted post-war connection.
    for x,y,w,d,h in ((-24.,1.374,5.428,5.899,2.721),(-11.801,8.511,8.563,6.51,3.013),(-3.87,6.37,8.67,8.1,3.858)):
        f.b('Plant enclosure',x,y,20.704+h/2,w,d,h,'lead',.031)
        for i in range(12):
            for s in (-1,1):f.b('Vent',x,y+s*d*.497,20.854+i*h/12,w-.153,.132,.054,'steel')
        f.b('Cap',x,y,20.753+h,w+.129,d+.117,.112,'steel')
    for i in range(5):
        x=-21.755+i*1.564
        f.b('Duct',x,10.477,20.907,.684,6.713,.651,'steel')
        f.col('Extract',x,7.569,22.033,.278,2.163,'lead')
        f.col('Cap',x,7.569,23.183,.361,.176,'steel',16,.221)

def exterior():
    f=P
    ramsay_end()
    g.group(GROUP+'02 Richardson range / Gower Court')
    f.poly('Proportion of basement above grade',front,-.245,G-.137,'stock')
    f.poly('Non-enterable upper storeys',front,U+H-.103,20.243,'brick')
    f.poly('Roof deck',front,20.244,20.382,'lead')
    f.slab('Return',-8.827,-3.323,.383,15.495,G-.201,U+H,'brick')
    f.slab('East side of gallery',-3.342,30.867,10.632,15.179,G-.137,U+H,'brick')
    f.slab('Narrow bay',26.972,27.436,0,7.633,G-.13,U+H,'brick')
    f.slab('North junction',27.206,31.283,1.645,7.631,G-.145,U+H,'brick')
    # Eight bays, ochre stock, recessed metal lights, drain pipes, parapet.
    w=27.44/8
    for i in range(8):
        x=(i+.5)*w
        for j in range(5):
            z=G+.767+j*H+1.166
            inner=j<2 and i>=1
            a=f.at(x,0)
            if j==0 and i==0:continue
            if j==1 and i==0:f.b('Wall',x,.229,z,w,.447,H,'brick')
            if inner:
                for s in (-1,1):
                    x0=x+s*(w+2.009)/4
                    f.b('Window pier',x0,.196,z,(w-2.004)/2,.404,H+.011,'brick')
                    f.b('White lining',x0,.394,z,(w-2.004)/2,.117,H+.009,'plasterWhite')
                for b,e in ((G+j*H,z-1.174),(z+1.174,G+(j+1)*H)):
                    f.slab('Spandrel',x-1.01,x+1.011,-.006,.413,b,e,'brick')
                    f.slab('White lining',x-1.01,x+1.011,.358,.454,b,e,'plasterWhite')
            light_window(a,0,z,1.999,2.349,.181 if inner else -.011,'sash',inner,i+2*j)
        f.b('Lower light',x,-.156,.725,1.988,.158,1.011,'glass')
        screen(f,x,-.273,.719,1.98,.966,3,2,'steel','darkglass',.04)
        if i>0:
            f.b('Area handrail',x,-1.231,.965,w,.052,.059,IRON)
            f.b('Area rail',x,-1.231,.238,w,.039,.032,IRON)
            for j in range(20):f.b('Iron bar',x+(j-10)*w/20,-1.233,.531,.018,.017,1.039,IRON)
            f.b('Area base',x,-1.242,.052,w,.273,.115,'nStone')
            f.b('Window well',x,-.652,.028,w,1.053,.094,'nRock')
        if i in (1,3,6,7):
            u=x+.447*w
            f.col('Downpipe',u,-.261,9.977,.063,20.116,'nIron',10)
            for k in range(9):
                f.col('Clamp',u,-.261,1.648+k*2.1,.084,.043,'nIron',9)
                f.b('Bracket',u,-.14,1.648+k*2.1,.116,.339,.058,'nIron')
    for z,h,d,m in ((.089,.143,.184,M),(1.431,.217,.219,'nStone'),(5.137,.162,.198,M),(5.28,.109,.286,'nCast'),
                      (16.49,.114,.223,'nStone'),(19.624,.241,.341,'nCast'),(20.307,.163,.252,M)):
        f.b('Course',13.707,-d/2,z,27.493,d,h,m,.007)
    # Shorter transition block faces the narrow yard alongside the lecture theatre.
    for i in range(4):
        a=f.at(-1.064-1.828*i,.181)
        for j in range(1,5):
            z=6.821+j*3.791-3.497
            screen(a,0,-.15,z,1.751,2.887,2,4,'steel','glass',.039)
            a.b('Spandrel',0,-.061,z+1.874,1.777,.168,.871,'nBlue')
        a.b('Mullion',.888,-.072,12.702,.091,.298,15.447,'steel')
    # Back court windows and roof lights, visible from London Centre for Nanotechnology.
    a,length=edge(f,(26.993,16.161),(-8.687,15.472))
    a.b('Rear wall',0,.297,10.074,length,.627,20.37,'stock')
    for j in range(10):
        for k in range(5):
            light_window(a,(j-4.5)*length/10,G+1.974+k*H,2.074,2.387,-.287,'steel',False,2*j+k)
    for j in range(6):
        a=P.at(3.133+j*3.981,8.45)
        a.b('Monitor curb',0,0,20.602,3.423,11.243,.487,'lead')
        for s in (-1,1):
            a.tilt('Roof lights',(0,21.153),(s*1.627,20.754),0,10.932,.077,'glass')
            for k in range(10):a.tilt('Rib',(0,21.216),(s*1.652,20.804),1.19*(k-4.5),.043,.057,'steel')
            a.shape('Gable',[(-1.693,20.732),(0,21.161),(1.69,20.732)],s*5.494-.043,s*5.494+.043,'lead')
    for x in (2.607,11.713,24.946):
        a=P.at(x,14.511)
        a.b('Roof duct',0,0,20.745,3.227,.831,.782,'steel')
        a.col('Vent',0,0,21.791,.273,1.281,'lead')
        a.col('Cap',0,0,22.541,.48,.251,'steel',15,.248)

def entrance():
    f=P
    g.group(GROUP+'03 Gower Court / covered entry')
    # Parallel rise from the courtyard into a level landing before seven chamfered steps.
    a=f.at(.011,-5.717,pi/2)
    a.shape('Gower Court approach',[(-3.175,-.056),(-3.175,.021),(.731,.253),(1.887,.253),(1.887,-.056)],-2.011,1.506,'nThreshold')
    for i in range(8):
        y=-8.809+i*.542;z=.021+i*.0317
        f.b('Ramp channel',.244,y,z-.013,3.405,.029,.027,'nIron')
        f.col('Upright',-1.406,y,z+.487,.033,.986,'nIron',7)
    f.rod('Top rail',(-1.406,-8.815,1.012),(-1.406,-4.825,1.251),.038,'nIron')
    for i in range(7):
        z=.251+(i+1)*(G-.251)/7
        v=-4.171+.296*i;x=.564-i*.121;X=2.191-i*.168
        pts=[(-1.361,v),(x,v),(X,-2.201+.137*i),(X,-.217),(-1.361,-.217)]
        f.poly('Chamfered return',pts,-.079,z,'nThreshold',.005)
        for j in range(3):
            a,w=edge(f,pts[j],pts[j+1])
            a.b('Nosing',0,.038,z+.004,w,.082,.016,'ochre',.003)
            a.b('Front',0,-.005,z-.034,w,.021,.063,'nStone')
    f.slab('Landing',-1.59,2.386,-1.281,.419,-.061,G,'nSlate')
    for i in range(5):f.b('Joint',-.84+i*.601,-.396,G+.002,.004,1.774,.008,'nGrout')
    for j in range(4):
        if j<3:
            x,y,z=-1.384,-4.173+j*.849,.306+j*.564
            f.col('Upright',x,y,z+.606,.034,1.142,IRON)
    for t in (0,.594):
        f.path('Sloping rail',[(-1.383,-4.39,1.295-t),(-1.383,-4.017,1.437-t),(-1.383,-2.172,2.552-t),(-1.383,.055,2.552-t)],.038,IRON)
        f.path('Return rail',[(2.183,-2.198,1.451-t),(1.155,-1.337,2.526-t),(1.124,-.15,2.552-t)],.032,IRON)
    for i in range(3):f.col('Newel',2.183-.51*i,-2.198+.428*i,1.09+.531*i,.031,.931,IRON)
    # Adjacent platform lift enclosure.
    f.b('Platform lift casing',2.42,-.711,1.539,1.542,1.274,2.916,'steel',.009)
    screen(f,2.42,-1.393,1.57,1.254,2.524,1,1,STEEL,'darkglass')
    f.b('Kickplate',2.42,-1.456,.593,1.211,.072,.627,'steel')
    f.b('Lift hood',2.421,-.742,3.053,1.641,1.516,.171,'nIron')
    for x in (-1.692,1.714):
        f.col('Canopy column',x,-.967,3.112,.139,3.777,'nBlue',15)
        f.col('Plate',x,-.967,1.568,.19,.128,IRON)
    f.b('Canopy',-.428,-.634,4.807,5.428,3.297,.181,'lead')
    for j in range(45):f.b('Soffit strip',-.428+(j-22)*.118,-.639,4.692,.093,3.297,.081,'oakDark')
    for j in range(4):f.col('Recessed light',-1.857+j*.991,-.638,4.621,.085,.023,'opalWarm')
    f.b('Fascia',-.426,-2.268,4.601,5.474,.135,.747,'nIron')
    f.b('UCL orange',-.425,-2.348,4.284,5.476,.036,.119,'nOrange')
    f.txt('Physics Building',-1.597,-2.348,4.644,.299)
    f.txt('UCL',1.395,-2.349,4.571,.469,'nOrange')
    # Set the clear opening of the single leaf to 920 mm.
    a=f.at(.339,.157)
    frame(a,0,0,G+1.151,1.066,.196,2.339,.073,STEEL,.005,'Aluminium channel',False)
    p=a.at(-.464,-.008,-pi*.467)
    screen(p,.466,0,G+1.098,.924,2.166,1,1,STEEL,GLASS)
    p.b('Push bar',.462,-.025,G+.794,.829,.076,.127,STEEL,.003)
    p.rod('Pull',(.817,.073,G+.839),(.817,.073,G+1.248),.017,STEEL)
    for x,w in ((1.187,.794),(-.519,.659)):
        screen(f,x,.168,G+1.193,w,2.387,1,1,STEEL,GLASS)
        f.b('Visibility strip',x,.11,G+.771,w,.018,.083,'nWash')
    screen(f,.339,.156,G+2.513,1.056,.396,2,1,STEEL,'glass')
    f.b('Door header',.284,.173,4.674,2.553,.217,.853,'wallIvory')
    for x,w in ((2.497,1.883),(-2.138,2.519)):
        f.b('White glazed bricks',x,.192,3.172,w,.327,3.584,'sash')
        for j in range(21):
            f.b('Bed joint',x,.021,1.619+.149*j,w,.014,.009,'nStone')
            for k in range(4):f.b('Perp',x+(k-1.691+j%2*.5)*w/4,.021,1.692+.149*j,.007,.014,.143,'nStone')
        f.b('Skirting',x,-.012,1.647,w,.129,.226,IRON)
    f.light('Threshold',.311,-.473,4.317,37,1.125,1.144)

def parquet(f,x,X,y,Y,z,p=.355):
    """Basket weave in recessed blocks. Fine joints remain dark along the polished floor."""
    f.slab('Parquet bed',x,X,y,Y,z-.111,z-.014,'nRock')
    nx=round((X-x)/p);ny=round((Y-y)/p);dx=(X-x)/nx;dy=(Y-y)/ny
    rand=Random(2023)
    for i in range(nx):
        for j in range(ny):
            for k in range(4):
                u=x+(i+.5)*dx;v=y+(j+.5)*dy
                w=dx;d=dy
                if (i+j)%2:w/=4;u+=(k-1.5)*w
                else:d/=4;v+=(k-1.5)*d
                f.b('Parquet strip',u,v,z-.016,w-.00183,d-.00183,.032,rand.choice(('oakLight','nDesk','oakLight','nDesk','nSand')))

def strip(f,x,y,z,drop=.34,d=1.893):
    for s in (-1,1):f.col('Suspended wire',x,y+s*d*.42,z-drop/2,.005,drop,STEEL,6)
    f.b('Reflector',x,y,z-drop,.141,d,.094,'nWash',.005)
    f.b('Fluorescent diffuser',x,y,z-drop-.053,.106,d-.046,.033,'opalGlow',.004)

def hall():
    f=P
    g.group(GROUP+'10 Gallery / parquet and doors')
    f.slab('Foundation',-3.358,31.571,.277,10.639,G-.234,G-.118,M)
    f.slab('Vestibule',-3.36,3.671,.154,7.752,G-.138,G,'nLino')
    f.slab('Entrance strip',-.238,1.172,.081,1.423,G,G+.021,'nSlate')
    f.slab('Entrance lining',-3.472,-3.262,.318,10.392,G,5.2,'plasterWhite')
    f.slab('Lining',3.337,3.56,.291,7.71,G,U+3.61,'plasterWhite')
    f.slab('Entrance backing',-3.341,3.416,.379,7.706,U-.091,U+3.618,'stock')
    f.slab('Window wall',7.208,7.477,.425,7.786,G,U+3.61,'plasterWhite')
    f.slab('Wall',-3.206,-.706,.307,.388,G,4.585,'wallIvory')
    for y in (2.578,5.746):
        strip(f,0,y,U-.193,.361,1.673)
        f.light('Entrance',0,y,4.653,98,1.618,1.482)
    f.b('Side lobby',-2.841,3.408,3.389,.773,5.979,3.836,'wallIvory')
    d=f.at(-2.419,4.041,pi/2)
    d.b('Lift trim',0,0,2.787,2.317,.087,2.577,STEEL)
    d.b('Opening',0,-.042,2.731,1.912,.108,2.352,IRON)
    for s in (-1,1):d.b('Lift',s*.456,-.092,2.698,.901,.08,2.301,'steel')
    d.b('Indicator',0,-.116,4.037,.343,.052,.166,'nIron')
    d.txt('E',0,-.151,4.026,.116,'nOrange')
    s=f.at(3.223,3.961,-pi/2)
    s.b('Entry graphic',0,0,3.265,4.441,.092,2.346,'nPetrol')
    s.txt('UCL   /   Physics & Astronomy',0,-.061,3.921,.245)
    s.txt('GOWER COURT',0,-.062,3.465,.271,'nBone')
    for i in range(9):
        r=.134+i*.049
        s.path('Spectrum',[(x,-.071,2.797+r*.421*sin(x*(i+2)))for x in [j*.085 for j in range(-22,23)]],.005,'nAqua'if i%2 else 'nOrange',5)
    for z,level in ((G,0),(U,1)):
        x=-3.283 if not level else 3.411
        X=31.658 if not level else 27.026
        if not level:
            parquet(f,x,X,C-1.097,C+1.097,z,.445)
        else:f.slab('Upper flooring',x,X,C-1.121,C+1.121,z-.104,z,'nLino')
        f.slab('Dado',x,X,C+1.095,C+1.553,z-.127,z,'nSlate')
        f.slab('Dado',x,X,C-1.528,C-1.095,z-.127,z,'nSlate')
        f.slab('Soffit',x,X,C-1.503,C+1.511,z+H-.205,z+H-.116,'plasterWhite')
        if not level:f.slab('Lobby ceiling',x,3.399,.313,C-1.49,z+H-.211,z+H-.073,'plasterWhite')
        f.slab('Far lining',x,X,10.453,10.678,z,z+H-.126,'plasterWhite')
        f.slab('Skirting',x,X,10.391,10.489,z,z+.142,'nSlate')
        f.slab('End lining',x-.125,x+.025,7.602,10.586,z,z+H-.141,'plasterWhite')
        if level:f.slab('Upper end',X,X+.229,7.579,10.517,z,z+H-.145,'plasterWhite')
        for a,b in ((7.241,8.565),(10.179,15.651),(17.263,23.007),(24.622,X)):
            f.slab('Passage wall',a,b,7.553,7.742,z,z+H-.145,'plasterWhite')
            f.slab('Skirting',a,b,7.718,7.771,z,z+.141,'nSlate')
        for j,x1 in enumerate((9.372,16.457,23.815)):
            p=f.at(x1,7.709,pi)
            opened=j!=1
            p.b('Lintel',0,.067,z+2.928,1.624,.217,1.368,'plasterWhite')
            doorway(p,z,1.446,2.251,'oakMid',True,opened,'oakMid')
            p.b('Sign',1.075,-.068,z+1.628,.468,.047,.211,'navy',.004)
            p.txt('Teaching lab'if level else 'Study room',1.075,-.097,z+1.655,.068)
            p.txt('Physics',1.075,-.097,z+1.592,.042,'nBone')
        # Alternating borrowed lights, kept wooden doors and cast plaster arch bays.
        for i in range(7):
            u=4.862+i*3.41
            p=f.at(u,10.408)
            if i in (1,3,5):
                doorway(p.at(0,-.078),z,1.291,2.184,'oakMid',True,False,'oakMid')
                p.b('Backing',0,-.033,z+1.103,1.418,.057,2.201,'glass')
                p.b('Panel',.982,-.036,z+1.553,.338,.067,.181,'navy',.004)
                p.txt(('D' if level else 'E')+'  /  '+str(11+i),.982,-.079,z+1.564,.061)
            for y,theta in ((10.417,0),(7.76,pi)):
                p=f.at(u,y,theta)
                screen(p,0,-.062,z+2.901,2.671,.618,4,1,'oakMid','glass'if (i+level)%3 else 'nOpal',.042)
                p.b('Head',0,-.093,z+3.262,2.728,.112,.079,'oakMid',.004)
        for i in range(9):
            u=3.189+i*3.404
            if u>X-.168:continue
            p=f.at(u,C,-pi/2)
            for side in (-1,1):
                p.b('Pier',side*1.275,0,z+1.188,.211,.269,2.373,'plasterWhite',.009)
                p.b('Skirting',side*1.274,0,z+.074,.231,.284,.146,'nSlate')
                p.b('Impost',side*1.275,0,z+2.377,.256,.346,.066,'nWash',.009)
            arch(p,0,0,.252,z+2.391,2.417,.787,.421,'plasterWhite')
            if u+1.73<X:
                if i!=7:strip(p,0,1.702,z+H-.229,.306)
                p.light('Gallery strip',0,1.702,z+3.031,71 if not level else 53,1.235,2.334)
        if not level:
            p=f.at(29.013,C,pi/2)
            p.b('Arch fascia',0,0,z+3.179,2.944,.237,.582,'plasterWhite')
            arch(p,0,0,.328,z+2.33,2.761,.447,.152,'plasterWhite')
            p.b('Archive title',0,-.169,z+3.117,2.763,.057,.361,'nIron')
            p.b('Department colour',0,-.205,z+2.961,2.756,.021,.033,'nOrange')
            p.txt('Department of Physics & Astronomy',-.196,-.211,z+3.137,.114)
            p.txt('UCL',1.119,-.211,z+3.132,.189)
            p=f.at(3.672,C,-pi/2)
            p.b('Banner',0,0,z+3.201,2.737,.09,.367,'nPetrol')
            p.txt('UCL  /  Physics & Astronomy',0,-.051,z+3.214,.143)
            p.b('Line',0,-.058,z+3.056,2.719,.019,.052,'nOrange')
            f.light('Opening wash',1.152,C,z+3.034,94,2.482,1.517)
        # Gallery end display with slatted backing, deep shadow lines and rails.
        if not level:gallery()
    f.light('D landing',5.227,8.722,U+3.018,83,2.741,1.914)

def gallery():
    g.group(GROUP+'10 Gallery / collections')
    a=P.at(26.849,10.329)
    for j in range(46):a.b('Slatted oak',(j-22.5)*.063,0,G+1.318,.041,.126,2.42,'oakMid',.002)
    a.b('Case',0,-.227,G+.351,2.755,.527,.561,'oakDark',.007)
    a.b('Backing',0,-.101,G+1.413,2.734,.074,1.543,'nPetrol')
    a.b('Glass',0,-.461,G+1.415,2.684,.016,1.488,GLASS)
    a.b('Head',0,-.212,G+2.187,2.749,.553,.097,'oakLight')
    for s in (-1,1):
        a.b('Frame',1.353*s,-.231,G+1.403,.032,.526,1.591,STEEL)
        a.b('Shelf',0,-.231,G+1.112+.447*s,2.681,.471,.018,GLASS if s>0 else 'oakLight')
    a.txt('UCL  /  Instruments of physics',0,-.176,G+1.901,.136)
    for i in range(5):
        x=(i-2)*.494
        a.b('Base',x,-.284,G+.763,.294,.177,.132,'nRail',.003)
        a.col('Post',x,-.278,G+1.007,.021,.368,'brass')
        if i%2:
            a.rod('Tube',(x-.18,-.294,G+1.155),(x+.18,-.282,G+1.254),.047,'brass',12,.072)
            a.ball('Lens',x+.182,-.282,G+1.254,.056,'glass',10,5)
        else:
            a.rod('Meter',(x,-.206,G+1.164),(x,-.357,G+1.164),.16,'brass',24)
            a.rod('Face',(x,-.349,G+1.164),(x,-.362,G+1.164),.134,'nBone',24)
            t=i*.586
            a.rod('Needle',(x,-.37,G+1.142),(x+.102*cos(t),-.37,G+1.151+.102*sin(t)),.004,IRON,5)
            for j in range(12):
                t=j*pi/11
                a.rod('Scale',(x+.105*cos(t),-.371,G+1.164+.105*sin(t)),(x+.122*cos(t),-.371,G+1.164+.122*sin(t)),.0027,IRON,4)
    a.b('Illumination',0,-.369,G+2.121,2.566,.046,.019,'opalWarm')
    a.light('Vitrine',0,-.369,G+2.018,17,1.733,.331)
    for j,u in enumerate((5.353,11.974,18.987,26.932)):
        p=P.at(u,7.876,pi) if j else P.at(u,10.306)
        p.b('Display',0,0,G+1.488,1.464,.069,.912,'nIron',.009)
        p.b('Screen',0,-.041,G+1.488,1.412,.02,.853,'nPetrol')
        p.txt(('GALAXIES','QUANTUM LIGHT','COSMIC RAYS','DARK MATTER')[j],-.192,-.061,G+1.77,.094)
        p.txt('UCL    /    P H Y S I C S',-.371,-.061,G+1.223,.041,'nBone')
        for i in range(74):
            t=i*.47;r=.265*i/74
            p.ball('Study',.313+r*cos(t),-.057,G+1.457+r*sin(t),.003+(i%5)*.0011,'nOpal' if i%3 else 'nOrange',5,3)
        for i in range(6):p.b('Contents',-.359,-.059,G+1.583-i*.047,.516-.043*(i%3),.011,.014,'nWash')
    for i in (4.68,11.712,18.822):
        p=P.at(i,10.323)
        p.b('Noticeboard',0,0,G+1.574,1.881,.073,1.224,'nIndigo')
        for j in range(5):
            u=(j-2)*.329
            p.b('Poster',u,-.047,G+1.63,.303,.014,.621,'nChalk')
            p.b('Diagram',u,-.064,G+1.721,.251,.016,.136,['nGarnet','nAqua','nMine'][j%3])
            for k in range(4):p.b('Abstract',u,-.058,G+1.571-k*.03,.231-k*.02,.009,.01,'nGrout')

def internal_stair():
    g.group(GROUP+'11 Return stair')
    f=P
    z=G+H/2
    tile(f,'Half landing',3.52,7.249,.481,3.844,z,.597,.613,'nThreshold')
    for i in range(2):
        x=4.381+i*1.859
        y=7.52 if i==0 else 3.844
        Y=3.844 if i==0 else 7.52
        dz=H/22
        d=(Y-y)/11
        b=G+i*H/2
        for j in range(11):
            t=b+(j+1)*dz;v=y+d*(j+.5)
            f.b('Tread',x,v,t-.156,1.674,abs(d)+.011,.313,'nThreshold',.006)
            f.b('Edge',x,v-d*.417,t-.023,1.688,.053,.047,'nBone',.004)
            for s in (-1,1):
                f.b('Spindle',x+s*.786,v,t+.436,.022,.024,.931,'nIron')
        for s in (-1,1):
            u=x+s*.786
            f.rod('Handrail',(u,y,b+.996),(u,Y,b+H/2+.996),.038,'oakDark')
            f.rod('Base',(u,y,b+.173),(u,Y,b+H/2+.173),.022,'nIron')
            for v,t in ((y,b),(Y,b+H/2)):f.b('Post',u,v,t+.478,.076,.077,1.081,IRON,.006)
        q=f.at(x,y,pi/2)
        q.tilt('Painted string',(0,b-.114),(Y-y,b+H/2-.114),0,1.698,.229,'wallIvory')
    for x,z in ((4.381,G),(6.24,U)):
        f.b('Turn out',x,7.621,z-.083,1.748,.221,.166,'nThreshold')
    f.b('Upper landing rail',4.433,7.614,U+1.017,1.812,.065,.059,'oakDark')
    for j in range(12):f.b('Picket',3.58+j*.153,7.613,U+.498,.033,.045,1.016,IRON)
    f.b('Inner cheek',6.325,7.59,G+.936,1.774,.171,2.567,'plasterWhite')
    f.b('Soffit',5.379,4.051,U+H-.183,3.994,7.632,.194,'plasterWhite')
    f.light('Natural light',5.241,.661,6.821,164,1.647,1.772,(5.382,4.348,4.638),(.747,.869,1))
    f.light('Stair',5.064,5.301,U+3.306,106,2.211,2.653)

def chair():
    for i,m in enumerate(('fabricTeal','fabricRed','nIndigo')):
        with g.prototype('Physics • chair '+str(i)):
            f=F
            f.b('Seat cushion',0,0,.452,.421,.428,.065,m,.024)
            f.b('Seat pad',0,-.018,.488,.394,.396,.024,m,.012)
            f.b('Backrest',0,.224,.717,.414,.054,.249,m,.021)
            for s in (-1,1):f.b('Side wing',.186*s,.202,.718,.058,.112,.237,m,.018,s*.232)
            f.rod('Tubular member',(-.181,.243,.827),(.181,.243,.827),.014,'steel',7)
            for s in (-1,1):
                f.path('Frame',[(s*.194,-.17,.431),(s*.228,-.189,.028),(s*.217,.202,.028),
                                  (s*.192,.174,.41),(s*.192,.236,.793)],.015,'steel')
                f.rod('Bar',(-.197,s*.147,.41),(.198,s*.147,.41),.017,'steel')
    with g.prototype('Physics • lab stool'):
        f=F
        f.col('Seat',0,0,.529,.203,.068,'nIron',22)
        for j in range(4):
            a=f.at(0,0,pi/2*j)
            a.rod('Leg',(.184,0,.014),(.119,0,.516),.016,'steel')
            a.col('Foot',.184,0,.022,.021,.039,'nIron',7)
        f.tor('Footrest',0,0,.191,.159,.013,'steel',18,5)

def room(floor):
    f=P;lab=floor==U
    g.group(GROUP+('13 First floor / teaching laboratory' if lab else '12 E floor / group study'))
    f.slab('Floor slab',7.285,27.223,.183,7.651,floor-.235,floor,'nLino' if lab else 'carpetBlue')
    f.slab('Soffit',7.278,27.101,.27,7.664,floor+H-.262,floor+H-.109,'plasterWhite')
    f.slab('Partition',26.782,27.115,.242,7.638,floor,floor+H-.222,'plasterWhite')
    f.slab('Skirting',26.667,26.804,.379,7.589,floor,floor+.139,'nSlate')
    for j in range(6):
        u=(j+2.5)*27.44/8
        for k in range(14):
            f.b('Radiator',u+(k-6.5)*.117,.509,floor+.364,.097,.168,.553,'nWash',.009)
        for z in (.146,.589):f.rod('Valve',(u-.862,.491,floor+z),(u+.882,.491,floor+z),.029,'steel')
        for i in range(8):
            f.b('Blind',u,.504,floor+2.961-i*.039,1.948,.061,.022,'nWash')
        f.light('Court window',u,.663,floor+2.054,72 if not lab else 84,1.796,1.768,(u,4.226,floor+1.023),(.784,.895,1))
        f.b('Soffit beam',u,4.093,floor+3.419,.247,7.197,.216,'wallIvory')
        for y in (2.217,5.649):
            strip(f,u+.376,y,floor+3.484,.343,2.267)
            f.light('Teaching strip',u+.376,y,floor+2.947,43 if not lab else 51,.677,2.302)
    if lab:experiments()
    else:study()

def board(f,z):
    frame(f,0,-.086,z,4.375,.096,1.719,.056,'brushedMetal',.006,'Board surround')
    f.b('Green chalkboard',0,-.052,z,4.314,.076,1.653,'boardGreen')
    f.b('Chalk tray',0,-.194,z-.785,4.287,.152,.044,'steel')
    for i in range(6):f.b('Chalk',.686+.127*i,-.201,z-.747,.087,.023,.022,'nChalk')
    f.txt('Superposition',-1.142,-.096,z+.466,.223,'nChalk')
    f.txt('u(x,t) = A sin(kx − ωt) + A sin(kx + ωt)',-.916,-.096,z+.103,.106,'nChalk')
    f.txt('= 2A sin(kx) cos(ωt)',-1.052,-.096,z-.222,.141,'nChalk')
    for j in range(3):
        pts=[]
        for i in range(57):
            t=i/56
            pts.append((.104+1.812*t,-.111,z+.423-j*.431+.152*sin(3*pi*t)*cos(j*.49)))
        f.path('Standing wave',pts,.0071,'nChalk' if j!=2 else 'nSand',5)
        f.rod('Baseline',(.073,-.11,z+.423-j*.431),(1.948,-.11,z+.423-j*.431),.0035,'nBone',4)

def study():
    f=P
    board(f.at(26.666,4.126,-pi/2),G+1.782)
    a=f.at(7.532,4.025,pi/2)
    a.b('Wall graphic',0,0,G+1.924,5.193,.063,2.448,'nPetrol')
    a.txt('Physics & Astronomy',0,-.046,G+2.788,.302)
    a.txt('Bloomsbury   /   UCL',0,-.046,G+1.082,.154,'nBone')
    r=Random(306)
    for i in range(320):
        x=4.796*r.uniform(-.5,.5);z=1.347*r.uniform(-.5,.5)
        a.ball('Night sky',x,-.056,G+1.886+z,r.uniform(.003,.016),'nOpal',5,3)
    for i in range(5):
        a.path('Trace',[(-2.31+.087*k,-.071,G+1.939+.314*sin(k*.136+i*.049)+.06*i)for k in range(54)],.005,'nSand',5)
    for i,x in enumerate((11.861,15.323,18.863,22.393)):
        a=f.at(x,3.822)
        a.b('Study desk',0,0,G+.764,1.432,3.073,.066,'oakLight',.009)
        for s in (-1,1):
            for t in (-1,1):
                a.b('Leg',s*.649,t*1.467,G+.374,.062,.062,.764,'nIron',.004)
            a.b('Stretcher',s*.657,0,G+.703,.062,2.953,.081,'nIron')
            for j in range(3):
                y=(j-1)*1.011
                a.ins('Physics • chair '+str((i+j)%3),s*1.049,y,G,-s*pi/2)
                if (j+i+s)%2==0:
                    q=a.at(.442*s,y,pi/2*s)
                    q.b('Laptop keyboard',0,0,G+.811,.347,.237,.021,IRON,.003)
                    q.b('Laptop lid',0,.113,G+.922,.347,.012,.207,IRON,.003)
                    q.b('Display',0,.105,G+.926,.33,.006,.181,'screenBlue')
                    for k in range(5):q.b('Keys',0,-.079+k*.029,G+.824,.29,.012,.005,'nRock')
                else:
                    a.b('Sketchpad',.428*s,y,G+.811,.306,.21,.022,'nChalk',.003,.094)
                    a.b('Pen',.419*s,y-.083,G+.829,.164,.009,.008,'nIron',.001,.211)
                    a.col('Cup',.257*s,y-.216,G+.852,.043,.111,'nGarnet',12,.054)
                    a.col('Coffee',.257*s,y-.216,G+.906,.049,.004,'nEbon',12)
        a.b('Power rail',0,0,G+.836,.113,2.937,.091,'nIron',.003)
        for j in range(5):a.b('Socket',0,(j-2)*.617,G+.883,.087,.071,.011,'sash')
    # Reading lamps, volumes and display of the night sky.
    for i in (12.831,19.917):
        a=f.at(i,7.312,0)
        a.b('Backing',0,0,G+.971,3.182,.214,1.936,'oakMid')
        for h in range(5):
            z=G+.164+h*.352
            a.b('Shelf',0,-.134,z,3.331,.426,.042,'oakLight')
            x=-1.544
            while x<1.462:
                w=r.uniform(.036,.104);t=r.uniform(.21,.294)
                a.b('Bound volume',x+w/2,-.205,z+t/2+.021,w-.002,.187,t,r.choice(['nGarnet','nAqua','nBone','nIndigo','nPetrol','nGrass']))
                a.b('Foil',x+w/2,-.302,z+t-.049,w*.72,.006,.014,'nBone')
                x+=w
        for j in (-1,1):a.b('End',j*1.62,-.091,G+.962,.079,.456,1.939,'oakDark')

def optics():
    with g.prototype('Physics • rail bench'):
        f=F
        f.b('Bench',0,0,.044,1.913,.413,.071,'nIron',.005)
        for s in (-1,1):
            f.rod('Guide',(-.883,s*.113,.113),(.883,s*.113,.113),.022,'steel')
            f.b('End block',s*.877,0,.119,.093,.374,.176,IRON,.009)
        for i in range(5):
            x=(-.787,-.42,-.167,.279,.671)[i]
            f.b('Carriage',x,0,.151,.113,.314,.089,'nRock',.009)
            f.col('Pillar',x,0,.309,.021,.266,STEEL,9)
            f.rod('Knob',(x,0,.211),(x,-.182,.211),.012,STEEL)
            f.rod('Knob',(x,-.181,.211),(x,-.219,.211),.031,'nIron',10)
            if i in (0,4):
                f.b('Target',x,0,.449,.038,.223,.223,'nWash' if i else 'nIndigo',.004)
                f.rod('Centre',(x-.042,0,.449),(x+.037,0,.449),.035,'glass',18)
            elif i==2:
                f.poly('Triangular prism',[(x-.065,-.051),(x+.066,-.051),(x,.066)],.372,.528,'nSpecimen')
            else:
                f.path('Cell',[(x,.104*cos(k*pi/12),.462+.104*sin(k*pi/12))for k in range(25)],.018,'brass',7)
                f.rod('Optical glass',(x-.011,0,.462),(x+.011,0,.462),.091,'clearPane',20)
        for i in range(42):
            f.b('Graduation',i*.041-.841,-.17,.083,.004,.045 if i%5==0 else .021,.006,'nWash')
    with g.prototype('Physics • oscilloscope'):
        f=F
        f.b('Enclosure',0,0,.188,.526,.359,.343,'nWash',.012)
        f.b('CRT',-.074,-.183,.192,.298,.026,.214,'nPetrol',.005)
        for i in range(11):f.b('Graticule',-.212+i*.0273,-.198,.192,.0011,.001,.193,'nGrass')
        for i in range(7):f.b('Graticule',-.074,-.198,.102+i*.03,.281,.001,.0012,'nGrass')
        f.path('Waveform',[(-.212+i*.005,-.201,.192+.071*sin(.223*i)*cos(.049*i))for i in range(56)],.0023,'nScope',5)
        for i in range(3):
            for j in range(4):
                x=.112+i*.053;z=.081+.067*j
                f.rod('Dial',(x,-.181,z),(x,-.207,z),.017,'steel',9)
                f.rod('Cap',(x,-.207,z),(x,-.212,z),.0135,'nIron' if i!=1 else 'nOrange',9)
        for s in (-1,1):
            for t in (-1,1):f.col('Foot',s*.205,t*.112,.014,.016,.028,'nIron',7)
    with g.prototype('Physics • field study'):
        f=F
        f.b('Mount',0,0,.051,1.032,.551,.089,'nIron',.009)
        for s in (-1,1):
            x=s*.211
            f.col('Upright',x,0,.163,.037,.214,'steel',9)
            for j in range(5):
                f.path('Copper winding',[(x+j*.011,.216*cos(k*pi/14),.346+.216*sin(k*pi/14))for k in range(29)],.009,'nCopper',6)
        f.ball('Glass bulb',0,0,.353,.144,'clearPane',18,10)
        f.rod('Support',(0,0,.1),(0,0,.269),.023,'brass')
        f.path('Filament',[(-.073,0,.328),(-.04,0,.337),(0,0,.366),(.04,0,.337),(.072,0,.328)],.004,'opalWarm',5)

def experiments():
    optics()
    f=P
    board(f.at(26.68,3.917,-pi/2),U+1.888)
    for i,x in enumerate((11.946,15.387,18.842,22.392)):
        a=f.at(x,3.821,pi/2)
        z=U+.898
        a.b('Practical bench',0,0,z-.041,4.176,1.373,.081,'nDesk',.01)
        a.b('Apron',0,0,z-.109,4.063,1.244,.112,'oakMid',.003)
        for s in (-1,1):
            a.b('Shelf',s*1.799,0,U+.417,.431,1.081,.786,'wallIvory',.004)
            for k in range(4):
                for r in (-1,1):
                    a.b('Drawer',s*1.801,r*.551,U+.181+.162*k,.393,.034,.148,'nWash',.005)
                    a.b('Pull',s*1.8,r*.579,U+.219+.162*k,.138,.033,.024,STEEL,.003)
            for k in range(3):
                a.ins('Physics • lab stool',(k-1)*1.196,s*.906,U)
            a.b('Tray lip',0,s*.672,z-.026,4.161,.034,.069,'oakDark',.005)
        a.ins('Physics • rail bench',-.83,-.251,z)
        a.ins('Physics • field study',.961,.019,z)
        a.ins('Physics • oscilloscope',.127,.362,z)
        a.ins('Physics • oscilloscope',-1.399,.329,z,pi)
        a.b('Book',1.554,-.383,z+.019,.274,.332,.029,'nBone',.003,.143)
        for j in range(3):
            a.path('Test lead',[(.261+j*.041,-.11,z+.13),(.437,-.239,z+.129),(.524,-.364,z+.086),
                                (.726,-.427,z+.067),(.938,-.324,z+.086),(.91,-.151,z+.126)],.005,['nGarnet','nBlue','nIron'][j])
        a.b('Suspended trunk',0,0,U+2.446,4.117,.217,.132,'nWash',.004)
        for s in (-1,1):a.b('Drop',s*1.786,0,U+2.933,.092,.144,1.063,'nWash')
        for j in range(6):
            a.b('Socket',.606*(j-2.5),-.117,U+2.441,.133,.025,.096,'navy')
            a.b('Socket',.606*(j-2.5),.117,U+2.441,.133,.025,.096,'navy')
    a=f.at(7.541,4.157,pi/2)
    a.b('Cabinet',0,0,U+1.803,4.519,.252,3.341,'oakMid')
    for i in range(6):
        x=(i-2.5)*.707
        for j in range(4):
            z=U+.592+.663*j
            a.b('Drawer',x,-.164,z,.694,.084,.633,'nWash',.003)
            a.b('Label',x,-.221,z,.239,.035,.083,'navy')
            a.b('Handle',x,-.233,z-.184,.198,.058,.027,'steel')

def north_link():
    from north import connect_wilkins
    connected=connect_wilkins()
    g.group(GROUP+'04 North Cloister link')
    # The short turn through the retained North Junction uses the Wilkins axes.
    f=F.at(-53.769,0)
    z=.704
    f.slab('Vestibule',-1.641,3.265,14.414,16.564,z-.136,z,'nLino')
    f.slab('Return',-1.641,1.623,14.214,20.863,z-.157,z,'nLino')
    f.slab('Riser',-1.644,1.64,22.851,28.833,G-.313,G,'nLino')
    f.slab('Entrance ceiling',1.257,3.27,14.424,16.58,3.677,3.799,'plasterWhite')
    f.slab('Ceiling',-1.643,1.641,14.127,28.722,4.52,4.782,'plasterWhite')
    for y,Y in ((14.151,14.611),(16.419,16.613)):
        f.slab('Entry wall',1.206,3.239,y,Y,z,3.713,'plasterWhite')
    f.slab('Return wall',-1.563,-1.331,14.201,28.837,z,4.677,'plasterWhite')
    f.slab('End wall',-1.581,1.511,14.202,14.42,z,4.677,'plasterWhite')
    f.slab('Wall',1.359,1.625,16.413,28.749,z,4.654,'plasterWhite')
    f.slab('Transom',1.295,1.649,14.182,16.493,3.639,4.648,'plasterWhite')
    f.slab('Skirting',-1.366,-1.307,14.382,20.829,z,z+.134,'nIron')
    for y in (14.939,18.12,21.522,25.127,27.603):
        strip(f,0,y,4.519,.166,1.119)
        f.light('Link',0,y,4.212,54,1.252,1.519)
    # Seven steps between the two pair of timber doors.
    x,X=-1.027,1.039
    for s in (-1,1):
        f.b('Stair cheek',1.154*s,21.651,2.612,.224,3.888,3.995,'wallIvory')
        f.path('Handrail',[(.977*s,20.32,z+.937),(.977*s,20.884,z+.973),
                  (.977*s,22.885,G+.951),(.977*s,23.332,G+.952)],.031,'oakDark')
        for y,t in ((20.432,z+.924),(21.882,(z+G)/2+.951),(23.213,G+.958)):
            f.rod('Support',(s*.978,y,t),(s*1.158,y,t-.093),.019,'steel')
    for i in range(7):
        t=z+(i+1)*(G-z)/7
        f.b('Step',0,20.863+(i+.5)*.284,t-.157,2.103,.288,.314,'nLino',.004)
        f.b('Edge',0,20.869+i*.284,t-.017,2.083,.062,.037,'nSlate')
    for y,t,w,rot in ((19.85,z,1.403,pi),(23.901,G,1.423,0.)):
        a=f.at(0,y,rot)
        doorway(a,t,w,2.222,'oakMid',True,True,'oakMid')
        for s in (-1,1):a.b('Screen',s*1.048,0,(4.51+t)/2,.626,.161,4.51-t,'wallIvory')
        a.b('Spandrel',0,0,(4.51+t+2.257)/2,1.723,.163,4.51-t-2.253,'wallIvory')
        screen(a,0,-.102,t+2.536,1.311,.233,4,1,'oakMid','glass')
    for side in (-1,1):
        a=f.at(1.24*side,18.072,-pi/2*side)
        a.b('Noticeboard',0,0,z+1.611,1.77,.14,1.138,'nIndigo',.009)
        for i in range(4):
            u=.384*(i-1.5)
            a.b('Notice',u,-.077,z+1.663,.347,.026,.664,'nBone')
            a.b('Event',u,-.091,z+1.817,.307,.017,.124,'nGarnet' if i%2 else 'nPetrol')
            for j in range(8):a.b('Information',u,-.094,z+1.679-j*.031,.269-.029*(j%3),.009,.014,'nIndigo')
    # Both faces of the turn are signposted. Retain student circulation through the Wilkins panel.
    a=f.at(3.217,15.504,pi/2)
    doorway(a,z,1.727,2.488,'oakMid',True,True,None)
    a.b('Wayfinding',0,-.104,3.496,1.726,.068,.193,'navy')
    a.txt('Physics & Astronomy',0,-.142,3.505,.115)
    a=f.at(-1.234,15.913,pi/2)
    a.b('Direction',0,0,2.332,2.032,.054,.896,'navy')
    a.txt('UCL',-.582,-.037,2.552,.237)
    a.txt('Physics & Astronomy   >',0,-.036,2.239,.132)
    a.txt('Gower Court',-.293,-.036,2.051,.081,'nBone')
    f.cam(144,'North Junction • two sets of timber doors',(0,16.15,z+1.62),(.212,22.721,2.775),20)
    if connected:
        api.route('Wilkins • North Cloisters to Physics',[(x,y,t+1.62)for x,y,t in [
           (-46.331,15.526,z),(-49.903,15.494,z),(-52.938,15.534,z),(-53.724,16.463,z),
           (-53.768,20.742,z),(-53.761,22.822,G),(-53.785,26.434,G),(-53.779,28.679,G),
           P.p(29.676,C,G),P.p(26.882,C,G),P.p(23.867,C,G),P.p(12.132,C,G),P.p(4.132,C,G)]])

def details():
    g.group(GROUP+'14 Forecourt / paving and stands')
    f=P
    tile(f,'Forecourt',2.345,7.86,-8.474,-2.216,.067,.593,.633,('paving1','paving3','paving5'),.008,.052)
    for x in (5.141,6.991,7.823):
        f.path('Cycle stand',[(x,-4.851,.05),(x,-4.851,.682),(x,-4.741,.796),(x,-4.082,.796),
                 (x,-3.991,.682),(x,-3.991,.05)],.025,'steel')
    for j in range(18):
        f.b('Drain',5.251,-6.863+j*.023,.079,.513,.014,.014,'nIron')
    f.b('Wayfinding post',3.699,-6.243,1.029,.497,.131,1.986,'nIndigo',.009)
    f.b('Direction',3.699,-6.317,1.799,.514,.024,.457,'nOrange')
    f.txt('UCL',3.781,-6.338,1.803,.168)
    f.txt('Gower Court',3.699,-6.322,1.422,.073)
    f.txt('Physics',3.697,-6.324,1.291,.076)
    for i in range(4):
        f.b('Directory',3.698,-6.325,1.062-.084*i,.365-.038*(i%2),.016,.019,'nWash')

def views():
    f=P
    f.cam(139,'Physics • Gower Court approach',(1.887,-9.837,1.739),(.653,-.347,3.255),21)
    f.cam(140,'Physics • 2023 corridor',(31.328,9.155,G+1.613),(22.566,9.098,G+2.497),14.25)
    f.cam(141,'Physics • group study',(8.681,6.495,G+1.571),(17.638,3.548,G+1.352),19)
    f.cam(142,'Physics • practical laboratory',(9.106,6.548,U+1.67),(17.769,3.215,U+1.348),18)
    f.cam(143,'Physics • oscillations and optics',(13.524,1.888,U+1.572),(12.017,3.748,U+1.228),27)
    f.cam(145,'Gordon Street • Ramsay and the Union',(-50.105,-43.273,15.118),(-30.331,-15.531,16.343),11.41)
    f.cam(146,'Gower Court • Harrie Massey and Physics',(7.238,-10.737,2.537),(-2.637,-4.726,4.468),16.45)
    f.cam(235,'Physics • historic instruments',(25.472,8.433,G+1.576),(26.876,10.212,G+1.381),26.83)
    f.walk('Gower Place • Kathleen Lonsdale to Physics',[(56.453,-33.546,.031),(46.601,-33.325,.042),
        (31.471,-32.926,.061),(12.966,-32.531,.046),(6.182,-32.187,.047),(.483,-31.602,.043),
        (-1.566,-30.156,.042),(-1.963,-28.75,.067),(-1.749,-23.397,.071),(-1.391,-17.017,.062),
        (-.743,-14.945,.056),(-.48,-11.451,.048),(.022,-8.813,.036),(.011,-4.648,.267),
        (-.362,-4.324,.29),(-.474,-2.181,G),(.225,-1.331,G),(.344,-.84,G),(.341,-.434,G),
        (.339,1.738,G),(.338,6.211,G),(.935,8.667,G),(2.178,C,G),(6.688,C,G)])
    f.walk('Physics • Gower Court through the E gallery',[(1.616,-10.222,.042),(.023,-8.812,.036),(.011,-4.648,.267),
        (-.362,-4.324,.29),(-.474,-2.181,G),(.225,-1.331,G),(.344,-.84,G),(.341,-.434,G),(.339,1.738,G),
        (.338,6.211,G),(.935,8.667,G),(2.178,C,G),(6.688,C,G),(14.793,C,G),(23.808,C,G),(27.175,C,G)])
    f.walk('Physics • E gallery to study tables',[(3.792,C,G),(7.819,C,G),(9.347,8.586,G),(9.371,7.189,G),
        (9.341,2.099,G),(10.637,1.641,G),(16.837,1.632,G),(21.081,1.611,G),(24.833,1.687,G),(25.011,4.921,G)])
    f.walk('Physics • staircase and practical laboratory',[(1.963,C,G),(3.965,C,G),(4.394,8.425,G),
        (4.394,7.717,G),(4.394,3.988,G+H/2),(4.433,2.931,G+H/2),(5.322,2.624,G+H/2),(6.231,2.907,G+H/2),
        (6.241,3.721,G+H/2),(6.139,7.352,U),(6.133,8.584,U),(7.719,C,U),(9.284,8.832,U),
        (9.368,7.451,U),(9.373,3.622,U),(9.662,1.281,U),(13.631,1.237,U),(13.637,4.327,U)])

def build():
    import north_hotel
    from north_klb import porch
    north_hotel.union(P);north_hotel.health(P);north_hotel.pavement(P,porch)
    exterior();entrance();chair();hall();internal_stair();room(G);room(U);details();north_link();views()
