"""Overtones — 16 bars for Before the Curtain. A 48-second chamber miniature.
80 crotchets/min. D major, 3+3+2 eighths in the moving figures. Three voices
share the same rising second and falling minor third: piano, clarinet, cello.
The optical cues are frame addresses from the actual 18-shot camera edit.
"""
from air import Air,D,key
from pathlib import Path
from collections import Counter
import math,hashlib,json,argparse,wave,tempfile,struct
NAME='Overtones'
SOURCE=D.parent/'logs/Halls16/Overtones/Cameras.json'
def digest(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def chamber():
 m=Air(NAME,4,80,16,18260401)
 # Harmonic plan. The sixth, borrowed fourth and subtonic fill the gap
 # after the first return of the motif. No looped bars or imported MIDI.
 rows=[
 'Dmaj9   D3 A3 E4 F#4 C#5','F#m7/C# C#3 A3 E4 F#4 A4',
 'Bm11 B2 F#3 A3 D4 E4','Gmaj9 G2 D3 B3 D4 F#4',
 'D/F# F#2 A3 D4 E4 F#4','Em9 E2 B3 D4 F#4 G4',
 'Gm6/Bb Bb2 D3 E4 G4 Bb4','A7sus4 A2 E3 D4 E4 G4',
 'Dmaj9 D3 A3 C#4 E4 A4','Bm11 B2 F#3 A3 D4 E4',
 'Gmaj9 G2 D3 A3 B3 D4','Cmaj7 C3 G3 B3 E4 G4',
 'G/B B2 G3 B3 D4 G4','Em9/A A2 E3 G3 B3 F#4',
 'D/A A2 D3 A3 D4 F#4','D6/9 D2 A2 D3 F#3 B3']
 chords=[r.split()[1:]for r in rows];m.bars=[r.split()[0] for r in rows]
 camera=json.loads(SOURCE.read_text())
 assert len(camera['items'])==18 and camera['frames']==1152
 m.cuts=[(r['first'],r['label']) for r in camera['items']]
 def phrase(part,measure,notes,offset=0.,power=52):
  t=m.phrase(part,measure,notes,dynamic=power,offset=offset)
  assert t<=4.001,(measure,notes,t)
 # A solitary delayed pick-up. Let the high E hang as the handrail passes.
 for i,s in enumerate([
 'K:.19 A4:.53:44@.81 B4:.39:46@.5 F#4:1.19:54@1.5 E4:.84:37@1',
 'C#5:.63:53@.75 B4:.21:39@.25 A4:1.13:48@1.5 E4:.44:33@.5 F#4:.97:43',
 'A4:.48:52@.75 B4:.21:48@.25 F#4:1.18:58@1.5 D4:.4:38@.5 E4:.89:47',
 'F#4:.74:45@1 D4:.39:39@.5 G4:1.1:50@1.5 A4:.9:44',
 'K:.5 D4:.4:40@.5 A4:.58:45@1 F#4:.39:42@.5 E4:1.3:36',
 'B3+G4:.9:43@1.5 D4+F#4:1:42@1.5 E4:.71:41',
 'K:.5 Bb4:.52:43@1 G4:.88:45@1.5 E4:.93:34',
 'D4+G4:1.2:39@1.5 C#4+E4:1.21:43@1.5 A3:.91:35',
 'K:.5 A4:.41:44@.5 B4:.23:48@.5 F#4:1.28:58@1.5 E4:.8:48',
 'D5:.67:59@.75 C#5:.19:44@.25 B4:1.19:55@1.5 A4:.29:47@.5 F#4:.82:51',
 'G4:.78:44@1 D4:.36:42@.5 B3+D4:1.21:38@1.5 K:1',
 'E4+G4:.95:46@1.5 B4:.27:42@.5 A4:.81:50@1 G4:.62:39',
 'K:1 D4+B4:.83:46@1 G4:.29:38@.5 D4:1.09:40',
 'E4+G4:1.31:45@1.5 C#4+A4:.86:48@1 B4:.29:48@.5 F#4:.87:57',
 'E4:.56:44@1 D4+F#4:.4:47@.5 A4:.44:51@.5 B4:.35:46@.5 F#4:1.23:57',
 'D4+E4+A4:2.55:42'
 ],1):phrase(0,i,s)
 # Each lower arpeggiation is shaped to the timbre of the next solo entry.
 for i,(lo,mid,hi,b,a) in enumerate(chords,1):
  if i in (1,3,6,9,10,12,15):
   m.part(1,i,[(.175 if i==1 else .015,lo,2.15,45 if i<9 else 50),(.53,mid,1.26,37),(1.525,hi,1.08,38),(2.455,mid,1.21,33),(3.02,b,.85,39)])
  elif i in (2,4,5,7,8,11,13,14):
   m.part(1,i,[(.03,lo,2.18,44),(.986,mid,.86,37),(1.493,hi,1.32,36),(2.986,mid,.89,39)])
  if i in (3,4,6,7,9,11,12,13,14,15):
   m.part(2,i,[(.49,mid,.52,40),(1.02,hi,.67,45),(1.535,b,.8,43),(2.465,a,1.21,52),(3.48,b,.49,38)])
 m.part(1,16,[(.01,'D2/A2',2.84,37),(.47,'F#3/B3',2.52,30)])
 m.part(2,16,[(.72,'E5',1.58,39)])
 # Quiet pizzicato exchanges in the stairwell. The second event echoes a
 # footfall a half beat early. Release the bass whenever the cello sings.
 for i in (2,3,4,6,9,10,11,12):
  c=chords[i-1];a=42+(i%3)*3
  m.part(9,i,[(.0,c[0],.48,a),(1.55,c[1],.36,a-7),(3.02,c[1]if i%2 else c[0],.44,a-4)])
 for i in (4,5,6,10,11,12):
  c=chords[i-1]
  m.part(10,i,[(.534,c[3],.32,38),(1.517,c[4],.24,40),(2.45,c[3],.29,35)])
 # Woodwind at the bright windows. The last answer drops into the viola.
 for i,s in [
  (4,'K:3 D4:.82:37'),
  (5,'F#4:1.31:50@1.5 A4:.42:50@.5 B4:.38:57@.5 F#4:1.36:59'),
  (6,'E4:1.81:52@2 B3:.52:41@.75 D4:.96:47'),
  (7,'E4:.69:43@1 G4:.41:49@.5 Bb4:1.28:52@1.5 A4:.76:47'),
  (8,'G4:.91:48@1.5 E4:.48:41@.5 C#4:1.56:44'),
  (10,'K:2 D4:1.66:41'),
  (11,'B3:.65:49@1 D4:.36:46@.5 G4:.73:51@1 F#4:.41:48@.5 D4:.8:42'),
  (12,'E4:1.04:42@1.5 C4:1.48:38')]:
  phrase(7,i,s)
 for i,s in [(5,'K:3 E5:.68:33'),(6,'F#5:1.37:41@1.5 G5:.4:47@.5 B5:1.44:48'),
             (7,'G5:1.31:45@1.5 E5:1.75:35'),(8,'D5:.98:40@1.5 C#5:1.28:32'),
             (11,'K:1 A5:.54:43@.75 B5:.34:42@.5 F#5:1.19:49'),
             (12,'E5:1.35:50@1.5 D5:.4:43@.5 C5:1.59:45'),
             (15,'K:1.5 A5:1.65:37'),(16,'E5:1.66:29')]:
  phrase(8,i,s)
 # Wide harmonic colours around a low solo. The cello takes the piano's
 # interval in its middle register as the camera arrives on the instrument.
 for i in (3,4,5,6,7,8,9,10,11,12,13,14,15,16):
  va=['D4','B3','A3','B3','Bb3','G3','A3','D4','B3','C4','D4','G3','A3','F#3'][i-3]
  vn=['F#4','D4','F#4','G4','G4','E4','F#4','F#4','G4','G4','G4','E4','F#4','E4'][i-3]
  length=3.80 if i<16 else 2.24
  dynamic=[27,34,38,40,41,38,26,35,43,44,48,53,47,34][i-3]
  m.part(4,i,[(.06,va,length,dynamic)])
  if i not in (3,9):m.part(5,i,[(.16,vn,length-.07,dynamic-5)])
 for i,s in [(5,'F#2:3.65:38'),(7,'Bb2:3.45:43'),(8,'A2:3.53:38'),
    (12,'K:2.5 G2:1.38:36'),(13,'B2:1.28:47@1.5 D3:.41:46@.5 G3:1.78:53'),
    (14,'A3:.74:53@1 B3:.32:56@.5 F#3:1.29:63@1.5 E3:.83:51'),
    (15,'D3:1.36:54@1.5 A2:1.26:47@1.5 F#2:.83:43'),(16,'D2:2.73:39')]:
  phrase(3,i,s)
 for i,t,n,v in [(2,3.51,'C#6',32),(6,1.0,'B5',43),(9,.03,'A5',29),(12,.04,'E6',30),(16,.49,'A5',37)]:
  m.part(6,i,[(t,n,1.41,v)])
 for i,n,p in [(7,'E3',30),(8,'A2',31),(12,'C3',34),(13,'B2',43),(14,'A2',41),(15,'D3',39)]:
  m.part(12,i,[(.06,n,3.55,p)])
 m.part(13,14,[(2.22,'Eb3',1.68,33)])
 m.events.sort(key=lambda e:(e['beat']*m.q+e['delay'],e['part']))
 assert all(e['beat']+e['dur']<64 for e in m.events)
 return m

def inspect_notes(m):
 # Decode all MIDI tracks, including the final timestamp and note releases.
 blob=(D/(NAME+'.mid')).read_bytes()
 assert blob[:4]==b'MThd'and struct.unpack_from('>IHHH',blob,4)==(6,1,1+len({x['part']for x in m.events}),960)
 off=14;starts=Counter();tracks=0
 while off<len(blob):
  assert blob[off:off+4]==b'MTrk'
  end=off+8+struct.unpack_from('>I',blob,off+4)[0];off+=8
  pending=set();t=0;tracks+=1
  def var():
   nonlocal off
   n=0
   while off<end:
    val=blob[off];off+=1;n=(n<<7)+(val&127)
    if not val&128:return n
   raise ValueError('MIDI boundary')
  while off<end:
   t+=var();c=blob[off];off+=1;ch=c&15;k=c>>4
   if c==255:
    kind=blob[off];off+=1;l=var()
    if kind==0x2f:assert t==64*960 and l==0
    off+=l
   elif k==12:off+=1
   elif k in (8,9):
    note,v=blob[off:off+2];off+=2
    if k==9:
     assert (ch,note)not in pending
     starts[(t,ch,note,v)]+=1;pending.add((ch,note))
    else:pending.remove((ch,note))
   else:raise ValueError(c)
  assert not pending and off==end
 expected=Counter()
 for e in m.events:
  i=e['part'];ch=9 if i==13 else i if i<9 else i+1
  expected[(max(1,round(960*(e['beat']+e['delay']/m.q))),ch,e['n'],e['vel'])]+=1
 assert starts==expected
def listen(m,check):
 import numpy as np
 import concerto_mix15 as mixer
 from concerto_mix15 import spool,cp,SR
 # Overtones moves to a closer microphone. Let the cello and clarinet
 # answer the piano, with less mechanical attack from bell and pizzicato.
 trims=(0.,-.13,-.45,1.29,-.32,-.31,-2.04,.94,.07,-1.35,-1.82,0.,-.54,-1.24)
 mixer.TRIM=tuple(round(v+delta,3) for v,delta in zip(mixer.TRIM,trims,strict=True))
 from intermezzo_mix15 import convert
 wavefile=D/(NAME+'.wav');preview=D/(NAME+'.m4a');meta=D/(NAME+'.print.json')
 if check:
  record=json.loads(meta.read_text())
  assert record['sha256']==digest(wavefile) and record['preview']==digest(preview)
  assert record['score']==digest(D/(NAME+'.json')) and record['midi']==digest(D/(NAME+'.mid'))
  assert record['edit']==digest(SOURCE) and record['performance']==digest(D/(NAME+'.performance.json'))
  assert record['script']==digest(Path(__file__)) and len(record['joins'])==3
  with tempfile.TemporaryDirectory(dir=D) as tmp:
   assert cp.readings(wavefile,Path(tmp)/'level')==record['levels']
   assert cp.readings(preview,Path(tmp)/'sample')==record['aac']
 else:
  joins=[];performed=[];record={}
  with tempfile.TemporaryDirectory(prefix='Overtones-',dir=D)as tmp:
   t=Path(tmp);raw=t/'32bit.wav';wp=t/wavefile.name;mp=t/preview.name
   spool(m,raw,performed,joins,record)
   before=cp.readings(raw,t/'pre.log')
   gain=min(-16.83-before['i'],-2.16-before['tp'])
   convert(m,raw,wp,['-af','volume=%.6fdB'%gain,'-c:a','pcm_s24le'])
   level=cp.readings(wp,t/'Overtones.levels.log')
   convert(m,wp,mp,['-c:a','aac','-b:a','288k','-movflags','+faststart'])
   aac=cp.readings(mp,t/'aac.log')
   print('Master',level,'AAC',aac,flush=True)
   assert -22.<level['i']<-15 and level['tp']<=-1.83 and aac['tp']<-.83 and abs(level['i']-aac['i'])<.46
   assert [x['at_sample']for x in joins]==[12*SR,24*SR,36*SR]
   assert len(performed)==len(m.events)
   (t/'Overtones.performance.json').write_text(json.dumps(performed,indent=1,ensure_ascii=False)+'\n')
   record.update(sha256=digest(wp),preview=digest(mp),rate=SR,levels=level,aac=aac,events=len(m.events),seats=len(set(e['part']for e in m.events)),trim_db=mixer.TRIM,
    sources=len(set(e['file']for e in performed)),joins=joins,frames=1152,samples=SR*m.duration,score=digest(D/(NAME+'.json')),
    midi=digest(D/(NAME+'.mid')),performance=digest(t/'Overtones.performance.json'),script=digest(Path(__file__)),edit=digest(SOURCE))
   (t/meta.name).write_text(json.dumps(record,indent=1,ensure_ascii=False)+'\n')
   for ext in ['.wav','.m4a','.levels.log','.performance.json','.print.json']:
    (t/(NAME+ext)).replace(D/(NAME+ext))
 with wave.open(str(wavefile),'rb')as fh:
  assert (fh.getnchannels(),fh.getsampwidth(),fh.getframerate(),fh.getnframes())==(2,3,48000,2304000)
  levels=[]
  for sec in range(48):
   raw=fh.readframes(SR)
   if sec==0:assert not any(raw[:6*1200])
   if sec==47:assert not any(raw[-6*1200:])
   a=np.frombuffer(raw,'u1').reshape(-1,3).astype('i4')
   z=((a[:,2]<<24)|(a[:,1]<<16)|(a[:,0]<<8)).astype('f').reshape(-1,2)/np.float32(2**31)
   levels.append(round(cp.level(cp.rms(z)),2))
  assert max(levels)<-6. and min(levels[:46])>-49.,levels
 print('Notes and peak',record['events'],record['levels'],record['sources'],'samples',min(levels),max(levels),flush=True)
if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('--check',action='store_true');parser.add_argument('--play',action='store_true')
 a=parser.parse_args();score=chamber();score.write(not a.check)
 inspect_notes(score)
 if a.check:
  spec=json.loads((D/(NAME+'.json')).read_text())
  assert score.events==spec['events'] and score.duration*24==spec['frames']==1152
 if a.play:listen(score,a.check)

