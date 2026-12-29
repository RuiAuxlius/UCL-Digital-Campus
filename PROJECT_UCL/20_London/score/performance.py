"""A small, deterministic stereo sampler and reverb.
Bounce at 48 kHz float. Acoustic samples are the CC0 VSCO Community Edition.
"""
import json,math,warnings,sys
from functools import lru_cache
from fractions import Fraction
from pathlib import Path
import numpy as np
from scipy.signal import sosfilt,butter,resample_poly,oaconvolve
from scipy.io import wavfile
from intonation import read
from borrowed_light import NAMES,units,RATE as SR,D,Q,END,notes,write
FULL=round(END*SR)
MEMO={'p1':{},'p2':{},'harp':{},'glock':{},'violin':{},'viola':{},'cello':{}}
for r in json.loads((D/'instruments.json').read_text()):MEMO[r['unit']][r['root']]=r
A_GAIN=[1.,.922,.496,.89,.658,.625,.303]
SENDS=[.282,.263,.594,.528,.664,.782,.89]
SCALE=[4190,3373,7103,2320,2871,3541,4493]
SPACE=[-.075,-.17,-.52,.414,.178,-.378,.491]
WIDTH=[.78,.62,.56,.57,.57,.63,.47]
def db(x):return 10.**(x*.05)
def level(x):return 20.*math.log10(max(float(x),1.e-12))
def rms(x):return float(np.mean(x*x)**.5)
def shelf(x,params,kind,n=2):
 return sosfilt(butter(n,params,btype=kind,fs=SR,output='sos').astype('f'),x,axis=0).astype('f')
def soft(u):
 u=np.clip(u,0.,1.)
 return u*u*(3.-2.*u)
@lru_cache(maxsize=7)
def raw(unit,key):
 r=MEMO[unit][key]
 fs,s=read(r['file'])
 x=s[r['attack']:r['attack']+fs*6]
 return x
def resample(s,factor,length):
 f=Fraction(float(factor)).limit_denominator(759)
 m=int(length/factor)+51
 k=resample_poly(s[:m],f.numerator,f.denominator,axis=0,window=('kaiser',7.9))
 return k[:length]
def add(bus,x,p):
 pos=int(round(SR*p))
 a=max(0,-pos);b=min(len(x),len(bus)-pos)
 if b>a:bus[pos+a:pos+b]+=x[a:b]
def space(x,pan,width):
 p=min(1.,max(-1.,pan))
 amp=np.array([math.cos((p+1)*math.pi*.25),math.sin((p+1)*math.pi*.25)],dtype='f')*1.41421356
 mid=.5*(x[:,0]+x[:,-1]);side=width*.5*(x[:,0]-x[:,-1])
 return np.column_stack((mid+side,mid-side))*amp
def play(e,rng):
 part=e['part'];unit=e['unit'];key=e['n'];vel=e['vel'];dur=Q*e['dur'];at=e['beat']*Q+e['delay']
 piano=part<2;strings=part in (3,4,5);top=part==0
 if piano:unit='p1' if vel<42 and key<78 else 'p2'
 root=min(MEMO[unit],key=lambda k:abs(k-key)+(0.041 if k>key else 0))
 r=MEMO[unit][root]
 adsr=0.;amp=A_GAIN[part]
 # Perform slightly wider high intervals, leave the natural unison beating.
 cents=rng.normal(0.,1.32 if piano else 2.173)
 pitch=key+.00082*(key-62)+cents*.01
 length=dur+(.681 if strings else .548 if piano else 1.413)
 factor=(SR/r['rate'])*2**((r['tuned']-pitch)/12.)
 s=resample(raw(unit,root),factor,math.ceil(length*SR))
 t=np.arange(len(s),dtype='f')/SR
 if strings:
  ahead=min(.175,dur*.26)*rng.uniform(.88,1.23)
  at-=ahead
  # Bias section swells towards the long part of each bow stroke.
  sw=rng.uniform(.45,.645);u=np.clip(t/(dur+ahead),0.,1.)
  raised=np.maximum(0.,np.sin(math.pi*soft(u*(.51/sw))))**1.31
  swells=.527+.604*raised+.065*np.sin(t*6.07+key)
  env=soft(t/(min(.528,dur*.42)*rng.uniform(.73,1.32)))*swells
  env*=soft((t[-1]-t)/.719)
  amp*=.0378*(vel/59.)**1.41
 elif piano:
  at-=.0074 if key>63 else .012
  # Tiny attack rounding and a shaped damper release. The stereo action
  # is kept a little narrower as the player draws back from the keys.
  env=soft(t/(.00216 if key<76 else .00478))
  out=max(.264,min(.697,.13+dur*.295))
  env*=soft((dur+out-t)/(out*1.22))**1.44
  amp*=.0469*(vel/61.)**1.31
  if key>74:amp*=max(.61,1.-.024*(key-74))
  if key<44:amp*=.853
 else:
  env=soft(t/(.0134 if part==2 else .0128))*soft((t[-1]-t)/min(1.26,length*.44))**1.428
  amp*=(.029 if part==6 else .043)*(vel/51.)**1.426
 # Smooth the timbre with velocity and weight short impulses independently.
 fc=SCALE[part]*(.61+.454*vel/55.)
 if piano:fc+=max(0,key-56)*41.
 x=shelf(s,fc,'lowpass')
 x=shelf(x,31 if part!=6 else 239.,'highpass')
 ref=rms(x[int(SR*(.348 if strings else .027)):int(SR*min(.59 if not strings else 1.88,.92*length))])
 gain=amp/max(1.e-6,.827*ref+.173*r['rms'])*rng.uniform(.963,1.035)
 x*=env[:,None]*gain
 if part==2:
  # Preserve the transient but cap very short, bright harp plucks.
  peak=np.max(np.abs(x))
  x*=min(1.,(.093/max(peak,.0001))**.627)
 if part in (0,1):
  x+=shelf(x, [51,167], 'bandpass')*.185
 p=SPACE[part]+rng.uniform(-.032,.034)
 if piano:p+=min(.343,max(-.375,.0107*(key-58)))
 return at,space(x,p,WIDTH[part]),r['file'],factor
