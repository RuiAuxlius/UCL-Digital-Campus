"""Build native Blender video edits with the real camera data on the strips.
--street   nine-second Student Centre insert
--doors    three new interior cameras plus the five unchanged Cycles shots
default    144-second campus film. --audit needs neither bpy nor the movie.
Use --check to reopen an existing library. Source scenes stay untouched.
"""
from pathlib import Path
import sys,math,numpy as np,json,hashlib,os,argparse,subprocess as sp,wave
D=Path(__file__).resolve().parents[1]
os.environ['UCL_HALLS16']='1'
sys.path[:0]=[str(D/'tools'),str(D/'video'),str(D)]
import seven_plan17 as P,seven_gate17 as G,seven_audio17 as S
import lecture_rig15 as sections
from seven_plan17 import W,H,BEG,sha,dump,read,identity
import track17 as take,seats16
from PIL import Image
from fastcurves import curves
HERE=Path(__file__).resolve()
STUDIO=D.parent/'17_Exports/London/Workshop'
print_dir=D/'tests/Seven'
NAMES={'street':('Gordon Street Edit','Gordon Street','戈登街'),
 'doors':('Doors Open Edit','Doors Open','一张票 · 门里'),
 'feature':('Half Past Seven Edit','Half Past Seven','七点半')}
def material(mode,test=False):
 if mode=='feature':
  rows=G.read_gate(True)
  movie=P.MASTER
  if not test:assert read(P.L/'Picture.json')['print'][0]['sha256']==sha(movie)
 elif mode in ('street','doors'):
  jmax=3 if mode=='street'else 8
  rows=[]
  for j in range(1,1+jmax):
   alt=mode=='doors' and j in (2,4,7)
   src=take.file(j)if alt else seats16.entry(seats16.group(j))[1]
   report=take.report(j)if alt else seats16.entry(seats16.group(j))[0]
   assert read(report)['sha256']==sha(src)
   rows.append(dict(begin=72*(j-1)+1,end=72*j,start=1,stop=72,n=72,take=j,number=j,shot=j,place=seats16.SET[j],
      section=seats16.group(j),site='Cycles',engine='Cycles',source='Three Interiors' if alt else 'C8',
      negative=sha(report)))
  if mode=='street':
   movie=D/'proofs/Halls/C8/Gordon Street.mp4'
   assert read(seats16.L/'Gordon.json')['sha256']==sha(movie)
  else:
   movie=P.V/'Doors Open.mp4'
   if not test:assert read(take.LOG/'DoorsOpen.json')['movies'][0]['sha256']==sha(movie)
 else:raise ValueError(mode)
 assert rows[-1]['end']==sum(r['n']for r in rows)
 return rows,movie
def sound(mode):
 # All stems are packed in the native file. Only the picture stream is
 # linked, using a path relative to the file's final location.
 tmp=P.T/'Stems';tmp.mkdir(exist_ok=True)
 if mode=='street':
  f=tmp/'Street.wav'
  sp.run([*BEG,'-i',D/'score/Counterfoil.wav','-af','atrim=end_sample=432000,afade=t=out:st=7.75:d=1.24:curve=hsin','-ar','48000','-ac','2','-c:a','pcm_s24le',f],check=True)
  return [('Counterfoil',f,1.)]
 if mode=='doors':return [('Counterfoil',D/'score/Counterfoil.wav',1.)]
 f=tmp/'Stereo field.wav';mark=read(P.L/'Sound.json')
 assert sha(S.FIELD)==mark['dry'] and sha(P.SONG)==mark['source']['audio']
 sp.run([*BEG,'-f','f32le','-ar','48000','-ac','2','-i',S.FIELD,'-c:a','pcm_s24le',f],check=True)
 return [(name,path,10.**(adjust/20))for (name,path),adjust in zip([('Evening Bell',P.SONG),('London • Field',f)],mark['adjustment'],strict=True)]
def stamp(o):
 return [(str(m),f.name,sha(f),round(g,9))for m,f,g in o]
