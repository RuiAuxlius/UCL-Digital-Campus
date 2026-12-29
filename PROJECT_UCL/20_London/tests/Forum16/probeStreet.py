import sys
from pathlib import Path
sys.path.insert(0,str(Path('tools').resolve()))
from daymark16 import *
import boulevard16 as bd
s=open_room();col=bd.add([s])
for c in bpy.data.collections:
 if 'Gordon •' in c.name:
  print('COL',c.name,np.array(c.instance_offset).round(2),len(c.objects),[o.name[:21]for o in list(c.objects)[:5]])
for o in bpy.data.objects:
 if o.name.startswith(('Birch worktop','Seat slat','Compost •','Reveal •','Stripes','Arm pad','Apron • eApricot','Shrub','Powder-coated frame')):
  if not any('Gordon •' in c.name for c in o.users_collection):continue
  print('OBJ',o.name,'bbox',bd.box(o).round(3).tolist(),len(o.data.vertices))
s.view_layers[0].update()
dg=bpy.context.evaluated_depsgraph_get()
for z in (.323,1.37,2.04,4.826,6.79,9.33,13.65,16.647,19.29):
 for x in [16.85,17.61,17.88,18.73,19.23,20.19,20.628,20.906,21.241,21.902,23.7]:
  hit,p,n,idx,o,m=s.ray_cast(dg,Vector((x,96,z)),Vector((0,-1,0)),distance=22)
  print('DEPTH',x,z,round(p.y,3),o.name if hit else '-')
for o in s.objects:
 if o.type=='MESH' and len(o.material_slots) and ('brick'in o.name.lower()or'South slips'in o.name or 'Vent •'in o.name):
  (x,y,z),(a,b,c)=bd.box(o)
  if 14<a and 25>x and b>85:
   print('MAT',o.name,o.material_slots[0].material.name,np.round([x,y,z,a,b,c],2))

