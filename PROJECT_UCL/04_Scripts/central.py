"""PROJECT UCL / teaching ranges around the core. Local metres; inspect 01_Research/wings.md.
All building outlines are real OSM ways, not generated city blocks. Individual elevations and
roofs are interpreted from the Survey of London monograph 19 and the UCL Estates case studies.
"""
import geo,json
from geo import box,mesh,prism,group,beam,cyl,sphere,label
from wings import Face,arched_light,hipped,door,circle
from math import pi,sqrt,cos,sin,hypot,atan2
from pathlib import Path
from random import Random
R=Random(1931)
D=json.loads((Path(__file__).resolve().parents[1]/'02_GIS/campus_context.json').read_text())
B={b['id']:b for b in D['polygons']};P={b['id']:b for b in D['routes']}
DRAFT=False

def line(a,b):
    x,y=a;u,v=b
    return Face((x+u)/2,(y+v)/2,atan2(v-y,u-x)),hypot(v-y,u-x)

def ring(xy):
    xy=list(xy)
    if xy[0]==xy[-1]:xy.pop()
    if sum(x0*y1-x1*y0 for (x0,y0),(x1,y1) in zip(xy,xy[1:]+xy[:1]))<0:xy.reverse()
    return xy

def hall(i,z,m,z0=-.20,xy=None,name=None,zone='10 Central Campus'):
    rec=B[i];xy=ring(xy or rec['xy'])
    group(zone+' / '+(name or rec['name']))
    prism(name or rec['name'],xy,z0,z,m)
    prism('Roof deck',xy,z+.009,z+.125,'lead')
    # All coping is set in from the property line, leaving adjacent buildings distinct.
    for a,b in zip(xy,xy[1:]+xy[:1]):
        g,w=line(a,b)
        if w>.21:g.b(0,-.084,z+.164,w,.206,.251,'granite','Coping')
    return xy

def light(f,u,z,w,h,type='timber',lit=None):
    # For secondary ranges the return is 0.1m deep. Geometry on the back of the reveal
    # is closed by the surveyed wall. Finishes are consistent with the full LOD sash.
    g=f.offset(u);mat='sash' if type=='timber' else ('bronze' if type=='bronze' else 'lead')
    glass=lit or R.choices(('darkglass','glass','glow'),(36,57,7))[0]
    g.b(0,.058,z,w,.098,h,glass,'Recessed light')
    g.b(0,.131,z-h/2,w+.167,.207,.105,'trim' if type=='timber' else 'lead','Sill')
    if type=='timber':
        g.b(0,.109,z+h/2,w+.191,.168,.137,'trim','Lintel')
    for s in (-1,1):g.b(s*(w/2-.018),.123,z,.053,.137,h,mat,'Reveal')
    if type!='blind':
        g.b(0,.127,z+h*.143,w,.043,.044,mat,'Toplight')
        g.b(0,.129,z,.04,.043,h,mat,'Stile')
    if type=='timber':
        for v in (-1,1):g.b(v*.233*w,.131,z,.021,.033,h,'sash','Glazing bar')
        g.b(0,.131,z-h*.222,w,.033,.025,'sash','Glazing bar')

def tier(g,w,n,z,h,frac=.59,frame='timber',skip=()):
    if DRAFT:return
    for i in range(n):
        if i not in skip:light(g,w*((i+.5)/n-.5),z,w/n*frac,h,frame)

def ledge(g,w,z,h=.153,m='trim',proj=.23):
    g.b(0,(proj-.143)/2,z,w+.019,.143+proj,h,m,'String course')

def plant(x,y,z,w=3,d=2,h=1.27,m='lead',a=0):
    g=Face(x,y,a)
    g.b(0,0,z+h*.5,w,d,h,m,'Air handling enclosure')
    g.b(0,0,z+h+.058,w+.217,d+.217,.132,'slate','Standing seam cap')
    for s in (-1,1):
        g.b(0,s*(d*.5+.024),z+h*.5,w*.871,.06,h*.7,'shadow','Louvre throat')
        for i in range(6):g.b(0,s*(d*.5+.067),z+h*(.23+.102*i),w*.93,.086,.046,m,'Louvre blade')
    if w>2.47:
        for s in (-1,1):
            cyl('Vent fan',g.p(w*.232*s,0,z+h+.183),min(d*.35,w*.18),.116,'iron',14)
            cyl('Disc',g.p(w*.232*s,0,z+h+.258),min(d*.30,w*.15),.048,'lead',14)

def barrel(f,width,depth,z,rise,bays=5):
    # Glazed and leaded ridge with a triangular section.
    n=bays
    for side in (-1,1):
        v=[f.p(-width/2,side*depth/2,z),f.p(width/2,side*depth/2,z),f.p(width/2,0,z+rise),f.p(-width/2,0,z+rise)]
        mesh('Ridge light',v,[(0,1,2,3) if side>0 else (3,2,1,0)],'glass')
        for i in range(n+1):
            u=width*(i/n-.5)
            f.rod((u,side*depth/2,z),(u,0,z+rise),.038,'lead',5)
        f.b(0,side*depth/2,z,width+.1,.10,.146,'slate','Upstand')
    f.rod((-width/2,0,z+rise),(width/2,0,z+rise),.072,'lead',6)
    for i in (-1,1):
        h=f.offset(i*width/2,0,i*pi/2)
        h.poly([(-depth/2,z),(depth/2,z),(0,z+rise)],-.04,0,'lead')

def pediment(f,w,z,rise):
    f.poly([(-w*.5,z),(w*.5,z),(0,z+rise)],-.26,.214,'stone','Pediment')
    for s in (-1,1):
        f.poly([(0,z+rise-.16),(s*w*.501,z-.04),(s*w*.526,z+.084),(0,z+rise+.076)],.16,.55,'trim')
        f.poly([(0,z+rise+.057),(s*w*.521,z+.058),(s*w*.538,z+.147),(0,z+rise+.157)],.12,.59,'lead')
    ledge(f,w*1.05,z,.262,'pale',.581)

def inscribe(f,txt,z,size,d=.43,m='soot'):
    label('Dressed inscription',txt,f.p(0,d,z),size,m,rot=(pi/2,0,f.a),extrude=.009)

