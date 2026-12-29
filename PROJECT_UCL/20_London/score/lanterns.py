"""Lanterns   /   original music for Between Two Gates.
Four periods of eight bars each. A turn around F, G and B flat returns in
different registers. 4/4 at 80, concert pitch, 18 frames per beat at 24 fps.
The instrumental library, room response and provenance are in this folder.
"""
import sys
from air import Air
def lanterns():
 m=Air('Lanterns',4,80,32,192305)
 m.cuts=[(1,'Gower Street'),(577,'Darwin Walk'),(1153,'The Materials Library'),(1729,'Torrington Place')]
 m.bars=['Eb6/9','Cm9','Abmaj9','Bb6sus','Fm11','Eb/G','Abmaj7','Bb9sus',
  'Gm7','Cm9','Fm9','Eb6','Dbmaj9','Cm7','F7sus · F7','Bb13',
  'Cm9','Abmaj9','Eb/G','Bb · Bb/D','Ab6/9','Gm7','Fm11','Bb9sus · Bb7',
  'Ebmaj7/G','Abmaj9','Fm11','Cm9/Bb','Abadd9','Abm6/Bb','Eb6/9','Release']
 def line(i,bar,txt,v):
  now=m.phrase(i,bar,txt,v)
  assert now<=4.051,(bar,txt,now)
 def piano(bar,t,v=50):line(0,bar,t,v)
 def clar(bar,t,v=44):line(7,bar,t,v)
 def flute(bar,t,v=40):line(8,bar,t,v)
 def long(i,b,pitches,v,hold=3.84):
  for j,notes in enumerate(pitches.split()):
   if notes=='-':continue
   sub=notes.split(',')
   m.part(i,b+j,[(4*k/len(sub)+.013,u,hold/len(sub),v+[0,-3,1,0,-2,1,-1,1][j%8])for k,u in enumerate(sub)])
 def arpeggio(i,bar,tones,v=37,style=0):
  patterns=[[(.014,0,2.3,2),(.534,1,1.8,-3),(1.04,2,1.38,0),(2.53,3,1.15,-4),(3.02,2,1.41,0)],
    [(.003,0,3.121,2),(.771,1,2.061,-1),(1.053,3,1.43,1),(1.505,2,1.87,-4),(2.743,1,1.64,-3),(3.29,3,.793,-6)],
    [(.028,0,3.482,0),(.181,1,3.181,-4),(1.37,2,1.777,-2),(2.67,3,1.14,-1)],
    [(.0,0,1.163,3),(.75,2,.444,-2),(1.50,1,.585,0),(2.26,3,.563,3),(3.02,2,.66,-2),(3.538,1,.433,-6)]]
  group=tones.split()
  m.part(i,bar,[(a,group[k],d,v+r)for a,k,d,r in patterns[style]])
 # I. Sparse exposed piano, low descending steps in the street and a reply
 # on clarinet as the acoustic changes under the first arch.
 for i,tones in enumerate(['Eb2 Bb2 G3 C4','C2 G2 Eb3 Bb3','Ab2 Eb3 G3 C4','Bb2 F3 Ab3 Eb4',
     'F2 C3 Ab3 Eb4','G2 Bb2 Eb3 G3','Ab2 Eb3 C4 G3','Bb2 F3 C4 Ab3']):
  arpeggio(1,1+i,tones,37+(i%3)*2,[2,0,2,1,2,0,1,2][i])
 piano(1,'K:.38 G4:1.62@.68 F4:1.31:41@.682 Bb4:1.92:59@1.29 Eb5:1.33:47@.93')
 piano(2,'D5:1.76:56@1.284 Bb4:.82:41@.736 G4:1.19:52@.976 Eb4:1.09:41@.94')
 piano(3,'C4+G4:2.86:43@1.53 Bb4:1.54@.682 C5:1.813:57@1.258 Eb5:.754:43@.5')
 piano(4,'F4+D5:2.14:46@1.839 C5:.86:39@.729 Bb4:1.62:43@1.304')
 clar(4,'K:2.489 D4:.641 Eb4:.69',34)
 clar(5,'F4:2.063@2.022 Ab4:.923@.972 G4:.897:43')
 clar(6,'Eb4:2.138@2.219 D4:.68 C4:.78:37')
 clar(7,'Eb4:1.38@1.46 G4:.495 Bb4:1.76:48')
 clar(8,'Ab4:1.06@1.055 G4:.813@.922 F4:1.724:38')
 piano(5,'K:.352 C5:1.61:47@.731 Bb4:1.42:42@.659 Eb5:1.21@1.17 C5:1.181:44@.989')
 piano(6,'Bb4:1.87:55@1.39 G4:1.47:42@1.114 F4+Bb4:1.51:44@1.428')
 piano(7,'Eb5:1.059:53@1.034 D5:1.29:42@.624 C5:1.59:49@.842 G4:1.74:41@1.483')
 piano(8,'Eb4+F4+Bb4:2.339:46@1.926 D4+F4+Ab4:2.001:37')
 long(3,3,'Ab2 Bb2 F2 G2 Ab2 Bb2',39)
 long(4,5,'C4 Bb3 C4 Eb4,D4',34)
 m.part(2,3,[(.29,'Eb4',1.91,34),(.711,'G4',1.52,37),(2.91,'C5',1.49,34)])
 m.part(2,8,[(2.569,'F3',1.91,36),(2.886,'Bb3',1.68,33),(3.243,'D4',1.08,37),(3.517,'F4',1.37,42)])
 m.part(6,1,[(1.756,'Bb4',2.18,26)]);m.part(6,7,[(.012,'Eb5',2.228,29)])
 # II. A clarinet climbs to the return landing while the bowed cellos
 # descend. A quieter major ninth is held before rejoining the footway.
 long(3,9,'G2 C3 F2 Eb2 Db2 C2 F2 Bb2',45)
 long(4,9,'Bb3 Eb4 Ab3 G3 F3 Eb3 Bb3,A3 Ab3',37)
 long(5,9,'D4 Eb4 C4 Bb3 F4 G4 Eb4 D4',33)
 chords=['G2 D3 Bb3 F4','C3 G3 Eb4 D4','F2 C3 Ab3 G4','Eb3 Bb3 C4 G4',
     'Db3 Ab3 C4 F4','C3 G3 Eb4 Bb4','F2 C3 Bb3 Eb4','Bb2 F3 Ab3 D4']
 for j,row in enumerate(chords):
  arpeggio(2 if j%2==0 else 1,j+9,row,38+(j%4),[0,2,1,0][j%4])
 clar(9,'K:.516 G4:.889@.897 F4:.61 Bb4:1.876:49')
 clar(10,'C5:1.712:48@1.764 D5:.7 Eb5:.519 D5:.761:43')
 clar(11,'C5:1.531:48@1.504 Ab4:.52@.57 G4:1.144 F4:.592:35')
 clar(12,'G4:2.497:45@2.551 F4:.471 Eb4:.669:35')
 flute(13,'K:.241 Ab4:1.32@1.921 C5:1.022@.837 Eb5:.883:43')
 flute(14,'D5:1.34:43@1.438 C5:.479@.592 G4:1.773:37')
 flute(15,'Bb4:1.487@1.59 C5:.551 A4:1.558:38')
 flute(16,'G4:1.51:40@1.562 F4:1.132:31')
 piano(10,'K:1.806 G4:.9:42@.696 Bb4:.781:46@.471 G4:1.011:38@.894')
 piano(11,'Ab4+C5:1.991:46@1.976 F4:1.116:42@.96 Eb4+G4:1.319:43@.928')
 piano(12,'G4+Bb4:2.439:51@2.36 G4:1.01:46@.674 F4:1.026:38@.932')
 piano(13,'Db4+Ab4:1.669:48@1.042 F4:1.116:41@.993 Eb4+C5:1.948:49@1.764')
 piano(14,'Eb4+G4:2.087:53@1.288 Bb4:.979:43@.74 C5:1.062:49@.94 D5:1.012:47@.922')
 piano(15,'Eb5:1.371:52@1.04 D5:1.413:45@.96 C5:1.842:48@1.91')
 piano(16,'F4+Ab4+D5:2.006:41@1.771 G4+C5:1.345:39@1.032 D4+Ab4+Bb4:1.181:36@1.01')
 # III. Plucked strings at the drawers. Two asymmetric groupings exchange
 # with the piano around the clatter of the workshop.
 lines=['C3 G3 Eb4 Bb4','Ab2 Eb3 C4 G4','G2 Eb3 Bb3 G4','Bb2 F3 D4 Bb4',
        'Ab2 Eb3 C4 F4','G2 D3 Bb3 D4','F2 C3 Ab3 Eb4','Bb2 F3 D4 Ab4']
 for j,row in enumerate(lines):
  b=17+j;t=row.split()
  arpeggio(1,b,row,41+2*(j%3),3 if j<7 else 2)
  m.part(9,b,[(.007,t[0],.68,62),(.93,t[1],.38,38),(1.535,t[1],.443,55),(2.534,t[0],.63,47)])
  m.part(10,b,[(.507,t[3],.344,45),(1.247,t[2],.29,41),(2.222,t[3],.32,48),(3.023,t[2],.483,39)])
  if j in (0,2,5):m.part(6,b,[(.515,t[3],1.18,26),(2.335,t[3],1.14,22)])
  if j in (1,3,4,6):arpeggio(2,b,row,34,1)
 piano(17,'K:.246 G4:.92@.528 F4:.759:42@.748 Bb4:1.11:57@.72 C5:1.042:52@1.144 G4:.527:39')
 piano(18,'Eb5:1.32:56@1.174 C5:.893:43@.642 Bb4:1.297:51@.73 G4:1.42:47@1.29')
 piano(19,'K:.232 G4:1.334:52@.509 Bb4:1.281:55@.75 F5:1.382:63@.767 D5:1.238:49@1.071 G4:.553:37')
 piano(20,'F4+D5:1.724:51@1.42 Bb4:1.089:43@.665 F4:1.209:49@1.013 D4:.781:39')
 piano(21,'C5+Eb5:1.811:57@1.33 Bb4:.884:47@.711 Ab4:1.099:54@1.063 F4:1.043:47@.886')
 piano(22,'G4+Bb4:1.867@1.12 D5:1.156:56@1.016 Bb4:1.247:49@1.163 G4:.68:41')
 piano(23,'C5:1.732:58@1.071 Ab4:1.241:45@1.108 G4:1.216:51@.789 F4:1.079:47@.914')
 piano(24,'Eb4+C5:1.548:49@1.544 D4+Bb4:1.82:41@1.617')
 long(4,21,'Ab3 G3 Ab3 Eb4,D4',37)
 long(5,21,'Eb4 D4 F4 Bb4,Ab4',41)
 # IV. Broader return, now in the upper strings. The warm minor-sixth
 # subdominant over B flat dies away before the final, separated ninth.
 long(3,25,'G2 Ab2 F2 Bb2 Ab2 Bb2',48)
 long(4,25,'Bb3 C4 C4 Eb4 C4 Cb4',40)
 long(5,25,'G4,F4 Bb4,Ab4 G4 F4 Eb4 Ab4,F4',42)
 for j,row in enumerate(['G2 Bb2 Eb3 D4','Ab2 Eb3 C4 G4','F2 C3 Ab3 Eb4','Bb2 Eb3 G3 C4','Ab2 Eb3 Bb3 Eb4','Bb2 F3 Ab3 Cb4']):
  arpeggio(1,25+j,row,43-j,[1,0,2,1,2,2][j])
  if j<4:arpeggio(2,25+j,row,31,2)
 clar(25,'K:.283 G4:1.031@.98 F4:.683@.724 Bb4:1.82:47')
 clar(26,'Eb5:1.417:51@1.546 C5:.816:44@.958 Bb4:1.293:40')
 clar(27,'Ab4:1.821:43@1.696 C5:.78:42@.93 Eb5:1.002:46')
 clar(28,'D5:1.614:44@1.713 C5:.719 Bb4:1.177:37')
 piano(25,'Bb4+G5:1.776:55@1.138 F5:1.617:52@1.003 D5:1.894:47@1.793')
 piano(26,'Eb5:1.794:53@1.368 G5:.893:55@.716 F5:1.491:49@1.08 Eb5:1.171:42@.802')
 piano(27,'C5:1.548:47@.844 Bb4:1.062:40@.65 F5:1.442:55@1.052 Eb5:1.714:46@1.42')
 piano(28,'D5+Bb4:1.733:50@1.282 C5:1.07:42@.772 G4+Bb4:2.058:46@1.924')
 piano(29,'Eb4+G4:1.622:43@.878 F4:1.772:42@.791 Bb4:2.511:49@2.198')
 piano(30,'Cb4+Eb4+Ab4:2.122:45@1.921 F4:1.712:33@.87 D4+F4+Ab4:1.267:36@1.106')
 m.part(3,31,[(.06,'Eb2',3.57,38)])
 m.part(4,31,[(.188,'G3',3.27,28)])
 m.part(5,31,[(.076,'F4',3.16,29)])
 m.part(1,31,[(.014,'Eb2',4.921,46),(.174,'Bb2',5.11,38),(.41,'G3',4.691,34),(.737,'C4',4.022,29)])
 m.part(0,31,[(.032,'G4/Bb4/Eb5',4.254,49),(1.458,'F5',3.961,33),(2.412,'Eb5',3.508,31)])
 m.part(6,31,[(.045,'Eb5',2.024,24)])
 return m
if __name__=='__main__':
 m=lanterns()
 m.write()
 if '--play' in sys.argv:
  from chamber_play import print_take
  print_take(m,'--stems'in sys.argv)
