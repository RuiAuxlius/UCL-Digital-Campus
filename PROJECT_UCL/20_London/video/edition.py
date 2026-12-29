"""After the Shower, display master. Each source photograph is used once.

Run from 20_London. Use --last N for a proof or --still N for a single view.
Titles, colour, timing and temporal filters are editable independently.
"""
from __future__ import annotations
import argparse,ctypes,hashlib,json,math,struct,subprocess,sys,time
from pathlib import Path
from functools import lru_cache
import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageFont, ImageDraw, ImageFilter
D=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(D))
import reel
ff=imageio_ffmpeg.get_ffmpeg_exe()
titles=['碑石上的雨','门楼上的钟','穿过正门','主庭院','梓树','课间','台阶','莨苕叶','穹顶和旗帜','弗拉克斯曼画廊','唐纳森阅览室','学生活动中心','亨特利酒吧','戈登街','布鲁姆斯伯里剧院','十字楼','布鲁姆斯伯里']
def digest(f):
 with open(f,'rb')as s:return hashlib.file_digest(s,'sha256').hexdigest()
def ss(a,b,x):
 u=min(1.,max(0.,(x-a)/(b-a)))
 return u*u*(3.-2.*u)
def lookup(f):return next(q for q in reel.EDL if q['first']<=f<=q['last'])
def stamp(f):
 # Timestamp of the first displayed sample in this 1-indexed frame.
 x=round((f-1)*1000/24)
 return f'{x//3600000:02}:{x//60000%60:02}:{x//1000%60:02}.{x%1000:03}'
def captions():
 # An optional index, never burnt into the film.
 for lang in ('en','zh'):
  lines=['WEBVTT','']
  for i,q in enumerate(reel.EDL):
   lines+=[str(i+1),stamp(q['first'])+' --> '+stamp(q['last']+1),titles[i]if lang=='zh'else q['title'],'']
  (D/'video'/('After the Shower.'+lang+'.vtt')).write_text('\n'.join(lines))
def face(size,kind='serif',index=None):
 lib=Path('/System/Library/Fonts')
 if kind=='serif':font='Supplemental/Baskerville.ttc';n=0
 else:font='Avenir Next.ttc';n=5
 if (lib/font).exists():return ImageFont.truetype(str(lib/font),size,index=n if index is None else index)
 # The engraved lettering is supplied as curves in the campus. The film
 # typography uses standard installed fonts, with portable fallbacks.
 return ImageFont.truetype('DejaVuSerif.ttf' if kind=='serif'else 'DejaVuSans.ttf',size)
def tracking(d,x,y,text,font,gap):
 x-=.5*(sum(d.textlength(a,font) for a in text)+(len(text)-1)*gap)
 for a in text:
  d.text((round(x),y),a,fill=255,font=font,anchor='ls')
  x+=d.textlength(a,font)+gap
@lru_cache(maxsize=3)
def credit(w,h,which,variant=0):
 # Fourfold masks allow subpixel spacing even at the smallest type size.
 S=3;U=w/1920*S
 mask=Image.new('L',(w*S,h*S))
 d=ImageDraw.Draw(mask)
 def F(s,*args):return face(round(s*U),*args)
 def text(x,y,q,font):
  d.text((x*U,y*U),q,font=font,fill=255,anchor='ms')
 def label(x,y,q,font,gap):tracking(d,x*U,y*U,q,font,gap*U)
 if which==2:
  if variant>=4:
   # A cream italic over the shaded plane-tree branches of the south view.
   x,y={4:(403,263),5:(414,434),6:(482,616),7:(687,643),8:(384,362)}[variant]
   label(x,y-91,'UCL   ·   BLOOMSBURY',F(22,'sans'),5.19)
   text(x,y+25,'After the Shower',F(96 if variant!=8 else 89,'serif',2 if variant!=8 else 0))
  elif variant==3:
   label(371,203,'UCL   ·   BLOOMSBURY',F(20,'sans'),5.93)
   text(370,314,'After the Shower',F(86,'serif',2))
  elif variant==1:
   text(382,274,'After the',F(89,'serif',2))
   text(381,368,'Shower',F(112))
   label(382,436,'BLOOMSBURY',F(20,'sans'),8)
  elif variant==2:
   label(407,237,'B L O O M S B U R Y',F(19,'sans'),1.66)
   text(408,332,'After the Shower',F(78,'serif',2))
  else:
   text(417,306,'After the Shower',F(80))
   label(418,366,'UCL   ·   BLOOMSBURY',F(18,'sans'),5.6)
 else:
  label(960,383,'UNIVERSITY  COLLEGE  LONDON',F(24,'sans'),7.4)
  text(960,459,'1826  —  2026',F(44))
 mask=mask.resize((w,h),Image.Resampling.LANCZOS)
 glow=mask.filter(ImageFilter.GaussianBlur(4.2*w/1920))
 wide=mask.filter(ImageFilter.GaussianBlur(49*w/1920))
 dark=(np.array(glow,dtype='f')*.57+np.minimum(49,np.array(wide,dtype='f')*1.97))
 if variant>=4 and which==2:
  cols=np.arange(w,dtype='f')*1920/w;rows=np.arange(h,dtype='f')*1920/w
  rad=((cols-(x-120))/582.)**4+((rows[:,None]-(y-56))/323.)**2
  dark=dark*.69+(99.5 if variant!=7 else 90.)*np.exp(-rad*.777)
 return np.asarray(mask),np.clip(dark+.5,0,255).astype('u1')
