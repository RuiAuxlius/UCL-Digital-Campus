"""The two C8 film prints.

A frame is always a new 16-bit exposure from its own camera position. Conversion
is display-referred, from RGB to studio range 709 YCbCr using zimg. No tone map,
sharpening, re-timing, interpolation, or synthetic grain. The clean 2048 print
has no graphics, dissolves or crops. Only the 1920 publishing copy has titles.
"""
from pathlib import Path
import hashlib,os,json,sys,io,shutil,argparse,subprocess as sp,math
import numpy as np
from PIL import Image
D=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(D/'tools'))
from seats16 import L,T,A,WS,SET,N,PLATE,PART,FPS,entry,group,sha,save,read,pose,drawings
from pressure import wait_for_view
from imageio_ffmpeg import get_ffmpeg_exe
from letterpress15 import Frame
from credits15 import CREDITS
from finish15 import chunks
import campus
FF=get_ffmpeg_exe()
BEG=[FF,'-v','error','-nostdin','-xerror','-y']
TRACK=D/'score/Counterfoil.wav'
TEST=D/'tests/C8'
OUT=D/'video/C8.mp4'
MOBILE=A/'一张票.mp4'
ORIG=T/'cycles/print'
REC=L/'Export.json'
NOTE=CREDITS+' Independent Blender film. Fictional concert ticket. Original score Counterfoil. Student Centre, Jeremy Bentham Room and Bloomsbury Theatre. PROJECT UCL.'
SIZES=[(2048,858),(1920,804)]
def labels():
 a=Frame(1920,804);dk='162432';sep='7C3530';pale='FFF2DC'
 a.at(.09,2.8,319,456)
 a.print('UCL     /     C 08',113,129,28,sep,'caption',4,4)
 a.print(r'A Seat {\i1}in',109,205,89,dk,'display',0,4)
 a.print(r'{\i1}Bloomsbury',109,281,97,dk,'display',0,4)
 a.rule(115,368,43,sep)
 a.print('一张票',180,368,39,dk,'zh',11,4)
 a.at(22.15,23.94,426,390)
 a.print('PROJECT UCL',1814,624,35,pale,'caption',5,6,fx=r'\shad1.25\blur.35')
 a.print(r'Music   /   {\i1}Counterfoil',1815,681,46,pale,'display',0,6,fx=r'\shad1.0\blur.22')
 a.print('A BLENDER FILM',1814,727,21,pale,'caption',3.7,6,fx=r'\shad.73\blur.23')
 return a.save('StallsC8')
def prepare():
 T.mkdir(exist_ok=True,parents=True)
 f=T/'C8 chapters.txt'
 meta=[';FFMETADATA1','title=A Seat in Bloomsbury    /    一张票','album=Project UCL   ·   C8',
       'composer=PROJECT UCL / Counterfoil','artist=PROJECT UCL','comment='+NOTE]
 for j,n in SET.items():
  meta.extend(['[CHAPTER]','TIMEBASE=1/24',f'START={(j-1)*PART}',f'END={j*PART}','title='+n])
 f.write_text('\n'.join(meta)+'\n')
 path=labels();copy=T/'StallsC8.ass'
 if path!=copy:shutil.copy2(path,copy)
 return f,copy
def grade(size,sub=False,point=None,convert=False):
 w,h=size
 e=f'format=gbrp16le,zscale=w={w}:h={h}:f=lanczos:rin=full:r=limited:min=gbr:m=709:d=ordered,format=yuv420p,setsar=1'
 if point is not None:e+=f',setpts=PTS-STARTPTS+{point}/TB'
 if sub:e+=',ass=StallsC8.ass'
 if convert:e+=',scale=in_color_matrix=bt709:in_range=limited:out_range=full,format=rgb24'
 return e
def proof():
 TEST.mkdir(exist_ok=True,parents=True)
 _,f=prepare()
 cases=[(1,1,.9),(1,72,2.1),(8,1,22.8),(8,72,23.4)]
 for j,n,t in cases:
  src=T/'cycles/trial'/f'{j:02d}/F{n:03d}.png'
  if (ORIG/f'{j:02d}/F{n:03d}.png').exists():src=ORIG/f'{j:02d}/F{n:03d}.png'
  dest=TEST/f'Label{j}{n}.png'
  sp.run([*BEG,'-threads','1','-i',src,'-vf',grade(SIZES[1],True,t,True),'-filter_threads','1','-frames:v','1','-threads','2','-update','1',dest],cwd=T,check=True)
  print(dest.name)
