"""Fifteen-second portrait loop from the clean Refrain master.
Use distinct source frames with no retiming. Join frame 30 to frame 31 on
repeat. The field recording spans this join too. 24 fps, 2,000 samples/frame.
"""
from pathlib import Path
import numpy as np,sys,subprocess as sp,math,json,wave
import passage as P, refrain as R, campus as c
from credits15 import CREDITS
from finish15 import chunks
D=c.D;S=R.SHARE;FF=c.FF;T=c.TEMP/'Crossing';T.mkdir(parents=True,exist_ok=True)
N=360
# Cut numbers, inclusive film in-point and quarter notes.
CUTS=[(5301,31,2),(5302,105,1),(5303,148,2),(5304,254,1),
      (5308,489,1),(5309,533,1),(5311,651,2),(5312,724,1),(5313,765,1),
      (5314,807,1),(5316,947,1),(5317,1015,1),(5318,1055,4),(5301,13,1)]
def plan(r):
 table={row['shot']:row for row in r['cuts']};order=[];used=[]
 for k,start,b in CUTS:
  end=start+b*18-1;item=table[k]
  assert item['first']<=start<end<=item['first']+item['end']-item['start']
  order.append(dict(shot=k,first=len(used)+1,inpoint=start,last=end,duration=b*18))
  used.extend(range(start,end+1))
 assert len(set(used))==len(used)==N and used[-1]+1==used[0]
 assert sorted(used)==used[-18:]+used[:-18]
 return order,np.array(used,dtype=int)-1
def audio(cuts):
 song=P.score('Crossing')
 dry=R.W/'clean.f32';amb=T/'gates.f32';wav=T/'postcard.wav'
 raw=np.memmap(dry,'<f4',mode='r').reshape(-1,2)
 assert len(raw)==R.LENGTH*2000
 # 40 ms cosine handles on both sides of each internal cut. The seam
 # uses adjacent original samples without a level change or fade.
 pad=1920
 cross=np.linspace(0.,math.pi/2.,2*pad,endpoint=False)
 work=np.zeros((N*2000,2),'f')
 for j,cut in enumerate(cuts):
  a=(cut['inpoint']-1)*2000;e=cut['last']*2000
  x=0 if j==0 else pad;y=0 if j==len(cuts)-1 else pad
  part=raw[a-x:e+y].copy()
  if x:part[:pad*2]*=np.sin(cross[:,None])
  if y:part[-pad*2:]*=np.cos(cross[:,None])
  t=(cut['first']-1)*2000;work[t-x:t-x+len(part)]+=part
 assert np.array_equal(work[0],raw[60000]) and np.array_equal(work[-1],raw[59999])
 work.tofile(amb);drydb=c.levels(amb,True);note=c.levels(song)
 f=min(-32.2-drydb['lufs'],-8.4-drydb['peak']);g=min(-15.81-note['lufs'],-2.52-note['peak'])
 graph=f'[0:a]volume={g:.6f}dB[m];[1:a]volume={f:.6f}dB[a];[m][a]amix=inputs=2:normalize=0:duration=first'
 sp.run([FF,'-nostdin','-v','error','-y','-i',song,'-ar','48000','-ac','2','-f','f32le','-i',amb,'-filter_complex',graph,'-c:a','pcm_s24le',wav],check=True)
 with wave.open(str(wav),'rb')as w:assert (w.getnframes(),w.getsampwidth(),w.getframerate(),w.getnchannels())==(N*2000,3,48000,2)
 return dict(source=c.digest(dry),score=c.digest(song),field_db=f,music_db=g,pcm=c.digest(wav),level=c.levels(wav))
