"""Exact-geometry section reader. Rebuild the offline packets from the
matching public GLBs. The section planes are evaluated at draw time.
No Blender install, window, network or texture compression needed.
"""
from pathlib import Path
import os,json,base64,struct,mmap,zlib,hashlib,sys,io,argparse
from collections import defaultdict,Counter
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS'):os.environ[k]='1'
import numpy as np
W=Path(__file__).resolve().parent
D=W.parent
G=D.parent/'17_Exports/London'
V=D/'viewer/build/bloomsbury'
def read(p):return json.loads(p.read_text())
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def digest(b):return hashlib.sha256(b).hexdigest()
def packed(b):return base64.b64encode(zlib.compress(b,7)).decode('ascii')
def put(p,t):
 f=p.with_suffix('.new');f.write_text(t,encoding='utf8');f.replace(p)
def concise(k):return json.dumps(k,ensure_ascii=False,separators=(',',':'))
def encode(owner,payload):return 'window.'+owner+'='+concise(payload)+';\n'
def decode(file):
 x=file.read_text()
 return json.loads(x[x.index('=')+1:x.rindex(';')])
I=np.eye(4)
# GLB y is up, -z along the axis towards the Portico.
C=np.array([[1,0,0,0],[0,0,-1,0],[0,1,0,0],[0,0,0,1]],'d')
BITS=8
# Optional crop at packet time. The actual cut planes and room bounds
# are independent of this broad phase. Do not group components by names.
LIMITS={'B08':[(119,-68,-5,195,10,26)],'B09':[(44,98,-3,87,180,35),(274,126,-3,435,265,43)],
        'B12':[(-104,21,-4,-39,96,37)],'B10':[(-52,-156,-7,47,-78,57)],
        'B06':[(-43,6,-5,66,71,22)]}
