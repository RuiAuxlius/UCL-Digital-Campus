"""Open-gate originals for the three rooms.

One physically larger camera gate per exposure (same fixed horizontal fit).
Write the middle 858 lines for the 2.39:1 prints and keep the other 294 as a
second PNG. Both are 16-bit RGB. No scaling, resampling or repeated frames.
Hash and reconstruct every channel of the complete negative before commit.
The six direct scope tests are retained in a separate comparison folder.
"""
from pathlib import Path
import argparse,contextlib,hashlib,io,json,math,os,shutil,struct,subprocess,tempfile,zlib
import numpy as np
from PIL import Image
from imageio_ffmpeg import get_ffmpeg_exe
import live17 as live
from track17 import D,LOG,SITES,SPAN,RUSHES,read,sha,save,geometry,lens
from pressure import wait_for_view
W,H=2048,1152
ACTIVE=858
PAD=(H-ACTIVE)//2
LINES=W*6+1
HEADER=b'\x89PNG\r\n\x1a\n'
META=D/'tests/Counterfoil/ScopeDirect'
BOARD=D/'proofs/Halls/Interiors/Open Gate'
FF=get_ffmpeg_exe()
BEG=[FF,'-v','error','-nostdin','-xerror','-threads','1']
def payload(buf):
 return hashlib.sha256(buf).hexdigest()
def chunk(k,b):
 return struct.pack('>I',len(b))+k+b+struct.pack('>I',zlib.crc32(k+b))
def colour(path):
 pack=[]
 with open(path,'rb')as src:
  assert src.read(8)==HEADER
  while True:
   n,k=struct.unpack('>I4s',src.read(8))
   if k==b'IDAT':break
   b=src.read(n);sig=src.read(4)
   assert n<1024**2 and struct.unpack('>I',sig)[0]==zlib.crc32(k+b)
   if k in (b'sRGB',b'gAMA',b'cHRM',b'pHYs'):pack.append(chunk(k,b))
 assert b'sRGB'in b''.join(pack)
 return b''.join(pack)
def bake(path,arr,aux):
 """Reversible PNG Sub filters on 6-byte RGB pixels in network order."""
 h=arr.shape[0];assert arr.shape==(h,W,6)and arr.dtype==np.uint8
 data=np.empty((h,LINES),np.uint8)
 data[:,0]=1;data[:,1:7]=arr[:,0,:]
 d=data[:,7:].reshape(h,W-1,6)
 np.subtract(arr[:,1:],arr[:,:-1],out=d)
 header=struct.pack('>IIBBBBB',W,h,16,2,0,0,0)
 packed=zlib.compress(memoryview(data),2)
 with path.open('wb') as f:
  for k in (HEADER,chunk(b'IHDR',header),aux,chunk(b'IDAT',packed),chunk(b'IEND',b'')):f.write(k)
def unpack(path,height):
 with path.open('rb')as f:
  assert f.read(8)==HEADER
  seen=set();buf=None
  while True:
   n,k=struct.unpack('>I4s',f.read(8))
   assert k not in seen and n<=height*LINES+65536
   b=f.read(n);assert len(b)==n and struct.unpack('>I',f.read(4))[0]==zlib.crc32(k+b)
   seen.add(k)
   if k==b'IHDR':assert struct.unpack('>IIBBBBB',b)==(W,height,16,2,0,0,0)
   if k==b'IDAT':buf=zlib.decompress(b)
   if k==b'IEND':break
  assert not f.read(1)and b'sRGB'in seen and b'IHDR'in seen
 x=np.frombuffer(buf,dtype='u1').reshape(height,LINES);assert np.all(x[:,0]==1)
 return np.cumsum(x[:,1:].reshape(height,W,6),axis=1,dtype=np.uint8)
def rgb(p,h):
 out=subprocess.check_output([*BEG,'-i',str(p),'-an','-filter_threads','1','-frames:v','1','-pix_fmt','rgb48be','-threads','1','-f','rawvideo','pipe:1'])
 return np.frombuffer(out,dtype='u1').reshape(h,W,6)