def poses(row):
 key=row['shot']
 if row['site']=='Cycles':
  if row['source']=='C8':
   d=seats16.drawings()
   m=read(seats16.entry(seats16.group(key))[0])['prop']['centre']
   eval_pose=lambda f:seats16.pose(d,key,f,m)
  else:
   d=take.lens(key);eval_pose=lambda f:take.geometry(key,f,d)
  z=[eval_pose(f)for f in range(1,73)]
  return dict(pos=np.array([p['eye']for p in z]),axes=np.array([p['basis']for p in z]),
    lens=np.array([p['lens']for p in z]),shift=np.array([p['shift']for p in z]),stop=z[0]['stop'],
    focus=np.array([p['focus']for p in z]),raw=None,top=0)
 src=G.stage(row['site'])/f'cam{key}.ucl'
 assert sha(src)==row['lens']
 raw=np.fromfile(src,'<f4').reshape(-1,36)[row['start']-1:row['stop']].astype('d')
 assert len(raw)==row['n']
 M=raw[:,:16].reshape(-1,4,4).transpose(0,2,1)
 x=raw[:,32:35];right=sections.unit(M[:,0,:3]);front=sections.unit(M[:,3,:3]);up=sections.unit(np.cross(right,front))
 assert np.max(abs(sections.dot(front,right)))<.000002
 top=P.crop_box((3840,2160),row['vertical'])[1]
 B=np.stack([right,up,-front],axis=2);lens=18.*sections.norm(M[:,0,:3])
 offset=np.tile([0.,(276.-top)/3840.],(len(x),1))
 focus=np.zeros(len(x));fstop=5.6
 if 'sharp'in row['job']:
  focus=sections.dot(front,np.array(row['job']['sharp'])-x);fstop=row['job']['stop']
  assert np.min(focus)>.3
 return dict(pos=x,axes=B,lens=lens,shift=offset,focus=focus,stop=fstop,raw=M,top=top)
def project(p,o,b,lens,shift):
 # Twelve sample sites per frame. Reproject directly from world space against
 # the original 3D matrices. The native 3840 x 1608 and 2048 x 858 gates
 # differ in aspect by .047 percent. Keep that rounding visible here.
 r,u,n=[p['axes'][:,:,k]for k in range(3)]
 grid=np.array([(x,y,k)for k in (1.,22.)for x in (-.433,0.,.433)for y in (-.186,.186)])
 focus=p['focus']
 rng=np.where(focus>.001,np.minimum(focus,1.0),1.)
 distance=grid[None,:,2]*rng[:,None]
 dx=grid[None,:,0]+p['shift'][:,None,0]
 dy=grid[None,:,1]+p['shift'][:,None,1]
 points=p['pos'][:,None]+distance[:,:,None]*(-n[:,None]+
       (r[:,None]*dx[...,None]+u[:,None]*dy[...,None])*(36./p['lens'][:,None,None]))
 if p['raw']is None:
  target=np.stack([grid[:,0]*W+W*.5,H*.5-grid[:,1]*W],axis=-1)[None]
 else:
  points4=np.concatenate([points,np.ones((*points.shape[:2],1))],axis=-1)
  q=(p['raw']@points4.transpose(0,2,1)).transpose(0,2,1)
  target=np.stack([W*(.5+.5*q[:,:,0]/q[:,:,3]),
       (1080.*(1.-q[:,:,1]/q[:,:,3])-p['top'])*(H/1608.)],axis=-1)
 co=(points-o[:,None])@b
 fitted=co[:,:,:2]*(-lens[:,None,None]/36./co[:,:,2,None])-shift[:,None,:]
 pix=fitted*[W,-W]+[W*.5,H*.5]
 return float(np.linalg.norm(pix-target,axis=-1).max())
