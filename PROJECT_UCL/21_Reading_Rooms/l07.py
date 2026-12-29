"""Chandler House • second-floor Language & Speech Science Library.
Spatial evidence, local frame and hand-scheduled capacities in research/L07.md.
"""
from rrcraft import *
from campus_api import area, camera, route
import random

TITLE='Language & Speech Science • Chandler House'
ZH='语言与言语科学图书馆 · 钱德勒楼'
ADDRESS='Chandler House, 2 Wakefield Street, London WC1N 1PF'
LONLAT=(-.1228306,51.5258658)
DATUM='Centre of the outer white library entrance on level 2, +Y towards the interior glazing.'
G='L07 / '
PALETTE={};STYLE={}
def pack(kind,**pairs):
    for k,v in pairs.items():PALETTE['c'+k]=v;STYLE['c'+k]=kind
pack('paint',Chalk='f1f0ea',Ice='eeedeb',Pine='18704a',White='f4f3ec',Pear='80ae42',Skirting='c7c7bc',
     Green='478831',Leaf='528b2b',Fascia='373b3f',Dark='171d23',Seam='8f928a',Pale='dadbd2',
     Black='1c2128',Traffic='226e4b',Door='eeebe0',Yellow='d2a029',Magenta='a05271',Pipe='dfded1')
pack('plaster',Wall='f5f3ed',Shade='deddd5',Gallery='eeeae2',Soffit='e2e3e3',Beam='ebe9df')
pack('glass',Glaze='dbe9ec',IceTop='bcdacc',Flint='daefed')
pack('frost',Frost='d6dfe0')
pack(('ceramic',.29),IceBack='d0e1d3')
pack('plastic',Charcoal='181f29',Hinge='353b43',Mint='87bf40',Clay='c25c39',Cap='8a9098',Ink='0e1421',
     Blue='3482bb',Gum='d7af8c',Basket='a97039',Sky='7c9aad',Lime='83b535',Flame='b43b31',Bark='524434')
pack('rubber',Base='202125',Cord='191b20',Wheel='333336')
pack('ceramic',Pot='f2ece2',Cup='e2e8e2')
pack('fabric',Felt='7a9d46',Seat='90b446',Pistachio='a7bc56',BlackSeat='27292d',SeatGrey='abaeae',Shadow='6f7873',
     LimeSeat='81b423',Band='719228',Sand='998d69',Mauve='854b58',IceGrey='dad7cb')
pack('metal',Tube='c1c7c3',Bright='e9edee',Nickel='aeb2ad',Edge='8b9598',Iron='4a5156',Rail='696f65')
pack('stone',Reveal='dbd5c9',Brick='ad6a4d',PaleBrick='cc9070',RedBrick='99503c',Mortar='c2ab91',
     Grey='aaa8a0',Patina='696355',Portland='dfccad')
pack('carpet',Rug='686773',RugGrey='67666f',Quiet='696975',Hall='7a7878')
pack('wood',Chest='ae7f52',Oak='d9af75',Birch='d7b989',Wedge='928274',RailTop='774c34')
pack('paper',Page='e1ddcf',Paper='faf9f0',News='d1cdb8',Print='39344f',Map='f3e5cd',
     Laurel='45644b',Grass='54833e',Moss='2a502d',Jade='3e7346',Fern='628542',PaleLeaf='91ad59',Lemon='a9ba79',
     WallBlue='bbcfe0',WallGreen='c9d78c',WallCoral='d8a394',WallPink='d292ad',Poster='f3d561')
pack(('screen',.63),Panel='355b75',Marine='388c91',LCD='96caca',Backlight='d0e5e5',
     Record='265692',SkyBlue='61b5d0',Peach='d58d6d',Violet='5b4584',Chart='5fada5')
pack(('light',3.4),Lamp='f8f5e9',Day='f3f8ff',Puck='fff6e3')
pack(('light',.65),Red='d4433b',Led='63e68a')
SPINES=('4c5387','18364f','285579','805272','c8503f','ac7039','c69b59','d8bc72','edd549','4b594b',
        '447b79','4580a5','83a9b9','979caa','f4eedf','dfdcce','ded5bb','8b6752','84649a','bf7484',
        '516166','3f3434','654a45','913d36','e5e5d4','afbd9b','a0adcb','e69051','86575b','b2ab7e')
for i,c in enumerate(SPINES):
    k='cBinding'+str(i);PALETTE[k]=c;STYLE[k]='paper'
STYLE['cBright']=('metal',.157)
STYLE['cIceTop']=('glass',.113)
EXPOSURE=-.09
SPEED=.98
WEST=-4.155
EAST=12.796
INNER=4.928
H=2.876
REAR=18.737
CROSS=5.983
NORTH=22.848
CLEAR=-.107
R1='L07 • Green approach to the reading room'
R2='L07 • Reading desks and the courtyard window'
R3='L07 • Assessment tests and study aisles'
LOOK_END={R1:(1.679,11.23,1.212),R2:(6.149,18.583,1.337),R3:(10.528,14.708,1.38)}
CUT={R1:.188,R2:.181,R3:.213}


def slab(name,x0,x1,y0,y1,z0,z1,mat,b=0):
    box(name,((x1+x0)/2,(y1+y0)/2,(z0+z1)/2),(x1-x0,y1-y0,z1-z0),mat,bevel=b)


def desk_chair():
    # Green knitted cloth wraps a curved shell. The chair frame is an unbroken
    # chrome cantilever bent around the return rather than an abstract stool.
    for tint,id,seat in [('cSeat','Quiet','cBlackSeat'),('cSeatGrey','Glass','cSeatGrey')]:
        with prototype('L07 '+id+' armature'):
            plate('Foam cushion',(0,.006,.445),(.461,.427,.04),.064,seat,.017,7)
            plate('Lower bolster',(0,.005,.425),(.445,.4,.043),.062,'cBlackSeat',.012,6)
            for side in (-1,1):
                xx=side*.212
                path=[(xx,.17,.017),(xx,-.146,.017)]
                for j in range(1,7):
                    a=pi*j/12
                    path.append((xx,-.146-.058*sin(a),.072-.055*cos(a)))
                path.append((xx,-.204,.344))
                for j in range(1,7):
                    a=pi*j/12
                    path.append((xx,-.146-.058*cos(a),.344+.054*sin(a)))
                path.extend([(xx,.169,.398),(xx,.217,.437),(xx,.233,.546)])
                swoop('Bowed chrome',path,.0124,'cBright',12)
                for y in (-.103,.124):
                    box('Black foot',(xx,y,.009),(.031,.056,.018),'cWheel',bevel=.006)
                box('Side rib',(xx,.246,.625),(.023,.031,.357),'cHinge',(-.115,0,0),.007)
            beam('Rear sled',(-.211,.17,.017),(.211,.17,.017),.012,'cBright',12)
            grid=[]
            for j in range(14):
                t=j/13.
                row=[]
                for k in range(19):
                    u=k/9.-1
                    x=u*(.216+.018*max(0,(t-.665)*3))
                    y=.235+.044*t-.054*u*u-.032*sin(pi*t)
                    z=.43+.378*t+.02*u*u*t
                    row.append((x,y,z))
                grid.append(row)
            quad_patch('Upholstered face',grid,tint)
            inner=[[(x,y+.019,z) for x,y,z in row] for row in grid]
            quad_patch('Upholstered back',inner[::-1],tint)
            for j in (0,-1):quad_patch('Folded seam',[grid[j],inner[j]],tint)
            for j in (0,-1):
                quad_patch('Stitched edge',[[r[j]for r in grid],[r[j]for r in inner]],tint)
            for edge in (grid[-1],inner[0]):swoop('Soft binding',edge,.008,tint,7)
    with prototype('L07 Ergonomic'):
        cyl('Post',(0,0,.243),.025,.324,'cNickel',16)
        cyl('Spindle',(0,0,.162),.034,.177,'cBase',18)
        for j in range(5):
            t=tau*j/5
            x=.273*cos(t);y=.273*sin(t)
            beam('Alloy arm',(0,0,.114),(x,y,.069),.019,'cCharcoal')
            beam('Caster',(x-.021,y,.035),(x+.021,y,.035),.035,'cWheel',14)
        plate('Seat',(0,0,.444),(.49,.435,.068),.087,'cBlackSeat',.021)
        box('Back',(0,.222,.675),(.444,.068,.433),'cBlackSeat',(-.119,0,0),.025)
        for s in (-1,1):
            cyl('Support',(s*.235,.017,.516),.017,.203,'cHinge',10)
            plate('Arm',(s*.235,.003,.617),(.065,.249,.024),.029,'cBase',.009)


