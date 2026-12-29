"""BEFORE THE CALL | A 42-second, editable 24 fps study of the Bloomsbury Theatre.
Use the delivered Orchestra study. The source is hash checked and never saved.
Re-score the grand and put a single travelling curved platform, the orchestra
load-in and 13 real camera moves on one continuous Blender timeline.
"""
from pathlib import Path
import sys,os,time,argparse,hashlib,math,json
import numpy as np
D=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(D),str(D/'score'),str(D/'tools')]
import bpy,fastcurves,pianola
from mathutils import Vector,Euler
from pit_studio import pit,stamp
from pit_release import lift_height
TITLE='Before the Call'
WORK=D.parent/'17_Exports/London/Workshop'
SOURCE=WORK/'Orchestra.blend'
DEST=WORK/(TITLE+'.blend')
MUSIC=D/'score'/(TITLE+'.wav')
REPORT=D/'logs'/'Before_the_Call.json'
V=Vector
def hashfile(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def keys():
 # Attack in the sample table is an integer at 48 kHz. The actions centre
 # on the instant of contact after the tiny pre-roll on the hammer.
 raw=json.loads((D/'score'/(TITLE+'.performance.json')).read_text())
 part=[]
 for r in raw:
  if r['unit']!='piano':continue
  lead=.0074 if r['n']>63 else .012
  exact=r['beat']*pianola.Q+r['delay']-lead
  assert round(exact*48000)==r['start_sample']
  part.append(dict(r,start=exact))
 return list(pianola.tracks(part))
def linkkeys(s):
 keyboard={int(o['MIDI']):o for o in s.objects if 'MIDI'in o}
 assert len(keyboard)==88
 total=0
 for i,notes,q in keys():
  k=keyboard[i]
  k.animation_data_clear();k.rotation_euler.x=0.
  k['Attacks']=len(notes)
  if len(notes):
   fastcurves.curves(k,q[:,0],{('rotation_euler',0):q[:,1]},TITLE+' / '+k.name)
   total+=len(notes)
 return total,keyboard

def vis(ob,a,b,value):
 # One stepped transition, with the same behaviour in solid view and Cycles.
 ob['Changeover']=b
 state=np.array([int(not value),int(value)],'f')
 for f in fastcurves.curves(ob,[a,b],dict(hide_render=state,hide_viewport=state),ob.name+'   /   change'):
  for key in f.keyframe_points:key.interpolation='CONSTANT'
def dress(s,front):
 pitcol=next(c for c in bpy.data.collections if c.name.startswith('31 Orchestra pit'))
 seats=next(c for c in bpy.data.collections if c.name.startswith('06 Front two rows'))
 practical=next(c for c in s.collection.children if c.name.startswith('41 Orchestra'))
 pitcol.children.link(seats)
 change=[]
 for c in pitcol.children:
  j=int(c.name[:2])
  if j==5:floor=c
  if j in (2,6,7)or j>=10:
   for ob in c.all_objects:change.append((j,ob))
 change+=[(14,ob)for ob in practical.all_objects]
 assert len(change)==len({o.as_pointer()for _,o in change})
 for j,o in change:
  if j==6:vis(o,72,73,True)
  elif j==2:vis(o,72,73,False)
  else:vis(o,360,361,False)
 control=bpy.data.objects.new('Lift 2    /    audience to orchestra',None)
 control.empty_display_type='PLAIN_AXES';control.empty_display_size=.218
 floor.objects.link(control);control['Travel • model metres']=pit.A-pit.LOW
 parts=0
 for o in list(floor.objects):
  if o==control:continue
  assert o.parent is None
  o.parent=control;o['Platform 2']=True;parts+=1
 f=np.arange(73,361)
 z=np.array([lift_height(k-72)for k in f])
 fastcurves.curves(control,f,{('location',2):z})
 return dict(band_and_rows=len(change),deck_parts=parts,from_frame=121,to_frame=312,travel_m=float(z.max()))

# bar, name, reference view, relative focal length, width of lateral move,
# normalised push, target shift along the horizontal film plane, aperture.
plan=[
 (1,'The stalls',2088,.968,.91,.084,0.,6.72),
 (2,'Changeover',2094,1.,0.,0.,0.,8.7),
 (3,'As the deck descends',2083,1.,0.,0.,0.,6.4),
 (5,'The well',2094,1.,0.,0.,0.,8.7),
 (6,'An orchestra',2094,1.,0.,0.,0.,8.7),
 (7,'Rosin',2090,.916,.275,.048,.080,3.86),
 (8,'A breath',2086,1.24,.226,.055,-.166,3.67),
 (9,'The standby',2093,.902,.106,.053,0.,3.76),
 (10,'Crescent',2095,1.019,-.154,.049,-.034,3.46),
 (11,'A red edge',2084,.963,-.249,.047,-.039,3.52),
 (12,'Two pages',2089,.885,-.057,.036,0.,4.11),
 (13,'Balance rail',2055,.873,0.,0.,0.,6.64),
 (14,'Half light',2080,1.,-.96,-.069,0.,8.42)]
def span(j):
 return (plan[j][0]-1)*72+1,(plan[j+1][0]-1)*72 if j+1<len(plan)else 1008
def move(j,view,u,board):
 bar,title,n,focal,width,push,offset,stop=plan[j]
 rot=view.rotation_euler.to_quaternion()
 centre=view.location.copy()
 R=rot@V((1,0,0));fw=rot@V((0,0,-1));up=rot@V((0,1,0))
 lens=view.data.lens*focal
 q=u-.5
 focus=view.data.dof.focus_distance
 if n==2094:
  # Continue the jib in space exactly at the splice. The room changes on
  # the downbeat while the optical axis remains on the same trajectory.
  t=(bar-2+u)/4 if bar<6 else 1.+(1.-math.exp(-u*1.14))*.221
  eye=V((pit.X+4.12-6.391*t,66.136+.578*t,9.714-.859*t+.23*math.sin(math.pi*t)))
  mark=V((pit.X+.119,72.697,2.783-1.038*t))
  lens=20.415
 elif n==2083:
  # Oblique sightline along the long arc with the fixed retaining wall
  # and the bottom steps in the same picture throughout the changeover.
  eye=V((pit.X-4.623+.915*u,73.154-.322*u,4.659-.341*u))
  mark=V((pit.X+.517+.627*u,70.921+.05*u,2.311-.451*u))
  lens=26.844
 elif n==2055:
  # Keep the D5 attack near the optical axis towards the end of this insert.
  right=(board[86].location-board[50].location).normalized()
  z=V((0,0,1));back=right.cross(z)
  mark=board[74].location+back*.229+z*.025+right*(-.111+.12*u)
  eye=mark+right*(.312-.052*u)+back*(.434-.04*u)+z*(.134+.027*u)
  lens=45.87
 else:
  eye=centre+R*(width*q)+fw*(focus*push*q)
  mark=centre+fw*focus+R*(offset*focus+.103*width*q)
  if n==2090:mark+=up*(-.009*focus)
  if n==2086:mark+=up*(-.034*focus)
  if n==2089:mark+=up*(-.018*focus)
  if n==2080:
   eye+=up*(.355*q)
   mark+=up*.099
  if n==2088:mark+=up*.328
  eye+=up*(.021*focus*(.25-q*q))
 delta=mark-eye
 dist=delta.length
 if n==2086:dist*=.947
 if n==2093:dist*=.964
 if n==2089:dist*=.957+.078*u
 return eye,delta.to_track_quat('-Z','Y'),lens,dist,stop
def take(s,j,view,board,rack):
 a,b=span(j);f=np.arange(a,b+1)
 title=plan[j][1];name='Take %02d    /    %s'%(j+1,title)
 cam=bpy.data.cameras.new(name);cam.clip_start=.009;cam.clip_end=190.
 cam.sensor_width=36.;cam.display_size=.082;cam.dof.use_dof=True;cam.dof.aperture_blades=9
 obj=bpy.data.objects.new(name,cam);obj['Shot']=j+1;rack.objects.link(obj)
 loc=[];rot=[];opt=[];prev=None
 for k in f:
  e,ori,*params=move(j,view,float(k-a)/(b-a),board)
  angle=ori.to_euler('XYZ',prev)if prev else ori.to_euler()
  prev=angle;loc.append(tuple(e));rot.append(tuple(angle));opt.append(params)
 l,d,stop=np.array(opt).T
 fastcurves.curves(obj,f,dict(location=np.array(loc),rotation_euler=np.array(rot)))
 fastcurves.curves(cam,f,{'lens':l,'dof.focus_distance':d,'dof.aperture_fstop':stop})
 m=s.timeline_markers.new(name,frame=int(a));m.camera=obj
 if j==0:s.camera=obj
 speed=np.linalg.norm(np.diff(loc,axis=0),axis=1)*24.
 return dict(shot=j+1,name=title,reference=plan[j][2],frames=[a,b],lens_mm=round(l[0],4),
      speed_max_m_s=round(float(max(speed)),6),focus_m=[round(float(v),5)for v in (min(d),max(d))])

def pools(s):
 # Small stage specials. Broad warm sides bring out the grain while a
 # cooler cross-light catches moving metal and the outer edge of the lift.
 lx=bpy.data.collections.new('01    /    Before the Call   •   specials')
 s.collection.children.link(lx)
 curve=[1,72,93,168,312,360,361,398,451,672,815,909,944,985,1008]
 cues={
  'audience':[.971,.832,.796,.743,.648,.539,.437,.363,.241,.229,.221,.171,.177,.092,.044],
  'wash':[.93,.94,.842,.733,.652,.554,.71,.666,.486,.482,.474,.49,.565,.282,.162],
  'empty':[0.,.016,.79,.974,.85,.64,.38,.171,0.,0.,0.,0.,0.,0.,0.],
  'pulse':[.0,.0,.0,.0,.0,.0,.563,.762,.863,.935,.88,.837,.885,.44,.035],
  'edge':[.0,.0,.0,.0,.0,.0,.6,.9,.761,.954,.878,.741,.835,.68,.17]}
 levels={}
 def vary(l,k,watts):
  l.animation_data_clear()
  fastcurves.curves(l,curve,dict(energy=np.array(cues[k])*watts),'LX    /    '+l.name)
  levels[l.name]=[k,round(watts,3)]
 for o in list(s.objects):
  if o.type!='LIGHT':continue
  l=o.data
  if l.name.startswith(('House lights','Balcony trim','Uplight to cloud')):vary(l,'audience',l.energy)
  if l.name.startswith(('Orchestra','Under apron')):vary(l,'wash',l.energy)
 def spot(n,key,xyz,target,deg,watts,hue,size):
  l=bpy.data.lights.new('Call | '+n,'SPOT')
  l.shadow_soft_size=size;l.color=hue
  l.spot_size=math.radians(deg);l.spot_blend=.789
  o=bpy.data.objects.new(n,l);lx.objects.link(o)
  o.location=V(xyz)+V((pit.X,0.,0.))
  axis=V(target)-V(xyz)
  o.rotation_euler=axis.to_track_quat('-Z','Y').to_euler()
  vary(l,key,watts*dict(empty=1.746,pulse=3.151,edge=3.993)[key])
 warm=(1.,.688,.386);cool=(.447,.613,1.);pearl=(1.,.873,.633)
 spot('Work light','empty',(-3.32,70.11,6.15),(-1.146,71.327,1.611),52.,237.,pearl,.285)
 spot('Working edge','empty',(4.472,73.04,5.63),(3.98,71.433,1.35),49.,198.,cool,.317)
 spot('Varnish','pulse',(-1.154,72.386,4.194),(-3.287,71.163,1.923),36.,98.,warm,.146)
 spot('Bow','edge',(-5.192,70.88,4.81),(-2.743,71.521,1.42),37.,103.,cool,.181)
 spot('Horn','pulse',(2.261,72.547,4.342),(3.873,71.467,1.575),37.,92.,pearl,.164)
 spot('Bell','edge',(5.624,70.99,4.742),(3.336,71.316,1.671),29.,69.,cool,.132)
 spot('Top','pulse',(3.687,73.733,2.962),(5.136,73.881,1.544),46.,33.,warm,.089)
 spot('Dust','edge',(5.619,72.44,2.936),(5.019,73.845,1.711),38.,22.,cool,.108)
 spot('Head','pulse',(-3.810,74.77,2.922),(-4.412,73.787,1.711),43.,18.,warm,.115)
 spot('Ride','edge',(-5.65,74.608,2.879),(-4.447,73.769,2.032),43.,20.,cool,.091)
 spot('Key','edge',(2.399,72.996,2.977),(1.395,73.739,1.844),43.,9.,cool,.133)
 return levels
def build():
 check=json.loads((D/'logs/Orchestra.json').read_text())
 source=hashfile(SOURCE)
 assert check['sha256']==source
 bpy.ops.wm.open_mainfile(filepath=str(SOURCE),load_ui=False,use_scripts=False)
 s,front,run=sorted(bpy.data.scenes,key=lambda t:t.name)
 bpy.context.window.scene=s
 report=dict(source=SOURCE.name,source_hash=source,title=TITLE,rate=24,frames=1008,
  score_sha256=hashfile(MUSIC),shots=[],**dress(s,front))
 views={c['seat']:c for c in bpy.data.objects if c.type=='CAMERA' and 'seat'in c}
 rack=bpy.data.collections.new('00    /    Camera department');s.collection.children.link(rack)
 s.frame_set(1175)
 for l in bpy.data.lights:
  if l.animation_data:
   power=float(l.get('interior_watts',l.energy))
   l.animation_data_clear()
   l.energy=power
   if l.name in ['LX | Bench','LX | Copper','LX | Edge','LX | Book']:
    # A soft, practical rise over the last two pages. The tiny lifts in
    # exposure are keyed in watts. Nothing is baked into the backgrounds.
    v=np.array([.674,.568,.591,.643,.731,.917,1.,1.052,.978,.678])
    fastcurves.curves(l,[1,73,329,361,658,721,803,877,944,1008],dict(energy=v*power))
 s.timeline_markers.clear()
 s.sequence_editor_clear()
 for k in list(bpy.data.sounds):
  if not k.users:bpy.data.sounds.remove(k)
 s.name='01    Before the Call   •   Bloomsbury Theatre'
 s.frame_start=1;s.frame_end=1008;s.frame_step=1;s.render.fps=24
 s.render.resolution_x=1920;s.render.resolution_y=960;s.render.resolution_percentage=100
 s.render.use_motion_blur=False
 s.use_audio=True;s.sync_mode='AUDIO_SYNC'
 s.render.use_sequencer=False
 s.render.filepath='//Before the Call/Frames/'
 ed=s.sequence_editor_create()
 music=ed.strips.new_sound(TITLE+'   /   48 kHz',str(MUSIC),channel=1,frame_start=1)
 assert music.frame_final_duration==1008,music.frame_final_duration
 report['lighting']=pools(s)
 report['piano_attacks'],keyboard=linkkeys(s)
 for j,(_,_,k,*_)in enumerate(plan):report['shots'].append(take(s,j,views[k],keyboard,rack))
 for scene in (front,run):bpy.data.scenes.remove(scene)
 for item in list(bpy.data.texts):
  if item.name.startswith('00'):bpy.data.texts.remove(item)
 readme=bpy.data.texts.new('00  /  Before the Call.txt')
 readme.write("""BEFORE THE CALL      /      Bloomsbury Theatre
One continuous Blender timeline. 42 seconds. 24 fps. 13 camera moves.
The frame markers switch cameras. Enable Camera View and play from frame 1.
The full stereo music is packed. For graded pictures see the film edition.

    001   House seated
    073   Front chairs removed. The pit is empty.
    121   Second platform begins descending
    312   Pit level reached
    361   Time cut to the fully dressed rehearsal
    865   Piano mechanism at the final answer

Curved edges derived from a public planning drawing. The lift depth, motion
curve and speed are illustrative. Instrument placement and the recital are a
staged arrangement. No operation of real equipment is represented.
For the three static variants see Orchestra.blend and research/Pit.md.
""")
 s['Film']=TITLE
 s['Music']='80 bpm • 14 bars • 48 kHz PCM'
 s['Set']='Removable front rows 1–72. Empty changeover 73–360. Band from 361.'
 s.frame_set(1)
 bpy.ops.file.pack_all()
 for a in bpy.data.screens:
  for w in a.areas:
   if w.type=='VIEW_3D':
    x=w.spaces.active;x.region_3d.view_perspective='CAMERA'
    x.overlay.show_overlays=False;x.shading.color_type='MATERIAL';x.shading.light='STUDIO'
    x.clip_end=500.;x.clip_start=.009
 for o in bpy.context.selected_objects:o.select_set(False)
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(DEST),compress=True)
 report['sha256']=hashfile(DEST)
 REPORT.write_text(json.dumps(report,indent=1,ensure_ascii=False))
 print('Saved',report['sha256'],report['piano_attacks'],'attacks',flush=True)
 s.frame_set(1)
 return s
