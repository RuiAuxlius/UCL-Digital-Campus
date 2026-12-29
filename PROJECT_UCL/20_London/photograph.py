"""Artist's render pass for After the Shower. Uses the local Cycles device.
Run a single shot (1–17). Every write is an independent lossless PNG with a
verification digest. Resume starts at the first missing or invalid exposure.
No authored .blend is changed. Example:
  python photograph.py StageA 1 --spp 8 --width 1920 --folder tmp/cut
"""
import hashlib,os,time,math,json,sys,resource,shutil
from pathlib import Path
import numpy as np
from PIL import Image
import reel
from tools.pressure import wait_for_view
t0=time.monotonic()
def tick(*a):print('%.2fs'%(time.monotonic()-t0),*a,flush=True)
def take_option(name,default=None):
 if name not in sys.argv:return default
 j=sys.argv.index(name);opt=sys.argv[j+1];del sys.argv[j:j+2];return opt
profile='--memory-report' in sys.argv
if profile:sys.argv.remove('--memory-report')
mount=take_option('--mount','')
threshold=int(take_option('--recycle-mb',0))
kernels=take_option('--kernels','')
texcap=int(take_option('--max-tex',0))
mipmap=int(take_option('--mip',0))
tilesize=int(take_option('--tile',0))
compact='--compact' in sys.argv
if compact:
 sys.argv.remove('--compact')
 import filmplate
bvh=take_option('--accel','')
if texcap:assert texcap in (256,512,1024,2048,4096,8192)
if threshold:
 from tools.pressure import snapshot,recycle
if mount:
 import filmset
 assert mount in ('store','read')
number=int(sys.argv[2])
plan=reel.EDL[number-1]
assert plan['id']==number
w=int(take_option('--width',1920));h=2*round(w*17/80)
cut=take_option('--cut','work')
startAt=max(plan['first'],int(take_option('--from',1)))
endAt=min(plan['last'],int(take_option('--to',1440)))
per=plan['spp'];quality=1 if not plan['inside'] else 2
assert 0<startAt<=endAt<=1440
for k,v in dict(spp=per,quality=quality,radius=plan['radius'],guard=plan['guard'],frame=startAt,
 weather=plan['sky'],folder='tmp/cut',bevel=.021).items():
 key='--'+k
 if key not in sys.argv:sys.argv.extend([key,str(v)])
sys.argv.extend(['--width',str(w),'--ratio',str(w/h)])
def flag(x):
 if x in sys.argv:sys.argv.remove(x);return True
 return False
