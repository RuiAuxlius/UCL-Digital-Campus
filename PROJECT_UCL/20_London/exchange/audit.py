"""Cross-check geometry stages, hashes and versioned source ledgers.
Run after generating all 34 parts, with the same studio.py report as the master.
"""
import argparse,hashlib,json,struct,sys,math
import showcase
from collections import Counter
from pathlib import Path
HERE=Path(__file__).resolve().parent
OUT=HERE.parents[1]/'17_Exports'/'London'
EAST=HERE.parent/'east/logs/UCL_East_002.json'
def read(path):
    return json.loads(path.read_text(encoding='utf-8'))
def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def header(path):
    with path.open('rb') as f:
        magic,v,n,l,j=struct.unpack('<4sIIII',f.read(20));assert magic==b'glTF'
        return json.loads(f.read(l))
def identity():
    return [1.,0.,0.,0., 0.,1.,0.,0., 0.,0.,1.,0., 0.,0.,0.,1.]
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--master',type=Path,help='studio.py log, e.g. logs/UCL_011.json')
    p.add_argument('--east-only',action='store_true')
    p.add_argument('--directory',type=Path,default=OUT)
    a=p.parse_args();folder=a.directory
    d=read(folder/'index.json')
    cert={r['file']:r for r in read(folder/'khronos.json')}
    parts={row['part'].split('_')[0]:row for row in d['parts']}
    assert len(parts)==len(d['parts'])
    counts={'E':3} if a.east_only else {'B':25,'E':3,'L':6}
    assert set(parts)=={f'{k}{i:02}' for k,n in counts.items() for i in range(1,n+1)}
    assert set(cert)=={r['file'] for r in parts.values()}=={p.name for p in folder.glob('*.glb')}
    result=dict(parts=len(parts),checks={},validator={},ledger={},manifestSHA256=sha(folder/'index.json'))
    check=result['checks'];metrics=Counter()
    for k,r in parts.items():
        asset=folder/r['file'];q=cert[asset.name]
        assert q['sha256']==r['sha256']==sha(asset),asset
        assert not q['numWarnings'] and not q['numErrors'] and not q['truncated'],asset
        assert not r['fallbackColours']
        gltf=header(asset);metadata=gltf['asset']['extras']
        assert metadata['metresPerUnit']==1
        assert metadata['wgs84OriginLonLat']==d['wgs84OriginLonLat']
        assert not metadata.get('unmappedCharactersAcrossSite'),asset
        assert gltf['nodes'][0].get('matrix',identity())==(d['localEastToGlobalGlTF'] if k[0]=='E' else identity())
        if k in ('B05','B10','B11','B13'):
            expected={
                'B05':('glCast','glGilt','gcMirror','gcWriting','gcTask'),
                'B10':('whMouldTerracotta','whWetLead','clearPaneWHWard'),
                'B11':('ubGlaze','ubEtch','htSilver','suMirror'),
                'B13':('btCanopyMain','btCanopySide','pitShield','pitGlassFeet','pkAmberGlass','pkScreenGlass',
                       'psFiddleBack','psCelloBack','psLacquer','psBell','msBulb','msWarm')
            }[k]
            actual={m['name']:m for m in gltf['materials']}
            for name in expected:
                m=actual[name];rgb=m['pbrMetallicRoughness']['baseColorFactor'][:3]
                assert m==showcase.explicit(name,rgb),(k,name)
            check[k+'Materials']=list(expected)
        metrics.update(errors=q['numErrors'],warnings=q['numWarnings'],hints=q['numHints'],infos=q['numInfos'])
        if k=='B01':
            ns=[x for x in gltf['nodes'] if x['name'].startswith('W01 · Corinthian order')]
            assert len(ns)==12 and len({n['mesh'] for n in ns})==1
            check['columnInstances']=len(ns)
            m=gltf['meshes'][ns[0]['mesh']]
            check['columnPrototypeFaces']=sum(p['extras']['sourceFaces'] for p in m['primitives'])
            assert check['columnPrototypeFaces']>=220000
            check['printedClothMaterials']=sum(x['name'].startswith('printed') and 'baseColorTexture' in x['pbrMetallicRoughness'] for x in gltf['materials'])
            assert check['printedClothMaterials']==9
        elif k=='B04':
            clock={'timeFace','timeSerif','timeGilt'}
            assert clock<={m['name']for m in gltf['materials']}
            check['southLodgeClock']=sorted(clock)
        elif k in ('B05','B06','B11','B12','B13'):
            expected={'B05':['Donaldson','Reader possessions','Graduate Hub'],
                      'B06':['Japan Monument','Lower Refectory','Wilkins Terrace'],
                      'B11':['The Huntley','111A','111B','111C','Phineas','Mathematics','Advice Service','Social Impact'],
                      'B12':['Housman Room','North Junction','Rock Room','G25 Natural Sciences'],
                      'B13':['Fly tower','baffled ventilation','31 Orchestra pit']}[k]
            assert all(any(label in title for title in r['collections']) for label in expected),(k,expected)
            check[k]=expected
            if k in showcase.CODES:
                check[k+'Assembly']=showcase.verify(gltf,k,r['showcase'])
            if k=='B06':
                assert r['hiddenSpringMeshes']==9 and r['hiddenSpringFaces']==1620
                check['springMeshesHidden']=r['hiddenSpringMeshes']
        elif k=='E02':
            m=next(x for x in gltf['materials'] if x['name']=='uBlueMarble')
            index=m['pbrMetallicRoughness']['baseColorTexture']['index'];assert m['emissiveTexture']['index']==index
            art=gltf['images'][gltf['textures'][index]['source']]['extras']['credit']
            assert 'NASA' in art and 'NOAA' in art
            check['earthStudy']='Textured, UV coordinates with seam, NASA/GSFC and NOAA CPC'
        if k.startswith('L') and k not in ('L01','L02'):
            check['taggedFrontages']=check.get('taggedFrontages',0)+sum('source_osm' in n.get('extras',{}) for n in gltf['nodes'])
    result['validator']=dict(version=sorted({q['version'] for q in cert.values()}),**metrics)
    east=read(EAST)
    result['ledger']['East']={k:east[k] for k in ('name','sha256','source_faces','source_vertices','placements','modules')}
    if not a.east_only:
        plan=read(HERE/'district_plan.json');stats=read(HERE/'district_stats.json')
        assert check['taggedFrontages']==stats['district']['edge_instances']
        result['ledger']['Bloomsbury']=dict(source_faces=plan['faces'],source_vertices=plan['vertices'],
                                        placements=plan['placements'],modules=plan['modules'],**stats)
        if a.master:
            ref=read(a.master)
            showcase.check_layout(ref['orchestra_pit'])
            result['ledger']['Bloomsbury']['orchestra_pit']=ref['orchestra_pit']
            for k in ('layer_delta','modules'):assert plan[k]==ref[k],k
            for k in ('district','terrain','source_faces','source_vertices'):
                assert result['ledger']['Bloomsbury'][k]==ref[k],k
            result['ledger']['Bloomsbury'].update(name=ref['name'],sha256=ref['sha256'])
    result['scope']='Construction counts compared before triangulation and label baking. This is not a vertex-by-vertex comparison with evaluated Blender modifiers.'
    (folder/'audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=1)+'\n')
    print('Verified',len(parts),'assets. Checks',check)
if __name__=='__main__':main()

