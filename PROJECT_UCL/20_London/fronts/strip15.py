"""Downsample our rendered plates for a file://-safe index. No photo inputs."""
from pathlib import Path
import hashlib,subprocess as sp,json,sys,re
import imageio_ffmpeg
from PIL import Image
D=Path(__file__).resolve().parents[1]
F=D/'fronts'
P=D/'proofs/South';B=P/'Strip'
FF=imageio_ffmpeg.get_ffmpeg_exe()
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def ordered():
 ids=list(map(int,re.findall(r'\[(24\d\d),', (F/'SouthGuide.js').read_text())))
 assert len(ids)==len(set(ids))>30
 return ids
def to(src,dest,size,maxsize=False):
 filt='scale=%d:%d:force_original_aspect_ratio=decrease:flags=lanczos'%size if maxsize else 'scale=%d:%d:flags=lanczos'%size
 sp.run([FF,'-y','-v','error','-nostdin','-threads','1','-i',str(src),'-filter_threads','2','-vf',filt,
  '-frames:v','1','-pix_fmt','yuvj444p','-q:v','2',str(dest)],check=True)
 with Image.open(dest)as im:im.load();assert im.width<=size[0]and im.height<=size[1]
 return dict(source=str(src.relative_to(P)),source_sha=sha(src),path=str(dest.relative_to(P)),sha256=sha(dest))
def build(quick=False):
 B.mkdir(exist_ok=True,parents=True)
 records=[];ids=ordered()
 for i in ids:
  p=P/'Pair'/f'015-{i}.png'
  records.append(to(p,B/f'{i}.jpg',(384,216)))
 records.append(to(P/'Pair/015-2460.png',P/'poster.jpg',(1440,810)))
 if not quick:
  for i in range(2520,2529):
   records.append(to(P/'Cycles'/f'Between Two Gates {i}.png',B/f'{i}.jpg',(1200,1200),True))
  (P/'Strip.json').write_text(json.dumps(records,indent=1)+'\n')
 print(len(records),'preview images including poster')
if __name__=='__main__':build('--proof'in sys.argv)
