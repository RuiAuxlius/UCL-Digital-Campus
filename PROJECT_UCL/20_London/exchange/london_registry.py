"""Build the 011+002 spatial and institutional crosswalk without Blender.

Run python -B exchange/london_registry.py [--check] from 20_London.
The compact city rows are streamed from the geodata snapshot. GLB extent
measurements open JSON headers only, one at a time. No full model is loaded.
"""
from __future__ import annotations

import argparse
import ast
from collections import Counter, defaultdict
import gc
import gzip
import hashlib
import json
import math
from pathlib import Path
import re
import struct
from urllib.parse import unquote, urlsplit

from registry_estates import AREA, OWNER, MAP, LIB, SWC, POLICY, MANAGED, LIBRARIES, NOTES, PREVIOUS
from registry_places import SCHEDULE, PRIORITY, INDEX_SHA, FRONTAGES

HERE=Path(__file__).resolve().parents[1]
ROOT=HERE.parent
EXPORT=ROOT/'17_Exports/London'
MANAGEMENT=ROOT/'00_Project_Management'
LEGACY=MANAGEMENT/'BUILDING_REGISTRY.json'
REGISTRY=MANAGEMENT/'LONDON_BUILDING_REGISTRY.json'
GUIDE=MANAGEMENT/'LONDON_REGISTRY.md'
B='Bloomsbury'
E='UCL East'


def read(s):
    p=HERE/s
    with (gzip.open(p,'rt',encoding='utf-8') if p.suffix=='.gz' else p.open(encoding='utf-8')) as f:
        return json.load(f)


def sha(p):
    with (HERE/p).open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def require(ok, description):
    if not ok:
        raise ValueError(description)


def coord_systems():
    d=read('../02_GIS/transform.json')
    return {
        B:dict(origin_lon_lat=d['wgs84_lon_lat'],m_per_degree=d['metres_per_degree'],
               bearing_of_y=d['y_bearing_from_true_north_deg'],source='02_GIS/transform.json'),
        E:dict(origin_lon_lat=[-.011,51.5384],m_per_degree=[69383,111260],
               bearing_of_y=0,source='19_Campus/east/parse.py')
    }


SYSTEMS=coord_systems()
T=math.radians(SYSTEMS[B]['bearing_of_y'])
C,S=math.cos(T),math.sin(T)


def ll(xy,site=B):
    x,y=xy[:2]
    en=(C*x+S*y,-S*x+C*y) if site==B else (x,y)
    sys=SYSTEMS[site]
    return [round(o+v/k,7) for o,v,k in zip(sys['origin_lon_lat'],en,sys['m_per_degree'])]


def refs(s):
    return [] if s=='-' else list(map(int,s.split(',')))


def plan(xy):
    x,y=zip(*xy)
    return [[round(min(x),3),round(min(y),3)],[round(max(x),3),round(max(y),3)]]


def merge(dst,box):
    if box is None:
        return dst
    if dst is None:
        return [list(row) for row in box]
    return [[f(a,b) for a,b in zip(d,p)] for f,d,p in zip((min,max),dst,box)]


def multiply(parent,m):
    if parent is None:
        return m
    if m is None:
        return parent
    return [sum(parent[i+4*k]*m[k+4*j] for k in range(4)) for j in range(4) for i in range(4)]


def campus_extent(bounds,m):
    """Affine transform of glTF accessor boxes, then (X,Y,Z) -> (X,-Z,Y)."""
    lo,hi=bounds
    if m is not None:
        p=m[12:15]
        q=p.copy()
        for i in range(3):
            for j in range(3):
                a=m[4*j+i]
                p[i]+=a*(lo[j] if a>=0 else hi[j])
                q[i]+=a*(hi[j] if a>=0 else lo[j])
        lo,hi=p,q
    return [[lo[0],-hi[2],lo[1]],[hi[0],-lo[2],hi[1]]]


def measure(part):
    """Static geometry and nested mesh instances only. Skip global East offset."""
    path=EXPORT/part['file']
    with path.open('rb') as f:
        magic,v,n,l,j=struct.unpack('<4sIIII',f.read(20))
        require((magic,v,j)==(b'glTF',2,0x4E4F534A) and n==path.stat().st_size==part['bytes'],path)
        d=json.loads(f.read(l))
    extra=d['asset']['extras']
    labels=part['collections']
    require(extra['collections']==labels and part['part']==extra['part'],path)
    indices={label:i for i,label in enumerate(labels)}
    require(len(labels)==len(indices),path)
    boxes=[None]*len(labels)
    meshes=[]
    for mesh in d['meshes']:
        acc=None
        for prim in mesh['primitives']:
            pos=d['accessors'][prim['attributes']['POSITION']]
            acc=merge(acc,[pos['min'],pos['max']])
        meshes.append(acc)

    def visit(i,prefix='',last=None,parent=None):
        node=d['nodes'][i]
        require(not {'translation','rotation','scale'}.intersection(node), ('unexpected TRS',path,i))
        pathkey=prefix+' / '+node['name'] if prefix else node['name']
        owner=indices.get(pathkey,last)
        m=multiply(parent,node.get('matrix'))
        if 'mesh'in node:
            require(owner is not None,('unassigned mesh',path,pathkey))
            boxes[owner]=merge(boxes[owner],campus_extent(meshes[node['mesh']],m))
        for child in node.get('children',()):
            visit(child,pathkey,owner,m)
    require(d['scenes'][d.get('scene',0)]['nodes']==[0],path)
    for child in d['nodes'][0]['children']:
        visit(child)
    return boxes


def get_batches():
    require(sha(EXPORT/'index.json')==INDEX_SHA,'GLB collection order needs review')
    manifest=read(EXPORT/'index.json')
    out={}
    for p in manifest['parts']:
        key=p['part'].split('_')[0]
        if key.startswith('E') or (key.startswith('B') and int(key[1:])<=23):
            boxes=measure(p)
            out[key]=dict(path='17_Exports/London/'+p['file'],site=E if p['site']=='East' else p['site'],sha256=p['sha256'],
                          batches=p['collections'],local_envelopes_m=[rounded(a) for a in boxes])
            gc.collect()
    return out


