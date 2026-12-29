"""Real-time East campus shot sampled from Blender CAM 90. Source motion at 24 fps."""
import hashlib,subprocess as sp,json,sys,tempfile,time,re
from pathlib import Path
from PIL import Image
import imageio_ffmpeg
D=Path(__file__).resolve().parent;C=D.parent
APP=C/'Explore/UCL Inside.app/Contents/MacOS/UCLInside';meta=json.loads((D/'data/inside.json').read_text())
route=next(w for w in meta['walks'] if w['id']==90)
n=route['frames'];FF=imageio_ffmpeg.get_ffmpeg_exe()
mood=sys.argv[2] if len(sys.argv)>2 else '1'
w=3840;h=2160
if sys.argv[1]=='proof':
    folder=C/'tests'/('cross'+mood);folder.mkdir(exist_ok=True)
    frames=[1]+list(range(134,n,135))+[n]
    with tempfile.NamedTemporaryFile('w') as f:
        f.write('\n'.join('90 %d %d'%(j,j) for j in frames));f.flush()
        with sp.Popen([APP,'--sequence',D/'data','640',mood,f.name],stdout=sp.PIPE) as t:
            for k in frames:
                im=Image.frombytes('RGBA',(640,360),t.stdout.read(640*360*4));im.convert('RGB').save(folder/f'{k:04d}.jpg',quality=93,subsampling=0)
            assert t.wait()==0
    sys.exit()
out=D/'Thornton_Bridge_4K.mp4';tmp=out.with_suffix('.building.mp4')
if sys.argv[1]=='write':
    with sp.Popen([APP,'--video',D/'data','90','1',str(n),str(w),mood],stdout=sp.PIPE) as shot:
        proc=sp.Popen([FF,'-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',f'{w}x{h}','-r','24','-i','pipe:0','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','h264_videotoolbox','-b:v','55000k','-profile:v','high','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-metadata','title=UCL East  |  Thornton Bridge','-metadata','comment=Independent study · © OpenStreetMap contributors ODbL · Poly Haven CC0','-movflags','+faststart',tmp],stdin=shot.stdout)
        shot.stdout.close();code=proc.wait();assert shot.wait()==0 and code==0
    tmp.replace(out)
r=sp.run([FF,'-hide_banner','-xerror','-i',out,'-f','null','-'],capture_output=True,check=True)
log=r.stderr.decode('utf8','replace')
(C/'logs/East_decoded.log').write_text(log)
assert '3840x2160' in log and '24 fps' in log and re.findall('frame= *([0-9]+)',log)[-1]==str(n)
with out.open('rb') as f:hsh=hashlib.file_digest(f,'sha256').hexdigest()
(C/'logs/East_movie.json').write_text(json.dumps(dict(source=meta['source'],model_hash=meta['sha256'],movie=out.name,sha256=hsh,decoded=n,dimensions=[w,h],fps=24,audio=False,mood=mood),indent=2))
print('Decoded',n,'frames from',out,'sha256',hsh,flush=True)
