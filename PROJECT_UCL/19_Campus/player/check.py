"""Check the exported package against a saved Inside --probe and --ui-check run.
Pass --record after a new build to refresh the local checksum manifest."""
from pathlib import Path
import json,hashlib,sys,re,subprocess
P=Path(__file__).resolve().parent
APP=P.parent/'Explore'
D=APP/'data'
Q=P/'checks'
A=APP/'UCL Inside.app'
def check(flag,message):
    if not flag:raise ValueError(message)
def sha(path):
    with path.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def run():
    subprocess.run(['codesign','--verify','--deep',str(A)],check=True)
    files=sorted(f for base in (A,D) for f in base.rglob('*') if f.is_file() and not f.name.startswith('.'))
    hashes={str(x.relative_to(APP)):sha(x) for x in files}
    meta=json.loads((D/'inside.json').read_text())
    mesh=json.loads((D/'scene.json').read_text())
    check(meta['schema']==2,'Unrecognised metadata')
    check(mesh['source']==meta['source'],'Camera and geometry versions differ')
    source=P.parent.parent/'10_Master_Scenes'/meta['source']
    if source.exists():check(sha(source)==meta['sha256'],'Modified Blender source')
    photos=meta['shots'];walks=meta['walks']
    paths=[w for w in walks if 90<=w['id']<120]
    check((D/'bookmarks.ucl').stat().st_size==144*len(photos),'Incomplete bookmarks')
    check((D/'skies.ucl').stat().st_size==1536*768*8*3,'Incomplete sky textures')
    check((D/'atlas.ucl').stat().st_size==1024*1024*4*5,'Incomplete material atlas')
    for v in walks:
        check((D/v['file']).stat().st_size==144*v['frames'],'Frame count mismatch for '+v['name'])
    g=(Q/'geometry.log').read_text()
    i=(Q/'interface.log').read_text()
    for w in paths:
        for direction in ('forward','reverse'):
            tag=f"Stairs {w['id']} {direction} • gaps 0 • collisions 0 • missed levels 0"
            check(tag in g,'Review support and collision log at '+tag)
    landings=int(re.search(r'Added (\d+) floor stops',g).group(1))
    check(f'Tested all {len(photos)+landings} views and {len(walks)} routes' in g,'Incomplete probe')
    check(f"{mesh['triangles']} triangles in {mesh['meshes']} batches" in g,'Probe does not match package')
    for key,count in [('摄影机位',len(photos)),('漫游路线',len(walks)),('直达楼层',landings)]:
        check(f'Menu {key} • {count} actions verified' in i,'Missing UI test '+key)
    check('Headless controls • walk ' in i,'Missing startup check')
    manifest=Q/'manifest.json'
    stats=dict(source=meta['source'],source_sha256=meta['sha256'],views=len(photos),landings=landings,
               playback_entries=len(walks),bidirectional_routes=len(paths),
               checked_positions=2*sum(w['frames'] for w in paths),hashes=hashes)
    if '--record' in sys.argv:manifest.write_text(json.dumps(stats,indent=2,ensure_ascii=False)+'\n')
    else:check(stats==json.loads(manifest.read_text()),'Changed package, see checks/manifest.json')
    print(f"Verified {len(files)} files, {len(photos)} views, {landings} stops and {stats['checked_positions']} path samples.")
if __name__=='__main__':run()