def office():
    with prototype('L07 VESA'):
        plate('Monitor foot',(0,0,.014),(.219,.189,.025),.022,'cCharcoal',.005)
        box('Support',(0,.039,.126),(.059,.042,.234),'cHinge',bevel=.007)
        box('Monitor',(0,.004,.311),(.523,.047,.337),'cInk',bevel=.009)
        box('Screen',(0,-.021,.315),(.49,.009,.286),'cPanel',bevel=.002)
        box('Window',(0,-.027,.32),(.438,.002,.224),'cBacklight')
        box('Library search',(0,-.0285,.389),(.44,.001,.046),'cMarine')
        for j in range(4):
            box('Bibliography',(0,-.029,.341-j*.026),(.334-j*.018,.0009,.012),'cSkyBlue' if j==0 else 'cLCD')
        box('Power',(0,-.024,.161),(.052,.003,.005),'cEdge')
        box('Wall mount',(0,.035,.264),(.111,.053,.126),'cEdge',bevel=.006)
        for i in range(4):box('Vent',(0,.031,.427+i*.006),(.358,.008,.003),'cCharcoal')
        for k in (0,1):
            pts=[(.023*k+.009*cos(j*.374),.059+.042*sin(j*pi/10),.225-.026*j)for j in range(11)]
            swoop('Cable',pts,.0028,'cCord',6)
        box('Keyboard tray',(-.031,-.311,.009),(.427,.152,.017),'cCharcoal',bevel=.005)
        for j in range(6):
            for i in range(19):
                if j==0 and 4<i<10:continue
                box('Keycap',(-.223+i*.0212,-.371+j*.0231,.021),(.018,.019,.008),'cBlack',bevel=.001)
        box('Space',(-.078,-.37,.022),(.121,.019,.009),'cHinge',bevel=.002)
        plate('Mouse pad',(.252,-.291,.003),(.124,.154,.005),.021,'cShadow')
        sphere('Mouse',(.249,-.291,.009),(.032,.053,.018),'cHinge')
    with prototype('L07 Tower'):
        box('Tower',(0,0,.167),(.103,.283,.334),'cCharcoal',bevel=.003)
        for j in range(23):
            box('Intake',(0,-.143,.021+.008*j),(.088,.004,.003),'cInk')
        box('Indicator',(.021,-.143,.305),(.015,.002,.006),'cLed')
    with prototype('L07 Cup'):
        turn('Cup',0,0,[(0,.037),(.102,.046),(.104,.042),(.009,.036)],'cCup',20,True)
        cyl('Tea',(0,0,.091),.042,.004,'cRailTop',16)
        swoop('Handle',[(.04+.038*sin(j*pi/16),0,.049+.036*cos(j*pi/16)) for j in range(17)],.006,'cCup')


def table_base(w,d):
    for s in (-1,1):
        plate('HPL surface',(0,s*d*.25,.738),(w,d*.5-.011,.029),.008,'cWhite',.004)
        for k in (-1,1):
            x=s*(w/2-.04);y=k*(d/2-.076)
            box('Square leg',(x,y,.342),(.048,.049,.69),'cPale',bevel=.003)
            box('Glide',(x,y,.017),(.054,.054,.032),'cBase',bevel=.003)
            box('Riser',(x,y,.702),(.051,.048,.059),'cPale')
        box('Crossbeam',(s*(w/2-.04),0,.657),(.051,d-.1,.056),'cPale',bevel=.003)
        box('Channel',(0,s*.142,.662),(w-.104,.05,.073),'cPale',bevel=.004)
    box('Cable tray',(0,0,.599),(w-.136,.282,.045),'cSeam',bevel=.006)


def study_tables():
    desk_chair()
    office()
    with prototype('L07 Green six'):
        table_base(3.072,1.476)
        for side in (-1,1):
            box('Felt screen',(side*.764,0,.953),(1.514,.034,.428),'cFelt',bevel=.006)
            for j in (-1,1):
                x=side*.764
                box('Power pod',(x,j*.07,.788),(.136,.089,.066),'cCharcoal',(j*.478,0,0),.008)
                box('Socket',(x,j*.091,.815),(.087,.032,.022),'cHinge')
                for dx in (-.026,.026):
                    box('Port',(x+dx,j*.103,.825),(.011,.009,.011),'cCap')
        for x in (-1.527,0,1.527):
            box('Frame post',(x,0,.922),(.025,.05,.508),'cTube',bevel=.003)
        box('Satin cap',(0,0,1.171),(3.066,.041,.016),'cTube',bevel=.004)
        for s in (-1,1):
            for j in (-1,0,1):
                instance('L07 Quiet armature',(1.003*j,s*(.85+.042*(j%2)),.001),(0 if s>0 else pi)+.035*j*s)
    groups=['Window desks','Shared terminals','Six near group study','Quiet posts','Glazed tables','Meeting table']
    for i,y in enumerate((7.012,9.975,12.938,15.901)):
        group(G+'04 Quiet reading / '+groups[0]+' '+str(i+1))
        instance('L07 Green six',(-2.422,y,0))
    group(G+'04 Quiet reading / '+groups[2])
    instance('L07 Green six',(3.814,12.861,0))
    group(G+'04 Quiet reading / '+groups[1])
    with prototype('L07 Screens and trays'):
        table_base(2.609,1.414)
        for s in (-1,1):
            for j in (-1,1):
                x=j*.661
                instance('L07 VESA',(x,s*.195,.754),0 if s<0 else pi)
                instance('L07 Ergonomic',(x+.063*j,s*.918,0),(pi if s<0 else 0)+.185*s*j)
    for i,y in enumerate((7.079,9.94)):
        instance('L07 Screens and trays',(3.851,y,0))
        if not i:
            for s in (-1,1):
                for j in (-1,1):
                    instance('L07 Tower',(3.851+j*.661+s*.413,y+s*.241,.754),0 if s<0 else pi)
        else:
            for s in (-1,1):
                for j in (-1,1):
                    box('Docking station',(3.851+j*.661+s*.422,y+s*.306,.771),(.131,.164,.032),'cInk',bevel=.004)
    # Three individual desks back onto the short return beyond the central cabinet.
    group(G+'04 Quiet reading / '+groups[3])
    for j in range(3):
        x=1.048
        y=13.504+j*.985
        box('Desk',(x,y,.737),(.697,.966,.03),'cIce',bevel=.004)
        for s in (-1,1):
            box('Panel',(x,y+s*.453,.363),(.661,.03,.717),'cPale',bevel=.003)
        box('Back screen',(x-.323,y,.994),(.035,.962,.479),'cFelt',bevel=.006)
        instance('L07 Quiet armature',(x+.444,y,0),-pi/2)
    group(G+'05 Light from the courtyard / '+groups[4])
    for j,x in enumerate((4.327,6.436)):
        y=17.08+.22*j
        cyl('Disc foot',(x,y,.031),.307,.049,'cNickel',32)
        cyl('Steel stem',(x,y,.364),.052,.657,'cTube',24)
        cyl('Glass support',(x,y,.692),.098,.042,'cNickel',24)
        cyl('Frosted glass table',(x,y,.722),.467,.019,'cIceTop',48)
        cyl('Pale green backing',(x,y,.711),.463,.002,'cIceBack',48)
        cyl('Disc boss',(x,y,.732),.049,.002,'cBright',24)
        for t in range(3):
            ang=t*tau/3+.253*j
            instance('L07 Glass armature',(x+.681*sin(ang),y+.681*cos(ang),0),-ang)
    group(G+'06 Specialist collections / '+groups[5])
    mt=(9.003,8.216)
    x,y=mt
    plate('Large table',(x,y,.741),(1.544,4.153,.034),.056,'cIce',.003)
    for s in (-1,1):
        box('Flap',(x,y+s*.951,.76),(.484,.292,.009),'cInk',bevel=.004)
        box('Letterbox',(x,y+s*.951,.766),(.446,.163,.006),'cHinge')
        box('Pedestal',(x,y+s*1.167,.351),(.593,.686,.694),'cPale',bevel=.019)
        for j in range(5):
            instance('L07 Quiet armature',(x+s*.938,y+(j-2)*.807,0),-s*pi/2+.063*sin(i*j))
    # Independent count. The UCL account refers to 57 quiet places, not the
    # separate group-study room, welcome stools or staff chair.
    assert 4*6+6+8+3+6+10==57