def rounded(box):
    if box is None:
        return None
    return [[(f(x*1000)/1000) for x in edge] for f,edge in zip((math.floor,math.ceil),box)]


def ranges(s):
    for item in s.split(','):
        r=list(map(int,item.split('-')))
        yield from range(r[0],r[-1]+1)


def selected(parts,tags,site):
    bounds=None
    for tag in tags:
        k,ix=tag.split(':')
        part=parts[k]
        require(part['site']==site,tag)
        boxes=part['local_envelopes_m']
        ids=range(len(boxes)) if ix=='*' else ranges(ix)
        for i in ids:
            bounds=merge(bounds,boxes[i])
    if not tags:
        return dict(selectors=[])
    require(bounds is not None,tags)
    return dict(selectors=tags,envelope_m=bounds,span_m=[round(b-a,3) for a,b in zip(*bounds)])


def room_schedule(data):
    plan={}
    for row in SCHEDULE.strip().splitlines():
        slug,f,*tags=row.split()
        require(slug not in plan,slug)
        plan[slug]=dict(footprints=refs(f),selectors=tags)
    require(set(plan)==set(p['key'] for p in data['places'])>=set(PRIORITY),'access key drift')
    return plan


def read_routes(data,site):
    scene=data['scenes'][site]
    log=read(scene['log'])
    audit=read(scene['walk_audit'])
    require(log['sha256']==audit['sha256']==scene['scene_sha256'],scene['scene'])
    paths={}
    cams={}
    base={}
    if site==B:
        tree=ast.parse((ROOT/'04_Scripts/cameras.py').read_text('utf-8'))
        rows=next(ast.literal_eval(node.value) for node in tree.body if isinstance(node,ast.Assign)
                  and any(getattr(t,'id','')=='CAMS' for t in node.targets))
        base={str(i):dict(name=row[0],eye=list(row[1]),target=list(row[2]),lens=row[3])
              for i,row in enumerate(rows,1) if i not in (11,21,28)}
    for rec in data['places']:
        if rec['campus']!=site:
            continue
        for camera in rec['cameras']:
            k=str(camera['id'])
            lens=log['cameras'].get(k) or base[k]
            require(camera['status']=='checked' and k in audit['shots'] and lens['name']==camera['name'],
                    ('unverified camera',k,rec['key']))
            for m in ('eye','target'):
                if m in camera:
                    require(math.dist(lens[m],camera[m])<.001,(site,k,m,lens[m],camera[m]))
            cams[k]=dict(name=lens['name'],eye=lens['eye'],target=lens['target'],lens_mm=lens['lens'],
                         source='04_Scripts/cameras.py' if k not in log['cameras'] else scene['log'])
        for r in rec['routes']:
            name=r['name']
            track=log['tracks'][name]
            points=log['routes'][name]
            tr=audit['traces'][name]
            require(track['id']==r['id'] and track['frames']==tr['frames']==r['frames']
                    and not tr['flags'] and not r['flags'] and r['status']=='checked',(site,name))
            require(abs(r['length_m']-track['length'])<.01 and math.dist(r['first_eye'],points[0])<.001
                    and math.dist(r['last_eye'],points[-1])<.001,(site,'track mismatch',name))
            paths[str(r['id'])]={k:r[k] for k in ('name','first_eye','last_eye','frames','length_m','flags')}
    require(len(paths)==scene['cited_tracks']==scene['tracks']==len(log['tracks']),site+' paths')
    require(len(cams)==scene['cited_cameras'],site+' cameras')
    require(sum(p['frames'] for p in paths.values())==scene['frames'],site+' frames')
    return dict(walks=paths,cameras=cams),log.get('orchestra_pit')


def places(data,parts,atlas):
    plan=room_schedule(data)
    scenes={}
    pit=None
    for site in SYSTEMS:
        scenes[site],config=read_routes(data,site)
        if config:
            pit=config
        gc.collect()
    require(atlas['summary']['sha256']==data['scenes'][B]['scene_sha256'],'map version')
    points={s['key']:s for s in atlas['sites'] if s['action'][0]==0}
    out={}
    for place in data['places']:
        key=place['key']
        site=place['campus']
        base={k:place[k] for k in ('label','campus','group','scope','evidence','observed','entry_and_spaces',
                                   'limits','field_view','note','source','suggested_camera','suggested_checked_walk')}
        camera=place['suggested_camera']
        walk=place['suggested_checked_walk']
        cams=[c['id'] for c in place['cameras']]
        require(camera in cams and (HERE/base['note']).is_file() and base['source'].startswith('http'),key)
        chosen=scenes[site]['cameras'][str(camera)]
        direct=[r['id'] for r in place['routes'] if not r['nearby_only']]
        near=[r['id'] for r in place['routes'] if r['nearby_only']]
        require((walk in direct) if direct else walk is None,key+' walk')
        access=dict(cameras=cams,direct_walks=direct,nearby_walks=near,eye=chosen['eye'],target=chosen['target'],
                    approximate_eye_lon_lat=ll(chosen['eye'],site))
        if site==B:
            match=next((points[cam] for cam in [camera]+cams if cam in points),None)
            if match:
                access.update(atlas_camera=match['key'],atlas_pin=match['id'])
        tag=plan[key]
        out[key]=dict(**base,**access,footprints=tag['footprints'],**selected(parts,tag['selectors'],site))
    require(pit['circle_seats']+pit['stalls_seats']==497 and 1215 in out['theatre']['direct_walks']
            and 2080 in out['theatre']['cameras'],'theatre')
    out['theatre']['pit']=dict(note='research/Pit.md',layout=pit['layout'],circle=pit['circle_seats'],
                              stalls=pit['stalls_seats'],camera=2080,walk=1215,
                              **selected(parts,['B13:39-49'],B))
    return out,scenes


