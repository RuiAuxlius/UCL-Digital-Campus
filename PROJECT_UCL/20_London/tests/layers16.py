from pathlib import Path
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(str(Path('../10_Master_Scenes/UCL_016.blend').resolve()),link=False)as (a,b):
 for name in sorted(a.collections): print(name)

