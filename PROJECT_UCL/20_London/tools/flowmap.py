"""Sample an obstacle raster and camera paths from the actual Blender scene.
Only an aid to staging, the final 3-D master receives an independent BVH check.
"""
import numpy as np,sys,math,time,json
from pathlib import Path
from PIL import Image,ImageDraw
D=Path(__file__).resolve().parents[1]
version=sys.argv[1]
src=D/'tests'/(version+'.blend')
if not src.exists():src=D.parent/'10_Master_Scenes'/(version+'.blend')
import bpy
from mathutils import Vector
t0=time.monotonic()
bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
s=bpy.context.scene
for ob in bpy.data.objects:
 for mod in ob.modifiers:
  if mod.type=='BEVEL':mod.show_viewport=False
s.frame_set(1)
dg=bpy.context.evaluated_depsgraph_get()
# Reuse the same time convention as audit_walk. Do not overwrite the
# canonical exposure probes with per-shot handles starting at frame 1.
if not (D/'logs'/(version+'_eyes.npz')).exists()or '--times'in sys.argv:
 sys.path.insert(0,str(D))
 import motiondata
 meta=json.loads((D/'logs'/(version+'.json')).read_text())
 print("Writing paths",motiondata.export(s,meta),time.monotonic()-t0,flush=True)
class Map:
 def __init__(self,name,rect,z,scale):
  self.name=name;self.x,self.y,self.X,self.Y=rect;self.z=z;self.scale=scale
  self.width=round((self.X-self.x)*scale);self.height=round((self.Y-self.y)*scale)
  self.img=Image.new('L',(self.width,self.height),0);self.ink=ImageDraw.Draw(self.img)
  self.pixels=np.zeros((self.height+1,self.width+1),'i4')
  self.lo=np.array([self.x,self.y,z+.165]);self.hi=np.array([self.X,self.Y,z+1.96])
  self.origin=np.array([self.x,self.y],dtype='f4')
 def write(self,t,b,p):
  ok=((b<=self.hi)&(p>=self.lo)).all(1)
  if not ok.any():return
  aa=t[ok,:,:2]
  # Triangles projected nearly edge on become line segments, as desired.
  u=np.floor((np.min(aa,axis=1)-self.origin)*self.scale).astype('i4')
  v=np.ceil((np.max(aa,axis=1)-self.origin)*self.scale).astype('i4')
  wide=((v-u).min(1)>2)&((v-u).max(1)>9)
  for tri in np.rint((aa[wide]-self.origin)*self.scale).astype('i4'):
   self.ink.polygon(tri.ravel().tolist(),fill=255,outline=255)
  xx,yy=np.clip(u[~wide],0,[self.width,self.height]).T
  X,Y=np.clip(v[~wide]+1,0,[self.width,self.height]).T
  for x,y,m in [(xx,yy,1),(X,Y,1),(xx,Y,-1),(X,yy,-1)]:np.add.at(self.pixels,(y,x),m)
 def save(self):
  data=(np.cumsum(np.cumsum(self.pixels[:-1,:-1],axis=0,dtype='i4'),axis=1,dtype='i4')>0)|(np.asarray(self.img)>0)
  print(self.name,data.shape,int(data.sum()),flush=True)
  np.savez_compressed(D/'logs'/(version+'_flow_'+self.name+'.npz'),occ=data,m=(self.x,self.y,self.X,self.Y,self.z,self.scale))
maps=[Map('quad',(-60,-68,61,9),0,22),Map('steps',(-14,-3,14,12),5.445,28),
 Map('street',(-166,-87,325,-57),0,14),Map('euston',(-226,-148,-107,69),0,10),
 Map('core',(-129,-58,254,249),0,10),Map('south',(246,-26,890,135),0,7),
 Map('museum',(631,-23,865,110),2.067,9),
 Map('parks',(-48,128,724,402),0.,6),
 Map('hall',(-191,-349,248,-86),0.,6),
 Map('ioe',(123,132,433,361),0.,9)]
skip={o.as_pointer()for c in bpy.data.collections if c.name.startswith(("10 Life","42 London life","43 Moving traffic","44 Public"))for o in c.all_objects}
def excluded(o):
 return o.hide_render or o.type not in ('MESH','FONT','CURVE','SURFACE') or o.original.as_pointer() in skip
groups={}
for ii in dg.object_instances:
 o=ii.object
 if not ii.show_self or excluded(o):continue
 if ii.is_instance and ii.parent:
  if ii.parent.hide_render or ii.parent.original.as_pointer() in skip:continue
 mat=ii.matrix_world
 # conservative, tight bounds using a transformation about the mesh origin
 b=np.array([tuple(mat@Vector(v))for v in o.bound_box])
 low=b.min(0);high=b.max(0)
 if high[2]<.153 or low[2]>7.51 or low[0]>890 or high[0]<-226 or low[1]>402 or high[1]<-349:continue
 keep=[j for j,m in enumerate(maps) if (m.lo<=high).all()and (m.hi>=low).all()]
 if not keep:continue
 groups.setdefault(o.original.as_pointer(),(o.original,[]))[1].append((keep,np.asarray(mat,dtype='f4')))
print('Placement groups',len(groups),time.monotonic()-t0,flush=True)
for i,(base,items) in enumerate(groups.values()):
 o=base.evaluated_get(dg)
 me=o.data if o.type=='MESH'else o.to_mesh()
 if not me:continue
 me.calc_loop_triangles()
 if not len(me.loop_triangles):continue
 v=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',v);v=v.reshape(-1,3)
 f=np.empty(len(me.loop_triangles)*3,'i4');me.loop_triangles.foreach_get('vertices',f);f=f.reshape(-1,3)
 for keep,matrix in items:
  t=(v@matrix[:3,:3].T+matrix[:3,3])[f];lo=t.min(1);hi=t.max(1)
  for j in keep:maps[j].write(t,lo,hi)
 if o.type!='MESH':o.to_mesh_clear()
 if i%2000==0:print(i,time.monotonic()-t0,flush=True)
for m in maps:m.save()
