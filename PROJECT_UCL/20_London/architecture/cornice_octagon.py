"""North-facing door to the Octagon, ashlar cheeks, short rails, branch
pipes down the lower walls. The north podium doorway stays shut in this set.
The main stair, inscription, plinth buttresses and wings proper are untouched.
"""
from cornice import *
from cornice_door import word
from cornice_sash import architrave
X=-15.82
MID=3.821
WW=1.166
SP=2.869
GROUP='02 Wilkins / 01 Return flights and cenotaph'
def install():
    api.excavate(GROUP,(X-.11,MID-WW/2,.034,X+.938,MID+WW/2,SP))
def bin(f):
    # Two-compartment litter bin seen beside the entrance on UCL plate 2.
    block(f,-.467,.467,.058,1.061,-.311,.311,METAL,'Bin',.035)
    block(f,-.486,.486,.018,.106,-.336,.329,'wcSlate','Skirt',.019)
    for k in (-1,1):
        p=f.offset(k*.226,.318)
        block(p,-.193,.193,.164,.817,-.061,.009,'wcFrame','Pressed panel',.009)
        block(p,-.182,.182,.839,1.037,-.036,.024,'wcOpen','Opening',.029)
        p.b(0,.038,.968,.363,.052,.017,'wcSteel','Metal lip')
        p.b(0,.017,.548,.297,.032,.429,'wcBlue' if k<0 else 'wcOxide','Recycling',.007)
        word(p,0,.039,.451,'WASTE' if k<0 else 'MIXED',.042)
        p.rod((0,.009,.614),(0,.04,.614),.064,TRIM,20)
        p.b(0,.041,.613,.042,.018,.066,METAL,'Disposal')
    mould(f,-.487,.487,[(-.33,1.018),(.341,1.018),(.322,1.097),(.24,1.146),(.0,1.176),
                         (-.21,1.148),(-.323,1.087)],'wcSlate','Curved lid')
def branch(f):
    # Pipes stop short of the wreath field. Bolt plates and ground shoe
    # match the small black runs on 4x10 and the joints in plate 031.
    f.rod((0,.112,.178),(0,.112,4.651),.064,'wcZinc',12)
    f.b(0,.061,4.577,.221,.183,.18,METAL,'Hopper',.007)
    f.b(0,.108,4.629,.262,.166,.059,'wcShale','Outlet')
    for z in (.241,1.538,2.841,4.336):
        f.rod((0,.111,z-.082),(0,.111,z+.079),.078,'wcRain',12)
        f.rod((0,.111,z+.048),(0,.111,z+.083),.088,'wcShale',12)
        f.b(0,.052,z,.229,.047,.075,'wcSteel','Bracket',.005)
        for x in (-.097,.097):f.rod((x,.058,z),(x,.098,z),.013,METAL,6)
    f.rod((0,.113,.199),(0,.191,.075),.061,'wcZinc',10)
    f.b(0,.181,.071,.225,.298,.062,'wcSlate','Outlet')
def side_skin(s,f,l,r):
    # Thin exterior skin, including real horizontal joints. The stop for
    # the door is subtracted from the old shoulder block in prepare().
    rng=Random(16077+s)
    for j in range(9):
        z=.036+j*.511;Z=z+.511
        if s<0 and z<SP:
            cuts=[(l,-WW*.5),(WW*.5,r)]
            if Z>SP: block(f,-WW*.5,WW*.5,SP,Z,.0,.053,BODY,'Head')
        else:cuts=[(l,r)]
        for a,b in cuts:
            n=max(1,round((b-a)/1.27))
            starts=[a]+[a+(b-a)*(u+rng.uniform(-.159,.171))/n for u in range(1,n)]+[b]
            for p,q in zip(starts,starts[1:]):
                block(f,p+.003,q-.003,z+.003,Z-.003,-.013,rng.uniform(.046,.051),
                      rng.choice((STONE,BODY,STONE,TRIM,BODY)),'Cheek facing',.002)
    for a,b in ([(l,-.583),(.583,r)] if s<0 else [(l,r)]):
        block(f,a,b,.031,.336,.021,.081,'wcAsh','Plinth',.005)
        block(f,a,b,.324,.396,.019,.092,BODY,'Plinth roll',.005)
    block(f,l,r,4.614,4.661,.034,.128,'wcZinc','Under coping')
    block(f,l,r,4.653,4.837,.062,.136,STONE,'Coping',.004)
    for j in range(7):
        a=l+(r-l)*j/7;b=a+(r-l)/7
        block(f,a+.004,b-.004,4.824,4.879,-.634,.137,'wcRain'if j==3 else TRIM,'Cap',.004)
def grille(f):
    # Angled black handrail with a turned corner around the shallow apron.
    # It stops short of the main stair return, clear of the pedestal.
    pts=[(.812,1.936),(1.806,1.934),(2.723,1.922),(3.642,1.92),(4.565,1.921),(5.266,1.921)]
    pts+=[(5.266,.944),(5.266,.176)]
    for j,(x,t) in enumerate(pts):
        f.b(x,t,.551,.037,.037,1.061,METAL,'Newel',.002)
        f.b(x,t,.082,.101,.092,.063,'wcSteel','Shoe',.003)
        if j in (0,5):f.b(x,t,1.071,.074,.062,.032,METAL,'Top plate')
    for z in (.157,.512,.944,1.062):
        tube(f,[(x,t,z)for x,t in pts],.016 if z<1 else .022,METAL,6,'Keeper')
    tube(f,[(.826,1.922,1.067),(.826,1.244,1.067),(.826,.909,1.067)],.022,METAL,6,'End rail')
    f.b(.826,.91,.55,.038,.038,1.06,METAL,'End post')
    f.b(.826,1.411,.319,.031,1.049,.041,METAL,'End rail')
