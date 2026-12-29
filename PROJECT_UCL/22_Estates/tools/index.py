"""Write the small offline atlas manifest and the separate opt-in 011 mask list.
Only public exteriors and the incoming digest from the register are used.
"""
import json,math
from pathlib import Path
from catalogue import ROOT,LEGACY,G,M,write_json,hash_of
def build():
    r=json.loads((G/'register.json').read_text())
    world=json.loads((G/'exterior.geojson').read_text())
    poses=json.loads((G/'views.json').read_text())
    meta=json.loads((G/'model_index.json').read_text())
    snapshots=json.loads(LEGACY.read_text())['footprints']
    district=dict(fields=snapshots['fields'],byid=snapshots['by_signed_osm'])
    def old(i):return dict(zip(district['fields'],district['byid'].get(str(i),[])))
    def rich(i):
        return old(i).get('status')=='街区体量'and old(i).get('geometry_source')=='district'and not old(i).get('places')
    footprints={v['id']:v for v in world['features']}
    replace={}
    passes={}
    for k,v in r['entries'].items():
        site=r['sites'][v['site']]
        ids=v['blocks'];env=[i for i in ids if r['blocks'][str(i)]['section']!='component']
        def xy(q):
            F=site['frame'];lon,lat=F['origin_lon_lat'];ex,ey=F['m_per_degree']
            x,y=q
            return [round((x-lon)*ex,3),round((y-lat)*ey,3)]
        rings=[];area=0.
        for i in env:
            a=footprints[i]['geometry']
            area+=footprints[i]['properties']['area']
            parts=a['coordinates']if a['type']=='MultiPolygon'else[a['coordinates']]
            rings.extend([list(map(xy,ring))for ring in p]for p in parts)
        d=meta[v['site']]['cards'][k]
        env_i=next((i for i in env if i in [o['osm']for o in d['objects']]),env[0])
        v.update(groundArea=round(area,1),pose=poses[k],rings=rings,env=env,low=d['low'],high=d['high'],height=round(d['high'][2]-d['low'][2],2),triangles=d['triangles'])
        v['point']=footprints[env_i]['properties']['lonlat']
        if site['grid']=='Bloomsbury':
            candidates=ids+([40770436]if k=='woburn'else[])
            current=[i for i in candidates if rich(i)]
            assert current,k
            assert all(old(i)['campus']=='Bloomsbury' for i in current)
            for i in current:
                pp=old(i)
                replace[i]=dict(card=k,site=v['site'],tile=pp['district_tile'],district_z=pp['district_base_eaves_z_m'],match='host-overlap'if i==40770436 else'direct')
            v['mask']=current
            passes.setdefault(v['site'],[]).extend(current)
    for i,b in r['blocks'].items():
        q=footprints[int(i)]['properties']
        b.update(tags=q['tags'],h=q['height'],stats=q['stats'],area=q['area'],base=q['base'])
    for s,v in r['sites'].items():
        v['bytes']=meta[s]['bytes'];v['tris']=meta[s]['triangles']
    data=dict(incoming='UCL_011',note='Optional filtering only in a separate build. Never hide whole tiles. Read README first.',feature='source_osm',domains=['FACE','POINT'],sites=passes,by_signed_osm=replace)
    write_json(G/'patch_011.json',data)
    # Camera titles and atlas slugs differ from the internal place keys.
    # Only link when the prior camera (or mapped physical shell) matches uniquely.
    file=ROOT.parent/'20_London'/'atlas'/'index.html'
    if file.is_file():
        raw=file.read_text().split('<script id="db" type="application/json">',1)[1].split('</script>',1)[0]
        d=json.loads(raw)
        for k,v in r['places'].items():
            if not v.get('atlas_camera'): continue
            matching=[s['id']for s in d['sites']if s['action'][1]==v['atlas_camera']]
            if len(matching)==1:v['link']=matching[0]
        links={str(b['osm']):b['id']for b in d['institutions']}
        for item in r['records'].values():
            if item.get('status')=='仅登记':continue
            item['atlas']=[links[str(i)]for i in item['footprints']if str(i)in links]
        for i,b in r['blocks'].items():
            if i in links:b['atlas']=links[i]
    from locator import locator
    from review import audit
    audit()
    r['locator']=locator(r)
    r['edition']='2026.12'
    if (ROOT/'Estates.blend').is_file():r['blend']='Estates.blend'
    q=json.dumps(r,ensure_ascii=False,separators=(',',':'),allow_nan=False)
    (ROOT/'web'/'data.js').write_text('window.ESTATES='+q+';\n',encoding='utf-8')
    print(len(r['records']),'FM IDs,',len(replace),'optional 011 masks',len(q.encode()),'bytes offline index')
if __name__=='__main__':build()

