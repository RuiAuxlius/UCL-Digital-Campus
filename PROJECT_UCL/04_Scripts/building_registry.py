#!/usr/bin/env python3
"""Build the Bloomsbury building and parcel register. Python 3, standard library only.

Run python3 -B 04_Scripts/building_registry.py from PROJECT_UCL, or append --check.
Read the OSM snapshot and execute the architecture generators in memory. No Blender
installation or network connection is needed. The only output is BUILDING_REGISTRY.json.
"""
from pathlib import Path
from collections import defaultdict, Counter
from hashlib import sha256
from itertools import product
from math import atan2, degrees, hypot
import argparse
import importlib
import json
import re
import sys
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True
SRC = Path(__file__).resolve().parent
ROOT = SRC.parent
GIS = ROOT / '02_GIS'
OUT = ROOT / '00_Project_Management' / 'BUILDING_REGISTRY.json'
sys.path.insert(0, str(SRC))
LEDGER = '01_Research/RESEARCH_DATABASE.md'
W = '01_Research/wings.md'
C = '01_Research/cruciform.md'
P = '01_Research/portico.md'
MAP = '02_GIS/README.md'
CO = '10 Central Campus / '
WIL = '03 Wilkins / '
LIB = '06 Main Library / Donaldson range'
CR = '06 Cruciform / '
DIST = '09 Bloomsbury / '
WARDS = CR+'Diagonal ward ranges'
TOWERS = CR+'Corbelled corner towers'
SPIRE = CR+'Stair lantern and central spire'
LODGE = CR+'Entrance lodge • Gower'
COURT = CR+'Terrace parapet and cast iron'
PORT = ['02 Wilkins / '+name for name in (
    '01 Return flights and cenotaph','02 Corinthian order','03 Octagon and library portal',
    '04 Pediment and entablature','05 Drum and glazed cupola','06 Lantern and flag')]
LEVEL = {0:'map_only', 1:'context_or_limited_scope', 2:'articulated_exterior', 3:'detailed_exterior'}
TYPE = {'building':'building', 'building_part':'building_part', 'site':'site',
        'landscape':'landscape', 'public_realm':'public_realm', 'gate':'gate'}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def raw_tags(snapshot):
    """OSM addresses and native names are kept separate from project labels."""
    root = ET.parse(snapshot).getroot()
    return {int(w.attrib['id']): {t.attrib['k']: t.attrib['v'] for t in w.findall('tag')}
            for w in root.findall('way')}


def polygon_stats(xy, closed, meta):
    pts = sorted(set(map(tuple, xy)))
    xx,yy = zip(*pts)
    a,b,c,d = min(xx),min(yy),max(xx),max(yy)
    x,y = (a+c)/2,(b+d)/2
    ox,oy = meta['wgs84_lon_lat']
    sx,sy = meta['metres_per_degree']
    nx,ny = meta['true_north_xy']
    def chain(points):
        out = []
        for x,y in points:
            while len(out)>1:
                u,v = out[-2]
                j,k = out[-1]
                if (j-u)*(y-v) > (k-v)*(x-u): break
                out.pop()
            out.append((x,y))
        return out
    # An edge of the minimum-area enclosing rectangle is parallel to a hull edge.
    hull = chain(pts)[:-1] + chain(reversed(pts))[:-1]
    rectangles = []
    for (i,j),(k,l) in zip(hull,hull[1:]+hull[:1]):
        n = hypot(k-i, l-j)
        if not n: continue
        u,v = (k-i)/n, (l-j)/n
        ex,ey = zip(*[(u*q+v*r, u*r-v*q) for q,r in pts])
        p,t = max(ex)-min(ex),max(ey)-min(ey)
        if t>p: p,t,u,v = t,p,-v,u
        bearing = degrees(atan2(ny*u-nx*v,nx*u+ny*v)) % 180
        rectangles.append((p*t,p,t,bearing))
    _,long,short,angle = min(rectangles) if rectangles else (0.,0.,0.,0.)
    area = abs(sum(i*l-j*k for (i,j),(k,l) in zip(xy,xy[1:]+xy[:1])))*.5
    return dict(bounds_xy_m={'x_min':a,'x_max':c,'y_min':b,'y_max':d},
                centre_xy_m=[round(x,3),round(y,3)],
                centre_wgs84_lon_lat=[round(ox+(ny*x-nx*y)/sx,7),round(oy+(nx*x+ny*y)/sy,7)],
                dimensions_xy_m=[round(c-a,3),round(d-b,3)],
                enclosing_rectangle_m=[round(long,3),round(short,3)],
                long_axis_bearing_deg_true=round(angle,2)%180 if short and long/short>1.06 else None,
                area_m2=round(area,2) if closed else None)


