"""Add an optional three-chapter camera edit to a copy of the interiors study.
Uses the actual camera matrices and mix, never imports the film as a texture.
"""
from pathlib import Path
import hashlib, sys, json, math, bpy
from mathutils import Matrix,Vector
D=Path(__file__).resolve().parents[1];sys.path.insert(0,str(D/'video'))
import arrival as A
from blocking14 import J
import numpy as np
F=D.parent/'17_Exports/London/Workshop'
base=F/'Walking In.blend';file=F/'Walking In Edit.blend';report=D/'logs/Edit14.json'
temp=F/'.walking_edit_pending.blend'
TITLES=['Bedford Way','Turnstiles','Lower level 3','Main stair','Library walk',
        'Maple Street','Reception','Court stair','First floor','London corridor',
        'Gordon Street','Lift lobby','Lower stair','Open well','Level six']
MASTER='00   /   Walking In   •   60 s'
def setting(scene):
 r=scene.render;r.fps=24;r.fps_base=1
 r.resolution_x=3840;r.resolution_y=2160;r.resolution_percentage=50
 r.pixel_aspect_x=r.pixel_aspect_y=1
 r.use_sequencer=scene.name==MASTER
 r.use_file_extension=True;r.image_settings.file_format='PNG'
 r.image_settings.color_mode='RGB';r.image_settings.color_depth='16'
 r.filepath='//Renders/Walking In/'+scene.name[:2]+'_'
 scene.frame_start=1
 scene.frame_end=1440 if scene.name==MASTER else 480
def path(row):
 p=A.STAGE/row['file']
 assert J.sha(p)==row['sha256']
 raw=np.fromfile(p,'<f4').reshape(-1,36)
 assert len(raw)==row['end']
 return J.triad(raw)
def matrix(q):
 x,y,z,h,tilt,roll=q[:6]
 front=Vector((math.sin(h)*math.cos(tilt),math.cos(h)*math.cos(tilt),math.sin(tilt)))
 side=front.cross(Vector((0,0,1))).normalized()
 side=side*math.cos(roll)+side.cross(front)*math.sin(roll)
 up=side.cross(front)
 m=Matrix((side,up,-front)).transposed().to_4x4()
 m.translation=(x,y,z)
 return m
def install(s,coll,row,j,take=None,title=None,start_frame=None,duration=480):
 v=path(row)if take is None else take;assert np.ptp(v[:,6])<.00003
 name='CUT %02d    %s'%(j+1,TITLES[j]if title is None else title)
 start=int(row['first'])-480*(j//5) if start_frame is None else start_frame
 end=start+len(v)-1;assert 1<=start<end<=duration
 lens=bpy.data.cameras.new(name);lens.sensor_fit='HORIZONTAL';lens.sensor_width=36.
 lens.lens=float(18.*np.median(v[:,6]));lens.clip_start=.023;lens.clip_end=4600.
 lens.display_size=.155
 cam=bpy.data.objects.new(name,lens);coll.objects.link(cam)
 cam.rotation_mode='QUATERNION'
 cam['File frame']=row['first'];cam['Local in']=start;cam['Local out']=end
 cam['Pose source']=str(row['rule']);cam['Camera SHA256']=row['sha256']
 prev=None
 for f,q in enumerate(v,start):
  transform=matrix(q);r=transform.to_quaternion()
  if prev and prev.dot(r)<0:r.negate()
  prev=r.copy()
  cam.location=transform.translation;cam.rotation_quaternion=r
  for key in ('location','rotation_quaternion'):
   assert cam.keyframe_insert(data_path=key,frame=f,group='Dolly')
 action=cam.animation_data.action
 for lay in action.layers:
  for strip in lay.strips:
   for bag in strip.channelbags:
    for curve in bag.fcurves:
     for key in curve.keyframe_points:key.interpolation='LINEAR'
 s.timeline_markers.new(name,frame=start).camera=cam
 if start==1:s.camera=cam
 return name
def edit(rows):
 assert J.sha(base)==J.load(D/'logs/Inside14.json')['sha256']
 bpy.ops.wm.open_mainfile(filepath=str(base),load_ui=False,use_scripts=False)
 d=bpy.data;scenes=sorted(d.scenes,key=lambda s:s.name)
 assert len(scenes)==3
 main=d.scenes.new(MASTER);setting(main)
 main.render.engine='CYCLES';main.view_settings.view_transform=scenes[0].view_settings.view_transform
 main.render.use_sequencer=True;main.render.use_compositing=False
 main['Camera matrix source']='Walking In / viewer, 014'
 main['Source study SHA256']=J.sha(base)
 seq=main.sequence_editor_create()
 for i,s in enumerate(scenes):
  setting(s);s.timeline_markers.clear()
  c=bpy.data.collections.new('Pictures   /   '+s.name);s.collection.children.link(c)
  for j in range(5*i,5*i+5):
   name=install(s,c,rows[j],j)
   main.timeline_markers.new(name,frame=rows[j]['first'])
  s.frame_set(1)
  strip=seq.strips.new_scene(A.CREDITS[i][0],s,2,480*i+1)
  if hasattr(strip,'scene_input'):strip.scene_input='CAMERA'
  if hasattr(strip,'scene_camera'):strip.scene_camera=None
  print('SOURCE',strip.name,strip.frame_final_duration,s.camera.name,flush=True)
 track=A.W/'mix.wav'
 if not track.is_file():A.mix(rows)
 sound=seq.strips.new_sound('Landings    /    room tone and score',str(track),1,1)
 sound.show_waveform=True
 if sound.frame_final_duration==1441:sound.frame_final_duration=1440
 main['Audio SHA256']=J.sha(track)
 print('SOUND',sound.frame_final_duration,sound.sound.name,flush=True)
 bpy.ops.file.pack_all()
 assert sound.sound.packed_file
 sound.sound.filepath='//Landings - Walking In mix.wav'
 bpy.context.window.scene=main;main.frame_set(1)
 # Dedicated cut has its own contents page. The study keeps its selectable cameras.
 for txt in list(d.texts):
  if txt.name.startswith('02   /   Set camera'):d.texts.remove(txt)
 t=d.texts.new('00   /   Read me');t.use_fake_user=True
 t.write("""WALKING IN    /    CAMERA EDIT    /    UCL 014

Scene 00 contains the three scene strips and the packed 48 kHz mix.
Use Video Editing to play the audio. Scrub in the individual source scenes
to examine or adjust one of the 15 actual camera moves. Numpad 0 enters
the active camera. Every cut is bound to a timeline marker.
Each source scene runs from 1 to 480 at 24 fps. The full edit runs 1–1440.
Choose 100% for 3840 x 2160. The initial setting is 50%.

This is a working 3D edit. It preserves the framing and the mix. Lighting,
exterior surroundings and shading in this smaller Cycles study differ
from the published Metal movie, which also includes titles and grading.
Use Walking In.blend for the uncut walks. Use UCL_014 for street context.
© OpenStreetMap contributors, ODbL 1.0    openstreetmap.org/copyright
Project notes, references and licence details in 20_London/fronts/WalkingIn.md.
""")
 for screen in d.screens:
  for area in screen.areas:
   if area.type=='TEXT_EDITOR':area.spaces.active.text=t
   if area.type=='VIEW_3D':
    area.spaces.active.region_3d.view_perspective='PERSP'
    area.spaces.active.overlay.show_overlays=False
 # Start in the first source scene in a useful camera view, with the edit accessible by name.
 bpy.context.window.scene=scenes[0];scenes[0].frame_set(1)
 for area in bpy.context.screen.areas:
  if area.type=='VIEW_3D':
   r=area.spaces.active.region_3d;r.view_perspective='CAMERA';r.view_camera_zoom=4
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(temp),compress=True)