def read():
 assert json.loads(REPORT.read_text())['sha256']==hashfile(DEST)
 bpy.ops.wm.open_mainfile(filepath=str(DEST),load_ui=False,use_scripts=False)
 return bpy.context.scene
def shots(s):
 return {o['Shot']:o for o in s.objects if 'Shot'in o}
def verify(s):
 from motiondata import curves
 m=json.loads(REPORT.read_text())
 assert len(bpy.data.scenes)==1 and s.frame_end==1008
 assert len(s.timeline_markers)==len(plan)
 assert len(bpy.data.sounds)==1 and bytes(bpy.data.sounds[0].packed_file.data)==MUSIC.read_bytes()
 c=shots(s)
 from pit_measure import flight
 for j in range(len(plan)):
  a,b=span(j)
  d=flight(s,c[j+1],range(a,b+1))
  m['shots'][j].update(test=d)
 board={o['MIDI']:o for o in s.objects if 'MIDI'in o}
 err=[]
 for i,notes,q in keys():
  for t,d,v,part in notes:
   ch=curves(board[i])['rotation_euler',0]
   ang=ch.evaluate(1.+24.*t)
   sol=float(q[np.abs(q[:,0]-1-24*t).argmin(),1])
   assert ang>.01
   err.append(abs(ang-sol))
 assert max(err)<3.e-6 and len(err)==m['piano_attacks'],max(err)
 ctrl=next(o for o in s.objects if 'Travel • model metres'in o)
 lift=curves(ctrl)['location',2]
 z=[lift.evaluate(i)for i in range(1,1009)]
 error=max(abs(h-lift_height(f-72))for f,h in enumerate(z,1))
 assert max(np.diff(z))<1.e-6 and error<2.e-6
 m['test']=dict(max_lift_error_m=error,keyboard_error_rad=max(err),music_samples=2016000,
   eyes=0,min_clearance={},seats=[],no_unpacked_sounds=True)
 # check camera cuts on either side, inspect the geometry surrounding each
 # lens on 3 x 11 key poses plus every half-second during the lift travel.
 for f in sorted({v for j in range(len(plan))for v in (*span(j),sum(span(j))//2)}|set(range(88,360,12))):
  s.frame_set(f)
  j=next(k for k in range(len(plan))if span(k)[0]<=f<=span(k)[1])
  assert s.camera==c[j+1],(f,s.camera,j)
  pose=s.camera.matrix_world
  q=pose.to_quaternion();p=pose.translation
  assert p.z>.6
  limit=99.
  dg=bpy.context.evaluated_depsgraph_get()
  for direction in [(0,0,-1),(0,0,1),(0,-1,0),(0,1,0),(-1,0,0),(1,0,0),(.83,0,-1),(-.83,0,-1)]:
   ok,pt,_,_,obj,_=s.ray_cast(dg,p,q@V(direction).normalized(),distance=.62)
   if ok:
    distance=(pt-p).length
    assert distance>.088,(f,obj.name,distance)
    limit=min(limit,distance)
  if plan[j][2]==2055:
   # Fail on the cast-iron frame or any part of the closed case between
   # the lens and the keytops. Confirm using positions on each side as
   # well as the centre of the image to catch a grazing obstruction.
   hits=[]
   for u in (-.275,-.130,0.,.134,.298):
    ok,pt,_,_,obj,_=s.ray_cast(dg,p,q@V((u,0.,-1.)).normalized(),distance=.92)
    assert ok,(f,u)
    dist=(pt-p).length
    hits.append([obj.name,round(dist,4)])
    assert dist>.236 and dist<.889,(f,u,hits)
   m['test'].setdefault('keys_on_axis',[]).append([f,hits])
  tab=m['test']['min_clearance'];tab[str(j+1)]=round(min(limit,tab.get(str(j+1),.62)),5)
  m['test']['eyes']+=1
  if f in (1,72,73,360,361,1008):
   chairs=sum(1 for o in s.objects if o.instance_collection and 'WE folding 'in o.instance_collection.name and not o.hide_render)
   assert chairs==(545 if f<=72 else 497),(chairs,f)
   assert all(o.hide_render==(f<361) for o in s.objects if o.get('Changeover')==361)
   m['test']['seats'].append([f,chairs])
 s.frame_set(1)
 REPORT.write_text(json.dumps(m,indent=1,ensure_ascii=False))
 print('Checks',m['test'],flush=True)
if __name__=='__main__':
 s=build() if '--build'in sys.argv else read()
 if '--check'in sys.argv:verify(s)

