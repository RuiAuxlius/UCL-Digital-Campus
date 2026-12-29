"""A 24 s chapter with untouched H.264 picture and a short sound edit.
Works both before and after the temporary reels are retired.
"""
from pathlib import Path
import os,json,sys,argparse,math,tempfile,hashlib
os.environ['UCL_HALLS16']='1'
from lectures15 import J,A,FEATURE,REPORT,PART,T,D,W,L
from opening16 import run,coded,np
from credits15 import CREDITS
def readback(f):
 rgb=run('-threads','2','-i',f,'-an','-filter_threads','1','-vf','scale=128:72:flags=area',
        '-pix_fmt','gray','-f','rawvideo','-')
 x=np.frombuffer(rgb,'u1').reshape(-1,72,128)
 audio=np.frombuffer(run('-threads','1','-i',f,'-vn','-ac','2','-ar','48000','-f','f32le','-'),'<f4').reshape(-1,2)
 assert len(x)==PART and abs(len(audio)-PART*2000)<1025 and np.max(x,axis=(1,2)).min()>1
 assert np.max(abs(audio))<1 and np.std(audio[:,0])>.015
 return dict(picture=coded(f),bytes=f.stat().st_size,frames=len(x),luma=hashlib.sha256(rgb).hexdigest(),
    audioPeak=round(float(np.max(abs(audio))),5),samples=len(audio),sha256=J.sha(f))
def delivery(i,check):
 edit=J.load(A.RECORD);ch=edit['chapters'][i-1];name=ch['name'][0]
 q=W/'print/3840'/str(i);reel=q/'part3840.mp4';mix=W/'mix.wav'
 receipt=L/f'Encore{i:02d}.json'
 output=T/f'{name} 4K.mp4'
 if i==1:output=T/'First light 016 4K.mp4'
 title='    /    '.join(ch['name'])
 p=dict(chapter=i,edit=J.sha(A.RECORD),reel=J.sha(q/'picture.json'),file=output.name,music=J.sha(mix))
 if check:
  report=J.load(receipt)
  assert report==dict(**p,**readback(output));print('Verified',output.name,report['picture'],flush=True);return
 t=PART/24;start=(i-1)*PART*2000
 with tempfile.TemporaryDirectory(dir=W) as raw:
  f=Path(raw)/'exposure.mp4';wait=Path(raw)/'encore.mp4'
  if not reel.exists():
   manifest=J.load(REPORT)
   assert manifest['parts'][i-1]['record']==p['reel'] and J.sha(FEATURE)==manifest['sha256']
   run('-ss',str((i-1)*t),'-i',FEATURE,'-map','0:v:0','-c:v','copy','-frames:v',str(PART),'-an','-map_chapters','-1',f)
   reel=f
  else:assert J.sha(reel)==J.load(q/'picture.json')['sha256']
  fx=f'atrim=start_sample={start}:end_sample={start+PART*2000},asetpts=PTS-STARTPTS,afade=t=in:ss=0:ns=25200:curve=hsin,afade=t=out:st=22.737:d=1.25:curve=hsin'
  run('-i',reel,'-i',mix,'-map','0:v:0','-map','1:a:0','-map_chapters','-1','-c:v','copy',
      '-af',fx,'-c:a','aac','-b:a','288k','-ar','48000','-ac','2','-movflags','+faststart',
      '-metadata','title='+title,'-metadata','album=Between Lectures','-metadata','composer=PROJECT UCL / Concertino',
      '-metadata','comment='+CREDITS,wait)
  report=dict(**p,**readback(wait))
  assert report['picture']==coded(reel)
  wait.replace(output);J.save(receipt,report)
 print(output.name,report,flush=True)
if __name__=='__main__':
 a=argparse.ArgumentParser(description=__doc__)
 a.add_argument('id',type=int,choices=range(1,13))
 a.add_argument('--check',action='store_true')
 o=a.parse_args();delivery(o.id,o.check)
