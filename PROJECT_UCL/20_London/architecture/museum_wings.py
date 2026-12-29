"""Mapped background ranges, Montague Place and south court, north/south halls."""
from museum_parts import *
import museum_north as north,museum_south as south
from shapely.ops import unary_union
from museum_court import S,N,E,F
from math import dist
def background():
    g.group(P+'07 / Outer galleries • OSM building parts')
    f=M
    # Intersect building parts with the inverse of the three public halls.
    carve=unary_union([rectangle(-E-.73,-S-.431,E+.73,N+.431),rectangle(-14.061,45.63,14.061,112.512),
                rectangle(-14.603,-72.7,14.603,-51.024),rectangle(-18.457,-66.447,-6.787,-56.91),
                rectangle(-52.324,-104.1,51.151,-71.327),rectangle(-58.91,108.722,58.585,116.)])
    parts=(1389773608,1389773609,1389773610,1389773613,1389773614,1389773615,1389773617,
           *range(1390409113,1390409120),*range(1390420033,1390420041))
    for i in parts:
        if i not in W or i==1390420037:continue
        p=poly(i).difference(carve).buffer(0)
        h={1389773617:22.492,1389773614:19.238,1389773615:19.42}.get(i,float(W[i].get('height',18.)))
        extrude(f,'Mapped wing '+str(i),p,-.14,h,'bmFossil' if i not in (1389773613,1390409119)else 'bmGrey')
        extrude(f,'Lead',p,h,h+.113,'bmZinc')
    for x,y,w,d,z in ((0,63.511,28.641,34.84,19.253),(0,95.346,28.268,26.617,22.573),(-.316,-61.128,29.816,20.486,19.446),(-14.275,-61.234,8.324,11.68,19.429)):
        f.b(x,y,z-.333,w,d,.657,'bmGrit','Upper volume')
        f.b(x,y,z+.077,w,d,.182,'bmZinc','Flashing')
    f.b(0,86.576,22.696,28.063,10.653,1.021,'bmGrey','North stair lightwell')
    # Opaque upper realms are sealed across the ends of the walk-through sections.
    f.b(0,81.474,16.71,28.023,.284,8.79,'bmAsh','Party wall')
    f.b(0,-71.128,17.921,29.24,.607,3.169,'bmFossil','South attic')
    f.b(-.27,107.618,15.591,30.134,.219,11.686,'bmLime','North attic')
    for v in(-1,1):
        f.b(v*13.481,95.163,10.926,1.19,26.717,21.884,'bmFossil','Return')
        f.b(v*14.199,63.265,11.852,.431,33.028,12.481,'bmFossil','Gallery return')
    for x,y,z,nx,ny in ((-43.338,-45.166,19.399,2,12),(43.342,-45.168,19.427,2,12),
                          (-30.387,-61.565,19.568,16,1),(-36.661,56.971,19.431,20,1),
                          (-12.008,66.154,19.511,7,2),(-56.316,97.171,22.606,28,1)):
        for i in range(nx):
            for j in range(ny):f.place('BM • rooflight',x+(i-.5 if nx==2 else i)*3.861,y+j*7.36,z)
    for v in(-1,1):
        q=f.sub(51.563*v,-1.768,0,v*pi/2)
        for j in range(16):
            a=(j-7.5)*5.493
            for h in (2.368,10.697):
                q.b(a,-.215,h+2.372,2.681,.476,4.714,'bmGrit','Surround')
                q.b(a,-.49,h+2.372,2.245,.165,4.246,'bmPort','Glass')
                for sign in (-1,1):q.b(a+sign*.691,-.581,h+2.372,.079,.098,4.253,'bmBone','Mullion')
                for u in range(4):q.b(a,-.581,h+.761+u*1.077,2.211,.085,.052,'bmBone','Rail')
        q.b(0,-.117,18.461,92.428,.575,.42,'bmShell','Line')
    # Western pavilions: alternating strips of kiln-formed glass and dressed Portland stone.
    g.group(P+'08 / Montague Place • WCEC')
    for q,w in ((f.sub(-61.037,111.342,0,pi),24.199),(f.sub(-95.199,69.186,0,-pi/2),41.876)):
        q.b(w*.5,.242,10.071,w,.633,20.146,'bmCloud','Backing')
        for k in range(6):
            z=.717+k*3.173
            q.b(w*.5,-.147,z+.743,w,.244,1.416,'bmSlate','Monitor')
            q.b(w*.5,-.322,z+2.221,w,.244,1.604,'bmHaze','Kiln glass')
            q.b(w*.5,-.468,z+1.369,w,.427,.124,'bmSeal','Rail')
            for u in range(13):q.b(w*.5,-.484,z+1.544+.11*u,w,.042,.024,'bmGrey','Fluting')
        for j in range(1+round(w/6.1)):
            x=w*j/round(w/6.1);q.b(x,-.644,10.102,.669,.88,20.24,'bmCream','Stone joint')
