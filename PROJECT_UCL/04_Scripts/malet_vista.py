"""Malet Street from Torrington Place to Montague Place, corridor setting only.
See 02_GIS/malet_vista.json for licence, bibliographic links and clipped source geometry.
Only mapped buildings, roads and trees are used. Upper floors and façade details are
interpreted at walking-route background scale. No render cards or distant backdrops.
Run python3 -B 04_Scripts/malet_vista.py --extract FILE.osm to refresh the GIS subset.
"""
from pathlib import Path
from math import sin,cos,pi,tau,hypot,atan2
from random import Random
from collections import defaultdict
from hashlib import sha256
import json,sys
import geo
from geo import group,prism,box,cyl,beam,mesh,sphere,prototype,instance
from wings import Face
ROOT=Path(__file__).resolve().parents[1]
FILE=ROOT/'02_GIS/malet_vista.json'
PREFIX='11 Malet Street / '
URL='https://api.openstreetmap.org/api/0.6/map?bbox=-0.13295,51.51900,-0.1269,51.5234'
SOURCES={
 'camden':'https://rodicdavidson.co.uk/app/uploads/2018/08/Bloomsbury-Conservation-Area-Appraisal-and-Management-Strategy-Adopted-2011-1.pdf#page=32',
 'trees':'https://www.camden.gov.uk/documents/d/guest/bloomsbury-vision_pr-strategy_oct2025#page=27',
 'senate':'https://www.london.ac.uk/about/history/history-senate-house/senate-house-architecture-design',
 'tower':'https://www.london.ac.uk/news-events/blogs/150-years-holden-remembering-architect-who-designed-senate-house',
 'listing':'https://historicengland.org.uk/listing/the-list/list-entry/1113107',
 'lshtm':'https://historicengland.org.uk/listing/the-list/list-entry/1113106',
 'museum':'https://historicengland.org.uk/listing/the-list/list-entry/1130404',
 'birkbeck':'https://artsandculture.google.com/asset/constuction-of-birkbeck-college-malet-street-building/cQHvThJ9O6I0Jw?hl=en'}
# key -> collection label, occupied storeys represented, primary wall top, material, register note.
BUILDINGS={
 413975404:('Dilke House',5,18.36,'stone','Five tiers with a rusticated stone base, projecting cornices and upright steel-framed windows.'),
 40770441:('College Hall',7,23.74,'redbrick','Seven storeys, stone bands, two light wells and a recessed attic. Way is the outer ring of relation 11814819.'),
 413975406:('RADA • Jerwood Vanbrugh Theatre',5,18.46,'terracotta','Rounded Malet Street end with opaque glazing, ribs and terracotta screen. Gower Street end is simplified.'),
 413975407:('Malet Street • south of RADA',5,17.83,'brick','Mapped perimeter beyond the theatre. Projecting bays and small roof lights are indicative.'),
 413975405:('London School of Hygiene and Tropical Medicine',4,18.61,'stone','Four tiers, twenty-three openings across the Malet Street face and eleven on Keppel Street. Balcony ornaments are omitted.'),
 40770437:('Birkbeck College • north block',5,18.55,'brick','Holden range with narrow upright windows, strong parapet and a recessed upper floor.'),
 28006263:('Birkbeck College • south block',6,21.51,'brick','Stepped street wall, upper setback, regular window bays and projected stone cornice.'),
 1389773613:('British Museum • Montague Place west volume',4,20.0,'greybrick','Distant mapped western volume across Montague Place. The rest of the museum is outside this study.'),
 1389773617:('British Museum • Montague Place return',4,21.0,'stone','Partial northern edge of the museum complex. The elevation and glazing are context detail.'),
 183997720:('Malet Street Gardens',0,.063,'grass','Mapped garden edge with mature tree positions. The true sunken level is not known.')}
