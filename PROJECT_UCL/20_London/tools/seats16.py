"""C8 / 一张票 / short-form moving architectural photography.
All angles live inside the actual Viewfinder study. The fourth angle turns
into the Jeremy Bentham Room itself. Cameras move in metres, not screen pixels.
"""
from pathlib import Path
import math,json,sys,hashlib
import numpy as np
from math import cos,sin,pi
from letterpress16 import D,L,T,A,dirs,read,save,sha
from stock16 import positions
H=L.parent
WS=D.parent/'17_Exports/London/Workshop'
LOC=WS/'C8'
NAMES={1:'Student Centre',2:'Jeremy Bentham Room',3:'Bloomsbury Theatre'}
PLATES={1:[1,2,3],2:[4,5],3:[6,7,8]}
for k in PLATES:assert 1<len(PLATES[k])<4
def group(j):return next(i for i,v in PLATES.items()if j in v)
SET={1:'Gordon Street',2:'Oak steps',3:'The invitation',4:'Jeremy Bentham Room',
      5:'Window desk',6:'Box office',7:'The rake',8:'Stalls C8'}
BASE={1:2701,2:2702,3:2702,4:2705,5:2705,6:2706,7:2807,8:2807}
STOP={1:.083,2:.067,3:-.713,4:-.269,5:-1.466,6:-.18,7:-.193,8:-1.352}
PLATE=(2048,858);FPS=24;PART=72;N=576
def name(j):return '%02d   /   %s'%(j,SET[j])
def drawings():
 docs={d['id']:d for d in read(H/'Resections.json')['plates']}
 docs[2807]=read(L/'TheatreCamera.json')
 return docs
def look(eye,subject):
 z=np.asarray(eye)-np.asarray(subject);z=z/np.linalg.norm(z)
 x=np.cross([0,0,1],z);x=x/np.linalg.norm(x)
 return np.stack([x,np.cross(z,x),z],axis=1)
def pose(docs,j,frame,point=None):
 # The move starts and finishes slightly beyond the visible cut.
 t=(frame-1)/(PART-1)
 a=t*math.pi
 v=.45*(t-.5)-.275*cos(a)
 u=1.-4*v*v
 d=docs[BASE[j]]
 b=np.array(d['basis']);o=np.array(d['eye']);right,up,forward=b[:,0],b[:,1],-b[:,2]
 shift=np.zeros(2);focus=0.;fstop=5.6
 if j==1:
  b=look(o,o+forward)
  o=o+right*(-1.51*v+.363)+up*(.39*v+.256)+forward*.683
  lens=43.8;shift=np.r_[.016,.638-.119*v]
 elif j==2:
  o=o+right*(.665*v)+up*(.112*v)+forward*(.344+.466*v)
  shift=np.r_[-.017,.073-.019*v]
  lens=31.39
 elif j==4:
  o=np.r_[2.693-1.042*v,52.418-.265*v,2.773+.199*v]
  b=look(o,[-4.985-.185*v,44.496,3.189-.23*v])
  lens=22.75
 elif j==6:
  o=o+right*(.413*v)+up*(-.189-.118*v)+forward*.084
  b=look(o,np.r_[13.863,87.454-.183*v,3.177-.318*v])
  lens=28.745
 elif j==7:
  o=o+right*(.304*v)+up*(.024+.148*v)+forward*(.077+.12*v)
  b=look(o,o+forward*14+right*(.253-.498*v))
  shift=np.r_[-.034,-.041+.028*v]
  lens=18.743
 else:
  # On each surface the same object remains in scene for the wide shot.
  k=group(j);*xyz,r=positions()[k]
  centre=np.asarray(point if point is not None else xyz)
  R=np.r_[cos(r),sin(r),0.];U=np.r_[-sin(r),cos(r),0.];Z=np.r_[0.,0.,1.]
  if j==3:
   lens=43.5
   o=centre+R*(.066-.162*v)-U*(.292-.049*v)+Z*(.261-.057*v+.019*u)
   target=centre-R*(.016-.025*v)+U*(.005-.014*v)
   focal=centre+U*(.005-.055*v)
   fstop=8.8
  elif j==5:
   lens=39.513
   o=centre+R*(.15*v-.047)-U*(.279+.008*u)+Z*(.236+.076*v)
   target=centre-R*(.03+.034*v)+U*(.007+.016*v)
   focal=centre+U*(.013+.018*v)
   fstop=8.66
  elif j==8:
   lens=46.132
   # An ascending dolly reveals both armrests at the end.
   pull=(v+.5)**1.34 if v>-.5 else v+.5
   o=centre+R*(-.082-.065*v)-U*(.254+.254*pull)+Z*(.239+.567*pull)
   target=centre+R*(.002-.012*v)+U*(.003+.064*pull)
   focal=centre+U*(.001-.015*v)-R*.009
   fstop=9.3
  b=look(o,target)
  focus=float(np.dot(focal-o,-b[:,2]))
 assert abs(np.linalg.det(b)-1)<1e-7 and np.linalg.norm(b@b.T-np.identity(3))<1e-7
 return dict(eye=o,basis=b,lens=lens,shift=shift,focus=focus,stop=fstop)
