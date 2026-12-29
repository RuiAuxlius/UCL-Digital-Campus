"""First-pass plates in the untouched 010 scene for direct comparison."""
import bpy,sys,time,json,math
from mathutils import Vector
from pathlib import Path
D=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(D.parent/'10_Master_Scenes/UCL_010.blend'),load_ui=False,use_scripts=False)
s=bpy.context.scene
opts=bpy.context.preferences.addons['cycles'].preferences
opts.compute_device_type='METAL';opts.refresh_devices()
for d in opts.devices:d.use=d.type=='METAL'
s.render.engine='CYCLES';s.cycles.device='GPU';s.render.use_persistent_data=True
s.render.resolution_x=840;s.render.resolution_y=525;s.render.resolution_percentage=100;s.cycles.samples=5
s.cycles.max_bounces=4;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=2;s.cycles.use_denoising=True;s.cycles.sample_clamp_indirect=4.
s.render.threads_mode='FIXED';s.render.threads=5
for ob in bpy.data.objects:
 for m in ob.modifiers:
  if m.type=='BEVEL':m.show_render=False
for i,(eye,tgt,lens,shift)in enumerate([
((0,-47,1.66),(0,3,3.2),29,.131),
((121,-72,1.57),(-65,-75,4.1),66,.086),
((-17,-79.9,1.7),(0,-52,3.7),33,.102),
((-54,-67,1.65),(6,-85,6.2),36,.061),
((218,-69,1.6),(268,-67,4),52,.065),
((63,-27,90),(-42,5,12),26,0)]):
 c=s.camera;c.animation_data_clear();c.data.animation_data_clear()
 c.location=eye;c.rotation_euler=(Vector(tgt)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
 c.data.lens=lens;c.data.shift_y=shift
 s.render.filepath=str(D/'tests'/f'old{i}.png')
 t=time.monotonic();bpy.ops.render.render(write_still=True)
 print('View',i,'time',time.monotonic()-t,flush=True)
