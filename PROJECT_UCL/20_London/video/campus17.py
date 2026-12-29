"""Between Lectures • Open House. The twelve-movement 16:9 version.
A full pass through the original 4K cut, six returns to 3D at 3840x2160
and three fresh 16-bit RGB sequences at 2048x1152. Zero timewarp and no
simulated motion. A mixed resolution UHD print is optional. The social
edition only reduces native images in size, starting with 16 bit RGB
where available. Both editions include the bilingual place names.

--plan indexes the material needed before capture. --proof compares a
native frame of each interior with the new type in context. --film
streams in order and commits only after full video and audio readback.
Use --check with any of them for read-only verification of the release.
"""
from pathlib import Path
import io, os, sys, json, re, csv, math, hashlib, argparse, subprocess as sp
import shutil, time, itertools, tempfile
from collections import Counter
import numpy as np
from PIL import Image
import inserts17 as I
from inserts17 import D,H,L,T,FF,FF0,COLOUR,sha,read,save
from letterpress15 import Frame
from credits15 import CREDITS
from finish15 import chunks
import c8film16, campus
from pressure import wait_for_view,reserve_check
import tallgate17 as gate
F=24;N=6912;CH=576;SEC=288
V=D/'video';C=V/'Campus'
DEST=C/'Open Edit';PROOF=D/'proofs/Halls/Interiors/Open House';TEST=D/'tests/OpenHouse'
ORIGINAL=V/'Between Lectures 4K.mp4'
FULL=V/'Between Lectures Open House UHD.mp4'
PUBLIC=DEST/'课间 · 门里.mp4'
NEG=H/'film_lectures.json';SCRIPT=H/'LectureCameras15.json'
SCORE=D/'tmp/films/Lectures16/mix.wav'
PLAN=L/'Cut.json'
for d in [DEST,PROOF,TEST]:d.mkdir(parents=True,exist_ok=True)
GATE={2:'Oak and stone',4:'First listeners',7:'Before the downbeat'}
CUE={4:('Jeremy Bentham Room','边沁厅'),2:('Central Staircase','中央阶梯'),7:('Orchestra Pit','乐池')}
CREDIT=CREDITS+' | Globe in Marshgate after Gaia by Luke Jerram. Earth imagery Reto Stöckli (NASA/GSFC), NASA Earth Observatory, NASA SVS. Clouds NOAA CPC / NASA SVS. https://svs.gsfc.nasa.gov/2915/ https://svs.gsfc.nasa.gov/4439/'
# B-roll chosen before committing the 4K gate. Trim lengths in 3/4 s beats.
PATCH={
 6051:[8017,4],6052:[(6052,72)],6053:[(6053,36)],
 6092:[8011],6093:[2,8013],6094:[8015],
 6121:[7,8026],6122:[8027]}
