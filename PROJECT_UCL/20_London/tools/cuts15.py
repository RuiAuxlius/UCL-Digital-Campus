"""A true 3D camera edit of Between Two Gates with a separate packed mix.
Recreate with video/passage.py followed by this script. No playback handlers.
"""
from pathlib import Path
import bpy, sys, math, hashlib
from mathutils import Vector,Quaternion
import cuts14 as base, leaf_motion15
from cuts14 import D,J,np,matrix
portrait='--portrait'in sys.argv
if portrait:import refrain as A
else:import passage as A
W=base.F
name='Refrain' if portrait else 'Between Two Gates'
master='00   /   '+name+'   •   Edit'
src=W/'Between Two Gates.blend';out=W/(name+' Edit.blend')
tmp=W/('.refrain_cut.blend' if portrait else '.two_gates_cut.blend');report=D/'logs'/('RefrainEdit.json' if portrait else 'Edit15.json')
hinge_offset=1152 if portrait else 0
audio=A.W/'mix.wav'
length=A.LENGTH
titles=['Gower Street','1923','The oak leaves','To the yard','South Quad','Through the vault',
        'Petrie Museum','Foster Court','Darwin Walk','The canopy','Through reception','B40','On Gower Street',
        'Terracotta','The materials library','The oak cases','The phials','Down to the floor','The shop','The magnifier',
        'Under the balcony','The museum stair','Roberts','Bollards','Across Torrington','The lanterns']
# EV for the study uses an AgX exposure curve, independent of the live viewer.
ev=[.88,.80,.63,.76,.85,.91,.98,.89,.99,.72,.135,.09,.86,.72,.31,.19,.31,.12,.13,.15,.96,.91,.99,1.04,1.04,1.05]
if portrait:
 titles=['Main Quad','South Gate','Open','Under the arch','Darwin Walk','Reception','Turnstiles','Lower stair','B40',
         'Metal and terracotta','Cases','Gloves','Phials','Ten tonnes','Petrie','Malet Place','Glass and light','Close']
 ev=[.94,.76,.64,.92,.96,.76,.155,.16,.201,.75,.292,.167,.237,.144,.916,1.117,1.048,1.16]
def forecourt(scene):
 # Import the first scene from the same master as the street. These collections
 # are not needed in the smaller 16:9 study. Do not repeat the public realm.
 import inside14
 city=D.parent/'10_Master_Scenes/UCL_015.blend'
 if not city.exists():city=D/'tests/UCL_015.blend'
 assert J.sha(city)==scene['Source SHA256']
 top=inside14.group(scene.collection,'10   /   Main Quad')
 with bpy.data.libraries.load(str(city),link=False)as (available,pick):
  # Datum already belongs to the walk. Import just the pavement and the
  # channel drains from 01 Site. The two generic Entrance groups in the
  # master belong to the Student Centre, away from this view.
  want=['Reclaimed Yorkstone • staggered courses','Bronze datum and drainage',
        '02 Wilkins','03 Wilkins','04 Quadrangle','07 Gardens','08 Court','20 Wilkins']
  print('Main Quad layers',want,flush=True)
  assert not set(want)-set(available.collections)
  pick.collections=want
 for col in pick.collections:
  inside14.trim(col)
  top.children.link(col)
 scene['Quadrangle']=len(top.all_objects)
 assert len(top.all_objects)>115
def setting(scene,mix=False):
 base.setting(scene)
 if portrait:scene.render.resolution_x=2160;scene.render.resolution_y=3840
 scene.render.filepath='//Renders/'+name+'/'+('Edit' if mix else 'Dailies')+'_'
 scene.render.use_sequencer=mix
 scene.frame_end=length
 scene.render.use_motion_blur=not mix
 scene.render.motion_blur_shutter=.344
 scene.render.engine='CYCLES'
 scene.view_settings.exposure=0.
