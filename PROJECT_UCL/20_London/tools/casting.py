"""Fetch CC0 clothed people with skeletal animation by tevy. Pinned models, hashes in index.json."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import hashlib,json,urllib.request,shutil
D=Path(__file__).resolve().parents[1]
root=D/'data'/'cast'
root.mkdir(exist_ok=True,parents=True)
base='https://tevy.dev'
index=root/'index.json'
if not index.exists():
 manifest=json.load(urllib.request.urlopen(base+'/models.json',timeout=45))
 names='casual-walker hiker dog-walker road-worker cyclist'.split()
 selected=[m for m in manifest['models']if m['slug']in names]
 assert len(selected)==len(names)
 index.write_text(json.dumps(selected,indent=2))
def retrieve(q):
 assert q['license']=='CC0-1.0' and q['version']==1
 for i in [0,1,2]:
  src=q['files'][i]
  name=root/(q['slug']+'_'+str(i)+'.glb')
  if name.name=='casual-walker_0.glb' and (root/'walker.glb').is_file() and not name.exists():(root/'walker.glb').rename(name)
  if not name.exists():
   url=base+src['path']
   assert url==base+'/models/'+q['slug']+'/v1/lod%d.glb'%i
   cache=urllib.request.urlopen(url,timeout=50).read()
   assert hashlib.sha256(cache).hexdigest()==src['sha256']
   name.write_bytes(cache)
  assert hashlib.sha256(name.read_bytes()).hexdigest()==src['sha256']
  print(name.name,src['triangles'],flush=True)
list(ThreadPoolExecutor(4).map(retrieve,json.loads(index.read_text())))
