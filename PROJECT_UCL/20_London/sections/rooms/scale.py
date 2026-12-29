"""Small, local WebGL packets with two levels of detail. The original
positions, attributes and instance transforms come from the read-back GLBs.
Repeated seating is instanced by the exact evaluated transforms. Both levels
use true 3D corner normals. No screen background, view-dependent cards or
output image is used as geometry.
"""
from geometry17 import *
import io,argparse
# Include the Gordon Street garden and the building behind it as true geometry.
LIMITS={'Mezzanine':(9,35,-2,61,118,32),'Windows':(-46,16,-2,14,71,26),'Circle':(-14,54,0,10,86,22)}
LIMITS['Panel']=LIMITS['Circle']
def proxy(model):
 key=model.key;p=TMP/(key+'.cut');receipt=TMP/(key+'.cut.json')
 seed=[model.hash,sha(W/'lower.cjs')]
 if not(receipt.exists()and p.exists()and read(receipt)==[seed,sha(p)]):
  temp=p.with_suffix('.processing')
  sp.run(['node',str(W/'lower.cjs'),str(model.path),str(temp)],check=True)
  temp.replace(p);put(receipt,[seed,sha(p)])
 return p
def glass(m):
 b=m['pbrMetallicRoughness']
 return int(b['baseColorFactor'][3]<.63 or ('glass'in m['name'].lower() and b['baseColorFactor'][3]<.95))
def wardrobe(model):
 # One texture-array layer per recorded outfit. The unscaled original
 # JPEG already travels inside the GLB. Ship a smaller mip source here.
 from PIL import Image
 rows=[];size=1280 if model.key=='Circle'else 640
 for item in model.doc.get('textures',[]):
  asset=model.doc['images'][item['source']]
  region=model.doc['bufferViews'][asset['bufferView']]
  start=region['byteOffset']+model.offset
  with Image.open(io.BytesIO(model.buf[start:start+region['byteLength']]))as im:
   rgb=im.convert('RGB').resize((size,size),Image.Resampling.LANCZOS)
   b=io.BytesIO();rgb.save(b,format='JPEG',quality=97 if size>1000 else 91,subsampling=0)
   rows.append(base64.b64encode(b.getvalue()).decode('ascii'))
 return rows
def palette(model):
 vals=[];labels=[]
 for m in model.materials:
  p=m['pbrMetallicRoughness'];base=p['baseColorFactor']
  name=m['name'];labels.append(name)
  em=m.get('emissiveFactor',[0.,0.,0.])
  # Finish class drives analytic grain under grazing light. The textured
  # offline material remains in the .blend, including its measured roughness.
  kind=0
  for i,words in enumerate((
    'timber oak honey sawn wood ashwalnut broadboard walnut maple cherry parquet veneer plywood stained joist mahog oakdark kerf floorwood deskwood',
    'fabric textile felt wool velvet velour carpet upholstery linen cloth weave drape mask baffle sisal satin cotton pepper',
    'terrazzo concrete granite marble stone limestone cement aggregate terraz slate cast buff flint mortar fair-faced terrazzo',
    'bronze iron nickel brass metal aluminium steel pewter chrome zinc',
    'paper ivory parchment chalk card stock page leafprint',
    'brick soot bole pointing buffbrick clay fired',
    'plant foliage chlor leaf • evergreen hedge'
    ),1):
   if any(w in name.lower() for w in words.split()if w!='•'):kind=i;break
  if glass(m):kind=8
  if m.get('extras',{}).get('flown'):kind=9
  rough=p['roughnessFactor'];metal=p['metallicFactor']
  layer=p['baseColorTexture']['index']+1 if 'baseColorTexture'in p else 0
  vals.append([*base,*em,rough,metal,kind/255.,layer/255.,0.])
 return np.array(vals,'<f4'),labels
def octaves(n):
 assert np.isfinite(n).all()
 n=n/np.maximum(abs(n).sum(axis=1,keepdims=True),1.e-15)
 u=n[:,:2]
 xy=np.where(n[:,2,None]<0,(1.-abs(u[:,::-1]))*np.where(u<0,-1.,1.),u)
 return np.rint(np.clip(xy,-1,1)*32766).astype('<i2')
