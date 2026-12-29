"""Reproduce small exterior footprint extracts and survey summaries.

Sources: OSM via Geofabrik, © OpenStreetMap contributors ODbL 1.0.
Negative identifiers mean multipolygon relations. Holes are preserved.
"""
from pathlib import Path
import sys,math,json,hashlib,resource
from shapely.geometry import Polygon,MultiPolygon,LineString,mapping,shape
from shapely.ops import unary_union,polygonize,transform
from shapely.geometry.polygon import orient
from collect import ROOT,geometry
import lidar
S=ROOT/'sources'
G=ROOT/'geo'

def geometry_for(ids):
    wanted=set(ids)
    members=set();relations={}
    tags={}; shapes={}
    for k,x,t in geometry('area'):
        if k.startswith('r') and -int(k[1:]) in wanted:
            m=-int(k[1:])
            assert t.get('type')=='multipolygon' and 'building' in t
            tags[m]=t
            relations[m]=[(int(w[1:]),role)for w,role in [r.split(':')for r in x] if w[0]=='w']
            members.update(i for i,z in relations[m])
    lines={}
    for k,x,t in geometry('area'):
        i=int(k[1:])
        if not k.startswith('w'):continue
        if i in members:lines[i]=LineString(x)
        if i in wanted:
            assert x[0]==x[-1]
            assert 'building' in t or 'building:part' in t or 'amenity' in t,t
            tags[i]=t
            shapes[i]=Polygon(x)
    small=json.loads((S/'blakeney.json').read_text())
    i=small['id'];tags[i]=small['tags'];shapes[i]=Polygon(small['coords'])
    for i,parts in relations.items():
        out,holes=[unary_union(list(polygonize([lines[j]for j,w in parts if w==role])))for role in ('outer','inner')]
        shapes[i]=out.difference(holes)
    keys='name alt_name addr:housename addr:street addr:housenumber addr:postcode building building:levels building:part building:material building:colour roof:shape roof:levels roof:material roof:height height start_date'.split()
    for i in sorted(wanted):
        p=shapes[i]
        if not p.is_valid:raise ValueError(i)
        assert not p.is_empty and p.area>1.e-10
        t={k:v for k,v in tags[i].items()if k in keys}
        if i<0:t['members']=['%s:%s'%(x,r)for x,r in relations[i]]
        yield i,p,t

def metric(p,origin,scales,bearing=0):
    from shapely.affinity import affine_transform
    x,y=origin;e,n=scales;C,S=math.cos(math.radians(bearing)),math.sin(math.radians(bearing))
    return affine_transform(p,[C*e,-S*n,S*e,C*n,-C*e*x+S*n*y,-S*e*x-C*n*y])

def sample_report(ids):
    for i,p,t in geometry_for(ids):
        m=metric(p,[p.centroid.x,p.centroid.y],[69400,111260])
        a=lidar.samples(p)
        print(i,round(m.area),t.get('name','')[:13],t.get('building:levels','-'),*[a[0].get(k,'_') for k in ('coverage','h10','h50','h75','h95','h100')]if a else ['no raster'])

def build():
    from catalogue import write_json
    reg=json.loads((G/'register.json').read_text())
    features=[];audit=[]
    more=[40770436,1489604487]
    states={}
    for i,p,t in geometry_for([*map(int,reg['blocks']),*more]):
        states[i]=p
        if i in more:
            features.append(dict(type='Feature',id=i,geometry=mapping(p),properties=dict(tags=t,contextOnly=True)))
            continue
        b=reg['blocks'][str(i)]
        e=reg['entries'][b['entry']]
        site=reg['sites'][e['site']]
        F=site['frame'];c=p.centroid
        m=metric(p,F['origin_lon_lat'],F['m_per_degree'],F['bearing_of_y'])
        assert m.is_valid and m.area>15
        sm=lidar.samples(p)
        if not sm:raise ValueError('missing elevation '+str(i))
        stats,(X,Y,Z)=sm
        assert stats['coverage']>.60 or b['height'].startswith('design')
        key=b['height']
        if key=='osm':h=float(t['height'])
        elif key.startswith('design'):h=float(key[6:])
        else:h=stats[key]
        xy=list(map(lambda u:round(u,4),m.centroid.coords[0]))
        base=(b.get('prior',{}).get('district_base_eaves_z_m')or[0])[0]
        attrs=dict(tags=t,section=b['section'],entry=b['entry'],site=e['site'],area=round(m.area,2),lonlat=[round(c.x,8),round(c.y,8)],xy=xy,base=base,height=h,stats=stats)
        features.append(dict(type='Feature',id=i,geometry=mapping(p),properties=attrs))
    for k,v in reg['entries'].items():
        units=v['blocks'];ids=[i for i in units if reg['blocks'][str(i)]['section']!='component']
        cover=unary_union([states[i]for i in ids])
        p=metric(cover,cover.centroid.coords[0],[69400,111260])
        for i in set(units)-set(ids):
            fraction=states[i].intersection(cover).area/states[i].area
            assert fraction>.985,(i,fraction)
        for j,other in reg['entries'].items():
            if j>=k:continue
            for i in other['blocks']:
                d=cover.intersection(states[i]).area*69400*111260
                if d>.1:audit.append((k,j,round(d,2)))
    terms='© OpenStreetMap contributors. ODbL 1.0. Elevations derived from Environment Agency 2022 LiDAR composites under OGL v3. Contains OS data © Crown copyright and database right.'
    fc=dict(type='FeatureCollection',name='UCL 22 public exterior footprints',licence=terms,features=features)
    write_json(G/'exterior.geojson',fc)
    z={key:dict(bounds=box,inputs=[info for f,info in both])for key,(box,both)in lidar.sources().items()}
    write_json(G/'elevation.json',dict(source_london=json.loads((lidar.D/'london.source.json').read_text()),transform=json.loads((lidar.D/'OSTN15.source.json').read_text()),tiles=z,overlaps=audit))
    print('features',len(features),'cross-card intersection m2',audit)
if __name__=='__main__':
    if len(sys.argv)==1:build()
    else:sample_report(list(map(int,sys.argv[1:])))
    print(int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1048576),'MiB')

