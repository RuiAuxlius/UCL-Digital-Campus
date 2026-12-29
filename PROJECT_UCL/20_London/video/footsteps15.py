"""Publish a frame-accurate map and the second AAC for local browsers.
Rebuild with --draft during review, then rerun without it for the final reel.
"""
from pathlib import Path
import subprocess as sp,sys,json,numpy as np,hashlib
from one_take15 import M,T,D,L,N,ID,SPEED,J,CHAPTERS,FF
A=D/'video';VIEW=A/'Steps'
SITES=[
 ('高尔街',2400),('南门通道',2406),('南院',2411),('砖拱下',2495),
 ('马利特巷',2493),('皮特里博物馆',2482),('达尔文步道',2420),
 ('材料库与工坊',2450),('灯柱渐近',2460),('托灵顿广场',2466)]
def selected(draft):
 side=960 if draft else 3840
 at=T/str(side)
 src=at/'review.mp4'if draft else A/'Flagstones 4K.mp4'
 rec=J.load(at/'report.json'if draft else L/'film_flagstones.json')
 assert rec['master']==J.load(L/'UCL_015.json')['sha256'] and rec['sha256']==J.sha(src)
 return rec,src
def frames(rec):
 src=M/rec['sources']['file'];assert J.sha(src)==rec['sources']['track']
 tri=J.triad(np.fromfile(src,'<f4').reshape((-1,36)))
 x,y,z,yaw=tri[:,:4].T
 metres=np.r_[0,np.cumsum(np.linalg.norm(np.diff(tri[:,:3],axis=0),axis=1))]
 assert abs(metres[-1]-rec['sources']['metres'])<.001 and len(x)==N
 # Millimetres, tenths of a degree clockwise in the rotated plan.
 samples=np.column_stack([1000*x,-1000*y,np.rad2deg(yaw)*10,1000*metres])
 marks=[[int(n)-1,str(eng),name,shot] for (n,eng),(name,shot) in zip(CHAPTERS,SITES,strict=True)]
 return dict(poses=np.rint(samples).astype(int).tolist(),chapters=marks,fps=SPEED,sha=rec['master'],distance=round(metres[-1],1))
def build(draft=False,verify=False):
 rec,src=selected(draft)
 meta=frames(rec)
 VIEW.mkdir(exist_ok=True)
 amb=VIEW/'Courtyard.m4a'
 code=VIEW/'positions.js'
 chosen=[65,506,1314,1696,2028,2357,2944,3295,4193,4386]
 assert all(c[0]<=i<d[0]for i,c,d in zip(chosen,meta['chapters'],meta['chapters'][1:]+[[N]],strict=True))
 # chapter stills are taken from the actual 3D film
 data='const FOOTSTEPS = '+json.dumps(meta,separators=(',',':'),ensure_ascii=False)+';\n'
 if not verify:
  code.write_text(data)
  sp.run([FF,'-nostdin','-loglevel','error','-y','-i',src,'-map','0:a:1','-map_metadata','-1',
    '-map_chapters','-1','-c:a','copy','-movflags','faststart',amb],check=True)
  for i,f in enumerate(chosen):
   sp.run([FF,'-nostdin','-loglevel','error','-y','-ss',f'{(f+.1)/24:.7f}','-i',src,'-an','-frames:v','1','-vf','scale=480:270','-q:v','2',VIEW/f'{i}.jpg'],check=True)
  sp.run([FF,'-nostdin','-loglevel','error','-y','-ss','5.25','-i',src,'-an','-frames:v','1','-vf','scale=1600:900','-q:v','2',VIEW/'cover.jpg'],check=True)
 assert code.read_text()==data
 def bare(path,ch):
  return sp.check_output([FF,'-nostdin','-loglevel','error','-xerror','-i',path,'-map',f'0:a:{ch}','-c:a','copy','-f','adts','pipe:1'])
 assert bare(amb,0)==bare(src,1)!=bare(src,0)
 files=[code,amb,VIEW/'cover.jpg']+[VIEW/f'{i}.jpg' for i in range(10)]
 assert all(f.stat().st_size>1400 for f in files)
 record=dict(film=rec['sha256'],track=rec['sources']['track'],master=rec['master'],files={f.name:J.sha(f)for f in files},
   frames=len(meta['poses']),sites=len(meta['chapters']),metres=meta['distance'])
 receipt=(T if draft else L)/'Footsteps15.json'
 if verify:assert J.load(receipt)==record
 else:J.save(receipt,record)
 print(record['frames'],'camera marks,',record['sites'],'chapters,',meta['distance'],'m, lossless second AAC confirmed.')
if __name__=='__main__':build('--draft'in sys.argv,'--check'in sys.argv)

