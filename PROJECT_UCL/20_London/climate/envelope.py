"""Export sparse vertical walls from the mesh stream used for the DSM.
No roof colour is extrapolated down a wall. Keep the actual surface normal,
position, nearby open air and material class. Samples on new geometry only.
"""
from pathlib import Path
import ctypes as ct,sys,os,json,hashlib
import numpy as np
D=Path(__file__).resolve().parent
U=ct.c_void_p;I=ct.c_int
lib=ct.CDLL(str(D/'checks/walls.dylib'))
lib.wall_begin.argtypes=[ct.c_char_p];lib.wall_begin.restype=U
lib.wall_add.argtypes=[U,U,I,U,I,I];lib.wall_add.restype=None
lib.wall_finish.argtypes=[U,ct.c_char_p];lib.wall_finish.restype=I
def digest(f):
 with open(f,'rb')as src:return hashlib.file_digest(src,'sha256').hexdigest()
def read(face):
 with face.open('rb')as f:
  magic,w,h,nz,n,ni,record,fmt=map(int,np.fromfile(f,'<u4',8))
  assert magic==0x57434c36 and record==32 and fmt==1
  surf=f.read(40);r=np.fromfile(f,'<u4',w*h*8).reshape(h,w,4,2)
  idx=np.fromfile(f,'<u4',ni)
  data=np.fromfile(f,'<f4',8*n).reshape(n,8)
  assert not f.read(1)
 return surf,r,idx,data
