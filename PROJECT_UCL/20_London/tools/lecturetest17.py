"""On-geometry inspection of High Windows, repeated after reload."""
from collections import Counter
import json,math
import bpy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from refit16 import groups,world
from letterpress16 import D,sha,read
import listeners17 as people
import terrace17
def append(parts,o,M=None):
 v,f=parts
 a=len(v);w=world(o)
 if M is not None:w=w@M[:3,:3].T+M[:3,3]
 v.extend(w.tolist())
 for p in o.data.polygons:f.append([a+i for i in p.vertices])
def floor_test(s,chairs):
 # Measure the four separate rubber feet on each seat. Use the local
 # top of the maple, the infill at board ends and the small metal hatches.
 d=([],[])
 for o in bpy.data.collections['01 • Polished maple and thresholds'].objects:
  if o.type=='MESH':append(d,o)
 floor=BVHTree.FromPolygons(*d)
 offsets={};ranges=[]
 for q in chairs:
  col=q.instance_collection
  if col.name not in offsets:
   o=next(t for t in col.objects if t.name.startswith('Foot •'))
   w=world(o)
   feet=[Vector((*w[ids,:2].mean(0),np.min(w[ids,2])))for ids in groups(o)]
   assert len(feet)==4
   offsets[col.name]=feet
  for u in offsets[col.name]:
   p=q.matrix_world@u
   # A 27.6 mm rubber pad bridges narrow seams between floor strips.
   samples=[]
   for dx,dy in ((0.,0.),(.009,0.),(-.009,0.),(0.,.009),(0.,-.009)):
    hit,normal,index,gap=floor.ray_cast(p+Vector((dx,dy,.054)),(0,0,-1),.063)
    assert hit is not None,(p,q.name)
    samples.append(p.z-hit.z)
   ranges.append(min(samples))
 delta=(np.array(ranges)*1000).round(4)
 print('Chairs',len(ranges),'feet • mm above maple',np.percentile(delta,[0,5,50,95,100]),flush=True)
 assert len(ranges)==440 and delta.min()>-1.3 and delta.max()<2.5
 return floor,dict(contacts=len(ranges),low=float(delta.min()),high=float(delta.max()))
def scan(s,chairs,floor,act):
 c=bpy.data.collections[people.TITLE]
 roles=people.rigged(c)
 assert len(roles)==5
 sets={};a=Counter();gaps=[];witness={}
 for key,o,rig in roles:
  q=s.objects[act['arrangement'][key]]
  assert rig['Placed on']==q.name
  x,y,z=q.location
  d=([],[]);near=[];index=[]
  for v in chairs:
   if abs(v.location.x-x)<.93 and -.4<v.location.y-y<1.336:
    for t in v.instance_collection.objects:
     if t.type=='MESH':
      append(d,t,np.asarray(v.matrix_world))
      index.extend([t.name+' on '+v.name]*len(t.data.polygons))
    near.append(v.name)
  # Include the draped winter clothing, book and loose bag geometry.
  for t in bpy.data.collections['06 • Eleven rows for a public lecture'].objects:
   if t.type=='MESH':
    append(d,t);index.extend([t.name]*len(t.data.polygons))
  witness[key+' names']=index
  sets[key]=(BVHTree.FromPolygons(*d),q,[tuple(p.vertices)for p in o.data.polygons],
             [people.weights(o,j)>.78 for j in (0,1)])
  a['chairs in reach']+=len(near)
  witness[key]={'chair':q.name,'contacts':[],'overlap':[]}
 for frame in [1,12,24,36,48,60,72]:
  s.frame_set(frame);s.view_layers[0].update()
  for key,o,rig in roles:
   obstacles,q,faces,masks=sets[key]
   w=people.points(o);body=BVHTree.FromPolygons(w.tolist(),faces)
   hits=body.overlap(obstacles)
   a['body samples']+=1
   if hits:
    if frame==1:print('Touch',key,Counter(witness[key+' names'][j] for _,j in hits),flush=True)
    h=np.array([w[i]for i in faces[hits[0][0]]]).mean(0)
    witness[key]['overlap'].append([frame,len(hits),people.mm(h-q.location[:])])
   a['overlap']+=len(hits)
   for m in masks:
    p=w[m];v=p[p[:,2].argmin()]
    pt,_,__,gap=floor.ray_cast(Vector(v)+Vector((0.,0.,.052)),(0,0,-1),.088)
    assert pt,(key,v)
    gaps.append(float(v[2]-pt.z))
    a['sole samples']+=1
   witness[key]['contacts'].append(people.mm(gaps[-2:]))
 for key in list(witness):
  if key.endswith(' names'):del witness[key]
 print('Positioned',a,'feet',people.mm([min(gaps),max(gaps)]),{k:v['overlap'][:2]for k,v in witness.items()},flush=True)
 s.frame_set(36);s.view_layers[0].update()
 assert a['overlap']==0
 assert min(gaps)>=-.0004 and max(gaps)<.005
 return dict(a,marks=witness)
