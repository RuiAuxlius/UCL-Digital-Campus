from pathlib import Path
import bpy,os
wd=Path(__file__).resolve().parents[2]
plate=wd/'proofs/Halls/C8/Gordon Street.mp4'
print(bpy.utils.app_template_paths(),bpy.app.version)
print(list(bpy.utils.app_template_paths()))
print([w.name for w in bpy.data.workspaces])
s=bpy.context.scene
e=s.sequence_editor_create()
print(e.strips.new_movie.__doc__,e.strips.new_sound.__doc__)
o=e.strips.new_movie("Test",str(plate),2,1)
print(o,o.frame_duration,o.frame_final_start,o.frame_final_end, o.fps)
print([(n,getattr(o,n,None))for n in ['frame_offset_start','frame_duration','frame_final_duration','frame_final_start','frame_final_end','color_tag','use_proxy','fit_method','media_playback_rate','filepath','animation_offset_start','use_auto_playback_rate']])
print([(p,getattr(s.render,p))for p in ['use_sequencer','use_persistent_data']])
print([i.identifier for i in e.bl_rna.properties])
print(s.view_settings.view_transform,s.sequencer_colorspace_settings.name)
o.frame_offset_start=72;o.frame_offset_end=72
print(o.frame_start,o.frame_final_start,o.frame_final_end,o.frame_final_duration)
a=e.strips.new_sound('Music',str(wd/'score/Counterfoil.wav'),1,1)
print(a.sound,a.frame_duration,hasattr(a.sound,'pack'),[n for n in dir(a)if 'wave' in n])
print([x.name for x in bpy.data.screens if any(k.type=='SEQUENCE_EDITOR' for k in x.areas)])
for t in bpy.data.screens:
 for a in t.areas:
  if a.type=='SEQUENCE_EDITOR':
   print(t.name,a.type,a.spaces.active.view_type,a.spaces.active.display_type)
print([n for n in dir(s.render)if 'ffmpeg'in n or 'format'in n or 'media'in n])
print([n for n in dir(s.render.image_settings)if 'format'in n or 'media'in n])

