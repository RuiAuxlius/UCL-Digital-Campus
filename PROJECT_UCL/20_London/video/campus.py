"""Native 24p walk and aerial films. No flat-plate input, interpolation or optical flow.

Render from the exact exported Blender track, generate matching environmental
audio, encode and decode both streams, then publish by atomic rename. A failed
attempt cannot replace a film.  See --help for the presets and local data paths.
"""
from pathlib import Path
from dataclasses import dataclass
import sys, json, time, argparse, hashlib, os, math, re, shutil, subprocess as sp
import struct, array
import imageio_ffmpeg
D = Path(__file__).resolve().parents[1]
BASE = D/'viewer/build'
TEMP = D/'tmp/films'
VIDEO = D/'video'
FF = imageio_ffmpeg.get_ffmpeg_exe()
FPS = 24
RATE = 48000
@dataclass
class Film:
    stem: str
    title: str
    cam: int
    weather: int
    chapters: tuple = ()
    ev: float = 0.
    east: bool = False
    flight: bool = False
    day: tuple = ()
    score: str = ''
    span: tuple = ()
    @property
    def data(self):return BASE/('east' if self.east else 'bloomsbury')
    def track(self):
        data=json.loads((self.data/'inside.json').read_text())
        mesh=json.loads((self.data/'scene.json').read_text())
        assert data['sha256']==mesh['sha256'] and data['site']==self.data.name
        cam=next(i for i in data['walks'] if i['id']==self.cam)
        src=self.data/cam['file']
        assert src.stat().st_size==144*cam['frames']
        return data,cam,src

FILMS = {
    'walk':Film('Gower to Donaldson','From Gower Street to the Donaldson Reading Room',116,0,
      ((1,'Gower Street'),(273,'Main Quad'),(1223,'Ascending the steps'),(1631,'Portico'),(1875,'Flaxman Gallery'),(2282,'Donaldson Reading Room'))),
    # The original CAM 11 has four takes including an aerial. This film
    # uses the uninterrupted ascent and turn from its first take only.
    'turn':Film('On the Steps','On the Steps · The view to Gower Street',11,2,
       ((1033,'Beneath the pediment'),(1370,'Looking up'),(1633,'Back to Gower Street')),span=(1033,1752)),
    'orbit':Film('Above the College','Above the College · Bloomsbury',1980,2,
      ((1,'Main Quad'),(480,'Wilkins Building'),(890,'The central campus'),(1207,'Over the rooftops')),
      flight=True,score='Borrowed Light.wav'),
    'day':Film('One Day','One Day · The seventh of September',1981,1,
      ((1,'04:05 UTC'),(285,'08:00 UTC'),(575,'12:00 UTC'),(865,'16:00 UTC'),(1082,'19:00 UTC')),
      flight=True,day=(4.08,19.97),score='Meridian.wav'),
    'bedford':Film('From Bedford Way','From Bedford Way · Across UCL',1982,1,
      ((1,'Bedford Way'),(705,'Gordon Square'),(1121,'Gordon Street'),(1460,'The central campus'),(1822,'Looking back from the north')),
      flight=True,score='College Air.wav'),
    'fields':Film('Weather in the Quad','UCL · Weather in the Quad',1981,1,
      ((1,'Morning | Shortwave irradiance'),(385,'Midday | Wind around the Portico'),
       (769,'Afternoon | Surface temperature')),flight=True,score='The Weatherglass.wav'),
    'thornton':Film('Waterworks River','UCL East · Thornton Bridge',90,0,east=True),
    'east':Film('The Two Atria','UCL East · From atrium to atrium',135,1,east=True),
}

def digest(path):
    with Path(path).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def checked(args):
    return sp.run(args,capture_output=True,check=True)
def parse(r,pattern):return re.findall(pattern,r)[-1]
def levels(path,raw=False):
    args=[FF,'-hide_banner','-nostats']
    if raw:args+=['-ar','48000','-ac','2','-f','f32le']
    r=checked([*args,'-i',path,'-vn','-af','ebur128=peak=true:framelog=verbose','-f','null','-']).stderr.decode(errors='replace')
    return dict(lufs=float(parse(r,r'I:\s+([\d.-]+) LUFS')),lra=float(parse(r,r'LRA:\s+([\d.-]+) LU')),peak=float(parse(r,r'Peak:\s+([\d.-]+) dBFS')))