def values(index,f,clean=False,ignore_fade=False):
 # temporal weight, chroma, S, toe, mid, warmth, cool shadows, shoulder
 # bloom, wide, falloff, grain, local contrast
 if index in (1,2):q=[.92,.93,.098,.019,1.41,3.3,1.15,2.8,.066,.025,.033,1.25,.091]
 elif index in (3,4,5,6,7,8,9):
  q=[.93,1.038,.103,.018,-1.52,3.99,1.22,2.51,.075,.028,.036,1.35,.103]
  if index in (6,7):q[5]=4.82
  if index==8:q[1]=.91;q[2]=.081
  if index==9:q[5]=2.66
 elif index in (10,11,12,13,15):
  q=[1.28,.986,.082,.024,-.81,2.62,2.54,2.76,.087,.044,.044,1.38,.081]
  if index==15:q[1]=.95;q[5]=1.59
 else:
  q=[1.22,.957,.085,.024,1.33,2.34,1.55,2.2,.088,.051,.041,1.366,.093]
 fade=1.
 alpha=0.
 if f<=16:fade=ss(-1.,16.,f)**.8
 if 110<=f<178 and not clean:alpha=ss(110,128,f)*ss(178,164,f)
 if f>=1350:
  # Leave the closing chord room to breathe over the receding court.
  fade=ss(1439 if clean else 1420,1376,f)**.88
  if not clean:alpha=ss(1351,1379,f)*ss(1439,1410,f)
 if ignore_fade:fade=1.
 return q+[fade,alpha]
class Print:
 def __init__(self,variant=0,clean=False,raw=False,no_fade=False):
  lib=D/'tests'/'print.dylib'
  src=D/'video'/'print.cpp'
  if not lib.exists()or src.stat().st_mtime>lib.stat().st_mtime:
   lib.parent.mkdir(parents=True,exist_ok=True)
   if sys.platform=='darwin':
    args=['xcrun','clang++','-std=c++17','-O3','-ffast-math','-dynamiclib',str(src),'-o',str(lib)]
   else:args=['c++','-std=c++17','-O3','-ffast-math','-fPIC','-shared',str(src),'-o',str(lib)]
   subprocess.run(args,check=True)
  self.lib=ctypes.CDLL(str(lib));self.do=self.lib.develop
  self.do.argtypes=[ctypes.c_int]*2+[ctypes.c_void_p]*6+[ctypes.c_int,ctypes.c_void_p]
  self.do.restype=None
  self.variant=variant;self.clean=clean;self.raw=raw;self.no_fade=no_fade
 def go(self,f,prev,pic,nex,index=None,show=False,temporal=1.):
  if self.raw:return pic
  h,w,channels=pic.shape;assert h>135 and w>200 and channels==3
  if not index:index=lookup(f)['id']
  vals=values(index,f,self.clean,self.no_fade)
  vals[0]*=temporal
  if show:vals[-1]=1.
  q=np.asarray(vals,dtype='f4')
  txt,drop=credit(w,h,index,self.variant)if q[-1]>0 else(None,None)
  def ptr(a):return a.ctypes.data if a is not None else None
  out=np.empty_like(pic)
  for a in (prev,pic,nex):
   if a is not None:assert a.flags['C_CONTIGUOUS']and a.shape==pic.shape and a.dtype=='uint8'
  self.do(w,h,*map(ptr,[prev,pic,nex,out,txt,drop]),f,ptr(q))
  return out
