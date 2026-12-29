from pathlib import Path
import sys
import bpy,numpy as np,json
d=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(d/'tools'))
from refit16 import world
from finder16 import open_scene
from letterpress16 import save,read
a=read(d/'logs/Halls16/Circle.json')
open_scene(d.parent/'17_Exports/London/Workshop'/a['file'])
out={};chair={};s=bpy.context.scene
for o in s.objects:
 p=world(o)if o.type=='MESH' else np.array(o.matrix_world.translation)[None]
 out[o.name]=dict(a=p.min(0).round(5).tolist(),b=p.max(0).round(5).tolist(),
   t=o.type,g=[t.name for t in o.users_collection],p=[round(float(j),5)for j in o.location],
   m=[q.material.name for q in o.material_slots if q.material],e=list(o.rotation_euler),q=list(o.rotation_quaternion),
   w=o.data.energy if o.type=='LIGHT'else None,
   z=o.get('Seat index'),i=o.instance_collection.name if o.instance_collection else None,
   n=o.get('Place'),row=o.get('Stalls row'),c=o.get('Seat class'),parent=o.parent.name if o.parent else None)
 if o.get('Stalls row')in ['C','D']and o.instance_collection.name not in chair:
  chair[o.instance_collection.name]=[
   (b.name,world(b).min(0).round(5).tolist(),world(b).max(0).round(5).tolist())
   for b in o.instance_collection.objects if b.type=='MESH']
save(d/'tests/Production16/Inventory4.json',dict(objects=out,materials=list(x.name for x in bpy.data.materials),stalls=chair))
print(len(out),len(chair))