def check(face):
 head,table,idx,data=read(face)
 hh,ww=table.shape[:2]
 x,y,dx,ds=np.frombuffer(head,'<f4',4,24);delta=2*ds
 assert np.isfinite(data).all()
 assert idx[:2].tolist()==[ww,hh]
 a=table[:,:,:,1]&65535;b=table[:,:,:,1]>>16
 assert np.all(b>=a)and b.max()<=idx[2]
 assert int((b-a).sum())+4==len(idx)
 assert idx[3]==len(data) and np.count_nonzero(idx[4:])==len(data)
 assert np.array_equal(np.sort(idx[4:])[-len(data):],np.arange(1,len(data)+1))
 assert np.all((data[:,5]>=0)&(data[:,5]<=11))
 assert np.all((data[:,4]>=0)&(data[:,4]<5*ds))
 # A field query reconstructs its address in exactly this order.
 rows=np.flatnonzero(table[:,:,:,0].ravel())
 starts=table[:,:,:,0].ravel()[rows].astype(int)
 sizes=(b-a).ravel()[rows].astype(int)
 assert np.array_equal(starts,4+np.cumsum(sizes)-sizes)
 packed=np.repeat(rows,sizes)[idx[4:]>0]
 xx=(packed//4)%ww;yy=packed//(4*ww)
 assert np.max(abs((data[:,0]-x)/delta-xx-.5))<.5004
 assert np.max(abs((data[:,1]-y)/delta-yy-.5))<.5004
 assert np.all(abs(data[:,2]/delta-np.round(data[:,2]/delta-.5)-.5)<.0002)
 n=np.cos(data[:,3]);m=np.sin(data[:,3]);q=packed%4
 comp=np.choose(q,[n,-n,m,-m])
 assert comp.min()>.70702
 return dict(vertices=len(data),pitch_m=float(delta),levels=int(idx[2]),lookup_size=len(idx),
  max_elevation_m=float(np.max(data[:,2])),metric_bounds_m=[float(x),float(y),float(x+ww*delta),float(y+hh*delta)],
  orientations=[int(v) for v in np.bincount(q,minlength=4)],assemblies={str(int(k)):int(v)for k,v in zip(*np.unique(data[:,5],return_counts=True))},
  sha256=digest(face),air_offset_m=[round(float(i),4)for i in np.percentile(data[:,4],[0,50,95,100])])
class Survey:
 def __init__(self,folder,regions):
  self.folder=Path(folder);self.regions=list(regions)
  self.models=[lib.wall_begin(os.fsencode(self.folder/(k+'.grid'))) for k in self.regions]
  assert all(self.models)
 def add(self,points,faces,mat,objectid):
  q=np.ascontiguousarray(points,dtype='<f4').reshape(-1,3)
  f=np.ascontiguousarray(faces,dtype='<i4').reshape(-1,3)
  assert 0<=mat<=9 and 0<=objectid<16777216
  if not len(f):return
  for s in self.models:lib.wall_add(s,q.ctypes.data,len(f),f.ctypes.data,mat,objectid)
 def save(self):
  out={}
  for name,s in zip(self.regions,self.models):
   path=self.folder/(name+'.walls');tmp=path.with_suffix('.walls.tmp')
   n=lib.wall_finish(s,os.fsencode(tmp))
   assert n>0,(name,n)
   o=check(tmp)
   assert o['vertices']==n
   o['grid_sha256']=digest(self.folder/(name+'.grid'))
   tmp.replace(path);out[name]=o
   print('External samples',name,n,o['air_offset_m'],flush=True)
  self.models=[]
  return out
# Reuse the loaded scene without opening Blender a second time.
def save(regions,items,tags,skip,s,category,folder=None,get_material=None):
 from mathutils import Vector
 import re
 folder=D/'assets' if folder is None else Path(folder)
 surv=Survey(folder,regions)
 allowed=set()
 grounds={}
 for obj in s.objects:
  if obj.type!='MESH'or not obj.data or obj.hide_render or obj.as_pointer()in skip or obj.get('openings'):continue
  if obj.name not in items:continue
  key=items[obj.name]
  me=obj.data
  if not me.polygons:continue
  mat=get_material(obj,me) if get_material else (obj.get('finish')or(me.materials[0].name if me.materials and me.materials[0]else''))
  if re.search('(^bed0|^wc|^dado_|^carving_|^attic_|^caen|^pedWall)',mat):pass
  elif re.search('leaf|tree|bark|foliage|potplant|headlight|petal|flask|canvas|streetmark|vehicle|pupil|track|shadow|chalk|book|typeface|letter|handle|tarmac|tree|sward',mat,re.I):continue
  cat=category(mat,obj.name)
  if cat in (1,2,9):continue
  if mat.startswith(('wcMint','wcRoof','wcOxide','wcCopper','wcTab','wcSeam','crField','prismSteel','copperN','copperS')):cat=7
  if mat.startswith(('wcPortland','bed0','carving','flute_','caen','dado_','pedWall','attic_')):cat=0
  if mat.startswith('wcSheet') or mat in ('leadedWhite','prismDust'):cat=6
  if cat==4 and not re.search('stone|portland|slate|tile|plaster',mat,re.I):cat=5
  pts=np.empty((len(me.vertices),3),'f4');me.vertices.foreach_get('co',pts.ravel())
  if not obj.matrix_world.is_identity:
   T=np.asarray(obj.matrix_world,'f4');pts=np.ascontiguousarray(pts@T[:3,:3].T+T[:3,3])
  if not np.isfinite(pts).all() or pts[:,2].max()<.2 or np.ptp(pts[:,2])<.031:continue
  if pts[:,0].min()>512 or pts[:,0].max()<-256 or pts[:,1].min()>372 or pts[:,1].max()<-204:continue
  ix=np.empty((len(me.loop_triangles),3),'i4')
  me.loop_triangles.foreach_get('vertices',ix.ravel())
  surv.add(pts,ix,cat,key)
  allowed.add(key)
 out=surv.save()
 name_map={j:n for n,j in items.items() if j in allowed}
 (folder/'wall_index.json').write_text(json.dumps(name_map,ensure_ascii=False))
 return out
def box(x,y,z,X,Y,Z):
 p=np.array([(x,y,z),(X,y,z),(X,Y,z),(x,Y,z),(x,y,Z),(X,y,Z),(X,Y,Z),(x,Y,Z)])
 f=np.array([[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]])
 return p,np.concatenate([f[:,[0,1,2]],f[:,[0,2,3]]])
def fixture():
 out=D/'checks/facade';G=out/'assets';G.mkdir(parents=True,exist_ok=True)
 name='test'
 w,h=240,208
 cells=np.zeros((h,w,5),np.uint16)
 a=[(17,14,0,23,20,8),(17,31,0,23,35,12),(38,17,0,42,25,13),(35,5,0,46,9,19)]
 for x,y,z,X,Y,Z in a:
  cells[y*4:Y*4,x*4:X*4,0]=Z*100;cells[y*4:Y*4,x*4:X*4,2]=3
 with (G/'test.grid').open('wb')as f:
  np.array([0x55434c33,w,h,24,4,5],'<u4').tofile(f)
  np.array([0,0,1,.25],'<f4').tofile(f);cells.tofile(f)
 q=Survey(G,[name])
 for i,v in enumerate(a):q.add(*box(*v),[0,3,8,7][i],i+1)
 result=q.save()
 n=sum(int(2*(X-x+Y-y)*Z*4)for x,y,z,X,Y,Z in a)
 print(result,'theoretical',n)
 assert result['test']['vertices']==n
 (out/'controls.json').write_text(json.dumps(result,indent=2))
if __name__=='__main__':fixture()