def stacks():
    # Paperbacks form short reusable runs. Their thickness, lean, call label
    # and page block all vary. The tall cases are a different steel system.
    rng=random.Random(58348)
    for j in range(12):
        with prototype('L07 spine batch %02d'%j):
            n=rng.randint(17,26)
            raw=[rng.uniform(.013,.057)for _ in range(n)]
            length=rng.uniform(.721,.819)
            offset=-.406+rng.uniform(0,.828-length)
            series=rng.randrange(len(SPINES)) if j in [2,5,8]else None
            for i,a in enumerate(raw):
                w=a/sum(raw)*length
                x=offset+w*.5
                h=rng.uniform(.239,.261) if series is not None else rng.uniform(.174,.268)
                th=rng.uniform(.128,.223)
                co='cBinding'+str(series if series is not None else rng.randrange(len(SPINES)))
                y=.121-th
                box('Pages',(x,y+th*.5,h*.5),(w-.003,th-.005,h-.004),'cPage' if j%2 else 'cNews')
                box('Binding',(x,y-.001,h*.5),(w-.001,.013,h),co,bevel=.0016)
                for s in (-1,1):box('Boards',(x+s*(w*.5-.001),y+th*.5,h*.5),(.0015,th,h),co)
                box('Dewey label',(x,y-.0086,.028),(w-.003,.001,.038),'cPaper')
                if i%4!=1:
                    box('Spine title',(x,y-.0086,h*.697),(.36*w,.001,min(.113,h*.41)),
                        'cPrint' if co[-1] in '4567' else 'cPaper')
                if i%3==2:box('Series mark',(x,y-.0089,h-.019),(w-.001,.001,.006),'cPale')
                if i%3==0:
                    box('Classmark',(x,y-.009,.032),(w*.56,.001,.004),'cInk')
                    box('Classmark',(x,y-.009,.025),(w*.48,.001,.003),'cInk')
                if i==n-1:
                    box('Endplate',(x,y+th*.5,h+.0002),(w-.001,th,.0013),co)
                offset+=w
    with prototype('L07 speckled end panel'):
        for s in (-1,1):
            for row in range(2):
                for i in range(4):
                    for j in range(22):
                        x=s*(.191+i*.019)
                        z=.146+.457*row+j*.0162
                        beam('Recessed perforation',(x,-.015,z),(x,-.018,z),.0037,'cSeam',6)
    for kind in ('low','tall','wall','kit'):
        h={'low':3,'tall':6,'wall':6,'kit':5}[kind]
        double=kind in ('low','tall')
        depth=.614 if double else .388
        if kind=='kit':depth=.51
        step=.332 if kind in ('tall','wall') else (.379 if kind=='kit'else .343)
        H0=step*h+.108
        with prototype('L07 Case '+kind):
            box('Base',(0,0,.061),(.862,depth-.032,.116),'cSeam',bevel=.003)
            for s in (-1,1):
                box('Enamel cheek',(s*.42,0,H0*.5),(.028,depth,H0),'cChalk',bevel=.003)
            box('Backboard',(0,0 if double else depth/2-.015,H0*.5),(.838,.025,H0),'cPale')
            for k in range(h+1):
                z=.092+k*step
                box('Steel shelf',(0,0,z),(.86,depth,.027),'cChalk' if double else 'cPale',bevel=.004)
                for sign in ((-1,1) if double else (-1,)):
                    box('Shelf lip',(0,sign*(depth-.019)*.5,z-.017),(.835,.019,.029),'cIce')
    for id in range(5):
        with prototype('L07 Assessment bag '+str(id)):
            col=('cBlackSeat','cInk','cHinge','cMauve','cBark')[id]
            w=(.132,.148,.116,.14,.162)[id]
            plate('Zip-up test kit',(0,0,.15),(w,.383,.291),.014,col,.006)
            for s in (-1,1):
                box('Seam',(s*(w*.5-.018),-.198,.158),(.006,.003,.228),'cCharcoal')
                beam('Zipper',(s*(w*.5-.036),-.195,.258),(s*(w*.5-.031),-.201,.224),.0035,'cTube',6)
            swoop('Loop handle',[(0,.077*cos(pi*j/8),.292+.051*sin(pi*j/8)) for j in range(9)],.009,col)
            box('Call no',(0,-.195,.065),(w*.73,.007,.078),'cPaper',bevel=.002)
            for q in range(3):box('Label',(0,-.2,.05+.013*q),(w*.531,.002,.005),'cPrint')

    def line(x,y,angle,count,kind,seed):
        r=random.Random(seed)
        tangent=(cos(angle),sin(angle));normal=(-sin(angle),cos(angle))
        levels=3 if kind=='low' else 6
        step=.343 if kind=='low'else .332
        for j in range(count):
            t=.862*(j-(count-1)/2)
            a=x+t*tangent[0];b=y+t*tangent[1]
            instance('L07 Case '+kind,(a,b,0),angle)
            for lane in ([-1,1] if kind in ('low','tall')else [-1]):
                for k in range(levels if kind!='kit'else 5):
                    if kind=='kit':
                        for f in range(5):
                            dx=.157*(f-2)
                            instance('L07 Assessment bag '+str(r.randrange(5)),(a+dx*tangent[0],b+dx*tangent[1],.105+k*.379),angle)
                    else:
                        offset=.146*lane if kind!='wall' else r.uniform(-.069,.035)
                        instance('L07 spine batch %02d'%r.randrange(12),(a+offset*normal[0],b+offset*normal[1],.106+step*k),
                                 angle+pi if lane==1 else angle)
    group(G+'04 Quiet reading / Shallow double-sided bookcase')
    line(1.016,9.747,pi/2,6,'low',82)
    y=9.747-3*.862
    box('End plate',(1.016,y-.018,.565),(.613,.032,1.122),'cIce',bevel=.004)
    instance('L07 speckled end panel',(1.016,y-.016,0))
    box('Sign frame',(1.016,y-.045,.94),(.215,.026,.29),'cTube',bevel=.002)
    box('Notice',(1.016,y-.064,.94),(.193,.009,.263),'cPaper')
    file_card('Quiet reading',1.016,y-.071,.987,.023,'cPrint')
    file_card('Please keep voices low',1.016,y-.071,.943,.014,'cPrint')
    box('Suggestion box',(1.016,y+.137,1.233),(.359,.261,.194),'cYellow',bevel=.009)
    box('Slot',(1.016,y+.138,1.334),(.223,.021,.009),'cInk')
    box('Name card',(1.016,y+.003,1.212),(.198,.009,.061),'cPaper',bevel=.002)
    beam('Lock',(1.016,y-.003,1.284),(1.016,y+.014,1.284),.019,'cNickel',14)
    file_card('Your feedback',1.016,y-.004,1.215,.022,'cInk')
    group(G+'04 Quiet reading / Reading for pleasure')
    line(-.702,REAR-.199,0,4,'wall',361)
    box('Rail',(-.702,REAR-.376,2.164),(3.506,.055,.101),'cHinge',bevel=.004)
    for j in range(2):
        x=-1.573+j*1.71
        box('Sign',(x,REAR-.406,2.16),(1.5,.01,.092),'cPaper')
        file_card(('Reading for Pleasure','Wellbeing')[j],x,REAR-.414,2.164,.06,'cPrint')
    group(G+'06 Specialist collections / Journals and language tests')
    line(EAST-.251,7.737,-pi/2,6,'kit',721)
    file_card('Assessment Tests',EAST-.516,7.792,1.965,.075,'cInk',-pi/2)
    line(9.214,5.154,pi,5,'wall',99)
    for j in range(5):
        group(G+'06 Specialist collections / Stack aisle %d'%(j+1))
        y=10.993+j*1.668
        if j==4:line(10.24,REAR-.204,0,5,'wall',404)
        else:
            line(10.224,y,pi,5,'tall',50+j)
            x=10.224-.862*2.5
            box('End panel',(x-.014,y,1.077),(.041,.596,2.044),'cChalk',bevel=.004)
            box('Paper channel',(x-.039,y,1.581),(.022,.221,.367),'cPale',bevel=.004)
            box('Classmarks',(x-.055,y,1.581),(.011,.199,.346),'cPaper')
            text=('150     159','400     420','534     616','617     820')[j]
            file_card(text,x-.064,y,1.61,.028,'cInk',-pi/2)
            file_card('LaSS',x-.064,y,1.523,.033,'cPine',-pi/2)


