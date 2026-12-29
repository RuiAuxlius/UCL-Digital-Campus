"""Bring the same modeled midsummer sky to three C8 cameras.
The cloudy comparison remains reproducible. Only apply after using the
overcast location as the control in video/c8window16.py.
"""
from pathlib import Path
import bpy,json,numpy as np,math,sys,os
from mathutils import Vector
from pressure import snapshot,wait_for_view
from firstlight16 import panes,solar,tune,open_scene
from finishes16 import bs
from seats16 import sha,read,save,L,H,WS,entry,LOC,D,T,take,review as old_review
import boulevard16 as bd
HOLD=D/'tests/C8/Window/Overcast'
MOVIE=H/'C8/Daybreak.json'
OPTICS=H/'SunPaths.json'
KEY='Ripple'
EV=(-1.458,-.146,-.873)
def stash():
 import shutil
 ref,source=entry(1)
 if 'solar'in read(ref)['prop']:
  assert read(ref)['prop']['solar']['overcast']==sha(HOLD/'Location1.json')
  return
 def keep(old,to):
  to.parent.mkdir(parents=True,exist_ok=True)
  if not to.exists():shutil.copyfile(old,to)
  assert sha(old)==sha(to)
 assert sha(source)==read(ref)['sha256']
 keep(ref,HOLD/ref.name);keep(source,HOLD/source.name)
 for j in range(1,4):
  for i in [36,37]:
   item=T/'cycles/pilot'/f'{j:02d}'/f'F{i:03d}.png'
   meta=read(item.with_suffix('.json'))
   assert meta['sha256']==sha(item)and meta['state']['volume']==sha(ref)
   for f in (item,item.with_suffix('.json')):keep(f,HOLD/f.parent.name/f.name)
 print('Overcast control',sha(HOLD/'Location1.json'),flush=True)
def sky(s):
 grad=next(n for n in s.world.node_tree.nodes if n.type=='VALTORGB').color_ramp
 for e,rgb in zip(grad.elements,[(.938,1.176,1.534),(.326,.693,1.478),(.092,.326,.877),(.047,.178,.583)],strict=True):
  e.color=(*rgb,1.)
def linked_parts(group):
 total=set(group.all_objects);fringe=list(total)
 while fringe:
  k=fringe.pop()
  if k.instance_collection:
   fresh=set(k.instance_collection.all_objects)-total
   total.update(fresh);fringe.extend(fresh)
 return len(total)
def fit(scenes,ev):
 # Both elevations, the three new street groups and all people are in
 # campus metres. Keep the same sky on both sides of the door.
 before=set(bpy.data.objects)
 add=bd.add(scenes);gain=len(set(bpy.data.objects)-before)
 print('Garden',gain,'data objects including',linked_parts(add)-len(add.all_objects),'prototype children',flush=True)
 assert linked_parts(add)==gain
 g=panes()
 for m in bpy.data.materials:
  if m.name not in g:continue
  p=bs(m)
  p.inputs['Roughness'].default_value=.039
  p.inputs['Coat Roughness'].default_value=.012
  p.inputs['Coat IOR'].default_value=1.785
 assert len(g)==3
 for s,b in zip(scenes,ev,strict=True):
  sky(s)
  study=tune(s,KEY);s.view_settings.exposure=float(b)
  s['Solar study']='Gordon Street   /   midsummer   /   11.52 UTC'
 study.pop('ev')
 return dict(log=sha(OPTICS),time=study,ev=list(ev),glass=g,garden=sha(bd.BOOK),objects=len(add.all_objects),group_and_assets=gain,
  scripts={p:sha(D/'tools'/p)for p in ['daymark16.py','firstlight16.py','boulevard16.py','daybreak16.py']})
