from pathlib import Path
import sys
sys.path.insert(0,'tools')
from entrance import *
bpy.ops.wm.open_mainfile(filepath=str(OUT),use_scripts=False,load_ui=False)
D1=bpy.data;tag=D1.collections[TAG]
for obj in tag.objects:
 a=np.array([(obj.matrix_world@v.co-ROOT)[:]for v in obj.data.vertices])
 print(obj.name,len(a), a.min(0).round(3),a.max(0).round(3))
for o in bpy.context.scene.objects:
 if o.type!='MESH':continue
 if any(x in o.name for x in ['Desk','Reception','Enquiry','Bedford terrazzo','Oak desk','Graphite','glaz','Bent sliding panel','panel • io14','Side screen','Turnstile','Spine','Chalk']):
  a=np.array([(o.matrix_world@Vector(a)-ROOT)[:]for a in o.bound_box])
  if a[:,1].max()>1.8 and a[:,1].min()<9. and a[:,2].min()<4.1 and a[:,0].min()<9 and a[:,0].max()>-6:
   print('HALL',o.name, a.min(0).round(3),a.max(0).round(3))
for x in bpy.context.scene.objects:
 if x.type=='LIGHT':
  if (x.location-ROOT).length<=8.:print(x.name,(x.location-ROOT)[:],x.data.energy)
print('done')
