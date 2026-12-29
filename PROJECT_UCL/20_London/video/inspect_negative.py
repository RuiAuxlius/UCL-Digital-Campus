"""Examine the actual pre-grade PNG sequence, without drawing over the originals.
Use --partial to inspect exposed frames mid-take. The hash check is mandatory.
A cut is never flagged as a jump. Anomaly scores prompt manual inspection.
"""
import numpy as np,json,sys,os,hashlib,argparse,time
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
D=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(D))
import reel
def sha(path):
 with open(path,'rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def frame(f,p,row,prior,size=(1920,816)):
 assert p.is_file() and sha(p)==row['png_sha256'],f
 with Image.open(p)as im:
  assert im.size==size and im.mode=='RGB',(p,im.size,im.mode)
  im.load();grey=im.convert('L')
  hist=np.array(grey.histogram());n=hist.sum();cum=hist.cumsum()/n
  p05,p50,p95=np.searchsorted(cum,(.05,.50,.95))
  sm=grey.reduce(max(1,round(size[0]/480)))
  q=np.array(sm,'i2')
  thumb=im.resize((460,196),Image.Resampling.LANCZOS)
 dark=np.asarray(sm)<=2
 edge=float((np.mean(np.abs(np.diff(q,axis=0)))+np.mean(np.abs(np.diff(q,axis=1))))*.5)
 if prior is None:change=jump=0.;black=0.
 else:
  delta=np.abs(q-prior)
  change=float(delta.mean())
  jump=float(delta.reshape(17,12,40,12).mean((1,3)).max())
  black=float(np.mean(dark&(prior>16)))
 values=dict(frame=f,median=int(p50),shadow=int(p05),highlight=int(p95),crush=float(cum[2]),flare=float(1-cum[-3]),edge=edge,mean=float(q.mean()),difference=change,patch=jump,drop=black)
 return {k:round(v,6)for k,v in values.items()},q,thumb
def outliers(a):
 notes=[]
 data=np.array([[r[k]for k in ('difference','edge','mean','crush','patch','drop')]for r in a],float)
 for i,t in enumerate(data):
  if i==0:continue
  p=data[i-1];s=int(a[i]['frame'])
  src=data[max(1,i-5):i+6];m=np.median(src,axis=0)
  if abs(t[2]-p[2])>4.:notes.append((s,'exposure'))
  if t[0]>m[0]*2.3+1.5:notes.append((s,'jump'))
  if t[0]==0.:notes.append((s,'repeated'))
  if abs(t[3]-p[3])>.0016 or t[5]>.0008:notes.append((s,'dark area'))
  if t[4]>max(m[4]*1.7+15,56):notes.append((s,'local discontinuity'))
  if t[1]<.68*m[1]or t[1]>1.42*m[1]:notes.append((s,'texture change'))
 return notes
def inspect(cut,shot,partial=False,save=True):
 root=D/'tmp'/'cut'/cut/f'{shot:02}'
 r=json.loads((root/'negative.json').read_text())
 plan=reel.EDL[shot-1];config=r['setup']
 assert config['shot']==shot and config['first']==plan['first']and config['last']==plan['last']
 times=sorted(int(k)for k in r['frames'])
 if not times:raise ValueError('No frames yet')
 assert times==list(range(times[0],times[-1]+1))
 if not partial:assert times[0]==config['first']and times[-1]==config['last']
 stamps=np.unique(np.array(np.linspace(times[0],times[-1],9)).round().astype(int))
 paper=Image.new('RGB',(1412,716),'#10181d')
 draw=ImageDraw.Draw(paper)
 def face(size,label='Arial'):
  p=Path('/System/Library/Fonts/Supplemental')/(label+'.ttf')
  return ImageFont.truetype(str(p),size)if p.exists() else ImageFont.load_default(size=size)
 draw.text((8,9),f"{shot:02d}    {config['title'].upper()}",font=face(22,'Arial Bold'),fill='#f0ece0')
 draw.text((1400,15),f"{config['source']}      {len(times)} frames      {config['samples']} spp      24 fps      RAW CAMERA     /    NO TITLE",font=face(14),fill='#c0c9c8',anchor='rt')
 prev=None;rows=[];j=0
 for f in times:
  v,prev,thumb=frame(f,root/f'{f:04}.png',r['frames'][str(f)],prev,(config['width'],config['height']))
  rows.append(v)
  if f in stamps:
   x=8+(j%3)*468;y=43+222*(j//3)
   paper.paste(thumb,(x,y))
   text=f"F{f:04}      ·      {100*v['crush']:.3f}% black      ·      {v['mean']:.1f} mean      ·      {v['difference']:.2f} MAD"
   draw.text((x+1,y+199),text,font=face(13),fill='#b6caca');j+=1
 flags=outliers(rows)
 f=lambda k:[r[k]for r in rows]
 print('%02d'%shot,len(times),'MAD',round(max(f('difference')),3),'max crushed',round(100*max(f('crush')),3),'%','near black onset',round(100*max(f('drop')),3),'%','inspect',flags[:24],flush=True)
 report=dict(shot=shot,source=config['sha256'],period=config['period'],frames=len(times),first=times[0],last=times[-1],flags=flags,notes='full RGB digest and histogram, block motion on 480 by 204 luma',samples=rows)
 if save:
  d=D/'proofs'/'film';d.mkdir(parents=True,exist_ok=True)
  tag=('partial_'if partial else 'negative_')+cut+'_%02d'%shot
  paper.save(d/(tag+'.jpg'),quality=95,subsampling=0)
  (D/'logs'/(tag+'.json')).write_text(json.dumps(report,ensure_ascii=False,indent=1))
 return report
if __name__=='__main__':
 opt=argparse.ArgumentParser();opt.add_argument('shots',type=int,nargs='+')
 opt.add_argument('--partial',action='store_true');opt.add_argument('--cut',default='rain')
 a=opt.parse_args()
 for shot in a.shots:inspect(a.cut,shot,a.partial)

