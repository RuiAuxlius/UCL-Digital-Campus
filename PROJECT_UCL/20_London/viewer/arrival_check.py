"""Native A/B check. Hold the pose, light state, frame clock and geometry fixed."""
from pathlib import Path
import json,subprocess,numpy as np,re
import sys
from PIL import Image
D=Path(__file__).resolve().parents[1];V=D/'viewer/build'
def image(p):return np.array(Image.open(p).convert('RGB')).astype('f')*(1./255.)
def main():
 src=V/'UCL_014/bloomsbury'
 dst=D/'tests'/('Arrival'+sys.argv[1]);dst.mkdir(exist_ok=True)
 cases=[]
 p=dst/'request.json'
 for cam in [2300,2301,2303,2325,2327,2344,2347,2360,2363,2367,2]:
  for g in [0,1]:
   cases.append(dict(label=f'{cam}-{g}',view=cam,width=1104,frames=5,warm=3,fixed=True,exact=True,still=True,roomGain=g,png=str(dst/(f'{g}-{cam}.png'))))
 p.write_text(json.dumps(cases,indent=1))
 run=subprocess.run([V/'LondonTrial','--pace',src,V/'londonTrial.metal','1104',p],stdout=subprocess.PIPE,check=True)
 (dst/'times.txt').write_bytes(run.stdout)
 gpu={line.split()[1]:float(line.split()[11])for line in run.stdout.decode().splitlines()if line.startswith('pace ')}
 rows=[]
 for c in cases[::2]:
  i=c['view'];a,b=[image(dst/(f'{g}-{i}.png')) for g in range(2)]
  if i==2:assert np.array_equal(a,b)
  y,z=[v@np.array([.2126,.7152,.0722],dtype='f')for v in (a,b)]
  rec=dict(view=i,mean=[round(float(v.mean()),4)for v in(y,z)],rms=[round(float(v.std()),4)for v in (y,z)],
           delta=round(float(np.mean(abs(b-a))),5),gpu=[gpu[f'{i}-{g}']for g in range(2)])
  print(rec,flush=True)
  rows.append(rec)
 (dst/'result.json').write_text(json.dumps(rows,indent=1))
if __name__=='__main__':main()
