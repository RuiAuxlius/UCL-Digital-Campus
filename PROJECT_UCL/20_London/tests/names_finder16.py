from pathlib import Path
import bpy
f=Path('../17_Exports/London/Workshop/.finder_pending.blend')
with bpy.data.libraries.load(str(f.resolve())) as (s,d):
 print(f.stat().st_size,s.scenes,len(s.objects),len(s.cameras))
