"""Horseshoe plate. Cycles only. No reprojection of the photograph."""
from house16 import *
from PIL import Image
import time
import cycles_budget
def draw(opt):
 file=WORK if opt.pending else OUT
 real=opt.width==3840
 out=D/('proofs/Halls/Horseshoe'if real else 'tests/Curvature')
 out.mkdir(exist_ok=True,parents=True)
 path=out/(opt.file+'.png')
 log=path.with_suffix('.json')
 spec=dict(blend=sha(file),engine='CYCLES',width=opt.width,samples=opt.spp,bounces=opt.bounce,
   exposure=opt.ev,render='METAL'if opt.metal else'CPU',code=sha(Path(__file__)),photo=sha(PHOTO))
 if real:
  assert not opt.pending and spec['blend']==read(RECORD)['sha256'] and opt.spp>=24
 if opt.check:
  row=read(log);assert row['spec']==spec and sha(path)==row['sha256']
  print('Verified',path.name,row['dimensions'],row['mean']);return
 open_scene(file)
 s=bpy.context.scene;r=s.render;c=s.cycles
 proof=check_ray(s,read(PHOTO))
 if opt.metal:
  from c8render16 import backend
  backend(bpy,opt)
 r.engine='CYCLES';r.use_persistent_data=False
 s.view_settings.exposure+=opt.ev
 r.resolution_x=opt.width;r.resolution_y=round(opt.width*933/1400)
 r.resolution_percentage=100
 r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.color_depth='16'
 r.image_settings.compression=21
 r.threads_mode='FIXED';r.threads=opt.threads
 r.filepath=str(path)
 c.samples=opt.spp;c.device='GPU'if opt.metal else'CPU'
 c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.use_animated_seed=False
 c.max_bounces=opt.bounce;c.transparent_max_bounces=12
 c.use_adaptive_sampling=opt.spp>12;c.adaptive_threshold=.031
 c.sample_clamp_indirect=4.13
 c.use_auto_tile=real;c.tile_size=1024
 if hasattr(c,'denoising_use_gpu'):c.denoising_use_gpu=False
 budget=cycles_budget.configure(s)if opt.metal else {}
 wait_for_view()
 start=time.monotonic()
 assert 'FINISHED'in bpy.ops.render.render(write_still=True,scene=s.name)
 p=np.asarray(Image.open(path).convert('L'))
 print('Rendered 2807',p.shape,p.mean(),p.std(),snapshot(),flush=True)
 assert p.std()>7 and p.mean()>10 and p.mean()<240
 record=dict(spec=spec,dimensions=[r.resolution_x,r.resolution_y],gate=proof,exposure=s.view_settings.exposure,
   elapsed=round(time.monotonic()-start,3),mean=round(float(p.mean()),5),std=round(float(p.std()),5),
   sha256=sha(path),budget=budget,bytes=path.stat().st_size,depth=16)
 save(log,record)
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for flag in ('pending','metal','check'):p.add_argument('--'+flag,action='store_true')
 p.add_argument('--file',default='Horseshoe 2807')
 for k,v in [('width',768),('spp',4),('threads',2),('bounce',7)]:p.add_argument('--'+k,type=int,default=v)
 p.add_argument('--ev',type=float,default=0.)
 draw(p.parse_args())
