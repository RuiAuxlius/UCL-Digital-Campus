"""Optional solar studies of 2702 with the same calibrated lens and geometry.
Only the sky, light powers, soft solar disk, and the spectral throughput of
straight shadows at clear panes can change in this version.
"""
from daymark16 import *
from PIL import Image
from pressure import wait_for_view
# day of year in a common year, UTC minute, key energy, colour, sky scale,
# exposure in stops. Nominal values for photography, not calibrated irradiance.
STUDIES={
 'Ripple':(172,712,69.,(1.,.928,.834),2.77,-.281),
 'Vesper':(172,722,56.,(1.,.929,.849),2.42,-.175),
 'Lecture':(172,707,75.,(1.,.943,.851),3.12,-.295),
 'Pavement':(172,715,10.,(1.,.911,.784),1.11,-.42),
 'Market':(172,545,12.4,(1.,.887,.714),1.318,-.791),
 'Face':(172,473,17.7,(1.,.892,.768),1.351,-.893),
 'After':(172,861,12.2,(1.,.836,.732),1.121,-.451),
 'June':(172,715,32.,(1.,.931,.856),2.14,-.113),
 'Breakfast':(172,320,17.,(1.,.759,.493),1.76,-.34),
 'Front':(151,300,16.,(1.,.674,.387),1.34,-.26),
 'April':(125,436,27.,(1.,.839,.673),2.11,-.165),
 'Morning':(172,376,25.,(1.,.858,.662),1.864,-.217)}
def clear(m):
 # Parallel faces almost cancel refraction on flat architectural glass.
 # Model straight-line shadow throughput, keep full Fresnel & tint on the
 # camera, transmission, and glossy paths.
 t=m.node_tree;output=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL'and n.is_active_output)
 socket=output.inputs['Surface'];link=socket.links[0]
 x,y=output.location[:];selector=t.nodes.new('ShaderNodeMixShader')
 selector.location=(x+121.,y);selector.name='Solar shadow at pane'
 output.location=(x+367.,y)
 path=t.nodes.new('ShaderNodeLightPath');path.location=(x-54.,y+526)
 fresh=t.nodes.new('ShaderNodeBsdfTransparent');fresh.location=(x-65.,y-169)
 fresh.inputs[0].default_value=(.894,.929,.905,1.)
 t.links.new(link.from_socket,selector.inputs[1])
 t.links.new(path.outputs['Is Shadow Ray'],selector.inputs[0])
 t.links.new(fresh.outputs[0],selector.inputs[2]);t.links.new(selector.outputs[0],socket)
def panes():
 mlist=[]
 for m in bpy.data.materials:
  mat=m.name.lower()
  if not m.use_nodes or not mat.startswith('student 16 • glass'):continue
  if not any(x in mat for x in ('lowiron','neutral','bluegreyg')):continue
  clear(m);mlist.append(m.name)
 assert 2<=len(mlist)<12,mlist
 return sorted(mlist)
def tune(s,key):
 day,minute,power,col,sky,ev=STUDIES[key]
 v,az,alt=solar(day,minute/60.)
 sun=[o for o in s.objects if o.type=='LIGHT'and o.data.type=='SUN']
 assert len(sun)==1
 o=sun[0];o.data.energy=power;o.data.color=col
 o.data.angle=radians(.629)
 o.rotation_euler=(-Vector(v)).to_track_quat('-Z','Y').to_euler()
 s.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=sky
 s.view_settings.exposure=ev
 s['Clock study']=key;s['Clock date']=[int(day),int(minute)]
 s.view_layers[0].update()
 check=o.matrix_world.to_3x3()@Vector((0,0,1.))
 err=float(np.linalg.norm(np.array(check)-v))
 assert err<1e-5
 return dict(day=day,utc_minute=minute,az=round(az,4),alt=round(alt,4),vector=v.round(7).tolist(),sky=sky,key=power,tint=list(col),ev=ev)
def summer(s,k):
 if k in ('Pavement','Market','Face','After'):
  return next(s for s in bpy.data.scenes if s.name.startswith('2701'))
 return next(s for s in bpy.data.scenes if s.name.startswith('2702'))
def execute(o):
 Q.mkdir(parents=True,exist_ok=True)
 s=open_room()
 import boulevard16 as bd
 bd.add(list(bpy.data.scenes))
 if o.metal:
  from c8render16 import backend
  backend(bpy,o)
 g=panes()
 for k in o.labels:frame(summer(s,k),g,o,k)
def frame(s,g,o,k):
 bpy.context.window.scene=s
 c=s.cycles;r=s.render
 r.resolution_percentage=100;r.resolution_x=round(o.width*1199/1696)if s.name.startswith("2701")else o.width;r.resolution_y=o.width if s.name.startswith("2701")else round(o.width*760/1076)
 r.image_settings.file_format='PNG';r.image_settings.color_depth='16'if o.width>=2048 else '8';r.image_settings.color_mode='RGB';r.image_settings.compression=26
 r.threads_mode='FIXED';r.threads=o.threads
 r.use_motion_blur=False;r.use_persistent_data=False
 c.device='GPU'if o.metal else'CPU';c.samples=o.spp;c.max_bounces=o.bounce;c.transparent_max_bounces=18
 c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE'
 c.use_adaptive_sampling=o.spp>12;c.adaptive_threshold=.032;c.adaptive_min_samples=10
 c.sample_clamp_indirect=4.1;c.use_auto_tile=o.width>2800;c.tile_size=1024
 if hasattr(c,'denoising_use_gpu'):c.denoising_use_gpu=False
 if o.metal:
  import cycles_budget
  budget=cycles_budget.configure(s)
 else:budget={}
 if True:
  h=tune(s,k);s.frame_set(1)
  f=Q/(k+str(o.width)+'.png');r.filepath=str(f)
  print('Study',k,h,g,snapshot(),flush=True)
  wait_for_view();start=time.monotonic()
  assert 'FINISHED'in bpy.ops.render.render(scene=s.name,write_still=True)
  t=round(time.monotonic()-start,3)
  with Image.open(f)as im:
   assert im.size==(r.resolution_x,r.resolution_y)
   lum=np.array(im.convert('L'))
  print(f.name,t,round(lum.mean(),3),np.percentile(lum,[1,25,50,75,99]),np.mean(lum>250),snapshot(),flush=True)
  info=dict(study=h,panes=g,blend=digest(SC),rays=digest(Path(__file__).with_name('daymark16.py')),code=digest(Path(__file__)),spp=o.spp,bounce=o.bounce,budget=budget,camera=s.camera.name,image=digest(f),seconds=t)
  f.with_suffix('.json').write_text(json.dumps(info,ensure_ascii=False,indent=1)+'\n')
if __name__=='__main__':
 a=argparse.ArgumentParser()
 a.add_argument('labels',nargs='+',choices=list(STUDIES))
 a.add_argument('--metal',action='store_true')
 for k,v in [('threads',2),('spp',4),('width',704),('bounce',6)]:a.add_argument('--'+k,type=int,default=v)
 execute(a.parse_args())
