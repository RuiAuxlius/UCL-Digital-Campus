"""An open-day setting in the north wing. All pieces on view are original procedural studies.
No exhibition, room handover or real-world route is asserted. See ../research/north.md.
"""
import geo as g
from north_parts import Frame,frame,screen,doorway,tile,lamp,edge
from math import pi,tau,cos,sin,atan2,sqrt
from random import Random

# The bearing of an engaged chord is pi/5, its apothem uses half that angle.
S=Frame(-50.84+.72+4.73*cos(pi/10),-20.77,pi/2)
F=Frame();G=.63;L=2.358
GROUP='45 Slade / '

def exterior():
    f=S
    g.group(GROUP+'01 Main Quad threshold')
    # Three fan steps and Portland stone cheeks using the existing bow's chord axis.
    for j in range(3):
        y=-2.779+j*.341
        q=[(i*.141,y+.161*(i/10)**2)for i in range(-10,11)]+[(1.41,.214),(-1.41,.214)]
        f.poly('Radiating step',q,-.181,(j+1)*G/3,'nStone',.006)
    for s in (-1,1):
        f.b('Cheek',s*1.472,-1.024,.322,.196,2.166,.659,'nCast',.007)
        f.b('Base',s*1.499,-2.019,.543,.391,.431,1.084,'nStone',.009)
        f.b('Cap',s*1.501,-2.019,1.104,.478,.537,.097,'nCast',.007)
        x=s*1.376
        for y in (-1.793,-.999,-.183):
            f.col('Terminal',x,y,G+.409,.049,.847,'nIron',9)
            f.ball('Knob',x,y,G+.898,.067,'nIron',9,6)
        for z in (.859,1.431):
            f.rod('Rail',(x,-1.981,z),(x,-.086,z),.038,'nIron')
        for y in (-1.386,-.584):
            f.rod('Brace',(x,y-.314,.879),(x,y+.317,1.429),.023,'nIron')
            f.rod('Brace',(x,y-.317,1.429),(x,y+.314,.879),.023,'nIron')
            f.rod('Boss',(x-.092,y,1.154),(x+.087,y,1.154),.064,'brass',10)
        # Potted topiary modelled at the door, kept clear of the walking line.
        p=f.at(1.039*s,-.437)
        p.col('Pot',0,0,G+.207,.184,.404,'terracotta',18,.259)
        p.tor('Rim',0,0,G+.381,.253,.028,'terracotta')
        p.col('Compost',0,0,G+.417,.241,.023,'nRock')
        r=Random(192+s)
        for j in range(14):
            a=tau*j/14;u=.146*cos(a);v=.146*sin(a);z=G+1.179+r.random()*.547
            p.rod('Stem',(.029*u,.029*v,G+.403),(u,v,z),.011,'bark',5,.006)
            for k in range(5):
                t=a+1.226*k;h=z-.106*k
                p.rod('Leaf',(u,v,h),(u+.146*cos(t),v+.106*sin(t),h+.081),.033,r.choice(['leaf1','leaf2','leaf3']),6,.009)
    doorway(f.at(0,.041),G,1.497,2.411,'nEbon',False,True,'nEbon')
    f.slab('Passage',-.847,.849,.038,2.869,G-.091,G,'nLino')
    for s in (-1,1):
        f.b('Lining',s*.788,.609,1.93,.078,1.171,2.609,'wallIvory')
        f.b('Door lining',s*1.296,1.237,3.386,1.045,.171,5.887,'wallIvory')
    f.b('Reveal',0,.613,3.177,1.643,1.169,.102,'plasterWhite')
    f.b('Door head',0,1.216,4.698,1.675,.207,3.116,'plasterWhite')
    f.b('Mat',0,1.827,G+.007,1.729,.921,.018,'carpetGrey')

