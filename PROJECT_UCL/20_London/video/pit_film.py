"""Shoot Before the Call from the verified camera rig. No image interpolation.
The negative is resumable by per-frame digest, retaining every partial take.
  .venv/bin/python PROJECT_UCL/20_London/video/pit_film.py --sample --width 640 --spp 4 --cut tests
  .venv/bin/python PROJECT_UCL/20_London/video/pit_film.py --cut call
"""
import os,sys,time,shutil,argparse,json,hashlib
from pathlib import Path
import bpy
from PIL import Image
import numpy as np
from call import D,read,hashfile,DEST,span,plan,shots
from tools.pressure import snapshot,wait_for_view
def args():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cut',default='call')
 p.add_argument('--first',type=int,default=1);p.add_argument('--last',type=int,default=1008)
 p.add_argument('--photos',type=int,nargs='+')
 p.add_argument('--sample',action='store_true');p.add_argument('--edges',action='store_true')
 p.add_argument('--spp',type=int,default=9);p.add_argument('--width',type=int,default=1920)
 p.add_argument('--engine',choices=['CPU','METAL'],default='METAL');p.add_argument('--extra',type=float,default=0.)
 p.add_argument('--fast',action='store_true');p.add_argument('--shutter',type=float,default=.0)
 p.add_argument('--trace',action='store_true');p.add_argument('--threads',type=int,default=4)
 p.add_argument('--light-paths',type=int,default=5)
 p.add_argument('--oidn',choices=['cpu','metal'],default='cpu')
 p.add_argument('--tile',type=int,default=0,help='Limit the per-device image working set. Does not resize the image.')
 p.add_argument('--stats',action='store_true')
 p.add_argument('--limit',type=int,default=0,help='Stop after this many additional validated frames')
 p.add_argument('--kernels',choices=['off','intersect','full'],default='off',help='Metal optimisation only. The path tracing settings are unchanged.')
 return p.parse_args()
def valid(path,row,wh):
 if not path.is_file()or not row:return False
 if hashfile(path)!=row['sha256']:return False
 with Image.open(path)as pic:
  if pic.size!=wh:return False
  pic.verify()
 return True
def setup(s,a):
 r=s.render;c=s.cycles
 if a.engine=='METAL':
  pref=bpy.context.preferences.addons['cycles'].preferences
  pref.compute_device_type='METAL';pref.refresh_devices();pref.kernel_optimization_level=a.kernels.upper();pref.metalrt='OFF'
  for d in pref.devices:d.use=d.type=='METAL'
  assert any(d.use for d in pref.devices)
  c.device='GPU'
 else:c.device='CPU'
 r.use_persistent_data=True;r.use_placeholder=False;r.use_overwrite=True;r.use_sequencer=False
 r.resolution_x=a.width;r.resolution_y=a.width//2;r.resolution_percentage=100
 r.threads_mode='FIXED';r.threads=a.threads
 r.image_settings.compression=21;r.image_settings.color_mode='RGB';r.image_settings.color_depth='8'
 r.image_settings.file_format='PNG';r.dither_intensity=.64
 r.use_motion_blur=a.shutter>0.;r.motion_blur_shutter=a.shutter
 c.use_animated_seed=False;c.seed=1739;c.samples=a.spp;c.use_adaptive_sampling=False
 c.max_bounces=a.light_paths;c.diffuse_bounces=2;c.glossy_bounces=3;c.transmission_bounces=4
 c.transparent_max_bounces=14
 c.blur_glossy=.41;c.filter_width=1.476;c.pixel_filter_type='BLACKMAN_HARRIS'
 c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE'
 c.denoising_input_passes='RGB_ALBEDO_NORMAL';c.denoising_prefilter='ACCURATE'
 if hasattr(c,'denoising_use_gpu'):c.denoising_use_gpu=a.oidn=='metal'
 elif a.oidn=='metal':raise ValueError('This Cycles build does not have the GPU denoiser setting.')
 if a.tile>0:
  c.use_auto_tile=True;c.tile_size=a.tile
 if a.stats:
  def stat(*ee):
   t=time.monotonic()
   values=[str(q) for q in ee if isinstance(q,str)]
   print('STATS %.3f'%t,values[-1][:180]if values else 'update',snapshot(),flush=True)
  bpy.app.handlers.render_stats.append(stat)
 if hasattr(c,'use_layer_samples'):c.use_layer_samples='IGNORE'
 s.view_settings.exposure+=a.extra
 if a.fast:
  for ob in s.objects:
   for m in ob.modifiers:
    if m.type=='BEVEL' and m.width<.0031:m.show_render=False
 if a.trace:
  import _cycles
  _cycles.enable_print_stats()
 return dict(source=hashfile(DEST),engine=a.engine,version=bpy.app.version_string,fps=24,spp=c.samples,width=r.resolution_x,
       height=r.resolution_y,ev=s.view_settings.exposure,shutter=r.motion_blur_shutter if r.use_motion_blur else 0.,detail='light'if a.fast else 'all',bounces=c.max_bounces)
