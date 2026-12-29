"""Identify an invalid exterior falloff leaking into a surface at z = -2.33 m.
Probe both daylight and evening at a stationary point above the B40 stair.
"""
import sys
from glass15 import native,tryouts,B,D,get
from PIL import Image
import numpy as np,json
def check(preview):
 root=B/'UCL_015/bloomsbury';dest=D/'tests/LowLight15'
 jobs=[]
 for key,pose in tryouts().items():
  if key not in (2541,2545):continue
  for wind in (0,1,3,4,6,8):
   jobs.append(dict(label=f'low{key}.{wind}',pose=pose,width=960,weather=wind,preset=2,snapshot=True,still=True,
     exact=True,fixed=True,warm=4,frames=1,png=str(dest/f'{key}-{wind}.png')))
 native(root,dest,960,jobs,preview,'check')
 tests=[]
 for j in jobs:
  image=np.array(Image.open(j['png']))
  window=image[255:283,429:541,:3]if '2545' in j['label']else image[90:164,422:537,:3]
  value=window.astype('f').mean(2)
  tests.append(dict(label=j['label'],black=int((value<=1.).sum()),minimum=float(value.min()),median=float(np.median(value))))
  print(j['label'],tests[-1])
 assert all(t['black']==0 for t in tests),tests
 (D/'logs'/'LowLight15.json').write_text(json.dumps(dict(master=get(root/'inside.json')['sha256'],tests=tests),indent=1)+'\n')
if __name__=='__main__':check('--preview'in sys.argv)