def stair():
    f=S
    g.group(GROUP+'02 Entrance stair and clock')
    f.slab('Stair foot',-1.851,1.852,1.18,3.241,G-.063,G,'nLino')
    f.slab('Ceiling',-1.886,1.918,1.123,5.789,5.981,6.262,'plasterWhite')
    for s in (-1,1):
        f.b('Painted lining',s*1.801,3.493,3.408,.145,4.617,5.769,'plasterWhite')
        f.b('Console back',s*1.591,2.304,1.732,.291,2.047,2.184,'wallIvory')
    a,b=3.008,6.611
    for i in range(11):
        dy=(b-a)/11;v=a+(i+.5)*dy;z=G+(L-G)*(i+1)/11
        f.b('Limestone stair',0,v,(z+.561)/2,2.66,dy+.014,z-.561,'nAshlar',.003)
        f.b('Nosing',0,v-dy*.449,z-.029,2.696,.075,.054,'nCast',.005)
        for s in (-1,1):
            for k in (-1,1):f.col('Baluster',1.244*s,v+k*.081,z+.443,.018,.91,'nIron',7)
    for s in (-1,1):
        f.rod('Handrail',(s*1.244,a,G+1.013),(s*1.244,b,L+.956),.046,'nRail')
        f.rod('Rail cap',(s*1.244,a-.133,G+1.013),(s*1.244,a+.039,G+1.013),.059,'nRail')
        for y,t in ((a,G),(b,L)):
            f.b('Post',1.244*s,y,t+.543,.146,.142,1.119,'nEbon',.008)
            f.b('Post base',1.244*s,y,t+.172,.198,.186,.342,'nRail',.009)
            f.ball('Newel',1.244*s,y,t+1.162,.102,'nRail',12,8)
            f.b('Collar',1.244*s,y,t+.854,.161,.158,.067,'brass',.005)
        p=f.at(s*1.573,3.301,-s*pi/2)
        p.b('Board',0,0,2.484,1.655,.066,1.776,'nIron')
        for j in range(2):
            for i in range(3):
                p.b('Studio notice',(i-1)*.471,-.045,2.129+j*.699,.439,.021,.608,'nChalk')
                p.b('Studio notice',(i-1)*.471,-.067,2.241+j*.699,.332,.014,.213,['nGarnet','nAqua','nIndigo'][i])
                p.txt(['SLADE','STUDIO','SHOW'][(i+j)%3],(i-1)*.471,-.079,2.234+j*.699,.061,'nChalk')
                for k in range(4):p.b('Text',(i-1)*.471,-.067,2.041+j*.699-.031*k,.293-k*.03,.013,.009,'nIndigo')
    lamp(f,0,2.508,5.96,.727,.961)
    f.light('Rotunda',0,2.797,5.074,78,1.685,2.441)
    f.light('Door spill',0,1.397,2.883,42,1.039,1.463,(0,4.931,1.873),(.795,.883,1))
    # Station clock at the landing.
    p=f.at(0,9.471)
    p.b('Clock wall',0,0,4.266,4.123,.272,3.936,'wallIvory')
    p.rod('Case',(0,-.133,4.886),(0,-.241,4.886),.594,'nIron',40)
    p.rod('Dial',(0,-.237,4.886),(0,-.251,4.886),.524,'nBone',40)
    for j in range(60):
        t=tau*j/60;r=.414 if j%5==0 else .471
        p.rod('Tick',(r*sin(t),-.257,4.886+r*cos(t)),(.502*sin(t),-.257,4.886+.502*cos(t)),.009 if j%5==0 else .004,'nEbon',4)
    for t,r in ((1.047,.39),(-.921,.263)):
        p.rod('Hand',(0,-.274,4.886),(r*sin(t),-.274,4.886+r*cos(t)),.019,'nIron',6,.012)
    p.b('Title plate',0,-.153,3.898,2.913,.056,.563,'nEbon')
    p.txt('SLADE SCHOOL OF FINE ART',0,-.184,3.963,.167)
    p.txt('U N I V E R S I T Y    C O L L E G E    L O N D O N',0,-.186,3.795,.061,'nBone')
    p.b('Desk',0,-.681,L+.537,2.471,.653,1.058,'nDesk')
    p.b('Desk top',0,-.753,L+1.065,2.565,.791,.066,'nIron',.004)
    for i in range(7):p.b('Prospectus',-.862+i*.053,-.857,L+1.113+i*.018,.249,.193,.017,'nChalk',.002,.147*i)
    p.b('Reception',.659,-.89,L+1.206,.482,.031,.158,'navy')
    p.txt('RECEPTION',.659,-.912,L+1.21,.057)
    f.light('Landing',0,7.279,5.612,98,2.439,2.215)