def facilities(locations,parts):
    area={}
    line_to_key={}
    for i,line in enumerate(MANAGED.strip().splitlines(),1):
        key='A%03d'%i
        n,postcode,title,selector=line.split('|')
        n=int(n)
        require(n not in line_to_key,line)
        line_to_key[n]=key
        rec=dict(title=title,postcode=postcode,places=[],footprints=[],note=NOTES.get(n,''))
        code=selector[0]
        if code=='=':
            keys=selector[1:].split(',')
            rec['places']=keys
            rec['footprints']=sorted(set(x for k in keys for x in locations[k]['footprints']))
            rec['scopes']=sorted(set(locations[k]['scope'] for k in keys))
            rec['state']='专题对应'
        elif code=='+':
            refs0,*tags=selector[1:].split()
            rec['footprints']=[j for j in refs(refs0) if j!=0]
            rec.update(selected(parts,tags,B))
            rec['state']='街面或外观'
        elif code in '#?':
            rec['footprints']=refs(selector[1:])
            rec['state']='街区体量' if code=='#' else '候选待核'
        else:
            require(selector=='-',selector)
            rec['state']='未建立对应'
        area[key]=rec
    require(len(line_to_key)==171 and set(NOTES)<=line_to_key.keys(),'facilities')
    lib={}
    for i,line in enumerate(LIBRARIES.strip().splitlines(),1):
        title,key,source=line.split()
        if key!='-':
            require('室内'in locations[key]['scope'] or '多层'in locations[key]['scope'],('library',key))
        lib['L%02d'%i]=dict(title=title,place=key if key!='-' else None,facility=line_to_key.get(int(source)))
    earlier={}
    for p in read('../19_Campus/coverage/coverage.json')['places']:
        k=p['code']
        linked=PREVIOUS.get(k,'').split()
        require(all(j in locations for j in linked),k)
        earlier[k]=dict(zh=p['zh'],en=p['en'],prior_address_only=p['address'],url=p['url'],places=linked)
        if k=='B03':
            earlier[k].update(model_address='Bernard Katz Building · Garden Room 3.4',
                              correction='旧场馆地址是活动入口。现归入花园对面的轮廓 681098584。')
        if not linked:
            earlier[k].update(field_view=p['field_priority'],scope='未确认有专门室内')
        if k=='P09':
            earlier[k].update(footprints=[132165777],scope='Chandler House 街区体量，未复原馆内')
    require(len(lib)==17 and len(earlier)==31,'library and previous lists')
    return area,lib,earlier


def blocks():
 dec=json.JSONDecoder()
 with gzip.open(HERE/'survey/city.json.gz','rt',encoding='utf8')as f:
  p='{"buildings":['
  assert f.read(len(p))==p
  data=''
  while True:
   if len(data)<16384:data+=f.read(65536)
   data=data.lstrip(' ,\n\r\t')
   if data[0]==']':break
   while True:
    try:item,end=dec.raw_decode(data);break
    except json.JSONDecodeError:
     rest=f.read(65536)
     if not rest:raise
     data+=rest
   yield item
   data=data[end:]


def osm_url(i):
    return 'https://www.openstreetmap.org/'+('way/' if i>0 else 'relation/')+str(abs(i))


def oid_refs(locations,area):
    by_site=defaultdict(list)
    by_area=defaultdict(list)
    for key,value in locations.items():
        for i in value['footprints']:
            by_site[i].append(key)
    for key,value in area.items():
        for i in value['footprints']:
            by_area[i].append(key)
    return by_site,by_area


def grounds(atlas):
    features=[a for a in atlas['landmarks'] if 'garden'in a]
    rings=read('atlas/geometry.json')['parks']
    out={}
    for a in features:
        xy=rings[a['garden']][1]
        # Map uses true north up, metres x10 and positive y towards the south.
        pts=[[(C*x+S*y)/10,(S*x-C*y)/10] for x,y in zip(xy[::2],xy[1::2])]
        out[a['osm']]=(a['title'],plan(pts),'atlas_park')
    del rings
    for p in read('../19_Campus/east/ways.json'):
        if p['id'] in [964277509,964277508]:
            title='Marshgate' if p['id']==964277509 else 'One Pool Street'
            out[p['id']]=(title,plan(p['xy']),'east_osm')
    return out


def elevations(parts):
    objects={}
    for s in FRONTAGES.strip().splitlines():
        labels,*tags=s.split()
        for k in refs(labels):
            require(k not in objects,k)
            objects[k]=selected(parts,tags,B)
    return objects


def gap(a,b):
    """Lower bound on XY separation. A zero is never used as proof of identity."""
    return round(math.hypot(*(max(0.,a[0][i]-b[1][i],b[0][i]-a[1][i]) for i in range(2))),2)


