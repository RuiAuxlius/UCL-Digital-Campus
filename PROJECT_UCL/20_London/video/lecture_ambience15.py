"""The moving stereo perspective of Between Lectures.
Write the dry sound walk ahead of the score, then print a single 24-bit mix.
Every camera holds its own location and time. Reverberation and foley use
overlapping seven-frame handles, without retiming or trimming the edit.
"""
import numpy as np,math,json,sys,subprocess as sp,hashlib,os
import lecture_cameras15 as A
from lecture_cameras15 import J,P,L,W,D,key,data,stage,B,N
c=P.c;FF=c.FF;RATE=48000;STEP=RATE//24;HANDLES=7
DRY=W/'campus.f32';WAVE=W/'mix.wav';LOG=W/'sound.json';REC=W/'soundwalk.json'
BANK=B/'Soundwalk.ucl';TRACK=D/'score/Concertino.wav'
def render_field(edit=None,**kw):
 if edit is None:edit=A.ready()
 engine=c.compile_stroll()
 assert J.sha(BANK)==J.load(D/'score/library/Ambience/index.json')['sha256']
 mark=dict(cameras=J.sha(A.RECORD),code=J.sha(A.Path(__file__)),stroll=J.sha(engine),foley=J.sha(BANK))
 if DRY.exists() and REC.exists():
  rec=J.load(REC)
  if mark==rec['input'] and J.sha(DRY)==rec['sha256']:
   print('Checked field recording',rec['level'],flush=True);return rec
 pad=HANDLES;tail=pad*STEP
 theta=np.linspace(0.,.5*math.pi,tail*2,endpoint=False,dtype=np.float32)
 field=W/'incoming.amb';out=W/'angle.f32'
 n=0;reports=[];carry=None
 with field.open('wb')as f:
  for i,row in enumerate(edit['items']):
   section=key(row);hinge=row['gate']==-3.;walking=row['move']
   a=1;b=row['end'];duration=b*STEP
   assert n==(row['first']-1)*STEP
   # Aerial movements do not produce steps. The door has its own
   # locked clock. Every other camera is free of mechanical cues.
   call=[engine,data(section),stage(section)/row['file'],str(a),str(b),str(row['weather']),str(int(row['east'])),
      str(int(walking)),out,BANK,str(row['id']),str(row['seconds'] if hinge else -1),str(pad)]
   r=c.checked(call)
   x=np.fromfile(out,'<f4').reshape(-1,2)
   assert len(x)==duration+tail*2 and np.isfinite(x).all()
   level=20.*math.log10(max(1.e-8,float(np.sqrt(np.mean(x*x)))))
   trim=min(7.,(-31.9 if hinge else -35.3 if walking else -41.0 if row['id']==1980 else -39.4)-level)
   x*=10**(trim/20.)
   x[:2*tail]*=np.sin(theta[:,None]);x[-2*tail:]*=np.cos(theta[:,None])
   if carry is not None:x[:2*tail]+=carry
   x[0 if n else tail:-2*tail].tofile(f)
   carry=x[-2*tail:].copy()
   reports.append(dict(shot=row['shot'],ear=row['id'],east=row['east'],walk=walking,hatch=hinge,
     at=n,samples=duration,raw_rms=round(level,4),gain_db=round(trim,4),info=r.stderr.decode().strip()))
   n+=duration
   if (i+1)%7==0:print('On location',row['shot'],round(n/RATE,2),flush=True)
  carry[:tail].tofile(f)
 assert n==N*STEP and field.stat().st_size==n*8 and sum(v['hatch']for v in reports)==1
 level=c.levels(field,True)
 assert -60<level['lufs']<-26 and level['peak']<0,level
 rec=dict(input=mark,sha256=J.sha(field),clips=reports,handles=pad,level=level,samples=n)
 field.replace(DRY);J.save(REC,rec);print('Dry stereo',level,flush=True)
 return rec
def score():
 assert TRACK.exists() and J.sha(TRACK)==J.load(TRACK.with_suffix('.print.json'))['sha256']
 return TRACK
def mix(edit=None):
 rec=render_field(edit)
 track=score();m=c.levels(track)
 field=rec['level']
 bed=min(-33.2-field['lufs'],-8.45-field['peak'])
 gain=min(-17.28-m['lufs'],-3.30-m['peak'])
 tag=dict(foley=rec['sha256'],score=J.sha(track),foley_db=bed,score_db=gain,handles=HANDLES,files=J.sha(REC))
 if LOG.exists() and WAVE.exists():
  old=J.load(LOG)
  if old.get('source')==tag and J.sha(WAVE)==old['pcm']:
   print('Checked soundtrack',old['stereo'],flush=True);return old
 dst=W/'provisional.wav'
 graph=f'[0:a]volume={gain:.6f}dB[m];[1:a]volume={bed:.6f}dB,afade=t=in:st=0:d=0.7,afade=t=out:st=285.6:d=2.36[a];[m][a]amix=inputs=2:duration=first:normalize=0'
 sp.run([FF,'-v','error','-nostdin','-y','-i',track,'-ar','48000','-ac','2','-f','f32le','-i',DRY,'-filter_complex',graph,'-c:a','pcm_s24le',dst],check=True)
 levels=c.levels(dst);assert -21<levels['lufs']<-13 and levels['peak']<-.9,levels
 assert 0<dst.stat().st_size-N*STEP*6<1200
 meta=dict(source=tag,pcm=J.sha(dst),stereo=levels,samples=N*STEP,music=m,field=field)
 dst.replace(WAVE);J.save(LOG,meta)
 print('Stereo master',meta,flush=True)
 return meta
if __name__=='__main__':
 if '--field'in sys.argv:render_field()
 else:mix()