def kathleen():
    # F.M. Simpson's Gower Place front. The mapped 96 m alignment agrees within
    # a metre with the historic description of a 316-foot main elevation.
    hall(40269405,15.84,'brick')
    f,w=line((-89.08,54.08),(-100.16,-41.53))
    f.b(0,-.093,7.888,w,.336,15.992,'stone','Gower Place front')
    # Central projection, western/eastern pavilions. Each follows the mapped setbacks.
    for a,b in (((-91.49,50.68),(-92.33,43.17)),((-96.79,15.54),(-98.59,-1.84)),((-100.19,-30.61),(-101.02,-38.23))):
        g,ww=line(a,b)
        g.b(0,-.604,7.914,ww,1.36,15.92,'stone','Pavilion')
        for z in (.5,3.24,8.01,13.48,15.636):ledge(g,ww,z,.189)
        if ww<9:
            for z,hh in ((1.51,1.48),(5.6,3.12),(10.49,3.316),(14.552,1.41)):tier(g,ww,2,z,hh,.512)
            for i in (-1,0,1):g.b(i*(ww*.5-.4),.205,8.21,.455,.39,9.66,'trim','Anta')
        else:
            # The distyle porch is between large stone antae, not a second Wilkins portico.
            for s in (-1,1):
                for x in (4.97,7.456):
                    for z,hh in ((1.64,1.47),(5.69,3.25),(10.61,3.25),(14.41,1.39)):
                        light(g,s*x,z,1.51,hh)
                u=s*1.63
                for z,h,r,r2,m in ((3.416,.61,.767,.642,'trim'),(8.085,8.83,.583,.475,'pale'),(12.651,.466,.485,.752,'trim'),(12.979,.18,.848,.82,'pale')):
                    cyl('Tower of the Winds order',g.p(u,.618,z),r,h,m,20,r2)
                g.b(s*3.36,.482,8.02,.73,1.01,9.92,'trim','Anta')
                for j in range(8):
                    g.b(s*(3.11+.242*j),1.66,(8-j)*.19,.285,2.63,(8-j)*.38,'step','Returning flight')
            g.b(0,1.17,1.52,6.0,2.815,3.044,'step','High entrance')
            door(g,0,2.29,3.062,6.72,stairs=False)
            arched_light(g,7.82,10.354,1.511,.212)
            g.b(0,.373,13.69,8.33,1.219,1.22,'stone','Dated frieze')
            pediment(g.offset(0,.899),8.78,14.443,1.745)
            inscribe(g,'VNIV.  COLL.   •   MCMXIII',13.618,.295,.993)
    for a,b in (((-90.53,42.95),(-93.47,15.255)),((-95.83,-1.97),(-98.94,-30.57))):
        h,ww=line(a,b)
        h.b(0,-.089,7.953,ww,.341,15.804,'stone','Main run')
        for z,hh in ((1.55,1.51),(5.66,3.26),(10.61,3.12),(14.55,1.42)):tier(h,ww,8,z,hh,.566)
        for z in (.51,3.23,8.112,13.57,15.719):ledge(h,ww,z,.197,'trim',.218)
        for j in range(8):
            h.rod(((j-3.5)*ww/8,.11,7.768),((j-3.5)*ww/8,.189,7.768),.19,'trim',12)
    back,ww=line((-81.35,-40.31),(-72.35,52.3))
    for z,hh in ((1.9,2.43),(5.697,2.54),(9.78,2.65),(13.835,2.056)):
        tier(back,ww,25,z,hh,.57,'metal')
    for z in (3.67,7.881,11.881,15.64):ledge(back,ww,z,.19,'trim')
    ridge=f.offset(0,-9.06)
    ridge.b(0,0,16.821,91.26,10.97,1.991,'lead','1950s roof extension')
    hipped(ridge.offset(0,5.82),91.73,11.64,17.811,1.12,3.5,'lead')
    for j in range(22):
        u=(j-10.5)*4.044
        light(ridge.offset(u,5.49),0,16.878,2.37,1.44,'metal')
        if j%4==0:
            x,y,_=ridge.p(u,-4.91,18.386);plant(x,y,18.004,2.72,2,1.58,a=f.a)
    for j in range(5):barrel(ridge.offset((j-2)*17.47),9.62,2.32,18.814,.538,8)
    # The copper-clad link recorded in the history of the former Chemistry range.
    link=Face(-72.16,16.941)
    link.b(0,0,7.627,10.31,3.06,2.861,'copper','Elevated link')
    for i in range(6):
        u=(i-2.5)*1.57
        link.rod((u,1.49,7.736),(u,1.601,7.736),.376,'darkglass',16)
        circle(link,u,1.62,7.736,.373,.04,'lead',12)
    barrel(Face(-72.19,16.997),8.348,1.086,9.084,.413,6)
    hall(40269406,14.34,'stone')
    g,w=line((-101.21,-65.4),(-82.11,-65.854))
    for z,h in ((2.11,2.49),(6.552,2.744),(10.69,2.614)):tier(g,w,6,z,h,.583)
    for z in (4.147,8.342,12.704,14.254):ledge(g,w,z,.24)
    for i in range(7):g.b((i-3)*3.138,.106,8.418,.404,.274,8.03,'trim','Pilaster')
    g,w=line((-103.59,-63.47),(-101.292,-41.96))
    # Fronting onto Gower Place to the north.
    g=g.offset(0,0,pi)
    for z,h in ((2.15,2.49),(6.614,2.829),(10.76,2.696)):tier(g,w,6,z,h,.531)
    for z in (4.14,8.34,12.73,14.19):ledge(g,w,z,.249)
    hipped(Face(-92.61,-64.49),17.04,17.61,14.429,2.142,5.11,'lead')
    plant(-90.88,-53.73,16.04,5.5,2.77,1.13)

