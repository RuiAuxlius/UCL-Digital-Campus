"""Six positions, one piano phrase. The convolved direct signal and the
estimated reflected field share their relative energy. A single gain applied
to each complete take makes their RMS equal for the listening comparison.
These deliberately exposed returns are distinct from the music mix.
"""
from pathlib import Path
from extract import D,W,read,write,file_hash as sha,np
import sys,hashlib,wave,argparse,json
import listen
from listen import cp,rate
import overtones16 as piece
from scipy.signal import oaconvolve
LOG=D/'logs/Halls16/Overtones'
WORK=D/'tmp/films/Overtones16'
A=W/'Halls'
SIZE=round(rate*5.5)
NAMES={0:'近录钢琴',8014:'阶梯扶手',8015:'上层连桥',8019:'讲台旁',8022:'拱窗下',8025:'池座',8029:'楼座'}
def phrase():
 m=piece.chamber();cp.p.Q=m.q
 ref=read(D/'score/Overtones.performance.json')
 gain=read(D/'score/Overtones.print.json')['trim_db']
 a=np.zeros((SIZE,2),'f');d=[np.random.default_rng(m.seed*101+i)for i in range(2)]
 played=[]
 for e,k in zip(m.events,ref,strict=True):
  i=e['part']
  if i>=2 or e['beat']>=4.:continue
  t,x,f,w=cp.desk(e,d[i])
  p=round(t*rate)
  assert p==k['start_sample'] and k['file']==f and k['part']==i and k['tonal_samples']==len(x) and p+len(x)<SIZE
  assert e['unit']=='piano'
  a[p:p+len(x)]+=x*cp.db(gain[i]);played.append([k['name'],p,len(x)])
 assert len(played)>=4
 return a.mean(axis=1),played
def stereo(samples):
 return np.vstack([samples,samples]).T.copy()
def targets(x,study):
 yield 0,stereo(x),{}
 hist=np.fromfile(WORK/'reflections.f32',dtype='<f4').reshape((6,12,1400,3))
 index=0
 for room in study['rooms']:
  for mic in room['ears']:
   direct,late=listen.response(mic,hist[index],192619+index*157)
   y=oaconvolve(x[:,None],direct+late,axes=0)
   # Keep the long diffuse decay, with only a short fade on the tail.
   assert cp.rms(y[SIZE:])<max(3e-6,cp.rms(y)*.015)
   q=y[:SIZE];q[-4800:]*=np.linspace(1.,0.,4800,dtype='f')[:,None]
   yield mic['shot'],q,dict(place=room['venue'],metres=mic['length'],delay=mic['first_energy_bin_ms'],blocked=mic['direct_blocked'])
   index+=1
 assert index==6
def sample(k,x,meta,check,goal):
 maximum=float(abs(x).max());gain=goal/cp.rms(x)
 assert maximum*gain<=.78 and np.isfinite(x).all()
 f=A/f'{k}.wav';b=np.rint(32767.*gain*x).astype('<i2')
 if not check:
  with wave.open(str(f),'wb')as stream:
   stream.setparams((2,2,rate,len(b),'NONE','not compressed'));stream.writeframes(b.tobytes())
 with wave.open(str(f),'rb')as stream:
  assert (stream.getnframes(),stream.getnchannels(),stream.getsampwidth(),stream.getframerate())==(SIZE,2,2,rate)
  assert stream.readframes(SIZE)==b.tobytes()
 rms=cp.rms(b.astype('f')/32767)
 assert abs(goal-rms)<.00002 and b.max()<30000 and b.min()>-30000
 return dict(shot=k,name=NAMES[k],file=f.name,sha256=sha(f),frames=len(b),rms=round(float(rms),6),peak=round(float(maximum*gain),6),**meta)
def main():
 opt=argparse.ArgumentParser(description=__doc__)
 opt.add_argument('--check',action='store_true');opt.add_argument('--piano',action='store_true')
 args=opt.parse_args()
 x,notes=phrase();print('Motif',notes,round(float(cp.rms(x)),6),flush=True)
 if args.piano:return
 study=read(LOG/'Response16.json')
 assert sha(WORK/'reflections.f32')==study['sha256']
 A.mkdir(exist_ok=True)
 takes=list(targets(x,study));goal=min([.084]+[.772*cp.rms(y)/float(abs(y).max())for _,y,_ in takes])
 rows=[sample(k,y,meta,args.check,goal)for k,y,meta in takes]
 assert len(rows)==len(set(a['sha256']for a in rows))==7 and goal>.025
 label=dict(phrase=notes,rate=rate,score=sha(D/'score/Overtones.print.json'),field=sha(LOG/'Response16.json'),
   source=sha(Path(__file__)),kernels=sha(W/'listen.py'),takes=rows)
 p=LOG/'Ears16.json'
 if not args.check:write(p,label)
 assert read(p)==label
 print('Seven 48 kHz perspectives',goal)
if __name__=='__main__':main()
