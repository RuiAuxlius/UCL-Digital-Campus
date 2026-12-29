"""Check for lighting jumps at the top of the Portico stairs on route 116.
Use --compare-trial after building the trial beside the previous production
binary. A normal run checks only the current production renderer.
"""
from pathlib import Path
import argparse,json,subprocess,hashlib
import numpy as np
from PIL import Image,ImageDraw
P=Path(__file__).resolve().parent
B=P/'build'
A=B/'bloomsbury'
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def check(out,trial,w):
 key='test'if trial else 'release'
 exe=B/('LondonTrial' if trial else 'London')
 shader=B/('londonTrial.metal'if trial else 'london.metal')
 h=w*9//16
 spans=[[1642,1690],[1825,1862],[2212,2246]]
 views=[dict(first=a,last=b,id=116,weather=0,ev=0.)for a,b in spans]
 result=dict(width=w,height=h,exe=digest(exe),shader=digest(shader),track=digest(A/'route_116.ucl'),spans=spans)
 cols=[]
 job=out/'job.json'
 job.write_text(json.dumps(views,indent=2))
 result['frames']=[]
 with (out/(key+'.log')).open('wb') as log:
  with subprocess.Popen([exe,'--job',A,shader,str(w),job],stderr=log,stdout=subprocess.PIPE)as cli:
   for a,b in spans:
    prev=None
    for i in range(a,b+1):
     raw=cli.stdout.read(w*h*4)
     assert len(raw)==w*h*4,(i,len(raw))
     image=np.frombuffer(raw,'u1').reshape(h,w,4)[:,:,:3]
     if i in (1671,1672,1684,1850,2233):cols.append((i,Image.fromarray(image)))
     y=image.astype('f')@np.array([.2126,.7152,.0722],dtype='f')
     record=dict(f=i,mean=round(float(y.mean()),4),near=round(float(y[h*4//5:,w//5:w*4//5].mean()),4))
     if prev is not None:
      d=y-prev
      record.update(jump=round(float(abs(d.mean())),4),mad=round(float(np.abs(d).mean()),4))
     prev=y
     result['frames'].append(record)
   assert not cli.stdout.read(1)and cli.wait()==0
 changed=[f for f in result['frames'] if 'jump'in f]
 result['worst']=max(changed,key=lambda x:x['jump'])
 result['seam']=next(f for f in changed if f['f']==1672)
 result['bounds']=[max((c for c in changed if a<=c['f']<=b),key=lambda c:c['jump'])for a,b in spans]
 result['ok']=result['seam']['jump']<1.25 and result['worst']['jump']<4.
 print(key,result['bounds'],result['ok'],flush=True)
 (out/(key+'.json')).write_text(json.dumps(result,indent=1))
 return cols,result
def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--compare-trial',action='store_true')
 p.add_argument('--width',type=int,default=640)
 p.add_argument('--out',type=Path,default=P.parent/'tests/Plate')
 a=p.parse_args()
 folder=a.out
 folder.mkdir(parents=True,exist_ok=True)
 assert 320<=a.width<=1920 and a.width%32==0
 labels=[False,True] if a.compare_trial else [False]
 album=Image.new('RGB',(360*5,231*len(labels)),(26,28,29))
 for n,key in enumerate(labels):
  rows,res=check(folder,key,a.width)
  for j,(k,im) in enumerate(rows):
   album.paste(im.resize((356,200),Image.Resampling.LANCZOS),(360*j,231*n))
   tag='trial'if key else 'release'
   t=next(v for v in res['frames']if v['f']==k)
   ImageDraw.Draw(album).text((360*j+4,231*n+206),f"{tag}  /  {k}    local pavement {t['near']:5.1f}    jump {t['jump']:.2f}")
 album.save(folder/'check.jpg',quality=94,subsampling=0)
 if not res['ok']:raise SystemExit(1)
if __name__=='__main__':main()
