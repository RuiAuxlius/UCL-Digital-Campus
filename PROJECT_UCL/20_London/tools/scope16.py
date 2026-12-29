"""Before the Curtain / a full 3D scope edit of the three-room study.
Original matrix files are read for every frame. The variable offsets on the
large sensor are real vertical lens shifts. All three scene strips, lights,
depth of field targets, full-cue keyframes and PCM tracks are editable.
No automount, import script or movie file is required to reopen the .blend.
"""
from pathlib import Path
import hashlib,math,json,sys,os,argparse
os.environ['UCL_HALLS16']='1'
from cuts14 import J,np,F,D,setting,install,matrix,Vector,bpy
from mathutils import Quaternion
import overtones16 as R, overture16 as O
from overtones16 import A,W,N,LOG
from credits15 import CREDITS
BASE=F/'Three Halls.blend';OUT=F/'Before the Curtain Edit.blend'
TEMP=OUT.with_name('.before_screening.blend')
INFO=LOG/'Blender16.json'
MASTER='00   /   Before the Curtain   •   48 s'
WIDTH=3840;HEIGHT=1608
def source(r):
 p=A.stage(1)/r['file']
 assert J.sha(p)==r['sha256']
 raw=np.fromfile(p,'<f4').reshape(-1,36)
 assert len(raw)==r['end']
 return raw,J.triad(raw)
def scene_index(shot):
 return 0 if shot<8017 else 1 if shot<8024 else 2
def tracks():
 log=J.load(LOG/'Stems16.json');assert log['mix']==J.load(LOG/'Mix16.json')['sha256']
 tracks=[(F/'Before the Curtain'/rec['file'],rec['sha256'])for rec in log['tracks']]
 tracks.append((W/'Overtones mix.wav',log['mix']))
 return tracks
def filmback(s,n,mix=False):
 setting(s)
 s.render.use_sequencer=mix;s.render.use_compositing=False
 s.render.engine='CYCLES'
 s.render.resolution_x=WIDTH;s.render.resolution_y=HEIGHT
 s.render.resolution_percentage=50
 s.render.use_motion_blur=not mix;s.render.motion_blur_shutter=.295
 s.render.filepath='//Renders/Before the Curtain/'+s.name[:2]+'_'
 s.frame_start=1;s.frame_end=n;s.frame_set(1)
def gate(r):
 return O.crop(r,r['section'])
def mount(scene,coll,r,j,first,duration):
 raw,points=source(r)
 key=install(scene,coll,r,j,points,r['label'],start_frame=first,duration=duration)
 ob=bpy.data.objects[key];lens=ob.data
 ob['Shot number']=r['shot'];ob['Full sensor top']=gate(r);ob['Source view']=r['rule'][0]
 lens.shift_y=(276-gate(r))/3840.
 if 'sharp'in r:
  target=bpy.data.objects.new('Subject %02d   /   '%(j+1)+r['label'],None)
  coll.objects.link(target);target.location=r['sharp'];target.empty_display_type='SPHERE';target.empty_display_size=.032
  lens.dof.focus_object=target;lens.dof.use_dof=True;lens.dof.aperture_fstop=r['stop']
  lens.dof.aperture_blades=9
 return key
