"""A separate ninety-six second, portrait companion to Between Lectures.
Use --field to render its stereo perspectives. --titles inspects the chosen labels.
A new score and eight matched 12 s movements. With UCL_HALLS16=1, --uhd
makes the vertical 2160 x 3840 negative and --post prepares its phone edition.
"""
import argparse,subprocess as sp,sys,math,time,json,hashlib,wave,shutil
from pathlib import Path
from contextlib import contextmanager
import numpy as np
import short_lenses15 as S,lecture_ambience15 as ambience,lecture_type15 as typeface
from short_lenses15 import D,L,T,W,J,P,A,B,V,FF,BEAT,RATE,N,PART,native,wait_for_view
from letterpress15 import Frame
from finish15 import chunks
from dispatch15 import encode
c=P.c
MUSIC=D/'score/Intermezzo.wav';MASTER=W/'mix.wav';DRY=W/'campus.f32'
OUT=T/'UCL Between Lectures Tall.mp4';POSTER=T/'Between Lectures Tall.jpg'
REPORT=L/'TallFeature15.json';SCORE='Intermezzo'
UHD=V/'Between Lectures Tall 4K.mp4'
UHD_REPORT=L/'TallMaster16.json'
PRINT='FFF9EB';BRASS='FFDC99';BLACK='111724'
@contextmanager
def stage_audio():
 # Keep the pressure limiter and the spatial sampler used by the feature.
 changes=dict(W=W,N=N,REC=W/'soundwalk.json',DRY=DRY)
 prev={k:getattr(ambience,k)for k in changes}
 try:
  for k,v in changes.items():setattr(ambience,k,v)
  with S.workspace():yield
 finally:
  for k,v in prev.items():setattr(ambience,k,v)
def field(edit):
 with stage_audio():report=ambience.render_field(edit)
 assert report['samples']==N*2000 and report['input']['cameras']==J.sha(S.RECORD)
 return report
def audio(edit):
 report=field(edit)
 note=J.load(MUSIC.with_suffix('.print.json'))
 assert note['sha256']==J.sha(MUSIC)
 with wave.open(str(MUSIC),'rb') as reader:
  assert reader.getframerate()==48000 and reader.getnframes()==N*2000 and reader.getnchannels()==2
 song=c.levels(MUSIC);dry=report['level']
 info=W/'mix.json'
 src=dict(cameras=report['input']['cameras'],ambience=report['sha256'],music=note['sha256'],
    gain=min(-15.85-song['lufs'],-2.22-song['peak']),street=min(-32.1-dry['lufs'],-9.21-dry['peak']))
 if info.exists()and MASTER.is_file():
  m=J.load(info)
  if m['source']==src and m['sha256']==J.sha(MASTER):return m
 temp=W/'interim.wav'
 graph=f"[0:a]volume={src['gain']:.6f}dB[m];[1:a]volume={src['street']:.6f}dB,afade=t=in:st=0:d=0.43,afade=t=out:st=93.77:d=2.2[s];[m][s]amix=inputs=2:duration=first:normalize=0"
 sp.run([FF,'-nostdin','-v','error','-y','-i',MUSIC,'-ar','48000','-ac','2','-f','f32le','-i',DRY,'-filter_complex',graph,
    '-c:a','pcm_s24le',temp],check=True)
 q=c.levels(temp);assert -19<q['lufs']<-14. and q['peak']< -1.15,q
 assert 0<temp.stat().st_size-N*2000*6<1500
 mix=dict(source=src,sha256=J.sha(temp),stereo=q,samples=N*2000)
 temp.replace(MASTER);J.save(info,mix);print('Phone stereo',mix,flush=True)
 return mix
def headline(f,cover=False):
 f.at(0. if cover else .19,3.61,0 if cover else 385,0 if cover else 389)
 f.block(-192,1049,1460,931,BLACK,85,185)
 f.rule(88,1246,74,BRASS)
 f.print('UCL   /   A  CAMPUS  FILM',197,1246,31,BRASS,'caption',4,4,fx=r'\shad1.1\blur.25')
 f.print(r'Between {\i1}Lectures',78,1352,119,PRINT,align=4,fx=r'\shad1.82\blur.23')
 f.print('课 间',89,1466,49,PRINT,'zh',13,4,fx=r'\shad1.18\blur.16')
