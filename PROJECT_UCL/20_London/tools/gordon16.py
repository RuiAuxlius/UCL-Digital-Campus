"""Gordon Street and the Student Centre at a single London solar bearing.
The first two lenses are identical to 2701 and 2702. The street camera
is a separately placed lens among the planters. All collections are local.
"""
import bpy,json,math,sys,time,argparse
from pathlib import Path
import numpy as np
from mathutils import Vector
from PIL import Image
from pressure import wait_for_view,snapshot
from daybreak16 import fit,receipt,WS,H,MOVIE,D,sha,read,save,EV
from daymark16 import open_room,open_scene,SC,Q
from seats16 import look
from mathutils import Matrix
from finder16 import check_ray
import cycles_budget
OUT=WS/'Gordon Street at Noon.blend'
REPORT=H/'Sunroom.json'
FINAL=D/'proofs/Halls/Noon'
NAMES={2901:'Gordon Street',2902:'Sun on the steps',2903:'The orange chairs',2904:'Before the matinee'}
# Eye and target in campus metres, focal length in mm on a 36 mm plate,
# vertical shift as a multiple of frame width, and photographic exposure.
CANDIDATES={
 1:((30.34,104.61,1.451),(36.1,88,1.471),27.81,.081,-2.12),
 2:((34.971,103.64,1.291),(30.0,89,1.322),25.319,.071,-2.32),
 3:((22.872,104.176,1.389),(37.64,87,1.389),30.44,.11,-2.046),
 4:((36.15,104.537,1.478),(19.,89.727,1.478),30.83,.069,-2.114),
 5:((22.7,99.825,1.77),(35.,89.171,1.77),24.31,.098,-1.913),
 6:((39.149,102.098,1.19),(19.72,91.01,1.19),36.136,.035,-2.062),
 7:((17.615,105.376,1.529),(32.32,90.171,1.529),23.63,.134,-1.791),
 9:((22.057,104.945,1.293),(15.712,91.913,1.293),20.17,.083,-1.775),
 10:((22.918,104.216,1.394),(33.84,88.,1.394),25.34,.058,-1.665),
 11:((28.831,103.995,1.318),(33.382,89.,1.318),24.71,.121,-1.798),
 12:((22.776,104.469,1.295),(20.25,88.,1.295),19.77,.099,-1.815),
 13:((21.585,104.825,1.302),(15.028,92.,1.31),23.69,.078,-1.534),
 14:((29.724,104.691,1.361),(36.73,89.661,1.361),25.7,.126,-1.708),
 8:((21.597,104.812,1.174),(16.254,91.918,1.174),21.17,.081,-1.961)}
CHOICE=10;FOYER=13
SIZES={2901:(2715,3840),2902:(3840,2712),2903:(3840,2560),2904:(3840,2560)}
def view(s,e):
 eye,target,f,h,ev=CANDIDATES[e]
 a=s.camera;a.data.lens=f;a.data.shift_x=0;a.data.shift_y=h
 mat=Matrix(look(eye,target)).to_4x4();mat.translation=Vector(eye)
 a.matrix_world=mat
 a.data.sensor_width=36;a.data.sensor_fit='HORIZONTAL'
 a.data.dof.use_dof=False;s.view_settings.exposure=ev
 a['Print EV']=ev
 s.view_layers[0].update()
