"""A river trail between the two East buildings. North is up (+Y)."""
import json,math,random
from math import pi,tau,sin,cos,hypot,atan2
from pathlib import Path
from shapely.geometry import Polygon,Point,LineString,box as bounds
from shapely.ops import unary_union
from shapely import constrained_delaunay_triangles
from campus_api import route,camera
import geo
from geo import box as b,beam,cyl,mesh,group,prism,prototype,instance,torus,sphere
D=Path(__file__).parent;ways={w['id']:w for w in json.loads((D/'ways.json').read_text())}
W='01 Queen Elizabeth Olympic Park / '; RNG=random.Random(6062)
PALETTE=dict(eBank='747468',eGrass='7F8C55',eDark='394349',eBright='A69A86',ePath='A5A297',ePale='D0C8AE',eBrick='B4A28C',eIron='2F3A45',eOrange='BC3C18',eOrbit='AE2126',eSlate='5A6364',eRed='B54329',eYellow='E9C34C',eMetal='9C9991',eMall='A6998D',eOffice='899A9B',eCyan='778C87')
def line(a,d,width,z,h,m,name='Path',extra=.006):
    x,y=a;u,v=d
    b(name,((u+x)/2,(v+y)/2,z-h/2),(hypot(x-u,y-v)+extra,width,h),m,atan2(v-y,u-x))
def matpoly(name,p,z,t,mat):
    if p.is_empty:return
    if p.geom_type!='Polygon':
        for q in getattr(p,'geoms',[]):matpoly(name,q,z,t,mat)
        return
    if p.area<.007:return
    if len(p.interiors) or len(p.exterior.coords)>95:
        for s in constrained_delaunay_triangles(p).geoms:prism(name,list(s.exterior.coords)[:-1],z,t,mat)
    else:prism(name,list(p.exterior.coords)[:-1],z,t,mat)
def guard(a,d,z,bridge=False):
    L=math.dist(a,d)
    if L<.19:return
    for h,r in [(.17,.021),(1.06,.027),(1.24,.052)]:beam('Continuous handrail',(*a,z+h),(*d,z+h),r,'steel' if bridge else 'eIron',10)
    n=max(1,round(L/1.825))
    for j in range(n*12):
        t=j/(n*12);x=a[0]+t*(d[0]-a[0]);y=a[1]+t*(d[1]-a[1])
        if j%12==0:cyl('Post',(x,y,z+.615),.046,1.24,'eIron',8)
        else:cyl('Bar',(x,y,z+.671),.012,.96,'eIron',5)
def bridge(k):
    w=ways[k];p=w['xy'];iron=k==757878340;h=.47 if iron else 1.121
    group(W+w['name'])
    prism('Deck',p,-h,.045,'eSlate' if iron else 'paving')
    for a,d in zip(p,p[1:]+p[:1]):
        L=math.dist(a,d);slope=abs(atan2(d[1]-a[1],d[0]-a[0]))%pi
        if L<4 or abs(slope-pi*.5)<.87:continue
        guard(a,d,.046,True)
        line(a,d,.211,.062,h+.57,'eIron' if iron else 'ePale','Parapet')
        line(a,d,.238,-h+.251,.093,'eOrange' if iron else 'eMetal','Drip')
        if iron:
            for i in range(10):
                e=lambda u,t:(a[0]+(d[0]-a[0])*u,a[1]+(d[1]-a[1])*u,t)
                for q in [-1,1]:beam('Warren truss',e(i/10,-.74+.66*q),e((i+1)/10,-.74-.66*q),.067,'eDark')
    a,d=[ways[146286705 if iron else 180498549]['xy'][n] for n in (0,-1)]
    L=math.dist(a,d);ang=atan2(d[1]-a[1],d[0]-a[0]);normal=(-sin(ang),cos(ang))
    def pt(u,v):return ((a[0]+d[0])*.5+u*cos(ang)+normal[0]*v,(a[1]+d[1])*.5+u*sin(ang)+normal[1]*v)
    width=4.1 if iron else 15.64
    for j in range(round(L/1.1)):
        pos=j*1.1-L/2
        b('Movement joint',(*pt(pos,0),.046),(.014,width,.004),'eDark',ang)
    if not iron:
        for v in [-6.1,-4.95,-2.57,2.57,4.95,6.1]:
            b('Strip inlay',(*pt(0,v),.05),(L,.061,.004),'eBright',ang)
        for pos in [-22.,32.]:
            for v in [-4.52,4.52]:
                b('Concrete pier',(*pt(pos,v),-3.21),(1.573,3.096,4.352),'concreteFine',ang)
        for pos in [-34,-16,2,20,38]:
            for v in (-7.31,7.31):
                cyl('Lighting mast',(*pt(pos,v),4.044),.082,8.08,'eDark',10,.059)
                beam('Outrigger',(*pt(pos,v),7.812),(*pt(pos,v*.847),7.929),.036,'eDark')
                b('IP luminaire',(*pt(pos,v*.847),7.919),(.261,.797,.079),'steel',ang)
                b('Glass',(*pt(pos,v*.847),7.871),(.228,.735,.018),'opalWarm',ang)