def solids(model,path):
 key=model.key
 groups=defaultdict(list);stats=Counter()
 # Geometry above Wilkins at first-floor library level is present in the
 # full GLB. Skip small opaque book spines and shelf hardware behind ceilings
 # here. Keep the actual wall, glazing, light wells and roof geometry.
 hide=('Volume •','Spine •','Bound volume','Gilt •','Shelf mark','Oak back','Bands •','Recessed power •')
 with path.open('rb')as f:
  for j,m in enumerate(model.meshes):
   mat=model.inside(j,LIMITS[key])
   if key=='Windows'and m['name'].startswith(hide):mat=mat[:0]
   for p in m['primitives']:
    n,b,u,v=struct.unpack('<IIff',f.read(16));both=f.read((n+b)*4)
    original=model.attr(p['indices'])
    # A single stave line is thinner than the ordinary chair tolerance.
    if m["name"].endswith("msCopy") or "Perforated counterfoil"in m["name"]:
     both=original.astype("<u4").tobytes()*2;n=b=original.size;u=v=0.
    stats['source']+=len(original)*len(model.instances[j])
    if not len(mat):continue
    attrs=p['attributes'];k=p['material'];glaze=glass(model.materials[k])
    hi=from_blob(both,'<u4',n,0);lo=from_blob(both,'<u4',b,n*4)
    assert 0<len(lo)<=len(hi)<=original.size and n%3==0 and b%3==0
    xyz=model.attr(attrs['POSITION']);norm=model.attr(attrs['NORMAL'])
    stats['within']+=len(original)*len(mat)
    stats['near']+=n//3*len(mat);stats['far']+=b//3*len(mat)
    stats['high_estimate_um']=max(stats['high_estimate_um'],math.ceil(u*1.e6))
    stats['low_estimate_um']=max(stats['low_estimate_um'],math.ceil(v*1.e6))
    stats['placements']+=len(mat);stats['parts']+=1
    # Group solids that share the very same instance list. Split static
    # assemblies into culling cells, retaining their full source extents.
    if len(mat)>1:zone=(glaze,mat.tobytes())
    else:
     center=(xyz.min(0).astype('d')+xyz.max(0))*.5
     world=mat[0,:,:3]@center+mat[0,:,3]
     radius=max(abs(mat[0,:,:3])@(xyz.max(0)-xyz.min(0)))
     zone=(glaze,mat.tobytes(),*np.floor(world/[5.,5.,4.]).astype(int),radius>.75)
    uv=model.attr(attrs['TEXCOORD_0'])if 'TEXCOORD_0'in attrs else None
    if uv is not None:
     assert np.isfinite(uv).all()
     stats['dressed']+=len(mat)
    groups[zone+(uv is not None,)].append((xyz,norm,k,hi,lo,uv))
  assert not f.read(1)
 for zone,items in groups.items():
  tr=np.frombuffer(zone[1],'<f8').reshape((-1,3,4))
  # Separate disconnected batches near the mobile 16-bit index limit.
  parts=[];v=0
  for item in items:
   if v and v+len(item[0])>=64000:
    yield zone[0],tr,parts,stats
    parts=[];v=0
   parts.append(item);v+=len(item[0])
  if parts:yield zone[0],tr,parts,stats

def packet(items,tr,glass):
 dx=[];ds=[];colors=[];tex=[];hi=[];lo=[];v=0
 for xyz,norm,k,h,l,uv in items:
  used=np.zeros(len(xyz),dtype=bool);used[h]=1;used[l]=1
  t=np.cumsum(used,dtype='u4')+(v-1 if v>0 else 0)
  if v==0:t-=1
  hi.append(t[h]);lo.append(t[l]);dv=int(used.sum());v+=dv
  colors.append(np.full(dv,k,'<i2'))
  dx.append(xyz[used]);ds.append(norm[used])
  if uv is not None:tex.append(uv[used])
 x=np.vstack(dx);n=np.vstack(ds)
 hi=np.concatenate(hi);lo=np.concatenate(lo);col=np.concatenate(colors)
 assert int(hi.max())<v and int(lo.max())<v and len(x)==len(col)==v
 A=x.min(0).astype('d');B=x.max(0).astype('d');center=(A+B)*.5
 # Use a *uniform* step per chunk. This preserves the local normal frame.
 scale=max(float(max(B-A))*(.5/32761),1.e-10)
 pos=np.rint((x-center)/scale).astype('<i2')
 assert abs(pos.astype('i4')).max()<=32762
 result=np.empty((v,8 if tex else 6),'<i2');result[:,:3]=pos;result[:,3]=col;result[:,4:6]=octaves(n)
 if tex:
  uv=np.vstack(tex)
  assert -.002<float(uv.min()) and float(uv.max())<1.002,(uv.min(),uv.max())
  result[:,6:8]=np.rint(np.clip(uv,0.,1.)*65535.).astype("<u2").view("<i2")
 xf=tr.copy()
 xf[:,:,3]=tr[:,:,:3]@center+tr[:,:,3]
 xf[:,:,:3]=tr[:,:,:3]*scale
 mat=xf.astype('<f4')
 dist=np.max(abs((center+pos.astype('d')*scale)-x),axis=0)
 # Conservative bound on the position error, excluding the independent
 # simplification estimate, which is explicitly recorded in the report.
 delta=(abs(tr[:,:,:3])@dist)+abs(mat-xf)@np.array([32762]*3+[1])
 err=np.max(np.linalg.norm(delta,axis=1))
 if err>.008:raise ValueError(err)
 typ='<u2'if v<65535 else'<u4'
 def cells(a):
  # Remove triangles with duplicate corners after quantisation.
  q=a.reshape(-1,3);r=pos[q].astype('i4')
  ok=((r[:,1]!=r[:,0]).any(1)&(r[:,2]!=r[:,0]).any(1)&(r[:,1]!=r[:,2]).any(1))
  return q[ok].ravel().astype(typ)
 h=cells(hi);l=cells(lo)
 if not len(h):return
 if not len(l)or len(l)>len(h):l=h
 same=len(h)==len(l)and np.array_equal(h,l)
 bounds=np.r_[pos.min(0),pos.max(0)].tolist()
 return [v,len(h),0 if same else len(l),len(mat),int(glass),bounds,round(float(err),8),int(bool(tex))],result,h,(None if same else l),mat
