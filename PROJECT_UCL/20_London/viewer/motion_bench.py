"""Offscreen verification of travel detail and motion. No foreground windows.
Launch from 20_London. Default uses the alternate local build. --app runs the
signed copy with its own assets, using the same renderer as the window.
"""
from pathlib import Path
import argparse,hashlib,subprocess,json,statistics,sys,os
V=Path(__file__).resolve().parent
D=V.parent
R=D/'tmp/Pace'
shots=[{"view":2,"label":"still","fixed":True,"exact":True},{"route":116,"at":405,"label":"iron","fixed":True,"exact":True,"step":1},{"route":116,"at":1101,"label":"steps","fixed":True,"exact":True,"step":1},{"route":1215,"at":86,"label":"pit","fixed":True,"exact":True,"step":1},{"route":116,"at":1587,"label":"light","fixed":True,"exact":True,"step":1},{"view":284,"label":"rain","weather":6,"fixed":True,"exact":True},{"view":2084,"label":"keys","fixed":True,"exact":True}]
travel=('still','iron','steps','pit','keys')
options={'prior':dict(noMotion=True,noBlades=True),'light':dict(noBlades=True),'full':dict()}
def jobs(folder,mode,ref=False):
 base=(folder.relative_to(D)).as_posix()
 cases=[]
 for s in shots:
  q=dict(warm=3,frames=10,**s,**options[mode])
  q.update(png=base+'/'+q['label']+'.png')
  if ref:q.update(warm=1,frames=8,snapshot=True,step=0,at=q.get('at',0)+9)
  cases.append(q)
 if not ref:
  for s in list(cases):
   if (label:=s['label']) not in travel:continue
   q={**s,'warm':4,'frames':11,'step':0,'at':s.get('at',0)+9,
      'sequence':base+'/'+label,'panX':-.5 if label=='keys' else .5,
      'panY':.5 if label in ('pit','steps') else 0}
   del q['png']
   cases.append(q)
 return cases
def timers():
 cases=[]
 # Run forwards and backwards to avoid attributing warm-up or gradual
 # frequency changes to one treatment. Same camera, fixed weather and time.
 for s in shots:
  for i,key in enumerate(('prior','light','full','full','light','prior')):
   label=s['label']+'-'+key+'-'+str(i)
   cases.append({**s,'warm':6,'frames':16,'label':label,'detail':True,**options[key]})
 return cases
def read_times(file):
 data={}
 for line in file.read_text().splitlines():
  if not line.startswith('pace '):continue
  cols=line.split()
  view,mode,t=cols[1].split('-')
  assert cols[4]=='fps' and cols[10]=='gpu' and cols[16]=='tri'
  d=dict(fps=float(cols[5]),ms=float(cols[7]),p90=float(cols[9]),gpu_ms=float(cols[11]),
            triangles_M=round(float(cols[17])+float(cols[18]),3),metal_MiB=float(cols[-1]))
  data.setdefault(view,{}).setdefault(mode,[]).append(d)
 summary={}
 for view,modes in data.items():
  assert len(modes)==3
  for key,r in modes.items():
   assert len(r)==2 and r[0]['triangles_M']==r[1]['triangles_M']
   q=summary.setdefault(view,{})
   q[key]={k:round(statistics.mean([x[k]for x in r]),3)for k in r[0]}
  print(view,*[(k,q[k]['gpu_ms'],q[k]['triangles_M'])for k in modes],flush=True)
 assert len(summary)==len(shots)
 return dict(medians_pair_average=summary,runs=data)
def save(path,data):path.write_text(json.dumps(data,indent=1,ensure_ascii=False)+'\n')
def digest(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
 a=argparse.ArgumentParser(description=__doc__)
 a.add_argument('--app',action='store_true')
 a.add_argument('--tag',default='Stroll')
 a.add_argument('--timing',action='store_true')
 a.add_argument('--images',action='store_true')
 a.add_argument('--compare',action='store_true')
 a.add_argument('--reference',action='store_true')
 a.add_argument('--reuse')
 a.add_argument('--baseline')
 args=a.parse_args()
 assert args.tag.isalnum()
 os.chdir(D)
 R.mkdir(exist_ok=True,parents=True)
 if args.app:
  location=D/'Explore/UCL London.app/Contents'
  exe=location/'MacOS/London'
  res=location/'Resources'
  site=res/'Bloomsbury';shader=res/'london.metal'
 else:
  exe=V/'build/LondonTrial'
  site=V/'build/bloomsbury';shader=V/'build/londonTrial.metal'
 def run(name,sequence,w=1440):
  loc=R/name;loc.mkdir(exist_ok=True)
  path=loc/'jobs.json';save(path,sequence)
  log=D/'logs'/('pace'+name+'.log')
  print('Metal •',name,flush=True)
  with log.open('wb')as f:subprocess.run([exe,'--pace',site,shader,str(w),path],stdout=f,stderr=f,check=True)
  return log
 tag=args.tag
 ref=args.reuse or tag+'Ref'
 sets=[args.baseline or tag+'prior',tag+'full']
 if args.timing:
  log=run(tag+'Time',timers())
  summary=read_times(log)
  summary['identification']=dict(executable=digest(exe),shader=digest(shader),source=json.loads((site/'inside.json').read_text())['sha256'])
  save(D/'logs'/('times_'+tag+'.json'),summary)
 if args.reference:
  assert not args.reuse
  run(ref,jobs(R/ref,'full',True),2880)
 if args.images:
  if not args.baseline:run(sets[0],jobs(R/sets[0],'prior'))
  run(sets[1],jobs(R/sets[1],'full'))
 if args.compare:
  for task in ['travel_check.py','pan_check.py']:subprocess.run([sys.executable,'-B',V/task,ref,*sets],check=True)
if __name__=='__main__':main()
