"""Between Two Gates   /   UCL 015
Four chapters of 24 s at 24 fps. Real 3D scenes, no animated photographs.
Use --scout for five inspection frames per move, --draft for a small review.
"""
from pathlib import Path
from credits15 import chapter_notes
import subprocess as sp,math,sys,json,os,argparse,hashlib,time
import campus as c
D=c.D;B=c.BASE;FF=c.FF;DATA=B/'UCL_015/bloomsbury'
F=D/'video';W=D/'tmp/films/Passage';W.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(D/'tools'))
from pressure import wait_for_view
import dispatch15
import blocking15
STAGE=W/'cameras'
from blocking15 import PART,LENGTH
CREDITS=[('South Gate','GOWER STREET'),('Darwin Building','DARWIN WALK'),('Institute of Making','MATERIALS LIBRARY'),('Malet Place','TORRINGTON PLACE')]
COUNT=sum(map(len,blocking15.PLAN))
def read(p):return json.loads(p.read_text())
def store(p,o):p.write_text(json.dumps(o,ensure_ascii=False,indent=1)+'\n')
def sources():
 info=read(DATA/'inside.json');sha=read(D/'logs/UCL_015.json')['sha256']
 assert sha==info['sha256']==read(DATA/'interiors.json')['scene_sha256']
 assert read(D/'logs/UCL_015_walk.json')['sha256']==sha
 return blocking15.build(DATA,STAGE)
def native(jobs,width,capture=False,name='London'):
 return [B/name,'--job',STAGE,B/'london.metal',str(width),jobs]
def scout_stamp(width,preview=False):
 return dict(width=width,camera=c.digest(STAGE/'edit.json'),world=c.digest(DATA/'inside.json'),
             light=c.digest(DATA/'interiors.json'),shader=c.digest(B/('london015.metal' if preview else 'london.metal')),
             render=c.digest(B/('London015' if preview else 'London')),rehearsal=preview)
def scout(parts,width,rehearse=False):
 at=W/'scout';at.mkdir(exist_ok=True);labels=[];jobs=[]
 for idx,leg in enumerate(parts):
  for ii,j in enumerate(leg):
   for k in range(5):
    t=j['first']+round((j['last']-j['first'])*.25*k)
    name=f"{len(jobs):03d}.png"
    jobs.append({**j,'first':t,'last':t,'seconds':j['seconds']+(t-1)/24.,'path':str(at/name)})
    labels.append((j['id'],t))
 store(at/'select.json',jobs);store(at/'frames.json',labels)
 store(at/'keys.json', [{**j,'taps':1} for j in jobs])
 if rehearse:
  sp.run([B/'London015','--job',STAGE,B/'london015.metal',str(width),at/'keys.json'],check=True)
 else:sp.run(native(at/'select.json',width),check=True)
 store(at/'edit.json',read(STAGE/'edit.json'))
 store(at/'stamp.json',scout_stamp(width,rehearse))
 s=0
 for n,leg in enumerate(parts):
  gallery=at/f'panel{n}.jpg';nb=len(leg)*5
  vf=f'scale=284:160:flags=lanczos,tile=5x{len(leg)}:nb_frames={nb}:padding=2:color=242c31'
  sp.run([FF,'-y','-v','error','-threads','2','-start_number',str(s),'-i',at/'%03d.png','-vf',vf,'-q:v','2','-frames:v','1',gallery],check=True)
  print(gallery.name,labels[s:s+nb],flush=True);s+=nb
def score(tune='Lanterns'):
 take=D/'score'/(tune+'.wav')
 if not take.is_file():sp.run([sys.executable,'-B',D/'score'/(tune.lower()+'.py'),'--play'],check=True)
 assert c.digest(take)==read(D/'score'/(tune+'.print.json'))['sha256']
 return take
