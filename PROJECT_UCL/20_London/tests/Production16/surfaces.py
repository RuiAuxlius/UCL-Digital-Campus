"""Identify materials in the packed studies for the follow-up light tests."""
import sys,json
from collections import Counter
sys.path.insert(0,'tools')
from letterpress16 import D,save
from finder16 import open_scene
from mathutils import Vector
from pathlib import Path
import numpy as np,bpy
root=D.parent/'17_Exports/London/Workshop'
def material_sample(s,u,v,dg):
 c=s.camera;o=c.matrix_world
 w=s.render.resolution_x;h=s.render.resolution_y;a=c.data
 ray=o.to_3x3()@Vector([u-.5+a.shift_x,(.5-v)*h/w+a.shift_y,-a.lens/36.])
 eye=o.translation
 out=[]
 for d in range(8):
  ok,x,n,i,g,m=s.ray_cast(dg,eye,ray,distance=160)
  if not ok:break
  mat=','.join((slot.material.name if slot.material else '')for slot in g.material_slots)
  out.append([g.name,g.users_collection[0].name if g.users_collection else '-',mat,[round(k,4)for k in x]])
  if not any(l in mat.lower()for l in ['pane','glass','transparen']):break
  eye=x+ray.normalized()*.028
 return out
if __name__=='__main__':
 p,intw,inth,n,j=sys.argv[1:6]
 open_scene(root/(p+'.blend'))
 s=next(sc for sc in bpy.data.scenes if sc.name.startswith(n))
 bpy.context.window.scene=s;s.view_layers[0].update()
 dg=bpy.context.evaluated_depsgraph_get()
 coords=[tuple(map(float,t.split(',')))for t in sys.argv[6:]]
 xy={}
 for i,k in coords:
  q=material_sample(s,i/int(intw),k/int(inth),dg)
  xy[f'{i:g},{k:g}']=q
 save(D/('tests/Production16/'+j+'.json'),xy)
 print(len(xy),'rays')