def build(e):
 s=open_room()
 batch=sorted(list(bpy.data.scenes),key=lambda s:s.name)
 assert [int(k.name[:4])for k in batch]==[2701,2702]
 for n in [2903,2904]:
  t=batch[0].copy()
  lens=t.camera.copy();lens.data=lens.data.copy();t.collection.objects.link(lens)
  t.collection.objects.unlink(t.camera);t.camera=lens
  for k in list(lens.keys()):del lens[k]
  lens['View number']=n;lens['Plate width'],lens['Plate height']=SIZES[n]
  lens.data.name=NAMES[n]
  batch.append(t)
 exposures=[-1.433,-.203,CANDIDATES[e][-1],CANDIDATES[FOYER][-1]]
 spec=fit(batch,exposures)
 import perennials16,junction16
 extra=perennials16.build();gap=junction16.add(batch)
 from daybreak16 import linked_parts,bd
 spec['original_group']=spec['group_and_assets'];spec['group_and_assets']=linked_parts(bpy.data.collections[bd.NAME])
 import intervaltea16 as tea
 props=tea.apply(batch);print('Board contact',tea.verify(batch[0],props),flush=True)
 for a in batch:
  a['Planting']=json.dumps(extra,sort_keys=True)
  a['On table']=json.dumps(props,sort_keys=True)
  a['Brick extension']=json.dumps(gap,sort_keys=True)
 print('Planting',perennials16.check(extra),'Junction',junction16.check(batch[0],gap),flush=True)
 for s,j,ev in zip(batch,NAMES,exposures,strict=True):
  s.name=str(j)+'   /   '+NAMES[j]
  s['June file']='Solar June / 11.52 UTC';s['Study index']=j
  s['Solar case']=json.dumps(spec,ensure_ascii=False,sort_keys=True)
  s['Measured gate']=j-200 if j<2903 else 0
  s['Plate exposure']=ev
  s['Source study']=sha(SC);s.use_fake_user=True
  s.camera.name='Noon   /   '+s.name
  s.camera['Campaign']=j
  s.camera['Print EV']=ev
  s.render.resolution_x,s.render.resolution_y=SIZES[j]
  s.render.resolution_percentage=50;s.cycles.samples=24
  s.render.image_settings.file_format='PNG';s.render.image_settings.color_depth='16';s.render.image_settings.color_mode='RGB'
  s.cycles.use_denoising=True;s.cycles.device='CPU'
  s.render.filepath='//Noon/'+str(j)+'-'
  s.render.use_persistent_data=False
  s.view_layers[0].update()
 view(batch[2],e);view(batch[3],FOYER)
 bpy.context.window.scene=batch[1]
 for k in list(bpy.data.texts):bpy.data.texts.remove(k)
 text=bpy.data.texts.new('01   /   Gordon Street • Midsummer')
 text.use_fake_user=True
 text.write("""GORDON STREET    /    11.52 UTC
The same solar vector lights all four cameras. Open the scene menu to change perspective.
Keep 50% for a preview. Use 100% for the original print size.

2901   /   戈登街折面与浅砖
2902   /   木阶上的天光
2903   /   花箱旁的橙色桌椅
2904   /   日场开幕前的 Bloomsbury Theatre

伦敦夏至前后的假定正午。按本项目的太阳方位计算，结合人工布光和估算的玻璃透射率。
2901 和 2902 沿用 2701 和 2702 的镜头，门前的布置根据 2026 年场地更新。
座椅、花箱和人物均保持在校园中的三维位置。种植、连接部位以及桌上的节目票、纸杯和笔记本依场景推定。仅作建筑与摄影研究。

Modelled in metres. Map data © OpenStreetMap contributors / ODbL 1.0.
openstreetmap.org/copyright
""")
 for sc in bpy.data.screens:
  for area in sc.areas:
   a=area.spaces.active
   if area.type=='TEXT_EDITOR':a.text=text
   if area.type=='VIEW_3D':
    a.use_local_camera=False;a.camera=batch[1].camera;a.clip_start=.016
    a.region_3d.view_perspective='CAMERA';a.overlay.show_overlays=False
    a.shading.type='SOLID';a.shading.color_type='MATERIAL'
 return batch
def scout(s):
 # Camera clearance and geometric series of observation rays.
 bpy.context.window.scene=s;s.view_layers[0].update();dg=bpy.context.evaluated_depsgraph_get()
 o=s.camera;m=o.matrix_world;origin=m.translation
 r=s.render;inc=r.resolution_y/r.resolution_x
 hits=[];front=[];axes=[]
 for w in np.r_[np.eye(3),-np.eye(3)]:
  ok,x,_,_,_,_=s.ray_cast(dg,origin,Vector(w),distance=10.)
  axes.append(round((x-origin).length,4)if ok else 10.)
 for v in np.linspace(.05,.95,7):
  for u in np.linspace(.02,.98,11):
   q=m.to_3x3()@Vector((u-.5+o.data.shift_x,(.5-v)*inc+o.data.shift_y,-o.data.lens/36))
   ok,x,_,_,who,_=s.ray_cast(dg,origin,q,distance=134.)
   hits.append(round((x-origin).length,4)if ok else 134.)
   front.append(who.name if ok else 'Sky')
 return dict(axes=axes,near=min(hits),median=round(float(np.median(hits)),4),objects=front)
