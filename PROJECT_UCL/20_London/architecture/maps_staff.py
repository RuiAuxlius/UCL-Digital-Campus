"""Sixth-floor academic rooms. Reception at 610 and a seminar tea break in 606."""
from maps_math import *
from maps_graphics import panel,stroke
from maps_life import roundtable,worktop,photocopier,blinds
from maps_tutorial import strip_grid
def table():
    f=floor(6)
    g.group(D+'18 Sixth floor / staff room')
    hall_door(f.at(C6,9.306,pi),1.47,'Staff Room','606','tForest',False,True,True)
    f.slab('Inset floor',-13.611,-4.791,.34,9.216,-.002,.017,'mpLine')
    f.dado(-13.534,C6-.926,9.396)
    f.dado(C6+.863,-.533,9.396)
    q=f.at(-13.492,4.707,T)
    worktop(q,8,True)
    q.b('Service cupboard',2.882,-.392,1.241,.759,.731,2.413,'mpIvory')
    q.b('Shelf',2.874,-.798,1.487,.77,.087,.071,METAL)
    q.b('Pull',3.108,-.794,1.092,.043,.119,.462,'mpRail')
    q=f.at(-4.876,4.482,-T)
    bookcase(q,0,-.26,3,4,'mpHazel')
    panel(q.at(0,-.006),2,2.061,2.361)
    panel(q.at(-2.984),6,1.651)
    notice(q.at(2.714),'COLLOQUIA',1.974,616,'mpHague')
    notice(f.at(-10.817,9.173),'MATHEMATICS  /  SEMINARS',2.806,61,'mpBottle')
    f.ins('Maths | pot plant',-12.502,7.868)
    f.ins('Maths | pot plant',-12.186,.117)
    f.ins('Maths | lounge chair',-11.364,1.041,.022,r=pi-.282)
    f.ins('Maths | lounge chair',-10.314,1.086,.022,r=pi+.187)
    radiator(f.at(-7.863,.336,pi),0,1.737,.479)
    f.ins('Maths | backpack',-6.968,1.194,.028,r=2.832)
    for i,(x,y)in enumerate(((-10.687,4.163),(-10.408,6.991),(-6.881,2.964),(-6.691,6.007))):
        q=f.at(x,y,i*.411,.016)
        roundtable(q,.663,4)
        if i%2:
            q.ins('Tutorial • stack of books',-.417,.08,.782,r=.192,s=.723)
        else:
            q.col('Saucer',.413,-.223,.787,.116,.015,'mpIvory')
            for k in range(4):
                q.col('Biscuit',.412+.049*cos(k*T),-.221+.05*sin(k*T),.807+.008*k,.041,.014,'mpHoney',12)
    strip_grid(f,-13.344,-5.301,3)
    f.light('Maths | 606 west light',-11.969,.288,1.866,94.,1.734,1.544,(-10.781,3.369,.884),(.728,.863,1.))
    cam(f,1468,'Mathematics 606 | staff tea',(-8.498,8.234,1.619),(-9.408,3.726,1.337),17.489,.019,-.337)
    cam(f,1469,'Mathematics 606 | tea service',(-11.879,6.323,1.639),(-13.051,4.896,1.498),18.134,.031,-.362)
    cam(f,1470,'Mathematics 606 | the senior common room',(-9.307,1.494,1.573),(-6.784,5.013,1.298),19.612,.041,-.281)
    f.walk('Mathematics 606 | staff tea',[(4.245,13.814,0),(4.15,12.251,0),(3.264,10.781,0),(2.23,10.402,0),(-2.728,10.312,0),(-7.352,10.288,0),(-7.907,10.079,0),(-8.104,9.616,0),(-8.106,8.419,.017),(-8.397,7.977,.017),(-8.569,7.151,.017),(-8.631,4.251,.017),(-8.826,2.464,.017),(-9.119,1.512,.017)])
def administration():
    f=floor(6)
    g.group(D+'19 Sixth floor / visitor reception')
    # The office's visitor side and step through are deliberate. No staff or
    # personal information appears on the counter, displays or announcement wall.
    for x in(-2.775,2.962):
        q=f.at(x,7.032,z=1.074)
        q.ins('Maths | pencil cup',.923,-.333,.0)
        q.ins('Maths | mug',.707,-.072,.0,r=.617)
        q.ins('Maths | marked notebook',-.817,.159,.0,r=.171)
        q.b('Out-tray',-1.311,.063,.086,.331,.476,.169,'mpFelt')
        for j in range(4):q.b('Card document',-1.311,.063,.176+.015*j,.224,.333,.014,'mpIvory'if not j%2 else'mpCeramic',r=.043*j)
        q=f.at(x,2.577,z=.765)
        q.ins('Maths | mug',.147,.202,r=.381)
        q.ins('Maths | pencil cup',.997,.318)
        q.ins('Maths | journal',-.791,.21,r=-.127)
    f.ins('Maths | pot plant',4.977,7.915)
    f.ins('Maths | pot plant',-3.993,1.079)
    f.ins('Maths | backpack',-2.018,2.089,r=1.282)
    f.ins('Maths | marked notebook',3.237,2.231,.764,r=.418)
    q=f.at(.245,.49,pi)
    radiator(q,1.811,1.519,.497)
    radiator(q,-1.332,1.519,.497)
    q.b('Department panel',.209,.022,1.751,1.432,.145,1.751,'mpHague')
    q.txt('UCL',.211,-.061,2.186,.361)
    q.txt('MATHEMATICS',.204,-.069,1.766,.164)
    for j in range(12):
        y=1.314
        pts=[(.208+.417*cos(tau*k/27+.114*j),y+.193*sin(tau*k/27-.174*j))for k in range(28)]
        stroke(q,pts,-.082-j*.001,.007,GOLD)
    clock(f.at(-4.577,7.998,T),2.041,.168)
    f.light('Maths | 610 natural light',.282,.67,1.978,187,6.681,1.731,(.29,4.614,.603),(.762,.877,1.))
    signs(f.at(.323,9.464,pi),'Departmental Office',0,2.143,2.671,'mpHague',.142)
    cam(f,1471,'Mathematics 610 | departmental office',(.317,8.51,1.622),(.232,4.487,1.467),18.696,.026,-.399)
    cam(f,1472,'Mathematics 610 | from the desk',(-1.312,5.491,1.479),(.441,8.179,1.427),19.339,.05,-.311)
    cam(f,1473,'Mathematics 610 | geometric model',(1.367,5.391,1.556),(.249,4.188,1.031),25.094,.011,-.417)
    cam(f,1474,'Mathematics | outside the office',(-2.181,10.982,1.695),(.429,9.373,1.593),18.613,.043,-.273)
    f.walk('Mathematics | office reception and model',[(.274,6.25,0),(.431,5.818,0),(1.187,5.412,0),(1.691,4.901,0),(1.599,4.039,0),(1.092,3.518,0),(.309,3.267,0)])
def build():
    table();administration()