def rebuild(p,edge):
 margins=unpack(edge,H-ACTIVE)
 center=unpack(p,ACTIVE)
 return np.concatenate([margins[:PAD],center,margins[PAD:]])
def plate(j,n):
 pic,side=live.paths(j,n);edge,edgeinfo=live.paths(j,n,'perforations')
 return pic,side,edge
def full(j,n):
 p,t,m=plate(j,n)
 data=read(t);q=data['open_gate']
 arr=rebuild(p,m)
 assert q['uncompressed_rgb48be']==payload(memoryview(arr))
 return arr
def atomic(p,text):
 p.parent.mkdir(parents=True,exist_ok=True)
 t=p.with_suffix('.part');save(t,text);t.replace(p)
def fullcfg(std):
 return dict(std,dimensions=[W,H],mode='open',tallgate=sha(Path(__file__)))
def matching(j,n,std,deep=True):
 p,t,b=plate(j,n)
 if not(t.is_file()and p.is_file()and b.is_file()):return False
 try:
  v=read(t);g=v['open_gate']
  if not live.status(j,n,std) or sha(b)!=g['edges']:return False
  if g['capture']['state']!=dict(fullcfg(std),frame=n):return False
  if deep:
   raw=full(j,n)
   if n in (1,36,72):
    assert np.array_equal(raw[PAD:-PAD],rgb(p,ACTIVE))
    assert np.array_equal(np.concatenate([raw[:PAD],raw[-PAD:]]),rgb(b,H-ACTIVE))
  return True
 except (OSError,KeyError,ValueError,AssertionError,zlib.error,struct.error):return False

def camera_error(s,j,n):
 import bpy
 cam=s.camera
 assert cam.data.sensor_fit=='HORIZONTAL'
 assert s.render.pixel_aspect_x==s.render.pixel_aspect_y==1.
 deps=bpy.context.evaluated_depsgraph_get()
 points=np.array([(x,y,-z,1.)for x in (-.69,0.,.69) for y in (-.295,.0,.295)for z in (1.,4.,22.)]).T
 def chart(h):
  k=np.array(cam.calc_matrix_camera(deps,x=W,y=h,scale_x=1.,scale_y=1.))
  q=k@points
  return np.array([W*.5,h*.5])[:,None]*(1+q[:2]/q[3:])
 s.frame_set(n)
 a,b=chart(H),chart(ACTIVE)
 d=a-b-np.array([[0],[PAD]])
 maximum=round(float(np.max(np.abs(d))),7)
 assert maximum<.0025,(j,n,maximum)
 return maximum
def preserve(j,n,std):
 p,t,b=plate(j,n)
 if not p.exists()and not t.exists():return
 if t.exists()and 'open_gate'in read(t):
  o=read(t)['open_gate']
  if not matching(j,n,std,False):raise RuntimeError(f'Changed open gate. Preserve before replacing {p}')
  return
 assert n in (36,37)and live.status(j,n,std),p
 dst=META/f'{j:02d}';dst.mkdir(parents=True,exist_ok=True)
 for f in [p,t]:
  a=dst/f.name
  if not a.is_file():shutil.copyfile(f,a)
  assert sha(f)==sha(a)
