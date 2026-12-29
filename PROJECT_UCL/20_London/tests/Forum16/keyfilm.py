import sys
from pathlib import Path
sys.path.insert(0,str(Path('tools').resolve()))
from firstlight16 import *
import boulevard16 as bd
from seats16 import entry,name
from finishes16 import bs
from mathutils import Vector
def sky(s):
 grad=next(n for n in s.world.node_tree.nodes if n.type=='VALTORGB').color_ramp
 for e,rgb in zip(grad.elements,[(.938,1.176,1.534),(.326,.693,1.478),(.092,.326,.877),(.047,.178,.583)]):e.color=(*rgb,1.)
def fit(scenes,key):
 bd.add(scenes)
 g=panes()
 for m in bpy.data.materials:
  if m.name not in g:continue
  p=bs(m)
  print('Glass',m.name,[round(p.inputs[x].default_value,3)for x in ('Transmission Weight','Roughness','Metallic','Specular IOR Level')],flush=True)
  p.inputs['Roughness'].default_value=.039
  p.inputs['Coat Roughness'].default_value=.012
  p.inputs['Coat IOR'].default_value=1.785
 for n,s in enumerate(scenes):
  sky(s)
  a=tune(s,key);s.view_settings.exposure=[-1.537,-.146,-.873][n]
 return g
def work():
 report,f=entry(1)
 open_scene(f);g=list(sorted(bpy.data.scenes,key=lambda s:s.name))
 fit(g,'Ripple')
 for j,s in enumerate(g,1):
  bpy.context.window.scene=s
  s.frame_set(36)
  c=s.cycles;r=s.render
  r.resolution_x=924;r.resolution_y=388;r.resolution_percentage=100
  r.threads_mode='FIXED';r.threads=2
  r.image_settings.file_format='PNG';r.image_settings.color_depth='8';r.image_settings.color_mode='RGB';r.image_settings.compression=18
  r.use_persistent_data=False
  c.device='CPU';c.samples=5;c.max_bounces=6;c.transparent_max_bounces=14
  c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE'
  c.seed=19+j;c.use_animated_seed=False;c.use_adaptive_sampling=False
  c.sample_clamp_indirect=3.88;c.use_auto_tile=False
  if hasattr(c,'denoising_use_gpu'):c.denoising_use_gpu=False
  p=Q/f'SunShot{j}.png';r.filepath=str(p)
  wait_for_view();t=time.monotonic()
  assert 'FINISHED'in bpy.ops.render.render(write_still=True,scene=s.name)
  with Image.open(p)as im:lum=np.array(im.convert('L'))
  print(p.name,round(time.monotonic()-t),np.percentile(lum,[1,25,50,75,99]),round(lum.mean(),2),np.mean(lum>250),snapshot(),flush=True)
if __name__=='__main__':work()