def print_study(f,z,w,h,seed):
    # Coloured paper, pencil and offset fields inscribed on stepped card stock.
    rng=Random(seed)
    frame(f,0,0,z,w+.078,.064,h+.081,.038,'nIron',.003,'Print frame')
    f.b('Museum mount',0,0,z,w,.031,h,'nChalk')
    cols=['nIndigo','nGarnet','nSand','nPetrol','nGrass','nCopper','nSlate','nEbon','nStone']
    for j in range(6):
        x=w*rng.uniform(-.219,.219);y=h*rng.uniform(-.182,.182)
        a=w*rng.uniform(.065,.186);b=h*rng.uniform(.105,.228)
        if j%2:pts=[(x-a,z+y-b),(x+a,z+y-b*.937),(x+a*.93,z+y+b),(x-a,z+y+b)]
        else:pts=[(x+a*cos(tau*i/23),z+y+b*sin(tau*i/23))for i in range(23)]
        f.shape('Screen print',pts,-.024-j*.005,-.017-j*.005,rng.choice(cols))
    for j in range(4):
        t=.34*j+seed
        f.path('Ink',[(w*.366*cos(t+i*.17),-.067-.001*j,z+h*.347*sin(t+1.264*i*.17))for i in range(12)],.004,'nBone' if j%2 else 'nIron',5)
    f.b('Label',w*.553+.072,-.015,z-.533,.159,.028,.091,'nBone')
    for j in range(3):f.b('Lettering',w*.553+.072,-.034,z-.511-.021*j,.104-.014*j,.006,.007,'nIron')

def knot(f,z,r):
    # Parallel-transport a circular tube around a closed space curve.
    def unit(v):
        k=max(.00001,sqrt(sum(x*x for x in v)));return tuple(x/k for x in v)
    def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
    def pt(t):return ((sin(t)+2*sin(2*t))*.347,(-sin(3*t))*.514,(cos(t)-2*cos(2*t))*.346)
    n=144;k=12;pts=[];fs=[]
    for i in range(n):
        t=tau*i/n;p=pt(t);q=pt(t+.001)
        tangent=unit(tuple(b-a for a,b in zip(p,q)))
        side=unit(cross(tangent,(0,1,0)));up=unit(cross(tangent,side))
        for j in range(k):
            a=tau*j/k
            x,y,v=tuple(r*(d+.104*(s*cos(a)+u*sin(a)))for d,s,u in zip(p,side,up))
            pts.append(f.p(x,y,z+v))
            u=i*k+j;t1=i*k+(j+1)%k
            fs.append((u,t1,(t1+k)%(k*n),(u+k)%(k*n)))
    g.mesh('Continuous bronze',pts,fs,'nCopper',True)

def track(f,y,z,w=5.931):
    f.b('Track',0,y,z,w,.053,.071,'nIron')
    for j in range(4):
        x=(j-1.5)*w/4
        f.col('Stem',x,y,z-.078,.012,.139,'steel')
        f.rod('Spot',(x,y,z-.153),(x,y+.087,z-.31),.062,'nIron',10,.075)
        f.rod('Lamp',(x,y+.087,z-.306),(x,y+.099,z-.323),.066,'opalWarm',10)
    f.light('Picture track',0,y,z-.396,99,w*.75,1.886,(0,y+1.032,L+1.044))