def render(s,path,opt):
 bpy.context.window.scene=s;s.view_layers[0].update()
 c=s.cycles;r=s.render
 size=SIZES[s['Study index']];Q=opt.width
 r.resolution_x,r.resolution_y=[round(x*Q/max(size))for x in size]
 r.resolution_percentage=100
 r.threads_mode='FIXED';r.threads=opt.threads
 r.image_settings.color_depth='16'if opt.width>=1920 else '8'
 r.image_settings.compression=25;r.use_motion_blur=False
 c.device='GPU'if opt.metal else'CPU';c.samples=opt.spp;c.max_bounces=opt.bounce;c.transparent_max_bounces=18
 c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE'
 c.use_adaptive_sampling=opt.spp>12;c.adaptive_threshold=.032;c.adaptive_min_samples=10
 c.sample_clamp_indirect=4.1;c.use_auto_tile=opt.width>=2560;c.tile_size=1024
 if hasattr(c,'denoising_use_gpu'):c.denoising_use_gpu=False
 if opt.metal:
  from c8render16 import backend
  backend(bpy,opt)
  budget=cycles_budget.configure(s)
 else:budget={}
 wait_for_view();t=time.monotonic();tmp=path.with_suffix('.next.png');r.filepath=str(tmp)
 print('Printing',s.name,'power',round(s.view_settings.exposure,4),snapshot(),flush=True)
 assert 'FINISHED'in bpy.ops.render.render(scene=s.name,write_still=True)
 elapsed=round(time.monotonic()-t,3)
 with Image.open(tmp)as f:
  assert f.size==(r.resolution_x,r.resolution_y)
  p=np.array(f.convert('L'))
 print(path.name,round(p.mean(),2),np.percentile(p,[1,5,50,90,99]),round(np.mean(p>249),5),elapsed,snapshot(),flush=True)
 assert p.std()>8
 tmp.replace(path)
 return dict(sha256=sha(path),ev=round(float(s.view_settings.exposure),5),seconds=elapsed,dimensions=[r.resolution_x,r.resolution_y],mean=round(float(p.mean()),4),p99=float(np.percentile(p,99)),clip=round(float(np.mean(p>252)),6),budget=budget)
def try_views(opt):
 batch=build(CHOICE);s=batch[-1]
 for id in opt.try_views:
  view(s,id);q=scout(s)
  print('Camera',id,q['near'],q['axes'],q['median'],flush=True)
  rec=render(s,Q/f'Street{id}.png',opt)
  save(Q/f'Street{id}.json',dict(eye=CANDIDATES[id],info=rec,test=q))
