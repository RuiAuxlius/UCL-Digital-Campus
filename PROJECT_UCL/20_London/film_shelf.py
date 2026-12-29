"""Read-only bounds index for local Cycles sessions on a shared-memory Mac.
Use the saved world's nodes, materials, animation and meshes from the exact same file.
Never use this temporary per-lens assembly to save an architectural master.
"""
from pathlib import Path
import sys,json,hashlib,time,gzip,os
D=Path(__file__).resolve().parent
sys.path[:0]=[str(D),str(D/'architecture'),str(D.parent/'19_Campus'),str(D.parent/'04_Scripts')]
VERSION=1
# Schema of the saved catalogue stays at v1. This is the new selection policy.
BAY_POLICY=2
def fp(path):
 with open(path,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def shelf(path):
 return D/'tmp'/('bounds-'+path.stem+'.json.gz')
def index(path,scene,digest):
 import bpy
 from framing import Visibility
 mark=time.monotonic()
 v=Visibility(scene,(1,1440))
 groups=[];group={};names={}
 def add(col):
  if col.name in group:return group[col.name]
  i=group[col.name]=len(groups);groups.append([col.name,col.hide_render,col.hide_viewport])
  return i
 def descend(col):
  gid=add(col)
  for item in col.objects:names.setdefault(item.name,gid)
  for child in col.children:descend(child)
 descend(scene.collection)
 rows=[];root=set()
 for i,o in enumerate(v.raw):
  a=o
  while a.parent:a=a.parent
  root.add(a.name)
  # These objects are attached to one point. Allow their upper bodies to
  # lean, without applying the 210 m unknown-translation margin to all seats.
  r=v.pad[i]
  if a.get('seated_id')is not None:r=3.
  if o.name.startswith('Drop ')and 'lenticule'in o.name:r=3.1
  if v.owner[i]is not None:r+=1.
  rows.append([o.name,names[o.name],a.name if a!=o else '',round(float(r),4),*[round(float(q),4)for q in (*v.low[i],*v.high[i])]])
 # Capture hidden seasonal members too, so that imported groups can switch.
 special=[]
 for o in scene.objects:
  if o.type=='CAMERA':continue
  if o.type=='LIGHT' and o.data.type=='SUN' or o.get('PG blossom') or o.get('finish','').startswith('leaf') or groups[names[o.name]][0].startswith(('11 Rain','11 Snow','65 April / Recess')):
   special.append((o.name,names[o.name]))
 data=dict(version=VERSION,source=digest,groups=groups,lookup=names,rows=rows,world=scene.world.name,special=special,
      centre=list(scene.get('Medallion • m',(0.,-21.4,.0))),transform=scene.view_settings.view_transform,look=scene.view_settings.look,
      areas=len(v.raw),cameras={s.name:list(s.matrix_world.translation)for s in scene.objects if s.type=='CAMERA'},
      hdr=[i.name for i in bpy.data.images if i.name.lower().endswith(('.hdr','.exr'))])
 p=shelf(path);p.parent.mkdir(exist_ok=True,parents=True);tmp=p.with_suffix('.part')
 with gzip.open(tmp,'wt',compresslevel=2,encoding='utf-8')as f:json.dump(data,f,separators=(',',':'),ensure_ascii=False)
 os.replace(tmp,p)
 print('Set catalogue',len(groups),'groups',len(rows),'shapes',len(root),'roots',len(special),'switchable assets',p.stat().st_size,round(time.monotonic()-mark,2),'s',flush=True)
def get(path):
 with gzip.open(shelf(path),'rt',encoding='utf8')as f:q=json.load(f)
 if q['version']!=VERSION or fp(path)!=q['source']:raise RuntimeError('Update the bounds index for '+path.stem)
 return q
def with_shells(b,selected):
 # The evaluated Geometry Nodes controller is an instance-only mesh and
 # can have an empty Blender bounding box. The sibling shell in the same
 # 336 m cell contains all source elevations. Always keep or remove a cell
 # as a pair, irrespective of a zero bound. Never touch the Blender file.
 cells={}
 for name,group,*_ in b['rows']:
  if name.startswith('Roof survey · '):
   assert group not in cells
   cells[group]=name
 masks={}
 for name,group,*_ in b['rows']:
  if name.startswith('London · Openings · '):
   assert group in cells and group not in masks
   masks[group]=name
 for g,name in masks.items():
  if cells[g] in selected:selected.add(name)
  else:selected.discard(name)
 return selected
def pick(b,boxes,views=(),paired=False):
 import numpy as np
 v=b['rows'];value=np.asarray([x[3:]for x in v],dtype=np.float32)
 lo=value[:,1:4];hi=value[:,4:];r=value[:,:1]
 keep=np.zeros(len(v),dtype=bool)
 for box in boxes:
  q=np.asarray(box)
  assert q.shape==(6,)and np.all(q[:3]<q[3:])
  keep|=np.logical_and(lo<q[3:]+r+.6,hi>q[:3]-r-.6).all(axis=1)
 objs={name for name,_ in b['special']}
 roots={v[i][2] for i in np.nonzero(keep)[0] if v[i][2]}
 for i,c in enumerate(v):
  if keep[i] or c[2] in roots:objs.add(c[0])
 for c in b['cameras']:
  if c.startswith('CAM ')and int(c.split()[1])in views:objs.add(c)
 objs.update(roots)
 return with_shells(b,objs)if paired else objs
def rows_digest(b):
 return hashlib.sha256(json.dumps(b['rows'],ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
def flight_meta():
 return json.loads((D/'data/Flight17.json').read_text())
def flight(b,cam):
 m=flight_meta();mask=(D/'data/Flight17.bin').read_bytes()
 if (cam!=m['camera'] or b['source']!=m['source'] or len(mask)!=len(b['rows']) or
  m['bounds']!=rows_digest(b) or hashlib.sha256(mask).hexdigest()!=m['mask']):
  raise RuntimeError('Rebuild the aerial depth test with tools/flight_list.py')
 seed={n for (n,_g,_root,*_),k in zip(b['rows'],mask) if k==2}
 roots={r for n,g,r,*_ in b['rows'] if r and n in seed}
 seed.update(roots)
 seed.update(n for n,g,r,*_ in b['rows'] if r in roots)
 seed.update(n for n,g in b['special'])
 c=[n for n in b['cameras'] if n.startswith('CAM %d ·'%cam)]
 assert len(c)==1
 seed.update(c)
 return with_shells(b,seed)
def build(path,boxes,views=(),paired=False,aerial=False):
 import bpy,optics
 t=time.monotonic();b=get(path)
 if aerial:
  assert paired
  need=flight(b,1817)
 else:need=pick(b,boxes,views,paired)
 bpy.ops.wm.read_factory_settings(use_empty=True)
 s=bpy.context.scene;s.name='Bloomsbury • camera assembly'
 if paired:s['Paired apertures']=BAY_POLICY
 s.view_settings.view_transform=b['transform'];s.view_settings.look=b['look']
 s['Medallion • m']=b['centre'];s['London image']=1
 s['Source sha256']=b['source'];s.render.fps=24
 d=bpy.data
 print('Catalogue',len(need),len(b['rows']),round(time.monotonic()-t,3),'s',flush=True)
 with d.libraries.load(str(path),link=False) as (src,dst):
  dst.objects=[c for c in src.objects if c in need]
  assert len(dst.objects)==len(need),need-set(dst.objects)
  dst.images=b['hdr'];dst.worlds=[b['world']]
 print('Appended',len(dst.objects),round(time.monotonic()-t,3),'s',flush=True)
 assert all(dst.images)
 s.world=dst.worlds[0]
 for im in dst.images:im.use_fake_user=True
 collections={}
 for o in dst.objects:
  if not o:raise RuntimeError('Unresolved set object')
  gid=b['lookup'][o.name]
  if gid not in collections:
   k,hide,view=b['groups'][gid]
   col=collections[gid]=d.collections.new(k)
   col.hide_render=hide;col.hide_viewport=view
  collections[gid].objects.link(o)
 # Keep the collections outside the live scene until all objects have been
 # attached. This avoids thousands of repeated view-layer sync operations.
 for col in collections.values():s.collection.children.link(col)
 assert s.world and d.objects.get('Solar key')
 optics.aerial(s)
 print('Assembly',len(need),'items',len(d.objects),'with assets',len(d.materials),'finishes',round(time.monotonic()-t,2),'s',flush=True)
 return s
if __name__=='__main__':
 path=D.parent/'10_Master_Scenes'/(sys.argv[1]+'.blend')
 if not path.is_file():path=D/'tests'/path.name
 if len(sys.argv)==2:
  import bpy
  digest=fp(path);bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
  index(path,bpy.context.scene,digest)
 else:
  from filmplate import ROOMS
  b=get(path)
  for k in sys.argv[2:]:
   j=int(k);print(j,len(pick(b,[ROOMS[j]])))

