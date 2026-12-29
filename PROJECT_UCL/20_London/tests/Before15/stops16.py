import bpy
from pathlib import Path
path=Path('../17_Exports/London/Workshop/.before_screening.blend').resolve()
bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
for r in sorted(bpy.data.scenes,key=lambda s:s.name)[1:]:
 print(r.name,'active?',r==bpy.context.scene)
 strips=r.animation_data.action.layers[0].strips[0]
 curves=[v for g in strips.channelbags for v in g.fcurves if 'exposure'in v.data_path]
 print([(z.data_path,list(zip([int(v.co[0])for v in z.keyframe_points],[round(v.co[1],5)for v in z.keyframe_points])))for z in curves])
 for step in (0,1):
  if step:bpy.context.window.scene=r
  for m in sorted(r.timeline_markers,key=lambda m:m.frame):
   r.frame_set(m.frame)
   y=r.cycles.film_exposure;ev=2.**m.camera['Cycles EV'];val=curves[0].evaluate(m.frame)
   if abs(y-ev)>.0001 or abs(val-ev)>.0001:
    print('Mismatch',m.frame,m.camera.name,round(float(y),4),round(float(val),4),round(ev,4),step, r.camera==m.camera)
  if step:print('end',r.name)
