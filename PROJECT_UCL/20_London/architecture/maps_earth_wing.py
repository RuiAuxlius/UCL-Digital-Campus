"""Two branches of the east wing, a full continuous route from the ground
crossing to the main stair, and the return walk to the 126 teaching space."""
from maps_earth import *
from maps_earth_link import wooddoor
X0=-36.779;X1=-8.951;GATE=-15.928;NATS=-25.663;DIV=-22.898
# A door held to each side of the student entrances.
def side(q,name,number):
    wooddoor(q,.0,1.677,2.355,'mpHoney')
    for sg in(-1,1):q.b('Surround',sg*.917,.0,1.277,.208,.186,2.547,'mpBeech')
    signs(q.at(0,-.137),name,0,2.963,2.891,BLUE,.163)
    roomid(q.at(1.411,-.088),number,'Earth Sciences' if number=='G01' else 'Natural Sciences',.681,.465,1.597,BLUE)
    q.b('Push plate',-1.236,-.106,1.035,.116,.043,.138,BLUE)
    q.b('Plate',-1.236,-.132,1.035,.085,.014,.111,IRON)
def ceiling(p,x,y,h):
    p.b('Surface lamp',x,y,h,.889,.159,.084,W)
    p.b('Diffuser',x,y,h-.053,.87,.133,.023,GLOW)
    p.light('KLB | east wing',x,y,h-.167,55.,1.661,1.726)
def timber(p,x,X,y,Y,h=0,mat=ASH):
    rng=Random(174)
    for j in range(round((Y-y)/.159)):
        n=round((Y-y)/.159)
        dy=(Y-y)/n
        a=x
        while a<X-.0001:
            d=rng.uniform(1.64,2.699)
            if a==x:d*=rng.uniform(.22,.798)
            if a+d+.481>X:d=X-a
            p.b('Plank',a+d*.5,y+dy*(j+.5),h-.039,d-.001,dy-.0016,.078,rng.choice((mat,'erGrain','mpBeech',ASH,mat)))
            a+=d
def frontage():
    # Gower Place is at local -y. Existing stone bays and the three front
    # sash lights all persist in the BREP except the original dummy glazing.
    for i in range(8):
        w=27.91/8
        x=-36.83+(i+.5)*w
        q=E.at(x,3.919,pi)
        for s in(-1,1):
            q.b('Pier',s*(w+1.516)*.25,-.014,2.246,(w-1.51)*.5,.192,4.661,W)
        for z,h in((.427,1.013),(4.331,.568)):
            q.b('Lining',0,.011,z,1.526,.196,h,W)
        q.b('Sill',0,-.169,.937,1.72,.566,.077,PAPER)
        q.b('Roller',0,-.101,4.021,1.676,.196,.169,PAPER)
        q.b('Blind',0,-.086,3.875,1.497,.068,.251+i*.041,'erGrain')
        for k in(-1,1):
            q.b('Window rail',k*.748,.079,2.46,.041,.162,3.102,W)
        if i not in(1,5):radiator(q.at(0,-.125),.0,1.261,.51)
        q.light('KLB | low sash',0,-.419,2.565,106.,1.313,2.485,(0,-4.,.899),(.76,.871,1.))
    # Restore the unused eastern end's solid lower lining behind the stone.
    E.slab('End bay',-47.961,-36.805,3.634,18.177,-.13,4.529,'stock')
    E.slab('Return',-44.419,-37.054,2.04,3.736,-.11,4.563,'stock')
    E.slab('Side room',-9.174,-6.497,4.039,11.53,-.071,4.563,W)
def stair_junction():
    p=E
    # The imperial stair stays intact. The ground-floor threshold passes
    # under the side flight, past the right side of the mineral cabinet.
    p.b('Corner',-3.713,11.539,1.422,.597,.158,2.868,W)
    p.b('Corner',-3.724,14.321,1.401,.597,.158,2.801,W)
    p.b('Threshold',-3.698,12.949,-.042,.966,2.696,.087,ASH)
    p.b('Grille',-3.838,12.922,2.741,.669,2.654,.289,PAPER)
    signs(p.at(-3.925,12.925,-T),'Stairs     /     Gower Place',0,2.167,2.475,BLUE,.129)
    # Stair arch into the upper corridor, timber architrave on its inner face.
    q=L.at(-3.736,7.273,T)
    frame(q,0,0,1.366,1.997,.236,2.763,.084,ASH,bottom=False)
    q.b('Threshold',0,0,-.024,1.881,.775,.049,IRON)
    signs(q.at(0,-.769),'Teaching Laboratory   /   126   >',0,2.669,3.068,BLUE,.128)
    q.b('Mount',0,-.546,3.073,2.727,.474,.351,WHITE)
    q.light('KLB | stair threshold',0,0,2.488,47.,1.61,1.55)