def geometry():
    """Read uncompiled geometry and instance transforms. Planting, text and people excluded."""
    import geo,landscape
    if geo.DATA or geo.REFS:
        raise RuntimeError('Run as a standalone process to avoid stale geometry.')
    # The planting pass alone needs mathutils for the meadow. The mapped lawn
    # prisms, café observatories and architectural modules run without it.
    original = landscape.planting
    landscape.planting = lambda gis: None
    try:
        for module in ('ground','wings','portico','cruciform','lodges','central','district','malet_vista'):
            importlib.import_module(module).build(draft=False)
    finally:
        landscape.planting = original
    bounds = {}
    instances = defaultdict(list)
    def extend(key, points):
        row = bounds.setdefault(key, [[float('inf')]*3,[-float('inf')]*3])
        for j in range(3):
            stream = points[j::3]
            if stream:
                row[0][j] = min(row[0][j],min(stream))
                row[1][j] = max(row[1][j],max(stream))
    for (proto,group,*_), (vertices,_,_,_) in geo.DATA.items():
        extend((bool(proto),proto or group),vertices)
    for proto,group,name,pos,rot,scale in geo.REFS:
        if name.startswith(('Gordon • plane','Tilia •','Bicycle ')):continue
        instances[(bool(proto),proto or group)].append((name,pos,rot,scale))
    done=set()
    def resolve(key):
        if key in done:return bounds[key]
        for child,pos,rot,scale in instances.get(key,[]):
            bb=resolve((True,child))
            scale = (scale,)*3 if isinstance(scale,(int,float)) else scale
            corners = [tuple(t*s for t,s in zip(pt,scale)) for pt in product(*zip(*bb))]
            extend(key,[v for p in geo.rotate(corners,pos,rot) for v in p])
        done.add(key)
        return bounds[key]
    keys = set(bounds) | set(instances)
    return {g:resolve((False,g)) for p,g in sorted(keys) if not p}


def union(groups,boxes):
    if not groups:return None
    return [[round(op(boxes[g][k][j] for g in groups),3) for j in range(3)]
            for k,op in enumerate((min,max))]


