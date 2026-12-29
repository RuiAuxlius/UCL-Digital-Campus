"""Calibrate foot placement, arm reach, rider clearance and angular velocity."""
from call_sheet import *
import numpy as np,math
import study_pose as sp
from mathutils import Matrix
import cyclesport as cs,bicycle as bi
k=sys.argv[1]if len(sys.argv)>1 else 'Riding'
with bpy.data.libraries.load(str(cs.BANK if '--bank'in sys.argv else D/'tests/Riding.blend'),link=False)as(a,b):
 b.collections=[c for c in a.collections if c.startswith('Pedal ')]
riders=[];props=[]
for col in sorted(b.collections,key=lambda c:c.name):
 s.collection.children.link(col)
 arm=next(o for o in col.objects if o.type=='ARMATURE');ob=next(o for o in col.objects if o.type=='MESH'and o.get('study'))
 rear=next(o for o in col.objects if o.name.startswith('Rear wheel'))
 left=next(o for o in col.objects if o.name.startswith('Left platform'))
 right=next(o for o in col.objects if o.name.startswith('Right platform'))
 crank=next(o for o in col.objects if o.name.startswith('Crank'))
 head=next(o for o in col.objects if o.name.startswith('Helmet'))
 riders.append((col,arm,ob,rear,left,right,crank,head))
def inspect():
 checks=[[]for _ in riders]
 for f in list(range(1,42,4))+[104,136,161,173,183,198,211,244]:
  s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get()
  for i,(col,arm,ob,rear,left,right,crank,head) in enumerate(riders):
   v=sp.readback(ob);h=sp.readback(head)
   a=float(crank.rotation_euler.x)
   off=max((Vector(p.location)-Vector((sign*.132,bi.CH[0]-sign*bi.CRANK*math.sin(a),bi.CH[1]+sign*bi.CRANK*math.cos(a)))).length for p,sign in ((left,-1),(right,1)))
   path=cs.rolling((f-1)/24.,i)
   slip=abs(rear.rotation_euler.x*bi.R+(path[0]-cs.D0))
   delta=[]
   for g in (-1,1):
    key=v[:,2]>.914
    delta.append(np.linalg.norm(v[key]-(bi.GRIP[0]*g,*bi.GRIP[1:]),axis=1).min())
   seat=v[(abs(v[:,0])<.137)&(v[:,1]>-.235)&(v[:,1]<-.045)&(v[:,2]>.781)]
   checks[i].append([v[:,2].min(),v[:,2].max(),h[:,2].max(),*delta,off,slip,seat[:,2].min()if len(seat)else 1.082])
 for j,lines in enumerate(checks):
  m=np.round(lines,4)
  print(j,m.min(0),m.max(0),'halt',m[-1],flush=True)
def gallery():
 s.render.resolution_x=1350;s.render.resolution_y=501;c.data.ortho_scale=6.363
 l.location=(4.792,-4.545,5.13);l.rotation_euler=(Vector((0,0,1.111))-l.location).to_track_quat('-Z','Y').to_euler()
 s.render.use_persistent_data=True
 for frame,a in ((1,.00),(14,-.64),(222,.407)):
  s.frame_set(frame);c.location.z=2.337
  c.rotation_euler=(Vector((0,0,.921))-c.location).to_track_quat('-Z','Y').to_euler()
  for i,r in enumerate(riders):
   for o in r[0].objects:
    if o.parent is None:
     if o not in props:
      props.append(o)
      base=bpy.data.objects.new('Rig stage · '+o.name,None);s.collection.objects.link(base)
      o.parent=base
    if o.parent.name.startswith('Rig stage'):
     o.parent.rotation_euler.z=-math.pi/2+a;o.parent.location.x=2.118*(i-1)
  s.render.filepath=str(D/'tests'/(k+'_'+str(frame)+'.png'))
  bpy.ops.render.render(write_still=True)
inspect()
if '--qa'not in sys.argv:gallery()

