"""A small directly-openable Blender volume per venue. Each extraction
materialises all of its own libraries, meshes, textures and calibrated cameras.
This lets a low-memory laptop avoid synchronising all three places at once.
"""
from pathlib import Path
import json,sys,argparse,os,hashlib
import numpy as np
import bpy
from finder16 import D,L,T,ROOT,OUT,DOC,CHECK,data,digest,open_scene,check_ray,world,wait_for_view,snapshot
from refit16 import groups
FILES=ROOT/'Viewfinder'
INDEX=T/'Cases16.json'
NAMES=['Student Centre','Jeremy Bentham Room','Bloomsbury Theatre']
DEFAULTS=[2702,2703,2706]
def pack(i,doc,to):
 wait_for_view()
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.context.preferences.filepaths.save_version=0
 d=bpy.data; start=list(d.scenes)
 with d.libraries.load(str(OUT),link=False)as(a,b):
  b.scenes=[n for n in a.scenes if int(n[:4])in doc]
  b.texts=[n for n in a.texts if 'Frame guide'in n]
 assert len(b.scenes)==len(doc)
 for s in b.scenes:s.use_fake_user=True
 if i==1:
  import court16
  court16.append(b.scenes)
 if i==2:
  import arcade16
  arcade16.apply(b.scenes)
 s=next(s for s in b.scenes if int(s.name[:4])==DEFAULTS[i-1])
 bpy.context.window.scene=s
 for old in start:d.scenes.remove(old)
 for screen in d.screens:
  for area in screen.areas:
   a=area.spaces.active
   if area.type=='TEXT_EDITOR'and b.texts:a.text=b.texts[0]
   if area.type!='VIEW_3D':continue
   a.clip_start=.018;a.clip_end=1600.;a.overlay.show_overlays=False
   a.shading.type='SOLID';a.shading.color_type='MATERIAL'
   a.shading.show_cavity=True;a.shading.cavity_type='WORLD';a.use_local_camera=False
   a.region_3d.view_perspective='CAMERA';a.region_3d.view_camera_zoom=1.
 s.view_layers[0].update()
 bpy.ops.file.pack_all()
 bpy.ops.wm.save_as_mainfile(filepath=str(to),compress=True)
 print('Saved volume',i,len(d.objects),snapshot())
def corners(s,label,zone):
 out=[]
 for o in s.objects:
  if not o.name.startswith(label) or o.type!='MESH' or not any(zone in k.name for k in o.users_collection):continue
  v=world(o)
  for g in groups(o):
   p=v[g]
   out.append([p.min(0),p.max(0)])
 return np.array(out)
def sc(s,doc):
 seat,rail,centre,pitch,elevation=doc[2702]['fabrication']
 lights=[o for o in s.objects if o.instance_collection and o.name.startswith('SC16 • Drum')and 74.<o.matrix_world.translation.y<75.]
 assert len(lights)==5
 linen=[o for o in s.objects if o.type=='LIGHT'and 'Linen shade 'in o.name and o.name.split('|')[-1].strip().split('.')[0][-2:]in ('01','02','03','04','05')]
 assert len(linen)==5
 coords_light=np.asarray([o.matrix_world.translation[:] for o in linen])
 coords_mesh=np.asarray([o.matrix_world.translation[:] for o in lights])
 offset=coords_light[np.argsort(coords_light[:,0])]-coords_mesh[np.argsort(coords_mesh[:,0])]
 misalignment=float(np.max(abs(offset-np.array([0,0,-.181]))))
 print('Lamp xyz under shade (m)',offset.round(6).tolist(),flush=True)
 assert misalignment<.00035,offset
 assert sum(o.type=='EMPTY'and bool(o.instance_collection)and abs(o.matrix_world.translation.y-79.1)<.015 and abs(o.matrix_world.translation.z-4.916)<.014 for o in s.objects)==3
 points=np.array([list(o.matrix_world.translation)for o in lights])
 x=np.sort(points[:,0])
 errors=[np.max(np.abs(x-(centre+(np.arange(5)-2)*pitch))),np.max(np.abs(points[:,2]-elevation))]
 lip=corners(s,'Seat lip','Honed limestone')
 assert len(lip)==6
 errors.append(np.max(np.abs(lip[:,1,0]+.007-seat)))
 nose=corners(s,'Mitred fillet','Honed limestone')
 assert len(nose)==108
 errors.append(abs(nose[:,0,0].min()-.002-seat))
 railpts=corners(s,'Bent oak rail','Paired timber')
 assert len(railpts)>=2
 errors.append(abs((railpts[:,0,0].min()+railpts[:,1,0].max())*.5-rail))
 coords=corners(s,'Cord','Linen pendant')
 cl=coords[coords[:,1,1]>74]
 assert len(cl)==5
 errors.append(np.max(np.abs(cl[:,0,2]-elevation-.17*.566)))
 print('Drums, lips, rails, suspension fit',errors,flush=True)
 assert max(errors)<.00035
 return dict(linen=len(linen),lamp_error_mm=round(misalignment*1000,5),roses=3,drums=len(lights),lips=len(lip),fillets=len(nose),max_mm=round(1000*max(errors),4))
