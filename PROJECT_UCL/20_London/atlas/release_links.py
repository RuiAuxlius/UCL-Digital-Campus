"""Resolve local map, plate, guide and GLB references without a web server.
Call after atlas/check.py --release. No network requests or linked files changed.
"""
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote,urlsplit
import hashlib,json,re

HERE=Path(__file__).resolve().parent
LONDON=HERE.parent
PROJECT=LONDON.parent
PORTABLE=PROJECT/'17_Exports'/'London'
FIELD=PORTABLE/'Field'

def read(path):
    return json.loads(path.read_text(encoding='utf-8'))
def raw(path,marker):
    return json.JSONDecoder().raw_decode(path.read_text(encoding='utf-8').split(marker,1)[1].lstrip())[0]
def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links=[]
    def handle_starttag(self,tag,attrs):
        for k,v in attrs:
            if k in ('href','xlink:href','src','data') and v and not v.startswith(('data:','https:','http:','#')):
                self.links.append(v)

def check():
    atlas=read(HERE/'register.json')
    catalog=read(PORTABLE/'index.json')
    field=read(FIELD/'index.json')
    master=read(PORTABLE/'audit.json')['ledger']
    field_data=read(FIELD/'audit.json')
    assert atlas['summary']['scene']==master['Bloomsbury']['name']
    assert atlas['summary']['sha256']==master['Bloomsbury']['sha256']
    for site in ('Bloomsbury','East'):
        assert field_data[site]['source']==master[site]['name']
    entries={p['id'] for key in ('sites','institutions','landmarks') for p in atlas[key]}
    models={p['part'].split('_')[0] for p in catalog['parts']}
    assert len(models)==34 and len(field['parts'])==4
    # A street or adjacent room may lend its name to a camera. Inspect the
    # physical collection path as well as the filename at key transitions.
    groups={p['part'].split('_')[0]:p['collections'] for p in catalog['parts']}
    cameras={p['key']:p['part'] for p in atlas['sites'] if p['action'][0]==0}
    for cam,group in ((1618,'81 Wilkins Terrace / 03 Japanese Garden stairs and sunken walk'),
                      (1390,'130 Bloomsbury Theatre / 40 Wilkins Terrace Link / 02 Ramp and stair'),
                      (2081,'130 Bloomsbury Theatre / 31 Orchestra pit / 12 Instruments'),
                      (1998,'The Huntley · 111C · hearth and mantelpiece'),
                      (1404,'06 E28 / 02 Curved seating'),(186,'66–72 • College Hall west front')):
        assert any(group in name for name in groups[cameras[cam]]),(cam,group)
    guide=LONDON/'research'/'peacegarden_guide.html'
    cuts=raw(guide,'const sites=')
    counts=Counter();unique=set();sources=Counter()
    def link(src,url):
        url=urlsplit(url)
        if url.scheme or url.netloc or not url.path:return
        part=Path(unquote(url.path));anchor=unquote(url.fragment)
        if 'Workshop' in part.parts:return
        file=(src.parent/part).resolve()
        if file==HERE/'links.json':return
        assert file.is_relative_to(PROJECT) and file.exists(),(src.name,part)
        if file.is_file():assert file.stat().st_size>0,str(file)
        counts['links']+=1;sources[str(src.relative_to(PROJECT))]+=1
        unique.add((str(file.relative_to(PROJECT)),anchor))
        if not anchor:return
        if file==HERE/'index.html':
            assert anchor in entries|{'campus','city'},anchor
            counts['mapAnchors']+=1
        elif file==PORTABLE/'index.html':
            assert anchor in models,anchor
            counts['modelAnchors']+=1
        elif file==FIELD/'align.html':
            assert anchor in ('east','garden'),anchor
            counts['scanAnchors']+=1
        elif file==guide:
            site,cam=anchor.split('/')
            assert cam in cuts[site]['cams'],anchor
            counts['sectionAnchors']+=1
    for folder,files in ((HERE,['index.html','print.html','London.svg','Wilkins.svg']),
                         (PORTABLE,['index.html']),(FIELD,['align.html'])):
        for name in files:
            parser=Links();path=folder/name
            parser.feed(path.read_text(encoding='utf-8'));parser.close()
            for href in parser.links:link(path,href)
    for folder in (HERE,LONDON/'exchange',PORTABLE,FIELD):
        path=folder/'README.md'
        for url in re.findall(r'\]\(([^)\n]+)\)',path.read_text(encoding='utf-8')):
            link(path,url.strip('<>'))
    for site in atlas['sites']:
        if site.get('guide'):link(HERE/'index.html',site['guide'])
        if site['part']:link(HERE/'index.html','../../17_Exports/London/index.html#'+site['part'])
        for other in site.get('alsoParts',[]):
            assert other!=site['part']
            link(HERE/'index.html','../../17_Exports/London/index.html#'+other)
    for root,info in ((PORTABLE,catalog),(FIELD,field)):
        for row in info['parts']:
            link(root/'index.json',row['file'])
            assert (root/row['file']).stat().st_size==row['bytes']
            counts['modelFiles']+=1
    checks=raw(PORTABLE/'index.html','<script id="assets" type="application/json">')
    assert {r['id']:r['sha256'] for r in checks['parts']}=={r['part'].split('_')[0]:r['sha256'] for r in catalog['parts']}
    assert counts['modelAnchors']>0 and counts['mapAnchors']>=80 and counts['sectionAnchors']>0
    output=dict(scene=master['Bloomsbury']['name'],sceneSHA256=master['Bloomsbury']['sha256'],
                catalogueSHA256=sha(PORTABLE/'index.json'),fieldSHA256=sha(FIELD/'index.json'),
                indexSHA256=sha(HERE/'index.html'),counts=dict(counts,uniqueLinks=len(unique)),sources=sources,
                scope='Local paths, target IDs, manifest hashes and GLB byte lengths. External links excluded.')
    (HERE/'links.json').write_text(json.dumps(output,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
    print('PASS',output['counts'])
if __name__=='__main__':check()
