from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()/'tools'))
from cases16 import *
open_scene(FILES/'.pending1.blend')
s=bpy.context.scene;s.view_layers[0].update()
for o in sorted(s.objects,key=lambda k:k.name):
 if o.type=='LIGHT'and ('Linen shade' in o.name or abs(o.matrix_world.translation.y-79.1)<.022) or (o.type=='EMPTY' and o.name.startswith('SC16 • Drum')):
  print(o.name,tuple(round(a,5)for a in o.location),tuple(round(a,5)for a in o.matrix_world.translation),o.parent, o.animation_data,flush=True)