def upper():
    p=L
    p.slab('Ceiling',-30.636,-3.586,5.897,8.726,3.203,3.349,'erPaper')
    p.slab('Floor',-30.612,-3.604,5.865,8.716,-.134,-.039,'nLino')
    timber(p,-30.61,-3.613,5.981,8.642)
    for y in(5.915,8.687):
        p.b('Lining',-17.021,y,1.924,26.902,.151,3.883,W)
        p.b('Skirting',-17.013,y+(.085 if y<6 else -.085),.101,26.878,.034,.202,SILL)
    p.slab('Flank',-30.693,-8.911,3.792,5.897,-.124,4.181,W)
    p.slab('Flank',-30.693,-8.914,8.726,18.229,-.123,4.178,W)
    for j in range(10):ceiling(p,-5.124-j*2.58,7.291,3.122)
    for i in range(5):
        x=-11.112-i*4.159
        q=p.at(x,8.582)
        if i==1:
            q.b('Lift surround',0,-.067,1.207,2.161,.159,2.428,S)
            for j in(-1,1):q.b('Lift leaf',j*.369,-.216,1.092,.727,.077,2.171,IRON)
            q.b('Indicator',0,-.153,2.304,.396,.027,.121,INK)
            q.txt('1',0,-.182,2.299,.096,GLOW)
            roomid(q.at(-1.319,-.027),'Lift','01',.419,.341,1.603,BLUE)
        else:closed(q,'Earth Sciences',.543)
        q=p.at(x-.776,6.039,pi)
        if i==3:notice(q,'Teaching Laboratory 1',3.142,149,BLUE)
        else:scientific(q,i)
    q=p.at(-6.934,6.083,pi)
    q.b('Printed panel',0,-.03,1.769,3.117,.097,1.879,BLUE)
    q.txt('Teaching Laboratory 1',0,-.089,1.884,.196)
    q.txt('126    >',.063,-.088,1.426,.224,'erGrain')
    q.txt('UCL',1.099,-.09,2.377,.246)
    q=p.at(-7.451,8.576)
    notice(q,'Earth Sciences',2.568,99,BLUE)
def closed(q,t,u=.417):
    q.b('Door',0,-.006,1.114,1.169,.059,2.249,ASH)
    frame(q,0,-.051,1.149,1.256,.144,2.312,.073,'erOrt',bottom=False)
    q.b('Pane',-.314,-.051,1.494,.196,.033,.754,'nPanel')
    q.b('Plate',.411,-.061,1.097,.089,.051,.276,IRON)
    q.b('Lever',.329,-.144,1.063,.182,.091,.029,IRON)
    q.b('Guard',0,-.047,.133,1.089,.031,.237,IRON)
    q.b('Panel',.0,-.056,1.717,u,.024,.232,BLUE)
    q.txt(t,.009,-.071,1.732,.065,PAPER)
def scientific(q,i):
    p=q.at(z=1.691)
    p.b('Mount',0,-.033,0,2.415,.058,1.622,('erSodalite',BLUE,GREEN,'erTerra',S)[i])
    p.txt(('Seismology','Crystal structure','Geodynamics','Geochemistry','Field geology')[i],-.309,-.07,.545,.153,W)
    p.txt('UCL',.893,-.07,.589,.18)
    for j in range(4):
        # Vary structural diagrams along the classroom corridor.
        a=[(-1.03+k*.103,-.078,.137-j*.181+.181*cos(k*.31+j*.73)*sin(k*.071*(i+1))) for k in range(21)]
        for s,t in zip(a,a[1:]):
            p.rod('Lineation',s,t,.009,('erGrain','erFrost','erCitrine',ASH)[j],5)