def typeart(i,rows,folder,cover=False):
 f=Frame(1080,1920)
 if i==1:headline(f,cover)
 if not cover:
  for r in rows:
   t=(r['first']-1-PART*(i-1))/RATE;assert 0.<=t<12.
   if not r['label']:continue
   en,zh=r['label'].split('|')
   duration=r['end']/RATE;sz=72 if len(en)<16 else 67
   f.at(t+.075,t+duration-.07,194,242)
   f.block(-160,1098,1190,535,BLACK,93,134)
   f.rule(84,1289,56,BRASS);f.print(zh,168,1289,38,BRASS,'zh',4.2,4,fx=r'\shad1.18\blur.15')
   f.at(t+.112,t+duration-.054,211,239)
   f.print(en,79,1367,sz,PRINT,align=4,fx=r'\shad1.66\blur.19')
  if i==8:
   f.at(9.18,11.56,374,423)
   f.block(-131,1109,1351,637,BLACK,106,141)
   f.print('UCL   /   BLOOMSBURY   +   STRATFORD',529,1302,27,BRASS,'caption',4.2,fx=r'\shad1.02\blur.21')
   f.print(r'Music    {\i1}Intermezzo',528,1385,67,PRINT,fx=r'\shad1.3\blur.25')
 path=folder/('cover.ass' if cover else 'text.ass')
 path.write_text('\n'.join(f.lines)+'\n',encoding='utf-8')
 return path
def grade(i,still=None):
 # The score glances back to the original film, as do the print colours.
 toe,cn,sat=[(5.,1.043,1.),(8.1,1.043,1.031),(6.8,1.048,1.),(7.5,1.045,1.),(8.6,1.043,1.012),
   (7.5,1.051,1.),(4.7,1.049,.984),(9.,1.026,1.)][i-1]
 base=[f'eq=contrast={cn}:brightness=-0.002:saturation={sat}',P.curve(toe)]
 if i!=8:return base
 # Each time range is the complete shot, so no pumping as a camera moves.
 out=[]
 for j,(a,b,origin) in enumerate([(0,72,6115),(72,126,6121),(126,180,6123),(180,216,6126),(216,288,6127)]):
  if still is not None and still!=origin:continue
  gate='' if still is not None else f":enable='between(n,{a},{b-1})'"
  out.extend(g+gate for g in (base if j==0 else typeface.final_look(origin)))
 assert len(out)==(10 if still is None else 2)
 return out
def look(i):
 a=[*grade(i),'ass=text.ass']
 if i==1:a+=['fade=t=in:s=0:n=7:color=0x11161c']
 if i==8:a+=['fade=t=out:s=260:n=27:color=0x11161c']
 return ','.join(a)
COLOUR='scale=in_range=pc:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p,setsar=1'
def section(edit,i):
 return [r for r in edit['items']if r['verse']==i]
def render_titles(edit):
 folder=W/'design';folder.mkdir(exist_ok=True,parents=True)
 for i in range(1,9):
  rows=section(edit,i)
  typeart(i,rows,folder)
  for r in rows:
   n=r['shot'];frame=1+round(.5*(r['end']-1))
   src=W/'rush640'/f'{n}-{frame:03d}.png';dst=folder/f'{n}.jpg'
   pts=r['first']-(i-1)*PART-1+frame-1
   graph=COLOUR.replace('scale=','scale=450:800:')+','+','.join(grade(i,r['origin']))
   graph+=f',setpts={pts}/24/TB,ass=text.ass,setpts=0,scale=out_range=full:out_color_matrix=bt601,format=yuvj444p'
   sp.run([FF,'-v','error','-y','-nostdin','-threads','1','-i',src,'-filter_threads','1','-vf',graph,
     '-frames:v','1','-threads','1','-q:v','1',dst],cwd=folder,check=True)
 print('Title checks',len(edit['items']),flush=True)
