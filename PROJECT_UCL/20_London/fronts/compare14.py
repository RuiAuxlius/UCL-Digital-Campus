"""Generate the downsampled web gallery from verified paired Metal exposures.
Camera, lens, aspect, pixel count, weather and animation time must agree.
"""
from pathlib import Path
import json,subprocess,hashlib,re,numpy as np
from PIL import Image
import imageio_ffmpeg
D=Path(__file__).resolve().parents[1];dst=D/'proofs/WalkingIn';pair=dst/'Compare'
def digest(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def jobs(path):return {int(r['label'].replace('plate','')):r for r in json.loads(path.read_text())}
def gallery():
 ff=imageio_ffmpeg.get_ffmpeg_exe()
 chosen=list(map(int,re.findall(r"\[(2[3][0-9][0-9]),'",(D/'fronts/walking14.js').read_text())))
 assert len(chosen)==len(set(chosen))
 a=jobs(pair/'jobs013.json');b=jobs(dst/'jobs014.json')
 info=[]
 for k in chosen:
  x=a[k];y=b[k]
  for key in ('pose','weather','snapshot','exact','fixed','preset','frames','width','warm'):
   assert x[key]==y[key],(k,key)
  assert x['fixed']and x['snapshot']and x['width']==3840
  row=dict(view=k,eye=x['pose'][32:35],width=x['width'],pose_hash=hashlib.sha256(np.asarray(x['pose'],'<f4').tobytes()).hexdigest())
  pics=[]
  for root,edition in ((pair,'013'),(dst,'014')):
   src=root/f'{edition}-{k}.png'
   with Image.open(src)as im:assert im.size==(3840,2160)
   out=pair/f'{edition}-{k}.jpg'
   subprocess.run([ff,'-y','-hide_banner','-loglevel','error','-threads','2','-i',src,
    '-vf','scale=1920:1080:flags=lanczos+accurate_rnd+full_chroma_int,format=yuvj444p','-q:v','2','-frames:v','1',out],check=True)
   row[edition]=dict(full=digest(src),preview=digest(out))
   with Image.open(out)as im:
    assert im.size==(1920,1080);p=np.asarray(im.convert('L'))[::8,::8].astype('f');pics.append(p)
    row[edition].update(mean=round(float(p.mean()),2),sigma=round(float(p.std()),2))
   assert row[edition]['sigma']>3. or edition=='013'
  row['change']=round(float(np.abs(pics[0]-pics[1]).mean()),2)
  print(k,[row[v]['mean'] for v in ('013','014')],[row[v]['sigma']for v in ('013','014')],row['change'],flush=True)
  info.append(row)
 (D/'logs/Pairs14.json').write_text(json.dumps(info,indent=1)+'\n')
if __name__=='__main__':gallery()
