"""Performance and small-space mix of the companion scores.
See score/air.py for the concert-pitch parts. Uses the same 48 kHz instrument
rack as Borrowed Light with three solo winds and two string pizzicato desks.
The room response is rendered a block at a time for unified-memory machines.
"""
import math,subprocess as sp,sys,os,wave,re,json,hashlib
from pathlib import Path
from fractions import Fraction
import numpy as np
from scipy.fft import rfft,irfft,next_fast_len
import imageio_ffmpeg
import performance as p
from performance import D,SR,shelf,raw,rms,db,soft,level,resample,space,add
from air import titles
from scipy.io import wavfile
FF=imageio_ffmpeg.get_ffmpeg_exe()
for r in json.loads((D/'chamber.json').read_text()):p.MEMO.setdefault(r['unit'],{})[r['root']]=r
if (D/'pit_band.json').is_file():
 for r in json.loads((D/'pit_band.json').read_text()):p.MEMO.setdefault(r['unit'],{})[r['root']]=r
# pan, dry RMS, close roll-off frequency, high pass, spatial width, room,
# note-on lead, end release. Placement as heard from about the seventh row.
chairs={
 'reed':(.081,.0416,5390,121.,.316,.633,.049,.098),
 'silver':(-.178,.0381,7118,258.,.376,.68,.047,.118),
 'vc_pz':(.323,.0321,4208,46.,.631,.45,.018,.425),
 'vn_pz':(-.398,.0264,7021,96.,.56,.502,.018,.307),
  'horn':(.278,.0361,4330,77.,.55,.772,.069,.175),
 'susp':(-.383,.0125,12340,378.,.63,.777,.019,.838),
 'fagotto':(.275,.0354,3440,44.,.349,.586,.065,.121)}
def desk(e,rng):
 if e['part']<7:
  return p.play(e,rng)
 u=e['unit'];key=e['n'];v=e['vel'];dur=p.Q*e['dur'];t0=p.Q*e['beat']+e['delay']
 pan,gain,corner,hipass,width,_,lead,tail=chairs[u]
 bowed=u.endswith('pz')
 root=min(p.MEMO[u],key=lambda j:abs(j-key)+(.078 if j>key else 0.))
 r=p.MEMO[u][root]
 tune=key+.0011*(key-63)+rng.normal(0.,.0156)
 f=(SR/r['rate'])*2.**((r['tuned']-tune)/12.)
 lead=min(lead*rng.uniform(.95,1.06),dur*.24)
 end=tail*rng.uniform(.84,1.22)
 length=dur+lead+end
 s=resample(raw(u,root),f,int(SR*length))
 t=np.arange(len(s),dtype='f')/SR
 if u=='susp':
  # Preserve the entire mallet transient and the unlooped roll. Its crest
  # is 3.333 s into this take. Reference the loudest part of the swell.
  vel=(v/53.)**1.46
  shape=soft(t/.003)*soft((t[-1]-t)/end)
  start,stop=(2.825,3.70) if key==55 else (.012,.328)
 elif not bowed:
  # Keep the natural breath and pitch instability. Rise through a phrase
  # rather than splicing a flat loop or repeating the end of a sample.
  swell=rng.uniform(.405,.637)
  a=np.clip(t/(dur+lead),0.,1.)
  bell=np.exp(-((a-swell)/.357)**2)
  shape=(.842+.204*bell+.041*np.sin(t*8.671+key))
  shape*=soft(t/(lead*rng.uniform(1.04,1.83)))*soft((t[-1]-t)/(end*1.36))
  shape*=1.-.108*soft((a-.751)/.212)
  vel=(v/53.)**1.355
  if u=='silver':vel*=min(1.,max(.64,1.-.024*(key-74)))
  if u=='reed'and key>=73:vel*=.936
  start,stop=.172,.72
 else:
  shape=soft(t/.0084)*soft((t[-1]-t)/(end*1.11))
  vel=(v/52.)**1.48
  start,stop=.021,.362
 x=shelf(s,(.651+.35*v/56.)*corner,'lowpass')
 x=shelf(x,hipass,'highpass')
 ref=rms(x[int(SR*start):int(SR*min(stop,float(t[-1])*.925))])
 g=gain*vel/max(1.e-6,.891*ref+.109*r['rms'])*rng.uniform(.963,1.044)
 x*=shape[:,None]*g
 if bowed:x*=min(1.,(.127/max(np.max(np.abs(x)),.001))**.763)
 return t0-lead,space(x,pan+rng.uniform(-.023,.023),width),r['file'],f
def convolution(x,kernel,dst):
 # Overlap-add in blocks. A single F32 room tail is shared by all desks.
 block=2**17;fft=next_fast_len(len(kernel)+block-1)
 h=rfft(kernel,n=fft)
 for k in range(0,len(x),block):
  a=irfft(rfft(x[k:k+block],n=fft)*h,n=fft)
  n=min(len(x)-k,len(a))
  dst[k:k+n]+=a[:n]
