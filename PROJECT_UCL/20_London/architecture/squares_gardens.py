"""Paths, seats and planted edges. Open railings respect mapped gate nodes."""
from squares_core import *
K='64 London squares / '
GORDON=4253288;WOBURN=4253286;RUSSELL=3241371
EXCLUDE={1374498886}
def border(x,y,X,Y,var,sp=1.31):
    f,w=edge((x,y),(X,Y));n=max(1,round(w/sp));r=Random(int(x*104+y))
    for i in range(n):
        f.place('SQ | border '+str((i//4+var)%3) if var>=0 else 'SQ | briar',w*(i+.5)/n,r.uniform(-.17,.17),.108,r.uniform(-.195,.196),(1,1,r.uniform(.76,1.32)))
    f.b(w*.5,.0,.083,w,.924,.085,'sqPeat','Border')
def layout(id,name):
    g.group(K+name+' / 01 · paths and railings')
    pg=shape(id);surface(pg,-.196,.061,'sqLawn','Lawn')
    ring=list(orient(pg,sign=1).exterior.coords)
    mask=pg.buffer(-.113)
    nodes=[n for n in N if pg.distance(Point(n['xy']))<.142]
    gates=[Point(a['xy'])for a in nodes if a.get('barrier')in('gate','lift_gate','entrance')]
    # The full garden path network intersects the recorded boundary at accessible gates.
    width={GORDON:1.23,WOBURN:.868,RUSSELL:1.921}[id]
    roads=[]
    for w in W.values():
        if w.get('highway')not in ('footway','pedestrian','cycleway','path'):continue
        p=LineString(w['xy'])
        if not p.intersection(mask).length>1.43:continue
        if id==RUSSELL and w['id']==870508157:
            roads.append(Point(575.077,252.768).buffer(9.437,quad_segs=24));continue
        roads.append(p.buffer(width*(.728 if w['id'] in (75302740,177478735,23792648,23792649,23792646) else 1.),quad_segs=4))
    paved=unary_union(roads).intersection(pg.buffer(.187))
    surface(paved.buffer(.198,quad_segs=3),.059,.101,'qsSand','Edge')
    surface(paved,.093,.113,'qsOat' if id!=RUSSELL else'sqGravel','Gravel path')
    gatewidth=2.04 if id==RUSSELL else 1.54
    cut=unary_union([a.buffer(gatewidth)for a in gates])
    for a,b in zip(ring,ring[1:]):
        line=LineString([a,b]).difference(cut)
        for l in getattr(line,'geoms',[line]):
            if l.length>.151:
                p,q=l.coords[0],l.coords[-1]
                fence(F,*p,*q,.049)
                for x,y in (p,q):
                    if min(t.distance(Point(x,y))for t in gates)<gatewidth+.045:
                        F.b(x,y,.931,.231,.23,1.733,'qsInk','Gate post')
                        F.c(x,y,1.837,.179,.11,'qsInk','Cap',8)
                        F.bulb(x,y,1.988,.121,'qsInk','Finial',9)
    g.group(K+name+' / 02 · furniture')
    for n in nodes:
        x,y=n['xy']
        if n.get('amenity')=='waste_basket':
            if id==WOBURN and x>323:continue
            F.place('SQ | litter bin',x,y,.108)
    if id==GORDON:
        for x,y,a in [(86,135,pi/2),(183,166,pi),(162,108,0),(99,144.719,pi/2),(202,131,-pi/2),
                       (97.321,123.741,-.137),(119.733,162.417,0),(131.421,163.234,0),(160.732,152.151,0),
                       (141.122,112.839,pi),(204.173,153.234,pi/2)]:
            F.place('QS | bench',x,y,.095,a)
        for x,y in ((128.482,162.641),(90.437,145.535),(155.922,135.334),(175.432,151.823),(209.725,141.546)):
            F.place('QS | lantern',x,y,.094)
        for a,b,c,d,v in ((84.,108.,137.,107.,-1),(165.,104.914,198.,105.21,-1),(85.,155.,85.,146.,1),
              (100.,168.256,134.117,168.867,-1),(165.534,170.64,191.,170.715,0),
              (135.591,120.616,144.339,120.555,1),(159.14,122.147,162.97,118.753,2),
              (184.277,111.328,194.334,116.697,0),(205.912,119.471,209.771,134.913,-1),
              (179.368,156.477,197.384,152.217,-1),(130.548,148.568,137.978,139.298,1)):border(a,b,c,d,v)
        bust(156.175,121.506,-pi*.294,1.9,'TAGORE');bust(83.48,167.126,.534,1.9,'NOOR INAYAT KHAN',True)
    elif id==WOBURN:
        for x,y,a in [(246.83,142.474,pi),(266.913,142.311,pi),(286.43,141.925,pi),(311.571,141.623,pi),
                      (250.166,154.323,0.),(260.623,154.516,0.),(290.044,155.174,0.),(302.302,155.184,0.),(327.827,143.29,-pi/2)]:
            F.place('QS | bench',x,y,.088,a)
        for a,b,c,d,v in ((241,138.349,297,137.866,-1),(253.412,145.837,264.21,146.132,2),
                          (275.852,146.537,293.126,145.641,1),(315.632,154.11,320.571,154.293,0)):
            border(a,b,c,d,v)
        shelter()
    else:
        for x,y,a in ((498.88,221.17,-pi/2),(498.67,226.22,-pi/2),(497.53,237.237,-pi/2),(522.548,321.711,0),
            (514.455,310.753,pi/3),(548.534,320.487,0),(601.488,323.422,0),(552.171,179.302,pi),(589.282,181.666,pi),
            (639.583,211.969,pi/2),(640.772,231.218,pi/2),(569.213,240.547,pi),(563.472,253.729,-pi/2),
            (577.427,240.958,pi),(586.319,253.619,pi/2),(603.542,236.126,.561)):
            F.place('QS | bench',x,y,.102,a)
        for x,y in ((500.768,216.475),(492.31,272.152),(499.643,298.125),(517.146,304.938),
                    (529.811,286.115),(531.717,271.47),(530.269,232.51),(544.772,223.441),
                    (556.641,209.049),(578.649,205.282),(594.23,211.665),(604.71,226.257),
                    (615.146,235.914),(611.488,288.11),(586.321,290.157),(555.614,288.881)):
            F.place('QS | lantern',x,y,.087)
        for x,y,X,Y,m in ((507,222,511,256,-1),(510,262,515,279,-1),(541,212,550,205,2),
             (580,300,597,298,0),(600,301,617,307,-1),(594,203,608,211,2),
             (636,222,632,237,-1),(609,310,616,304,1),(540,193,565,188,-1)):border(x,y,X,Y,m,1.25)
        # Arc beds around the fountain leave the radiating paths and their views open.
        for a in range(4):
            for j in range(8):
                theta=a*pi/2-.379+j*.111
                x,y=575.034+15.322*cos(theta),252.701+15.322*sin(theta)
                F.place('QS | roses '+str((a+j//2)%3),x,y,.083,theta,(1.39,1.298,1.207))
def kiosk():
    g.group(K+'Gordon Square / 03 · Garden Kiosk')
    t=Frame(209.144,146.087,.112,.018)
    t.b(0,1.677,.067,5.211,3.479,.166,'qsLead','Base')
    t.b(0,1.749,2.906,5.76,4.002,.218,'sqHolly','Roof')
    t.b(0,1.728,3.133,5.521,3.861,.279,'qsZinc','Fascia')
    t.b(0,1.738,.56,5.199,3.388,1.026,'sqHolly','Wainscot')
    t.b(0,3.365,1.898,5.144,.133,2.174,'oakMid','Back')
    for x in(-2.527,2.527):
        t.b(x,1.761,1.963,.075,3.424,1.892,'qsTeal','Return')
        for i in range(24):t.b(x+.074*(1 if x>0 else -1), i*.137+.127,1.477,.084,.062,2.766,'sqHolly','Board')
    for i in range(31):
        t.b(-2.438+.162*i,.023,.544,.104,.09,.99,'qsTeal','Lining')
    t.b(0,-.074,1.096,5.391,.644,.086,'oakLight','Counter',r=.007)
    t.b(0,.019,2.652,5.198,.16,.449,'sqHolly','Sign')
    t.text('GARDEN   KIOSK',0,-.073,2.646,.234,'qsBook')
    for x in(-1.885,1.885):
        t.b(x,.064,1.764,.931,.154,1.249,'qsDark','Menu')
        for j in range(8):t.b(x,-.027,1.342+j*.112,.652 if j!=7 else .419,.009,.021,'qsWhite','Chalk')
    for x in(-.761,1.004):
        t.b(x,2.591,1.324,1.489,.626,.424,'qsSilver','Counter')
        t.b(x,2.636,1.819,.832,.412,.578,'qsDark','Machine')
    for j in range(7):t.c(.647+j*.091,.014,1.243,.036,.201,'qsLight','Cup',8,.047)
    t.b(0,.173,2.392,2.798,.096,.04,'opalWarm','Light')
    for i in range(19):
        x=i*.252-2.259
        t.b(x,3.276,1.962,.238,.084,1.802,'oakLight','Matchboard')
        t.c(x,2.569,2.228,.079,.213,('qsRed','qsOrange','qsWhite')[i%3],'Tin',9)
    t.b(0,2.635,2.087,4.85,.494,.067,'oakMid','Shelf')
    t.light('Pass lamp',(0.,1.2,2.734),123,2.4,.81,(0.,1.,1.661),(1.,.897,.717))
    for x,y in ((198.221,152.818),(201.123,155.616),(202.163,151.218),(210.004,154.677)):
        F.place('SQ | table',x,y,.093,.457)
def shelter():
    f=Frame(238.811,147.387,.092)
    for i in(-1,1):
        x=1.85*i
        for j in(-1,1):
            y=1.16*j
            f.b(x,y,1.1,.146,.146,2.2,'qsTeal','Painted post')
            f.b(x,y,.791,.108,.152,1.33,'qsWhite','Panel')
            f.b(x,y*.584,1.061,.077,.926,.089,'qsTeal','Rail')
            for k in range(5):f.b(x,(.257+.169*k)*j,.534,.071,.083,.988,'qsOat','Paling')
            f.bar((x,y,1.737),(.767*x,y,2.18),.073,.089,'qsTeal','Bracket')
        f.b(0,1.16*i,2.145,3.837,.149,.172,'qsTeal','Ring beam')
        f.b(x,0,2.145,.15,2.465,.172,'qsTeal','Ring beam')
    f.b(0,0,2.261,4.25,2.768,.118,'oakDark','Eaves')
    f.b(0,0,.486,3.731,.732,.089,'oakMid','Seat')
    for j in(-1,1):f.b(j*1.43,0,.243,.17,.646,.486,'oakMid','Foot')
    for j in range(11):
        h=j*.089
        f.b(0,0,2.357+h,4.338-2.09*h,2.829-2.077*h,.111,'sqLichen' if j%3 else'oakMid','Cedar shingle')
    f.b(0,0,3.332,2.332,.891,.14,'qsLead','Capping')
    green=F.sub(311.243,155.472,.102,-.42)
    green.b(0,0,.074,.514,.406,.148,'qsSand','Plinth')
    green.rod((0,0,.891),(0,0,1.33),.087,'qsTeal','Figure',9,.165)
    green.bulb(0,0,1.476,.122,'qsTeal','Figure',10)
    for j in(-1,1):
        green.rod((.186*j,-.07*j,.146),(.062*j,.003,.923),.043,'qsTeal','Figure',9,.085)
        green.rod((.119*j,0,1.322),(.522*j,-.091,1.224+.282*j),.056,'qsTeal','Figure',9,.037)
        green.bulb(.522*j,-.091,1.224+.282*j,.054,'qsTeal','Figure',8)
    for j in range(9):
        green.rod((.524,-.091,1.5),(.691+.049*sin(1.8*j),-.252+.129*cos(j),1.76+.12*cos(j)),.046,'sqHolly','Leaves',5,.004)
    if any(a[0]=='Tilia • 1' for a in g.DATA):F.place('Tilia • 1',234.063,148.321,.061,.07,(1.184,1.091,1.315))
    # Timber play frames in the centre of the Woburn garden.
    for x in(290.737,295.218):
        for v in(-1,1):F.rod((x,150.434+1.114*v,.086),(x,150.434,2.704),.082,'oakMid','A frame',9)
    F.rod((290.512,150.434,2.621),(295.58,150.434,2.621),.114,'oakMid','Beam',10)
    for x in(291.842,294.126):
        for v in(-1,1):F.rod((x+.257*v,150.434,.559),(x+.257*v,150.434,2.523),.017,'qsSteel','Hang',6)
        F.b(x,150.434,.536,.596,.329,.041,'qsInk','Swing seat')
    f=Frame(259.771,151.484,.094)
    for j in range(10):
        t=j*.619
        f.c(j*.618,0,.375+.211*sin(t),.187,.761+.328*sin(t),'oakMid','Play log',9)
def routes():
    # The old route from Student Centre to Archaeology terminates at the first point.
    walk('Gordon Square • archaeology to the kiosk and Woburn Square',[(69.19,120.276,.015),(71.43,120.279,.01),
        (72.857,121.334,-.035),(73.463,125.382,-.04),(73.941,131.271,-.04),(75.384,133.06,-.043),
        (77.436,133.724,.085),(79.448,133.789),(89.513,142.831),(90.197,140.288),(91.502,138.155),
        (99.961,142.062),(103.682,142.773),(106.479,141.349),(109.436,134.742),(111.538,129.274),
        (114.622,124.174),(118.328,120.788),(122.433,117.661),(132.061,114.72),(140.731,115.117),
        (150.357,118.848),(157.446,127.681),(156.718,131.514),(156.218,137.031),(154.629,143.837),
        (151.577,150.848),(158.177,149.182),(170.011,149.349),(177.153,149.657),(183.665,149.017),
        (188.103,146.779),(192.118,145.072),(205.43,143.561),(213.434,143.537),(215.342,143.643,.051),
        (217.088,143.383,-.055),(225.667,142.153,-.058),(229.169,142.166,.076),(231.339,142.188)])
    walk('Gordon Square • from the church gate through the garden',[(147.294,100.897,.061),
        (147.328,102.458),(148.565,109.179),(150.489,118.883),(157.353,127.63),(156.718,131.414),
        (156.202,137.06),(154.581,143.823),(151.288,151.218),(145.95,159.271),(144.28,166.98),
        (144.09,171.959),(144.118,174.132,.065),(144.134,176.726,-.054)])
    walk('Woburn Square • across the garden',[(231.339,142.188),(234.761,142.238),(235.444,140.624),
        (240.212,140.373),(278.638,139.793),(311.445,139.516),(316.186,142.425),(319.733,146.422),(321.441,148.),(322.352,150.061),
        (324.491,152.426),(328.801,153.03),(332.19,152.836,.031),(336.821,152.811,.073)])
    for i,name,e,t,l in [
     (640,'Gordon Square • the archaeology gate',(78.006,132.977,1.687),(107.839,143.729,2.537),23),
     (641,'Gordon Square • lawn and borders',(116.221,122.914,1.581),(146.159,132.267,2.076),23),
     (642,'Gordon Square • the kiosk',(203.382,143.435,1.719),(209.518,146.437,1.518),25),
     (643,'The bust at the path junction',(151.055,118.877,1.627),(156.221,121.536,1.175),29),
     (644,'Noor memorial • north-west corner',(86.439,163.835,1.611),(83.467,167.174,1.244),26),
     (645,'Gordon Square • tree canopy',(171.782,148.979,1.625),(180.141,117.767,6.823),22),
     (646,'Garden to garden • zebra crossing',(215.126,143.771,1.673),(232.284,142.532,2.961),26),
     (647,'Woburn Square • shelter',(235.223,141.976,1.719),(239.663,148.453,1.641),21),
     (648,'Woburn Square • the long path',(252.418,140.004,1.669),(282.089,139.849,2.402),24),
     (649,'Woburn Square • play lawn',(288.633,156.729,1.608),(293.927,149.215,1.41),27)]:
        camera(i,name,e,t,l)
def build():
    layout(GORDON,'Gordon Square');kiosk();layout(WOBURN,'Woburn Square')
    for i in range(10):F.b(217.461+i*1.081,142.771,-.027,.487,2.97,.036,'qsWhite','Zebra stripe',-.092)
    routes()

