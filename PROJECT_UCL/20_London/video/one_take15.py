"""An uninterrupted 183.875-second 4K observation of route 2500.

Always evaluate the source camera at the native cadence. Working reels use
source time for people, weather, sound, both doors and sub-frame exposures.
The second audio stream is the unscored spatial walk. No cut or time warp.
"""
from pathlib import Path
import os,sys,subprocess as sp,math,json,wave,shutil,io,hashlib,argparse
import numpy as np
from PIL import Image
import passage as P, campus as c, clearance15 as C, near15 as near
from blocking15 import J
from pressure import wait_for_view,reserve_check
from credits15 import CREDITS
D=P.D;B=P.B;M=P.DATA;L=D/'logs';FF=P.FF;T=c.TEMP/'OneTake';T.mkdir(parents=True,exist_ok=True)
SPEED=24;ID=2500;N=4413;START=.96;OAK=5.39;STOP=.39
CHAPTERS=((1,'Gower Street'),(206,'South Gate passage'),(947,'South Quad'),(1518,'Under the arch'),
 (1917,'Malet Place'),(2160,'Petrie Museum'),(2856,'Darwin Walk'),(3192,'Institute of Making'),
 (3858,'Approaching the lanterns'),(4322,'Torrington Place'))
FILM=c.Film('Flagstones','Flagstones   /   UCL in one take',ID,0,CHAPTERS)
def inputs():
 m=J.load(M/'inside.json');master=J.load(L/'UCL_015.json')
 assert m['sha256']==master['sha256']==J.load(M/'interiors.json')['scene_sha256']
 walk=next(a for a in m['walks']if a['id']==ID);src=M/walk['file']
 assert walk['frames']==N and src.stat().st_size==144*N
 raw=np.fromfile(src,'<f4').reshape(-1,36)
 y=raw[:,32:35].astype(float)
 speed=np.linalg.norm(np.diff(y,axis=0),axis=1)
 assert speed.max()<.092 and np.isfinite(raw).all()
 assert abs(y[0,1]+68.57)<.02 and y[-1,0]>239.55
 return dict(master=m['sha256'],track=J.sha(src),file=walk['file'],metres=round(float(speed.sum()),3),
              max_step=round(float(speed.max()),6),renderer=J.sha(B/'London'),shader=J.sha(B/'london.metal'),
              world=J.sha(M/'walk3.ucl'),lights=J.sha(M/'interiors.ucl'),players=J.sha(M/'players3.ucl'),
              road=J.sha(M/'traffic3.ucl'),cycles=J.sha(M/'traffic3_bikes.ucl'))
