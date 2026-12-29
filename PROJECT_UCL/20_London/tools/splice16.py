"""An editable, packed Cycles cut. Scene strips only, no flattened pictures."""
from seats16 import *
from pressure import snapshot,wait_for_view
import argparse
sys.path.insert(0,str(D/'video'))
from credits15 import CREDITS
MASTER='00   /   A Seat in Bloomsbury    •    24 s'
OUT=WS/'C8 Edit.blend'
TEMP=OUT.with_name('.C8-pending.blend')
NOTES='00   /   A seat in Bloomsbury     •     一张票'
LOG=L/'Edit.json'
TRACK=D/'score/Counterfoil.wav'
def source():
 waves=read(L/'Music.json')
 assert sha(TRACK)==waves['sha256'] and waves['frames']==N and waves['samples']==48000*24
 assert waves['cues']==[[1+(j-1)*PART,SET[j]]for j in sorted(SET)]
 files=[]
 for k in PLATES:
  rec,file=entry(k)
  rec=read(rec)
  assert sha(file)==rec['sha256'] and rec['study']==sha(H/'Finder16.json')
  files.append(rec['sha256'])
 return files,waves['sha256']
def blend():
 import bpy
 files,wav=source()
 from finder16 import open_scene
 open_scene(entry(1)[1])
 data=bpy.data
 for k in (2,3):
  wait_for_view()
  with data.libraries.load(str(entry(k)[1]),link=False)as(a,b):
   b.scenes=[name(j)for j in PLATES[k]]
  assert all(b.scenes)
  print('Append',NAMES[k],len(data.scenes),snapshot(),flush=True)
 assert len(data.scenes)==len(SET)
 lead=data.scenes[name(1)]
 m=data.scenes.new(MASTER)
 m.use_fake_user=True
 m['Timeline']='Eight scene strips at 24 fps. Select any numbered scene to edit its camera.'
 m['Card']='Fictional concert prop. The ticket is a model, including its perforations.'
 m['Sources']=json.dumps(files)
 m['PCM']=wav
 m.frame_start=1;m.frame_end=N
 r=m.render
 r.engine='CYCLES';r.use_sequencer=True;r.use_compositing=False
 r.resolution_x,r.resolution_y=PLATE;r.resolution_percentage=100
 r.fps=FPS;r.fps_base=1.
 r.filepath='//Frames/C8/Print-'
 r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.color_depth='16'
 m.view_settings.view_transform=lead.view_settings.view_transform
 m.view_settings.look=lead.view_settings.look
 if hasattr(m,'sequencer_colorspace_settings'):
  try:m.sequencer_colorspace_settings.name='Linear Rec.709'
  except TypeError:pass
 seq=m.sequence_editor_create()
 for j in sorted(SET):
  s=data.scenes[name(j)];at=1+(j-1)*PART
  assert s['First in edit']==at
  assert s.view_settings.look==m.view_settings.look and s.view_settings.view_transform==m.view_settings.view_transform
  ev=s.view_settings.exposure
  s['Print EV']=ev
  s.cycles.film_exposure*=2**ev
  s.view_settings.exposure=0.
  s.frame_set(1)
  cut=seq.strips.new_scene(name(j),s,1,at)
  if hasattr(cut,'scene_input'):cut.scene_input='CAMERA'
  if hasattr(cut,'scene_camera'):cut.scene_camera=None
  m.timeline_markers.new(name(j),frame=at)
 audio=seq.strips.new_sound('Counterfoil    /    80 BPM',str(TRACK),2,1)
 audio.show_waveform=True
 if audio.frame_final_duration==N+1:audio.frame_final_duration=N
 assert audio.frame_final_duration==N
 bpy.ops.file.pack_all()
 audio.sound.filepath='//C8/Counterfoil.wav'
 assert audio.sound.packed_file
 for t in list(data.texts):data.texts.remove(t)
 t=data.texts.new(NOTES);t.use_fake_user=True
 t.write("""C8     /     A SEAT IN BLOOMSBURY     /     一张票

00     Video Sequencer     24 seconds     2048 × 858     24 fps
01 – 03     Gordon Street and the Student Centre
04 – 05     Jeremy Bentham Room
06 – 08     Bloomsbury Theatre

Use the scene selector to open an individual shot. Enter camera view
and scrub frames 1 through 72. The lenses and focus are animated.
Scenes at one location share their geometry. The same fictional
paper prop sits on an oak step, a window desk and a velvet seat.
Change exposures using Cycles Film Exposure on each scene.

In scene 00, use the Video Sequencer for the eight camera strips
and the packed PCM mix of Counterfoil. The download includes the
graded film. End titles and colour finishing are applied in post.

00 是剪辑时间线，包含八个场景和一条原声。01 到 08 是独立机位。
同一处的镜头共用建筑和纸票。调整灯光、相机和焦点后可以逐帧重渲。
地点根据公开照片建模，室内陈设和部分尺寸为推断。纸票是虚构道具。

DM Sans © The DM Sans project authors. SIL OFL 1.1.
"""+CREDITS+'\n')
 bpy.context.window.scene=lead
 for sc in bpy.data.screens:
  for z in sc.areas:
   a=z.spaces.active
   if z.type=='VIEW_3D':
    a.use_local_camera=False;a.camera=lead.camera
    a.region_3d.view_perspective='CAMERA';a.region_3d.view_camera_zoom=1.6
    a.shading.type='SOLID';a.shading.color_type='MATERIAL';a.overlay.show_overlays=False
   if z.type=='TEXT_EDITOR':a.text=t
 wait_for_view()
 bpy.context.preferences.filepaths.save_version=0
 assert 'FINISHED'in bpy.ops.wm.save_as_mainfile(filepath=str(TEMP),compress=True,relative_remap=True)
 print('Wrote',TEMP.name,snapshot(),flush=True)
