"""Street-level continuity and outer context for the UCL studies. See geo/LICENSE.md.
Neighbouring owners are deliberately not labelled UCL. Detail falls off with distance.
The street blocks without photographs have schematic elevations and inferred heights.
"""
from campus_api import D,ROOT,camera,route
import geo,math,random,json,re
from geo import box,cyl,beam,prism,mesh,group,instance,prototype
from shapely.geometry import Polygon,Point,LineString,box as rect
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from shapely.strtree import STRtree
from math import sin,cos,pi,atan2,hypot,tau
EXTRA=set()
G='29  /  Bloomsbury streets'
PALETTE=dict(farOchre='A0937D',farSoot='7D7368',farLondon='9C8D79',farMalt='917861',farPearl='C5BFAE',farRed='965644',farCool='929799',farDark='505655',farGlass='4C5E67',farGlass2='314451',farRail='3B3C3D',farChalk='E7E0CF',farRoof='56595D',farWarm='806652',farLight='A8AA9C',farPark='596F40',farGrey='777771',farTile='AFA99C')
def loaded():
    data=json.loads((D/'geo/ways.json').read_text());old=json.loads((ROOT/'00_Project_Management/BUILDING_REGISTRY.json').read_text())['records']
    return data,{x['osm_id']:x for x in old if x['modeled']}
def num(s,default):
    try:return float(re.findall(r'\d+\.?\d*',str(s))[0])
    except Exception:return default
def poly(w):
    p=Polygon(w['xy'])
    if not p.is_valid:p=p.buffer(0)
    if p.geom_type=='MultiPolygon':p=max(p.geoms,key=lambda q:q.area)
    return p
def line2(a,b):
    x,y=a;u,v=b
    return Face((x+u)/2,(y+v)/2,atan2(v-y,u-x)),hypot(u-x,v-y)
def label(w):
    return w.get('name') or ' '.join([w.get('addr:housenumber',''),w.get('addr:street','')]).strip() or 'OSM '+str(w['id'])
def ucl(w):
    s=(w.get('operator','')+' '+w.get('name','')).lower()
    return ('ucl' in s or 'university college london' in s or w['id'] in (40836223,125297704,132165777,132165780,1107194844,1361142037,1361142039,800170200,48161697,248989218)) and 'hospital' not in s
