"""Refrain / the 48-second portrait version of the Lanterns motif.
An independent sixteen-bar arrangement. Quarter note = 18 frames at 24 fps.
"""
from air import Air
import sys
def miniature():
 s=Air('Refrain',4,80,16,1826189)
 s.cuts=[(1,'The doors'),(289,'Under the arch'),(577,'Materials'),(865,'Torrington Place')]
 s.bars=['Eb6/9','Bb/D','Cm9','Abmaj7','Fm11','Gm7','Dbmaj7','Bb13',
         'Cm9','Abmaj9','Eb/G','Fm9 · Bb7','Eb/G','Abmaj7','Abm6/Bb','Eb6/9']
 def voice(i,k,notes,level=49):
  consumed=s.phrase(i,k,notes,level)
  assert consumed<4.13,(k,consumed)
 def sustain(index,tones,levels):
  for j,(note,volume)in enumerate(zip(tones.split(),levels,strict=True)):
   pair=note.split(',')
   s.part(index,j+1,[(.017+4.*k/len(pair),n,3.93/len(pair),volume-2*k)for k,n in enumerate(pair)])
 # Sustain a true bass line rather than transposing the top melody in parallel.
 sustain(3,'Eb2 D3 C3 Ab2 F2 G2 Db3 Bb2 C3 Ab2 G2 F2,Bb2 G2 Ab2 Bb2 Eb2',
  [42,39,43,47,42,44,46,42,43,44,45,46,51,49,43,41])
 sustain(4,'G3 Bb3 Eb3 C4 C4 D4 F3 D4 Eb4 C4 Bb3 Ab3,D4 Bb3 C4 Cb4 G3',
  [31,33,37,34,35,39,36,38,34,36,40,38,41,40,34,29])
 # A short lift with two quiet offbeats makes room for the wooden hinge.
 left=['Eb2 Bb2 G3 C4','D3 F3 Bb3 F4','C3 G3 Eb4 Bb3','Ab2 Eb3 C4 G4',
       'F2 C3 Ab3 Eb4','G2 D3 Bb3 F4','Db3 Ab3 F4 C4','Bb2 F3 D4 Ab3',
       'C3 G3 Eb4 D4','Ab2 Eb3 C4 G4','G2 Eb3 Bb3 Eb4','F2 C3 Ab3 D4',
       'G2 Eb3 Bb3 F4','Ab2 Eb3 C4 G4','Bb2 F3 Cb4 Ab3']
 for j,ch in enumerate(left):
  a,b,c,d=ch.split();k=j+1
  if k<5 or k>=13:
   s.part(1,k,[(.022,a,2.94,48 if k<4 else 44),(.522,b,1.65,39),(1.014,c,2.1,45),(2.46,d,1.483,34),(3.042,b,.877,36)])
  elif k<=8:
   s.part(2,k,[(.015,a,2.373,45),(.512,b,2.24,42),(1.013,c,1.93,46),(1.551,d,2.003,34),(2.739,c,1.16,41),(3.479,b,.597,31)])
  else:
   s.part(9,k,[(.002,a,.71,59),(1.531,b,.473,53),(2.027,'Bb2' if k==12 else a,.663,54),(3.265,b,.46,46)])
   s.part(10,k,[(.513,c,.326,47),(1.028,d,.46,49),(1.768,c,.25,41),(2.545,d,.351,49),(3.495,c,.428,46)])
   s.part(2,k,[(.086,a,1.95,41),(.273,b,2.11,34),(1.806,c,1.55,32),(3.022,d,.96,44)])
 # Piano hook. Figures move from two-beat calls to a doubled answer.
 voice(0,1,'K:.16 Bb4+G5:1.444:56@.82 F5:.794:45@.613 Bb5:1.655:58@1.411 G5:1.18:51@.94')
 voice(0,2,'F5+D5:1.322:49@1.104 Bb4:1.423:47@.932 C5:1.07:44@.71 D5:1.462:52@1.15')
 voice(0,3,'C5+Eb5:1.27:51@.934 G4:1.025:43@.584 Bb4:1.606:49@1.039 Eb5:1.732:57@1.302')
 voice(0,4,'G5:1.88:58@1.53 Eb5:1.051:47@.801 C5:1.642:46@1.49')
 s.part(6,1,[(.161,'G5',1.728,29)])
 s.part(2,4,[(2.594,'Eb4',1.512,39),(2.783,'G4',1.441,38),(3.011,'Bb4',1.41,41),(3.317,'C5',1.16,37)])
 # The clarinet traces the return landing against sustained violin notes.
 for j,line in enumerate(['K:.11 C5:1.129 Ab4:.747 G4:.51 F4:1.344',
       'Bb4:1.437 D5:.609 Eb5:.477 D5:1.153:40',
       'C5:1.729 Ab4:.672 F4:1.352','D4:1.264 F4:.624 Ab4:.491 G4:.48 F4:.82:37']):
  voice(7,j+5,line,46)
 for k,a,b in [(3,'G4','F4'),(4,'G4','Eb4'),(5,'Ab4','G4'),(6,'Bb4','F4'),(7,'Ab4','F4'),(8,'G4','D4')]:
  s.part(5,k,[(.01,a,2.04,36), (2.1,b,1.91,33)])
 voice(0,6,'K:1.42 F4+D5:1.667:43@1.318 Bb4:.911:41')
 voice(0,7,'Db4+Ab4:2.176:46@1.66 C5:1.295:45@.914 Eb5:1.227:41')
 voice(0,8,'Ab4+D5:1.731:45@1.16 C5:1.371:41@.874 Bb4:1.923:44@1.807')
 for j,mel in enumerate(['G4:1.112@.762 Eb5:.94@.81 D5:.644@.465 C5:1.322@.978 G4:.85',
     'C5:1.104@.706 Bb4:1.034@.792 Eb5:2.196@1.52 C5:.747',
     'G4+Bb4:1.16@.761 G5:1.45@.724 F5:.721@.496 Bb5:1.513@1.472 G5:.751@.532',
     'Eb5:1.311@.788 C5:.822@.704 Ab4:1.361@.533 D5:1.348@1.17 F5:.782']):
  voice(0,9+j,mel,52+j*2)
 s.part(6,9,[(.771,'Eb5',1.08,25)])
 voice(8,11,'K:.746 G5:1.192 F5:.52 Eb5:1.374',39)
 voice(8,12,'C5:.752 Eb5:.73 F5:.548 Ab5:1.296:42',45)
 # A final bright tutti, borrowed minor sixth, then a three-second decay.
 for j,(a,b) in enumerate([('G4','Bb4'),('C5','Bb4'),('Ab4','F4')]):
  s.part(5,13+j,[(.037,a,2.02,49-3*j),(2.069,b,1.831,47-4*j)])
 voice(7,13,'G4:.861 F4:.731 Bb4:1.948',44)
 voice(7,14,'C5:1.656 Bb4:.576 G4:1.585',43)
 voice(7,15,'F4:1.745 Eb4:.709 D4:1.336',40)
 voice(0,13,'Bb4+G5:1.536:62@1.028 F5:1.11:51@.614 Bb5:2.057:58@1.507 G5:.857:49')
 voice(0,14,'G5+Eb5:2.01:55@1.416 Bb4:1.13:44@.853 Eb5+C5:1.826:52@1.688')
 voice(0,15,'Cb4+Eb4+Ab4:2.26:51@1.751 F4:1.726:38@1.089 D4+Ab4:1.085:42')
 s.part(1,16,[(.021,'Eb2',3.82,46),(.108,'Bb2',3.48,43),(.291,'Eb3',3.1,38),(.462,'C4',3.,32)])
 s.part(0,16,[(.038,'G4/Bb4/Eb5',3.625,54),(.768,'F5',2.456,36)])
 s.part(6,16,[(.04,'Eb5',2.352,26)])
 return s
if __name__=='__main__':
 m=miniature();m.write()
 if '--play'in sys.argv:
  from chamber_play import print_take
  print_take(m,'--stems'in sys.argv)
