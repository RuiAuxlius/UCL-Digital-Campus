"""Compare the optional full-detail offline renderer with the archive path."""
import sys,subprocess as sp,numpy as np,math,json,re,os
portrait='--portrait'in sys.argv
if portrait:
 import refrain as A
 sys.argv.remove('--portrait')
 count=A.COUNT*5
 samples=(2,8,11,13,18,27,32,38,43,46,53,58,67,73,81,88)
 edition=15
elif '--passage' in sys.argv:
 import passage as A
 sys.argv.remove('--passage')
 count=A.COUNT*5
 samples=(2,8,17,26,32,43,48,61,68,73,79,95,101,114,122,128)
 edition=15
else:
 import arrival as A
 count=75
 samples=(1,12,23,27,36,43,46,54,59,62,68,73)
 edition=14
from PIL import Image
from pathlib import Path
def test(width,full=False):
 rows,legs=A.sources()
 base=A.W/'scout'
 if width==640 and not (base/'select.json').is_file():
  A.scout(legs,width)
 jobs=A.read(base/'select.json')
 assert len(jobs)==count
 if edition==15:
  assert A.read(base/'edit.json')==A.read(A.STAGE/'edit.json'), 'Reshoot the 640 scout first'
  assert A.read(base/'stamp.json')==A.scout_stamp(640), 'Camera, engine, shader or weather changed'
 if width!=640:jobs=[jobs[i]for i in samples]
 out=A.W/str(width)/'visibility';out.mkdir(parents=True,exist_ok=True)
 records=[]
 def expose(name,renders):
  binary=A.B/name
  sheet=out/(name+'.json');log=out/(name+'.log')
  A.store(sheet,renders)
  with log.open('wb')as f:
   sp.run([binary,'--portrait' if portrait else '--job',A.STAGE,A.B/'london.metal',str(width),sheet],check=True,stderr=f)
  print(name,log.read_text()[-190:],flush=True)
  return log
 if width!=640 or full:
  jobs=[{**j,'path':str(out/('base%03d.png'%i))}for i,j in enumerate(jobs)]
  expose('London',jobs)
 new=[{**j,'path':str(out/('clip%03d.png'%i))}for i,j in enumerate(jobs)]
 log=expose('LondonCamera',new)
 def read(p):
  with Image.open(p) as im:
   assert im.size==((width*9//16,width)if portrait else (width,width*9//16))
   return np.asarray(im.convert('RGB'))
 for j,z in zip(jobs,new):
  a=read(j['path']);b=read(z['path'])
  err=np.max(np.abs(a.astype('i2')-b.astype('i2')),axis=2)
  row=dict(shot=j['id'],frame=j['first'],pixels=err.size,changed=int(np.count_nonzero(err)),worst=int(err.max()),above1=int((err>1).sum()),above10=int((err>10).sum()),mae=round(float(err.mean()),8))
  if row['changed']: print(row,flush=True)
  records.append(row)
 stamp=dict(width=width,control=A.c.digest(A.B/'London'),candidate=A.c.digest(A.B/'LondonCamera'),cameras=A.c.digest(A.STAGE/'edit.json'),
            results=records,total_pixels=sum(r['pixels']for r in records),total_changed=sum(r['changed']for r in records),
            max_error=max(r['worst']for r in records),gpu_ms=list(map(float,re.findall(r'fps, (\d+.\d+) ms GPU',log.read_text()))))
 A.store(A.D/'logs'/('RefrainVisibility_%d.json'%width if portrait else 'Visibility%d_%d.json'%(edition,width)),stamp)
 print('Check',width,len(records),stamp['total_pixels'],stamp['total_changed'],stamp['max_error'],np.mean(stamp['gpu_ms']),flush=True)
 if '--measure' in sys.argv and edition==15:
  print('Use archive on these shots',sorted({r['shot']for r in records if r['above1']}))
  return
 assert not sum(r['above1']for r in records)
if __name__=='__main__':test(int(sys.argv[1])if len(sys.argv)>1 else 640,'--reference'in sys.argv)

