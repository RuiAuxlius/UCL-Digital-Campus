"""Repeat identical locked poses without warmup or masking. Use a completed wind_verify directory."""
from pathlib import Path
import argparse,hashlib,json,subprocess
import numpy as np
P=Path(__file__).resolve().parent
def sha(path):
 with path.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
 a=argparse.ArgumentParser(description=__doc__)
 a.add_argument('folder',type=Path)
 a.add_argument('--width',type=int,default=640)
 opt=a.parse_args()
 f=opt.folder.resolve()
 job=json.loads((f/'job.json').read_text())
 assert all(c['climate']=='off' and not c.get('observations') for c in job[:3])
 assert len({c['id'] for c in job[:3]})==3
 sequence=[0,0,0,1,1,1,2,2,2,0,0,0]
 views=[job[i] for i in sequence]
 width=opt.width
 assert width%16==0 and 320<=width<=8192
 height=width*9//16
 path=f/f'cold-{width}'
 path.with_suffix('.json').write_text(json.dumps(views,indent=2))
 exe=P/'build/London'
 shader=P/'build/london.metal'
 result={'width':width,'height':height,'cameras':sha(f/'data/bookmarks.ucl'),'shader':sha(shader),'exe':sha(exe),'repeat':[]}
 with path.with_suffix('.log').open('wb')as log:
  cmd=[exe,'--job',f/'data',shader,str(width),path.with_suffix('.json'),'--climate',f/'Climate']
  with subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=log)as cli:
   first={}
   for i,c in enumerate(views):
    raw=cli.stdout.read(width*height*4)
    assert len(raw)==width*height*4,i
    rgb=np.frombuffer(raw,'u1').reshape(-1,4)
    key=c['id']
    if key not in first:first[key]=rgb
    else:
     diff=np.abs(rgb.astype('i2')-first[key]).max(axis=1)
     result['repeat'].append(dict(order=i+1,camera=key,changed=int((diff>0).sum()),maximum=int(diff.max()),changed_rgb_2=int((diff>=2).sum())))
   assert cli.stdout.read(1)==b''and cli.wait()==0
 result['passed']=all(x['maximum']==0 for x in result['repeat'])
 print('Full-frame comparisons',len(result['repeat']),'max',max(x['maximum']for x in result['repeat']),'passed',result['passed'])
 path.with_suffix('.report.json').write_text(json.dumps(result,indent=2)+'\n')
 if not result['passed']:raise SystemExit(1)
if __name__=='__main__':main()
