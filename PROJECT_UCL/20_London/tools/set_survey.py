"""Study render-set geometry by ownership and exposure, without rendering."""
from pathlib import Path
import json,sys,numpy as np,math,time,resource
from collections import Counter,defaultdict
import bpy
D=Path(__file__).resolve().parents[1];sys.path.insert(0,str(D))
from mathutils import Vector
from tools.pressure import snapshot
import filmset
p=next(filmset.ROOT.glob(sys.argv[1]+'*.blend'))
bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
s=bpy.context.scene;s.frame_set(s.frame_start)
def report():
 mm=bpy.data.meshes
 def size(m):
  return len(m.loops)-2*len(m.polygons)
 print('Bound',snapshot(),'meshes',len(mm),'faces',sum(len(m.polygons)for m in mm),
      'verts',sum(len(m.vertices)for m in mm),'tris',sum(size(m)for m in mm),
      'instances',sum(bool(o.instance_collection)for o in s.objects))
 parent=Counter();act=Counter();named=Counter();kt=Counter()
 records=[];direct={o.data for o in s.objects if o.type=='MESH'}
 eyes=np.array(s.camera.location)
 for m in mm:
  q=size(m);n=m.name
  if m.shape_keys:kt[n]+=q
 bymesh=defaultdict(list)
 for o in bpy.data.objects:
  if o.type!='MESH':continue
  bymesh[o.data].append(o)
 for m,ls in bymesh.items():
  mesh=ls[0]
  q=size(m)
  g=mesh.users_collection[0].name if mesh.users_collection else 'others'
  label=mesh.name.split(' • ')[0]
  parent[g.split(' · ')[1]if g.startswith('Asset · ')else g[:27]]+=q
  named[label.split(' · ')[0]]+=q
  if mesh.data.shape_keys:act['keys']+=q
  if mesh.animation_data:act['animated']+=q
  if mesh.parent:act['children']+=q
  mods=[a.type for a in mesh.modifiers if a.show_render]
  if mods:act['+'.join(sorted(set(mods)))]+=q
  if m in direct:act['direct']+=q
  else:act['asset']+=q
  b=np.array([mesh.matrix_world@Vector(x)for x in mesh.bound_box])
  rec=dict(name=mesh.name,layer=g,triangles=q,points=len(m.vertices),users=m.users,render=not mesh.hide_render,keys=bool(m.shape_keys),mod=mods,direct=m in direct,lo=b.min(0).round(2).tolist(),hi=b.max(0).round(2).tolist())
  if m.shape_keys:rec['keys']=list(m.shape_keys.key_blocks.keys())
  records.append(rec)
 print('Lines',parent.most_common(18))
 print('Meshes',named.most_common(15))
 print('Rigged',sum(kt.values()),'by status',act)
 print('Materials',len(bpy.data.materials),'lights',len(bpy.data.lights),'images',len(bpy.data.images),snapshot())
 (D/'logs'/('survey_'+p.stem+'.json')).write_text(json.dumps(sorted(records,key=lambda x:-x['triangles']),ensure_ascii=False))
report()