def physics():
    hall(847530492,16.05,'brick')
    hall(50059491,20.14,'brick',16.09,name='Physics • Ramsay upper level')
    for a,b in [((-62.51,33.33),(-59.82,60.55)),((-43.684,59.9),(-46.4,32.5))]:
        # The exposed long elevations face in opposite directions.
        f,w=line(b,a)
        for z,h in ((2.15,2.56),(6.01,2.51),(9.99,2.351),(13.72,2.316)):tier(f,w,8,z,h,.592)
        for z in (.576,4.132,15.77):ledge(f,w,z,.227)
        if a[0]<-60:
            g=f.offset(-5.09,.228)
            g.b(0,.107,1.993,3.61,.461,4.118,'trim','Gower Court entrance')
            door(g.offset(0,.366),0,2.11,.072,3.10,stairs=False)
    g,w=line((-43.311,89.877),(-62.15,90.557))
    g.b(0,.04,2.328,w,.107,4.718,'stone','Portland stone base')
    for z,h in ((2.36,2.911),(6.557,2.737),(10.49,2.61),(14.308,2.207),(18.194,2.193)):tier(g.offset(0,.111),w,5,z,h,.651,'metal')
    for z in (4.65,15.765,19.805):ledge(g,w,z,.21)
    for j in range(3):barrel(Face(-54.52+j*.88,35.75+10.155*j,pi/2),7.14,4.16,16.142,1.13,8)
    plant(-58.69,77,20.263,3.72,9.924,2.25)
    plant(-48.28,76.861,20.263,4.23,5.11,1.748)
    # Ramsay's neighbour is the double-skin London Centre for Nanotechnology.
    hall(50059831,19.83,'glass')
    for a,b in [((-22.99,89.66),(-43.31,89.88)),((-44.11,68.084),(-23.26,67.94))]:
        f,w=line(a,b)
        for z in (1.78,5.59,9.572,13.451,17.492):tier(f,w,9,z,3.27,.928,'metal')
        for j in range(23):f.b((j-11)*w/23,.375,10.344,.047,.40,18.87,'steel','Outer fins')
        for z in (.72,4.012,7.924,11.892,15.813,19.743):ledge(f,w,z,.112,'steel',.576)
    plant(-33.12,77.406,19.993,11.22,6.537,2.286)
    # Former University Hotel, now Mathematics and Students' Union, brick and mansards.
    hall(40205767,24.609,'redbrick')
    for a,b,n in [((-62.025,92.462),(-89.82,94.483),8),((-89.84,94.47),(-90.43,68.03),8),((-90.43,68.03),(-63.13,66.25),8)]:
        f,w=line(a,b)
        for j in range(7):tier(f,w,n,1.913+3.421*j,2.116,.436,'timber')
        for z in (.631,4.104,19.844,24.454):ledge(f,w,z,.217)
        for j in range(4):
            u=(j-1.5)*w/4
            f.b(u,-2.463,26.593,2.446,1.677,3.723,'redbrick','Dormer')
            for h in (25.697,27.501):light(f.offset(u,-1.61),0,h,1.46,1.32,'timber')
            f.b(u,-2.466,28.491,2.618,1.847,.158,'trim','Dormer cap')
    hipped(Face(-76.33,66.94),24.98,25.451,24.656,5.72,7.72,'slate')
    for x,y in ((-86.3,75.633),(-83.17,87.98),(-67.661,72.92),(-66.93,84.29)):
        box('Stack',(x,y,27.684),(1.86,1.04,6.322),'redbrick')
        box('Cap',(x,y,30.918),(2.11,1.19,.195),'trim')

def eastern_range():
    # The sports volume, side of fly tower and low arcade are intentionally distinct.
    hall(383553353,18.463,'lodgebrick')
    g=Face(-.946,91.113,pi-.007)
    g.b(0,.382,15.772,42.689,.818,5.421,'lodgebrick','Sports volume')
    g.b(0,.043,6.596,41.831,.235,11.584,'darkglass','Curtain wall')
    for z in (.902,4.329,8.081,12.655):ledge(g,41.96,z,.224,'bronze',.35)
    for j in range(12):
        u=(j-5.5)*3.408
        for i in (-1,1):
            g.b(u+i*.855,.201,6.61,.075,.24,11.591,'bronze','Screen')
        hh=g.offset(u,.431)
        for side in (-1,1):
            hh.b(side*1.657,0,5.543,.201,.485,11.088,'trim','Precast pier')
        for i in range(12):
            a=i*pi/12;b=(i+1)*pi/12
            hh.poly([(1.604*cos(a),10.96+1.489*sin(a)),(1.802*cos(a),10.96+1.708*sin(a)),(1.802*cos(b),10.96+1.708*sin(b)),(1.604*cos(b),10.96+1.489*sin(b))],-.208,.223,'trim','Concrete archivolt')
    g.b(0,.476,3.387,14.619,1.427,.42,'navy','Marquee')
    inscribe(g,'BLOOMSBURY THEATRE',3.386,.33,1.205,'sash')
    box('Fly tower',(.16,68.9,21.324),(21.83,17.33,5.768),'lodgebrick')
    box('Tower roof',(.16,68.9,24.285),(22.21,17.62,.224),'lead')
    for x in (-14.88,13.99):plant(x,81.8,18.625,5.162,9.608,1.898)
    g=Face(-.54,55.367)
    for z in (3.186,8.107,13.215):tier(g,13.995,4,z,3.098,.554)
    for z in (.798,5.503,15.873):ledge(g,14,z)
    # Student Centre. Mapped rear frontage is longer; the south-side ground passage
    # below the protruding block is left completely open at eye height.
    hall(681098586,19.504,'stone',z0=4.627)
    prism('Centre • occupied ground floor',[(14.21,55.18),(43.013,55.19),(43.014,88.231),(21.632,88.179),(21.642,71.771),(14.18,71.721)],-.16,4.668,'glass')
    for x in (45.7,49.89,54.291):
        for y in ((57.061,64.14,71.16,77.93,85.72) if x<47 else (74.887,80.721,85.479)):
            cyl('Concrete pier',(x,y,2.367),.27,4.756,'pale',12)
    g=Face(34.172,88.34,pi)
    for k in range(4):
        r=g.offset((k-1.5)*6.31)
        for z in (6.649,10.55,14.365,17.701):
            tier(r,5.644,3,z,2.756 if z<17 else 2.046,.934,'metal')
        r.b(-2.991,.232,11.883,.422,.613,14.538,'trim','Brick pier')
    for z in (4.611,8.531,12.383,16.097,19.46):ledge(g,25.25,z,.242,'trim',.358)
    g=Face(30.815,55.018)
    for j in range(6):
        f=g.offset((j-2.5)*5.36)
        for z in (6.85,10.81,14.76,17.94):
            tier(f,4.936,3,z,3.133 if z<17 else 2.12,.932,'bronze')
        f.b(-2.54,.16,12.057,.235,.516,14.862,'pale','Bay fin')
    for z in (4.82,8.871,12.69,16.64,19.466):ledge(g,32.45,z,.274,'trim',.502)
    for j in range(17):g.b((j-8)*1.667,.09,2.233,.071,.223,4.51,'bronze','Sliding frame')
    for x,y,a,w in ((47.547,63.518,pi/2,16.436),(55.759,79.819,pi/2,14.686),(14.119,63.11,-pi/2,15.627)):
        g=Face(x,y,a)
        for z in (6.69,10.57,14.382,17.799):tier(g,w,6,z,2.71,.737,'metal')
    for row in range(7):
        for col in range(8):
            box('PV array',(22.12+col*2.939,57.09+row*1.867,19.965),(2.823,1.539,.084),'navy',rot=(.179,0,0))
    plant(33.78,80.17,19.726,12.836,5.833,1.87)
    barrel(Face(24.22,76.156,pi/2),10.903,4.57,19.662,1.38,12)
    # The Gordon Street end of the centre is a step higher than its glazed passage.
    for y in (73.472,80.66,86.071):box('Passage grille',(51.428,y,4.588),(7.657,.09,.064),'glow')
    hall(681098584,17.43,'brick')
    for x,y,a,w,n in ((47.536,42.192,-pi/2,29.103,9),(67.384,42.188,pi/2,28.826,9),(57.81,57.933,pi,12.42,4)):
        g=Face(x,y,a)
        for j in range(5):
            z=j*3.398
            ledge(g,w,z+.531,.225)
            tier(g,w,n,z+1.94,2.122,.724,'metal')
    for y in (33.221,52.18):plant(56.32,y,17.58,8.905,4.904,3.03,'brick')

