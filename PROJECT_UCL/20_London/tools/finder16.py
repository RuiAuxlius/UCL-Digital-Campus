"""Seven editable photographic camera gates and local improvements.
Open one of the numbered scenes, Numpad 0. No photographs are included.
No external assets or autorun scripts, light enough for the M2 workshop.
"""
import argparse,sys,os,json,hashlib
from pathlib import Path
import numpy as np
import bpy
from mathutils import Matrix,Vector
from pressure import wait_for_view,snapshot
from refit16 import detail,world
D=Path(__file__).resolve().parents[1];L=D/'logs';T=L/'Halls16'
ROOT=D.parent/'17_Exports/London/Workshop'
SRC=ROOT/'Three Halls.blend';OUT=ROOT/'Viewfinder.blend'
TMP=OUT.with_name('.finder_pending.blend')
DOC=T/'Resections.json';CHECK=T/'Finder16.json'
def data(p):return json.loads(p.read_text(encoding='utf8'))
def digest(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def open_scene(p):
 wait_for_view()
 bpy.ops.wm.open_mainfile(filepath=str(p),use_scripts=False,load_ui=False)
def gate(scene,d,ev):
 k=d['id'];w,h=d['size']
 name=str(k)+'   /   '+d['name']
 scene.name=name;scene.use_fake_user=True
 eye=d['eye']
 c=bpy.data.cameras.new(name)
 c.sensor_fit='HORIZONTAL';c.sensor_width=36;c.lens=d['lens']
 c.shift_x,c.shift_y=d['shift']
 c.clip_start=.015;c.clip_end=1600;c.display_size=.051;c.passepartout_alpha=1.0
 o=bpy.data.objects.new('VF '+name,c);scene.collection.objects.link(o)
 m=Matrix(d['basis']).to_4x4();m.translation=Vector(eye)
 o.rotation_mode='QUATERNION';o.matrix_world=m
 scale=3840/max(w,h)
 o['View number']=k;o['Print EV']=ev;o['Plate width']=round(w*scale);o['Plate height']=round(h*scale)
 o['Source camera']=d['source'];o['Source raster']=d['size']
 o['Reference']=d['url'];o['About']=d['caption']
 scene.camera=o
 scene.view_settings.exposure=ev
 scene.frame_start=1;scene.frame_end=1;scene.frame_current=1
 r=scene.render;r.engine='CYCLES';r.use_motion_blur=False
 r.resolution_x=o['Plate width'];r.resolution_y=o['Plate height'];r.resolution_percentage=50
 r.pixel_aspect_x=r.pixel_aspect_y=1
 r.filepath='//Renders/Viewfinder/'+str(k)+'.png'
 r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.color_depth='16'
 scene.cycles.samples=48;scene.cycles.use_denoising=True
 scene.cycles.max_bounces=8;scene.cycles.diffuse_bounces=5;scene.cycles.transparent_max_bounces=16
 scene.cycles.use_adaptive_sampling=True
 scene.cycles.adaptive_min_samples=8
 scene.cycles.sample_clamp_indirect=4.5;scene.cycles.adaptive_threshold=.032
 scene['Guide']='20_London/fronts/Viewfinder.html'
 return scene
def compare_one(k):
 # Only one of the seven original-aspect plates, before modification.
 # Keep the neutral exposure, render passes and scene time identical.
 d=next(item for item in data(DOC)['plates']if item['id']==k)
 assert digest(SRC)==data(DOC)['source']
 bpy.ops.wm.read_factory_settings(use_empty=True)
 start=list(bpy.data.scenes)
 with bpy.data.libraries.load(str(SRC),link=False)as(a,b):
  b.scenes=[s for s in a.scenes if int(s[:2])==d['site']]
 assert len(b.scenes)==1
 s=b.scenes[0];bpy.context.window.scene=s
 for base in start:bpy.data.scenes.remove(base)
 ev=next(float(o['Print EV'])for o in s.objects if o.type=='CAMERA'and o.get('View number')==d['source'])
 s.timeline_markers.clear()
 for ob in list(bpy.data.objects):
  if ob.type=='CAMERA':bpy.data.objects.remove(ob,do_unlink=True)
 gate(s,d,ev)
 s.view_layers[0].update()
 check_ray(s,d)
 return s
def make(docs,plain=False):
 src=data(DOC)['source'];assert src==digest(SRC)
 open_scene(SRC)
 sites=sorted(list(bpy.data.scenes),key=lambda s:s.name)
 assert len(sites)==3
 exp={o['View number']:float(o['Print EV'])for o in bpy.data.objects if o.type=='CAMERA'}
 for o in list(bpy.data.objects):
  if o.type=='CAMERA':bpy.data.objects.remove(o,do_unlink=True)
 for t in list(bpy.data.texts):bpy.data.texts.remove(t)
 notes=['VIEWFINDER  /  BLOOMSBURY    •   LOCAL GEOMETRY STUDIES','',
        'One view per scene. Use the Scene menu, then Numpad 0 and F12.',
        'The default 50% setting is for proofs. Choose 100% for 3840 px long side.',
        'The UCL_016 motion master and Three Halls are unchanged. This is a later local study.',
        'Measured in pixels of published views. Do not infer as-built dimensions.',
        'Use 20_London/fronts/Viewfinder.html for local comparisons. Photographs are not mapped onto geometry.',
        '从场景菜单选机位，数字小键盘 0 看构图，F12 渲染。按需将比例由 50% 调到 100%。',
        '局部修订保存在此工程中。影片和校园场景已独立存档，坐阶与票房的这组尺寸仅在本研究中使用。',
        '地图资料 © OpenStreetMap contributors · ODbL 1.0 · openstreetmap.org/copyright','']
 changes={}
 if not plain:
  from finishes16 import finish
  import return16,masonry16
  for i,s in enumerate(sites,1):
   if s.world.users>1:s.world=s.world.copy()
   s.view_layers[0].update()
   edits=detail(s,i,docs)
   s.view_layers[0].update()
   edits['finishes']=finish(s,i,docs)
   changes[i]=edits
 for i,s in enumerate(sites,1):
  s.timeline_markers.clear()
  s['Base']=src;s['Study']=digest(DOC)
  if not plain:
   report=changes[i]
   if i in (1,2):
    col=return16.link(s,i)
    report['edge']=len(col.all_objects)
    s.view_layers[0].update()
    if i==2:report['exterior']=masonry16.decorate(s)
   s['Surroundings']=digest(T/'Return16.json')
   s['Revision']=json.dumps(report,ensure_ascii=False,sort_keys=True)
   print('Adjustment',i,report,snapshot(),flush=True)
  # Defer full dependency graph evaluation to rendering.
  views=[d for d in docs.values()if d['site']==i]
  copies=[s]+[s.copy()for _ in views[1:]]
  for a,d in zip(copies,views,strict=True):
   gate(a,d,exp[d['source']])
   if not plain:
    stop={2701:-.055,2702:-.2,2703:-.25,2704:-.12,2705:.21,2706:-.54,2707:-.26}[d['id']]
    a['Print offset']=stop
    a.view_settings.exposure=exp[d['source']]+stop
   notes.append(a.name+'    •    '+d['caption'])
   notes.append(d['url']);notes.append('')
 bpy.data.texts.new('00   /   Frame guide').write('\n'.join(notes))
 bpy.context.window.scene=next(s for s in bpy.data.scenes if s.name.startswith('2702'))
 for sc in bpy.data.screens:
  for area in sc.areas:
   if area.type=='VIEW_3D':
    v=area.spaces.active;v.camera=bpy.context.scene.camera
    v.use_local_camera=False;v.region_3d.view_perspective='CAMERA';v.region_3d.view_camera_zoom=-4.
    v.overlay.show_overlays=False;v.shading.type='SOLID';v.shading.color_type='MATERIAL'
    v.clip_start=.015;v.clip_end=1600
   elif area.type=='TEXT_EDITOR':area.spaces.active.text=bpy.data.texts.get('00   /   Frame guide')
 bpy.context.preferences.filepaths.save_version=0
 if plain:return
 wait_for_view()
 assert 'FINISHED'in bpy.ops.wm.save_as_mainfile(filepath=str(TMP),compress=True,relative_remap=True)
def check_ray(s,d,other=()):
 o=s.camera
 w,h=d['size']
 assert o and o.get('View number')==d['id'] and o.get('Source camera')==d['source']
 assert all(i.type=='CAMERA' and i!=o for i in other)
 assert {i for i in s.objects if i.type=='CAMERA'}=={o,*other}
 assert max(s.render.resolution_x,s.render.resolution_y)==3840
 resolution=[s.render.resolution_x,s.render.resolution_y]
 corners=np.array(o.data.view_frame(scene=s))
 assert np.ptp(corners[:,2])<1.e-6
 xy=corners[:,:2]/(-corners[:,2,None])
 lo,hi=xy.min(0),xy.max(0)
 truth=np.array([i['projected']for i in d['markers']])
 points=np.array([i['xyz']for i in d['markers']])
 assert o.parent is None
 v=np.array(o.matrix_basis.inverted())
 u=points@v[:3,:3].T+v[:3,3]
 assert u[:,2].max()<-.01
 uv=(u[:,:2]/(-u[:,2,None])-lo)/(hi-lo);uv[:,1]=1-uv[:,1]
 diff=np.linalg.norm(uv*[w,h]-truth,axis=1)
 assert diff.max()<.24,(o.name,diff.tolist())
 return dict(id=d['id'],render=resolution,marks=len(u),gate_px=round(float(diff.max()),6))
def confirm(p,docs):
 open_scene(p)
 assert not bpy.data.libraries
 assert not [i for i in bpy.data.images if i.source=='FILE' and not i.packed_file]
 assert len(bpy.data.scenes)==len(docs),list(bpy.data.scenes.keys())
 tests=[];revs={}
 for s in sorted(bpy.data.scenes,key=lambda s:s.name):
  d=docs[int(s.name[:4])]
  assert s['Study']==digest(DOC) and s['Base']==data(DOC)['source']
  revs[str(d['site'])]=json.loads(s['Revision'])
  tests.append(check_ray(s,d))
  assert s['Surroundings']==digest(T/'Return16.json')
  assert abs(s.view_settings.exposure-float(s.camera['Print EV'])-s['Print offset'])<1e-5
  assert len(s.objects)>350
 result=dict(sha256=digest(p),source=digest(SRC),rays=digest(DOC),surroundings=digest(T/'Return16.json'),size=p.stat().st_size,
             lamps=len(bpy.data.lights),materials=len(bpy.data.materials),packed=sum(1 for i in bpy.data.images if i.packed_file),
             cameras=tests,adjustments=revs,objects=len(bpy.data.objects),total=sum(d['marks']for d in tests))
 print('Reopened',result['total'],'controls',max(t['gate_px']for t in tests),'px gate error',result['size'])
 return result
def main():
 opts=argparse.ArgumentParser()
 opts.add_argument('--check',action='store_true')
 args=opts.parse_args()
 docs={i['id']:i for i in data(DOC)['plates']}
 if not args.check:
  make(docs)
  tested=confirm(TMP,docs)
  TMP.replace(OUT)
  CHECK.write_text(json.dumps(tested,ensure_ascii=False,indent=1)+'\n')
 else:assert confirm(OUT,docs)==data(CHECK)
if __name__=='__main__':main()
