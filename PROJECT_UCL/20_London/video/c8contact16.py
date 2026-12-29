"""Compare every encoded frame against its corresponding 16-bit exposure.
Never compare the two encodes against each other. Re-render captions into
the small reference with the same original timing and letter spacing.
"""
from c8film16 import *
import re
LOG=L/'Contact.json'
def stats(files,i):
 w,h=SIZES[i];p=[OUT,MOBILE][i]
 tags=[f'C8-{w}-SSIM.txt',f'C8-{w}-PSNR.txt']
 args=[*BEG,'-f','image2pipe','-framerate','24','-c:v','png','-threads','2','-i','pipe:0',
   '-threads','2','-i',p,'-filter_complex_threads','2','-filter_complex',
   f'[0:v]{grade((w,h),i==1)},settb=1/24,setpts=N,split=2[a][b];'
   f'[1:v]settb=1/24,setpts=N,split=2[c][d];[c][a]ssim=stats_file={tags[0]}[y];'
   f'[d][b]psnr=stats_file={tags[1]}[z]','-map','[y]','-map','[z]','-an','-sn','-fps_mode','passthrough','-f','null','-']
 with sp.Popen(args,stdin=sp.PIPE,cwd=T)as q:
  try:
   for k,path in enumerate(files):
    if k%PART==0:wait_for_view()
    with path.open('rb')as f:shutil.copyfileobj(f,q.stdin)
  finally:
   q.stdin.close();assert q.wait()==0
 def get(i,k):
  rows=(T/tags[i]).read_text().splitlines()
  m=[float(re.search(r'(?:^| )'+k+':([0-9.]+)',s)[1])for s in rows]
  assert len(m)==len(files)==N and [int(c.split(':')[1].split()[0])for c in rows]==list(range(1,N+1))
  return np.array(m).reshape(8,72)
 y,full,db=get(0,'Y'),get(0,'All'),get(1,'psnr_y')
 def result(a,b,d):
  return dict(n=int(a.size),mean=round(float(b.mean()),6),median=round(float(np.median(b)),6),low=round(float(np.min(b)),6),
   weak=int(np.argmin(b))+1,db=round(float(np.median(d)),3),minimum_db=round(float(d.min()),3),minimum_y=round(float(a.min()),6))
 summary=result(y,full,db)
 shots=[result(*r)for r in zip(y,full,db)]
 print(w,summary,flush=True)
 for j,x in enumerate(shots,1):print(j,x['weak'],x['low'],x['minimum_db'],flush=True)
 assert y.min()>.948 and full.min()>.956 and db.min()>34. and np.median(full)>.978,summary
 return dict(summary=summary,width=w,film=sha(p),shots=shots,ssim=sha(T/tags[0]),psnr=sha(T/tags[1]))
def print_card(files,i,measures,check):
 # Exact decoded frame at the lowest SSIM for each shot. No Lanczos overshoot
 # or zoom is baked into the native comparison crop.
 p=[OUT,MOBILE][i];w,h=SIZES[i]
 folder=D/'proofs/Halls/C8';folder.mkdir(exist_ok=True,parents=True)
 book=Image.new('RGB',(2*746,4*352),'#170f11')
 from PIL import ImageFont,ImageDraw
 font=ImageFont.truetype(str(D/'data/type/DM_Sans.ttf'),16)
 draw=ImageDraw.Draw(book);items=[]
 for j,row in enumerate(measures['shots']):
  k=72*j+row['weak']-1
  src=files[k]
  key=['-filter_threads','1','-frames:v','1','-threads','1','-pix_fmt','rgb24','-f','rawvideo','pipe:1']
  conv='scale=in_color_matrix=bt709:in_range=limited:out_range=full,format=rgb24'
  tag=f'1/24,setpts={k},'
  pre=sp.check_output([*BEG,'-threads','1','-framerate','24','-i',src,'-vf','settb='+tag+grade(SIZES[i],bool(i))+',setpts=0,'+conv,*key],cwd=T)
  post=sp.check_output([*BEG,'-threads','2','-ss',str(3*j),'-i',p,'-vf',f'select=eq(n\\,{k-72*j}),setpts=0,'+conv,*key])
  assert len(pre)==len(post)==w*h*3
  a,b=[Image.frombytes('RGB',(w,h),r)for r in [pre,post]]
  # Contact sheet crops pick an edge-rich field, avoiding letterbox or titles.
  y=np.asarray(a.convert('L'),dtype='f')
  def energy(x,y0):
   patch=y[y0:y0+282,x:x+360]
   return float(np.abs(np.diff(patch,axis=1)).mean()+np.abs(np.diff(patch,axis=0)).mean())
  strength,x,v=max((energy(x0,q),x0,q)for q in range(60,h-300,83)for x0 in range(86,w-379,122))
  box=x,v,x+360,v+282;bx=(j%2)*746+6;by=j//2*352
  ra=a.crop(box);rb=b.crop(box)
  mae=float(np.abs(np.asarray(ra,dtype='f')-np.asarray(rb,dtype='f')).mean())
  assert mae<8.,(j,mae)
  items.append(dict(frame=k+1,box=box,energy=round(strength,4),mae=round(mae,4)))
  book.paste(ra,(bx,by+44));book.paste(rb,(bx+363,by+44))
  draw.text((bx,by+13),f'{j+1:02d}    /    {SET[j+1]}    ·    F{k+1:03d}',font=font,fill='#ffe9d2')
  draw.text((bx+363,by+13),f"H.264    ·    {row['low']:.4f} SSIM    ·    {row['minimum_db']:.1f} dB min",font=font,fill='#f3ad8c')
 buf=io.BytesIO();book.save(buf,'PNG');sheet=folder/f'C8 Review {w}.png'
 if check:assert sheet.read_bytes()==buf.getvalue()
 else:sheet.write_bytes(buf.getvalue())
 return dict(name=sheet.name,sha256=sha(sheet),crops=items)
def run(o):
 files,receipt=plates();d=read(REC)
 for k,v in receipt.items():assert d[k]==v
 prepare()
 result=[]
 for i,row in enumerate(d['video']):
  item=stats(files,i)
  assert item['film']==row['sha256']
  item['contact']=print_card(files,i,item,o.check)
  result.append(item)
 save(LOG,dict(exports=sha(REC),data=result,code=sha(Path(__file__))),o.check)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--check',action='store_true')
 run(p.parse_args())
