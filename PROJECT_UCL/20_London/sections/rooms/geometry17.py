"""Reader for the camera-visible static Rooms GLBs. The embedded cameras
and photometric controls are already stored in the Blender coordinate frame.
The geometry uses glTF +Y. All derived data goes back to Z-up, in metres.
"""
from pathlib import Path
import os,sys,math,struct,mmap,subprocess as sp,base64,zlib,hashlib,json
for key in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS'):os.environ[key]='1'
from collections import defaultdict,Counter
import numpy as np
W=Path(__file__).resolve().parent
D=W.parents[1];T=D/'tests/Rooms17';TMP=D/'tmp/Rooms17'
H=D/'logs/Halls16';G=D.parent/'17_Exports/London/Workshop/Rooms'
T.mkdir(exist_ok=True);TMP.mkdir(exist_ok=True,parents=True)
def read(p):return json.loads(p.read_text(encoding='utf8'))
def sha(p):
 with p.open('rb')as h:return hashlib.file_digest(h,'sha256').hexdigest()
def short(obj):return json.dumps(obj,ensure_ascii=False,separators=(',',':'))
def put(p,data):
 t=p.with_suffix('.stage');t.write_text(data if isinstance(data,str)else json.dumps(data,ensure_ascii=False,indent=1)+'\n',encoding='utf8')
 t.replace(p)
def b64(a):return base64.b64encode(zlib.compress(a,6)).decode('ascii')
def un64(s):return zlib.decompress(base64.b64decode(s))
def digest(x):return hashlib.sha256(x).hexdigest()
def readjs(p):return json.loads(p.read_text().partition('=')[2].strip().rstrip(';'))
def from_blob(b,dtype,num,offset):return np.frombuffer(b,dtype,num,offset=offset)
C=np.array([[1,0,0,0],[0,0,-1,0],[0,1,0,0],[0,0,0,1]],'d')
NAMES={'Mezzanine':'Mezzanine','Windows':'High Windows','Circle':'Circle Slips','Panel':'House Lights'}
# Conservative spatial limits for geometry, as well as the smaller area
# supporting the walking grid. The full portable GLBs retain every area.
EXT={
 'Mezzanine':[(5,35,-4,73,118,32),(22,54,-1,47,88,18)],
 'Windows':[(-60,-3,-4,50,79,39),(-38,19,-.5,10,56,9)],
 'Circle':[(-15,53,-2,13,89,24),(-13,56,.25,9,85,14)]
}
EXT['Panel']=EXT['Circle']
def source(key):return G/(NAMES[key]+'.glb')
class Model:
 def __init__(self,key):
  self.key=key
  f=source(key);rec=read(f.with_suffix('.json'))
  self.hash=rec['sha256']
  assert sha(f)==self.hash and rec['audit']['sha256']==self.hash
  self.path=f
  with f.open('rb')as stream:self.buf=mmap.mmap(stream.fileno(),0,access=mmap.ACCESS_READ)
  s=struct.unpack_from('<I',self.buf,12)[0];self.offset=s+28
  j=self.doc=json.loads(self.buf[20:20+s])
  x=j['asset']['extras']
  assert x['sourceSHA256']==rec['source']
  self.views=x['views'];self.lights=x['luminaires'];self.materials=j['materials'];self.frame=x['frame']
  self.meshes=j['meshes'];self.instances=defaultdict(list)
  def visit(i,m):
   o=j['nodes'][i]
   if 'matrix'in o:m=m@np.array(o['matrix'],'d').reshape(4,4).T
   if 'mesh'in o:self.instances[o['mesh']].append((m[:3].copy(),o['name']))
   for c in o.get('children',[]):visit(c,m)
  for i in j['scenes'][j['scene']]['nodes']:visit(i,C)
  assert len(self.instances)==len(self.meshes)
  assert all('matrix' in v or not any(k in v for k in ('rotation','translation','scale')) for v in j['nodes'])
 def attr(self,n):
  a=self.doc['accessors'][n]
  b=self.doc['bufferViews'][a['bufferView']];assert 'byteStride'not in b
  dt={5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
  k={'VEC2':2,'VEC3':3,'SCALAR':1}[a['type']]
  x=from_blob(self.buf,dt,k*a['count'],self.offset+a.get('byteOffset',0)+b.get('byteOffset',0))
  return x.reshape(-1,2 if k==2 else 3)
 def inside(self,n,box):
  m=self.meshes[n];els=[self.doc['accessors'][v['attributes']['POSITION']]for v in m['primitives']]
  lo=np.array([v['min']for v in els]).min(0);hi=np.array([v['max']for v in els]).max(0)
  mat=np.stack([r[0]for r in self.instances[n]])
  center=mat[:,:,:3]@((lo+hi)*.5)+mat[:,:,3]
  extent=abs(mat[:,:,:3])@((hi-lo)*.5)
  return mat[((center+extent>=box[:3])&(center-extent<=box[3:])).all(1)]
 def info(self):
  rank=[]
  for i,m in enumerate(self.meshes):
   k=len(self.inside(i,EXT[self.key][0]))
   t=sum(len(self.attr(p['indices']))for p in m['primitives'])
   rank.append((k*t,k,len(self.instances[i]),m['name']))
  print(self.key,len(rank),sum(row[0] for row in rank),len(self.materials),'colours')
  for row in sorted(rank,reverse=True)[:20]:print(row)
if __name__=='__main__':
 for key in sys.argv[1:]:Model(key).info()
