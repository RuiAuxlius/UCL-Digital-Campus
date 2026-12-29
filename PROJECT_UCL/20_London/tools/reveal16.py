"""Upper landing, Wilkins G, a daylight reflection and curved lit rail.
One alternative optical volume. Inferences from three public photographs,
not a circulation plan. Door leaves remain closed.
"""
import bpy,sys,json,math,argparse,numpy as np
from mathutils import Vector,Matrix
from pathlib import Path
from math import pi,sin,cos
from collections import Counter
from finder16 import open_scene,wait_for_view,check_ray,snapshot,world
from refit16 import light
from finishes16 import bs,color,flat,surface
from letterpress16 import read,save,sha,D
from seats16 import H,WS
from cases16 import corners
from masonry16 import Pieces
SOURCE=WS/'Viewfinder/Jeremy Bentham Room.blend'
TARGET=WS/'Upper Landing.blend'
G=D/'tests/Landing16'
META=H/'Reflection.json'
LAYER='G   /   Light well'
G.mkdir(parents=True,exist_ok=True)
def setup():
 assert sha(SOURCE)==read(H/'Case2.json')['sha256']
 open_scene(SOURCE)
 s=next(a for a in bpy.data.scenes if a.name.startswith('2703'))
 bpy.context.window.scene=s;s.view_layers[0].update()
 return s
def reflected(s,verbose=False):
 bpy.context.window.scene=s;s.view_layers[0].update()
 panes=sorted(corners(s,'Door glass','Lift and curved'),key=lambda p:p[0][1])
 print('Panes',panes,flush=True)
 dg=bpy.context.evaluated_depsgraph_get()
 eye=s.camera.matrix_world.translation
 zmax=3.1
 records=[]
 for bounds in panes:
  a,b=bounds
  for z in np.linspace(1.708,zmax,5):
   row=[]
   for y in np.linspace(a[1]+.01,b[1]-.01,7):
    o=Vector((b[0],y,z))
    r=o-eye;r.x=-r.x;r.normalize()
    ok,p,n,face,obj,m=s.ray_cast(dg,o+r*.00032,r,distance=80.)
    name=obj.name.split(' • ')[0] if ok else 'Sky'
    row.append((name[:24],np.array(p).round(3).tolist()))
   if verbose:print('CAST',round(z,3),row)
   records.extend(row)
 return dict(Counter(k[0]for k in records))
def probe(s):
 print('Rays',reflected(s,True))
 for o in sorted(s.objects,key=lambda a:a.name):
  if o.type!='MESH':continue
  q=np.array([o.matrix_world@Vector(v)for v in o.bound_box])
  l=q.min(axis=0);h=q.max(axis=0)
  if h[0]<-6.12 or l[0]>5.52 or h[1]<25.12 or l[1]>31.3 or h[2]<1.9 or l[2]>4.73:continue
  if np.max(h-l)<.49:continue
  if l[0]>-.02 and np.max(h-l)<3.8:continue
  print(o.name,l.round(3),h.round(3),[m.name for m in o.data.materials][:2])
if __name__=='__main__':
 if '--probe'in sys.argv:probe(setup())
def cut_info():
 from refit16 import groups
 s=setup()
 for c in bpy.data.collections:
  if 'Lift and curved'not in c.name:continue
  print("Landing",c.name,len(c.objects))
  for o in c.objects:
   if o.type!='MESH':continue
   w=world(o);gg=list(groups(o))
   print(o.name,len(gg),w.min(0).round(3),w.max(0).round(3),[m.name for m in o.data.materials])
   if any(t in o.name for t in ['jb16DarkBronze','jb16Copper','BrushedBronze','jb16Greige','jb16Cove','jb16Chocolate']):
    for g in gg:
     a=w[g];l=a.min(0);u=a.max(0)
     if u[1]<28.95 and u[2]<=2.4:continue
     print('   ',(l*.5+u*.5).round(4),(u-l).round(4))
if __name__=='__main__' and '--cut'in sys.argv:cut_info()
from lantern16 import construct
import gordon16
from PIL import Image
SIZE={2905:(3840,2718),2906:(3840,2557)}
gordon16.SIZES.update(SIZE)
RECESS=H/'Recess.json'
FINAL=D/'proofs/Halls/Landing'
SPLAY=23.486
POWER=(-.574,.665)
def origin():
 table=read(RECESS)
 assert sha(D/'tools/landingpose16.py')==table['source']and sha(H/'Resections.json')==table['paired']
 assert sha(D/'tests/Bentham16/lift3.jpg')==table['photo']
 return table