def garden():
    # The ACBE laboratory is below the garden. It must not appear as a building in the garden.
    group('10 Central Campus / Japanese Garden • ACBE roof')
    prism('ACBE roof garden',ring(B[90016554]['xy']),-.198,.689,'step')
    box('South Cloister bridge',(31.34,26.412,.562),(3.383,5.868,.283),'granite')
    for x in (29.819,32.873):
        beam('Handrail',(x,24,1.783),(x,29.087,1.783),.047,'iron')
        for j in range(10):cyl('Baluster',(x,24.116+j*.538,1.187),.028,1.07,'iron',6)
    # Surveyed path centrelines with pale bands and a planted interior.
    for i in (90028608,329148672,681098589,681098590,845163816,845163817,848060325):
        route(i,2.367,'paving',.702+i%6*.001)
    for x,y,w,d in ((28.37,41.883,9.183,12.19),(19.424,40.37,3.132,19.135),(41.46,39.114,9.47,15.367)):
        box('Seat wall',(x,y,.847),(w,d,.368),'granite')
        box('Planting bed',(x,y,1.071),(w-.343,d-.339,.122),'grass')
        for j in range(29):
            xx=x+R.uniform(-.41,.41)*w;yy=y+R.uniform(-.404,.404)*d
            sphere('Shrub',(xx,yy,1.249),(R.uniform(.383,.794),R.uniform(.327,.751),R.uniform(.326,.81)),R.choice(('leaf1','leaf2','leaf3')),8,5)
        for s in (-1,1):
            tree(x+w*.159*s,y+d*.237*s,1.068,.637+R.random()*.216)
        for j in range(4):
            box('Timber seat',(x+.13+j*.022,y+d*.5+.038+j*.115,1.121),(w*.55,.097,.064),'wood')
    for j in range(5):
        box('Garden steps',(35.258,53.764+j*.329,.068*(5-j)),(4.664,.352,.136*(5-j)),'step')
    group('10 Central Campus / Wilkins Terrace')
    prism('Upper deck',ring(P[845163818]['xy']),-.171,.794,'pale')
    box('Lower Refectory',(-17.948,37.249,-.082),(5.047,19.375,.073),'paving')
    for i in range(6):
        box('Stepped seating',(-40.8+i*.869,42.046,.879+.151*(5-i)),(.918,20.028,.31*(6-i)),'trim')
        for j in range(3):box('Bench',(-40.625+i*.869+j*.116,42.019,1.045+.304*(5-i)),(.105,19.415,.075),'wood')
    for j in range(7):
        y=32.731+j*3.17
        for x in (-41.227,-36.106):
            cyl('Pergola',(x,y,2.991),.055,4.422,'lead',8)
        beam('Pergola',(-41.227,y,5.112),(-36.106,y,5.112),.065,'lead')
    for j in range(7):
        x=-41.227+j*.853
        beam('Trellis',(x,32.686,5.118),(x,51.789,5.118),.042,'lead')
        for k in range(3):
            sphere('Vine',(x,34.22+k*6.321+R.random(),5.143),(.664,2.68,.326),'leaf2',7,4)
    for i in range(17):
        f=Face(-31.826,27.921+i*1.457)
        f.b(0,0,.807,18.886,.019,.021,'soot','Movement joint')
    for i in range(6):box('Lower flight',(-20.79+i*.362,38.953,.064*(6-i)),(.395,5.4,.128*(6-i)),'step')
    # Refectory Cloister canopy. Full-height side arcade remains open.
    for idx,xx,yy,w in ((845163819,-15.26,23.15,23.31),(845163820,14.642,24.01,30.51)):
        prism('Covered walk',ring(B[idx]['xy']),4.739,4.927,'lead')
        for i in range(9):cyl('Cloister support',(xx,yy+w*i/8,2.411),.102,4.82,'trim',10)

def tree(x,y,z,s):
    if 'Tilia • 0' in {key[0] for key in geo.DATA}:
        geo.instance('Tilia • %d'%R.randrange(3),(x,y,z),R.random()*2*pi,(s,s,s*.93))
    else:
        cyl('Lime tree',(x,y,z+s*2.97),s*.188,s*5.94,'bark',8,s*.101)
        for i in range(8):
            a=i*2.401;q=(x+cos(a)*1.53*s,y+sin(a)*1.53*s,z+(4.9+i*.44)*s)
            beam('Branch',(x,y,z+3.66*s),q,.106*s,'bark',6,.025*s)
            sphere('Foliage',q,(2.08*s,1.9*s,2.14*s),'leaf'+str(i%3+1),8,5)

def route(i,width,m,level=-.001):
    p=P[i]['xy']
    for j,(a,b) in enumerate(zip(p,p[1:])):
        g,w=line(a,b)
        g.b(0,0,level-.066-.0002*j,w+.098,width,.132,m,'Campus route')
        for s in (-1,1):g.b(0,s*(width*.5-.107),level-.017,w+.02,.18,.068,'granite','Edge')

def routes():
    group('10 Central Campus / Public realm')
    box('North side yards',(-91.712,18.581,-.141),(19.55,165.218,.234),'sidewalk')
    box('South side yards',(159.035,17.009,-.139),(154.14,161.08,.229),'sidewalk')
    box('Gordon apron',(-1.54,94.82,-.141),(205.62,25.61,.229),'sidewalk')
    for i in (4059306,1415942083,558255409):route(i,7.184,'asphalt',-.009)
    route(4059307,6.04,'asphalt',-.009)
    for i in (30345831,90025627,90025628,1182205019,1182205021):route(i,3.192,'paving',-.0038)
    for i in (354041364,970317674,354041372,138545790):
        if i in P:route(i,2.486,'paving',-.0018)
    for i in (849005549,878165843,849005543):
        prism('Pedestrian court',ring(P[i]['xy']),-.109,.008,'paving')
    for i in (329149452,55567825,1536253976):route(i,2.89,'paving',.016)
    for i in (4059306,4059307,4253295):
        for p,q in zip(P[i]['xy'],P[i]['xy'][1:]):
            g,w=line(p,q)
            if w<11:continue
            for j in range(max(1,int(w/18))):
                x,y,_=g.p(w*((j+.5)/max(1,int(w/18))-.5),(-1 if j%2 else 1)*(4.85 if i==4059306 else 3.81),0)
                cyl('Street standard',(x,y,2.985),.07,6.11,'iron',8,.042)
                sphere('Luminaire',(x,y,6.066),(.247,.175,.074),'glow',8,5)
    # The service roads use overlapping footway and vehicular centre lines in OSM.
    for x,y in [(-80.32,97.244),(-53.78,96.888),(-28.53,95.159),(-16.88,94.62),(19.168,93.051),(42.419,92.886),(66.391,91.534)]:
        tree(x,y,.015,R.uniform(.68,.86))