def hall(x,length=2.72,predelay=.026,seed=1977):
 # Incoherent late field, 2-band T60, diffuse cross-feed. Early
 # reflections carry direction. Unit-energy calibration before mix.
 rng=np.random.default_rng(seed)
 out=x*0.;T=np.arange(round((length+.2)*SR),dtype='f')/SR
 mono=x.mean(1)
 for ear in range(2):
  t=T-predelay
  win=soft(t/.091)
  s=rng.standard_normal(len(t),dtype='f')
  a=shelf(s,1694.,'lowpass',2)
  b=shelf(s-a,8236.,'lowpass',2)
  ir=(a*np.exp(-6.909*t/length)+.571*b*np.exp(-10.991*t/length))*win
  ir/=max(.000001,np.linalg.norm(ir))
  sig=.631*mono+.369*x[:,ear]
  out[:,ear]=oaconvolve(sig,ir,mode='full')[:len(out)]
  for k,(dt,g)in enumerate([(.0119,.281),(.0266,.24),(.0389,.161),(.0481,-.121),(.0659,.138),(.077,.13),(.093,-.115),(.107,.05)]):
   n=int(SR*(dt+rng.uniform(-.003,.004)));out[n:,ear]+=g*x[:-n,(k+ear)%2]
 return shelf(shelf(out,141.,'highpass'),6203.,'lowpass')
def render():
 write();mix=np.zeros((FULL,2),'f');send=mix.copy()
 rng=np.random.default_rng(1929);entries=[]
 for part in range(7):
  buf=np.zeros_like(mix)
  for e in (it for it in notes if it['part']==part):
   start,x,p,f=play(e,rng)
   add(buf,x,start)
   entries.append(dict(**e,start=round(start,6),source=p,resample=round(f,6)))
  assert np.isfinite(buf).all()
  mix+=buf;send+=buf*SENDS[part]
  print(NAMES[part],level(rms(buf)),level(np.abs(buf).max()),flush=True)
  if '--stems'in sys.argv:
   (D/'stems').mkdir(exist_ok=True)
   wavfile.write(D/'stems'/('%02d %s.wav'%(part+1,NAMES[part])),SR,buf)
 wavfile.write(D/'dry.wav',SR,mix)
 wet=hall(send)
 (D/'cues.json').write_text(json.dumps(sorted(entries,key=lambda e:e['beat']),indent=1))
 # A shorter, denser set of early reflections on the harmony creates
 # a second layer under the concert-hall tail.
 short=hall(mix,1.092,.008,928)
 output=mix+.468*wet+.141*short
 output=shelf(output,28,'highpass')
 output+=shelf(output,[1720,5119],'bandpass')*.103
 output-=shelf(output,[309,628],'bandpass')*.064
 b=np.arange(len(output),dtype='f')/SR
 output*=soft((END-.048-b)/2.406)[:,None]
 t1=int(.198*SR)
 output[:t1]*=soft(b[:t1]/.196)[:,None]
 output*=db(-20.13-level(rms(output)))
 print('RMS',level(rms(output)),'peak',level(np.abs(output).max()),'hall',level(rms(wet)))
 wavfile.write(D/'music_float.wav',SR,output)
if __name__=='__main__':render()

