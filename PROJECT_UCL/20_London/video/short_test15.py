"""Preflight for the native upright film.
An accelerated draw list is used only if both checks agree to one 8-bit level
or better. The control frames are from the full renderer. Hold on to selected
control frames at delivery resolution for the posters.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import sys,math,shutil,subprocess as sp
from PIL import Image
import numpy as np
import short_lenses15 as S
from short_lenses15 import A,W,J,L,native,wait_for_view
SAVE=[7011,7012,7013,7014,7022,7034,7046,7055,7063,7073,7081,7082,7083,7084,7085]
def points(r,size):
 return [1+round((r['end']-1)*x)for x in ([.5]if size>=1920 else [0,.25,.5,.75,1])]
def probe(edit,size):
 sig=J.sha(S.RECORD);path=L/f'TallCompare{size}.json';root=W/'control';root.mkdir(exist_ok=True)
 if path.exists():
  old=J.load(path)
  if sig==old['edit']and old['width']==size and all((root/f).is_file()and J.sha(root/f)==h for f,h in old['keep'].items()):
   print('Prior measurements intact',size,flush=True);return
 results={};keep={}
 with TemporaryDirectory(dir=W,prefix='comparison-')as scratch:
  tmp=Path(scratch)
  def photo(renderer,k,t):return tmp/f'{renderer}-{k}-{t:03d}.png'
  for renderer in ('London','LondonCamera'):
   for sec in (1,10):
    tasks=[]
    for r in edit['items']:
     if not r['east']==S.east(sec):continue
     for t in points(r,size):
      tasks.append(dict(A.job(r,t,t),path=str(photo(renderer,r['shot'],t))))
    wait_for_view()
    f=tmp/f'{renderer}-{sec}.json';J.save(f,tasks)
    log=root/f'check-{size}-{renderer}-{sec}.log';print(size,renderer,sec,len(tasks),flush=True)
    with log.open('wb')as h:sp.run(native(f,sec,size,renderer),stderr=h,check=True)
  for r in edit['items']:
   k=r['shot'];measured=[]
   for t in points(r,size):
    control=photo('London',k,t);test=photo('LondonCamera',k,t)
    with Image.open(control)as p,Image.open(test)as q:
     assert p.size==q.size==(size*9//16,size)
     over=any_delta=peak=0
     for y in range(0,size,192):
      bounds=(0,y,size*9//16,min(size,y+192))
      a=np.asarray(p.crop(bounds).convert('RGB'),dtype='i2')
      b=np.asarray(q.crop(bounds).convert('RGB'),dtype='i2')
      delta=np.abs(a-b).max(axis=-1)
      over+=int((delta>1).sum());any_delta+=int((delta>0).sum());peak=max(peak,int(delta.max()))
    ref=J.sha(control)
    measured.append(dict(frame=t,control=ref,reduced=J.sha(test),peak=peak,over=over,any=any_delta))
    if k in SAVE and size==1920:
     dest=root/f'portrait{k}.png';shutil.copyfile(control,dest);keep[dest.name]=ref
   results[str(k)]=measured
 assert len(results)==len(edit['items'])
 J.save(path,dict(width=size,edit=sig,shots=results,keep=keep))
def tests():return (640,1920,3840)if A.VENUES else(640,1920)
def choose(edit):
 sig=J.sha(S.RECORD);info=dict(edit=sig,tests={},renderer={},exposures=0,pixels=0)
 for size in tests():
  path=L/f'TallCompare{size}.json';m=J.load(path)
  assert m['width']==size and m['edit']==sig
  info['tests'][path.name]=J.sha(path)
  for r in edit['items']:
   k=str(r['shot']);q=m['shots'][k]
   assert [x['frame']for x in q]==points(r,size)
   info['exposures']+=len(q);info['pixels']+=size*size*9//16*len(q)
   info['renderer'].setdefault(k,'LondonCamera')
   if any(t['peak']>1 or t['over']for t in q):info['renderer'][k]='London'
 J.save(L/'TallRenderer15.json',info)
 print('Use full draw lists', [k for k,v in info['renderer'].items()if v=='London'],flush=True)
 return info
if __name__=='__main__':
 m=S.ready()
 for n in tests():probe(m,n)
 r=choose(m);print('Compared',r['exposures'],r['pixels'])
