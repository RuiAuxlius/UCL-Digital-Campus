"""An SDR HEVC Main 10 screening print for local playback on a Mac.
Source is the original RGB16 sequence. Preserve sRGB transfer and D65, use a
709 matrix for YCbCr. No tone mapping, sharpening, synthetic detail or frame
generation. Lossless audio from the score. The social copy stays H.264.
"""
import argparse,hashlib,os,re,subprocess as sp
from pathlib import Path
import numpy as np
import c8film16 as c
from c8film16 import D,T,BEG,FF,sha,read,save,TRACK,FPS,PART,ORIG,SET
from c8negative16 import submit,PIPE
from finish15 import chunks
ROOT=D/'logs/Halls16'
H=ROOT/'Tracks'
TEMP=D/'tmp/films/Interiors'
PROOF=D/'tests/Counterfoil/AV'
FINAL=D/'video/Doors Open Main 10.mov'
SPEC=H/'Screening.json'
SG=('format=gbrp16le,zscale=rin=full:r=limited:min=gbr:m=709:d=ordered,'
    'format=yuv420p10le,setsar=1')
def inputs(pilot):
 if pilot:
  clips=[]
  for j in range(1,9):
   for n in (36,37):
    p=ORIG/f'{j:02d}/F{n:03d}.png'
    q=read(p.with_suffix('.json'))
    assert p.stat().st_size==q['bytes']and q['sha256']==sha(p)
    assert q['state']['dimensions']==[2048,858]and q['state']['depth']==16
    clips.append(p)
  return clips,SET,dict(pairs=[[36,37]for _ in SET]),None
 import interiors17 as alt
 paths,info=alt.source();record=read(alt.EDIT)
 assert len(paths)==576 and all(record[k]==v for k,v in info.items())
 assert sha(alt.CLEAN)==record['video'][0]['sha256']
 return paths,alt.CHAPTERS,dict(ledger=sha(alt.EDIT),clean=sha(alt.CLEAN)),alt.CLEAN
def perform(src,songs,movie,side,crf):
 step=len(src)//8
 opt=['pools=none','frame-threads=1','wpp=0','log-level=error','bframes=3','rc-lookahead=9',
   'open-gop=0','scenecut=0','repeat-headers=0','keyint='+str(step),'min-keyint='+str(step),
   'aq-mode=3','aq-strength=0.83','deblock=-1,-1','colorprim=1','transfer=13','colormatrix=1']
 ff=[';FFMETADATA1','title=Doors Open    /    一张票 · 门里','album=PROJECT UCL   /   Screening print',
     'comment='+c.NOTE+' Screening master. SDR Main 10, Apple Lossless.','composer=PROJECT UCL','artist=PROJECT UCL']
 for i,item in enumerate(songs.values()):
  ff.extend(['[CHAPTER]','TIMEBASE=1/24','START='+str(i*step),'END='+str(i*step+step),'title='+item])
 side.write_text('\n'.join(ff)+'\n')
 cmd=[*BEG,*PIPE,'-i',TRACK,'-f','ffmetadata','-i',side,
    '-map','0:v:0','-map','1:a:0','-map_chapters','2','-map_metadata','2','-filter_threads','1',
    '-vf',SG,'-fps_mode','passthrough','-c:v','libx265','-preset','fast','-crf',str(crf),'-profile:v','main10',
    '-tag:v','hvc1','-x265-params',':'.join(opt),'-pix_fmt','yuv420p10le','-video_track_timescale','24000',
    '-color_range','tv','-colorspace','bt709','-color_trc','iec61966-2-1','-color_primaries','bt709',
    '-c:a','alac','-sample_fmt','s32p','-ar','48000','-ac','2','-af',f'atrim=end_sample={len(src)*2000}',
    '-movflags','+write_colr+faststart',movie]
 submit(cmd,src,side.with_suffix('.txt.log'))