def city(locations,area,atlas,front,parts):
    """Avoid uncompressing the city into memory and duplicating every OSM ring."""
    by_site,by_area=oid_refs(locations,area)
    district=read('logs/UCL_011_district.json.gz')
    require(district['field_names']==['id','tile','band','style','material','storeys','basis','origin_z','eaves_z'],'district version')
    ctx={r[0]:r for r in district['rows']}
    require(len(ctx)==len(district['rows']),'duplicate district IDs')
    del district
    labels={n['osm']:n for n in atlas['institutions']+atlas['landmarks']}
    extra=grounds(atlas)
    legacy={}
    lookup={label:f'{k}:{j}' for k,part in parts.items() for j,label in enumerate(part['batches'])}
    for n in read(LEGACY)['records']:
        i=n['osm_id']
        require(i not in legacy and n['osm_type']=='way',i)
        rect=n['plan']['bounds_xy_m']
        legacy[i]=dict(name=n['name'],former_status=n['modeling_status'],former_grade=n['authenticity_grade'],
                      legacy_parent=n['parent_osm_id'],
                      legacy_plan_xy_m=[[rect['x_min'],rect['y_min']],[rect['x_max'],rect['y_max']]])
        same=[lookup[label] for label in n['model_collections'] if label in lookup]
        if same:
            shared=selected(parts,same,B)
            if gap(legacy[i]['legacy_plan_xy_m'],shared['envelope_m'])==0:
                legacy[i]['same_names_intersect_xy']=same
    require(len(legacy)==258,'legacy')
    rows={}
    for building in blocks():
        i=building['id']
        require(i not in rows,i)
        p=building['xy']
        geo=ll(p)
        if i in labels:
            require(math.dist(geo,labels[i]['lonLat'])<2e-6,('position',i,geo,labels[i]['lonLat']))
        # XY rectangle describes the base polygon, not a measured facade.
        rect=plan(building['rings'][0])
        address=' '.join(k for k in [building['number'],building['street']] if k)
        d=ctx.get(i)
        state='district' if d else 'not_in_district'
        rows[i]=[B,building['name'],address,building['kind'],p,geo,rect,building['h'],building['basis'],
                 building['ground'],state,d[1] if d else None,d[5] if d else None,
                 d[7:9] if d else None]
    count=len(rows)
    require(count==atlas['summary']['counts']['footprints'] and ctx.keys()<=rows.keys(),'district coverage')
    for i,rec in legacy.items():
        if i not in rows and i not in extra:
            extra[i]=(rec['name'],rec['legacy_plan_xy_m'],'legacy_plan')
    for i,(name,rect,state) in extra.items():
        if i not in rows:
            site=E if state=='east_osm' else B
            p=[round((a+b)*.5,3) for a,b in zip(*rect)]
            rows[i]=[site,name,'','',p,ll(p,site),rect,None,None,None,state,None,None,None]
    require(labels.keys()<=rows.keys(),'atlas')
    require(front.keys()<=rows.keys(),'frontages')
    require(by_site.keys()<=rows.keys(),('missing access reference',by_site.keys()-rows.keys()))
    require(by_area.keys()<=rows.keys(),('missing estate reference',by_area.keys()-rows.keys()))
    for i,rec in legacy.items():
        rec['new_basis']=rows[i][10]
        rec['places']=by_site.get(i,[])
    for i,row in rows.items():
        keys=by_site.get(i,[])
        fac=by_area.get(i,[])
        other=[k for k in fac if area[k]['state']=='街面或外观']
        scopes=sorted(set(locations[k]['scope'] for k in keys))
        if keys:
            status='专题关联'
        elif other or i in front:
            status='街面或外观'
        elif i in ctx:
            status='街区体量'
        elif legacy.get(i,{}).get('same_names_intersect_xy'):
            status='旧分件线索'
        else:
            status='仅定位或待核'
        grades=sorted(set(locations[k]['evidence'] for k in keys)) or (['C'] if other or i in front else ['D'])
        row.extend([status,keys,fac,scopes,grades,labels[i]['id'] if i in labels else None])
    for k,f in area.items():
        if f['state']=='街区体量':
            require(set(f['footprints'])<=ctx.keys(),('not district',k,f))
    for table in [locations,area,front]:
        for key,g in table.items():
            if 'envelope_m' in g:
                host=g.get('footprints',[key])
                g['footprint_xy_gaps_m']=[gap(rows[j][6],g['envelope_m']) for j in host]
                for j in host:
                    require(rows[j][0]==g.get('campus',B),('campus',key,j))
    fields='campus name address kind xy_m approx_lon_lat bounds_xy_m profile_height_m height_source base_terrain_m geometry_source district_tile district_levels district_base_eaves_z_m status places facilities place_scopes evidence atlas_pin'.split()
    require(all(len(a)==len(fields) for a in rows.values()),'city schema')
    return dict(fields=fields,by_signed_osm=rows,city_count=count,district_count=len(ctx)),legacy


def check_exports(scenes,parts):
    audit=read(EXPORT/'audit.json')
    require(audit['manifestSHA256']==INDEX_SHA,'geometry audit out of date')
    for key,scene in scenes.items():
        require(audit['ledger']['East' if key==E else key]['sha256']==scene['scene_sha256'],'GLB scene')
    report={r['file']:r for r in read(EXPORT/'khronos.json')}
    for entry in parts.values():
        r=report[Path(entry['path']).name]
        require(entry['sha256']==r['sha256'] and not (r['numErrors'] or r['numWarnings']),entry['path'])
    pit=audit['checks']['B13Assembly']
    require(pit['distinctSeats']==497 and pit['layout']=='Full' and pit['instrumentKits']==13,'pit audit')