assert sum(I.SIZES.values())+3*72==540
KEEP={6051:8017,6093:2,6121:7}
def format_tc(n,srt=False):
 if srt:
  v=round(n*1000/F)
  return '%02d:%02d:%02d,%03d'%(v//3600000,v//60000%60,v//1000%60,v%1000)
 return '%02d:%02d:%02d:%02d'%(n//86400,n//1440%60,n//24%60,n%24)
def manifest():
 a=read(NEG);src=read(SCRIPT)
 assert a['edit']==sha(SCRIPT) and a['frames']==N and a['shots']==84 and a['resolution']==[3840,2160]
 assert a['locations']==55 and a['cards']==44
 assert a['mix']['samples']==SEC*48000 and sha(SCORE)==a['mix']['pcm']
 assert len(src['items'])==84 and not src['warnings']
 extra=I.spec()
 seq=[];at=0;labels=[]
 for r in src['items']:
  j=r['shot'];ch=r['section']
  for item in PATCH.get(j,[j]):
   spec=item if type(item)is tuple else (item,None)
   k,n=spec;screen=r['label']if KEEP.get(j,j)==k else None
   if k in GATE:
    assert n is None
    start=0;total=72;stock='Cycles';rig=gate.SITES[k][1]
    venue=GATE[k];size=[2048,1152]
   elif k in I.CUT:
    assert n is None
    start=0;total=I.SIZES[k];stock='Metal';info=extra[str(k)]['lens']
    rig=info['rule'][0];venue=info['label'];size=[3840,2160]
   else:
    assert j==k and (n or r['end'])<=r['end']
    start=r['first']-1;total=n or r['end'];stock='Print';rig=r['rule'][0]
    venue=r['source'];size=[3840,2160]
   if not screen:screen=None
   if screen:labels.append(screen)
   assert (ch-1)*CH<=at<at+total<=ch*CH and total%18==0
   seq.append(dict(shot=k,replaces=j,part=ch,start=at,stop=at+total,n=total,stock=stock,
        source=start,format=size,description=venue,rig=rig,label=screen))
   at+=total
 assert at==N and len(seq)==87 and len({r['shot']for r in seq})==len(seq)
 assert labels==[r['label']for r in src['items']if r['label']] and len(labels)==53
 assert [r['start'] for r in seq if r['start']%CH==0]==list(range(0,N,CH))
 counters={s:sum(q['n']for q in seq if q['stock']==s)for s in ['Print','Metal','Cycles']}
 assert counters=={'Print':6372,'Metal':324,'Cycles':216}
 captions=[]
 for i,r in enumerate(seq):
  name=r['label'] or {6126:'The Dome|主楼穹顶',6127:'Main Quad|主庭院'}.get(r['shot'])
  if not name:continue
  en,zh=name.split('|')
  if en=='Flaxman Gallery':zh='弗拉克斯曼雕塑廊'
  stop=next((s['start']for s in seq[i+1:]if s['label']or s['shot']in (6126,6127)),N-22)
  stop=min(stop,r['start']+max(121,r['n']))
  captions.append(dict(shot=r['shot'],start=r['start'],stop=stop,en=en,zh=zh))
 assert len(captions)==55
 assert all(q['start']<q['stop']<=r['start']for q,r in zip(captions,captions[1:]))
 chapters=[r['name']for r in a['chapters']]
 assert [r['frame']-1 for r in a['chapters']]==list(range(0,N,CH))
 return dict(sources=dict(original=a['sha256'],camera=sha(SCRIPT),print=sha(NEG),music=sha(SCORE),
          base=sha(Path(I.__file__)),capture=sha(Path(gate.__file__))),code=sha(Path(__file__)),
          shots=seq,names=chapters,frames=N,rate=F,seconds=SEC,inputs=counters,labels=captions)
def doctype(edit):
 # Use the same letterforms and lower-left geometry as the other ten chapters.
 t=Frame(1920,1080)
 for key,part,stop in [(8017,5,2.208),(7,12,2.91)]:
  begin=(part-1)*24
  en,zh=CUE[4 if key==8017 else 7]
  y=865;orange='FFDC9D';paper='FFF9EB'
  t.at(begin+.13,begin+stop,320,338)
  t.block(-180,711,min(1000,round(295+.445*76*len(en)))+236,490,'11171F',103,117)
  t.rule(109,y-21,62,orange)
  t.print('%02d'%part,197,y-21,34,orange,'caption',2,4,fx=r'\shad.86\blur.23')
  t.print(zh,262,y-22,41,orange,'zh',4.5,4,fx=r'\shad1.15\blur.14')
  t.at(begin+.179,begin+stop,306,304)
  t.print(en,101,y+50,76,paper,'display',0,4,fx=r'\shad1.34\blur.235')
 return '\n'.join(t.lines)+'\n'
def titles(edit,check):
 rows=[';FFMETADATA1','title=UCL | Between Lectures / Open House · 课间 · 门里','artist=PROJECT UCL',
       'composer=PROJECT UCL / Concertino','comment='+CREDIT]
 for i,title in enumerate(edit['names']):
  rows.extend(['[CHAPTER]','TIMEBASE=1/24',f'START={i*CH}',f'END={(i+1)*CH}','title='+title])
 for name,contents in [('Locations.ass',doctype(edit)),('Conductor.txt','\n'.join(rows)+'\n')]:
  f=T/name
  if check:assert f.read_text()==contents
  else:f.write_text(contents,encoding='utf8')
def endpoint(w):return PUBLIC if w==1920 else FULL
def journal(w):return L/f'Movie{w}.json'
def keys(edit,tag):
 return next(r for r in edit['shots']if r['shot']==tag)
def groups(edit):
 """Decode long uncut pieces of the 4K negative once, without extra encodes."""
 pieces=[]
 for item in edit['shots']:
  row=item.copy()
  if pieces and row['stock']=='Print' and pieces[-1]['stock']=='Print' and row['source']==pieces[-1]['source']+pieces[-1]['n']:
   pieces[-1]['n']+=row['n'];pieces[-1]['stop']+=row['n']
  else:pieces.append(row)
 assert sum(a['n']for a in pieces)==N
 return pieces

def raw(j,a,b):
 # This process only writes interleaved RGB pixels into the parent's pipe.
 for n in range(a+1,b+1):
  block=gate.full(j,n)
  assert block.shape==(1152,2048,6)
  sys.stdout.buffer.write(memoryview(block))
def transform(w,row):
 j=row['shot'];src=row['stock'];h=w*9//16
 if src=='Cycles':
  f=['format=gbrp16le',f'zscale=w={w}:h={h}:f=lanczos:rin=full:r=limited:min=gbr:m=709:d=ordered']
 elif src=='Metal' or w!=3840:
  f=[f'zscale=w={w}:h={h}:f=lanczos:rin=limited:r=limited:min=709:m=709:d=ordered']
 else:f=[]
 f+=['format=yuv420p','setsar=1']
 if j in (8017,7):
  f+=['settb=1/24',f"setpts=N+{row['start']}",'ass=Locations.ass','setpts=N']
 return ','.join(f)
def signal(w,row):
 j=row['shot'];a=row['source'];b=a+row['n'];sz=w*(w*9//16)*3//2
 producer=None
 if row['stock']=='Cycles':
  # Separate pipes let FFmpeg read the next 16-bit exposure while the
  # previous picture is on its way to the master. No frames on disk here.
  producer=sp.Popen([sys.executable,'-B',Path(__file__),'--raw',str(j),str(a),str(b)],stdout=sp.PIPE,cwd=D)
  feed=producer.stdout
  ins=['-f','rawvideo','-s','2048x1152','-pix_fmt','rgb48be','-r','24','-i','pipe:0']
 else:
  feed=sp.DEVNULL
  src=ORIGINAL if row['stock']=='Print' else I.path(j)
  ins=['-ss',f'{a/24:.9f}','-i',src]
 cmd=[*FF0,'-threads','2',*ins,'-map','0:v:0','-map_chapters','-1','-an','-sn','-dn',
    '-filter_threads','2','-vf',transform(w,row),'-fps_mode','passthrough','-frames:v',str(row['n']),
    '-pix_fmt','yuv420p','-threads','1','-f','rawvideo','pipe:1']
 try:
  with sp.Popen(cmd,stdin=feed,stdout=sp.PIPE,cwd=T)as stream:
   if producer:feed.close()
   try:
    for n in range(a,b):
     image=stream.stdout.read(sz)
     if len(image)!=sz:raise ValueError((j,n,sz,len(image)))
     yield image
    assert not stream.stdout.read(1)
   finally:stream.stdout.close()
   if stream.wait():raise RuntimeError(f'Decoder failed {j}')
 finally:
  if producer:
   feed.close()
   if producer.wait():raise RuntimeError(f'Open gate read failed {j}')
def frame(row,pos):
 assert 0<=pos<row['n']
 return dict(row,n=1,start=row['start']+pos,source=row['source']+pos,stop=row['start']+pos+1)
def rgb(buf,w):
 h=w*9//16
 a=sp.check_output([*FF0,'-s',f'{w}x{h}','-pix_fmt','yuv420p','-f','rawvideo','-i','-',
   '-filter_threads','1','-vf','scale=in_range=tv:in_color_matrix=bt709:out_range=full,format=rgb24',
   '-threads','1','-f','rawvideo','-'],input=buf)
 return Image.frombytes('RGB',(w,h),a)
def plates(edit,check,keys17=None):
 results={}
 want=keys17 or [8017,4,8011,2,8013,8015,7,8026,8027]
 for j in want:
  r=keys(edit,j);pos=35 if j in GATE else r['n']//2
  part=frame(r,pos);src=list(signal(1920,part));assert len(src)==1
  buf=src[0];image=rgb(buf,1920)
  assert np.std(np.frombuffer(buf,'u1',1920*1080))>15
  dst=PROOF/f"{format_tc(part['start']).replace(':','-')}   {r['description'].replace('/','-')}.png"
  b=io.BytesIO();image.save(b,'PNG',compress_level=3)
  val=hashlib.sha256(b.getvalue()).hexdigest()
  if check:assert val==sha(dst),dst
  else:dst.write_bytes(b.getvalue())
  results[str(j)]=dict(tick=part['start'],source=part['source'],file=dst.relative_to(D).as_posix(),sha256=val,
                     samples=hashlib.sha256(buf).hexdigest(),vf=transform(1920,part))
  print('Proof',dst.name,flush=True)
 if keys17 is None:save(L/'Contact.json',results,check)
def verify_assets(edit):
 seq=edit['shots'];d=read(L/'Overscan.json')
 assert sha(ORIGINAL)==edit['sources']['original']
 assert all(d[k]['info']==v and d[k]['print']['hash']==sha(I.path(int(k)))for k,v in I.spec().items())
 ledger={}
 for j in GATE:
  p=gate.LOG/f'Tall-{j}.json';r=read(p)
  assert r['code']==sha(Path(gate.__file__)) and (r['columns'],r['rows'])==(2048,1152) and len(r['frames'])==72
  assert len(r['comparisons'])==2 and len({a['full']for a in r['frames']})==72
  for n,f in enumerate(r['frames'],1):
   pic,tag,side=gate.plate(j,n)
   assert sha(tag)==f['parent'] and f['frame']==n and f['px']<.0025
   assert f['full']==read(tag)['open_gate']['uncompressed_rgb48be']
   assert f['scope']==sha(pic) and f['edges']==sha(side)
  ledger[str(j)]=sha(p)
 return dict(takes=ledger,cut=sha(PLAN),camera=sha(L/'Overscan.json'),title=sha(T/'Locations.ass'),
             chapters=sha(T/'Conductor.txt'),dependencies={p.name:sha(p)for p in [
             D/'video/letterpress15.py',D/'video/credits15.py',D/'video/c8film16.py',D/'tools/tallgate17.py']})
def probe(data,w):
 # The same 128 by 72 luma lattice is measured on both sides of the
 # encoder, on every video frame. Full-raster comparisons follow separately.
 h=w*9//16;step=w//128;off=step//2
 scan=np.frombuffer(data,'u1',w*h).reshape(h,w)
 a=scan[off::step,off::step];assert a.shape==(72,128)
 return a
def picture(edit,w,home):
 movie=home/'Screen.mp4';samples=home/'Meter.u8'
 high=w==3840;h=w*9//16
 assert shutil.disk_usage(home).free>(5.4e9 if high else 4.3e9)
 cuts=','.join(f"{q['start']/24:.3f}"for q in edit['shots'][1:])
 # Rec.709, 24.000, square pixels. The opening, chapter IDs and two
 # replacement location cards are already part of the signal.
 enc=['-c:v','libx264','-preset','medium'if high else'slow','-crf','15'if high else'14',
    '-threads','3','-pix_fmt','yuv420p','-profile:v','high','-level:v','5.1'if high else '4.2',
    '-x264-params','aq-mode=3:aq-strength=0.85:rc-lookahead=18:sync-lookahead=2:ref=4',
    '-g','72','-force_key_frames',cuts,*COLOUR,'-fps_mode','passthrough','-video_track_timescale','24000']
 audio=['-af','volume=1.15dB','-c:a','aac','-ar','48000','-ac','2','-b:a','320k','-metadata:s:a:0','title=Concertino']
 cmd=[*FF0,'-f','rawvideo','-pix_fmt','yuv420p','-s',f'{w}x{h}','-r','24','-i','pipe:0',
    '-i',SCORE,'-f','ffmetadata','-i',T/'Conductor.txt',
    '-map','0:v:0','-map','1:a:0','-map_metadata','2','-map_chapters','2',*enc,*audio,
    '-movflags','+faststart+write_colr',movie]
 meter=hashlib.sha256();counter=0
 with samples.open('wb')as table,sp.Popen(cmd,cwd=T,stdin=sp.PIPE)as result:
  try:
   for row in groups(edit):
    assert counter==row['start']
    print('Open House',w,format_tc(counter),row['stock'],row['shot'],row['n'],time.strftime('%H:%M:%S'),flush=True)
    for pixels in signal(w,row):
     if counter%288==0:wait_for_view();reserve_check()
     m=probe(pixels,w).tobytes();meter.update(m);table.write(m)
     result.stdin.write(pixels);counter+=1
  finally:result.stdin.close()
  if result.wait():raise RuntimeError('The feature encoder stopped.')
 assert counter==N and meter.hexdigest()==sha(samples)and samples.stat().st_size==128*72*N
 return movie,samples

def soundtrack(p):
 args=[*FF0,'-threads','1','-i']
 def pull(f):
  return sp.Popen([*args,f,'-map','0:a:0','-vn','-map_chapters','-1','-f','s16le','pipe:1'],stdout=sp.PIPE)
 xx=xy=yy=0.;n=0
 with pull(p)as movie,pull(SCORE)as ref:
  for k in range(SEC):
   x=ref.stdout.read(48000*4);y=movie.stdout.read(48000*4)
   assert len(x)==len(y)==48000*4
   a=np.frombuffer(x,'<i2').astype('f8');b=np.frombuffer(y,'<i2').astype('f8')
   xx+=float(a@a);xy+=float(a@b);yy+=float(b@b);n+=48000
  assert not ref.stdout.read(1)
  tail=movie.stdout.read()
  assert len(tail)<1024*4 and not movie.wait()and not ref.wait()
 corr=round(xy/math.sqrt(xx*yy),7)
 volume=campus.levels(p)
 assert corr>.986 and -18.1<volume['lufs']<-14.8 and volume['peak']<-.96,(corr,volume)
 return dict(correlation=corr,master_samples=n,decoded=n+len(tail)//4,levels=volume)
def transmission(p,w,edit):
 atoms=chunks(p);assert atoms.index('moov')<atoms.index('mdat')
 desc=sp.run([FF,'-hide_banner','-nostdin','-nostats','-xerror','-i',p,'-f','ffmetadata','pipe:1'],check=True,capture_output=True)
 m=desc.stdout.decode().replace('\\=','=')
 c8film16.chapters_of(m,edit['names'],24)
 s=desc.stderr.decode(errors='replace')
 v=next(u for u in s.splitlines()if 'Video: h264' in u)
 assert all(t in v for t in (f'{w}x{w*9//16}','bt709','24 fps','yuv420p')),v
 assert 'Audio: aac'in s and '48000 Hz, stereo'in s and 'Concertino'in m and 'CC BY 4.0'in m
 return dict(timecode=hashlib.sha256(m.encode()).hexdigest(),chapters=edit['names'],
    bytes=p.stat().st_size,sha256=sha(p),width=w,height=w*9//16,faststart=True)
def evaluation(movie,w,edit,table):
 report=transmission(movie,w,edit)
 h=w*9//16;sz=w*h*3//2
 graph=[];values=[];hashes=set();opened=0;roll=hashlib.sha256()
 reference=np.memmap(table,'u1',mode='r',shape=(N,72,128))
 cmd=[*FF0,'-threads','2','-i',movie,'-map','0:v:0','-map_chapters','-1','-an','-dn','-sn',
     '-fps_mode','passthrough','-pix_fmt','yuv420p','-threads','1','-f','rawvideo','-']
 with sp.Popen(cmd,stdout=sp.PIPE)as out:
  try:
   for row in edit['shots']:
    local=[];hashes_here=set();change=[];previous=None;levels=[]
    for n in range(row['start'],row['stop']):
     pic=out.stdout.read(sz)
     assert len(pic)==sz,(row['shot'],n,len(pic))
     scan=probe(pic,w).astype('f')
     sig=hashlib.sha256(memoryview(pic)[:w*h]).digest()
     hashes.add(sig);hashes_here.add(sig);roll.update(sig)
     err=scan-reference[n];local.append(float(np.mean(err*err)))
     levels.append(float(scan.mean()))
     if previous is not None:change.append(float(np.mean(np.abs(scan-previous))))
     previous=scan;opened+=1
    cut=row['shot']
    ignored=14 if row['start']==0 else 0
    visible=change[ignored:-37]if row['stop']==N else change[ignored:]
    assert len(hashes_here)==row['n'],(cut,len(hashes_here))
    assert min(visible)>0 and max(visible)<37,(cut,min(visible),max(visible))
    m=float(np.mean(local));peak=max(local)
    assert peak<130 and m<54,(cut,m,peak)
    graph.append(dict(shot=cut,count=row['n'],absolute_delta=[round(min(visible),5),round(max(visible),5)],
      mean_luma=round(float(np.mean(levels)),4),luma_rmse=round(math.sqrt(m),5),
      worst_rmse=round(math.sqrt(peak),5),unique=len(hashes_here)))
    values+=local
    if row['stop']%CH==0:
     print('Readback',row['part'],opened,'frames',round(math.sqrt(np.mean(values)),4),time.strftime('%H:%M:%S'),flush=True)
    reserve_check()
   assert not out.stdout.read(1)
  finally:out.stdout.close()
  if out.wait():raise RuntimeError('Readback failed')
 assert opened==len(values)==N and len(hashes)==N
 value=math.sqrt(np.mean(values));assert value<5.8
 report.update(dict(frames=opened,unique_luma=len(hashes),order=roll.hexdigest(),sound=soundtrack(movie),
    comparison=dict(lattice=[128,72],per_frame=True,table=sha(table),observations=N*128*72,
       luma_rmse=round(float(value),6),peak=round(math.sqrt(max(values)),6),shots=graph)))
 return report
def assemble(edit,w,check):
 sources=verify_assets(edit);dest=endpoint(w);meter=T/f'Input{w}.u8';entry=journal(w)
 root=T/f'Master{w}';root.mkdir(exist_ok=True)
 if check:
  record=read(entry);assert sources==record['sources'] and dest.is_file()
  assert record['report']==evaluation(dest,w,edit,meter)
 else:
  partial=root/'Screen.mp4';partial_meter=root/'Meter.u8';binding=root/'pending.json'
  params=dict(sources=sources,width=w,full=[r['shot']for r in edit['shots']])
  # Retain a complete work print when a subsequent independent checker
  # is interrupted. Never treat a partial encoder output as complete.
  if not (partial.exists()and partial_meter.exists()and binding.exists() and read(binding)==dict(input=params,movie=sha(partial),meter=sha(partial_meter))):
   partial,partial_meter=picture(edit,w,root)
   save(binding,dict(input=params,movie=sha(partial),meter=sha(partial_meter)))
  inspected=evaluation(partial,w,edit,partial_meter)
  record=dict(sources=sources,report=inspected,file=dest.relative_to(D).as_posix(),mixed=w==3840,
      captioned=True,coverage=edit['inputs'])
  partial.replace(dest);partial_meter.replace(meter);save(entry,record)
 q=record['report'];print('Open House',dest.name,q['bytes'],q['frames'],q['unique_luma'],q['comparison']['luma_rmse'],q['sound'],flush=True)

if __name__=='__main__':
 ap=argparse.ArgumentParser(description=__doc__)
 group=ap.add_mutually_exclusive_group(required=True)
 group.add_argument('--plan',action='store_true')
 group.add_argument('--proof',action='store_true')
 group.add_argument('--smoke',nargs='+',type=int)
 group.add_argument('--film',action='store_true')
 group.add_argument('--raw',nargs=3,type=int,help=argparse.SUPPRESS)
 ap.add_argument('--check',action='store_true')
 ap.add_argument('--uhd',action='store_true')
 opt=ap.parse_args()
 if opt.raw:
  j,b,e=opt.raw
  assert j in GATE and 0<=b<e<=72
  raw(j,b,e)
 else:
  edit=manifest();check=opt.check or opt.film or opt.proof
  save(PLAN,edit,check);titles(edit,check)
  print(len(edit['shots']),'shots',edit['inputs'],len(edit['labels']),'place cues',flush=True)
  if opt.proof or opt.smoke:plates(edit,opt.check,opt.smoke)
  if opt.film:assemble(edit,3840 if opt.uhd else 1920,opt.check)
