"""Numerical acceptance of the delivered binaries, independently of Blender.
Check stream boundaries, hierarchy, units, mapped base faces, roof heights,
orphan geometry, browser copies, 171-row crosswalk and local links.
"""
import sys,math,json,base64,gzip,collections,resource
from pathlib import Path
import numpy as np
import shapely as shp
from shapely.geometry import shape
from shapely.affinity import affine_transform
from shapely.ops import unary_union
from catalogue import G,M,ROOT,LEGACY,hash_of,write_json
from glb import Plate
reg=json.loads((G/'register.json').read_text())
surfaces={f['id']:f for f in json.loads((G/'exterior.geojson').read_text())['features']}
index=json.loads((G/'model_index.json').read_text())
def shape_at(i,F):
    p=shape(surfaces[i]['geometry'])
    ex,ey=F['m_per_degree'];lon,lat=F['origin_lon_lat']
    a=math.radians(F['bearing_of_y']);C,S=math.cos(a),math.sin(a)
    m=affine_transform(p,[C*ex,-S*ey,S*ex,C*ey,S*ey*lat-C*ex*lon,-C*ey*lat-S*ex*lon])
    assert p.is_valid and m.is_valid and not m.is_empty and m.area>8
    return m
def check(site):
    F=reg['sites'][site]['frame']; path=M/(site+'.glb')
    meta=index[site]
    assert hash_of(path)==meta['sha256']and path.stat().st_size==meta['bytes']
    web=(ROOT/'plates'/(site+'.js')).read_text().strip().split('"')
    assert len(web)==5 and web[1]==site
    p=Plate(path)
    assert gzip.decompress(base64.b64decode(web[3],validate=True))==p.content
    assert p.g['extras']['frame']==F
    expected=set(reg['sites'][site]['entries'])
    assert set(meta['cards'])==expected
    walls={};areas={};record=collections.defaultdict(list);minimum=math.inf
    for slug in expected:
        ids=reg['entries'][slug]['blocks']
        union=unary_union([shape_at(i,F)for i in ids])
        areas[slug]=union.area
        walls[slug]=union.buffer(3.00)
        shp.prepare(walls[slug])
        assert abs(union.area-sum(b['area_m2']for b in meta['cards'][slug]['objects']))<.2
    triangles=collections.Counter()
    lo,hi={},{}
    outer=collections.Counter()
    for e,b,part,mesh in p.parts():
        slug=e['extras']['entry'];assert slug in expected
        assert e['extras']['records']==reg['entries'][slug]['ids']
        i=b['extras']['osm']
        assert i in reg['entries'][slug]['blocks']
        u,v,w=map(float,b['translation']);assert abs(v)<=50
        s=surfaces[i]['properties']
        assert abs(s['xy'][0]-u)+abs(s['xy'][1]+w)<.0002
        for A,ix,mat,accessor in p.surfaces(mesh):
            assert ix.size%3==0 and ix.max()<len(A)
            faces=np.sort(ix.reshape(-1,3),axis=1)
            assert len(np.unique(faces.view('V'+str(ix.itemsize*3))))==len(faces),('duplicate face',slug,mesh['name'],mat['name'])
            assert not np.any(faces[:,1:]==faces[:,:-1])
            assert np.all(np.isfinite(A))
            assert np.array_equal(A.min(axis=0),accessor['min'])and np.array_equal(A.max(axis=0),accessor['max'])
            x=A[:,0]+u;y=w+A[:,2];z=A[:,1]+v
            inside=shp.contains_xy(walls[slug],x,-y)
            if not np.all(inside):
                outer[slug]+=int((~inside).sum())
                print('OUT',slug,i,part['name'],mat['name'],len(A),x[~inside][:2],-y[~inside][:2])
            points=A[:,(0,2,1)].astype('d')*[1,-1,1]
            tri=points[ix].reshape((-1,3,3))
            norm=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);length=np.linalg.norm(norm,axis=1)
            minimum=min(minimum,float(length.min())*.5)
            assert length.min()>1.e-9,(slug,mesh['name'])
            triangles[slug]+=len(tri)
            assert float(points[:,2].min())>-.05,(slug,points[:,2].min())
            if mat['name']=='E22 · sub':
                base=(np.abs(tri[:,:,2]).max(axis=1)==0)
                assert np.max(norm[:,2])<0,(slug,'cap winding')
                if base.any():record[slug].append(float(-norm[base,2].sum()/2))
            low=points.min(axis=0)+[u,-w,v]; high=points.max(axis=0)+[u,-w,v]
            lo[slug]=np.minimum(lo.get(slug,low),low);hi[slug]=np.maximum(hi.get(slug,high),high)
    assert not outer,outer
    assert set(lo)==set(hi)==set(triangles)==set(record)==expected
    for slug,n in triangles.items():
        item=meta['cards'][slug]
        assert n==item['triangles'] and n>100,slug
        assert np.max(abs(lo[slug]-item['low']))<.00012
        assert np.max(abs(hi[slug]-item['high']))<.00012
        h=hi[slug][2]-lo[slug][2]
        assert 2.7<h<250,slug
        if slug=='canada':assert abs(h-235)<.001
        if slug=='observatory':assert 13.<h<13.7
        if slug=='lifeboat':assert 4.9<h<5.5
        if slug=='broadcast':assert 20<h<22
    assert sum(triangles.values())==meta['triangles']
    errors={k:abs(sum(row)-areas[k])for k,row in record.items()}
    assert max(errors.values())<.2,errors
    return dict(triangles=meta['triangles'],area_m2=round(sum(areas.values()),2),max_base_area_residual_m2=round(max(errors.values()),6),minimum_triangle_m2=minimum,uncoupled_vertices_3m=sum(outer.values()),cards=len(lo))
