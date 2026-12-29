"""Audit all 3-D paths, then encode a portable timeline for WebGL and Blender.
Invoke from 20_London with the pathlines.mm output folder (a new experiment).
"""
from pathlib import Path
import hashlib,struct,zlib,base64,json,io,argparse
import numpy as np
from wake_geometry import sha,W,D
DT=np.dtype([('xyz','<f4',(3,)),('velocity','<f4',(3,)),('age','<u4')])
RATE=np.array([512,512,1024],dtype='f')
ZERO=np.array([64,89.5,0],dtype='f')
def stream(path):
 data=json.loads((path/'info.json').read_text())
 n,t=data['tracers'],data['frames']
 assert data['alarms']==0 and abs(data['dt']-1/24)<1e-7
 assert data['solver_ticks']==data['warmup']+5*(t-1)and data['spacing']==1.
 assert data['origin']==[-128.,-104.,0.]and data['n']==[256,192,52]
 assert data['continuous']+sum(data['reseed'].values())==n*(t-1)
 a=np.memmap(path/'paths.f32u',DT,'r')
 assert len(a)==n*t
 return data,a.reshape(t,n),np.memmap(path/'solids.u8','u1','r').reshape(52,192,256)
def solid(p,mask):
 return mask[p[...,2],p[...,1]+104,p[...,0]+128]==255
def crossing(p,q,mask):
 # An independent check on every full segment: split at each of the
 # three possible cell faces, look up the solid flag at interval centres.
 p=p.astype('d');q=q.astype('d')
 lo=np.floor(p).astype('i');hi=np.floor(q).astype('i')
 assert np.abs(hi-lo).max(initial=0)<=1
 moving=(lo!=hi).sum(axis=1)>=2
 bad=np.zeros(len(lo),bool)
 if moving.any():
  x,y=p[moving],q[moving];u,v=lo[moving],hi[moving]
  t=np.divide(np.maximum(u,v)-x,y-x,out=np.ones_like(x),where=u!=v)
  times=np.sort(t,axis=1)
  result=np.zeros(len(x),bool)
  for j in (1,2):
   mid=.5*(times[:,j-1]+times[:,j])
   cell=np.floor(x+(y-x)*mid[:,None]).astype('i')
   result|=(times[:,j]-times[:,j-1]>1.e-10)&solid(cell,mask)
  bad[moving]=result
 return bad
def quant(p):
 # Preserve the voxel at either side of a face. A vertex remains on the
 # same side of the solid boundary after millimetre quantisation.
 q=np.rint((p+ZERO)*RATE)
 low=(np.floor(p)+ZERO)*RATE
 q=np.clip(q,low,low+RATE-1)
 assert q.min(initial=0)>=0 and q.max(initial=0)<65536
 return q.astype('<u2')
def unpack(v):
 p=v[...,:3].astype('f')/RATE-ZERO
 speed=(v[...,3]&32767).astype('f')*.001
 return p,speed,(v[...,3]>=32768)
def decode(file=None):
 s=(file or W/'tracks.js').read_text()
 p=json.loads(s.split('=',1)[1].strip()[:-1])
 q=zlib.decompress(base64.b64decode(p.pop('data')))
 seq=np.frombuffer(q,'u1').reshape(8,p['n'],p['frames']).transpose(2,1,0).copy()
 tile=seq.view('<u2').reshape(p['frames'],p['n'],4)
 np.cumsum(tile,axis=0,dtype='<u2',out=tile)
 assert hashlib.sha256(tile.tobytes()).hexdigest()==p['sha256']
 return p,tile