def flags(f,x,X,y,Y,w=1.298,d=.83,top=.074):
    r=Random(1906);n=round((Y-y)/d);m=round((X-x)/w);d=(Y-y)/n;w=(X-x)/m
    f.b((x+X)*.5,(y+Y)*.5,top-.131,X-x,Y-y,.239,'bmWeep','Bedding')
    for j in range(n):
        for k in range(m+int(j%2)):
            a=max(x,x+(k-.5*(j%2))*w);b=min(X,x+(k+1-.5*(j%2))*w)
            f.b((a+b)*.5,y+(j+.5)*d,top-.036+r.uniform(-.00074,.00074),b-a-.009,d-.008,.071,
                r.choices(('bmGrit','bmBone','bmFossil','bmGrey'),(63,12,16,9))[0],'York paving')
def street():
    f=M;g.group(P+'09 / Montague Place')
    # Extend the old street only at the museum frontage. The existing Malet curve stays intact.
    flags(f,-59.786,58.722,108.873,119.237,1.692,1.221)
    q=f.sub(-59.735,119.074,0,.057)
    flags(q,0,59.981,-3.381,6.014,1.289,.863,.078)
    flags(f,.027,79.911,116.913,125.498,1.395,.844,.079)
    for p in ((-59.08,117.127),(-53.432,117.2),(-8.746,117.74),(9.103,117.771),(50.006,117.914)):
        q=f.sub(*p,D);south.lantern(q,False)
    for p in ((-43.685,115.982),(39.21,116.701),(12.707,111.397)):
        q=f.sub(*p,D,pi)
        for v in(-1,1):q.b(1.226*v,0,.237,.136,.516,.476,'bmBronze','Bench support')
        for i in range(5):
            q.b(0,.105*(i-2),.487,2.972,.096,.059,'bmUmber','Seat')
            q.b(0,.238,.582+.084*i,2.972,.068,.077,'bmSeat','Back')
        for v in(-1,1):q.b(v*1.161,.214,.709,.078,.091,.487,'bmBlack','Support')
    for a,b in [((-59.67,122.431),(-.19,125.423)),((-.19,125.423),(79.526,125.127))]:
        f.wall(*a,*b,-.034,.098,.252,'bmGranite','Kerb')
        for j in range(2):f.wall(a[0],a[1]+.251+.178*j,b[0],b[1]+.251+.178*j,.011,.024,.063,'ochre','Double yellow')
    # Bollards and freestanding arrival signs.
    for x in (-10.21,-8.373,-6.536,-4.699,3.231,5.068,6.905,8.742):
        f.c(x,118.827,.448,.099,.788,'bmZinc','Bollard',12)
        f.c(x,118.827,.796,.101,.039,'bmGrit','Band',12)
    for x in (-8.106,7.829):
        q=f.sub(x,114.699,D,pi)
        q.b(0,0,1.187,.937,.251,2.366,'bmInk','Museum notice')
        q.text('The British',0,-.13,2.051,.114,'bmCream')
        q.text('Museum',0,-.13,1.939,.123,'bmCream')
        q.text('Montague Place',0,-.13,1.338,.081,'bmCream')
        for i in range(8):q.b(0,-.131,1.057-i*.054,.571 if i%4 else .266,.007,.015,'bmBone','Text')