def receipt(scenes,spec):
 assert spec['log']==sha(OPTICS) and spec['garden']==sha(bd.BOOK)
 assert all(sha(D/'tools'/p)==q for p,q in spec['scripts'].items())
 cross=read(OPTICS)
 assert cross['model']==read(H/'Case1.json')['sha256'] and sum(bool(r) for r in cross['june'])==55
 assert sha(D/'climate/physics.hpp')==cross['physics']and cross['source']==spec['scripts']['daymark16.py']
 assert cross['garden']==spec['garden']
 ref=spec['time'];vec,az,alt=solar(ref['day'],ref['utc_minute']/60)
 assert (ref['day'],ref['utc_minute'])==(172,712)
 row=next(r for r in cross['june']if r[3]==712)
 assert np.max(abs(np.array(row[6])-vec))<.000001 and row[0:2]==[9,5]
 assert all(abs(float(s.view_settings.exposure)-e)<1e-6 for s,e in zip(scenes,spec['ev'],strict=True))
 ids=sorted([m.name for m in bpy.data.materials if m.node_tree and m.node_tree.nodes.get('Solar shadow at pane')])
 assert ids==spec['glass']
 for s in scenes:
  assert s['Gordon Street garden']==spec['garden']
  assert s['Clock study']==KEY and list(s['Clock date'])==[172,712]
  assert bd.NAME in s.collection.children
  garden=bpy.data.collections[bd.NAME]
  assert len(garden.all_objects)==spec['objects']==read(bd.BOOK)['objects']
  assert linked_parts(garden)==spec['group_and_assets']
  e=next(o for o in s.objects if o.type=='LIGHT'and o.data.type=='SUN')
  assert np.linalg.norm(np.array(e.matrix_world.to_3x3()@Vector((0,0,1)))-vec)<1e-5
  assert abs(e.data.energy-ref['key'])<.0001
  assert abs(s.world.node_tree.nodes.get('Background').inputs['Strength'].default_value-ref['sky'])<.0001
 # Check the fourteen sunny probes against the scene ray tracer. Record
 # actual pane crossings separately from first-hit visibility in the BVH.
 p=np.asarray(read(D/'tests/Forum16/Paths.json')['points'])
 s=scenes[0];bpy.context.window.scene=s;s.view_layers[0].update()
 dg=bpy.context.evaluated_depsgraph_get()
 tracks=[];passed=[]
 for idx in row[7]:
  u=Vector(p[idx]);v=Vector(vec)
  ids=[]
  for i in range(18):
   ok,f,_,face,ob,_=s.ray_cast(dg,u,v,distance=120.)
   if not ok:break
   ids.append(ob.name)
   u=f+v*.0009
  tracks.append([idx,ids])
  if len(ids)==2 and all(n.startswith('Laminated rooflight')for n in ids):passed.append(idx)
 print('June sightlines',tracks,flush=True)
 assert len(passed)>=11 and sum(k<216 for k in passed)>=7
 return dict(facade_count=len(scenes),path=ref,grid=row[:2],sections=tracks,through=passed)
def make():
 stash()
 ref,target=entry(1);f=HOLD/target.name
 assert sha(f)==read(HOLD/ref.name)['sha256']
 open_scene(f)
 batch=sorted(list(bpy.data.scenes),key=lambda s:s.name)
 info=fit(batch,EV);info.update(overcast=sha(HOLD/ref.name),parent=sha(f))
 for s in batch:
  props=json.loads(s['Card']);props['solar']=info;s['Card']=json.dumps(props,ensure_ascii=False,sort_keys=True)
 s=batch[0];bpy.context.window.scene=s
 print('Settings',info,snapshot(),flush=True)
 receipt(batch,info)
 if '--test'in sys.argv:return
 wait_for_view()
 bpy.context.preferences.filepaths.save_version=0
 work=target.with_name('.C8-1.blend')
 assert 'FINISHED'in bpy.ops.wm.save_as_mainfile(filepath=str(work),compress=True,relative_remap=True)
 take(1,retry=True)
 review(False,opened=True)
def review(check=True,opened=False):
 ref,target=entry(1);rec=read(ref)
 assert rec['sha256']==sha(target)
 if not opened:open_scene(target)
 batch=sorted(list(bpy.data.scenes),key=lambda s:s.name)
 info=json.loads(batch[0]['Card'])['solar']
 assert info==rec['prop']['solar']
 assert info['parent']==sha(HOLD/target.name)and info['overcast']==sha(HOLD/ref.name)
 assert read(HOLD/ref.name)['sha256']==info['parent']and info['ev']==list(EV)
 assert rec['objects']==read(HOLD/ref.name)['objects']+info['group_and_assets']
 test=receipt(batch,info)
 save(MOVIE,dict(selection=info,verification=test,report=sha(ref),model=sha(target)),check)
 print('June film model',len(test['through']),'consistent through the skylight',snapshot(),flush=True)
if __name__=='__main__':
 if '--check'in sys.argv:review()
 elif '--stash'in sys.argv:stash()
 else:make()