def check_eyes(s):
 C.STAGE=M
 row=dict(file=s['file'],end=N,sha256=s['track'],seconds=START,taps=4,shutter=STOP,shot=ID)
 cast=list(C.actors());a=C.test(row,cast);d=C.opening_margin([{**row,'shot':5203,'seconds':OAK}])
 assert not a['contact'] and not a['foreground'] and min(q['metres'] for q in d)>.4
 t,pos,_=C.positions(row);q=io.StringIO();np.savetxt(q,pos,fmt='%.8f')
 x=sp.run([near.compile(),M],input=q.getvalue(),capture_output=True,text=True,check=True)
 out=np.loadtxt(io.StringIO(x.stdout))
 v=J.triad(np.fromfile(M/row['file'],'<f4').reshape(-1,36));p=v[:,9]/(1.+v[:,8])
 corner=p*np.sqrt(1.+(1./v[:,6])**2+(1./v[:,7])**2)
 assert len(out)==N*4 and np.all(out[:,0]>np.maximum(np.repeat(corner,4)+.014,.045))
 b=dict(sources=s,first=1,last=N,bodies=len(cast),clearance=a,door=d,nearest=float(out[:,0].min()),
    frame=int(out[:,0].argmin())//4+1,limit=float(corner.max())+.014,frames=N,clock=START,oak=OAK,shutter=STOP)
 print('Spatial verification',a,d,b['nearest'],b['limit'],flush=True)
 J.save(L/'FlagstonesClearance.json',b)
def job(lo,hi,taps=4):
 return dict(id=ID,first=lo,last=hi,weather=0,ev=.172,takeTime=START,oakClockOffset=round(OAK-START,6),
      gate=-3,iron=-1,taps=taps,shutter=STOP,baked=False)
def scout(s,w):
 # Whole route at a small size. At 4K confirm the door, dark threshold,
 # nearest pedestrian, old and new collection boundaries, source ends.
 full=w==3840
 at=T/str(w)/'proof';at.mkdir(parents=True,exist_ok=True)
 keys=[1,43,74,267,1070,1440,1635,1877,1921,2130,2856,3050,3327,3960,4360,4413]
 if not full:keys=sorted(set(keys+[k for k in range(1,N,67)]))
 results=[]
 for mode in ['London','LondonCamera']:
  lst=at/(mode+'.json')
  J.save(lst,[{**job(k,k),'path':str(at/(mode+' %04d.png'%k))}for k in keys])
  wait_for_view()
  with (at/(mode+'.log')).open('wb')as z:
   sp.run([B/mode,'--job',M,B/'london.metal',str(w),lst],check=True,stderr=z)
 for k in keys:
  def get(name):
   with Image.open(at/(name+' %04d.png'%k))as im:
    assert im.size==(w,w*9//16)
    return np.asarray(im.convert('RGB'),np.int16)
  delta=np.abs(get('London')-get('LondonCamera'))
  results.append(dict(frame=k,max=int(delta.max()),above_one=int((delta>1).any(axis=2).sum())))
 stamp=dict(sources=s,width=w,candidate=J.sha(B/'LondonCamera'),results=results,max_error=max(a['max']for a in results))
 J.save(L/f'FlagstonesVisibility_{w}.json',stamp)
 print('Full and accelerated',w,len(keys),'frames, maximum',stamp['max_error'],flush=True)
 if not full:
  spool=at/'thumbnails.txt'
  spool.write_text(''.join("file 'London %04d.png'\n"%k for k in keys))
  sp.run([FF,'-v','error','-y','-f','concat','-safe','0','-i',spool,'-vf',
   f'scale=288:162,tile=6x{math.ceil(len(keys)/6)}:padding=2:color=222223','-frames:v','1','-q:v','2',at/'contact.jpg'],check=True)
 if '--measure'in sys.argv:
  print('Recommended renderer',('LondonCamera' if stamp['max_error']<=1 else 'London'))
  return
 assert stamp['max_error']<=1
def audio(s):
 bank=B/'Soundwalk.ucl'
 assert J.sha(bank)==J.load(D/'score/library/Ambience/index.json')['sha256']
 song=D/'score/Flagstones.wav'
 if not song.is_file():sp.run([sys.executable,'-Bu',D/'score/flagstones.py','--play'],check=True)
 assert J.sha(song)==J.load(D/'score/Flagstones.print.json')['sha256']
 field=T/'footsteps.f32';wave1=T/'chamber.wav';wave2=T/'walk.wav'
 r=c.checked([c.compile_stroll(),M,M/s['file'],'1',str(N),'0','0','1',field,bank,str(ID),str(OAK)])
 info=r.stderr.decode().strip()
 assert field.stat().st_size==N*2000*8
 dry=c.levels(field,True);score=c.levels(song)
 env_db=min(-20.1-dry['lufs'],-2.65-dry['peak'])
 band_db=min(-17.52-score['lufs'],-3.7-score['peak'])
 floor_db=min(-31.3-dry['lufs'],-9.95-dry['peak'])
 fade=f'afade=t=in:d=0.35,afade=t=out:st={N/24-1.82:.4f}:d=1.82'
 graph=f'[0:a]asplit=2[fx][amb];[amb]volume={env_db:.6f}dB,{fade}[dry];[fx]volume={floor_db:.6f}dB,{fade}[under];[1:a]volume={band_db:.6f}dB,atrim=end_sample={N*2000}[score];[score][under]amix=inputs=2:duration=shortest:normalize=0[music]'
 sp.run([FF,'-nostdin','-v','error','-y','-f','f32le','-ar','48000','-ac','2','-i',field,'-i',song,'-filter_complex',graph,
    '-map','[music]','-c:a','pcm_s24le',wave1,'-map','[dry]','-c:a','pcm_s24le',wave2],check=True)
 for f in [wave1,wave2]:
  with wave.open(str(f),'rb')as w:assert (w.getnframes(),w.getsampwidth(),w.getnchannels(),w.getframerate())==(N*2000,3,2,48000)
  assert c.levels(f)['peak']<-1.2
 assert J.sha(wave1)!=J.sha(wave2)
 print('Mix',info,c.levels(wave1),c.levels(wave2),flush=True)
 return dict(foley=J.sha(bank),score=J.sha(song),primary=J.sha(wave1),second=J.sha(wave2),music=c.levels(wave1),field=c.levels(wave2))

def encode(s,w,renderer,first,last,folder,draft):
 wait_for_view();reserve_check()
 movie=folder/('roll%04d.mp4'%first);jobfile=movie.with_suffix('.json');stamp=folder/('roll%04d-check.json'%first)
 req=job(first,last,1 if draft else 4)
 J.save(jobfile,[req])
 code=dict(sources=s,job=req,bin=J.sha(B/renderer),width=w,script=J.sha(Path(__file__)))
 if stamp.exists()and movie.exists()and J.load(stamp)==dict(binding=code,sha256=J.sha(movie)):
  print('Resumed',first,last,flush=True);return movie
 colour='scale=in_range=pc:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p,setsar=1,eq=contrast=1.031:saturation=1.035,'+P.curve(9)
 pending=folder/'partial.mp4'
 cmd=[FF,'-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-video_size',f'{w}x{w*9//16}',
  '-r','24','-i','pipe:0','-filter_threads','2','-vf',colour,'-c:v','h264_videotoolbox','-profile:v','high',
  '-b:v','13600k'if draft else '56500k','-realtime','false','-color_primaries','bt709','-color_trc','bt709',
  '-colorspace','bt709','-color_range','tv','-g','48','-an',pending]
 with sp.Popen([B/renderer,'--job',M,B/'london.metal',str(w),jobfile],stdout=sp.PIPE)as runner:
  writer=sp.Popen(cmd,stdin=runner.stdout);runner.stdout.close()
  vc=writer.wait();rc=runner.wait()
 if vc or rc:raise RuntimeError((vc,rc))
 q=c.checked([FF,'-v','error','-xerror','-i',pending,'-vf','scale=32:18','-pix_fmt','gray','-f','rawvideo','pipe:1'])
 assert len(q.stdout)==32*18*(last-first+1)
 pending.replace(movie);J.save(stamp,dict(binding=code,sha256=J.sha(movie)))
 print('Checked source frames',first,last,flush=True)
 return movie
def read_movie(movie,folder,w,markers):
 meta=c.verify(movie,w,N,markers,folder/'readback.log')
 assert (folder/'readback.log').read_text().count('Audio: aac')==2
 # Check the alternate track as audio, independently of the default mix.
 dec=c.checked([FF,'-v','error','-xerror','-i',movie,'-map','0:a:1','-ar','48000','-ac','2','-f','s16le','pipe:1'])
 a=np.frombuffer(dec.stdout,'<i2').reshape(-1,2)
 assert abs(len(a)-N*2000)<1025 and a.max()>3600
 meta.update(ambience_samples=len(a),ambience_peak=int(a.max()))
 print('Full decode',meta,flush=True)
 return meta
def publish(s,opts):
 draft=opts.draft;w=(960 if draft else 3840)
 at=T/str(w);at.mkdir(exist_ok=True,parents=True)
 renderer='London';out=at/'review.mp4' if draft else D/'video/Flagstones 4K.mp4'
 label=at/'report.json' if draft else L/'film_flagstones.json'
 if opts.check:
  rec=J.load(label)
  assert rec['sha256']==J.sha(out) and rec['sources']==s and rec['mix']['score']==J.sha(D/'score/Flagstones.wav')
  assert read_movie(out,at,w,rec['chapters'])==rec['decode']
  return
 proof=J.load(L/'FlagstonesClearance.json')
 assert proof['sources']==s and proof['clock']==START and proof['oak']==OAK and proof['shutter']==STOP
 if opts.camera:
  for px in (640,3840):
   q=J.load(L/f'FlagstonesVisibility_{px}.json')
   assert q['sources']==s and q['candidate']==J.sha(B/'LondonCamera') and q['max_error']<=1 and len(q['results'])>=16
  renderer='LondonCamera'
 audio_rec=audio(s)
 reels=[];ranges=[]
 for lo in range(1,N+1,576):
  hi=min(N,lo+575)
  movie=encode(s,w,renderer,lo,hi,at,draft);reels.append(movie)
  ranges.append(dict(first=lo,last=hi,sha256=J.sha(movie)))
 assert [k for q in ranges for k in range(q['first'],q['last']+1)]==list(range(1,N+1))
 receipt=at/'rolls.txt'
 receipt.write_text(''.join(f"file '{path.name}'\n"for path in reels))
 metadata=at/'titles.txt';marks=c.chapters(FILM,{},1,N,metadata)
 pending=at/'publish.mp4'
 sp.run([FF,'-nostdin','-v','error','-y','-f','concat','-safe','1','-i',receipt,
  '-i',T/'chamber.wav','-i',T/'walk.wav','-f','ffmetadata','-i',metadata,
  '-map','0:v:0','-map','1:a:0','-map','2:a:0','-map_metadata','3','-map_chapters','3','-metadata','comment='+CREDITS,'-metadata','composer=PROJECT UCL / Flagstones',
  '-metadata:s:a:0','handler_name=Flagstones and footsteps','-metadata:s:a:1','handler_name=Street and footsteps only',
  '-disposition:a:0','default','-disposition:a:1','0','-c:v','copy','-c:a','aac','-b:a','288k','-movflags','+faststart',pending],check=True)
 v=read_movie(pending,at,w,marks)
 rec=dict(sources=s,source='UCL_015.blend',master=s['master'],file=str(out.relative_to(D)),film='flagstones',
    renderer=renderer,binary=J.sha(B/renderer),title=FILM.title,resolution=[w,w*9//16],frames=N,fps=24,seconds=N/24,
    sha256=J.sha(pending),reels=ranges,chapters=marks,mix=audio_rec,decode=v,track=ID,cuts=0)
 c.sheet(pending,at/'screen.jpg',N,416)
 if not draft:
  dest=D/'proofs/film/Flagstones.jpg';dest.parent.mkdir(exist_ok=True,parents=True);shutil.copyfile(at/'screen.jpg',dest)
 pending.replace(out);J.save(label,rec)
 print('Delivered',out,flush=True)
if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__)
 for f in ('scout','analyse','mix','draft','check','camera','measure'):parser.add_argument('--'+f,action='store_true')
 parser.add_argument('--width',type=int,choices=[640,3840],default=640)
 opt=parser.parse_args();s=inputs()
 if opt.scout:scout(s,opt.width)
 elif opt.analyse:check_eyes(s)
 elif opt.mix:print(audio(s))
 else:publish(s,opt)
