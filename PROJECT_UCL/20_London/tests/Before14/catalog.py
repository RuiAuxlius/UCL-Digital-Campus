from pathlib import Path
import bpy,json
D=Path.cwd()
file=D.parent/'17_Exports/London/Workshop/Walking In.blend'
bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False,use_scripts=False)
s=bpy.context.scene
def rec(c):
 for sc in c.children:
  yield sc
  yield from rec(sc)
for c in rec(s.collection):
 print(c.name,len(c.objects))
 if 'six steps' in c.name:
  for o in c.objects:print(o.name,o.data.name if o.data else None, len(o.data.vertices)if o.type=='MESH'else'-', list(o.location),o.parent.name if o.parent else '---',o.active_material.name if o.active_material else 0)
print('CAM',s.camera.name,s.camera.data.lens,s.view_settings.view_transform,s.view_settings.look)