def room(sig,amount,output,seed,length,predelay):
 rng=np.random.default_rng(seed)
 t=np.arange(round((length+.2)*SR),dtype='f')/SR-predelay
 for ear in range(2):
  w=soft(t/.085)
  n=rng.standard_normal(len(t),dtype='f')
  low=shelf(n,1933.,'lowpass')
  hi=shelf(n-low,7808.,'lowpass')
  ir=(low*np.exp(-6.909*t/length)+.617*hi*np.exp(-11.617*t/length))*w
  ir*=1./max(.00001,np.linalg.norm(ir))
  # Left and right input each have a direct and a diffuse component.
  x=.715*sig[:,ear]+.285*sig[:,1-ear]
  a=np.zeros(len(sig),'f')
  convolution(x,ir,a)
  del x
  for j,(dt,g)in enumerate([(.010,.293),(.019,.260),(.031,-.201),(.046,.134),(.057,-.143),(.069,.109),(.087,-.119),(.097,.066)]):
   n=int(SR*(dt+rng.uniform(-.003,.003)))
   a[n:]+=g*sig[:-n,(ear+j)%2]
  a=shelf(a,122.,'highpass')
  a=shelf(a,6851.,'lowpass')
  output[:,ear]+=amount*a
  del a
def readings(path,log):
 with log.open('wb')as dest:
  sp.run([FF,'-hide_banner','-nostdin','-i',path,'-af','ebur128=peak=true','-f','null','-'],check=True,stderr=dest)
 text=log.read_text().split('Summary:')[-1]
 return dict(zip(('i','range','tp'),[float(re.search(pattern+r'\s*(-?[\d.]+)',text).group(1))for pattern in ('I:','LRA:','Peak:')]))

def print_take(m,stems=False,variant=''):
 p.Q=m.q
 n=m.duration*SR
 out=D.parent/'tmp'/'audio'
 out.mkdir(parents=True,exist_ok=True)
 name=m.name+variant
 # Use a fixed per-desk salt so changing one line doesn't change other desks.
 bus=np.zeros((n,2),'f');aux=np.zeros_like(bus)
 events=[]
 for i in range(len(titles)):
  rows=[r for r in m.events if r['part']==i]
  if not rows:continue
  rng=np.random.default_rng(m.seed*101+i)
  buf=np.zeros_like(bus)
  room_send=p.SENDS[i] if i<7 else chairs[rows[0]['unit']][-3]
  for e in rows:
   at,v,f,g=desk(e,rng)
   assert np.isfinite(v).all() and np.max(abs(v))<1.4
   add(buf,v,at)
   events.append(dict(**e,start_sample=round(at*SR),file=f,resample=round(g,7),tonal_samples=len(v),peak_db=round(level(np.abs(v).max()),3)))
  bus+=buf;aux+=buf*room_send
  if stems:
   stemFolder=D/'stems'/name;stemFolder.mkdir(exist_ok=True,parents=True)
   wavfile.write(stemFolder/('%02d %s.wav'%(i+1,titles[i])),SR,buf)
  print('%-22s  %4d notes   RMS %5.1f   peak %5.1f'%(titles[i],len(rows),level(rms(buf)),level(np.abs(buf).max())),flush=True)
  del buf
 raw.cache_clear()
 (D/(name+'.performance.json')).write_text(json.dumps(sorted(events,key=lambda e:e['start_sample']),ensure_ascii=False,indent=1))
 room(aux,.505,bus,2002,2.682,.0291)
 del aux
 close=bus.copy()
 room(close,.136,bus,1534,1.03,.0083)
 del close
 bus=shelf(bus,30.,'highpass')
 bus+=.088*shelf(bus,[1588.,4368.],'bandpass')
 bus-=.065*shelf(bus,[282.,580.],'bandpass')
 l=round(2.62*SR);edge=round(.214*SR)
 bus[:edge]*=soft(np.linspace(0.,1.,edge,dtype='f'))[:,None]
 bus[-l:]*=soft(np.linspace(1.,-.021,l,dtype='f'))[:,None]
 assert np.all(np.isfinite(bus))
 bus*=db(-19.-level(rms(bus)))
 # Only soften the top of the waveform. Preserve the articulation and room decay.
 for k in range(0,n,SR):
  x=bus[k:k+SR]
  over=np.maximum(np.abs(x)-.491,0.)
  x[:]=np.sign(x)*(np.minimum(abs(x),.491)+.267*np.tanh(over/.267))
 rawwav=out/(name+'.wav')
 wavfile.write(rawwav,SR,bus);del bus
 pre=readings(rawwav,out/(name+'-raw.log'))
 gain=min(-17.6-pre['i'],-2.33-pre['tp'])
 print('Premaster',pre,'trim',round(gain,2))
 target=D/(name+'.wav')
 def publish(src,codec,dst):
  sp.run([FF,'-nostdin','-v','error','-y','-i',src,*codec,'-metadata','title='+name,'-metadata','album=UCL • The London Scores','-ar',str(SR),'-ac','2',dst],check=True)
 publish(rawwav,['-af','volume=%.6fdB'%gain,'-c:a','pcm_s24le'],target)
 with wave.open(str(target),'rb')as f:assert (f.getsampwidth(),f.getframerate(),f.getnframes(),f.getnchannels())==(3,48000,n,2)
 actual=readings(target,D/(name+'.levels.log'))
 assert -29.<actual['i']<-15 and actual['tp']<=-1.9
 print(name,'Printed',actual,n,'samples',flush=True)
 publish(target,['-c:a','aac','-b:a','288k','-movflags','+faststart'],D/(name+'.m4a'))
 (D/(name+'.print.json')).write_text(json.dumps(dict(levels=actual,samples=n,rate=SR,peak_trim_db=gain,
  sha256=hashlib.sha256(target.read_bytes()).hexdigest(),events=len(m.events),tracks=len(set(e['part']for e in m.events))),indent=2))
if __name__=='__main__':
 import air
 m=air.call() if 'pit' in sys.argv else air.meridian() if 'day' in sys.argv else air.bedford()
 m.write();print_take(m,'--stems'in sys.argv)