def negative(cut,k):return D/'tmp/cut'/cut/f'{k:02}'
def picture(p):
 with Image.open(p)as im:return np.ascontiguousarray(im.convert('RGB'),dtype='u1')
def read_negative(cut,start,last,verify=True):
 byshot={};manifest={}
 for f in range(start,last+1):
  s=lookup(f);k=s['id'];folder=negative(cut,k)
  if k not in byshot:
   neg=json.loads((folder/'negative.json').read_text());setup=neg['setup']
   for a,b in [('first',s['first']),('last',s['last']),('shot',k),('period',24)]:
    assert setup[a]==b,(k,a,setup[a],b)
   byshot[k]=neg
  neg=byshot[k];src=folder/f'{f:04d}.png';row=neg['frames'][str(f)]
  if verify and digest(src)!=row['png_sha256']:raise ValueError('Bad frame '+str(src))
  manifest[f]=(k,src,row)
 return byshot,manifest
def release(opt):
 dst=Path(opt.output)
 if not dst.is_absolute():dst=D/dst
 dst.parent.mkdir(parents=True,exist_ok=True)
 shots,manifest=read_negative(opt.cut,opt.first,opt.last,True)
 run=Print(opt.variant,opt.clean,opt.raw,opt.no_fade)
 @lru_cache(maxsize=4)
 def read(i):return picture(manifest[i][1])
 h,w,_=read(opt.first).shape
 assert 240<=w<=8192 and w%2==0 and h==2*round(w*17/80)
 tvh=2*round(w*9/32)
 pad='' if opt.scope else f',pad={w}:{tvh}:0:{(tvh-h)//2}:black'
 pq='scale=in_range=pc:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p'+pad+',setsar=1,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709'
 length=opt.last-opt.first+1
 fg=2000*(opt.first-1);end=2000*opt.last
 af=f'atrim=start_sample={fg}:end_sample={end},asetpts=PTS-STARTPTS'
 if opt.first>1:af+=',afade=t=in:d=0.14'
 if opt.last<1440:af+=f',afade=t=out:st={max(0,length/24-.39):.6f}:d=0.39'
 music=D/'score'/'After the Shower.wav'
 tmp=dst.with_suffix('.partial.mp4')
 args=[ff,'-v','error','-nostdin','-hide_banner','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}',
  '-framerate','24','-i','pipe:0','-i',str(music),'-map','0:v','-map','1:a','-vf',pq,'-af',af,
  '-c:v','libx264','-pix_fmt','yuv420p','-crf',str(opt.crf),'-tune','film','-profile:v','high','-x264-params','colorprim=bt709:transfer=bt709:colormatrix=bt709','-preset',opt.speed,
  '-threads',str(opt.threads),'-movflags','+faststart+write_colr','-g','72','-keyint_min','12',
  '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv',
  '-c:a','aac','-b:a','320k','-ar','48000','-ac','2','-metadata','title=After the Shower · UCL Bloomsbury',
  '-metadata','artist=PROJECT UCL','-metadata','comment=Blender Cycles | Original score Borrowed Light | © OpenStreetMap contributors | Environment Agency | Contains OS data © Crown copyright and database right | HSRD-100 Digital Reality Lab CC BY 4.0',
  str(tmp)]
 started=time.monotonic();proc=subprocess.Popen(args,stdin=subprocess.PIPE)
 rows=[];previous=None
 try:
  for f,(k,path,original)in manifest.items():
   a=read(f-1) if f-1 in manifest and manifest[f-1][0]==k else None
   b=read(f)
   c=read(f+1) if f+1 in manifest and manifest[f+1][0]==k else None
   hot=run.go(f,a,b,c,k,temporal=opt.temporal)
   if opt.proof and (f in [1,19,26,49,86,143,309,464,496,578,660,756,814,940,991,1042,1093,1163,1255,1329,1396] or f in [opt.first,opt.last]):
    Image.fromarray(hot).save(D/'tests'/f'lab{f:04}.jpg',quality=96,subsampling=0)
   proc.stdin.write(hot.data)
   q=hot[::6,::6].astype('f')
   dt=0 if previous is None else float(np.abs(previous-q).mean())
   rows.append(dict(frame=f,shot=k,input=original['png_sha256'],mean=np.mean(q,axis=(0,1)).round(2).tolist(),
      crushed=round(float((q.max(2)<3).mean()),6),difference=round(dt,3)))
   previous=q
   if (f-opt.first+1)%12==0:print(f'Printed {f} · {time.monotonic()-started:.2f}s · RGB {rows[-1]["mean"][0]:.2f}',flush=True)
 finally:
  proc.stdin.close()
  code=proc.wait()
 if code:raise RuntimeError(code)
 # Decode both streams, scan every compressed frame. A quick sample is not
 # sufficient to verify duration or a completed trailer on a long render.
 audit=subprocess.check_output([ff,'-v','error','-xerror','-i',str(tmp),'-map','0:v:0','-vf','scale=24:10','-f','rawvideo','-pix_fmt','gray','pipe:1'])
 assert len(audit)==length*240,(len(audit),length)
 pcm=subprocess.check_output([ff,'-v','error','-xerror','-i',str(tmp),'-map','0:a:0','-ac','2','-f','s16le','pipe:1'])
 assert abs(len(pcm)//4-length*2000)<1025,(len(pcm)//4,length)
 tmp.replace(dst)
 log=D/'logs'/('finish_'+dst.stem+'.json')
 log.write_text(json.dumps(dict(first=opt.first,last=opt.last,fps=24,negative=[w,h],output=[w,h if opt.scope else tvh],
   title_sheet=opt.variant,clean=opt.clean,raw=opt.raw,temporal=opt.temporal,
   source={k:v['setup'] for k,v in shots.items()},hash=digest(dst),wav=digest(music),
   decoded_video_frames=len(audit)//240,decoded_audio_samples=len(pcm)//4,desired_audio_samples=length*2000,
   duration=time.monotonic()-started,frames=rows),indent=1,ensure_ascii=False))
 print('Verified',dst,len(audit)//240,'frames',len(pcm)//4,'decoded samples',flush=True)
def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--cut',default='rain');p.add_argument('--first',type=int,default=1);p.add_argument('--last',type=int,default=1440)
 p.add_argument('--scope',action='store_true');p.add_argument('--output',default='video/After the Shower.mp4')
 p.add_argument('--clean',action='store_true');p.add_argument('--raw',action='store_true');p.add_argument('--proof',action='store_true')
 p.add_argument('--no-fade',action='store_true');p.add_argument('--variant',type=int,default=4)
 p.add_argument('--speed',default='slow');p.add_argument('--threads',type=int,default=3);p.add_argument('--crf',type=float,default=14.5)
 p.add_argument('--temporal',type=float,default=1.);p.add_argument('--still',type=int,default=0);p.add_argument('--substitute',default='')
 opt=p.parse_args()
 if opt.still:
  f=opt.still;k=lookup(f)['id'];d=negative(opt.cut,k)
  if opt.substitute:
   b=picture(opt.substitute);a=c=None
  else:
   def at(i):return picture(d/f'{i:04d}.png')if(d/f'{i:04d}.png').exists()else None
   a,b,c=at(f-1),at(f),at(f+1)
  out=Print(opt.variant,opt.clean,opt.raw,opt.no_fade).go(f,a,b,c,temporal=opt.temporal)
  im=Image.fromarray(out);im.save(D/'tests'/f'frame{f:04d}_{opt.variant}.png')
 else:
  assert opt.first>=1 and opt.last<=1440 and opt.last>=opt.first
  if opt.first!=1 or opt.last!=1440:assert opt.output!='video/After the Shower.mp4'
  if opt.first==1 and opt.last==1440:captions()
  release(opt)
if __name__=='__main__':main()