def build():
    raw=read('research/access.json')
    atlas=read('atlas/register.json')
    parts=get_batches()
    check_exports(raw['scenes'],parts)
    places_by_key,tracks=places(raw,parts,atlas)
    area,lib,prev=facilities(places_by_key,parts)
    front=elevations(parts)
    gc.collect()
    catalog,legacy=city(places_by_key,area,atlas,front,parts)
    groups=Counter(p['scope'] for p in places_by_key.values())
    indoors={'局部室内','多层局部'}
    matched_models=[x for x in area.values() if set(x.get('scopes',[]))&indoors]
    rows=catalog['by_signed_osm']
    reach_map={str(s['osm']):{k:s[k] for k in ('title','zh','cat','id','source')}
               for s in atlas['institutions']+atlas['landmarks']}
    for n in atlas['institutions']:
        require(n['id']==rows[n['osm']][-1],('map duplicate',n['id']))
    boundaries=Counter()
    for collection in (places_by_key,area,front):
        for slug,g in collection.items():
            for distance in g.get('footprint_xy_gaps_m',[]):
                require(distance<=.06,('check host and selected groups',slug,distance))
                boundaries['xy_intersect' if distance==0 else 'small_gap']+=1
    for code,f in area.items():
        f['direct_walks']={slug:places_by_key[slug]['direct_walks'] for slug in f['places']}
    for code,z in lib.items():
        if z['place'] and z['facility']:
            require(z['place'] in area[z['facility']]['places'],('library address',code))
    count=dict(places=len(places_by_key),site_counts=Counter(p['campus'] for p in places_by_key.values()),
               scopes=groups,priorities=len(PRIORITY),direct_walks_available=sum(bool(p['direct_walks']) for p in places_by_key.values()),
               checked_paths=sum(len(s['walks']) for s in tracks.values()),
               referenced_cameras=sum(len(s['cameras']) for s in tracks.values()),
               camera_map_links=sum('atlas_pin' in p for p in places_by_key.values()),
               related_campus_or_city_footprints=len(rows),city_footprints=catalog['city_count'],
               city_parameterized=catalog['district_count'],ledger_sources=Counter(r[10] for r in rows.values()),
               visible_scope=Counter(r[14] for r in rows.values()),height_source=Counter(r[8] for r in rows.values() if r[8]),
               city_institutions=atlas['summary']['counts']['categories'],osm_designations=len(reach_map),
               additional_frontage_refs=len(front),public_estates=Counter(a['state'] for a in area.values()),
               estates_with_partial_nonhistoric_indoor_evidence=len(matched_models),
               library_headings=len(lib),library_partial=sum(bool(n['place']) for n in lib.values()),
               prior_places=len(prev),prior_linked=sum(bool(p['places']) for p in prev.values()),
               legacy_footprints=len(legacy),parts_read=len(parts),collection_bounds=sum(len(d['batches'])for d in parts.values()),
               envelope_checks=boundaries)
    require(len(PRIORITY)==len(set(PRIORITY)) and len(parts)==26,'selector coverage')
    checks=[
        '00_Project_Management/BUILDING_REGISTRY.json','04_Scripts/cameras.py','02_GIS/transform.json',
        '17_Exports/London/index.json','17_Exports/London/audit.json','17_Exports/London/khronos.json',
        '19_Campus/coverage/coverage.json','19_Campus/east/ways.json','19_Campus/east/parse.py',
        '20_London/survey/city.json.gz','20_London/logs/UCL_011_district.json.gz',
        '20_London/research/access.json','20_London/atlas/register.json','20_London/atlas/geometry.json',
        '20_London/exchange/registry_estates.py','20_London/exchange/registry_places.py',
        '20_London/exchange/london_registry.py'
    ]
    for scene in raw['scenes'].values():
        checks.extend(['20_London/'+scene[k] for k in ('log','walk_audit')])
    resources=dict(status='Project evidence for a partial virtual reconstruction, not a complete official estate inventory.',
                   area_index=AREA,property_register=OWNER,library_index=LIB,policy=POLICY,official_maps=MAP,swc=SWC,
                   objects='https://www.openstreetmap.org/{way|relation}/{abs(signed_id)}',
                   terms='© OpenStreetMap contributors, ODbL 1.0. Includes Environment Agency lidar. Contains OS data © Crown copyright and database right. Contains public sector information licensed under the Open Government Licence v3.0.',
                   documentation='00_Project_Management/LONDON_REGISTRY.md',
                   source_sha256={p:sha(ROOT/p) for p in checks})
    return dict(schema='UCL.London.registry.011-002.1',summary=count,sources=resources,
                units='metres',coordinates=SYSTEMS,scenes=raw['scenes'],sections=raw['sections'],
                evidence=raw['evidence'],priority=PRIORITY,places=places_by_key,walk_and_camera_index=tracks,
                managed_addresses=area,library_services=lib,earlier_targets=prev,map_designations=reach_map,
                supplementary_frontages=front,legacy_crosswalk=legacy,parts=parts,footprints=catalog)


def clean(x):
    return str(x).replace('|','／').replace('\n',' ').strip()


def describe(p):
    if p.get('atlas_pin'):
        return '[{}](../20_London/atlas/index.html#{})'.format(clean(p['label']),p['atlas_pin'])
    return '[{}](../20_London/research/Access.md#area-{})'.format(clean(p['label']),p['group'].lower())


def glb(p):
    return ' '.join('[{}](../17_Exports/London/index.html#{})'.format(k,k)
                    for k in dict.fromkeys(t.split(':')[0] for t in p.get('selectors',[]))) or '—'


def hosts(r):
    return ' '.join('[{}]({})'.format(n,osm_url(n)) for n in r.get('footprints',[])) or '—'


def metric(v,sep=' × '):
    return sep.join('{:.1f}'.format(i) for i in v)


def dimensions(r):
    return metric(r['span_m']) if 'span_m' in r else '—'


def route(r):
    ids=r['direct_walks']
    if ids:
        return '、'.join(map(str,ids))
    if r['nearby_walks']:
        return '附近 '+ '、'.join(map(str,r['nearby_walks']))
    return '—'


def thousands(n):
    return '{:,}'.format(n)