def distance(src,first,last):
    with src.open('rb') as f:
        f.seek((first-1)*144)
        rows=[r for r in struct.iter_unpack('<128x3f4x',f.read((last-first+1)*144))]
    assert len(rows)==last-first+1
    steps=[math.dist(a,b) for a,b in zip(rows,rows[1:])]
    assert not steps or (max(steps)<.85 and min(steps)>=0.)
    return round(sum(steps),4),round(max(steps or [0]),5),rows

def compile_stroll():
    src=VIDEO/'stroll.cpp'
    bin=D/'tests/stroll'
    watch=[src, D/'viewer/sound3.hpp',D/'viewer/foley3.hpp',D/'viewer/hinge_tone.hpp',D/'viewer/walk3.hpp']
    if not bin.is_file() or bin.stat().st_mtime<max(p.stat().st_mtime for p in watch):
        sp.run(['xcrun','clang++','-O3','-std=c++17','-mmacosx-version-min=13.0','-arch','arm64',src,'-o',bin],check=True)
    return bin

def render(job,film,width,bitrate,dst,software=False):
    # RGB is read from a full resolution Metal target. No changes to framing.
    args=[BASE/'London','--job',film.data,BASE/'london.metal',str(width),job]
    enc=['-c:v','h264_videotoolbox','-b:v',str(bitrate)+'k','-profile:v','high']
    if software:enc=['-c:v','libx264','-crf','15','-preset','fast','-threads','3','-profile:v','high']
    colour='scale=in_range=pc:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p,setsar=1'
    tmp=dst.with_suffix('.new.mp4')
    import contextlib
    stream=dst.with_suffix('.field.log').open('wb')if film is FILMS['fields']else contextlib.nullcontext(None)
    with stream as out, sp.Popen(args,stdout=sp.PIPE,cwd=D,stderr=out) as cam:
        vid=sp.Popen([FF,'-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',f'{width}x{width*9//16}',
          '-r','24','-i','pipe:0','-vf',colour,*enc,'-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',
          '-color_range','tv','-g','48','-an',tmp],stdin=cam.stdout)
        cam.stdout.close()
        vc=vid.wait()
        cc=cam.wait()
        if cc or vc:raise RuntimeError(f'Image stream failed, renderer {cc}, codec {vc}')
    tmp.replace(dst)


def sound(film,src,first,last,dst,silent_score=False):
    # 2,000 samples for each frame. Keep the natural differences in space
    # between the square, portico, gallery and reading room.
    n=last-first+1
    audio=dst.with_suffix('.f32')
    args=[compile_stroll(),film.data,src,str(first),str(last),str(film.weather),
           str(int(film.east)),str(int(not film.flight)),audio]
    if not film.flight:
        bank=BASE/'Soundwalk.ucl'
        assert digest(bank)==json.loads((D/'score/library/Ambience/index.json').read_text())['sha256']
        args.extend([bank,str(film.cam)])
    take=checked(args)
    feature=take.stderr.decode().strip()
    assert audio.stat().st_size==n*2000*8
    floor=levels(audio,True)
    score=bool(film.score) and not silent_score
    goal=-31.3 if score else -20.45
    gain=min(goal-floor['lufs'],-2.25-floor['peak'])
    note=dict(field=floor,position=feature,trim_db=round(gain,3))
    if not film.flight:note.update(foley_sha256=digest(bank))
    # Fades on the environmental track prevent abrupt edge transients.
    edge=min(n/24*.175,1.087)
    voice=f'volume={gain:.4f}dB,afade=t=in:d={edge:.5f},afade=t=out:st={n/24-edge:.5f}:d={edge:.5f}'
    call=[FF,'-nostdin','-y','-v','error','-ar','48000','-ac','2','-f','f32le','-i',audio]
    if score:
        wav=D/'score'/film.score
        a=levels(wav);note.update(score=film.score,music=a,score_sha=digest(wav))
        change=min(-17.9-a['lufs'],-3.49-a['peak'])
        scorefx=f'atrim=start_sample={2000*(first-1)}:end_sample={2000*last},asetpts=PTS-STARTPTS,volume={change:.5f}dB'
        if first>1:scorefx+=f',afade=t=in:d={edge:.5f}'
        scorefx+=f',afade=t=out:st={n/24-edge:.5f}:d={edge:.5f}'
        graph=f'[0:a]{voice}[fx];[1:a]{scorefx}[music];[fx][music]amix=inputs=2:normalize=0:duration=first'
        call+=['-i',wav,'-filter_complex',graph]
    else:call+=['-af',voice]
    tmp=dst.with_suffix('.tmp.wav')
    sp.run([*call,'-c:a','pcm_s24le','-ar','48000','-ac','2',tmp],check=True)
    import wave
    with wave.open(str(tmp),'rb')as f:
        assert (f.getnframes(),f.getframerate(),f.getnchannels(),f.getsampwidth())==(n*2000,48000,2,3)
    level=levels(tmp)
    assert -70.<level['lufs']<-8. and level['peak']<-.9,(level,note)
    note.update(printed=level,samples=n*2000)
    tmp.replace(dst)
    print('Sound',note,flush=True)
    return note

