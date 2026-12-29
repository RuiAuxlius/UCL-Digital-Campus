"""Render selected stills through path-traced light transport on the small model.
Run after tools/inside14.py or tools/inside15.py (--edition 15). No work is saved into either input blend file.
"""
from pathlib import Path
import sys,json,time,argparse,hashlib
from pressure import reserve_check,wait_for_view,snapshot
D=Path(__file__).resolve().parents[1]
W=D.parent/'17_Exports/London/Workshop'
def digest(path):
 with path.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
 a=argparse.ArgumentParser()
 a.add_argument('views',type=int,nargs='+')
 a.add_argument('--edition',type=int,choices=[14,15,16],default=14)
 a.add_argument('--width',type=int,default=1024)
 a.add_argument('--ev',type=float,default=0.)
 a.add_argument('--iron',type=float,default=None,help='Malet iron gates, 0 closed to 1 open')
 a.add_argument('--gate',type=float,default=None,help='South Gate leaves, 0 closed to 1 open (study 15)')
 a.add_argument('--stops',type=str,default='{}')
 a.add_argument('--spp',type=int,default=6)
 a.add_argument('--sample-min',type=int,default=6)
 a.add_argument('--metal',action='store_true')
 a.add_argument('--out',type=Path,default=D/'tests/Portfolios')
 a.add_argument('--bounce',type=int,default=6)
 a.add_argument('--lights',type=float,default=1.)
 a.add_argument('--sky',type=float,default=1.)
 a.add_argument('--threads',type=int,default=4)
 a.add_argument('--tile',type=int,default=0,help='Cycles film tiles in pixels')
 a.add_argument('--frame',type=int,default=1)
 a.add_argument('--resume',action='store_true')
 a.add_argument('--finder',action='store_true',help='Original source framing in Viewfinder.blend (edition 16)')
 a.add_argument('--plain',action='store_true',help='Compare at matching optics, before local edits')
 a.add_argument('--volume',type=int,choices=(1,2,3),help='Load one of the three lighter, independently verified camera volumes')
 opt=a.parse_args()
 assert opt.spp>0 and opt.width%16==0
 label='Walking In' if opt.edition==14 else 'Three Halls' if opt.edition==16 else 'Between Two Gates'
 if opt.finder:
  assert opt.edition==16
  label='Viewfinder'
 F=W/(label+'.blend')
 log=D/'logs'/('Halls16/Finder16.json'if opt.finder else 'Inside%d.json'%opt.edition)
 code=digest(F);assert code==json.loads(log.read_text())['sha256']
 assert not opt.plain or opt.finder
 if opt.volume:
  assert opt.finder and not opt.plain
  book=json.loads((D/'logs/Halls16'/('Case%d.json'%opt.volume)).read_text())
  assert book['viewfinder']==code
  F=W/'Viewfinder'/(book['name']+'.blend')
  assert digest(F)==book['sha256'] and set(opt.views)<={p['id']for p in book['lenses']}
 out=opt.out.resolve();out.mkdir(parents=True,exist_ok=True)
 wait_for_view()
 import bpy
 if opt.plain:
  import finder16 as vf
  if len(opt.views)==1:vf.compare_one(opt.views[0])
  else:vf.make({i['id']:i for i in vf.data(vf.DOC)['plates']},plain=True)
  code=digest(vf.SRC)
 else:bpy.ops.wm.open_mainfile(filepath=str(F),use_scripts=False,load_ui=False)
 if opt.metal:
  p=bpy.context.preferences.addons['cycles'].preferences
  p.compute_device_type='METAL';p.refresh_devices();p.kernel_optimization_level='OFF'
  if hasattr(p,'metalrt'):p.metalrt='OFF'
  for d in p.devices:d.use=(d.type=='METAL')
  assert any(d.use for d in p.devices)
  print('GPU',[d.name for d in p.devices if d.use],flush=True)
 scenes={o['View number']:(s,o)for s in bpy.data.scenes for o in s.objects if o.type=='CAMERA'}
 off={s.name:s.view_settings.exposure for s in bpy.data.scenes}
 for s in bpy.data.scenes:
  bg=s.world.node_tree.nodes.get('Background');bg.inputs['Strength'].default_value*=opt.sky
 for ld in bpy.data.lights:
  if ld.type=='AREA':ld.energy*=opt.lights
 for j,id in enumerate(opt.views):
  s,o=scenes[id];dt=time.monotonic()
  wait_for_view()
  fname=out/('%s %04d.png'%(label,id))
  meta=fname.with_suffix('.json')
  w,h=o.get('Plate width',3840),o.get('Plate height',2160)
  scale=opt.width/max(w,h)
  base=dict(study=code,camera=id,name=o.name,scene=s.name,frame=opt.frame,engine='CYCLES',width=round(w*scale),height=round(h*scale),
   samples=opt.spp,exposure=round((float(o.get('Print EV',off[s.name])) if opt.edition>=15 else off[s.name])+opt.ev+json.loads(opt.stops).get(str(id),0),4),max_bounces=opt.bounce,lamps=opt.lights,sky=opt.sky)
  if opt.finder:
   base.update(lenses=digest(D/'logs/Halls16/Resections.json'),local_update=not opt.plain)
  if opt.volume:base['volume']=book['sha256']
  if opt.edition==15:base['iron']=o.get('Iron pose',1.) if opt.iron is None else opt.iron
  if opt.edition==15:base['gate']=o.get('Gate pose',1.) if opt.gate is None else opt.gate
  if opt.resume and meta.exists() and fname.exists():
   prev=json.loads(meta.read_text())
   if all(prev.get(k)==v for k,v in base.items()) and digest(fname)==prev['sha256']:continue
  print('EXPOSE',base,snapshot(),flush=True)
  s.camera=o;s.frame_set(opt.frame)
  if opt.edition==15:
   import leaf_motion15
   leaf_motion15.set_phase(s,base['gate'])
   leaf_motion15.set_iron_phase(s,base['iron'])
  r=s.render;r.engine='CYCLES';r.threads_mode='FIXED';r.threads=opt.threads
  r.use_persistent_data=j+1<len(opt.views)and scenes[opt.views[j+1]][0]==s
  s.cycles.samples=opt.spp;s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE'
  if hasattr(s.cycles,'denoising_use_gpu'):s.cycles.denoising_use_gpu=False
  s.cycles.max_bounces=opt.bounce;s.cycles.use_adaptive_sampling=opt.spp>12
  s.cycles.adaptive_min_samples=min(opt.sample_min,opt.spp)
  s.cycles.sample_clamp_indirect=4.5;s.cycles.adaptive_threshold=.037
  s.cycles.device='GPU'if opt.metal else 'CPU'
  if opt.tile:
   s.cycles.use_auto_tile=True;s.cycles.tile_size=opt.tile
  if opt.metal:
   import cycles_budget
   budget=cycles_budget.configure(s)
  r.resolution_percentage=100;r.resolution_x=base['width'];r.resolution_y=base['height']
  s.view_settings.exposure=base['exposure']
  r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB'
  r.image_settings.color_depth='16' if opt.width>=2560 else '8'
  r.image_settings.compression=22
  temp=fname.with_suffix('.pending.png');r.filepath=str(temp)
  assert 'FINISHED'in bpy.ops.render.render(write_still=True,scene=s.name)
  if opt.metal:
   base['budget']=budget
   for h in list(bpy.app.handlers.render_stats):
    if getattr(h,'__module__','')=='cycles_budget':bpy.app.handlers.render_stats.remove(h)
  from PIL import Image
  import numpy as np
  with Image.open(temp)as im:
   assert im.size==(r.resolution_x,r.resolution_y)
   im.thumbnail((720,405));p=np.array(im.convert('L'))
  assert p.std()>7 and p.mean()>3 and p.mean()<249
  temp.replace(fname)
  base.update(sha256=digest(fname),elapsed=round(time.monotonic()-dt,2),avg=round(float(p.mean()),2),
    percentiles=np.percentile(p,[1,10,50,90,99]).tolist(),clipped=round(float((p>=254).mean()),4),shadow=round(float((p<5).mean()),4))
  meta.write_text(json.dumps(base,ensure_ascii=False,indent=1)+'\n')
  print('WRITTEN',id,base['elapsed'],'s',base['avg'],base['percentiles'],base['clipped'],snapshot(),flush=True)
if __name__=='__main__':main()
