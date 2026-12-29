import sys
from pathlib import Path
D=Path(__file__).resolve().parents[1];R=D.parent
sys.path[:0]=[str(D/'architecture'),str(D),str(R/'19_Campus'),str(R/'04_Scripts')]
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
import city,finishes
finishes.PALETTE.update(city.PALETTE)
q={'name':'CityTrial'}
C=city.folder('Trial',bpy.context.scene.collection)
city.blocks(bpy.context.scene,C,q)
dg=bpy.context.evaluated_depsgraph_get()
from collections import Counter
c=Counter()
for o in dg.object_instances:
 if o.is_instance:
  c[o.object.type]+=1
  if c[o.object.type]<3:print('Instance',o.object.name,list(o.matrix_world.translation),list(o.matrix_world.to_scale()))
print(c)
print('nodes',len(bpy.data.node_groups),'faces',sum(len(me.polygons)for me in bpy.data.meshes))
