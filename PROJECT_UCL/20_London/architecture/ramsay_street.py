"""Ramsay Hall perimeter and the walking axis of AccessAble route 5."""
from ramsay_parts import *
import torrington_street as ts
D=PRE+'06 Maple Street / '
def link(a,b,l,r,w,W,z=.006,cycle=False,both=True,flags=True):
    k,d=line(a,b);f=k.offset(-d/2)
    ts.strip('Running lane',f,-.039,d+.073,-l,r,z,'rhRoad')
    if flags:
        ts.foot(f,.014,d,-w,-l,z+.048,.737)
        ts.foot(f,.014,d,r,W,z+.049,.743)
    # Dashed line and the short double-yellow returns.
    for i in range(2,int(d)-2,6):
        if both:ts.strip('Dash',f,i,i+1.74,(r-l)*.5-.039,(r-l)*.5+.039,z+.005,'tpMark')
    for s,v in ((1,r),(-1,-l)):
        for j in range(2):
            q=v-s*(.161+j*.122)
            ts.strip('Kerb paint',f,.36,d-.25,q-.033,q+.033,z+.007,'rhYellow')
        for j in range(6,int(d)-2,15):ts.snap(f,'Drain',j,v-s*.321,z+.011)
    if cycle:
        a=r-1.767
        for i in range(1,int(d)-3,4):
            ts.strip('Lane',f,i,i+2.684,a-.044,a+.044,z+.006,'tpMark')
        for j in range(7,int(d)-5,28):ts.snap(f,'Cycle paint',j,r-.935,z+.009)
    return f,d
def table(a,b,w=3.179):
    f,d=line(a,b)
    ts.strip('Raised crossing',f,-d*.5-.043,d*.5+.043,-w/2,w/2,.043,'rhRoad')
    for s in (-1,1):
        for j in range(round(d/.486)):
            u=(j+.5)/round(d/.486)*d-d*.5
            f.b(u,(w/2-.096)*s,.049,.086,.126,.013,'tpMark','Stud')
        q=f.offset(d*.489*s,0)
        q.b(0,0,.072,1.048,w-.082,.022,'rhTactile','Dropped curb')
        for i in range(7):
            for j in range(23):cyl('Tactile surface',q.p((i-3)*.132,(j-11)*.124,.092),.024,.019,'rhTactile',6)
    return f,d
def beacon(f,u,t):
    for i in range(7):cyl('Beacon',f.p(u,t,.283+i*.386),.063,.393,'ironInk'if not i%2 else 'sash',9)
    sphere('Belisha globe',f.p(u,t,2.884),.159,'rhAmber',10,7)
    cyl('Cap',f.p(u,t,3.008),.12,.062,'ironInk',9)
    cyl('Post base',f.p(u,t,.194),.111,.373,'ironInk',9,.088)
