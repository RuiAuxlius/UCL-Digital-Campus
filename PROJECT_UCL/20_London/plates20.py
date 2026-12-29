"""Render Blender Cycles plates or true 360° panoramas from a packed studio scene. No edits to the source file."""
import time,sys,json,math,os,argparse,hashlib
from pathlib import Path
D=Path(__file__).resolve().parent;R=D.parent
sys.path[:0]=[str(D),str(D/'architecture'),str(R/'19_Campus'),str(R/'04_Scripts')]
parser=argparse.ArgumentParser()
parser.add_argument('--pair-bays',action='store_true',help='Carry exterior geonode banks with their surveyed shells in the shooting assembly')
parser.add_argument('--zone',help='Bounds index. Comma separated filmplate passes or a 6-coordinate box, colon separated.')
parser.add_argument('--print-limit',type=int,choices=(512,1024,2048,4096,8192),help='Cycles texture cache for the final stills')
parser.add_argument('--print-tile',type=int,default=0)
parser.add_argument('--scout',action='store_true',help='Cap textures at 1024 and reuse the Metal device code during inspection')
parser.add_argument('version');parser.add_argument('ids')
parser.add_argument('--width',type=int,default=840);parser.add_argument('--ratio',type=float,default=1.6);parser.add_argument('--spp',type=int,default=5)
parser.add_argument('--ev',type=float,default=0.);parser.add_argument('--weather',default='');parser.add_argument('--cpu',action='store_true')
parser.add_argument('--clip',type=float,default=0);parser.add_argument('--pano',action='store_true');parser.add_argument('--plain',action='store_true')
parser.add_argument('--style',default='');parser.add_argument('--tag',default='');parser.add_argument('--folder',default='proofs')
parser.add_argument('--isolate',action='store_true');parser.add_argument('--radius',type=float,default=0.);parser.add_argument('--guard',type=float,default=36.)
parser.add_argument('--frame',type=int,default=1);parser.add_argument('--quality',type=int,default=1);parser.add_argument('--resume',action='store_true')
parser.add_argument('--with-script',default='');parser.add_argument('--bevel',type=float,default=.03)
parser.add_argument('--blossom',action=argparse.BooleanOptionalAction,default=None,help="Override Japanese Garden sakura. The spring preset already shows the blossom.")
a=parser.parse_args()
import bpy
from mathutils import Vector
def start():
 path=R/'10_Master_Scenes'/(a.version+'.blend')
 if not path.exists():path=D/'tests'/(a.version+'.blend')
 if a.zone:
  import film_shelf,filmplate
  boxes=[tuple(map(float,x.split(':')))if ':'in x else filmplate.ROOMS[int(x)]for x in a.zone.split(',')]
  views=[int(x)for x in a.ids.split(',') if x.isdecimal()]
  s=film_shelf.build(path,boxes,views,a.pair_bays,aerial=getattr(a,"flight",False))
 else:
  bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
  s=bpy.context.scene
 if a.pair_bays:s['Paired apertures']=2
 if not a.cpu:
  opts=bpy.context.preferences.addons['cycles'].preferences
  opts.compute_device_type='METAL';opts.refresh_devices()
  if a.scout or a.print_limit:opts.kernel_optimization_level='OFF';opts.metalrt='OFF'
  for d in opts.devices:d.use=d.type=='METAL'
  if not any(d.use for d in opts.devices):a.cpu=True
 s.render.engine='CYCLES';s.cycles.device='CPU' if a.cpu else 'GPU'
 s.render.use_persistent_data=True;s.render.threads_mode='FIXED';s.render.threads=6
 s.render.resolution_x=a.width;s.render.resolution_y=round(a.width/(2 if a.pano else a.ratio));s.render.resolution_percentage=100
 s.cycles.samples=a.spp;s.cycles.max_bounces=[2,4,7,9][a.quality];s.cycles.diffuse_bounces=[1,2,3,5][a.quality];s.cycles.glossy_bounces=[1,2,3,4][a.quality]
 s.cycles.transparent_max_bounces=14;s.cycles.use_denoising=True;s.cycles.sample_clamp_indirect=4.8
 s.cycles.use_adaptive_sampling=a.spp>=10;s.cycles.adaptive_threshold=.042 if a.quality>=2 else .072
 s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.compression=20
 s.render.image_settings.color_depth='8'
 if a.print_limit:
  s.render.use_simplify=True;s.render.simplify_subdivision_render=6
  s.cycles.texture_limit_render=str(a.print_limit)
  s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL'
  s.cycles.denoising_prefilter='ACCURATE';s.cycles.seed=3819
  if hasattr(s.cycles,'denoising_use_gpu'):s.cycles.denoising_use_gpu=False
  if a.print_tile:
   if hasattr(s.cycles,'use_auto_tile'):s.cycles.use_auto_tile=True
   s.cycles.tile_size=a.print_tile
  s.render.use_persistent_data=False
  print('Photographic print',a.print_limit,a.print_tile,time.strftime('%X'),flush=True)
 if a.scout:
  s.render.use_simplify=True;s.render.simplify_subdivision_render=6
  s.cycles.texture_limit_render='1024'
  if hasattr(s.cycles,'denoising_use_gpu'):s.cycles.denoising_use_gpu=False
  print('Inspection textures 1024',time.strftime('%X'),flush=True)
 for ob in bpy.data.objects:
  for m in ob.modifiers:
   if m.type=='BEVEL'and m.width<a.bevel:m.show_render=False
 if a.weather:
  import weather
  if s.get('London image'):
   import optics
   optics.london_seasons(weather.PRESETS)
  weather.tex=lambda name:bpy.data.images[name]
  lamps={l.name:l.energy for l in bpy.data.lights if l.get('interior_watts') is not None or l.get('practical')}
  weather.apply(s,a.weather)
  for k,v in lamps.items():bpy.data.lights[k].energy=v
  if s.get('London image'):
   import optics
   optics.on_load(s)
 if a.blossom is not None:
  import optics
  optics.flower(s,a.blossom)
 if a.with_script:
  import importlib
  for name in a.with_script.split(','):importlib.import_module(name).on_load(s)
 if a.plain:
  for col in bpy.data.collections:
   if col.name.startswith(('10 Life','42 London life','43 Moving','44 Public','65 April / Recess')):col.hide_render=True
 if a.style:s.view_settings.look=a.style
 s.frame_set(a.frame)
 return s
