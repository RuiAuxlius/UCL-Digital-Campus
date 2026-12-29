"""Theatrical mix. Work from 14 uncompressed parts and the pit's directional
energy. The stereo soundtrack keeps the composer's perspective. The 5.1 take
moves its acoustic perspective at the scene changes. Read mix/README.md.
"""
from call_sound import *
import meter
from listen import cp,mono,staves,ir_bands,tap,clamp_gain
from scipy.ndimage import gaussian_filter1d
from scipy.io import wavfile
import subprocess as sp
from scipy.signal import butter,sosfilt
K=['FL','FR','FC','BL','BR']
master=D/'score/Before the Call.wav'
info=read(W/'audition.json')
q=read(W/'sphere.json')
rows=info['metadata']['receivers']
speakers=np.array([-30.,30.,0.,-110.,110.])
order=np.argsort(speakers%360)
ref=(speakers%360)[order].tolist()+[360.]
def pan(az):
 a=az%360
 i=min(4,int(np.searchsorted(ref,a,side='right')-1))
 u=(a-ref[i])/(ref[i+1]-ref[i])
 w=np.zeros(5)
 w[order[i]]=np.cos(.5*math.pi*u)
 w[order[(i+1)%5]]=np.sin(.5*math.pi*u)
 assert np.abs(w@w-1)<1.e-6
 return w
def redirections():
 # 6 elevation rings times 24 equal wedges. High elevations progressively
 # widen into the other channels. Column energy of each map is unity.
 Z,A=q['bins'][:2]
 cov=[]
 for z in range(Z):
  pole=abs((z+.5)*2/Z-1)**2
  for i in range(A):
   a=pan((i+.5)*360/A)
   m=np.outer(a,a)*(1-pole)+np.eye(5)*(.2*pole)
   cov.append(m.ravel())
 cov=np.stack(cov,axis=1)
 assert max(np.abs(cov.reshape(5,5,-1).trace(axis1=0,axis2=1)-1))<1.e-7
 return cov
X=redirections()
def directional(hist,src,mic,rng):
 n=hist.shape[-2]*48
 input=hist.reshape(-1,1400,3)
 energy=(X@input.reshape(len(input),-1)).reshape(5,5,1400,3).transpose(2,3,0,1).copy()
 # Mix pressure by the square root of per-ms directional covariance, once
 # per band. The diagonal sum is the energy in all 144 arrival directions.
 original=input.sum(0,dtype='d')
 error=float(np.max(np.abs(energy.trace(axis1=2,axis2=3)-original).sum(0)/original.sum(0)))
 assert error<1.e-6
 energy=gaussian_filter1d(energy,.772,axis=0)/48.
 L=np.linalg.cholesky(energy+np.eye(5)*1e-30).astype('f')
 noise=ir_bands(rng.standard_normal((n,5),dtype='f'))
 rev=np.zeros((n,5),'f')
 for k,signal in enumerate(noise):
  rev+=np.einsum('bij,bnj->bni',L[:,k],signal.reshape(-1,48,5)).reshape(n,5)
 t=np.arange(n,dtype='f')/SR
 rev[:int(src['first_energy_bin_ms'])*48]=0
 rev[-4800:]*=np.linspace(1.,0.,4800,dtype='f')[:,None]
 # Direction of the source relative to this seat.
 d=np.array(src['at'])-mic['eye']
 right=mic['right'];front=[-right[1],right[0],0.]
 angle=np.degrees(np.arctan2(d@right,d@front))
 # Direct energy and the occlusion approximation are kept out of the tail.
 direct=np.zeros_like(rev);pulse=np.zeros(1000,'f');pulse[0]=1.
 if src['direct_blocked']:pulse=cp.shelf(pulse,1800,'lowpass')*.246
 delay=(src['length']/343.2+(.002 if src['direct_blocked']else 0))*SR
 for i,val in enumerate(pan(angle)):tap(direct[:,i],delay,pulse*val/src['length'])
 return direct,rev,dict(angle_deg=round(float(angle),3),blocked=src['direct_blocked'],delay_smp=round(delay,4),relative_covariance_error=error)
def routes():
 # The cuts and deck events are read from the checked Blender timeline.
 t=np.arange(N,dtype='f')/SR
 def head(shot):return (movie['shots'][shot-1]['frames'][0]-1)/24
 def window(start,length):
  x=soft((t-head(start))/length+.5);return x
 a=window(3,.98);b=window(4,1.25);c=window(6,1.42);p=window(11,1.12);e=window(13,1.3)
 # Share a little of the long view even in the close-up. Let the sound of
 # each room carry through the change in camera rather than chopping a tail.
 blend=np.stack([c-p,a-b+p-e,1-a+b-c+e],axis=1)
 assert blend.min()>=0. and np.max(np.abs(blend.sum(1)-1.))<1.e-5
 blend=blend**.678
 D=.089+blend
 D/=np.maximum(.0001,np.sqrt((D*D).sum(1)))[:,None]
 return D