def foreground(w,p,detail):
    rng=random.Random(w['id']);kind=w['building'];teaching=ucl(w)
    homes=kind in ('house','residential','apartments','terrace') or 'Square' in w.get('addr:street','') and p.area<470
    floors=max(1,min(34,int(num(w.get('building:levels'),4 if homes else 5 if p.area>420 else 3 if p.area>68 else 1))))
    rise=3.5 if homes else 3.78
    h=max(2.31,min(130,num(w.get('height'),floors*rise+.42)))
    if w.get('height') and not w.get('building:levels'):floors=max(1,int(round(h/rise)))
    if w['id'] in (51517611,557814878,557814879,557814880,557814881,557814882,557814883,557814884,557814886,557814890):homes=True
    name=label(w)
    mat=rng.choice(['brick','farSoot','farMalt','brick'] if homes else ['farRed','farCool','farPearl','farOchre','farLondon','farSoot'])
    if 'brick' in w.get('building:material',''):mat='brick' if detail else 'farMalt'
    if w['id'] in (28270162,48161697,248989218):mat='farRed'
    group(('30  /  University frontages / '+name[:51]) if teaching else '31  /  Neighbourhood / '+('Local terraces' if detail else 'Distant blocks'))
    p=orient(p.simplify(.083 if detail else .28,preserve_topology=True),sign=1)
    pts=list(p.exterior.coords)[:-1]
    prism(name,pts,-.33,h,mat)
    prism('Flat parapet',pts,h,h+.151,'farRoof')
    if detail and p.area>135 and not homes:
        z=p.representative_point();w1=min(7,1.13*z.distance(p.boundary))
        if w1>1.7:
            box('Roof services',(z.x,z.y,h+.671),(w1,w1*.79,1.04),'farLight')
            box('Roof capping',(z.x,z.y,h+1.224),(w1+.12,w1*.79+.12,.088),'farRoof')
            if w1>3.9:
                for side in (-1,1):cyl('Cooling fan',(z.x+side*w1*.231,z.y,h+1.357),w1*.179,.175,'farRail',12)
    for a,b in zip(pts,pts[1:]+pts[:1]):
        f,L=line2(a,b)
        if L<2.31:continue
        if detail:f.b(0,.062,h-.255,L+.058,.347,.172,'farChalk','Parapet cornice')
        if not detail and (L<4.8 or h<6):continue
        # Each outer street window is a shallow reveal in 3D. Extra sill and meeting rails on near façades.
        n=max(1,round(L/(3.095 if homes else 3.58)));stride=L/n;dz=h/floors
        if not detail:
            for j in range(min(14,floors)):
                z=(j+.505)*dz
                if L<8:
                    for k in range(n):
                        pos=(k+.5)*stride-L/2;ww=stride*.45
                        mesh('Setback glass',[f.p(pos+u,.039,z+zz) for u,zz in [(-ww*.5,-.289*dz),(ww*.5,-.289*dz),(ww*.5,.289*dz),(-ww*.5,.289*dz)]],[(0,1,2,3)],'farGlass')
                else:
                    # The facade rhythm is broken by blind piers on the long upper ranges.
                    pts2=[];fs=[]
                    for k in range(n):
                        pos=(k+.5)*stride-L/2;ww=stride*(.46 if homes else .63);i=len(pts2)
                        pts2.extend(f.p(pos+u,.045,z+zz) for u,zz in [(-ww*.5,-.28*dz),(ww*.5,-.28*dz),(ww*.5,.28*dz),(-ww*.5,.28*dz)])
                        fs.append((i,i+1,i+2,i+3))
                    mesh('Distant glazing',pts2,fs,'farGlass2' if j%2 else 'farGlass')
            continue
        if L>4.35:
            f.b(0,.047,.409,L,.179,.748,'farCool','Plinth')
            f.b(0,.06,dz-.126,L+.05,.29,.135,'farChalk','Band course')
        for k in range(n):
            pos=(k+.5)*stride-L/2
            for j in range(floors):
                z=(j+.508)*dz;ww=stride*(.45 if homes else .626);ht=dz*(.608 if homes else .551)
                if j==0 and k==n//2 and L>4.7:
                    f.b(pos,.082,1.326,1.422,.165,2.668,'farRail','Door reveal')
                    f.b(pos,.185,1.25,1.207,.102,2.49,'farGlass2','Leaf')
                    f.b(pos,.242,2.81,1.859,.52,.181,'farChalk','Entablature')
                    if homes:
                        for side in (-1,1):f.b(pos+side*.744,.141,1.346,.151,.238,2.686,'farChalk','Jamb')
                        f.b(pos,.128,.129,1.663,.612,.224,'farLight','Doorstep')
                    if teaching and L>9.8:f.b(pos-1.08,.165,1.821,.476,.156,.669,'ucl','Estate plaque')
                    continue
                f.b(pos,.04,z,ww,.105,ht,rng.choice(('darkglass','glass','darkglass','glass')),'Window')
                f.b(pos,.124,z-ht/2,ww+.156,.236,.091,'farChalk' if homes else 'farLight','Sill')
                if homes or teaching or detail:
                    f.b(pos,.122,z+.067,ww,.07,.058,'farChalk','Sash')
                    f.b(pos,.122,z,.048,.064,ht,'farChalk','Mullion')
                    if homes:
                        for sign in (-1,1):f.b(pos+sign*(ww/2-.044),.129,z,.068,.109,ht,'farChalk','Box sash')
                        for sign in (-1,1):f.b(pos+sign*ww*.25,.128,z,.019,.044,ht,'farLight','Glazing bar')
                        f.b(pos,.101,z+ht/2,ww+.157,.151,.119,'farChalk','Lintel')
            if homes and L>6.5 and k==0:
                f.b(pos,-1.25,h+.598,1.297,.584,1.21,mat,'Brick stack')
                for u in (-.393,0,.393):cyl('Clay flue',f.p(pos+u,-1.25,h+1.42),.137,.47,'farRed',8,.11)
    return [floors,round(h,3),'OSM height' if w.get('height') else 'inferred from levels' if w.get('building:levels') else 'estimated']