no_mbl=flag('--no-shutter')
keep_all=flag('--keep-all')
tight=flag('--tight')
freeze=flag('--lock-far')
alt=flag('--split')
force=flag('--retake')
still_pool=flag('--water-shutter')
fresh=flag('--fresh')
calm=flag('--hold-ripples')
lean=flag('--crop-distant-motion')
tower=flag('--above-street')
fps=24
from plates20 import a,start,bpy,D
from framing import Visibility
def checksum(p):
 with open(p,'rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,q):
 temp=p.with_suffix('.writing')
 temp.write_text(json.dumps(q,ensure_ascii=False,indent=1))
 temp.replace(p)
# A queued shoot can be held at the boundary between shots. Never disturb
# an open negative. The hold file belongs to the local scratch folder.
hold=D/a.folder/cut/('HOLD-%s-%02d.txt'%(a.version,number))
wait_for_view(halt=hold)
if hold.is_file():raise SystemExit('Shot held for revision: '+hold.read_text().strip())
source=json.loads((D/'logs'/(a.version+'.json')).read_text())
folder=(D/a.folder/cut/f'{number:02d}');folder.mkdir(parents=True,exist_ok=True)
def png(t):return folder/('%04d.png'%t)
index=folder/'negative.json'
def check(p,expect):
 if not p.is_file():return False
 try:
  with Image.open(p)as im:
   if im.size!=(w,h):return False
   im.verify()
  return checksum(p)==expect
 except (OSError,ValueError):return False
ts,poses=reel.channel(plan,source.get('axis_setting',{}).get('centre'))
config=dict(source=a.version,sha256=source['sha256'],duration=(plan['last']-plan['first']+1)/fps,
 shot=number,title=plan['title'],first=plan['first'],last=plan['last'],cam=plan['camera'],lens_motion=hashlib.sha256(poses.tobytes()).hexdigest(),
 sky=a.weather,samples=a.spp,width=w,height=h,quality=a.quality,camera_ev=plan['ev']+a.ev,
 radius=a.radius,guard=a.guard,bevel=a.bevel,shutter=0. if no_mbl else .412,period=fps,
 isolated=not keep_all,close=tight,distant_static=freeze,per_frame=alt)
if mount:config['workprint']=filmset.VERSION
if still_pool:config['water_shutter']='intrinsic displacement per frame'
if fresh:config['persistent']=False
if calm:config['background_water']='rest shape'
if lean:config['motion']='fixed anchors by bounds'
if tower:
 assert number in (2,8,9)
 config['low_detail']='below all primary rays'
# Kernel specialisation does not change the camera or the physical set.
# A texture budget is an artistic decision, so it has a separate take.
if compact:config['enclosure']=filmplate.REVISION
if a.zone:
 import film_shelf,filmplate
 a.pair_bays=True
 config['region']=dict(assembly=film_shelf.VERSION,revision=filmplate.REVISION,bounds=a.zone,bay_policy=film_shelf.BAY_POLICY)
 if number==17 and a.zone=='17':
  assert not compact
  a.flight=True
  config['region']['coverage']=film_shelf.flight_meta()['mask']
origin_cfg=config.copy()
if mipmap:
 assert mount and 128<=mipmap<=4096
 config['mip']=mipmap
setcfg=config.copy()
if texcap:config['texture_budget']=texcap
if tilesize:config['tile_size']=tilesize
if mount=='store' and filmset.by_name(setcfg):
 tick('Existing verified set',filmset.paths(setcfg)[0].name)
 sys.exit(0)
if mount=='store' and mipmap and filmset.by_name(origin_cfg):
 s,workprint=filmset.load(origin_cfg,False)
 record=filmset.release(s,setcfg)
 tick('Calibrated set',record['sha256']);sys.exit(0)
rec={}
if index.exists():
 saved=json.loads(index.read_text())
 if saved['setup']!=config:
  print('Config changed',[(k,v,config.get(k))for k,v in saved['setup'].items()if v!=config.get(k)])
  if not force:raise SystemExit('A different take already occupies that folder. Use another --cut name.')
 else:rec=saved['frames']
first=next((t for t in range(startAt,endAt+1) if force or str(t)not in rec or not check(png(t),rec[str(t)]['png_sha256'])),None)
if first is None:tick('Previously verified shot',number,startAt,endAt);sys.exit(0)
assert shutil.disk_usage(folder).free>2.8e9,'Insufficient space'
tick('Shooting',number,plan['title'],first,endAt,a.version,w,h,a.weather)
original=D.parent/'10_Master_Scenes'/(a.version+'.blend')
if not original.exists():original=D/'tests'/(a.version+'.blend')
if mount=='read':
 s,workprint=filmset.load(setcfg,not a.cpu)
else:
 assert checksum(original)==source['sha256']
 s=start()
tick('Source opened',len(s.objects),len(bpy.data.images),s.cycles.device)
assert s.render.resolution_x==w and s.render.resolution_y==h
if mount!='read':reel.refresh(s)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('CAM %d ·'%plan['camera']))
c=s.camera
if mount!='read':s.view_settings.exposure+=config['camera_ev']
s.frame_start=first;s.frame_end=endAt;s.frame_step=1
s.frame_set(first)
if not keep_all and mount!='read':
 v=Visibility(s,(plan['first'],plan['last']))
 tick('Surveyed scene')
 use=np.zeros(len(v.raw),dtype='?')
 # Always cover the full path, even across a restart or a test exposure.
 if lean:
  # The feet of seated readers are fixed. Replace the generic 210-metre
  # keyframe guard with a metre around their fully posed bounding box.
  for j,o in enumerate(v.raw):
   x=o
   while x.parent:x=x.parent
   if x.get('seated_id')is not None:v.pad[j]=1.18
   if o.name.startswith('Drop ')and 'lenticule'in o.name:v.pad[j]=3.
 if tower:
  # The close-up is composed entirely above the horizon. Keep a metre of
  # ground-side bounce, and retain every immobile surface for reflections.
  line=99.
  for frame in range(plan['first'],plan['last']+1):
   eye,rot,lens,sft=poses[frame-plan['first']+1,:3],poses[frame-plan['first']+1,3:6],poses[frame-plan['first']+1,6],poses[frame-plan['first']+1,7]
   from mathutils import Vector,Euler
   r=Euler(rot).to_matrix()
   rise=min((r @ Vector((sign*18./lens,(sft-.5*h/w)*36./lens,-1.))).z for sign in (-1.,1.))
   if rise<0:line=-1;break
   line=min(line,eye[2]-.055)
  tick('Primary aperture • minimum height',line)
 for f in np.linspace(plan['first'],plan['last'],7 if number==17 else 5).round().astype(int):
  s.frame_set(int(f));use|=v.visit(c,a.radius,a.guard)
 if tower and line>0:
  below=0
  for j,o in enumerate(v.raw):
   if not use[j]:continue
   x=o
   while x.parent:x=x.parent
   if x.get('walk_id')is not None or x.get('cyclist_id')is not None or x.get('seated_id')is not None or x.get('tyre_radius')is not None:
    if v.high[j,2]<line or (v.high[j,2]<line+.84 and line>2.32 and x.get('walk_id')is not None and v.low[j,2]<-.115 and v.high[j,2]<3.246):
     use[j]=False;below+=1
  tick('Discarded street actors below the view',below)
 if tight:
  # Keep the street-facing shells when an upstairs room cannot contribute.
  # The option is explicitly recorded in the shot log.
  invisible=('Studio teaching','Study rooms','Meeting suite','Seminar room','Teaching laboratory','Closed stack','Shelf of','Office upstairs')
  for j in np.flatnonzero(use):
   ob=v.raw[j]
   if ob.name.startswith(invisible)and v.low[j,2]>17.1:use[j]=False
 if compact:filmplate.enclosure(number,v,use)
 v.isolate(use);del v
 s.frame_set(first)
 if compact:filmplate.trim(number,s)