def plates():
 score=read(L/'Music.json');assert sha(TRACK)==score['sha256']
 assert score['cues']==[[1+(j-1)*PART,n]for j,n in SET.items()]
 edit=read(L/'Edit.json')
 assert edit['frames']==N==576 and edit['wav']==sha(TRACK) and edit['rays']==5184
 assert sha(WS/'C8 Edit.blend')==edit['sha256']
 docs=drawings()
 takes=[];files=[];unique=set();seconds=0.;allbytes=0
 for j in SET:
  rec,loc=entry(group(j));release=read(rec);source=sha(loc)
  assert release['sha256']==source==edit['sources'][group(j)-1]
  assert release['site']==group(j) and release['name']==loc.name
  lens=None;digests=hashlib.sha256();levels=[];meters=[];exposures=[];times=[];records=hashlib.sha256()
  for frame in range(1,PART+1):
   pic=ORIG/f'{j:02d}/F{frame:03d}.png';log=pic.with_suffix('.json')
   x=read(log);p=x['state'].copy();assert p.pop('frame')==frame
   if not lens:lens=p
   assert p==lens and p['volume']==sha(rec) and p['scene']==source
   assert p['index']==sha(D/'tools/c8render16.py') and p['mode']=='print' and p['shot']==j
   assert p['engine']=='CYCLES' and p['backend']=='METAL' and p['depth']==16 and p['spp']>=8
   assert p['dimensions']==list(PLATE) and p['bounces']>=5
   with pic.open('rb')as inp:assert inp.read(26)[24:]==bytes((16,2))
   assert x['bytes']==pic.stat().st_size and x['sha256']==sha(pic)
   assert x['sha256'] not in unique and x['seconds']>.01
   unique.add(x['sha256']);digests.update(bytes.fromhex(x['sha256']));records.update(bytes.fromhex(sha(log)))
   assert np.linalg.norm(np.array(x['eye'])-pose(docs,j,frame,release['prop']['centre'])['eye'])<.000021
   times.append(x['seconds']);allbytes+=x['bytes']
   levels.append(x['mean']);meters.append(x['eye']);files.append(pic);exposures.append(x['exposure'])
  assert len(set(exposures))==1
  dif=np.abs(np.diff(levels));motion=np.linalg.norm(np.diff(meters,axis=0),axis=1)
  assert min(levels)>20 and max(levels)<240 and dif.max()<14,(j,levels)
  assert motion.max()<.13 and motion.min()>1e-7,(j,motion.min(),motion.max())
  seconds+=sum(times)
  info=dict(shot=j,frames=PART,ev=exposures[0],definition=p,mean=round(float(np.mean(levels)),3),change=round(float(dif.max()),3),
    route=round(float(motion.sum()),6),slow=round(float(np.min(motion)),8),fast=round(float(np.max(motion)),8),
    seconds=round(sum(times),3),images=digests.hexdigest(),logs=records.hexdigest())
  takes.append(info);print('Lens',j,info['seconds'],info['mean'],info['change'],info['route'],flush=True)
 assert len(unique)==len(files)==N
 return files,dict(source=sha(L/'Edit.json'),music=sha(L/'Music.json'),seconds=round(seconds,3),frames=N,inputs=allbytes,
     exposure=sha(D/'tools/c8render16.py'),takes=takes)

