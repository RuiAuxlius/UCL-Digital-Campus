"""Queen Court, 24–28 Queen Square; context behind the garden statue."""
from queen_support import *
from queen_square import K,A,F
import json
C=Frame(636.035,488.354,0,1.23264)
def lead(f,x,y,z,w,h,n=1):
    f.b(x,y,z,w,.112,h,'qsSteel','Glazing')
    for i in range(n+1):
        f.b(x-.5*w+w*i/n,y-.077,z,.079,.191,h+.146,'qsLime','Frame')
        if i<n:
            for k in range(1,3):f.b(x-.5*w+(i+k/3)*w/n,y-.067,z,.015,.029,h,'qsSilver','Lead')
    for i in range(9):
        f.b(x,y-.078,z+h*(i/8-.5),w+.049,.169 if i in(0,6,8)else .029,.071 if i in(0,6,8)else .013,'qsLime'if i in(0,6,8)else'qsSilver','Transom')
    f.b(x,y-.068,z-h/2-.068,w+.163,.253,.092,'qsSand','Sill')
def facade():
    g.group(K+'09 / Queen Court')
    item=next(x for x in json.load(open(ROOT.parent/'19_Campus'/'geo'/'ways.json')) if x['id']==40489868)
    pg=Polygon(item['xy'])
    extrude(Frame(),'Queen Court',pg,-.406,21.556,'qsFired')
    extrude(Frame(),'Eaves',pg.buffer(.114,join_style=2),21.531,21.773,'qsBrown')
    roof=pg.buffer(-1.451,join_style=2)
    extrude(Frame(),'Roof',roof,21.732,24.015,'qsRoof')
    extrude(Frame(),'Edge',roof.buffer(.113,join_style=2),24.011,24.173,'qsLead')
    f=C
    f.b(-.328,-.055,1.833,13.963,.216,4.014,'qsWhite','Plaster')
    for z,w,t in[(3.682,.322,.126),(3.818,.276,.117),(17.384,.273,.127),(20.737,.321,.143)]:
        f.b(-.334,-.091,z,13.878,w,t,'qsWhite' if z<8 else 'qsBrown','Cornice')
    for z in(5.277,8.584,11.863,15.136,18.871):
        for x,w in[(-2.075,.512),(1.896,.51),(0.,1.114)]:lead(f,x,-.087,z,w,1.879,2 if x==0 else 1)
    for k in(-1,1):
        x=-4.51 if k<0 else 4.248
        bay=f.sub(x)
        plan=[(-1.811,.0),(-1.173,-.782),(1.173,-.782),(1.811,.0)]
        bay.slab(plan,3.604,21.101,'qsFired','Splayed bay')
        for z,h in [(3.597,.102),(3.779,.177),(17.428,.124),(20.761,.149),(21.023,.173)]:
            bay.slab([(u*1.091,v*1.14)for u,v in plan],z,z+h,'qsLight' if z<4 else'qsBrown','Hood')
        lead(bay,.0,-.235,1.986,2.495,2.453,4)
        for z in(5.277,8.584,11.863,15.136,18.871):
            lead(bay,.0,-.882,z,1.897,1.901,3)
            for s in(-1,1):lead(bay.sub(1.526*s,-.468,0,s*.892),.0,-.071,z,.594,1.901)
        for x0,y0 in((-1.169,-.793),(1.169,-.793)):
            bay.c(x0,y0,12.416,.066,17.601,'qsBrown','Arris',7)
        bay.c(1.951*k,-.179,10.897,.068,21.891,'qsLead','Drain',8)
        bay.b(0.,.589,22.078,2.725,1.919,2.086,R,'Dormer')
        lead(bay,.0,-.416,22.214,2.362,1.616,4)
        bay.b(.0,.451,23.158,2.918,2.181,.166,'qsInk','Dormer top')
    f.b(0.,-.265,1.272,1.716,.283,2.475,'oakDark','Door')
    for k in(-1,1):
        f.b(k*.413,-.422,1.572,.576,.047,1.284,'qsSteel','Door glass')
        f.b(k*.921,-.409,1.247,.191,.372,2.432,'qsLight','Jamb')
        f.b(k*.143,-.498,1.167,.044,.033,.462,'qsGold','Handle')
        f.rod((1.513*k,-.157,2.487),(1.513*k,-.256,2.487),.241,'qsBlue','Plaque',20)
    f.section([(-1.329,2.908),(.0,3.654),(1.329,2.908)],-.468,-.183,'qsLight','Pediment')
    for k in(-1,1):f.bar((1.436*k,-.436,2.919),(0,-.436,3.728),.308,.124,'qsSand','Cornice')
    f.section([(-1.224,20.694),(0.,24.109),(1.224,20.694)],-.112,2.716,'qsFired','Gable')
    lead(f,.0,-.169,21.518,1.116,1.481,2)
    for k in(-1,1):f.bar((1.347*k,-.179,20.667),(0.,-.179,24.243),.251,.127,'qsLime','Coping')
    for i in range(16):
        a=pi*i/16;b=pi*(i+1)/16
        f.section([(r*cos(t),2.223+r*sin(t))for r,t in((.81,a),(1.031,a),(1.031,b),(.81,b))],-.57,-.386,'qsLight','Arch')
    f.rod((0,-.341,2.223),(0,-.403,2.223),.822,'oakMid','Transom',24)
    f.b(0,-.553,2.223,1.63,.151,.147,'oakDark','Lintel')
    f.text('QUEEN COURT',0,-.493,2.61,.145,'qsGold')
    for x,X in[(-7.006,-1.189),(1.189,6.504)]:rail(f,x,X,-1.614,1.285)
    for i in range(7):
        f.b(4.732,5.199+i*3.677,24.418,.611,.597,.69,'qsBrown','Flue')
        f.c(4.732,5.199+i*3.677,24.866,.171,.343,'qsOxide','Pot',9,.119)
    for a,b in zip(item['xy'],item['xy'][1:]+item['xy'][:1]):
        (x,y),(u,v)=a,b;w=hypot(u-x,v-y)
        if w<4.681 or 630<x<640 and 630<u<640:continue
        t=Frame(x,y,0,atan2(v-y,u-x))
        n=max(1,round(w/2.937))
        for i in range(n):
            for j in range(6):
                xx=(i+.5)*w/n;z=1.894+3.413*j
                t.b(xx,-.072,z,1.495,.099,1.876,'qsSteel','Rear window')
                t.b(xx,-.143,z,.062,.126,1.934,'qsLight','Member')
                t.b(xx,-.143,z+.447,1.517,.124,.065,'qsWhite','Transom')
                t.b(xx,-.104,z-.934,1.673,.253,.112,'qsLime','Drip')
