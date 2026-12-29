"""Re-render the oblique JBR sightline. Image content comes from Blender."""
import bpy
from arcade16 import *
from letterpress16 import sha,read,L,save
from cases16 import FILES,NAMES
from finder16 import open_scene
from PIL import Image
from pressure import snapshot,wait_for_view
import time,argparse
def render(opt):
 real=opt.width==3840
 folder=D/('proofs/Halls/Arcade'if real else'tests/Arcade16')
 folder.mkdir(parents=True,exist_ok=True)
 j=source();base=D/'tests/C8/Arcade/Before'
 if opt.old:
  rec=base/'Case2.json';p=base/(NAMES[1]+'.blend')
 else:
  rec=L.parent/'Case2.json';p=FILES/(NAMES[1]+'.blend')
 if real:assert opt.metal and opt.spp>=24 and not opt.old
 pic=folder/('Arcade 2804.png'if real else opt.label+'.png')
 spec=dict(camera=2804,spp=opt.spp,bounce=opt.bounce,ev=opt.ev,metal=opt.metal,dimensions=[opt.width,round(opt.width*2/3)],
  model=sha(p),source=sha(rec),control=sha(PLAN),script=sha(Path(__file__)),anchor=opt.old)
 assert read(rec)['sha256']==spec['model']
 if opt.check:
  r=read(pic.with_suffix('.json'));assert r['spec']==spec and r['sha256']==sha(pic)
  print('Verified',pic.name,r['spec']['dimensions'],r['mean']);return
 open_scene(p);s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
 if opt.old:
  cam=camera(j);s.collection.objects.link(cam)
 else:
  cam=bpy.data.objects[GATE];assert check(s)==read(rec)['cases']['interior']
 s.camera=cam
 s.view_layers[0].update()
 eye=cam.matrix_world.translation
 dir=-cam.matrix_world.col[2].xyz
 hit,x,n,f,target,_=s.ray_cast(dg,eye,dir,distance=90.)
 nearest=round((x-eye).length,4)if hit else 90.
 assert nearest>.4
 print('Sightline',cam.name,nearest, target.name if hit else 'sky',flush=True)
 r=s.render;c=s.cycles
 if opt.metal:
  from c8render16 import backend
  backend(bpy,opt)
 r.resolution_x,r.resolution_y=spec['dimensions'];r.resolution_percentage=100
 r.image_settings.file_format='PNG';r.image_settings.color_depth='16';r.image_settings.color_mode='RGB';r.image_settings.compression=18
 r.threads_mode='FIXED';r.threads=opt.threads
 c.device='GPU'if opt.metal else'CPU';c.samples=opt.spp;c.max_bounces=opt.bounce;c.transparent_max_bounces=12
 c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE'
 c.use_adaptive_sampling=real;c.adaptive_threshold=.032;c.adaptive_min_samples=10
 c.sample_clamp_indirect=4.1;c.use_auto_tile=real;c.tile_size=1024
 if hasattr(c,'denoising_use_gpu'):c.denoising_use_gpu=False
 if opt.metal:
  import cycles_budget
  budget=cycles_budget.configure(s)
 else:budget={}
 r.use_motion_blur=False;r.use_persistent_data=False
 s.view_settings.exposure=opt.ev
 r.filepath=str(pic)
 wait_for_view();start=time.monotonic()
 assert 'FINISHED'in bpy.ops.render.render(write_still=True,scene=s.name)
 dt=round(time.monotonic()-start,3)
 with Image.open(pic)as image:
  assert list(image.size)==spec['dimensions']
  p=np.array(image.convert('L'))
 assert p.std()>10 and 30<p.mean()<235
 print(pic.name,p.shape,round(p.mean(),3),np.percentile(p,[1,50,99]),snapshot(),dt,flush=True)
 record=dict(spec=spec,engine='CYCLES',version=bpy.app.version_string,depth=16,budget=budget,distance=nearest,elapsed=dt,
   mean=round(float(p.mean()),4),std=round(float(p.std()),4),sha256=sha(pic))
 save(pic.with_suffix('.json'),record)
if __name__=='__main__':
 a=argparse.ArgumentParser()
 for flag in ('metal','old','check'):a.add_argument('--'+flag,action='store_true')
 a.add_argument('--ev',type=float,default=.10)
 a.add_argument('--label',default='New')
 for k,v in [('threads',2),('spp',4),('width',768),('bounce',6)]:a.add_argument('--'+k,type=int,default=v)
 render(a.parse_args())
