"""Check summer light paths at the Student Centre using the campus solar basis.
Glass in the obstruction test means an ideal thin pane. The optical test
is confined to the three-dimensional objects delivered in this volume.
The output is a choice of lighting studies, not a survey of irradiance.
"""
import sys,os,json,hashlib,argparse,collections,time
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from finder16 import bpy,digest,open_scene,T,ROOT,D,data,snapshot
SC=ROOT/'Viewfinder/Student Centre.blend'
BOOK=T/'Case1.json'
Q=D/'tests/Forum16'
from math import pi,sin,cos,atan2,asin,degrees,radians
import numpy as np
s55=.8260982944957639;c55=.5635260489375714
longitude=-.13369609291339069;lat=radians(51.52466016234983)
def solar(day,utc):
 g=2*pi/365*(day-1+(utc-12)/24)
 e=229.18*(.000075+.001868*cos(g)-.032077*sin(g)-.014615*cos(2*g)-.040849*sin(2*g))
 dec=.006918-.399912*cos(g)+.070257*sin(g)-.006758*cos(2*g)+.000907*sin(2*g)-.002697*cos(3*g)+.00148*sin(3*g)
 ha=radians((utc*60+4*longitude+e)/4-180)
 z=sin(lat)*sin(dec)+cos(lat)*cos(dec)*cos(ha)
 east=-cos(dec)*sin(ha);north=cos(lat)*sin(dec)-sin(lat)*cos(dec)*cos(ha)
 return np.array([c55*east-s55*north,s55*east+c55*north,z]),degrees(atan2(east,north))%360,degrees(asin(z))
def field():
 step=(74.10-65.10-1.28)/18;z=(3.08-.045)/6
 return np.array([(x,74.10-i*3*step-(1.28 if i>=3 else 0)-k,.045+(i+1)*z+.016)for i in range(6)for x in np.arange(31.65,34.96,.3)for k in (.189,.487,.927)]+[(x,y,.065)for x in np.arange(31.65,43.,.37)for y in np.arange(74.5,82.,.62)])
def roof(p,d):
 # y=65.10 at high beam to y=74.10 m at low beam
 pitch=(26.121-24.502)/9.
 t=(26.121-(p[:,1]-65.1)*pitch-p[:,2])/(d[2]+d[1]*pitch)
 q=p+t[:,None]*d
 return (q[:,0]>32.085)&(q[:,0]<44.195)&(q[:,1]>65.1)&(q[:,1]<74.1)
def open_room():
 assert digest(SC)==data(BOOK)['sha256']
 open_scene(SC)
 s=next(s for s in bpy.data.scenes if s.name.startswith('2702'))
 bpy.context.window.scene=s
 s.frame_set(1);s.view_layers[0].update()
 return s
def shoot(s,verbose=False):
 # Collect only triangles in the bounding planes that a ray can meet.
 # Split into chunks to cap peak Python working memory on the 8 GB machine.
 deps=bpy.context.evaluated_depsgraph_get();by=[];items=[];skipped=set()
 n=0;t0=time.monotonic()
 vtx=[];poly=[];obs=[];parts=[];geom=0
 def flush():
  nonlocal n,vtx,poly,obs,geom
  if not n:return
  obj=BVHTree.FromPolygons(vtx,poly,all_triangles=True,epsilon=0.)
  parts.append((obj,np.array(obs,dtype='i')))
  geom+=len(poly);n=0;vtx=[];poly=[];obs=[]
 for inst in deps.object_instances:
  o=inst.object
  if o.type!='MESH'or o.hide_render or not o.visible_shadow:continue
  b=np.array(inst.matrix_world)
  if not np.isfinite(b).all():continue
  m=np.array(o.bound_box)@b[:3,:3].T+b[:3,3]
  x,y,z=m.min(0);u,v,w=m.max(0)
  if w<.04 or z>63 or u<-52 or x>157 or y>160 or v<1:continue
  # Old site never classifies clear panes as empty openings, so track
  # their materials separately and test them again in the optical render.
  mat=o.material_slots[0].material.name if o.material_slots and o.material_slots[0].material else ''
  if len(o.material_slots)==1 and mat.startswith('Student 16 • glass') and any(k in mat.lower()for k in ('lowiron','neutral','bluegreyg')):
   skipped.add(mat);continue
  mesh=o.data
  a=np.empty(len(mesh.vertices)*3,'f');mesh.vertices.foreach_get('co',a)
  a=a.reshape(-1,3)@b[:3,:3].T+b[:3,3]
  if not len(a) or not len(mesh.polygons):continue
  tris=np.empty(len(mesh.loop_triangles)*3,'i')
  mesh.loop_triangles.foreach_get('vertices',tris);tris=tris.reshape(-1,3)
  # Keep the full courtyard and east frontage. Reject individual triangles
  # too far to intercept a ray, especially on the roof and pavement.
  reg=(a[:,2]>.021)
  if len(a)>128:tris=tris[reg[tris].any(1)]
  if not len(tris):continue
  if len(tris)<.35*len(a):
   ix,ind=np.unique(tris,return_inverse=True);a=a[ix];tris=ind.reshape(-1,3)
  obs.extend([len(items)]*len(tris));items.append((o.name,mat))
  vtx.extend(a.tolist());poly.extend((tris+n).tolist());n+=len(a)
  if n>78000:flush()
 flush()
 print(len(items),'solids',geom,'tris',len(parts),'trees in',round(time.monotonic()-t0,2),snapshot(),flush=True)
 print('Glass',sorted(skipped),flush=True)
 def hit(p,v,dmax=150.):
  r=Vector(p);d=Vector(v)
  item=None
  for tree,index in parts:
   co,no,k,dd=tree.ray_cast(r,d,dmax)
   if k is not None:
    item=items[index[k]];dmax=dd
  return item
 return hit
