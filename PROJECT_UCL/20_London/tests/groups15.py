from pathlib import Path
import bpy
with bpy.data.libraries.load(str(Path('tests/UCL_015.blend').absolute()),link=False)as (r,w):
 print([n for n in r.collections if n.startswith(('0','20 ','21 ')) or any(t in n for t in ('Reclaimed','Yorkstone','Drainage','Datum','Bronze datum','Paving'))])