def pack(key):
 model=Model(key);cut=proxy(model)
 stream=io.BytesIO();parts=[]
 palette16,labels=palette(model)
 assert len(palette16)<2048
 stream.write(palette16.tobytes())
 for gl,tr,items,stats in solids(model,cut):
  q=packet(items,tr,gl)
  if not q:continue
  size,verts,idx,far,mat=q
  parts.append(size)
  for b in (verts,idx,far,mat):
   if b is not None:
    stream.write(b.tobytes());stream.write(b'\0'*(-stream.tell()%4))
 data=stream.getvalue()
 raw=dict(room=key,frame=model.frame,views=model.views,source=model.hash,parts=parts,
    bytes=len(data),sha256=digest(data),colours=len(palette16),info=dict(stats),
    box=LIMITS[key],garments=wardrobe(model),z=b64(data))
 p=W/'banks'/(key+'.js');p.parent.mkdir(exist_ok=True)
 put(p,'window.ROOM='+short(raw)+';\n')
 print(key,len(parts),'raw MB',round(len(data)*1.e-6,2),'packed',round(p.stat().st_size*1.e-6,2),dict(stats))
 put(T/(key+'Colours.json'),labels)
 return p
def inspect(key):
 p=W/'banks'/(key+'.js');packet=readjs(p)
 data=un64(packet.pop('z'));assert len(data)==packet['bytes']and digest(data)==packet['sha256']
 assert packet['source']==sha(source(key)) and key==packet['room']
 stats=packet['info'];m=packet['colours']
 table=from_blob(data,'<f4',m*12,0);assert np.isfinite(table).all() and min(table)>=0 and max(table)<=1
 i=m*48;close=far=unique=instances=0;maxerr=0.
 for count,nh,nl,k,g,b,e,uv in packet['parts']:
  assert k>0 and nh%3==nl%3==0 and nh and 0<=nl<=nh
  x=from_blob(data,'<i2',count*(6+2*uv),i).reshape(count,6+2*uv);i+=x.nbytes
  if uv:
   outfits=table.reshape(-1,12)[x[:,3],10]*255
   assert .95<np.min(outfits) and np.max(outfits)<len(packet['garments'])+.05
  assert x[:,3].min()>=0 and x[:,3].max()<m and b==np.r_[x[:,:3].min(0),x[:,:3].max(0)].tolist()
  for n in (nh,nl):
   if not n:continue
   y=from_blob(data,'<u2'if count<65535 else'<u4',n,i);i=(i+y.nbytes+3)&~3
   assert y.max()<count
  mat=from_blob(data,'<f4',k*12,i).reshape(-1,3,4);i+=mat.nbytes
  assert np.isfinite(mat).all()and np.min(abs(np.linalg.det(mat[:,:,:3].astype(float))))>0
  close+=nh//3*k;far+=(nl or nh)//3*k;unique+=count;instances+=k;maxerr=max(maxerr,e)
 assert i==len(data)and close>=far>30000 and maxerr<.008 and close<=stats['near']<=stats['within']<=stats['source']
 out=dict(part=key,source=packet['source'],file=sha(p),bytes=p.stat().st_size,vertices=unique,placements=instances,
   groups=len(packet['parts']),triangles=close,far=far,quantized_error_m=maxerr,raw=stats)
 print(out)
 return out
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('keys',nargs='+',choices=list(NAMES))
 p.add_argument('--check',action='store_true');a=p.parse_args()
 for key in a.keys:
  if not a.check:pack(key)
  report=inspect(key);stamp=H/('Mobile'+key+'.json')
  if not a.check:put(stamp,report)
  assert read(stamp)==report
