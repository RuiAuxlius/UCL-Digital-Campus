"""Fetch the small subset of the CC0 VSCO Community Edition used by the new UCL score.
For reproducibility use the repository revision and verify the git object ID of every file.
"""
import json,hashlib,subprocess,urllib.parse,time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
D=Path(__file__).resolve().parent/'library'
D.mkdir(exist_ok=True)
repo='sgossner/VSCO-2-CE'
rev='440300901dfe9275fd84e0b7763af1f8443ae62e'
root='https://raw.githubusercontent.com/'+repo+'/'+rev+'/'
if not (D/'versilian.json').exists():subprocess.run(['curl','--connect-timeout','10','--max-time','90','-fsSL','https://api.github.com/repos/'+repo+'/git/trees/'+rev+'?recursive=1','-o',str(D/'versilian.json')],check=True)
data=json.loads((D/'versilian.json').read_text())
assert data['sha']==rev
def use(p):
 if p in ('LICENSE','README.md','Readme.txt'):return True
 if not p.lower().endswith('.wav'):return False
 if p.startswith('Keys/Upright Piano/')and ('dyn1'in p or 'dyn2'in p):return 4<=int(p[-7:-4])<=36
 if p.startswith('Strings/Harp/'):return not any(t in p for t in ('1_mf','7_mf','0_mf'))
 if any(k in p.lower() for k in ('cello section/sus','viola section/sus','violin section/sus')):return 'v1'in p and not p.endswith('_1_2.wav')
 if 'glock_medium_'in p.lower():return True
 return False
jobs=[q for q in data['tree']if q['type']=='blob'and use(q['path'])]
def fetch(q,folder='VSCO'):
 p=q['path'];out=D/folder/p;out.parent.mkdir(exist_ok=True,parents=True)
 u=root+urllib.parse.quote(p)
 for attempt in range(3):
  if not out.exists():
   result=subprocess.run(['curl','--connect-timeout','14','--max-time','80','-fsSL',u,'-o',str(out)+'.part'],capture_output=True)
   if result.returncode:
    print('Retry',p,result.stderr.decode()[:93],flush=True)
    time.sleep(.5*(attempt+1));continue
   part=Path(str(out)+'.part');path=part
  else:path=out
  raw=path.read_bytes()
  if len(raw)==q['size']and hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==q['sha']:
   if path!=out:path.replace(out)
   print('Verified',p,len(raw),flush=True);return True
  print('Integrity check failed',p);return False
 return False
def gather(jobs,folder='VSCO'):
 with ThreadPoolExecutor(max_workers=3)as pool:ok=list(pool.map(lambda q:fetch(q,folder),jobs))
 print('Complete',sum(ok),'of',len(jobs),sum(q['size']for q in jobs))
 if not all(ok):raise SystemExit(1)
if __name__=='__main__':gather(jobs)