def examine(scene,ob,r,first,peaks):
 raw,v=source(r)
 assert ob['File frame']==r['first'] and ob['Local in']==first and ob['Local out']==first+len(v)-1
 assert ob['Camera SHA256']==r['sha256'] and ob['Shot number']==r['shot'] and ob['Full sensor top']==gate(r)
 lens=ob.data;assert lens.sensor_fit=='HORIZONTAL' and abs(lens.shift_x)<1.e-9
 assert lens.dof.use_dof==('sharp'in r)
 if 'sharp'in r:
  assert abs(lens.dof.aperture_fstop-r['stop'])<1.e-5 and (Vector(r['sharp'])-lens.dof.focus_object.location).length<.0001
 assert abs(lens.shift_y-(276-gate(r))/3840.)<1.e-7
 # Sample the actual Blender frame. Invert the physical gate using rays
 # through four corners, four side-centres, and the optical plate centre.
 b=np.array(lens.view_frame(scene=scene),dtype='f8')
 b=b[:,:2]/(-b[:,2:])
 a0=b.min(0);a1=b.max(0)
 targets=np.array([[u,w]for u in [0.,.5,1.]for w in [0.,.5,1.]])
 rays=np.column_stack((a0[0]+targets[:,0]*(a1[0]-a0[0]),a1[1]-targets[:,1]*(a1[1]-a0[1]),-np.ones(9)))
 action=ob.animation_data.action;bag=action.layers[0].strips[0].channelbags[0]
 curves={(c.data_path,c.array_index):c for c in bag.fcurves}
 assert len(curves)==7 and all(len(c.keyframe_points)==len(v)for c in curves.values())
 for ix,vals in enumerate(v):
  t=first+ix
  loc=Vector([curves['location',k].evaluate(t)for k in range(3)])
  rot=Quaternion([curves['rotation_quaternion',k].evaluate(t)for k in range(4)])
  aim=matrix(vals);front=rot@Vector((0.,0.,-1.));expected=-aim.col[2].xyz
  err=(loc-aim.translation).length
  degrees=math.degrees(math.atan2(front.cross(expected).length,front.dot(expected)))
  camera=raw[ix,:16].astype('d').reshape(4,4).T
  field=rays@np.array(rot.to_matrix()).T@camera[[0,1,3],:3].T
  assert field[:,2].min()>.999
  xy=field[:,:2]/field[:,2:]
  pixels=np.column_stack((1920.*(1.+xy[:,0]),1080.*(1.-xy[:,1])-gate(r)))
  residual=float(np.max(np.linalg.norm(pixels-targets*[WIDTH,HEIGHT],axis=1)))
  values=[err,degrees,abs(vals[6]*18.-lens.lens),residual]
  assert residual<.035,(r['shot'],t,b,values,pixels.tolist())
  for i,e in enumerate(values):peaks[i]=max(peaks[i],float(e))
 return len(v)
def optical_test(edit):
 s=bpy.context.scene;s.timeline_markers.clear();filmback(s,N)
 peaks=[0.]*4;n=0
 for j,r in enumerate(edit['items']):
  name=mount(s,s.collection,r,j,r['first'],N)
  n+=examine(s,bpy.data.objects[name],r,r['first'],peaks)
 assert n==N;print('Checked',n,'poses,',n*9,'rays. Peaks',peaks,flush=True)
def sequence(edit,i):
 rows=[r for r in edit['items']if scene_index(r['shot'])==i];length=sum(r['end']for r in rows)
 return rows,rows[0]['first'],length
