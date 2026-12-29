import bpy, sys,json,os
from pathlib import Path
D=Path.cwd()
sys.path.insert(0,str(D/'tools'))
from refit16 import world,groups
from return16 import link
from cases16 import open_scene,FILES
import numpy as np
open_scene(FILES/'Jeremy Bentham Room.blend');s=bpy.context.scene
c=link(s,2)
s.view_layers[0].update()
for o in s.objects:
 if o.type!='MESH' or o.hide_render:continue
 a=world(o);lo=a.min(0);hi=a.max(0)
 if lo[0]>-11.56 or hi[0]<-22.1 or lo[1]>51 or hi[1]<36.4 or lo[2]>8.2:continue
 name=o.users_collection[0].name
 def box(q):return [round(float(p),3)for p in np.r_[q.min(0),q.max(0)]]
 if o.name in c.all_objects:
  inds=[]
  for g in groups(o):
   v=a[g];x,y,z=v.min(0);X,Y,Z=v.max(0)
   if x>-11.56 or Y<36.4 or y>51 or z>8.4:continue
   if X< -12.8:continue
   inds.append(box(v))
  if inds:print(o.name,len(inds),*inds[:4],flush=True)
 elif not('glass' in o.name.lower()or'Wood' in o.name or'jb16' in o.name):
  print('SCENE',o.name,name,box(a),flush=True)

