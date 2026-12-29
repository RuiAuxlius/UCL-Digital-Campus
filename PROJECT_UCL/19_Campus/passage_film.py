"""Print the complete CAM 116, then add navigable chapters and a site-specific synthetic soundscape."""
from pathlib import Path
import sys,json,hashlib,subprocess as sp,re,struct,math
import imageio_ffmpeg

root=Path(__file__).resolve().parent
data=root/'Explore/data'
exe=root/'Explore/UCL Inside.app/Contents/MacOS/UCLInside'
db=json.loads((data/'inside.json').read_text())
cam=next(c for c in db['walks'] if c['id']==116)
n=cam['frames']
ff=imageio_ffmpeg.get_ffmpeg_exe()
work=root/'tests'
work.mkdir(exist_ok=True)
raw=work/'116_picture.mp4'
film=root/'Street_to_Desk_4K.mp4'
wav=work/'Passage.wav'
log=root/'logs'
log.mkdir(exist_ok=True)
def picture():
    tmp=work/'116_progress.mp4'
    with sp.Popen([exe,'--video',data,'116','1',str(n),'3840','0'],stdout=sp.PIPE) as shot:
        video=sp.Popen([ff,'-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s','3840x2160','-r','24','-i','pipe:0',
            '-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','h264_videotoolbox',
            '-b:v','58000k','-profile:v','high','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',
            '-g','48','-an',tmp],stdin=shot.stdout)
        shot.stdout.close()
        assert video.wait()==0 and shot.wait()==0
    tmp.replace(raw)
if __name__=='__main__' and sys.argv[1] in {'picture','all'}:picture()

def chapters():
    track=json.loads((root/'journey/track.json').read_text())
    assert track['source']==db['sha256'] and track['camera']==116
    steps=track['frames']
    assert len(steps)==101 and steps[-1]['frame']==n
    names=[(0,'Gower Street'),(10,'Main Quad'),(45,'Portico Steps'),(60,'Portico'),(69,'Flaxman Gallery'),(84,'Donaldson')]
    chapters=[(steps[i]['frame']-1,label)for i,label in names]
    contents=';FFMETADATA1\ntitle=UCL | From Street to Desk\ncomment=3D study | © OpenStreetMap contributors ODbL | Poly Haven CC0 | Synthesised environmental audio\n'
    for (start,label),end in zip(chapters,[j for j,_ in chapters[1:]]+[n]):
        contents+=f'[CHAPTER]\nTIMEBASE=1/24\nSTART={start}\nEND={end}\ntitle={label}\n'
    (work/'116.ffmeta').write_text(contents)
    return chapters

def mux():
    import wave
    with wave.open(str(wav),'rb') as f:
        assert (f.getnchannels(),f.getframerate(),f.getnframes())==(2,48000,2000*n)
    chapters()
    tmp=work/'116_master.mp4'
    sp.run([ff,'-v','error','-y','-i',raw,'-i',wav,'-f','ffmetadata','-i',work/'116.ffmeta',
       '-map','0:v:0','-map','1:a:0','-map_metadata','2','-map_chapters','2','-c:v','copy',
       '-c:a','aac','-b:a','256k','-movflags','+faststart',tmp],check=True)
    tmp.replace(film)
def verify():
    desc=chapters()
    decode=sp.run([ff,'-hide_banner','-xerror','-i',film,'-map','0:v:0','-map','0:a:0','-f','null','-'],capture_output=True,check=True)
    report=decode.stderr.decode('utf-8','replace')
    (log/'116_decoded.log').write_text(report)
    assert '3840x2160' in report and '24 fps' in report and 'Audio: aac' in report and '48000 Hz, stereo' in report
    assert re.findall('frame= *([0-9]+)',report)[-1]==str(n)
    assert all(label in report for _,label in desc)
    with film.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
    view=(data/cam['file']).read_bytes()
    path=[struct.unpack_from('<3f',view,144*i+128) for i in range(n)]
    length=sum(math.dist(a,b) for a,b in zip(path,path[1:]))
    rec=dict(file=film.name,sha256=sha,master=db['sha256'],camera=116,model_metres=round(length,2),fps=24,decoded=n,
             seconds=n/24,dimensions=[3840,2160],bytes=film.stat().st_size,audio='Synthesised stereo • 48 kHz AAC',
             chapters=[dict(first=first+1,title=name)for first,name in desc])
    (log/'116_movie.json').write_text(json.dumps(rec,ensure_ascii=False,indent=2))
    print(rec)
if __name__=='__main__':
    if sys.argv[1] in {'all','mux'}:mux()
    if sys.argv[1] in {'all','mux','verify'}:verify()