def animate(o,p):
 from mathutils import Vector,Matrix
 eye=Vector(p['eye']);r=Matrix(p['basis']).to_quaternion()
 if r.w<0:r.negate()
 o.location=eye;o.rotation_mode='QUATERNION';o.rotation_quaternion=r
 c=o.data;c.lens=p['lens'];c.shift_x,c.shift_y=p['shift']
 c.dof.use_dof=p['focus']>0
 if p['focus']:
  c.dof.aperture_blades=9;c.dof.aperture_fstop=p['stop'];c.dof.focus_distance=p['focus']
  c.dof.aperture_rotation=pi/9
def camera(s,j,docs,point,exposure):
 import bpy
 c=bpy.data.cameras.new('Cinema '+name(j));c.sensor_fit='HORIZONTAL';c.sensor_width=36.
 c.clip_start=.009;c.clip_end=1600.;c.passepartout_alpha=1;c.display_size=.034 if j in (3,5,8)else .098
 o=bpy.data.objects.new('C8 • '+name(j),c)
 s.collection.objects.link(o)
 s.use_fake_user=True;s.name=name(j);s.camera=o
 s.render.resolution_x,s.render.resolution_y=PLATE;s.render.resolution_percentage=100
 s.render.pixel_aspect_x=s.render.pixel_aspect_y=1;s.render.fps=FPS;s.render.fps_base=1
 s.render.engine='CYCLES';s.render.use_motion_blur=True;s.render.motion_blur_shutter=.422
 s.render.filepath='//Frames/'+str(j)+'/C8-'
 s.render.image_settings.file_format='PNG';s.render.image_settings.color_depth='16';s.render.image_settings.color_mode='RGB'
 s.render.image_settings.compression=22
 s.view_settings.exposure=exposure
 s.cycles.samples=32;s.cycles.use_animated_seed=False;s.cycles.max_bounces=6
 s.cycles.transparent_max_bounces=12;s.cycles.use_denoising=True
 s.cycles.adaptive_threshold=.029;s.cycles.adaptive_min_samples=8
 s.cycles.device='CPU'
 s.timeline_markers.clear();s.frame_start=1;s.frame_end=PART
 o['Gate']=BASE[j];o['C8']=j;o['Centre']=list(point);o['Place']=NAMES[group(j)]
 s['C8']=j;s['Camera']=o.name;s['First in edit']=(j-1)*PART+1
 for f in range(PART+2):
  p=pose(docs,j,f,point);animate(o,p)
  for data,k in ((o,'location'),(o,'rotation_quaternion'),(c,'shift_x'),(c,'shift_y')):
   data.keyframe_insert(data_path=k,frame=f,group='C8   /   camera')
  if p['focus']:c.keyframe_insert(data_path='dof.focus_distance',frame=f,group='C8   /   focus')
 for obj in (o,c):
  action=obj.animation_data.action
  for layer in action.layers:
   for strip in layer.strips:
    for bag in strip.channelbags:
     for curve in bag.fcurves:
      for key in curve.keyframe_points:key.interpolation='LINEAR'
      curve.update()
 s.frame_set(1)
 return o
