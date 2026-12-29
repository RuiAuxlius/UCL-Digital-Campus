"""Verify the independent UCL East app bundle, rendered scene and local test record."""
from pathlib import Path
import json,hashlib,subprocess,sys
P=Path(__file__).resolve().parent
E=P.parent; D=E/'data'; A=E/'UCL East.app'; checks=P/'checks'
def require(condition,message):
    if not condition:raise RuntimeError(message)
def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
subprocess.run(['codesign','--verify','--deep',str(A)],check=True)
data=json.loads((D/'inside.json').read_text())
scene=json.loads((D/'scene.json').read_text())
require(data['source']==scene['source'],'Mismatched camera and mesh packages')
source=E.parent.parent/'10_Master_Scenes'/data['source']
if source.exists():require(sha(source)==data['sha256'],'Blender source changed')
require(len(data['shots'])==25 and (D/'bookmarks.ucl').stat().st_size==25*144,'Missing bookmarks')
require((D/'atlas.ucl').stat().st_size==1024*1024*4*5,'Missing texture atlas')
require((D/'skies.ucl').stat().st_size==1536*768*8*3,'Missing sky textures')
require([w['id'] for w in data['walks']]==[90,91,92,93],'Missing routes')
geo=(checks/'probe.log').read_text();ui=(checks/'ui.log').read_text()
require('Tested all 34 views and 4 routes' in geo,'Incomplete camera probe')
require('Summer preset, view 03 and route 90 verified.' in ui,'Missing controls check')
for k,n in [('摄影机位',25),('沿河停靠',9),('漫游路线',4)]:
    require(f'Menu {k} • {n} actions verified' in ui,'Incomplete UI check')
for w in data['walks']:
    require((D/w['file']).stat().st_size==144*w['frames'],'Truncated route')
    for direction in ('forward','reverse'):
        require(f"Stairs {w['id']} {direction} • gaps 0 • collisions 0 • missed levels 0" in geo,'Review collision probe')
files=sorted(f for base in (A,D) for f in base.rglob('*') if f.is_file() and not f.name.startswith('.'))
positions=2*sum(w['frames'] for w in data['walks'])
record={'source':data['source'],'source_sha256':data['sha256'],'checked_positions':positions,'hashes':{str(f.relative_to(E)):sha(f) for f in files}}
manifest=checks/'manifest.json'
if '--record' in sys.argv:manifest.write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
else:require(record==json.loads(manifest.read_text()),'Package contents changed')
print('Verified',len(files),'files • 25 cameras • 9 stops • 4 routes •',positions,'samples')