def mix(report,W=W,STAGE=STAGE,LENGTH=LENGTH,tune='Lanterns'):
 # Positional foley restarts just before each cut and fades below the strings.
 import numpy as np
 bank=B/'Soundwalk.ucl';assert c.digest(bank)==read(D/'score/library/Ambience/index.json')['sha256']
 audio=W/'location.f32';field=W/'clean.f32';engine=c.compile_stroll();n=0
 track=score(tune)
 pad=7;tail=pad*2000
 reel=np.zeros((LENGTH*2000+2*tail,2),dtype=np.float32)
 taper=np.linspace(0.,.5*math.pi,tail*2,endpoint=False)
 with field.open('wb')as out:
  for i,row in enumerate(report):
   a,b=row['start'],row['end'];k=row['id']
   hinge=(row.get('gate')==-3 and row['seconds']>=5.5 or row.get('iron')==-3)
   walking=len(row['rule'])==3
   r=c.checked([engine,DATA,STAGE/row['file'],str(a),str(b),str(row['weather']),'0',str(int(walking)),audio,bank,str(k),str(row['seconds'] if hinge else -1),str(pad)])
   a0=np.fromfile(audio,'<f4').reshape(-1,2)
   assert len(a0)==(b-a+1)*2000+2*tail
   level=20.*math.log10(max(1.e-7,float(np.sqrt(np.mean(a0*a0)))))
   # Handles already use the next camera's perspective before a cut.
   # An equal-power splice keeps footsteps in sync and avoids a rush of
   # air at each edit. Restrict make-up gain on quiet static interiors.
   trim=min(7.,(-31.6 if hinge else -35.6 if walking else -39.75)-level)
   a0*=10**(trim/20.)
   a0[:2*tail]*=np.sin(taper[:,None])
   a0[-2*tail:]*=np.cos(taper[:,None])
   reel[n:n+len(a0)]+=a0
   n+=len(a0)-2*tail
   row['ambience']=r.stderr.decode().strip();row['dry_rms']=round(level,3)
   row['location_trim_db']=round(trim,5)
  reel[tail:-tail].tofile(out)
 assert n==LENGTH*2000
 levels=c.levels(field,True);m=c.levels(track)
 ambient=min(-33.42-levels['lufs'],-8.-levels['peak'])
 gain=min(-17.65-m['lufs'],-3.35-m['peak'])
 wav=W/'mix.wav'
 graph=f'[0:a]volume={gain:.4f}dB[m];[1:a]volume={ambient:.4f}dB,afade=t=out:st={LENGTH/24.-1.9:.2f}:d=1.9[a];[m][a]amix=inputs=2:duration=first:normalize=0'
 sp.run([FF,'-v','error','-y','-i',track,'-ar','48000','-ac','2','-f','f32le','-i',field,'-filter_complex',graph,'-c:a','pcm_s24le',wav],check=True)
 metering=c.levels(wav);assert -25<metering['lufs']<-13 and metering['peak']<-.88,metering
 return dict(pcm=c.digest(wav),handles=pad,score=c.digest(track),foley=c.digest(bank),score_db=gain,foley_db=ambient,stereo=metering)
def titles(n,folder):
 # Vector titles at the output resolution. Fade at the end of the first bar.
 title,place=CREDITS[n]
 if n==3:place='TOWARDS TORRINGTON PLACE'
 t=folder/'caption.ass'
 lines=['[Script Info]','ScriptType: v4.00+','PlayResX: 1920','PlayResY: 1080','ScaledBorderAndShadow: yes','YCbCr Matrix: TV.709','',
 '[V4+ Styles]','Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding',
 'Style: Light,Baskerville,76,&H00FFFDF7,&H00FFFDF7,&HA0271D12,&H50271D12,0,0,0,0,100,100,0,0,1,0,1,7,0,0,0,1',
 'Style: Site,AvenirNext-DemiBold,25,&H00E3EFFB,&H00E3EFFB,&HA0271D12,&H44271D12,0,0,0,0,100,100,3,0,1,0,1,7,0,0,0,1','',
 '[Events]','Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text']
 def add(layer,style,txt,start='00.38',end='02.86'):
  # Chapter 2 crosses the museum frontage first. Name Darwin only
  # on the entrance shot, six seconds after the chapter marker.
  if n==1:
   start,end=[f'{float(t)+6:05.2f}' for t in (start,end)]
  lines.append(f'Dialogue: {layer},0:00:{start},0:00:{end},{style},,0,0,0,,{txt}')
 add(0,'Site',r'{\pos(0,810)\fad(440,521)\blur72\p1\bord0\shad0\1c&H17100E&\1a&H6C&}m -120 -9 l 840 -9 732 203 -100 272')
 add(1,'Site',r'{\pos(106,839)\fad(352,557)\blur.25\1c&HCFDFF5&}'+f'0{n+1}    /    '+place)
 add(2,'Light',r'{\pos(101,872)\fad(444,494)\blur.22}'+title,'00.47')
 if n==3:
  add(1,'Site',r'{\an8\pos(960,895)\fad(620,463)\fs22\bord.51\blur1.2}UCL   /   BLOOMSBURY      •      LANTERNS','20.31','23.33')
  add(2,'Light',r'{\an8\pos(960,813)\fad(587,445)\fs68\bord.5\blur.48}Between Two Gates','20.15','23.28')
 t.write_text('\n'.join(lines)+'\n')
 return t