def road(w):
    tag=w.get('highway');public={'primary':13.,'primary_link':7.,'secondary':10.,'tertiary':7.7,'residential':6.65,'unclassified':6.15,'service':3.42,'pedestrian':4.54,'living_street':4.7,'footway':1.64,'path':1.32,'cycleway':1.888,'trunk':14.}
    if not tag in public or w.get('tunnel') or w.get('indoor') or w.get('covered') or w.get('layer','0')!='0' or w.get('area')=='yes' or w.get('bridge'):return False
    width=public[tag];street=tag not in ('footway','path','pedestrian','cycleway')
    points=w['xy'];count=0
    for v,(a,b) in enumerate(zip(points,points[1:])):
        f,L=line2(a,b)
        if L<.15 or L>300 or -168<f.x<237 and -166<f.y<102 or 235<f.x<609 and -12<f.y<17:continue
        if f.x>478 and f.y>762:continue
        z=(.0014*(w['id']%7))-.077 if street else -.007+.0005*(w['id']%9)
        if not street and 79<f.x<213 and 102<f.y<173:z=.088
        if not street and .1<f.x<73 and 109<f.y<166 and f.x<64.5:continue
        f.b(0,0,z-.06,L+.357,width,.12,'asphalt' if street else 'farTile','Road' if street else 'Footpath')
        if street and width>4.8:
            for side in (-1,1):
                f.b(0,side*(width/2+.97),-.12,L+.471,2.036,.191,'sidewalk','Flagstone walk')
                if -140<f.x<460 and -242<f.y<308:
                    f.b(0,side*width*.5,-.076,L+.202,.149,.14,'farLight','Granite kerb')
                    if tag not in ('pedestrian','service') and L>8.:
                        f.b(0,side*(width/2-.244),z+.011,L-.928,.064,.012,'ochre','Paint')
            if L>12. and width>7.1:
                for k in range(int(L/5.)):
                    f.b(-L/2+2.4+k*5,0,z+.018,2.2,.082,.013,'white','Paint')
        count+=1
    return count
