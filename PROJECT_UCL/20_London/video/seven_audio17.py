"""Evening Bell with restrained stereo perspective and dry paper foley.
One cut list for sound and image. Only the unscored, location-dependent
walk from the earlier campus film is used. It has no music or narration.
"""
from seven_plan17 import *
import tempfile,wave
from scipy.signal import butter,sosfilt
import lecture_ambience15 as amb
SAMPLE=48000;STEP=SAMPLE//RATE;TOTAL=STEP*LENGTH
MIX=T/'With rooms.wav';FIELD=T/'Rooms.f32'
ROOM={1:6091,2:6093,3:6094,4:6051,5:6051,6:6117,7:6121,8:6125}
def level(a):return 20.*np.log10(max(1e-9,a))
def rms(a):return np.mean(a*a,dtype='d')**.5
def sounddesk():
 sys.path.insert(0,str(D/'score'))
 import concerto15 as midi,evening17
 p=evening17.write()
 old=midi.SIGNATURES
 try:
  midi.SIGNATURES=((1,2,0,'D'),)
  midi.readback(evening17.src('mid').read_bytes(),p)
 finally:midi.SIGNATURES=old
 stamps=evening17.audit(p)
 music=read(SONG.with_suffix('.print.json'))
 m=music['session'];assert m['cues']==stamps and len(stamps)==11 and m['frames']==LENGTH
 assert music['sha256']==sha(SONG) and m['mid']==sha(evening17.src('mid'))
 assert all(sha(D/'score'/(k+'.py'))==sig for k,sig in m['sha'].items())
 bank=read(amb.REC)
 assert sha(amb.DRY)==bank['sha256'] and bank['input']['cameras']==sha(A.RECORD)
 assert bank['input']['foley']==sha(amb.BANK)
 return dict(script=sha(Path(__file__)),session=sha(SONG.with_suffix('.print.json')),audio=sha(SONG),
             stereo=bank['sha256'],settings=sha(amb.REC),edit=sha(L/'Camera.json'),notation=m['mid'])
def fade(t):
 lin=np.clip(t,0.,1.)
 return lin*lin*(3.-2.*lin)
def paper(j,out):
 # A light change in pressure on thick ticket stock. Three independent
 # transients, no loop. The first is grain against oak, at the desk
 # the high band is more prominent, the last shift is against velvet.
 n=len(out)
 rng=np.random.default_rng(7751+j)
 t=np.arange(n)/SAMPLE
 for z,(timing,pan,lo,hi,amp)in enumerate([
    (.263,-.26,657,5090,-40.),(.493,.09,1281,6890,-44.),(.761,-.11,533,2367,-43.)]):
  if z+j in (8,10):continue
  q=t-timing-({3:0.,5:.243,8:.37}[j])
  burst=np.zeros(n)
  for k in range(17):
   offset=rng.exponential(.067)
   s=(q-offset)/rng.uniform(.002,.012)
   burst+=rng.uniform(.12,.45)*np.exp(-s*s)
  u=sosfilt(butter(3,(lo,hi),fs=SAMPLE,btype='bandpass',output='sos'),rng.standard_normal(n))
  a=u*burst+.059*fade(q*68)*fade((.264-q)*11)*u
  a*=10.**((amp-(5.5 if j==8 else 0.))/20.)/max(.001,np.max(np.abs(a)))
  out[:,0]+=a*math.sqrt(1.-pan);out[:,1]+=np.roll(a,6)*math.sqrt(1.+pan)
 return out
