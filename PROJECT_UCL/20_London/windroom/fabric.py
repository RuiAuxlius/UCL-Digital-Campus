"""Additional exterior detail for the offline field viewer.
Read original editable release exports, keeping the local XYZ system.
Reuse full geometry for hangings with per-vertex samples of the original fabric.
"""
from pathlib import Path
import io,mmap,sys,json,struct,hashlib
import numpy as np
from collections import Counter,defaultdict
from PIL import Image
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'climate'))
import wake_geometry as geom
W=D.parent/'tmp/Wind';W.mkdir(exist_ok=True)
EX=D.parents[1]/'17_Exports/London'
geom.W=W;geom.C=W
log=Counter()
def clean(v,col,t):
 t=np.asarray(t,dtype='i4');v=np.asarray(v,dtype='f4')
 q=v[t]
 mask=(q.max(1)>[-59,-81,-.33]).all(1)&(q.min(1)<[59,45,51]).all(1)
 mask&=(np.abs(q)<127.94).all((1,2))
 if not mask.any():return
 use,index=np.unique(t[mask].ravel(),return_inverse=True)
 if len(use)>65000:
  for j in range(0,len(t),19000):yield from clean(v,col,t[j:j+19000])
  return
 z=np.asarray(col)
 if z.ndim==1:z=np.broadcast_to(z,(len(v),3))
 yield v[use],np.rint(np.clip(z[use],0,255)).astype('u1'),index.reshape(-1,3)
def cluster(v,t,interval):
 # Quantise only the bin key, retain the centroid of the source vertices.
 q=np.floor(v/np.array(interval)+.5).astype('i4')
 q-=q.min(0)
 keys=(q[:,0].astype('i8')*16384+q[:,1])*16384+q[:,2]
 assert q.max()<16384
 _,idx,n=np.unique(keys,return_inverse=True,return_counts=True)
 w=np.stack([np.bincount(idx,weights=x)/n for x in v.T],axis=1)
 f=idx[t];a,b,c=f.T;f=f[(a!=b)&(b!=c)&(a!=c)]
 if len(f):
  p=np.ascontiguousarray(np.sort(f.astype('i4'),axis=1)).view('V12').ravel()
  f=f[np.unique(p,return_index=True)[1]]
 return w,f
def basic():
 shades=np.arange(-2,3)[:,None]*.013*np.array([1.,1.,.671])+[.127,.182,.072]
 sw=np.rint(255*np.vstack([shades,[.114,.085,.064]])).astype('i4')
 for name,v,c,t in geom.study():
  tc=c[t[:,0]].astype('i4');keep=np.ones(len(t),bool)
  if name.startswith('B03'):
   for a in sw:keep&=~np.all(tc==a,axis=1)
   log['removed_canopy_proxy']+=int(sum(~keep))
  if name.startswith('B01'):
   keep&=~np.all(tc==[143,131,110],axis=1)
   log['removed_column_proxy']+=int(sum(~keep))
   loc=v[t[:,0]]
   keep&=~((np.abs(loc[:,0])<12)&(loc[:,2]>7.3)&(loc[:,2]<14.8)&(loc[:,1]<5.)&np.all(tc==255,axis=1))
  for a,b,z in clean(v,c,t[keep]):
   yield name,a,b,z
 assert log['removed_column_proxy']==20736
 assert log['removed_canopy_proxy']==1104
def branches(v,t,i):
 # Planar leaves have 8, 10 or 14 triangles in the Blender source.
 # Derive a folded four-face spray from each retained group of leaves.
 m={0:8,2:8,3:10,7:8,36:14}[i]
 assert len(t)%m==0,(i,len(t))
 corners=v[t.reshape(-1,m*3)];centre=corners.mean(1)
 # One actual leaf per small group. Keep the real attachment and directions.
 q=np.floor(centre/.295).astype('i4')
 _,sub=np.unique(np.ascontiguousarray(q).view('V12').ravel(),return_index=True)
 sub=sub[::3]
 p=corners[sub];a=centre[sub];r=np.arange(len(a))
 far=p[r,((p-a[:,None,:])**2).sum(2).argmax(1)]-a
 axis=far/np.maximum(1.e-8,np.linalg.norm(far,axis=1))[:,None]
 off=p-a[:,None,:];b=off-((off*axis[:,None,:]).sum(2)[:,:,None]*axis[:,None,:])
 side=b[r,(b*b).sum(2).argmax(1)]
 normal=np.cross(axis,side)
 # Broaden representative blades, with a limit to keep the measured silhouette.
 dx=axis*np.clip(np.linalg.norm(far,axis=1)*2.8,.095,.236)[:,None]
 dy=side/np.maximum(1.e-8,np.linalg.norm(side,axis=1))[:,None]*np.clip(np.linalg.norm(side,axis=1)*2.47,.063,.196)[:,None]
 z=np.stack((a+.26*normal,a+dx,a+dy,a-dx,a-dy),axis=1)
 return z.reshape(-1,3),(5*r[:,None]+[0,1,2,0,2,3,0,3,4,0,4,1]).reshape(-1,3)
