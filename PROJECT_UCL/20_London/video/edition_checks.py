"""Contact sheet from the delivered video stream. No access to Blender required.
Check the file and the presentation timestamps in display order, once per frame.
"""
from pathlib import Path
import argparse,json,hashlib,re,subprocess,math
import imageio_ffmpeg
D=Path(__file__).resolve().parents[1];L=D/'logs'
def read(p):return json.loads(p.read_text())
def digest(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def audit(title,stamps,cols,total):
    movie=D/'video'/(title+'.mp4')
    with movie.open('rb') as f:assert b'moov'in f.read(98304),'Missing fast-start atom'
    out=D/'proofs/film';out.mkdir(exist_ok=True)
    sheet=out/(title+'.jpg')
    assert all(i in range(1,total+1)for i in stamps)
    video='showinfo=checksum=0,select='+'+'.join('eq(n\\,'+str(k-1)+')' for k in stamps)
    rows=math.ceil(len(stamps)/cols)
    video+=f',scale=576:324:flags=lanczos,tile={cols}x{rows}:nb_frames={len(stamps)}:padding=4:margin=4:color=0x0c1013'
    cmd=[imageio_ffmpeg.get_ffmpeg_exe(),'-y','-nostdin','-hide_banner','-xerror','-threads','2','-i',str(movie),
         '-filter_threads','1','-an','-vf',video,'-fps_mode','passthrough','-q:v','2','-threads','1','-update','1',str(sheet)]
    # showinfo is upstream of the selector. No frame limit is set, so the
    # decoder must reach the end even when the final picture is black.
    result=subprocess.run(cmd,text=True,capture_output=True)
    if result.returncode:print(result.stderr[-850:]);result.check_returncode()
    rx=re.findall(r'\bn:\s*(\d+)\s+pts:\s*(-?\d+)\s+pts_time:([-+.0-9e]+)',result.stderr)
    assert len(rx)==total and all(int(n)==i for i,(n,_,_)in enumerate(rx)),len(rx)
    timestamps=[int(t)for _,t,_ in rx]
    steps={b-a for a,b in zip(timestamps,timestamps[1:])}
    assert timestamps[0]==0 and len(steps)==1 and min(steps)>0
    maximum=max(abs(float(t)-i/24) for i,(_,_,t)in enumerate(rx))
    assert maximum<.00011 and sheet.stat().st_size>20000
    v=next(r.strip() for r in result.stderr.splitlines()if ': Video: h264' in r)
    assert 'bt709'in v and '24 fps'in v and '1920x1080' in v
    result=dict(name=title,frames=total,selection=stamps,step_ticks=timestamps[1],last_ticks=timestamps[-1],
       frame_rate=24,worst_timestamp_text_error_seconds=maximum,codec=v,video=digest(movie),contact=digest(sheet))
    (L/('time_'+title+'.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2))
    print(title,total,'frames, step',timestamps[1],'ticks',result['video'])
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('name',choices=['call','rain'])
    a=p.parse_args()
    if a.name=='call':
        audit('Before the Call',[38,101,150,199,240,301,384,462,540,607,677,763,809,889,950,979],4,1008)
    else:
        audit('After the Shower',[47,152,259,358,430,498,572,653,739,829,903,991,1034,1096,1175,1251,1330,1391],3,1440)