def river():
    group(W+'Waterways')
    domain=bounds(-760,-770,782,730)
    main=Polygon(ways[59041927]['xy']).buffer(0)
    lea=main.union(Polygon(ways[59042050]['xy']).buffer(0)).intersection(domain)
    land=domain.difference(lea.buffer(1.8,quad_segs=2))
    matpoly('Alluvium',land,-5.411,-.145,'eBank')
    matpoly('Upper walk',land,-.148,-.005,'ePath')
    matpoly('Water surface',lea.buffer(2.,quad_segs=2),-5.349,-4.21,'water')
    local=bounds(-106,-243,160,162)
    for part in main.buffer(1.78,quad_segs=2).boundary.intersection(local).geoms:
        pts=list(part.coords)
        for a,d in zip(pts,pts[1:]):
            if any(Polygon(ways[k]['xy']).buffer(1.22).intersects(LineString([a,d])) for k in [646441277,757878340]):continue
            guard(a,d,.025)
            for z,depth,m,w in [(.098,.36,'granite',.571),(-.242,4.77,'eBank',.42),(-3.61,.25,'eDark',.53)]:
                line(a,d,w,z,depth,m,'Abutment')
            n=round(math.dist(a,d)/1.9)
            for j in range(n):
                q=(j+.5)/n
                cyl('Sheet pile',(a[0]+q*(d[0]-a[0]),a[1]+q*(d[1]-a[1]),-2.557),.28,4.594,'eSlate',8)
    bridge(646441277);bridge(757878340)
    return land
