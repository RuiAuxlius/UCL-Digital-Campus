"""Walking In | 60s, 24p, 15 camera moves derived from the 014 Blender studies.
A native Metal render, the 014 interior lighting volume, a new 24-bar score,
and a pass of location-dependent stereo sound. Shot by shot through the model.
"""
from pathlib import Path
import subprocess as sp,math,sys,json,os,argparse,hashlib,time
import campus as c
D=c.D;B=c.BASE;FF=c.FF;DATA=B/'UCL_014/bloomsbury'
F=D/'video';W=D/'tmp/films/Arrival';W.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(D/'tools'))
from pressure import wait_for_view
import blocking14
STAGE=W/'cameras'
LOOK=[(0,.035),(0,.069),(0,.053)]
CREDITS=[('Institute of Education','20 BEDFORD WAY'),('Ramsay Hall','20 MAPLE STREET'),('Mathematics','25 GORDON STREET')]
def read(p):return json.loads(p.read_text())
def store(p,o):p.write_text(json.dumps(o,ensure_ascii=False,indent=1)+'\n')
def sources():
 info=read(DATA/'inside.json');sha=read(D/'logs/UCL_014.json')['sha256']
 assert sha==info['sha256']==read(DATA/'interiors.json')['scene_sha256']
 assert read(D/'logs/UCL_014_walk.json')['sha256']==sha
 return blocking14.build(DATA,STAGE,LOOK)
def native(jobs,width,capture=False,name='London'):
 return [B/name,'--job',STAGE,B/'london.metal',str(width),jobs]
def scout(parts,width):
 at=W/'scout';at.mkdir(exist_ok=True);labels=[];jobs=[]
 for idx,leg in enumerate(parts):
  for ii,j in enumerate(leg):
   for k in range(5):
    t=j['first']+round((j['last']-j['first'])*.25*k)
    name=f"{len(jobs):03d}.png"
    jobs.append({**j,'first':t,'last':t,'seconds':j['seconds']+(t-1)/24.,'path':str(at/name)})
    labels.append((j['id'],t))
 store(at/'select.json',jobs);store(at/'frames.json',labels)
 sp.run(native(at/'select.json',width),check=True)
 for n in range(3):
  s=25*n;gallery=at/f'panel{n}.jpg'
  sp.run([FF,'-y','-v','error','-threads','2','-start_number',str(s),'-i',at/'%03d.png','-vf','scale=304:170:flags=lanczos,tile=5x5:nb_frames=25:padding=3:color=202323','-q:v','2','-frames:v','1',gallery],check=True)
  print(gallery.name,labels[s:s+25])
def score():
 take=D/'score/Landings.wav'
 if not take.is_file():sp.run([sys.executable,'-B',D/'score/landings.py','--play'],check=True)
 assert c.digest(take)==read(D/'score/Landings.print.json')['sha256']
 return take
