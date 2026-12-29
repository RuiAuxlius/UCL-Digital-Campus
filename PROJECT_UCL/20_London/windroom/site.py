"""Offline reduced geometry for the browser instrument. No Blender or Metal import.

The wind grid is coarser than the native one. Use the 25 cm survey *directly*
for voxel fractions, horizon samples and the beam mesh. Pick one actual façade
record within each coarse wall texel rather than averaging opposite normals.
"""
from pathlib import Path
import numpy as np,json,hashlib,csv,base64,zlib,sys
D=Path(__file__).resolve().parent
A=D.parent/'climate/assets';W=D.parent/'tmp/Wind'
W.mkdir(exist_ok=True)
ms=json.loads((A/'surface.json').read_text())
assert ms['scene']=='UCL_011'
def sha(fp):
 with fp.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(obj,name='grid'):
 b=bytearray();spec={}
 for k,a in obj.items():
  a=np.ascontiguousarray(a)
  n=a.dtype.itemsize
  while len(b)%4:b.append(0)
  spec[k]=[len(b),a.size,a.dtype.str]
  b+=a.tobytes()
 out=W/(name+'.bin');out.write_bytes(b)
 return dict(shape=spec,length=len(b),sha=sha(out))
def skyview(g,p,walls):
 x,y,z=p[:,:3].T
 az=p[:,3];off=p[:,4]
 ux=(x+128+off*np.cos(az))*4
 uy=(y+104+off*np.sin(az))*4
 acc=np.zeros_like(z);weights=0.
 # Angular quadrature agrees with the native above-eave approximation.
 # A simplified sky view is kept under overhangs, the direct ray sees the void.
 for j in range(16):
  angle=np.pi*((j+.5)/16-.5)if walls else 2*np.pi*(j+.375)/16
  u=np.cos(angle+az)if walls else np.cos(angle)
  v=np.sin(angle+az)if walls else np.sin(angle)
  a=np.zeros_like(z);b=np.zeros_like(z)
  origin=z if walls else z+.112
  t=.753 if walls else 1.
  for k in range(32 if walls else 29):
   i=np.floor(ux+u*t).astype(np.int32);l=np.floor(uy+v*t).astype(np.int32)
   valid=(i>=0)&(l>=0)&(i<1024)&(l<768)
   i=np.clip(i,0,1023);l=np.clip(l,0,767)
   a=np.maximum(a,valid*(g[l,i,0]*.01-origin)*(4/t))
   b=np.maximum(b,valid*(g[l,i,1]*.01-origin)*(4/t))
   t+=max(1.,(.161 if walls else .162)*t)
  def integral(q):
   return .5-(np.arctan(q)+q/(1+q*q))/np.pi if walls else 1/(1+q*q)
  w=np.cos(angle)if walls else 1.
  acc+=(integral(a)*(1-.48*.87)+integral(np.maximum(a,b))*.48*.87)*w
  weights+=w
 return np.clip(acc/weights,0,.5 if walls else 1)
def atmosphere(g,nx=80,ny=88,nz=24,dx=2.,x0=-80,y0=-104):
 step=int(dx*4);assert step==dx*4
 i=int((x0+128)*4);j=int((y0+104)*4)
 mask=g[j:j+ny*step,i:i+nx*step]
 h,b,_,bottom,soffit=[q for q in np.moveaxis(mask,2,0)]
 assert mask.shape==(ny*step,nx*step,5)
 layers=[]
 def count(a):return a.reshape(ny,step,nx,step).sum((1,3),dtype=np.int16)
 for k in range(nz):
  z=(k+.5)*dx*100
  block=count((h>=z)&~((z>bottom)&(z<soffit)))
  # Keep all original crown fractions until the final quantisation.
  crown=count((b>=z)&(z>.269*b))
  layers.append(np.where(block>.335*step*step,255,np.floor(crown*250./(step*step)+.5)).astype('u1'))
 return np.stack(layers)