def publish(j,n,picture,tag,std,error):
 item=read(tag)
 assert sha(picture)==item['sha256'] and item['state']==dict(fullcfg(std),frame=n)
 pic,side,edge=plate(j,n)
 assert not edge.exists() or (side.exists()and 'open_gate'in read(side))or not side.exists()or n in (36,37)
 aux=colour(picture)
 raw=rgb(picture,H)
 complete=payload(memoryview(raw))
 required=(pic,edge)
 for path in required:path.parent.mkdir(exist_ok=True,parents=True)
 a,b=[f.with_suffix('.next.png')for f in required]
 bake(a,raw[PAD:-PAD],aux)
 bake(b,np.concatenate([raw[:PAD],raw[-PAD:]]),aux)
 recovered=rebuild(a,b)
 assert np.array_equal(raw,recovered)
 if n in (1,36,37,72):
  assert np.array_equal(rgb(a,ACTIVE),raw[PAD:-PAD])
  assert np.array_equal(rgb(b,H-ACTIVE),np.concatenate([raw[:PAD],raw[-PAD:]]))
 del recovered,raw
 with Image.open(a)as im:
  assert im.size==(W,ACTIVE)
  lum=np.asarray(im.convert('L'))
 assert lum.std()>10 and lum.mean()>17 and lum.mean()<237
 preserved=META/f'{j:02d}'/pic.name
 comparison=None
 if preserved.exists():
  with Image.open(preserved) as ref:
   y=np.asarray(ref.convert('L'))
  e=np.abs(y.astype('f')-lum)
  comparison=dict(direct=sha(preserved),mean=round(float(e.mean()),5),rmse=round(float(np.mean(e*e)**.5),6),
       median=round(float(np.median(e)),5),p95=round(float(np.percentile(e,95)),5))
  print('2.39 / direct frameline',j,n,comparison,flush=True)
  assert comparison['mean']<9 and comparison['rmse']<20
 gate=dict(capture=item,edges=sha(b),uncompressed_rgb48be=complete,projection_error_px=error,
           scope_lines=[PAD,H-PAD],method='central 858 scanlines of an independent 2048 x 1152 Cycles exposure',test=comparison)
 data=dict(item,state=dict(std,frame=n),mean=round(float(lum.mean()),5),
     levels=np.round(np.percentile(lum,[1.,5.,50.,95.,99.8]),3).tolist(),dark=round(float((lum<4).mean()),6),
     light=round(float((lum>252).mean()),6),sha256=sha(a),bytes=a.stat().st_size,open_gate=gate)
 b.replace(edge);a.replace(pic);atomic(side,data)
 print('Stored 16:9 and scope',j,n,data['seconds'],'s',item['mean'],data['mean'],error,flush=True)
def render(j,frames,std,a):
 import bpy,cycles_budget
 from finder16 import open_scene
 from track17 import file
 open_scene(file(j));live.backend(bpy,a)
 s=bpy.context.scene;s.cycles.device='GPU'
 budget=cycles_budget.configure(s)
 for pos,n in enumerate(frames):
  wait_for_view();preserve(j,n,std)
  cfg=fullcfg(std)
  # Only the scratch PNG owned by this context is ephemeral. Both
  # lossless pieces of the sensor image reach the project before exit.
  with tempfile.TemporaryDirectory(dir=RUSHES,prefix='Gate')as scratch:
   keep=live.RUSHES
   try:
    live.RUSHES=Path(scratch)
    error=camera_error(s,j,n)
    live.expose(s,j,n,W,16,3,6,True,budget,'open',cfg,pos+1<len(frames))
    picture,tag=live.paths(j,n,'open')
   finally:live.RUSHES=keep
   publish(j,n,picture,tag,std,error)
 s.render.use_persistent_data=False
