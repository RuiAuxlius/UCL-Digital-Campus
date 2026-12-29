"""The second desk. Additional CC0 wind and pizzicato samples for the two flights."""
from sample_set import D,data,gather
import re,json,sys
groups={
 'reed':('Woodwinds/Clarinet/susLong/','A#2 D3 F3 A#3 D4 F4 A#4'),
 'silver':('Woodwinds/Flute/susNV/','E3 A3 C4 E4 A4 C5'),
 'vc_pz':('Strings/Cello Section/pizzT/','C1 E1 G1 B1 D2 F2 A2 C3 E3'),
 'vn_pz':('Strings/Violin Section/Pizz/','G2 B2 D3 F#3 A3 C4 E4 G4'),
 'fagotto':('Woodwinds/Bassoon/sus/','A1 C2 G2 C3 D#3 G#3')}
def include(p):
 for part,(prefix,roots)in groups.items():
  if p.startswith(prefix) and '_v1_'in p and p.lower().endswith(('1_sum.wav','1.wav')):
   note=p.split('_v')[0].split('_')[-1]
   if note in roots.split():return part,note
 return None
jobs=[q for q in data['tree'] if q['type']=='blob'and include(q['path'])]
assert len(jobs)==sum(len(roots.split())for _,roots in groups.values())
if __name__=='__main__'and '--index'not in sys.argv:gather(jobs,'Chamber')
def analyse():
 from intonation import read,getpitch
 from borrowed_light import key
 import numpy as np
 from scipy.signal import sosfilt,butter
 rows=[]
 for q in jobs:
  p=q['path'];part,nom=include(p);f='../Chamber/'+p
  rate,v=read(f)
  v=sosfilt(butter(2,34,fs=rate,btype='highpass',output='sos'),v,axis=0).astype('f')
  step=int(.003*rate)
  amp=np.mean(v[:len(v)//step*step].reshape(-1,step*v.shape[1])**2,axis=1)**.5
  peak=np.percentile(amp,96.5)
  pz=part.endswith('pz')
  pos=max(0,(int(np.nonzero(amp>(.05 if pz else .156)*peak)[0][0])-2)*step)
  note,h=getpitch(v[pos:],rate,part)
  target=key(nom)+12
  alt=[n-12*np.log2(k)for k in range(1,10)for n in h if abs(n-target-12*np.log2(k))<.478]
  refined=float(np.median(alt)) if alt else note
  best=note if abs(note-target)<.46 else refined
  ref=v[pos+int(rate*(.022 if pz else .218)):pos+int(rate*(.327 if pz else 1.355))]
  rms=float(np.mean(ref**2)**.5)
  length=(len(v)-pos)/rate
  print('%s %s %s  %5.2f -> %5.2f    dur %4.2f s   %5.1f dB  '%(part,nom,target,note,best,length,20*np.log10(rms)),np.round(h,1)if abs(note-target)>.3 else '')
  rows.append(dict(file=f,unit=part,root=target,tuned=round(best,5),attack=pos,rate=rate,rms=round(rms,9),duration=round(length,5),partials=h,blob=q['sha']))
 assert all(abs(it['root']-it['tuned'])<.51 for it in rows),'Unresolved pitch'
 (D.parent/'chamber.json').write_text(json.dumps(rows,indent=1))
if __name__=='__main__'and '--index'in sys.argv:analyse()
