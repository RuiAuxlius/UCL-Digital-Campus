"""Colour finishing copy of A Seat in Bloomsbury, built from Cycles, not H.264.
The source is an SDR display render. The ProRes encoder receives three
full resolution 10-bit channels and no alpha, with the original 24-bit PCM.
The conform check measures *that* signal against a separate movie decode.
"""
from c8film16 import (T, L, N, FPS, PLATE, SET, PART, OUT, TRACK, NOTE, REC,
                       FF, BEG, plates, read, save, sha, wait_for_view)
import argparse,hashlib,re,subprocess as sp,shutil
from pathlib import Path
import numpy as np
MOV=OUT.with_name('C8 ProRes 4444.mov')
REPORT=L/'Finishing.json'
TO444=('format=gbrp16le,zscale=rin=full:r=limited:min=gbr:m=709:d=ordered,'
       'format=yuv444p10le,setsar=1')
PIPE=['-f','image2pipe','-c:v','png','-threads','2','-framerate',str(FPS),'-i','pipe:0']
TC='01:00:00:00'
def submit(cmd,files,log):
 with log.open('wb')as report,sp.Popen(cmd,cwd=T,stdin=sp.PIPE,stderr=report)as proc:
  try:
   for i,f in enumerate(files):
    if i%72==0:
     wait_for_view()
     print('Source',i+1,'/',len(files),flush=True)
    with f.open('rb')as stream:shutil.copyfileobj(stream,proc.stdin)
  finally:
   proc.stdin.close()
   if proc.wait():raise RuntimeError(log.read_text(errors='replace')[-1644:])
def mux(files,out,meta):
 step=len(files)//len(SET)
 lines=[';FFMETADATA1','title=A Seat in Bloomsbury  /  一张票','artist=PROJECT UCL',
        'comment='+NOTE,'composer=PROJECT UCL','album=Counterfoil']
 for j,item in SET.items():
  lines.extend(['[CHAPTER]','TIMEBASE=1/24',f'START={(j-1)*step}',f'END={j*step}','title='+item])
 meta.write_text('\n'.join(lines)+'\n')
 cmd=[*BEG,*PIPE,'-i',TRACK,'-f','ffmetadata','-i',meta,
      '-map','0:v:0','-map','1:a:0','-map_metadata','2','-map_chapters','2','-filter_threads','1',
      '-vf',TO444,'-fps_mode','passthrough','-c:v','prores_ks','-profile:v','4444',
      '-alpha_bits','0','-pix_fmt','yuv444p10le','-threads:v','2','-color_range','tv',
      '-colorspace','bt709','-color_trc','iec61966-2-1','-color_primaries','bt709','-timecode',TC,
      '-video_track_timescale','24000','-c:a','pcm_s24le','-af',f'atrim=end_sample={len(files)*2000}',
      '-ar','48000','-ac','2','-movflags','+write_colr',out]
 submit(cmd,files,meta.with_suffix('.log'))
def verify(files,out,meta):
 msg=sp.run([FF,'-hide_banner','-nostdin','-i',out],stderr=sp.PIPE).stderr.decode(errors='replace')
 v=next(s for s in msg.splitlines()if 'Video: prores'in s)
 assert 'ap4h' in v and '2048x858'in v and 'bt709/bt709/iec61966-2-1'in v and '24 fps'in v and 'yuv444p'in v,v
 assert TC in msg and 'pcm_s24le'in msg and '48000 Hz, stereo'in msg,msg[:1432]
 assert msg.count('Chapter #0:')==8 and all(s in msg for s in SET.values()),msg[:1442]
 info=sp.check_output([*BEG,'-i',out,'-map','0:v:0','-f','framehash','-c:v','copy','-hash','sha256','-']).decode()
 assert '#tb 0: 1/24000' in info and '#dimensions 0: 2048x858' in info
 packets=[s.split(',')for s in info.splitlines()if not s.startswith('#')]
 assert len(packets)==len(files)==len({s[-1]for s in packets})
 for i,x in enumerate(packets):
  assert list(map(int,x[0:4]))==[0,1000*i,1000*i,1000]and int(x[4])>2048
 def audio(p):return sp.check_output([*BEG,'-i',p,'-map','0:a:0','-f','s24le','pipe:1'])
 pcm=audio(out);assert len(pcm)==len(files)*2000*6 and pcm==audio(TRACK)[:len(pcm)]
 # The mov decoder can expose 12-bit samples. Return to the encoder's 10-bit
 # input precision before comparing. Avoid a second conversion through RGB.
 stats=meta.with_suffix('.psnr')
 cmd=[FF,'-hide_banner','-nostats','-nostdin','-xerror','-y',*PIPE,'-threads','2','-i',out,
      '-filter_complex_threads','1','-filter_complex',
      f'[0:v]{TO444},settb=1/24,setpts=N[ref];[1:v]format=yuv444p10le,settb=1/24,setpts=N[dec];'
      f'[dec][ref]psnr=stats_file={stats.name}[compare]',
      '-map','[compare]','-an','-sn','-fps_mode','passthrough','-f','null','-']
 submit(cmd,files,meta.with_suffix('.decode'))
 data=stats.read_text().splitlines()
 assert len(data)==len(files)and [int(q.split(':')[1].split()[0])for q in data]==list(range(1,len(files)+1))
 def values(channel):
  db=np.array([float(re.search('psnr_'+channel+r':(\S+)',q)[1])for q in data])
  assert db.min()>38,(channel,db.min(),db.argmin())
  return dict(worst=round(float(db.min()),2),index=1+int(db.argmin()),median=round(float(np.median(db)),2))
 scores={k:values(k)for k in ['y','u','v']}
 print('Conform',v.strip(),len(data),'PCM',len(pcm)//6,'samples',scores,flush=True)
 return dict(width=PLATE[0],height=PLATE[1],frames=len(files),codec='ap4h',timecode=TC,
             chapters=len(SET),transfer='sRGB',packets=len(packets),input='yuv444p10le',conversion=TO444,pcm='s24le',stereo=len(pcm)//6,
             pcm_hash=hashlib.sha256(pcm).hexdigest(),wave=sha(TRACK),psnr=scores,comparison=sha(stats),
             bytes=out.stat().st_size,sha256=sha(out),script=sha(Path(__file__)))
def run(pilot,check):
 if pilot:
  files=[T/f'cycles/pilot/{j:02d}/F{k:03d}.png'for j in SET for k in (36,37)]
  target=T/'Proof4444.mov';meta=T/'Proof4444.txt'
  for f in files:assert sha(f)==read(f.with_suffix('.json'))['sha256']
 else:
  files,d=plates();base=read(REC)
  assert all(v==base[k]for k,v in d.items())and len(files)==N
  target=MOV;meta=T/'Conform4444.txt'
 use=target if check else target.with_suffix('.pending.mov')
 if not check:
  assert shutil.disk_usage(T).free>4.e9+len(files)*2200000
  mux(files,use,meta)
 report=verify(files,use,meta)
 if not check:use.replace(target)
 if not pilot:
  report.update(source=sha(REC))
  save(REPORT,report,check)
if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('--pilot',action='store_true');p.add_argument('--check',action='store_true')
 a=p.parse_args();run(a.pilot,a.check)