def catalogue(rows):
    """Curated match table. A matched collection by itself does not prove a site survey."""
    import district
    table = {}
    def entry(i,modules,docs,level,grade,group,desc,*,name=None,parent=None,
              role='independent',kind=None,datum=None,alias=(),evidence=None):
        assert i not in table and i in rows,(i,'duplicate or unknown way')
        table[i] = dict(modules=modules.split(),docs=docs if isinstance(docs,list) else [docs],
            level=level,grade=grade,groups=[group] if isinstance(group,str) else list(group),
            description=desc,label=name,parent=parent,role=role,kind=kind,
            datum=datum,alias=list(alias),evidence=evidence or grade)

    # Wilkins is the site outline. Its portico, roof and upper storeys overlap.
    upper=[WIL+s+' '+k for s in ('North','South') for k in ('Cloister','Junction')]
    entry(680050665,'portico wings central',[P,W],3,'B',PORT+upper+[LIB],
          'Composite of the main order, Octagon, cloisters, junctions and Donaldson Library. Rear elevations are interpreted.',
          kind='site',role='aggregate',evidence='A')
    entry(847530485,'portico',P,3,'B',PORT[:2],
          'Split flights, raised terrace, memorial, ten frontal Corinthian columns and two returns. Pediment recorded separately.',
          parent=680050665,evidence='A')
    entry(863414326,'portico',P,3,'B',PORT[3],
          'Upper pediment, entablature, coffered soffit and projecting flashings.',parent=847530485)
    entry(90022990,'portico',P,3,'B',PORT[1:],
          'Overlapping upper envelope, represented by the portal, pediment, drum, cupola and lantern.',
          parent=680050665,role='aggregate')
    entry(877709712,'portico',P,3,'B',PORT[2],
          'Octagonal shell and glazed library portal. No fitted internal rooms.',parent=90022990)
    entry(863414333,'portico',P,3,'B',PORT[4:],
          'Ribbed cupola, drum and lantern. Collection also includes the offset flagstaff.',parent=90022990)
    for i,side in ((877709713,'North'),(877709715,'South')):
        entry(i,'wings central',W,3,'B',WIL+side+' Cloister',
              'Eleven principal court bays, articulated orders, windows, relief joints and simpler rear arches.',
              parent=680050665,evidence='A')
    for i,side in ((877709709,'North'),(877709714,'South')):
        entry(i,'wings central',W,2,'C',WIL+side+' Junction',
              'Regularised corner range, brick rear return and roof plant. Small roof subparts unresolved.',
              parent=680050665,evidence='B')
    for i,side in ((50059489,'North'),(50059493,'South')):
        entry(i,'wings',W,3,'B','04 Quadrangle / '+side+' Wing',
              'Bowed entrance, engaged order, sash windows and light-well rails. '+
              ('Slade studios share this footprint. North lights are inferred.' if side=='North' else 'Outward service elevation is simplified.'),
              alias=['Slade School of Fine Art'] if side=='North' else [],evidence='A')
    entry(863414332,'wings',W,2,'C','04 Quadrangle / North Wing',
          'Three-level front range integrated with the wider Slade block. No separate prism.',
          name='North Wing • principal range',parent=50059489,role='integrated')
    for i,side in ((50059498,'North-West Wing'),(50059492,'Chadwick Building')):
        entry(i,'wings central',[W,LEDGER],3,'B','05 Gower / '+side,
              'Gower Street and court fronts, glazed link, paired terminal blocks, hipped slate roofs and service fittings.',
              alias=['Pearson Building (former name)'] if i==50059498 else ['South-West Wing'],evidence='A')
    entry(863414331,'wings central',W,2,'C',LIB,
          'Raised Donaldson reading-room range, lower side aisles, arched elevations and rooflights. One collection contains the whole library.',
          name='Main Library • central east return',alias=['Donaldson Library'],parent=680050665,role='integrated',evidence='B')
    for i,side,extent in ((863414327,'north','west bay'),(863414328,'south','west bay'),
                          (863414329,'north','long aisle'),(863414330,'south','long aisle')):
        entry(i,'wings central',W,1,'C',LIB,
              'Included in the full-width lower library shell. Independent subpart profile and exact levels are not resolved.',
              name='Main Library • '+side+' '+extent,parent=680050665,role='integrated')
    for i,side in ((4960709,'North'),(4960711,'South')):
        entry(i,'ground landscape',LEDGER,3,'B','07 Gardens / '+side+' Observatory',
              'Round kiosk, hatch, copper-toned shutter, ribs, café apron and tables. Collection includes outdoor furniture.')
    for i in (90021958,90021966):
        entry(i,'lodges',[W,LEDGER],3,'B','08 Gower Street / '+rows[i]['name'],
              'All four faces, arched openings, sashes, pitched roof, lantern, static clock and downpipes.')
    entry(847530474,'lodges',W,3,'B','08 Gower Street / Cast iron • principal gates',
          'Map line is the closed gate span. Geometry shows the leaves open. Shared collection includes the street railings.',
          name='Gower Street • principal gate',role='integrated',kind='gate')
    # West side. 863409197 deliberately remains map-only.
    entry(863409196,'cruciform',C,2,'B',[WARDS,TOWERS,SPIRE,LODGE,COURT],
          'Site envelope represented by diagonal wards, corner towers, spire, entrance lodge and four low courts. The west court 863409197 is omitted.',
          role='aggregate',kind='site',alias=['Former University College Hospital'],evidence='A')
    entry(27432119,'cruciform',C,2,'B',[WARDS,TOWERS,SPIRE],
          'Four-storey wards, attic gables, stair tower, spire and four corner towers. Ward collection includes low courts.',
          name='Cruciform • diagonal ward ranges',parent=863409196,evidence='A')
    entry(863409202,'cruciform',C,3,'B',LODGE,
          'Eastern entrance lodge, open porters’ arches and link corridor. Front strip remade as a canopy.',
          parent=863409196,evidence='A')
    for i in range(863409198,863409202):
        entry(i,'cruciform',C,1,'C',WARDS,
              'Low court slab and terrace cover only. Shared ward collection. No separate window study.',
              name='Cruciform • low court '+str(i)[-3:],parent=863409196,role='shared',datum=3.42)
    entry(40916732,'cruciform',C,2,'C','06 West street / Rockefeller • University Street',
          'Selected street fronts with rusticated base, articulated stone bands, pediment and sash inserts.',evidence='B')
    entry(37982218,'cruciform',C,1,'D','06 West street / Elizabeth Garrett Anderson Wing',
          'Two interpreted curtain-wall runs and plant screen on the mapped hospital footprint.',evidence='C')
    # Inner teaching ranges. Heights here are generator control levels, not field data.
    central = [
        (40269405,15.84,2,'B','Gower Place colonnade, end pavilions and stairs, attic and copper link. Reconstructed bay proportions.'),
        (40269406,14.34,1,'C','Curved corner and stone-faced perimeter. Secondary elevations are schematic.'),
        (847530492,16.05,2,'C','Brick teaching block, metal lights, stone base, Gower Court entrance and upper Gordon Street portion.'),
        (50059831,19.83,2,'C','Two double-skin glass elevations with projecting fins. Frit and precise optics omitted.'),
        (40205767,24.609,2,'C','Seven-level former hotel with brick façades, mansard lights and chimney stacks.'),
        (383553353,18.463,2,'C','Glazed entrance, piers and arched openings beneath the brick mass. Separate high stage enclosure.'),
        (681098586,19.504,2,'B','Street and garden bays, lower passage, glazing and roof photovoltaic array. No atrium interior.'),
        (681098584,17.43,2,'C','Stock-brick banding, regular metal windows and paired rooftop housings.'),
        (27702997,15.864,2,'B','Pediment, raised doorway, curved plant screen, 1923 South Gate and covered passage. Relief omitted.'),
        (27702973,21.924,2,'B','Mapped perimeter includes 21 Darwin bays and the nine-bay Roberts west frontage. Six model tiers differ from five tagged levels. The tower is a separate way.'),
        (27703147,16.746,2,'B','South Quad entrance, double flight, curved pediment, brick ranges and open undercroft to Malet Place.'),
        (27703112,14.20,2,'C','Pale-clad range with two principal elevations and projected cornice.'),
        (875290551,16.684,2,'C','Gabled brick volume with a pediment and articulated court-facing windows.'),
        (27703085,13.49,2,'C','Industrial brick frontage, four glazed tiers, hipped roof and adjoining steel stair. Rear simplified.'),
        (849005554,18.20,2,'C','Five-level Malet Place frontage and roof plant enclosures. Rear glazing is not documented.'),
        (27703019,31.044,2,'C','Eight exposed bands, glass stair spine, external flights, landings and roof plant. The Survey describes ten levels overall.'),
        (802236338,38.975,2,'C','Eleven-tier Corfiato tower, stone ribs and roof plant. The Gower Street wing is part of way 27702973.'),
        (802236339,19.443,2,'C','Five tiers, glazed café street front, terracotta solar blades and projecting entrance canopy.'),
        (90261098,16.431,2,'C','Eight shop bays, stone bands, upper oriels and turrets. Shopfront geometry and roofscape simplified.'),
        (28032242,19.076,1,'D','Distant volume across Torrington Place. Two indicative windowed elevations. Distinct from the UCL Student Centre.')]
    aliases={27702973:['Roberts west frontage (part)'],849005554:['Science Library','D. M. S. Watson Building'],
             90261098:['Former Dillon’s Bookshop'],28032242:['University of London Union'],40205767:['Former University Hotel']}
    for i,z,level,grade,description in central:
        groups=[CO+rows[i]['name']]
        if i==847530492:groups.append(CO+'Physics • Ramsay upper level')
        if i==27702997:groups.extend((CO+'South Gate • 1923',CO+'South Gate range'))
        if i==27703147:groups.append(CO+'Malet passage')
        entry(i,'central',W,level,grade,groups,description,datum=z,alias=aliases.get(i,[]),
              evidence='A' if i in (40269405,27702973,90261098) else 'C' if grade=='D' else 'B')
    entry(50059491,'central',W,2,'C',CO+'Physics • Ramsay upper level',
          'Raised Gordon Street end. The same collection carries lower-range windows and roof details.',
          name='Physics • Ramsay upper range',parent=847530492,role='shared',datum=20.14,evidence='B')
    for j,z in enumerate((14.728,14.932,14.824)):
        entry(591527747+j,'central',W,2,'C',CO+'Malet Place • houses '+str(j+1),
              'Stock-brick upper storeys, sashes, stucco base and chimney stacks. Four interpreted tiers conflict with the unverified OSM 10.5 m height tag.',
              name=str(33+j)+' Torrington Place • Malet Place return',datum=z,evidence='B')
    entry(90016554,'central',W,1,'C',CO+'Japanese Garden • ACBE roof',
          'Roof garden, paths, planting and bridge only. No below-grade laboratory architecture.',
          alias=['Japanese Garden roof terrace'],role='roof_only',datum=.689,evidence='A')
    for i,name in ((845163819,'Wilkins Terrace • west covered walk'),(845163820,'Refectory Cloister')):
        entry(i,'central',W,1,'C',CO+'Wilkins Terrace','Open colonnade and slab roof. Shared terrace collection.',
              name=name,role='shared',datum=4.927)
    for i,name in ((845163818,'Wilkins Terrace'),(849005543,'South Quadrangle'),
                   (878165843,'Anatomy Yard'),(849005549,'Malet Place')):
        entry(i,'central',W,2 if i==845163818 else 1,'C',
              [CO+'Wilkins Terrace'] if i==845163818 else [CO+'Public realm']+
              ([CO+'Malet Place • pavement',CO+'Torrington Place • South entrance'] if i==849005549 else []),
              {845163818:'Raised deck, trellis, seats and flight. Two covered walks are separate records.',
               849005549:'Mapped pedestrian surface, curb runs, bollards and an open south gate. Fronting buildings have separate entries.',
               849005543:'Open court surface. Temporary learning hub is omitted.',
               878165843:'Paved service-yard polygon between the teaching ranges.'}[i],
              role='shared',name=name,kind='public_realm',datum=.794 if i==845163818 else .008)
    for j in range(11):
        entry(1487825298+j,'ground landscape',LEDGER,2,'B','07 Gardens / Lawns • March 2026 outlines',
              'Mapped turf surface with generated blades and seat-wall detailing. Planting is indicative.',
              kind='landscape',role='shared',name='Main Quad • lawn %02d'%(j+1),datum=.09)
    entry(4253288,'district',LEDGER,1,'C',DIST+'Gordon Square • garden precinct',
          'Park footprint, boundary, walk and simplified plane trees. Street strips share the collection.',
          kind='landscape',role='shared',datum=.07)
    # district.build skips absent way IDs. Do the same here and expose the mismatch.
    skipped=[]
    for i,n,z,finish,style in district.PIECES:
        if i not in district.MAP:
            skipped.append(i)
            continue
        group=DIST+(rows[i]['name'] or 'Gordon terrace %s'%i)
        note='Procedural %s elevations with %s nominal tiers and %s finish. Windows, roof plant and cornices are indicative.'%(style,n,finish)
        if i==483804431:note+=' Deep brick reveals informed by 22 Gordon Street.'
        if i==27703173:note+=' This is the Foster Court block along Malet Place.'
        if i in (48161698,131667333):note+=' Gower Street terrace despite the generic Gordon terrace collection name.'
        if i==40205764:note+=' Auditorium outline 483804430 is not resolved as a separate mass.'
        entry(i,'district',LEDGER,1,'C' if i==483804431 else 'D',group,note,datum=z,
              evidence='B' if i==483804431 else 'C')
    entry(310882263,'district',LEDGER,1,'C',DIST+'Gibbs • Euston Road',
          'Manual six- and nine-level stepped bars joined by a steel and glass atrium. Aligned to the mapped plot, not extruded from it. Adjacent Wellcome Building is separate.',
          name='Gibbs Building • Wellcome Trust',alias=['215 Euston Road'],evidence='A')
    import malet_vista as mv
    extra='02_GIS/malet_vista.json'
    senate_groups=[]
    for i,(name,n,z,finish,desc) in mv.BUILDINGS.items():
        kind=('landscape' if i==183997720 else 'building' if i==40770441 else None)
        is_tower=i in mv.SENATE
        if is_tower:senate_groups.append(mv.PREFIX+name)
        entry(i,'malet_vista',extra,1 if is_tower or i in (1389773613,1389773617,413975407,183997720) else 2,
              'D' if i in (1389773613,1389773617,413975407) else 'C',mv.PREFIX+name,desc,
              name=name,kind=kind,parent=877702980 if is_tower else None,datum=z,
              evidence='A' if i==413975405 else 'C' if i in (1389773613,1389773617,413975407) else 'B')
    entry(877702980,'malet_vista',extra,2,'B',senate_groups,
          'Outer ring of Senate House relation 11948662. Nineteen partial volumes include a stepped tower. University of London records 209 ft overall, about 63.7 m. Interiors and minor rear parts are omitted.',
          name='Senate House • University of London',kind='site',role='aggregate',evidence='A')
    return table,skipped