def study(s):
 import boulevard16 as exterior
 exterior.add([s]);hit=shoot(s);p=field()
 rows=[]
 for day in (125,151,172,213,257):
  for minute in sorted(set(range(235,1195,5)) | ({*range(688,743)} if day==172 else set())):
   d,az,alt=solar(day,minute/60)
   if alt<.5:continue
   # Scan both front windows and skylight including side windows, not
   # just the main rectangular opening.
   occ=[hit(pt,d)for pt in p];clear=np.array([name==None for name in occ])
   row=[int(clear[:216].sum()),int(clear[216:].sum()),day,minute,round(az,3),round(alt,3),d.round(7).tolist(),np.where(clear)[0].tolist()]
   rows.append(row)
   if day==172 and minute in (265,315,360,700,720,745,765,915):
    print(row[:6],collections.Counter(c[0]if c else'-'for c in occ[:216]).most_common(6),flush=True)
 print('Terraces', [x[:6]for x in sorted(rows,reverse=True)[:6]])
 print('Limestone', [x[:6]for x in sorted(rows,reverse=True,key=lambda x:x[1])[:6]])
 print('Roof', [x[:6]for x in sorted((r for r in rows if r[5]>54),reverse=True,key=lambda x:x[0]+x[1])[:6]])
 for hour in [10,11,12,13,14,15,16,17,18]:
  print(hour, max((r[:6]for r in rows if hour*60<=r[3]<(hour+1)*60),default=''))
 print('Sun',[(o.name,round(o.data.energy,2))for o in s.objects if o.type=='LIGHT'and o.data.type=='SUN'])
 Q.mkdir(parents=True,exist_ok=True)
 rec=dict(model=digest(SC),source=digest(Path(__file__)),garden=digest(exterior.BOOK),physics=digest(D/'climate/physics.hpp'),points=p.round(6).tolist(),rows=rows)
 raw=Q/'Paths.json';doc=T/'SunPaths.json'
 small=dict(model=rec['model'],source=rec['source'],garden=rec['garden'],physics=rec['physics'],set=len(p),locations=len(rows),rays=len(p)*len(rows),
     log=hashlib.sha256(json.dumps(rec).encode()).hexdigest(),june=[r for r in rows if r[2]==172 and 688<=r[3]<=742])
 print('Fine',[(r[3],r[0],r[1])for r in small['june']if r[3]in (705,707,711,712,715,720,722)])
 assert all(r[0]+r[1]==len(r[-1])for r in rows)
 assert max(r[0] for r in small['june'])>=8
 if '--check'in sys.argv:
  assert data(raw)==rec and data(doc)==small
 else:
  raw.write_text(json.dumps(rec));doc.write_text(json.dumps(small,indent=1)+'\n')
 print('Tested',len(p)*len(rows),'rays')
if __name__=='__main__':study(open_room())
