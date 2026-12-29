"""A numbered west export owns its own streams, collision map and weather grids.
Keep the default 011 assets usable for the locked film sources and legacy lab.
"""
from pathlib import Path
import hashlib,json,re,sys
D=Path(__file__).resolve().parents[1]
B=D/'viewer/build'
def workspace(edition):
    if not edition or edition=='UCL_011':
        return B/'bloomsbury', D/'climate'
    if not re.fullmatch(r'UCL_[0-9]{3}',edition):raise ValueError(edition)
    return B/edition/'bloomsbury', B/edition/'Climate'
def load(p):return json.loads(p.read_text())
def digest(p):
    with p.open('rb')as file:return hashlib.file_digest(file,'sha256').hexdigest()
def verify_traffic(folder,sha):
    info=load(folder/'traffic3.json')
    assert info['scene_sha256']==sha
    for file,field in (('traffic3.ucl',''),('traffic3_bikes.ucl','bike_')):
        p=folder/file
        assert p.is_file() and p.stat().st_size==info[field+'bytes']>0, ('Rebuild vehicle streams',file)
        if field+'sha256' in info:
            assert digest(p)==info[field+'sha256'],('Damaged vehicle stream',file)
    return info
def verify_site(folder,name=None):
    doc=load(folder/'inside.json')
    key=Path(doc['source']).stem
    if name:assert key==name,(name,key)
    sha=doc['sha256']
    east=doc['site']=='east'
    scene=load(folder/'scene.json')
    assert scene['source']==doc['source'] and scene['sha256']==sha
    guide=load(folder/'guide3.json')
    assert guide['sha256']==sha and guide['scene']==key and guide['audited']
    assert not guide['excluded']
    tracks={w['id']:w for w in doc['walks']}
    for ref in guide['walks']:
        w=tracks[ref['key']]
        assert w['frames']==ref['frames']
        assert (folder/w['file']).stat().st_size==144*w['frames']
    nav=load(folder/'walk3_probe.json')
    assert nav['routes']==len(guide['walks']) and nav['issues']==0 and nav['exceptions']==0, (nav['routes'],nav['issues'],nav['exceptions'])
    measured={r['key'] for r in nav['results']}
    assert measured=={r['key'] for r in guide['walks']}
    for n in ('lamps3',) if east else ('lamps3','traffic3','players3'):
        piece=load(folder/(n+'.json'))
        assert piece['scene_sha256']==sha and piece['scene']==key,n
    if not east:verify_traffic(folder,sha)
    if key in ('UCL_014','UCL_015','UCL_016') or (folder/'interiors.ucl').is_file():
       detail=load(folder/'interiors.json')
       assert detail['scene_sha256']==sha and detail['source']==doc['source']
       depth=2046 if key=='UCL_016' else 740 if key=='UCL_015' else 390
       assert digest(folder/'interiors.ucl')==detail['sha256'] and detail['grid']==[224,160,depth]
       assert (folder/'interiors.ucl').stat().st_size==224*160*depth*2
    return {'scene':key,'source':doc['source'],'sha256':sha,'site':doc['site'],
            'tracks':len(tracks),'walks':nav['routes'],'views':len(doc['shots']),
            'destinations':len(guide['places']),'samples':nav['samples']}
def verify_weather(climate,key,sha):
    assets=climate/'assets'
    t=load(assets/'surface.json')
    assert t['scene']==key and t['sha256']==sha
    assert sorted(s['region'] for s in t['sheets'])==['campus','london','quad']
    assert sorted(t['walls'])==['campus','quad']
    for s in t['sheets']:
        name=s['region']
        assert digest(assets/(name+'.grid'))==s['sha256'],name
        if name in t['walls']:
            wall=t['walls'][name]
            assert wall['grid_sha256']==s['sha256'] and digest(assets/(name+'.walls'))==wall['sha256'],name
    return t
def verify(edition):
    path,climate=workspace(edition)
    west=verify_site(path,edition or 'UCL_011')
    east=verify_site(B/'east')
    w=verify_weather(climate,west['scene'],west['sha256'])
    for info in (west,east):
        assert digest(D.parent/'10_Master_Scenes'/info['source'])==info['sha256']
    if edition and edition!='UCL_011':
        m=load(D/'logs'/(edition+'.json'))
        assert m['sha256']==west['sha256']
        replaced={row['collection']:row['objects']for s in m['street_studies'].values() for row in s.get('superseded',())}
        assert w.get('superseded',{})==replaced
        assert west['walks']==len(m['tracks'])
        assert digest(climate/'compute.metal')==digest(D/'climate/compute.metal')
    return dict(west=west,east=east,climate=dict(
        grids={s['region']:s['sha256']for s in w['sheets']},
        walls={k:q['sha256']for k,q in w['walls'].items()}))
if __name__=='__main__':
    print(json.dumps(verify(sys.argv[1] if len(sys.argv)>1 else None),indent=1))