def pots():
    for k in range(4):
        r=random.Random(1877+k*139)
        with prototype('L07 Spider plant '+str(k)):
            turn('Terracotta',0,0,[(.004,.071),(.176,.103),(.177,.114),(.194,.114),(.193,.102),(.166,.096),(.017,.068)],
                 'cClay' if k!=2 else 'cPot',24,True)
            cyl('Compost',(0,0,.163),.093,.024,'cBark',16)
            cyl('Saucer',(0,0,.011),.116,.022,'cHinge',24)
            for j in range(27):
                a=j*2.4
                v=1.-(j%9)/9
                floret((.071*v*cos(a),.071*v*sin(a),.177),a,.498*v+.02+r.uniform(0,.106),
                       .026+r.uniform(.006,.024),.157+.211*(1.-v),.525*v*v,r.choice(('cJade','cMoss','cFern','cGrass','cPaleLeaf','cLaurel')))
            for j in range(3):
                a=j*2.09+.57*k
                d=r.uniform(.304,.545)
                tip=(cos(a)*d,sin(a)*d,-.037-j*.013)
                swoop('Runner',[(cos(a)*d*i/12,sin(a)*d*i/12,.206+.14*sin(i*pi/12)-(.243+j*.013)*i/12)for i in range(13)],.0018,'cFern',5)
                for m in range(7):
                    floret(tip,m*tau/7,.106,.012,.065,.112,'cGrass' if m%2 else 'cLemon',6)
    group(G+'04 Quiet reading / Library plants')
    for j,y in enumerate((7.868,9.568,11.877)):
        instance('L07 Spider plant '+str(j),(1.018,y,1.135),j*.78)
    for j,y in enumerate((6.516,9.91,13.333,15.99)):
        instance('L07 Spider plant '+str((j+1)%4),(WEST-.175,y,.926),j*.35,.82)
    instance('L07 Spider plant 0',(1.513,4.416,.765),2.937,.59)


