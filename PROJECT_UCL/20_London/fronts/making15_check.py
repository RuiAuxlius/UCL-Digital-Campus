"""CPU-only geometric audit. Does not run Blender or edit the host file.
python -B fronts/making15_check.py [--views] [--trace]
"""
from pathlib import Path
import sys,json,math,subprocess,struct
from collections import defaultdict
import numpy as np
import making15 as scene
from making15_parts import g,D,G,LOW,SPINE,MEZ,F1,DOWN,LANE,RAMP,colors
from making15_shop import FOOT,MEZZ,MST
from archive import Writer,triangles
from street15 import compile_routes,camera
T=D/'tests/Making15'
T.mkdir(exist_ok=True,parents=True)
def flatten():
 meshes=defaultdict(list);links=defaultdict(list)
 for key in g.DATA:
  p,i=triangles(key);material=key[2];title=key[1]+' / '+g.DATA[key][3]
  meshes[key[0]].append((p[i],material,title))
 for tag,group,ref,location,a,s in g.REFS:links[tag].append((ref,location,a,s))
 def things(tag,A,b):
  for q,m,t in meshes[tag]:yield q@A.T+b,m,t
  for ref,loc,a,s in links[tag]:
   assert ref in meshes
   yield from things(ref,A@(np.array(g.matrix(a)).reshape(3,3)*s),A@loc+b)
 data=list(things(None,np.identity(3),np.zeros(3)))
 xyz=np.concatenate([a for a,m,t in data]).astype('f4')
 sid=np.repeat(np.arange(len(data)),[len(a)for a,m,t in data])
 materials=[m for a,m,t in data]
 labels=[t+' • '+m for a,m,t in data]
 return xyz,sid,materials,labels
def local(a):
 return (np.asarray(a)-[*SPINE,.0])*[-1,-1,1]
def collect(info):
 p={};meta={}
 for name,k,walk,orig in compile_routes(info,[scene]):
  f=walk['keys'];v=local(walk['positions'])
  p[k]=np.stack([np.interp(np.arange(1,f[-1]+1),f,t) for t in v.T],axis=1)
  meta[k]=walk['record']
  assert np.max(abs(np.diff(p[k],axis=0)))<.054
 with np.load(D/'logs/UCL_014_eyes.npz')as eyes:
  for key in eyes.files:
   i=int(key)
   if i in p:continue
   a=local(eyes[key])
   d=((a>[-19.51,-6.825,-1.396])&(a<[15.497,34.823,38.81])).all(axis=1)
   if d.any():p[i]=a[d]
  for j in (337,338):
   a=local(eyes[str(j)])
   delta=p[j][[0,-1]]-a[[0,-1]]
   meta[j].update(delta=delta.round(4).tolist(),old_frames=len(a))
   assert np.max(np.abs(delta[:,:2]))<.004
 for i,(q,t,mm)in scene.REFRAME.items():p[i]=np.asarray([q])
 for i,name,q,t,mm in scene.cameras():p[i]=np.asarray([q])
 # A separate route probe for the optional climb to the mezzanine,
 # checking it is navigable even though 337 stops at the lower tables.
 a=LOW+1.63;b=MEZ+1.653
 angles=[(8.731,13.437,a),(10.863,13.889,a),(11.689,14.174,a),
         (12.362,14.368,a),(MST,14.712,a),(MST,FOOT-.125,a),
         (MST,MEZZ-.133,b),(MST,20.958,b),(12.433,21.319,b),
         (11.766,21.501,b),(11.068,21.96,b),(10.77,22.871,b),
         (10.217,23.365,b)]
 f,v,*_=camera(angles)
 p[-1]=np.stack([np.interp(np.arange(1,f[-1]+1),f,t)for t in v.T],axis=1)
 for j in range(115,120):
  circ=local(info['actors'][j]['circuit']);circ[:,2]+=1.635
  a=np.concatenate([np.linspace(u,v,int(np.linalg.norm(v-u)*17)+2)for u,v in zip(circ,np.roll(circ,1,axis=0))])
  p[-j]=a[(a[:,0]<15.3)&(a[:,0]>-19.)]
 return p,meta