def collect(j,frames,std,check):
 docs=[];hashes=[];direct=[];rows=[]
 for n in frames:
  pic,tag,b=plate(j,n)
  assert matching(j,n,std,deep=check),tag
  data=read(tag);gate=data['open_gate'];capture=gate['capture']
  assert data['seconds']==capture['seconds'] and data['eye']==capture['eye']
  assert gate['projection_error_px']<.0025 and gate['scope_lines']==[147,1005]
  assert capture['state']['dimensions']==[W,H]and data['state']['dimensions']==[W,ACTIVE]
  if gate['test'] is not None:
   f=META/f'{j:02d}'/pic.name
   assert sha(f)==gate['test']['direct']
   direct.append(gate['test'])
  docs.append(data);hashes.append(gate['uncompressed_rgb48be'])
  rows.append(dict(frame=n,scope=data['sha256'],edges=gate['edges'],full=hashes[-1],
         parent=sha(tag),px=gate['projection_error_px'],seconds=data['seconds'],level=capture['mean']))
 assert len(set(hashes))==len(frames)
 if frames==list(range(1,73)):
  save(LOG/f'print-{j}.json',dict(common=std,images=[d['sha256']for d in docs],levels=[d['mean']for d in docs]),check)
  assert max(abs(a['level']-b['level'])for a,b in zip(rows,rows[1:]))<9
  save(LOG/f'Tall-{j}.json',dict(roll=j,code=sha(Path(__file__)),format='RGB48BE',
     columns=W,rows=H,active=[PAD,H-PAD],frames=rows,comparisons=direct),check)
 print('Verified',j,len(rows),'open gates',round(sum(m['seconds']for m in rows),2),'s',
       max(m['px']for m in rows),'px',flush=True)

def test():
 # Make each byte plane vary independently. The first and last lines
 # of all three pieces must reconstruct without an 8-bit round trip.
 sample=Path(D/'tmp/films/C8/cycles/print/01/F036.png')
 aux=colour(sample)
 a=np.random.default_rng(3853).integers(0,256,(H,W,6),dtype='uint8')
 with tempfile.TemporaryDirectory()as scratch:
  p,t=[Path(scratch)/s for s in ('Frame.png','Edges.png')]
  bake(p,a[PAD:-PAD],aux);bake(t,np.concatenate([a[:PAD],a[-PAD:]]),aux)
  assert np.array_equal(rebuild(p,t),a)
  assert np.array_equal(rgb(p,ACTIVE),a[PAD:-PAD])
  assert np.array_equal(rgb(t,H-ACTIVE),np.concatenate([a[:PAD],a[-PAD:]]))
  with t.open('r+b')as f:
   f.seek(-2048,2);u=f.read(1);f.seek(-1,1);f.write(bytes([u[0]^1]))
  try:unpack(t,H-ACTIVE)
  except AssertionError:pass
  else:raise RuntimeError('Damaged data not flagged')
  old=rgb(sample,ACTIVE);bake(p,old,aux)
  assert np.array_equal(old,unpack(p,ACTIVE))and np.array_equal(old,rgb(p,ACTIVE))
 print('Reversible RGB48, all',W*H*3,'channels. Damaged strip caught.')
def unpack_frame(j,n):
 BOARD.mkdir(exist_ok=True,parents=True)
 dest=BOARD/(SITES[j][2]+f' F{n:03}.png')
 p,t,b=plate(j,n);std=live.manifest(j,W,16,6,True,'print')
 assert matching(j,n,std)
 a=full(j,n)
 bake(dest,a,colour(p))
 assert np.array_equal(a,rgb(dest,H))
 print(dest.relative_to(D),sha(dest)[:16])
def main():
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument('shot',type=int,nargs='?',choices=[2,4,7])
 ap.add_argument('--frames',type=int,nargs='+')
 ap.add_argument('--check',action='store_true')
 ap.add_argument('--test',action='store_true')
 ap.add_argument('--export',action='store_true')
 a=ap.parse_args();a.metal=True
 if a.test:test();return
 if a.shot is None:ap.error('Choose 2, 4 or 7.')
 j=a.shot
 frames=a.frames or ([36] if a.export else list(range(1,SPAN+1)))
 assert len(set(frames))==len(frames) and min(frames)>0 and max(frames)<=SPAN
 if a.export:
  for n in frames:unpack_frame(j,n)
  return
 std=live.manifest(j,W,16,6,True,'print')
 missing=[n for n in frames if not matching(j,n,std,False)]
 if missing:
  if a.check:raise RuntimeError((j,'incomplete or mismatched',missing[:8]))
  render(j,missing,std,a)
 collect(j,frames,std,a.check)
if __name__=='__main__':main()
