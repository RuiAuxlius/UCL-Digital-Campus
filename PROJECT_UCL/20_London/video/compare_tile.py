"""Check two Cycles exposures of one shot and report the join at each tile boundary.
Run inside 20_London. The unmodified comparison never overwrites either set of frames.
"""
from pathlib import Path
from PIL import Image
from hashlib import file_digest
import argparse,json,numpy as np
D=Path(__file__).resolve().parents[1]
def one(folder,m,n):
 p=folder/('%04d.png'%n)
 with p.open('rb')as f:assert file_digest(f,'sha256').hexdigest()==m['records'][str(n)]['sha256']
 with Image.open(p)as im:
  assert im.size==(m['setup']['width'],m['setup']['height'])
  return np.asarray(im,dtype=np.float32)[:,:,:3]
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument('n',type=int);ap.add_argument('base');ap.add_argument('compare')
 ap.add_argument('--tile',default=960,type=int)
 a=ap.parse_args()
 dirs=[D/'tmp/cut'/k for k in (a.base,a.compare)]
 m=[json.loads((d/'negative.json').read_bytes())for d in dirs]
 assert m[0]['setup']==m[1]['setup']
 x,y=[one(d,r,a.n)for d,r in zip(dirs,m)]
 h,w=x.shape[:2]
 dif=np.abs(x-y);ms=float((dif**2).mean())
 def describe(value):
  return dict(mae=float(value.mean()),p99=float(np.percentile(value,99)),top=int(value.max()))
 areas={}
 for k in range(a.tile,w,a.tile):
  areas['x'+str(k)]=describe(dif[:,k-1:k+1])
 for k in range(a.tile,h,a.tile):
  areas['y'+str(k)]=describe(dif[k-1:k+1,:])
 q=dict(frame=a.n,reference=a.base,variant=a.compare,tile=a.tile,full=describe(dif),boundaries=areas,
        psnr_db=round(float(10*np.log10(255.**2/ms)),3) if ms else None,
        exact=bool(np.array_equal(x,y)))
 p=D/'logs'/('join_'+a.compare+'.json');p.write_text(json.dumps(q,indent=1)+'\n')
 print(q)
if __name__=='__main__':main()