def reel(edit,i,width,blank=False,settings=None):
 folder=W/('clean'if blank else 'print')/str(width)/str(i);folder.mkdir(exist_ok=True,parents=True)
 wait_for_view()
 rows=section(edit,i)
 assert len({r['east']for r in rows})==1
 sec=rows[0]['section']
 jobs=[A.job(r,taps=1 if width<1920 else None)for r in rows]
 run=folder/'jobs.json';J.save(run,jobs)
 assert sum(r['end']for r in rows)==PART
 title=typeart(i,rows,folder)
 vf=COLOUR+','+look(i)
 if blank:vf=vf.replace(',ass=text.ass','')
 outputs=folder/f'phone{width}.mp4';meta=folder/'report.json';temp=folder/'encoding.mp4'
 engines=[settings.get(str(r['shot']),'London')if settings else'London'for r in rows]
 if width<1920:engines=['LondonCamera']*len(jobs)
 binding=dict(jobs=J.sha(run),lens=[r['sha256']for r in rows],engines=engines,source=edit['sources'],script=J.sha(Path(__file__)),
    title=J.sha(title),filter=vf,width=width,section=i,blank=blank)
 if meta.is_file() and outputs.is_file():
  prev=J.load(meta)
  if prev['binding']==binding and prev['sha256']==J.sha(outputs):
   print('Checked prior chapter',i,flush=True);return prev
 cmd=[FF,'-nostdin','-v','warning','-y','-f','rawvideo','-pix_fmt','rgba','-s',f'{width*9//16}x{width}','-r','24','-i','pipe:0',
   '-filter_threads','1','-vf',vf,'-c:v','libx264','-preset','fast','-crf','17'if width==1920 else '19','-threads','3',
   '-profile:v','high','-level:v','4.1','-maxrate','16500k','-bufsize','33000k','-g','48',
   '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv','-an',temp]
 if width==3840:
  cmd[cmd.index('-c:v'):cmd.index('-color_primaries')]=['-c:v','h264_videotoolbox','-profile:v','high','-b:v','86000k','-realtime','false','-g','48',
      '-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0','-movflags','+write_colr']
 print('Begin portrait',i,S.CHAPTERS[i-1],width,flush=True);start=time.monotonic()
 def runner(file,w,name):return native(file,sec,w,name)
 encode(cmd,runner,width,run,engines)
 raw=c.checked([FF,'-nostdin','-v','error','-xerror','-threads','2','-i',temp,'-filter_threads','1',
   '-vf','scale=36:64:flags=area','-pix_fmt','gray','-f','rawvideo','pipe:1']).stdout
 g=np.frombuffer(raw,'u1').reshape(-1,64,36)
 assert len(g)==PART and g.max((1,2)).min()>3
 checks=[]
 for r in rows:
  at=r['first']-1-(i-1)*PART
  pix=g[at:at+r['end']].astype('f');step=np.abs(np.diff(pix,axis=0)).mean((1,2))
  low=float(np.convolve(step,np.ones(6),'valid').min());peak=float(step.max());avg=float(pix.mean())
  checks.append(dict(shot=r['shot'],frames=r['end'],min_window=round(low,3),delta=round(peak,3),average=round(avg,3)))
  assert peak<51. and low>.01,checks[-1]
 temp.replace(outputs)
 status=dict(binding=binding,sha256=J.sha(outputs),checks=checks,duration=round(time.monotonic()-start,2),file=outputs.name)
 J.save(meta,status)
 print('Checked',i,PART,'frames',status['duration'],flush=True)
 return status
def markers(edit,path):
 credits=tuple(((r['id']-1)*PART+1,f"{r['id']:02d}   {r['name'][0]}   /   {r['name'][1]}")for r in edit['chapters'])
 movie=c.Film('Intermezzo','Between Lectures   /   课间     ·     Intermezzo',116,0,credits)
 marks=c.chapters(movie,{},1,N,path);typeface.credits(path,SCORE)
 return marks
def verify(out,width,marks,path,edit):
 q=c.verify(out,width,N,marks,path/'probe.log',portrait=True)
 assert -19<q['audio']['lufs']<-13 and q['audio']['peak']<-.9
 assert 'Gaia' in (path/'probe.log').read_text()
 m=chunks(out);assert m.index('moov')<m.index('mdat')
 cuts={r['first']for r in edit['items']}
 q['internal']=[f for f in q['inspect_frames']if f not in cuts and 9<=f<=N-30]
 print(out.name,q['decoded_frames'],q['decoded_audio_samples'],q['audio'],q['internal'],flush=True)
 return q