def guide(d):
    s=d['summary']
    f=d['managed_addresses']
    p=d['places']
    counts=s['public_estates']
    n=s['site_counts']
    sc=s['scopes']
    linked=s['estates_with_partial_nonhistoric_indoor_evidence']
    x=[]
    put=x.append
    put(f"""# UCL 双校区建筑与场所登记

[查 164 处空间](#rooms)　[按校方设施地址查](#estate)　[图书馆](#library)　[上版待做项目](#prior)　[证据与校核](#verification)　[结构化总表]({REGISTRY.name})

这份登记把**模型里可以站在哪里**与**校方公开列出哪些场所**分开记录。Bloomsbury 有 {n[B]} 条专题记录，UCL East 有 {n[E]} 条，含房间、花园、街道、周边机构和远眺。一个建筑可以有多条记录。**目前没有整所 UCL 的逐栋逐室复原。**

- {sc['局部室内']} 处局部室内，{sc['多层局部']} 处跨层片段，另有 {sc['历史室内']} 处历史室内。其余为 {sc['室外步行']} 处室外步行、{sc['外观']} 处外观和 {sc['远景']} 处远景。所有室内都有未还原部分。
- 校方管理页整理的 {len(f)} 行中，{linked} 行至少对应一处非历史的室内片段。其他行有仅外观、街区体量、部分关联和未能核对的情形。该口径无法换算为全校完成百分比。
- 官方图书馆服务页列出的 {s['library_headings']} 项中，{s['library_partial']} 项有室内片段，包括 Student Centre。专题总数与设施行数、服务项数不能相加。
- 模型按 [UCL_011](../20_London/logs/UCL_011.json) 与 [UCL_East_002](../20_London/east/logs/UCL_East_002.json) 分开编号。CAM 是静态机位，路线号控制各自时间线。地面与楼梯检查只覆盖模型里的指定路线。现实门禁、施工和无障碍条件请查校方。

## 从主庭院开始

先试 Bloomsbury 的路线 116，从 Gower Street 穿过校门与庭院，经台阶、柱廊和 Flaxman 到 Donaldson。路线 99、106、97 可串看 Student Centre、日本花园及 Garden Room。另开东校区工程查看 Marshgate 与 One Pool Street。

[地图与机位](../20_London/atlas/index.html)　[详细路线与实地补拍](../20_London/research/Access.md)　[分区取用](../17_Exports/London/index.html)　[扫描配准](../17_Exports/London/Field/align.html)

**重点地点**　坐标为静态机位的本地 x、y、z，单位米。它可能站在对街或楼外。尺寸为所选模型集合在 x、y、z 的包围跨度，可能包含窗外构件、楼梯和旁边房间，不应用作房间净尺寸。数字四舍五入到 0.1 米，仅为比较模型。楼体轮廓、高程和坐标系另见总表。

| 场所 | CAM 与眼点 | 推荐路线 | 集合跨度（米） | 模型分区 | 空间入口和范围 |
|---|---|---|---|---|---|""")
    for key in d['priority']:
        a=p[key]
        put(f"| {describe(a)} | {a['suggested_camera']} · {metric(a['eye'], ' / ')} | {a['suggested_checked_walk'] or '—'} | {dimensions(a)} | {glb(a)} | {clean(a['entry_and_spaces'])} |")
    put("""
**几处易混淆的位置**

- Garden Room 在本版按 [Bernard Katz 楼体](https://www.openstreetmap.org/way/681098584) 3.4 号房定位，经花园侧或 South Corner 到达。旧目录的 Wilkins South Cloisters 是活动通行地址。[场馆与平面依据](../20_London/research/gallery.md)分别说明 Garden Room、Jeremy Bentham Room、主图书馆及南北连接楼。
- 日本花园借用其下方生化工程中心的屋顶轮廓定位，不能由此推断有实验室可走。南庭与临时学习中心共用室外专题，只证明接近楼外的路线已经建好。
- Jeremy Bentham Room 是威尔金斯楼的活动厅。Auto-Icon 展柜在 Student Centre。Graduate Hub 由 South Wing 下行，厨房位于模型 South Junction 投影内。与它相对的是 [Print Room Café](../20_London/research/graduate.md)。
- Huntley 与 George Farha 在 Lewis’s 一组。Phineas、Gordon’s 与数学系共用 25 Gordon Street。Wilkins Lower Refectory 是主食堂。餐饮布置与运营时间可能变化。
- Bloomsbury Theatre 在这个总场景使用全开乐池，池座 341、楼座 156，模型共 497 座。可看 CAM 2080 与路线 1215。[乐池搭建和变体](../20_London/research/Pit.md)与[独立乐池机位](../20_London/atlas/index.html#p-bloomsbury-theatre-orchestra-pit)另列，避免重复计为楼宇。
- 考古图书馆在 Gordon Square 考古学院内，科学图书馆在 DMS Watson，Newsam 在 IOE。UCL East Library 在 Marshgate。Here East 是另一地点。

<a id="rooms"></a>

## 各楼入口、拍摄位置和证据

地点名链接到 Bloomsbury 同一条目已知的机位，地图有时选用该条目的另一个摄影角度。未设地图点的条目及东校区链接到路线手册对应节。专题名称下的小写键可在 JSON 的 places 中检索。路线标注“附近”表示只经过周边。破折号表示未建立单独对应。下列证据等级仅针对「已核对」一栏。

A 有校方、档案或测量依据。B 为多源比对。C 为比例或用途推算。D 为位置示意。相机与轮廓吻合不能提高实景证据等级。""")
    for group,title in d['sections'].items():
        put(f"""
### {group}　{title}

| 名称与检索键 | 现有范围 | CAM | 路线 | 模型分区 | 轮廓参考 | 已核对 | 有待核实或未做 |
|---|---|---|---|---|---|---|---|""")
        for k,a in p.items():
            if a['group']!=group:
                continue
            put(f"| {describe(a)}<br>{k} | {a['scope']} · {clean(a['entry_and_spaces'])} | {a['suggested_camera']} | {route(a)} | {glb(a)} | {hosts(a)} | [{a['evidence']}](../20_London/{a['note'].replace(' ','%20')}) · {clean(a['observed'])} | {clean(a['limits'])} |")
    put(f"""
<a id="estate"></a>

## 设施管理页与模型

以 [UCL 设施分区管理页]({AREA}) 的公开地址顺序为基准，以中文短称、门牌线索和邮编检索。A001 至 A{len(f)} 是本表临时行号。原页有多址合写、同楼异名、租赁单元和校外设施，公开表不保证完备。[正式楼宇登记说明]({OWNER}) 指向受限的管理系统。本项目未读取受限系统。方向和院系位置可另查 [校方地图]({MAP})。

专题对应 {counts['专题对应']} 行，含 {linked} 行局部室内，以及历史、室外和外观条目。另有 {counts['街面或外观']} 行仅确认单独制作的街面或外观，{counts['街区体量']} 行只核到街区外壳，{counts['候选待核']} 行仅有候选轮廓，{counts['未建立对应']} 行没有可靠对应。仅凭名称相似或地图机构标签不能断定校园产权。地址有冲突时保留说明，例如 [Sainsbury Wellcome Centre]({SWC}) 按机构公布的 25 Howland Street 定位。

| 本表号 | 设施线索 | 邮编线索 | 状态 | 专题或分区 | 轮廓线索 | 注记 |
|---|---|---|---|---|---|---|""")
    for k,a in f.items():
        if a['places']:
            state='、'.join(a['scopes'])
            dest=' · '.join(describe(p[j]) for j in a['places'])
        else:
            state=a['state']
            dest=glb(a)
        put(f"| {k} | {clean(a['title'])} | {a['postcode']} | {state} | {dest} | {hosts(a)} | {clean(a['note'])} |")
    put(f"""
<a id="library"></a>

## 图书馆与学习服务

按 [Library Services 场所页]({LIB}) 逐项核对。Student Centre、Cruciform Hub、跨地点的 Special Collections 均在此列。[图书馆规章]({POLICY}) 还涉及其他服务地点，不能把网页标题数当作所有藏书地址的分母。表中“无专门室内”也可能只是同一楼体做过别的用途。部分地点的门牌和邮编采用不同地址格式。

| 项目 | 场馆线索 | 管理表 | 专题 | CAM | 路线 |
|---|---|---|---|---|---|""")
    for k,xlib in d['library_services'].items():
        rec=p.get(xlib['place'])
        route_info=f"{describe(rec)} | {rec['suggested_camera']} | {route(rec)}" if rec else '无专门室内 | — | —'
        put(f"| {k} | {xlib['title']} | {xlib['facility'] or '—'} | {route_info} |")
    put(f"""
<a id="prior"></a>

## 旧版清单中仍缺专门室内的项目

[前版 31 项](../19_Campus/coverage/README.md)中有 {s['prior_linked']} 项可连接本版的建筑或专题。未沿用旧相机号及完成状态。下表列出剩下的具名缺口，其他未对应地址见上方设施表。校外机构的服务地点与校舍权属应分别核查。

| 旧编号 | 场所 | 仍缺 | 建议补充 |
|---|---|---|---|""")
    for k,a in d['earlier_targets'].items():
        if not a['places']:
            put(f"| {k} | [{clean(a['en'])}]({a['url']}) | {a['scope']} | {clean(a['field_view'])} |")


    cat=s['city_institutions']
    types=s['ledger_sources']
    status=s['visible_scope']
    put(f"""
<a id="verification"></a>

## 总表读法与复核

### 位置、分组与尺寸

1. **场所**　JSON 的 places 以英文短键检索。足迹号 footprints 指向可能承载该空间的地图轮廓。同楼多个空间可用同一号。没有逐间实测边界时保留楼体位置，露天街景可不挂楼号。eye 与 target 是相机和视线目标。approximate_eye_lon_lat 是由眼点换算的经度、纬度。建议补拍方向在 field_view，原始资料链接在 source。现场请遵循场地许可与隐私要求。
2. **校区坐标**　两校各用一个原点，水平单位米，z 向上。Bloomsbury 以 Wilkins 为基准，+Y 方位角 55.7°。UCL East 的 +Y 向北，+X 向东。经纬度按两个[校区原点](../17_Exports/London/index.json)及局部米／度系数近似换算。显示的位数仅用于程序对齐。无统一实测垂直基准。
3. **集合跨度**　读取 {s['parts_read']} 个详细 GLB 头部，共 {thousands(s['collection_bounds'])} 个有序集合。选择器如 B05:6-15 表示按索引从 0 开始，含两端。星号选全分区。按实例逐层累计变换，取位置属性包围盒的并集，最后从 glTF 的 X、Y、Z 恢复本校坐标 X、−Z、Y。东校区剥离最外层跨校变换。包围框向外取整到毫米以避免缩小模型。旋转、重复网格、标识、檐口、共享装饰及相邻空间都会放大范围，不能据此推导可用面积或现场尺寸。One Pool Street 的部分展陈与咖啡设施共享集合。
4. **轮廓表**　footprints.fields 给出各列名，by_signed_osm 以带符号的 OSM 编号储存行。正数为 way，负数为 relation 的相反数。bounds_xy_m 是地图外环在本地平面轴向极值，尺寸为第二点减第一点。xy_m 是原数据的参考点，补入的外轮廓取矩形中心，均不担保落在楼内。status 表示关联范围。evidence 只描述所挂专题的资料级别，街面推定记 C，仅体量或待核记 D。
5. **检索**　managed_addresses、library_services、earlier_targets、legacy_crosswalk 分别对应本表的 A、L、前版地点键及[旧楼表](BUILDING_REGISTRY.json)的 {s['legacy_footprints']} 个轮廓号。旧表状态与高度不向新版本继承。supplementary_frontages 对应额外逐段复核的 {s['additional_frontage_refs']} 个沿街或独立构件轮廓。程序按楼号查表可用以下表达式，d 为载入后的 JSON。

~~~python
r = d['footprints']
host = dict(zip(r['fields'], r['by_signed_osm']['681098584']))
room = d['places']['garden-room']
walk = d['walk_and_camera_index'][room['campus']]['walks'][str(room['suggested_checked_walk'])]
~~~

### 城市背景的口径

- [城市来源](../20_London/survey/london.source.json)有 {thousands(s['city_footprints'])} 个城区建筑轮廓，其中 {thousands(types['district'])} 个见[街区生成记录](../20_London/logs/UCL_011_district.json.gz)，其余 {types['not_in_district']} 个未入该通用批次。排除于批次可能是被单独重建，也可能是未建。还并入 {types['legacy_plan']} 个旧轮廓、{types['atlas_park']} 片绿地参照与 {types['east_osm']} 个东校区主要楼体。这些项目包含屋面分件和院落，不能解释成建筑总数。
- 当前按证据优先归类，{status['专题关联']} 个轮廓关联专题，{status['街面或外观']} 个只核到单独制作的街面或外观，{thousands(status['街区体量'])} 个只核到街区体量，{status['旧分件线索']} 个只在相交范围内找到与旧版同名的分件，{status['仅定位或待核']} 个仅定位或待核。相机的远景背景可同时使用街区模型。专题关联不保证整栋可进入。
- 旧分件包括庭院草坪、屋面和翼楼等。同名集合与旧轮廓在平面上的矩形相交，仅作为筛查线索。可在 legacy_crosswalk 的 same_names_intersect_xy 找到选择器。未据此认定旧部件完整保留。
- [地图登记](../20_London/atlas/register.json)含 {cat['U']} 条 UCL 相关线索、{cat['H']} 条医院、{cat['O']} 条其他机构和 {cat['?']} 条待核轮廓，另有城市参照物。机构标签不等于校方房产记录。建议查地图时同时核对校园名、街道、邮编和摄像机所在侧。
- profile_height_m 表示地理来源的估计高度。height_source 记录 DSM、标注层数、标签或推定等基础。[DSM](../20_London/survey/dsm.source.json)与[DTM](../20_London/survey/dtm.source.json)来自 2022 年英国环境署 1 米数据。天线、树冠、屋檐、施工年代和下沉庭院会影响估计。district_base_eaves_z_m 是运行记录中的模型基脚与檐口 z。两种高度不可互换。未能建立对应的尺寸留空。

### 可重复检查

在 PROJECT_UCL/20_London 下使用纯 Python。第一个命令生成这份说明和 JSON。第二个命令重算并比较文件字节，不写出新成果。

~~~sh
../../.venv/bin/python -B exchange/london_registry.py
../../.venv/bin/python -B exchange/london_registry.py --check
~~~

[主程序](../20_London/exchange/london_registry.py)　[地点与模型集合](../20_London/exchange/registry_places.py)　[设施与场馆线索](../20_London/exchange/registry_estates.py)　[原项目要求](PROJECT_BRIEF.md)

- 两校分别复核生成日志、[主校区通行日志](../20_London/logs/UCL_011_walk.json)和[东校区通行日志](../20_London/east/logs/UCL_East_002_walk.json)的场景摘要。{s['referenced_cameras']} 个引用机位可在相应日志或[基础相机定义](../04_Scripts/cameras.py)中找到。共 {s['checked_paths']} 条路线与两校通行检查记录相符，既有日志中无路径标记。{s['direct_walks_available']} 条地点记录引用至少一段相关路线，{s['camera_map_links']} 条记录有同一专题的地图机位直达。附近轨迹单列。校核不包含自由视角的所有任意路线。
- [分区检查](../17_Exports/London/audit.json)与 [Khronos 检查摘要](../17_Exports/London/khronos.json)交叉核对版本、文件长度及已验证索引中的摘要。读取各 GLB 的 JSON 头，未重新逐顶点导出或将二进制全量重新验签。按模型集合与所关联的轮廓完成 {sum(s['envelope_checks'].values())} 次二维矩形距离检查。仅用于排查两校混用、编号串接或明显错位，矩形相交不证明某房间的实际轮廓正确。
- 地图、表格和研究链接通过本地离线检查。公开网页为查阅时的参考资料，重建脚本不改写来源网页，不再次联网核验。

地图轮廓及衍生地理数据 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，按 ODbL 1.0 提供。Contains OS data © Crown copyright and database right. Contains public sector information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).
""")
    return '\n'.join(x)


