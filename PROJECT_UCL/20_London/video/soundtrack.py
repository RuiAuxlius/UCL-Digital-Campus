"""Two AAC programmes, the first one default. Round-trip the encoded
channels and their timeline independently of the video integration checks.
"""
import sys,subprocess as sp,json,hashlib,os
from pathlib import Path
for key in ('VECLIB_MAXIMUM_THREADS','OPENBLAS_NUM_THREADS','OMP_NUM_THREADS'):os.environ[key]='1'
import numpy as np
D=Path(__file__).resolve().parents[1];W=D/'acoustics/mix'
sys.path.insert(0,str(W.parent))
import meter
FF=meter.FF
def read(q):return json.loads(q.read_text())
def digest(q):
 with q.open('rb')as h:return hashlib.file_digest(h,'sha256').hexdigest()
def sources():
 report=read(W/'checks.json')
 assert report['film']==read(D/'logs/Before_the_Call.json')['sha256']
 assert report['master']==digest(D/'score/Before the Call.wav')
 assert report['timing']==digest(W/'cues.json')
 for k in ('stereo','spatial'):
  rec=report['deliveries'][k]
  part=rec['mixes']['flac'];f=W/part['file']
  assert rec['frames']==2016000 and digest(f)==part['sha256']
  yield f,rec
def arguments(a,b):
 assert 0<a<b<=1008
 ins=[]
 for q,_ in sources():ins.extend(['-i',str(q)])
 mapping=['-map','0:v:0','-map','1:a:0','-map','2:a:0']
 audio=['-c:a','aac','-ar','48000','-b:a:0','320k','-b:a:1','624k',
         '-disposition:a:0','default','-disposition:a:1','0']
 for j,tag in enumerate(['Screen · Stereo','Theatre · 5.1']):
  audio+=['-filter:a:'+str(j),f'atrim=start_sample={(a-1)*2000}:end_sample={b*2000},asetpts=PTS-STARTPTS',
          '-metadata:s:a:'+str(j),'handler_name='+tag,'-metadata:s:a:'+str(j),'title='+tag]
 return ins,mapping,audio
def check(p,a=1,b=1008):
 import re
 log=sp.run([FF,'-hide_banner','-nostdin','-i',str(p)],capture_output=True,text=True).stderr
 info=[s for s in log.splitlines()if ': Audio: aac'in s]
 assert len(info)==2 and 'stereo'in info[0]and'5.1'in info[1],info
 assert '(default)'in info[0]and '(default)'not in info[1]
 assert 'Screen · Stereo'in log and 'Theatre · 5.1'in log
 lo=(a-1)*2000;hi=b*2000;n=hi-lo
 result=[]
 for j,(path,m)in enumerate(sources()):
  ch=m['channels']
  decoded=meter.decode(p,ch,j)
  assert n<=len(decoded)<=n+1024,(n,len(decoded))
  x=decoded[:n]
  original=meter.decode(path,ch)[lo:hi]
  mtx=np.zeros((ch,ch),'d');aa=np.zeros(ch);xx=np.zeros(ch)
  for i in range(0,n,48000):
   cc=x[i:i+48000].astype('d');v=original[i:i+48000].astype('d')
   mtx+=cc.T@v;aa+=np.sum(v*v,axis=0);xx+=np.sum(cc*cc,axis=0)
  corr=mtx/np.sqrt(np.outer(xx,aa))
  # LFE coding may apply independent lowpass and phase. Verify identity
  # as well as the individual cosine similarities on all six channels.
  same=corr.diagonal()
  pair=corr.argmax(axis=1)
  print('audio',j,n,len(decoded),same.round(5).tolist(),pair.tolist(),flush=True)
  if n>=48000*10:assert min(same)>.92 and np.array_equal(pair,np.arange(ch))
  mtr=meter.measure(x)
  assert mtr['tp']< -1.3
  if n==2016000:assert abs(mtr['i']-m['mixes']['flac']['levels']['i'])<.37
  # Locate the top correlation of two independent high-frequency windows.
  # The block delay in an AAC container must be compensated on decode.
  tests=[]
  for centre in [.32,.73]:
   k=int(n*centre)
   u=x[k:k+4096,0].astype('d')
   v=original[k-96:k+4096+96,0].astype('d')
   v=np.diff(v);u=np.diff(u)
   energy=np.cumsum(np.r_[0.,v*v])
   bands=energy[len(u):]-energy[:-len(u)]
   score=np.correlate(v,u,'valid')/np.sqrt(np.maximum(1.e-30,bands*np.dot(u,u)))
   tests.append(int(score.argmax())-96)
  if n>=48000*10:assert max(map(abs,tests))<=1,tests
  print(mtr,'lags (samples)',tests,flush=True)
  result.append(dict(name=path.stem,layout=m['layout'],length_samples=n,channels=ch,source=digest(path),decoded_samples=len(decoded),
       channel_correlation=same.round(7).tolist(),source_channel=pair.tolist(),direct_delay_samples=tests,levels=mtr))
  del x,decoded,original
 return result
def test():
 src=D/'video/dress-1-432.mp4';f=D/'tmp/hall/feature/Ready for the House.mp4'
 ins,mapping,args=arguments(1,432)
 cmd=[FF,'-nostdin','-v','error','-y','-i',str(src),*ins,*mapping,'-map_metadata','0','-map_chapters','0','-c:v','copy',*args,'-movflags','+faststart',str(f)]
 sp.run(cmd,check=True)
 data=check(f,1,432)
 out=D/'logs/preview_mix.json'
 out.write_text(json.dumps(dict(video=digest(f),sample=src.name,tracks=data),indent=1))
if __name__=='__main__':
 if '--test'in sys.argv:test()
 else:print(check(D/'video/Before the Call.mp4'))