def chapters(film,cam,first,last,dst):
    notes=[';FFMETADATA1','title=UCL | '+film.title,'artist=PROJECT UCL',
        'comment=Blender geometry, Metal renderer | © OpenStreetMap contributors ODbL | © Environment Agency. Contains OS data © Crown copyright and database right | HSRD-100 Digital Reality Lab CC BY 4.0 | Poly Haven CC0 | Original stereo mix and synthesised environmental audio'+('' if film.flight else ' | Field sounds from Joseph Sardin, BigSoundBank CC0')]
    points=[(n,name) for n,name in film.chapters if first<=n<=last]
    if not points or points[0][0]!=first:points.insert(0,(first,cam['name']))
    for (n,name),end in zip(points,[k for k,_ in points[1:]]+[last+1]):
        assert n<end
        notes.extend(('[CHAPTER]','TIMEBASE=1/24','START='+str(n-first),'END='+str(end-first),'title='+name))
    dst.write_text('\n'.join(notes)+'\n',encoding='utf-8')
    return [dict(frame=n-first+1,name=title) for n,title in points]

def mux(raw,wav,caption,dst):
    sp.run([FF,'-nostdin','-v','error','-y','-i',raw,'-i',wav,'-f','ffmetadata','-i',caption,
      '-map','0:v:0','-map','1:a:0','-map_metadata','2','-map_chapters','2','-c:v','copy',
      '-c:a','aac','-b:a','320k','-movflags','+faststart',dst],check=True)


