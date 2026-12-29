from pathlib import Path
import json,sys,numpy as np
D=Path.cwd()
import bpy
bpy.ops.wm.open_mainfile(filepath=str(D.parent/'17_Exports/London/Workshop/Three Halls.blend'),use_scripts=False,load_ui=False)
out=[]
for s in bpy.data.scenes:
 for o in s.objects:
  if o.type not in ('MESH','EMPTY','LIGHT'): continue
  m=np.array(o.matrix_world)
  p=np.array(o.bound_box)
  w=p@m[:3,:3].T+m[:3,3] if o.type=='MESH' else m[None,:3,3]
  out.append([s.name[:2],o.name,o.users_collection[0].name if o.users_collection else '',o.data.name if o.data else o.instance_collection.name if o.instance_collection else '',len(o.data.vertices)if o.type=='MESH'else 0,w.min(0).round(4).tolist(),w.max(0).round(4).tolist(),o.data.users if o.data else 0])
(D/'tests/SurveyHall16.json').write_text(json.dumps(out,ensure_ascii=False))
print(len(out))