def clearance(p,tri,sid,labels):
 # Exact vertical clipping of candidate triangles against a cylinder,
 # including transparent panes (narrow gate and landing clearances).
 import shapely as sh
 b=np.concatenate(list(p.values()))
 i=np.repeat(np.arange(len(p)),[len(a)for a in p.values()])
 n=np.concatenate([np.arange(len(a))for a in p.values()])
 lo,hi=tri.min(axis=1),tri.max(axis=1)
 ok=(hi[:,2]>b[:,2].min()-1.22)&(lo[:,2]<b[:,2].max()+.25)
 k=np.flatnonzero(ok);q=tri[k];geom=sh.polygons(q[:,:,:2].astype('d'))
 tree=sh.STRtree(geom)
 # Half a metre is wide enough to catch any physical obstruction. Cap
 # the search to avoid counting adjacent wall surfaces along the street.
 radius=.624
 eye=sh.points(b[:,:2])
 data={}
 for ii,jj in enumerate(p):
  mask=np.flatnonzero(i==ii)
  # Street-level projection provides a stronger lower bound outdoors.
  lo_rail=min(-2.477,float(lo[:,1].min()))
  if b[mask,1].max()<lo_rail-radius:
   data[str(jj)]=dict(points=len(mask),separation_min=round(float(lo_rail-b[mask,1].max()),4),via='street slab')
   continue
  a,r=tree.query(eye[mask],predicate='dwithin',distance=radius);a=mask[a]
  low=b[a,2]-1.212;high=b[a,2]+.236
  valid=(lo[k[r],2]<high)&(hi[k[r],2]>low)
  a=a[valid];r=r[valid]
  if not len(a):
   data[str(jj)]=dict(points=len(mask),separation_min=radius,via='empty radius')
   continue
  v=q[r].astype('d');v[:,:,:2]-=b[a,None,:2]
  v[:,:,2]-=b[a,None,2]
  # Clip edges at the two height limits and project the convex result.
  d=np.full(len(v),np.inf)
  for p1,p2 in ((0,1),(1,2),(2,0)):
   s=v[:,p1];e=v[:,p2]
   dz=e[:,2]-s[:,2]
   t=np.divide(-1.212-s[:,2],dz,out=np.full_like(dz,-1.),where=abs(dz)>1.e-10)
   u=np.divide(.236-s[:,2],dz,out=np.full_like(dz,2.),where=abs(dz)>1.e-10)
   keep=(np.maximum(s[:,2],e[:,2])>=-1.212)&(np.minimum(s[:,2],e[:,2])<=.236)
   l=np.clip(np.minimum(t,u),0.,1.);h=np.clip(np.maximum(t,u),0.,1.)
   x=s[:,:2];y=e[:,:2]-x
   m=np.clip(-np.sum(x*y,axis=1)/np.maximum(np.sum(y*y,axis=1),1.e-20),l,h)
   d[keep]=np.minimum(d[keep],np.linalg.norm((x+y*m[:,None])[keep],axis=1))
  # Include direct hits in interiors, including sloped faces.
  u=v[:,1]-v[:,0];w=v[:,2]-v[:,0]
  norm=np.cross(u,w);disc=(norm*v[:,0]).sum(axis=1)
  z=np.divide(disc,norm[:,2],out=np.full_like(disc,24.),where=abs(norm[:,2])>1.e-11)
  test=(z>=-1.212)&(z<=.236)
  for aa,bb in ((0,1),(1,2),(2,0)):
   A,B=v[:,aa],v[:,bb]
   test&=(A[:,0]*B[:,1]-B[:,0]*A[:,1])*norm[:,2]>=-1.e-18
  d[test]=0.
  j=np.argmin(d)
  if '--trace'in sys.argv and jj==-1:
   for item in np.unique(sid[k[r[d<.326]]]):
    ix=np.flatnonzero((sid[k[r]]==item)&(d<.326));h=ix[np.argmin(d[ix])]
    print('risk',labels[item][-43:],round(float(d[h]),3),b[a[h]].round(2).tolist(),n[a[ix]].min(),n[a[ix]].max(),flush=True)
  data[str(jj)]=dict(points=len(mask),separation_min=round(float(d[j]),4),frame_in_test=int(n[a[j]]+1),eye=b[a[j]].round(4).tolist(),nearest=labels[sid[k[r[j]]]],below_026=int(np.unique(a[d<.26]).size))
 return data
