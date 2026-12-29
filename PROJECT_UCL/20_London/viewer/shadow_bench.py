"""Render identical climate states with direct and conservatively
clipped shadows for comparison. Never alter the physical solver or the clock.
Run from 20_London, using --app for the installed build."""
from pathlib import Path
import argparse,subprocess,json,os,statistics
import numpy as np
from PIL import Image
D=Path(__file__).resolve().parent.parent
def generate(folder):
 shots=[]
 samples=[('campus',13.5,'wind',dict(view=2)),('campus',13.5,'wind',dict(route=116,at=405)),
  ('campus',13.5,'temperature',dict(route=116,at=1101)),('campus',7.5,'solar',dict(view=284)),
  ('quad',13.5,'wind',dict(view=2)),('quad',13.5,'solar',dict(route=116,at=414)),
  ('quad',17.5,'temperature',dict(view=2))]
 prior=None
 for i,(region,hour,mode,lens) in enumerate(samples):
  for option in ([0,1]if i%2==0 else [1,0]):
   label=f'q{i}-{option}'
   c={'mode':mode,'region':region,'warmup':160,'steps':0,'utc':hour,'legend':False,'probe':False,
      'continue':(region,hour)==prior}
   shots.append(dict(label=label,exact=True,fixed=True,frames=8,warm=3,shadowStudy=option,
    png=(folder.relative_to(D)/(label+'.png')).as_posix(),climate=c,expectTicks=c['warmup'],**lens))
   prior=(region,hour)
 return shots
def measure(folder):
 jobs=json.loads((folder/'jobs.json').read_text())
 project={}
 times={}
 for ln in (folder/'run.log').read_text().splitlines():
  words=ln.split()
  if ln.startswith('projected '):
   label=words[1];a,b=map(int,words[3:5])
   assert int(words[6])==160 and b>=a
   project[label]=dict(count=a,total=b,fluid=float(words[8]),heat=float(words[10]))
  elif ln.startswith('pace '):
   times[words[1]]=float(words[11])
 assert len(project)==len(jobs)==len(times)
 result=[]
 for j in range(len(jobs)//2):
  imgs=[];metrics=[]
  for k in range(2):
   name=f'q{j}-{k}'
   arr=np.asarray(Image.open(folder/(name+'.png')).convert('RGB'),dtype='int16')
   imgs.append(arr)
   p=project[name]
   delta=np.abs(imgs[0]-arr)
   metrics.append(dict(**p,gpu_ms=times[name],mae=round(float(delta.mean()),6),
        max=int(delta.max()),changed=int(np.any(delta>0,axis=2).sum()),over4=int(np.any(delta>4,axis=2).sum())))
  assert len(set((m['heat'],m['fluid']) for m in metrics))==1
  print('q%d'%j,*(tuple([round(m['count']/1.e6,3),m['gpu_ms'],m['mae'],m['over4']])for m in metrics),flush=True)
  result.append(dict(input=jobs[2*j],timings=metrics))
 (folder/'metrics.json').write_text(json.dumps(result,indent=1)+'\n')
 assert max(r['timings'][1]['max'] for r in result)==0,'Check conservative projection bounds'
 assert all(r['timings'][1]['count']<=r['timings'][0]['count'] for r in result)
def main():
 os.chdir(D)
 a=argparse.ArgumentParser(description=__doc__)
 a.add_argument('--app',action='store_true')
 a.add_argument('--tag',default='Shadow')
 a.add_argument('--analyse',action='store_true')
 args=a.parse_args()
 assert args.tag.isalnum()
 folder=D/'tmp/Pace'/args.tag
 folder.mkdir(parents=True,exist_ok=True)
 if not args.analyse:
  res=D/'Explore/UCL London.app/Contents/Resources'
  if args.app:
   exe=res.parent/'MacOS/London';source=res/'london.metal';site=res/'Bloomsbury'
  else:
   home=D/'viewer/build';exe=home/'LondonTrial';source=home/'londonTrial.metal';site=home/'bloomsbury'
  layout=folder/'jobs.json';layout.write_text(json.dumps(generate(folder),indent=1)+'\n')
  with (folder/'run.log').open('wb')as out:
   subprocess.run([exe,'--pace',site,source,'1440',layout,'--climate',res/'Climate' if args.app else D/'climate'],stdout=out,stderr=out,check=True)
 measure(folder)
if __name__=='__main__':main()
