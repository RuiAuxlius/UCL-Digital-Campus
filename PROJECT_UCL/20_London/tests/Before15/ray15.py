import bpy,sys,json,math,time
from pathlib import Path
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath=str(Path('../17_Exports/London/Workshop/Between Two Gates.blend').resolve()),load_ui=False,use_scripts=False)
s=bpy.context.scene;deps=bpy.context.evaluated_depsgraph_get()
origin=Vector((169.298,-56.385,2.578))
a=Vector((169.184,-61.187,-.229));f=(a-origin).normalized();r=f.cross(Vector((0,0,1))).normalized();up=r.cross(f)
rows=[]
for y in [231,248,257,265,269,272,275,282,297,317,328,344,365]:
 for x in [265,405,475,530,625,664,705,785]:
  ray=f+r*((x-480)*36/(960*19.6))+up*((270-y)*36/(960*19.6))
  h,p,n,i,ob,m=s.ray_cast(deps,origin,ray.normalized(),distance=25.)
  row=[x,y,ob.name if ob else 'None',[round(a,4)for a in p],i]
  rows.append(row)
  if x in (475,530) and y<298:print(row,flush=True)
Path('tests/Before15/stair_hits.json').write_text(json.dumps(rows))
print({k[2] for k in rows})