def run():
 s=start()
 from tools.cycles_budget import configure as limit_rays
 budget=limit_rays(s)
 folder=D/a.folder;folder.mkdir(exist_ok=True,parents=True)
 ev=s.view_settings.exposure
 if a.radius>0:
  from framing import Visibility
  scope=Visibility(s,(a.frame,a.frame))
  if a.isolate:
   cameras=[next(o for o in s.objects if o.type=='CAMERA'and o.name.startswith('CAM %02d ·'%int(x))) for x in a.ids.split(',')]
   mask=scope.visit(cameras[0],a.radius,a.guard,a.pano)
   for other in cameras[1:]:mask|=scope.visit(other,a.radius,a.guard,a.pano)
   scope.isolate(mask)
 def render(i):
  mark=time.monotonic();c=next(o for o in s.objects if o.type=='CAMERA'and o.name.startswith('CAM %02d ·'%i))
  s.camera=c
  if a.pano:
   c.data.type='PANO';c.data.panorama_type='EQUIRECTANGULAR';c.data.shift_y=c.data.shift_x=0.;c.data.dof.use_dof=False
   c.rotation_euler=(math.pi/2,0,c.rotation_euler.z)
  if a.clip:c.data.clip_end=a.clip
  if a.radius>0 and not a.isolate:scope.set(scope.visit(c,a.radius,a.guard,a.pano))
  s.view_settings.exposure=ev+a.ev+float(c.get('ev',0))
  dest=folder/f'{a.version}_{i:03d}{a.tag}.png'
  if a.resume and dest.is_file():return
  # A street can take minutes to assemble after the scheduler's first
  # check. Do not send a 4K GPU pass to Cycles over a live campus window.
  if a.print_limit:
   from tools.pressure import wait_for_view
   wait_for_view()
  s.render.filepath=str(dest);bpy.ops.render.render(write_still=True)
  row=dict(file=str(dest.relative_to(D)),version=a.version,camera=i,position=list(c.location),rotation=list(c.rotation_euler),lens=c.data.lens,
     camera_type=c.data.type,samples=a.spp,width=s.render.resolution_x,height=s.render.resolution_y,weather=s.get('Weather'),frame=a.frame,
     engine='Cycles',device=s.cycles.device,exposure=s.view_settings.exposure,zone=a.zone,texture_limit=a.print_limit or (1024 if a.scout else None),tile=a.print_tile,bevel_floor=a.bevel,time_s=round(time.monotonic()-mark,3),quality=a.quality,radius=a.radius,guard=a.guard)
  if budget:row['queue']=dict(budget)
  with (D/'logs'/'plates.jsonl').open('a')as f:f.write(json.dumps(row,ensure_ascii=False)+'\n')
  print('FINISHED',dest.name,row['time_s'],flush=True)
 for i in a.ids.split(','):render(int(i))
if __name__=='__main__':run()
