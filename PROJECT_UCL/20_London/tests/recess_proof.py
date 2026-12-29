"""Small CPU-only proof. Run one angle per process to bound memory.
The backdrop uses proxy stonework at the design levels. No main scene is opened.
"""
from recess_qa import *
import math

def lighting(s):
 import bpy,weather,optics
 day,time,i,sky,direct,size,ev,tint,warm,*_=optics.METRIC_LIGHT['april']
 s.world=bpy.data.worlds.new('Sky')
 if not s.world.node_tree:s.world.use_nodes=True
 w=s.world.node_tree.nodes['Background']
 w.inputs[0].default_value=(*tint,1.)
 w.inputs[1].default_value=sky*.615
 sun=bpy.data.lights.new('April 27','SUN')
 sun.energy=direct;sun.angle=size;sun.color=warm
 ob=bpy.data.objects.new('April',sun);s.collection.objects.link(ob)
 ob.rotation_euler=(-weather.solar(day,time)).to_track_quat('-Z','Y').to_euler()
 s.view_settings.view_transform='AgX';s.view_settings.look='AgX - High Contrast';s.view_settings.exposure=ev
def stone(s):
 import bpy,geo,portico
 R.COLOURS.update(Step='ADAAA2',Rise='92877A',Nose='CAC3A9',Wall='B7B2A4',Grout='68645A',Rear='544F49')
 cache={}
 def slab(x,y,top,w,d,h,key='Step',bevel=.002):
  geo.box('Test stone',(x,y,top-.5*h),(w,d,h),key,bevel=bevel)
 for j in range(16):
  y,z=R.nosing(j);w=11.58 if j<13 else 25.58
  slab(0,y+.133,z-.012,w,.25,.158,'Rise')
  slab(0,y+.134,z-.006,w,.264,.058,'Grout')
  for i in range(7):
   slab((i-3)*w/7,y+.145,z,w/7-.004,.282,.054,'Step',.003)
   slab((i-3)*w/7,y+.022,z+.001,w/7-.003,.044,.026,'Nose',.005)
 slab(0,-6.513,2.805,11.7,2.75,.4)
 for k in (-1,1):
  for n in range(9):
   y,z=R.nosing(n,True);d=3.074/9
   slab(k*9.65,y+.5*d+.036,z-.052,4.33,d,.146,'Rise')
   for i in (-1,0,1):
    slab(k*9.65+1.44*i,y+.5*d+.021,z,1.437,d+.017,.062,'Step',.005)
    slab(k*9.65+1.44*i,y+.0125,z-.0065,1.437,.025,.043,'Nose',.006)
  slab(k*9.94,-6.043,1.98,3.78,1.619,1.994)
  for n in range(5):
   slab(k*(8.05-(n+.5)*.44),-6.59,2.145+.165*n,.442,2.7,.26)
  for x in (12.771,6.706):
   slab(k*x,-8.937,3.43,2.11,2.095,3.5,'Wall')
   slab(k*x,-8.937,3.63,2.454,2.495,.2,'Nose')
  slab(k*9.83,-3.44,4.673,8.08,3.6,4.67,'Wall')
  slab(k*9.83,-3.44,4.885,8.33,3.81,.193,'Nose')
 slab(0,-8.6,2.81,11.9,1.23,2.8,'Wall')
 for j in range(3):slab(0,-8.461+.255*j,2.97+.256*j,11.98,1.65-.497*j,.256,'Step')
 slab(0,-8.121,3.665,11.81,.416,.187,'Nose')
 slab(0,-10.516,.495,29.,1.241,.5)
 slab(0,-25,0,54,29,.1)
 slab(0,4.7,5.445,24.1,10.92,.45)
 slab(0,7.2,15,24.,.4,10,'Rear')
 for x,y in portico.COLS[:10]:
  slab(x,y,5.635,1.35,1.35,.19,'Wall')
  geo.cyl('Base',(x,y,5.765),.61,.26,'Nose',32)
  geo.cyl('Column',(x,y,9.735),.5,7.68,'Wall',32,r2=.42)
 geo.compile_scene(lambda k:R.swatch(k,cache))
def reduced(actors,folder,width):
 from PIL import Image
 tmp=Path(folder)
 for code in actors:
  for base in (B.DATA,B.CLOSET):
   p=base/(code+'.jpg')
   if not p.exists():continue
   with Image.open(p)as im:
    im.draft('RGB',(width,width))
    im.thumbnail((width,width));im.save(tmp/p.name,quality=92)
   break
  (tmp/(code+'_pose.npz')).symlink_to(B.DATA/(code+'_pose.npz'))
 R.ASSETS=tmp
