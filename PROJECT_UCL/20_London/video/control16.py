"""Compare independently rendered reference plates and the final H.264 stream.
8x8 luma SSIM is a non-overlapping block statistic, not VMAF. Comparison
is performed in limited-range YUV420 after the actual grading and title pass.
No image registration, rescaling, blur, sharpen or post-decode correction.
"""
from pathlib import Path
import os,sys,subprocess as sp,tempfile,hashlib,json,math,argparse
os.environ['UCL_HALLS16']='1'
import numpy as np
import lecture_cameras15 as A
from lecture_cameras15 import J,W,L,PART
import lectures15 as Q
from lectures15 import FF,typeface as typ
BOOK=L/'Control16.json'
STILLS=[6011,6014,6015,6021,6022,6025,6034,6037,6046,6051,6057,6063,6065,6075,
        6076,6085,6086,6091,6092,6093,6094,6103,6115,6121,6124,6125,6126,6127]
WIDTH=3840;HEIGHT=2160
def yuv(args,filter,folder):
 cmd=[FF,'-nostdin','-v','error','-xerror','-threads','2',*args,
   '-an','-sn','-dn','-filter_threads','1','-vf',filter,
   '-frames:v','1','-fps_mode','passthrough','-threads','1','-pix_fmt','yuv420p','-f','rawvideo','pipe:1']
 pix=sp.check_output(cmd,cwd=folder,timeout=91)
 assert len(pix)==WIDTH*HEIGHT*3//2,(len(pix),args)
 return np.frombuffer(pix,dtype='u1').reshape(-1,WIDTH)
def source(png,folder,section,r,tick,b):
 filters=typ.filters(section,still=r['shot']).split(',fade=')[0]
 assert 14<=tick<538 if section in (1,12) else True
 vf='format=rgba,'+b['colour']+f',settb=expr=1/24,setpts={tick},'+filters+',setpts=0'
 return yuv(['-framerate','24','-i',str(png)],vf,folder)
def decode(movie,zero):
 t=zero/24
 return yuv(['-ss','%.8f'%max(0,t-1.0),'-copyts','-i',str(movie)],
          f"select='lt(abs(t-{t:.10f}),0.0001)',setpts=PTS-STARTPTS",movie.parent)