def south():
    # A corridor from Gower Street to the South Quadrangle on the northern flank
    # is kept free under the labs. The actual gates remain under the upper storeys.
    hall(27702997,15.864,'brick',z0=4.666)
    body=ring(B[27702997]['xy']);body=[(max(80.56,x),y) for x,y in body]
    prism('Lower Anatomy',body,-.2,4.668,'brick')
    g,w=line((76.05,-65.371),(120.644,-65.737))
    g.b(0,-.176,10.248,w,.511,11.236,'stone','Anatomy upper levels')
    g.b(2.26,-.178,2.321,w-4.516,.516,4.698,'stone','Anatomy lower levels')
    g.b(-w/2+2.223,.126,4.753,4.52,.605,.645,'trim','South Gate')

    for z,hh in [(2.28,2.648),(7.546,3.194),(12.038,2.48)]:
        tier(g.offset(0,.119),w,13,z,hh,.544,'timber',(0,6) if z<3 else (6,))
    for z in (4.822,5.379,9.925,14.719,15.638):ledge(g,w,z,.247)
    for i in range(14):g.b((i-6.5)*w/13,.205,12.374,.36,.332,4.674,'trim','Pilaster')
    door(g.offset(0,.381),0,2.624,.143,4.073,stairs=False)
    g.b(0,.431,4.912,3.834,.64,.631,'trim','Carved panel')
    inscribe(g,'ANATOMY',4.917,.358,.761)
    arched_light(g,5.558,8.436,1.33,.159)
    for s in (-1,1):g.b(s*2.187,.298,10.162,.604,.657,9.842,'pale','Pier')
    pediment(g.offset(0,.373),7.48,15.661,1.60)
    hipped(Face(99.071,-64.716),40.777,14.958,15.964,3.405,5.6,'lead')
    box('Dissecting range',(85.71,-38.23,16.776),(16.76,17.061,1.81),'granite')
    plant(85.566,-38.335,17.683,8.219,10.834,2.413)
    for k in range(9):
        a=(k-4)*.269
        f=Face(85.257,-30.457,pi+a).offset(0,3.123)
        f.b(0,0,13.652,.866,.137,5.021,'brass','Curved plant screen')
        for j in range(5):f.b(-.284+j*.139,.077,13.713,.035,.076,4.686,'lead','Perforation rib')
    hall(27702973,21.924,'stone')
    # The OSM feature also includes the continuation of the Roberts frontage.
    for x,y,ang,w,n in ((158.116,-65.922,-.005,75.021,21),(214.705,-66.237,-.006,38.467,9)):
        g=Face(x,y,ang)
        for j in range(6):
            tier(g.offset(0,.22),w,n,1.946+j*3.611,2.31,.618,'metal')
        for z in (.286,3.821,4.165,21.452,21.877):ledge(g,w,z,.186,'trim',.381)
        for j in range(11):g.b(0,.083,.383+j*.323,w,.162,.285,'stone','Rustication')
        g.b(0,-6.45,23.268,w-.965,8.68,2.676,'lead','Mansard attic')
        tier(g.offset(0,-2.108),w-.983,n,23.146,1.582,.621,'metal')
        hipped(g.offset(0,-1.56),w-1.088,10.267,24.588,1.847,3.693,'lead')
        back=g.offset(0,-14.483,pi)
        for j in range(6):tier(back,w,n,1.886+j*3.622,2.174,.61,'metal')
    f=Face(170.806,-67.301)
    f.b(0,0,11.003,7.29,.377,21.939,'stone','Projecting bay')
    for j in range(1,6):tier(f.offset(0,.271),6.793,2,1.962+3.616*j,2.354,.708,'metal')
    f.b(0,.413,3.87,7.42,1.237,.388,'trim','Porch')
    for k in (-1,1):f.b(k*2.79,.592,1.913,.475,.74,3.869,'trim','Porch pier')
    door(f.offset(0,.248),0,3.232,.067,3.20,stairs=False)
    inscribe(f,'DARWIN',3.886,.283,1.036)
    # The Medical Sciences range framing South Quad and the Malet Place passage.
    hall(27703147,16.746,'brick',z0=4.432)
    # Ground volumes either side of the through route.
    box('North ground floor',(102.05,-28.506,2.169),(12.813,39.67,4.552),'brick')
    box('South ground floor',(102.04,10.693,2.15),(14.024,30.527,4.59),'brick')
    f=Face(95.031,-10.591,-pi/2)
    for z,h in ((2.177,2.38),(6.224,2.584),(10.483,2.622),(14.404,2.436)):
        tier(f.offset(0,.093),74.778,21,z,h,.598,'timber',(9,) if z<4 else ())
    for z in (4.289,8.318,12.549,16.478):ledge(f,74.6,z,.203)
    entrance=Face(94.786,-6.598,-pi/2)
    entrance.b(0,.105,4.688,6.57,.931,.513,'trim','Architrave')
    arched_light(entrance,5.219,11.966,2.041,.314)
    for s in (-1,1):entrance.b(s*2.708,.336,8.39,.547,.886,16.797,'trim','Portal')

    hipped(Face(95.446,-10.674,-pi/2),73.292,13.02,16.898,2.967,2.3,'lead')
    for i in range(4):barrel(Face(102.08,-37.85+17.971*i,pi/2),10.092,2.709,19.427,1.108,8)
    hall(27703112,14.2,'pale')
    for f,w in ((Face(81.733,5.041),16.552),(Face(73.311,16.239,-pi/2),22.018)):
        for z in (1.896,5.258,8.808,12.007):tier(f,w,round(w/3.908),z,2.27,.78,'metal')
        ledge(f,w,13.953,.394,'step',.709)
    plant(82.096,30.054,14.376,5.93,7.52,2.345)
    hall(875290551,16.684,'brick')
    hipped(Face(94.196,40.796,-pi/2),25.674,18.891,16.854,3.591,1.53,'lead')
    f=Face(94.939,40.812,-pi/2)
    for z in (2.33,6.684,10.921,14.557):tier(f,26.584,7,z,2.529,.618)
    pediment(f.offset(0,2.42),9.13,16.351,2.791)
    for i,name,front in ((27703085,'Petrie Museum',(127.448,-11.594,17.369,13.490,5)),(849005554,'DMS Watson',(151.482,-11.881,30.457,18.20,9))):
        x,y,w,h,n=front;hall(i,h,'brick');f=Face(x,y,pi-.011)
        for z in range(4 if n==5 else 5):tier(f,w,n,1.771+z*(3.26 if n==5 else 3.58),2.184,.612,'metal')
        for z in (3.357,h-.315):ledge(f,w,z,.211)
        if n==5:hipped(Face(119.288,-27.058,-pi/2),27.674,14.799,h+.163,2.593,1.925,'lead')
        else:
            for j in range(3):plant(x-9.3+j*9.38,-28.862,h+.16,5.13,16.03,1.728)

