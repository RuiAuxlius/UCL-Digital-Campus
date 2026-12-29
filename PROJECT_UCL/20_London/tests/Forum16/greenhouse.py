from pathlib import Path
import sys
sys.path.insert(0,str(Path('tools').resolve()))
from perennials16 import *
import boulevard16 as bd
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
bd.add([s])
r=build()
print(check(r))