def inspect(rows,film=None):
 checks=[]
 for a in rows:
  j=a['shot'];p=poses(a);k=len(p['pos'])
  assert k==a['n']and k==a['end']-a['begin']+1
  q=sections.quaternions(p['axes'])
  targets=[p['pos'],q,p['lens'],p['shift'],p['focus']]
  if film is None:
   arrays=[v.astype('f').astype('d') for v in targets]
  else:arrays=sample(film,a,p)
  o,rot,lens,shift,focus=arrays
  vec=sections.rotations(rot);err=project(p,o,vec,lens,shift)
  drift=float(np.max(np.linalg.norm(o-p['pos'],axis=-1)))
  limit=.28 if p['raw']is not None else .065
  assert err<limit and drift<.00003,(j,err,drift)
  assert np.max(abs(vec-p['axes']))<.000006 and np.max(abs(lens-p['lens']))<.00002
  assert np.max(abs(focus-p['focus']))<.00008
  checks.append(dict(shot=j,frames=k,max_px=round(err,7),position=round(drift,10),points=k*12))
 print('Lens controls',len(checks),sum(q['points']for q in checks),'points',max(q['max_px']for q in checks),'px',flush=True)
 return checks

def identifier(row):
 return '%02d   /   '%row['number']+row['place'].split('|')[0]
def sample(cams,row,p):
 ob=cams[row['shot']];c=ob.data
 assert ob.name==identifier(row)
 assert ob.type=='CAMERA' and not ob.constraints and ob.parent is None and ob.rotation_mode=='QUATERNION'
 assert c.sensor_fit=='HORIZONTAL'and c.sensor_width==36.
 times=np.arange(row['begin'],row['end']+1)
 tags={('location',j)for j in range(3)}|{('rotation_quaternion',j)for j in range(4)}
 base=sections.read_channels(ob,times,tags)
 def array(name,k):return np.column_stack([base[(name,i)]for i in range(k)])
 lens={('lens',0),('shift_x',0),('shift_y',0)}
 dof=np.max(p['focus'])>0
 assert c.dof.use_dof==dof
 if dof:lens.add(('dof.focus_distance',0))
 top=sections.read_channels(c,times,lens)
 return [array('location',3),array('rotation_quaternion',4),top['lens',0],
  np.column_stack([top['shift_x',0],top['shift_y',0]]),top.get(('dof.focus_distance',0),np.zeros(len(times)))]
def build_camera(s,col,r):
 p=poses(r);c=bpy.data.cameras.new(identifier(r));ob=bpy.data.objects.new(identifier(r),c)
 col.objects.link(ob);ob.rotation_mode='QUATERNION'
 c.sensor_fit='HORIZONTAL';c.sensor_width=36.;c.clip_start=.009;c.clip_end=2100.
 c.display_size=.048;c.passepartout_alpha=1.
 q=sections.quaternions(p['axes'])
 times=np.arange(r['begin'],r['end']+1)
 ob.location=tuple(p['pos'][0]);ob.rotation_quaternion=tuple(q[0])
 ob['Source']=r['source'];ob['Camera']=r['shot'];ob['Take']=r['site']
 ob['Source frame']=r['start'];ob['Cut first']=r['begin'];ob['Cut last']=r['end']
 ob['Negative SHA256']=r.get('lens',r['negative']);ob['Title']=r['place']
 ob['Crop pixels']=int(p['top']);ob['Engine']=r['engine']
 if r['site']!='Cycles':
  ob['Shutter']=r['job']['shutter'];ob['Exposure EV']=r['job']['ev'];ob['World']=r['job']['weather']
  ob['Clock']=r['job']['takeTime']+(r['start']-1)/24
 else:
  ob['Shutter']=.422
  ob['Exposure EV']=take.stop(r['shot']) if r['source']=='Three Interiors' else seats16.STOP[r['shot']]
 curves(ob,times,dict(location=p['pos'],rotation_quaternion=q),identifier(r)+'   /   Dolly')
 data=dict(lens=p['lens'],shift_x=p['shift'][:,0],shift_y=p['shift'][:,1])
 c.dof.use_dof=bool(np.max(p['focus'])>0.)
 if c.dof.use_dof:
  c.dof.aperture_blades=9;c.dof.aperture_fstop=float(p['stop'])
  c.dof.aperture_rotation=math.pi/9
  data['dof.focus_distance']=p['focus']
 curves(c,times,data,identifier(r)+'   /   Optics')
 s.timeline_markers.new(ob.name,frame=int(r['begin'])).camera=ob
 return ob
