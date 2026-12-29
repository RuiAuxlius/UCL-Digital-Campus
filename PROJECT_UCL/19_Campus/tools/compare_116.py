"""Check the movie against every CAM 116 still using actual decoded picture samples."""
from pathlib import Path
import subprocess, json, imageio_ffmpeg, numpy as np
from PIL import Image
root=Path(__file__).resolve().parents[1]
traj=json.loads((root/'journey/track.json').read_text())
pts=traj['frames']
assert [p["frame"]-1 for p in pts]==[round(i*2716/100) for i in range(101)]
w,h=224,126
filters="select='eq(n,round(round(n*100/2716)*2716/100))',scale=%d:%d:flags=area:in_color_matrix=bt709,format=rgb24"%(w,h)
stream=subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-nostdin','-xerror','-i',root/'Street_to_Desk_4K.mp4','-map','0:v:0','-vf',filters,'-fps_mode','passthrough','-f','rawvideo','pipe:1'],stdout=subprocess.PIPE,check=True).stdout
frames=np.frombuffer(stream,dtype=np.uint8).reshape(len(pts),h,w,3).astype(np.float32)
stats=[]
for q,video in zip(pts,frames):
    with Image.open(root/q['src']) as im:still=np.asarray(im.convert('RGB').resize((w,h), Image.Resampling.BOX)).astype(np.float32)
    mae=float(np.abs(still-video).mean())
    corr=float(np.corrcoef(still.mean(axis=2).ravel(),video.mean(axis=2).ravel())[0,1])
    stats.append({'frame':q['frame'],'mean_absolute_error_rgb255':round(mae,4),'luma_correlation':round(corr,6)})
report=dict(model=traj['source'],size=[w,h],positions=len(stats),method="box averaged RGB, arithmetic mean of channels for alignment",max_mae=max(s['mean_absolute_error_rgb255']for s in stats),min_correlation=min(s['luma_correlation']for s in stats))
print(report)
report['samples']=stats
(root/'logs/116_alignment.json').write_text(json.dumps(report,indent=1))
assert report['max_mae']<16 and report['min_correlation']>.91