def batches(buf,part):
 size=struct.unpack_from('<I',buf,12)[0];j=json.loads(buf[20:20+size]);address=28+size
 assert j['asset']['version']=='2.0'and not j.get('animations')
 mats=defaultdict(list)
 def visit(i,parent):
  d=j['nodes'][i]
  assert not any(k in d for k in ('translation','rotation','scale'))
  obj=parent@np.asarray(d['matrix']).reshape(4,4).T if 'matrix'in d else parent
  if 'mesh'in d:mats[d['mesh']].append(obj)
  for key in d.get('children',[]):visit(key,obj)
 for i in j['scenes'][j.get('scene',0)]['nodes']:visit(i,C)
 def a(i):
  m=j['accessors'][i];b=j['bufferViews'][m['bufferView']]
  assert not b.get('byteStride') and 'sparse'not in m
  dt={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[m['componentType']]
  n={'VEC3':3,'VEC4':4,'VEC2':2,'SCALAR':1}[m['type']]
  return np.frombuffer(buf,dt,m['count']*n,offset=address+b.get('byteOffset',0)+m.get('byteOffset',0)).reshape(-1,n).copy()
 for idx,instances in mats.items():
  parent=j['meshes'][idx];name=parent['name']
  # Distant trees in B08 are outside the rooms under study.
  if part=='B08'and name.startswith(('Plane ·','Tilia •','Ginkgo ·')):continue
  arrays=defaultdict(list)
  for p in parent['primitives']:
   assert p.get('mode',4)==4
   props=p['attributes'];t=a(p['indices']).reshape(-1,3);q=a(props['POSITION'])
   m=j['materials'][p['material']];b=m['pbrMetallicRoughness']
   base=np.array(b['baseColorFactor'][:3],'f')
   if 'COLOR_0'in props:
    c=a(props['COLOR_0'])[:,:3]
    base=base*c.astype('f')/(255 if c.dtype=='u1'else 1)
   rgb=np.rint((np.clip(base,0,1)**(1/2.2))*[31,63,31]).astype('u2')
   tag=((rgb[...,0]<<11)|(rgb[...,1]<<5)|rgb[...,2])
   arrays[int(m.get('alphaMode')=='BLEND')].append((q,t,tag))
  for glass,sub in arrays.items():
   pt=sum(len(q)for q,_,_ in sub)
   col=np.empty(pt,dtype='<u2');xyz=np.empty((pt,3),dtype='f')
   tri=[];n=0
   for v,t,c in sub:
    col[n:n+len(v)]=c;xyz[n:n+len(v)]=v;tri.append(t.astype('u4')+n)
    n+=len(v)
   tri=np.vstack(tri)
   mat=np.stack(instances)[:,:3]
   lo,hi=xyz.min(0).astype('d'),xyz.max(0).astype('d')
   mid=(lo+hi)*.5
   span=(hi-lo)*.5
   pivot=mat[:,:,:3]@mid+mat[:,:,3]
   ext=np.abs(mat[:,:,:3])@span
   if part in LIMITS:
    keys=np.zeros(len(pivot),dtype=bool)
    for lim in LIMITS[part]:
     keys|=np.logical_and(pivot+ext>=lim[:3],pivot-ext<=lim[3:]).all(axis=1)
    mat=mat[keys];pivot=pivot[keys];ext=ext[keys]
   if len(mat)==0:continue
   assert len(xyz) and len(tri) and int(tri.max())<len(xyz) and np.isfinite(mat).all()
   mn=(pivot-ext).min(0);mx=(pivot+ext).max(0)
   # Each mesh gets its own normalisation. Bake into the instance rows.
   # Maximum error is measured on all original vertices before publication.
   scale=np.maximum(span.astype('d')/32763.,1.e-8)
   pos=np.rint((xyz.astype('d')-mid)/scale)
   assert np.max(abs(pos))<=32764
   err=np.max(np.abs(pos*scale+mid-xyz),axis=0)
   deviation=float(np.max(np.linalg.norm(np.abs(mat[:,:,:3])@err,axis=1)))+float(np.linalg.norm(np.maximum(abs(mn),abs(mx)))*1.2e-7)
   if deviation>.006:raise ValueError((name,deviation))
   mat[:,:,3]=pivot
   mat[:,:,:3]*=scale
   vert=np.empty((len(pos),4),'<i2')
   vert[:,:3]=pos;vert[:,3]=col.view('<i2')
   dtype='<u2'if len(vert)<65536 else '<u4'
   yield [name,len(vert),tri.size,len(mat),glass,[round(t,4)for t in np.r_[mn,mx]],round(deviation,8)],vert,tri.astype(dtype),mat.astype('<f4')
def check_file(file):
 p=decode(file);raw=zlib.decompress(base64.b64decode(p.pop('z')))
 assert digest(raw)==p['sha256']
 i=0;nf=0
 for name,n,ix,k,l,b,e in p['packets']:
  v=np.frombuffer(raw,'<i2',4*n,i).reshape(n,4)
  i+=v.nbytes
  t=np.frombuffer(raw,'<u2' if n<65536 else'<u4',ix,i)
  assert t.max()<n and e<.006 and k>0 and ix%3==0
  i=(i+t.nbytes+3)&~3
  a=np.frombuffer(raw,'<f4',k*12,i).reshape(k,3,4)
  assert np.isfinite(a).all()
  i+=a.nbytes;nf+=k*(ix//3)
  pos=a[:,:,:3]@np.column_stack([v[:,:3].min(0),v[:,:3].max(0)]).astype(float)
  assert np.isfinite(pos).all()
 assert len(raw)==i and nf==p['triangles']
 p.pop('packets')
 return p
def pack(key,component,verify=False):
 src=G/component['file'];assert sha(src)==component['sha256']
 target=W/'parts'/(key+'.js');target.parent.mkdir(exist_ok=True)
 if verify:
  meta=check_file(target);assert meta['source']==component['sha256']
  return meta
 g=io.BytesIO();groups=[];nv=nt=ni=0;error=0.
 with src.open('rb')as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)as b:
  for packet,verts,idx,inst in batches(b,key):
   g.write(verts.tobytes());g.write(idx.tobytes());g.write(b'\0'*(-g.tell()%4));g.write(inst.tobytes())
   groups.append(packet);nv+=len(verts);nt+=len(idx)*len(inst);ni+=len(inst);error=max(error,packet[-1])
 data=g.getvalue()
 meta=dict(source=component['sha256'],file=component['file'],part=key,sha256=digest(data),size=len(data),
           vertices=nv,triangles=nt,placements=ni,draws=len(groups),max_error_m=error)
 if key not in LIMITS:assert nt==component['placedTriangles'],(nt,component['placedTriangles'])
 put(target,encode('CampusBlock',dict(**meta,packets=groups,z=packed(data))))
 assert check_file(target)==meta
 return meta
def main():
 p=argparse.ArgumentParser();p.add_argument('parts',nargs='*');p.add_argument('--check',action='store_true')
 a=p.parse_args()
 components={c['part'][:3]:c for c in read(G/'index.json')['parts']}
 requested=a.parts or ['B%02d'%i for i in range(5,14)]
 records=[]
 for key in requested:
  report=pack(key,components[key],a.check)
  print(key,report['draws'],report['vertices'],report['triangles'],report['max_error_m'],flush=True)
  records.append(report)
 if not a.parts:
  dest=W/'parts/index.json'
  if not a.check:put(dest,json.dumps(records,indent=1)+'\n')
  assert read(dest)==records
if __name__=='__main__':main()