def inspect(path):
 # Reopen independently and verify the data actually serialized.
 import perennials16,junction16,intervaltea16
 open_scene(path)
 scenes=sorted(bpy.data.scenes,key=lambda s:s.name)
 assert len(scenes)==len(NAMES)and not bpy.data.libraries
 assert not [i for i in bpy.data.images if i.source=='FILE'and not i.packed_file]
 docs={a['id']:a for a in read(H/'Resections.json')['plates']}
 meta=read(H/'Case1.json')
 assert sha(SC)==meta['sha256']
 heads=0;survey=[];eyes=[]
 first=scenes[0]
 record=json.loads(first['Solar case'])
 base=receipt(scenes,record)
 assert len(base['through'])==14
 foliage=json.loads(first['Planting']);joint=json.loads(first['Brick extension']);props=json.loads(first['On table'])
 plants=perennials16.check(foliage)
 results=junction16.check(first,joint)
 contact=intervaltea16.verify(first,props)
 urls={}
 for pos,(s,n)in enumerate(zip(scenes,NAMES,strict=True)):
  assert n==s['Study index']==s.camera['Campaign'] and s['Source study']==sha(SC)
  for key in ['Planting','Brick extension','Solar case','On table']:assert s[key]==first[key]
  assert s.render.resolution_percentage==50 and (s.render.resolution_x,s.render.resolution_y)==SIZES[n]
  assert len(s.objects)>2500
  assert abs(s.view_settings.exposure-s['Plate exposure'])<.00001
  eye=scout(s);samples=eye.pop('objects')
  assert len(samples)==77
  if n<=2902:
   gold=docs[n-200];v=check_ray(s,gold);survey.append(v);heads+=v['marks']
  else:
   a,b,f,h,e=CANDIDATES[CHOICE if n==2903 else FOYER]
   cam=s.camera
   assert sum(o.type=='CAMERA'for o in s.objects)==1
   assert (cam.matrix_world.translation-Vector(a)).length<.0001
   assert np.max(abs(np.array(cam.matrix_world.to_3x3())-look(a,b)))<1.e-5
   assert abs(f-cam.data.lens)<.00001 and abs(h-cam.data.shift_y)<.00001 and eye['near']>.26 and eye['median']>2.
  print('Frustum',n,eye)
  eyes.append(dict(label=n,near=eye['near'],axes=eye['axes'],median=eye['median'],sky=samples.count('Sky')))
  urls[str(n)]=s.name
 assert heads==56
 rep=dict(file=OUT.name,sha256=sha(path),source=meta['sha256'],hashes={f.name:sha(f)for f in [Path(__file__),Path(perennials16.__file__),Path(junction16.__file__),Path(intervaltea16.__file__)]},bytes=path.stat().st_size,
  sunlight=base,settings=record,controls=survey,marks=heads,cameras=urls,eyes=eyes,objects=len(bpy.data.objects),materials=len(bpy.data.materials),packed=sum(1 for i in bpy.data.images if i.packed_file),
  faces=plants,plants=foliage,joint=joint,survey=results,coffee=contact,props=props)
 print('NOON',rep['objects'],'objects,',heads,'control marks,',rep['packed'],'packed images,',plants,'plant faces,',results,contact)
 return rep
def issue():
 wait_for_view()
 scenes=build(CHOICE)
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.file.pack_all()
 temp=OUT.with_name('.SunroomNew.blend')
 assert 'FINISHED'in bpy.ops.wm.save_as_mainfile(filepath=str(temp),compress=True,relative_remap=True)
 del scenes
 rec=inspect(temp)
 temp.replace(OUT);save(REPORT,rec)
def print_plate(opt):
 j=opt.plate;FINAL.mkdir(parents=True,exist_ok=True)
 im=FINAL/('Noon '+str(j)+'.png')
 doc=im.with_suffix('.json')
 rep=read(REPORT);assert rep['sha256']==sha(OUT) and rep['hashes'][Path(__file__).name]==sha(Path(__file__))
 state=dict(noon=sha(REPORT),site=rep['source'],camera=j,width=opt.width,bounces=opt.bounce,spp=opt.spp,metal=opt.metal,depth=16 if opt.width>=1920 else 8)
 if opt.check:
  data=read(doc);assert data['state']==state and data['image']['sha256']==sha(im)
  p=data['image']
  with Image.open(im)as src:
   assert list(src.size)==p['dimensions'] and max(src.size)==opt.width
   X=np.array(src.convert('L'))
  with im.open('rb')as f:
   f.seek(24);assert f.read(2)==bytes([state['depth'],2])
  assert abs(round(float(X.mean()),4)-p['mean'])<.002 and X.std()>12
  assert .0<=p['clip']<.08 and abs(p['ev']-rep['settings']['ev'][j-2901])<.00005
  print('Proof',im.name,p['mean'],p['dimensions'],p['seconds'],flush=True)
  return
 wait_for_view()
 open_scene(OUT);s=bpy.data.scenes[rep['cameras'][str(j)]]
 assert int(s.name[:4])==s['Study index']==j
 row=render(s,im,opt);save(doc,dict(state=state,image=row))
if __name__=='__main__':
 a=argparse.ArgumentParser()
 a.add_argument('--try-views',nargs='+',type=int)
 a.add_argument('--metal',action='store_true')
 a.add_argument('--check',action='store_true')
 a.add_argument('--plate',type=int,choices=NAMES)
 for k,v in [('threads',2),('width',576),('spp',3),('bounce',6)]:a.add_argument('--'+k,type=int,default=v)
 opt=a.parse_args()
 if opt.try_views:try_views(opt)
 elif opt.plate:print_plate(opt)
 elif opt.check:assert inspect(OUT)==read(REPORT)
 else:issue()
