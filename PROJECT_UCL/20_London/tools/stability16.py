"""Frame-pair screening of the C8 film. No pixels are rewritten.
The grey level, variation within quiet fields and edge occupancy are direct
pixel measurements. Displacement estimates are only a viewing aid. A changing
shadow, focus pull or reflected ray can also contribute to the differences.
"""
import sys,argparse,math
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from letterpress16 import T,D,sha,L,F,read,save
def measure(paths,quiet=2.3):
 y=[]
 for p in paths:
  with Image.open(p)as f:
   im=f.convert('L')
   assert im.size==(2048,858)
   y.append(np.asarray(im,dtype='f')[5:-5])
 qa,qb=(x.reshape(53,16,128,16).transpose(0,2,1,3)for x in y)
 mean=qa.mean((2,3))
 ok=(qa.std((2,3))<quiet)&(qb.std((2,3))<quiet)&(mean>13)&(mean<234)
 dif=(qb-qa)[ok];mu=np.abs(dif.mean((1,2)))
 edge=np.abs(np.diff(y[0],axis=1))
 e=qa[:,:,:,1:]-qa[:,:,:,:-1]
 et=(np.abs(e)>15).sum((2,3))
 def summary(arr):
  return np.round(np.percentile(arr,[50,90,95,99]),3).tolist()
 xy=np.unravel_index(int(et.argmax()),et.shape)
 assert len(mu)>50,len(mu)
 return dict(active=int(ok.sum()),step=summary(mu),
     local=summary(dif.std((1,2))),edges=int((edge>15).sum()),
     luma=[round(float(x.mean()),4)for x in y],peak=[int(x*16)for x in xy[::-1]])
def report(o):
 all=[];src=T/'cycles'/o.mode
 for j in sorted(o.shots):
  sets=[]
  site=src/f'{j:02d}'
  for frame in o.frames:
   pics=[site/f'F{k:03d}.png'for k in(frame,frame+1)]
   if o.live and not allFiles(pics):continue
   pair=measure(pics);pair.update(frame=frame,images=[sha(s)for s in pics])
   states=[read(p.with_suffix('.json'))['state']for p in pics]
   for i,(s,p)in enumerate(zip(states,pics)):
    assert s['shot']==j and s['frame']==frame+i and s['dimensions']==[2048,858]
    assert read(p.with_suffix('.json'))['sha256']==pair['images'][i]
   pair.update(spp=states[0]['spp']);sets.append(pair)
   print(j,frame,'spp',pair['spp'],pair['active'],'blocks. 50/90/95/99  mean Δ',pair['step'],'σ',pair['local'],'peak',pair['peak'],flush=True)
  all.append(dict(shot=j,pairs=sets))
 if o.live:return
 assert all and sum(len(s['pairs'])for s in all)==len(o.shots)*len(o.frames)
 if len(o.shots)==8:
  save(L/('Stability-'+o.mode+'.json'),dict(mode=o.mode,script=sha(Path(__file__)),pairs=all),o.check)
def allFiles(pics):return all(p.is_file()and p.with_suffix('.json').is_file()for p in pics)
if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('--shots',nargs='+',type=int,default=range(1,9))
 p.add_argument('--frames',nargs='+',type=int,default=[36])
 p.add_argument('--mode',choices=['pilot','print','motion'],default='pilot')
 p.add_argument('--check',action='store_true');p.add_argument('--live',action='store_true')
 report(p.parse_args())
