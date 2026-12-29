"""Choose full-detail or conservatively culled draws at shot boundaries.

Both binaries render the same geometry. Never loosen the comparison threshold.
If any observed channel differs by more than one level on any frame, use the
full archive for every frame in that shot. Keep the reference reports intact.
"""
from pathlib import Path
import subprocess as sp
import json,hashlib,itertools
from pressure import reserve_check,wait_for_view
D=Path(__file__).resolve().parents[1]
B=D/'viewer/build';L=D/'logs'
def read(f):return json.loads(f.read_text())
def sha(f):
 with f.open('rb')as fp:return hashlib.file_digest(fp,'sha256').hexdigest()
def save(f,a):
 f.write_text(json.dumps(a,indent=1,ensure_ascii=False)+'\n')
def choose(portrait,parts,edit):
 label='Refrain' if portrait else 'Passage'
 key='RefrainVisibility_' if portrait else 'Visibility15_'
 source={k:sha(B/k) for k in ('London','LondonCamera')}
 camera=D/'tmp/films'/label/'cameras/edit.json'
 assert sha(camera)==edit
 detail={j['id']:dict(shot=j['id'],tested=[],max_delta=0,renderer='LondonCamera')for leg in parts for j in leg}
 files={}
 for width,num in ((640,len(detail)*5),(3840,16)):
  src=L/(key+str(width)+'.json');a=read(src)
  assert (a['control'],a['candidate'],a['cameras'])==(source['London'],source['LondonCamera'],edit)
  assert len(a['results'])==num and a['width']==width
  files[src.name]=sha(src)
  for test in a['results']:
   assert test['pixels']==width*(width*9//16)
   p=detail[test['shot']]
   p['tested'].append((width,test['frame']))
   p['max_delta']=max(p['max_delta'],test['worst'])
   if test['above1']or test['worst']>1:p['renderer']='London'
  assert a['max_error']==max(t['worst']for t in a['results'])
 assert all(sum(t==640 for t,_ in r['tested'])==5 for r in detail.values())
 assert len(detail)==sum(map(len,parts))
 # An archive shot carries the control image by construction. Do not
 # present substituted images as a match of the accelerated renderer.
 groups=[[detail[j['id']]['renderer']for j in leg]for leg in parts]
 report=dict(sources=source,script=sha(Path(__file__)),edit=edit,scene=read(L/'UCL_015.json')['sha256'],
             comparisons=files,shots=list(detail.values()),chapters=groups)
 save(L/(label+'Dispatch15.json'),report)
 print('Archive through cut',label,[k for k,r in detail.items()if r['renderer']=='London'],flush=True)
 return groups
def stamp(engines):
 if isinstance(engines,str):return sha(B/engines)
 hashes={e:sha(B/e) for e in set(engines)}
 if len(hashes)==1:return next(iter(hashes.values()))
 return hashlib.sha256((''.join(hashes[e] for e in engines)+sha(Path(__file__))).encode()).hexdigest()
def encode(writer,runner,width,file,engines):
 # Concatenate whole shots in memory, without inserting a transition,
 # changing a shutter or re-encoding a previously encoded picture.
 if isinstance(engines,str):engines=[engines]*len(read(file))
 jobs=read(file)
 assert len(jobs)==len(engines)
 runs=[]
 for name,items in itertools.groupby(zip(engines,jobs,strict=True),lambda t:t[0]):
  frames=[q for n,q in items]
  assert name in ['London','LondonCamera'] and frames
  sub=file.with_name('roll%02d'%len(runs)+'-'+name+'.json')
  save(sub,frames);runs.append((name,sub,frames))
 assert [f for _,__,frames in runs for f in frames]==jobs
 # One reader, one producer at a time. Child writers inherit just the
 # pipe descriptor. ffmpeg sees EOF after the last child has finished.
 with sp.Popen(writer,stdin=sp.PIPE,cwd=file.parent,bufsize=0)as ff:
  try:
   for name,sub,frames in runs:
    wait_for_view();reserve_check()
    print('Printing',name,[r['id']for r in frames],flush=True)
    sp.run(runner(sub,width,name=name),cwd=D,stdout=ff.stdin,check=True)
  finally:ff.stdin.close()
  if ff.wait():raise RuntimeError('Picture encoder rejected the raw frames')

