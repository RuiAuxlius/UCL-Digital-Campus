"""Render the independent listening study from the desk recordings.
The theatrical edit retains the original music timing. These auralisations
are for position comparisons. They include propagation delay.
"""
from extract import *
import math,subprocess as sp,argparse,base64
sys.path.insert(0,str(D/'score'))
from air import call
import chamber_play as cp
from scipy.ndimage import gaussian_filter1d
from scipy.signal import butter,sosfilt
from scipy.io import wavfile
rate=48000;frames=42*rate
assert cp.SR==rate
# A 14-stave film score uses the centres of the corresponding instruments.
# Harp, glockenspiel and the bassoon lines share the nearest desk by family.
staves=['grand','grand','keyboard','cello','viola','violin','drums','reed','flute','cello','violin','reed','horn','drums']
def obtain():
 m=call();cp.p.Q=m.q
 ref=read(D/'score/Before the Call.performance.json')
 notes={}
 for note in ref:
  notes.setdefault(note['part'],[]).append(note)
 assert len(m.events)==len(ref)==202 and len(staves)==len(notes)==14
 all_t=[]
 for i,key in enumerate(staves):
  rng=np.random.default_rng(m.seed*101+i)
  lane=np.zeros((frames,2),'f');marks=[]
  for event in [a for a in m.events if a['part']==i]:
   t,wav,sample,pitch=cp.desk(event,rng)
   cp.add(lane,wav,t);marks.append(round(t*rate))
   all_t.append((event['part'],event['n'],sample,round(t*rate)))
  assert sorted(marks)==sorted(a['start_sample']for a in notes[i])
  mono=lane.mean(axis=1);del lane
  np.save(tmp/('stave%02d'%i),mono)
  cp.raw.cache_clear()
  print('recording',i,key,len(marks),flush=True)
 assert sorted(all_t)==sorted((e['part'],e['n'],e['file'],e['start_sample'])for e in ref)
 write(tmp/'desks.json',{'performance':file_hash(D/'score/Before the Call.performance.json'),'frames':frames,'mapping':staves,
       'sha256':[file_hash(tmp/('stave%02d.npy'%i))for i in range(len(staves))]})
def mono(key):
 x=np.zeros(frames,'f')
 for i,k in enumerate(staves):
  if k==key:x+=np.load(tmp/('stave%02d.npy'%i))
 return x
def energy_db(e):return 10.*np.log10(np.maximum(e,1.e-13))
def source_db(v):return float(energy_db(np.mean(np.square(v),dtype='d')))
def ir_bands(x):
 # Analysis bands are intentionally wide, to avoid presenting spurious
 # narrow band information from the coarse material assumptions.
 return [cp.shelf(x,416.,'lowpass',2),cp.shelf(x,[416.,2794.],'bandpass',2),cp.shelf(x,2794.,'highpass',2)]
def delays(azimuth,ear):
 angle=azimuth*ear
 return -angle*.088/343.2*rate,[1.+angle*.083,1.+angle*.231,1.+angle*.427]
def tap(out,pos,signal):
 # Fractional stereo delays by first-order window overlap.
 j=math.floor(pos);w=pos-j
 for k,g in [(j,1-w),(j+1,w)]:
  start=max(0,k);end=min(len(out),k+len(signal))
  if end>start:out[start:end]+=g*signal[start-k:end-k]
def response(q,b,seed):
 rng=np.random.default_rng(seed)
 # Sub-bin diffusion. Energies refer to mean square pressure over each
 # histogram cell, so square-root the density before pressure synthesis.
 length=b.shape[1]*48;direct=np.zeros((length,2),'f')
 late=direct.copy()
 close=np.zeros(768,'f');close[0]=1.
 path=q['length'];d=close
 lo=.0
 if q['direct_blocked']:
  # A muffled contribution stands in for diffraction behind the pit lip.
  # Its gain and cutoff are artistic controls; the ray tracer did not
  # model diffraction and reports blocked paths as such.
  d=cp.shelf(d,1687.,'lowpass')*.267
  lo=.00195
 parts=ir_bands(d)
 for j,ear in enumerate([-1,1]):
  shift,gains=delays(q['side'],ear)
  g=sum(p*k for p,k in zip(parts,gains))
  tap(direct[:,j],(path/343.2+lo)*rate+shift,g/path)
 for k in range(len(b)):
  side=(k+.5)*2/len(b)-1
  voiced=gaussian_filter1d(b[k].astype('f'),.97,axis=0)
  noise=ir_bands(rng.standard_normal(length,dtype='f'))
  # Do not normalise away the relative bandwidths of the three groups.
  lines=[n*np.repeat(np.sqrt(np.maximum(0.,ch/48)),48) for n,ch in zip(noise,voiced.T)]
  for j,ear in enumerate([-1,1]):
   shift,shades=delays(side,ear)
   tap(late[:,j],shift,sum(p*k for p,k in zip(lines,shades)))
 # No reflection may precede the earliest visible route, allowing for
 # first-order bin rounding and the ±0.088 m ear offset.
 late[:max(0,int(q['first_energy_bin_ms']*48)-13)]=0.
 late[-3840:]*=np.linspace(1.,0.,3840,dtype='f')[:,None]
 return direct,late