def verify(output,rows):
 bpy.ops.wm.open_mainfile(filepath=str(output),load_ui=False,use_scripts=False)
 d=bpy.data
 assert len(d.scenes)==4 and not d.libraries
 assert not [i for i in d.images if i.source=='FILE' and not i.packed_file]
 main=d.scenes[MASTER]
 ed=main.sequence_editor.strips
 scene_strips=sorted((s for s in ed if s.type=='SCENE'),key=lambda s:s.frame_final_start)
 assert len(scene_strips)==3 and len(ed)==4
 sound=next(s for s in ed if s.type=='SOUND')
 assert sound.frame_final_start==1 and sound.frame_final_duration==1440
 assert sound.sound.packed_file and hashlib.sha256(sound.sound.packed_file.data).hexdigest()==main['Audio SHA256']
 e=[];ang=[];foc=[];ids=[];tested=0
 for i,st in enumerate(scene_strips):
  assert (st.frame_final_start,st.frame_final_duration)==(480*i+1,480)
  s=st.scene;assert (s.frame_start,s.frame_end)==(1,480)
  markers=sorted(s.timeline_markers,key=lambda t:t.frame)
  for cut in range(5):
   row=rows[5*i+cut];cam=markers[cut].camera;v=path(row)
   start=row['first']-480*i;ids.append(cam.name)
   assert markers[cut].frame==start and cam['Camera SHA256']==row['sha256']
   action=cam.animation_data.action
   bag=action.layers[0].strips[0].channelbags[0]
   curves={(c.data_path,c.array_index):c for c in bag.fcurves}
   assert len(curves)==7
   for frame,q in enumerate(v,start):
    target=matrix(q)
    loc=Vector([curves['location',axis].evaluate(frame)for axis in range(3)])
    from mathutils import Quaternion
    rot=Quaternion([curves['rotation_quaternion',axis].evaluate(frame)for axis in range(4)])
    a=rot@Vector((0.,0.,-1.));b=-target.col[2].xyz
    e.append((loc-target.translation).length)
    ang.append(math.degrees(math.atan2(a.cross(b).length,a.dot(b))))
    foc.append(abs(cam.data.lens-18.*q[6]))
    tested+=1
   for fr in (start,start+len(v)//2,start+len(v)-1):
    s.frame_set(fr)
    assert s.camera==cam,(fr,s.camera.name,cam.name)
  s.frame_set(1)
 assert tested==1440 and max(e)<.00025 and max(ang)<.00025 and max(foc)<.0001
 info=dict(source=J.sha(base),sha256=J.sha(output),film_title='Walking In',file=file.name,scenes=4,cuts=ids,
           samples=tested,seconds=60,fps=24,sound=main['Audio SHA256'],packed=True,
           position_error_m=max(e),axis_error_deg=max(ang),lens_error_mm=max(foc))
 return info
if __name__=='__main__':
 rows,_=A.sources();check='--check'in sys.argv
 if not check:edit(rows)
 info=verify(file if check else temp,rows)
 if not check:temp.replace(file);A.store(report,info)
 else:assert J.load(report)['sha256']==info['sha256']
 print('EDIT',info,flush=True)

