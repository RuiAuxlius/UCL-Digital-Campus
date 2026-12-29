"""Extract the actual camera, actor root and vehicle animation channels from Blender."""
from pathlib import Path
import sys,json,numpy as np
D=Path(__file__).resolve().parent
sys.path[:0]=[str(D/'architecture')]
import circulation as lanes
def curves(o):
 if not o.animation_data or not o.animation_data.action:return {}
 return {(c.data_path,c.array_index):c for l in o.animation_data.action.layers for st in l.strips for bag in st.channelbags for c in bag.fcurves}
def export(s,meta):
 import bpy
 cams={};names={};walkers={}
 def times(ob,n,rotation=False):
  cn=curves(ob);q=[]
  for path,j in [('location',0),('location',1),('location',2)]+([('rotation_euler',2)] if rotation else []):
   c=cn.get((path,j),None)
   if c is not None:q.append(np.fromiter((c.evaluate(f)for f in range(1,n+1)),dtype='f4',count=n))
   else:q.append(np.full(n,getattr(ob,path)[j],'f4'))
  return np.column_stack(q)
 for o in s.objects:
  if o.type=='EMPTY'and o.get('walk_id') is not None:walkers[o['walk_id']]=o
  if o.type!='CAMERA':continue
  k=o.name.split(' ·')[0].split(' ')[-1]
  if not k.isdigit():continue
  # The full cut (1799) includes every pose in the shot cameras at its true time.
  if 1801<=int(k)<=1817 and meta.get('feature'):continue
  key=str(int(k));n=int(o.get('frames',{11:2688,21:3840,28:1440,120:1440}.get(int(k),1)))
  names[key]=o.name;cams[key]=times(o,n)if o.animation_data else np.array([o.location])
 k=meta['name'];out=D/'logs'
 np.savez_compressed(out/(k+'_eyes.npz'),**cams)
 (out/(k+'_eyes.json')).write_text(json.dumps(names,ensure_ascii=False))
 count=max(len(v) for v in cams.values())
 allcars={}
 for item in meta.get('traffic',[]):
  col=bpy.data.collections[item['label']]
  ob=next(o for o in col.objects if o.instance_collection and o.instance_collection.name=='Asset · '+item['asset']['name'])
  allcars['t%d'%item['id']]=times(ob,count,True)
 for rider in meta.get('cycles',[]):
  allcars['b%d'%rider['id']]=times(bpy.data.objects[rider['node']],count,True)
 assert len(walkers)==len(meta.get('actors',[]))
 for i,o in walkers.items():
  allcars['p%d'%i]=times(o,count if o.animation_data else 1)
 if allcars:np.savez_compressed(out/(k+'_motion.npz'),**allcars)
 return len(cams),len(walkers)
def probes(plan):
 routed=[]
 for r in plan:
  if not r.get('circuit'):
   routed.append((np.zeros(1),np.array([r['stand'][:3]])));continue
  L,T=lanes.period(r);ts=np.linspace(0.,1.,max(3,1+int(np.ceil(L/.11))))[:-1]
  pos=lanes.poses(r,((ts-r['phase'])%1)*T)[0]
  routed.append((ts,pos))
 return routed
def floors(tree,plan,path,label,output,verbose=True):
 from mathutils import Vector
 names=[];ids={};data={};flags=[];total=0;checks=[]
 for iden,((ts,where),role)in enumerate(zip(path,plan)):
  events=[];ground=[];materials=[];clear=[];total+=len(ts)
  for j,q in enumerate(where):
   x,y,z=map(float,q);v=Vector((x,y,z+.295))
   pt,n,i,d=tree.ray_cast(v,(0,0,-1),.686)
   name=label(i)
   if name not in ids:ids[name]=len(names);names.append(name)
   materials.append(ids[name])
   ground.append(pt.z if pt is not None else 9.)
   if j%3==0:
    for h,r in ((.37,.127),(.961,.243),(1.52,.218)):
     hit,n,k,d=tree.find_nearest(Vector((x,y,z+h)),r)
     if hit is not None and len(events)<5:events.append([j,round(float(d),3),label(k)])
  g=np.array(ground);e=where[:,2]-g
  data[str(iden)]=np.column_stack([ts,where,g,materials])
  v=list(dict.fromkeys(names[k]for k in materials))
  record=dict(id=iden,name=role['place'],role=role['role'],min=round(float(e.min()),4),max=round(float(e.max()),4),footprints=len(g),surfaces=v,obstructions=events)
  checks.append(record)
  if events or e.max()>.042 or e.min()<-.042:
   flags.append(iden)
   if verbose:print('Feet',iden,role['place'],round(float(e.min()),3),round(float(e.max()),3),v[:4],events[:1],flush=True)
 np.savez_compressed(output.with_suffix('.npz'),**data)
 rep={'flags':flags,'total':total,'surfaces':names,'results':checks}
 output.with_suffix('.json').write_text(json.dumps(rep,ensure_ascii=False,indent=1))
 return {'actors':len(plan),'events':len(flags),'footprints':total,'flags':flags}
