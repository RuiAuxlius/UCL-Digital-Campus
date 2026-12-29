"""Motion detail verification using a half pixel per frame pan of one view.
The reference for each frame comes from a high-resolution render taken at the
same time code. Require integer offsets in 2x coordinates, and crop to overlap.
"""
from travel_check import D,R,plates
from pathlib import Path
import json,sys
import numpy as np
def test(reference,labels):
 data=dict(description='Fixed-time 2x8 samples per reference pixel. Native output, centred overlap, luma in [0,255]. Pair error and differential error vs high-resolution trajectory. Edge magnitude is mean absolute finite difference.',reference=reference,versions={})
 templates={j['label']:j for j in json.loads((R/reference/'jobs.json').read_text())}
 for folder in labels:
  report={}
  for j in json.loads((R/folder/'jobs.json').read_text()):
   if not j.get('sequence'):continue
   label=j['label'];control=templates[label]
   assert all(j.get(n,0)==control.get(n,0)for n in ('route','view','weather','at'))
   assert not j.get('step')and j['exact']and j['fixed']and control['snapshot']
   full=plates(D/control['png']);h,w=full.shape
   assert h%2==w%2==0 and j['frames']>=6
   dx=2*j.get('panX',0);dy=2*j.get('panY',0)
   assert int(dx)==dx and int(dy)==dy and (dx or dy)
   b=2*(5+int(max(abs(dx),abs(dy))*j['frames']/2))
   def eng(u):
    return float(np.abs(np.diff(u,axis=0)).mean()+np.abs(np.diff(u,axis=1)).mean())
   t=[];old=None
   for i in range(j['frames']):
    src=plates(D/(j['sequence']+'-%03d.png'%i))
    assert src.shape==(h//2,w//2)
    pic=src[b//2:-b//2,b//2:-b//2]
    y,x=int(i*dy),int(i*dx)
    truth=full[b-y:h-b-y,b-x:w-b-x].reshape(pic.shape[0],2,pic.shape[1],2).mean(axis=(1,3))
    err=pic-truth
    if i>=3:
     change=err-old
     t.append([float(np.abs(err).mean()),float(np.abs(change).mean()),
        float(np.sqrt((change**2).mean())),float(np.percentile(np.abs(change),99)),
        eng(pic)/eng(truth)])
    old=err
   q=dict(zip(('meanError','motionError','motionRMS','motionP99','contrastRatio'),np.mean(t,axis=0).round(5).tolist()))
   report[label]=dict(dx=dx/2,dy=dy/2,count=len(t),results=q)
   print(folder,label,*q.values(),flush=True)
  assert report
  data['versions'][folder]=report
 (D/'logs'/('pan_'+labels[-1]+'.json')).write_text(json.dumps(data,indent=1)+'\n')
if __name__=='__main__':test(sys.argv[1],sys.argv[2:])