def park(land):
    limit=bounds(-320,-344,330,307);plaza=bounds(-172,-177,170,145)
    group(W+'Paths and promenades')
    wids={'cycleway':2.41,'tertiary':7.325,'unclassified':5.68,'footway':1.93,'pedestrian':4.31,'service':3.41,'secondary':8.42,'path':1.62,'living_street':4.92}
    grass=[];walks=[]
    for k,w in ways.items():
        if k in (646441277,757878340,180498549,146286705) or len(w['xy'])<2:continue
        if w.get('tunnel') or w.get('indoor') or w.get('covered'):continue
        linegeom=LineString(w['xy'])
        if not limit.intersects(linegeom):continue
        if w['closed'] and (w.get('natural') in ['wood','scrub'] or w.get('leisure')=='garden' or w.get('landuse')=='grass'):
            planted=Polygon(w['xy']).buffer(0).intersection(land)
            matpoly('Garden',planted,-.062,.022,'grass' if k%2 else 'eGrass');grass.append(planted)
        if (kind:=w.get('highway')) not in wids:continue
        if w['closed'] and w.get('area')=='yes':
            matpoly('Terrace',Polygon(w['xy']).buffer(0).intersection(land),-.117,.008+k%7*.00088,'paving' if k%2 else 'sidewalk')
            continue
        width=wids[kind];road=kind in ('tertiary','secondary','unclassified','living_street','service')
        if w.get('bridge') and not road:continue
        walks.append(linegeom)
        for a,d in zip(w['xy'],w['xy'][1:]):
            if math.dist(a,d)<.09:continue
            if not w.get('bridge') and not land.covers(LineString([a,d])):continue
            z=.03+(.005 if road else .0)+k%9*.00084
            line(a,d,width,z,.316 if w.get('bridge') else .09,'asphalt' if road else 'eBright' if kind=='cycleway' else 'sidewalk','Path',.26)
            if road and math.dist(a,d)>9 and width>4:
                n=round(math.dist(a,d)/5)
                for i in range(n):
                    t=(i+.5)/n
                    b('Paint',(a[0]+(d[0]-a[0])*t,a[1]+(d[1]-a[1])*t,z+.004),(2.4,.09,.006),'white',atan2(d[1]-a[1],d[0]-a[0]))
    import landscape
    for i in range(3):
        with prototype('Tilia • %d'%i):landscape.tree(721+i)
    group(W+'Field planting')
    exclusion=unary_union([Polygon(ways[k]['xy']).buffer(.61) for k in [964277508,964277509,646441277,757878340]])
    path=LineString([(-19,-98),(-31,-69),(-46,-32),(-42,-21),(-38,-19),(43,11.5),(56,16.38),(68,20)])
    pts=[]
    for w in json.loads((D/'points.json').read_text()):
        if w.get('natural')!='tree':continue
        x,y=w['xy'];point=Point(x,y)
        if not plaza.contains(point) or exclusion.contains(point) or path.distance(point)<1.06 or not land.contains(point):continue
        sc=RNG.uniform(.416,.92)
        instance('Tilia • %d'%(len(pts)%3),(x,y,.012),RNG.random()*tau,(sc,sc,sc*1.08));pts.append(point)
    for p in grass:
        if not p.intersects(plaza):continue
        l,s,r,t=p.bounds
        for _ in range(int(min(700,p.area/2.3))):
            x=RNG.uniform(l,r);y=RNG.uniform(s,t);q=Point(x,y)
            if not p.contains(q) or exclusion.contains(q):continue
            for i in range(4):
                a=RNG.uniform(0,tau);v=RNG.uniform(.142,.547)
                mesh('Sedges',[(x-.031,y,.021),(x+.031,y,.021),(x+v*.35*cos(a),y+v*.35*sin(a),v)],[(0,1,2)],RNG.choice(['leaf2','leaf3','leaf4','meadow']))
    return len(pts)
def orbit():
    # Context only. A three-chord space frame around the steel core and the viewing decks.
    group(W+'Orbit • skyline study')
    x,y=-139.23,-12.601
    for z,r,h,m in [(36.25,2.16,72.5,'eSlate'),(73.6,7.71,2.29,'eIron'),(76.,7.48,2.61,'glass'),(77.62,8.12,.61,'eMetal'),(79.3,7.73,3.11,'darkglass'),(81.39,8.36,.59,'eMetal')]:
        cyl('Core and platforms',(x,y,z),r,h,m,48)
    for i in range(46):
        a=tau*i/46
        cyl('Observation mullion',(x+7.662*cos(a),y+7.662*sin(a),77.341),.072,7.827,'steel',6)
    def truss(path,sz):
        prev=None
        for j,(u,v,z) in enumerate(path):
            p=[(x+u+sz*cos(ang*pi/1.5+j*.083),y+v+sz*sin(ang*pi/1.5+j*.083),z+.57*sin(ang*pi/1.5)) for ang in range(3)]
            if prev:
                for k in range(3):
                    beam('Chord',prev[k],p[k],.33,'eOrbit',10)
                    beam('Brace',prev[k],p[(k+1)%3],.144,'eOrbit',6)
                    beam('Band',p[k],p[(k+1)%3],.16,'eOrbit',6)
            prev=p
    truss([(-12*cos(u*pi*1.72)-5*sin(u*pi*3),-8*sin(u*pi*1.72),83*u) for u in (j/34 for j in range(35))],2.37)
    truss([(11*cos(u*pi),16-30*u,113.6*sin(pi*u))for u in (j/66 for j in range(67))],2.04)
    truss([(18*cos(a)*(.85+.15*sin(a)),14*sin(a),39+27*sin(a-.94)) for a in (tau*j/39 for j in range(40))],2.55)
    for i in range(247):
        a=i*tau/38
        def p(t):return (x+9.81*cos(t),y+9.81*sin(t),74-t*1.77)
        beam('Helix',p(a),p(a+tau/38),.736,'steel',9)
    for a in range(18):
        t=tau*a/18
        beam('Berth',(x,y,65.1),(x+7*cos(t),y+7*sin(t),73.83),.163,'eOrbit',10)