def unmatched(i,r):
    # An unmodelled nested detail is not counted as a separate building.
    known = {
        863409197:('Cruciform • rear low court',863409196,'Absent from the four court prisms emitted by cruciform.py.'),
        877709710:('South Junction • mapped roof part',877709714,'Roof plant is schematic. This exact mansard outline is not emitted.'),
        877709711:('North Junction • mapped roof part',877709709,'Roof plant is schematic. This exact mansard outline is not emitted.'),
        483804430:('Christopher Ingold Auditorium',40205764,'Included inside the district envelope only. No separately articulated auditorium.'),
        569042370:('Gibbs • lift overrun 1',310882263,'Lift overrun not articulated.'),
        569042424:('Gibbs • lift overrun 2',310882263,'Lift overrun not articulated.'),
        848060317:(r['name'],None,'Temporary South Quad structure intentionally omitted pending current verification.')}
    name,parent,desc=known.get(i,(None,None,'Mapped footprint only. No corresponding architectural or parcel geometry identified.'))
    docs=[C] if i==863409197 else [W] if i in (877709710,877709711,848060317) else [LEDGER] if parent else []
    return dict(modules=[],docs=docs,level=0,grade='D',groups=[],description=desc,label=name,parent=parent,
                role='map_only',kind=None,datum=None,alias=[],evidence='C')