def feature(edit,args):
 width=960 if args.draft else 3840 if args.uhd else 1920
 dest=W/('clean'if args.clean else 'print')/str(width);dest.mkdir(exist_ok=True,parents=True)
 alt=args.clean or args.draft
 out=dest/'preview.mp4'if alt else UHD if args.uhd else OUT;manifest=dest/'summary.json'if alt else UHD_REPORT if args.uhd else REPORT
 markers_file=dest/'titles.txt'
 marks=markers(edit,markers_file)
 if args.check:
  rec=J.load(manifest)
  assert rec['edit']==J.sha(S.RECORD)and rec['sha256']==J.sha(out) and rec['sources']==edit['sources']
  assert rec['mix']['sha256']==J.sha(MASTER)and rec['mix']['source']['music']==J.sha(MUSIC)
  assert rec['chapters']==marks and rec['decode']==verify(out,width,marks,dest,edit)
  return
 if args.match:
  from short_test15 import choose
  settings=choose(edit)['renderer']
 else:settings={}
 runs=[];index=[]
 for i in range(1,9):
  if args.verse and args.verse!=i:continue
  r=reel(edit,i,width,args.clean,settings)
  index.append(dict(verse=i,sha256=r['sha256'],engines=r['binding']['engines'],checks=r['checks']))
  runs.append("file '%d/%s'"%(i,r['file']))
 if args.verse:return
 mix=audio(edit)
 assert len(index)==8 and edit==S.ready()
 (dest/'print.txt').write_text('\n'.join(runs)+'\n',encoding='utf8')
 temp=dest/'printing.mp4';P.assemble(dest,MASTER,markers_file,temp)
 q=verify(temp,width,marks,dest,edit)
 note=dict(title='Between Lectures   /   Intermezzo',master=edit['sources']['West']['sha256'],sources=edit['sources'],edit=J.sha(S.RECORD),
   temporal=J.sha(S.CHECK),frames=N,fps=24,seconds=N/24,width=width*9//16,height=width,chapters=marks,
   shots=len(edit['items']),labels=sum(bool(r['label'])for r in edit['items']),reels=index,file=str(out.relative_to(D)),
   sha256=J.sha(temp),bytes=temp.stat().st_size,mix=mix,decode=q)
 temp.replace(out);J.save(manifest,note);print('Portrait verified',out,flush=True)
def social(edit,check):
 # Decode only the portrait picture. Re-encode audio from the uncompressed
 # master so the phone delivery does not incur a second AAC generation.
 src=J.load(UHD_REPORT);path=W/'phone';path.mkdir(exist_ok=True)
 assert src['edit']==J.sha(S.RECORD)and src['sha256']==J.sha(UHD)
 assert src['sources']==edit['sources']and src['mix']['sha256']==J.sha(MASTER)
 assert (src['width'],src['height'])==(2160,3840)
 meta=path/'phone.txt';marks=markers(edit,meta)
 assert marks==src['chapters']
 if check:
  result=J.load(REPORT)
  assert result['negative']==src['sha256']and result['receipt']==J.sha(UHD_REPORT)
  assert result['sha256']==J.sha(OUT)and result['decode']==verify(OUT,1920,marks,path,edit)
  assert all(result[k]==src[k]for k in ('frames','reels','sources','mix','chapters','shots','temporal'))
  return
 wait_for_view()
 tmp=path/'phone.mp4'
 vf='scale=1080:1920:flags=lanczos+accurate_rnd+full_chroma_int:in_color_matrix=bt709:out_color_matrix=bt709:in_range=tv:out_range=tv,setsar=1,format=yuv420p'
 cmd=[FF,'-y','-nostdin','-v','error','-xerror','-threads','3','-i',UHD,'-i',MASTER,'-f','ffmetadata','-i',meta,
  '-map','0:v:0','-map','1:a:0','-map_metadata','2','-map_chapters','2','-filter_threads','2','-vf',vf,
  '-c:v','libx264','-crf','16.5','-threads','3','-preset','fast','-profile:v','high','-level:v','4.1',
  '-maxrate','16500k','-bufsize','33000k','-g','48','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',
  '-color_range','tv','-c:a','aac','-b:a','288k','-ar','48000','-ac','2','-movflags','+faststart',tmp]
 sp.run(cmd,check=True)
 proof=verify(tmp,1920,marks,path,edit)
 assert abs(proof['audio']['lufs']-src['decode']['audio']['lufs'])<.4
 doc=dict(src,negative=src['sha256'],receipt=J.sha(UHD_REPORT),width=1080,height=1920,
           filter=vf,file=str(OUT.relative_to(D)),sha256=J.sha(tmp),bytes=tmp.stat().st_size,decode=proof)
 tmp.replace(OUT);J.save(REPORT,doc)
 print('Phone print',OUT,doc['bytes'],flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for flag in ('field','audio','titles','draft','clean','check','match','uhd','post'):p.add_argument('--'+flag,action='store_true')
 p.add_argument('--verse',type=int,choices=range(1,9))
 a=p.parse_args();edit=S.ready()
 if a.post or a.uhd:assert A.VENUES and not a.draft and not(a.post and a.uhd)
 if A.VENUES and not(a.post or a.uhd or a.clean or a.field or a.audio or a.titles or a.draft):
  p.error('Use --uhd for the portrait master, or --post for the 1080p export.')
 if a.post:social(edit,a.check)
 elif a.field:field(edit)
 elif a.audio:audio(edit)
 elif a.titles:render_titles(edit)
 else:feature(edit,a)
