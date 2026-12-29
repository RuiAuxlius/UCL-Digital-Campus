"""Publish the optical bench from a completed motion_bench run, offline.
Preserve the two 8-bit RGB samples side by side. Validate the final WebP
against the incoming unscaled pixels of every frame. No frame interpolation.
"""
from pathlib import Path
from PIL import Image
import subprocess,sys,json,os,hashlib,numpy as np
import imageio_ffmpeg
V=Path(__file__).resolve().parent
D=V.parent
E=D/'Explore/inspection/motion'
FF=imageio_ffmpeg.get_ffmpeg_exe()
def encode(paths,target,crop=None):
 command=[FF,'-hide_banner','-v','error','-y']
 for p in paths:
  command+=['-threads','1']
  if crop:command+=['-start_number','3']
  command+=['-i',str(p)]
 part='crop=640:360:%d:%d,'%crop if crop else ''
 filter_=''.join('[%d:v]'%j+part+'format=bgra[z%d];'%j for j in [0,1])
 filter_+='[z0][z1]hstack=2'+(',tile=1x8:nb_frames=8'if crop else'')
 dest=target.with_suffix('.writing.webp')
 subprocess.run(command+['-filter_complex_threads','1','-filter_complex',filter_,
  '-an','-frames:v','1','-threads','1','-c:v','libwebp','-lossless','1','-compression_level','2',str(dest)],check=True)
 w,h=(640,360)if crop else(1440,810)
 with Image.open(dest)as f:
  assert f.size==(w*2,8*h if crop else h)
  for j,path in enumerate(paths):
   for i in range(8 if crop else 1):
    filename=str(path)%(i+3) if crop else path
    with Image.open(filename)as r:
     a=np.asarray(r.convert('RGB'))
     if crop:
      x,y=crop;a=a[y:y+h,x:x+w]
     assert np.array_equal(a,np.asarray(f.crop((w*j,h*i,w*(j+1),h*(i+1))).convert('RGB'))),filename
 dest.replace(target)
 return dict(bytes=target.stat().st_size,sha256=hashlib.sha256(target.read_bytes()).hexdigest())
def main(tag):
 assert tag.isalnum()
 E.mkdir(exist_ok=True,parents=True)
 os.chdir(D)
 prior,full=tag+'prior',tag+'full'
 def read(p):return json.loads(Path(p).read_text())
 check=read('logs/travel_'+full+'.json')['views']
 pan=read('logs/pan_'+full+'.json')['versions']
 data={}
 for name,xy in {'iron':(408,138),'still':(384,99),'steps':(421,233),'pit':(0,392),'keys':(408,300)}.items():
  a=pan[prior][name];b=pan[full][name]
  assert a['count']==b['count']==8
  cuts=[]
  for kind,sub,crop in [('wide','-003',None),('detail','-%03d',xy)]:
   paths=[D/'tmp/Pace'/n/(name+sub+'.png')for n in (prior,full)]
   cuts.append(encode(paths,E/(name+'-'+kind+'.webp'),crop))
  delta=100*(1-b['results']['motionError']/a['results']['motionError'])
  assert delta>0 and check[name][full]['ssim']>check[name][prior]['ssim']
  data[name]=dict(xy=xy,dx=b['dx'],dy=b['dy'],ssim=[check[name][n]['ssim'] for n in [prior,full]],
   movement=[a['results']['motionError'],b['results']['motionError']],improvement=round(delta,1),files=cuts)
  print(name,'%.1f%%'%delta,sum(e['bytes']for e in cuts),flush=True)
 (E/'measures.js').write_text('const onFoot='+json.dumps(data,indent=1)+';\n')
if __name__=='__main__':main(sys.argv[1]if len(sys.argv)>1 else'Release34')
