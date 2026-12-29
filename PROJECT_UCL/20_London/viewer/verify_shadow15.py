"""Check the swept gate shadow overlay against complete rerasterisation.
All pixels, both approach directions, partly open leaves and different skies.
"""
from pathlib import Path
import subprocess as sp,sys,time,hashlib,json
import numpy as np
from PIL import Image
from statistics import median
D=Path(__file__).resolve().parents[1]
B=D/'viewer/build';DATA=B/'UCL_015/bloomsbury'
out=D/'tests/HingeProof15';out.mkdir(exist_ok=True)
def read(p):return json.loads(p.read_text())
def digest(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def proof(preview):
 app=B/('London015'if preview else 'London');shader=B/('london015.metal' if preview else 'london.metal')
 meta=read(DATA/'inside.json')
 assert meta['sha256']==read(D/'logs/UCL_015.json')['sha256']
 base=[]
 for k,w in [(2400,0),(2403,1),(2405,2),(2460,1),(2463,3),(2464,0)]:
  for pose in [1.,.468,.0,.722]:
   base.append(dict(id=k,weather=w,seconds=43.197,gate=pose if k<2450 else 1.,iron=pose if k>2450 else 1.,baked=False))
 tasks=[];records=[];changed=[];first=0
 for ref in [True,False]:
  for i,v in enumerate(base):
   tasks.append(dict(**v,fullGateShadow=ref,path=str(out/('%d_%02d.png'%(int(ref),i)))))
 (out/'jobs.json').write_text(json.dumps(tasks))
 with (out/'run.log').open('wb')as f:sp.run([app,'--job',DATA,shader,'1280',out/'jobs.json'],stderr=f,check=True)
 for i,v in enumerate(base):
  def get(k):
   with Image.open(out/('%d_%02d.png'%(k,i)))as im:return np.asarray(im.convert('RGB'),dtype=np.int16)
  ref=get(1);opt=get(0)
  assert ref.shape==opt.shape==(720,1280,3)
  err=np.abs(opt-ref).max(axis=2)
  if i%4==0:first=opt
  elif i%4==2:changed.append(int(np.sum(np.max(np.abs(first-opt),axis=2)>12)))
  records.append(dict(**v,max_error=int(err.max()),changed=int((err>0).sum()),above_one=int((err>1).sum())))
 result=dict(scene=meta['sha256'],renderer=digest(app),shader=digest(shader),checks=records,pixels=len(base)*1280*720,
      max_error=max(q['max_error']for q in records),changed=sum(q['changed']for q in records),pose_difference=changed)
 print('Shadow comparison',result['pixels'],result['changed'],result['max_error'],changed)
 (D/'logs'/('HingeTrial15.json' if preview else 'HingeProof15.json')).write_text(json.dumps(result,indent=1))
 assert result['max_error']<=1 and min(changed)>125
if __name__=='__main__':proof('--preview'in sys.argv)
