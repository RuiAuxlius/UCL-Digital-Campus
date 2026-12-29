"""Prove the construction in its existing form, including a plan-aligned frame."""
from study import *
import argparse
def local(mod):
 name=mod.name
 if name=='Huntley Street':
  return '74',[
   ((10.94,-86,10),(10.94,0,10),29,1.1),
   ((-7.006,-14.63,1.686),(8.14,.91,7.711),20.1,.96),
   ((8.66,-7.242,1.611),(11.13,-.37,3.442),8.121,1.072),
   ((6.515,-5.875,1.558),(3.698,-.412,2.637),6.992,1.55),
   ((13.21,-8.015,12.11),(10.491,-.329,10.759),6.793,1.25),
   ((18.487,-11.234,5.112),(11.783,-.227,3.799),18.442,1.6)]
 raise KeyError(name)
if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('module');p.add_argument('frames',nargs='*',type=int)
 p.add_argument('--width',type=int,default=1110);p.add_argument('--lights',type=int,default=13)
 p.add_argument('--tag',default='A');p.add_argument('--no-base',action='store_true')
 flags=p.parse_args()
 mod=__import__(flags.module);n,views=local(mod);mod.build()
 newer=packets(mod.colors)
 print('New triangles',sum(len(t)for t,c in newer),flush=True)
 for j in flags.frames or range(len(views)):
  eye,at,span,a=views[j]
  blocks=[]
  if not flags.no_base:
   f,c,p=context(n,from_y=max(eye[1]*.79,-10.4))
   if j in (2,3,4):
    # No lamp in the closeups. Existing street masonry behind the project.
    k=f[:,:,1].mean(axis=1)>-1.03;f,c=f[k],c[k]
   blocks.append((f,c))
  file=T/(n+'-'+flags.tag+'-'+str(j)+'.png')
  count=render(blocks+newer,file,eye,at,span,flags.width,a,flags.lights)
  for suffix in ('.ppm','.tri'):file.with_suffix(suffix).unlink(missing_ok=True)
  print(file.name,count,flush=True)