def path(row):
 file=A.STAGE/row['file']
 assert J.sha(file)==row['sha256']
 raw=np.fromfile(file,'<f4').reshape(-1,36)
 assert len(raw)==row['end']
 return J.triad(raw)
def keys(block,prop,at,val):
 setattr(block,prop,val)
 assert block.keyframe_insert(data_path=prop,frame=int(at),group='London light')
def curves(obj):
 ad=obj.animation_data
 for layer in ad.action.layers:
  for strip in layer.strips:
   for bag in strip.channelbags:
    if bag.slot_handle==ad.action_slot_handle:yield from bag.fcurves
def sky(s,rows):
 # The insert at the end of the street passes into blue hour. Animate both
 # irradiance and spectrum, keeping the workshop strips on their own circuit.
 tree=s.world.node_tree
 bg=tree.nodes.get('Background')
 tone=tree.nodes.new('ShaderNodeMixRGB');tone.name='Blue hour'
 tone.blend_type='MULTIPLY';tone.inputs[0].default_value=1.
 tone.location=bg.location-Vector((257.,0.))
 src=bg.inputs[0].links[0].from_socket
 for n in tree.nodes:
  if n!=tone and n.location.x<bg.location.x:n.location.x-=277.
 tree.links.new(src,tone.inputs[1]);tree.links.new(tone.outputs[0],bg.inputs[0])
 sun=next(o.data for o in s.objects if o.type=='LIGHT'and o.data.type=='SUN'and o.name.startswith('Sunbreak'))
 for i,r in enumerate(rows):
  energy,colour,intensity,solar,skylight={
    0:(1.528,(1.,.838,.668),.637,1.,(1.,1.,1.,1.)),
    2:(1.047,(1.,.692,.457),.482,.96,(.949,.933,1.,1.)),
    3:(.064,(.815,.797,1.),.253,.942,(.638,.787,1.,1.))}[r['weather']]
  t=r['first']
  keys(bg.inputs['Strength'],'default_value',t,intensity)
  keys(tone.inputs[2],'default_value',t,skylight)
  keys(sun,'color',t,colour);keys(sun,'energy',t,energy*solar)
  keys(s.cycles,'film_exposure',t,2.**ev[i])
 for obj in [tree,sun,s]:
  for curve in curves(obj):
   for k in curve.keyframe_points:k.interpolation='CONSTANT'
 s.frame_set(1)