def octagon(f):
    architrave(f,WW,.053,SP,True)
    block(f,-.979,.979,SP+.207,SP+.288,-.017,.23,CARVE,'Architrave')
    mould(f,-1.046,1.046,[(.0,SP+.257),(.197,SP+.262),(.276,SP+.349),
          (.312,SP+.353),(.315,SP+.413),(.0,SP+.413)],BODY,'Hood')
    block(f,-1.055,1.055,SP+.412,SP+.446,-.013,.324,'wcZinc','Weathering')
    block(f,-.593,.593,.014,.064,-.838,.087,'wcAsh','Sill')
    block(f,-.674,.674,.051,.081,-.759,.104,'wcIron','Mat')
    block(f,-.587,.587,2.818,2.916,-.926,-.036,BODY,'Reveal')
    for k in (-1,1):
        block(f,k*.582,k*.66,.031,2.884,-.914,.07,TRIM,'Door lining')
        block(f,k*.516,k*.592,.012,2.859,-.332,-.214,INK,'Door stop')
        f.b(k*.554,-.2,1.487,.013,.041,2.71,'wcSteel','Weather lip')
    block(f,-.559,.559,.048,2.827,-.386,-.249,'wcPolish','Oak door')
    for z,h in ((.218,.182),(.811,.131),(2.34,.143)):
        f.b(0,-.213,z,1.011,.097,h,'wcWood','Bolection',.004)
    for k in (-1,1):
        f.b(.469*k,-.218,1.409,.087,.102,2.735,'wcWood','Door stile')
        f.b(.223*k,-.207,.531,.378,.101,.367,'wcWood','Panel',.009)
        f.b(.223*k,-.158,.533,.315,.052,.317,'wcWorn','Field',.005)
    block(f,-.443,.443,.891,2.244,-.213,-.186,'wcGlass2','Door light')
    block(f,-.493,.493,2.403,2.728,-.217,-.186,'wcGlass','Transom')
    f.b(0,-.177,1.579,.041,.047,1.353,'wcWood','Muntin')
    for j in (-1,1):f.b(0,-.177,1.573+j*.232,.89,.061,.036,'wcWood','Glazing')
    f.b(.431,-.157,1.119,.079,.043,.441,'wcGold','Pull plate')
    tube(f,[(.43,-.12,.958),(.43,-.062,.983),(.43,-.062,1.278),(.43,-.13,1.302)],.017,'wcGold',8,'Bronze pull')
    f.b(.797,.123,.992,.164,.061,.245,'wcZinc','Push pad',.009)
    f.rod((.797,.149,1.031),(.797,.169,1.031),.049,'wcBlue',16)
    f.b(-1.207,.089,1.538,.701,.061,.296,METAL,'Room plate',.006)
    for i,txt in enumerate(('Octagon','Main Library')):
        word(f,-1.268,.126,1.559-i*.073,txt,.052)
    word(f,-.949,.126,1.638,'UCL',.048)
    f.b(0,.168,3.545,.047,.281,.042,'wcSteel','Lamp bracket')
    f.b(0,.321,3.609,.296,.183,.124,METAL,'Brass lantern',.008)
    f.b(0,.36,3.538,.243,.144,.041,'wcPutty','Lamp')
    grille(f)
    bin(Face(-17.724,6.112,-.125))
def build(q):
    s=q.s
    q.group('25 · Octagon and library' if s<0 else '25 · South return')
    # The landing projects into the first bay and obscures its lower sash.
    # Fold the return toward the chamber. The south side is less visible.
    f=Face(15.82*s,MID,s*pi/2)
    l,r=sorted((s*(6.507-MID),s*(-1.431-MID)))
    side_skin(s,f,l,r)
    if s<0:octagon(f)
    for j in ((4,8,10) if s<0 else (9,)):
        branch(q.front(q.edges[j]))
def views():
    for n,label,eye,target,lens,shift in (
        (1869,'Octagon · north side door',(-22.879,.179,1.719),(-15.991,3.754,1.75),28.,.076),
        (1856,'Between the clerestory and the steps',(-34.77,-3.11,1.86),(-23.186,6.461,1.895),25.171,.225),
        (1859,'Gustave Tuck · roof light',(46.546,3.711,21.927),(60.443,14.718,18.384),42.218,.01),
        (1874,'Scandinavian Library · roof lantern',(-42.614,28.344,21.883),(-59.557,14.755,18.566),38.047,.03),
        (1875,'Raised copper canopy',(-31.248,5.842,17.392),(-45.574,14.436,14.536),32.917,.084),
        (1876,'Frieze · a weathered spray',(-25.514,4.792,4.769),(-25.807,6.437,4.974),73,.0),
        (1878,'Exhibition entrance · south',(30.706,-25.682,1.693),(30.706,6.432,1.693),53.333,.115),
        (1879,'The north exhibition doorway',(-30.806,18.445,2.269),(-31.374,13.322,2.307),25.396,.047),
        (1877,'Lights on the drum',(56.62,3.867,19.32),(60.483,14.799,19.331),62,.012)):
        api.camera(n,label,eye,target,lens)
        api.CAMERAS[n].update(shift=shift)
