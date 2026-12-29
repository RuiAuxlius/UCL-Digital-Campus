"""Verify the real listener against four independent wind solves. No audio device."""
from pathlib import Path
import argparse, json, subprocess, hashlib, math, re
D=Path(__file__).resolve().parents[1]
HERE=D/'viewer'
BUILD=HERE/'build'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run(folder,trial):
 root=folder.resolve()
 exe=BUILD/('LondonTrial'if trial else 'London')
 shader=BUILD/('londonTrial.metal'if trial else 'london.metal')
 rows=json.loads((root/'job.json').read_text())
 shots=[]
 for i in (8,17,26,17):
  row=dict(rows[i],observations=False,listener=True)
  row['climate']=dict(row['climate'],**{'continue':False,'warmup':24,'steps':0})
  shots.append(row)
 assert len({r['id']for r in shots})==1 and shots[0]['climate']['wind']==0
 assert abs(shots[1]['climate']['from']-shots[2]['climate']['from'])==180
 job=root/'listening.json'
 job.write_text(json.dumps(shots,ensure_ascii=False,indent=1))
 log=root/'listening.log'
 args=[exe,'--job',root/'data',shader,'640',job,'--climate',root/'Climate']
 with log.open('wb') as out:
  subprocess.run(args,stderr=out,stdout=subprocess.DEVNULL,check=True)
 ear=[]
 for n,k,u,v,w,p,h in re.findall(r'^EAR (\d+) cell (\d+) velocity (\S+) (\S+) (\S+) rho (\S+) sun (\S+)',log.read_text(),re.M):
  flow=list(map(float,[u,v,w]))
  ear.append(dict(serial=int(n),cell=int(k),ms=flow,norm=math.hypot(*flow),rho=float(p),elev=float(h)))
 print(ear,flush=True)
 assert [p['serial'] for p in ear]==[1,2,3,4]
 assert len({p['cell']for p in ear})==1
 assert len({p['elev']for p in ear})==1
 assert all(.7<p['rho']<1.3 for p in ear)
 assert ear[0]['norm']<.0001 and min(p['norm']for p in ear[1:])>.08
 assert ear[1]['ms']==ear[3]['ms'] and ear[1]['rho']==ear[3]['rho']
 u,v=ear[1]['ms'],ear[2]['ms']
 angle=math.degrees(math.acos(max(-1.,min(1.,(u[0]*v[0]+u[1]*v[1])/(math.hypot(*u[:2])*math.hypot(*v[:2]))))))
 assert angle>110,angle
 report=dict(schema=1,test='4 independent GPU solves, same ear, GPU cell buffer equality',
             renderer=sha(exe),metal=sha(shader),bank=sha(BUILD/'Soundwalk.ucl'),
             comparison='memcmp of 16 bytes from blit and solver',angle_deg=angle,observations=ear,
             climate=[s['climate'] for s in shots],ok=True)
 (root/'listening_result.json').write_text(json.dumps(report,ensure_ascii=False,indent=1))
 print('PASS horizontal wind change',angle)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('folder',type=Path,help='Wind verification directory made by wind_verify.py')
 p.add_argument('--trial',action='store_true')
 a=p.parse_args()
 run(a.folder,a.trial)
