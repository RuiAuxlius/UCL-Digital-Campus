"""Offline edge and temporal residuals in the Open House motion tests.
Reference is a 5- or 7-exposure still rendered independently at each
corresponding stop, not a photograph or matching previous video frame.
"""
from pathlib import Path
from PIL import Image
from scipy.ndimage import gaussian_filter,sobel
import numpy as np,json,math,argparse,hashlib
D=Path(__file__).resolve().parents[2]
T=D/'tests/Rooms17'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_text())
def y(p):return np.array(Image.open(p).convert('RGB'),'f')@np.array([.2126,.7152,.0722],'f')
def grad(p):return np.hypot(sobel(p,0),sobel(p,1))*.125
def rms(p):return float(np.mean(p*p)**.5)
def ssim(x,y):
 def f(v):return gaussian_filter(v,sigma=1.27)
 a,b=f(x),f(y);ab=a*b
 u,v,c=f(x*x)-a*a,f(y*y)-b*b,f(x*y)-ab
 return float(np.mean(((2*ab+6.5025)*(2*c+58.5225))/((a*a+b*b+6.5025)*(u+v+58.5225))))
def review(dir,n,variants):
 records={k:read(dir/f'{n}-{k}.json')for k in ['still',*variants]}
 count=len(records['still']);assert all(len(v)==count for v in records.values())and count>2
 tests={k:[]for k in variants};previous={};prior=None
 for i in range(count):
  def pixels(layer):return y(dir/f'{n}-{layer}-{i:02d}.png')
  good=pixels('still');edge=grad(good)
  contours=edge>13.
  for k in variants:
   assert records[k][i]['eye']==records['still'][i]['eye']
   comp=pixels(k);res=comp-good
   if i>0:
    error=rms(res);energy=grad(comp);s=ssim(comp,good)
    rest=abs(good-prior)<3.5
    moving=abs(good-prior)>48.
    tests[k].append(dict(psnr=20*math.log10(255./error),ssim=s,rmse=error,
       still_motion=rms((res-previous[k])[rest]),motion=rms(res-previous[k]),
       edge_error=rms(res[contours]),thin=rms((energy-edge)[contours]),
       far_edge=rms(res[moving]) if moving.any()else 0.,edge_energy=float(energy[contours].mean()/edge[contours].mean()),
       large=float((np.abs(res)>48).mean()),time=records[k][i]['ms']))
   previous[k]=res
  prior=good
 out={k:{j:round(float(np.mean([v[j]for v in series])),6)for j in series[0].keys()}for k,series in tests.items()}
 for k,a in out.items():
  print(n,k,'psnr %.2f, ssim %.4f, change %.2f, quiet %.2f, edge %.2f, displ %.2f, contrast %.3f, ms %.0f'%(a['psnr'],a['ssim'],a['motion'],a['still_motion'],a['edge_error'],a['far_edge'],a['edge_energy'],a['time']))
 return dict(frames=count,size=list(good.shape[::-1]),summary=out,per_frame=tests)
def main():
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument('folder');ap.add_argument('--cameras',type=int,nargs='*');ap.add_argument('--draft',action='store_true')
 ap.add_argument('--check',action='store_true')
 args=ap.parse_args();dir=T/args.folder
 shots=args.cameras or sorted(int(x.name[:4])for x in dir.glob('*-still.json'))
 assert shots
 q={str(n):review(dir,n,['plain','timed'])for n in shots}
 better=lambda v,col:float(np.mean([k['summary'][v][col]for k in q.values()]))
 avg={}
 for metric in ('ssim','psnr','motion','still_motion','edge_error','far_edge','large','time'):
  a,b=[better(k,metric)for k in ('plain','timed')]
  avg[metric]=dict(before=a,after=b,delta_percent=round((b/a-1)*100,3)if a else None)
 print('Field average', {k:a['delta_percent']for k,a in avg.items()})
 src=(dir/'reproject.js'if args.draft else Path(__file__).parent/'echo.js')
 sources={p.name:sha(p)for num in shots for p in sorted(dir.glob(str(num)+'-*')) if p.suffix in ('.json','.png')}
 doc=dict(cameras=q,summary=avg,captures=sources,program=sha(src),test=sha(D/'tools/kinetic17.cjs'),script=sha(Path(__file__)))
 f=dir/'Metrics.json'
 if args.check:
  assert read(f)==doc
  assert not args.draft and avg['ssim']['delta_percent']>0 and avg['motion']['delta_percent']<0
 else:f.write_text(json.dumps(doc,ensure_ascii=False,indent=1)+'\n')
if __name__=='__main__':main()