def plan():
    group(G+'01 Building / Reading floor')
    slab('Concrete backing',WEST,EAST,INNER,REAR,-.16,-.03,'cGrey')
    # Tonal differences in square carpet tiles deliberately restricted.
    rng=random.Random(932)
    for i in range(29):
        for j in range(23):
            x=WEST+.605*i;y=INNER+.605*j
            slab('Contract carpet',x,min(EAST,x+.605),y,min(REAR,y+.605),-.039,-.00002,
                 rng.choice(('cRug','cRugGrey','cQuiet','cQuiet','cRug')))
    slab('East wall',EAST,EAST+.253,INNER,REAR,.0,3.12,'cWall')
    slab('Return at the stacks',CROSS,EAST,INNER-.185,INNER+.022,0,3.09,'cWall')
    slab('Outer return',WEST-.164,WEST,-.107,INNER,0,H+.156,'cGallery')
    slab('Foyer housing',CROSS,CROSS+.15,0,INNER,0,H+.165,'cWall')
    slab('Foyer carpet',WEST,CROSS,-.116,INNER,-.13,-.001,'cRugGrey')
    slab('Projection wall',CROSS-.08,CROSS+.086,INNER-.012,9.88,0,2.852,'cWall')
    slab('Short corner',CROSS-.063,CROSS+.04,9.88,10.106,0,2.852,'cGallery')
    box('Green wall panel',(CROSS-.119,7.407,1.211),(.049,4.058,2.424),'cLeaf')
    box('Display',(CROSS-.189,7.928,1.819),(.113,1.413,.834),'cInk',bevel=.016)
    box('Display',(CROSS-.249,7.928,1.819),(.015,1.322,.766),'cViolet')
    box('Blue field',(CROSS-.26,7.928,2.004),(.01,1.322,.396),'cSkyBlue')
    box('Steam',(CROSS-.267,7.922,1.867),(.006,.063,.349),'cGreen')
    box('Book',(CROSS-.269,7.922,1.678),(.006,.296,.069),'cBacklight')
    file_card('Find your subject guide',CROSS-.276,7.955,1.591,.043,'cBacklight',-pi/2)
    for y in (5.349,9.728):
        box('Return pilaster',(CROSS-.216,y,1.248),(.295,.456,2.496),'cGallery',bevel=.006)
    group(G+'01 Building / Flush reading-room glazing')
    for a,b,c,d in ((WEST,-2.35,0,2.572),(-1.688,-.709,0,2.572),
                    (-2.35,-1.688,0,.59),(-2.35,-1.688,2.193,2.572)):
        slab('Foyer wall',a,b,INNER-.059,INNER+.059,c,d,'cWall')
    slab('Foyer wall',.433,.59,INNER-.059,INNER+.059,0,2.572,'cWall')
    slab('Foyer wall',2.201,CROSS,INNER-.059,INNER+.059,0,2.572,'cWall')
    slab('Return below window',.58,2.225,INNER-.051,INNER+.08,0,.684,'cWall')
    slab('Entrance bulkhead',-.708,2.211,INNER-.062,INNER+.068,2.274,2.725,'cGallery')
    for x in (-.684,.412,.624,2.18):
        box('White frame',(x,INNER,1.14),(.057,.123,2.28),'cIce',bevel=.004)
    box('Fixed glass',(1.397,INNER,1.497),(1.525,.012,1.579),'cGlaze')
    box('Liner',(1.403,INNER-.004,.687),(1.623,.134,.044),'cChalk',bevel=.005)
    box('Head',( -.138,INNER,2.252),(1.101,.143,.069),'cChalk',bevel=.004)
    # Plaster near the second fixed pane, visible when looking back towards the foyer.
    for x in (-1.688,-2.351):
        box('Side lining',(x,INNER+.084,1.392),(.037,.042,1.601),'cIce')
    box('Fixed side light',(-2.018,INNER+.012,1.392),(.655,.012,1.606),'cGlaze')
    for z in (.602,2.18):box('Rebate',(-2.018,INNER+.023,z),(.696,.148,.041),'cIce')
    for i in (-1,1):
        box('Wall poster',(-2.376+i*.644,.132,1.591),(.669,.024,.967),'cWallGreen' if i>0 else 'cWallBlue')
        for j in range(7):
            box('Book spines',(-2.376+i*.644+(j-3)*.082,.149,1.526),(.043,.008,.504+.112*cos(j*.737)),'cChart' if j%3 else 'cGrass')
    # RC frame duplicated on the quiet side and the side room.
    slab('Quiet soffit',WEST-.06,CROSS+.12,INNER,REAR,2.897,3.097,'cSoffit')
    slab('Recessed ceiling',-.145,CROSS+.092,INNER,REAR,2.628,2.897,'cWall')
    # Set back the soffit above the window bays so the longitudinal opening is lit.
    slab('Foyer ceiling',WEST-.03,CROSS+.07,-.125,INNER+.119,2.534,2.92,'cWall')
    slab('Stacks ceiling',CROSS,EAST+.14,INNER,REAR,2.692,2.962,'cWall')
    for x in (CROSS+.261,10.516):
        box('Ventilated plenum',(x,11.851,2.615),(.455,13.774,.186),'cSoffit')
    for j in range(5):
        y=INNER+j*2.76+.149
        box('Deep return',(WEST+.147,y,1.384),(.285,.224,2.771),'cGallery')
    slab('End wall',WEST-.165,-3.676,REAR-.055,REAR+.06,0,H+.11,'cWall')
    slab('Back row',-2.637,3.147,REAR-.055,REAR+.06,0,H+.124,'cWall')
    slab('Head',-3.701,-2.61,REAR-.066,REAR+.099,2.156,H+.11,'cGallery')
    slab('End wall',7.85,EAST+.118,REAR-.064,REAR+.081,0,H+.039,'cGallery')
    box('Exit leaf',(1.856,REAR-.083,1.106),(.965,.059,2.213),'cDoor',bevel=.005)
    box('Glass strip',(1.872,REAR-.123,1.309),(.29,.032,1.124),'cSeam')
    box('Printed notice',(1.877,REAR-.143,1.433),(.221,.012,.292),'cPaper')
    for yy in (1.321,1.423):
        file_card('Chandler House',1.876,REAR-.153,yy,.021,'cInk')
    box('Escape',(1.879,REAR-.094,2.334),(.411,.05,.131),'cTraffic',bevel=.005)
    file_card('Exit  >',1.879,REAR-.127,2.33,.081,'cPaper')
    group(G+'01 Building / Courtyard arch')
    center=5.494
    spandrel('Arc above rediscovered window',center,REAR+.077,.093,2.358,1.873,2.853,.272,'cWall')
    arch('Stone frame',center,REAR+.017,.067,2.254,1.802,.094,.263,'cReveal')
    arch('Inner bead',center,REAR-.054,.079,2.224,1.773,.034,.064,'cIce')
    for i in range(3):
        a=-2.251+4.502*i/3
        b=a+4.502/3
        pts=[(center+a,.045),(center+b,.045)]
        for j in range(17):
            t=b-j*(b-a)/16.
            pts.append((center+t,.092+1.802*sqrt(max(0,1-(t/2.251)**2))))
        shape_xz('Arched courtyard window',pts,REAR+.009,.013,'cFlint')
        for dx in ((a,b) if not i else (b,)):
            z=.09+1.81*sqrt(max(0,1-(dx/2.257)**2))
            box('Mullion',(center+dx,REAR-.021,z/2),(.068,.085,z),'cIce')
    box('Lower rail',(center,REAR,.062),(4.71,.175,.123),'cChalk',bevel=.005)
    # Courtyard beyond the arc. Modelled roof and masonry use local design
    # assumptions. The recess and the curved opening are source features.
    for x in (2.407,8.53):
        box('Side reveal',(x,REAR+2.586,1.65),(.983,5.18,5.68),'cMortar')
    for j in range(8):
        box('Spandrel and sill',(5.462,REAR+4.861,j*.13+.389),(6.238,.184,.126),'cBrick' if j%3 else 'cRedBrick')
    for x in (2.978,4.649,6.319,7.992):
        box('Light well masonry',(x,REAR+4.937,1.554),(.568,.324,5.673),'cBrick')
        for j in range(42):
            box('Stock course',(x,REAR+4.747,-.319+j*.096),(.551,.062,.093),'cRedBrick' if j%2 else 'cBrick',bevel=.002)
    for x in (3.837,5.484,7.144):
        box('Sash glass',(x,REAR+5.038,2.248),(1.155,.084,1.747),'cFrost')
        for dx in (-.557,0,.557):
            box('Sash',(x+dx,REAR+4.982,2.245),(.049,.061,1.785),'cPale')
        for z in (1.558,2.307,3.059):box('Horizontal',(x,REAR+4.954,z),(1.167,.097,.051),'cPale')
    box('Coping',(5.478,REAR+4.839,1.453),(6.228,.452,.112),'cPortland',bevel=.008)
    box('Facing roof',(5.479,REAR+2.811,-.217),(6.55,4.983,.087),'cGrey',(.206,0,0))
    area('Courtyard daylight',(5.53,REAR+.679,1.162),93,3.9,1.075,(5.511,15.889,.982),(.714,.848,1))
    area('Light well',(5.483,REAR+2.777,4.021),424,3.54,2.471,None,(.677,.78,1))


def windows():
    group(G+'01 Building / Four original windows and heating grilles')
    # Physical stepped lining and pier gaps left open. The 2022 view shows
    # white-painted reveals, perforated metal dado panels and sill plants.
    slab('Outer under-sill',WEST-.431,WEST,INNER,REAR,0,.873,'cWall')
    slab('Head mortar',WEST-.457,WEST,INNER,REAR,2.568,H+.106,'cWall')
    for i in range(5):
        y=INNER+i*2.762
        box('Pier',(WEST-.233,y,1.699),(.461,1.23,1.759),'cWall')
        box('Reveal',(WEST-.211,y,1.706),(.463,1.226,1.783),'cGallery')
    for i in range(5):
        y=INNER+1.392+i*2.762
        for dy in (-.744,-.244,.244,.744):
            box('Sash bead',(WEST-.398,y+dy,1.707),(.061,.042,1.721),'cChalk')
        for z in (.902,1.468,1.991,2.545):
            box('Rail',(WEST-.387,y,z),(.078,1.624,.037 if z!=1.991 else .061),'cIce')
        box('Sash',(WEST-.403,y,1.732),(.014,1.531,1.675),'cGlaze')
        box('Sill',(WEST-.165,y,.896),(.561,1.641,.06),'cChalk',bevel=.005)
        box('Flush radiator',(WEST+.046,y,.463),(.063,2.741,.803),'cPale',bevel=.006)
        for j in range(29):
            box('Slots',(WEST+.081,y,.143+.024*j),(.006,2.672,.003),'cSeam')
        for s in (-1,1):box('Panel end',(WEST+.086,y+s*1.341,.454),(.009,.018,.79),'cTube')
        box('Broad rail',(WEST+.041,y,.877),(.161,2.743,.031),'cIce',bevel=.004)
        area('Cool light from the street',(WEST-.861,y,1.929),113,1.478,1.334,(-1.513,y,.962),(.673,.832,1))
    group(G+'01 Building / Off-site brick and foliage')
    # Approximate distant courtyard mass, off-axis trees separated from
    # physically modelled sashes. No street photograph or backplate.
    for j in range(7):
        y=3.687+j*2.712
        box('Opposite wall',(-15.991,y,1.884),(.318,.961,9.871),'cPaleBrick')
        for z in (-3.941,-.57,2.745,6.127):
            box('Brick spandrel',(-16.116,y+1.343,z),(.553,1.807,1.48),'cRedBrick')
            box('Stone table',(-15.784,y+1.343,z+.717),(.22,1.814,.093),'cPortland')
            box('Glass',(-16.063,y+1.343,z+1.685),(.094,1.796,1.891),'cPanel')
            for dy in (-.816,0,.816):
                box('Frame',(-15.937,y+1.343+dy,z+1.665),(.073,.072,1.814),'cPale')
            box('Crossbar',(-15.912,y+1.343,z+1.711),(.088,1.719,.062),'cPale')
    rng=random.Random(1384)
    with prototype('L07 Late foliage'):
        for i in range(45):
            a=rng.uniform(-1.22,1.22);b=rng.uniform(-1.17,1.17);z=rng.uniform(-.933,.884)
            for j in range(5):
                t=j*tau/5
                x=a+.134*cos(t);y=b+.149*sin(t)
                facet('Plane leaf',[(x-.093,y-.04,z-.034),(x-.074,y+.027,z+.023),
                                    (x+.091,y+.081,z+.042),(x+.112,y+.034,z-.074)],
                      rng.choice(['cGrass','cMoss','cLemon','cPaleLeaf','cJade','cFern','cLaurel']))
    for j in (5.13,11.92,17.984):
        beam('Tree trunk',(-10.041,j,-7.465),(-9.228,j,1.381),.242,'cPatina',14,.11)
        for i in range(14):
            s=i*tau/14
            x=-9.447+2.168*cos(s);y=j+2.039*sin(s);z=1.383+rng.uniform(-2.473,2.449)
            beam('Branches',(-9.587,j,-.757),(x,y,z),.056,'cPatina',8,.013)
            instance('L07 Late foliage',(x,y,z),s)


