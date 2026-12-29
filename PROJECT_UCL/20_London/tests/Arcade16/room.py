import sys
sys.path.insert(0,'tools')
import bpy,numpy as np
from finder16 import open_scene,ROOT
from refit16 import world
from collections import Counter
open_scene(ROOT/'Viewfinder/Jeremy Bentham Room.blend')
s=bpy.context.scene
print('cam scenarios',[(sc.name,len(sc.objects),sc.camera.name)for sc in bpy.data.scenes])
for o in s.objects:
 if o.type!='MESH' or not any('Piers and' in x.name or 'Suspended ceiling and' in x.name for x in o.users_collection):continue
 p=world(o)
 print(o.name,o.users_collection[0].name,[m.name for m in o.data.materials],len(p),p.min(0).round(3),p.max(0).round(3))
print('checked')
