"""Overtones with a room return following the six virtual microphone positions.
This soundtrack is a creative mix, not a recording or a measured impulse.
"""
from pathlib import Path
import argparse,hashlib,math,sys,tempfile,json,wave,subprocess as sp
import numpy as np
import overtones16 as R
from overtones16 import W,V,PCM,LOG,D,FF,N,A,J,B
from pressure import wait_for_view
c=R.P.c
RATE=48000;S=2000;NN=S*N
FOLEY=W/'Outside.f32';PRINT=W/'Overtones mix.wav';LOGFILE=LOG/'Mix16.json'
def field(edit,check):
 bg=B/'Soundwalk.ucl'
 assert J.sha(bg)==J.load(D/'score/library/Ambience/index.json')['sha256']
 engine=c.compile_stroll()
 plan=dict(input=J.sha(A.RECORD),bank=J.sha(bg),engine=J.sha(engine),handles=7,samples=NN,clips=[])
 path=LOG/'Locations16.json'
 if check:
  old=J.load(path)
  assert all(old[k]==v for k,v in plan.items()if k!='clips') and old['sha256']==J.sha(FOLEY)
  assert len(old['clips'])==18 and sum(r['samples']for r in old['clips'])==NN
  return old
 pad=7;t=pad*S;theta=np.linspace(0.,.5*math.pi,t*2,endpoint=False,dtype='f')
 total=np.zeros((NN+t*2,2),'f')
 with tempfile.TemporaryDirectory(dir=W)as fd:
  out=Path(fd)/'sound.f32'
  for item in edit['items']:
   n=item['end']*S;at=(item['first']-1)*S
   wait_for_view()
   args=[engine,A.WEST,A.stage(1)/item['file'],'1',str(item['end']),str(item['weather']),'0','0',
         out,bg,str(item['id']),'-1',str(pad)]
   fx=c.checked(args);x=np.fromfile(out,'<f4').reshape(-1,2)
   assert len(x)==n+2*t and np.isfinite(x).all()
   vol=20.*math.log10(max(1.e-8,float(np.sqrt(np.mean(x*x)))))
   spot=item['shot']
   db=-32.8 if spot in (8011,8017,8024)else -39.6 if spot<8025 else -43.64
   adj=min(6.,db-vol)
   x*=10**(adj/20.)
   x[:2*t]*=np.sin(theta[:,None]);x[-2*t:]*=np.cos(theta[:,None])
   total[at:at+len(x)]+=x
   plan['clips'].append(dict(shot=spot,source=item['id'],at=at,samples=n,rms=round(vol,4),trim=round(adj,4),info=fx.stderr.decode().strip()))
 total[t:-t].tofile(FOLEY);plan['sha256']=J.sha(FOLEY);plan['level']=c.levels(FOLEY,True)
 assert -60<plan['level']['lufs']<-24 and plan['level']['peak']<-4
 J.save(path,plan);print('Foley',plan['level'],flush=True)
 return plan
def wavein(file):
 with wave.open(str(file),'rb')as f:
  assert (f.getframerate(),f.getsampwidth(),f.getnchannels(),f.getnframes())==(RATE,3,2,NN)
  x=np.frombuffer(f.readframes(NN),'u1').reshape(-1,3).astype('i4')
  return ((x[:,2]<<24)|(x[:,1]<<16)|(x[:,0]<<8)).astype('f').reshape(-1,2)/np.float32(2**31)