def curve(amount):
 # Restore shadow detail at phone size. Fix black and paper white,
 # with less lift in the backlit cases of the Materials Library.
 return f"lutyuv=y='val+{amount}*sin(PI*clip((val-16)/219,0,1))*(1.49-0.93*clip((val-16)/219,0,1))'"
def expose(n,leg,width,folder,sha,software,name='London',vertical=None):
 portrait=vertical is not None
 edges=(width*9//16,width) if portrait else (width,width*9//16)
 runner=vertical.native if portrait else native
 count=vertical.PART if portrait else PART
 folder.mkdir(parents=True,exist_ok=True)
 path=Path(vertical.__file__) if portrait else titles(n,folder);job=folder/'shots.json';store(job,leg)
 output=folder/f'part{width}.mp4';tmp=folder/f'incoming{width}.mp4'
 stamp=folder/f'part{width}.json'
 check=dict(width=width,src=sha,edit=c.digest(job),art=c.digest(path),code=c.digest(Path(__file__)),software=software)
 if output.is_file()and stamp.is_file():
  record=read(stamp)
  if record=={**check,'sha':c.digest(output)}:
   print('Rechecked finished part',n+1,flush=True)
   return output
 wait_for_view()
 codec=['-c:v','h264_videotoolbox','-b:v',str(72900 if width>=3840 else 22600)+'k','-profile:v','high','-realtime','false']
 if software:codec=['-c:v','libx264','-threads','3','-crf','15','-preset','fast','-profile:v','high']
 colour='scale=in_range=pc:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p,setsar=1'
 # Keep natural material colour. The first and final bars breathe with the score.
 grade=vertical.gel(n) if portrait else ['eq=contrast=1.034:brightness=0.002:saturation=1.044','ass=caption.ass']
 grade.insert(1,curve([11,11,6.5,10][n]))
 if n==0 and not portrait:grade+=['fade=t=in:s=0:n=13:color=0x10181c']
 if n==3 and not portrait:grade+=['fade=t=out:s=549:n=27:color=0x10181c']
 cmd=[FF,'-nostdin','-v','warning','-y','-f','rawvideo','-pix_fmt','rgba','-s',f'{edges[0]}x{edges[1]}','-r','24','-i','pipe:0','-filter_threads','2','-vf',colour+','+','.join(grade),*codec,
      '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv','-g','48','-an',tmp]
 dispatch15.encode(cmd,runner,width,job,name)
 frames=c.checked([FF,'-nostats','-v','error','-i',tmp,'-vf','scale=32:18','-pix_fmt','gray','-f','rawvideo','pipe:1']).stdout
 assert len(frames)==32*18*count
 tmp.replace(output);store(stamp,{**check,'sha':c.digest(output)})
 return output
def assemble(temp,wav,caption,dst):
 # Reels are already H.264. Map their packets straight to the final mux
 # to avoid writing a second silent 4K feature on a laptop.
 sp.run([FF,'-nostdin','-v','error','-y','-f','concat','-safe','1','-i',temp/'print.txt',
     '-i',wav,'-f','ffmetadata','-i',caption,'-map','0:v:0','-map','1:a:0','-map_metadata','2',
     '-map_chapters','2','-c:v','copy','-c:a','aac','-b:a','320k','-movflags','+faststart',dst],check=True)
def publish(report,parts,w,soft,grid=False,chapter=None,draft=False,match=False):
 lab=read(DATA/'interiors.json');render=c.digest(B/'London');shader=c.digest(B/'london.metal')
 edit=c.digest(STAGE/'edit.json')
 producer=['London']*4
 if grid:
  accelerated=c.digest(B/'LondonCamera')
  for width,num in ((640,COUNT*5),(3840,16)):
   proof=read(D/'logs'/('Visibility15_%d.json'%width))
   assert (proof['control'],proof['candidate'],proof['cameras'])==(render,accelerated,edit)
   assert len(proof['results'])==num and proof['max_error']<=1
  producer=['LondonCamera']*4
 if match:
  assert not grid
  producer=dispatch15.choose(False,parts,edit)
 if draft:
  assert w<=1920
  parts=[[{**j,'taps':1}for j in leg]for leg in parts]
 engines=[dispatch15.stamp(f)for f in producer]
 temp=W/str(w);temp.mkdir(exist_ok=True)
 audio=mix(report) if not chapter else None;filelist=[]
 for i,leg in enumerate(parts):
  if chapter and chapter!=i+1:continue
  tag=lab['scene_sha256']+lab['sha256']+engines[i]+shader+edit
  p=expose(i,leg,w,temp/str(i+1),tag,soft,producer[i])
  if chapter:return print('Complete',chapter,p,flush=True)
  filelist.append("file '"+str(p.relative_to(temp))+"'")
 (temp/'print.txt').write_text('\n'.join(filelist)+'\n')
 tmp=temp/'publish.mp4';titlesfile=temp/'labels.txt'
 movie=c.Film('Between Two Gates','Between Two Gates   /   A walk through UCL, Bloomsbury',2500,0,tuple((i*PART+1,t+' | '+s)for i,(t,s)in enumerate(CREDITS)))
 points=c.chapters(movie,{},1,LENGTH,titlesfile)
 chapter_notes(titlesfile,'Lanterns')
 assemble(temp,W/'mix.wav',titlesfile,tmp)
 meta=c.verify(tmp,w,LENGTH,points,temp/'readback.log')
 info=dict(title=movie.title,master=lab['scene_sha256'],source=lab['source'],light=lab['sha256'],renderer=render,shader=shader,
  frames=LENGTH,fps=24,width=w,height=w*9//16,seconds=LENGTH/24.,cuts=report,chapters=points,mix=audio,decode=meta,sha256=c.digest(tmp))
 print('Verified',info['sha256'],meta,flush=True)
 c.sheet(tmp,temp/'screen.jpg',LENGTH,440)
 dst=F/'Between Two Gates 4K.mp4' if w==3840 else temp/'preview.mp4'
 if w==3840:
  out=D/'proofs/film';out.mkdir(exist_ok=True,parents=True)
  (out/'Between Two Gates.jpg').write_bytes((temp/'screen.jpg').read_bytes())
  info.update(film='passage',file=str(dst.relative_to(D)),resolution=[w,w*9//16],movie_sha256=info['sha256'],
    chapter_binaries=producer,chapter_sha256=engines,edit=edit)
  store(D/'logs/film_passage.json',info)
 tmp.replace(dst);store(temp/'report.json',info)
 print(dst,flush=True)
if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('--scout',action='store_true')
 parser.add_argument('--width',type=int)
 parser.add_argument('--software',action='store_true')
 parser.add_argument('--camera',action='store_true')
 parser.add_argument('--match',action='store_true')
 parser.add_argument('--chapter',type=int,choices=(1,2,3,4))
 parser.add_argument('--draft',action='store_true');parser.add_argument('--rehearse',action='store_true')
 opt=parser.parse_args()
 shots,parts=sources()
 if opt.scout:scout(parts,opt.width or 640,opt.rehearse)
 else:publish(shots,parts,opt.width or (960 if opt.draft else 3840),opt.software,opt.camera,opt.chapter,opt.draft,opt.match)

