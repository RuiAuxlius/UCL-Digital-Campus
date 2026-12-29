"""Before publishing the studied campus, check the staged binary and evidence.
No existing master is overwritten. Both source and destination stay editable.
"""
from pathlib import Path
from staging import D,B,digest,load
import sys,json,subprocess as sp
L=D/'logs';T=D/'tests';G=B/'UCL_015/bloomsbury'
def log(s):return load(L/(s+'.json'))
def proof():
 m=log('UCL_015');s=m['sha256'];w=log('UCL_015_walk');a=log('UCL_015_motion')
 assert w['sha256']==a['sha256']==s==load(G/'inside.json')['sha256']==digest(T/'UCL_015.blend')
 assert not any([w['events'],w['unpacked'],w['feet']['flags'],a['flags'],m['library_count']])
 assert all(t['study_hits'] and not t['blocked_near_clip'] for t in w['street_checks'].values())
 assert sum(z['frames']for z in m['tracks'].values())==w['sample_count']
 q=load(G/'walk3_probe.json')
 assert q['samples']==w['sample_count']*2 and not (q['issues'] or q['exceptions'])
 g=log('HingeTrial15');assert g['scene']==s and g['max_error']<=1 and len(g['checks'])==24
 low=log('LowLight15');assert low['master']==s and len(low['tests'])==12 and not any(x['black']for x in low['tests'])
 x=log('FilmClearanceMesh15')
 assert x['master']==s and x['nav']==digest(G/'walk3.ucl')
 for i,name in enumerate(['Clearance15','RefrainClearance']):
  c=log(name);r=x['results'][i]
  assert c['scene']==s and c['edit']==r['edit'] and not r['alerts']
  assert len(c['cuts'])==[26,18][i] and not any(b['contact'] or b['foreground']for b in c['cuts'])
  assert r['tests']==sum(b['samples']for b in c['cuts'])
 n=0
 for group,count,key in [('SouthI',98,'plates-015-w0'),('GateI',4,'plates-015-w0'),('LensesI',9,'observations'),('LowLight15',12,'check')]:
  at=T/group;rec=load(at/(key+'-verified.json'));assert len(rec)==count
  for j in rec:
   assert digest(at/j['file'])==j['sha256'];n+=1
 assert n==123
 print(s,n,'frames',len(w['traces']),'traces',q['samples'],'walking probes')
 return s
if __name__=='__main__':
 sha=proof()
 if '--release' in sys.argv:
  dest=D.parent/'10_Master_Scenes/UCL_015.blend'
  if not dest.exists():
   sp.run(['cp','-cn',T/dest.name,dest],check=True)
  assert digest(dest)==sha
  print('Master',dest.name,dest.stat().st_size)

