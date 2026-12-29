import sys
from pathlib import Path
sys.path.insert(0,'tools')
import bpy, numpy as np
from finder16 import open_scene
from house16 import WS
from refit16 import world
open_scene(WS/'Horseshoe.blend')
for coll in bpy.data.collections:
 if not coll.name.startswith(('Asset · BT16 chair','Asset · BT16 open','Asset · BT16 aisle')):continue
 print(coll.name,len(coll.objects))
 if 'chair'in coll.name and '0'not in coll.name:continue
 for o in coll.objects:
  if o.type!='MESH':continue
  p=world(o)
  print(o.name,len(p),len(o.data.polygons),[i.name for i in o.data.materials],[m.type for m in o.modifiers],p.min(0).round(4),p.max(0).round(4))
  if 'chair 0'in coll.name:
   np.savez('tests/Arcade16/'+o.name.replace('/','-')+'.npz',p=p)
   print(' sample',p[0:8:3].round(4).tolist(),list(o.data.polygons[0].vertices))
print('done')