def mix(report):
 # Positional foley restarts just before each cut and fades below the strings.
 import numpy as np
 bank=B/'Soundwalk.ucl';assert c.digest(bank)==read(D/'score/library/Ambience/index.json')['sha256']
 audio=W/'location.f32';field=W/'clean.f32';engine=c.compile_stroll();n=0
 track=score()
 with field.open('wb')as out:
  for i,row in enumerate(report):
   a,b=row['start'],row['end'];k=row['id']
   r=c.checked([engine,DATA,STAGE/row['file'],str(a),str(b),str(LOOK[i//5][0]),'0','1',audio,bank,str(k)])
   a0=np.fromfile(audio,'<f4').reshape(-1,2)
   assert len(a0)==(b-a+1)*2000
   n+=len(a0)
   sec=round(48000*.17)
   soft=np.sin(np.linspace(0,math.pi*.5,sec))**2
   a0[:sec]*=soft[:,None];a0[-sec:]*=soft[::-1,None]
   level=20.*math.log10(float(np.sqrt(np.mean(a0*a0))))
   a0*=10**(min(6.,-35.-level)/20.)
   row['ambience']=r.stderr.decode().strip();row['dry_rms']=round(level,3)
   out.write(a0.tobytes())
 assert n==60*48000
 levels=c.levels(field,True);m=c.levels(track)
 ambient=min(-31.-levels['lufs'],-8.-levels['peak'])
 gain=min(-17.65-m['lufs'],-3.35-m['peak'])
 wav=W/'mix.wav'
 graph=f'[0:a]volume={gain:.4f}dB[m];[1:a]volume={ambient:.4f}dB,afade=t=out:st=58.64:d=1.36[a];[m][a]amix=inputs=2:duration=first:normalize=0'
 sp.run([FF,'-v','error','-y','-i',track,'-ar','48000','-ac','2','-f','f32le','-i',field,'-filter_complex',graph,'-c:a','pcm_s24le',wav],check=True)
 metering=c.levels(wav);assert -25<metering['lufs']<-13 and metering['peak']<-.88,metering
 return dict(score=c.digest(track),foley=c.digest(bank),score_db=gain,foley_db=ambient,stereo=metering)
def titles(n,folder):
 # Vector titles at the output resolution. Fade at the end of the first bar.
 title,place=CREDITS[n];t=folder/'caption.ass'
 lines=['[Script Info]','ScriptType: v4.00+','PlayResX: 1920','PlayResY: 1080','ScaledBorderAndShadow: yes','YCbCr Matrix: TV.709','',
 '[V4+ Styles]','Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding',
 'Style: Light,Baskerville,76,&H00FFFDF7,&H00FFFDF7,&HA0271D12,&H50271D12,0,0,0,0,100,100,0,0,1,0,1,7,0,0,0,1',
 'Style: Site,Gill Sans,24,&H00E3EFFB,&H00E3EFFB,&HA0271D12,&H44271D12,0,0,0,0,100,100,3,0,1,0,1,7,0,0,0,1','',
 '[Events]','Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text']
 def add(layer,style,txt,dt='0.27',to='3.78'):
  lines.append(f'Dialogue: {layer},0:00:0{dt},0:00:0{to},{style},,0,0,0,,{txt}')
 add(0,'Site',r'{\pos(0,841)\fad(400,620)\blur66\p1\bord0\shad0\1c&H150E0D&\1a&H72&}m -120 -28 l 812 -28 755 196 -120 220')
 add(1,'Site',r'{\pos(105,862)\fad(385,600)\blur0.35}'+f'0{n+1}    /    '+place)
 add(2,'Light',r'{\pos(102,893)\fad(446,555)\blur0.22}'+title,'0.35','3.81')
 t.write_text('\n'.join(lines)+'\n')
 return t
# A complete chapter is reusable only when its poses, grade, encoder,
# shader and renderer bytes match. The first edition predates the grid path.
FIRST='2724c13233161d0c373eb22aa78e292f2eb429abd82f93a8f5036426bbceb7a5'
def expose(n,leg,width,folder,sha,software,name='London'):
 folder.mkdir(parents=True,exist_ok=True)
 path=titles(n,folder);job=folder/'shots.json';store(job,leg)
 output=folder/f'part{width}.mp4';tmp=folder/f'incoming{width}.mp4'
 stamp=folder/f'part{width}.json'
 check=dict(width=width,src=sha,edit=c.digest(job),art=c.digest(path),code=c.digest(Path(__file__)),software=software)
 if output.is_file()and stamp.is_file():
  record=read(stamp);versions=[check['code']]
  if name=='London':versions.append(FIRST)
  if record.get('code') in versions and record=={**check,'code':record['code'],'sha':c.digest(output)}:
   print('Rechecked finished part',n+1,flush=True)
   return output
 wait_for_view()
 codec=['-c:v','h264_videotoolbox','-b:v',str(65500 if width>=3840 else 22600)+'k','-profile:v','high','-realtime','false']
 if software:codec=['-c:v','libx264','-threads','3','-crf','15','-preset','fast','-profile:v','high']
 colour='scale=in_range=pc:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p,setsar=1'
 # Keep natural material colour. The first and final bars breathe with the score.
 grade=['eq=contrast=1.034:brightness=0.002:saturation=1.044','ass=caption.ass']
 if n==0:grade+=['fade=t=in:s=0:n=13:color=0x10181c']
 if n==2:grade+=['fade=t=out:s=455:n=26:color=0x10181c']
 cmd=[FF,'-nostdin','-v','warning','-y','-f','rawvideo','-pix_fmt','rgba','-s',f'{width}x{width*9//16}','-r','24','-i','pipe:0','-vf',colour+','+','.join(grade),*codec,
      '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv','-g','48','-an',tmp]
 with sp.Popen(native(job,width,name=name),cwd=D,stdout=sp.PIPE)as cam:
  video=sp.Popen(cmd,stdin=cam.stdout,cwd=folder);cam.stdout.close();vc=video.wait();cc=cam.wait()
 if vc or cc:raise RuntimeError((vc,cc))
 frames=c.checked([FF,'-nostats','-v','error','-i',tmp,'-vf','scale=32:18','-pix_fmt','gray','-f','rawvideo','pipe:1']).stdout
 assert len(frames)==32*18*480
 tmp.replace(output);store(stamp,{**check,'sha':c.digest(output)})
 return output
def publish(report,parts,w,soft,grid=False,chapter=None):
 lab=read(DATA/'interiors.json');render=c.digest(B/'London');shader=c.digest(B/'london.metal')
 edit=c.digest(STAGE/'edit.json')
 producer=['London']*3
 if grid:
  accelerated=c.digest(B/'LondonCamera')
  for width,num in ((640,75),(3840,12)):
   proof=read(D/'logs'/('Visibility14_%d.json'%width))
   assert (proof['control'],proof['candidate'],proof['cameras'])==(render,accelerated,edit)
   assert len(proof['results'])==num and proof['max_error']<=1
  producer[1:]=['LondonCamera','LondonCamera']
 engines=[c.digest(B/f)for f in producer]
 temp=W/str(w);temp.mkdir(exist_ok=True)
 audio=mix(report) if not chapter else None;filelist=[]
 for i,leg in enumerate(parts):
  if chapter and chapter!=i+1:continue
  tag=lab['scene_sha256']+lab['sha256']+engines[i]+shader+edit
  p=expose(i,leg,w,temp/str(i+1),tag,soft,producer[i])
  if chapter:return print('Complete',chapter,p,flush=True)
  filelist.append("file '"+str(p.relative_to(temp))+"'")
 (temp/'print.txt').write_text('\n'.join(filelist)+'\n')
 raw=temp/'picture.mp4';tmp=temp/'publish.mp4';titlesfile=temp/'labels.txt'
 sp.run([FF,'-v','warning','-y','-f','concat','-safe','1','-i',temp/'print.txt','-c:v','copy',raw],check=True)
 movie=c.Film('Walking In','Walking In   /   Three UCL interiors',104,0,tuple((i*480+1,t+' | '+s)for i,(t,s)in enumerate(CREDITS)))
 points=c.chapters(movie,{},1,1440,titlesfile)
 c.mux(raw,W/'mix.wav',titlesfile,tmp)
 meta=c.verify(tmp,w,1440,points,temp/'readback.log')
 info=dict(title=movie.title,master=lab['scene_sha256'],source=lab['source'],light=lab['sha256'],renderer=render,shader=shader,
  frames=1440,fps=24,width=w,height=w*9//16,seconds=60,cuts=report,chapters=points,mix=audio,decode=meta,sha256=c.digest(tmp))
 print('Verified',info['sha256'],meta,flush=True)
 c.sheet(tmp,temp/'screen.jpg',1440,440)
 dst=F/'Walking In 4K.mp4' if w==3840 else temp/'preview.mp4'
 if w==3840:
  out=D/'proofs/film';out.mkdir(exist_ok=True,parents=True)
  (out/'Walking In.jpg').write_bytes((temp/'screen.jpg').read_bytes())
  info.update(film='arrival',file=str(dst.relative_to(D)),resolution=[w,w*9//16],movie_sha256=info['sha256'],
    chapter_binaries=producer,chapter_sha256=engines,edit=edit)
  store(D/'logs/film_arrival.json',info)
 tmp.replace(dst);store(temp/'report.json',info)
 print(dst,flush=True)
if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('--scout',action='store_true')
 parser.add_argument('--width',type=int)
 parser.add_argument('--software',action='store_true')
 parser.add_argument('--camera',action='store_true')
 parser.add_argument('--chapter',type=int,choices=(1,2,3))
 opt=parser.parse_args()
 shots,parts=sources()
 if opt.scout:scout(parts,opt.width or 640)
 else:publish(shots,parts,opt.width or 3840,opt.software,opt.camera,opt.chapter)
