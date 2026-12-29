"""Conservative per-shot bounds for rendering on unified-memory devices.
Motion, sunlight and reflected context have additional margins. Only the render-time
copy of the scene is affected. Never call save_as_mainfile in a camera pass."""
import math,sys
from mathutils import Vector
from itertools import product
import numpy as np
import bpy
class Visibility:
 def __init__(self,s,span=None):
  self.s=s;self.raw=[];self.box={};self.hide=None
  dg=bpy.context.evaluated_depsgraph_get();self.dg=dg
  def corners(p,q):return [Vector(a)for a in product(*zip(p,q))]
  def shape(ob):
   m=ob.matrix_world
   if ob.instance_collection:
    c=ob.instance_collection
    if c.name not in self.box:
     pts=[]
     for member in c.all_objects:pts.extend(shape(member))
     if not pts:pts=[Vector((0.,0.,0.))]
     self.box[c.name]=corners([min(z)for z in zip(*pts)],[max(z)for z in zip(*pts)])
    return [m@(p-c.instance_offset)for p in self.box[c.name]]
   if ob.type=='LIGHT':
    loc=m.translation.copy();r=4.
    return [loc+Vector((w,w,w))for w in (-r,r)]
   if ob.type not in ('MESH','FONT','SURFACE','CURVE','META','VOLUME','POINTCLOUD'):return []
   return [m@Vector(t)for t in ob.bound_box]
  lo=[];hi=[];pad=[];light=[];active=[]
  # Group by the actual path root. A coat, umbrella, tyres and rider must
  # never be culled independently. Use the swept extent of the scripted
  # channels when available. All these root translations are piecewise linear.
  swept={};self.children={};self.owner=[]
  def bounds(o):
   root=o
   while root.parent:root=root.parent
   if not(root.get('walk_id')is not None or root.get('route') or root.get('saddle')):return None
   ptr=root.as_pointer()
   if ptr not in swept:
    if root.animation_data and (span is None or span[0]!=span[1]):
     import motiondata
     ch=motiondata.curves(root)
     a,b=span if span else (1,int(max((pt.co.x for cr in ch.values() for pt in cr.keyframe_points),default=1)))
     timeline=range(int(a)-1,int(b)+2)
     array=np.column_stack([[ch['location',i].evaluate(f)for f in timeline] if ('location',i) in ch else np.full(len(timeline),root.location[i]) for i in range(3)])
    else:array=np.array([tuple(root.evaluated_get(dg).matrix_world.translation)])
    r=1.49 if root.get('walk_id')is not None else 1.99 if root.get('saddle') else 6.41 if ('Archway' in root.name or '390' in root.name) else 3.7
    swept[ptr]=(ptr,array.min(0)-[r,r,.8],array.max(0)+[r,r,4.9 if r>6. else 3.2])
   return swept[ptr]
  paired=s.get('Paired apertures')==2
  shell={c.name:o for o in s.objects if o.name.startswith('Roof survey · ')for c in o.users_collection} if paired else {}
  for source in s.objects:
   if source.get('walk_id')is not None and source.type in ('ARMATURE','EMPTY'):
    ptr=bounds(source)[0];self.children.setdefault(ptr,[]).append(source)
    continue
   if source.hide_render or source.type=='CAMERA' or source.type=='LIGHT'and source.data.type=='SUN':continue
   ob=source.evaluated_get(dg);pts=shape(ob)
   if not pts:continue
   low=[min(z)for z in zip(*pts)];high=[max(z)for z in zip(*pts)]
   margin=.23
   if source.get('openings'):
    anchor=next((shell[c.name]for c in source.users_collection if c.name in shell),None)
    if anchor:
     # Compare swept views against the solid linked shell, including
     # window projections and a generous 3.6 m return past the wall.
     ref=shape(anchor.evaluated_get(dg))
     low=[min(z)-3.6 for z in zip(*ref)];high=[max(z)+3.6 for z in zip(*ref)]
    else:
     margin+=45.
     if np.max(np.subtract(high,low))<.1:margin=5000
   # Animated assets travel after the snapshot. Set a persistent guard
   # instead of culling at frame 1, even if currently behind the camera.
   trajectory=bounds(source)
   if trajectory is not None:
    ptr,low,high=trajectory;self.owner.append(ptr)
   else:
    self.owner.append(None)
    if source.animation_data or source.parent and source.parent.animation_data:margin+=210.
   if source.name.startswith(('Plane ·','Tilia')):margin+=4
   self.raw.append(source);lo.append(low);hi.append(high);pad.append(margin)
   light.append(source.type=='LIGHT')
  self.low=np.array(lo);self.high=np.array(hi);self.pad=np.array(pad);self.light=np.array(light)
  self.center=.5*(self.high+self.low);self.extent=.5*(self.high-self.low)
  self.disabled=np.zeros(len(lo),'?')
 def visit(self,camera,distance=540.,guard=36.,pan=False):
  if camera.data.type=='ORTHO':return np.ones(len(self.raw),'?')
  m=np.array(camera.matrix_world);d=self.center-m[:3,3];a=np.abs(d)-self.extent
  near=np.sum(np.maximum(a,0)**2,axis=1)**.5
  floor=near<self.pad+guard
  reach=near<(distance+self.pad)
  if pan or camera.data.type=='PANO':return reach
  # Pyramid side planes in camera space, 15% guard and 2x the horizontal tangent for diffuse and specular bounces.
  x=float(camera.data.sensor_width)/camera.data.lens
  u0=x*(.70+abs(camera.data.shift_x));v0=x*(.74+abs(camera.data.shift_y))
  planes=np.array([[1,0,-u0],[-1,0,-u0],[0,1,-v0],[0,-1,-v0],[0,0,-1.]])@m[:3,:3].T
  sep=d@planes.T+self.extent@np.abs(planes).T
  within=(sep>=-(self.pad[:,None]+guard)*np.linalg.norm(planes,axis=1)[None,:]).all(1)
  return ((within | floor)&reach)&((~self.light)|(near<min(99.,.9*distance)+self.pad))
 def set(self,mask):
  hide=~mask
  diff=np.flatnonzero(self.disabled!=hide)
  for j in diff:self.raw[j].hide_render=bool(hide[j])
  self.disabled=hide
  print('Shot coverage',int(mask.sum()),'of',len(mask),'scene objects,',len(diff),'changes.',flush=True)
 def reset(self):self.set(np.ones(len(self.raw),'?'))
 def isolate(self,mask):
  """Discard non-contributing objects from the transient render copy. Names in
  the packed file and authored viewport remain unchanged when this process exits."""
  discard=[self.raw[i]for i in np.flatnonzero(~mask)]
  parents={self.owner[i]for i in np.flatnonzero(mask)}
  for ptr,items in self.children.items():
   if ptr not in parents:discard.extend(items)
  print('Isolate',len(discard),'of',len(mask),'objects for this pass.',flush=True)
  if discard:bpy.data.batch_remove(ids=discard)
  bpy.data.orphans_purge(do_recursive=True)
  self.raw.clear();self.box.clear()