def gates():
    f=M;g.group(P+'10 / Forecourt and Great Russell Street gates')
    # Forecourt plane varies from the two rectangular lawn surrounds to the curved edge.
    flags(f,-30.771,29.991,-107.161,-82.798,2.113,1.526)
    flags(f,-58.098,-30.684,-107.146,-102.464,2.213,1.71)
    flags(f,29.903,56.681,-107.136,-102.419,2.234,1.631)
    flags(f,-9.47,8.531,-122.923,-107.103,1.326,.879)
    flags(f,-58.865,57.162,-136.824,-122.872,2.141,1.578)
    flags(f,-16.637,17.081,-140.288,-136.722,1.582,.974,.078)
    f.b(-.493,-114.281,-.047,119.281,17.648,.236,'bmBone','Gravel')
    for i in(970328683,970328684):
        extrude(f,'Sunken lawn',poly(i),.028,.125,'grass')
    for i in (552483793,552483794):
        ring=list(poly(i).simplify(.456).exterior.coords)
        for a,b in zip(ring,ring[1:]):
            f.wall(*a,*b,.018,.476,.622,'bmGrey','Lightwell kerb')
            f.wall(*a,*b,.476,.609,.727,'bmGrit','Coping')
            n=max(1,round(dist(a,b)/3.197))
            for j in range(n):
                x,y=[u+(v-u)*j/n for u,v in zip(a,b)]
                f.b(x,y,.426,.824,.827,.673,'bmFossil','Pier')
                f.b(x,y,.815,.886,.882,.109,'bmGrit','Coping')
    for x in(-10.546,9.682):
        for y in (-121.469,-108.969):
            f.b(x,y,.796,1.526,1.48,1.527,'bmGrey','Pier')
            f.b(x,y,1.649,1.706,1.624,.206,'bmGrit','Cap')
            south.lantern(f.sub(x,y,1.789))
    # Railings, paired pedestrian openings and stationary open gates.
    def fence(q,w):
        q.b(w*.5,0,.356,w,.566,.612,'bmGranite','Kerb')
        q.b(w*.5,0,.704,w,.672,.142,'bmFossil','Coping')
        for z in (.956,2.899,3.369):q.b(w*.5,0,z,w,.136,.092,'bmBlack','Cross rail')
        n=round(w/.172)
        for j in range(n):q.place('BM • rail',(j+.5)*w/n,0,.771)
        for j in range(round(w/3.565)):
            q.c(3.565*j,0,2.343,.093,3.227,'bmBlack','Post',10)
            q.bulb(3.565*j,0,4.015,.101,'bmGilt','Cap',8)
    fence(f.sub(-80.631,-135.421,0,-.009),67.313);fence(f.sub(12.71,-136.364,0,-.009),81.481)
    for x in(-10.32,10.351):
        q=f.sub(x,-134.68)
        q.b(0,0,2.766,5.86,4.917,5.526,'bmAsh','Gate lodge')
        q.b(0,0,5.59,6.34,5.31,.297,'bmLime','Cornice')
        q.b(0,0,5.788,6.191,5.237,.237,'bmGrey','Cap')
        q.b(0,-2.463,2.267,2.24,.134,3.29,'bmBlack','Display')
        q.b(0,-2.548,2.252,2.04,.061,3.032,'bmAqua','Panel')
        q.text('BRITISH MUSEUM',0,-2.476,4.591,.329,'bmInk',depth=.009)
        q.text('The British',0,-2.585,3.476,.183,'bmCream')
        q.text('Museum',0,-2.585,3.258,.205,'bmCream')
        q.text('Galleries',0,-2.585,1.021,.165,'bmCream')
    for x in(-7.191,-3.344,3.338,7.177):
        q=f.sub(x,-136.039,D)
        q.b(0,0,.834,.472,.498,1.668,'bmBlack','Gatepost')
        q.c(0,0,2.973,.25,5.287,'bmBlack','Shaft',16,.181)
        for h in (.297,.657,1.17,1.599,4.883,5.011,5.263):q.c(0,0,h,.298,.089,'bmBlack','Iron collar',14)
        q.bulb(0,0,5.668,.285,'bmBlack','Pinecone',10)
        v=1 if x>0 else -1
        t=q.sub(0,0,0,-v*.092)
        for y in (.51,1.124,4.247,4.969):t.b(0,1.519,y,.191,3.132,.128,'bmBlack','Gate rail')
        for j in range(16):
            t.c(0,.217+j*.174,2.787,.029,4.531,'bmBlack','Picket',7)
            t.c(0,.217+j*.174,5.194,.058,.291,'bmGilt','Finial',7,.011)