def main():
 wait_for_view()
 a=args();folder=D/'tmp/cut'/a.cut
 assert a.width>=240 and a.width%4==0
 folder.mkdir(exist_ok=True,parents=True)
 s=read();cameras=shots(s);spec=setup(s,a)
 manifest=folder/'negative.json'
 if manifest.exists():
  neg=json.loads(manifest.read_text());assert neg['setup']==spec,(spec,neg['setup'])
 else:neg=dict(setup=spec,records={})
 req=list(range(a.first,a.last+1))
 if a.photos:req=a.photos
 if a.sample or a.edges:req=sorted(set(f for j in range(len(plan))for f in (span(j) if a.edges else [sum(span(j))//2])))
 width,height=spec['width'],spec['height']
 file=lambda f:folder/f'{f:04}.png'
 need={f for f in req if not valid(file(f),neg['records'].get(str(f)),(width,height))}
 def persist():
  t=manifest.with_suffix('.pending')
  t.write_text(json.dumps(neg,indent=1,ensure_ascii=False));t.replace(manifest)
 print('Pending',len(need),spec,snapshot(),flush=True)
 persist();stamp=time.monotonic();before=len(need)
 # The parent scene of render_write can remain at the batch start even
 # as the render depsgraph advances. Use the verified, per-frame FCurves.
 from motiondata import curves
 optics={j:(curves(c),curves(c.data))for j,c in cameras.items()}
 def write(scene,*_):
  nonlocal stamp
  f=int(scene.frame_current);d=time.monotonic()-stamp
  j=next(k for k in range(len(plan))if span(k)[0]<=f<=span(k)[1])
  cam=scene.camera
  if cam!=cameras[j+1] or f not in need:
   print('Wrong camera/frame',f,cam,flush=True);os._exit(19)
  p=file(f)
  motion,glass=optics[j+1]
  row=dict(frame=f,shot=j+1,location=[motion['location',u].evaluate(f) for u in range(3)],
           focus=glass['dof.focus_distance',0].evaluate(f),lens_mm=glass['lens',0].evaluate(f),optics='camera action',
           seconds=round(d,3),sha256=hashfile(p),kernel=a.kernels if a.engine=='METAL'else 'cpu',threads=a.threads,**snapshot())
  if not valid(p,row,(width,height)):os._exit(25)
  with Image.open(p)as pic:
   pix=np.asarray(pic)
   row['tile']=a.tile;row['oidn']=a.oidn
   row['queue_share']=int(os.getenv('CYCLES_METAL_WORKING_SET_PERCENT','90')) if a.engine=='METAL'else None
   row['rgb']=list(np.round(pix.mean(axis=(0,1)),3))
   row['crushed']=float((pix.max(axis=2)<=2).mean())
   if row['crushed']>.7:print('Image issue',f,row,flush=True);os._exit(52)
  neg['records'][str(f)]=row;persist();need.remove(f)
  print('%4d  take %02d  %.2fs  %d MB  %d remaining  %s'%(f,j+1,d,row.get('footprint_mb',0),len(need),time.strftime('%X')),flush=True)
  if (folder/'HOLD').is_file() or shutil.disk_usage(folder).free<2.e9:os._exit(58)
  if row.get('pressure',0)>=4:os._exit(57)
  if a.limit>0 and before-len(need)>=a.limit and need:os._exit(59)
  if need:wait_for_view(halt=folder/'HOLD')
  if (folder/'HOLD').is_file():os._exit(58)
  stamp=time.monotonic()
 bpy.app.handlers.render_write.append(write)
 # Render each continuous range as an animation. The first frame establishes
 # all shader programs. Each following frame reuses their CPU and GPU state.
 while need:
  start=end=min(need)
  stop=next(span(j)[1]for j in range(len(plan))if span(j)[0]<=start<=span(j)[1])
  while end<stop and end+1 in need:end+=1
  s.frame_start=start;s.frame_end=end;s.frame_set(start)
  if end==start:
   s.render.filepath=str(file(start));bpy.ops.render.render(write_still=True,scene=s.name)
  else:
   s.render.filepath=str(folder)+'/'
   bpy.ops.render.render(animation=True,scene=s.name)
  assert start not in need and end not in need
 print('Ready',a.cut,len(req),'frames',flush=True)
if __name__=='__main__':main()