def rooms(seq):
 rows={q['shot']:q for q in read(amb.REC)['clips']}
 band=np.memmap(amb.DRY,dtype='<f4',mode='r').reshape(-1,2)
 assert len(band)==A.N*STEP
 arrive=0;report=[]
 path=FIELD.with_suffix('.next')
 with path.open('wb')as ff:
  for r in seq:
   i=r['shot'];j=ROOM.get(i,i);ref=rows[j];n=STEP*r['n']
   p=r['location_audio']if i==j else ref['at']+((ref['samples']-n)//(2*STEP))*STEP
   assert p>=ref['at'] and p+n<=ref['at']+ref['samples']
   assert arrive==STEP*(r['begin']-1)
   f=band[p:p+n].copy()
   assert len(f)==n and np.isfinite(f).all()
   db=level(rms(f))
   goal=(-32.3 if i==6021 else -36.6 if ref['walk'] else -44.6 if i in (3,5,7,8,6037)else
         -37.3 if i in (6056,6057,6115,6127,6104,6111)else -40.8)
   trim=min(17.6,goal-db,-14.3-level(abs(f).max()))
   f*=10**(trim/20)
   if i in (3,5,8):paper(i,f)
   # Handles were mixed at record time. A shorter fade suppresses
   # discontinuities where this new sequence drops the original handles.
   first=round((.216 if arrive==0 else .071)*SAMPLE)
   last=round((1.327 if r['end']==LENGTH else .083)*SAMPLE)
   f[:first]*=fade(np.linspace(0.,1.,first,dtype='f')[:,None])
   f[-last:]*=fade(np.linspace(1.,0.,last,dtype='f')[:,None])
   f[:4]=0.;f[-4:]=0.
   if not arrive:f[:1340]=0.
   if r['end']==LENGTH:f[-1340:]=0.
   assert np.max(abs(f))<.25
   f.astype('<f4',copy=False).tofile(ff)
   report.append(dict(shot=i,source=j,trim=round(float(trim),4),offset=p,at=arrive,
         level=round(float(level(rms(f))),3),samples=n))
   arrive+=n
   assert arrive==STEP*r['end']
 assert arrive==TOTAL and path.stat().st_size==8*TOTAL
 path.replace(FIELD);return report

def mix(check=False):
 seq=edit();sheet(seq,True);source=sounddesk()
 target=L/'Sound.json'
 if check:
  rec=read(target);assert source==rec['source'] and sha(FIELD)==rec['dry'] and sha(MIX)==rec['pcm']
  parts=rec['clips'];assert len(parts)==len(seq)
 else:parts=rooms(seq)
 measured=amb.c.levels(FIELD,True);music=amb.c.levels(SONG)
 assert -50<measured['lufs']<-24 and measured['peak']<-8.
 bed=min(-33.72-measured['lufs'],-15.5-measured['peak'])
 gain=min(-16.9-music['lufs'],-2.85-music['peak'])
 if not check:
  out=T/'incoming.wav'
  matrix=f'[0:a]volume={gain:.6f}dB[m];[1:a]volume={bed:.6f}dB[b];[m][b]amix=inputs=2:duration=first:normalize=0'
  sp.run([*BEG,'-i',SONG,'-ar','48000','-ac','2','-f','f32le','-i',FIELD,'-filter_complex_threads','1',
        '-filter_complex',matrix,'-c:a','pcm_s24le',out],check=True)
  out.replace(MIX)
 levels=amb.c.levels(MIX);print('Music',music,'Locations',measured,'Mix',levels,flush=True)
 assert -19.5<levels['lufs']<-15.3 and levels['peak']<-1.66
 with wave.open(str(MIX),'rb')as s:
  assert s.getparams()[:4]==(2,3,SAMPLE,TOTAL)
  assert not any(s.readframes(1200))
  s.setpos(TOTAL-1200);assert not any(s.readframes(1200))
 trace=np.memmap(FIELD,dtype='<f4',mode='r').reshape(-1,2)
 for r,v in zip(seq,parts,strict=True):
  assert r['shot']==v['shot'] and STEP*(r['begin']-1)==v['at']and v['samples']==STEP*r['n']
  f=trace[v['at']:v['at']+v['samples']]
  assert not f[:3].any() and not f[-3:].any() and abs(level(rms(f))-v['level'])<.001
  assert np.min(np.abs(f).max(axis=0))>.00001
 data=dict(source=source,dry=sha(FIELD),pcm=sha(MIX),clips=parts,levels=levels,music=music,locations=measured,
   samples=TOTAL,rate=SAMPLE,adjustment=[gain,bed],paper=[3,5,8])
 dump(target,data,check)
 print('Passed stereo 48k',TOTAL,len(seq),flush=True)
if __name__=='__main__':mix('--check'in sys.argv)
