"""Render the same 4:3 camera through both public landing variants."""
from entrance import *
from pressure import wait_for_view
import argparse,time
if __name__=='__main__':
 a=argparse.ArgumentParser()
 a.add_argument('--width',type=int,default=960)
 a.add_argument('--spp',type=int,default=9)
 a.add_argument('--one',type=int,choices=[1,2])
 a.add_argument('--out',type=Path,default=D/'proofs/WalkingIn/Bedford')
 a.add_argument('--ev',type=float,default=-.22)
 args=a.parse_args();assert args.width%4==0
 folder=args.out.resolve();folder.mkdir(exist_ok=True,parents=True)
 assert digest(OUT)==load(D/'logs/BedfordLanding.json')['sha256']
 wait_for_view()
 bpy.ops.wm.open_mainfile(filepath=str(OUT),load_ui=False,use_scripts=False)
 p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='METAL';p.refresh_devices();p.kernel_optimization_level='OFF'
 if hasattr(p,'metalrt'):p.metalrt='OFF'
 for d in p.devices:d.use=d.type=='METAL'
 for idx,tag in enumerate((active,original),1):
  if args.one and args.one!=idx:continue
  wait_for_view()
  start=time.monotonic()
  s=bpy.data.scenes[tag];s.cycles.device='GPU'if any(d.use for d in p.devices)else'CPU'
  s.cycles.samples=args.spp;s.cycles.use_adaptive_sampling=args.spp>16
  s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.use_denoising=True;s.cycles.max_bounces=5
  if hasattr(s.cycles,'denoising_use_gpu'):s.cycles.denoising_use_gpu=False
  s.render.threads_mode='FIXED';s.render.threads=3
  s.view_settings.exposure=args.ev
  r=s.render;r.resolution_percentage=100;r.resolution_x=args.width;r.resolution_y=args.width*3//4
  r.image_settings.file_format='PNG';r.image_settings.color_depth='16'
  file=folder/('Bedford-%d.png'%idx);q=file.with_suffix('.pending.png')
  r.filepath=str(q)
  assert 'FINISHED'in bpy.ops.render.render(write_still=True,scene=s.name)
  from PIL import Image
  with Image.open(q)as im:
   assert im.size==(r.resolution_x,r.resolution_y)
   ar=np.asarray(im.convert('L'));assert 35<ar.mean()<225 and ar.std()>21
  q.replace(file)
  info=dict(model=digest(OUT),image=digest(file),scene=tag,camera=s.camera.name,matrix=[list(w)for w in s.camera.matrix_world],
   lens=s.camera.data.lens,width=r.resolution_x,height=r.resolution_y,ev=args.ev,spp=args.spp,sec=time.monotonic()-start)
  file.with_suffix('.json').write_text(json.dumps(info,ensure_ascii=False,indent=1)+'\n')
  print('Rendered',idx,int(info['sec']),ar.mean(),ar.std(),flush=True)

