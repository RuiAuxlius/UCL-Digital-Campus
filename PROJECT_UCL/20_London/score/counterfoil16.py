"""Counterfoil / 票根. Eight bars in concert D for C8.
Each visual cut is a bar. Clarinet and viola pass a three-note arch between
them. At the close only piano and the first cello remain. No track samples.
"""
from air import Air,D
from pathlib import Path
import sys,math,struct,tempfile,wave,json
sys.path.append(str(D.parent/'tools'))
from letterpress16 import read,sha,L,save,dirs
from seats16 import SET,PART,N
NAME='Counterfoil'
def write():
 p=Air(NAME,4,80,8,18261218)
 p.cuts=[(1+PART*(k-1),v)for k,v in SET.items()]
 p.bars=['D6/9','A6/C#','Bm(add9)','Gmaj9','Em9','Gm6/Bb','A9sus • A7','D6/9']
 def line(i,r,s,level=46):
  n=p.phrase(i,r,s,dynamic=level)
  assert n<=4.001,(r,n)
 # The number is revealed twice. Piano on the first downbeat of the ticket,
 # the same pitch in clarinet a twelfth down when it reappears by the window.
 line(0,1,'K:.22 D5:.38:45@.78 F#5:.29:46@.5 E5:1.15:56@1.5 B4:.35:40@.5 A4:.45:42')
 line(0,2,'K:.43 E4:.22:39@.57 A4:.68:53@1 B4:.37:48@.52 C#5:1.29:51')
 line(0,3,'D5:1.312:62@1.5 F#4:.44:46@.5 C#5:1.09:47@1.25 B4:.57:42')
 line(0,4,'G4:.61:42@1 D5:.38:48@.5 E5:.8:47@1 D5:.4:42@.5 A4:.79:44')
 line(0,5,'K:.5 B4:.5:42@1 G4:.44:40@.5 D5:1.24:47@1.5 F#4:.32:37')
 line(0,6,'G4:.39:47@.5 A4:.21:42@.5 Bb4:1.22:56@1.5 A4:.31:41@.5 E4:.74:46')
 line(0,7,'B4:.66:54@1 D5:.48:53@.5 E5:.32:46@.5 C#5:.79:52@1 A4:.33:39@.5 E4:.38:41')
 line(0,8,'F#4+E5:1.73:41@.72 D5:1.92:49')
 for k,voicing in enumerate(['D3 A3 E4 B3','C#3 A3 F#4 E4','B2 F#3 A3 D4','G2 D3 A3 B3',
             'E2 B2 G3 D4','Bb2 E3 G3 D4','A2 E3 B3 G3'],1):
  a,b,c,d=voicing.split()
  p.part(1,k,[(.134 if k==1 else .015,a,2.104,44 if k<4 else 46),(.51,b,1.086,40),
    (1.48,c,.746,39),(2.027,d,.816,41),(3.048,b,.72,35)])
 p.part(1,8,[(.012,'D2/A2',2.71,46),(.42,'F#3/B3',2.22,36)])
 line(7,2,'K:2.5 E4:1.376:39')
 line(7,3,'F#4:1.2:45@1.5 E4:.7:41@.875 D4:1.19:46')
 line(7,4,'D4:.62:47@1 G4:.5:53@.5 F#4:.95:48@1.5 A3:.88:37')
 line(7,5,'G3:1.07:42@1.5 B3:.43:45@.5 E4:.955:51@1.5 G4:.318:40')
 line(7,6,'G4:.948:51@1.36 F4:.45:46@.64 D4:1.619:43')
 line(7,7,'D4:.63:42@1 B3:.34:37@.5 G3:.36:43@.5 C#4:1.246:45')
 for i,c in [(2,'E3'),(3,'F#3'),(4,'B3'),(5,'G3'),(6,'Bb3'),(7,'B3')]:
  p.part(4,i,[(.103,c,2.847 if i!=7 else 1.469,[23,33,36,35,40,34][i-2])])
 for i,c in [(3,'D4'),(4,'G4'),(5,'F#4'),(6,'E4'),(7,'G4')]:p.part(5,i,[(.17,c,2.75,28+(i%3)*3)])
 for i,c in [(1,'D3'),(2,'C#3'),(3,'B2')]:p.part(9,i,[(1.5,c,.39,43),(3.05,c,.34,42)])
 for i,c in [(2,'A4'),(3,'F#4'),(6,'D4'),(7,'G4')]:p.part(10,i,[(.493,c,.268,31),(2.47,c,.243,36)])
 line(3,4,'G2:1.82:45@2 D3:1.66:41')
 line(3,5,'E3:1.11:47@1.5 G3:.4:46@.5 B3:1.48:51')
 line(3,6,'D3:1.12:53@1.5 Bb2:2.28:49')
 line(3,7,'A2:1.3:46@1.5 E3:.41:48@.5 G3:1.078:45@1.5 A2:.41:34')
 line(3,8,'D3:1.91:46')
 p.part(2,3,[(.017,'D6',1.56,37)])
 p.part(2,6,[(2.532,'G4',.864,41),(2.971,'A4',.619,34),(3.486,'D5',.83,38)])
 p.part(2,8,[(.752,'A5',1.45,39)])
 p.events.sort(key=lambda e:e['beat']*p.q+e['delay'])
 assert 0<min(e['beat']*p.q+e['delay']for e in p.events)
 assert all(e['beat']+e['dur']<32 for e in p.events)
 assert p.duration*24==N
 return p
