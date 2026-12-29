"""Independent, fixed-48 kHz meter for the film. No autoscale.
Tables 1–3 of ITU-R BS.1770-5. Form the 0.4 s gating blocks explicitly.
LRA uses the EBU Tech 3342 short-term distribution, stepped by 100 ms.
Intersample peaks use a 4x Kaiser-windowed resampler with overlapped ends.
"""
import os,sys,math
for k in ('VECLIB_MAXIMUM_THREADS','OPENBLAS_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
import json,subprocess
from pathlib import Path
import numpy as np
from scipy.signal import sosfilt,resample_poly
import imageio_ffmpeg
FF=imageio_ffmpeg.get_ffmpeg_exe()
SR=48000
k=np.array([
 [1.53512485958697,-2.69169618940638,1.19839281085285,1.,-1.69065929318241,.73248077421585],
 [1.,-2.,1.,1.,-1.99004745483398,.99007225036621]])
def lu(x):return -.691+10*np.log10(np.maximum(1e-22,x))
def blocks(w,L):
 a=np.cumsum(np.r_[0.,w])
 return (a[L:]-a[:-L])/L
def gate(x,p):
 a=x[lu(x)>-70.]
 if not len(a):return a
 return a[lu(a)>lu(np.mean(a))-p]
def energy(x):
 assert x.ndim==2
 w={1:[1.],2:[1.,1.],6:[1.,1.,1.,0.,1.41,1.41]}[x.shape[1]]
 step=SR//10;n=len(x)//step
 acc=np.zeros(n)
 for j,g in enumerate(w):
  if not g:continue
  y=sosfilt(k,x[:,j].astype('d'))
  acc+=g*np.mean(np.square(y[:n*step].reshape(n,step)),1)
 return acc
def measure(x,peak=True):
 en=energy(x)
 m=blocks(en,4)
 st=blocks(np.r_[np.zeros(15),en,np.zeros(15)],30)
 a=gate(m,10);s=gate(st,20)
 i=float(lu(np.mean(a)))if len(a)else None
 lra=round(float(np.diff(np.quantile(lu(s),[.1,.95],method='nearest'))[0]),3)if len(s)else None
 true=[]
 if peak:
  for j in range(x.shape[1]):
   tp=0.
   for n in range(0,len(x),4*SR):
    part=x[max(0,n-96):n+4*SR+96,j]
    y=resample_poly(part,4,1,window=('kaiser',10.5))
    z=4*min(n,96)
    tp=max(tp,float(np.max(np.abs(y[z:z+4*4*SR]))))
   true.append(round(20*math.log10(max(1.e-15,tp)),4))
 return dict(i=None if i is None else round(i,4),range=lra,tp=max(true,default=None),peak=true)
def decode(path,channels,select=0):
 cmd=[FF,'-nostdin','-v','error','-threads','1','-i',str(path),'-map',f'0:a:{select}','-ar','48000','-f','f32le','-']
 data=subprocess.check_output(cmd)
 return np.frombuffer(data,'<f4').reshape(-1,channels)
def reading(path,channels,select=0,length=None):
 x=decode(path,channels,select)
 if length:assert length<=len(x)<length+1025,(length,len(x))
 return dict(samples=len(x),**measure(x[:length]))
def check():
 y=np.zeros((SR*6,6))
 wave=.1*np.sin(2*math.pi*997/SR*np.arange(len(y)))
 y[:,0]=wave
 mono=measure(y)
 assert abs(mono['i']+23.01)<.05 and abs(mono['tp']+20)<.02
 y[:,3]=wave*6
 assert abs(mono['i']-measure(y,False)['i'])<1.e-7
 y[:,4]=wave
 rear=measure(y,False)
 assert abs(rear['i']-mono['i']-10*math.log10(1+1.41))<.001
 y[:,1]=wave
 stereo=measure(y[:,:2],False)
 assert abs(stereo['i']+20)<.05
 assert abs(measure(y[:,:2]*.032,False)['i']-stereo['i']-20*math.log10(.032))<.002
 return dict(mono=mono,stereo=stereo,rear=rear)
if __name__=='__main__':
 print(check(),flush=True)
 for pair in sys.argv[1:]:
  n,file=pair.split('=',1);print(file,reading(file,int(n)),flush=True)
