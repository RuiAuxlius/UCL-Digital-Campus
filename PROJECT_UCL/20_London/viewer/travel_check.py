"""Compare the same final camera (including moving glimpses) to a separate
eight-sample view with full visibility at twice the linear resolution.
The ground truth is a reference from the viewer, not an architectural survey.
Use three precalculated --pace queues. Report scores at native travel scale.
"""
from pathlib import Path
import numpy as np,sys,json
from PIL import Image
from scipy.ndimage import uniform_filter
D=Path(__file__).resolve().parents[1]
R=D/'tmp/Pace'
def plates(path,ref=False):
 im=Image.open(path).convert('RGB')
 if ref:im=im.resize((im.width//2,im.height//2),Image.Resampling.BOX)
 c=np.asarray(im,dtype='f4')
 return .299*c[:,:,0]+.587*c[:,:,1]+.114*c[:,:,2]
def metric(a,b):
 assert a.shape==b.shape
 def f(x):return uniform_filter(x,7,mode='reflect')
 A,B=f(a),f(b)
 v=f(a*a)-A*A
 w=f(b*b)-B*B
 t=f(a*b)-A*B
 ssim=((2*A*B+6.5025)*(2*t+58.5225))/((A*A+B*B+6.5025)*(v+w+58.5225))
 d=np.abs(a-b)
 return dict(mae=float(np.mean(d)),edge=float(np.mean(d[v>184.])),ssim=float(ssim[4:-4,4:-4].mean()),p99=float(np.percentile(d,99)),peak=float(np.max(d)))
def main(key,names):
 study=R/key;rows=json.loads((study/'jobs.json').read_text())
 report=dict(method='7x7 population SSIM on Y, native travel size. MAE, 99th percentile, max in 8-bit units. Edge support on reference Y variance >184.',ref=key,runs=names,views={})
 sets={n:{v['label']:v for v in json.loads((R/n/'jobs.json').read_text()) if 'png'in v}for n in names}
 for shot in rows:
  assert shot['snapshot'] and shot['frames']==8 and shot['exact']and not shot.get('step')
  m=shot['label'];a=plates(D/shot['png'],True)
  r={}
  for name in names:
   j=sets[name][m];assert j['exact'] and j['fixed']
   assert all(shot.get(k,0)==j.get(k,0)for k in ('view','route','weather'))
   if 'route'in shot:assert j['at']+(j['frames']-1)*j.get('step',0)==shot['at']
   b=plates(D/j['png'])
   r[name]={k:round(v,6)for k,v in metric(a,b).items()}
  print(m,*['%.3f %.3f %.4f %.2f'%(v['mae'],v['edge'],v['ssim'],v['p99'])for v in r.values()],flush=True)
  report['views'][m]=r
 (D/'logs'/('travel_'+names[-1]+'.json')).write_text(json.dumps(report,indent=1)+'\n')
if __name__=='__main__':main(sys.argv[1],sys.argv[2:])