def groundcheck(paths,tri,sid,labels):
 # A vertical support ray at every step on each modified walk. Take the
 # highest face at or below the foot with 24 cm of tolerance for risers.
 import shapely as sh
 span=tri.max(axis=1)-tri.min(axis=1)
 q=tri[np.flatnonzero((span[:,0]>.054)&(span[:,1]>.054)&(span[:,2]<.508)&(tri[:,:,2].min(axis=1)<F1+.477))]
 norm=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])
 mask=np.abs(norm[:,2])>.0003
 q=q[mask];norm=norm[mask]
 tree=sh.STRtree(sh.polygons(q[:,:,:2].astype('d')))
 data={}
 for i in (337,338,2511,-1,-337,-338):
  v=paths[i]
  t,r=tree.query(sh.points(v[:,:2]),predicate='intersects')
  offset=(norm[r]*(q[r,0]-v[t])).sum(axis=1)/norm[r,2]
  floor=np.full(len(v),-200.)
  j=offset<-(1.63-.24)
  np.maximum.at(floor,t[j],offset[j])
  inside=v[:,1]>.088
  err=abs(floor+1.63)
  bad=(err>.199)&inside
  data[i]=dict(inside=int(inside.sum()),failed=int(bad.sum()),max_error_m=round(float(max(err[inside])),5),sample=v[bad][:1].round(4).tolist())
 return data