def emptybus(ch=5):return np.zeros((N,ch),'f')
def add(s,m,out):
 for ch in range(s.shape[1]):cp.convolution(m,s[:,ch],out[:,ch])
def scene():
 assert q['room']==info['metadata']['room'] and q['energy']==file_hash(tmp/'sphere.bin')
 assert file_hash(master)==movie['score_sha256']
 raw=read(tmp/'desks.json')
 assert raw==info['recordings']
 for k,d in enumerate(raw['sha256']):assert file_hash(tmp/('stave%02d.npy'%k))==d
 cues=read(where/'cues.json')
 assert movie['sha256']==cues['source']
 hist=np.memmap(tmp/'sphere.bin',dtype='<f4',mode='r',shape=(3,12,*q['bins']))
 mapping={}
 for i,rec in enumerate(rows):
  name=rec['location'];sides={}
  early=emptybus();returning=emptybus();extras=emptybus();phone=emptybus(2)
  for j,s in enumerate(rec['desks']):
   k=s['source']
   d,h,meta=directional(hist[i,j],s,rec['receiver'],np.random.default_rng(62213+1339*i+53*j))
   factor=clamp_gain(s['length'])
   if k in staves:
    x=mono(k)
    for ch in range(5):
     nz=d[:,ch].nonzero()[0];nz0=int(nz[0])if len(nz)else -1
     if nz0<0:continue
     if len(nz)==2:
      for p in nz:early[p:,ch]+=d[p,ch]*x[:-p]*factor
     else:cp.convolution(x,d[:,ch]*factor,early[:,ch])
    add(h*factor,x,returning)
    del x
   if k in cues['tracks']:
    path=folder/(k+'.npy')
    assert file_hash(path)==cues['tracks'][k]['sha256']
    y=np.load(path)
    # Send relative to the wet/dry level of one desk at this position.
    ir=(d+h*.53)
    scale=1./math.sqrt(float(np.sum(ir*ir)))
    add(ir*scale,y,extras)
    dt,late=np.load(tmp/(name+'-'+k+'.npy'))
    ir=dt+late*.47
    add(ir*(2/np.sum(ir*ir))**.5,y,phone)
   sides[k]=meta
  mapping[name]=sides
  for role,m in [('mic',early),('diffuse',returning),('fx',extras),('ears',phone)]:
   result=folder/(name+'-'+role+'.npy')
   np.save(result,m);print(name,role,round(amp(m),2),round(float(np.max(np.abs(m))),5),flush=True)
  del m,early,returning,extras,phone
 write(folder/'spatial.json',mapping)
def get(kind,ch=5,target=None):
 order=['pit','stalls','circle']
 strength=routes()
 out=emptybus(ch)
 for i,name in enumerate(order):
  a=np.load(folder/(name+'-'+kind+'.npy'),mmap_mode='r')
  assert a.shape==out.shape
  gain=1 if target is None else db(target-amp(a))
  for j in range(0,N,SR):
   k=j+SR
   out[j:k]+=strength[j:k,i,None]*a[j:k]*gain
  del a
 return out
def ff(*args):
 sp.run([cp.FF,'-nostdin','-y','-loglevel','error','-threads','1',*[str(s)for s in args]],check=True)
def metrics(x):
 mean=np.zeros(x.shape[1],'d');rmsv=mean.copy();peak=mean.copy();m=np.zeros((len(mean),len(mean)),'d')
 for i in range(0,len(x),SR):
  u=x[i:i+SR].astype('d')
  mean+=np.sum(u,axis=0);rmsv+=np.sum(u*u,axis=0);peak=np.maximum(peak,np.max(np.abs(u),axis=0))
  m+=u.T@u
 norm=np.sqrt(np.diag(m))
 assert np.all(norm>0)
 corr=m/np.outer(norm,norm)
 return dict(mean=(mean/len(x)).tolist(),rms_dbfs=(10*np.log10(rmsv/len(x))).round(4).tolist(),peak_dbfs=(20*np.log10(peak)).round(4).tolist(),corr=corr.round(4).tolist())