def build(opt):
 q=origin();prev=setup();batch=list(bpy.data.scenes);source=prev.camera
 s=bpy.data.scenes.new('2905   /   The stair window')
 s.world=bpy.data.worlds.new('G   /   Skylight');s.world.use_nodes=True
 bg=s.world.node_tree.nodes.get('Background');bg.inputs['Color'].default_value=(.761,.866,1.,1.);bg.inputs['Strength'].default_value=.188
 s.view_settings.view_transform=prev.view_settings.view_transform
 s.view_settings.look=prev.view_settings.look
 bpy.context.window.scene=s
 info=construct(s,prev,q,opt.angle)
 print('Well',info['parts'],info['sill'],info['pavement'],info['branches'],info['guard']['length'],flush=True)
 t=s.copy();t.name='2906   /   Manganese bronze'
 for w,j,ev in zip([s,t],[2905,2906],opt.ev):
  o=source.copy();o.data=source.data.copy()
  w.collection.objects.link(o);w.camera=o;w.use_fake_user=True
  o.name='G   /   '+w.name;o.data.name=w.name
  if j==2905:
   mat=Matrix(q['basis']).to_4x4();mat.translation=Vector(q['q'][:3]);o.matrix_world=mat
   o.data.lens=q['lens'];o.data.shift_x=0;o.data.shift_y=q['shift']
   o['Source camera']=j;o['View number']=j;o['Source raster']=q['size']
   o['Reference']=q['url'];o['About']='UCL Estates. Elevation fitted. Depth inferred from a single photograph.'
  w['Study index']=j;w['Documentation']=sha(RECESS);w['Upper landing']=json.dumps(info,sort_keys=True,ensure_ascii=False)
  w['Case file']=sha(SOURCE);w['Plate exposure']=ev
  o['Plate width'],o['Plate height']=SIZE[j]
  o['Print EV']=ev;w.view_settings.exposure=ev
  w.render.engine='CYCLES';r=w.render
  r.resolution_x,r.resolution_y=SIZE[j];r.resolution_percentage=50
  r.image_settings.file_format='PNG';r.image_settings.color_depth='16';r.image_settings.color_mode='RGB';r.use_motion_blur=False
  r.filepath='//Landing/'+str(j)+'-'
  c=w.cycles;c.samples=32;c.device='CPU';c.use_denoising=True;c.transparent_max_bounces=18
  c.max_bounces=8;c.use_adaptive_sampling=True;c.adaptive_min_samples=10;c.sample_clamp_indirect=4.1
  w.frame_start=1;w.frame_end=1;w.frame_set(1);w.view_layers[0].update()
 for w in batch:bpy.data.scenes.remove(w)
 for k in list(bpy.data.texts):bpy.data.texts.remove(k)
 used=set(s.objects)|set(t.objects)
 for obj in bpy.data.objects:
  if obj not in used and obj.use_fake_user:obj.use_fake_user=False
 bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
 bpy.context.window.scene=t
 return [s,t]
def shoot(s):
 # Sample the two real glass edges and determine which parts of the
 # window, metalwork and exterior are in their cones of reflection.
 bpy.context.window.scene=s;s.view_layers[0].update()
 dg=bpy.context.evaluated_depsgraph_get()
 edge=json.loads(s['Upper landing'])['splay'];o=s.camera.matrix_world.translation
 summary=[]
 for panel in edge['panels']:
  n=Vector(panel['normal'])
  x,X,y,Y=panel['span']
  pegs=Counter();edges=[]
  for a in np.linspace(.03,.97,13):
   strip=[]
   for z in np.linspace(1.465,3.109,17):
    u=Vector((x+a*(X-x),y+a*(Y-y),z));d=(u-o).normalized()
    ok,q,m,f,who,_=s.ray_cast(dg,o,d,distance=(u-o).length+.003)
    if not ok or 'Oblique glass bevel'not in who.name:
     pegs['hidden']+=1;strip.append('_');continue
    assert abs(m.dot(n))>.9996, (m,n)
    v=d.reflect(m)
    hit,b,_,_,ob,_=s.ray_cast(dg,u+v*.00042,v,distance=21.)
    name=ob.name.split(' / ')[-1] if hit else 'air'
    pegs[name]+=1;strip.append(name[:1])
   edges.append(''.join(strip))
  print('Reflected beams',pegs,edges,flush=True)
  summary.append(dict(pegs))
 return summary
