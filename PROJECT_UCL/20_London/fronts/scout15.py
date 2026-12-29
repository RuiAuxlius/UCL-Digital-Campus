"""Unlit geometric drafts from the same eye position and focal length as the final cameras."""
from archive import *
import argparse,importlib
def check(mod,views,width,folder):
 mod.build()
 a=Writer(mod);packet=a.data()
 report=a.record(folder/'draft.glb',packet)
 print({k:v for k,v in report.items()if k not in ('foot','sha256')},flush=True)
 poses=packets(mod.colors)
 for k,title,eye,target,mm in mod.cameras():
  if views and k not in views:continue
  n=render(poses,folder/('s%d.png'%k),eye,target,36.*math.dist(eye,target)/mm,width,16/9,6)
  print(k,title,n,flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('mod');p.add_argument('views',type=int,nargs='*')
 p.add_argument('--width',type=int,default=916)
 p.add_argument('--folder',type=Path,default=D/'tests/Before15')
 a=p.parse_args();a.folder.mkdir(exist_ok=True,parents=True)
 check(importlib.import_module(a.mod),a.views,a.width,a.folder)
