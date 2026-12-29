"""Test the aerial views at delivery resolution before rolling the long take.
The 640 px scouting view resolves some roofline and pavement details to
single pixels. Measure isolated dark pixels at 1, 4 and 8 shutter samples.
Do not filter the actual footage. Use the tests only to choose physical optics.
"""
from pathlib import Path
import numpy as np,subprocess as sp
from PIL import Image
import lecture_cameras15 as A,lecture_scout15 as S
from lecture_cameras15 import P,J,W,L,job
from pressure import wait_for_view
from tempfile import TemporaryDirectory
def stats(image):
 with Image.open(image)as im:
  assert im.size==(3840,2160)
  g=np.asarray(im.convert('L'))
 # Saturated signs and relief lettering can also trigger, so compare the
 # same lit paving area in each pass and save a contact sheet for review.
 values=[]
 for k in range(0,len(g)-2,144):
  h=g[k:k+146]
  s=h.shape[0]-2
  dark=np.minimum.reduce([h[a:a+s,b:b+3838]for a,b in ((0,1),(1,0),(1,2),(2,1))])
  values.append(dark.astype('i2')-h[1:-1,1:-1])
 d=np.vstack(values);crop=d[1722:2106,2150:2950]
 return dict(isolated=[int((d>p).sum())for p in [32,48,64]],paving=[int((crop>p).sum())for p in [32,48,64]],
    p9999=round(float(np.percentile(crop,99.99)),1))
def main():
 edit=A.ready()
 shots=[r for r in edit['items'] if r['shot'] in [6011,6025]]
 dst=W/'aerial';dst.mkdir(exist_ok=True)
 q=[];info={}
 for r in shots:
  x=1+round(.5*(r['end']-1))
  for n in (1,4,8):
   k=f'{r["shot"]}-{n}';pic=dst/(k+'.png')
   row=job(r,x,x,n);row['path']=str(pic)
   info[k]=dict(job=row,sha256=r['sha256'])
   q.append(row)
 jobs=dst/'roll.json';J.save(jobs,q)
 wait_for_view()
 sp.run(S.cmd('London',1,3840,jobs),check=True)
 for k,data in info.items():
  pic=Path(data['job']['path']);data['digest']=J.sha(pic)
  data.update(stats(pic))
  print(k,data['isolated'],data['paving'],data['p9999'])
  sp.run([P.FF,'-v','error','-y','-threads','1','-i',pic,'-filter_threads','1','-vf','scale=1280:720:flags=lanczos',
     '-q:v','1','-threads','1','-frames:v','1',dst/(k+'.jpg')],check=True)
 J.save(L/'LectureAerial15.json',info)
if __name__=='__main__':main()
