"""Student Centre. A finished nine-second chapter from the C8 exposures.
The clean sequence can be reviewed separately in a player at 1:1.
"""
from c8film16 import *
import re
K=3*PART
PLACE=D/'proofs/Halls/C8'
MOVIE=PLACE/'Gordon Street.mp4'
REPORT=L/'Gordon.json'
WORK=T/'Street'
def rolls():
 files=[];record=[];eyes=drawings()
 assert read(L/'Music.json')['sha256']==sha(TRACK)
 assert read(L/'Edit.json')['sha256']==sha(WS/'C8 Edit.blend')
 for j in range(1,4):
  doc,model=entry(group(j));m=read(doc)
  assert sha(model)==m['sha256']
  data=[];travel=[];levels=[];times=[]
  for n in range(1,PART+1):
   file=ORIG/f'{j:02d}/F{n:03d}.png'
   q=read(file.with_suffix('.json'))
   r=q['state']
   assert (r['frame'],r['shot'],r['mode'],r['spp'],r['depth'])==(n,j,'print',16,16)
   assert r['volume']==sha(doc)and r['scene']==m['sha256']
   assert r['index']==sha(D/'tools/c8render16.py') and r['engine']=='CYCLES'
   assert r['dimensions']==[2048,858]and r['backend']=='METAL' and r['bounces']>=6
   assert q['sha256']==sha(file)
   with file.open('rb')as f:assert f.read(26)[24:]==bytes((16,2))
   assert np.linalg.norm(np.array(q['eye'])-pose(eyes,j,n,m['prop']['centre'])['eye'])<.000021
   data.append(q['sha256']);travel.append(q['eye']);levels.append(q['mean']);times.append(q['seconds']);files.append(file)
  path=np.linalg.norm(np.diff(travel,axis=0),axis=1)
  assert min(path)>1.e-7 and np.max(np.abs(np.diff(levels)))<8.05
  record.append(dict(shot=j,negatives=data,metres=round(float(sum(path)),6),seconds=round(sum(times),2)))
 assert len(set(d for r in record for d in r['negatives']))==len(files)==K==216
 return files,record
def feed(files,args):
 with sp.Popen([*BEG,'-f','image2pipe','-threads','2','-framerate','24','-c:v','png','-i','pipe:0',*args],stdin=sp.PIPE,cwd=WORK)as q:
  try:
   for i,f in enumerate(files):
    if i%72==0:wait_for_view();print(i+1,f.name,flush=True)
    with f.open('rb')as src:shutil.copyfileobj(src,q.stdin)
  finally:q.stdin.close()
  assert q.wait()==0
def scores(files,movie):
 feed(files,['-threads','2','-i',movie,'-filter_complex_threads','2','-filter_complex',
   f'[0:v]{grade(SIZES[0])},settb=1/24,setpts=N,split=2[a][b];'+
   '[1:v]settb=1/24,setpts=N,split=2[c][d];[c][a]ssim=stats_file=ssim.txt[x];[d][b]psnr=stats_file=psnr.txt[y]',
   '-map','[x]','-map','[y]','-fps_mode','passthrough','-an','-f','null','-'])
 def scan(file,field):
  q=(WORK/file).read_text().splitlines()
  assert len(q)==K and [int(x.split(':')[1].split()[0])for x in q]==list(range(1,K+1))
  return np.array([float(re.search(r'(?:^| )'+field+':([0-9.]+)',x)[1])for x in q])
 s=scan('ssim.txt','All');p=scan('psnr.txt','psnr_y')
 assert min(s)>.958 and min(p)>34 and np.median(s)>.978
 meta=sp.check_output([*BEG,'-i',movie,'-f','ffmetadata','-']).decode().replace('\\=','=')
 assert NOTE in meta
 assert 'moov'in chunks(movie)
 x=sp.check_output([*BEG,'-threads','2','-i',movie,'-vn','-f','s16le','pipe:1'])
 assert 0<=len(x)//4-K*2000<1024
 report=campus.levels(movie)
 assert -22<report['lufs']<-13 and report['peak']<-1.
 return dict(frames=len(p),SSIM_min=round(float(s.min()),6),SSIM=round(float(s.mean()),6),
   dB_min=round(float(p.min()),2),dB_median=round(float(np.median(p)),2),loudness=report,samples=len(x)//4,
   sha256=sha(movie),bytes=movie.stat().st_size,music=sha(TRACK),script=sha(Path(__file__)))
def issue(check):
 PLACE.mkdir(parents=True,exist_ok=True);WORK.mkdir(exist_ok=True,parents=True)
 files,rec=rolls()
 out=MOVIE if check else WORK/'Next.mp4'
 if not check:
  feed(files,['-i',TRACK,'-map','0:v','-map','1:a','-map_metadata','-1','-filter_threads','2',
    '-vf',grade(SIZES[0]),'-af','atrim=end_sample=432000,afade=t=out:st=7.75:d=1.24:curve=hsin',
    '-c:v','libx264','-crf','11','-preset','medium','-g','72','-threads','3','-profile:v','high','-pix_fmt','yuv420p',
    '-colorspace','bt709','-color_range','tv','-color_primaries','bt709','-color_trc','bt709',
    '-fps_mode','passthrough','-video_track_timescale','24000','-c:a','aac','-b:a','320k','-ar','48000','-ac','2',
    '-movflags','+faststart','-metadata','title=Gordon Street  /  Student Centre','-metadata','composer=Project UCL  /  Counterfoil',
    '-metadata','comment='+NOTE,out])
 report=scores(files,out)
 print(report,flush=True)
 if not check:out.replace(MOVIE)
 save(REPORT,dict(**report,rolls=rec),check)
if __name__=='__main__':issue('--check'in sys.argv)