def run():
    assert hash_of(LEGACY)==reg['legacySHA']
    assert len(reg['records'])==171
    assert set(index)==set(reg['sites'])
    summary={s:check(s)for s in index}
    data=json.loads((G/'elevation.json').read_text())
    assert not data['overlaps']
    counts=collections.Counter(d['state']for d in reg['records'].values())
    assert counts['未建立对应']==64 and counts['候选待核']==5
    assert sum(d.get('entry')is not None for d in reg['records'].values())==70
    assert len({v['entry']for v in reg['records'].values()if v.get('entry')})==len(reg['entries'])
    assert set(reg['entries'])==set(json.loads((G/'views.json').read_text()))
    for k,e in reg['entries'].items():
        for i in e['ids']:assert reg['records'][i]['entry']==k and reg['records'][i]['status']!='沿用前卷'
        assert all(str(i) in reg['blocks']for i in e['blocks'])
        assert (ROOT/'plates'/(k+'.webp')).stat().st_size>1500
    # Recheck all preserved shell/interior rings, not just aggregate counts.
    for i,f in surfaces.items():
        if f['properties'].get('contextOnly'):continue
        p=shape(f['geometry']);rings=[p]if p.geom_type=='Polygon'else list(p.geoms)
        n=len([q for q in f['properties']['tags'].get('members',[]) if q.endswith(':inner')])
        assert n==sum(len(g.interiors)for g in rings)
    assert len(data['tiles'])==18
    assert len(surfaces)==87
    # Positive cross-checks for the optional legacy overlay. No instanced
    # landmark or authored place is part of the replacement list.
    patch=json.loads((G/'patch_011.json').read_text())
    assert set(patch['sites'])=={'north','east','west','cross'}
    lookup=patch['by_signed_osm']
    assert len(lookup)==48
    assert set(lookup)=={str(i) for a in patch['sites'].values() for i in a}
    for i,v in lookup.items():
        assert reg['entries'][v['card']]['site']==v['site']
        if v['match']=='host-overlap':assert v['card']=='woburn' and i=='40770436'
        else:
            record=reg['blocks'][i]['prior']
            assert record['geometry_source']=='district' and not record['places']
    views=json.loads((G/'cameras.json').read_text())
    assert set(views)==set(reg['entries'])
    assert all(not v['clipped_tri']for v in views.values())
    max_loss=max(v['obscured_px']/v['primary_px']for v in views.values())
    assert max_loss<.005
    # Static pages, crosswalk, and locator should remain usable without the JS preview.
    import re,xml.etree.ElementTree as ET
    for fn in ('README.md','Crosswalk.md'):
        for dest in re.findall(r'\]\(([^)]+)\)',(ROOT/fn).read_text()):
            if dest.startswith('https://'):continue
            linked=ROOT/dest.split('#',1)[0]
            assert linked.exists(),(fn,dest)
    rows=(ROOT/'Crosswalk.md').read_text()
    assert sorted(re.findall(r'\|\[(A\d{3})\]',rows))==sorted(reg['records'])
    img=ET.parse(ROOT/'Region.svg')
    assert set(a.get('href')for a in img.findall('.//{*}a'))=={'index.html#group-'+k for k in reg['sites']}
    quality=dict(check='CPU · binary + geospatial · v2',plates=summary,triangles=sum(x['triangles']for x in summary.values()),max_base_area_residual_m2=max(x['max_base_area_residual_m2']for x in summary.values()),counts=reg['counts'],site_count=len(index),card_count=len(reg['entries']),input_features=len(reg['blocks']),maxRSS_MiB=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1048576,1),native_camera_max_obscured_fraction=round(max_loss,6),camera_proof_px=[352,264],optional_011_masks=len(lookup),cross_entry_base_overlaps_gt_0_1_m2=data['overlaps'],legacy_SHA=reg['legacySHA'],index_SHA=hash_of(G/'model_index.json'),camera_SHA=hash_of(G/'cameras.json'),blender_verified=False)
    web=ROOT/'tests'/'web_contract.json'
    if web.exists():
        q=json.loads(web.read_text())
        quality['web_command_contract']=(q['triangles']==quality['triangles']and q['registryIDs']==171 and q['cards']==64 and q['sitesRead']==20)
    for stage,name in [('built','import'),('reopened','reopen')]:
        path=ROOT/'tests'/(name+'.json')
        if not path.is_file():continue
        q=json.loads(path.read_text());f=ROOT/q['file']
        if not f.exists() or q['index_SHA']!=quality['index_SHA'] or q['camera_SHA']!=quality['camera_SHA']:continue
        assert hash_of(f)==q['sha256']
        assert q['stage']==stage and set(q['scenes'])==set(index)
        assert q['triangles']==quality['triangles']
        if stage=='reopened':
            quality['blender_verified']=True
            quality['blend_sha256']=q['sha256']
            quality['blend_version']=q['blender']
    write_json(ROOT/'QA.json',quality)
    print(quality['triangles'],'triangles, max base error',quality['max_base_area_residual_m2'],'m2. Peak',quality['maxRSS_MiB'],'MiB')
if __name__=='__main__':run()

