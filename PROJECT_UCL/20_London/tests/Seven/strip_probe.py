from pathlib import Path
import bpy,os
wd=Path(__file__).resolve().parents[2]
plate=wd/'proofs/Halls/C8/Gordon Street.mp4'
bpy.ops.wm.read_factory_settings(app_template='Video_Editing')
print("work",bpy.context.window.workspace.name)
for t in bpy.data.screens:
 for a in t.areas:
  if a.type=='SEQUENCE_EDITOR':print(t.name,a.type,a.spaces.active.view_type,a.spaces.active.display_mode)
s=bpy.context.scene
print(s.name,s.render.image_settings.media_type,s.render.image_settings.file_format)
e=s.sequence_editor_create()
o=e.strips.new_movie('Scene',str(plate),2,1)
print(o.split.__doc__)
print(o.content_start,o.left_handle,o.right_handle,o.duration,o.content_duration)
k=o.split(73,'SOFT')
print([(a.name,a.left_handle,a.right_handle,a.duration,a.content_duration,a.content_start,a.left_handle_offset,a.right_handle_offset)for a in e.strips])
print(k)
print([(w.name,w.type)for w in bpy.data.objects])
print([k for k in dir(bpy.context.scene.render)if 'color' in k])
print([k for k in dir(bpy.context.scene)if 'sync'in k])
print(s.render.ffmpeg.format,s.render.ffmpeg.audio_codec,s.render.ffmpeg.constant_rate_factor)
for t in bpy.context.screen.areas:
 if t.type=='SEQUENCE_EDITOR':
  print(t.spaces.active.view_type)
  reg=next(w for w in t.regions if w.type in ('WINDOW','PREVIEW'))
  with bpy.context.temp_override(area=t,region=reg):
   print(bpy.ops.sequencer.view_all.poll(),bpy.ops.sequencer.view_all_preview.poll())