def notes(mode,movie,music,rows):
 cn=NAMES[mode][2]
 return '\n'.join([NAMES[mode][1]+'   /   '+cn,'',
 '剪辑台   ·   2048 × 858   /   24 fps','',
 f'画面轨有 {len(rows)} 段，可以分别移动、裁剪或替换。音轨以原采样率 48 kHz 打包。',
 '为了便于改动，时间线只播放画面文件的视频流。放映时由下面的音轨供声。',
 '重新剪接后，请同时调整标记和相机关键帧。电影素材采用相对路径，移动工程时请保留原目录关系。',
 '使用渲染菜单中的“渲染动画”输出新版本。默认写到本目录下的 Exports 文件夹。','',
 '建筑和人物在单独的三维工程里。当前文件载入的是编辑用的相机、音轨和已渲好的无字幕影片。',
 '每支相机有独立位置、方向与镜头关键帧，供复制到对应校园或单体工程。',
 '两校区使用各自的本地坐标。切换相机时请同时核对来源。播放已渲影片无需打开建筑工程。',
 '剪辑画面比 3840 × 1608 的宽银幕取景高约 0.4 个像素，边缘有亚像素取整差异。' if mode=='feature' else '',
 '使用文件 > 外部数据 > 查找丢失的文件，可以在移动后重新定位 MP4。','',
 'Picture   /   '+movie.name,'Sound   /   '+'   +   '.join(item[0] for item in music),'',
 'The saved sequences are linked to the clean, rendered MP4. The original 3D buildings and their materials',
 'remain in the separate files listed in this folder and in 10_Master_Scenes. Camera actions use metres,',
 'one key per exposed frame, with no interpolation of missing video frames. See 01   /   Conform.json.',
 'The look of the rendered films also depends on the original shaders, shutter, lighting and colour pipeline.',
 '',P.CREDITS,''])
def setup(mode,s,rows):
 s.name=NAMES[mode][1]+'   /   '+NAMES[mode][2]
 s.frame_start=1;s.frame_end=rows[-1]['end'];s.frame_step=1
 s.use_preview_range=False;s.unit_settings.system='METRIC';s.unit_settings.scale_length=1.
 r=s.render;r.fps=24;r.fps_base=1.;r.resolution_percentage=100
 r.resolution_x=W;r.resolution_y=H;r.pixel_aspect_x=r.pixel_aspect_y=1.
 r.use_sequencer=True;r.use_compositing=False;r.use_overwrite=False
 r.filepath='//Exports/'+NAMES[mode][1]+' re-cut'
 r.image_settings.media_type='VIDEO';r.image_settings.file_format='FFMPEG'
 f=r.ffmpeg;f.format='MPEG4';f.codec='H264';f.constant_rate_factor='PERC_LOSSLESS';f.audio_codec='AAC'
 f.audio_mixrate=48000;f.audio_bitrate=320;f.audio_channels='STEREO'
 s.view_settings.view_transform='Standard';s.display_settings.display_device='sRGB'
 s.sync_mode='AUDIO_SYNC'
