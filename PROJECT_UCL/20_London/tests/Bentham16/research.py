"""Reference geometry only. No pictures enter the model, runtime or exports."""
from pathlib import Path
from urllib.parse import urlparse
from PIL import Image
import io,subprocess as sp,sys,requests,imageio_ffmpeg,json,hashlib
here=Path(__file__).parent
refs=json.loads((here/'public.json').read_text())
for name in sys.argv[1:]:
 u=refs[name]
 assert u.startswith("https://") and name.isalnum()
 try:
  r=requests.get(u,headers={"User-Agent":"Project UCL architectural modelling research"},timeout=10)
  r.raise_for_status()
  assert r.headers.get('Content-Type','').startswith('image/') and len(r.content)<12*1024**2
  img=Image.open(io.BytesIO(r.content))
  print(name,img.size,hashlib.sha256(r.content).hexdigest()[:16])
  img.verify()
  sp.run([imageio_ffmpeg.get_ffmpeg_exe(),'-v','error','-threads','1','-i','pipe:0','-vf',"scale=w='min(iw,1000)':h='min(ih,800)':force_original_aspect_ratio=decrease:force_divisible_by=2",'-frames:v','1','-threads','1','-y','-q:v','2',str(here/(name+'.jpg'))],input=r.content,check=True)
 except Exception as e:
  print(name,str(e)[:128])