def landmarks():
    M.shot(430,'Malet Street • the museum turn',(-57.871,137.962,1.689),(-26.477,108.203,8.91),27)
    M.shot(431,'King Edward VII Galleries',(-2.011,135.267,3.182),(-.264,108.491,11.916),17.5)
    F.shot(432,'Montague Place • the lions',(-.474,121.728,-.386),(-.361,108.19,1.698),22)
    M.shot(433,'North stairs • Greek marble',(-.631,100.83,1.681),(-.518,88.131,5.016),21)
    F.shot(434,'Living and Dying • Wellcome Trust Gallery',(.017,76.742,1.634),(-.609,54.155,3.599),22)
    F.shot(435,'Room 24 into the Great Court',(-.271,54.968,1.598),(1.2,39.432,3.938),20)
    F.shot(447,'The southern hall • Smirke',(.062,-67.997,1.696),(.221,-52.678,5.313),18)
    F.shot(448,'The Great Stair',(-6.761,-61.451,1.672),(-14.637,-61.55,4.297),17.75)
    M.shot(449,'The British Museum • Great Russell Street',(-.042,-142.431,1.691),(-.399,-83.999,10.693),23)
    M.shot(450,'Forecourt • Smirke and the wings',(-6.786,-127.369,4.512),(14.487,-82.474,11.616),20)
    M.shot(451,'The Ionic screen',(-7.219,-114.745,1.608),(-.453,-82.418,12.396),23)
    F.shot(452,'South portico • inside the colonnade',(-14.041,-79.346,1.789),(1.789,-78.517,6.464),20)
    M.shot(453,'Westmacott • pediment relief study',(-5.76,-111.051,8.41),(-.824,-83.19,21.732),44)
    F.shot(454,'South entrance towards the Great Court',(-.1,-78.44,1.592),(-.275,-52.541,4.536),19)
    M.shot(455,'Museum from the south-west',(-111.733,-205.928,118.439),(1.247,-16.664,10.785),26)
    # Keep camera heights relative to the same top surfaces as the stair dimensions.
    a=M.sub(-.329,108.856,D,pi);h=(G-D)/13
    pts=[(-57.25,173.05,0),(-57.804,140.638,0),(-57.947,131.581,.026),(-57.975,125.107,.077),
         (-56.917,122.732,.077),(-53.542,120.739,.077),(-44.331,120.576,.077),(-34.295,119.931,.077),
         (-24.31,120.46,.077),(-23.129,120.49,.077),(-20.754,121.839,.077),(-18.858,121.919,.077),(-16.5,121.456,.077),(-10.076,120.22,.077),(-4.891,121.724,.077),(-2.033,121.644,.077),(-1.268,119.214,D),
         (-.779,115.932,D),(-.587,111.02,D),(-.39,108.422,D),(-.31,102.13,D),(-.329,94.01,D)]
    points=[M.p(x,y,z+1.619) for x,y,z in pts]
    points.extend([a.p(0,y,z+1.619) for y,z in ((15.226,h),(17.195,h*6),(18.515,h*6),(18.842,h*7),(21.095,h*13),(22.519,h*13))])
    points.extend([F.p(x,y,1.619)for x,y in ((-.224,81.163),(-.107,72.222),(-.144,58.34),(-.116,46.512),(-.338,42.479),(-.689,38.833),(-4.777,37.019),(-13.636,36.866),(-19.976,34.465),(-21.76,32.585),(-21.474,24.11),(-22.127,19.143),(-28.917,13.006),(-28.837,4.103),(-28.917,-9.895),(-28.628,-16.778),(-26.485,-23.229),(-25.816,-29.973),(-24.833,-33.931),(-20.644,-36.141),(-13.267,-38.101),(-7.47,-38.791),(-.217,-40.39))])
    route('British Museum • Malet Street, Montague Place and Room 24 to Great Court',points)
    walk=[(-.217,-40.39,G),(-.138,-49.258,G),(-.391,-56.749,G),(-.441,-68.443,G),(-.328,-75.35,G),(-.329,-82.416,G)]
    h=(G-D)/12
    walk.extend([(-.329,-82.727,G-h),(-.329,-86.359,D+h),(-.329,-86.785,D),(-.365,-93.551,D),(-.381,-104.622,D),
                 (-.211,-116.24,D),(-.092,-126.267,D),(-.212,-135.889,D),(-.259,-139.448,D)])
    M.walk('British Museum • Great Court out through the southern portico to Great Russell Street',walk,1.619)
    M.walk('British Museum • the Great Russell Street arrival',list(reversed(walk)),1.619)
def build():
    background();north.build();south.build();street();gates();landmarks()

