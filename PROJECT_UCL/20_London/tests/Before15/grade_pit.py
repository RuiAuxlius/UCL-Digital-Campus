from pathlib import Path
import sys,subprocess as sp,json
sys.path.insert(0,'video')
import lecture_type15 as typ
from lecture_cameras15 import W,L,P,J
rows=J.load(L/'LectureCameras15.json')['items']
folder=W/'soundstage';folder.mkdir(exist_ok=True)
for row in rows:
 s=row['shot']
 if s not in (6121,6122,6123,6125,6126,6127):continue
 p=W/'scout'/f"LondonCamera-{s}-{1+round(.5*(row['end']-1)):03d}.png"
 for k,(contrast,lev,sat) in enumerate([(1.055,7.1,.991),(1.021,19,1.105),(1.008,27,1.17)] if s<=6125 else [(1.055,7.1,.991),(1.037,-4.4,1.07),(1.022,-18.,1.14)]):
  f='scale=512:288:flags=lanczos+accurate_rnd+full_chroma_int:in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p,setsar=1,'
  f+=f'eq=contrast={contrast}:brightness=-0.002:saturation={sat},'+P.curve(lev)+',scale=out_range=full:out_color_matrix=bt601,format=yuvj444p'
  sp.run([P.FF,'-nostdin','-v','error','-threads','1','-y','-i',p,'-filter_threads','1','-vf',f,'-threads','1','-q:v','1','-frames:v','1',folder/f'{s}-{k}.jpg'],check=True)