def build():
    global Face
    from wings import Face
    data,old=loaded();by_id={q['id']:q for q in data}
    occupied=set(old)|EXTRA|{40205772,51517608,789265602,868884091,681098586,849005554}
    protected=[poly(by_id[q]) for q in occupied if q in by_id and by_id[q]['closed'] and len(by_id[q]['xy'])>2 and (by_id[q].get('building') or by_id[q].get('building:part'))]
    tree=STRtree(protected)
    records=[];rng=random.Random(171005);roads=0;trees=0;parks=0
    # Existing campus datum is kept intact around the excavated hubs.
    group(G+' / Ground')
    for x0,y0,x1,y1 in [(-1300,-1200,-310,1220),(325,-1200,1350,1220),(-310,-1200,325,-270),(-310,285,325,1220)]:
        box('Outer datum',((x0+x1)/2,(y0+y1)/2,-.303),(x1-x0,y1-y0,.339),'farGrey')
    for x0,y0,x1,y1 in [(-310,-270,-145,285),(238,-270,325,285),(-145,-270,238,-158),(-145,101,238,285)]:
        box('Paved city',((x0+x1)/2,(y0+y1)/2,-.287),(x1-x0,y1-y0,.311),'farGrey')
    garden(by_id[4253288],rng)
    group(G+' / Parks')
    for w in data:
        if w['id'] in occupied or not w['closed'] or len(w['xy'])<3:continue
        if not (w.get('leisure') in ('park','garden','pitch') or w.get('landuse') in ('grass','recreation_ground')):continue
        p=poly(w)
        if p.is_empty or p.area<14:continue
        x,y=p.centroid.coords[0]
        if -160<x<230 and -160<y<99:continue
        prism(label(w),w['xy'],-.211,-.031,'farPark');parks+=1
    group(G+' / Roads and footways')
    for w in data:roads+=int(road(w) or 0)
    for w in data:
        if w['id'] in occupied or not w['closed'] or not w.get('building') or w.get('building') in ('no','roof','construction','air_shaft','entrance','canopy') or len(w['xy'])<3 or w.get('building:part') or w.get('tunnel') or w.get('location')=='underground':continue
        p=poly(w)
        if p.is_empty or p.area<12. or p.area>75000:continue
        x,y=p.centroid.coords[0]
        if abs(x)>925 or abs(y)>930:continue
        if any(p.intersection(protected[k]).area/min(p.area,protected[k].area+.0001)>.125 for k in tree.query(p)):continue
        if -62<x<56 and -67<y<40:continue
        if -5<x<70 and 50<y<88.5 or (77<x<83 and -69<y<-35):continue
        if w['id'] in (848060317,849005555,90016556):continue
        high=ucl(w) or (55<x<406 and 82<y<277 and p.area>48) or (-85<x<416 and 97<y<248 and w.get('building') in ('university','college','terrace','house','school')) or (235<x<300 and 20<y<150)
        desc=foreground(w,p,high)
        records.append(dict(id=w['id'],name=label(w),centroid=[round(x,2),round(y,2)],kind=w.get('building'),owner_tag=w.get('operator',''),campus_candidate=ucl(w),level='articulated exterior' if high else 'context',floors=desc[0],height=desc[1],basis=desc[2]))
    group(G+' / Mapped canopies')
    pls=json.loads((D/'geo/points.json').read_text())
    for w in pls:
        if w.get('natural')!='tree':continue
        x,y=w['xy']
        if -162<x<241 and -162<y<186 or 235<x<608 and -17<y<22:continue
        if x>345 and x<396 and 210<y<251 or x>288 and x<357 and 188<y<224:continue
        if x<-890 or x>920 or y>912:continue
        if any(protected[k].contains(Point(x,y)) for k in tree.query(Point(x,y))):continue
        h=max(.45,min(1.42,num(w.get('height'),rng.uniform(7,14))/12.0))
        instance('Gordon • plane %d'%(trees%3),(x,y,-.067),rng.random()*math.tau,(h*.866,h*.862,h));trees+=1
    summary=dict(added=len(records),frontages=sum(r['level']=='articulated exterior' for r in records),campus_candidates=sum(r['campus_candidate'] for r in records),street_segments=roads,parks=parks,mapped_trees=trees)
    print('EXTENT',summary,flush=True)
    (D/'geo/index.json').write_text(json.dumps(dict(summary=summary,records=records,source='© OpenStreetMap contributors · ODbL 1.0'),ensure_ascii=False,indent=1))
    camera(80,'Bloomsbury • campus panorama',(513,-368,429),(74,68,6),32)
    camera(81,'Malet Street to Bedford Way',(399,17,191),(244,161,10),32)
    camera(82,'The heart of UCL',(-160,-175,249),(28,33,13),33)
    camera(83,'Woburn Square • terraces',(298,154,1.74),(276,184,7.26),24)
    camera(84,'Gordon Square garden',(189,165,1.73),(210,184,4.46),28)
    camera(85,'Cruciform and Main Quad',(125,-192,140),(0,-71,5),36)
    camera(86,'Northeast to the institute',(77,218,157),(251,154,8),31)
    camera(87,'Above the central campus',(87,58,715),(87,58,0),35)
    route('Japanese Garden • terrace to Garden Room',[(35.239,46.453,2.314),(35.239,35.1,2.315),(34.4,33.85,2.316),(32.07,33.85,2.316),(31.34,33.2,2.317),(31.34,29.183,2.326)])
    route('Gordon Street • Student Centre to Institute of Archaeology',[(35.182,93.166,1.627),(35.182,96.6,1.607),(36.9,97.8,1.6),(68.4,96.8,1.6),(71.7,99.3,1.6),(72.34,118.5,1.6),(71.44,120.276,1.6),(69.19,120.276,1.63)])
    route('Gordon Square • Institute of Archaeology to Bedford Way',[(69.19,120.276,1.63),(71.51,120.276,1.61),(72.7,121.89,1.59),(74.7,173.4,1.59),(77.6,176.5,1.59),(222.5,178.95,1.59),(225.67,181.87,1.59),(224.94,247.44,1.59),(227.87,250.7,1.59),(369.7,250.75,1.59),(372.374,248.4,1.59),(372.374,242.886,1.678)])
    route('Malet Place • Science Library to the Petrie',[(164.587,-8.762,1.628),(162,-7,1.63),(133,-7,1.63),(131.221,-8.28,1.63)])