def roofs():
    # Subordinate roof forms. Centres are kept out of the main walking routes.
    for s in (-1,1):
        group('03 Wilkins / '+('North' if s<0 else 'South')+' Cloister')
        yy=14.865 if s<0 else 15.221
        for i in range(3):
            x=s*(19.328+11.284*i)
            g=Face(x,yy)
            g.b(0,0,14.964,6.237,1.814,.32,'lead','Lantern curb')
            barrel(g,6.119,1.678,15.068,.516,7)
        group('05 Gower / '+('North-West Wing' if s<0 else 'Chadwick Building'))
        yy=-56.913 if s<0 else -56.751
        for u in (28.438,40.008,55.37,69.208):
            g=Face(s*u,yy-1.309)
            g.b(0,0,14.68,3.861,1.497,.274,'lead','Rooflight curb')
            barrel(g,3.669,1.389,14.787,.394,5)
        for i in range(6):
            x=s*(23.334+9.913*i)
            for y in (yy+4.67,yy-4.226):
                cyl('Flue',(x,y,14.263),.172,1.066,'lead',10)
                cyl('Cover',(x,y,14.789),.271,.123,'slate',10,.17)
        group('03 Wilkins / '+('North' if s<0 else 'South')+' Junction')
        plant(s*56.113,14.628,14.381,4.678,4.271,1.464)
    group('06 Main Library / Donaldson range')
    for s in (-1,1):
        for j in range(3):barrel(Face(9.488*s,29.538+9.942*j,pi/2),6.662,2.238,12.962,.717,7)
    barrel(Face(0,40.219,pi/2),20.482,2.881,18.161,.705,17)

def build(draft=False):
    global DRAFT
    DRAFT=draft;R.seed(1931)
    routes();kathleen();physics();eastern_range();garden();south();roofs();south_walk();malet_end()

def south_walk():
    """Interpretive open-gate configuration, not a statement of public access."""
    group('10 Central Campus / South Gate • 1923')
    g=Face(78.189,-65.433)
    for s in (-1,1):
        g.b(s*1.74,-.063,2.274,1.174,.606,4.59,'stone','Gateway pier')
        for j in range(12):
            g.b(s*1.812,.221,j*.363+.189,1.063,.265,.342,'stone','Rusticated jamb')
        for k in range(3):
            g.b(s*(.995+k*.104),.239+.052*k,1.962,.12,.251,3.926,'trim','Moulded architrave')
            g.b(0,.237+.052*k,3.641+.113*k,2.106+.205*k,.261,.129,'trim','Moulded lintel')
        g.b(s*1.102,.325,.181,.375,.372,.392,'granite','Plinth')
        # Pinned door leaves with bronze studs and opposed arcs, shown open along jambs.
        # Leaves are opened through a right angle.
        # Each leaf lies along the passage rather than across it.
        p=Face(78.189+s*.958,-64.923,-s*pi/2)
        for du in (-.441,.441):p.b(du,0,1.263,.105,.10,2.51,'door','Door stile')
        for k in range(4):p.b(0,0,.072+k*.762,.904,.103,.134,'door','Transom')
        for row in range(3):
            z=.453+row*.766
            for i in range(11):p.b((i-5)*.067,-.042,z,.011,.021,.612,'iron','Mesh grille')
            for q in (-1,1):
                for j in range(9):
                    a=pi*j/9;b=pi*(j+1)/9
                    p.rod((q*(.361-.244*sin(a)),.018,z+.296*cos(a)),(q*(.361-.244*sin(b)),.018,z+.296*cos(b)),.033,'wood',5)
                for zz in (z-.292,z,z+.29):p.rod((q*.436,.042,zz),(q*.436,.089,zz),.026,'brass',8)
        for j in range(9):
            x=(j-4)*.105
            p.rod((x,0,2.435),(x,0,2.602),.054,'brass',5,.003)
    for j in range(4):
        u=(j-1.5)*.443
        for sign in (-1,1):g.rod((u-sign*.211,.178,2.99),(u+sign*.211,.178,3.613),.048,'trim',7)
        g.rod((u,.17,3.306),(u,.237,3.306),.089,'trim',10)
        circle(g,u,.254,3.306,.047,.012,'soot',12)
    g.b(0,.091,2.912,1.942,.472,.16,'trim','Fanlight rail')
    g.b(0,.046,4.257,2.703,.56,.707,'stone','Inscribed frieze')
    inscribe(g,'VNIV : LOND : VNIV : COLL',4.369,.151,.336)
    inscribe(g,'SOVTH  GATE   MCMXXIII',4.134,.158,.336)
    # Route interiors have no survey. Restrained exposed beam and luminaire pass.
    for a,b,width,n,name in [((78.18,-65.25),(78.18,-27.72),4.22,10,'South Gate range'),((94.89,-6.59),(108.813,-6.59),3.95,5,'Malet passage')]:
        group('10 Central Campus / '+name)
        f,w=line(a,b);z=4.42 if n==5 else 4.632
        f.b(0,0,z-.069,w,width,.119,'granite','Soffit')
        for k in (-1,1):
            f.b(0,k*(width/2-.029),.237,w,.102,.435,'step','Skirting')
            f.b(0,k*(width/2-.029),z-.427,w,.138,.152,'trim','Cornice')
            f.rod((-w/2,k*(width/2-.118),z-.312),(w/2,k*(width/2-.118),z-.312),.045,'iron',6)
        for j in range(n):
            u=((j+.5)/n-.5)*w
            f.b(u,0,z-.183,.222,width,.318,'stone','Cross beam')
            f.b(u,0,z-.368,.299,1.616,.099,'lead','Housing')
            f.b(u,0,z-.448,.231,1.538,.072,'glow','Diffuser')
            for k in (-1,1):f.b(u,k*(width/2-.015),z*.485,.294,.186,z*.966,'stone','Pier')
            if n==10 and j>4:
                f.b(u,-width/2-.136,2.197,w/n,.187,4.546,'brick','Side wall')
            if j in (1,n-2):
                for s in (-1,1):
                    p=f.offset(u+.86,s*(width/2-.163),-s*pi/2)
                    p.b(0,.07,1.565,.864,.075,.427,'navy','Campus sign')
                    inscribe(p,'Malet Place' if n==5 else 'South Quad',1.566,.111,.111,'sash')
        for i in range(round(w/.654)):
            f.b(w/2-i*.654,0,.021,.012,width,.014,'granite','Paving seam')
    # South Quadrangle / central double stair and arched crown.
    group('10 Central Campus / Medical Sciences Building')
    g=Face(94.761,-6.587,-pi/2)
    g.b(0,1.305,4.359,5.562,4.267,.516,'step','Raised entrance')
    for k in (-1,1):
        g.b(k*2.33,1.254,2.121,.603,4.419,4.264,'stone','Tunnel pier')
        for j in range(25):
            x=2.772+.288*j;h=4.612*(25-j)/25
            t=1.61+.777*(1-cos(j*.063))
            g.b(k*x,t,h/2,.302,2.347,h,'step','Side flight')
            for m in (1,-1):
                g.b(k*x,t+1.097*m,h+.352,.298,.239,.814,'stone','Raked parapet')
                g.b(k*x,t+1.097*m,h+.774,.312,.312,.097,'trim','Handrail')
        g.b(k*2.618,3.337,4.988,.38,.353,1.071,'stone','Pier')
    for k in range(16):g.b((k-7.5)*.312,3.341,5.064,.041,.043,.938,'iron','Railing')
    g.b(0,3.335,5.584,5.479,.104,.111,'iron','Top rail')
    g.b(0,3.391,4.219,4.248,.067,.431,'navy','Wayfinding')
    inscribe(g,'MALET  PLACE',4.229,.188,3.443,'sash')
    for j in range(16):
        a=pi*j/16;b=pi*(j+1)/16
        g.poly([(3.395*cos(a),16.231),(3.395*cos(a),16.24+2.316*sin(a)),(3.395*cos(b),16.24+2.316*sin(b)),(3.395*cos(b),16.231)],-.14,.496,'stone','Curved pediment')
        g.poly([(3.424*cos(a),16.24+2.32*sin(a)),(3.552*cos(a),16.24+2.494*sin(a)),(3.552*cos(b),16.24+2.494*sin(b)),(3.424*cos(b),16.24+2.32*sin(b))],.32,.746,'trim','Raking cornice')
    arched_light(g,13.215,15.053,1.717,.693)
    for u in (-4.14,4.175,-12.172,12.247):
        g.rod((u,.21,.22),(u,.21,15.857),.061,'lead',8)
    group('10 Central Campus / Malet Place • pavement')
    for y in (-10.72,-2.916):
        for j in range(68):box('Kerb',(112+j*1.039,y,.022),(1.025,.237,.079),'step')
        for i in range(8):
            x=115.617+i*6.862
            cyl('Bollard',(x,y,.476),.079,.869,'iron',8)
            cyl('Reflector',(x,y,.775),.082,.094,'sash',8)
            if i%2==0:tree(x+1.53,y+.18,.019,.548)
    # Exterior metal stair at the north end of the Petrie frontage.
    for j in range(19):
        box('Fire stairs',(119.288+j*.264,-10.734,.155*(j+1)),(.272,1.062,.069),'lead')
        for s in (-1,1):
            if j%2==0:cyl('Guard post',(119.288+j*.264,-10.734+s*.513,.154*(j+1)+.473),.025,.951,'iron',6)
    for s in (-1,1):beam('Handrail',(119.288,-10.734+s*.513,1.124),(124.052,-10.734+s*.513,3.895),.033,'iron',7)