def assemble(mode,rows,movie,music,path):
 bpy.ops.wm.read_factory_settings(app_template='Video_Editing')
 s=bpy.context.scene
 for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
 bpy.context.preferences.filepaths.save_version=0
 setup(mode,s,rows);s['Conform']=identity(rows);s['Source SHA256']=sha(movie)
 s['Programme']=mode
 col={}
 for r in rows:
  n=r['section']
  if n not in col:
   title=P.MOTIONS[n-1].split('|')[0]if mode=='feature'else seats16.NAMES[n]
   k=bpy.data.collections.new(f'{n:02d}   /   '+title)
   k.color_tag=f'COLOR_0{n}';s.collection.children.link(k);col[n]=k
  ob=build_camera(s,col[n],r)
  if r['begin']==1:s.camera=ob
 for title,body in [('00   /   Read me',notes(mode,movie,music,rows)),('01   /   Conform.json',json.dumps(rows,ensure_ascii=False,indent=1))]:
  t=bpy.data.texts.new(title);t.write(body);t.use_fake_user=True
 print('Cameras installed',len(rows),flush=True)
 edit=s.sequence_editor_create()
 edit.use_prefetch=False
 for ch,(name,p,g)in enumerate(music,1):
  a=edit.strips.new_sound(name,str(p),ch,1)
  a.volume=g;a.show_waveform=True;a.select=False
  assert a.content_duration==s.frame_end,(a.content_duration,s.frame_end)
  a.sound.pack();a.sound.filepath='//Packed/'+p.name
  assert a.sound.packed_file
 print('Sound on tape',flush=True)
 reel=edit.strips.new_movie('Origin',str(movie),len(music)+1,1,fit_method='ORIGINAL')
 assert reel.content_duration==s.frame_end and reel.fps==24.
 reel.filepath=bpy.path.relpath(str(movie),start=str(path.parent))
 for j,row in enumerate(rows):
  assert reel.left_handle==row['begin']
  alt=reel.split(row['end']+1,'SOFT')if j+1<len(rows)else None
  reel.name=identifier(row);reel.color_tag=f"COLOR_0{row['section']}"
  reel.select=False;reel.use_proxy=False;reel=alt
 s.frame_set(36)
 assert len(edit.strips)==len(rows)+len(music)
 print('Timeline',len(rows),'cameras and',len(edit.strips),'cuts or sound strips',flush=True)
 assert 'FINISHED'in bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=False)
 print('Saved draft',s.name,path.stat().st_size,flush=True)