def kernels(study,energy):
 shape=(len(study['receivers']),len(study['receivers'][0]['desks']),12,1400,3)
 bins=np.memmap(energy,dtype='<f4',mode='r',shape=shape)
 assert file_hash(energy)==study['energy']
 for j,r in enumerate(study['receivers']):
  for i,t in enumerate(r['desks']):
   d,v=response(t,bins[j,i],6019+817*j+53*i)
   name=r['location']+'-'+t['source']
   np.save(tmp/(name+'.npy'),np.stack([d,v]))
   yield name
def binaural(x,kernel,out):
 for k in range(2):cp.convolution(x,kernel[:,k],out[:,k])
def mix(location,study):
 src=next(r for r in study['receivers'] if r['location']==location)
 out=np.zeros((frames,2),'f')
 rows={}
 for k in dict.fromkeys(staves):
  x=mono(k)
  spec=next(t for t in src['desks'] if t['source']==k)
  d,l=np.load(tmp/(location+'-'+k+'.npy'))
  # Retain geometric balance within a musical mix. The capped distance
  # normalisation stops a desk beside the pit listener obscuring the band.
  factor=clamp_gain(spec['length'])
  ir=(d+l*.51)*factor
  rows[k]=dict(gain=round(factor,6),direct_blocked=spec['direct_blocked'],
        early_db=round(float(energy_db(np.sum(d*d)*.5)),3),reflected_db=round(float(energy_db(np.sum(l*l)*.5)),3))
  binaural(x,ir,out)
  del x
 print(location,'free and reflected',source_db(out),flush=True)
 out=cp.shelf(out,39.,'highpass')
 out[:10368]*=cp.soft(np.linspace(0,1,10368,dtype='f'))[:,None]
 out[-123840:]*=cp.soft(np.linspace(1,-.007,123840,dtype='f'))[:,None]
 out*=cp.db(-18.9-source_db(out))
 for i in range(0,frames,rate):
  chunk=out[i:i+rate]
  mag=np.abs(chunk)
  chunk[:]=np.sign(chunk)*(np.minimum(mag,.466)+.302*np.tanh(np.maximum(0.,mag-.466)/.302))
 assert np.isfinite(out).all()
 return out,rows
def clamp_gain(path):return float(np.clip((path/7.)**.32,.55,1.15))
def ff(args):
 sp.run([cp.FF,'-hide_banner','-nostdin','-loglevel','error','-threads','1','-y',*map(str,args)],check=True)
def bounce(key,x,sub):
 tmpraw=tmp/(key+'.wav');wavfile.write(tmpraw,rate,x)
 stem='Before the Call · '+key.title()
 dest=W/(stem+'.m4a')
 meter=cp.readings(tmpraw,tmp/(key+'-premaster.log'))
 g=min(-17.6-meter['i'],-2.8-meter['tp'])
 ff(['-i',tmpraw,'-af','volume=%.6fdB'%g,'-c:a','aac','-ar',rate,'-b:a','288k','-metadata','title='+stem,'-metadata','album=Bloomsbury • Three seats','-movflags','+faststart',dest])
 m=cp.readings(dest,tmp/(key+'-mix.log'))
 assert m['tp']< -1.21 and -21.0<m['i']<-15.9,m
 print(key,m,flush=True)
 return dict(key=key,filename=dest.name,sha256=file_hash(dest),levels=m,trim_db=round(g,4),parts=sub)
def publish(tag='house',redo=True):
 study=read(tmp/('trace-'+tag+'.json'))
 if redo:obtain()
 info=read(tmp/'desks.json')
 assert info['performance']==file_hash(D/'score/Before the Call.performance.json')and info['mapping']==staves
 for i,h in enumerate(info['sha256']):assert file_hash(tmp/('stave%02d.npy'%i))==h
 assert len(list(kernels(study,tmp/('energy-'+tag+'.bin'))))==36
 m=[]
 for key in ['pit','stalls','circle']:
  out,details=mix(key,study)
  m.append(bounce(key,out,details));del out
 write(W/'audition.json',dict(metadata=study,recordings=info,prints=m))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--reuse',action='store_true')
 p.add_argument('--sources',action='store_true');p.add_argument('--tag',default='house')
 a=p.parse_args()
 if a.sources:obtain()
 else:publish(a.tag,not a.reuse)