def edit(rows):
 assert J.sha(src)==J.load(D/'logs/Inside15.json')['sha256']
 bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
 d=bpy.data;s,=list(d.scenes)
 setting(s);s.timeline_markers.clear()
 if portrait:forecourt(s)
 s.name='01   /   '+name+'   •   Camera'
 s['Guide']='20_London/fronts/South.md'
 main=d.scenes.new(master);setting(main,True)
 main.view_settings.view_transform=s.view_settings.view_transform
 main.view_settings.look=s.view_settings.look
 main.render.use_compositing=False
 main['Camera matrix source']=str(len(rows))+' moving stations in London 015'
 main['Edit SHA256']=J.sha(A.STAGE/'edit.json')
 main['Study SHA256']=J.sha(src)
 for j,(row,title) in enumerate(zip(rows,titles,strict=True)):
  if j==0 or row['first']%A.PART==1:
   idx=(row['first']-1)//A.PART
   c=d.collections.new('09.%02d   /   %s'%(idx+1,A.CREDITS[idx][0]));s.collection.children.link(c)
  k=base.install(s,c,row,j,take=path(row),title=title,start_frame=row['first'],duration=length)
  if portrait:
   lens=bpy.data.objects[k].data;lens.sensor_fit='VERTICAL';lens.sensor_height=36.
   lens.lens=18.*float(np.median(path(row)[:,7]))
  if 'sharp'in row:
   optic=bpy.data.objects[k].data.dof
   ob=d.objects.new('Focus   /   '+title,None);c.objects.link(ob)
   ob.empty_display_type='PLAIN_AXES';ob.empty_display_size=.045;ob.location=row['sharp']
   optic.focus_object=ob;optic.use_dof=True;optic.aperture_fstop=row['stop']
  main.timeline_markers.new(k,frame=row['first'])
 s.frame_set(1);leaf_motion15.keyframes(s);leaf_motion15.iron_keys(s,hinge_offset);sky(s,rows)
 seq=main.sequence_editor_create()
 strip=seq.strips.new_scene('Bloomsbury   /   Camera original',s,2,1)
 if hasattr(strip,'scene_input'):strip.scene_input='CAMERA'
 if hasattr(strip,'scene_camera'):strip.scene_camera=None
 if '--remix'in sys.argv or not audio.is_file():A.mix(rows)
 snd=seq.strips.new_sound(('Refrain'if portrait else 'Lanterns')+'   /   score and street',str(audio),1,1)
 snd.show_waveform=True
 if snd.frame_final_duration==length+1:snd.frame_final_duration=length
 main['Audio SHA256']=J.sha(audio)
 bpy.ops.file.pack_all();assert snd.sound.packed_file
 snd.sound.filepath='//'+name+' - mix.wav'
 bpy.context.window.scene=main;main.frame_set(1)
 for txt in list(d.texts):
  if 'Set camera' in txt.name or 'Cameras' in txt.name:d.texts.remove(txt)
 t=d.texts.new('00   /   The camera edit');t.use_fake_user=True
 w,h=s.render.resolution_x,s.render.resolution_y
 t.write(f"""{name.upper()}    /    {length//24} seconds   •   24 fps   •   {length} frames

01 opens on the cameras. Scrub the markers to move along the street.
The paired doors swing out of view at frame 146. Their pivots are
SG15 North hinge and SG15 South hinge. Over the final bars, the iron\ngates swing closed at Torrington Place. Nothing runs automatically.
00 contains a scene strip and the packed 48 kHz stereo mix. Use the
Video Editing workspace in that scene to hear it, or mute channel 1
to export clean plates. No external movie or textures are required.
The two scenes start at 50% of {w} x {h}. Change both for full 4K.

The cut shares the exact camera poses with the Metal short. This
editable Cycles version uses its own sky and print exposures and has
no live people, traffic, rain, captions or final grade. The street
model in Between Two Gates.blend includes the original walking routes.
See 20_London/fronts/South.md for the complete master and credits.
Map data © OpenStreetMap contributors   /   openstreetmap.org/copyright

"""+'\n'.join('%4d   %s'%(r['first'],a) for r,a in zip(rows,titles)))
 bpy.context.window.scene=s;s.frame_set(1)
 for screen in d.screens:
  for area in screen.areas:
   if area.type=='TEXT_EDITOR':area.spaces.active.text=t
   if area.type=='VIEW_3D':
    area.spaces.active.use_local_camera=False
    area.spaces.active.overlay.show_overlays=False
    region=area.spaces.active.region_3d
    region.view_perspective='CAMERA';region.view_camera_zoom=5.
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(tmp),compress=True)
def verify(file,rows):
 bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False,use_scripts=False)
 d=bpy.data
 assert len(d.scenes)==2 and not d.libraries
 assert not [i.name for i in d.images if i.source=='FILE'and not i.packed_file]
 m=d.scenes[master];ed=m.sequence_editor.strips
 assert len(ed)==2 and m['Study SHA256']==J.sha(src)
 assert m['Edit SHA256']==J.sha(A.STAGE/'edit.json')
 assert m.render.use_sequencer
 for st in ed:
  assert (st.frame_final_start,st.frame_final_duration)==(1,length)
  if st.type=='SOUND':
   assert st.sound.packed_file and hashlib.sha256(st.sound.packed_file.data).hexdigest()==m['Audio SHA256']==J.sha(audio)
  elif st.type=='SCENE':
   s=st.scene;assert not s.render.use_sequencer
   if hasattr(st,'scene_camera'):assert st.scene_camera is None
   if hasattr(st,'scene_input'):assert st.scene_input=='CAMERA'
  else:raise ValueError(st.type)
 for scene in (s,m):
  assert (scene.render.resolution_x,scene.render.resolution_y)==((2160,3840)if portrait else (3840,2160))
 if portrait:
  top=d.collections['10   /   Main Quad']
  assert s['Quadrangle']==len(top.all_objects)>115
  assert len(top.children)==8 and not any(c.hide_render for c in top.children)
  for label in ('Reclaimed Yorkstone','02 Wilkins','04 Quadrangle'):
   assert any(c.name.startswith(label) and len(c.all_objects)>0 for c in top.children),label
 assert (s.frame_start,s.frame_end,s.render.fps)==(1,length,24)
 assert (m.frame_start,m.frame_end,m.render.fps)==(1,length,24)
 marks=sorted(s.timeline_markers,key=lambda x:x.frame)
 assert len(marks)==len(rows)==len(m.timeline_markers)==A.COUNT
 err=max(leaf_motion15.check(s),leaf_motion15.iron_check(s,hinge_offset))
 pos=[];direction=[];lens=[];cuts=[];t=1;exp=[];errors=[]
 for j,(mark,row)in enumerate(zip(marks,rows)):
  cam=mark.camera;v=path(row)
  assert t==mark.frame==row['first'] and cam['Camera SHA256']==row['sha256']
  cuts.append(cam.name)
  q={(c.data_path,c.array_index):c for c in curves(cam)}
  assert len(q)==7 and not cam.parent and not cam.constraints
  for f,u in enumerate(v,t):
   if 'sharp'in row:
    a=cam.data.dof
    assert a.use_dof and abs(a.aperture_fstop-row['stop'])<1e-5
    assert (a.focus_object.matrix_world.translation-Vector(row['sharp'])).length<1e-4
   target=matrix(u)
   loc=Vector([q['location',i].evaluate(f)for i in range(3)])
   rot=Quaternion([q['rotation_quaternion',i].evaluate(f)for i in range(4)])
   for axis in range(3):
    a=rot@Vector([(1. if n==axis else 0.) for n in range(3)]);b=target.col[axis].xyz
    direction.append(math.degrees(math.atan2(a.cross(b).length,a.dot(b))))
   pos.append((loc-target.translation).length)
   assert cam.data.sensor_fit==('VERTICAL'if portrait else 'HORIZONTAL')
   lens.append(float(abs(cam.data.lens-18.*u[7 if portrait else 6])))
  for at in (t,t+len(v)//2,t+len(v)-1):
   s.frame_set(at)
   assert s.camera==cam,(at,cam.name,s.camera.name)
   exp.append(abs(math.log2(s.cycles.film_exposure)-ev[j]))
   errors.append((cam.matrix_world.translation-matrix(v[at-t]).translation).length)
  t+=len(v)
 assert t==length+1 and max(pos+errors)<.00025 and max(direction)<.00025 and max(lens)<.0001
 assert max(exp)<.0001
 return dict(sha256=J.sha(file),source=J.sha(src),film_title=name,file=out.name,scenes=2,
     samples=len(pos),cuts=cuts,seconds=length//24,fps=24,sound=m['Audio SHA256'],packed=True,
     position_error_m=max(pos+errors),axis_error_deg=max(direction),lens_error_mm=max(lens),
     hinge_error_rad=err,ev_error=max(exp),edit=J.sha(A.STAGE/'edit.json'),evaluated=len(errors))
if __name__=='__main__':
 rows,_=A.sources();check='--check'in sys.argv
 if not check:edit(rows)
 info=verify(out if check else tmp,rows)
 if not check:tmp.replace(out);A.store(report,info)
 else:assert J.load(report)['sha256']==info['sha256']
 print('EDIT',info['samples'],'frames',len(info['cuts']),'cuts',info['sha256'],flush=True)