def gallery():
    f=S
    g.group(GROUP+'03 Open studios / upper hall')
    # Main exhibition space in the historic volume, linked at the rear to the sculpture hall.
    for x,X in ((-17.651,-1.31),(1.311,10.59)):
        f.slab('Raised gallery',x,X,5.527,6.631,.531,L,'nSlate')
    tile(f,'Buﬀ floor tiles',-17.623,10.621,6.609,19.632,L,.633,.641,('nLino','nPanel'),.004)
    f.slab('Slab',-17.623,10.621,6.609,19.642,.514,L-.072,'stock')
    f.slab('Ceiling',-17.729,10.652,5.502,19.827,5.983,6.311,'plasterWhite')
    for x in (-17.466,10.431):f.b('End wall',x,12.746,4.16,.294,14.321,4.122,'plasterWhite')
    for x,X in ((-17.572,-1.717),(1.714,10.561)):f.slab('Front lining',x,X,5.52,5.731,1.948,6.328,'plasterWhite')
    for j in range(8):
        x=-15.891+j*3.439
        f.b('Exhibition beam',x,12.804,5.914,.261,14.165,.271,'plasterWhite')
    for x,X in ((-17.629,-11.241),(-8.422,2.118),(5.346,10.348)):
        f.slab('Portal',x,X,18.919,19.397,L,6.127,'wallIvory')
    for x,X in ((-11.26,-8.381),(2.074,5.369)):
        f.slab('Header',x,X,18.943,19.413,5.312,6.182,'wallIvory')
    for i,x in enumerate((-15.347,-11.72,-8.04,-4.16,4.465,8.164)):
        print_study(f.at(x,5.873,pi),L+1.729,1.873,2.347,i*4+1)
    for i,x in enumerate((-15.473,-5.303,-1.164,7.625)):
        print_study(f.at(x,18.72),L+1.792,2.355,1.793,i*4+46)
    for j in range(3):
        print_study(f.at(10.191,8.574+j*3.847,-pi/2),L+1.721,1.917,2.04,j+101)
        print_study(f.at(-17.182,8.574+j*3.847,pi/2),L+1.661,2.163,1.717,j+66)
    for x in (-13.812,-7.026,-.901,6.436):
        track(f.at(x,9.942,pi),.811,5.744)
        track(f.at(x,15.783),.717,5.744)
    # A salon of three standalone works. Prints, glass and metal remain separate from the envelope.
    for i,x in enumerate((-12.691,-4.276,4.157)):
        a=f.at(x,13.044,i*.398-.317)
        a.b('Display plinth',0,0,L+.423,1.862,1.486,.857,'nIndigo' if i==0 else 'plasterWhite',.008)
        if i==1:knot(a,L+1.908,.998)
        elif i==0:
            for j in range(26):a.b('Laminated oak',0,0,L+.887+j*.072,1.154,.615,.061,'oakMid',.018,j*.086)
        else:
            for j in range(9):
                b=a.at(0,0,j*.427)
                b.tilt('Folded planes',(-.71,L+.863),(.171,L+2.727),0,.195,.042,'nGarnet',.007)
        a.b('Work label',0,-.751,L+.573,.321,.044,.159,'nBone')
        a.txt(('After 26','Loop','Fold')[i],0,-.779,L+.576,.043,'nIron')
        f.light('Object',x,12.072,5.433,68,1.344,1.356,(x,13.051,L+1.207))
    for x in (-8.183,.277):
        f.b('Bench',x,14.437,L+.434,2.294,.56,.102,'oakMid',.011)
        for s in (-1,1):f.b('Leg',x+s*.851,14.441,L+.207,.079,.47,.422,'nIron')

