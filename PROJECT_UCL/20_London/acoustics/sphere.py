"""Separate front and back hemispheres of the measured geometry's energy response.

The same 36 desk-to-seat estimates as Three Seats, with identical ray sequences.
Generate a private translation unit so the original solver and its hashes remain
untouched. Does not need the viewer, the Blender runtime or a GPU.
"""
from extract import *
import subprocess as sp,math,time
AZ=24;Z=6
cfg=tmp/'sphere-list.txt'
src=tmp/'sphere.cpp'
obj=tmp/'sphere'
out=tmp/'sphere.bin'
def prepare():
 study=read(tmp/'trace-house.json')
 assert file_hash(tmp/'room.bin')==study['room']
 assert file_hash(W/'room.cpp')==study['solver']
 original=(W/'room.cpp').read_text()
 q='const int bin=min(angles-1,int((1.f+dot(dir,mic.right))*.5f*angles));'
 s='constexpr int angles=12,ms=1400;'
 assert original.count(q)==1 and original.count(s)==1
 insert="""// Equal solid-angle sectors. Azimuth clockwise from the view direction.
  const V front = V{-mic.right.y,mic.right.x,0.f};
  const float phi=std::atan2(dot(dir,mic.right),dot(dir,front));
  int ring=min(rings-1,max(0,int((z+1.f)*.5f*rings)));
  int sector=(az+int(std::floor(phi*(az*.5f/pi))))%az;
  const int bin=ring*az+sector;"""
 src.write_text(original.replace(q,insert).replace(s,f'constexpr int rings={Z},az={AZ},angles=az*rings,ms=1400;'))
 rec=study['receivers']
 with cfg.open('w')as f:
  print(len(rec),len(rec[0]['desks']),file=f)
  for r in rec:print(*r['receiver']['eye'],*r['receiver']['right'],file=f)
  for d in rec[0]['desks']:print(*d['at'],file=f)
 return study
def trace():
 study=prepare()
 sp.run(['/usr/bin/clang++','-O3','-Wall','-Wextra','-std=c++17',str(src),'-o',str(obj)],check=True)
 t=time.monotonic()
 with (tmp/'sphere-log.txt').open('w')as f:
  sp.run([obj,tmp/'room.bin',cfg,out,str(study['samples'])],stdout=f,check=True)
 print('trace',time.monotonic()-t,flush=True)
def validate():
 study=prepare()
 y=(tmp/'sphere-log.txt').read_text().splitlines()
 assert len(y)==6
 for i,hall in enumerate(study['receivers']):
  assert list(map(int,y[2*i].split()))==[int(q['direct_blocked'])for q in hall['desks']]
  assert list(map(int,y[2*i+1].split()))==list(hall['statistics'].values())
 baseline=tmp/'energy-house.bin'
 assert file_hash(baseline)==study['energy']
 bands=np.memmap(out,dtype='<f4',mode='r',shape=(3,12,Z,AZ,1400,3))
 base=np.memmap(baseline,dtype='<f4',mode='r',shape=(3,12,12,1400,3))
 check=[]
 for i,seat in enumerate(study['receivers']):
  for j,desk in enumerate(seat['desks']):
   ray=bands[i,j]
   assert (ray>=0).all()and np.isfinite(ray).all()
   a=base[i,j].sum(0,dtype='d');b=ray.sum((0,1),dtype='d')
   rel=np.abs(a-b).sum(0)/a.sum(0)
   assert np.max(rel)<1.e-5
   timing=np.flatnonzero(b.sum(1)>0)
   assert int(timing[0])==desk['first_energy_bin_ms']
   side=ray.sum((0,2),dtype='d')
   back=side[AZ//4:3*AZ//4].sum(0)/side.sum(0)
   # Decay from -5 to -25 dB on accumulated returned energy.
   curve=np.cumsum(b[::-1],axis=0)[::-1]
   dB=10*np.log10(np.maximum(1e-10,curve/curve[0]))
   spans=[]
   for k in range(3):
    w=np.flatnonzero((dB[:,k]<=-5)&(dB[:,k]>=-25))
    line=np.polyfit(w*.001,dB[w,k],1)
    spans.append(round(-60/line[0],4))
   check.append(dict(mic=seat['location'],source=desk['source'],bins=len(timing),
       relative_L1=rel.tolist(),back_fraction=back.round(6).tolist(),decay_T20_s=spans))
 result=dict(orientation='Azimuth clockwise from the receiver facing the stage. Elevation uniform in sin(angle).',
      bins=(Z,AZ,1400,3),rays_each=study['samples'],master=study['master'],room=study['room'],
      solver=file_hash(src),energy=file_hash(out),original=file_hash(baseline),pairs=check)
 print('peak L1 ratio',max(max(x['relative_L1'])for x in check))
 print('median rear fraction',np.median([x['back_fraction']for x in check],axis=0))
 print('median T20 estimate',np.median([x['decay_T20_s']for x in check],axis=0))
 if '--check'in sys.argv:assert result==read(W/'sphere.json')
 else:write(W/'sphere.json',result)
if __name__=='__main__':
 if '--verify'not in sys.argv:trace()
 validate()

