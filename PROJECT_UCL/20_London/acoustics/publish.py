"""Draw the centre section and bundle four sample-synchronised tracks."""
from extract import *
import subprocess as sp
import imageio_ffmpeg
def slice_plane(axis,value,box):
 # Extract only the intersected line segments, without removing the hidden
 # backs of walls. Crossings go to the positive side at shared vertices.
 a,b=(1,2)if axis==0 else(0,1)
 tri=np.memmap(tmp/'room.bin',dtype='<f4',mode='r').reshape(-1,10)
 out=[]
 for batch in range(0,len(tri),14000):
  p=tri[batch:batch+14000,:9].reshape(-1,3,3)
  s=p[:,:,axis]-value
  mask=(s.min(1)<=0)&(s.max(1)>0)
  if not np.any(mask):continue
  p=p[mask];q=np.roll(p,-1,axis=1)
  cross=(p[:,:,axis]>value)!=(q[:,:,axis]>value)
  row,col=np.nonzero(cross)
  assert len(row)==2*len(p)
  p=p[row,col];q=q[row,col]
  t=(value-p[:,axis])/(q[:,axis]-p[:,axis])
  v=p+(q-p)*t[:,None];v=v[:,[a,b]].reshape(-1,2,2)
  use=(v[:,:,0].max(1)>=box[0])&(v[:,:,1].max(1)>=box[1])&(v[:,:,0].min(1)<=box[2])&(v[:,:,1].min(1)<=box[3])
  for (x,y) in np.rint(v[use]*100).astype(int):
   i=tuple(map(int,x));j=tuple(map(int,y))
   if i!=j:out.append((*min(i,j),*max(i,j)))
 return sorted(set(out))
def add(name,h):
 p=W/(name+'.js')
 t=p.with_suffix('.tmp');t.write_text('window.'+name+'='+json.dumps(h,ensure_ascii=False,separators=(',',':'))+';\n');t.replace(p)
def full():
 study=read(W/'audition.json')
 record=read(tmp/'room.json')
 b=study['metadata'];assert b['glb']==record['glb']
 energy=tmp/'energy-house.bin'
 assert b['energy']==file_hash(energy)
 wave=np.memmap(energy,dtype='<f4',mode='r').reshape(3,12,12,1400,3)
 profiles={}
 for s,r in enumerate(b['receivers']):
  profiles[r['location']]={}
  for j,d in enumerate(r['desks']):
   v=wave[s,j].astype(float).sum(axis=(0,2))
   k=np.arange(1400)
   v=np.bincount(k//2,weights=v,minlength=700)
   profiles[r['location']][d['source']]=np.rint((v[:100]/max(v.max(),1e-12))**.4*100).astype(int).tolist()
 tracks={}
 for row in study['prints']+[dict(key='original',filename='../score/Before the Call.m4a')]:
  p=W/row['filename']
  if 'sha256'in row:assert file_hash(p)==row['sha256']
  tracks[row['key']]=base64.b64encode(p.read_bytes()).decode()
 times=[]
 desk=study['recordings']['mapping']
 for e in read(D/'score/Before the Call.performance.json'):
  times.append([e['part'],int(round((e['beat']*.75+e['delay'])*1000)),int(round(e['dur']*750)),e['vel'],e['n']])
 song=sp.run([imageio_ffmpeg.get_ffmpeg_exe(),'-v','error','-threads','1','-i',str(D/'score/Before the Call.wav'),'-map','0:a','-ac','1','-ar','12000','-f','f32le','-'],check=True,capture_output=True)
 peak=abs(np.frombuffer(song.stdout,'<f4')).reshape(420,1200).max(1)
 book=dict(plates=slice_plane(0,-2.018,(55.4,.2,86.8,15.75)),listeners=b['receivers'],stations=desk,profiles=profiles,
    seats=record['seats'],instruments=record['instruments'],curve=(peak/peak.max()*99.).round(0).astype(int).tolist(),strikes=times,
    casts=b['samples'],facets=b['triangles'],boundary=record['sha256'],prints={r['key']:r['filename'] for r in study['prints']})
 print(len(book['plates']),'segments',len(book['seats']),'seats',len(book['strikes']),'events')
 add('RecitalHall',book);add('SeatingAudio',tracks)
if __name__=='__main__':full()
