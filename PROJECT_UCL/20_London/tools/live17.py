"""Render the new coverage independently of the original C8 negative.
A complete whole-frame negative may be stopped and resumed between frames.
No dependency on a compositor, renderer daemon, remote machine or tracker.
"""
from track17 import *
from pressure import wait_for_view,snapshot
from PIL import Image
import time,shutil
from c8render16 import backend

def paths(j,n,mode='print'):
 assert mode.isalnum()and 1<=n<=SPAN
 a=RUSHES/mode/f'{j:02d}'/('F%03d.png'%n)
 return a,a.with_suffix('.json')
def manifest(j,width,spp,bounce,metal,mode):
 assert not width%2
 h=2*round(GATE[1]*width/GATE[0]/2.)
 if mode=='print':
  assert width==GATE[0]and h==GATE[1]and spp>=12 and metal and bounce>=5
 record=read(report(j))
 assert sigs(j,record)
 return dict(shot=j,dimensions=[width,h],width=width,depth=16 if width>=1920 else 8,
       camera=sha(report(j)),volume=record['sha256'],mode=mode,code=sha(Path(__file__)),
       cycles=sha(D/'tools/cycles_budget.py'),spp=spp,bounce=bounce,seed=310+j,
       engine='CYCLES',backend='METAL'if metal else'CPU')
def sigs(j,record):
 return record['script']==inputs(j) and sha(file(j))==record['sha256']
def status(j,n,common):
 pic,tag=paths(j,n,common['mode'])
 if not pic.exists()or not tag.exists():return False
 try:
  data=read(tag)
  return data['state']==dict(common,frame=n)and data['sha256']==sha(pic)
 except (ValueError,KeyError,OSError):return False
def expose(s,j,n,width,spp,threads,bounce,metal,budget,mode,common=None,retain=False):
 import bpy
 if not common:
  assert not mode=='print'and mode.startswith('Test')
  common=dict(width=width,spp=spp,depth=8,mode=mode,shot=j,seed=310+j,
      dimensions=[width,2*round(GATE[1]*width/GATE[0]/2.)])
 pic,tag=paths(j,n,mode)
 pic.parent.mkdir(parents=True,exist_ok=True)
 temp=pic.with_suffix('.pending.png')
 assert shutil.disk_usage(D).free>3.7e9
 wait_for_view()
 s.frame_set(n)
 cam=geometry(j,n,lens(j))
 assert np.linalg.norm(np.array(s.camera.matrix_world.translation)-cam['eye'])<.000021
 assert np.linalg.norm(np.array(s.camera.matrix_world.to_3x3())-cam['basis'])<.000015
 c=s.cycles;r=s.render
 r.resolution_x,r.resolution_y=common['dimensions']
 assert s['Roll']==j and r.engine=='CYCLES'and r.resolution_percentage==100 and r.use_motion_blur
 r.image_settings.color_depth=str(common['depth'])
 r.threads_mode='FIXED';r.threads=threads;r.filepath=str(temp);r.use_persistent_data=retain
 c.samples=spp;c.device='GPU'if metal else'CPU'
 c.use_adaptive_sampling=spp>12;c.adaptive_min_samples=min(9,spp);c.adaptive_threshold=.038
 c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE'
 c.max_bounces=bounce;c.diffuse_bounces=min(4,bounce);c.glossy_bounces=min(4,bounce)
 c.transmission_bounces=min(7,bounce);c.transparent_max_bounces=16;c.sample_clamp_indirect=3.88
 c.seed=common['seed'];c.use_animated_seed=False;c.use_auto_tile=False
 if hasattr(c,'denoising_use_gpu'):c.denoising_use_gpu=False
 tic=time.monotonic()
 print('Take',j,'frame',n,'of',SPAN,common['dimensions'],spp,snapshot(),flush=True)
 assert 'FINISHED'in bpy.ops.render.render(write_still=True,scene=s.name)
 elapsed=round(time.monotonic()-tic,3)
 with temp.open('rb')as fd:
  head=fd.read(26);assert head[:4]==b'\x89PNG' and head[24:]==bytes([common['depth'],2])
 with Image.open(temp)as im:
  assert list(im.size)==common['dimensions']
  lum=np.array(im.convert('L'))
 pct=np.round(np.percentile(lum,[1.,5.,50.,95.,99.8]),3).tolist()
 dark=round(float((lum<4).mean()),6);clip=round(float((lum>252).mean()),6)
 print('Check',n,elapsed,'seconds',pct,dark,clip,flush=True)
 assert lum.std()>10 and pct[-1]>52 and clip<.076 and dark<.55
 result=dict(state=dict(common,frame=n),seconds=elapsed,eye=list(cam['eye']),mean=round(float(lum.mean()),5),
             levels=pct,dark=dark,light=clip,sha256=sha(temp),bytes=temp.stat().st_size,ram=snapshot(),budget=budget)
 temp.replace(pic);t=tag.with_suffix('.partial.json');save(t,result);t.replace(tag)


def main(a):
 import bpy,cycles_budget
 from finder16 import open_scene
 j=a.roll;mode=a.mode
 common=manifest(j,a.width,a.spp,a.bounce,a.metal,mode)
 frames=a.frames or (list(range(1,SPAN+1))if mode=='print'else [1,36,72])
 assert len(frames)==len(set(frames))
 need=[n for n in frames if not status(j,n,common)]
 if need:
  if a.check:raise AssertionError((j,mode,need[:7]))
  open_scene(file(j));backend(bpy,a);s=bpy.context.scene
  s.cycles.device='GPU'if a.metal else'CPU'
  budget=cycles_budget.configure(s)if a.metal else {}
  try:
   for i,n in enumerate(need):
    expose(s,j,n,a.width,a.spp,a.threads,a.bounce,a.metal,budget,mode,common,i+1<len(need))
  finally:
   s.render.use_persistent_data=False
   for cb in list(bpy.app.handlers.render_stats):
    if getattr(cb,'__module__','')=='cycles_budget':bpy.app.handlers.render_stats.remove(cb)
 data=[]
 for n in frames:
  assert status(j,n,common),n
  pic,tag=paths(j,n,mode);data.append(read(tag))
 print('Verified',SITES[j][2],mode,len(frames),'frames',round(sum(r['seconds']for r in data),2),'seconds')
 if len(frames)==SPAN:
  save(LOG/(mode+'-'+str(j)+'.json'),dict(common=common,images=[e['sha256']for e in data],levels=[e['mean']for e in data]),a.check)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('roll',type=int,choices=tuple(SITES))
 p.add_argument('--mode',choices=['pilot','print','screen'],default='pilot')
 p.add_argument('--frames',type=int,nargs='+');p.add_argument('--metal',action='store_true')
 p.add_argument('--width',type=int,default=760);p.add_argument('--spp',type=int,default=5)
 p.add_argument('--threads',type=int,default=1);p.add_argument('--bounce',type=int,default=5)
 p.add_argument('--check',action='store_true')
 main(p.parse_args())