def detailed(file,code):
 with file.open('rb') as handle:
  buf=mmap.mmap(handle.fileno(),0,access=mmap.ACCESS_READ)
  n=struct.unpack_from('<I',buf,12)[0]
  g=json.loads(buf[20:20+n]);off=n+28
  transforms=defaultdict(list)
  def descend(i,T,level):
   r=g['nodes'][i]
   if 'matrix'in r and level:T=T@np.asarray(r['matrix']).reshape(4,4).T
   if 'mesh'in r:transforms[r['mesh']].append(T)
   for j in r.get('children',[]):descend(j,T,level+1)
  for node in g['scenes'][0]['nodes']:descend(node,np.eye(4),0)
  def read(i):
   a=g['accessors'][i];b=g['bufferViews'][a['bufferView']]
   k={'VEC3':3,'VEC2':2,'SCALAR':1}[a['type']]
   return np.frombuffer(buf,dtype={5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']],offset=off+b.get('byteOffset',0)+a.get('byteOffset',0),count=a['count']*k).reshape(-1,k).copy()
  def texture(i,uv):
   tex=g['textures'][i];im=g['images'][tex['source']]
   view=g['bufferViews'][im['bufferView']];head=off+view['byteOffset']
   p=np.asarray(Image.open(io.BytesIO(buf[head:head+view['byteLength']])).convert('RGB'))
   y=np.clip((uv[:,1]*len(p)).astype(int),0,len(p)-1)
   x=np.clip((uv[:,0]*p.shape[1]).astype(int),0,p.shape[1]-1)
   return ((p[y,x].astype('f4')/255.)**2.2)*255.
  for i,m in enumerate(g['meshes']):
   if i not in {1:[14,16,19,21,22,26,29,32,30,31],2:[60,61,29,31],3:[0,2,3,7,36,14,15,16,17,40,41,42,43]}[code]:continue
   for p in m['primitives']:
    mat=g['materials'][p['material']];typ=mat['name'];pbr=mat['pbrMetallicRoughness']
    vc=np.array(pbr.get('baseColorFactor',[1.,1.,1.])[:3])*255.
    v=read(p['attributes']['POSITION']);t=read(p['indices']).reshape(-1,3)
    label='B%02d · '%code
    if code==1 and i==14:
     label+='Flutes and capitals'
     if not typ.startswith('flute'):continue
     if v[:,1].min()<1. and v[:,1].max()>4.:r=[.025,.16,.025]
     else:r=[.045,.036,.045]
     if len(t)>240:v,t=cluster(v,t,r)
    elif code==1 and i==32:
     if not typ.startswith('printed'):continue
     label+='Hanging'
     vc=texture(pbr['baseColorTexture']['index'],read(p['attributes']['TEXCOORD_0']))
    elif code==1 and i in (30,31):
     label+='Casts';v,t=cluster(v,t,.046)
    elif code==1:
     if i==26 and typ not in ('crLead','crSeam','crFlashing','crTrim','crCover'):continue
     if i in (16,19,21,22)and typ in ('lead','pedWall','pedReturn','base200','brushedLead'):continue
     label+='Gable and fret';v,t=cluster(v,t,.031)
    elif code==2:
     if i in (60,61):
      if typ not in ('sashCream','putty','iron','latchPin','soot','pale'):continue
      label+='Window'
      # Retain window frames and stops while dropping tiny internal fittings.
      if typ not in ('sashCream','putty','pale'):v,t=cluster(v,t,.064)
     else:
      label+='Engaged order';v,t=cluster(v,t,.078)
    elif i in (0,2,3,7,36):
     if typ.startswith('leaf'):
      label+='Leaves';v,t=branches(v,t,i)
      r=v[:,1]/max(v[:,1].max(),1.)
      vc=vc[None,:]*(.74+.55*r[:,None])
     else:
      label+='Trunk';v,t=cluster(v,t,.105 if typ.endswith('Tip')else .067)
    else:
     label+='Garden';v,t=cluster(v,t,.087)
    if not len(t):continue
    for T in transforms[i]:
     w=(v@T[:3,:3].T+T[:3,3])[:,[0,2,1]];w[:,1]*=-1
     for x,c,f in clean(w,vc,t):
      log[label]+=len(f);yield label,x,c,f
def assemble(files):
 yield from basic()
 for i,file in enumerate(files,1):yield from detailed(file,i)
def batch(rows):
 last=None;vs=[];cs=[];fs=[];n=0
 for name,v,c,f in rows:
  if n and (n+len(v)>63000 or name!=last):
   yield last,np.concatenate(vs),np.concatenate(cs),np.concatenate(fs)
   vs=[];cs=[];fs=[];n=0
  vs.append(v);cs.append(c);fs.append(f+n);n+=len(v);last=name
 if n:yield last,np.concatenate(vs),np.concatenate(cs),np.concatenate(fs)
if __name__=='__main__':
 files=[next(EX.glob('B%02d_*.glb'%i))for i in [1,2,3]]
 sources={p.name:geom.sha(p)for p in [geom.G]+files}
 sign=hashlib.sha256(json.dumps(sources,sort_keys=True).encode()).hexdigest()
 geom.package(batch(assemble(files)),'chamber','AirBuildings',sign)
 report=geom.json.loads((W/'chamber.json').read_text())
 assert report['triangles']==sum(len(f)for _,_,_,f in geom.read('chamber'))
 body=json.dumps(dict(sources=sources,sha256=report['sha256'],counts=log,triangles=report['triangles']),indent=1,ensure_ascii=False)
 if '--check'in sys.argv:assert body==(D/'fabric.json').read_text()
 else:(D/'fabric.json').write_text(body)
 print(log)