# Senate House is a compound of stepped parts. The two nested caps start at
# the previous parapet. Do not extrude a second solid beneath the stepped tower.
SENATE={
 557159475:('Tower',15,50.35),877702983:('Tower • intermediate setback',2,57.12),877702984:('Tower • crown',2,63.48),
 557159470:('South shoulder',9,31.45),557159473:('North shoulder',9,31.45),
 877702985:('North stair',8,28.12),877702996:('South stair',8,28.12),
 877702987:('North block spine',7,25.48),877702992:('South block spine',7,25.48),
 877702990:('North Malet wing',4,16.73),877703000:('South Malet wing',4,16.73),
 877703001:('North court return',6,22.12),877703002:('South court return',6,22.12),
 557159476:('North east return',6,22.12),877702995:('South east return',6,22.12),
 877702989:('North wing link',6,22.12),877702997:('South wing link',6,22.12),
 877702982:('North courtyard glazing',1,6.31),877702998:('South courtyard glazing',1,6.31)}
for key,(title,n,h) in SENATE.items():
    BUILDINGS[key]=('Senate House • '+title,n,h,'glass' if h<7 else 'pale',
        'Stepped Portland stone university range. Subpart level tags are not a measured section. Crown heights follow successively inset footprints.' if h>=7 else
        'Low glazed infill inside a mapped Senate House courtyard.')
STREETS=(505739792,2644766,17513386,1343531140,1343531139,2644235,17513384,1177428217,2644765,1177428218)
EXTRA=(865465677,865465678,877702980)
TREE='11 Malet Street / Plane avenue'
ROAD='11 Malet Street / Footways and carriageways'

def extract(source):
    # Keep only public architectural geometry and basic attributes, no user metadata.
    import xml.etree.ElementTree as ET
    sys.path.insert(0,str(ROOT/'02_GIS'))
    from survey import xy,tags
    xml=ET.parse(source).getroot()
    nodes={n.get('id'):xy((float(n.get('lon')),float(n.get('lat')))) for n in xml.iter('node')}
    ways={};trees=[];rels={}
    for w in xml.iter('way'):
        i=int(w.get('id'))
        if i not in BUILDINGS and i not in STREETS+EXTRA:continue
        p=[nodes[v.get('ref')] for v in w.findall('nd')]
        closed=p[0]==p[-1]
        t=tags(w)
        ways[i]=dict(id=i,name=t.get('name',''),xy=p[:-1] if closed else p,updated=w.get('timestamp','')[:10],closed=closed)
        ways[i].update({k:t[k] for k in ('building','building:part','building:levels','roof:shape','height','leisure','highway','addr:housenumber','addr:street') if k in t})
    for rel in xml.iter('relation'):
        i=int(rel.get('id'))
        if i in (11814819,11948662,177044):
            t=tags(rel)
            rels[i]=dict(id=i,name=t['name'],building=t['building'],updated=rel.get('timestamp','')[:10],
                         members=[(m.get('role'),int(m.get('ref'))) for m in rel.findall('member') if m.get('type')=='way'])
    for n in xml.iter('node'):
        x,y=nodes[n.get('id')]
        if (265<x<616 and -11.95<y<15.3 or 530<x<610 and -47<y<=-11.95 or 448<x<610 and 15<y<20):
            t=tags(n)
            if t.get('natural')=='tree':
                trees.append(dict(id=int(n.get('id')),xy=[x,y],taxon=t.get('taxon') or t.get('species'),height=t.get('height')))
    assert set(ways)==set(BUILDINGS)|set(STREETS+EXTRA)
    assert len(rels)==3 and len(trees)>28
    obj=dict(credit='© OpenStreetMap contributors, ODbL 1.0',attribution='https://www.openstreetmap.org/copyright',
             licence='https://opendatacommons.org/licenses/odbl/1-0/',url=URL,
             snapshot_sha256=sha256(Path(source).read_bytes()).hexdigest(),
             transform='02_GIS/transform.json',units='Metres in the Wilkins frame. Closed rings omit the duplicate last vertex.',
             sources=SOURCES,notes=[
                 'Supplement for the southern view only. The base campus snapshot ends before the distal half of the avenue.',
                 'Camden Bloomsbury Conservation Area Appraisal, paragraphs 5.36–5.38, establishes the architectural sequence, street materials, relative storeys and mature tree cover.',
                 'University of London reports 209 feet and 19 levels for Senate House. The model crown is about 63.7 m. It is the whole tower height, not an independent survey of its inset stages.',
                 'Avenue trunk positions come from OSM nodes. Crown volumes, species where unmapped, window grids, roof plant, parapets and secondary service faces are interpreted.',
                 'The 20 and 21 m museum volumes use OSM height tags as indicative model values. Only two building parts near Montague Place are included.',
                 'The archive contains only selected ways and tree points. Relation references preserve context without adding unseen building mass.'],
             ways=[ways[i] for i in sorted(ways)],trees=sorted(trees,key=lambda t:t['xy']),relations=[rels[i] for i in sorted(rels)])
    FILE.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


