"""Measure the packed studies without touching the approved edit."""
from pathlib import Path
import sys,json
sys.path.insert(0,'tools')
from finder16 import open_scene
from letterpress16 import D,L,sha,read,save
from forum16 import bounds,cube
from pressure import snapshot
from mathutils import Vector
import bpy
root=D.parent/'17_Exports/London/Workshop'
def collect(n):
 if n==3:path=root/'Horseshoe.blend'
 elif n==2:path=root/'C8/Jeremy Bentham Room.blend'
 else:path=root/'Mezzanine.blend'
 open_scene(path)
 s=bpy.context.scene;s.view_layers[0].update()
 b=bpy.data
 objects={}
 for o in b.objects:
  kind=o.type;w=o.matrix_world;v=bounds(o)
  q=[c.name for c in o.users_collection]
  d=dict(g=q,t=kind,p=cube(w.translation),a=cube(v[0]),b=cube(v[1]),m=[u.material.name for u in o.material_slots if u.material],active=o.name in s.objects)
  if o.type=='MESH':d.update(vertices=len(o.data.vertices),faces=len(o.data.polygons),use=o.data.users)
  if o.type=='EMPTY':d.update(group=o.instance_collection.name if o.instance_collection else None,i=o.get('Seat index'))
  if o.type=='LIGHT':d.update(kind=o.data.type,w=round(o.data.energy,4),aim=cube(-w.col[2]),color=cube(o.data.color),width=getattr(o.data,'size',None),height=getattr(o.data,'size_y',None))
  objects[o.name]=d
 result=dict(file=path.name,refs=sha(path),
  views={v.name:[round(v.view_settings.exposure,4),v.camera.name,v.frame_current] for v in b.scenes},objects=objects,materials={})
 from finishes16 import bs
 for m in b.materials:
  if not m.use_nodes:continue
  try:q=bs(m)
  except Exception:continue
  if q:
   attr={k:(str(x.links[0].from_node.label or x.links[0].from_node.name)if x.is_linked else (cube(x.default_value)if hasattr(x.default_value,'__len__')else round(x.default_value,5)))for k,x in [(v.name,v)for v in q.inputs] if k in ('Base Color','Metallic','Roughness','Emission Color','Emission Strength','Specular IOR Level','Transmission Weight','Sheen Weight','Normal')}
   result['materials'][m.name]=attr
 save(Path('tests/Production16/Inventory'+str(n)+'.json'),result)
 print(n,result['views'],len(objects),snapshot())
if __name__=='__main__':collect(int(sys.argv[1]))
