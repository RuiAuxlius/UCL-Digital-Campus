"""Before the Curtain · a second unit on the three requested buildings.
Independent negative, temporal safety proof, title-free 2.39:1 scope frames.
The three other edits never import this file. All sample matrices come from
the same 016 public scene. No timed exposure may fall outside the set.
"""
import os
os.environ['UCL_HALLS16']='1'
import math,json,hashlib,argparse,tempfile,subprocess as sp,time,sys
from pathlib import Path
import numpy as np
import lecture_cameras15 as A,lecture_scout15 as scout,lectures15 as Q
from lecture_cameras15 import J,P,D,V,B,PART
from lecture_plan15 import shot
from pressure import reserve_check,wait_for_view
from imageio_ffmpeg import get_ffmpeg_exe
FF=get_ffmpeg_exe()
LOG=A.L/'Overtones'
W=A.W.with_name('Overtones16')
FILM=V/'Before the Curtain 4K.mp4'
PUB=A.T/'Before the Curtain.mp4'
PCM=D/'score/Overtones.wav'
N=2*PART
def setup():
 W.mkdir(exist_ok=True);LOG.mkdir(exist_ok=True)
 A.W=W;A.PLAN=W/'negatives';A.L=LOG
 A.RECORD=LOG/'Cameras.json';A.CHECK=LOG/'Safety.json'
 A.number=lambda g,k:8001+10*g+k
 scout.W=W;scout.L=LOG;scout.R=LOG/'Renderer.json'
 A.score.CHAPTERS[:2]=[('Oak and light','光落在木阶上'),('A room begins to sing','开场前')]
 def lens(beats,number,ear,name,fwd,right,up,pan,tilt,ev,aperture=0.,mm=0.,sky=0,trim=(0.,0.,0.,0.,0.)):
  return shot(beats,(number,fwd,right,up,pan,tilt),ear,name,sky=sky,ev=ev,f=aperture,samples=8,lens=mm,trim=trim)
 A.score.G={
  1:[
  lens(5,2602,99,'The doors',1.094,-.714,.12,4.7,-2.75,.155,0.,19.28),
  lens(3,2627,1159,'On the steps',.338,.032,-.242,2.76,.36,.062,0.,25.56,trim=(-.209,-.152,.052,0.,0.)),
  lens(3,2611,1159,'A pause',.089,-.278,-.056,5.16,-.33,.079,2.6,40.6),
  lens(3,2637,100,'The handrail',.441,.178,.209,-4.64,3.21,.069,3.7,29.15),
  lens(4,2606,1164,'A crossing',-.208,-1.064,.499,4.95,-1.518,.074,0.,15.3),
  lens(3,2615,100,'The lantern',.025,-.491,.354,-3.4,-.68,.041),
  lens(4,2645,95,'From the terrace',.412,1.278,.143,-5.33,.51,.086,0.,25.16),
  lens(3,2646,1055,'The urn',.712,-.014,.021,.201,.304,.077,3.2,27.52),
  lens(4,2641,1056,'The lectern',.152,-.677,.151,4.289,-.325,.025,0.,20.5)],
  2:[
  lens(3,2648,1056,'Frequency',.063,.187,-.044,-6.123,-1.011,.01,3.6,38.),
  lens(4,2640,95,'Light returning',.236,.722,.138,-4.445,.846,.017,0.,23.5),
  lens(2,2659,95,'Round light',.148,.087,.108,-1.943,1.422,.013,0.,40.2),
  lens(4,2673,114,'From Gordon Street',.79,-.323,.268,4.644,-1.228,.147,0.,18.18,2),
  lens(4,2696,115,'The house',.812,-.153,.194,3.42,-1.428,.233,0.,23.144),
  lens(3,2687,1215,'Parts on the stands',.072,.16,.058,-4.467,-1.763,.224,2.9,28.7),
  lens(2,2686,1215,'Cello',.085,-.126,-.043,4.41,1.266,.216,2.7,32.71),
  lens(3,2685,1215,'Two hands',.019,.166,.048,-5.965,-1.463,.242,3.3,30.8),
  lens(7,2682,115,'Places, please',.287,-.786,.494,5.402,-1.756,.241,0.,20.4)]}
def plan():
 edit=A.build(True)
 for r in edit['items']:
  r['shutter']=.295
 J.save(A.RECORD,edit)
 return edit
def layout(check=False):
 edit=A.rawcheck(True)
 assert len(edit['items'])==18 and N==edit['frames']==1152 and not edit['warnings']
 assert len({r['rule'][0]for r in edit['items']})==18
 ordinary=J.load(LOG.parent/'LectureCameras15.json')
 assert ordinary['sources']==edit['sources']
 assert not ({r['rule'][0] for r in edit['items']}&{r['rule'][0] for r in ordinary['items']})
 assert [k for r in edit['items'] for k in range(r['first'],r['first']+r['end'])]==list(range(1,N+1))
 assert all(not r['east']and r['taps']==8 and r['shutter']==.295 and r['length']>.04 for r in edit['items'])
 if check:
  proof=A.check(edit,True)
  assert not proof['alerts']
 return edit
def ready():
 edit=layout();proof=J.load(A.CHECK)
 assert proof['edit']==J.sha(A.RECORD) and not proof['alerts'] and proof['samples']==8*N
 return edit
def score_weights(edit):
 # One exposure at 3840 and five per camera at 640, paired against the
 # complete draw path. Keep half-size clean controls for composition.
 for w in (640,3840):
  dest=W/('compare'+str(w))
  scout.take(edit,edit['items'],w,False,dest)
 return scout.choose(edit)
def command():
 opts=argparse.ArgumentParser(description=__doc__)
 for field in ['plan','audit','scout','qualify','print','publish','check','phone','clean','plates']:opts.add_argument('--'+field,action='store_true')
 a=opts.parse_args()
 if a.plan:plan()
 if a.plan or a.audit:
  edit=layout(a.audit)
  print('18 new cameras',edit['frames'],max(float(r['peak_speed'])for r in edit['items']),flush=True)
 if a.scout:
  edit=ready();scout.take(edit,edit['items'],960,True)
 if a.qualify:score_weights(ready())
 if a.print or a.publish or a.plates:
  import overture16 as movie
  movie.run(sys.modules[__name__],a)
if __name__=='__main__':
 setup();command()