def oriented(xy):
    p=[tuple(v) for v in xy]
    if sum(x*v-y*u for (x,y),(u,v) in zip(p,p[1:]+p[:1]))<0:p.reverse()
    return p


def section(a,b):
    x,y=a;u,v=b
    return Face((x+u)*.5,(y+v)*.5,atan2(v-y,u-x)),hypot(u-x,v-y)


def edges(p):
    return list(zip(p,p[1:]+p[:1]))


def lightwell_shell(rings,z0,z1,m):
    # Split the top and bottom at each x extremum, joining the inner and outer
    # rings by even/odd intersection pairing. Both courtyards stay open to sky.
    cross=[]
    for j,p in enumerate(rings):
        p=oriented(p)
        if j:p.reverse()
        for a,b in edges(p):
            verts=[(*a,z0),(*b,z0),(*b,z1),(*a,z1)]
            mesh('Brick returns',verts,[(0,1,2,3)],m)
            if abs(a[0]-b[0])>1e-6:cross.append((a,b))
    xs=sorted({v[0] for p in rings for v in p})
    for x0,x1 in zip(xs,xs[1:]):
        x=(x0+x1)*.5
        def at(e,u):
            (i,j),(k,l)=e
            return j+(u-i)*(l-j)/(k-i)
        rows=sorted([e for e in cross if min(e[0][0],e[1][0])<x<max(e[0][0],e[1][0])],key=lambda e:at(e,x))
        assert len(rows)%2==0
        for e,f in zip(rows[0::2],rows[1::2]):
            pts=[(x0,at(e,x0)),(x1,at(e,x1)),(x1,at(f,x1)),(x0,at(f,x0))]
            for z,side in ((z1,(0,1,2,3)),(z0,(3,2,1,0))):
                mesh('Well coping',[(u,v,z) for u,v in pts],[side],'lead' if z==z1 else m)


def windows(f,width,count,storeys,top,base,style,rng):
    """A glazed reveal has a projecting lintel, sill and dark return at this viewing range."""
    rise=(top-base)/storeys
    module=width/count
    w=module*(.486 if style=='holden' else .554)
    mat='steel' if style=='holden' else 'trim'
    for n in range(storeys):
        y=base+(n+.488)*rise
        h=rise*(.52 if n==storeys-1 else .606)
        for k in range(count):
            u=(k-(count-1)*.5)*module
            glazing=rng.choices(['glass','darkglass','glow'],weights=(57,40,3))[0]
            # Five sides and one lower sill. Dark reveals carry the horizontal shadow.
            vv=[f.p(u+dx*w/2,t,y+dz*h/2) for t in (-.017,.097) for dx,dz in ((-1,-1),(1,-1),(1,1),(-1,1))]
            mesh('Light',vv,[(4,5,6,7)],glazing)
            mesh('Window returns',vv,[(j,(j+1)%4,4+(j+1)%4,4+j) for j in range(4)],'iron')
            if style!='rear':
                f.b(u,.101,y-h/2,w+.18,.208,.109,mat,'Stone sill')
                if style in ('hall','classic'):
                    f.b(u,.112,y+.14*h,w,.055,.066,'sash','Steel transom')
        if style in ('hall','classic') and n in (0,storeys-2):
            f.b(0,.091,base+(n+1)*rise,width+.069,.372,.201,'trim','Cornice')