def omit(group,name,mat,center,size):
    return group.startswith('09 Bloomsbury / Gordon Square • garden') and (name=='Boundary rail' or mat=='INSTANCE' and name.startswith('Gordon • plane'))

def garden(w,rng):
    # Prevent the 008 level-of-detail rail volume from reading as a solid wall at eye height.
    group(G+' / Gordon Square • perimeter fence')
    border=poly(w);pts=list(orient(border,sign=1).exterior.coords)
    for a,b in zip(pts,pts[1:]):
        f,L=line2(a,b)
        if L<.1:continue
        for z in (.184,1.002,1.176):f.b(0,-.127,z,L+.03,.043,.042,'iron','Rail')
        n=round(L/.14)+1
        for k in range(n):
            u=(k+.5)*L/n-L/2;post=k%15==0
            f.b(u,-.127,.693,.048 if post else .018,.046 if post else .018,1.239,'iron','Cast baluster')
            if post:cyl('Finial',f.p(u,-.127,1.346),.046,.096,'iron',8,.008)
            elif k%2==0:cyl('Finial',f.p(u,-.127,1.337),.023,.068,'iron',5,.003)
    group(G+' / Gordon Square • mapped plane trees')
    trees=[w['xy'] for w in json.loads((D/'geo/points.json').read_text()) if w.get('natural')=='tree' and border.contains(Point(w['xy']))]
    for i,(x,y) in enumerate(trees):
        h=rng.uniform(.91,1.44)
        instance('Tilia • %d'%(i%3),(x,y,.061),rng.random()*tau,(h,h,h))
    for x,y in [(91,117),(96,150),(110,164),(123,111),(137,113),(147,160),(172,111),(183,160),(195,142),(207,140),(207,118)]:
        if all(hypot(x-u,y-v)>6.6 for u,v in trees):
            instance('Tilia • %d'%(x%3),(x,y,.06),rng.random()*tau,rng.uniform(.97,1.42))
    group(G+' / Gordon Square • public seating')
    for x,y,ang in [(86,135,pi/2),(183,166,pi),(162,108,0),(99,142,pi/2),(202,131,-pi/2)]:
        f=Face(x,y,ang)
        for u in (-.735,.735):
            for v in (-.202,.202):f.b(u,v,.279,.06,.062,.427,'iron','Leg')
            f.b(u,0,.466,.066,.543,.087,'iron','Cross member')
            f.b(u,-.238,.703,.058,.059,.562,'iron','Seat back')
        for j in range(6):f.b(0,.20-j*.078,.526,1.902,.07,.05,'oakDark','Seat')
        for j in range(4):f.b(0,-.188,.713+j*.083,1.902,.057,.076,'oakMid','Back')
