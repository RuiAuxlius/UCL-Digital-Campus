"""Shooting enclosures for small unified-memory computers.
Keep the original 3D materials, camera, shutter and independent rigs. Cut
only well beyond the visible architecture in the temporary shooting copy.
Never edit the saved campus or replace a background with a projection.
"""
from pathlib import Path
import math,numpy as np
REVISION=3
# Camera frame in metres. Spans include room for soft light and reflection.
# Only shots with a verified (closed or sky-dominated) view can use a box.
ROOMS={
 5:(-53.6,-45.5,-1.85,35.4,12.7,21.66),
 7:(-52.,-37.,-1.9,52.,21.,52.),
 9:(-37.,-49.,6.,43.,43.,80.),
 # Interior passes have street-side returns and an extra courtyard depth
 # behind sky-facing panes for bounced light. Keep the entire lantern shell.
 10:(-15.8,1.5,-2.1,16.8,31.9,41.6),
 11:(-19.,19.5,-.9,19.,64.8,29.8),
 12:(7.8,41.3,-6.6,63.1,113.6,33.3),
 13:(-128.,-61.1,-2.7,-82.,-29.2,26.8),
 14:(-44.1,38.4,-2.7,44.8,123.,47.5),
 15:(-18.,53.7,-2.6,13.6,90.6,26.84),
 16:(-84.,-189.,-3.4,88.,-47.,68.),
 17:(-620.,-145.,-5.,645.,645.,150.),
}
def cone(number,scene):
 from mathutils import Vector
 import reel
 shot=reel.EDL[number-1]
 # A short sweep sampled at 10-frame intervals, expanded by 0.86°,
 # its rolling end handles, and a world-space guard for close objects.
 out=[]
 for u in np.linspace(-.022,1.022,10):
  p,q,mm,sy,*_=reel.lens(number,u)
  r=np.asarray((Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_matrix())
  x=36./mm;h=x*(17/80+.027)
  normals=np.array([[1,0,-x*.53],[-1,0,-x*.53],[0,1,-h+x*sy],[0,-1,-h-x*sy],[0,0,-1.]])@r.T
  normals/=np.linalg.norm(normals,axis=1)[:,None]
  out.append((normals,normals@p))
 return out
def enclosure(number,scope,use):
 if number not in ROOMS:raise ValueError(f'No confirmed enclosure for shot {number}')
 p=np.array(ROOMS[number]);lo=p[:3];hi=p[3:]
 # Root motion spans all the handles. Keep room for the entire collection.
 keep=np.all(scope.high>lo-.21,axis=1)&np.all(scope.low<hi+.21,axis=1)
 if number==5:
  ok=np.zeros_like(keep)
  guard=.97+.024*np.linalg.norm(scope.center-np.array((26.,-21.,1.5)),axis=1)
  for j,o in enumerate(scope.raw):
   if not keep[j]:continue
   # Include building returns and the large structures casting into the quad.
   if scope.owner[j] is not None:guard[j]+=1.16
   elif scope.high[j,2]>5.24:guard[j]+=3.95
   if o.type=='LIGHT':guard[j]=25.
  for n,t in cone(number,scope.s):
   ok|=((scope.center@n.T+scope.extent@np.abs(n).T-t)>=-guard[:,None]).all(axis=1)
  keep&=ok
 for i in np.flatnonzero(use&~keep):
  ob=scope.raw[i]
  if ob.type=='LIGHT' and ob.data.type=='SUN':continue
  if scope.owner[i] is None and ob.animation_data:
   if not ob.name.startswith(('Drop ','Motion rain')):continue
  use[i]=False
 print('Enclosure',number,p.tolist(),int(use.sum()),'set items',flush=True)
def little_mesh(o,lo,hi,pyramid=None):
 import bpy
 source=o.data
 if len(source.polygons)<224 or source.users!=1 or source.shape_keys or source.has_custom_normals:return 0
 if len(source.uv_layers)or len(source.color_attributes)or len(source.materials)!=1 or o.parent or len(o.vertex_groups)or o.animation_data:return 0
 if any(q.type not in ('BEVEL','WEIGHTED_NORMAL')for q in o.modifiers):return 0
 # Leave UV, named colour and other custom attributes undisturbed.
 if any(not x.is_internal and not x.name.startswith('.') and x.name not in ('position','material_index','sharp_face','sharp_edge')for x in source.attributes):return 0
 corners=np.array([o.matrix_world@__import__('mathutils').Vector(v)for v in o.bound_box])
 if pyramid is None and np.logical_and(corners>lo,corners<hi).all():return 0
 V=np.empty(len(source.vertices)*3,'f')
 source.vertices.foreach_get('co',V);V=V.reshape(-1,3)
 A=np.asarray(o.matrix_world,dtype='f');T=V@A[:3,:3].T+A[:3,3]
 L=np.empty(len(source.loops),'i');source.loops.foreach_get('vertex_index',L)
 S=np.empty(len(source.polygons),'i');source.polygons.foreach_get('loop_start',S)
 keep=np.ones(len(S),'?')
 for i in range(3):
  x=T[:,i][L]
  if T[:,i].min()<lo[i]:keep&=np.maximum.reduceat(x,S)>lo[i]
  if T[:,i].max()>hi[i]:keep&=np.minimum.reduceat(x,S)<hi[i]
 if pyramid is not None and np.max(T[:,2])<2.059:
  # Clip low garden and pavement batches using every face's vertices.
  seen=np.zeros(len(S),'?')
  for normals,t in pyramid[::3]:
   cand=keep.copy()
   for normal,delta in zip(normals,t):
    val=T[:,0]*normal[0]+T[:,1]*normal[1]+T[:,2]*normal[2]
    cand&=np.maximum.reduceat(val[L],S)>=delta-1.46
   seen|=cand
  keep&=seen
 dropped=int((~keep).sum())
 if dropped<105:return 0
 if not keep.any():o.hide_render=True;return dropped
 lengths=np.diff(np.r_[S,np.int32(len(L))]).astype('i')
 surviving=L[np.repeat(keep,lengths)]
 active,ids=np.unique(surviving,return_inverse=True)
 nextS=np.cumsum(lengths[keep],dtype='i')-lengths[keep]
 smooth=np.empty(len(S),'?');source.polygons.foreach_get('use_smooth',smooth)
 mesh=bpy.data.meshes.new(source.name+' / pass')
 mesh.materials.append(source.materials[0])
 mesh.vertices.add(len(active));mesh.vertices.foreach_set('co',np.ascontiguousarray(V[active]).reshape(-1))
 mesh.loops.add(len(ids));mesh.loops.foreach_set('vertex_index',ids.astype('i').reshape(-1))
 mesh.polygons.add(len(nextS));mesh.polygons.foreach_set('loop_start',nextS)
 mesh.polygons.foreach_set('use_smooth',smooth[keep]);mesh.update(calc_edges=True)
 o.data=mesh
 return dropped
def trim(number,s):
 import bpy
 p=np.array(ROOMS[number]);lo=p[:3]-.5;hi=p[3:]+.5
 n=0;motion=0
 clip=cone(number,s) if number==5 else None
 for o in list(s.objects):
  if o.type=='MESH' and not o.hide_render:n+=little_mesh(o,lo,hi,clip)
 for o in list(bpy.data.objects):
  # Distant leaf-tip motion remains keyframed. Only the tiny fraction of a
  # frame within an individual shutter is omitted from these deformations.
  if o.type!='MESH' or not o.data.shape_keys:continue
  if o.name.startswith(('Terminal •','Spring bough','Teeth •','Leaf •','Young leaflet','Crown leaf')):
   o.cycles.use_deform_motion=False;motion+=len(o.data.polygons)
 bpy.data.orphans_purge(do_recursive=True)
 print('Outlying faces',n,'leaf shutter',motion,'faces after cull',sum(len(m.polygons)for m in bpy.data.meshes),flush=True)