def gallery(s):
 j=read(D/'fronts/bentham16_arc.json')
 objs=[o for o in bpy.data.collections['JB    /    Interior arcade'].objects if o.type=='MESH']
 assert len(set((o['Toward'],o['Opening'])for o in objs))==8
 dg=bpy.context.evaluated_depsgraph_get()
 t=Counter()
 for o in objs:
  side=o['Toward'];i=o['Opening']-1
  x=side*abs(j['axis']);y=np.mean(j['opening'][i])
  for dz in (-.04,.04):
   eye=Vector((x-1.25*side,y,j['floor']+j['spring']+j['rise']+dz))
   hit,pt,_,__,obj,M=s.ray_cast(dg,eye,Vector((side,0,0)),distance=2.5)
   if dz>0:
    assert hit and obj.name==o.name
    t['crown']+=1
   elif o['Blind']:
    assert hit and obj.name.startswith('Existing lift enclosure');t['blind']+=1
   else:assert not hit;t['clear']+=1
 assert (t['crown'],t['clear'],t['blind'])==(8,7,1)
 L,R,H=terrace17.aperture()
 for x in np.linspace(L+.21,R-.21,6):
  for h in (1.18,2.17,3.006):
   hit,pt,_,__,obj,M=s.ray_cast(dg,Vector((x,54.872,h)),Vector((0.,1.,0.)),distance=1.275)
   assert not hit,(x,h,obj)
   t['passage']+=1
 # Independent return view of the portland screen. Shoot across the
 # upper tier so the ray goes beyond the screen rather than hitting a
 # spurious solid or covering quad.
 for i in range(14):
  for du in (9,29):
   x=terrace17.setting(323+58.79*i+du)
   hit,pt,_,__,obj,M=s.ray_cast(dg,Vector((x,54.88,12.72)),Vector((0.,1.,0.)),distance=.992)
   assert not hit,(x,obj)
   t['open lights']+=1
 print('Arcade, passage and screen',t,flush=True)
 return dict(t)

def outdoor(s,verbose=True):
 import recess17
 c=bpy.data.collections[recess17.TITLE]
 walking=[o for o in c.objects if o.type=='MESH']
 assert len(walking)==8
 # The same camera that located two outer fanlights in Viewfinder.
 # The lantern must not obscure either of them, or the JBR exit.
 d=bpy.context.evaluated_depsgraph_get();results=Counter()
 for h in (1.378,2.018,2.669):
  for y in [48.884,49.37,49.929]:
   hit,where,n,_,obj,M=s.ray_cast(d,Vector((-13.413,y,h)),Vector((-1.,0.,0.)),distance=3.5)
   assert not hit,(y,h,where,obj)
   results['threshold']+=1
 # Oblique rays beneath the gallery need a real wall behind the lower
 # colonnade. Start beyond the balusters, so the rail cannot mask gaps.
 for y in [30.,32.4,34.5,35.7,37.2,38.8,40.2,42.,44.,46.4]:
  for h in (-1.084,-2.407):
   hit,pt,n,_,obj,M=s.ray_cast(d,Vector((-15.669,y,h)),Vector((1.,0.,0.)),distance=4.68)
   assert hit,(y,h)
   results['lower cloister']+=1
 # Each occupied volume checked against its local static obstacles.
 by={'seated':([],[]),'walking':([],[])}
 for o in bpy.data.collections[terrace17.COURT].all_objects:
  if o.type!='MESH':continue
  if any('Loose seats and tables'in c.name for c in o.users_collection):append(by['seated'],o)
  if any('Corner lantern'in c.name for c in o.users_collection):append(by['walking'],o)
 for o in bpy.data.collections['02 Two return stairs'].objects:
  if o.name.startswith(('Iron post','Stair rail')):append(by['walking'],o)
 bvh={k:BVHTree.FromPolygons(*q)for k,q in by.items()}
 faces={o.name:[tuple(p.vertices)for p in o.data.polygons]for o in walking}
 touches=Counter()
 for frame in (1,12,24,36,48,60,72):
  s.frame_set(frame);s.view_layers[0].update();actors=[]
  for o in walking:
   v=people.points(o)
   t=BVHTree.FromPolygons(v.tolist(),faces[o.name])
   k='seated'if o['study']in recess17.REST else 'walking'
   hit=t.overlap(bvh[k])
   if hit:touches[o['study']]+=len(hit)
   for old in actors:assert not t.overlap(old),o.name
   actors.append(t);results[k]+=1
 s.frame_set(36);s.view_layers[0].update()
 print('Interval',results,touches,flush=True)
 assert not touches,touches
 return dict(results)