def emit(files,size,target,chapters,public=False):
 w,h=size
 assert len(files)==N
 tmp=target.with_name(target.stem+'.pending.mp4')
 ff=[*BEG,'-f','image2pipe','-c:v','png','-threads','2','-framerate',str(FPS),'-i','pipe:0',
     '-i',TRACK,'-f','ffmetadata','-i',chapters,
     '-map','0:v:0','-map','1:a:0','-map_metadata','2','-map_chapters','2',
     '-filter_threads','2','-vf',grade(size,public),'-c:v','libx264','-preset','slow',
     '-crf','15'if public else'12','-profile:v','high','-threads','3','-pix_fmt','yuv420p',
     '-g','72','-force_key_frames',','.join(str(3*k)for k in range(1,8)),
     '-colorspace','bt709','-color_range','tv','-color_primaries','bt709','-color_trc','bt709',
     '-fps_mode','passthrough','-video_track_timescale','24000','-c:a','aac','-b:a','320k','-ar','48000','-ac','2',
     '-movflags','+faststart','-metadata:s:a:0','title=Counterfoil',tmp]
 log=T/('mobile.log'if public else'clean.log')
 with log.open('wb')as report, sp.Popen(ff,cwd=T,stdin=sp.PIPE,stderr=report)as cut:
  try:
   for i,f in enumerate(files):
    if i%PART==0:
     print('Print',w,'/ lens',1+i//PART,f.name,flush=True);wait_for_view()
    with f.open('rb')as fp:shutil.copyfileobj(fp,cut.stdin)
  finally:
   cut.stdin.close()
   if cut.wait():raise RuntimeError(log.read_text(errors='replace')[-1234:])
 return tmp
def chapters_of(meta,labels,seconds=3):
 from fractions import Fraction
 parts=meta.split('[CHAPTER]')[1:]
 assert len(parts)==len(labels),len(parts)
 for i,(part,name)in enumerate(zip(parts,labels,strict=True)):
  record=dict(l.split('=',1)for l in part.splitlines()if '=' in l)
  elapsed=Fraction(record['TIMEBASE'])
  assert int(record['START'])*elapsed==i*seconds
  assert int(record['END'])*elapsed==(i+1)*seconds
  assert record['title']==name,(record['title'],name)
def verify(p,size):
 w,h=size
 r=sp.run([FF,'-hide_banner','-nostats','-nostdin','-xerror','-threads','2','-i',p,'-map','0:v:0','-an','-map_chapters','-1',
     '-filter_threads','1','-vf','scale=256:108:flags=area','-pix_fmt','gray','-fps_mode','passthrough','-f','rawvideo','pipe:1'],capture_output=True,check=True)
 msg=r.stderr.decode(errors='replace');stream=next(z for z in msg.splitlines()if 'Video: h264' in z)
 assert f'{w}x{h}'in stream and 'bt709'in stream and '24 fps'in stream and 'yuv420p'in stream,stream
 assert '48000 Hz, stereo' in msg and 'Audio: aac' in msg and msg.count('Chapter #0:')==8,msg[:2135]
 text=sp.check_output([*BEG,'-i',p,'-f','ffmetadata','-']).decode().replace('\\=','=')
 chapters_of(text,SET.values())
 assert NOTE in text,text[:802]
 assert 'moov'in chunks(p)
 pcm=sp.check_output([*BEG,'-i',p,'-map','0:a:0','-f','s16le','pipe:1'])
 assert 0<=len(pcm)//4-FPS*24*2000<1024
 source=sp.check_output([*BEG,'-i',TRACK,'-f','s16le','pipe:1'])
 a=np.frombuffer(source,'<i2').astype('f');b=np.frombuffer(pcm,'<i2',len(a)).astype('f')
 assert len(a)==FPS*24*4000
 correlation=round(float(np.dot(a,b)/np.sqrt(float(a@a)*float(b@b))),6)
 assert correlation>.987,correlation
 loud=campus.levels(p);assert -18<loud['lufs']<-15 and loud['peak']<-1.
 pixels=np.frombuffer(r.stdout,'u1').reshape(N,108,256)
 probes=[]
 for j in SET:
  part=pixels[(j-1)*72:j*72].astype('f')
  delta=np.abs(np.diff(part,axis=0)).mean((1,2));luma=part.mean((1,2))
  moves=np.convolve(delta,np.ones(4),'valid')
  assert delta.min()>0 and moves.min()>.002 and luma.min()>14 and luma.max()<248,(j,float(delta.min()),float(moves.min()),list(luma))
  assert np.max(np.abs(np.diff(luma)))<9 and delta.max()<38,(j,delta.max())
  probes.append(dict(shot=j,first=round(float(luma[0]),5),last=round(float(luma[-1]),5),
       minimum=round(float(delta.min()),6),peak=round(float(delta.max()),6),
       step=round(float(np.abs(np.diff(luma)).max()),5)))
 return dict(width=w,height=h,sha256=sha(p),bytes=p.stat().st_size,frames=len(pixels),stereo_samples=len(pcm)//4,
    audio=loud,correlation=correlation,chapters=list(SET.values()),probes=probes)
def export(o):
 files,receipt=plates()
 meta,subs=prepare()
 exports=[]
 for k,p in enumerate((OUT,MOBILE)):
  tmp=p if o.check else emit(files,SIZES[k],p,meta,k>0)
  rec=verify(tmp,SIZES[k])
  print('Decoded',p.name,rec['frames'],rec['bytes'],rec['audio'],rec['correlation'],flush=True)
  if not o.check:tmp.replace(p)
  exports.append(rec)
 receipt.update(video=exports,metadata=sha(meta),titles=sha(subs),script=sha(Path(__file__)))
 save(REC,receipt,o.check)
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for flag in ('proof','check','plates'):p.add_argument('--'+flag,action='store_true')
 o=p.parse_args()
 if o.proof:proof()
 elif o.plates:
  files,d=plates();print('Checked',len(files),d['seconds'])
 else:export(o)
