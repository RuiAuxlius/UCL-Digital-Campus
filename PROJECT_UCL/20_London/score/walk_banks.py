"""Prepare small in-memory layers for the spatial walk. Reads only the six named CC0 sources."""
from pathlib import Path
import hashlib,json,math,os,struct,sys,subprocess,wave
import numpy as np
import imageio_ffmpeg
D=Path(__file__).resolve().parents[1]
A=D/'score/library/Ambience'
SOURCES={
 '0376':('footsteps-shoe-on-parquet','4e30c3314cb18d7825dab7396f563c9ad9d58b9b9ad0cdbf202e6664ff5f2ee3'),
 '0514':('footsteps-shoe-on-concrete','e424c7d07c7197f0d9aa5e3570de72d2572c1930984a92254013fa5e8fa76397'),
 '0544':('lecocq-garden-in-clermont-ferrand','504056a97f0eacdcf50f9d43867415bf6c831605f362694c5efe844e4a713361'),
 '0606':('step-shoe-on-stone-staircase','0a1291ca97d6c63ea00777d20e27ff39cd48093c6a3a0da74dc47b21b9a56bf0'),
 '0641':('london-street','0e057d837f3afa06d2f73fac7f40adb64fc4e6bbc346bc7b9730185a1402dd7b'),
 '3576':('birds-in-the-city-2','5297b264b7aa3df38b05f364549950a8311a9b1e07b0451ae6a3dee399217417')}
FF=imageio_ffmpeg.get_ffmpeg_exe()
def sha(src):
 with open(src,'rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def validate():
 refs=[]
 for k,(stem,h) in SOURCES.items():
  file=A/(k+'.wav')
  assert sha(file)==h,file
  refs.append(dict(id=k,page=f'https://bigsoundbank.com/{stem}-s{k}.html',author='Joseph SARDIN',
    transfer=f'https://bigsoundbank.com/UPLOAD/bwf-en/{k}.wav',license='CC0-1.0',path=str(file.relative_to(D)),
    sha256=h,bytes=file.stat().st_size))
 return refs
def decode(num,channels,rate,when,length,eq):
 b=subprocess.check_output([FF,'-nostdin','-hide_banner','-loglevel','error','-threads','1','-filter_threads','1',
  '-ss',str(when),'-i',A/(num+'.wav'),'-t',str(length),'-af',eq,'-ac',str(channels),'-ar',str(rate),'-f','f32le','-'])
 return np.frombuffer(b,'<f4').reshape(-1,channels).copy()
def rms(q):return math.sqrt(np.mean(np.square(q),dtype=np.float64))
def loop(num,start,seconds,hp,lp):
 rate=24000
 # Matched sine/cosine crossfade. End leads directly into the beginning
 # at the original sample spacing. No DC, reversal, or seam restart.
 pad=3*rate
 x=decode(num,2,rate,start,seconds+3,f'highpass=f={hp},lowpass=f={lp},lowpass=f={lp}')
 assert len(x)==seconds*rate+pad,(num,len(x))
 x-=x.mean(0)
 if num=='0641':
  # Retain the space between voices rather than an individual conversation.
  x+=np.roll(x[::-1,::-1],113*rate//7,axis=0)*.53
  x+=np.roll(x[:,::-1],29*rate,axis=0)*.76
  x+=np.roll(x[:,::-1],-(21*rate+10823),axis=0)*.58
 t=np.linspace(0,math.pi*.5,pad,dtype='f')[:,None]
 x[-pad:]=x[-pad:]*np.cos(t)+x[:pad]*np.sin(t)
 x=x[pad:]
 x*=.118/rms(x)
 return np.tanh(x)
# Each location is a peak measured in 10 ms bins. Separate forefoot
# contacts remain on the recording. Edge fades stay outside the transient.
peaks={'0514':[41,74,111,153,181,223,251,286,322,363,393,434,464,505,545,571,606,647,680,721,753,789,824,861,899],
       '0606':[35,69,151,229,306,343,379,595,635,675,754,828,908,948,982,1070,1123,1168,1198,1283,1353,1391,1428,1505,1551,1583,1667,1795,1895,2011,2072,2130,2190,2251,2311,2372],
       '0376':[76,149,253,331,388,470,580,640,719,801,856,919,1003,1089,1141,1201,1268,1349,1400,1497,1593,1651,1730]}
def shoes(num):
 hi,lo={'0514':(82,6450),'0606':(87,7800),'0376':(118,2800)}[num]
 x=decode(num,1,48000,0,36,f'highpass=f={hi},lowpass=f={lo}').reshape(-1)
 pp=peaks[num]
 for i,p in enumerate(pp):
  n=min(30,(pp[i+1]-p if i+1<len(pp)else 33)-5)
  if num=='0376':n=20
  clip=x[(p-6)*480:(p+n)*480].copy()
  clip[:1224]*=np.sin(np.linspace(0,np.pi/2,1224))**2
  tail=math.floor(.34*len(clip))
  clip[-tail:]*=np.cos(np.linspace(0,np.pi/2,tail))**2
  clip*=.142/rms(clip[:8160])
  yield p,np.tanh(clip)
def build(path):
 refs=validate()
 data=path.with_suffix('.part');entries=[]
 with data.open('wb')as out:
  out.write(struct.pack('<8sII',b'S3AC0001',3+sum(len(z)for z in peaks.values()),48000))
  def store(num,kind,x,place):
   assert np.all(np.isfinite(x))
   raw=np.rint(x*30500).astype('<i2')
   out.write(struct.pack('<II',kind,len(x)))
   out.write(raw.tobytes())
   entries.append(dict(id=num,kind=kind,frames=len(x),time=round(place,3),rms=round(rms(raw.astype('f')/32768),5)))
  for kind,(key,start,secs,lo,hi)in enumerate([('0641',27,112,89,1750),('3576',12,127,140,6760),('0544',47,83,237,3440)]):
   store(key,kind,loop(key,start,secs,lo,hi),start)
  for kind,key in enumerate(peaks,3):
   for spot,clip in shoes(key):store(key,kind,clip,spot*.01)
 assert 16e6<data.stat().st_size<44e6
 data.replace(path)
 record=dict(schema=1,bank=str(path.relative_to(D)),sha256=sha(path),bytes=path.stat().st_size,stage='24 kHz stereo',steps='48 kHz mono',sources=refs,segments=entries)
 (A/'index.json').write_text(json.dumps(record,indent=1,ensure_ascii=False)+'\n')
 print(path.name,len(entries),record['bytes'],record['sha256'],flush=True)
if __name__=='__main__':
 f=D/'viewer/build/Soundwalk.ucl'
 if '--check'in sys.argv:
  r=json.loads((A/'index.json').read_text())
  assert r['sources']==validate()and r['sha256']==sha(f)
  print('Checked',len(r['sources']),len(r['segments']))
 else:build(f)