def metrics(x,y):
 # Compare one strip at a time. Pixel pairs are unsigned limited range
 # BT.709, held in 8-bit containers. Report PSNR relative to peak 255.
 sq=absum=ssim=dark=bright=edges=higherr=0
 hist=np.zeros(256,dtype='i8')
 peak=255.;c1=(.01*peak)**2;c2=(.03*peak)**2
 for start in range(0,HEIGHT,96):
  stop=min(HEIGHT,start+96)
  a=x[start:stop].astype('f');b=y[start:stop].astype('f')
  d=np.abs(a-b)
  dark+=int(np.count_nonzero(b<=17));bright+=int(np.count_nonzero(b>=234))
  sq+=float(np.sum(d*d,dtype='f8'));absum+=float(d.sum(dtype='f8'))
  hist+=np.bincount(d.astype('u1').ravel(),minlength=256)
  mask=(np.abs(a[:,2:]-a[:,:-2])>=28)|(np.abs(a[:,2:]-a[:,1:-1])>=23)
  edges+=int(np.count_nonzero(mask));higherr+=float(d[:,1:-1][mask].sum(dtype='f8'))
  a=a.reshape(-1,8,WIDTH//8,8);b=b.reshape(a.shape)
  def avg(v):return v.mean(axis=(1,3),dtype='f8')
  u=avg(a);v=avg(b)
  s=(2*u*v+c1)*(2*(avg(a*b)-u*v)+c2)
  s/=(u*u+v*v+c1)*(avg(a*a)+avg(b*b)-u*u-v*v+c2)
  ssim+=float(s.sum())
 n=WIDTH*HEIGHT
 assert hist.sum()==n
 chroma=float(np.abs(x[HEIGHT:].astype('i2')-y[HEIGHT:]).mean())
 return dict(y_psnr_dB=round(10*math.log10(255**2*n/max(sq,1)),3),
    y_ssim8=round(ssim*64/n,7),y_mae=round(absum/n,4),chroma_mae=round(chroma,4),
    edge_pixels=edges,edge_mae=round(higherr/max(edges,1),4),near_black_pct=round(100*dark/n,3),
    near_white_pct=round(100*bright/n,3),absolute_p99=int(np.searchsorted(np.cumsum(hist),n*.99)))
def audit(root,seq,check=False,previous=False):
 partial=bool(seq)
 base=root/'compare3840';index=J.load(base/'frames.json')
 book={};rows=[]
 if not partial:
  edit=A.ready();movie=Q.FEATURE;feature=J.load(Q.REPORT)
  assert J.sha(movie)==feature['sha256'] and feature['edit']==J.sha(A.RECORD)
  assert feature['reshot']==list(range(1,13))
  assert J.load(L/'LectureCompare3840.json')['comparison']==J.sha(base/'frames.json')
  book=dict(edit=feature['edit'],movie=feature['sha256'],index=J.sha(base/'frames.json'),
      defines='Native 3840 × 2160, 8-bit limited-range BT.709, PSNR peak 255, SSIM non-overlapping 8×8 luma blocks. Raw render after matching colour, grade and title versus time-stamped H.264 decode.')
 for k in STILLS:
  entry=index[str(k)];r=entry['optical']['lens'];i=A.key(r)
  if partial and i not in seq:continue
  offset=round((r['end']-1)*.5);tick=(r['first']-1)%PART+offset
  assert r['shot']==k and (r['taps']==8 or previous and r['taps']==4) and entry['width']==WIDTH
  folder=root/'print/3840'/str(i);rec=J.load(folder/'picture.json');b=rec['binding']
  assert b['part']==i and b['title']==J.sha(folder/'cards.ass')
  assert b['grade']==typ.filters(i,True) and b['sources'][A.stage(i).name]==entry['optical']['source']
  assert b['sources']['engine']==entry['optical']['binary']
  ix=next(j for j,p in enumerate(rec['measurements'])if p['shot']==k)
  name=b['binaries'][ix]
  path=lambda eg:f'{eg}-{k}-{offset+1:03d}.png'
  fname=path(name);png=base/fname
  # PNGs from an alternate path are used only for a bit-identical pair.
  if not png.exists():png=base/path('London')
  if previous and not png.exists():continue
  if previous and entry['images'][fname]!=J.sha(png):continue
  assert entry['images'][fname]==J.sha(png),fname
  zero=r['first']-1+offset
  if partial:movie=folder/'part3840.mp4'
  else:
   assert r==next(q for q in edit['items']if q['shot']==k)
   assert feature['parts'][i-1]['record']==J.sha(folder/'picture.json')
  ref=source(png,folder,i,r,tick,b)
  ptr=decode(movie,tick if partial else zero)
  measure=metrics(ref,ptr)
  print(k,zero+1,measure['y_psnr_dB'],measure['y_ssim8'],measure['edge_mae'],measure['near_black_pct'],measure['near_white_pct'],flush=True)
  rows.append(dict(shot=k,frame=zero+1,chapter=i,tick=tick,path=name,png=entry['images'][fname],
     uncompressed=hashlib.sha256(ref).hexdigest(),decoded=hashlib.sha256(ptr).hexdigest(),**measure))
  del ptr,ref
 assert rows
 alert=[s['shot']for s in rows if s['y_ssim8']<.945 or s['y_psnr_dB']<32. or s['edge_mae']>7]
 print(len(rows),'comparisons. Inspect',alert,flush=True)
 if not partial:
  assert len(rows)==len(STILLS) and {s['chapter'] for s in rows}==set(range(1,13))
  book.update(rows=rows,inspect=alert)
  if not check:J.save(BOOK,book)
  assert J.load(BOOK)==book
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--chapters',nargs='+',type=int)
 p.add_argument('--check',action='store_true');p.add_argument('--previous',action='store_true')
 opt=p.parse_args();assert not opt.previous or opt.chapters
 audit(W.with_name('Lectures')if opt.previous else W,opt.chapters,opt.check,opt.previous)