def light_paths(s,stats):
 bpy.context.window.scene=s;s.view_layers[0].update()
 dg=bpy.context.evaluated_depsgraph_get();checks=[];cover=[]
 lamps=sorted([o for o in s.objects if o.name.startswith('Finder / Strip')],key=lambda x:x.name)
 assert len(lamps)==stats['guard']['lights']
 for lamp,(i,j) in zip(lamps,stats['guard']['probes'],strict=True):
  u,v=Vector(i),Vector(j)
  assert (lamp.matrix_world.translation-u).length<.0001
  d=(v-u).normalized()
  ok,p,n,index,o,m=s.ray_cast(dg,u,d,distance=(v-u).length+.0008)
  target=o.name if ok else 'open'
  checks.append([lamp.name,target])
  if 'Curved guard'in target:cover.append(lamp.name)
 print('Guard shadows',len(cover),len(lamps),[p for p in checks if 'Curved guard'not in p[1]],flush=True)
 assert len(cover)>=len(lamps)-5
 return dict(points=len(lamps),reached=len(cover),tests=checks)
def camera_receipt(s,c):
 j=s['Study index'];o=s.camera;r=s.render
 assert o['Print EV']==s['Plate exposure']and abs(o['Print EV']-s.view_settings.exposure)<.0001
 assert r.resolution_percentage==50 and (r.resolution_x,r.resolution_y)==SIZE[j]
 bpy.context.window.scene=s;s.view_layers[0].update()
 if j==2906:d=read(H/'Resections.json')['plates'][2]
 else:
  d=dict(id=2905,source=2905,size=c['size'],markers=[dict(projected=p['projected'],xyz=p['xyz'])for p in c['marks']])
 z=check_ray(s,d);dg=bpy.context.evaluated_depsgraph_get()
 mask=[];origin=o.matrix_world.translation
 for row in d['markers']:
  end=Vector(row['xyz']);dv=end-origin
  ok,p,n,index,obj,m=s.ray_cast(dg,origin,dv,distance=dv.length+.102)
  miss=(p-end).length if ok else 1.e3
  mask.append(dict(miss=round(miss,6),first=obj.name if ok else 'sky'))
 print('Gate check',j,z,sum(a['miss']<.14 for a in mask),'near casing',[(a['first'],a['miss'])for a in mask if a['miss']>.14],flush=True)
 assert sum(a['miss']<.14 for a in mask)>=11
 return dict(**z,targets=mask,ev=round(float(o['Print EV']),6))
def inspect(path):
 open_scene(path)
 rec=origin()
 assert not bpy.data.libraries and not [i for i in bpy.data.images if i.source=='FILE'and not i.packed_file]
 scenes=sorted(bpy.data.scenes,key=lambda w:w.name)
 assert [s['Study index']for s in scenes]==[2905,2906]
 assert scenes[0]['Upper landing']==scenes[1]['Upper landing']
 info=json.loads(scenes[0]['Upper landing'])
 assert info['script']==sha(D/'tools/lantern16.py')
 assert info['splay']['angle']==SPLAY and info['guard']['panels']>140
 gates=[]
 for w in scenes:
  assert w['Documentation']==sha(RECESS)and w['Case file']==sha(SOURCE)==read(H/'Case2.json')['sha256']
  gates.append(camera_receipt(w,rec))
 paths=light_paths(scenes[0],info)
 probes=shoot(scenes[1])
 assert all(sum(d.values())==13*17 for d in probes)
 hits=probes[1].get('Arched glass',0)
 assert hits>18 and probes[1].get('Curved guard',0)>22 and probes[1].get('Inner arch',0)>0
 return dict(file=TARGET.name,sha256=sha(path),bytes=path.stat().st_size,source=sha(SOURCE),pose=sha(RECESS),
    code=sha(Path(__file__)),geometry=info,glass=probes,light_paths=paths,cameras=gates,
    objects=len(bpy.data.objects),materials=len(bpy.data.materials),faces=sum(len(m.polygons)for m in bpy.data.meshes))