def compare(s,mode,rows,movie):
 # Reopen, decode from Blender's VSE and compare with a reference decode,
 # including both sides of one transition and the last frame.
 numbers=[1,rows[0]['end'],rows[1]['begin'],rows[-1]['end']]
 if mode=='feature':numbers+= [x['begin']+x['n']//2 for x in rows if x['shot']in (6014,6037,6063,6103,1,2,4,5,7,8)]
 if mode=='doors':numbers+=[72*k+35 for k in range(1,8)]
 pix=s.render.image_settings
 pix.media_type='IMAGE';pix.file_format='PNG';pix.color_depth='8';pix.color_mode='RGB'
 s.render.threads_mode='FIXED';s.render.threads=1
 out=print_dir/'Sequencer'/mode;out.mkdir(parents=True,exist_ok=True)
 probes=[]
 for i in sorted(numbers):
  f=out/('Frame%04d.png'%i)
  s.frame_set(i);s.render.filepath=str(f);s.render.use_overwrite=True
  assert 'FINISHED'in bpy.ops.render.render(write_still=True)
  with Image.open(f)as im:
   assert im.size==(W,H)
   a=np.array(im.convert('RGB'),dtype='f')
  raw=sp.check_output([*BEG,'-threads','2','-ss',f'{(i-1)/24:.10f}','-i',movie,'-filter_threads','1',
          '-vf','scale=in_color_matrix=bt709:in_range=limited:out_range=full,format=rgb24',
          '-an','-frames:v','1','-threads','1','-f','rawvideo','-'])
  b=np.frombuffer(raw,'u1').reshape(H,W,3)
  rms=float(np.sqrt(np.mean((a-b)**2,dtype='d')))
  probes.append(dict(frame=i,rmse=round(rms,4),mean_difference=round(float(a.mean()-b.mean()),4)))
  print('Compare',i,probes[-1],flush=True)
  assert rms<7 and abs(probes[-1]['mean_difference'])<4.,probes[-1]
 return probes
def verify(mode,rows,movie,music,path):
 bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=True,use_scripts=False)
 s=bpy.context.scene;E=s.sequence_editor
 assert len(bpy.data.scenes)==1 and s['Conform']==identity(rows)and s['Source SHA256']==sha(movie)
 assert not bpy.data.libraries and len(bpy.data.sounds)==len(music)
 assert bpy.context.window.workspace.name=='Video Editing'
 assert (s.frame_start,s.frame_end,s.render.fps,s.render.fps_base)==(1,rows[-1]['end'],24,1.)
 assert s.render.resolution_percentage==100 and (s.render.resolution_x,s.render.resolution_y)==(W,H)
 assert s.render.use_sequencer and s.view_settings.view_transform=='Standard'
 cuts=sorted((q for q in E.strips if q.type=='MOVIE'),key=lambda k:k.left_handle)
 sounds=sorted((q for q in E.strips if q.type=='SOUND'),key=lambda k:k.channel)
 assert len(sounds)+len(cuts)==len(E.strips)
 cams={ob['Camera']:ob for ob in s.objects if ob.type=='CAMERA'}
 markers=sorted(list(s.timeline_markers),key=lambda c:c.frame)
 assert len(cams)==len(cuts)==len(markers)==len(rows)
 for a,r,k in zip(cuts,rows,markers,strict=True):
  assert a.name==identifier(r)and a.channel==len(music)+1 and not a.mute and a.fps==24.
  assert a.filepath.startswith('//') and Path(bpy.path.abspath(a.filepath)).resolve()==movie
  assert a.duration==r['n'] and a.left_handle==r['begin']and a.right_handle==r['end']+1
  assert a.content_duration==s.frame_end and a.content_start==1 and not a.use_proxy
  assert a.transform.scale_x==a.transform.scale_y==1 and a.transform.offset_x==a.transform.offset_y==0.
  assert k.frame==r['begin'] and k.camera==cams[r['shot']]
 for t,(name,p,g)in zip(sounds,music,strict=True):
  assert t.left_handle==1 and t.right_handle==s.frame_end+1 and not t.mute
  assert abs(t.volume-g)<.0000025 and t.show_waveform
  assert sha(p)==hashlib.sha256(t.sound.packed_file.data).hexdigest()
 checks=inspect(rows,cams)
 samples=compare(s,mode,rows,movie)
 result=dict(programme=s.name,bytes=path.stat().st_size,sha256=sha(path),file=NAMES[mode][0]+'.blend',
    frames=s.frame_end,rate=24,pixels=[W,H],movie=movie.relative_to(D).as_posix(),source=sha(movie),
    conform=identity(rows),audio=stamp(music),cameras=checks,probes=samples,channels=len(music)+1,
    generators={k.name:sha(k)for k in [HERE,D/'fastcurves.py',Path(take.__file__),Path(seats16.__file__),Path(sections.__file__)]})
 print('Verified',mode,s.frame_end,'frames,',len(cuts),'strips',len(sounds),'packed stems',flush=True)
 return result
if __name__=='__main__':
 pa=argparse.ArgumentParser()
 for k in ['audit','check','street','doors','open']:pa.add_argument('--'+k,action='store_true')
 o=pa.parse_args();mode='street'if o.street else'doors'if o.doors else'feature'
 rows,movie=material(mode,o.audit)
 if o.audit:inspect(rows);raise SystemExit
 import bpy,faulthandler
 faulthandler.enable()
 music=sound(mode)
 out=STUDIO/(NAMES[mode][0]+'.blend');nxt=out.with_name('.'+mode+'-edit.next.blend')
 log=P.L/(mode.capitalize()+'Cut.json')
 if o.check:
  rec=verify(mode,rows,movie,music,out)
  dump(log,rec,True)
 else:
  if not o.open:assemble(mode,rows,movie,music,nxt)
  rec=verify(mode,rows,movie,music,nxt)
  nxt.replace(out);dump(log,rec)
