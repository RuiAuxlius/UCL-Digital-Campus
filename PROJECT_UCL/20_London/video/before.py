"""Print the 42 s theatre film from 1008 individual Cycles frames.
The picture and sound are cut on identical boundaries. No interpolation.
Commands can also proof one of the camera angles or a partial sequence.
"""
from pathlib import Path
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFilter
from edition import D,Print,face,ss,ff,digest,stamp,picture,tracking
import numpy as np
import argparse,ctypes,json,hashlib,math,subprocess as sp,time,wave,sys
TITLE='Before the Call'
MUSIC=D/'score'/(TITLE+'.wav')
MASTER=D.parent/'17_Exports/London/Workshop'/(TITLE+'.blend')
META=json.loads((D/'logs/Before_the_Call.json').read_text())
E= META['shots']
CN=['前两排','清场','平台下降','乐池','装台之后','松香','铜管','待场','吊镲','电钢琴','谱架','大钢琴','散场前']
INDEX={f:q['shot'] for q in E for f in range(q['frames'][0],q['frames'][1]+1)}
assert sorted(INDEX)==list(range(1,1009)) and len(CN)==len(E)
def negative(cut):
 folder=D/'tmp/cut'/cut
 q=json.loads((folder/'negative.json').read_text())
 assert q['setup']['source']==META['sha256']==digest(MASTER)
 assert META['score_sha256']==digest(MUSIC)
 rows={int(k):v for k,v in q['records'].items()}
 def source(f):
  p=folder/('%04d.png'%f)
  if f not in rows:raise RuntimeError('Missing frame %d'%f)
  assert digest(p)==rows[f]['sha256'] and rows[f]['shot']==INDEX[f]
  return p
 return q['setup'],source,rows

@lru_cache(maxsize=3)
def letter(w,h,slate):
 # A thin ochre rule, sloped face and very widely set small capitals.
 # All the lettering sits within the optical frame in both exports.
 S=3;U=w/1920*S
 mask=Image.new('L',(w*S,h*S));ink=ImageDraw.Draw(mask)
 def pt(v):return max(1,round(v*U))
 def caps(x,y,msg,size=21,gap=6.1):
  tracking(ink,x*U,y*U,msg,face(pt(size),'sans',3),gap*U)
 def text(x,y,word,size,idx=0):
  ink.text((x*U,y*U),word,font=face(pt(size),'serif',idx),anchor='ms',fill=255)
 if slate==1:
  caps(960,374,'BLOOMSBURY THEATRE',19,6.26)
  text(960,532,TITLE,129)
  ink.line([pt(883),pt(590),pt(1037),pt(590)],fill=198,width=pt(1.35))
  caps(960,657,'UNIVERSITY COLLEGE LONDON',15,5.72)
 else:
  caps(960,478,'BLOOMSBURY',24,8.586)
  text(960,541,'University College London',31,1)
 mask=mask.resize((w,h),Image.Resampling.LANCZOS)
 letters=np.ascontiguousarray(mask)
 soft=np.array(mask.filter(ImageFilter.GaussianBlur(radius=w*.00199)),dtype='f4')
 wide=np.array(mask.filter(ImageFilter.GaussianBlur(radius=w*.0089)),dtype='f4')
 drop=np.clip(soft*.354+wide*.515,0,214).astype('u1')
 return letters,drop

class Cinema(Print):
 def grade(self,prev,pic,nxt,f,raw=False,plain=False):
  if raw:return pic
  h,w,channels=pic.shape;assert h*2==w and channels==3
  for a in (prev,pic,nxt):
   if a is not None:assert a.flags.c_contiguous and a.shape==pic.shape and a.dtype=='uint8'
  s=INDEX[f]
  # 1.0 is the linear shadow gain. Scatter is driven by the higher stops.
  gain=[1.31,1.57,1.95,1.86,2.477,3.87,4.23,3.54,1.32,2.91,-.784,-2.5,2.901][s-1]
  grade=[1.326,.954,.068,.0205,gain,2.3,2.54,2.36,.093,.058,.050,1.199,.123]
  if s in (3,4):grade[6]=3.1
  if s==11:grade[8:11]=[.040,.029,.047]
  if s==12:grade[6]=3.61;grade[8]=.061
  txt=drop=None
  fade=ss(-2,19,f)**.795*ss(1009,965,f)**.73
  alpha=0.
  if not plain and f<72:
   alpha=ss(4,20,f)*ss(70,54,f)
   fade*=1.-.636*ss(1,11,f)*ss(69,47,f)
   if alpha:txt,drop=letter(w,h,1)
  param=np.array(grade+[fade,alpha],dtype='f4')
  def ptr(x):return x.ctypes.data if x is not None else None
  out=np.empty_like(pic)
  self.do(w,h,*map(ptr,(prev,pic,nxt,out,txt,drop)),f,ptr(param))
  return out