def door_leaf():
    with prototype('L07 Vision leaf'):
        w=1.034
        for a,b in ((.005,.267),(.693,w-.007)):
            slab('Upright',a,b,-.026,.026,.014,2.201,'cDoor',.003)
        slab('Rail',.26,.695,-.026,.026,.014,.413,'cDoor',.002)
        slab('Rail',.26,.695,-.026,.026,1.861,2.201,'cDoor',.002)
        for y in (-.03,.03):
            for x in (.264,.694):box('Beading',(x,y,1.136),(.018,.015,1.452),'cIce')
            for z in (.416,1.85):box('Beading',(.474,y,z),(.428,.014,.018),'cIce')
            beam('Grip',(.947,y*3,1.004),(.947,y*3,1.502),.013,'cBright',16)
            for z in (1.022,1.479):
                beam('Foot',(.947,y,z),(.947,y*3,z),.014,'cNickel',12)
            box('Push plate',(.881,y,1.247),(.087,.006,.337),'cTube')
            box('Plinth',(.523,y,.076),(.997,.009,.09),'cEdge')
            box('Green border',(.791,y,1.537),(.13,.009,.162),'cLime')
            box('Safety notice',(.791,y*1.32,1.537),(.108,.002,.135),'cPaper')
            for i in range(3):
                box('Instructions',(.786,y*1.44,1.521+i*.024),(.084,.002,.006),'cInk')
        slab('Glass',.264,.693,-.007,.007,.413,1.861,'cFlint')
        for z in (.202,1.221,2.001):cyl('Knuckle',(.009,.016,z),.012,.091,'cNickel',12)
        box('Surface closer',(.197,0,2.124),(.252,.124,.061),'cNickel',bevel=.006)


def entry():
    group(G+'02 Second floor / Sign wall')
    door_leaf()
    slab('Landing floor',-5.51,1.23,-7.161,-4.442,-.067,.0,'cHall')
    slab('Landing floor',-1.162,1.23,-4.442,-.015,-.067,.0,'cHall')
    slab('Approach ceiling',-5.46,1.26,-7.174,.014,2.533,2.827,'cSoffit')
    box('Wall by library',(-1.121,-2.268,1.25),(.176,4.424,2.561),'cLeaf')
    box('Service wall',(1.16,-3.54,1.246),(.153,7.105,2.59),'cWall')
    box('Lower green beading',(-1.014,-2.267,.06),(.032,4.418,.115),'cGreen')
    box('Rail',(1.045,-3.012,.792),(.082,5.723,.058),'cPale')
    for i in range(3):
        box('Covering board',(1.079,-.941-i*1.98,.496),(.038,1.945,.646),'cChalk')
    box('Landing wall',(-2.129,-7.115,1.264),(6.54,.126,2.563),'cGallery')
    box('Door return',(-3.32,-4.442,1.277),(4.312,.129,2.571),'cGallery')
    box('Return',(-5.419,-5.696,1.255),(.177,2.487,2.567),'cGallery')
    for x in (-1.874,-2.491,-3.118):
        box('Panel',(x,-7.039,1.653),(.566,.044,.767),'cWallBlue',bevel=.006)
        for k in range(18):
            box('Periodic waveform',(x+.024*(k-8.5),-7.009,1.673),(.012,.019,.339*(.33+.67*abs(cos(k*.673)))),'cPine')
    # The library tour establishes the two right-angle turns. A short
    # fragment of the approach is retained instead of adding a false stair.
    for i in range(3):
        y=-4.538-i*1.036
        box('Notice tray',(-5.317,y,1.427),(.089,.866,.574),'cSeam',bevel=.007)
        box('Diagrams',(-5.267,y,1.429),(.01,.815,.54),'cPaper')
    for y,z,t,size in [(-2.101,1.807,'UCL Language & Speech',.213),(-2.216,1.5,'Science Library',.241),
                       (-2.042,1.122,'NICeST: National Information Centre',.112),
                       (-2.292,.947,'For Speech - Language Therapy',.111)]:
        file_card(t,-1.026,y,z,size,'cWhite',pi/2)
    slab('White wall',WEST,-.681,-.075,.076,0,2.559,'cWall')
    slab('White wall',.471,CROSS,-.075,.076,0,2.559,'cWall')
    slab('Head',-.738,.515,-.074,.079,2.235,2.559,'cWall')
    for x in (-.627,.434):
        box('Casing',(x,0,1.135),(.097,.192,2.273),'cChalk',bevel=.005)
    box('Dark lintel',(-.099,-.116,2.329),(1.142,.062,.166),'cFascia')
    file_card('Library',-.332,-.151,2.336,.086,'cPaper')
    for y in (0,INNER):
        instance('L07 Vision leaf',(-.593 if not y else -.648,y,0),pi*.515)
        box('Top jamb',(-.113,y,2.228),(1.139,.189,.049),'cChalk')
        for yy in (-.129,.129):
            box('Exit switch',(.702,y+yy,1.288),(.114,.037,.113),'cEdge',bevel=.009)
            beam('Chrome push',(.702,y+yy,1.288),(.702,y+yy*1.199,1.288),.038,'cNickel',18)
    file_card('Library',-.078,INNER-.101,2.351,.082,'cHinge')
    # Help counter and return shelf at the side of the glazed entrance.
    group(G+'03 Foyer / Enquiry counter')
    x=2.955;y=2.182
    box('Desk top',(x,y,.733),(2.33,1.077,.058),'cWhite',bevel=.009)
    box('Apron',(x,y-.204,.482),(2.199,.041,.372),'cGreen')
    for s in (-1,1):
        box('End panel',(x+s*1.105,y,.366),(.035,1.042,.721),'cIce',bevel=.003)
        box('Toe',(x+s*1.105,y,.036),(.078,1.056,.066),'cTube',bevel=.005)
    instance('L07 VESA',(2.477,2.149,.763),-.228)
    instance('L07 Ergonomic',(2.697,1.349,0),pi-.341)
    plate('Call station',(3.008,2.083,.794),(.232,.23,.064),.025,'cInk',.004)
    for j in range(3):
        for i in range(4):
            box('Key',(2.977+.042*j,2.042+.036*i,.829),(.032,.027,.006),'cHinge',bevel=.002)
    plate('Receiver',(2.932,2.083,.854),(.045,.232,.041),.017,'cCharcoal',.006)
    pts=[(2.883-.162*sin(j*pi/45)+.009*sin(j*1.733),1.998+j*.0033,.783+.031*cos(j*.144)+.006*cos(j*1.733))for j in range(46)]
    swoop('Coiled cord',pts,.004,'cCord',5)
    for j in range(4):
        pts=[(2.418+j*.031,2.401,.691),(2.34+.028*j,2.397,.285+.039*j),
             (2.578+.05*j,2.311,.199+j*.024),(2.86+.047*j,2.405,.31+.031*j),(3.002,2.399,.571)]
        swoop('Cable loop',pts,.006,'cCord',6)
    # Clear counter partition and return stand.
    box('Wing',(3.522,2.346,1.058),(.89,.015,.597),'cGlaze')
    for dx in (-.351,.351):
        box('Clip',(3.522+dx,2.347,.808),(.039,.074,.09),'cTube')
    box('Counter card',(3.51,2.329,1.175),(.331,.013,.179),'cPine')
    file_card('Library Help',3.516,2.319,1.183,.046,'cPaper')
    x,y=1.382,4.502
    box('Return shelf',(x,y,.748),(1.596,.739,.041),'cIce',bevel=.006)
    for s in (-1,1):box('Console gable',(x+s*.761,y,.366),(.038,.719,.717),'cWhite')
    for j in range(3):
        xx=.871+.502*j
        plate('Ottoman',(xx,y,.323),(.413,.473,.412),.061,'cLimeSeat',.038)
        plate('Seat seam',(xx,y,.468),(.415,.478,.022),.062,'cLimeSeat')
        plate('Under tray',(xx,y,.092),(.384,.441,.051),.041,'cHinge')
        for dx in (-.163,.163):
            for dy in (-.173,.173):
                beam('Caster',(xx+dx-.011,y+dy,.043),(xx+dx+.011,y+dy,.043),.039,'cWheel',12)
    plate('Puzzle board',(.943,4.515,.78),(.479,.573,.013),.003,'cPaper')
    for i in range(13):
        for j in range(17):
            if (i-7)**2+(j-8)**2<29 and (i+j*2)%4==1:continue
            col=['cWallPink','cLemon','cPaleLeaf','cSky','cGrass','cBark','cPaper','cWallGreen','cBlue'][int(hypot(.73*i-4.1,j-7.5))%9]
            xx=.741+.0342*i;yy=4.282+.031*j
            box('Jigsaw piece',(xx,yy,.787),(.033,.03,.003),col,bevel=.0006)
            if i<12:cyl('Tab',(xx+.018,yy,.788),.0046,.003,col,9)
    for i in range(3):
        box('Event card',(1.317+.208*i,4.719,.886),(.165,.012,.228),['cWallGreen','cWallCoral','cWallBlue'][i],(-.175,0,0))
    # A specialist test collection uses deeper shelving. No actual tests or
    # student records are copied in this interpretation.
    group(G+'03 Foyer / Laptop loans and printing')
    x=CROSS-.319;y=3.407
    box('Lockers',(x,y,1.018),(.641,1.299,2.036),'cIce',bevel=.016)
    for s in (-1,1):
        for j in range(12):
            z=.158+j*.151
            yy=y+s*.391
            box('Charging bay',(x-.342,yy,z),(.041,.461,.145),'cWhite',bevel=.005)
            box('Number plate',(x-.368,yy+.12,z),(.014,.129,.059),'cHinge',bevel=.004)
            file_card('%02d'%(1+j+(12 if s>0 else 0)),x-.377,yy+.119,z,.031,'cIce',-pi/2)
            box('Strip',(x-.369,yy-.086,z+.031),(.013,.093,.017),'cLed' if (j+3*s)%7 else 'cRed')
    box('Console',(x-.342,y,1.19),(.054,.29,1.016),'cPale')
    box('Checkout',(x-.375,y,1.467),(.027,.252,.232),'cLCD')
    box('Access',(x-.368,y,.899),(.027,.14,.103),'cBlack')
    file_card('Laptop loans',x-.376,y,1.743,.052,'cInk',-pi/2)
    with prototype('L07 Copier'):
        plate('Printer',(0,0,.402),(.644,.648,.793),.039,'cPale',.01)
        for i in range(4):
            box('Paper drawer',(0,-.33,.149+i*.128),(.585,.034,.117),'cIce',bevel=.004)
            box('Grip',(0,-.352,.177+i*.128),(.213,.027,.031),'cHinge',bevel=.005)
        box('Output slot',(0,-.226,.742),(.57,.291,.117),'cInk')
        plate('Scanner bed',(0,.0,.857),(.676,.683,.124),.054,'cIce',.014)
        plate('Document feeder',(0,.048,.955),(.532,.411,.115),.014,'cHinge',.009)
        box('Touchscreen',(.162,-.379,.938),(.247,.063,.176),'cCharcoal',(-.398,0,0),.011)
        box('Screen',(.162,-.41,.944),(.221,.012,.146),'cLCD',(-.398,0,0))
        for i in (-1,1):
            box('Foot',(i*.287,0,.029),(.053,.586,.052),'cWheel',bevel=.009)
    for y in (2.213,4.511):instance('L07 Copier',(5.554,y,.005),-pi/2)
    box('Catalogue display',(5.84,1.001,1.385),(.201,.663,.848),'cInk',bevel=.01)
    box('Returns',(5.726,1.001,1.389),(.029,.592,.584),'cBacklight')
    box('Header',(5.709,1.001,1.544),(.009,.593,.083),'cTraffic')
    file_card('Self service',5.7,1.003,1.546,.065,'cWhite',-pi/2)
    box('Shelf',(5.723,1.023,.87),(.64,.911,.047),'cIce',bevel=.004)
    box('AC unit',(5.848,2.144,2.141),(.218,.821,.324),'cPale',bevel=.046)
    for j in range(7):box('Grille',(5.731,2.144,2.007+j*.014),(.018,.769,.008),'cSeam')