def verify_links(md,data):
    atlas=read('atlas/register.json')
    known={a['id'] for a in atlas['sites']+atlas['institutions']+atlas['landmarks']}
    access=(HERE/'research/Access.md').read_text('utf-8')
    paths=set()
    for href in set(re.findall(r'\]\(([^)]+)\)',md)):
        path=urlsplit(href)
        if path.scheme in ('https','http'):
            require(path.netloc,href)
            continue
        if not path.path:
            require('id="'+path.fragment+'"' in md,href)
            continue
        dest=(MANAGEMENT/unquote(path.path)).resolve()
        require(dest==REGISTRY or dest.is_file(),href)
        if path.fragment:
            if dest==HERE/'atlas/index.html':
                require(path.fragment in known,href)
            elif dest==EXPORT/'index.html':
                require(path.fragment in data['parts'],href)
            elif dest==HERE/'research/Access.md':
                require('id="'+path.fragment+'"' in access,href)
            else:
                raise ValueError(href)
        paths.add(href)
    return len(paths)


class Sink:
    """Match the bytes of json.dump without constructing a second city database."""
    def __init__(self,fp=None):
        self.fp=fp
        self.h=hashlib.sha256()

    def write(self,text):
        b=text.encode('utf-8')
        self.h.update(b)
        if self.fp:
            self.fp.write(b)