def ground():
    p=E
    # The perpendicular arm comes in from Wilkins, just before the turn.
    p.slab('Floor',X0,-3.67,11.497,14.344,-.111,-.04,FLOOR)
    timber(p,X0,-3.644,11.515,14.323)
    p.slab('Return',JOINT-1.417,JOINT+1.416,14.29,18.151,-.12,.003,ASH)
    p.slab('Ceiling',X0,-3.731,11.486,14.433,3.122,3.293,W)
    p.slab('Soffit',JOINT-1.417,JOINT+1.417,14.306,18.151,3.093,3.254,W)
    for a,b in ((X0,JOINT-1.346),(JOINT+1.347,-3.624)):
        p.b('Lining',.5*(a+b),14.389,1.847,b-a,.186,3.818,W)
        p.b('Skirting',.5*(a+b),14.281,.114,b-a,.043,.228,SILL)
        p.slab('Teaching range',a,b,14.407,18.195,-.129,4.407,W)
    for j in(-1,1):
        x=JOINT+1.336*j
        p.b('Return',x,16.167,1.654,.18,3.647,3.327,W)
        p.b('Skirting',x-j*.104,16.167,.091,.053,3.617,.181,SILL)
    for x in(-21.196,-18.511):
        q=p.at(x+(.11 if x<JOINT else -.12),16.126,T if x<JOINT else -T)
        if x<JOINT:
            q.b('Sign',0,-.036,1.641,2.33,.069,1.451,BLUE)
            q.txt('Earth Sciences',0,-.076,2.057,.204)
            q.txt('Gower Place    >',0,-.077,1.736,.134,'erGrain')
            q.txt('Rock Room   /   G01',0,-.076,1.367,.126)
            q.txt('Natural Sciences   /   G25',0,-.077,1.158,.126)
        else:notice(q,'Welcome to UCL',2.277,1747,BLUE)
    p.wall(X0,-3.614,11.49,-.04,4.48,W,[(GATE,1.823,2.568),(NATS,1.823,2.568)])
    p.b('Return',DIV,7.742,2.269,.191,7.62,4.583,W)
    p.b('Return',X0,9.091,2.27,.193,10.442,4.582,PAPER)
    p.b('Lining',X1,7.743,2.28,.198,7.613,4.597,W)
    side(p.at(GATE,11.497,pi),'Rock Room','G01')
    side(p.at(NATS,11.497,pi),'Natural Sciences','G25')
    for j in range(13):
        x=-5.076-j*2.492
        ceiling(p,x,12.979,3.076)
    ceiling(p,JOINT,15.868,3.037)
    for i,x in enumerate((-7.019,-12.215,-15.995,-24.291,-28.315,-33.288)):
        q=p.at(x,14.274)
        if i in(1,4):scientific(q,i)
        elif i==0:notice(q,'News and events',2.817,402,BLUE)
        else:closed(q,'Staff')
    q=p.at(-19.812,11.606,pi)
    scientific(q,0)
    q=p.at(-36.596,12.922,T)
    closed(q,'Teaching')
    for x in(-9.,-28.993,-34.227):
        q=p.at(x,11.583,pi)
        q.b('Wayfinding',0,-.03,1.845,1.677,.067,1.051,BLUE)
        q.txt('UCL',.549,-.079,2.149,.149)
        q.txt('Earth Sciences',0,-.073,1.821,.162)
        q.txt('K L B   /   0',-.211,-.074,1.562,.103,'erGrain')
def views():
    for i,f,title,a,b,l in (
        (1820,E,'Housman link into the building',(JOINT-.07,17.085,1.654),(JOINT,12.286,1.367),21.382),
        (1821,E,'Ground floor wayfinding',(-24.074,13.168,1.611),(-15.564,11.827,1.45),21.107),
        (1822,E,'Rock Room approach',(-16.799,13.911,1.743),(-15.643,11.237,2.209),17.085),
        (1823,E,'The lobby under the stairs',(-6.443,12.878,1.676),(-2.172,12.492,1.522),19.048),
        (1824,L,'Teaching wing from the landing',(.878,7.622,1.691),(-4.031,7.07,1.901),19.762),
        (1825,L,'Earth Sciences corridor',(-8.121,7.301,1.628),(-18.871,7.087,1.584),24.533),
        (1826,L,'Upper landing return',(-13.081,7.399,1.661),(-4.023,7.191,1.589),21.887)):
        shot(f,i,'KLB | '+title,a,b,l)
    p=[(JOINT,13.176),(-19.391,12.98),(-18.682,12.889),(-5.662,12.886),(-3.692,12.853),(-2.996,12.746),(-2.615,12.478),(-2.429,11.894),(-2.454,10.789),(-2.454,10.116),(-2.361,9.947),(-2.188,9.734),(-1.929,9.476),(-1.554,9.101),(-1.316,8.883),(-.838,8.653),(-.219,8.564)]
    E.walk('KLB | from the passage to the imperial stair',[(x,y,0)for x,y in p])
    L.walk('KLB | first floor to Teaching Laboratory 1',[(x,y,0) for x,y in ((-.126,7.261),(-1.835,7.271),(-3.551,7.266),(-8.133,7.271),(-16.836,7.273),(-23.507,7.302),(-29.317,7.256))])
def build():
    group(KLB)
    frontage();stair_junction();upper();ground();views()
