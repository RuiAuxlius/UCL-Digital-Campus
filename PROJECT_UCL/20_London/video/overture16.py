"""Final colour and scope extraction for Overtones / Before the Curtain.
All imaging originates in a 3840 × 2160 render target. The 2.39 gate moves
vertically between shots, without resampling or stretching the image.
"""
from pathlib import Path
import hashlib,json,math,sys,tempfile,time,subprocess as sp,argparse
import numpy as np
from letterpress15 import Frame
from credits15 import CREDITS
import dispatch15 as dispatch
from pressure import wait_for_view
from finish15 import chunks
PALE='FEF5DF';GOLD='FFE0A7';BLACK='0D161B'
# Original vertical offset on the 2160 sensor, in pixels. Multiples of
# eight keep the colour samples aligned at both proof and print scale.
GATES=[[136,488,408,264,208,184,200,296,344],[344,144,264,168,264,272,120,304,320]]
def markers(R,edit):
 first={j['shot']:j['first'] for j in edit['items']}
 starts=[8011,8017,8024,8026]
 names=['Student Centre','Jeremy Bentham Room','Bloomsbury Theatre','The orchestra pit']
 t=[';FFMETADATA1','title=Before the Curtain    /    开场前','album=UCL · Three Halls',
    'composer=PROJECT UCL / Overtones','comment='+CREDITS]
 cues=[]
 for i,label in enumerate(names):
  begin=first[starts[i]]-1;end=first[starts[i+1]]-1 if i+1<len(names)else R.N
  t+=['[CHAPTER]','TIMEBASE=1/24',f'START={begin}',f'END={end}','title='+label]
  cues.append(dict(name=label,start=begin,stop=end))
 f=R.W/'chapters.txt';f.write_text('\n'.join(t)+'\n',encoding='utf-8')
 return f,cues
def titles(folder,i,rows):
 a=Frame(1920,804)
 def tab(number,zh,name):
  r=next(v for v in rows if v['shot']==number)
  t=((r['first']-1)%576)/24
  a.at(t+.115,t+r['end']/24-.15,378,361)
  a.block(-198,472,1118,514,BLACK,68,128)
  a.rule(105,611,48,GOLD)
  a.print(zh,179,609,32,GOLD,'zh',5,4,fx=r'\blur.23\shad1.36')
  a.print(name,103,678,69,PALE,align=4,fx=r'\bord.5\blur.22\shad1.56')
 if i==1:
  a.at(.14,3.52,634,548)
  a.block(-200,378,1276,686,BLACK,80,129)
  a.print('UCL   /   STUDENT CENTRE',113,532,30,GOLD,'caption',5.61,4,fx=r'\shad.9')
  a.print(r'Before the {\i1}Curtain',105,611,103,PALE,align=4,fx=r'\shad1.14')
  a.print('开场前',113,696,45,PALE,'zh',14,4,fx=r'\shad1.1')
  tab(8017,'边沁厅','Jeremy Bentham Room')
 else:
  tab(8024,'布卢姆斯伯里剧院','Bloomsbury Theatre')
  a.at(20.26,23.36,486,651)
  a.block(-220,497,872,570,BLACK,52,105)
  a.rule(106,610,45,GOLD)
  a.print('ORIGINAL SCORE',179,609,28,GOLD,'caption',4.72,4,fx=r'\shad1.36')
  a.print(r'{\i1}Overtones',105,677,77,PALE,align=4,fx=r'\bord.45\shad1.2')
 p=folder/'titles.ass';p.write_text('\n'.join(a.lines)+'\n',encoding='utf8')
 return p