def jb(s,doc):
 local=[a for a in s.objects if a.type=='LIGHT' and a.name.startswith('Finder / ')]
 assert len(local)==18
 mats=[m for m in bpy.data.materials if m.name.startswith('Finder / ')]
 assert len(mats)==4 and all(m.users and m.use_nodes for m in mats)
 g=corners(s,'Door glass','Lift and curved')
 assert len(g)==2 and np.max(abs(g[:,1,0]-g[:,0,0]-.01))<.00002
 return dict(lights=len(local),glazing=len(g),finishes=sorted(m.name for m in mats))
def bt(s,doc):
 dt,low,high,wc,hc,hs,dh,dw=doc[2706]['fabrication']
 glass=corners(s,'Backlit face','Ticket windows')
 assert len(glass)==1
 c=glass[0].mean(axis=0)
 errors=[abs(c[0]+dt-(13.994-.415)),abs(glass[0,0,2]-low),abs(glass[0,1,2]-high)]
 hub=corners(s,'Hub','Ticket windows')
 assert len(hub)==1
 errors.extend(abs(hub[0].mean(axis=0)[1:]-[86.846-wc,hc]))
 band=corners(s,'Headband','Ticket windows')
 assert len(band)==1
 errors.append(abs(band[0,:,1].mean()-(86.846-hs)))
 errors.append(abs(band[0,1,2]-(3.014+.119+.0087+dw)))
 shelf=corners(s,'Timber ledge','Ticket windows')
 assert len(shelf)==1
 errors.append(abs(shelf[0,:,2].mean()-2.779-dw))
 assert sum(bool(o.instance_collection and o.instance_collection.name.startswith(('Asset · BT16 chair ','Asset · BT16 open'))) for o in s.objects)==497
 print('Acrylic, clock, headset, return',errors,flush=True)
 assert max(errors)<.00065
 return dict(chairs=497,sign_mm=round(1000*(high-low),2),max_mm=round(max(errors)*1000,4))
def inspect(i,doc,to):
 open_scene(to)
 ref=data(CHECK)
 opened=sorted(list(bpy.data.scenes),key=lambda s:s.name)
 assert len(opened)==len(doc)and not bpy.data.libraries
 assert not [i.name for i in bpy.data.images if i.source=='FILE'and not i.packed_file]
 assert all(s['Study']==ref['rays'] and s['Base']==ref['source'] for s in opened)
 other=()
 if i==2:
  import arcade16
  other=(bpy.data.collections[arcade16.LAYER].objects[arcade16.GATE],)
 cams=[check_ray(s,doc[int(s.name[:4])],other)for s in opened]
 assert cams==[c for c in ref['cameras'] if c['id']in doc]
 s=next(s for s in opened if int(s.name[:4])==DEFAULTS[i-1])
 assert bpy.context.scene==s,bpy.context.scene.name
 s.view_layers[0].update()
 verify=[sc,jb,bt][i-1](s,doc)
 if i in (1,2):
  col=bpy.data.collections[s['Context']]
  assert col['Archive']==data(T/'Return16.json')['sha256']
  assert len(col.all_objects)==ref['adjustments'][str(i)]['edge']
  verify['context']=len(col.all_objects)
 if i==1:
  import court16
  verify['across']=court16.inspect(s)
 if i==2:
  import arcade16
  verify['interior']=arcade16.check(s)
 if i==3:
  verify['bulbs']=sum(o.type=='LIGHT'and o.name.startswith('Fascia ') for o in s.objects)
  assert verify['bulbs']==24,verify
 return dict(name=NAMES[i-1],sha256=digest(to),viewfinder=digest(OUT),bytes=to.stat().st_size,
  lenses=cams,packed=sum(i.packed_file is not None for i in bpy.data.images),objects=len(bpy.data.objects),
  lamps=len(bpy.data.lights),cases=verify)
def main():
 p=argparse.ArgumentParser()
 p.add_argument('venues',type=int,choices=(1,2,3),nargs='+')
 p.add_argument('--check',action='store_true');p.add_argument('--retry',action='store_true')
 opt=p.parse_args()
 assert digest(OUT)==data(CHECK)['sha256']
 FILES.mkdir(parents=True,exist_ok=True)
 index={}
 for i in opt.venues:
  doc={v['id']:v for v in data(DOC)['plates'] if v['site']==i}
  path=FILES/(NAMES[i-1]+'.blend')
  temp=FILES/('.pending'+str(i)+'.blend')
  log=T/('Case'+str(i)+'.json')
  if not opt.check:
   if not opt.retry:pack(i,doc,temp)
   report=inspect(i,doc,temp)
   temp.replace(path)
   log.write_text(json.dumps(report,ensure_ascii=False,indent=1)+'\n')
  else:
   report=inspect(i,doc,path)
   assert data(log)==report
  print('Checked',path.name,len(doc),report['cases'],report['bytes'],flush=True)
  index[path.name]=report
 if set(opt.venues)=={1,2,3}and opt.check:
  INDEX.write_text(json.dumps(index,ensure_ascii=False,indent=1)+'\n')
if __name__=='__main__':main()