def seminar():
    group(G+'07 Group study / Enclosed side room')
    instance('L07 Vision leaf',(-3.65,REAR+.02,0),pi*.508)
    for x in (-3.665,-2.616):box('Casing',(x,REAR,1.099),(.069,.192,2.197),'cPale')
    file_card('Group Study',-3.134,REAR-.089,2.292,.089,'cHinge')
    slab('Underfloor',WEST,1.61,REAR,NORTH,-.17,-.002,'cRugGrey')
    slab('Ceiling',WEST,1.631,REAR,NORTH,2.658,3,'cSoffit')
    slab('Window base',WEST,1.742,NORTH,NORTH+.169,0,.873,'cWall')
    slab('Inner wall',WEST-.169,WEST,REAR,NORTH,0,2.768,'cGallery')
    slab('TV wall',1.615,1.743,REAR,NORTH,0,2.769,'cGallery')
    slab('Head',WEST,1.7,NORTH,NORTH+.183,2.31,2.757,'cWall')
    for x in (-3.866,-1.486,1.062):
        box('Masonry pier',(x,NORTH+.081,1.58),(.799,.179,1.522),'cWall')
    for x in (-2.691,-.186):
        box('Glazing',(x,NORTH+.064,1.56),(1.746,.018,1.483),'cFrost')
        for dx in (-.823,0,.823):
            box('Sash',(x+dx,NORTH,1.571),(.048,.09,1.513),'cPale')
        box('Visible sill',(x,NORTH-.029,.891),(1.704,.283,.055),'cChalk')
    x=-1.203;y=20.814
    plate('Seminar top',(x,y,.733),(2.68,1.229,.046),.091,'cChalk',.005)
    for s in (-1,1):
        box('Leg',(x+s*1.058,y,.361),(.093,.922,.718),'cPale')
        for i in range(3):
            instance('L07 Ergonomic',(x+(i-1)*.866,y+s*.925,0),0 if s>0 else pi)
    box('Seminar screen',(1.556,y,1.377),(.093,1.69,.967),'cInk',bevel=.017)
    box('Idle',(1.494,y,1.377),(.027,1.583,.931),'cPanel',bevel=.009)
    for i in range(49):
        box('Speech wave',(1.477,y-.681+i*.0282,1.433),(.005,.006,.138+sin(i*.275)**2*.148+.141*abs(sin(i*1.87))),'cChart')
    file_card('Phonetics     /     study',1.467,y,1.162,.087,'cBacklight',-pi/2)
    area('Group room',(-1.164,20.682,2.548),39.2,1.964,1.764,None,(.94,.958,1))
    area('Window spill',(-1.543,NORTH-.057,1.739),36.66,4.123,1.403,(-1.543,20.16,1.052),(.72,.844,1))