def views(tri,sid,mats,paths):
 # Disposable CPU thumbnails via the campus geometry checker. Omit clear
 # glazing for this opaque diagnostic; transparent panes stay in the audit.
 from PIL import Image,ImageDraw
 from tempfile import TemporaryDirectory
 reveal=np.array([scene.MATERIALS[m]!='glass' for m in mats])
 linear=(np.array([list(bytes.fromhex(colors[m])) for m in mats],'f4')/255.)**2.2
 for i,m in enumerate(mats):
  if scene.MATERIALS[m]=='light':linear[i]*=4.11
 mask=reveal[sid];tri=tri[mask];col=linear[sid[mask]]
 block=np.asarray(tri[:,:,:],dtype='f4')
 pos=block.mean(axis=1);rr=np.linalg.norm(block-pos[:,None,:],axis=2).max(axis=1)
 # Include all triangles intersecting the camera near plane. Stone expects
 # pre-clipped geometry and works in the target-centred coordinate frame.
 def snap(home,slug,eye,tgt,mm,w=650,samples=3):
  eye=np.array(eye);tgt=np.array(tgt)
  front=tgt-eye;r=np.linalg.norm(front);front/=r
  yaw=math.atan2(-front[0],front[1]);elev=math.asin(-front[2])
  right=np.cross(front,[0.,0.,1.]);right/=np.linalg.norm(right);up=np.cross(right,front)
  uv=pos-eye
  z=uv@front
  visible=(z+rr>.012)&(z-rr<r+26.)&(np.abs(uv@right)<np.maximum(.0,z)*(18./mm)+2.*rr+.181)&(np.abs(uv@up)<np.maximum(.0,z)*(10.125/mm)+1.7*rr+.181)
  idx=np.flatnonzero(visible);q=tri[idx]
  depth=(q-eye)@front-.036
  main=(depth.min(axis=1)>.0);mixed=np.flatnonzero((~main)&(depth.max(axis=1)>.0))
  pieces=[];rows=[]
  for i in mixed:
   vs=[]
   for j in range(3):
    a=q[i,j-1];b=q[i,j];d=depth[i,j-1];e=depth[i,j]
    if (d>0)!=(e>0):vs.append(a+(b-a)*(d/(d-e)))
    if e>0:vs.append(b)
   for j in range(2,len(vs)):pieces.append([vs[0],vs[j-1],vs[j]]);rows.append(idx[i])
  v=np.concatenate((q[main],np.array(pieces).reshape((-1,3,3))))
  c=col[np.r_[idx[main],np.asarray(rows,'i4')]]
  fp=home/'probe.tri';dst=home/'probe.ppm'
  with fp.open('wb')as f:
   n=len(v);f.write(struct.pack('<ii',3*n,n));(v-tgt).astype('f4').tofile(f)
   np.arange(3*n,dtype='i4').tofile(f)
   (c*1.563).astype('f4').tofile(f)
  cmd=[D/'tmp/Fronts/stone',fp,dst,yaw,elev,r,w,16./9.,36./mm*r,0,samples]
  p=subprocess.run(list(map(str,cmd)),check=True,capture_output=True)
  with Image.open(dst)as im:
   im.save(T/(str(slug)+'.png'))
   print('Lens',slug,p.stderr.decode().strip(),flush=True)
   return im.copy()
 table={k:(e,t,mm)for k,title,e,t,mm in scene.cameras()}
 table.update(scene.REFRAME)
 raw=json.loads((D/'logs/UCL_014.json').read_text())
 for k in range(210,214):
  if k in table:continue
  q=raw['cameras'][str(k)];table[k]=(local(q['eye']),local(q['target']),q['lens'])
 ids=[int(v)for v in sys.argv[1:]if v.isdigit()]or list(table)
 with TemporaryDirectory(dir=T)as folder:
  for j in range(0,len(ids),6):
   grp=ids[j:j+6];thumbs=[]
   for id in grp:
    e,t,mm=table[id]
    im=snap(Path(folder),id,e,t,mm)
    ImageDraw.Draw(im).text((6,6),str(id),fill='white',stroke_width=2,stroke_fill='black')
    thumbs.append(im)
   sheet=Image.new('RGB',(2*im.width,((len(thumbs)+1)//2)*im.height))
   for i,im in enumerate(thumbs):sheet.paste(im,((i%2)*im.width,(i//2)*im.height))
   sheet.save(T/('lenses-'+str(grp[0])+'.jpg'),quality=91)
def datum():
 # The offline 014 sample includes only triangles crossing the new slab
 # bounds. It is in the local coordinate frame and predates excavation.
 from shapely import box
 from gordon_cut import cutting
 x,X,y,Y=scene.EXCAVATE
 aperture=box(x,y,X,Y)
 if not (T/'floor.bin').exists():return dict(checked=False)
 sample=np.fromfile(T/'floor.bin',dtype=[('q','f4',(3,3)),('rgb','f4',(4,)),('i','u4')])
 rows=[]
 for k,n,planes in ((0,'London ground • aggregate',{-7200:1,-3000:2,-2200:1}),
                    (2790,'North side yards • sidewalk',{-2535:1,-245:1})):
  count=defaultdict(float)
  for face in sample['q'][sample['i']==k]:
   data=cutting([0,1,2],face.astype('d'),aperture)
   if data and data[1]>0:count[round(float(face[0,2])*10000)]+=data[1]
  assert all(abs(count[f]-aperture.area*v)<.006 for f,v in planes.items()),(count,n)
  rows.append(dict(packet=k,name=n,levels_m={str(f/10000):round(count[f],5)for f in sorted(count)}))
 return dict(checked=True,source='014 reduced triangle sample',new_slab_m=LOW,aperture_m2=round(aperture.area,6),prior_mesh_slices_m2=rows)
def run():
 info=json.loads((D/'logs/UCL_014.json').read_text())
 scene.build();w=Writer(scene);b=w.data()
 result=w.record(T/(scene.name+'.glb'),b)
 del b,w
 assert not result['degenerates']
 tri,sid,mats,labels=flatten()
 assert len(tri)==result['triangles']
 if "--only"in sys.argv:return views(tri,sid,mats,{})
 paths,meta=collect(info)
 with np.load(D/'logs/UCL_014_eyes.npz')as old:
  for k in scene.REROUTE:paths[-k]=local(old[str(k)])
 data=clearance(paths,tri,sid,labels)
 deck=groundcheck(paths,tri,sid,labels)
 previous={k:dict(clearance=data.pop(str(-k)),support=deck.pop(-k)) for k in scene.REROUTE}
 assert all(v['separation_min']>=.26 for v in data.values()),('Probe clearance under .26 m',{k:v for k,v in data.items() if v['separation_min']<.26})
 assert not any(k['failed']for k in deck.values()),'Walk crosses a floor gap'
 result.update(tracks=meta,clipping=data,footsteps=deck,aperture=datum(),old_eyes_on_new_geometry=previous,
               raw_camera_count=len(scene.cameras()),fixture_count=len(scene.lights()),linked_material_count=len(set(mats)))
 (T/'review.json').write_text(json.dumps(result,indent=1,ensure_ascii=False)+'\n')
 print('triangles',len(tri),'actors/cameras',len(paths),'sections',meta)
 print('footfall',deck)
 for k,row in data.items():
  if row['separation_min']<.31 or k in ('-1','337','338','2511','2141','342','2201'):
   print(k,row)
 if '--views'in sys.argv:views(tri,sid,mats,paths)
if __name__=='__main__':run()