def appearance(R,i):
 parts=([1.049,.982,6.0]if i==1 else [1.043,1.005,5.7])
 def setlook(contrast,sat,pedestal,condition):
  gate=''if not condition else ":enable='"+condition+"'"
  return [f'eq=contrast={contrast}:saturation={sat}:brightness=-0.002'+gate,R.P.curve(pedestal)+gate]
 if i==1:return setlook(*parts,None)
 # Let the eye adapt at the theatre doors. Hold visible texture on the
 # red upholstering in the dark and preserve the white keyboard.
 return (setlook(*parts,'lt(n,162)')+setlook(1.035,.985,8.81,'between(n,162,233)')+
         setlook(1.016,1.056,19.51,'between(n,234,305)')+setlook(1.007,1.129,25.69,'between(n,306,449)')+
         setlook(1.022,1.047,21.69,'gte(n,450)'))
def crop(r,i):
 return GATES[i-1][r['shot']%10-1]
def rawgate(r,i,w):
 assert w in (960,3840)
 return f"crop={w}:{w*1608//3840}:0:{crop(r,i)*w//3840}"
def base():
 return 'scale=in_range=pc:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p,setsar=1'
def grade(R,rows,i,w=3840):
 offsets=[(r['first']-1)%576 for r in rows]+[576]
 vals=[v*w//3840 for v in GATES[i-1]]
 assert offsets[0]==0 and len(vals)==len(rows)==9
 if i==2:assert offsets[3:6]+[offsets[-2]]==[162,234,306,450]
 y='+'.join(f'{v}*between(n,{a},{b-1})'for v,a,b in zip(vals,offsets[:-1],offsets[1:],strict=True))
 gate=f"crop={w}:{w*1608//3840}:0:'{y}'"
 fade=('fade=t=in:s=0:n=11:color=0x10171C' if i==1 else 'fade=t=out:s=542:n=33:color=0x10171C')
 return ','.join([gate,base()]+appearance(R,i)+['ass=titles.ass',fade])
def plate_test(R,edit,staged=False):
 # Apply the same title time, optical gate and look as the print to the
 # middle frame. Proofs from static bookmarks are marked as layout only.
 W=R.W;history=[];folder=W/('tiles'if staged else'proof')
 folder.mkdir(exist_ok=True)
 for i in (1,2):
  rows=[r for r in edit['items']if r['section']==i];titles(folder,i,rows)
  for row in rows:
   shot=row['shot'];t=1+round((row['end']-1)*.5)
   tick=(row['first']-1)%576+t-1
   src=W/'scout'/f'LondonCamera-{shot}-{t:03d}.png'
   if not staged:src=R.D/'tests/Venues16C'/f"016-{row['rule'][0]}-0.png"
   if i==1:look=appearance(R,i)
   else:
    allfx=appearance(R,i)
    ix=2*sum(int(tick>=x)for x in [162,234,306,450])
    look=[s.split(':enable=')[0] for s in allfx[ix:ix+2]]
   p=folder/f'plate{shot}.jpg'
   vf=','.join([rawgate(row,i,960),base()]+look+[f'settb=1/24,setpts={tick},ass=titles.ass,setpts=0,scale=out_range=full:out_color_matrix=bt601,format=yuvj444p'])
   sp.run([R.FF,'-v','error','-nostdin','-y','-threads','1','-framerate','24','-i',src,'-filter_threads','1',
    '-vf',vf,'-frames:v','1','-q:v','1','-threads','1',p],cwd=folder,check=True)
   history.append(p)
 lst=folder/'proofs.txt'
 lst.write_text(''.join(f"file '{f.name}'\n"for f in history))
 sp.run([R.FF,'-v','error','-nostdin','-y','-threads','1','-f','concat','-i',lst,'-filter_threads','1',
       '-vf','scale=368:154:flags=lanczos,tile=3x6:padding=4:color=0x181919','-frames:v','1','-q:v','1','-threads','1',folder/'contact.jpg'],check=True)
 print('Title and crop checks',folder.name,len(history),flush=True)

def writer():
 return ['-c:v','h264_videotoolbox','-profile:v','high','-b:v','76000k','-realtime','false','-g','48',
   '-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0',
   '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv','-movflags','+write_colr']
def reels(R,edit):
 choice=R.scout.choose(edit)
 assert choice['edit']==R.J.sha(R.A.RECORD)
 books=[];parts=[]
 for i in (1,2):
  folder=R.W/f'verse{i}';folder.mkdir(exist_ok=True)
  rows=[q for q in edit['items']if q['section']==i]
  job=folder/'jobs.json';R.J.save(job,[R.A.job(r)for r in rows])
  labels=titles(folder,i,rows)
  engines=[choice['renderer'][str(r['shot'])]for r in rows]
  actual=[R.A.binary(name)for name in engines]
  state=dict(edit=R.J.sha(R.A.RECORD),test=R.J.sha(R.scout.R),titles=R.J.sha(labels),crops=GATES[i-1],
      jobs=R.J.sha(job),movie_code=R.J.sha(Path(__file__)),renderer=dispatch.stamp(actual),
      engines=actual,output=writer(),filter=grade(R,rows,i))
  movie=folder/'image.mp4';record=folder/'roll.json';temp=folder/'printing.mp4'
  if movie.exists()and record.exists()and R.J.load(record)['input']==state and R.J.sha(movie)==R.J.load(record)['sha256']:
   print('Re-opened',movie.name,'verse',i,flush=True)
  else:
   wait_for_view()
   cmd=[R.FF,'-nostdin','-y','-v','warning','-f','rawvideo','-pix_fmt','rgba','-s','3840x2160','-r','24','-i','pipe:0',
       '-filter_threads','2','-vf',state['filter'],*writer(),'-an',temp]
   def runner(f,width,name):return R.scout.cmd(name,i,width,f)
   print('Drawing',i,'·',len(rows),'shots',flush=True)
   dispatch.encode(cmd,runner,3840,job,engines)
   attr=inspect(R,temp,rows,3840,[])
   temp.replace(movie)
   R.J.save(record,dict(input=state,sha256=R.J.sha(movie),frames=R.PART,decoded=attr))
  parts.append("file '"+str(movie.relative_to(R.W))+"'")
  books.append(R.J.load(record))
 (R.W/'print.txt').write_text('\n'.join(parts)+'\n')
 return books
def inspect(R,file,rows,width,names):
 # Read back against the actual delivery shape. The proof measurements
 # are local to the lens so that cuts do not mask motion discontinuities.
 args=[R.FF,'-hide_banner','-nostdin','-xerror','-nostats','-threads','2','-i',file,'-map','0:v:0','-an','-sn','-filter_threads','1',
    '-vf','scale=128:54:flags=area','-pix_fmt','gray','-fps_mode','passthrough','-f','rawvideo','pipe:1']
 cp=sp.run(args,capture_output=True,check=True)
 err=cp.stderr.decode('utf8','replace')
 streams=next(v for v in err.splitlines()if 'Video: h264' in v)
 assert 'bt709' in streams and '24 fps' in streams and f'{width}x{width*1608//3840}'in streams,streams
 x=np.frombuffer(cp.stdout,'u1').reshape(-1,54,128)
 assert len(x)==sum(r['end']for r in rows)
 start=0
 res=dict(width=width,height=width*1608//3840,frames=len(x),fps=24,metrics=[])
 for r in rows:
  y=x[start:start+r['end']].astype('f')
  luma=y.mean((1,2));delta=np.abs(np.diff(y,axis=0)).mean((1,2))
  # Full-duration fades can occupy a couple of dark tail samples.
  live=delta[2:-5]
  tiny=np.convolve(live,np.ones(8),'valid').min()
  row=dict(shot=r['shot'],length=r['end'],mean_y=round(float(luma.mean()),2),
     peak_step=round(float(delta.max()),4),min_window=round(float(tiny),4),dark=int((luma<9).sum()))
  assert tiny>.0001 and delta.max()<43. and y.max((1,2)).min()>3 and row['dark']<10,row
  res['metrics'].append(row);start+=r['end']
 if names:
  assert 'Audio: aac' in err and '48000 Hz, stereo' in err
  for ch in names:assert ch['name'] in err,ch
  audio=sp.check_output([R.FF,'-v','error','-nostdin','-xerror','-threads','1','-i',file,
         '-map','0:a:0','-ac','2','-f','s16le','pipe:1'])
  assert abs(len(audio)//4-len(x)*2000)<1025
  atoms=chunks(file)
  assert list(atoms).index('moov')<list(atoms).index('mdat')
  res.update(samples=len(audio)//4,audio=R.P.c.levels(file),chapters=names)
  assert -22.<res['audio']['lufs']<-13 and res['audio']['peak']<-.91
 print('Decoded',file.name,width,len(x),res.get('audio'),flush=True)
 return res
def run(R,a):
 edit=R.ready()
 if a.plates:
  plate_test(R,edit,staged=True)
  return
 pcm=R.W/'Overtones mix.wav'
 mix=R.J.load(R.LOG/'Mix16.json')
 assert mix['source']['edit']==R.J.sha(R.A.RECORD) and mix['sha256']==R.J.sha(pcm)
 meta,cues=markers(R,edit)
 OUTPUT=R.PUB if a.publish else R.FILM
 width=1920 if a.publish else 3840
 receipt=R.LOG/('Post16.json'if a.publish else 'Print16.json')
 record=R.LOG/'Print16.json'
 if a.check:
  proof=R.J.load(receipt)
  assert proof['edit']==R.J.sha(R.A.RECORD) and proof['source']==edit['sources']['West']['sha256']
  assert proof['sha256']==R.J.sha(OUTPUT) and proof['mix']==R.J.sha(R.LOG/'Mix16.json')
  assert proof['script']==R.J.sha(Path(__file__)) and proof['audio']==mix['sha256']
  if a.publish:assert proof['negative']==R.J.sha(R.FILM)==R.J.load(record)['sha256']
  assert proof['decode']==inspect(R,OUTPUT,edit['items'],width,cues)
  return
 temp=R.W/('Phone.mp4'if a.publish else'Before.mp4')
 doc=dict(edit=R.J.sha(R.A.RECORD),source=edit['sources']['West']['sha256'],script=R.J.sha(Path(__file__)),
    audio=mix['sha256'],mix=R.J.sha(R.LOG/'Mix16.json'),file=str(OUTPUT.relative_to(R.D)),samples=R.N*8)
 if not a.publish:
  doc.update(reels=reels(R,edit))
  R.P.assemble(R.W,pcm,meta,temp)
 else:
  source=R.J.load(record);assert R.J.sha(R.FILM)==source['sha256']
  doc.update(negative=source['sha256'])
  vol=min(-15.79-mix['level']['lufs'],-1.86-mix['level']['peak'])
  cmd=[R.FF,'-nostdin','-v','error','-y','-xerror','-threads','2','-i',R.FILM,
    '-i',pcm,'-f','ffmetadata','-i',meta,'-map','0:v','-map','1:a','-map_metadata','2','-map_chapters','2',
    '-filter_threads','2','-vf','scale=1920:804:flags=lanczos+accurate_rnd+full_chroma_int:in_color_matrix=bt709:out_color_matrix=bt709:in_range=tv:out_range=tv,setsar=1,format=yuv420p',
    '-af',f'volume={vol:.5f}dB','-c:v','libx264','-crf','16.5','-preset','fast','-profile:v','high','-level:v','4.1','-threads','3',
    '-maxrate','15950k','-bufsize','31500k','-g','48','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv',
    '-c:a','aac','-b:a','288k','-movflags','+faststart',temp]
  sp.run(cmd,check=True);doc.update(gain=vol)
 doc.update(sha256=R.J.sha(temp),bytes=temp.stat().st_size,decode=inspect(R,temp,edit['items'],width,cues))
 temp.replace(OUTPUT);R.J.save(receipt,doc)
 print('Finished',OUTPUT,doc['sha256'],flush=True)