def malet_end():
    """Malet Place, south exit. OSM perimeter in plan, inferred heights above pavement."""
    from lodges import lamp,fence
    def facade(a,b,n,step,lights,skin='lead',ribs=False,brow=False):
        # Continuous light strips. Split floor lines and separate piers keep depth in oblique views.
        g,w=line(a,b)
        for j in range(n):
            h=step*(.77 if not ribs else .62)
            z=step*(j+.503)
            g.b(0,.055,z,w-.224,.121,h,'glass' if j%3 else 'darkglass','Ribbon light')
            g.b(0,.146,z+h/2,w-.136,.13,.085,skin,'Window head')
            g.b(0,.148,z-h/2,w-.136,.177,.126,skin,'Sill')
            if not DRAFT:
                g.b(0,.143,z+h*.206,w-.218,.072,.056,'iron','Transom')
                for k in range(1,lights,4):
                    if (j+k)%3==1:continue
                    g.b(w*((k+.5)/lights-.5),.131,z,w/lights-.146,.031,h-.096,
                        'glow' if (j+k)%7==0 else 'darkglass','Vision panel')
        for k in range(lights+1):
            u=(k/lights-.5)*(w-.134)
            g.b(u,.166,n*step*.5,.083,.129,n*step-.094,'iron','Mullion')
            if ribs and k%2==0:g.b(u,.231,n*step*.55,.291,.444,n*step*.889,'stone','Projecting rib')
        if brow:
            for i in range(45):
                g.b(0,.968,4.357+i*.329,w+.232,.296,.115,'terracotta','Sun blade')
            for i in range(9):
                u=(i/8-.5)*w
                g.b(u,.792,11.577,.094,.178,14.947,'iron','Louvre frame')
                for z in (4.253,11.512,18.876):g.b(u,.508,z,.104,1.138,.123,'iron','Outrigger')
        return g,w
    def distant(g,w,n,z,h,frac=.52):
        # The whole body remains solid behind the metal/sash inserts.
        if DRAFT:return
        for j in range(n):
            x=((j+.5)/n-.5)*w;d=w/n*frac
            g.b(x,.075,z,d,.159,h,'darkglass' if j%4==0 else 'glass','Window')
            g.b(x,.158,z-h/2,d+.144,.197,.104,'trim','Sill')
            g.b(x,.167,z,.052,.047,h,'sash','Stile')
            g.b(x,.166,z+.125*h,d,.054,.053,'sash','Sash')
    # Grimshaw, 2002–04. Glazed stair spine projects 2.4 m into the Malet frontage.
    hall(27703019,31.044,'stone')
    for a,b,k in [((181.66,-12.15),(171.76,-12.06),6),((189.43,-9.67),(181.69,-9.60),5),
                  ((199.69,-11.97),(189.4,-11.88),7),((171.76,-12.06),(171.38,-45.50),22),
                  ((171.38,-45.50),(199.31,-45.76),18),((199.31,-45.76),(199.69,-11.97),22)]:
        facade(a,b,8,3.842,k,'steel')
    for j in range(8):
        z=3.842*j
        # Eight landings and exposed steel flights behind the mesh face.
        box('Landing',(200.787,-14.38,z+.141),(2.24,4.68,.225),'steel')
        for s in (-1,1):
            x=200.78+s*.525;rise=0 if s<0 else 1.921
            for u in (-.432,.432):
                beam('Steel stringer',(x+u,-14.38+s*1.985,z+.188+rise),(x+u,-14.38-s*1.985,z+2.109+rise),.068,'iron',6)
            for k in range(11):
                box('Tread',(x,-14.38+s*(1.78-k*.356),z+.213+.174*k+rise),(.972,.363,.065),'steel')
        box('Half landing',(200.787,-12.388,z+2.047),(2.24,.669,.132),'steel')
    for y in (-16.68,-12.076):
        for x in (199.803,201.804):box('Stair frame',(x,y,15.422),(.178,.178,30.844),'iron')
    for k in range(24):box('Stair screen',(201.915,-16.626+k*.195,15.422),(.046,.046,30.844),'steel')
    g=Face(176.692,-12.059,pi)
    g.b(0,.378,3.248,8.88,.299,.634,'iron','Fascia')
    inscribe(g,'INSTITUTE OF MAKING',3.252,.337,.546,'inkwhite')
    for x in (177.42,193.58):plant(x,-31.23,31.186,5.2,8.54,2.791)
    # Corfiato's tower. Later five-storey Grimshaw wing directly fronts Torrington Place.
    hall(802236338,38.975,'stock')
    for a,b,k in [((221.17,-12.18),(204.12,-12.10),10),((204.12,-12.10),(203.65,-54.23),26),
                  ((203.65,-54.23),(220.64,-54.31),10),((220.64,-54.31),(221.17,-12.18),26)]:
        facade(a,b,11,3.498,k,'steel',True)
    plant(211.42,-35.81,39.134,8.732,13.47,3.24,'stock')
    hall(802236339,19.443,'terracotta')
    g,w=facade((236.94,-12.37),(221.17,-12.18),5,3.832,10)
    g.b(3.419,.576,3.894,7.221,1.822,.274,'iron','Canopy')
    g.b(3.436,.269,3.344,6.128,.111,.655,'navy','Entrance plaque')
    inscribe(g.offset(3.436),'UCL ENGINEERING',3.342,.323,.357,'sash')
    facade((236.48,-44.21),(236.94,-12.37),5,3.832,19,brow=True)
    facade((220.71,-44.01),(236.48,-44.21),5,3.832,9)
    # Historic university houses on the opposite side. The parapet conceals low-pitched roofs.
    for j,(idx,n,h) in enumerate(((591527747,12,14.728),(591527748,3,14.932),(591527749,5,14.824))):
        p=hall(idx,h,'stock',name='Malet Place • houses %d'%(j+1))
        g,w=line(p[0],p[{0:2,1:1,2:3}[j]])
        faces=[(g,w,n)]
        if j==2:faces.append((*line(p[3],p[4]),4))
        for g,w,k in faces:
            g.b(0,.043,1.918,w,.101,3.828,'pale','Stucco')
            for z in (.283,3.792,10.991,11.186,h-.104):ledge(g,w,z,.188,'trim' if z<h-.3 else 'lead',.197)
            for z,d in ((1.884,2.125),(5.773,2.547),(9.347,1.972),(12.882,1.735)):
                tier(g.offset(0,.091),w,k,z,d,.452)
            if j==2:
                g.b(0,.454,3.903,w,.85,.128,'slate','Balcony')
                g.b(0,.839,4.901,w,.063,.059,'iron','Rail')
                for i in range(k*12):g.b((i/(k*12)-.5)*w,.838,4.39,.026,.037,1.019,'iron','Baluster')
        f,w,_=faces[0]
        hipped(f.offset(0,-.226),w-.296,8.03,h+.12,1.185,1.627,'lead')
        for k in range(max(1,n//3)):
            u=((k+.5)/max(1,n//3)-.5)*w
            f.b(u,-5.444,h+1.014,.833,2.036,2.021,'stock','Chimney')
            for t in (-.61,0,.61):cyl('Pot',f.p(u,-5.444+t,h+2.263),.159,.56,'terracotta',8,.138)
    # Former Dillons. Recorded eight-bay red-brick front, round corner towers, shopfronts.
    hall(90261098,16.431,'redbrick')
    for a,b,n in [((256.93,-15.98),(255.54,-65.31),8),((269.79,-14.48),(258.52,-14.07),3)]:
        f,w=line(a,b);d=w/n
        for j in range(n):
            g=f.offset((j+.5)*d-w/2)
            g.b(0,.086,2.087,d-.258,.182,3.674,'darkglass','Shop window')
            g.b(0,.217,3.883,d-.04,.271,.69,'navy','Shop fascia')
            if j==n//2:inscribe(g,'WATERSTONES',3.899,.35,.369,'inkwhite')
            if 0<j<n-1:
                g.b(0,.243,7.235,d*.637,.542,6.043,'terracotta','Bay window')
                g=g.offset(0,.526)
            for z in (5.897,8.931,12.059,14.965):distant(g,d*.933,3,z,2.068,.736)
            if 0<j<n-1:
                g.poly([(-d*.371,16.4),(d*.371,16.4),(0,18.785)],-.72,.309,'redbrick','Gable')
                for s in (-1,1):g.rod((s*d*.402,.309,16.296),(0,.309,18.905),.112,'trim',6)
        for z in (4.322,10.521,13.462,16.197):ledge(f,w,z,.184,'trim',.882)
    for x,y in ((256.819,-14.295),(256.285,-66.69),(271.402,-14.618)):
        cyl('Corner turret',(x,y,16.774),1.824,3.827,'redbrick',18)
        for z in (16.213,18.411):cyl('Terracotta band',(x,y,z),1.928,.29,'trim',18)
        cyl('Conical roof',(x,y,21.053),2.043,5.081,'slate',18,.138)
        cyl('Finial',(x,y,23.714),.074,1.44,'iron',8)
    hall(28032242,19.076,'stock')
    for a,b,k in [((262.5,8.41),(314.1,8.56),25),((259.37,40.72),(259.38,10.64),15)]:
        g,w=line(a,b)
        for j in range(5):
            distant(g,w,k,1.989+j*3.709,2.351,.662)
            ledge(g,w,j*3.709+.377,.24,'stone')
        ledge(g,w,18.883,.391,'trim',.571)
    group('10 Central Campus / Torrington Place • South entrance')
    box('Street apron',(275.4,-14.188,-.14),(79.16,112.243,.215),'sidewalk')
    for a,b in [((243.1,-76.098),(246.124,15.01)),((246.124,15.01),(247.326,31.992)),((245.478,-5.662),(293.568,-5.668))]:
        g,w=line(a,b)
        g.b(0,0,-.081 if b[0]<250 else -.083,w+.134,8.613,.143,'asphalt','Street')
        for s in (-1,1):g.b(0,s*4.334,-.002,w,.164,.099,'step','Kerb')
    for y in (-10.913,-4.249):
        x=235.239
        box('Gate standard',(x,y,1.548),(.373,.371,3.096),'iron')
        for z in (.239,2.86,3.112):box('Post collar',(x,y,z),(.511,.501,.123),'lead')
        lamp(x,y,3.912)
        fence((x,y),(x-3.262,y),2.851,True,False)
        fence((x,y),(x,-12.369 if y<-8 else -2.87),2.94,False,False)
    for x,y,s in ((197.804,-4.317,.638),(215.214,-10.876,.619),(240.362,-17.833,.864),(253.623,1.28,1.08),(255.746,5.44,.808),(265.141,-10.906,.843)):
        tree(x,y,.014,s)
