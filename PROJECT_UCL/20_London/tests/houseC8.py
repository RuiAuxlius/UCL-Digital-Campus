import sys
from pathlib import Path
sys.path.insert(0,'tools')
import bpy
import numpy as np,json,math
from finder16 import open_scene
from seats16 import WS
open_scene(WS/'Viewfinder/Bloomsbury Theatre.blend')
s=bpy.context.scene
from mathutils import Vector
rows=[]
for ob in s.objects:
 group=";".join(c.name for c in ob.users_collection)
 k=ob.instance_collection
 if ob.type=='EMPTY'and not k:continue
 info=''
 if k:info=k.name
 if ob.type=='LIGHT':info=str(round(ob.data.energy,3))
 if ob.type=='MESH':info=str(len(ob.data.vertices))
 if ob.type=='CAMERA':continue
 p=np.asarray(ob.matrix_world)
 if ob.type=='MESH':
  a=np.asarray(ob.bound_box)@p[:3,:3].T+p[:3,3]
  mm=np.r_[a.min(0),a.max(0)]
 else:mm=np.r_[p[:3,3],p[:3,3]]
 rows.append([group,ob.type,ob.name,info,*mm.round(4),round(ob.matrix_world.to_euler().z,4)])
with open('tests/C8house.tsv','w')as t:
 for row in sorted(rows):print(*row,sep='\t',file=t)
print(len(rows))
