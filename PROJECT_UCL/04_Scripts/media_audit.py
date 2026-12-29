"""Verify encoded files, read precise stream metadata and extract actual contact frames."""
from pathlib import Path
import subprocess,sys,re,hashlib,json,os
from PIL import Image
from proofs import sheet
import imageio_ffmpeg as f
R=Path(__file__).resolve().parents[1];D=R/'13_Animation';Q=R/'16_QA'
jobs={'01_Main_Quad_4K':(2688,[0,4.8,8,15,22,29,35,42,47,52,57,61,64,66,68.8,72.8,76,83,87,96,100,104,109,111.88]),'02_South_Gate_4K':(3840,[0,8,18,25,29,34,39,45,54,60,66,70,76,84,91,100,110,116,129,134,143,150,155,159.9]),'03_After_Rain_4K':(1440,[0.22,1.7,4.82,6.5,9.5,12.5,15.5,16.54,19,21,25.88,27.24,29.5,32,34.9,38,41,45,47,49,53,56.5,58.5,59.91])}
def job(name):
    n,times=jobs[name];p=D/(name+'.mp4')
    if not p.exists():raise FileNotFoundError(p)
    out=Q/(name+'_frames');out.mkdir(exist_ok=True)
    info=subprocess.run([f.get_ffmpeg_exe(),'-hide_banner','-i',str(p),'-map','0:v:0','-c','copy','-f','null','-'],capture_output=True,text=True,check=True).stderr
    frames=int(re.findall(r'frame=\s*(\d+)',info)[-1]);assert frames==n,(frames,n)
    assert '3840x2160' in info and '24 fps' in info
    if name.startswith('03'):assert 'Audio: aac' in info and '48000 Hz' in info
    data=dict(file=p.name,bytes=p.stat().st_size,frames=n,seconds=n/24,fps=24,width=3840,height=2160,streams=[s.strip() for s in info.split('Output #')[0].splitlines() if 'Stream #' in s],sample_times=times)
    paths=[]
    for i,t in enumerate(times):
        dest=out/('%02d_%05.2fs.jpg'%(i,t));paths.append(dest)
        if dest.exists():continue
        subprocess.run([f.get_ffmpeg_exe(),'-loglevel','error','-threads','2','-ss',str(t),'-i',str(p),'-frames:v','1','-filter_threads','1','-vf','scale=576:324:flags=lanczos','-q:v','3','-y',str(dest)],check=True)
        assert Image.open(dest).size==(576,324)
    sheet(paths,Q/(name+'_sheet.jpg'),340,4)
    with p.open('rb') as fp:data['sha256']=hashlib.file_digest(fp,'sha256').hexdigest()
    (Q/(name+'.json')).write_text(json.dumps(data,indent=2,ensure_ascii=False))
    print(name,n,'packets ok · 24 timestamps decoded',data['seconds'],'s',flush=True)
if __name__=='__main__':
    for n in jobs:
        if len(sys.argv)>1 and n[:2] not in sys.argv[1:]:continue
        job(n)