def audit(path,preview=False):
 report,a,mask=stream(path)
 n,t=report['tracers'],report['frames']
 if not preview:assert (n,t)==(1536,721)and report['warmup']==8192
 tile=np.empty((t,n,4),'<u2')
 summary=dict(segments=0,crossings=0,surface_nodes=0,excessive_steps=0,render_splits=0,position_error_m=0.,speed_error_ms=0.,longest_step_m=0.)
 for i in range(t):
  p=a['xyz'][i];u=a['velocity'][i]
  assert np.isfinite(p).all() and np.isfinite(u).all()
  speed=np.linalg.norm(u,axis=1)
  start=a['age'][i]==0
  assert (speed<23).all()
  assert (np.abs(p[:,0])<46).all() and ((p[:,1]>-89)&(p[:,1]<38)).all()
  assert ((p[:,2]>.5)&(p[:,2]<44)).all()
  if i==0:assert start.all()
  else:
   keep=~start
   assert np.array_equal(a['age'][i,keep],a['age'][i-1,keep]+1)
   old=a['xyz'][i-1,keep];now=p[keep]
   d=np.linalg.norm(now-old,axis=1)
   summary['segments']+=int(keep.sum())
   summary['longest_step_m']=max(summary['longest_step_m'],float(d.max()))
   summary['excessive_steps']+=int((d>1.).sum())
   summary['crossings']+=int(crossing(old,now,mask).sum())
  tile[i,:,:3]=quant(p)
  tile[i,:,3]=np.rint(speed*1000).astype('<u2')+32768*start.astype('<u2')
  x,k,_=unpack(tile[i])
  cell=np.floor(p).astype('i')
  assert np.array_equal(cell,np.floor(x).astype('i'))
  summary['surface_nodes']+=int(solid(cell,mask).sum())
  summary['position_error_m']=max(summary['position_error_m'],float(np.linalg.norm(x-p,axis=1).max()))
  summary['speed_error_ms']=max(summary['speed_error_ms'],float(np.abs(k-speed).max()))
  if i:
   breaks=np.flatnonzero(keep)[crossing(previous[keep],x[keep],mask)]
   tile[i,breaks,3]|=32768
   summary['render_splits']+=len(breaks)
  previous=x
 assert summary['segments']==report['continuous']
 assert summary['surface_nodes']==summary['crossings']==summary['excessive_steps']==0
 assert summary['speed_error_ms']<.000504 and summary['position_error_m']<.0031
 # Describe only the tracked sample population. Seeding by height changes
 # the residence-time distribution, so these are not volume mean speeds.
 cohorts=[]
 for j in range(4):
  z=a[:,n*j//4:n*(j+1)//4]
  v=np.linalg.norm(z['velocity'],axis=-1)
  cohorts.append(dict(mean_ms=float(v.mean()),percentile_90_ms=float(np.percentile(v,90)),highest_ms=float(v.max()),
                      mean_z=float(z['xyz'][...,2].mean()),released=int((z['age']==0).sum())))
 meta=json.loads((D/'climate/assets/surface.json').read_text())
 info=dict(schema=1,n=n,frames=t,solver=report,checks=summary,cohorts=cohorts,
   origin=ZERO.tolist(),factor=RATE.tolist(),source=meta['scene'],model_sha256=meta['sha256'],
   field_sha256=sha(D/'climate/assets/quad.grid'),program_sha256=sha(D/'climate/compute.metal'),
   tracer_sha256=sha(D/'climate/pathlines.mm'),mask_sha256=sha(path/'solids.u8'),raw_sha256=sha(path/'paths.f32u'),
   sha256=hashlib.sha256(tile.tobytes()).hexdigest())
 d=np.diff(tile,axis=0,prepend=np.zeros_like(tile[:1]))
 raw=zlib.compress(d.view('u1').transpose(2,1,0).tobytes(),6)
 dest=path if preview else W
 out=dest/'tracks.js'
 out.write_text('window.AirTraces='+json.dumps(dict(**info,data=base64.b64encode(raw).decode()),separators=(',',':'))+';\n')
 (dest/'audit.json').write_text(json.dumps(info,indent=1))
 (dest/'probes.csv').write_bytes((path/'probes.csv').read_bytes()) if dest!=path else None
 m,y=decode(out)
 assert m==info and np.array_equal(y,tile)
 print('ROUNDTRIP',n,t,out.stat().st_size,'bytes',summary,cohorts)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('folder',type=Path)
 p.add_argument('--preview',action='store_true')
 a=p.parse_args();audit(a.folder,a.preview)
