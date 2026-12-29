"""Export real 3D frames from the Mac application. Native, unscaled raster sizes."""
from pathlib import Path
import sys,subprocess as sp,tempfile,json,time,struct,hashlib,os,argparse
from PIL import Image,ImageStat
import imageio_ffmpeg
D=Path(__file__).resolve().parent;APP=D/'Explore/UCL Inside.app/Contents/MacOS/UCLInside';FF=imageio_ffmpeg.get_ffmpeg_exe()
p=argparse.ArgumentParser()
p.add_argument('model');p.add_argument('action',choices=['movie','contact','plates','audit','speed'])
p.add_argument('--data',type=Path,default=D/'Explore/data');p.add_argument('--width',type=int,default=3840);p.add_argument('--mood',type=int,default=0)
p.add_argument('--output',type=Path,default=D);p.add_argument('--views',default='');a=p.parse_args()
info=json.loads((D/'logs'/(a.model+'.json')).read_text());metadata=json.loads((a.data/'inside.json').read_text());assert info['sha256']==metadata['sha256']
w=a.width;h=w*9//16;assert w%16==0
dest=a.output.resolve();dest.mkdir(exist_ok=True,parents=True);main=dest/'Inside_Bloomsbury_4K.mp4';proof=dest/'proof';proof.mkdir(exist_ok=True)
def gen(frames):
    with tempfile.NamedTemporaryFile('w',suffix='.txt') as edl:
        for i in frames:edl.write(f'120 {i} {i}\n' if i>0 else f'{i} 1 1\n')
        edl.flush()
        with sp.Popen([APP,'--sequence',a.data,str(w),str(a.mood),edl.name],stdout=sp.PIPE) as child:
            try:
                for i in frames:
                    raw=child.stdout.read(w*h*4)
                    assert len(raw)==w*h*4,(i,len(raw))
                    yield i,Image.frombytes('RGBA',(w,h),raw).convert('RGB')
            finally:
                child.stdout.close()
            assert child.wait()==0
def movie():
    tmp=main.with_suffix('.writing.mp4')
    al=D.parent/'13_Animation/After_Rain.wav'
    if not al.exists():al.parent.mkdir(exist_ok=True);sp.run([sys.executable,D.parent/'04_Scripts/score.py','--output',al],check=True)
    cmd=[FF,'-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',f'{w}x{h}','-r','24','-i','pipe:0','-i',al,'-map','0:v','-map','1:a','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','h264_videotoolbox','-b:v','65000k','-profile:v','high','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','256k','-metadata','title=Inside Bloomsbury','-metadata','comment=Model UCL · © OpenStreetMap contributors ODbL · Poly Haven CC0','-movflags','+faststart',tmp]
    with sp.Popen([APP,'--video',a.data,'120','1','1440',str(w),str(a.mood)],stdout=sp.PIPE) as shot:
        proc=sp.Popen(cmd,stdin=shot.stdout)
        shot.stdout.close()
        code=proc.wait()
        assert shot.wait()==0 and code==0
    tmp.replace(main);verify()
def verify():
    import re
    r=sp.run([FF,'-hide_banner','-xerror','-i',main,'-map','0:v','-map','0:a','-f','null','-'],capture_output=True,check=True)
    report=r.stderr.decode('utf8','replace')
    (dest/'logs').mkdir(exist_ok=True)
    (dest/'logs/decoded.log').write_text(report)
    assert '3840x2160' in report and '24 fps' in report and 'Audio: aac' in report and re.findall('frame= *([0-9]+)',report)[-1]=='1440'
    with main.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
    qs=dict(file=main.name,hash=sha,master=info['sha256'],width=3840,height=2160,fps=24,decoded=1440,audio='AAC stereo',bytes=main.stat().st_size,edit=info['edit'])
    (dest/'logs/movie.json').write_text(json.dumps(qs,ensure_ascii=False,indent=1));print('Decoded',sha,flush=True)
    for part in info['edit']:
        sec=(part['first']+part['last']-2)/48.
        sp.run([FF,'-loglevel','error','-y','-ss',str(sec),'-i',main,'-frames:v','1','-vf','scale=640:360','-q:v','2',proof/('shot_%04d.jpg'%part['first'])],check=True)
if a.action=='contact':
    frames=[f for v in info['edit'] for f in (v['first'],(v['first']+v['last'])//2,v['last'])]
    for f,im in gen(frames):im.save(proof/('frame_%04d.jpg'%f),quality=94,subsampling=0)
elif a.action=='plates':
    (dest/'images').mkdir(exist_ok=True)
    frames=[-int(f) for f in (a.views.split(',') if a.views else sorted(info['cameras'],key=int))]
    for f,im in gen(frames):
        assert max(ImageStat.Stat(im).stddev)>3
        im.save(dest/'images'/('Inside_%02d.jpg'%-f),quality=96,subsampling=0)
elif a.action=='movie':movie()
elif a.action=='audit':verify()
else:sp.run([APP,'--video',a.data,'120','281','304',str(w),str(a.mood)],stdout=sp.DEVNULL,check=True)
