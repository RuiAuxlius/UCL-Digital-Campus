"""Reshoot the three occupied halls. The chapter timings are locked to
Concertino. Use UCL_HALLS16=1 for these negatives and the upright edit.
This leaves every prior lens, check and draft in its own directory.
"""
from dataclasses import replace
import os
def selected():return os.environ.get('UCL_HALLS16','0')=='1'
def logdir(folder):
 if not selected():return folder
 v=folder/'Halls16';v.mkdir(exist_ok=True)
 return v
def arrange(s):
 # index, camera, metres forward/right/up, pan/tilt, exposure. The
 # transits are true eye motions and re-evaluated at every shutter tap.
 def reset(no,rule,ev,lens=0.,focus=0.,shift=(0.,0.,0.,0.,0.),when=None):
  ch,k=divmod(no-6000,10);old=s.G[ch][k-1]
  s.G[ch][k-1]=replace(old,rule=rule,ev=ev,taps=8,mm=lens,shift=shift,
                  focus=focus,clock=when)
 # A full offline negative integrates eight 3D shutter poses on both
 # campuses. Previews still use a single evaluation at the marked frame.
 for section in range(1,13):
  for j,source in enumerate(s.G[section]):
   s.G[section][j]=replace(source,taps=8)
 # More light at the base of Donaldson's coffers as in Survey fig. 38.
 s.G[3][-1]=replace(s.G[3][-1],ev=.079)
 s.G[3][-2]=replace(s.G[3][-2],ev=.064)
 # Slight diagonal to retain both architraves and the lantern bowls.
 reset(6051,(2642,.607,-.521,.101,3.411,1.07),.021)
 # Street, sliding doors, inhabited reading banks, the inclined lantern.
 reset(6091,(2634,.729,-1.68,-.474,4.07,1.82),.157,lens=11.877,shift=(0.,0.,0.,0.,1.073))
 reset(6092,(2633,.671,.132,-.151,-1.325,1.87),.142)
 reset(6093,(2631,1.211,-.539,.247,3.457,1.49),.064,lens=22.715)
 reset(6094,(2604,.386,.404,.201,-3.811,9.217),.028,lens=12.23,shift=(0.,0.,0.,0.,2.009))
 # Give the new vestibule and equipment time to register, then reverse
 # across the proscenium. Both views see the same pit and stage.
 for shot in (6115,6116,6117,6121,6122,6123):
  i,k=divmod(shot-6000,10)
  old=s.G[i][k-1]
  s.G[i][k-1]=replace(old,taps=8)
 reset(6115,(2670,.54,.522,.147,-2.85,1.214),.25)
 reset(6117,(2698,.13,.398,.049,-5.11,1.464),.082)
 reset(6124,(2678,.329,.568,.206,-3.246,2.176),.208)
 reset(6125,(2697,-.218,.417,.229,-4.461,-3.154),.241,shift=(0.,0.,0.,0.,-4.612))
def upright(plan,take):
 # Keep the running time and the fifteen-second final musical phrase.
 # Use one full-height hall shot, a glimpse of lunch and a garden reveal.
 plan[3][2]=take(6051,2,17.56,.6,5.95,.48,'J. Bentham Room|边沁厅')
 plan[5][4]=take(6093,3,22.51,1.08,6.145,.58,'Student Centre|学生中心')
 # The rail from the circle hides most of the recessed orchestra.
 # The upright sequence needs the near-overhead 2080 frame.
 plan[7][1]=take(6121,3,17.45,.372,-.219,.42,'Orchestra Pit|乐池')