def play(p,check=False):
 import numpy as np
 from concerto_mix15 import cp,spool,SR
 import concerto_mix15 as mixer
 from intermezzo_mix15 import convert
 src=Path(__file__)
 mixer.TRIM=tuple(round(v+t,4)for v,t in zip(mixer.TRIM,(.1,-.25,-1.3,1.,-.32,-.4,0.,1.03,0.,-1.038,-1.441,0.,0.,0.),strict=True))
 def name(s):return D/(NAME+'.'+s)
 wav,mp,perf,book=map(name,('wav','m4a','performance.json','print.json'))
 p.write(not check)
 data=read(name('json'))
 assert data['events']==p.events and data['markers']==[list(r)for r in p.cuts]
 with tempfile.TemporaryDirectory(prefix='Counterfoil-',dir=D)as t:
  t=Path(t)
  if not check:
   raw=t/'dry.wav';notes=[];joins=[];details={}
   spool(p,raw,notes,joins,details)
   assert len(notes)==len(p.events) and len(joins)==1
   meter=cp.readings(raw,t/'level')
   gain=min(-16.58-meter['i'],-2.41-meter['tp'])
   convert(p,raw,t/wav.name,['-af',f'volume={gain:.7f}dB','-c:a','pcm_s24le'])
   convert(p,t/wav.name,t/mp.name,['-c:a','aac','-b:a','288k','-movflags','+faststart'])
   save(t/perf.name,notes)
   for m in (wav,mp,perf):(t/m.name).replace(m)
  measurements=cp.readings(wav,t/'last')
  aac=cp.readings(mp,t/'compressed')
  print('Wave',measurements,'AAC',aac,flush=True)
 assert -21<measurements['i']<-14.8 and measurements['tp']<-1.97 and aac['tp']<-.75
 assert abs(aac['i']-measurements['i'])<.52
 with wave.open(str(wav),'rb')as f:
  assert f.getparams()[:4]==(2,3,48000,1152000)
  raw=f.readframes(1152000)
  assert not any(raw[:6*1200])and not any(raw[-6*1200:])
  a=np.frombuffer(raw,'u1').reshape(-1,3).astype('i4')
  u=((a[:,2]<<24)|(a[:,1]<<16)|(a[:,0]<<8)).astype('f').reshape(8,-1,2)/np.float32(2**31)
  rms=[round(cp.level(cp.rms(z)),3) for z in u]
  assert min(rms)>-34. and max(rms)<-9.,rms
 info=dict(name=NAME,script=sha(src),levels=measurements,aac=aac,sha256=sha(wav),preview=sha(mp),
  performance=sha(perf),midi=sha(name('mid')),score=sha(name('json')),frames=N,samples=1152000,
  unique=len(set(i['file']for i in read(perf))),events=len(p.events),rms=rms,cues=data['markers'])
 save(book,info,check);save(L/'Music.json',info,check)
 print('Printed',len(p.events),'notes',rms)
if __name__=='__main__':
 dirs();p=write()
 if '--play'in sys.argv:play(p,'--check'in sys.argv)
 else:p.write('--check'not in sys.argv)