def encode(takes,src,temp,draft):
 P.wait_for_view()
 # One pass over the clean portrait. Cache just the first eighteen
 # selected frames of Wilkins and append them to the end.
 select='+'.join(f"between(n,{t['inpoint']-1},{t['last']-1})"for t in takes)
 graph=f"[0:v]select='{select}',scale=1080:1920:flags=lanczos+accurate_rnd+full_chroma_int:in_color_matrix=bt709:out_color_matrix=bt709:in_range=tv:out_range=tv,format=yuv420p,setsar=1,split=2[begin][body];[body]trim=start_frame=18,setpts=N/(24*TB)[a];[begin]trim=end_frame=18,setpts=N/(24*TB)[b];[a][b]concat=n=2:v=1:a=0,fps=24[v]"
 args=[FF,'-nostdin','-y','-v','error','-threads','2','-i',src,'-i',T/'postcard.wav',
     '-filter_complex_threads','2','-filter_complex',graph,'-map','[v]','-map','1:a:0','-map_metadata','-1','-map_chapters','-1',
     '-metadata','title=Crossing  /  UCL in fifteen seconds','-metadata','comment='+CREDITS,
     '-metadata','composer=PROJECT UCL / Crossing','-c:v','libx264','-threads','3','-crf','21'if draft else'17',
     '-preset','veryfast'if draft else'medium','-profile:v','high','-level:v','4.1','-pix_fmt','yuv420p',
     '-maxrate','15500k','-bufsize','29000k','-g','36','-color_primaries','bt709','-color_trc','bt709',
     '-colorspace','bt709','-color_range','tv','-c:a','aac','-b:a','256k','-ar','48000','-ac','2','-movflags','+faststart',temp]
 sp.run(args,check=True)
def compare(source,output,indices,log):
 qa=c.verify(output,1920,N,[],log,portrait=True)
 assert qa['audio']['peak']<-.81 and -18.8<qa['audio']['lufs']<-14.
 def frames(file):
  buf=sp.check_output([FF,'-nostdin','-v','error','-xerror','-threads','2','-i',file,'-an','-filter_threads','1',
    '-vf','scale=54:96:flags=area','-pix_fmt','gray','-f','rawvideo','pipe:1'])
  return np.frombuffer(buf,np.uint8).reshape(-1,96,54).astype('i2')
 reference=frames(source)[indices];actual=frames(output)
 delta=np.abs(reference-actual).mean((1,2))
 bridge=float(np.abs(actual[-1]-actual[0]).mean())
 assert len(delta)==N and max(delta)<5.5 and bridge<6.,(max(delta),bridge)
 qa.update(seam=round(bridge,4),max_error=round(float(max(delta)),4))
 return qa
def build(draft,check):
 src=R.W/'960/preview.mp4'if draft else S/'Refrain 4K.mp4'
 a=P.read(R.W/'960/report.json'if draft else D/'logs/film_refrain.json')
 assert c.digest(src)==a['sha256'] and a['master']==P.read(D/'logs/UCL_015.json')['sha256']
 takes,frames=plan(a)
 out=T/'proof.mp4'if draft else S/'UCL 15s.mp4'
 tmp=T/'incoming.mp4';label=T/'proof.json'if draft else D/'logs/Crossing15.json'
 if check:
  orig=P.read(label);mix=orig['mix']
  assert mix['pcm']==c.digest(T/'postcard.wav') and mix['score']==c.digest(P.score('Crossing')) and mix['source']==c.digest(R.W/'clean.f32')
  movie=out
 else:mix=audio(takes);encode(takes,src,tmp,draft);movie=tmp
 qa=compare(src,movie,frames,T/'readback.log')
 report=dict(master=a['master'],source=a['sha256'],app=c.digest(Path(__file__)),file=out.name,frames=N,fps=24,shape=[1080,1920],
      mix=mix,cuts=takes,bytes=movie.stat().st_size,moov=chunks(movie),qa=qa,sha256=c.digest(movie))
 if check:assert report==orig
 else:tmp.replace(out);P.store(label,report)
 print(out,qa['decoded_frames'],qa['audio'],'mean luma change at wrap',qa['seam'],'worst source error',qa['max_error'])
if __name__=='__main__':build('--proof'in sys.argv,'--check'in sys.argv)
