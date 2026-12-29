from pathlib import Path
import json,math,sys,numpy as np,bpy
D=Path.cwd();T=D/'tests/South15'
sys.path[:0]=[str(D),str(D/'fronts')]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
names=json.load(open('tests/Before15/source.json'))
selected=[names[str(i)].split('/')[-1] for i in [94,885,887,888,1189,1193]]
print('STUDY',selected)
with bpy.data.libraries.load(str(D.parent/'10_Master_Scenes/UCL_014.blend'),link=False) as (r,w):
 for c in selected:assert c in r.collections,c
 w.collections=selected
 w.objects=[n for n in r.objects if n.startswith('CAM 21 · ')]
assert len(w.objects)==1
for c in w.collections:bpy.context.scene.collection.children.link(c)
o=w.objects[0]
bpy.context.scene.collection.objects.link(o);bpy.context.scene.camera=o
bpy.context.view_layer.update()
print(o.name,o.type,o.location)
for l in o.animation_data.action.layers:
 for s in l.strips:
  for b in s.channelbags:
   for c in b.fcurves:
    print('Curve',c.data_path,c.array_index,len(c.keyframe_points),c.keyframe_points[0].interpolation,c.keyframe_points[0].co[:],c.keyframe_points[-1].co[:])
bpy.ops.wm.save_as_mainfile(filepath=str(T/'gower.blend'),compress=True)
print('Local collections:',len(bpy.data.objects),len(bpy.data.meshes))
