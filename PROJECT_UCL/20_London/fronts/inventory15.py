"""World-space read-only inventory for checking the south of the 014 campus."""
from pathlib import Path
import sys, json, csv, hashlib
import numpy as np
D=Path(__file__).resolve().parents[1]
dst=D/'tests/Before15'
dst.mkdir(exist_ok=True,parents=True)
key=sys.argv[1] if len(sys.argv)>1 else 'UCL_014'
path=D.parent/'10_Master_Scenes'/(key+'.blend')
if not path.exists(): path=D/'tests'/(key+'.blend')
ref=json.loads((D/'logs'/(key+'.json')).read_text())
with path.open('rb')as f:assert hashlib.file_digest(f,'sha256').hexdigest()==ref['sha256']
import bpy
bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
s=bpy.context.scene
def recurse(c,prefix=''):
 if c.hide_render:return
 yield c,prefix+c.name
 for v in c.children:yield from recurse(v,prefix+c.name+'/')
tab=list(recurse(s.collection))
print('active groups',len(tab),flush=True)
paths={i:name for i,(c,name)in enumerate(tab)}
table=dst/('source.tsv'if key=='UCL_014'else key+'.tsv')
def extent(obj,world):
 p=np.asarray(obj.bound_box)
 xyz=p@world[:3,:3].T+world[:3,3]
 return np.hstack((xyz.min(0),xyz.max(0)))
def each(o,mat,owner=''):
 if o.hide_render:return
 m=mat@np.array(o.matrix_world)
 if o.instance_type=='COLLECTION' and o.instance_collection:
  off=np.eye(4);off[:3,3]=-np.array(o.instance_collection.instance_offset)
  for sub in o.instance_collection.all_objects:yield from each(sub,m@off,o.name)
 elif o.type in ('MESH','CURVE','FONT','SURFACE'):
  yield o.name,owner,extent(o,m)
with table.with_suffix('.partial').open('w') as f:
 out=csv.writer(f,delimiter='\t',lineterminator='\n')
 out.writerow('collection_index collection name owner pad xmin ymin zmin xmax ymax zmax'.split())
 count=0
 for i,(c,name)in enumerate(tab):
  for o in c.objects:
   for n,owner,b in each(o,np.eye(4)):
    count+=1;out.writerow([i,c.name,n,owner,.23 if not owner else .33,*b.round(5)])
table.with_suffix('.partial').replace(table)
table.with_suffix('.json').write_text(json.dumps(paths,ensure_ascii=False,indent=1))
print('recorded',count,'instances',flush=True)