def frontage(idx,p,n,z,base,rng):
    close=idx in (40770441,40770437,28006263,413975404,413975405,413975406,413975407)
    for a,b in edges(p):
        f,w=section(a,b)
        if w<.37:continue
        f.b(0,-.036,z+.107,w,.284,.231,'granite' if idx in (1389773613,1389773617) else 'trim','Coping')
        if w<3.2 or z<7:continue
        if idx==413975405 and (f.y>-18 or f.x>513.9):continue
        if idx==413975406 and f.y>-16.3:continue
        # Group the short surveyed collinear segments of the principal fronts
        # below so evenly spaced bays span the entire façade.
        if idx==413975404 and f.y>-16.1:continue
        if idx==40770441 and f.y>-17.3:continue
        street=(f.x<428 and (-17.1<f.y<-12.1 or 7.25<f.y<12.22))
        if a[0]>626 and b[0]>626:
            if abs(f.s)>.70 and f.x<636:
                f.b(0,.11,1.86,w,.23,3.72,'granite','Plinth')
                if idx==1389773613:
                    # Western galleries have translucent cladding over a stone plinth.
                    f.b(0,.115,11.25,w,.32,13.92,'greybrick','Translucent façade')
                    for j in range(6):f.b(0,.314,4.548+j*2.56,w,.129,.183,'steel','Expressed frame')
                    continue
        if w<5.5 and not street:continue
        style='holden' if idx in SENATE else ('hall' if street else 'rear')
        count=max(1,round(w/(2.658 if style=='holden' else 2.86 if street else 3.724)))
        windows(f,w-.19,count,n,z,base,style,rng)
        if close and street:
            for y in (z-.537,z-.327):f.b(0,.127,y,w,.429,.122,'stone','Frieze')
        if idx in SENATE and n>=7:
            for j in range(count+1):f.b(w*(j/count-.5),.096,(base+z)*.5,.139,.245,z-base,'stone','Recessed pier')
    if idx==413975404:
        f,w=section((296.29,-15.31),(279.63,-15.33))
        for j in range(8):f.b(0,.013,.209+j*.47,w,.11,.448,'pale','Rusticated course')
        windows(f,w,5,n,z,base,'classic',rng)
        for height in (3.632,14.741,18.288):f.b(0,.127,height,w+.267,.611,.226,'pale','Projecting cornice')
        f.b(0,.186,1.493,1.636,.258,2.975,'door','Central entrance')
        for k in (-1,1):f.b(k*.982,.234,1.62,.306,.478,3.233,'trim','Door surround')
    if idx==40770441:
        for a,b in (((318.68,-16.239),(296.29,-15.966)),((345.12,-16.033),(323.11,-16.261)),((321.7,-14.734),(319.45,-14.732))):
            f,w=section(a,b);windows(f,w,8 if w>8 else 1,n,z,base,'hall',rng)
            for height in (3.521,20.692,23.453):f.b(0,.124,height,w+.23,.563,.231,'pale','Head band')
        f=Face(320.71,-14.738,pi)
        f.b(0,.347,3.244,3.694,1.147,.261,'trim','Porte cochère')
        f.b(0,.181,1.501,2.104,.211,3.075,'door','Entry')
        f.b(0,-6.751,z+1.24,44.177,6.647,2.483,'brick','Set-back attic')
        windows(f.offset(0,-3.415),43.58,15,1,z+2.421,z,'rear',rng)
        f.b(0,-6.75,z+2.515,44.35,6.786,.123,'lead','Attic roof')
    if idx in (40770437,28006263):
        x,y,w=(333.345,14.97,28.812) if idx==40770437 else (377.852,14.89,46.817)
        f=Face(x,y)
        f.b(0,0,z+1.337,w,6.761,2.693,'brick','Upper setback')
        windows(f.offset(0,3.39),w-.252,round(w/2.973),1,z+2.65,z,'classic',rng)
        f.b(0,0,z+2.734,w+.368,7.131,.179,'lead','Roof')
    if idx==413975406:
        for a,b in edges(p):
            f,w=section(a,b)
            if f.y<-16.15 or abs(f.c)<.43:continue
            f.b(0,.153,7.122,w+.04,.324,7.817,'glass','Bowed glass')
            for h in (3.32,7.139,11.052,14.77,18.19):f.b(0,.338,h,w+.111,.236,.172,'iron','Spandrel')
            f.b(-w/2,.317,10.71,.115,.22,15.114,'steel','Rib')
        f=Face(353.068,-13.896,pi)
        f.b(0,.209,1.565,5.489,.638,3.103,'darkglass','Entry')
        f.b(0,.831,3.141,7.631,1.476,.162,'steel','Ticket entrance canopy')
    if idx==413975405:
        # Surveyed Malet Street return steps in at the final 14 m.
        for a,b,k in (((500.34,-16.919),(431.68,-16.869),19),((514.29,-15.614),(500.34,-15.611),4),((514.12,-67.99),(514.29,-15.615),11)):
            f,w=section(a,b);windows(f,w-.232,k,4,z,base,'classic',rng)
            f.b(0,.094,14.58,w,.257,.52,'pale','Attic frieze')
            for j in range(k):
                u=(j-(k-1)*.5)*w/k
                f.b(u,.269,5.751,1.991,.484,.117,'stone','Balcony slab')
                f.b(u,.497,6.184,1.887,.09,.78,'iron','Metalwork')
    if idx==413975407:
        f=Face(396.17,-15.938,pi)
        for u in (-30.86,11.927):
            f.poly([(u-3.818,z-.044),(u+3.818,z-.044),(u,z+2.774)],-.577,.58,'brick','Roof gable')
        for j in range(18):f.b((j-8.5)*3.543,-1.788,z+.812,1.293,2.118,1.576,'lead','Dormer')


