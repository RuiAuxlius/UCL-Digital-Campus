"""Surgical replacements in a master copy. Name-guarded edits use connected
islands in the site frame. Preserve original datablocks for inspection."""
from pathlib import Path
import math,sys,json
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
from collections import defaultdict
from gordon_cut import ground,levels,local
import bpy, bmesh
D=Path(__file__).resolve().parent.parent
def survey(ob,mod):
 me=ob.data
 v=levels(me).astype('d')
 M=np.array(ob.matrix_world)
 v=local(v@M[:3,:3].T+M[:3,3],mod)
 e=np.empty((len(me.edges),2),'i4');me.edges.foreach_get('vertices',e.ravel())
 n,g=connected_components(csr_matrix((np.ones(len(e),'i1'),e.T),shape=(len(v),len(v))),directed=False)
 lo=np.full((n,3),np.inf);hi=-lo.copy()
 np.minimum.at(lo,g,v);np.maximum.at(hi,g,v)
 return g,lo,hi
def bind_planes():
 # Only these three street instances approach the main windows at Maple.
 # The template remains shared on the rest of the campus. Preserve roots,
 # rotate each point to street coordinates and dress only the inner crown.
 ret=[]
 for key in ('Plane · L2.300','Plane · L2.301','Plane · L2.302'):
  o=bpy.data.objects.get(key)
  assert o and o.instance_collection and 28<o.location.x<35 and -419<o.location.y<-365,(key,str(o))
  orig=o.instance_collection
  crop=bpy.data.collections.new('Pruned • '+key)
  crop.instance_offset=orig.instance_offset;off=np.eye(4)
  off[:3,3]=-np.asarray(orig.instance_offset)
  world=np.asarray(o.matrix_world)@off
  count=0;mn=2000.
  for ob in orig.all_objects:
   assert ob.type=='MESH'and not ob.parent,(ob.name,ob.type)
   M=world@np.asarray(ob.matrix_world)
   v=levels(ob.data).astype('d')
   p=v@M[:3,:3].T+M[:3,3]
   lower=31.907+.015402*(p[:,1]+390.323)
   a=np.maximum(0.,lower+1.027-p[:,0])
   mask=(a>0.) & (p[:,2]>1.30)
   count+=int(mask.sum())
   copy=ob.copy();crop.objects.link(copy)
   if mask.any():
    factor=np.clip((p[:,2]-1.30)/1.011,0.,1.)
    p[:,0]+=factor*(a-1.027*(1.-np.exp(-a/1.027)))
    vv=np.ascontiguousarray((p-M[:3,3])@np.linalg.inv(M[:3,:3]).T,'f4')
    copy.data=ob.data.copy();copy.data.vertices.foreach_set('co',vv.ravel());copy.data.update()
   if (p[:,2]>2.33).any():mn=min(mn,float((p[:,0]-lower)[p[:,2]>2.33].min()))
  o.instance_collection=crop
  ret.append(dict(instance=key,prototype=orig.name,pruned=crop.name,adjusted=count,wall_margin_m=round(mn,4)))
 print('MAPLE ENVELOPE',ret,flush=True)
 return ret
