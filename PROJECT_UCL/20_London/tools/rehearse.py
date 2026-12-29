from call_sheet import *
import json
src=D/'data'/'cast'/'Rehearsal.blend'
roles=json.loads(src.with_suffix('.json').read_text())
with bpy.data.libraries.load(str(src),link=False) as (a,b):
 b.collections=[i for i in a.collections if i.startswith('Cast ')]
index={}
for col in b.collections:
 s.collection.children.link(col)
 arm=next(o for o in col.objects if o.type=='ARMATURE')
 ob=next(o for o in col.objects if o.type=='MESH'and o.name.startswith('DRL '))
 arm.rotation_euler.z=0;arm.location=(0,0,0)
 index[arm['study']]=(arm,ob,col)
s.render.resolution_x=1196;s.render.resolution_y=575;c.location.z=1.66;c.rotation_euler=(Vector((0,0,1.116))-c.location).to_track_quat("-Z","Y").to_euler();s.render.threads=3
s.render.use_persistent_data=True
def inspect():
 import numpy as np
 for t in range(1,25):
  s.frame_set(t);dg=bpy.context.evaluated_depsgraph_get()
  for k,(arm,ob,col)in index.items():
   if roles[k]['action']!='walk':continue
   me=ob.evaluated_get(dg).data
   v=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',v);v=v.reshape(-1,3)
   j=v[:,2].argmin()
   if v[j,2]<-.009:
    v0=ob.data.vertices[j]
    print(k,t,str(j),v[j].round(3),np.array(v0.co).round(3),[(ob.vertex_groups[g.group].name,round(g.weight,2)) for g in v0.groups],flush=True)
def checks(frames):
 codes=list(roles)
 for j in range(0,len(codes),5):
  if j>=10 and len(sys.argv)==1:break
  selected=codes[j:j+5]
  for k,(arm,ob,col)in index.items():col.hide_render=k not in selected
  for frame in frames:
   s.frame_set(frame)
   for i,code in enumerate(selected):
    arm,ob,col=index[code];arm.location.x=(i-2)*1.123
    arm.rotation_euler.z={1:math.pi*.53,7:math.pi*.95,13:math.pi*.53,19:math.pi*1.33}.get(frame,math.pi)
   print(j,frame,selected,flush=True)
   s.render.filepath=str(D/'tests'/('gait_%02d_%02d.png'%(j,frame)))
   bpy.ops.render.render(write_still=True)
inspect();checks([int(v)for v in sys.argv[1:]]or [1,7,13,19])