if freeze:
 # A fallback for laptop VRAM. Freeze remote tree keys for shots released
 # with this setting. No effect on nearby crowns or the live flag cloth.
 for col in bpy.data.collections:
  if not col.name.startswith(('Asset · Plane ·','Asset · Quercus ·')):continue
  for o in col.objects:
   if o.type=='MESH'and o.data.shape_keys:o.data.shape_keys.animation_data_clear()
s.render.use_motion_blur=not no_mbl
s.render.motion_blur_shutter=config['shutter']
s.render.fps=fps;s.render.fps_base=1
s.render.use_file_extension=True
s.render.filepath=str(folder/'####')
s.render.use_persistent_data=not fresh
if still_pool:
 # Avoid a Metal cache interaction between independent cycles of water
 # deformation. Preserve rigid motion blur for the falling drops and camera.
 for ob in s.objects:
  if 'surfaceRain' in ob.name:
   ob.cycles.use_deform_motion=False
   ob.cycles.use_motion_blur=False
   tick('Water shutter',ob.name)
if calm:
 assert number!=1
 # Distant pockets are below the resolvable surface ripple scale in this
 # take. Leave the curved refractive water lens and all wet material nodes.
 for ob in s.objects:
  if 'surfaceRain'in ob.name and ob.type=='MESH':
   key=ob.data.shape_keys
   if key:
    key.animation_data_clear()
    for k in list(key.key_blocks)[1:]:k.value=0.
   ob.cycles.use_deform_motion=False
   ob.cycles.use_motion_blur=False
  elif 'lenticule' in ob.name and ob.name.startswith('Drop '):ob.hide_render=True
if mount=='store':
 record=filmset.release(s,setcfg)
 tick('Released set for independent Cycles process',record['sha256'])
 sys.exit(0)