def avenue():
    # Compact, linked leafy crowns for the distant street. Interleaved branch fans
    # and smaller clusters keep the silhouette irregular against a bright sky.
    for variant in range(3):
        with prototype('Malet plane %d'%variant):
            rng=Random(619+variant)
            bend=rng.uniform(-.4,.4)
            beam('Trunk',(0,0,0),(bend,.16,4.712),.371,'bark',10,.206)
            for k in range(13):
                a=k*2.399+variant
                r=rng.uniform(1.88,3.957)*(1-k*.047)
                h=5.15+k*.607+rng.uniform(-.599,.489)
                x,y=cos(a)*r,sin(a)*r
                root=(bend*.844,.119,3.13+k*.119)
                fork=(x*.628,y*.628,h*.813)
                beam('Limb',root,fork,.127,'bark',6,.086)
                beam('Twig',fork,(x,y,h),.084,'bark',5,.028)
                for l in range(3):
                    q=a+l*2.094
                    u=x+cos(q)*1.173;v=y+sin(q)*1.173;z=h+rng.uniform(-.87,.83)
                    rad=rng.uniform(1.16,2.012)
                    vs=[];fs=[]
                    for m in range(6):
                        ph=pi*(m/5-.5)
                        for j in range(8):
                            t=j*tau/8+m*.25
                            dist=rad*rng.uniform(.741,1.315)*cos(ph)
                            vs.append((u+dist*cos(t),v+dist*sin(t),z+rad*1.079*sin(ph)))
                            if m:
                                e=m*8+j;f=m*8+(j+1)%8
                                fs.append((e-8,f-8,f,e))
                    mesh('London plane crown',vs,fs,rng.choice(('leaf1','leaf2','leaf2','leaf3','leaf4')))
    group(TREE)


