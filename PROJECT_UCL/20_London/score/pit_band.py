"""The horn desk and suspended cymbal for Before the Call.
Fetch once from the revision-pinned community library or read it locally.
The same Git object checks are applied to the little companion sample set.
"""
import sys,json
from sample_set import D, data, gather
from borrowed_light import key
HORN='Brass/F Horn/sus/MOHorn_sus_'
METAL='VSCO 1 Percussion/varMetal/Cymbals/susp/susp_hit_'
parts={HORN+k+'_v1_1.wav':('horn',key(k)+12)for k in ('G1','A#1','D2','F2','A2','C3')}
parts.update({METAL+v+'.wav':('susp',k)for k,v in [(49,'softmall_p'),(51,'woodmall_p'),(55,'softmall_roll2_cresc')]})
jobs=[q for q in data['tree']if q['type']=='blob'and q['path']in parts]
assert set(parts)==set(q['path'] for q in jobs) and len(jobs)==9
def analysis():
 import numpy as np
 from intonation import read,getpitch
 from scipy.signal import sosfilt,butter
 out=[]
 for q in jobs:
  p=q['path'];part,target=parts[p]
  f='../Chamber/'+p
  sr,v=read(f)
  v=sosfilt(butter(2,32,fs=sr,btype='highpass',output='sos'),v,axis=0)
  size=round(sr*.003)
  envelope=np.mean(v[:len(v)//size*size].reshape(-1,size*v.shape[1])**2,axis=1)**.5
  hi=np.percentile(envelope,96)
  pos=max(0,int(np.flatnonzero(envelope>hi*(.12 if part=='horn' else .032))[0]-2)*size)
  sound=v[pos:];length=len(sound)/sr
  if part=='horn':
   note,h=getpitch(sound,sr,part)
   alt=[n-12*np.log2(k)for k in range(1,11)for n in h if abs(n-target-12*np.log2(k))<.43]
   best=note if abs(note-target)<.45 else float(np.median(alt))
   if abs(best-target)>.43 or not np.isfinite(best):print(p,target,note,h)
   rms=float(np.mean(sound[int(.17*sr):int(1.1*sr)]**2)**.5)
  else:
   best=target;h=[];rms=float(np.mean(sound[:int(sr*2.8)]**2)**.5)
  print(part,target,round(best,4),round(length,3),pos,sr,'peak',round(float(np.max(abs(sound))),3),'rms',round(rms,4),'apex',round(float(np.argmax(envelope))*.003-pos/sr,4))
  out.append(dict(unit=part,file=f,root=target,tuned=round(best,6),attack=pos,rate=sr,rms=rms,duration=round(length,6),partials=h,blob=q['sha']))
 assert all(abs(r['root']-r['tuned'])<.47 for r in out)
 (D.parent/'pit_band.json').write_text(json.dumps(out,indent=1))
if __name__=='__main__':
 if '--index' in sys.argv:analysis()
 else:gather(jobs,'Chamber')