def verify(src,songs,out):
 line=sp.run([FF,'-nostdin','-hide_banner','-i',out],stderr=sp.PIPE).stderr.decode(errors='replace')
 v=next(r for r in line.splitlines()if 'Video: hevc'in r)
 assert all(x in v for x in ('Main 10','hvc1','yuv420p10le','bt709/bt709/iec61966-2-1','2048x858','24 fps')),v
 audio=next(r for r in line.splitlines()if 'Audio: alac'in r)
 assert '48000 Hz, stereo'in audio and '24 bit'in audio,audio
 assert line.count('Chapter #0:')==8 and all(x in line for x in songs.values())
 assert 'moov'in chunks(out)
 def sound(file):
  return sp.check_output([*BEG,'-i',file,'-map','0:a:0','-c:a','pcm_s24le','-f','s24le','pipe:1'])
 pcm=sound(out);assert len(pcm)==len(src)*12000 and pcm==sound(TRACK)[:len(pcm)]
 frames=sp.run([FF,'-hide_banner','-xerror','-nostdin','-nostats','-threads','2','-i',out,'-an','-map','0:v',
  '-filter_threads','1','-vf','showinfo','-f','null','-'],stderr=sp.PIPE,check=True).stderr.decode(errors='replace')
 rows=[tuple(map(int,a))for a in re.findall(r'\] n:\s*(\d+) pts:\s*(-?\d+) .*?iskey:(\d+)',frames)]
 assert len(rows)==len(src)and all(x[:2]==(i,i*1000)for i,x in enumerate(rows)),rows[:2]
 keyframes=[x[0]for x in rows if x[2]]
 assert keyframes==list(range(0,len(src),len(src)//8)),keyframes
 return dict(chapters=8,stereo=len(pcm)//6,sound=hashlib.sha256(pcm).hexdigest(),frames=len(rows),keys=keyframes,
      width=2048,height=858,codec='hvc1',colour='SDR, BT.709 / sRGB',sample='ALAC stereo 48 kHz 24-bit',transfer=SG,
      bytes=out.stat().st_size,sha256=sha(out))
def witness(src,picture,baseline,stem):
 # Compare both outputs to the exact same reduced-chroma RGB16 conversion.
 # Use a common ten-bit scale. The H.264 reference can only resolve eight
 # bits per code, so its PSNR includes the conversion and dither.
 outputs=[picture]+([baseline]if baseline else [])
 count=len(outputs)
 graph=[f'[0:v]{SG},settb=1/24,setpts=N,split={count}'+''.join(f'[ref{i}]'for i in range(count))]
 maps=[];reads=[]
 for i,f in enumerate(outputs):
  reads+=['-threads','1','-i',f]
  graph+=[f'[{i+1}:v]format=yuv420p10le,settb=1/24,setpts=N[dec{i}]',
         f'[dec{i}][ref{i}]psnr=stats_file={stem}{i}.psnr[q{i}]']
  maps+=['-map',f'[q{i}]']
 cmd=[FF,'-hide_banner','-nostats','-nostdin','-xerror','-y',*PIPE,*reads,'-filter_complex_threads','1',
      '-filter_complex',';'.join(graph),*maps,'-an','-sn','-fps_mode','passthrough','-f','null','-']
 submit(cmd,src,T/(stem+'.check'))
 result={}
 for i,f in enumerate(outputs):
  q=T/(stem+str(i)+'.psnr')
  rows=q.read_text().splitlines()
  assert len(rows)==len(src)and [int(r.split(':')[1].split()[0]) for r in rows]==list(range(1,len(src)+1))
  stats={}
  for ch in ('y','u','v'):
   d=np.array([float(re.search('psnr_'+ch+r':(\S+)',r)[1])for r in rows])
   d=np.minimum(d,90.)
   stats[ch]=dict(median=round(float(np.median(d)),3),low=round(float(d.min()),3),frame=int(d.argmin())+1)
   assert d.min()>36.,(i,ch,stats[ch])
  result[['main10','avc'][i]]=dict(scores=stats,bytes=f.stat().st_size,stats=sha(q))
 if baseline:
  assert result['main10']['scores']['y']['median']>result['avc']['scores']['y']['median']
 return result

def run(pilot,check,crf):
 PROOF.mkdir(exist_ok=True,parents=True);TEMP.mkdir(exist_ok=True,parents=True)
 src,chapters,basis,baseline=inputs(pilot)
 target=PROOF/'Test.mov' if pilot else FINAL
 out=target if check else target.with_suffix('.new.mov')
 log=PROOF/'Run.json' if pilot else SPEC
 key='TenTest' if pilot else 'MainTen'
 meta=T/(key+'.txt')
 if not check:perform(src,chapters,out,meta,crf)
 result=verify(src,chapters,out)
 comparison=witness(src,out,baseline,key)
 data=dict(crf=crf,render=basis,source=sha(Path(__file__)),music=sha(TRACK),film=result,reference=comparison,chapter=sha(meta))
 if not check:out.replace(target)
 save(log,data,check)
 print('Screening',result['frames'],result['stereo'],result['bytes'],comparison,flush=True)
if __name__=='__main__':
 ap=argparse.ArgumentParser()
 ap.add_argument('--pilot',action='store_true');ap.add_argument('--check',action='store_true')
 ap.add_argument('--crf',type=int,default=10)
 a=ap.parse_args();run(a.pilot,a.check,a.crf)