def chapters(start,end,path):
 meta=[';FFMETADATA1','title='+TITLE+' · Bloomsbury Theatre','album=UCL · London',
       'artist=Project UCL','comment=Blender Cycles · 24 fps · Music '+TITLE+' · Modelled reconstruction.']
 for q in E:
  a,b=q['frames'];a=max(start,a);b=min(end,b)
  if a>b:continue
  meta+=['[CHAPTER]','TIMEBASE=1/24','START='+str(a-start),'END='+str(b+1-start),'title='+q['name']]
 path.write_text('\n'.join(meta)+'\n',encoding='utf8')
def labels():
 for key in ('en','zh'):
  text=['WEBVTT','']
  for q,zh in zip(E,CN):
   a,b=q['frames']
   en=q['name']
   if en=='As the deck descends':en='The empty platform descends'
   if en=='Changeover':en='Two front rows removed'
   text.extend([str(q['shot']),stamp(a)+' --> '+stamp(b+1),zh if key=='zh'else en,''])
  (D/'video'/f'{TITLE}.{key}.vtt').write_text('\n'.join(text),encoding='utf8')
def one(opt):
 spec,src,rows=negative(opt.cut)
 film=Cinema(clean=True,no_fade=True)
 for f in opt.plates:
  im=picture(src(f))
  out=film.grade(None,im,None,f,plain=opt.clean)
  path=D/'tests'/(Path(opt.cut).name+'-print-%04d.png'%f)
  Image.fromarray(out).save(path)
  print(path.name,flush=True)
def verify(negative,rows,path,first,last,spec):
 n=last-first+1
 args=[ff,'-hide_banner','-nostdin','-xerror','-threads','2','-i',str(path)]
 log=D/'logs'/(path.stem+'.qc.log')
 with open(log,'wb')as out:
  raw=sp.check_output(args+['-map','0:v:0','-vf','scale=96:48:flags=area','-pix_fmt','gray','-f','rawvideo','pipe:1'],stderr=out)
 y=np.frombuffer(raw,'u1').reshape(-1,48,96)
 assert len(y)==n,(n,len(y))
 pcm=sp.check_output(args+['-v','error','-map','0:a:0','-ac','2','-ar','48000','-f','s16le','pipe:1'])
 m=len(pcm)//4
 assert abs(m-n*2000)<1025,(m,n*2000)
 delta=np.abs(np.diff(y[:,3:-3,:].astype('i2'),axis=0)).mean((1,2))
 active=np.array([INDEX[k]!=INDEX[k-1]for k in range(first+1,last+1)])
 # The extreme fades may quantise to identical pixels. Check continuity
 # separately in each cut. Keep the full list for frame-level review.
 assert all(not (k>12 and k<1002 and not rows[k-first]['peak'])for k in range(first,last+1))
 assert len({negative[str(k)]['sha256'] for k in range(first,last+1)})==n
 probes=[(int(t+first+1),round(float(delta[t]),4)) for t in np.argsort(-delta)if not active[t]][:15]
 return dict(video_frames=n,audio_samples=m,audio_expected_samples=n*2000,transitions=int(sum(active)),largest_interframe=probes,
         envelope_y=[round(float(x),2) for x in y.mean((1,2))],frames=rows,setup=spec)