def create(edit):
 assert J.sha(BASE)==J.load(D/'logs/Inside16.json')['sha256']
 bpy.ops.wm.open_mainfile(filepath=str(BASE),load_ui=False,use_scripts=False)
 d=bpy.data;scenes=sorted(d.scenes,key=lambda s:s.name)
 assert len(scenes)==3 and not d.sounds
 m=d.scenes.new(MASTER);filmback(m,N,True)
 m.view_settings.view_transform=scenes[0].view_settings.view_transform;m.view_settings.look=scenes[0].view_settings.look
 m['Study SHA256']=J.sha(BASE);m['Camera SHA256']=J.sha(LOG/'Cameras.json')
 m['Assembly']='Editable 3D scenes / 3840 × 1608 / 24 fps'
 seq=m.sequence_editor_create()
 j=0
 for i,scene in enumerate(scenes):
  bpy.context.window.scene=scene
  rows,at,count=sequence(edit,i)
  filmback(scene,count);scene.timeline_markers.clear()
  scene['Starts in edit']=at;scene.view_settings.exposure=0.
  c=bpy.data.collections.new('00   /   Movements    '+scene.name[:2]);scene.collection.children.link(c)
  catalogue={ob.get('View number'):ob for ob in scene.objects if ob.type=='CAMERA'}
  for r in rows:
   start=1+r['first']-at
   title=mount(scene,c,r,j,start,count)
   m.timeline_markers.new(title,frame=r['first'])
   ev=float(catalogue[r['rule'][0]]['Print EV'])
   d.objects[title]['Cycles EV']=ev
   scene.cycles.film_exposure=2.**ev
   assert scene.cycles.keyframe_insert(data_path='film_exposure',frame=start,group='Exposure')
   j+=1
  for lay in scene.animation_data.action.layers:
   for strip in lay.strips:
    for bag in strip.channelbags:
     for curve in bag.fcurves:
      if curve.data_path=='cycles.film_exposure':
       for key in curve.keyframe_points:key.interpolation='CONSTANT'
  scene.frame_set(2);scene.frame_set(1)
  assert abs(scene.cycles.film_exposure-2.**scene.camera["Cycles EV"])<.0001
  strip=seq.strips.new_scene(scene.name,scene,1,at)
  if hasattr(strip,'scene_input'):strip.scene_input='CAMERA'
  if hasattr(strip,'scene_camera'):strip.scene_camera=None
  print('Cameras',scene.name,at,count,len(rows),flush=True)
 assert j==18
 for ch,(file,sig)in enumerate(tracks(),2):
  assert sig==J.sha(file)
  audio=seq.strips.new_sound(['Piano, strings and winds','Six reflected fields','The street and the house','Reference mix    /    muted'][ch-2],str(file),ch,1)
  audio.mute=ch==5;audio.show_waveform=True
  if audio.frame_final_duration==N+1:audio.frame_final_duration=N
 bpy.ops.file.pack_all()
 for audio in (s for s in seq.strips if s.type=='SOUND'):
  assert audio.sound.packed_file
  audio.sound.filepath='//Before the Curtain/'+Path(audio.sound.filepath).name
 text=d.texts.new('00   /   Before the Curtain');text.use_fake_user=True
 text.write("""BEFORE THE CURTAIN      /      开场前
48 seconds   •   24 fps   •   18 cameras   •   1,152 frames of camera motion

01  Student Centre              frames      1 – 378
02  Jeremy Bentham Room         frames    379 – 738
03  Bloomsbury Theatre          frames    739 – 1152

Open the scene beginning with 00 to edit the three scene strips, markers
and sound in the Video Sequencer. The active audio on channels 2, 3 and 4
sums to the PCM music mix. Channel 5 carries a muted safety copy. Solo
one bus to hear the score, room returns or foley in isolation.

Each room is an editable local model with its own camera timeline.
Camera data stores a vertical lens shift to preserve the 2.39 framing.
The default render size is half the print resolution. Set the output to
100 percent for 3840 × 1608. Use a room scene to adjust lights or geometry.
The completed film was photographed in the full 016 Metal campus with
moving pedestrians, the final grade and titles. The Cycles study uses
its own illumination, local set boundaries and a smaller cast.
No film frames or sound need to be fetched. No scripts run on open.

"""+CREDITS+'\n')
 bpy.context.window.scene=scenes[0];scenes[0].frame_set(1)
 for area in bpy.context.screen.areas:
  if area.type=='VIEW_3D':
   v=area.spaces.active;v.shading.type='SOLID';v.shading.color_type='MATERIAL'
   v.region_3d.view_perspective='CAMERA';v.overlay.show_overlays=False
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(TEMP),compress=True)
def inspect(file,edit):
 bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False,use_scripts=False)
 d=bpy.data;m=d.scenes[MASTER]
 assert len(d.scenes)==4 and not d.libraries
 assert m['Study SHA256']==J.sha(BASE) and m['Camera SHA256']==J.sha(LOG/'Cameras.json')
 assert m.render.use_sequencer and m.frame_end==N
 assert not[i.name for i in d.images if i.source=='FILE'and not i.packed_file]
 seq=sorted(m.sequence_editor.strips,key=lambda s:(s.channel,s.frame_final_start))
 assert len(seq)==7 and all(slot.type in ('SCENE','SOUND')for slot in seq)
 assert len(d.sounds)==4 and len(m.timeline_markers)==18
 pictures=seq[:3];sounds=seq[3:]
 markers=sorted(m.timeline_markers,key=lambda t:t.frame)
 for ch,(strip,(_,sig))in enumerate(zip(sounds,tracks(),strict=True),2):
  assert strip.type=='SOUND'and strip.channel==ch and strip.mute==(ch==5)
  assert strip.volume==1. and (strip.frame_final_start,strip.frame_final_duration)==(1,N)
  assert hashlib.sha256(strip.sound.packed_file.data).hexdigest()==sig
 for s in d.scenes:
  r=s.render
  assert (r.resolution_x,r.resolution_y,r.fps,r.resolution_percentage)==(WIDTH,HEIGHT,24,50)
  assert r.pixel_aspect_x==r.pixel_aspect_y==r.fps_base==1 and s.frame_start==1
 views=[];peaks=[0.]*4;focus=0;n=0
 for i,strip in enumerate(pictures):
  rows,start,frames=sequence(edit,i)
  assert strip.type=='SCENE' and strip.channel==1 and not strip.mute
  assert (strip.frame_final_start,strip.frame_final_duration)==(start,frames)
  if hasattr(strip,'scene_camera'):assert strip.scene_camera is None
  room=strip.scene;assert room.frame_end==frames and not room.render.use_sequencer
  # Inactive scenes can retain the last evaluated Cycles setting. Switch
  # the window dependency graph before checking the actual first frame.
  bpy.context.window.scene=room;room.frame_set(2)
  assert room.render.use_motion_blur and abs(room.render.motion_blur_shutter-.295)<.00001
  marks=sorted(room.timeline_markers,key=lambda t:t.frame)
  assert room.name.startswith('0'+str(i+1)) and room['Starts in edit']==start
  for mark,r in zip(marks,rows,strict=True):
   stamp=markers[len(views)];cam=mark.camera;local=r['first']-start+1
   assert stamp.frame==r['first'] and local==mark.frame and stamp.name==cam.name==mark.name
   count=examine(room,cam,r,local,peaks)
   # Independent scene evaluation on the first actual frame of every cut.
   room.frame_set(local)
   assert room.camera==cam,(room.name,local,room.camera.name,cam.name)
   assert abs(room.cycles.film_exposure-2.**cam['Cycles EV'])<.0001,(local,cam.name,room.cycles.film_exposure)
   aim=matrix(source(r)[1][0])
   assert np.max(abs(np.array(cam.matrix_world)-np.array(aim)))<.0001
   n+=count;focus+=int('sharp'in r)
   views.append(dict(shot=r['shot'],camera=cam.name,local=local,first=stamp.frame,frames=count,gate=gate(r),source=r['sha256']))
  room.frame_set(1)
 assert len(views)==18 and n==N and focus>=6
 assert max(peaks[:3])<.00025 and peaks[-1]<.035
 out=dict(study=J.sha(BASE),master=edit['sources']['West']['sha256'],edit=J.sha(LOG/'Cameras.json'),
      stems=J.sha(LOG/'Stems16.json'),file=OUT.name,sha256=J.sha(file),source=J.sha(Path(__file__)),scenes=4,
      cameras=views,frames=n,focus=focus,gates=9*n,metres=peaks[0],degrees=peaks[1],mm=peaks[2],pixels=peaks[3],
      pcm=[sig for _,sig in tracks()],audio=4,missing=0)
 return out
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--optics',action='store_true');p.add_argument('--check',action='store_true')
 options=p.parse_args()
 R.setup();edit=R.ready()
 if options.optics:optical_test(edit)
 else:
  if not options.check:create(edit)
  rec=inspect(OUT if options.check else TEMP,edit)
  if not options.check:TEMP.replace(OUT);J.save(INFO,rec)
  assert J.load(INFO)==rec
  print('Verified',rec['sha256'],rec['frames'],'keyframes',rec['gates'],'rays',rec['focus'],'focus targets',rec['pixels'],'px',flush=True)
