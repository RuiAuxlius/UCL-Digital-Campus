"""Check the complete local release, including static page links, media and archive."""
from pathlib import Path
from urllib.parse import urlsplit, unquote
from html.parser import HTMLParser
import re, json, hashlib,zipfile
from PIL import Image
r=Path(__file__).resolve().parents[1];q=r/'16_QA';F=r/'15_Final_Renders'
data=lambda p:json.loads(p.read_text())
hashes={}
def digest(p):
    rel=p.relative_to(r).as_posix()
    if rel not in hashes:
        with p.open('rb') as f:hashes[rel]=hashlib.file_digest(f,'sha256').hexdigest()
    return hashes[rel]
master=data(q/'Master_Audit.json')
sha=digest(r/'10_Master_Scenes'/master['source'])
assert sha==master['sha256'] and not master['unpacked_file_images'] and not master['external_libraries']
flag=data(q/'Flag_008.json')
assert flag['passed'] and sha==flag['sha256_source']
routes=[data(q/('route_UCL_008'+a+'.json')) for a in ('','_South')]
assert all(not x['hazards'] and not x['hard_frames'] and x['source_sha256']==sha for x in routes)
assert sum(x['frames_tested'] for x in routes)==5904
glb=data(q/'UCL_Bloomsbury_Extended_interchange.json')
assert digest(r/'17_Exports'/glb['file'])==glb['sha256_glb']
photos=sorted((F/'Campus_4K').glob('*.png'))+sorted(F.glob('UCL_*.png'))
assert len(photos)==38 and set(data(F/'Campus_4K/Plates.json'))=={p.name for p in photos[:36]}
for p in photos+[F/'Quadrangle_8K.png']:
    with Image.open(p) as im:
        assert im.size==((7680,4320) if '8K' in p.name else (3840,2160))
        im.verify()
    digest(p)
for p in (F/'Technical').glob('*.png'):
    with Image.open(p) as im: im.verify()
    digest(p)
films=[]
for file in sorted(q.glob('0*_4K.json')):
    j=data(file);p=r/'13_Animation'/j['file']
    assert [j[k] for k in ('width','height','fps')]==[3840,2160,24]
    assert j['bytes']==p.stat().st_size and j['sha256']==digest(p)
    assert len(j['sample_times'])==24 and j['frames']==24*j['seconds']
    films.append({k:j[k] for k in ('file','frames','seconds')})
assert [j['frames'] for j in films]==[2688,3840,1440]
for p in [r/'13_Animation/After_Rain.wav',r/'Start.html',F/'Campus_Map.html',r/'README.md',r/'00_Project_Management/QA_REPORT.md']:
    digest(p)
for p in sorted(r.glob('*/**/*.blend')):digest(p)
for p in sorted((r/'17_Exports/Walkable').rglob('*')):
    if p.is_file() and not p.name.startswith('.'):digest(p)
for p in sorted((r/'04_Scripts').glob('*')):
    if p.is_file() and not p.name.startswith('.'):digest(p)
zip_path=r/'18_Backups/UCL_008_Source.zip'
with zipfile.ZipFile(zip_path) as z:
    assert z.testzip() is None
    manifest=z.read('PROJECT_UCL/SOURCE_SHA256SUMS.txt').decode().splitlines()
    for row in manifest:
        expected,name=row.split('  ',1)
        assert expected==digest(r/name),name
    assert 'PROJECT_UCL/10_Master_Scenes/UCL_008.blend' in z.namelist()
digest(zip_path)
links=set()
def ref(home,link):
    s=urlsplit(link)
    if not s.scheme and s.path and not s.netloc and '$' not in s.path:
        links.add((home/unquote(s.path)).resolve())
class Checker(HTMLParser):
    def handle_starttag(self,tag,attrs):
        for key,v in attrs:
            if key in ('href','src','poster','data-poster') and v:ref(self.home,v)
            if key=='data-film':ref(self.home,'13_Animation/'+v+'.mp4')
for p in [r/'Start.html',F/'Campus_Map.html']:
    c=Checker();c.home=p.parent;c.feed(p.read_text())
    for href in re.findall(r'"(?:src|low|url|image)"\s*:\s*"([^"]+)"',p.read_text()):ref(p.parent,href)
for p in [r/'README.md',r/'00_Project_Management/QA_REPORT.md',r/'04_Scripts/REBUILD.md']:
    for s in re.findall(r'\]\(([^)]+)\)',p.read_text()):ref(p.parent,s)
for p in photos:assert p in links,p
missing=[str(p) for p in sorted(links) if not p.exists() and p not in {q/'Delivery_Check.json',q/'SHA256SUMS.txt'}]
assert not missing,missing
result=dict(master=master['source'],master_sha256=sha,archive_inputs=len(manifest),archive_crc_and_manifest_ok=True,local_link_targets=len(links),missing=missing,uhd_images=len(photos),eight_k_images=1,technical_images=3,films=films,total_frames=sum(j['frames'] for j in films),total_seconds=sum(j['seconds'] for j in films),route_samples=5904,route_hazards=0,flag_checks=len(flag['checks']),checked_files=len(hashes))
(q/'SHA256SUMS.txt').write_text(''.join(hashes[k]+'  '+k+'\n' for k in sorted(hashes)))
(q/'Delivery_Check.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
assert all(p.exists() for p in links)
print(json.dumps(result,ensure_ascii=False))