def build(draft=False):
    src=json.loads(FILE.read_text(encoding='utf-8'))
    data={r['id']:r for r in src['ways']}
    # Skin only the new zone. Its flagstone base continues below every distant block.
    group(ROAD)
    box('Malet Street • campus edge',(499.446,18.428,-.138),(369.142,207.352,.198),'sidewalk')
    box('Malet Street • Montague return',(667.336,110.599,-.139),(76.742,23.949,.181),'aggregate')
    for i in STREETS:
        side=data[i]['name']!='Malet Street'
        for j,(a,b) in enumerate(zip(data[i]['xy'],data[i]['xy'][1:])):
            f,w=section(a,b);wide=8.42 if side else 7.93
            f.b(0,0,-.1072-j*.0003-(i%7)*.0002,w+.192,wide,.183,'asphalt','Carriageway')
            for s in (-1,1):
                if w>7:
                    f.b(0,s*(wide/2+.061),-.032,w-.069,.199,.137,'granite','Kerb')
                    f.b(0,s*(wide/2-.174),-.0109,w-.274,.061,.014,'ochre','Edge line')
                if w>21:
                    for j2 in range(int(w/6.21)):
                        f.b(w/2-3.41-j2*6.21,0,-.009,1.64,.081,.019,'pale','Centre dash')
    for i,(name,n,z,mat,_) in BUILDINGS.items():
        group(PREFIX+name)
        p=oriented(data[i]['xy']);rng=Random(i)
        base={877702983:50.347,877702984:57.116}.get(i,-.162)
        if i==40770441:
            lightwell_shell([p]+[data[ii]['xy'] for ii in EXTRA[:2]],base,z,mat)
        else:
            prism('Mapped exterior',p,base,z,mat)
        if i==183997720:
            for a,b in edges(p):
                f,w=section(a,b)
                f.b(0,0,.231,w,.217,.369,'granite','Boundary')
                for k in range(round(w/.359)):f.b(-w/2+k*.359,0,1.036,.047,.054,1.397,'iron','Picket')
                f.b(0,0,1.654,w,.081,.074,'iron','Rail')
            continue
        prism('Roof membrane',p,z+.001,z+.062,'lead')
        if not draft:frontage(i,p,n,z,base,rng)
    group(TREE)
    if not draft:avenue()
    have_native=any(k[0]=='Tilia • 0' for k in geo.DATA)
    for j,t in enumerate(src['trees']):
        x,y=t['xy']
        rng=Random(t['id'])
        if x<531 or y>-12:
            cyl('Tree pit',(x,y,.028),.978,.115,'granite',12)
            cyl('Mulch',(x,y,.091),.806,.039,'bark',12)
        if draft:
            cyl('Street tree',(x,y,3.11),.224,6.22,'bark',7)
            sphere('Crown',(x,y,8.248),(4.18,4.18,5.768),'leaf2',9,6)
        else:
            near=x<342 and have_native
            sc=rng.uniform(1.11,1.46) if near else rng.uniform(.811,1.161)
            instance(('Tilia • ' if near else 'Malet plane ')+str(j%3),
                     (x,y,.081),rng.random()*tau,(sc,sc,sc*rng.uniform(.921,1.13)))


if __name__=='__main__':
    if len(sys.argv)==3 and sys.argv[1]=='--extract':extract(sys.argv[2])
    else:
        build()
        print('Unique faces',sum(len(v[2]) for v in geo.DATA.values()),'Trees',len(geo.REFS))
