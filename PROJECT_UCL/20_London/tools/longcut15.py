"""Recreate the continuous camera and the switchable mix in a self-contained .blend.
No movie strip, retiming or interpolation across edits. Use --check to test on disk.
"""
from pathlib import Path
import sys,hashlib,math
import bpy,numpy as np
from mathutils import Vector,Quaternion
import cuts15 as E,leaf_motion15 as motion
from cuts14 import D,J,matrix,install,setting,F
import one_take15 as take
N=take.N
target=F/'Flagstones Edit.blend';temp=F/'.uncut_pending.blend'
receipt=D/'logs/FlagstonesEdit.json'
name='00   /   Flagstones   •   Two mixes'
camera_scene='01   /   Flagstones   •   226 metres'
sounds={1:('Chamber and street','chamber.wav'),2:('Street alone','walk.wav')}
def setup(scene,mix):
 setting(scene)
 scene.render.engine='CYCLES';scene.render.use_sequencer=mix
 scene.render.filepath='//Renders/Flagstones/'+('Mix_'if mix else'Camera_')
 scene.frame_end=N;scene.render.use_motion_blur=not mix
 scene.render.motion_blur_shutter=take.STOP
def make(src,track):
 assert J.sha(E.src)==J.load(D/'logs/Inside15.json')['sha256']
 paths=[take.T/m[1] for m in sounds.values()]
 if '--remix'in sys.argv or not all(p.exists()for p in paths):take.audio(src)
 bpy.ops.wm.open_mainfile(filepath=str(E.src),load_ui=False,use_scripts=False)
 d=bpy.data;s,=list(d.scenes)
 assert s['Source SHA256']==src['master']
 setup(s,False);s.name=camera_scene
 s.timeline_markers.clear()
 # Keep the street studies intact on disk. The print copy has one camera only.
 for o in list(s.objects):
  if o.type=='CAMERA':d.objects.remove(o,do_unlink=True)
 for col in list(s.collection.children):
  if len(col.all_objects)==0:d.collections.remove(col,do_unlink=True)
 dolly=d.collections.new('07   /   2500  •  24 fps');s.collection.children.link(dolly)
 k=install(s,dolly,dict(first=1,rule='2500 continuous walk',sha256=src['track']),0,
      take=track,title='Gower to Torrington',start_frame=1,duration=N)
 s.camera.name='CAM 2500   /   Gower to Torrington'
 s.timeline_markers.clear()
 motion.keyframes(s,take.OAK)
 motion.set_iron_phase(s,1.)
 s.view_settings.exposure=.82
 m=d.scenes.new(name);setup(m,True)
 m.render.use_compositing=False
 m.view_settings.view_transform=s.view_settings.view_transform
 m.view_settings.look=s.view_settings.look;m.view_settings.exposure=.82
 m['Study SHA256']=J.sha(E.src);m['Route SHA256']=src['track']
 for start,title in take.CHAPTERS:
  s.timeline_markers.new(title,frame=start).camera=s.camera
  m.timeline_markers.new(title,frame=start)
 seq=m.sequence_editor_create()
 strip=seq.strips.new_scene('Gower Street to Torrington Place',s,3,1)
 if hasattr(strip,'scene_input'):strip.scene_input='CAMERA'
 if hasattr(strip,'scene_camera'):strip.scene_camera=None
 for ch,(title,filename)in sounds.items():
  q=seq.strips.new_sound(title,str(take.T/filename),ch,1)
  q.show_waveform=True
  if q.frame_final_duration==N+1:q.frame_final_duration=N
  q.mute=ch==2
  m['Track %d SHA256'%ch]=J.sha(take.T/filename)
 bpy.ops.file.pack_all()
 for q in seq.strips:
  if q.type=='SOUND':
   assert q.sound.packed_file
   q.sound.filepath='//Flagstones - '+sounds[q.channel][1]
 for txt in list(d.texts):
  if 'Set camera'in txt.name or 'Cameras'in txt.name:d.texts.remove(txt)
 note=d.texts.new('00   /   One continuous camera');note.use_fake_user=True
 note.write("""FLAGSTONES     /     UNIVERSITY COLLEGE LONDON
226.16 metres   •   4,413 frames at 24 fps   •   3 min 03 s 21 fr

Scene 01 has one editable camera. Timeline markers are landmarks.
It starts at eye height on Gower Street. The oak doors open on hinges
as the camera enters. The other end of the route stays open.

Scene 00 contains the camera scene on channel 3 and two packed
24-bit stereo mixes. Mute strip 1 and unmute 2 to hear only the street.
Set both scenes from half resolution to 100% for 3840 × 2160.

The Cycles version contains the camera, light and animated doors.
The finished Metal movie adds people, traffic and a separate grade.
See 20_London/fronts/South.md for the other two edits and credits.
Map data © OpenStreetMap contributors    openstreetmap.org/copyright

"""+'\n'.join('%4d   %s'%(f,title) for f,title in take.CHAPTERS))
 bpy.context.window.scene=m;m.frame_set(1)
 bpy.context.window.scene=s;s.frame_set(1)
 for screen in d.screens:
  for area in screen.areas:
   if area.type=='TEXT_EDITOR':area.spaces.active.text=note
   if area.type=='VIEW_3D':
    a=area.spaces.active;a.use_local_camera=False;a.overlay.show_overlays=False
    a.region_3d.view_perspective='CAMERA';a.region_3d.view_camera_zoom=4.
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(temp),compress=True)
def verify(path,src,track):
 bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
 d=bpy.data;s=d.scenes[camera_scene];m=d.scenes[name]
 assert len(d.scenes)==2 and len(d.libraries)==0
 assert not [o.name for o in d.images if o.source=='FILE'and not o.packed_file]
 assert m['Study SHA256']==J.sha(E.src) and m['Route SHA256']==src['track']
 assert s['Source SHA256']==src['master'] and m.render.use_sequencer and not s.render.use_sequencer
 for scene in (s,m):
  assert (scene.frame_start,scene.frame_end,scene.render.fps)==(1,N,24)
  assert (scene.render.resolution_x,scene.render.resolution_y)==(3840,2160)
  assert sorted((t.frame,t.name) for t in scene.timeline_markers)==list(take.CHAPTERS)
 seq=m.sequence_editor.strips;assert len(seq)==3
 mixes={}
 for q in seq:
  assert (q.frame_final_start,q.frame_final_duration)==(1,N)
  if q.type=='SCENE':
   assert q.scene==s and not q.mute and q.channel==3
  else:
   ch=q.channel;label,f=sounds[ch]
   assert q.type=='SOUND'and q.sound.packed_file and (q.mute==(ch==2))
   digest=hashlib.sha256(q.sound.packed_file.data).hexdigest()
   assert digest==m['Track %d SHA256'%ch]==J.sha(take.T/f)
   mixes[str(ch)]=digest
 assert len(set(mixes.values()))==2
 cam,=[o for o in s.objects if o.type=='CAMERA']
 assert not cam.constraints and not cam.parent and cam['Camera SHA256']==src['track']
 q={(c.data_path,c.array_index):c for c in E.curves(cam)}
 assert len(q)==7 and all(len(c.keyframe_points)==N for c in q.values())
 err=motion.check(s,take.OAK);pos=[];axis=[];ev=[]
 for f,u in enumerate(track,1):
  p=matrix(u)
  loc=Vector([q['location',i].evaluate(f)for i in range(3)])
  rot=Quaternion([q['rotation_quaternion',i].evaluate(f)for i in range(4)])
  pos.append((loc-p.translation).length)
  for i in range(3):
   a=rot@Vector(tuple(float(i==j) for j in range(3)));b=p.col[i].xyz
   axis.append(math.degrees(math.atan2(a.cross(b).length,a.dot(b))))
  if f in (1,16,33,58,61,N)or f in dict(take.CHAPTERS):
   s.frame_set(f)
   assert s.camera==cam
   ev.append((cam.matrix_world.translation-p.translation).length)
   for sign,leaf in motion.leaves(s).items():
    assert abs(leaf.rotation_euler[2]-motion.angle(sign,motion.opening((f-1)/24.+take.OAK)))<1e-5
   for leaf in motion.iron(s).values():assert abs(leaf.rotation_euler[2]-leaf['Iron rest'])<1e-6
 lens=float(np.max(np.abs(cam.data.lens-18.*track[:,6])))
 assert max(pos+ev)<.00025 and max(axis)<.00025 and lens<.0001
 return dict(sha256=J.sha(path),source=J.sha(E.src),master=s['Source SHA256'],film_title='Flagstones',file=target.name,
      scenes=2,samples=N,cameras=1,cuts=0,markers=len(take.CHAPTERS),track=src['track'],fps=24,seconds=N/24,
      sound=mixes,packed=True,position_error_m=max(pos+ev),axis_error_deg=max(axis),lens_error_mm=lens,hinge_error_rad=err,evaluated=len(ev))
if __name__=='__main__':
 src=take.inputs()
 track=J.triad(np.fromfile(take.M/src['file'],'<f4').reshape(-1,36));assert len(track)==N
 check='--check'in sys.argv
 if not check:make(src,track)
 info=verify(target if check else temp,src,track)
 if not check:temp.replace(target);J.save(receipt,info)
 else:assert J.load(receipt)==info
 print(info,flush=True)