R='qsRoof'
def plant(t,w,d):
    # Recessed service enclosures with stepped louvers, grilles and drainage.
    for i in range(2):
        q=t.sub(y=i*d)
        q.b(0,0,.518,w,.112,1.089,'qsLead','Screen')
        for j in range(9):q.b(0,-.066,.092+.115*j,w,.143,.048,'qsZinc','Louvre')
        for j in range(7):q.b(w*(j-3)/6,-.072,.541,.065,.211,1.167,'qsSilver','Mullion')
    for k in(-1,1):
        q=t.sub(w*.5*k,0)
        q.b(0.,d*.5,.529,.083,d,1.042,'qsZinc','Return')
        q.b(0.,d*.5,1.091,.171,d,.084,'qsLead','Cap')
        for j in range(3):q.c(.224*k,d*(j+1)/4,.821,.099,1.653,'qsSilver','Vent',9)
    for i in range(4):
        q=t.sub(w*(i-1.5)*.237,.328*d)
        q.b(0.,.0,.744,.766,.823,1.452,'qsZinc','Riser')
        q.c(0.,.0,1.53,.334,.178,'qsLead','Outlet',12)
        q.c(0.,.0,1.745,.407,.296,'qsSilver','Vent cowl',12,.337)
        q.c(0.,.0,1.893,.353,.034,'qsInk','Open top',12)
def roofscape():
    g.group(K+'10 / Roofline')
    plant(F.sub(-.441,3.859,20.029),10.511,1.882)
    for x in(-8.983,8.739):
        F.c(x,5.812,19.638,.057,2.503,'qsSteel','Aerial',7)
        F.c(x,5.812,21.017,.024,.861,'qsZinc','Vent',7)
        F.b(x,6.751,19.845,.917,1.016,2.933,'qsLead','Stack')
    # Narrow cap rail breaks the long pale attic parapet.
    for j in range(16):F.c(-10.62+j*1.398,.289,18.948,.022,.753,'qsSteel','Support',6)
    F.rod((-10.631,.292,19.348),(10.422,.292,19.348),.028,'qsLead','Rail',6)
    plant(A.sub(57.416,17.147,44.732),17.523,6.718)
    for x,y in ((46.503,20.432),(68.473,36.464),(47.417,38.626)):
        A.b(x,y,44.269,1.091,1.122,3.179,'qsSand','Vent')
        A.b(x,y,45.861,1.286,1.346,.205,'qsLime','Weather cap')
        A.c(x,y,46.716,.037,1.731,'qsSteel','Aerial',8)
def build():
    facade();roofscape()