def verify(file):
 import bpy
 from finder16 import open_scene
 files,wav=source()
 open_scene(file)
 d=bpy.data
 assert not d.libraries and not[i for i in d.images if i.source=='FILE'and not i.packed_file]
 assert len(d.scenes)==9 and len(d.sounds)==1
 m=d.scenes[MASTER];r=m.render
 assert m.render.use_sequencer and m.frame_start==1 and m.frame_end==N
 assert json.loads(m['Sources'])==files and m['PCM']==wav
 assert (r.resolution_x,r.resolution_y,r.resolution_percentage,r.fps,r.fps_base)==(*PLATE,100,FPS,1)
 assert [(t.frame,t.name)for t in sorted(m.timeline_markers,key=lambda t:t.frame)]==[(1+PART*(i-1),name(i))for i in sorted(SET)]
 seq=sorted(m.sequence_editor.strips,key=lambda s:(s.channel,s.frame_final_start))
 assert len(seq)==9
 audio=seq[-1]
 assert audio.type=='SOUND' and not audio.mute and audio.channel==2
 assert audio.volume==1. and audio.frame_final_duration==N and audio.frame_final_start==1
 assert hashlib.sha256(audio.sound.packed_file.data).hexdigest()==wav
 idx=drawings();report={};peak=0.;rays=0
 for j,strip in enumerate(seq[:-1],1):
  assert strip.type=='SCENE'and strip.channel==1 and not strip.mute
  assert strip.frame_final_start==1+(j-1)*PART and strip.frame_final_duration==PART
  s=strip.scene
  assert s.name==name(j) and s.render.engine=='CYCLES' and not s.render.use_sequencer
  assert s.camera['C8']==j and s.frame_start==1 and s.frame_end==PART
  assert s.render.use_motion_blur and abs(s.render.motion_blur_shutter-.422)<.00001
  assert (s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage,s.render.fps)==(*PLATE,100,FPS)
  assert abs(s.view_settings.exposure)<1e-6
  prop,=[v for v in s.objects if v.name.startswith('C8  /  Stalls')]
  assert len(prop.data.polygons)==3448
  record=read(entry(group(j))[0])
  assert np.linalg.norm(np.array(prop.location)-record['prop']['centre'])<1.e-5
  bpy.context.window.scene=s;s.frame_set(1)
  o=s.camera;c=o.data;path=[];foc=[];worst=0.
  for f in range(1,PART+1):
   s.frame_set(f)
   p=pose(idx,j,f,record['prop']['centre'])
   matrix=np.asarray(o.matrix_world)
   path.append(matrix[:3,3].tolist())
   assert np.linalg.norm(matrix[:3,3]-p['eye'])<.000018 and np.linalg.norm(matrix[:3,:3]-p['basis'])<.000009
   assert abs(c.lens-p['lens'])<.000004
   if p['focus']:
    assert c.dof.use_dof and abs(c.dof.focus_distance-p['focus'])<.000006
    foc.append(float(c.dof.focus_distance))
   else:assert not c.dof.use_dof
   # Compare all nine rays in screen pixels at the centre of the shutter.
   for u in (-.5,0.,.5):
    for v in (-.209,0.,.209):
     local=np.array([u+p['shift'][0],v+p['shift'][1],-p['lens']/36])
     ray=matrix[:3,:3].T@(p['basis']@local)
     miss=ray[:2]/(-ray[2])*c.lens/36-[u+c.shift_x,v+c.shift_y]
     worst=max(worst,float(np.linalg.norm(miss))*PLATE[0]);rays+=1
  peak=max(peak,worst)
  length=float(np.linalg.norm(np.diff(path,axis=0),axis=1).sum())
  assert .04<length<3. and worst<.01
  report[str(j)]=dict(shot=name(j),frames=PART,metres=round(length,6),gate=round(worst,7),
    focus=[round(min(foc),6),round(max(foc),6)]if foc else None,ev=round(s['Print EV'],6))
  print('Take',j,'m',round(length,4),'px',round(worst,6),snapshot(),flush=True)
 assert rays==N*9
 return dict(frames=N,pixels=PLATE,fps=FPS,sources=files,wav=wav,sha256=sha(file),bytes=file.stat().st_size,
  packed=sum(bool(i.packed_file)for i in d.images),objects=len(d.objects),peak=round(peak,7),rays=rays,shots=report)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');p.add_argument('--retry',action='store_true');o=p.parse_args()
 if not (o.check or o.retry):blend()
 rec=verify(OUT if o.check else TEMP)
 if not o.check:TEMP.replace(OUT)
 save(LOG,rec,o.check)
 print('Verified',OUT.name,rec['frames'],'frames',rec['rays'],'rays,',rec['peak'],'px',flush=True)
