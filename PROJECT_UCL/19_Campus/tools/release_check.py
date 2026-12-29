"""Read final media, check build records and local exploration packages."""
from pathlib import Path
from PIL import Image,ImageStat
import json,hashlib,re
D=Path(__file__).resolve().parents[1];R=D.parent
def read(p):return json.loads((D/p).read_text())
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
meta={};files={}
def check(f):
    assert f.exists() and f.stat().st_size>0,f
    files[str(f.relative_to(R))]=sha(f)
    return files[str(f.relative_to(R))]
for name,app,data in [('UCL_010','player/checks/manifest.json','Explore/data'),('UCL_East_001','east/viewer/checks/manifest.json','east/data')]:
    db=read('logs/'+name+'.json');audit=read('logs/'+name+'_walk.json');test=read('logs/'+name+'_controls.json')
    assert db['sha256']==audit['sha256']==test['sha256']==read(app)['source_sha256']==check(R/'10_Master_Scenes'/(name+'.blend'))==read(data+'/inside.json')['sha256']
    assert not audit['unpacked'] and not test['missing'] and not audit['events'] and not audit.get('cinema',{}).get('issues',[])
    meta[name]=dict(sha256=db['sha256'],packed=db['packed_images'],mesh_faces=db['source_faces'],objects=db['objects'],routes=len(db['tracks']),samples=audit['sample_count'],metres=round(sum(x['length']for x in db['tracks'].values()),2),native_positions=read(app)['checked_positions'])
    assert 2*audit['sample_count']==read(app)['checked_positions']
a,b=[read('logs/UCL_0'+q+'.json')for q in ['09','10']]
assert set(k for k in a if a[k]!=b[k])<={'name','cameras','sha256','seconds'}
assert set(k for k in a['cameras'] if a['cameras'][k]!=b['cameras'][k])=={'51','56','68'}
imgs=set()
for row in read('locations.json'):
    assert (D/row['doc']).exists()
    for im in row['pics']:
        assert (D/im['thumb']).exists()
        imgs.add(D/im['path'])
assert len(imgs)==61
imgs.update((D/'east/images').glob('Inside_*.jpg'));assert len(imgs)==86
for file in sorted(imgs):
    with Image.open(file) as im:
        assert im.size==(3840,2160),file;im.load()
        assert max(ImageStat.Stat(im.resize((192,108))).stddev)>5,file
    check(file)
frames=read('journey/track.json')['frames']
for f in frames:
    with Image.open(D/f['src'])as im:im.verify()
assert len(frames)==101
for folder,log,count in [('.', 'movie.json',1440),('east','East_movie.json',3912),('.','116_movie.json',2717)]:
    j=read('logs/'+log)
    assert check(D/folder/(j.get('movie') or j['file']))==(j.get('hash') or j['sha256'])
    assert j['decoded']==count and j['fps']==24
assert read('logs/116_movie.json')['master']==b['sha256']==read('tests/Passage_sound.json')['source']
assert read('tests/Passage_sound.json')['sample_frames']==2717*2000 and len(read('logs/116_movie.json')['chapters'])==6
alignment=read('logs/116_alignment.json')
assert alignment['model']==b['sha256'] and alignment['positions']==101 and alignment['max_mae']<16 and alignment['min_correlation']>.91
assert (D/'Fieldbook.html').read_text().count('data:image/jpeg;base64,')==21
for p in [D/'Fieldbook.html',D/'Inside.html',D/'east/East.html',D/'README.md',D/'Fieldwork.md',D/'coverage/README.md',D/'Explore/开始探索.txt',D/'east/开始探索.txt']:check(p)
for app in ['player','east/viewer']:
    base=D/('Explore' if app=='player' else 'east')
    for k,h in read(app+'/checks/manifest.json')['hashes'].items():assert check(base/k)==h
out=dict(models=meta,stills_4k=len(imgs),interactive_stops=len(frames),motion_frames=8069,hashes=files)
(D/'logs/media.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
print(meta);print('Checked',len(files),'hashes,',len(imgs),'4K renders, three movies and',len(frames),'slider frames')
