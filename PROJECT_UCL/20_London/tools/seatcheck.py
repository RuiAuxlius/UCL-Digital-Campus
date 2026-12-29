"""Evaluate posed bodies against the real study-bay furnishings."""
from pathlib import Path
import sys,numpy as np,json
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import Counter
D=Path(__file__).resolve().parents[1]
k=sys.argv[1]
bpy.ops.wm.open_mainfile(filepath=str(D/'tests'/(k+'.blend')),load_ui=False,use_scripts=False)
s=bpy.context.scene
def collect(dg):
 items=[]
 for inst in dg.object_instances:
  o=inst.object
  if o.type!='MESH' or not inst.show_self:continue
  name=o.name_full+'/'+(inst.parent.name if inst.is_instance else '')
  if not inst.is_instance and o.original.get('seated_id')is None and not o.name.startswith('Stepper'):continue
  me=o.data;me.calc_loop_triangles()
  if not len(me.vertices):continue
  v=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',v);v=v.reshape(-1,3)
  m=np.array(inst.matrix_world,dtype='f4')
  v=v@m[:3,:3].T+m[:3,3]
  f=np.empty(len(me.loop_triangles)*3,'i4');me.loop_triangles.foreach_get('vertices',f);f=f.reshape(-1,3)
  items.append((o.original.get('seated_id'),name,v,f,v.min(0),v.max(0)))
 return items
events={}
for fr in (1,47,102,176):
 s.frame_set(fr);dg=bpy.context.evaluated_depsgraph_get()
 items=collect(dg);trees={}
 def tree(i):
  if i not in trees:trees[i]=BVHTree.FromPolygons(items[i][2],items[i][3],all_triangles=True)
  return trees[i]
 for i,(ix,a,v,f,lo,hi)in enumerate(items):
  if ix is None:continue
  for j,(iy,b,p,q,l,h)in enumerate(items):
   if i==j or (iy is not None and ix>=iy):continue
   if np.any(hi<l)or np.any(h<lo):continue
   overlaps=tree(i).overlap(tree(j))
   if not overlaps:continue
   arr=v[f[np.unique(np.array(overlaps)[:,0])]].reshape(-1,3)
   z=arr[:,2]
   local=arr.mean(0)
   tag=str(ix)+'/'+b.split('/')[-1]+' • '+(b.split('/')[0].split(' • ')[0])
   point=(len(overlaps),str(np.round(local,3)),str(np.round([z.min(),z.max()],3)),fr)
   if tag not in events or events[tag][0]<point[0]:events[tag]=point
print(k,len(events),flush=True)
for name,data in sorted(events.items()):print(name,*data)

