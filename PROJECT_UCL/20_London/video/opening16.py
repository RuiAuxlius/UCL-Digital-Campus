"""A lossless extract of the first two original 4K movements for review."""
from pathlib import Path
import subprocess as sp,hashlib,json
from imageio_ffmpeg import get_ffmpeg_exe
import numpy as np
D=Path(__file__).resolve().parents[1]
T=D/'tmp/films/Lectures';Q=T/'print/3840';FF=get_ffmpeg_exe()
def sha(f):
 with f.open('rb')as a:return hashlib.file_digest(a,'sha256').hexdigest()
def run(*args):return sp.check_output([FF,'-v','error','-nostdin','-xerror',*args])
def coded(file,concat=False):
 arg=['-f','concat','-safe','1']if concat else []
 return run(*arg,'-i',file,'-map','0:v','-c:v','copy','-bsf:v','h264_mp4toannexb,filter_units=pass_types=1|5',
  '-f','hash','-hash','sha256','-').decode().strip()
def delivery():
 src=[]
 for num in (1,2):
  shot=Q/str(num)/'part3840.mp4'
  assert sha(shot)==json.loads((shot.parent/'picture.json').read_bytes())['sha256']
  src.append("file '"+str(shot.relative_to(Q))+"'")
 path=Q/'opening.txt';path.write_text('\n'.join(src)+'\n')
 out=D/'video/Campus'/'First Light 4K.mp4'
 wait=Q/'firstlight.mp4'
 run('-y','-f','concat','-safe','1','-i',path,'-i',T/'mix.wav','-map','0:v:0','-map','1:a:0','-c:v','copy','-t','48',
     '-af','atrim=end_sample=2304000,afade=t=out:st=46.29:d=1.69:curve=hsin','-c:a','aac','-b:a','288k','-ar','48000','-ac','2',
     '-movflags','+faststart','-metadata','title=First light   /   课间 · 序曲','-metadata','album=Between Lectures',
     '-metadata','comment=University College London | 3D architectural study | Cameras 6011–6026 | Music Concertino',wait)
 v=coded(path,True);assert coded(wait)==v
 frames=np.frombuffer(run('-threads','2','-i',wait,'-an','-filter_threads','1','-vf','scale=40:22:flags=area',
   '-pix_fmt','gray','-f','rawvideo','-'),'u1').reshape(-1,22,40)
 audio=np.frombuffer(run('-threads','1','-i',wait,'-vn','-f','f32le','-'),'f').reshape(-1,2)
 assert len(frames)==1152 and abs(len(audio)-2304000)<=1024 and np.max(frames,axis=(1,2)).min()>2
 assert np.max(np.abs(audio))<1 and np.std(audio[:,0])>.015
 wait.replace(out)
 log=dict(movie=out.name,picture=v,sha256=sha(out),frames=len(frames),samples=len(audio),
          audioPeak=round(float(np.max(np.abs(audio))),4),bytes=out.stat().st_size)
 (D/'logs/Opening16.json').write_text(json.dumps(log,indent=1)+'\n')
 print(log)
if __name__=='__main__':delivery()