def inspect(s,j,docs,point,dg,base):
 from mathutils import Vector
 # Pose and gate are compared after serialisation. Scene BVH is shared
 # between all takes of one venue. Rays include the actual prop and seats.
 o=s.camera;c=o.data
 assert c.type=='PERSP'and s.render.resolution_percentage==100
 assert (s.render.resolution_x,s.render.resolution_y)==PLATE
 assert s.frame_start==1 and s.frame_end==PART and o['C8']==j and s['C8']==j
 assert tuple(s.objects['C8  /  Stalls     •     film prop'].location-Vector(point))==(0.,0.,0.)
 er=dr=fe=0.
 for frame in (1,9,24,37,53,62,72):
  s.frame_set(frame)
  p=pose(docs,j,frame,point)
  er=max(er,float(np.linalg.norm(np.asarray(o.location)-p['eye'])))
  dr=max(dr,float(np.linalg.norm(np.asarray(o.rotation_quaternion.to_matrix())-p['basis'])))
  fe=max(fe,abs(p['lens']-c.lens),abs(p['shift'][0]-c.shift_x),abs(p['shift'][1]-c.shift_y))
  assert c.dof.use_dof==bool(p['focus'])
  if p['focus']:fe=max(fe,abs(p['focus']-c.dof.focus_distance))
 assert max(er,dr,fe)<.000016,(er,dr,fe)
 s.frame_set(1)
 dist=[];centre=[];prop=[];closest=100.
 for frame in range(1,PART+1):
  p=pose(docs,j,frame,point)
  origin=Vector(p['eye'])
  # Six short probes around the camera at every frame guard against
  # accidental contact with the architecture during the move.
  for v in np.r_[np.eye(3),-np.eye(3)]:
   hit,x,_,_,obj,_=base.ray_cast(dg,origin,Vector(v),distance=.103)
   if hit:closest=min(closest,(x-origin).length)
  if frame not in (1,19,37,55,72):continue
  d=[];silhouette=0
  # Sample the silhouette more densely for the insert which pulls all
  # the way out to the armrests. Also test the projection of all vertices.
  macro=j in (3,5,8)
  if macro:
   propobj=s.objects['C8  /  Stalls     •     film prop']
   vr=np.array([v.co[:]for v in propobj.data.vertices])
   bounds=(vr+point-p['eye'])@p['basis']
   xy=(bounds[:,:2]/(-bounds[:,2:])*p['lens']/36-p['shift'])*[1.,-2048/858]+.5
   assert xy.min()>.048 and xy.max()<.952,(j,frame,xy.min(0),xy.max(0))
  for y in np.linspace(-.2,.2,13 if macro else 7):
   for x in np.linspace(-.475,.475,25 if macro else 13):
    centreline=abs(x)+abs(y)<1.e-6
    r=Vector(p['basis']@np.r_[np.r_[x,y]+p['shift'],-p['lens']/36]).normalized()
    hit,at,_,_,obj,_=base.ray_cast(dg,origin,r,distance=220)
    q=(at-origin).length if hit else 220.
    d.append(q)
    if centreline:centre.append(round(q,5))
    if hit and obj.name.startswith('C8  /  Stalls'):silhouette+=1
  dist.append(round(float(np.median(d)),5));prop.append(silhouette)
 print('Inspection',j,'near',round(closest,5),'centre',centre,'stock',prop,'midpoint',dist,flush=True)
 assert min(centre)>.102 and min(dist)>.14 and closest>.025, (j,closest,centre,dist)
 if j in(3,5,8):assert min(prop)>=9,(j,prop)
 return dict(number=j,frames=PART,gates=7,probe_depth=.103,nearest=round(closest,6)if closest<=.103 else None,
    centres=centre,prop=prop,medians=dist,camera_error=[round(float(val),9) for val in (er,dr,fe)])

def opening(site):
 import bpy
 from finder16 import open_scene
 ref=read(H/f'Case{site}.json');assert ref['viewfinder']==read(H/'Finder16.json')['sha256']
 source=WS/'Viewfinder'/(ref['name']+'.blend')
 assert sha(source)==ref['sha256']
 if site==3:
  row=read(L/'Horseshoe.json')
  assert row['files']['source']==ref['sha256'] and row['files']['photo']==sha(L/'TheatreCamera.json')
  source=WS/'Horseshoe.blend'
  assert sha(source)==row['sha256']
 open_scene(source)
 s=bpy.context.scene
 docs=drawings()
 exps={int(scene.name[:4]):scene.view_settings.exposure for scene in bpy.data.scenes}
 if site==3:
  exps={2706:s['Door EV'],2807:s['Stalls EV']}
  s['Audience volume']=row['sha256']
 assert len(exps)=={1:2,2:3,3:2}[site]
 return s,docs,exps,ref
def reset(s):
 import bpy
 for z in list(bpy.data.scenes):
  if z!=s:bpy.data.scenes.remove(z)
 for o in list(bpy.data.objects):
  if o.type=='CAMERA':bpy.data.objects.remove(o,do_unlink=True)
 for m in list(bpy.data.texts):bpy.data.texts.remove(m)