def verify(dst,width,n,chapters,log,portrait=False):
    shape=(width*9//16,width) if portrait else (width,width*9//16)
    thumb=(54,96) if portrait else (96,54)
    # Decode every encoded frame, check timing and write A/V statistics.
    # Reject stuck frames over a long interval and abrupt brightness steps.
    import numpy as np
    cmd=[FF,'-nostdin','-hide_banner','-xerror','-i',dst,'-map','0:v:0','-an',
      '-vf',f'scale={thumb[0]}:{thumb[1]}:flags=area','-f','rawvideo','-pix_fmt','gray','pipe:1']
    scan=checked(cmd)
    transcript=scan.stderr.decode('utf-8','replace')
    if portrait:
        # The FFmpeg human-readable stream summary clips long credit tags.
        # Read the complete on-disk metadata from this MP4 a second way.
        raw=checked([FF,'-nostdin','-v','error','-i',dst,'-map_metadata','0','-map_chapters','-1','-f','ffmetadata','pipe:1']).stdout.decode('utf-8')
        assert raw.startswith(';FFMETADATA1') and 'comment='in raw
        transcript+='\nFull file tags\n'+raw
    log.write_text(transcript)
    assert f'{shape[0]}x{shape[1]}' in transcript and '24 fps' in transcript
    assert 'Audio: aac' in transcript and '48000 Hz, stereo' in transcript
    assert 'bt709' in transcript
    for ch in chapters:
        assert ch['name'] in transcript,(dst,ch)
    a=np.frombuffer(scan.stdout,'u1').reshape((-1,thumb[1],thumb[0]))
    assert len(a)==n,(len(a),n)
    # The frame matrix is sampled in blocks to bound peak RAM.
    mean=a.mean((1,2))
    black=(a.max((1,2))<4)
    change=[0.]
    for t in range(1,n,96):
        delta=a[t:t+96].astype('i2')-a[t-1:min(n-1,t+95)]
        change.extend(np.abs(delta).mean((1,2)).round(4).tolist())
    assert len(change)==n
    jump=np.abs(np.diff(mean))
    assert not np.any(black),list(np.flatnonzero(black)[:10])
    assert not (len(change)>6 and min(sum(change[i:i+5]) for i in range(1,len(change)-4))<.002)
    samples=sp.Popen([FF,'-v','error','-xerror','-i',dst,'-map','0:a:0','-ac','2','-f','s16le','pipe:1'],stdout=sp.PIPE)
    count=0
    while buf:=samples.stdout.read(131072):count+=len(buf)
    assert samples.wait()==0 and count%4==0
    assert abs(count//4-2000*n)<1025,(count//4,n)
    return dict(decoded_frames=len(a),decoded_audio_samples=count//4,desired_samples=n*2000,
        minimum_luma=round(float(mean.min()),3),maximum_luma=round(float(mean.max()),3),
        peak_jump=round(float(jump.max(initial=0)),4),largest_step=int(jump.argmax()+2)if len(jump)else None,
        mean_change=round(sum(change)/n,4),max_change=max(change),
        inspect_frames=(np.flatnonzero((np.array(change)>25)|(np.r_[False,jump>9]))+1).tolist(),
        audio=levels(dst))

def sheet(file,where,n,width=461):
    # Presentation-time, 1-indexed source samples. Read a contact print for
    # colour, architecture and legibility. This is never an input to a film.
    from PIL import Image, ImageDraw, ImageFont
    import numpy as np
    keys=sorted(set(round(t) for t in np.linspace(0,n-1,min(15,n))))
    h=round(width*9/16)
    select='+'.join('eq(n\\,'+str(t)+')'for t in keys)
    raw=sp.check_output([FF,'-nostdin','-v','error','-i',file,'-vf',f'select={select},scale={width}:{h}:flags=lanczos',
        '-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo','pipe:1'])
    assert len(raw)==len(keys)*width*h*3
    rows=(len(keys)+2)//3
    im=Image.new('RGB',(3*width+26,rows*(h+28)+8),'#121a1c')
    dr=ImageDraw.Draw(im)
    for k,f in enumerate(keys):
        x,y=8+k%3*(width+5),8+k//3*(h+28)
        rect=Image.frombytes('RGB',(width,h),raw[k*w3:(k+1)*w3]) if (w3:=width*h*3) else None
        im.paste(rect,(x,y))
        dr.text((x+1,y+h+4),f'{f//1440:02d}:{(f//24)%60:02d}.{f%24:02d}    /    {f+1:04d}',fill='#dccfb9',font=ImageFont.load_default(14))
    im.save(where,quality=96,subsampling=0)

def run(name,o):
    start=time.monotonic()
    film=FILMS[name]
    data,cam,src=film.track()
    begin,end=film.span or (1,cam['frames'])
    first,last=o.first or begin,o.last or end
    assert 0<first<=last<=cam['frames'] and 320<=o.width<=8192 and o.width%32==0
    n=last-first+1
    full=(first,last)==(begin,end) and o.width==3840 and not o.test and not o.dry
    if not full and not o.test:raise ValueError('Use --test for an excerpt, other width or unscored copy')
    job=dict(id=film.cam,first=first,last=last,weather=film.weather,ev=film.ev+o.ev)
    if film.day:
        hours=[film.day[0]+(t-1)*(film.day[1]-film.day[0])/(cam['frames']-1) for t in (first,last)]
        job.update(utc=hours[0],until=hours[1])
    span,peak,xyz=distance(src,first,last)
    target=VIDEO if full else D/'tests'
    label=film.stem+' 4K' if full else f'{name}_{first}-{last}_{o.width}'
    token=name if full else label
    work=TEMP/token
    work.mkdir(exist_ok=True,parents=True)
    book=D/'logs'/('film_'+token+'.json')
    report=book.with_suffix('.log')
    picture=work/'colour.mp4'
    wav=work/'stereo.wav'
    req=work/'shot.json'
    caption=work/'chapters.txt'
    tmp=work/'print.mp4'
    final=target/(label+'.mp4')
    art=D/'proofs/film'/(token+'_frames.jpg')
    info=dict(file=str(final.relative_to(D)),film=name,track=cam,source=data['source'],sha256=data['sha256'],metres=span,
         max_step_m=peak,seconds=n/24,frames=n,fps=24,resolution=[o.width,o.width*9//16],
         picture='Metal 3D · native RGBA',render=job,track_sha256=digest(src),
         renderer=digest(BASE/'London'),shader=digest(BASE/'london.metal'),scene=digest(film.data/'scene.ucl'))
    board=[job]
    if name=='fields':
        import field_track
        board=field_track.schedule(job)
        info.update(simulation=field_track.source(data),render=board)
    title=chapters(film,cam,first,last,caption)
    print('Volume',info,flush=True)
    if o.phase=='verify':
        entry=json.loads(book.read_text())
        assert entry['sha256']==info['sha256'] and entry['movie_sha256']==digest(final)
        if name=='fields':
            table=entry['observations']
            assert digest(D/table['file'])==table['sha256'] and table['count']==n*8
        print(verify(final,o.width,n,title,report))
        sheet(final,art,n)
        return
    costing=(n/24)*(o.bitrate*1000/8.)*2.25+1.3e9
    if o.phase in {'all','picture'}:assert shutil.disk_usage(work).free>costing,('Insufficient room',round(costing/1.e9,3))
    if o.phase in {'all','sound','mux'}:
        if film.score and not o.dry and not (D/'score'/film.score).exists():
            raise FileNotFoundError('Render score first: '+film.score)
        note=sound(film,src,first,last,wav,o.dry)
        info.update(audio=note)
        if o.phase=='sound':return
    key=work/'capture.json'
    if o.phase in {'all','picture'}:
        req.write_text(json.dumps(board,indent=1))
        render(req,film,o.width,o.bitrate,picture,o.software)
        info.update(picture_hash=digest(picture))
        key.write_text(json.dumps(info,indent=1,ensure_ascii=False))
        if o.phase=='picture':return
    else:
        keydata=json.loads(key.read_text())
        for field in ['render','resolution','sha256','track_sha256','scene']:
            assert keydata[field]==info[field],field
        assert digest(picture)==keydata['picture_hash']
        for field in ['shader','renderer','picture_hash']:info[field]=keydata[field]
    if name=='fields':
        info['observations']=field_track.measure(picture.with_suffix('.field.log'),work/'conditions.csv',n)
    mux(picture,wav,caption,tmp)
    qa=verify(tmp,o.width,n,title,report)
    sheet(tmp,art,n)
    info.update(chapters=title,wall_time_s=round(time.monotonic()-start,3),qc=qa,movie_sha256=digest(tmp),bytes=tmp.stat().st_size)
    if name=='fields':
        csvname=target/(label+'.csv')
        (work/'conditions.csv').replace(csvname)
        info['observations']['file']=str(csvname.relative_to(D))
    tmp.replace(final)
    book.write_text(json.dumps(info,indent=1,ensure_ascii=False))
    print('Verified',final,qa,info['wall_time_s'],flush=True)
    if o.light:
        # Only intermediates made in this exact successful run.
        for f in [wav,wav.with_suffix('.f32')]+([picture] if o.phase=='all' else []):f.unlink(missing_ok=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('films',choices=FILMS.keys(),nargs='+')
    p.add_argument('--phase',choices=['sound','picture','all','verify','mux'],default='all')
    p.add_argument('--width',type=int,default=3840)
    p.add_argument('--first',type=int,default=0)
    p.add_argument('--last',type=int,default=0)
    p.add_argument('--ev',type=float,default=0.)
    p.add_argument('--bitrate',type=int,default=58600)
    p.add_argument('--software',action='store_true',help='Use libx264 instead of VideoToolbox')
    p.add_argument('--test',action='store_true',help='Write to tests regardless of size')
    p.add_argument('--dry',action='store_true',help='For a test only. Environmental audio without the score.')
    p.add_argument('--light',action='store_true',help='Release intermediates after a verified render')
    a=p.parse_args()
    for name in a.films:run(name,a)