def output(x,title,aim,role):
 assert np.isfinite(x).all()and len(x)==N
 path=folder/(title+' • master.wav')
 ch=x.shape[1];layout='stereo'if ch==2 else'5.1'
 wavfile.write(path,SR,x)
 premix=meter.measure(x)
 g=min(aim-premix['i'],-2.85-premix['tp'])
 a=['-channel_layout',layout,'-i',path,'-af','volume=%.6fdB'%g,'-metadata','title=Before the Call · '+title,'-metadata','album=PROJECT UCL · Bloomsbury Theatre','-ar',SR]
 delivery=where/(title+'.flac')
 ff(*a,'-c:a','flac','-sample_fmt','s32','-bits_per_raw_sample',24,'-ch_layout',layout,delivery)
 encoded=where/(title+'.m4a')
 ff('-i',delivery,'-c:a','aac','-b:a','320k'if ch==2 else'624k','-movflags','+faststart',encoded)
 reports={}
 for j,p in enumerate([delivery,encoded]):
  m=meter.reading(p,ch,length=N)
  print(role,p.name,p.stat().st_size,m,flush=True)
  assert m['tp']< -1.25 and abs(m['i']-aim)<.58 and max(m['peak'])> -13,(m,aim)
  reports[p.suffix[1:]]=dict(file=p.name,sha256=file_hash(p),levels=m)
 # Verify lossless length, quantisation, channel ordering, mean and correlation.
 path2=folder/(role+'-check.raw')
 ff('-i',delivery,'-f','f32le','-c:a','pcm_f32le',path2)
 check=np.memmap(path2,'<f4','r').reshape(-1,ch)
 assert len(check)==N
 delta=max(float(np.abs(x[i:i+SR]*db(g)-check[i:i+SR]).max())for i in range(0,N,SR))
 assert delta<1.e-6,delta
 stats=metrics(check)
 check._mmap.close();path2.unlink()
 return dict(mixes=reports,role=role,pre=premix,gain_db=g,layout=layout,frames=N,channels=ch,lossless_max_error=delta,**stats)

def ends(x):
 # Composer's decay length, without a truncation at the end of the reel.
 a,b=round(.214*SR),round(2.62*SR)
 x[:a]*=soft(np.linspace(0.,1.,a,dtype='f'))[:,None]
 x[-b:]*=soft(np.linspace(1.,-.021,b,dtype='f'))[:,None]
 return x
def printmix():
 assert movie['score_sha256']==file_hash(master)
 spect=read(folder/'spatial.json')
 sr,s=wavfile.read(master)
 assert sr==SR and s.dtype==np.int32 and s.shape==(N,2)
 s=s.astype('f')*2.**-31
 reports={};marks=[]
 fx=cp.shelf(get('ears',2),34.,'highpass')
 fx=ends(fx)
 fx*=db(-44.75-amp(fx))
 # Print the SFX at its actual mix level, without loudness normalisation.
 fpath=folder/'fx.wav';wavfile.write(fpath,SR,fx)
 fxout=where/'Foley.flac'
 ff('-i',fpath,'-c:a','flac','-sample_fmt','s32','-bits_per_raw_sample',24,fxout)
 reports['effects']=dict(file=fxout.name,sha256=file_hash(fxout),levels=meter.reading(fxout,2,length=N))
 for h in movie['shots']:
  a,b=h['frames'];u=slice((a-1)*2000,b*2000)
  marks.append(dict(shot=h['name'],frames=h['frames'],score=round(amp(s[u]),3),
    fx=round(amp(fx[u]),3),difference=round(amp(s[u])-amp(fx[u]),3)))
 print('Stereo bed and effects',amp(s),amp(fx),flush=True)
 reports['stereo']=output(s+fx,'Screen',-17.6,'stereo')
 del fx
 # Balance the five directions with the composed stereo pair. Rebalance
 # the direct desks by seat before weighting the three listening positions.
 room=get('diffuse',target=-30.95)
 room+=get('mic',target=-29.64)
 room+=get('fx')*1.28
 room=ends(cp.shelf(room,35.,'highpass'))
 room[:,2]*=.851
 room[:,3:]*=1.24
 stages=emptybus(6)
 stages[:,0:2]=s*.803+room[:,:2]
 stages[:,2]=room[:,2]+.114*(s[:,0]+s[:,1])
 stages[:,4:6]=room[:,3:5]
 # The sub channel is a supplement. Keep all musical fundamentals in
 # the main channels. Small cue for the moving deck; no full-band send.
 low=.064*s.sum(1)+.029*room.sum(1)
 lift=np.load(folder/'lift.npy')
 low+=.911*lift
 stages[:,3]=cp.shelf(low,[31.,83.],'bandpass',3)
 del s,low,lift,room
 for i in range(0,N,SR):
  a=stages[i:i+SR]
  mag=np.abs(a)
  a[:]=np.sign(a)*(np.minimum(mag,.534)+.241*np.tanh(np.maximum(0.,mag-.534)/.241))
 reports['spatial']=output(stages,'Theatre 5.1',-18.75,'surround')
 del stages
 report=dict(meter_controls=meter.check(),pressure='Directional energy on 24 azimuth sectors by six elevation rings, three frequency groups, 1 ms windows. Authorial balance of acoustic perspectives.',
   master=file_hash(master),film=movie['sha256'],bins=q['energy'],timing=file_hash(where/'cues.json'),mapping=spect,
   order=['FL','FR','FC','LFE','BL','BR'],positions=marks,deliveries=reports)
 write(where/'checks.json',report)
if __name__=='__main__':
 if '--print-only'not in sys.argv:scene()
 if '--response-only'not in sys.argv:printmix()