def build(site,save_to,probe=False):
 import bpy
 from pressure import wait_for_view,snapshot
 from stock16 import place
 s,docs,exp,ref=opening(site);reset(s)
 info=place(s,site)
 from interval16 import set_scene
 if site!=3:info['sources']=set_scene(s,site,info['centre'])
 else:
  info['sources']=read(L/'Horseshoe.json')['model']['fittings']
  info['house']=s['Audience volume']
 print('Perforation and supports',site,info,snapshot(),flush=True)
 s['Card']=json.dumps(info,ensure_ascii=False,sort_keys=True)
 s['Source file hash']=ref['sha256']
 s['Film']='C8 / A Seat in Bloomsbury'
 s.render.use_compositing=False;s.render.use_sequencer=False
 s.render.use_persistent_data=False
 s['Guide']='20_London/video/Campus/C8/index.html'
 scenes=[s]+[s.copy()for n in PLATES[site][1:]]
 for a,j in zip(scenes,PLATES[site],strict=True):
  camera(a,j,docs,info['centre'],exp[BASE[j]]+STOP[j])
  a['Location']=ref['name']
 text=bpy.data.texts.new('00   /   C8    •    Start')
 text.write(('C8   /   A SEAT IN BLOOMSBURY\n'+ref['name']+'\n\n'+
    'Use the scene menu for the individual shots. Each take lasts three seconds.\n'
    'Choose the active camera for the exact view. The full-resolution gate is 2048 × 858.\n'
    'All frames are 3D. The paper artwork and relief are packed.\n'
    'The concert and the ticket are fictional props, not for admission.\n'
    'The site is based on a measured-in-image study, not a survey.\n\n'
    '从场景菜单选择镜头。每段 72 帧，24 fps。相机和焦点可以编辑。\n'
    '纸票是虚构演出道具。场地细节由照片推断，请以现场为准。\n'
    'DM Sans © The DM Sans project authors. OFL 1.1.\n'
    'Map data © OpenStreetMap contributors   /   ODbL 1.0 · openstreetmap.org/copyright\n'))
 bpy.context.window.scene=s
 for sc in bpy.data.screens:
  for z in sc.areas:
   a=z.spaces.active
   if z.type=='VIEW_3D':
    a.use_local_camera=False;a.camera=s.camera
    a.region_3d.view_perspective='CAMERA';a.region_3d.view_camera_zoom=2.5
    a.shading.type='SOLID';a.shading.color_type='MATERIAL';a.overlay.show_overlays=False
    a.clip_start=.009;a.clip_end=1600
   if z.type=='TEXT_EDITOR':a.text=text
 if probe:return review(site)
 wait_for_view()
 bpy.context.preferences.filepaths.save_version=0
 assert 'FINISHED'in bpy.ops.wm.save_as_mainfile(filepath=str(save_to),compress=True,relative_remap=True)
def review(site):
 import bpy
 from pressure import snapshot
 docs=drawings();log=read(H/f'Case{site}.json')
 scenes=sorted(list(bpy.data.scenes),key=lambda s:s.name);s=scenes[0]
 assert len(scenes)==len(PLATES[site])and s==bpy.context.scene
 assert not bpy.data.libraries and not[i for i in bpy.data.images if i.source=='FILE'and not i.packed_file]
 print('Review',site,s.name,len(s.objects),snapshot(),flush=True)
 point=json.loads(s['Card'])['centre']
 s.view_layers[0].update()
 dg=bpy.context.evaluated_depsgraph_get()
 readings={}
 for a,j in zip(scenes,PLATES[site],strict=True):
  assert a.name==name(j) and a['Source file hash']==log['sha256']
  assert {o for o in a.objects if o.type!='CAMERA'}=={o for o in s.objects if o.type!='CAMERA'}
  bpy.context.window.scene=a
  a.view_layers[0].update()
  readings[str(j)]=inspect(a,j,docs,point,bpy.context.evaluated_depsgraph_get(),a)
 bpy.context.window.scene=s
 assert sum(r['frames'] for r in readings.values())==PART*len(PLATES[site])
 assert sum(bool(i.packed_file)for i in bpy.data.images)>=2
 return dict(scenes=readings,source=log['sha256'],objects=len(bpy.data.objects),prop=json.loads(s['Card']),
    images=sum(bool(i.packed_file)for i in bpy.data.images),lights=sum(o.type=='LIGHT'for o in s.objects))
def entry(k):
 return L/f'Location{k}.json',LOC/(NAMES[k]+'.blend')
def take(site,check=False,probe=False,retry=False):
 import bpy
 from finder16 import open_scene
 dirs();LOC.mkdir(exist_ok=True,parents=True)
 report,target=entry(site)
 work=target.with_name('.C8-'+str(site)+'.blend')
 if probe:return build(site,work,True)
 if not check and not retry:build(site,work)
 item=target if check else work
 open_scene(item)
 record=review(site)
 if site==3:assert record['prop']['house']==read(L/'Horseshoe.json')['sha256']==sha(WS/'Horseshoe.blend')
 record.update(sha256=sha(item),name=target.name,art=sha(L/'Letterpress.json'),study=sha(H/'Finder16.json'),site=site,
    code={f:sha(D/'tools'/f)for f in ['seats16.py','letterpress16.py','stock16.py','interval16.py','seating16.py']})
 if not check:work.replace(target)
 save(report,record,check)
 print('Checked 3D takes',target.name,record['objects'],flush=True)
if __name__=='__main__':
 import argparse
 parser=argparse.ArgumentParser()
 for v in ('probe','check','retry'):parser.add_argument('--'+v,action='store_true')
 parser.add_argument('places',nargs='+',type=int,choices=(1,2,3))
 opt=parser.parse_args()
 for k in opt.places:take(k,opt.check,opt.probe,opt.retry)

