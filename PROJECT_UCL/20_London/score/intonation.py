"""Locate each instrumental onset, measure pitch from harmonics on the
steady part of the sample, then derive a level reference for velocity layers.
Writes a catalogue of estimates for review, with any corrections identified.
"""
import numpy as np,math,json,warnings
from pathlib import Path
from scipy.io import wavfile
from scipy.signal import find_peaks,butter,sosfilt
from scipy.fft import rfft,next_fast_len
D=Path(__file__).resolve().parent
ROOT=D/'library/VSCO'
warnings.filterwarnings('ignore',category=wavfile.WavFileWarning)
def read(p):
 rate,v=wavfile.read(ROOT/p)
 if v.ndim==1:v=v[:,None]
 scale=float(2**(v.dtype.itemsize*8-1)) if v.dtype.kind=='i'else 1.
 return rate,v.astype('f')/scale
def group(p):
 name=p.name
 if 'Player' in name:return 'p1' if 'dyn1' in name else 'p2'
 if 'glock' in name:return 'glock'
 if 'Harp' in name:return 'harp'
 return 'violin' if 'Vln' in name else 'viola' if 'Viola' in name else 'cello'
notes='C C# D D# E F F# G G# A A# B'.split()
def tone(m):
 k=int(round(m))
 return notes[k%12]+str(k//12-1)
def midi(f):return 69+12*np.log2(f/440)
def getpitch(v,sr,unit):
 string=unit.startswith(('vi','ce'))
 start=.213 if string else .071
 dur=1.4 if string else .923
 a=v[int(start*sr):int((start+dur)*sr)]
 sz=next_fast_len(round(max(sr*2.4,len(a))))
 A=np.sqrt(np.sum(abs(rfft(a*np.hanning(len(a))[:,None],n=sz,axis=0))**2,1))
 A[:round(sz/sr*26)]=0
 A/=A.max();p=find_peaks(A,height=.063,distance=6*sz/sr)[0];p=p[np.argsort(-A[p])][:33]
 # harmonic sift with a missing-fundamental penalty. Vibrato is preserved.
 if len(p)==0:raise ValueError(unit)
 f=np.array([(i+(A[i+1]-A[i-1])/(4*A[i]-2*A[i-1]-2*A[i+1]))*sr/sz for i in p])
 pitchCandidates=(f[:9,None]/np.arange(1,6)).ravel()
 best=-1.
 for u in pitchCandidates:
  if u<27:continue
  harmonics=np.round(f/u)
  mask=(harmonics>0)&(harmonics<14)&(abs(f-harmonics*u)<np.maximum(1.87,f*(.026 if string else .014)))
  strengths=A[p]/np.maximum(harmonics,1)**.589
  weight=strengths[mask].sum()
  if weight>best:
   best=weight;freq=(f[mask]/harmonics[mask]*strengths[mask]).sum()/weight
 return float(midi(freq)),[float(round(midi(h),3)) for h in f[:4]]
def main():
 result=[]
 for p in sorted(ROOT.rglob('*.wav')):
  path=str(p.relative_to(ROOT));unit=group(p);rate,v=read(path)
  string=unit in ['viola','violin','cello']
  v=sosfilt(butter(2,27,fs=rate,btype='highpass',output='sos'),v,axis=0).astype('f')
  step=int(rate*.0035)
  amp=np.mean(v[:(len(v)//step)*step].reshape(-1,step*v.shape[1])**2,axis=1)**.5
  level=np.percentile(amp,97.1);ids=np.flatnonzero(amp>(.15 if string else .059)*level)
  pos=max(0,(ids[0]-2)*step)
  vol=np.mean(v[pos+int(rate*(.33 if string else .027)):pos+int(rate*(1.64 if string else .59))]**2)**.5
  pitch,support=getpitch(v[pos:],rate,unit)
  # Fundamental absent or weak. The two offending upper peaks are
  # overtones of E1 (E2 in scientific notation) and C3.
  corrected=False
  for suffix,m in {'susvib_E1_v1_1.wav':40,'KSHarp_C3_mf.wav':48,'KSHarp_E1_f.wav':28,'VlnEns_susVib_B2_v1.wav':59}.items():
   if path.endswith(suffix):
    candidates=[m+(n-m-12*np.log2(k)) for n in support for k in range(1,13) if abs(n-m-12*np.log2(k))<.212]
    corrected=True;pitch=float(np.median(candidates)) if candidates else float(m)
  row=dict(corrected=corrected,file=path,unit=unit,root=round(pitch),tuned=round(pitch,5),rate=rate,duration=round((len(v)-pos)/rate,3),rms=round(float(vol),8),attack=int(pos),partials=support)
  print('%-7s %-28s%3d %6.1f %5.1f %5.2f %5.2f'%(unit,p.name.split('.')[0],round(pitch),pitch,20*np.log10(vol),pos/rate,row['duration']),np.round(support,1))
  result.append(row)
 (D/'instruments.json').write_text(json.dumps(result,indent=1))
if __name__=='__main__':main()

