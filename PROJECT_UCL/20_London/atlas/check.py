"""Validate atlas data, camera links, floor plans, candidate rows and print scales."""
import json,base64,math,csv,io,re,sys,argparse,xml.etree.ElementTree as ET
from collect import D,L,R,read,east,geographic,save,unpack,sha
from PIL import Image
from shapely.geometry import Polygon,Point
def audit(folder,release):
    page=(folder/'index.html').read_text()
    assert '@@DATABASE@@'not in page and '<script src='not in page and 'fetch('not in page
    # Geometry is appended last. Compare the compact file directly, then
    # parse it only once to avoid two resident 11,808-footprint dictionaries.
    marker='<script id="db" type="application/json">'
    start=page.index(marker)+len(marker);split=page.index(',"geometry":',start)
    payload=json.loads(page[start:split]+'}')
    packed=(folder/'geometry.json').read_text().rstrip('\n').replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026')
    assert page.startswith(',"geometry":'+packed+'}</script>',split)
    del page
    geo=json.loads(packed)
    del packed
    register=read(folder/'register.json')
    assert all(payload[k]==v for k,v in register.items())
    assert payload['plates']==read(folder/'plates.json')
    sites=register['sites'];buildings=register['institutions'];land=register['landmarks']
    rows=sites+buildings+land
    ids={r['id']for r in rows}
    assert len(ids)==len(rows)
    counts=payload['summary']['counts']
    assert len(geo['footprints'])==counts['footprints']==11808
    assert len(geo['roads'])==counts['roadSegments']
    assert len(geo['walks'])==counts['routes']
    assert len(buildings)==counts['institutions']==214
    assert len(sites)==counts['sites']
    with (folder/'institutions.csv').open(encoding='utf-8-sig',newline='')as f:
        tab=list(csv.DictReader(f))
        assert {int(p['signed_osm_id'])for p in tab}=={p['osm']for p in buildings}
        assert len(tab)==len(buildings)
    # Only the source names, levels, outline and camera IDs are compared.
    # Validate the actual atlas image pixels below, not a second copy of
    # every 7 MB source image string in the colour guide.
    meta=re.sub(rb'data:image/[^;"]+;base64,[A-Za-z0-9+/=]+',b'image',
        (L/'research/peacegarden_guide.html').read_bytes().split(b'const sites=',1)[1])
    guide=json.JSONDecoder().raw_decode(meta.decode('utf-8'))[0]
    del meta
    assert len(guide)==len(payload['sections'])==7
    cuts=0
    for k,doc in payload['sections'].items():
        assert doc['bounds']==guide[k]['bounds']
        assert len(doc['levels'])==len(guide[k]['levels'])
        for j,(name,z,src)in enumerate(doc['levels']):
            assert [name,z]==guide[k]['levels'][j][:2]
            im=Image.open(io.BytesIO(base64.b64decode(src.split(',')[1])))
            assert im.mode=='P'and im.size[0]>80 and im.size[1]>80 and im.info['transparency']==0
            im.verify();cuts+=1
    guideN=0
    for p in sites:
        assert p['xy']==east(p['at'])
        assert p['lonLat']==geographic(p['xy'])
        if 'guide'in p:
            k,cam=p['guide'].split('#')[1].split('/')
            assert cam in guide[k]['cams']
            if p['action'][0]==0:assert int(cam)==p['key']
            guideN+=1
        if 'walk'in p:
            path=geo['walks'][str(p['walk'])]
            assert len(path['path'])>=4 and len(path['path'])%2==0 and path['length']>0
        if release and p['part']:assert p['part']in payload['groups'],(p['id'],p['part'])
        for k in p.get('alsoParts',[]):
            assert k!=p['part'] and (not release or k in payload['groups'])
    for d in buildings:
        rec=geo['footprints'][d['contour']];assert rec[0]==d['cat']
        poly=Polygon(unpack(rec[2]),[unpack(v)for v in rec[3:]])
        if not poly.is_valid:poly=poly.buffer(0)
        assert poly.distance(Point(*d['pin']))<.008
        for cam in d['matches']:
            row=next(p for p in sites if p['id']==cam)
            assert poly.covers(Point(*row['xy']))
    for d in land:
        assert 'garden'in d or 'contour'in d
        if 'garden'in d:assert len(geo['parks'][d['garden']][1])>=6
        if 'contour'in d:assert geo['footprints'][d['contour']][0]=='L'
    tree_count=len(geo['trees'])
    del geo,guide
    for name,card in payload['plates'].items():
        assert len(card['places'])==20
        art=ET.parse(folder/(name+'.svg')).getroot()
        assert art.attrib['width']=='420mm' and art.attrib['height']=='297mm'
        hrefs=[a.attrib['href'].split('#')[1]for a in art.iter('{http://www.w3.org/2000/svg}a')]
        assert len(hrefs)==40 and set(hrefs)=={d['id']for d in card['places']}and set(hrefs)<=ids
        for j,p in enumerate(card['places']):
            x,y=p['anchor']
            assert 0<=x<2560 and 0<=y<2560
            assert p['cell']==chr(65+x//320)+str(1+y//320)
            assert all(math.dist(p['xy'],q['xy'])>=75 for q in card['places'][:j])
        im=Image.open(folder/(name+'.png'));assert im.size==(4200,2970)
        assert abs(im.info['dpi'][0]-254)<.1
        im.verify()
    if release:assert (L/'London.html').exists()
    output=dict(master=payload['summary']['scene'],counts=counts,linksIntoSections=guideN,planSections=cuts,
      trees=tree_count,parts=payload['groups'],printKeys=40,sha256={k:sha(folder/k)for k in [
      'index.html','print.html','register.json','geometry.json','institutions.csv','plates.json','London.svg','Wilkins.svg','London.png','Wilkins.png']})
    save(folder/'audit.json',output,True)
    print(output['master'],counts,'floor/point',cuts,guideN,'GLB',len(payload['groups']),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=__import__('pathlib').Path,default=D);p.add_argument('--release',action='store_true')
    opt=p.parse_args();audit(opt.out,opt.release)