def prepare():
    main=json.loads((GIS/'main_quad.json').read_text())
    context=json.loads((GIS/'campus_context.json').read_text())
    meta=main['metadata']
    assert meta==context['metadata'] and digest(GIS/'campus.osm')==meta['snapshot_sha256']
    tags=raw_tags(GIS/'campus.osm')
    rows={};where=defaultdict(list)
    for k,f,items in [('polygons','campus_context',context['polygons']),('buildings','main_quad',main['buildings']),
                      ('lawns','main_quad',main['lawns']),('barriers','main_quad',main['barriers']),
                      ('routes','campus_context',context['routes'])]:
        for r in items:
            i=r['id']
            if k=='routes' and i not in (845163818,849005543,878165843,849005549):continue
            if k=='barriers' and i!=847530474:continue
            assert i not in rows or rows[i]==r
            rows[i]=r
            where[i].append('02_GIS/'+f+'.json#'+k)
    import malet_vista as mv
    extension=json.loads(mv.FILE.read_text(encoding='utf-8'))
    ids=set(mv.BUILDINGS)|{877702980}
    for r in extension['ways']:
        i=r['id']
        if i not in ids:continue
        assert i not in rows and r['closed']
        where[i].append('02_GIS/malet_vista.json#ways')
        rows[i]=r
        tags[i]=r
    assert ids.issubset(rows)
    table,skipped=catalogue(rows)
    boxes=geometry()
    features=[]
    for i,r in rows.items():
        t=tags[i]
        record=table.get(i) or unmatched(i,r)
        address=' '.join(t.get(k,'') for k in ('addr:housenumber','addr:street')).strip()
        address=address if t.get('addr:street') else None
        kind=record['kind'] or ('building_part' if 'building:part' in r else 'building' if 'building' in r else 'landscape')
        label=(record['label'] or r.get('name') or (address if t.get('addr:housenumber') else None)
               or 'Unnamed %s • way %d'%(kind.replace('_',' '),i))
        flag='curated' if record['label'] else 'osm_name' if t.get('name') else 'project_name' if r.get('name') else 'osm_address' if address and t.get('addr:housenumber') else 'anonymous'
        aliases=list(dict.fromkeys(v for v in record['alias']+[r.get('old_name'),t.get('old_name')] if v and v!=label))
        modules=['04_Scripts/'+file+'.py' for file in record['modules']]
        docs=list(dict.fromkeys(record['docs']+[MAP]))
        for p in modules+docs:assert (ROOT/p).is_file(),p
        assert kind in TYPE
        groups=record['groups']
        assert all(g in boxes for g in groups),(i,groups)
        # Only an exclusive collection or a union for an explicit site may provide an envelope.
        box=union(groups,boxes) if record['role'] in ('independent','aggregate') else None
        if box:
            span=[round(hi-lo,3) for lo,hi in zip(*box)]
            assert min(span)>0 and box[1][2]>0,(i,box)
        level=record['level']
        assert bool(level)==bool(groups)==bool(modules)
        value=r.get('height','')
        osm_h=float(value) if re.fullmatch(r'[0-9]+(?:[.][0-9]+)?',value) else None
        shape=polygon_stats(r['xy'],r['closed'],meta)
        feature=dict(osm_id=i,osm_type='way',url='https://www.openstreetmap.org/way/'+str(i),
            name=label,name_source=flag,osm_name=t.get('name') or None,aliases=aliases,address=address,
            kind=kind,parent_osm_id=record['parent'],source_layers=where[i],osm_updated=r['updated'],
            osm_tags={k:t[k] for k in ('building','building:part','building:levels','building:min_level',
                'building:levels:underground','height','roof:shape','roof:levels','leisure','landuse','highway') if k in t},
            plan=shape,height_m=63.70 if i==877702980 else None,osm_height_m=osm_h,
            height_source=extension['sources']['tower'] if i==877702980 else None,
            modeled=bool(level),representation=record['role'],completion_stage=level,modeling_status=LEVEL[level],
            facade_status=('not_applicable' if kind in ('landscape','gate','public_realm') or record['role']=='roof_only'
                           else ['not_modeled','simplified_or_partial','articulated_selected_faces','detailed_principal_faces'][level]),
            authenticity_grade=record['grade'],form_evidence_grade=record['evidence'],plan_position_grade='C',
            description=record['description'],model_scripts=modules,research_files=docs,model_collections=groups,
            model_control_z_m=record['datum'],model_bounds_xyz_m=box,model_spans_xyz_m=span if box else None,
            model_top_z_m=box[1][2] if box else None)
        if i in ids:
            feature['related_osm_relation_id']=(11948662 if i in mv.SENATE or i==877702980 else
                                               177044 if i in (1389773613,1389773617) else 11814819 if i==40770441 else None)
            feature['plan']['area_basis']='Gross outline of this way. Inner courtyards and nested volumes have not been subtracted.'
            feature['reference_urls']=[extension['sources'][k] for k in (
                ['senate','listing','tower'] if i in mv.SENATE or i==877702980 else
                ['museum'] if i in (1389773613,1389773617) else
                ['camden','lshtm'] if i==413975405 else
                ['camden','birkbeck'] if i in (40770437,28006263) else
                ['camden','trees'] if i==183997720 else ['camden'])]
        features.append(feature)
    by_id={f['osm_id']:f for f in features}
    assert len(by_id)==len(rows)==len(features)
    for f in features:
        assert not f['parent_osm_id'] or f['parent_osm_id'] in by_id
        if f['model_bounds_xyz_m']:
            lo,hi=f['model_bounds_xyz_m'];p=f['plan']['bounds_xy_m']
            assert lo[0]<p['x_max'] and hi[0]>p['x_min'] and lo[1]<p['y_max'] and hi[1]>p['y_min'],f['name']
    # Check the source collection names against the generator, not just the match table.
    used={g for f in features for g in f['model_collections']}
    ancillary=('01 Site / ','08 Court / ','02 Wilkins / 08 ','02 Wilkins / 09 ',
               '08 Gower Street / Kerbs','07 Gardens / Seat walls',mv.TREE,mv.ROAD)
    unassigned=sorted(g for g in boxes if g not in used and not g.startswith(ancillary))
    assert not unassigned,('Unregistered scene collections',unassigned)
    assert all(by_id[r['id']]['modeled'] for r in main['buildings']+main['lawns'])
    assert all(by_id[i]['modeled'] for i in (27703019,802236338,802236339,90261098,28032242,27703173,
        591527747,591527748,591527749,310882263,5090292,27432119,863409202))
    assert not by_id[863409197]['modeled']
    assert all(i not in by_id for i in skipped)
    def tally(key,features=features):
        return dict(sorted(Counter(str(f[key]) for f in features).items()))
    def sort_row(f):
        return (-f['completion_stage'],f['name'].casefold(),f['osm_id'])
    built=[f for f in features if f['modeled']]
    sources=sorted({'02_GIS/main_quad.json','02_GIS/campus_context.json','02_GIS/malet_vista.json','04_Scripts/geo.py',
                    '04_Scripts/building_registry.py'}|{p for f in built for p in f['model_scripts']})
    return dict(
        title='UCL Bloomsbury • building and parcel register',schema_version=1,
        scope='Full architecture generators. Each entry represents one OSM way, including parts, overlapping parent outlines, public surfaces and parks. Counts are not counts of freestanding buildings.',
        generate='python3 -B 04_Scripts/building_registry.py',
        summary=dict(context_polygons=len(context['polygons']),main_quad_building_ways=len(main['buildings']),
            additional_base_ways=len(features)-len(context['polygons'])-len(ids),malet_extension_ways=len(ids),total_ways=len(features),
            represented_ways=len(built),map_only_ways=len(features)-len(built),
            represented_by_kind=tally('kind',built),all_by_kind=tally('kind'),
            by_representation=tally('representation'),by_stage=tally('modeling_status'),
            by_authenticity=tally('authenticity_grade'),tagged_heights=sum(f['osm_height_m'] is not None for f in features),
            independently_verified_heights=sum(f['height_m'] is not None for f in features),registered_collections=len(used)),
        coordinate_frame=meta,malet_source={k:extension[k] for k in ('url','credit','snapshot_sha256','licence')},
        guide={
          'coverage':'The 223 context polygons are joined by way ID to main_quad buildings and lawns. The principal gate and four important mapped pedestrian decks are added. The southern supplement adds Malet Street buildings and parkland, including the Senate House outline and parts. Street linework, point trees, people, furnishings and temporary event objects are outside this register.',
          'location':'Plan dimensions are local X and Y extents in metres. Centre is the bounding-box midpoint, not a surveyed entrance. The minimum-area rectangle uses the convex hull. Long-axis true bearing is undirected, modulo 180°, omitted for near-square or linear shapes. Plan areas are unsigned and overlap.',
          'height_m':'Institutionally documented overall height only. Senate House is rounded from 209 feet. Null means unknown. OSM height tags are retained separately as osm_height_m. Level counts were never converted to measured heights.',
          'model_control_z_m':'Optional model-only top of a principal wall, deck or slab relative to local courtyard datum. Does not include all roofs, parapets or services.',
          'model_bounds_xyz_m':'[minimum XYZ, maximum XYZ] of assigned model collections in local metres. Includes roof equipment and attached elements such as rails or aprons. Instance bounds conservatively transform local boxes. Letter curves, modifiers, tree instances, bicycles and people are excluded. Shared or integrated subparts deliberately have no separate model envelope.',
          'model_top_z_m':'Highest Z of that collection envelope. This is generated geometry, not observed building height. model_spans_xyz_m includes any negative foundation allowance.',
          'representation':{'independent':'Attributable building or component collections. Further parts can overlap.',
               'aggregate':'Composite site or upper outline represented by other entries. Never sum as another building.',
               'integrated':'Architectural portion embedded in a larger shell or a shared gate assembly.',
               'shared':'Identifiable geometry in a collection shared with other features.',
               'roof_only':'The roof garden is represented. No below-grade laboratory rooms.',
               'map_only':'OSM data only, including unresolved nested details or omitted temporary installations.'},
          'completion_stage':{'0':'Map evidence only.','1':'Limited geometry, background proxy or partial architectural component.',
              '2':'Building-specific elevations, selected architectural details or designed landscape.',
              '3':'Principal faces and close-view detailing. Neither interiors nor conservation-level accuracy are implied.'},
          'grading':'A documented feature, B independently corroborated form, C visual or map estimate, D proxy or unbuilt. authenticity_grade describes the model representation. form_evidence_grade describes the strongest evidence for its type or identity, not its numerical dimensions. All map placements remain estimates.',
          'provenance':'Relative paths start at PROJECT_UCL. The hash list identifies the source revision used here. The register checks generated Python collections, not a saved Blender file.'},
        audit=dict(district_requested_ids_absent_from_snapshot=skipped,
                   result='Missing IDs were skipped by district.build and are excluded from represented counts.',
                   unassigned_architecture_collections=unassigned,
                   source_sha256={p:digest(ROOT/p) for p in sources}),
        records=sorted(features,key=sort_row))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true',help='Validate geometry and compare the existing register without writing.')
    args=parser.parse_args()
    registry=prepare()
    raw=json.dumps(registry,ensure_ascii=False,indent=2,allow_nan=False)+'\n'
    if args.check:
        if not OUT.exists() or OUT.read_text(encoding='utf-8')!=raw:
            sys.exit('Register missing or out of date. Rerun without --check.')
    else:
        OUT.write_text(raw,encoding='utf-8')
    print('CHECKED' if args.check else 'WROTE',OUT)
    print(json.dumps(registry['summary'],indent=2))


if __name__=='__main__':
    main()