s.render.use_placeholder=False
s.render.image_settings.color_mode='RGB'
s.render.image_settings.color_depth='8'
s.render.image_settings.compression=19
s.cycles.use_animated_seed=False;s.cycles.seed=3819
s.cycles.use_adaptive_sampling=False
s.cycles.sample_clamp_indirect=3.12
s.cycles.sample_clamp_direct=12.
s.cycles.denoiser='OPENIMAGEDENOISE'
s.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL'
s.cycles.denoising_prefilter='ACCURATE'
s.cycles.blur_glossy=.467
s.cycles.pixel_filter_type='BLACKMAN_HARRIS'
s.cycles.filter_width=1.467
s.render.dither_intensity=.673
if hasattr(s.cycles,'use_guiding'):s.cycles.use_guiding=False
if hasattr(s.cycles,'denoising_use_gpu'):s.cycles.denoising_use_gpu=False
if hasattr(s.cycles,'use_layer_samples'):s.cycles.use_layer_samples='IGNORE'
if number==1:s.cycles.transmission_bounces=4
runtime=dict(engine=s.render.engine,device=s.cycles.device,version=bpy.app.version_string,
 fps=s.render.fps,sensor=c.data.sensor_width,scene_images=len(bpy.data.images),objects=len(s.objects),
 daylight_exposure=s.view_settings.exposure)
if mount=='read':runtime['workprint_sha256']=workprint['sha256']
from tools.cycles_budget import configure as limit_rays
budget=limit_rays(s)
if budget:runtime['queue']=budget
if not a.cpu:
 opts=bpy.context.preferences.addons['cycles'].preferences
 if kernels:opts.kernel_optimization_level=kernels.upper()
 if bvh:opts.metalrt=bvh.upper()
 runtime.update(kernel=opts.kernel_optimization_level,accel=opts.metalrt)
if tilesize:
 if hasattr(s.cycles,'use_auto_tile'):s.cycles.use_auto_tile=True
 s.cycles.tile_size=tilesize
if texcap:
 s.render.use_simplify=True
 s.render.simplify_subdivision_render=6
 s.cycles.texture_limit_render=str(texcap)
if threshold:
 tick('Set memory',snapshot())
if profile:
 import _cycles
 _cycles.enable_print_stats()
tick('Ready',runtime)
def save():write(index,dict(setup=config,render=runtime,frames=rec))
save()
last=time.monotonic();errors=[]
def completed(s,*args):
 global last
 now=time.monotonic();dt=now-last;last=now
 f=s.frame_current;p=png(f)
 if not p.exists():
  errors.append(('Missing PNG',f));return
 # The outer scene can stay on the first pose in a Blender render batch.
 # Store the sample of the hashed 24 Hz channel, not that outer state.
 hsh=checksum(p);sample=poses[f-plan['first']+1]
 row=dict(time=round(dt,3),position=sample[:3].tolist(),radians=sample[3:6].tolist(),
 mm=float(sample[6]),focus=float(sample[8]),stop=float(sample[9]),shift=float(sample[7]),optics='reel.channel',
 png_sha256=hsh,bytes=p.stat().st_size,peak_mb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1.e6),
 free_gb=round(shutil.disk_usage(folder).free/1.e9,2))
 if not check(p,hsh):errors.append(('Invalid PNG',f));return
 if number==1:
  with Image.open(p)as pic:
   ar=np.asarray(pic)
   row['black_percent']=round(100*float((ar.max(axis=2)<=2).mean()),3)
   if row['black_percent']>1.1:
    tick('Water check',f,row['black_percent'],'black');os._exit(29)
 if budget:row['queue']=dict(budget)
 if threshold:row.update(snapshot())
 rec[str(f)]=row;save()
 tick('Frame',f,'of',endAt,'%.2fs'%dt,'peak',row['peak_mb'],'MB •',row['free_gb'],'GB free')
 if hold.is_file():
  tick('Shot held after verified frame',f);os._exit(58)
 if row['free_gb']<1.65:
  tick('Storage pause. Frames verified.');os._exit(28)
 if threshold:
  tick('Physical MB',row.get('footprint_mb'), 'resident',row.get('resident_mb'),'pressure',row.get('pressure'))
  if f<endAt and not errors and recycle(row,threshold,f-first+1,dt):
   tick('Return Metal buffers after verified frame',f)
   os._exit(57)
 if f<endAt:
  last+=wait_for_view(halt=hold)
  if hold.is_file():os._exit(58)
bpy.app.handlers.render_write.append(completed)
if alt:
 for frame in range(first,endAt+1):
  s.frame_set(frame);s.render.filepath=str(png(frame))
  bpy.ops.render.render(write_still=True)
else:bpy.ops.render.render(animation=True,write_still=False)
assert not errors,errors
assert all(str(j)in rec and check(png(j),rec[str(j)]['png_sha256']) for j in range(startAt,endAt+1))
tick('Verified',number,len(rec),'frames')