def sculpture():
    f=S
    g.group(GROUP+'04 Sculpture studio / gallery light')
    tile(f,'Studio floor',-13.176,9.108,19.573,28.72,L,1.143,1.214,'concreteFine',.008)
    f.slab('Deck',-13.213,9.142,19.528,28.799,.519,L-.074,'stock')
    for x in (-13.097,8.984):f.b('Gable wall',x,23.549,6.558,.198,10.489,8.441,'nWash')
    f.b('Glazing return',-2.021,28.566,6.431,22.197,.226,8.477,'nWash')
    f.b('High level',-2.109,19.219,8.273,22.111,.461,4.761,'wallIvory')
    # Suspended curved metal liner and recessed strip of diffuse glazing in the studio.
    q=f.at(8.974,24.194,pi/2)
    sections=[(-4.797+.594*i,10.271-.063*(-4.797+.594*i)**2)for i in range(17)]
    for i,(a,b) in enumerate(zip(sections,sections[1:])):
        q.tilt('Barrel liner',a,b,10.964,22.001,.086,'nOpal' if i<3 else 'nWash')
        for j in range(7):q.tilt('Shallow arch',a,b,.161+3.59*j,.091,.264,'steel')
    for i in range(11):
        x=-12.15+1.998*i
        screen(f,x,28.335,6.771,1.991,4.741,2,5,'sash','nOpal',.053)
        f.b('Pier',x-.992,28.181,6.102,.096,.311,7.332,'steel')
        if i%2==0:
            f.light('Glazing',x,27.831,6.811,247,1.651,3.448,(x,23.761,L+1.672),(.755,.861,1))
            f.light('Rooflight',x,21.081,8.511,256,3.029,1.141,(x,24.133,L+.921),(.827,.9,1))
    # Mezzanine and a steel stair against the short end wall. Open below and above.
    f.slab('Mezzanine',-12.92,-7.839,19.347,28.471,5.711,5.928,'nRock')
    f.slab('Head of stair',-7.921,-7.621,24.436,25.897,5.773,5.928,'nRock')
    for j in range(4):
        x=-7.933;y=19.512+j*2.824
        f.col('Steel column',x,y,4.184,.095,3.766,IRON)
    for y,Y in ((19.388,24.361),(25.971,28.323)):
        f.rod('Handrail',(-7.932,y,7.013),(-7.932,Y,7.013),.041,STEEL)
        for j in range(round((Y-y)/.171)):
            f.col('Bar',-7.932,y+j*.171,6.467,.014,1.074,IRON,6)
    for j in range(20):
        x=-2.285-.278*j;y=25.16;z=L+(j+1)*(5.928-L)/20
        f.b('Steel tread',x,y,z-.062,.29,1.472,.121,'nThreshold')
        for s in (-1,1):f.col('Post',x,y+.681*s,z+.416,.013,.967,'steel',6)
    for s in (-1,1):
        f.tilt('Stair string',(-2.146,L-.036),(-7.721,5.823),25.16+s*.674,.066,.259,IRON)
        f.rod('Handrail',(-2.187,25.16+s*.678,L+1.043),(-7.886,25.16+s*.678,6.976),.033,STEEL)
    for j in range(3):
        a=f.at(-10.427,20.661+j*2.748)
        a.b('Work surface',0,0,6.737,2.104,1.247,.077,'oakMid',.011)
        for s in (-1,1):a.b('Trestle',.858*s,0,6.331,.146,.941,.774,'oakLight')
        for i in range(4):a.ball('Maquette',-.718+i*.435,0,6.899,(.161,.146,.231),'nChalk',8,6)
    for i in range(4):
        p=f.at(-12.872,20.844+2.012*i,pi/2)
        print_study(p,7.582,1.268,1.741,481+i)
    # Free-standing wire sculpture on the high side of the room.
    a=f.at(4.062,23.833)
    a.b('Plinth',0,0,L+.153,3.018,3.113,.295,'nRock',.008)
    for j in range(29):
        r=1.356-.42*(.5+.5*sin(.267*j))
        t=j*.122;z=L+.324+j*.157
        pts=[(r*cos(t+i*pi/3),r*sin(t+i*pi/3),z+.095*sin(2*t+i))for i in range(7)]
        a.path('Hexagonal sweep',pts,.034,'nCopper',7)
        if j:
            for i in (0,2,4):a.rod('Armature',prev[i],pts[i],.024,'nIron',6)
        prev=pts
    for j in range(6):
        x=-.381+.054*j
        f.b('Suspended panel',x,21.666,L+2.765,.221,1.827,3.305,'nGarnet'if j%2 else 'nWash',.007,.369*j)
    for i in range(3):
        f.rod('Suspension',(-.344+i*.143,21.666,L+4.316),(-.344+i*.143,22.88,8.912),.013,'nIron')
    f.b('Track',-.762,22.88,8.937,14.815,.143,.263,'nIron')
    for x in (-5.444,-1.042,3.169,6.601):
        lamp(f,x,22.764,8.947,1.039,1.34)
        f.light('Studio',x,23.781,7.5,233,2.611,3.878)

IRON='nIron';STEEL='brushedMetal'

def views():
    f=S
    f.cam(147,'Slade • bow and front door',(2.729,-7.386,1.634),(-.377,.422,2.627),21)
    f.cam(148,'Slade • rotunda stair',(0,1.501,G+1.454),(.032,6.989,L+1.318),18)
    f.cam(149,'Slade • open studios',(6.674,9.319,L+1.694),(-3.927,13.62,L+1.369),22)
    f.cam(234,'Slade • sculpture hall',(7.432,20.003,L+1.578),(.653,24.934,L+2.703),14.57)
    f.walk('Slade • the Quad to the sculpture studio',[(0,-7.732,.038),(0,-2.932,.044),(0,-1.996,G),
        (0,-.347,G),(0,1.473,G),(0,2.865,G),(0,6.459,L),(0,7.226,L),(2.97,7.318,L),(4.789,7.859,L),
        (6.161,9.416,L),(6.083,13.171,L),(5.773,15.445,L),(3.779,17.504,L),(3.761,19.81,L),
        (2.315,21.799,L),(1.796,23.986,L),(2.156,25.923,L)])
    f.walk('Slade • exhibition to the studio mezzanine',[(3.644,7.711,L),(3.189,10.273,L),(.856,10.629,L),
        (-5.863,10.651,L),(-9.723,11.419,L),(-9.913,16.777,L),(-9.87,19.615,L),
        (-8.436,20.656,L),(-6.227,21.637,L),(-1.627,23.137,L),(-1.234,24.328,L),
        (-1.998,25.159,L),(-7.594,25.161,5.928),(-8.974,25.137,5.928)])

def build():
    exterior();stair();gallery();sculpture();views()