def context():
    group(W+'Distant neighbourhood')
    limit=bounds(-565,-495,536,562);count=0
    for k,w in ways.items():
        if not w['closed'] or len(w['xy'])<3 or not w.get('building') or k in (964277508,964277509,149637725) or w.get('building') in ('roof','canopy','no','construction'):continue
        p=Polygon(w['xy']).buffer(0)
        if p.area<25. or not limit.intersects(p) or p.geom_type!='Polygon':continue
        if any(p.intersection(Polygon(ways[a]['xy']).buffer(0)).area>.04*p.area for a in (964277508,964277509)):continue
        try:lv=min(31,int(w.get('building:levels',4 if p.area>280 else 1)))
        except:lv=4
        try:h=float(str(w.get('height','')).split(' ')[0])
        except:h=3.27*lv
        if k==174197071:lv=2;h=8.8
        if k==1169737833:lv=2;h=14.2
        mat=RNG.choice(['eBank','eBrick','eMall','eOffice','eCyan']);matpoly('Block',p,-.22,h,mat);matpoly('Roof',p,h,h+.18,'eSlate')
        count+=1
        for a,d in zip(p.exterior.coords,list(p.exterior.coords)[1:]):
            n=round(math.dist(a,d)/3.66)
            if n<2:continue
            q=atan2(d[1]-a[1],d[0]-a[0])
            for j in range(lv):
                for i in range(n):
                    t=(i+.5)/n
                    b('Vision panel',(a[0]+(d[0]-a[0])*t,a[1]+(d[1]-a[1])*t,(j+.5)*h/lv),(min(2.317,math.dist(a,d)/n*.77),.096,1.936),'glass' if i%4 else 'darkglass',q)
    return count
def build():
    land=river();trees=park(land);blocks=context();orbit()
    print('East context',blocks,'buildings',trees,'trees')
    camera(2,'UCL East • the river crossing',(144.4,-262.9,136.2),(-21.,-24.71,11.2),35)
    camera(3,'Marshgate • from Thornton Bridge',(5.58,-4.31,1.716),(-60.145,-73.89,24.67),20.2)
    camera(4,'One Pool Street • arrival',(11.58,.1,1.65),(89.32,8.96,27.36),19.5)
    camera(5,'A campus across water',(-64.6,136.3,146.),(2.5,-41.2,12.),23)
    camera(6,'The two banks',(5.033,-49.1,12.14),(-72.92,-79.44,25.95),19.8)
    camera(7,'Riverside • Iron Bridge',(64.4,-89.58,1.73),(-68.31,-79.57,25.93),29)
    camera(8,'Site plan • north',(0,-27,433.),(.001,-27,0),42)
    route('Thornton Bridge • Marshgate to One Pool Street',[(x,y,1.692) for x,y in [(-19,-98),(-31,-69),(-46,-32),(-42,-21),(-38,-19),(42.9,11.6),(56,16.38),(68,20)]])
    route('Iron Bridge • towards Marshgate',[(x,y,1.661) for x,y in [(67.621,-86.494),(31.514,-109.669),(27.54,-111.83),(12.5,-112.91),(.491,-111.015),(-11.32,-112.23),(-16.22,-107.7),(-19,-98)]])
