import sys
from pathlib import Path
sys.path.insert(0,'tools')
import bpy, numpy as np
from finder16 import open_scene
from house16 import WS
from refit16 import world
open_scene(WS/'Horseshoe.blend')
import upholstery16 as u
s=bpy.context.scene
print('Seam check',u.fit(s))
print('objects',len(s.objects))
