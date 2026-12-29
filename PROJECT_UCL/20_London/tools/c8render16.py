"""Render indivisible C8 exposures with Cycles on CPU or Metal.
Work at one site per invocation to release the dependency graph. The resume
check includes camera motion, input blend file, sampling and actual PNG.
"""
from seats16 import *
from pressure import wait_for_view,snapshot
import cycles_budget,argparse,time,os
from PIL import Image
import shutil
ROOT=T/'cycles'
def settings(o):
 assert o.width%2==0
 h=round(PLATE[1]*o.width/PLATE[0]/2)*2
 if o.mode=='print':
  assert o.metal and o.width==PLATE[0]and h==PLATE[1]and o.spp>=8
 return dict(dimensions=[o.width,h],spp=o.spp,bounces=o.bounce,backend='METAL'if o.metal else'CPU',
     index=sha(Path(__file__)),engine='CYCLES',depth=16 if o.width>=1920 else 8,
     denoise='OPENIMAGEDENOISE',mode=o.mode,seed=19+o.shot,shot=o.shot)
def nameplate(o,frame):
 q=ROOT/o.mode/f'{o.shot:02d}'/f'F{frame:03d}.png'
 return q,q.with_suffix('.json')
def bind(o):
 report,file=entry(group(o.shot));rec=read(report)
 assert sha(file)==rec['sha256']and rec['study']==sha(H/'Finder16.json')
 return file,dict(**settings(o),volume=sha(report),scene=rec['sha256'])
def audit(pic,meta,definition):
 if not pic.exists()or not meta.exists():return False
 q=read(meta)
 return q['state']==definition and q['sha256']==sha(pic)
def backend(bpy,o):
 if o.metal:
  p=bpy.context.preferences.addons['cycles'].preferences
  p.compute_device_type='METAL';p.refresh_devices();p.kernel_optimization_level='OFF'
  if hasattr(p,'metalrt'):p.metalrt='OFF'
  for d in p.devices:d.use=(d.type=='METAL')
  assert any(d.use for d in p.devices)
  print('Using',[(d.name,d.type)for d in p.devices if d.use],flush=True)
def render(o,frames,opened):
 file,state=bind(o)
 need=[]
 for f in frames:
  q,r=nameplate(o,f)
  assert 0<f<=PART
  if not audit(q,r,dict(**state,frame=f)):need.append(f)
 if not need:
  print('Checked exposures',name(o.shot),len(frames),state['mode'],flush=True)
  return
 if o.check:raise ValueError((o.shot,'missing or out of date',need[:8]))
 import bpy
 from finder16 import open_scene
 if file not in opened:
  open_scene(file)
  backend(bpy,o)
  opened.clear();opened.add(file)
 s=bpy.data.scenes[name(o.shot)]
 bpy.context.window.scene=s
 r=s.render;c=s.cycles
 r.resolution_x,r.resolution_y=state['dimensions']
 assert r.engine=='CYCLES' and r.resolution_percentage==100 and s.camera['C8']==o.shot
 assert r.use_motion_blur and abs(r.motion_blur_shutter-.422)<1.e-5
 r.threads_mode='FIXED';r.threads=o.threads
 r.image_settings.color_depth=str(state['depth'])
 assert r.image_settings.color_mode=='RGB'and r.image_settings.file_format=='PNG'
 c.samples=o.spp;c.device='GPU'if o.metal else 'CPU'
 c.use_denoising=True;c.denoiser=state['denoise']
 c.use_adaptive_sampling=o.spp>12;c.adaptive_threshold=.038
 c.adaptive_min_samples=min(o.spp,9)
 c.max_bounces=o.bounce
 c.diffuse_bounces=min(4,o.bounce);c.glossy_bounces=min(4,o.bounce)
 c.transmission_bounces=min(7,o.bounce);c.transparent_max_bounces=14
 c.sample_clamp_indirect=3.88
 c.seed=state['seed'];c.use_animated_seed=False
 c.use_auto_tile=bool(o.tile)
 if o.tile:c.tile_size=o.tile
 if hasattr(c,'denoising_use_gpu'):c.denoising_use_gpu=False
 budget=cycles_budget.configure(s)if o.metal else {}
 try:
  for num,f in enumerate(need):
   pic,meta=nameplate(o,f)
   pic.parent.mkdir(parents=True,exist_ok=True)
   temp=pic.with_suffix('.pending.png')
   assert shutil.disk_usage(D).free>3.7e9,'Keep space for the working set'
   wait_for_view()
   r.use_persistent_data=num+1<len(need)
   s.frame_set(f)
   eye=np.array(s.camera.matrix_world.translation);cam=pose(drawings(),o.shot,f,s.camera['Centre'])
   assert np.linalg.norm(eye-cam['eye'])<.000021
   assert np.linalg.norm(np.array(s.camera.matrix_world.to_3x3())-cam['basis'])<.000015
   r.filepath=str(temp)
   before=time.monotonic()
   print('Exposure',name(o.shot),f,dict(exposure=round(s.view_settings.exposure,3),spp=c.samples,width=r.resolution_x),snapshot(),flush=True)
   assert 'FINISHED'in bpy.ops.render.render(write_still=True,scene=s.name)
   dt=round(time.monotonic()-before,3)
   with temp.open('rb')as fp:
    raw=fp.read(26)
    assert raw[:4]==b'\x89PNG' and raw[24]==state['depth'] and raw[25]==2
   with Image.open(temp)as photo:
    assert list(photo.size)==state['dimensions']
    lum=np.asarray(photo.convert('L'))
   levels=np.percentile(lum,[1,25,50,75,99])
   assert lum.std()>6. and levels[4]>20
   rec=dict(state=dict(**state,frame=f),seconds=dt,mean=round(float(lum.mean()),4),
        levels=levels.round(2).tolist(),dark=round(float((lum<4).mean()),6),light=round(float((lum>252).mean()),6),
        sha256=sha(temp),bytes=temp.stat().st_size,ram=snapshot(),budget=budget,
        exposure=round(s.view_settings.exposure,6),version=bpy.app.version_string,eye=eye.tolist())
   temp.replace(pic);tmp=meta.with_suffix('.pending.json');save(tmp,rec);tmp.replace(meta)
   print('C8',o.shot,f,'time',dt,'mean',rec['mean'],'black',rec['dark'],'white',rec['light'],rec['ram'],flush=True)
   del lum
 finally:
  for func in list(bpy.app.handlers.render_stats):
   if getattr(func,'__module__','')=='cycles_budget':bpy.app.handlers.render_stats.remove(func)
  r.use_persistent_data=False
if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('shots',nargs='+',type=int,choices=tuple(SET))
 p.add_argument('--frames',nargs='+',type=int)
 p.add_argument('--width',type=int,default=640);p.add_argument('--spp',type=int,default=4)
 p.add_argument('--tile',type=int,default=0)
 p.add_argument('--bounce',type=int,default=6);p.add_argument('--threads',type=int,default=2)
 p.add_argument('--mode',default='probe',choices=['probe','motion','trial','print','pilot','light'])
 p.add_argument('--metal',action='store_true');p.add_argument('--check',action='store_true')
 o=p.parse_args()
 frames=o.frames or (list(range(1,PART+1))if o.mode=='print'else[37])
 opened=set()
 for k in o.shots:
  o.shot=k;render(o,frames,opened)

