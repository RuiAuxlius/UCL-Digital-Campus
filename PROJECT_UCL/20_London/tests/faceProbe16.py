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
from mathutils import Vector
dg=bpy.context.evaluated_depsgraph_get()
for q in (2705,2703,2704):
 o=next(a for a in bpy.data.scenes if a.name.startswith(str(q))).camera
 B=o.matrix_world.to_3x3()
 start=o.matrix_world.translation
 if not any(start):start=o.matrix_basis.translation;B=o.matrix_basis.to_3x3()
 print('view',q,list(start))
 k=next(a for a in json.load(open('logs/Halls16/Resections.json'))['plates'] if a['id']==q)
 E=Vector(k['eye']);f=k['focal_px'];R=np.array(k['basis']);u,v=k['principal']
 ps={2705:[(x,y)for x in (95,254,460,562)for y in (6,57,84,127,274,363,391,463)],2703:[(624,85),(524,184),(519,254),(434,458),(692,397),(370,497),(105,255)],2704:[(69,242),(176,333),(502,210),(501,273),(433,430),(489,613)]}
 for x,y in ps[q]:
  d=Vector(R@[(x-u)/f,(v-y)/f,-1]).normalized()
  hit,t,n,_,target,_=s.ray_cast(dg,E,d,distance=100)
  print(x,y,'->',target.name if hit else '-',np.round(t[:],3).tolist() if hit else None,flush=True)