def acoustics(dry,edit,receipt):
 sys.path.insert(0,str(D/'acoustics'))
 import listen
 from scipy.signal import oaconvolve
 responses=W/'reflections.f32'
 assert receipt['edit']==J.sha(A.RECORD) and receipt['sha256']==J.sha(responses)
 hist=np.fromfile(responses,'<f4').reshape(6,12,1400,3)
 mono=dry.mean(axis=1)
 wet=np.zeros_like(dry)
 # A return goes up when the optical axis moves inside. At the doorway
 # give the new sound a brief overlap with the preceding diffuse response.
 starts={r['shot']:r['first']-1 for r in edit['items']}
 index=[8012,8015,8018,8021,8025,8028]
 points=[S*starts[k]for k in index]+[NN+RATE]
 notes=[];handle=int(.598*RATE)
 for i,mic in enumerate(s for room in receipt['rooms']for s in room['ears']):
  _,late=listen.response(mic,hist[i],192619+157*i)
  late=listen.cp.shelf(late,116.,'highpass')
  late=listen.cp.shelf(late,11640.,'lowpass')
  lo=max(0,points[i]-handle);hi=min(NN,points[i+1]+handle)
  keep=max(0,lo-len(late))
  y=oaconvolve(mono[keep:hi,None],late,axes=0)[lo-keep:hi-keep]
  rms=listen.cp.rms(y)
  ref=listen.cp.rms(dry[lo:hi]);assert rms>1.e-8 and np.isfinite(y).all()
  db=(-19.55,-18.75,-19.45,-20.4,-21.1,-18.8)[i]
  y*=10**(db/20.)*ref/rms
  f=np.arange(lo,hi)
  z=np.clip((f-points[i]+handle)/(handle*2),0.,1.)*np.clip((points[i+1]-f+handle)/(handle*2),0.,1.)
  w=.5-.5*np.cos(np.pi*z)
  wet[lo:hi]+=y*w[:,None]
  notes.append(dict(listener=mic['shot'],start=points[i],trim_dB=db,raw_rms=float(rms),first_bin=mic['first_energy_bin_ms']))
 assert np.isfinite(wet).all() and np.count_nonzero(wet)>NN
 return wet,notes
def mix(edit,check):
 location=field(edit,True);score=J.load(PCM.with_suffix('.print.json'))
 assert score['edit']==J.sha(A.RECORD)and score['sha256']==J.sha(PCM)
 response=J.load(LOG/'Response16.json')
 source=dict(edit=J.sha(A.RECORD),score=score['sha256'],fx=location['sha256'],ir=J.sha(LOG/'Response16.json'),
   code=J.sha(Path(__file__)),listen=J.sha(D/'acoustics/listen.py'))
 if check:
  rec=J.load(LOGFILE)
  assert rec['source']==source and rec['sha256']==J.sha(PRINT) and c.levels(PRINT)==rec['level']
  assert rec['samples']==NN and len(rec['perspectives'])==6
  wavein(PRINT)
  print('Verified',rec['level'],rec['sha256'][:16],flush=True)
  return rec
 dry=wavein(PCM)
 wet,items=acoustics(dry,edit,response)
 fx=np.memmap(FOLEY,'<f4','r',shape=(NN,2))
 al=min(-33.42-location['level']['lufs'],-13.15-location['level']['peak'])
 wet+=10**(al/20)*fx
 wet[:int(.4*RATE)]*=np.sin(np.linspace(0,np.pi/2,int(.4*RATE)))[:,None]**2
 wet[-int(1.16*RATE):]*=np.sin(np.linspace(np.pi/2,0,int(1.16*RATE)))[:,None]**2
 dry+=wet
 del wet
 assert np.isfinite(dry).all()
 dry[:960]=0.;dry[-960:]=0.
 with tempfile.TemporaryDirectory(dir=W)as work:
  t=Path(work);send=t/'send.f32';final=t/'transfer.wav';dry.tofile(send);del dry
  levels=c.levels(send,True)
  gain=min(-16.77-levels['lufs'],-2.34-levels['peak'])
  sp.run([FF,'-nostdin','-v','error','-ar','48000','-f','f32le','-ac','2','-i',send,
    '-af',f'volume={gain:.6f}dB','-c:a','pcm_s24le','-ar','48000',final],check=True)
  measure=c.levels(final)
  assert -21.<measure['lufs']<-14. and measure['peak']<-1.86,measure
  final.replace(PRINT)
 result=dict(source=source,sha256=J.sha(PRINT),samples=NN,level=measure,gain=gain,
       perspectives=items,foley_dB=al,rays=response['rays'])
 J.save(LOGFILE,result);print(measure,'mix',result['sha256'][:16],flush=True)
 return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--field',action='store_true');p.add_argument('--check',action='store_true')
 opts=p.parse_args();R.setup();edit=R.ready()
 if opts.field:field(edit,opts.check)
 else:mix(edit,opts.check)
