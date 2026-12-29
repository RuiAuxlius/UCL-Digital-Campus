from pathlib import Path
import sys,json,bpy,types,numpy as np
D=Path.cwd();T=D/'tests/South15'
sys.path[:0]=[str(D),str(D/'fronts')]
from retain14 import survey
bpy.ops.wm.open_mainfile(filepath=str(T/'gower.blend'),load_ui=False,use_scripts=False)
m=types.SimpleNamespace(ang=0.,foot=[(0.,0.)])
data={};n=0
for c in bpy.context.scene.collection.children:
 for o in c.all_objects:
  a=np.asarray(o.matrix_world);own=a[:3,3];count=0
  if o.type=='MESH':
   _,u,v=survey(o,m)
  else:
   q=np.asarray(o.bound_box)@a[:3,:3].T+own
   u=q.min(0)[None];v=q.max(0)[None]
  j=(u[:,0]<97.)&(v[:,0]>69.4)&(u[:,1]<-24.)&(v[:,1]>-69.)
  if not j.any():continue
  data[o.name]=dict(collection=c.name,obtype=o.type,instance=o.instance_collection.name if o.instance_collection else '',loc=own.tolist(),axes=a.round(4).tolist(),size=o.dimensions[:],tot=len(j),bounds=np.column_stack([u[j],v[j]]).round(5).tolist())
  n+=len(j)
(T/'inventory.json').write_text(json.dumps(data,ensure_ascii=False))
print('ccs',len(data),n)

