"""Exercise the crop expressions on both full-width gates and verify their
origin numerically. Smoke test the 3840 × 1608 hardware encode/concat using
small excerpts of actual rendered frames. Does not publish a movie.
"""
import sys,tempfile,subprocess as sp
from pathlib import Path
import numpy as np
import overtones16 as R
import overture16 as O
R.setup();edit=R.ready()
def smoke():
 movie=R.D/'tmp/films/Lectures16/print/3840/1/part3840.mp4'
 if not movie.exists():movie=R.V/'Between Lectures 4K.mp4'
 assert movie.exists()
 with tempfile.TemporaryDirectory(dir=R.W)as temp:
  d=Path(temp);tmp=d/'scope.mp4'
  args=[R.FF,'-nostdin','-hide_banner','-v','error','-threads','1']
  src=R.D/'tests/Venues16C/016-2641-0.png'
  lines=[];legs=[]
  for i in (1,2):
   rows=[r for r in edit['items']if r['section']==i]
   O.titles(d,i,rows)
   filters=O.grade(R,rows,i)
   # Several static pixels suffice to exercise the expression across
   # every frame. A vertical grayscale ramp identifies the gated origin.
   f=O.grade(R,rows,i,960).split(',scale=')[0].replace('crop=960:402','crop=12:16')
   vf="format=gray,"+f
   ramp=np.broadcast_to(np.arange(540,dtype='u1')[:,None],(540,12)).copy()
   raw=sp.check_output([*args,'-s','12x540','-f','rawvideo','-pix_fmt','gray','-framerate','24',
      '-i','pipe:0','-filter_threads','1','-vf',vf,'-f','rawvideo','-pix_fmt','gray','pipe:1'],input=ramp.tobytes()*576)
   result=np.frombuffer(raw,'u1').reshape(576,16,12)
   vals=np.array([O.crop(r,i)//4 for r in rows for k in range(r['end'])])
   assert np.all(result[:,0,0]==vals),(i,np.flatnonzero(result[:,0,0]!=vals)[:6])
   path=d/f'{i}.mp4';n=16
   sp.run([*args,'-ss',str(9*i-3.6),'-i',movie,'-frames:v',str(n),'-an','-filter_threads','1',
      '-vf','scale=in_range=tv:in_color_matrix=bt709:out_range=pc,format=rgba,'+filters,*O.writer(),path],cwd=d,check=True)
   lines.append("file '"+path.name+"'")
   legs.append({'shot':i,'end':n})
  (d/'print.txt').write_text('\n'.join(lines)+'\n')
  sp.run([*args,'-f','concat','-i',d/'print.txt','-c:v','copy','-movflags','+faststart',tmp],check=True)
  r=O.inspect(R,tmp,legs,3840,[])
  assert r['frames']==32
  print('Checked full-width scope, 2 reels, 1152 gated source origins',flush=True)
if __name__=='__main__':smoke()
