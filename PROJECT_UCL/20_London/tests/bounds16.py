from pathlib import Path
import bpy,json,sys,math,numpy as np
path=Path('../10_Master_Scenes/UCL_016.blend').resolve()
bpy.ops.wm.read_factory_settings(use_empty=True)
def bounds(col,depth=0):
 mesh=[]
 for o in col.all_objects:
  if o.hide_render or o.type!='MESH':continue
  M=np.asarray(o.matrix_world)
  box=np.asarray(o.bound_box,dtype=float)
  w=box@M[:3,:3].T+M[:3,3]
  mesh.append([*w.min(0),*w.max(0),len(o.data.polygons)])
 total=0
 if mesh:
  lo,hi=np.min(mesh,axis=0)[:3],np.max(mesh,axis=0)[3:6]
  if not(hi[0]<-25 or hi[1]<52 or lo[0]>88 or lo[1]>161):total=sum(m[-1]for m in mesh)
  if not depth or total:print('  '*depth+col.name,len(mesh),*(round(float(u))for u in [*lo,*hi]),sum(m[-1]for m in mesh),sep='|',flush=True)
 else:print('  '*depth+col.name,'empty',len(col.all_objects))
 if total and depth<1:
  for child in col.children:bounds(child,depth+1)
for arg in sys.argv[1:]:
 bpy.ops.wm.read_factory_settings(use_empty=True)
 with bpy.data.libraries.load(str(path),link=False)as (a,b):
  b.collections=[c for c in arg.split(';')if c in a.collections]
  print('missing',set(arg.split(';'))-set(b.collections),flush=True)
 for c in b.collections:
  bpy.context.scene.collection.children.link(c)
 bpy.context.view_layer.update()
 for c in b.collections:bounds(c)

