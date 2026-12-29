"""Build the Wilkins refectory module and test its cameras on a small working set.
Use --save ONLY to save a temporary studio proof. No user file is opened.
"""
import os,sys,json,math,time
from pathlib import Path
D=Path(__file__).resolve().parents[1];R=D.parent
sys.path[:0]=[str(D/'architecture'),str(D),str(R/'19_Campus'),str(R/'04_Scripts')]
import numpy as np
import geo as g,campus_api as cap,refectory as rf
import central,wings,wilkins_inside, gallery
from sightlines import camera
from collections import defaultdict
def report():
 print('Counts',len(g.DATA),len(g.REFS),sum(len(r[2]) for r in g.DATA.values()),len(g.TEXT),len(cap.CAMERAS),len(cap.ROUTES))
 print('Groups',len(set(k[1]for k in g.DATA)),'unresolved',set(q[2]for q in g.REFS)-set(k[0]for k in g.DATA))
full='--full' in sys.argv
base=[wilkins_inside,gallery,rf]
import peacegarden
cap.begin(base+[peacegarden])
for m in [central,wings]:
 if m.mesh==cap._orig:m.mesh=g.mesh
g.group('01 Site / Datum')
g.box('London ground',(0,0,-.47),(680,610,.5),'aggregate')
g.box('Main precinct',(0,7,-.15),(164,151,.24),'mortar')
if full:
 wings.masses();central.eastern_range();central.garden()
 for k in list(g.DATA):
  if not k[1].startswith(('06 Main Library','03 Wilkins / North Cloister','03 Wilkins / South Cloister','10 Central Campus / Bloomsbury Theatre','01 Site','10 Central Campus / Japanese Garden')):del g.DATA[k]
 g.REFS.clear();g.TEXT.clear()
cap.finish()
if full:
 # Cover the through route to both entrances in this proof without building several floors of the library.
 g.group('00 Context')
 g.box('North Cloister',(rf.PORT,18.4,.548),(22,8.82,.312),'glCeramic')
 import gallery_ground as cl
 cl.lightwell(rf.Room(rf.PORT,22.743,0,rf.G),5)
rf.build()
report()
if '--no-bpy'in sys.argv:sys.exit(0)
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
if '--save' in sys.argv:
 import finishes,interiors
 finishes.PALETTE.update({**interiors.PALETTE,**gallery.PALETTE,**rf.PALETTE})
 g.compile_scene(interiors.material)
else:
 def mat(k):return bpy.data.materials.get(k)or bpy.data.materials.new(k)
 g.compile_scene(mat)
for ob in bpy.data.objects:
 for m in ob.modifiers:
  if m.type=='BEVEL':m.show_viewport=False
def trace():
 dg=bpy.context.evaluated_depsgraph_get()
 rr={};points=[]
 for n,v in cap.ROUTES.items():
  fs,p,*_=camera(v)
  track=np.column_stack([np.interp(np.arange(1,fs[-1]+1),fs,a)for a in p.T])
  rr[n]=track;points.extend(track)
 points.extend(q['eye']for q in cap.CAMERAS.values())
 positions=np.asarray(points)
 from scipy.spatial import cKDTree
 tree=cKDTree(positions)
 from scipy.ndimage import maximum_filter
 hit=np.zeros((248,198),dtype='?')
 u=np.rint((positions[:,:2]+[50,-5])*2).astype(int)
 hit[u[:,0],u[:,1]]=True;hit=maximum_filter(hit,7)
 vtx=[];tri=[];names=[];label=[];offset=0;cache={}
 for ob in dg.object_instances:
  obj=ob.object;M=np.asarray(ob.matrix_world.copy(),'f4')
  if obj.type not in ('MESH','FONT'):continue
  # Reject remote instances before materialising fonts and geometry.
  box=np.asarray([ob.matrix_world@Vector(q)for q in obj.bound_box])
  lo,hi=box.min(0),box.max(0)
  if tree.query((lo+hi)*.5)[0]>np.linalg.norm(hi-lo)*.5+3.1:continue
  k=obj.as_pointer()
  if k not in cache:
   me=obj.data if obj.type=='MESH'else obj.to_mesh()
   me.calc_loop_triangles()
   v=np.empty(3*len(me.vertices),'f4');me.vertices.foreach_get('co',v)
   t=np.empty(3*len(me.loop_triangles),'i4');me.loop_triangles.foreach_get('vertices',t)
   cache[k]=(v.reshape(-1,3),t.reshape(-1,3))
   if obj.type!='MESH':obj.to_mesh_clear()
  v,t=cache[k]
  if not len(t):continue
  pos=v@M[:3,:3].T+M[:3,3]
  q=pos[t];A,B=q.min(1),q.max(1)
  # Local limit for quick checking.
  u=np.rint(A[:,:2]+B[:,:2]+[100,-10]).astype(int)
  ok=hit[np.clip(u[:,0],0,247),np.clip(u[:,1],0,197)]|((B-A)[:,:2].max(axis=1)>1.26)
  inds=np.where(ok&(A[:,2]<2.895)&(B[:,2]>-3.61)&(A[:,0]<47.)&(B[:,0]>-34.)&(A[:,1]<67.))[0]
  if not len(inds):continue
  key=(obj.original.users_collection[0].name if obj.original.users_collection else '')+' / '+obj.name
  label.append(np.full(len(inds),len(names),dtype='i4'))
  names.append(key)
  uni,inv=np.unique(t[inds].ravel(),return_inverse=True)
  vtx.append(pos[uni]);tri.append(inv.reshape(-1,3).astype('i4')+offset);offset+=len(uni)
 labels=np.concatenate(label);v=np.concatenate(vtx);t=np.concatenate(tri)
 b=BVHTree.FromPolygons(v,t,all_triangles=True)
 result={};total=0
 for n,path in rr.items():
  errors=defaultdict(list)
  for j,p in enumerate(path):
   x=Vector(p)
   for z,r in((0,.154),(.59,.177),(1.09,.154)):
    a,bn,i,d=b.find_nearest(x-Vector((0,0,z)),r)
    if a is not None:errors[str(z)+' '+names[labels[i]]].append(j)
   a,bn,i,d=b.ray_cast(x,(0,0,-1),2.011)
   if a is None:errors['no surface'].append(j)
   elif d<1.249:errors['ground '+names[labels[i]]].append(j)
  result[n]=[];total+=len(path)
  for what,jj in errors.items():
   blocks=np.split(jj,np.flatnonzero(np.diff(jj)>1)+1)
   for js in blocks:
    sample=[what,len(js),np.round(path[js[len(js)//2]],3).tolist()]
    print(n,sample)
    result[n].append(sample)
 cams={}
 for k,q in cap.CAMERAS.items():
  a,bn,i,d=b.find_nearest(Vector(q['eye']))
  cams[k]=[round(d,4),names[labels[i]]]
  if d<.235:print(k,cams[k])
 print(total,'frames',len(t),'triangles',sum(len(v)for v in result.values()),'warnings')
 (D/'logs/dining_local.json').write_text(json.dumps(dict(total=total,cams=cams,routes=result),indent=1,ensure_ascii=False))
trace()

