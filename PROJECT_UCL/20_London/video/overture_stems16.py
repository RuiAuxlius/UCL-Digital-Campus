"""Reconstruct the master from three independent 24-bit PCM tracks.
The reflected part uses the six ear positions of the 016 meshes. Round the
two effect returns first and carry any correction of at most a few PCM units
on the music bus, so that summing the unmuted tracks is bit-exact.
"""
from pathlib import Path
import hashlib,argparse,wave,math,tempfile
import numpy as np
import overture_sound16 as S
from overture_sound16 import R,J,W,D,LOG,NN,RATE,PRINT,PCM,FOLEY
OUT=D.parent/'17_Exports/London/Workshop/Before the Curtain'
DEST=LOG/'Stems16.json'
FILES=('01 Music.wav','02 Reflections.wav','03 Campus.wav')
SCALE=1<<23
def quant(a):
 assert np.max(abs(a))<.994
 return np.rint(a*SCALE).astype('<i4')
def pcm(path):
 # 24-bit integer PCM maps exactly to float32 in this range.
 return quant(S.wavein(path))
def write(path,buf):
 assert buf.min()>=-SCALE and buf.max()<SCALE and buf.shape==(NN,2)
 with wave.open(str(path),'wb')as f:
  f.setparams((2,3,RATE,NN,'NONE','not compressed'))
  for i in range(0,NN,65536):
   w=buf[i:i+65536]
   f.writeframesraw(w.view('u1').reshape(-1,4)[:,:3].tobytes())
def separate(edit,proof):
 music=S.wavein(PCM)
 echo,rec=S.acoustics(music,edit,J.load(LOG/'Response16.json'));assert len(rec)==6
 field=np.fromfile(FOLEY,'<f4').reshape((-1,2))
 field*=10**(proof['foley_dB']/20)
 gain=10**(proof['gain']/20)
 for x in (echo,field):
  x[:int(.4*RATE)]*=np.sin(np.linspace(0,np.pi/2,int(.4*RATE)))[:,None]**2
  x[-int(1.16*RATE):]*=np.sin(np.linspace(np.pi/2,0,int(1.16*RATE)))[:,None]**2
 for x in (music,echo,field):
  x[:960]=0.;x[-960:]=0.;x*=gain
 a,b,c=map(quant,(music,echo,field));del music,echo,field
 correct=pcm(PRINT)-a-b-c
 deviation=int(np.max(abs(correct)))
 assert deviation<12,deviation
 a+=correct
 return (a,b,c),deviation
def master(check):
 R.setup();edit=R.ready()
 mix=S.mix(edit,True)
 files=[OUT/name for name in FILES]
 OUT.mkdir(exist_ok=True,parents=True)
 work=dict(master=edit['sources']['West']['sha256'],edit=J.sha(LOG/'Cameras.json'),mix=mix['sha256'],
   source=J.sha(Path(__file__)),samples=NN,rate=RATE,bits=24,tracks=[])
 if not check:
  stems,step=separate(edit,mix)
  with tempfile.TemporaryDirectory(dir=OUT)as tmp:
   for f,sig in zip(files,stems,strict=True):
    candidate=Path(tmp)/f.name
    write(candidate,sig);assert np.array_equal(pcm(candidate),sig)
    candidate.replace(f)
  del stems,sig
 else:step=J.load(DEST)['rounding_lsb']
 total=np.zeros((NN,2),'<i4')
 for f in files:
  z=pcm(f)
  peak=float(abs(z).max())/SCALE
  assert .00005<peak<.995 and np.count_nonzero(z)>NN
  total+=z
  work['tracks'].append(dict(file=f.name,sha256=J.sha(f),peak=round(peak,7)))
 assert np.array_equal(total,pcm(PRINT))
 work.update(rounding_lsb=step,difference=0)
 if not check:J.save(DEST,work)
 assert work==J.load(DEST)
 print('Three stems',NN,'stereo samples. Matched every 24-bit value. Rounding',step,'LSBs.',flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true')
 master(p.parse_args().check)