def earlier(s,key,root):
 # Existing study groups. Read only their six exact Seat collections.
 import bpy
 from PIL import Image
 data=json.loads((D/'logs/Rain19.json').read_text())
 def visible(p):
  return key in (1950,1954) or (key in (1952,791,794) and p<0.)or(key in (1951,792)and p>0.)
 table={row['code']:row for row in data['seated']if row['place']=='Upper flight' and visible(row['anchor'][0])}
 if not table:return
 with bpy.data.libraries.load(str(D/'data/cast/Break.blend'),link=False) as (a,b):
  b.collections=[c for c in a.collections if c.startswith('Seat ')and any(k in c for k in table)]
 for col in b.collections:
  s.collection.children.link(col)
  ob=next(o for o in col.objects if o.type=='MESH')
  arm=next(o for o in col.objects if o.type=='ARMATURE')
  k=ob['study'];q=table[k]
  arm.location=q['anchor'];arm.rotation_euler.z=q['yaw'];ob.color=(*q['shade'],1.)
  mat=ob.data.materials[0]
  tex=next(n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE')
  p=Path(root)/('Old-'+k+'.jpg')
  with Image.open(B.CLOSET/(k+'.jpg'))as im:
   im.draft('RGB',(256,256));im.thumbnail((256,256));im.save(p,quality=90)
  tex.image=bpy.data.images.load(str(p))
  # Limit proof memory. Avoid loading the circulation planner for six
  # background seats and keep their original ungraded library textures.
 s.frame_set(1)
def make(key,width=560,samples=6,isolated=False):
 import bpy
 from mathutils import Vector
 s=B.host()
 s.render.engine='CYCLES';s.cycles.device='CPU'
 s.cycles.samples=samples;s.cycles.max_bounces=2;s.cycles.diffuse_bounces=1;s.cycles.glossy_bounces=1
 s.cycles.use_denoising=False;s.cycles.sample_clamp_indirect=2.
 s.render.resolution_x=width;s.render.resolution_y=round(width*9/16);s.render.resolution_percentage=100
 s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=96;s.render.image_settings.color_mode='RGB'
 lighting(s);stone(s)
 if key>1900:card=next(v for v in R.CAMERA if v[0]==key)
 else:
  q=json.loads((D/'logs/Rain19.json').read_text())['cameras'][str(key)]
  card=(key,q['name'],q['eye'],q['target'],q['lens'],q['aperture'])
 n,title,eye,aim,mm,ap=card
 view=bpy.data.cameras.new(title);view.lens=mm
 c=bpy.data.objects.new(title,view);s.collection.objects.link(c);c.location=eye
 c.rotation_euler=(Vector(aim)-Vector(eye)).to_track_quat('-Z','Y').to_euler();s.camera=c
 all_people=list(R.placement())
 def visible(row):
  x=row[3][0]
  if isolated and key==1952:return row[1]in ('015049','102034','042018')
  if isolated and key==1954:return -6<x<4.26 and row[6]is not None and row[6]<13
  return (key in (1950,1954) and -6<x<6 or key in (791,794,1952) and -6<x<0 or key in (1951,792)and 0<x<6 or key==1953 and x< -8. or key==792 and row[1]=='081034')
 selected=[row for row in all_people if visible(row)]
 R.placement=lambda:iter(selected)
 with tempfile.TemporaryDirectory()as folder:
  reduced([r[1]for r in selected],folder,256 if key in (1950,1954) else 384)
  group=R.animate(s,None,{})
  if not isolated:earlier(s,key,folder)
  group.hide_render=group.hide_viewport=False
  s.render.filepath=str(D/'tests'/('recess_'+str(key)+'.jpg'))
  print('CPU',key,'before render',rss(),'MB',flush=True)
  limit=float(os.environ.get('UCL_PROOF_PRE_RENDER_MB',0))
  if limit>0 and rss()>limit:raise MemoryError('Pre-render RSS exceeds UCL_PROOF_PRE_RENDER_MB')
  bpy.ops.render.render(write_still=True)
 print('CPU',key,'peak',rss(),'MB',flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('key',type=int,choices=[791,792,794,*range(1950,1955)])
 p.add_argument('--width',type=int,default=560,choices=(400,480,560,640,720,800))
 p.add_argument('--samples',type=int,default=6)
 p.add_argument('--isolated',action='store_true',help='Omit earlier seats and background groups in a low-memory study')
 args=p.parse_args()
 make(args.key,args.width,args.samples,args.isolated)

