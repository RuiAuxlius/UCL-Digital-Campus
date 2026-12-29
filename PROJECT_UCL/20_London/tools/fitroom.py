import bpy,sys
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.render.fps=24
for i,name in enumerate('casual-walker hiker dog-walker road-worker cyclist'.split()):
 file=str(D/'tests'/'cast'/(name+'_0.glb'))
 previous=set(o.name for o in bpy.data.objects)
 bpy.ops.import_scene.gltf(filepath=file,import_pack_images=True,merge_vertices=False,import_select_created_objects=False)
 objs=[o for o in bpy.data.objects if o.name not in previous]
 print(name,[(o.name,o.type,o.parent.name if o.parent else None,tuple(round(u,2) for u in o.dimensions))for o in objs])
 arm=next(o for o in objs if o.type=='ARMATURE');shape=next(o for o in objs if o.type=='MESH')
 ad=arm.animation_data
 if i==0:
  for o in objs:print('act',o.name, o.animation_data and o.animation_data.action)
  print([(t.name,[(r.name,r.action.name,r.action_slot.name_display,tuple(r.action.frame_range))for r in t.strips]) for t in ad.nla_tracks])
  for b in arm.pose.bones:
   if b.name.endswith('_R')or b.name in ('head','hips','chest','spine','spine1'):print(b.name,tuple(round(u,4) for u in arm.matrix_world@b.bone.head_local),tuple(round(u,4)for u in arm.matrix_world@b.head))
  print('MAT',[(n.name,n.type) for n in shape.data.materials[0].node_tree.nodes])
  print('LOCAL',arm.matrix_world,shape.matrix_world)
 st=next(t.strips[0] for t in ad.nla_tracks if 'walk' in t.name)
 ad.action=st.action;ad.action_slot=st.action_slot
 for t in ad.nla_tracks:t.mute=True
 for o in objs:
  if not o.parent:o.location.x+=(i-2)*1.25
s.frame_set(6)
s.world=bpy.data.worlds.new('Day');s.world.use_nodes=True
w=s.world.node_tree.nodes.get('Background');w.inputs[0].default_value=(.55,.602,.693,1);w.inputs[1].default_value=.62
bpy.ops.mesh.primitive_plane_add(size=400)
bpy.ops.object.light_add(type='AREA',location=(2,-6,6));l=bpy.context.object;l.data.energy=530;l.data.size=4;l.rotation_euler=(Vector((0,0,.8))-l.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(2.5,-12.31,1.402));c=bpy.context.object;c.data.lens=71;c.rotation_euler=(Vector((0,0,.942))-c.location).to_track_quat('-Z','Y').to_euler();s.camera=c
s.render.engine='CYCLES';s.cycles.samples=7;s.cycles.use_denoising=True;s.cycles.max_bounces=4;s.view_settings.look='AgX - Medium High Contrast'
s.render.resolution_percentage=100;s.render.resolution_x=1350;s.render.resolution_y=526
s.render.filepath=str(D/'tests'/'tevy.png')
bpy.ops.render.render(write_still=True)