def retain(mod):
 d=bpy.data;cuts=defaultdict(list)
 out={'hidden':[],'islands':[]}
 def hide(ob):
  ob.hide_render=ob.hide_viewport=True
  ob['%s • replaced'%('016' if mod.__name__.endswith('16')else '015' if mod.__name__.endswith('15')else'014')]=mod.name
  out['hidden'].append(ob.name)
 for key in getattr(mod,'HIDE_OBJECTS',()):
  assert key in d.objects,(key,mod.name)
  hide(d.objects[key])
 for rule in getattr(mod,'CUTS',()):
  for name in rule.get('objects',[]):cuts[name].append(rule)
  for collection in rule.get('collections',[]):
   for ob in list(d.collections[collection].all_objects):
    if ob.type=='MESH':cuts[ob.name].append(rule)
    elif ob.type=='FONT':
     v=local(np.array([np.asarray(ob.matrix_world)[:3,3]]),mod)[0]
     bounds=rule['box']
     if ((v>=bounds[:3])&(v<=bounds[3:])).all():hide(ob)
 for name,rules in cuts.items():
  ob=d.objects[name]
  if ob.hide_render:continue
  assert ob.type=='MESH',(name,ob.type)
  group,lo,hi=survey(ob,mod);xyz=.5*(lo+hi)
  active=np.zeros(len(lo),bool)
  for rule in rules:
   bounds=rule['box']
   pick=np.all((xyz>=bounds[:3])&(xyz<=bounds[3:]),axis=1)
   if 'filter' in rule:pick &= rule['filter'](name,lo,hi)
   active |= pick
  if not active.any():continue
  if active.all():
   hide(ob);continue
  old=ob.data
  assert not old.shape_keys
  v=active[group]
  bm=bmesh.new();bm.from_mesh(old)
  bmesh.ops.delete(bm,geom=[j for j,m in zip(bm.verts,v)if m],context='VERTS')
  new=old.copy();new.name=('016 • ' if mod.__name__.endswith('16')else '015 • ' if mod.__name__.endswith('15')else '014 • ')+old.name
  bm.to_mesh(new);bm.free();new.update()
  assert 0<len(new.polygons)<len(old.polygons),(name,len(new.polygons),len(old.polygons))
  ob['015 • uncut' if mod.__name__.endswith('16')else '014 • uncut'if mod.__name__.endswith('15')else'013 • uncut']=old.name;old.use_fake_user=True;ob.data=new
  out['islands'].append(dict(object=name,source=old.name,cut=new.name,removed=int(active.sum()),kept=int((~active).sum()),faces_removed=len(old.polygons)-len(new.polygons)))
 if mod.name=='Institute of Education':
  from shapely import box
  crop=box(377.02,215.04,390.72,227.05 if getattr(mod,'SPLIT',False)else 222.62)
  out['underpass']=[]
  for nm in ('Outer datum • farGrey','Tavistock Square • farPark','Road • asphalt','Flagstone walk • sidewalk','Paint • white','Granite kerb • farLight','Paint • ochre','Footpath • farTile'):
   row=ground(d.objects[nm],crop)
   if row:out['underpass'].append(row)
  assert any(v['object']=='Outer datum • farGrey' for v in out['underpass']),out
 if mod.name=='Ramsay Hall':out['canopies']=bind_planes()
 print('RETAIN',mod.name,len(out['hidden']),'hidden,',len(out['islands']),'recut',out.get('underpass',''),flush=True)
 return out
def audit():
 import csv
 import maths14 as m
 bpy.ops.wm.open_mainfile(filepath=str(D.parent/'10_Master_Scenes/UCL_013.blend'),use_scripts=False,load_ui=False)
 records={};other={}
 with open(D/'tests/Before14/source.tsv')as f:
  for row in csv.DictReader(f,delimiter='\t'):
   n=row['name'];i=int(row['collection_index'])
   if i not in [698,1254,1255,1256,1257,1265,1268,1292]:continue
   if not (ob:=bpy.data.objects.get(n)):continue
   if ob.type=='MESH':
    g,a,b=survey(ob,m);limits=np.hstack([a,b])
   else:
    M=np.asarray(ob.matrix_world)
    q=local(np.asarray(ob.bound_box)@M[:3,:3].T+M[:3,3],m)
    limits=np.hstack((q.min(0),q.max(0)))[None,:]
   records[n]=[i,ob.type,limits.round(4).tolist()]
 for ob in bpy.data.objects:
  if ob.type!='LIGHT':continue
  u=local(np.array([np.array(ob.matrix_world)[:3,3]]),m)[0]
  if -13<u[0]<14 and 0<u[1]<20:other[ob.name]=[u.round(3).tolist(),round(ob.data.energy,2)]
 (D/'tests/Before14/Math.json').write_text(json.dumps(records))
 (D/'tests/Before14/Lights.json').write_text(json.dumps(other))
 print('INSPECTED',len(records),'objects',len(other),'lights',flush=True)
 print('CUT TEST',flush=True)
 import types
 retain(types.SimpleNamespace(name='Institute of Education'))
def test(mods):
 import importlib
 bpy.ops.wm.open_mainfile(filepath=str(D.parent/'10_Master_Scenes/UCL_013.blend'),use_scripts=False,load_ui=False)
 d=bpy.data;report={}
 for m in mods:
  mod=importlib.import_module(m)
  for c in mod.REPLACE:
   assert c in d.collections and len(d.collections[c].all_objects)>1,(m,c)
  r=retain(mod);report[m]=r
  print('RESULT',m,len(r['hidden']),len(r['islands']),flush=True)
 (D/'tests/Before14/edits.json').write_text(json.dumps(report,ensure_ascii=False,indent=1)+'\n')
if __name__=='__main__':
 if sys.argv[1:]:test(sys.argv[1:])
 else:audit()
