"""Trace the orchestra pit and the grand piano in the B13 auditorium."""
from extract import *
import subprocess as sp,math,argparse,time
def coordinates():
 model=read(tmp/'room.json')
 assert model['sha256']==file_hash(tmp/'room.bin')
 chairs=np.array(model['seats'])
 stock=model['instruments']
 views={s['id']:s for s in read(D/'viewer/build/bloomsbury/inside.json')['shots']}
 def named(k,i=0,dx=0,dy=0,dz=.5):
  point=next(v[i]for n,v in stock.items()if k in n)
  return np.round(np.array(point)+[dx,dy,dz],5).tolist()
 src={
  'grand':named('soundboard',dz=.69),'cello':named('Cello',0,dy=.14,dz=.43),
  'violin':named('Violin',0,dz=1.01),'viola':named('Violin',1,dz=.88),
  'horn':named('Horn',1,dz=1.02),'flute':named('Reeds',1,dz=.82),
  'reed':named('Reeds',0,dz=.88),'drums':named('Drums',dy=-.18,dz=.65),
  'keyboard':named('Keys',dz=.49),'stage':[-1.8,74.12,4.6],
  'lift':[-2.1,71.42,1.71],'chair':[2.,69.72,3.88]}
 # Left and right positions of the two simulated ears use the right vector
 # in the plan tangent to each line of sight. The hall is not rectangular.
 mic={}
 for key,eye in [('pit',views[2081]['eye']),('stalls',None),('circle',views[79]['eye'])]:
  if eye is None:
   i=np.argmin(np.linalg.norm(chairs-[-2.02,65.70,3.52],axis=1))
   eye=chairs[i]+[0,.065,.683]
  p=np.asarray(eye).astype(float);delta=np.array([-2.018,75.392,4.02])-p
  right=np.array([delta[1],-delta[0],0]);right/=np.linalg.norm(right)
  mic[key]=dict(eye=p.round(5).tolist(),right=right.round(7).tolist())
 return model,src,mic
def run(n,tag):
 model,sources,listens=coordinates()
 path=tmp/'studio.txt'
 with path.open('w')as f:
  print(len(listens),len(sources),file=f)
  for k,p in listens.items():print(*p['eye'],*p['right'],file=f)
  for k,p in sources.items():print(*p,file=f)
 out=tmp/('energy-'+tag+'.bin')
 tick=time.perf_counter()
 res=sp.run([tmp/'soundpaths',tmp/'room.bin',path,out,str(n)],text=True,capture_output=True,check=True)
 elapsed=time.perf_counter()-tick
 ix=res.stdout.splitlines()
 assert len(ix)==len(listens)*2
 hist=np.memmap(out,dtype='<f4',mode='r').reshape(len(listens),len(sources),12,1400,3)
 assert np.isfinite(hist).all() and np.all(hist>=0)
 stats=[]
 for row,(site,ear)in enumerate(listens.items()):
  blocked=list(map(int,ix[2*row].split()))
  counts=list(map(int,ix[2*row+1].split()))
  assert sum(blocked)<=len(sources)
  entry=dict(location=site,receiver=ear,statistics=dict(zip(('interactions','escaped','tests','visible','very_near'),counts)),desks=[])
  print(site,*counts,flush=True)
  for col,(desk,src)in enumerate(sources.items()):
   ray=np.asarray(src)-ear['eye']
   distance=float(np.linalg.norm(ray))
   side=float(ray@ear['right']/distance)
   delay=distance*1000/343.2
   b=hist[row,col].sum(0,dtype='d')
   nonzero=np.flatnonzero(b.sum(1)>0)
   assert len(nonzero)
   first=int(nonzero[0])
   energy=b.sum(0)
   assert first+1.05>=delay,(site,desk,delay,first)
   entry['desks'].append(dict(source=desk,at=src,length=round(distance,6),direct_blocked=bool(blocked[col]),
      side=round(side,7),free_ms=round(delay,4),first_energy_bin_ms=first,
      integrated_indirect=energy.round(8).tolist()))
   if col<4 or col==10:print(' ',desk,round(distance,2),'m', 'b' if blocked[col]else'+','%.1f/%dms'%(delay,first),np.round(10*np.log10(energy*distance**2),1),flush=True)
  stats.append(entry)
 key=dict(master=model['source'],glb=model['glb'],room=model['sha256'],triangles=model['triangles'],seats=len(model['seats']),
  bins_ms=1400,samples=n,speed_m_s=343.2,material_model='Seven broad surface families. Estimated three-band reflectances and scattering.',
  carrier='B13 pit open; relative reflected energy, twelve horizontal direction bins, 1 ms bins, low/mid/high',
  solver=file_hash(W/'room.cpp'),energy=file_hash(out),receivers=stats)
 write(tmp/('trace-'+tag+'.json'),key)
 print('trace',round(elapsed,1),'s',key['energy'][:12])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--samples',type=int,default=12000);p.add_argument('--tag',default='house')
 a=p.parse_args();run(a.samples,a.tag)
