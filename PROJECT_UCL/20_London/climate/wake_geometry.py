"""Derive architectural meshes for pathlines directly from Bloomsbury_Study.glb.
Coordinates in the output are the same local metres as CAM 116 and the solver.
The second layer is generated from the actual cell classifications, never the render.
"""
from pathlib import Path
import numpy as np
import io,struct,json,gzip,base64,zlib,hashlib,argparse
D=Path(__file__).resolve().parents[1]
G=D.parent/'17_Exports/London/Field/Bloomsbury_Study.glb'
W=D/'wake';W.mkdir(exist_ok=True)
C=D/'climate/checks'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def study():
 with G.open('rb')as f:
  magic,v,length,n,typ=struct.unpack('<4s4I',f.read(20))
  assert magic==b'glTF'and v==2 and typ==0x4e4f534a and length==G.stat().st_size
  g=json.loads(f.read(n));bin_n,kind=struct.unpack('<II',f.read(8));off=f.tell()
  assert kind==0x004e4942 and off+bin_n==length
  assert not any(any(a in q for a in ('matrix','translation','rotation','scale'))for q in g['nodes'])
  def data(i):
   z=g['accessors'][i];b=g['bufferViews'][z['bufferView']]
   ty={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[z['componentType']]
   dim={'VEC3':3,'VEC4':4,'SCALAR':1}[z['type']]
   assert not b.get('byteStride')
   f.seek(off+b.get('byteOffset',0)+z.get('byteOffset',0))
   return np.fromfile(f,dtype=ty,count=z['count']*dim).reshape(-1,dim)
  for m in g['meshes']:
   name=m['name']
   for p in m['primitives']:
    assert p.get('mode',4)==4
    a=p['attributes'];v=data(a['POSITION'])[:,[0,2,1]].copy()
    v[:,1]*=-1
    assert np.isfinite(v).all()
    col=data(a['COLOR_0'])[:,:3]
    tri=data(p['indices']).reshape(-1,3)
    # Include intersecting facades at both ends of a building. Accurate
    # final crop to the plate is done against world coordinates in GLSL.
    b=v[tri];lo,hi=b.min(1),b.max(1)
    ok=np.logical_and(hi>=(-59.,-96.,-.36),lo<=(59.,45.,52.)).all(1)
    ok&=(np.abs(b)<127.94).all((1,2))
    if not ok.any():continue
    tri=tri[ok];pts=v[tri]
    n=np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0])
    area2=np.einsum('ij,ij->i',n,n)
    ok=area2>0.00000045
    if not ok.any():continue
    used,ix=np.unique(tri[ok].ravel(),return_inverse=True)
    yield name,v[used],col[used],ix.reshape(-1,3)
def mask_faces(folder):
 info=json.loads((folder/'info.json').read_text())
 assert info['spacing']==1. and info['n']==[256,192,52]and info['origin']==[-128.,-104.,0.]
 a=np.fromfile(folder/'solids.u8','u1').reshape(52,192,256).transpose(2,1,0)==255
 lo=np.array([69,8,0]);hi=np.array([187,149,52])
 solid=a[tuple(slice(x,y)for x,y in zip(lo,hi))]
 # One visible quad for each interface. Do not draw buried interfaces.
 lab=np.array([[0,0],[1,0],[1,1],[0,1]])
 for j in range(3):
  for sign in (-1,1):
   if j==2 and sign==-1 and solid.shape[2]<2:continue
   shift=np.roll(solid,-sign,axis=j)
   last=[slice(None)]*3;last[j]=0 if sign==-1 else -1
   shift[tuple(last)]=False
   region=solid&~shift
   if j==2 and sign<0:region[:,:,0]=False
   base=np.argwhere(region)+lo+np.asarray(info['origin'])
   if sign>0:base[:,j]+=1
   order=np.zeros((4,3))
   order[:,(j+1)%3]=lab[:,0];order[:,(j+2)%3]=lab[:,1]
   if sign<0:order=order[[0,3,2,1]]
   for k in range(0,len(base),14000):
    xyz=base[k:k+14000,None,:]+order[None,:,:]
    tri=(4*np.arange(len(xyz))[:,None]+np.array([[0,1,2,0,2,3]])).reshape(-1,3)
    pts=xyz.reshape(-1,3)
    yield '1m air boundary',pts,np.full(pts.shape,93,'u1'),tri
def package(iterator,file,label,source):
 body=io.BytesIO()
 info=dict(format=1,factor=256,xyz='x, -z, y from glTF / metres',source=source,groups=[],bytes=0,vertices=0,triangles=0)
 for name,xyz,col,indices in iterator:
  q=np.rint(xyz*256)
  assert len(q)<65536 and np.abs(q).max()<=32767
  # Remove only triangles that collapse when storing positions.
  p=q[indices];cross=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
  indices=indices[(cross!=0).any(1)]
  if not len(indices):continue
  assert indices.max()<len(q)
  vertex=np.empty((len(q),4),'<i2');vertex[:,:3]=q
  c=col.astype('i4')
  vertex[:,3]=(((c[:,0]>>3)<<11)|((c[:,1]>>2)<<5)|(c[:,2]>>3)).astype('<i2')
  info['groups'].append([name,len(q),len(indices)])
  info['vertices']+=len(q);info['triangles']+=len(indices)
  body.write(vertex.tobytes());body.write(indices.astype('<u2').tobytes())
 raw=body.getvalue()
 info['bytes']=len(raw);info['sha256']=hashlib.sha256(raw).hexdigest()
 pack=zlib.compress(raw,6)
 js=(W/file).with_suffix('.js')
 js.write_text('window.'+label+'='+json.dumps(dict(**info,data=base64.b64encode(pack).decode()),ensure_ascii=False,separators=(',',':'))+';\n')
 info['encoded']=js.stat().st_size
 (C/(file+'.json')).write_text(json.dumps(info,ensure_ascii=False,indent=1))
 print(file,info['vertices'],'vertices',info['triangles'],'triangles',len(pack),'compressed',info['sha256'])
def read(file):
 info=json.loads((C/(file+'.json')).read_text())
 payload=json.loads((W/(file+'.js')).read_text().split('=',1)[1].strip()[:-1])
 body=zlib.decompress(base64.b64decode(payload.pop('data')))
 assert hashlib.sha256(body).hexdigest()==info['sha256']
 off=0
 for name,n,k in info['groups']:
  q=np.frombuffer(body,'<i2',n*4,off).reshape(-1,4);off+=n*8
  t=np.frombuffer(body,'<u2',k*3,off).reshape(-1,3);off+=6*k
  yield name,q[:,:3].astype('f')/info['factor'],q[:,3].astype('u2'),t
 assert off==len(body)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--flow',type=Path)
 a=p.parse_args()
 if not a.flow:
  name='portico';package(study(),name,'AirBuildings',sha(G))
 else:
  name='lattice';package(mask_faces(a.flow),name,'AirCells',sha(a.flow/'solids.u8'))
 print('Roundtrip',sum(len(t)for m,v,c,t in read(name)))
