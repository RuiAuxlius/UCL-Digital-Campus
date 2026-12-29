import sys
from pathlib import Path
sys.path.insert(0,'tools')
import bpy, numpy as np
from finder16 import open_scene
from house16 import WS
from refit16 import world
open_scene(WS/'Horseshoe.blend')
from collections import Counter
s=bpy.context.scene
print('world',s.world.name,'EV',s.view_settings.exposure)
L=[o for o in s.objects if o.type=='LIGHT'and not o.hide_render]
print(Counter(o.data.type for o in L))
def line(o):
 a=o.data
 return a.type, o.name,round(a.energy,2),np.round(o.matrix_world.translation,2).tolist(),round(getattr(a,'angle',0),4),round(getattr(a,'size',0),4),round(getattr(a,'shadow_soft_size',0),4),a.use_shadow
for o in sorted(L,key=lambda o:-o.data.energy):
 a=o.data;x,y,z=o.matrix_world.translation
 if a.type=='SUN'or(57<y<76 and abs(x+2)<12 and z<21 and a.energy>130):print(*line(o))
for m in bpy.data.materials:
 if not m.name.startswith('Theatre 16 •')or m.name.split('bt16')[-1].split('.')[0]not in ('Piping','Opera','Dust','Tin','Pepper','Shell'):continue
 from finishes16 import bs
 p=bs(m)
 print(m.name,'rough',round(p.inputs['Roughness'].default_value,2),'albedo',np.array(p.inputs['Base Color'].default_value).round(3),'base link',p.inputs['Base Color'].is_linked)
 for k in m.node_tree.nodes:
  if k.type in ['MIX_RGB','BRIGHTCONTRAST']and k.inputs[1].type=='RGBA':print(k.label,np.array(k.inputs[1].default_value).round(3),np.array(k.inputs[2].default_value).round(3))