def digest(data,file=None):
    sink=Sink(file)
    # Keep the largest tables at one row per line for ordinary editors.
    # No secondary representation of the entire database is kept.
    args=dict(allow_nan=False,separators=(',',':'),ensure_ascii=False)
    def emit(node,depth):
        if isinstance(node,dict) and depth<3:
            sink.write('{')
            for i,(k,v) in enumerate(node.items()):
                sink.write((',' if i else '')+'\n'+'  '*(depth+1))
                sink.write(json.dumps(str(k),**args)+': ')
                emit(v,depth+1)
            sink.write('\n'+'  '*depth+'}')
        else:
            sink.write(json.dumps(node,**args))
    emit(data,0)
    sink.write('\n')
    return sink.h.hexdigest()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true',help='Read-only cross-check of both registry products.')
    opt=parser.parse_args()
    data=build()
    md=guide(data)
    local=verify_links(md,data)
    if opt.check:
        expected=digest(data)
        require(GUIDE.read_bytes()==md.encode('utf-8'),'LONDON_REGISTRY.md drift')
    else:
        with REGISTRY.open('wb') as stream:
            expected=digest(data,stream)
        GUIDE.write_text(md,encoding='utf-8')
    require(sha(REGISTRY)==expected,'LONDON_BUILDING_REGISTRY.json drift')
    print(json.dumps(dict(checked=opt.check,local_links=local,json_sha256=expected,**data['summary']),ensure_ascii=False))


if __name__=='__main__':
    main()

