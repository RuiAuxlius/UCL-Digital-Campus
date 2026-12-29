from pathlib import Path
import sys,json,numpy as np
import bpy
from mathutils import Vector
D=Path.cwd()
site=int(sys.argv[1])
folder=D.parent/'17_Exports/London/Workshop/Viewfinder'
name=['Student Centre','Jeremy Bentham Room','Bloomsbury Theatre'][site-1]
bpy.ops.wm.open_mainfile(filepath=str(folder/(name+'.blend')),load_ui=False,use_scripts=False)
s=bpy.context.scene
for a in bpy.data.scenes:print(a.name,a.view_settings.view_transform,a.view_settings.look,a.view_settings.exposure,a.world.node_tree.nodes.get('Background').inputs['Strength'].default_value)
for o in s.objects:
 if o.type=='LIGHT':
  x,y,z=o.matrix_world.translation
  if (site==3 and ((x>7 and y>83)or(x<4 and 60<y<71))) or (site==1 and 60<y<83 and 28<x<43)or(site==2 and 24<y<33):print(o.name,round(x,2),round(y,2),round(z,2),round(o.data.energy,3),round(o.data.size,2))
 if o.type=='MESH' and any(a.lower()in o.name.lower()for a in sys.argv[2:]):
  slots=[t.material.name for t in o.material_slots if t.material]
  print('M',o.name,len(o.data.vertices),o.data.users,*slots)
  for t in slots:
   m=bpy.data.materials[t];ns=m.node_tree.nodes
   if t in globals():continue
   globals()[t]=True
   print(t, [[n.type] + ([n.image.name] if n.type=='TEX_IMAGE' else [])for n in ns])
   for n in ns:
    if n.type=='BSDF_PRINCIPLED':
     for i in n.inputs:
      if i.name not in ('Base Color','Roughness','Metallic','Specular IOR Level','Emission Color','Emission Strength','Transmission Weight'):continue
      print(i.name,list(i.default_value)if i.type=='RGBA'else i.default_value,i.is_linked)

