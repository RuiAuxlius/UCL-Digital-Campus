import sys
from pathlib import Path
sys.path.insert(0,str(Path('tools').resolve()))
from firstlight16 import *
def debug(s,key):
 h=tune(s,key)
 s.frame_set(1)
 dg=bpy.context.evaluated_depsgraph_get()
 day=h['day'];minu=h['utc_minute']
 n=next(x for x in data(Q/'Paths.json')['rows']if x[2]==day and x[3]==minu)
 ray=Vector(n[6]);points=field()
 sun=next(o for o in s.objects if o.type=='LIGHT'and o.data.type=='SUN')
 e=sun.evaluated_get(dg)
 print(key,'sun',e.data.energy,(e.matrix_world.to_3x3()@Vector((0,0,1.))),e.visible_diffuse,e.data.diffuse_factor,e.hide_render,sun.data.use_shadow,'at',n[:6])
 for i in n[-1][:max(n[0],20):max(1,n[0]//8)]:
  p=Vector(points[i]);delta=0.;names=[]
  for j in range(18):
   ok,co,no,face,hit,m=s.ray_cast(dg,p,ray,distance=145.)
   if not ok:break
   delta+=(co-p).length
   mat=hit.material_slots[hit.data.polygons[face].material_index].material.name if len(hit.material_slots)==1 and face<len(hit.data.polygons)else''
   names.append((round(delta,3),hit.name,mat if mat else'-'))
   p=co+ray*.0011
  print(i,names[:12],flush=True)
s=open_room()
print('World',s.world.name,s.world.cycles.sampling_method,s.view_settings.view_transform,s.view_settings.look,s.view_settings.exposure, s.cycles.sample_clamp_direct)
for o in s.objects:
 if o.type=='LIGHT'and o.data.type=='SUN':print(o.name,o.data.energy,o.data.use_nodes,o.data.diffuse_factor)
for k in ('Breakfast','June','Morning'):debug(s,k)