def fittings():
    group(G+'01 Building / Folded aluminium and linear uplights')
    # Diffuse indirect light above the fins. Additional punctual downlights
    # in the plasterboard soffits light the display wall and the lobby.
    with prototype('L07 blade fitting'):
        box('Rail',(0,0,0),(3.875,.237,.085),'cPale',bevel=.006)
        box('Cool strip',(0,0,-.042),(3.798,.185,.029),'cDay')
        box('Top strip',(0,0,.044),(3.798,.151,.029),'cLamp')
        for j in range(61):box('Blade',(-1.855+j*.0618,0,-.065),(.008,.183,.054),'cTube',(.0,.192,0))
        for x in (-1.746,1.746):
            cyl('Drop',(x,0,.119),.0028,.213,'cNickel',8)
    for j in range(7):
        y=6.082+j*1.967
        instance('L07 blade fitting',(-2.112,y,2.666))
        area('Reading desk',(-2.112,y,2.484),18.446,3.653,.41,None,(.941,.964,1))
        area('Ceiling bounce',(-2.112,y,2.737),5.744,3.602,.252,(-2.112,y,2.936),(1,.977,.936))
    for j in range(7):
        y=6.08+j*1.924
        for x in (.953,3.693,5.489):
            cyl('Recessed trim',(x,y,2.607),.112,.03,'cPipe',24)
            cyl('Downlight',(x,y,2.589),.094,.012,'cLamp',24)
        area('Studying',(2.932,y,2.559),24.734,3.678,.686,None,(1,.945,.913))
    for i in range(7):
        y=6.356+1.8*i
        for x in (7.573,10.224):
            instance('L07 blade fitting',(x,y,2.483),0,(.578,.652,.68))
        area('Stack aisle',(9.732,y,2.403),27.351,4.579,.745,None,(.984,.999,1))
    for x in (-2.698,-.132,2.904,5.243):
        for y in (1.503,3.992):
            cyl('Collar',(x,y,2.476),.12,.143,'cChalk')
            cyl('Diffuser',(x,y,2.397),.097,.019,'cLamp')
        area('Enquiries',(x,2.736,2.353),22.61,1.066,2.868,None,(1,.924,.828))
    for x,y in ((-.031,-.686),(.042,-3.282),(.043,-5.909),(-2.697,-5.771)):
        cyl('Collar',(x,y,2.472),.135,.092,'cChalk')
        cyl('Recessed light',(x,y,2.417),.109,.026,'cPuck')
        area('Arrival',(x,y,2.349),13.243,.675,.813,None,(1,.956,.909))
    for j in (7.483,14.777):
        for k in range(12):
            box('Air slot',(1.824+.031*k,j,2.607),(.022,.57,.026),'cSeam')
    for j in (8.263,11.715,17.239):
        x=WEST+.018
        beam('Clock surround',(x,j,2.106),(x+.026,j,2.106),.116,'cPale',32)
        beam('Face',(x+.027,j,2.106),(x+.036,j,2.106),.103,'cPaper',32)
        for a in range(12):
            t=a*tau/12
            beam('Tick',(x+.037,j+.089*sin(t),2.106+.089*cos(t)),(x+.037,j+.096*sin(t),2.106+.096*cos(t)),.002,'cInk',5)
        for t,l in ((.844,.074),(4.516,.058)):
            beam('Hand',(x+.041,j,2.106),(x+.041,j+l*sin(t),2.106+l*cos(t)),.004,'cInk')


def personal():
    group(G+'04 Quiet reading / Borrowing and study')
    with prototype('L07 Portable'):
        plate('Computer',(0,0,.009),(.349,.237,.015),.011,'cTube',.003)
        for i in range(12):
            for j in range(5):
                box('Key',(-.132+i*.023,.081-j*.021,.019),(.019,.017,.005),'cInk')
        plate('Pad',(0,-.064,.018),(.108,.072,.003),.009,'cEdge')
        box('Lid',(0,.146,.117),(.344,.011,.209),'cCharcoal',(-.353,0,0),.004)
        box('LCD',(0,.138,.119),(.324,.006,.187),'cBacklight',(-.353,0,0))
        for q in range(7):
            box('Text on screen',(-.037,.137-.006*q,.147-.016*q),(.217-.011*q,.002,.006),'cChart',(-.353,0,0))
    for i,(x,y,a) in enumerate([(-2.458,7.37,pi+.18),(-1.412,9.593,.25),(-3.362,12.598,-.28),
                                   (-2.219,15.542,.088),(2.758,13.251,pi-.02),(9.498,7.553,pi*.5)]):
        instance('L07 Portable',(x,y,.754),a)
        for j in range(2):
            box('Course reader',(x+.349,y+j*.027,.768+j*.028),(.194,.232,.026),'cBinding'+str(i*2+j),j*.14,.004)
            box('Printed panel',(x+.338,y+j*.027,.782+j*.028),(.143,.124,.002),'cPage',j*.14)
    for j,(x,y) in enumerate([(-2.069,6.66),(-3.727,9.667),(3.139,12.414),(8.566,9.351)]):
        instance('L07 Cup',(x,y,.755),j*.964)
    # A paper specimen, syllable lengths and a small group of handwritten notes.
    x=-1.222;y=7.339
    box('Paper handout',(x,y,.7544),(.241,.322,.001),'cPaper')
    for j in range(34):
        box('Pitch',(x-.091+.0054*j,y-.077,.7557),(.002,.004+.097*sin(j*.342)**2,.001),'cMarine')
    label('Course','VOWEL LENGTH',(x,y+.081,.756),.017,'cPrint',rot=0,extrude=.0001,bevel=.0001)
    beam('Pencil',(x-.122,y+.156,.759),(x+.084,y+.129,.759),.0043,'cYellow',6)
    beam('Pencil lead',(x+.084,y+.129,.759),(x+.094,y+.128,.759),.0042,'cBark',6,.0005)


def views():
    camera(701,'Green wall and Library entrance',(.852,-4.188,1.568),(-.488,-1.201,1.368),23)
    camera(702,'Checkouts and wheeled stools',(.154,.717,1.532),(1.818,4.479,1.193),21)
    camera(703,'From the reading aisle',(.357,5.711,1.514),(1.068,13.642,1.231),25)
    camera(704,'Between the window tables',(-1.977,13.983,1.431),(-1.908,5.882,1.139),33.0)
    camera(705,'Six places near the group room',(-.371,10.719,1.497),(-.593,16.912,1.189),25)
    camera(706,'Recovered courtyard window',(4.65,14.453,1.573),(5.593,18.232,1.009),24)
    camera(707,'Assessment kits facing the table',(7.262,5.793,1.586),(9.868,8.527,1.244),23)
    camera(708,'Language and phonetics shelving',(7.433,13.502,1.468),(11.383,13.52,1.253),28)
    camera(709,'Spider plant, handout and desk screen',(-1.812,8.396,1.096),(-1.233,7.263,.849),49)
    camera(710,'Seminar room by the stacks',(-3.001,19.393,1.574),(-.488,21.247,1.243),23)
    route(R1,[(-3.343,-5.658,1.588),(-.026,-5.707,1.58),(-.038,-4.431,1.589),(-.068,-.36,1.598),
              (-.049,.836,1.589),(.096,2.402,1.6),(-.083,4.121,1.587),(-.092,5.919,1.583),
              (-.082,7.711,1.581)])
    route(R2,[(-.082,7.711,1.581),(-.064,10.462,1.587),(-.082,13.869,1.58),(-.113,15.814,1.583),
              (.023,16.905,1.58),(.512,17.204,1.589),(1.742,17.209,1.594),(2.691,16.691,1.585),
              (3.246,15.578,1.587),(4.28,15.209,1.585),(5.277,15.436,1.589),(5.48,16.485,1.598)])
    route(R3,[(1.297,5.696,1.585),(2.068,5.818,1.583),(2.057,8.198,1.596),(2.04,11.285,1.591),
              (3.724,11.437,1.58),(5.32,11.469,1.58),(6.778,11.435,1.579),
              (7.191,12.047,1.587),(7.16,13.434,1.579),(8.476,13.501,1.597),(10.688,13.483,1.581)])


def build():
    entry()
    plan()
    windows()
    seminar()
    study_tables()
    stacks()
    pots()
    fittings()
    personal()
    views()

