"""Open House • three proof reels. Preserve the exact film edit, including
the music and Foley. Fade the start and end of the excerpt's audio only.
Use 24 s per proof to evaluate transitions before printing all 12 chapters.
Do not feed these proof MP4s back into either cut of the film.
"""
import argparse,subprocess as sp,hashlib,math,tempfile,os
from pathlib import Path
import numpy as np
import campus17 as cut
from campus17 import sha,save,read,D,FF0,L,T,I
DIRECTORY=cut.PROOF/'Chapters'
ROLES={5:4,9:2,12:7}
W,H=1920,1080
def reel(part):
 edit=read(cut.PLAN)
 assert edit['code']==sha(Path(cut.__file__))
 rows=[q for q in edit['shots']if q['part']==part]
 start=(part-1)*576
 assert rows[0]['start']==start and rows[-1]['stop']==start+576
 assert len(rows)==8 and all(a['stop']==b['start']for a,b in zip(rows,rows[1:]))
 take=ROLES[part]
 assert [q['shot']for q in rows if q['stock']=='Cycles']==[take]
 ref=cut.gate.LOG/('Tall-%d.json'%take)
 src=read(ref)
 assert len(src['frames'])==72 and src['code']==sha(Path(cut.gate.__file__))
 dep=dict(labels=sha(T/'Locations.ass'),film=sha(cut.PLAN),raw=sha(ref),proof=sha(Path(__file__)),
          camera={str(q['shot']):sha(I.path(q['shot']))for q in rows if q['stock']=='Metal'},
          music=sha(cut.SCORE),original=edit['sources']['original'])
 assert dep['music']==edit['sources']['music']
 return rows,dep
def print_sample(output,table,rows):
 start=rows[0]['start'];pos=0
 fade='volume=1.15dB,afade=t=in:d=0.375:curve=hsin,afade=t=out:st=23.25:d=0.75:curve=hsin'
 frames=','.join(f"{(q['start']-start)/24:.3f}"for q in rows[1:])
 cmd=[*FF0,'-f','rawvideo','-s','1920x1080','-pix_fmt','yuv420p','-r','24','-i','pipe:0',
   '-ss',str(start//24),'-t','24','-i',cut.SCORE,'-map','0:v:0','-map','1:a:0','-map_metadata','-1',
   '-c:v','libx264','-threads:v','2','-preset','slow','-crf','14','-pix_fmt','yuv420p','-profile:v','high',
   '-level:v','4.2','-x264-params','aq-mode=3:aq-strength=0.85:rc-lookahead=18:sync-lookahead=2:ref=4',
   '-g','72','-force_key_frames',frames,*cut.COLOUR,'-fps_mode','passthrough','-video_track_timescale','24000',
   '-af',fade,'-c:a','aac','-threads:a','1','-ar','48000','-ac','2','-b:a','320k',
   '-metadata','title=Between Lectures / Open House • Chapter %02d'%rows[0]['part'],
   '-metadata','artist=PROJECT UCL','-metadata','comment=Concertino | '+cut.CREDIT,
   '-movflags','+faststart+write_colr',output]
 with table.open('wb')as meter,sp.Popen(cmd,cwd=T,stdin=sp.PIPE)as enc:
  try:
   for r in rows:
    cut.wait_for_view()
    assert pos==r['start']-start
    print(r['stock'],r['shot'],pos,r['n'],flush=True)
    for chunk in cut.signal(W,r):
     meter.write(cut.probe(chunk,W).tobytes())
     enc.stdin.write(chunk);pos+=1
  finally:enc.stdin.close()
  if enc.wait():raise RuntimeError('Encoder stopped')
 assert pos==576 and table.stat().st_size==576*128*72


def audio(path,rows):
 def pull(p,sec):
  raw=sp.check_output([*FF0,'-ss',str(sec),'-t','24','-i',p,'-vn','-map','0:a:0','-f','s16le','-'])
  return np.frombuffer(raw,dtype='<i2').reshape(-1,2)
 x=pull(path,0);y=pull(cut.SCORE,rows[0]['start']//24)
 assert x.shape==y.shape==(24*48000,2)
 a=x[48000:-48000].astype('d');b=y[48000:-48000].astype('d')
 r=np.sum(a*b,axis=0)/np.sqrt(np.sum(a*a,axis=0)*np.sum(b*b,axis=0))
 assert r.min()>.97 and np.min(x)>-32768 and np.max(x)<32767
 return np.round(r,7).tolist()
def readback(path,table,rows):
 atoms=cut.chunks(path);assert atoms.index('moov')<atoms.index('mdat')
 ref=np.memmap(table,'u1',mode='r',shape=(576,72,128))
 cmd=[*FF0,'-threads','1','-i',path,'-map','0:v:0','-an','-sn','-dn','-threads','1',
      '-fps_mode','passthrough','-pix_fmt','yuv420p','-f','rawvideo','pipe:1']
 seen=set();pos=0;shots=[]
 with sp.Popen(cmd,stdout=sp.PIPE)as f:
  try:
   for r in rows:
    diff=[];err=[];prev=None
    for _ in range(r['n']):
     p=f.stdout.read(W*H*3//2);assert len(p)==W*H*3//2
     seen.add(hashlib.sha256(memoryview(p)[:W*H]).digest())
     x=cut.probe(p,W).astype('f')
     if prev is not None:diff.append(float(np.mean(abs(x-prev))))
     prev=x
     err.append(float(np.mean((x-ref[pos])**2)));pos+=1
    visible=diff[:-37]if r['stop']==cut.N else diff
    assert min(visible)>0 and max(visible)<37,(r['shot'],min(visible),max(visible))
    assert max(err)<130 and np.mean(err)<54
    shots.append(dict(shot=r['shot'],frames=r['n'],min_delta=round(min(visible),5),
          max_delta=round(max(visible),5),rmse=round(math.sqrt(np.mean(err)),5)))
   assert f.stdout.read(1)==b''
  finally:f.stdout.close()
  if f.wait():raise RuntimeError('Decoding failed')
 assert pos==len(seen)==576
 return dict(width=W,height=H,frames=pos,unique=len(seen),measured=sha(table),shots=shots,
    sha256=sha(path),size=path.stat().st_size,channels=audio(path,rows))
def chapter(part,check):
 rows,deps=reel(part)
 DIRECTORY.mkdir(exist_ok=True,parents=True)
 note='Chapter %02d'%part
 target=DIRECTORY/(note+'.mp4');index=L/(note+'.json');meter=T/(note+'.u8')
 if check:result=readback(target,meter,rows)
 else:
  with tempfile.TemporaryDirectory(dir=T)as work:
   mp4=Path(work)/'Image.mp4';tab=Path(work)/'Frames.u8'
   print_sample(mp4,tab,rows)
   result=readback(mp4,tab,rows)
   mp4.replace(target);tab.replace(meter)
 save(index,dict(report=result,inputs=deps,excerpt=str(target.relative_to(D))),check)
 print(note,result['size'],result['unique'],result['channels'],max(q['rmse']for q in result['shots']))
if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('part',choices=tuple(ROLES),type=int,nargs='+')
 parser.add_argument('--check',action='store_true')
 a=parser.parse_args()
 for p in a.part:chapter(p,a.check)
