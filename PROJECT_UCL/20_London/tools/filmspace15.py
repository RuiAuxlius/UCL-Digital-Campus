"""Audit silent working reels against a finished, decoded local movie.
Default is read-only. --retire is restricted to this production's silent
reels. No master, draft, music, proof image, edit or log is ever removed.
"""
import json,hashlib,subprocess as sp,argparse,re,os
from pathlib import Path
from imageio_ffmpeg import get_ffmpeg_exe
D=Path(__file__).resolve().parents[1];T=D/'tmp/films';L=D/'logs'
FILMS={'Passage':('Between Two Gates',2304),'Refrain':('Share/Refrain',1152),
       'Lectures':('Between Lectures',6912),'Lectures16':('Between Lectures',6912),'Intermezzo16':('Between Lectures Tall',2304),'OneTake':('Flagstones',4413)}
def read(p):return json.loads(p.read_text())
def digest(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def picture(p):
 # Ignore wrapper, time base, per-reel SPS/PPS and the added sound streams.
 # Compare the complete concatenation of coded H264 picture slices.
 options=['-f','concat','-safe','1']if p.suffix=='.txt'else []
 out=sp.check_output([get_ffmpeg_exe(),'-nostdin','-v','error','-xerror',*options,'-i',str(p),'-map','0:v:0','-c:v','copy',
     '-bsf:v','h264_mp4toannexb,filter_units=pass_types=1|5','-f','hash','-hash','sha256','-']).decode().strip()
 if not re.fullmatch(r'SHA256=[0-9a-f]{64}',out):raise ValueError(out)
 return out[7:]
def need(ok,p):
 if not ok:raise ValueError(p)
def measure(name,w):
 draft=w==960
 title,n=FILMS[name];roll=name=='OneTake';lec=name in ('Lectures','Lectures16');portrait=name=='Intermezzo16'
 if portrait:need(w==3840,w)
 base=T/name/('print' if lec or portrait else '')/str(w)
 need(base.resolve()==base and base.is_relative_to(T),base)
 master=base/('review.mp4'if roll else 'preview.mp4')if draft else D/'video'/(title+' 4K.mp4')
 report=base/'report.json'if draft or not(roll or lec)else L/('film_flagstones.json'if roll else 'film_lectures.json')
 if not draft and name=='Lectures16':report=L/'Halls16'/report.name
 if portrait:report=L/'Halls16/TallMaster16.json'
 q=read(report)
 need(not master.is_symlink()and q['frames']==q['decode']['decoded_frames']==n and q['fps']==24 and q['sha256']==digest(master),master)
 seq=base/('rolls.txt'if roll else 'print.txt')
 files=(['roll%04d.mp4'%i for i in range(1,n+1,576)]if roll else [f'{i}/part{w}.mp4' for i in range(1,13 if lec else 5)])
 if portrait:files=[f'{i}/phone3840.mp4'for i in range(1,9)]
 need(seq.read_text().splitlines()==[f"file '{i}'" for i in files],seq)
 def ref(i,path):
  if roll or portrait:return q['reels'][i]['sha256']
  if lec:return q['parts'][i]['negative']
  return read(path.with_suffix('.json'))['sha']
 items={};stamp={}
 def bind(p,sha=None):
  need(p.resolve()==p and p.is_relative_to(base)and p.is_file() and p!=master,p)
  st=p.stat();stamp[p]=st
  h=digest(p);need(sha is None or h==sha,p)
  items[str(p.relative_to(D))]=dict(bytes=st.st_size,sha256=h)
 for i,f in enumerate(files):
  p=base/f;bind(p,ref(i,p))
  if name=='Lectures16' and not draft and q['parts'][i]['take']['archive']:
   prev=T/'Lectures/print/3840'/f
   if prev.exists():
    need(prev==prev.resolve()and p.samefile(prev)and prev.is_relative_to(T/'Lectures/print'),prev)
    need(read(prev.with_name('picture.json'))['sha256']==ref(i,p),prev)
    stamp[prev]=prev.stat()
    items[str(p.relative_to(D))]['same_archive_file']=str(prev.relative_to(D))
 v=picture(master)
 need(v==picture(seq),seq)
 if draft and not (lec or roll)and (base/'picture.mp4').is_file():
  p=base/'picture.mp4';bind(p);need(picture(p)==v,p)
 result=dict(movie=str(master.relative_to(D)),sha256=q['sha256'],frames=n,reels=items,slices=v,bytes=sum(a['bytes']for a in items.values()))
 print('Verified',name,w,len(items),'silent files',result['bytes'],v,flush=True)
 return result,stamp
def main():
 a=argparse.ArgumentParser(description=__doc__);a.add_argument('films',choices=FILMS,nargs='+')
 a.add_argument('--width',nargs='+',type=int,choices=[960,3840],default=[960,3840])
 a.add_argument('--retire',action='store_true');args=a.parse_args()
 paths={};jobs={}
 for name in dict.fromkeys(args.films):
  for w in dict.fromkeys(args.width):
   result,refs=measure(name,w);paths.update(refs);jobs[f'{name}{w}']=result
 for key,result in jobs.items():
  (L/f'ReelProof{key}.json').write_text(json.dumps(result,indent=1)+'\n')
 if args.retire:
  for p,ref in paths.items():
   st=p.lstat()
   need(p==p.resolve()and os.path.samestat(st,ref)and(st.st_size,st.st_mtime_ns)==(ref.st_size,ref.st_mtime_ns),p)
  for p in paths:p.unlink()
  print('Retired silent working reels',len(paths),'bytes',sum(r.st_size for r in paths.values()))
if __name__=='__main__':main()
