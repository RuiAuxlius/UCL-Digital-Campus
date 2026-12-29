"""Matched frame test across Metal and CPU denoiser, tiling and caches."""
from pathlib import Path
import json,sys,math
from PIL import Image
import numpy as np
def load(p):
 z=json.loads((p/'negative.json').read_text());return z['setup'],z.get('records',z.get('frames'))
def img(p,f):
 with Image.open(p/(f'{int(f):04}.png'))as k:return np.asarray(k,dtype=np.float32)
def compare(ref,take):
 a,r=load(ref);b,q=load(take)
 assert a['source']==b['source'] and (a['width'],a['height'])==(b['width'],b['height'])
 match=sorted(r.keys()&q.keys(),key=int);report=[]
 assert match
 for f in match:
  p=img(ref,f);o=img(take,f);d=p-o
  mse=float(np.mean(d*d));signal=float(np.std(d));avg=np.mean(d,axis=(0,1))
  def grid(v):return v[:v.shape[0]//8*8,:v.shape[1]//8*8].reshape(v.shape[0]//8,8,v.shape[1]//8,8,3).mean(axis=(1,3))
  def var(v):return grid(v*v)-grid(v)**2
  x,y=grid(p),grid(o)
  ssim=((2*x*y+6.5025)*(2*(grid(p*o)-x*y)+58.5225))/((x*x+y*y+6.5025)*(var(p)+var(o)+58.5225))
  report.append(dict(frame=int(f),psnr=round(10*math.log10(255**2/max(mse,1.e-12)),3),ssim=round(float(np.mean(ssim)),6),p01=round(float(np.quantile(ssim,.01)),6),
       mean_rgb=[round(float(k),5)for k in avg],p99=round(float(np.quantile(np.abs(d),.99)),3),peak=int(np.max(np.abs(d))),rms=round(math.sqrt(mse),4),
       reference_s=r[f].get('seconds',r[f].get('time')),test_s=q[f].get('seconds',q[f].get('time')),footprint=q[f].get('footprint_mb')))
  print(f,report[-1]['psnr'],report[-1]['ssim'],report[-1]['p99'],report[-1]['test_s'],report[-1]['footprint'])
 return dict(reference=a,test=b,frames=report)
if __name__=='__main__':
 result=compare(Path(sys.argv[1]),Path(sys.argv[2]))
 if len(sys.argv)>3:Path(sys.argv[3]).write_text(json.dumps(result,indent=1)+'\n')