def sample(g):
 w=A/'quad.walls';header=np.fromfile(w,'<u4',count=8)
 magic,xx,yy,zz,n,refs,s,one=map(int,header)
 assert (magic,xx,yy,s,one)==(0x57434c36,512,384,32,1)
 walls=np.memmap(w,dtype='<f4',mode='r',offset=72+4*xx*yy*8+4*refs,shape=(n,8))
 i,j=np.meshgrid(np.arange(120),np.arange(144))
 ids=(j.ravel()*4+34)*1024+274+i.ravel()*4 # centres at x=-59.375, y=-95.375
 station={};sources=[]
 for r in csv.DictReader(open(D.parent/'observatory/stations.csv',encoding='utf-8-sig')):
  if int(r['minute_UTC'])or r['key']in station:continue
  x,y,z=(float(r[t+'_m'])for t in 'xyz');key=r['key']
  if key in ('north','south','wilkins'):
   raw=int(r['sample'])-xx*yy
   assert np.allclose(walls[raw,:3],[x,y,z],atol=.012)
   sources.append((key,raw,float(r['sky_fraction'])))
  else:
   a=int(np.floor((x+128)*4));b=int(np.floor((y+104)*4))
   p=(int(np.floor(y))+96)*120+int(np.floor(x))+60
   ids[p]=a+b*1024
   station[key]=[p,round(x,2),round(y,2),round(z,2),float(r['sky_fraction'])]
 m=g.reshape(-1,5)[ids]
 u=np.zeros((len(ids),9),dtype='<f4')
 u[:,0]=(ids%1024+.5)*.25-128.;u[:,1]=(ids//1024+.5)*.25-104.
 u[:,2]=m[:,0]*.01;u[:,5]=m[:,2];u[:,7]=ids
 u[:,6]=skyview(g,u,False)
 # Actual wall node nearest each 1.5 m cube centre, with priority at reference pins.
 block=np.asarray([80,96,24])
 pos=(walls[:,:3]+np.array([60.,96.,0.],dtype='f4'))/1.5
 idx=np.floor(pos).astype('i4')
 valid=np.flatnonzero(((idx>=0)&(idx<block)).all(axis=1))
 keys=idx[:,0]+80*(idx[:,1]+96*idx[:,2])
 r2=((pos-idx-.5)**2).sum(axis=1)
 for key,i,f in sources:r2[i]=-1
 order=valid[np.lexsort((r2[valid],keys[valid]))]
 order=order[np.r_[True,np.diff(keys[order])!=0]]
 a=np.zeros((len(order),9),dtype='<f4');a[:,:6]=walls[order,:6];a[:,7]=order;a[:,8]=1
 a[:,6]=skyview(g,a,True)
 for key,i,v in sources:
  k=int(np.flatnonzero(order==i)[0])
  station[key]=[len(u)+k,*map(float,a[k,:3]),v]
 allp=np.vstack((u,a))
 for key,(i,x,y,z,f) in station.items():
  coord=allp[i,:3]
  assert np.max(np.abs(coord-[x,y,z]))<.02,(key,coord)
  assert abs(allp[i,6]-f)<.003,(key,allp[i,6],f)
 lut=np.zeros((24,96,80),dtype='<u2');lut.ravel()[keys[order]]=np.arange(len(u)+1,len(allp)+1)
 assert len(station)==8 and len(allp)<65535
 return allp,lut,station
def build():
 src=A/'quad.grid';assert sha(src)==ms['sheets'][0]['sha256']
 assert np.array_equal(np.fromfile(src,'<f4',count=4,offset=24),[-128,-104,1,.25])
 g=np.memmap(src,dtype='<u2',mode='r',offset=40,shape=(768,1024,5))
 flags=atmosphere(g);params,lut,pins=sample(g)
 spec=write(dict(flags=flags,points=params,lut=lut,survey=g.transpose(2,0,1)))
 meta=dict(nx=80,ny=88,nz=24,x0=-80,y0=-104,dx=2.,horizontal=120*144,count=len(params),pins=pins,
       archive=spec,source=ms['scene'],master=ms['sha256'],horizontal_sha256=sha(src),vertical_sha256=sha(A/'quad.walls'),
       air_cells=int(np.sum(flags!=255)),solid_cells=int(np.sum(flags==255)),porous_cells=int(np.sum((flags>0)&(flags<255))))
 text=json.dumps(meta,ensure_ascii=False,indent=1)
 print(len(params),len(params)-17280,spec['length'],meta['air_cells'],meta['porous_cells'])
 if '--check'in sys.argv:assert text==(D/'site.json').read_text()
 else:(D/'site.json').write_text(text)
 return meta
def finer():
 conf=dict(nx=108,ny=120,nz=34,dx=1.5,x0=-81,y0=-104)
 g=np.memmap(A/'quad.grid',dtype='<u2',mode='r',offset=40,shape=(768,1024,5))
 f=atmosphere(g,**conf)
 out=W/'detail.flags';f.tofile(out)
 conf.update(air_cells=int(np.sum(f!=255)),solid_cells=int(np.sum(f==255)),porous_cells=int(np.sum((f>0)&(f<255))),sha256=sha(out))
 print(conf)
 (W/'detail.grid.json').write_text(json.dumps(conf,indent=1))
if __name__=='__main__':
 if '--detail'in sys.argv:finer()
 else:build()