def setting():
    group(D+'Whitfield Street, Grafton Way and Fitzroy Street')
    if not any(q[0]=='TP · Drain'for q in geo.DATA):ts.pattern()
    # Whitfield Street and Fitzroy Street point south in the local campus grid.
    a,L=link((-43.352,-351.691),(31.606,-352.286),2.761,2.416,8.367,4.769,.00631)
    b,M=link((-42.354,-432.082),(32.99,-432.931),3.174,3.178,9.131,8.796,.00711)
    c,N=link((-47.677,-354.457),(-45.899,-428.521),2.626,2.816,5.621,6.73,.00671)
    for f,h in ((a,L),(b,M),(c,N)):
        for u in range(12,int(h),28):
            ts.post_lamp(f,u,3.503,1)
            ts.snap(f,'Sealed cover',u+3.,-3.447,.065)
    f,d=link((37.259,-429.784),(36.6,-356.273),2.841,3.493,6.238,9.342,.00667,True,False)
    # The front pavement bulges out around the foot of the six entrance steps.
    ts.foot(P,-8.433,-2.427,1.992,2.998,.066,.589,False)
    for i in range(2):
        p=P.offset(-5.548,2.991+i*.119)
        p.b(0,.059,.067,5.796,.058,.008,'rhYellow','Double yellow return')
    for u in (-29.421,-11.387,7.451,24.37):ts.snap(P,'Sealed cover',u,1.773,.066)
    for u in (-20.374,18.526):ts.post_lamp(f,u+38.05,4.115,1)
    ts.foot(P,-27.726,-22.932,2.437,3.397,.067,.48,False)
    for u in (-27.224,-23.461):beacon(P,u,3.262)
    for i in range(7):
        P.b(-25.355,3.041+i*.936,.018,3.151,.509,.012,'tpMark','Zebra crossing')
    # One crossing along Maple Street and one leading across it.
    table((31.639,-347.016),(31.769,-356.219),2.909)
    table((33.119,-355.682),(41.411,-355.814),2.624)
    for x,y in ((33.189,-346.641),(40.973,-355.379)):ts.crossing_kit(Face(x,y),0,0)
    for x,y in ((-42.961,-354.629),(-42.581,-427.21),(31.918,-427.244)):
        box('Tactile crossing',(x,y,.068),(1.912,1.142,.036),'rhTactile')
    # Racks, paving and controlled entrance to the Grafton service court.
    q=Face(-40.853,-362.304,-H)
    for j in range(6):
        g=q.offset((j-2.5)*.937,.991,H)
        snap(g,'SQ • rack',0,0,.047)
        if j%3!=0:snap(g,'SQ • bicycle'+str(j%2),0,-.088,.054)
    for i in range(12):
        if 4<=i<7:continue
        x=-30.886+i*1.386
        cyl('Bollard',(x,-355.013,.514),.087,.961,'rhWhite',8)
        cyl('Sleeve',(x,-355.013,.879),.091,.046,'rhDark',8)
    balustrade((-2.689,-355.723),(27.272,-356.119),.04,.04,.877,'ironInk',.031,.01,.239)
    # Frontage from the pub northwards towards the University Street crossing.
    group(D+'Maple Street • east of Whitfield')
    p,d=link((37.908,-282.026),(36.493,-346.699),4.833,3.059,10.544,7.443,.00598,True,False)
    for v in (13.01,16.844,33.671,53.779):ts.snap(p,'Sealed cover',v,-4.115,.067)
    for i in range(6):ts.snap(p.offset(8.297+i*.765,3.074,H),'Bicycle post',0,0,.063)
    for i in range(2):
        a=p.offset(8.273+i*2.287,3.098,H)
        snap(a,'SQ • bicycle'+str(i),0,.138,.067)
    ts.post_lamp(p,19.532,-5.381,-1)
    ts.post_lamp(p,48.45,-5.433,-1)
    ts.post_lamp(p,30.489,3.429,1)
    for j in range(5):
        cyl('Low bollard',p.p(51.833+2.787*j,3.253,.308),.122,.487,'ironInk',9)
    # University Street passage, meeting the city side of the Grant corner.
    group(D+'University Street and Tottenham Court Road')
    e,d=link((39.465,-166.782),(36.958,-263.771),4.657,3.288,11.371,8.915,.00549,True,False)
    # East kerb continues to the hospital buildings and the offset signal crossing.
    for u in (11.527,45.315,61.743,84.94):ts.post_lamp(e,u,-5.238,-1)
    for u in (24.376,56.774,85.224):ts.post_lamp(e,u,3.742,1)
    for u in (5.,15.,26.,42.,59.,77.,89.):ts.snap(e,'Sealed cover',u,-5.702,.061)
    # Fitted stretch of Tottenham Court Road. Continue the old OSM surface on either side.
    g,d=link((-2.711,-268.525),(81.863,-276.498),6.117,6.198,10.124,10.12,.0068)
    for u in (12.583,23.714,58.642,71.588):
        ts.post_lamp(g,u,-6.621,-1);ts.post_lamp(g,u-2.144,6.627,1)
    t,l=table((29.109,-265.253),(27.826,-278.367),3.836)
    for u,v in ((-6.366,-2.128),(6.501,2.197)):
        ts.crossing_kit(t,u,v)
        t.b(u,v,1.068,.179,.176,.341,'rhAmber','Signal plunger')
    # Erase the old footway at each crossing mouth by adding a slightly raised tarmac table.
    for i,(x,y,w,d) in enumerate([(37.141,-351.258,7.193,10.379),(37.341,-431.49,7.596,7.491),(37.029,-271.613,8.43,21.123)]):
        box('Junction',(x,y,.039),(w,d,.043),'rhRoad',-.014)
    for i in range(5):
        g.b(41.481+2.8*i,2.436,.019,1.399,.101,.012,'tpMark','Lane stripe')
def paths():
    from ramsay_london import arrival
    east=[(47.341,-99.388),(47.113,-100.071),(47.114,-101.74),(47.04,-106.516),(46.994,-114.461),(46.411,-124.247),(46.156,-134.392),(45.932,-145.641),(45.742,-151.261),(45.385,-154.712),(44.207,-155.914),(42.997,-156.227),(36.084,-156.514),(34.497,-156.819),(33.622,-158.239),(33.631,-167.109),(33.583,-189.167),(33.529,-204.268),(33.349,-219.285),(32.676,-230.051),(32.344,-242.912),(32.028,-256.624),(31.361,-260.511),(29.672,-263.497),(29.109,-265.26),(27.929,-277.896),(28.144,-278.993),(29.957,-279.929),(32.538,-280.471),(33.418,-281.537)]
    west=[(33.47,-284.021),(33.369,-293.162),(32.741,-303.071),(32.185,-318.311),(32.118,-326.714),(31.899,-342.666),(31.754,-346.031),(31.718,-352.217),(31.743,-354.772),(32.053,-355.407),(32.451,-355.972),(32.956,-357.405),(32.932,-362.753),(32.884,-369.638),(32.956,-378.453),(32.953,-385.17),(32.951,-389.797),(33.482,-391.892),(34.527,-393.547)]
    p=[at(x,y,.055) for x,y in east+west]
    r=pts(arrival())
    route('University Street • Grant Museum to 20 Maple Street',p+campus_api.ROUTES['20 Maple Street • steps to the reception desk'])
    route('Maple Street • The Court to Ramsay Hall',p[len(east)-1:]+r[:7])
    route('Fitzroy Street • the hostel and the corner block',[at(x,y,.056)for x,y in ((-40.317,-425.676),(-34.229,-425.648),(-15.724,-425.682),(1.983,-426.096),(16.458,-426.469),(24.469,-426.593),(29.926,-426.287),(31.486,-425.67),(32.566,-424.356),(33.815,-421.326),(33.978,-418.961),(34.047,-417.426),(34.126,-414.025),(34.132,-406.081),(34.471,-399.479),(34.465,-396.128))]+r[:7])
    camera(763,'Maple Street • London and Paris',(41.627,-373.17,1.695),(31.592,-392.021,6.883),19.36)
    camera(764,'90 Whitfield Street • the Qube',(31.517,-355.869,1.837),(49.456,-341.767,9.71),17.411)
    camera(765,'Tottenham Court Road • the crossing',(34.436,-262.487,1.614),(30.217,-286.784,4.641),25.56)
def build():
    import ramsay_corners
    setting();ramsay_corners.build();paths()