def finish(opt):
 first,last=opt.first,opt.last
 assert 0<first<last<=1008
 setup,src,neg=negative(opt.cut)
 whole=first==1 and last==1008
 @lru_cache(maxsize=4)
 def frame(f):return picture(src(f))
 h,w,_=frame(first).shape
 assert w==2*h and w%4==0
 if whole and not opt.preview:assert w>=1920
 stem=opt.name or (TITLE+(' • clean' if opt.clean else ''))if whole else f'{Path(opt.cut).name}-{first}-{last}'
 target=D/'video'/(stem+'.mp4')
 tmp=target.with_suffix('.in-progress.mp4')
 sheet=D/'tmp/cut'/opt.cut/(stem+'.ffmeta')
 chapters(first,last,sheet)
 height=2*round(9*w/32) if not opt.scope else h
 pad=f',pad={w}:{height}:0:{(height-h)//2}:black'if height!=h else ''
 vf='scale=in_range=pc:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p'+pad+',setsar=1,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709'
 af=f'atrim=start_sample={(first-1)*2000}:end_sample={last*2000},asetpts=PTS-STARTPTS'
 feature=opt.screen or (whole and not opt.music_only)
 if feature:
  import soundtrack
  inputs,selection,audio=soundtrack.arguments(first,last)
  meta_id='3'
 else:
  inputs=['-i',str(MUSIC)];selection=['-map','0:v:0','-map','1:a:0']
  audio=['-af',af,'-c:a','aac','-b:a','320k','-ar','48000','-ac','2'];meta_id='2'
 cmd=[ff,'-nostdin','-v','error','-y','-f','rawvideo','-s',f'{w}x{h}','-pix_fmt','rgb24','-framerate','24','-i','pipe:0',
      *inputs,'-f','ffmetadata','-i',str(sheet),*selection,'-map_metadata',meta_id,'-map_chapters',meta_id,
      '-vf',vf,'-c:v','libx264','-preset',opt.speed,'-crf',str(opt.crf),'-profile:v','high','-tune','film','-pix_fmt','yuv420p',
      '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv','-threads',str(opt.threads),
      '-g','72','-keyint_min','12','-movflags','+faststart+write_colr',*audio,str(tmp)]
 film=Cinema(clean=True,no_fade=True)
 t0=time.monotonic();p=sp.Popen(cmd,stdin=sp.PIPE)
 rows=[]
 try:
  for f in range(first,last+1):
   shot=INDEX[f]
   prev=frame(f-1)if f>first and INDEX[f-1]==shot else None
   nxt=frame(f+1)if f<last and INDEX[f+1]==shot else None
   im=film.grade(prev,frame(f),nxt,f,plain=opt.clean)
   p.stdin.write(memoryview(im))
   rows.append(dict(f=f,shot=shot,mean=round(float(im.mean()),4),peak=int(im.max()),negative=neg[f]['sha256']))
   if f%24==0:print(f,'of',last,'in',round(time.monotonic()-t0,2),flush=True)
 finally:
  p.stdin.close();status=p.wait()
 assert status==0,status
 checks=verify({str(f):v for f,v in neg.items()},rows,tmp,first,last,setup)
 checks.update(dict(wav=digest(MUSIC),sha256=digest(tmp),seconds=(last-first+1)/24,size=[w,height],clean=opt.clean))
 if feature:checks['audio_programmes']=soundtrack.check(tmp,first,last)
 tmp.replace(target)
 (D/'logs'/('finish_'+stem+'.json')).write_text(json.dumps(checks,indent=1,ensure_ascii=False))
 if whole:labels()
 print('Printed',target,checks['seconds'],checks['sha256'],flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--cut',default='call');p.add_argument('--name')
 p.add_argument('--plates',nargs='+',type=int);p.add_argument('--first',type=int,default=1);p.add_argument('--last',type=int,default=1008)
 p.add_argument('--speed',default='fast');p.add_argument('--crf',type=float,default=14.6);p.add_argument('--threads',type=int,default=3)
 g=p.add_mutually_exclusive_group()
 g.add_argument('--music-only',action='store_true')
 g.add_argument('--screen',action='store_true')
 for n in ('clean','scope','preview'):p.add_argument('--'+n,action='store_true')
 a=p.parse_args()
 if a.plates:one(a)
 else:finish(a)