def commit(opt):
 assert tuple(opt.ev)==POWER and opt.angle==SPLAY
 wait_for_view()
 w=build(opt);bpy.context.window.scene=w[1]
 text=bpy.data.texts.new('00   /   Upper landing   •   Wilkins Building')
 text.use_fake_user=True
 text.write("""WILKINS    /    UPPER LANDING    /    2905–06

楼上平台，西侧电梯　·　两台相机共用同一组几何、材料和灯具。
从顶部的场景菜单切换 2905 和 2906，按数字小键盘 0 查看。
默认半分辨率预览，成片将分辨率百分比改成 100。

2905　窗与楼梯口　UCL Estates 的平台照片提供了门套、楼层牌和窗拱的参照。
2906　铜色门套　沿用 2703 的机位和画幅。门玻璃的斜面能反射实体拱窗。
暖光来自弧形栏板内的线性灯。没有将参考照片投到门窗或其他表面上。

独立的室内光照习作。墙体进深、窗洞方向、玻璃斜边、窗外植被、照明和扶手接头是推定。
楼梯平台之外的动线和井道没有在这个文件里延伸。电梯停在关门状态。
This paired optical study uses inferred dimensions. Not a plan for navigation or construction.
Photographic references from UCL Estates and UCL News.
""")
 for sc in bpy.data.screens:
  for area in sc.areas:
   a=area.spaces.active
   if area.type=='TEXT_EDITOR':a.text=text
   if area.type=='VIEW_3D':
    a.camera=w[1].camera;a.use_local_camera=False;a.clip_start=.014
    a.region_3d.view_perspective='CAMERA';a.region_3d.view_camera_zoom=1.
    a.shading.type='SOLID';a.shading.color_type='MATERIAL';a.overlay.show_overlays=False
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.file.pack_all()
 tmp=TARGET.with_name('.NewLanding.blend')
 assert 'FINISHED'in bpy.ops.wm.save_as_mainfile(filepath=str(tmp),compress=True,relative_remap=True)
 del w
 doc=inspect(tmp)
 print('Saved',doc['sha256'],doc['objects'],doc['faces'])
 tmp.replace(TARGET);save(META,doc)
def publish(opt):
 j=opt.plate;doc=read(META)
 assert sha(TARGET)==doc['sha256']and sha(Path(__file__))==doc['code']and sha(D/'tools/lantern16.py')==doc['geometry']['script']
 assert opt.spp>=24 and opt.width==3840 and opt.metal
 f=FINAL/('Landing '+str(j)+'.png');FINAL.mkdir(parents=True,exist_ok=True)
 spec=dict(source=sha(META),engine='CYCLES',backend='METAL',camera=j,width=opt.width,bounce=opt.bounce,spp=opt.spp)
 rec=f.with_suffix('.json')
 if opt.check:
  d=read(rec);assert d['spec']==spec and sha(f)==d['image']['sha256']
  with Image.open(f)as p:
   assert list(p.size)==d['image']['dimensions']==list(SIZE[j])
   gray=np.array(p.convert('L'))
  with f.open('rb')as p:
   p.seek(24);assert p.read(2)==bytes([16,2])
  assert abs(d['image']['mean']-gray.mean())<.001 and d['image']['clip']<.043
  print('Checked',j,d['image']['seconds'],d['image']['mean'])
 else:
  wait_for_view();open_scene(TARGET)
  s=next(v for v in bpy.data.scenes if v['Study index']==j)
  row=gordon16.render(s,f,opt)
  save(rec,dict(image=row,spec=spec))
def trial(opt):
 batch=build(opt)
 print(shoot(batch[-1]),flush=True)
 for s in batch:camera_receipt(s,origin())
 light_paths(batch[0],json.loads(batch[0]['Upper landing']))
 for s in batch:
  if opt.only and s['Study index']!=opt.only:continue
  p=G/(opt.trial+str(s['Study index'])+'.png')
  row=gordon16.render(s,p,opt)
  save(p.with_suffix('.json'),row)
def args():
 a=argparse.ArgumentParser()
 a.add_argument('--probe',action='store_true');a.add_argument('--cut',action='store_true')
 a.add_argument('--trial')
 a.add_argument('--only',choices=SIZE,type=int)
 a.add_argument('--plate',type=int,choices=SIZE)
 a.add_argument('--metal',action='store_true');a.add_argument('--check',action='store_true')
 a.add_argument('--ev',type=float,nargs=2,default=POWER)
 a.add_argument('--angle',type=float,default=SPLAY)
 for k,v in [('threads',2),('width',756),('spp',6),('bounce',7)]:a.add_argument('--'+k,type=int,default=v)
 return a.parse_args()
if __name__=='__main__':
 opt=args()
 if opt.trial:trial(opt)
 elif opt.plate:publish(opt)
 elif opt.check:assert inspect(TARGET)==read(META)
 elif not opt.cut and not opt.probe:commit(opt)

