"""Check the simplified models, input hashes, path IDs and light markers.
The geometry quality of a proxy is not inferred from these checks.
"""
import argparse, math
from pathlib import Path
from audit import OUT,EAST,read,sha,header,identity
from build import save_json
from validate import verify
from lite import EXCLUDED

def run(base,west):
    folder=base/'Field'
    manifest=read(folder/'index.json')
    registered=read(base/'index.json')
    cert={v['file']:v for v in read(folder/'khronos.json')}
    loader={v['file']:v for v in read(folder/'load_check.json')}
    sites={'East':EAST}
    if west:sites['Bloomsbury']=west
    table={v['part']:v for v in manifest['parts']}
    assert len(table)==len(manifest['parts'])
    assert set(table)=={s+'_'+r for s in sites for r in ('Study','Guides')}
    assert set(cert)==set(loader)=={p.name for p in folder.glob('*.glb')}=={v['file'] for v in table.values()}
    assert manifest['independentOrigins'] and manifest['metresPerUnit']==1.
    assert manifest['localEastToGlobalGlTF']==registered['localEastToGlobalGlTF']
    data={}
    for s,path in sites.items():
        ledger=read(path);name=ledger['name']
        ids=set()
        item=dict(source=name,ledgerSHA256=sha(path))
        expected={v['part'].split('_')[0]:v['sha256'] for v in registered['parts']
                  if v['site']==s and v['part'].split('_')[0] not in EXCLUDED}
        assert len(expected)==(3 if s=='East' else 26)
        for label in ('Study','Guides'):
            row=table[s+'_'+label]
            asset=folder/row['file']
            check=verify(asset)
            assert check=={k:v for k,v in row.items() if k!='file'}
            result=cert[asset.name];proof=loader[asset.name]
            assert proof['sha256']==result['sha256']==row['sha256']
            assert not (result['truncated'] or result['numErrors'] or result['numWarnings'])
            item[label]=dict(file=asset.name,bytes=row['bytes'],sha256=row['sha256'],triangles=row['triangles'])
            doc=header(asset);meta=doc['asset']['extras']
            assert all('COLOR_0' in p['attributes'] for m in doc['meshes'] for p in m['primitives'])
            assert 'images' not in doc and not any('matrix' in n for n in doc['nodes'])
            assert meta['localToGlobalGlTF']==identity()
            assert meta['wgs84OriginLonLat']==registered['localEastWGS84' if s=='East' else 'wgs84OriginLonLat']
            if label=='Study':
                assert meta['sourceSHA256']==expected
                assert {n['extras']['source'] for n in doc['nodes'] if 'mesh'in n}==set(expected)
                ranges=meta['contextLimitXY']
                item['sourceParts']=len(expected)
                continue
            assert meta['ledgerSHA256']==item['ledgerSHA256']
            assert meta['source']==name
            assert meta['routeGroups']==len(ledger['routes'])
            assert meta['lightMarkers']==len(ledger['lighting'])
            nodes={n['name']:n for n in doc['nodes'] if 'mesh' in n}
            assert sum(n.get('extras',{}).get('fittingCount',0) for n in nodes.values())==meta['lightMarkers']
            n_points=outliers=0
            for key,pts in ledger['routes'].items():
                ref=ledger['tracks'][key];i=ref['id']
                assert i not in ids
                ids.add(i)
                n=nodes['Route '+str(i)+' · '+key]['extras']
                assert n['id']==i and n['controlPoints']==len(pts) and n['frames']==ref['frames']
                total=sum(d for a,b in zip(pts,pts[1:]) if (d:=math.dist(a[:3],b[:3]))>=.001)
                assert abs(total-n['polylineMetres'])<.000051
                n_points+=len(pts)
                outliers+=sum(not (ranges[0]<=p[0]<=ranges[2] and ranges[1]<=p[1]<=ranges[3]) for p in pts)
            assert not outliers,(s,outliers)
            item.update(routes=len(ids),controls=n_points,lights=meta['lightMarkers'],outOfContext=outliers)
        data[s]=item
        print('OK',s,item['routes'],'paths,',item['controls'],'eye controls,',item['lights'],'area light markers')
    save_json(folder/'audit.json',data)
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--master',type=Path,help='Full studio.py report. Omit only for a directory containing East alone.')
    parser.add_argument('--directory',type=Path,default=OUT)
    a=parser.parse_args()
    run(a.directory,a.master)
