"""Evening Bell | 七点半
Forty-eight bars in six panels. The pairs of repeated notes imitate the
two chimes at the half-hour. The return of the folded paper is always
heard against the same high A, taken in different instruments.
All pitches at concert pitch. One quarter-note covers 18 picture frames.
"""
from air import D,Air,key,titles
from pathlib import Path
import math,json,sys,struct,tempfile,wave,subprocess as sp,hashlib
import numpy as np
H=D.parent/'logs/Halls16/Seven'
NAME='Evening Bell'
def src(ext):return D/(NAME+'.'+ext)
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf8'))
def save(f,o):f.write_text(json.dumps(o,ensure_ascii=False,indent=1)+'\n')
def write():
 p=Air(NAME,4,80,48,1826307)
 p.cuts=[(576*i+1,n)for i,n in enumerate(['After rain','Under the dome','The south passage','Over the water','A ticket for tonight','House lights'])]
 def sing(i,b,s,v=45):
  for j,measure in enumerate(s.strip().split('|')):
   total=p.phrase(i,b+j,measure.strip(),v)
   assert total<=4.00001,(i,b+j,total,measure)
 def add(i,b,*cells):p.part(i,b,list(cells))
 def bound(i,b,line,v,span=3.65):
  for j,token in enumerate(line.split()):
   if token=='-':continue
   note,*level=token.split(':')
   a,d,g=(.046,span,int(level[0]) if level else v)
   add(i,b+j,(a,note,d,g))
 def stride(b,lines,pattern,nudge=0,part=1):
  for j,t in enumerate(lines.strip().split('|')):
   if not t.strip():continue
   notes=t.split();at=pattern[j%len(pattern)]
   assert len(notes)==len(at),(notes,at)
   for pitch,(beat,d,v)in zip(notes,at):
    if pitch!='-':add(part,b+j,(beat,pitch,d,v+nudge))
 # I. The bottom note arrives after the upper partial. Two columns of
 # the portico slide together on the second ornament at the piano.
 p.bars+=['D6/9','Bm11','Gmaj9','D/F#','Em9','Bm7/D','Gmaj7','A7sus • A7']
 sing(0,1,"""
 K:.23 A4:1.34:52@.77 D5:1.17:59@1.25 C#5:.45:47@.5 A4:.7:44@.75 E5:.45:54@.5 |
 F#5:1.64:56@1.96 E5:.58:46@.56 D5:.64:51@.98 A4:.46:39@.5 |
 B4:.84:48@1 D5:.7:53@.82 G5:1.31:47@1.18 F#5:.76:47@1 |
 E5:1.16:47@1.52 D5:.79:53@.98 A4:.24:40@.48 F#4:.44:38@.47 A4:.29:46@.55 |
 G4:.49:51@1 B4:.48:53@.5 D5:.63:49@.87 F#5:.64:51@.81 E5:.7:46@.82 |
 D5:1.03:56@1.5 F#4:.41:43@.49 A4:.86:47@1 B4:.37:44@.51 C#5:.27:42@.5 |
 D5:1.61:49@1.94 B4:.4:47@.56 A4:.92:39@1 G4:.37:39@.5 |
 E4+B4:1.12:44@1.01 D5:.68:50@.99 C#5:.6:47@.89 G4:.42:38@.6 A4:.47:39@.51
 """)
 add(1,1,(.5,'D3',2.7,45),(.84,'A3',2.13,35),(1.42,'F#4',1.84,33),(2.56,'E4',1.15,31))
 step=[[(.02,2.51,43),(.51,1.33,37),(1.16,1.91,37),(2.076,1.23,36),(3.027,.76,39)],
       [(.02,2.74,46),(.673,1.86,35),(1.482,1.23,36),(2.028,.82,34),(2.95,.94,40)]]
 stride(2,'B2 F#3 A3 D4 E4|G2 D3 B3 F#4 D4|F#2 A2 D3 E4 A3|E2 B2 G3 D4 B3|D3 F#3 A3 B3 F#3|G2 D3 B3 D4 A3|A2 E3 G3 D4 C#4',step)
 add(6,1,(1.016,'A5',2.44,33))
 add(2,2,(2.02,'A4',.94,31),(2.49,'D5',1.26,29),(2.98,'F#5',.91,34))
 add(2,3,(2.48,'G3',1.42,44),(2.78,'B3',1.29,38),(2.97,'D4',1.73,37),(3.253,'B4',1.8,42))
 bound(3,3,'G2 F#2 E3:40 D3:37 G2:46 A2:43',36,3.49)
 bound(4,2,'D4:26 B3:35 A3 G3:36 F#3:39 B3:32',31,3.47)
 bound(5,3,'A4 D4:38 G4:38 F#4:37 A4:39',31,3.26)
 sing(7,4,'K:2.46 E4:.498:38@.54 D4:.83:43@1|B3:1.22:46@1.5 E4:.84:42@1 G4:1.34:43@1.5|F#4:1.878:46@2 D4:.47:42@.5 A3:1.24:45@1.5|G3:1.39:49@1.5 B3:.436:46@.5 D4:.76:47@1 E4:.8:39@1|A3:1.19:40@1.3 B3:.51:39@.7 C#4:1.53:38')
 add(4,8,(.08,'D4',1.78,35),(2.116,'C#4',1.48,30))
 add(5,8,(.05,'E4',3.41,33))
 add(6,8,(1.019,'D6',1.84,24))
 # II. A single high bell, then the first quiet exchange in the library.
 # Parts slowly peel away, leaving the pulse of the experiment and the
 # little salutation in the Garden Room.
 p.bars+=['Dmaj9','C#m7b5','Bm9','A6','Gmaj7#11','D/F#','Em9','F#7sus • F#7']
 sing(0,9,"""
 D4+A4:2.318:42@2.5 A5:1.45:44@.97 E5:.34:37@.53 |
 F#4+E5:1.43:41@1.5 G4:.35:37@.5 B4:.45:35@.5 E5:.82:43@1 G4:.3:33@.5 |
 A4:.65:40@1 C#5:.52:38@.57 B4:.27:42@.43 D5+F#5:1.57:52@2 |
 C#5:.84:47@1 B4:.378:42@.5 F#4:.55:36@.76 A4:.42:42@.7 E4+E5:.62:44@1.04 |
 B4:.56:42@1.5 C#5:.41:49@.52 D5:.49:42@.72 A4:.23:37@.76 E5:.454:42@.5 |
 F#5:.73:45@.92 A4:.42:41@.54 E5:.43:38@.54 D5:.76:49@1 F#4:.27:41@.5 A4:.26:43@.5 |
 B4:.99:51@1.49 F#4:.4:43@.51 G4:.41:44@.5 D5:.62:51@.77 B4:.48:37@.73 |
 F#4:.35:41@.5 B4:.886:50@1 C#5:.337:46@.5 A#4+E5:1.37:43@1.5 C#5:.32:40@.5
 """)
 add(1,9,(.024,'D3/A3',2.91,42),(1.008,'E4/F#4',1.684,32))
 add(1,10,(.14,'C#3',2.75,37),(.803,'G3',1.7,31),(2.16,'B3',1.39,35))
 stride(11,'B2 F#3 A3 D4 F#3|A2 E3 A3 C#4 E3|G2 D3 F#3 B3 D4|F#2 A2 D3 F#3 A3|E2 B2 G3 D4 B3|F#2 C#3 F#3 E4 A#3',step,-3)
 add(6,9,(2.498,'A6',2.029,27))
 add(2,9,(1.607,'F#4',1.382,36),(1.869,'A4',1.32,38),(2.139,'E5',1.71,34),(2.5,'A5',1.83,31))
 sing(8,9,'K:.34 F#5:1.18:36@1.48 E5:.483:35@.68 D5:1.31:44@1.5|C#5:1.91:41@2 B4:.672:35@1 G4:.749:36@1|F#4:.644:38@1 A4:.795:36@1 B4:1.73:45@2|A4:2.19:34')
 sing(3,9,'D3:2.06:37@2.5 F#3:.644:38@.729 A3:.71:41@.771|G3:1.23:38@1.5 E3:.422:35@.5 C#3:1.68:41@2|B2:.834:42@1.5 F#3:.37:39@.5 B3:1.85:48@2|C#4:.93:41@1.5 E3:1.24:37@1.5 A2:.847:40@1')
 bound(4,9,'F#3 E3 D3:39 E3:31',26,3.174)
 bound(5,10,'G4 D4:42 C#4',30,3.323)
 sing(11,12,'K:3 A3:.62:41@1|G3:.84:42@1 D4:.31:34@.5 B3:.51:40@1 G3:.42:36@1 B3:.25:40@.5|A3:.75:41@1.5 F#3:.314:39@.5 D3:.8:39@1 A3:.41:37@1|B3:1.485:44@2 G3:.57:41@1 E3:.804:37@1|F#3:1.47:40@2 A#3:1.15:43')
 for b,lo,hi in [(13,'G2','B3'),(14,'F#2','A3'),(15,'E2','G3'),(16,'F#2','C#4')]:
  add(9,b,(.02,lo,.33,44),(.99,hi,.24,31),(2.01,lo,.346,37))
  add(10,b,(.518,hi,.22,32),(1.51,hi,.284,27),(3.033,hi,.237,35))
 sing(7,14,'K:1.972 F#4:.76:38@.96 A4:.62:40@1|G4:.449:44@.52 E4:1.087:39@1.48 B3:.52:43@.97 G3:.525:42@1|F#3:1.38:42@1.84 E4:.53:39@.76 C#4:.67:43@1')
 add(2,16,(2.506,'C#4',1.2,28),(2.877,'F#4',1.43,30),(3.42,'E5',.81,24))
 # III. South Gate. Three against two across the four beats of the walk.
 # The reed answers the bassoon at the same distance as the heel and toe.
 p.bars+=['Bm9','A6/C#','D6','E9/G#','Gmaj9','F#m7','Em9','A7sus • A7']
 walk=[[(0,.59,47),(.491,.33,37),(1.494,.36,39),(2.013,.45,41),(2.529,.43,34),(3.51,.32,37)],
       [(.01,.75,45),(.517,.33,39),(.991,.37,37),(1.492,.38,34),(2.501,.51,41),(3.536,.29,36)]]
 stride(17,'B2 F#3 D4 A3 F#3 C#4|C#3 E3 A3 F#4 A3 E4|D3 A3 B3 F#4 E4 A3|G#2 B2 E3 F#3 B3 D4|G2 D3 B3 A3 F#3 D3|F#2 C#3 E3 A3 C#4 E4|E2 B2 G3 F#3 B3 D4|A2 E3 G3 D4 C#4 E4',walk)
 for i,s in enumerate(['B2 F#3 A3 D4','C#3 A3 E4 F#4','D3 A3 B3 F#4','G#2 E3 B3 G#3',
           'G2 D3 B3 A3','F#2 C#3 E4 A3','E2 B2 G3 F#4','A2 E3 D4 C#4']):
  a,b,c,d=s.split();k=17+i
  add(9,k,(0.,a,.267,56),(.979,b,.32,41),(1.99,a,.44,47),(3.511,b,.29,44))
  if i%2==0:add(10,k,(.482,c,.22,41),(1.513,d,.34,44),(2.5,c,.248,41),(3.012,d,.22,44))
  else:add(10,k,(.499,d,.237,41),(1.503,c,.31,38),(2.987,d,.27,43))
 sing(7,17,"""
 B3:.36:54@.5 F#4:.371:51@.472 D4:.423:45@.528 C#4:.23:43@.473 B3:.288:42@.527 A4:.841:51@1 F#4:.374:41@.5|
 E4:.38:49@.5 C#4:.28:43@.5 A3:.47:48@.51 C#4:1.063:55@1.5 E4:.54:44@.99 |
 F#4:.63:54@1.01 A4:.31:51@.491 F#4:.45:48@.5 D4:.419:46@.499 A3:.33:42@.50 B3:.36:51@.5 D4:.46:44@.5 |
 B3:1.17:51@1.52 G#4:.39:44@.48 F#4:.295:47@.52 E4:1.23:48@1.48
 """)
 sing(0,17,"""
 K:.487 D5:.314:45@.51 C#5:.27:41@.503 F#4:.419:47@.5 B4:.34:41@.49 D5+F#5:.537:49@1.01 C#5:.238:45@.5 |
 A4:.424:45@.5 E5:.48:47@.493 C#5:.47:44@.507 F#5:1.065:54@1.48 E5:.54:42@1.02 |
 D5:.841:54@1 A4:.42:45@.51 B4:.315:43@.49 E5:.476:48@.5 F#5:.46:52@.5 A5:.69:47@1 |
 G#5:.606:46@1 F#5:.551:49@.86 E5:.47:41@.64 B4+D5:.925:48@1 E5:.414:46@.5 |
 K:.477 F#5:.88:52@1.023 D5:.73:43@1 B4:.39:48@.5 A4:.68:44@1 |
 C#5:1.21:47@1.5 A4+E5:.59:56@1 F#5:.414:50@.51 A5:.28:49@.49 E5:.29:47@.5 |
 G5:.78:53@1 F#5:.4:51@.5 E5:.43:48@.5 B4:.41:42@.5 D5:.3:40@.5 F#5:.785:52@1 |
 E5:.43:52@.5 D5:.56:45@1 B4+E5:.743:57@1 C#5:1.37:51@1.5
 """)
 sing(11,21,'G3:.46:42@.5 D4:.83:46@1 B3:.41:41@.5 G3:.891:47@1 D3:.5:39@1|A3:.41:39@.5 E4:.77:41@1 C#4:1.01:46@1.37 A3:.41:42@1.13|B3:.47:44@1 D4:.371:38@.5 B3:.48:42@.5 G3:.357:41@.47 F#3:.32:38@.53 E3:.87:45@1|A3:.769:46@1 G3:.319:47@.5 E3:.632:43@1 A3:1.15:47')
 sing(8,21,'K:1 B4:.329:40@.5 D5:.769:43@1 E5:.328:42@.49 F#5:.42:41@1|E5:.62:42@1 A4:.47:39@.5 C#5:1.68:46@2|B4:1.021:47@1.5 E5:.45:45@.5 F#5:1.43:45@2|G5:.86:44@1 E5:.328:46@.5 D5:.583:43@1 C#5:1.16:46')
 bound(4,21,'D4 C#4 B3 D4:38',33,3.047)
 add(2,24,(1.51,'E5',1.4,38),(2.308,'G4',1.57,36),(2.62,'A4',1.38,42),(3.03,'C#5',1.53,40))
 add(6,24,(1.463,'B5',1.96,31))
 # IV. From the spine of the IOE, broad strings carry the line over the
 # water. The circular subject at Marshgate is accompanied by a canon.
 p.bars+=['Dmaj9','Gmaj7','D/A','Asus • A','Gmaj9','Bm7','Em9','A7sus • A']
 stride(25,'D3 A3 C#4 F#4 E4|G2 D3 F#3 B3 D4|A2 D3 A3 F#4 D4|A2 E3 A3 D4 C#4|G2 D3 A3 F#4 D4|B2 F#3 B3 D4 A3|E2 B2 F#3 B3 G3|A2 E3 G3 D4 C#4',step,3)
 bound(4,25,'F#3:40 G3:42 A3:44 E3:46 D4:46 B3:51 G3:44 A3:37',44,3.69)
 bound(12,27,'F#3:31 E3:40 B3:43 F#3:45 E3:38',40,3.34)
 sing(3,25,"""D3:1.73:51@2 A3:.724:45@1 F#3:.607:42@1|
 G2:1.38:52@1.5 D3:.427:46@.5 B3:1.812:52@2 |
 A3:1.192:53@1.48 F#3:.479:46@.52 D3:.809:49@1 A2:.68:44@1 |
 E3:.799:54@1 D3:.88:51@1 C#3:1.77:56@2 |
 G2:2.134:55@2.54 D3:.365:48@.46 F#3:.84:48@1 |
 B2:1.402:53@1.5 F#3:.432:51@.5 A3:.74:48@1 B3:.73:51@1 |
 E3:1.046:48@1.5 F#3:.46:42@.5 G3:1.756:45@2 |
 A2:1.816:46@2 E3:.51:39@1 A3:.744:37@1""")
 sing(5,25,"""
 A4:1.1:48@1.5 D5:1.396:52@1.5 C#5:.829:48@1|
 B4:1.512:51@1.96 D5:.852:51@1.045 F#5:.819:47@.995|
 E5:1.477:49@1.5 D5:.431:54@.5 A4:1.378:48@1.5 B4:.361:44@.5|
 C#5:.709:47@1 D5:.81:49@1 E5:1.89:53@2|
 F#5:2.341:55@2.5 D5:.476:50@.5 A4:.81:45@1|
 D5:1.61:55@2 F#5:.628:58@1 E5:.931:49@1 |
 G5:1.191:51@1.5 F#5:.424:47@.5 D5:1.341:46@1.5 B4:.431:39@.5|
 A4:1.55:40@2 G4:.423:37@1 E4:.79:37@1
 """)
 sing(0,25,"""
 F#4+A4:.91:48@1 D5:1.37:51@1.716 C#5:.51:50@.761 A4:.43:46@.523|
 B4:.687:51@1 D5:.451:48@.5 F#5:.865:49@1 E5:.303:41@.5 D5:.813:51@1 |
 A4+D5:1.318:47@1.89 E5:.423:46@.61 F#5:.579:48@.7 A5:.67:52@.8 |
 A4+D5:.79:55@1 B4:.43:49@.5 D5:.47:49@.5 E5:.768:50@1 C#5:.77:53@1 |
 B4+F#5:2.12:58@2.46 A5:.429:57@.54 F#5:.44:53@.5 D5:.41:43@.5 |
 F#4+D5:1.13:51@1.5 F#5:.415:55@.5 A5:1.019:58@1.5 B5:.42:49@.5 |
 G5:1.341:54@1.5 F#5:.51:43@.5 B4+D5:.57:46@1 B4:.423:41@.5 G4:.37:42@.5 |
 E4+A4:1.39:47@1.516 D5:.38:45@.484 C#5:1.166:48@1.5 A4:.362:38@.5
 """)
 add(13,27,(3.559,'G3',5.821,24))
 sing(8,29,'K:.748 B4:1.12:43@1.25 D5:.71:44@1 F#5:.86:45@1|D5:1.26:45@1.5 F#5:.437:41@.5 B5:1.527:43@2|B4:1.75:40@2 G4:.757:38@1 E4:.68:39@1|A4:1.6:39')
 sing(7,29,'K:1.5 B3:.974:46@1.23 D4:.929:43@1.27|F#4:.737:48@1 D4:.782:43@1 F#4:1.681:49@2|G4:.398:46@.5 E4:1.432:45@1.5 B3:.59:39@1 G3:.784:36@1|E3:.95:43@1.54 A3:1.494:42')
 stride(27,'A3 D4 F#4 A4 D5|A3 D4 G4 C#5 E5|G3 B3 D4 F#4 A4|B3 D4 F#4 B4 D5|E3 G3 B3 D4 F#4|A3 D4 E4 G4 C#5',[
  [(.049,1.67,40),(.52,1.49,36),(.839,1.21,33),(1.821,1.481,40),(2.219,1.422,36)],
  [(.393,1.218,39),(.727,1.04,33),(.989,1.636,36),(2.145,1.331,42),(2.448,1.369,39)]],part=2)
 add(6,30,(2.015,'B5',2.394,32))
 add(6,32,(2.012,'A5',1.6,24))
 # V. A quieter register. The open grain of the oak in the first two
 # bars of Counterfoil returns, then turns aside at the first ticket.
 p.bars+=['D6/9','A6/C#','Bm(add9)','Gmaj9','Em9','Gm6/Bb','D/A','F#7/A#']
 sing(0,33,"""
 K:.22 D5:.38:45@.78 F#5:.29:46@.5 E5:1.15:56@1.5 B4:.35:40@.5 A4:.45:42@.5|
 K:.43 E4:.22:39@.57 A4:.68:53@1 B4:.37:48@.52 C#5:1.29:51|
 D5:1.001:49@1.51 F#4:.51:37@.99 A5:1.267:58@1.5 |
 G4:.47:41@1 B4:.372:38@.51 D5:.643:44@.99 E5:.528:49@.75 A4:.614:38@.75 |
 B4:.87:46@1.14 G4:.314:41@.36 D5:1.229:49@1.5 F#4:.74:36@1 |
 G4:.29:39@.5 A4:.318:41@.5 Bb4:1.286:52@1.5 A4:.43:41@.51 E4:.691:39@.99 |
 F#4:.693:44@1 A4+D5:.794:45@1 F#5:1.496:49@2 |
 C#5:.779:46@1 A#3+E4+F#4:1.136:55@1.28 C#5:.404:43@.72 E5:.43:45@.5 F#5:.429:51@.5
 """)
 add(1,33,(.083,'D3',1.83,41),(.586,'A3',1.67,34),(1.517,'E4',1.326,31),(2.085,'B3',1.28,36))
 add(1,34,(.011,'C#3',2.208,43),(.567,'A3',1.461,37),(1.417,'F#4',1.432,35),(2.217,'E4',1.16,34))
 add(1,35,(0,'B2/F#3',2.456,43),(1.019,'A3/D4',1.764,34))
 stride(36,'G2 D3 F#3 B3 A3|E2 B2 F#3 G3 D4|Bb2 D3 G3 E4 D4|A2 E3 D4 A3 F#3|A#2 C#3 E3 C#4 F#3',step,-3)
 add(2,33,(.73,'B3',1.2,26),(1.021,'F#4',1.5,35))
 add(2,35,(2.09,'B4',1.626,32),(2.248,'D5',1.45,34),(2.507,'F#5',1.04,31))
 add(6,35,(2.5,'A5',1.65,36))
 add(2,39,(1,'A5',1.78,42))
 sing(7,34,'K:2.49 E4:1.21:40|F#4:1.21:45@1.5 E4:.776:41@1 D4:1.332:46@1.5|B3:.44:36@.5 G3:1.25:43@1.5 B3:.48:44@.5 D4:.755:47@1.5|E4:1.086:42@1.5 G4:.406:48@.5 F#4:.628:44@1 B3:.52:42@1|G4:.79:46@1 F4:.679:40@1 D4:1.693:44@2|D4:.54:44@1 F#4:.831:49@1 A4:1.097:45@1.5 E4:.368:39@.5|C#4:1.121:43@1.5 A#3:.372:40@.5 F#3:1.5:41')
 bound(3,36,'G2 E3 Bb2 A2 A#2',42,3.59);bound(4,36,'B3:32 D4 E4:38 D4 C#4:42',36,3.286)
 bound(5,37,'G4:31 G4:41 F#4 E4:43',36,3.267)
 # VI. The plucked steps double. The floor opens on the high D.
 # A piano and cello remain as the flag turns above the colonnade.
 p.bars+=['Bm9','D/A','Gmaj9','Em9','Gm6/Bb','A7sus • A','D6/9','Dadd9']
 stride(41,'B2 F#3 D4 A3 F#3 C#4|A2 E3 F#3 D4 F#4 A3|G2 D3 B3 F#4 D4 B3|E2 G2 D3 F#3 B3 G3',walk,3)
 stride(45,'Bb2 F3 G3 D4 E4|A2 E3 G3 D4 C#4',step,6)
 for i,(a,b,c,d)in enumerate([s.split()for s in ['B2 F#3 A3 D4','A2 E3 A3 D4','G2 D3 B3 A4','E2 B2 G3 D4']]):
  add(9,i+41,(.013,a,.28,52),(.949,b,.31,38),(2.02,a,.36,50),(3.493,b,.3,41))
  add(10,i+41,(.486,c,.261,43),(1.476,d,.287,49),(2.576,c,.313,45),(3.056,d,.31,37))
 sing(0,41,"""
 B4+F#5:.94:56@1.5 A5:.418:48@.5 F#5:.329:43@.5 E5:.45:44@.5 D5:.31:41@.5 F#5:.419:56@.5 |
 E5:.623:54@.952 D5:.46:46@.548 F#4+A4+D5:1.11:59@1.5 E5:.573:53@1 |
 B4:.78:48@1 F#5:.69:57@1 D5:.35:43@.5 A5:.715:57@1 F#5:.411:53@.5 |
 G5:.87:56@1 E5+B5:.79:58@1 B4:.43:46@.5 D5:.423:49@.5 F#5:.734:51@1 |
 Bb4+D5:1.2:57@1.5 A4:.417:49@.5 D5+G5:1.22:62@1.5 E5:.28:43@.5 |
 D5:.88:54@1 C#5:.428:49@.5 E5:.391:46@.5 A5:1.28:58@1.5 G5:.427:47@.5 |
 F#5:1.316:56@1.486 E5:.433:46@.514 F#4+D5:1.181:51@1.23 A4:.679:39@.77|
 D4+F#4+A4+E5:1.8:44@.589 D5:2.023:47
 """)
 add(1,47,(0,'D2/A2',2.849,53),(.43,'D3',2.211,41),(.84,'F#3/B3',1.64,39))
 add(1,48,(.01,'D2/A2/D3',2.53,43))
 sing(7,41,'D4:.424:47@.5 F#4:.437:45@.5 A4:.281:41@.5 B4:1.26:54@1.5 F#4:.42:45@.5 D4:.34:42@.5|A4:.84:49@1 E4:.416:46@.5 F#4:1.17:52@1.5 E4:.628:46@1|D4:.878:45@1 G4:.713:51@1 F#4:.486:47@.5 D4:.418:42@.5 B3:.82:44@1|G4:.781:48@1 B4:.991:55@1.5 G4:.413:41@.5 F#4:.799:47@1|E4:.7:49@1 D4:.92:49@1 G4:1.41:54@1.5 E4:.394:44@.5|B3:.46:44@.5 D4:.761:48@1 C#4:.442:46@.5 E4:1.78:51@2|F#4:1.277:44@1.5 E4:.395:39@.5 D4:1.42:41')
 bound(3,42,'A2:44 G2:48 E3:48 Bb2:54 A2:52 D3:47 D3:33',46,3.51)
 bound(4,41,'D4:37 F#3:41 B3:42 G3:44 D4:48 C#4:49 B3:39',38,3.55)
 bound(12,43,'G3:34 E3:38 G3:43 E3:46 F#3:35',34,3.22)
 sing(5,41,'F#4:1.833:44@2 D4:.71:41@1 B3:.62:39@1|D4:1.402:46@1.5 A4:2.04:53@2.5|B4:.94:51@1 D5:1.519:56@2 A4:.76:46@1|G4:.829:49@1 E5:1.325:57@1.5 D5:.481:51@.5 B4:.834:51@1|Bb4:1.794:54@2 D5:1.69:59@2|E5:1.044:53@1.5 C#5:.466:49@.5 A4:1.68:51@2|F#4:1.65:42@2 D4:1.33:40')
 sing(8,43,'K:1 G4:1.1:40@1.5 B4:.792:41@1 D5:.438:40@.5|E5:.878:47@1 G5:1.73:51@2 F#5:.783:43@1|G5:1.107:45@1.5 D5:.392:44@.5 Bb5:1.59:48@2|A5:1.22:44@1.5 G5:.461:39@.5 E5:1.7:44@2|D5:2.076:40')
 add(13,44,(1.558,'G3',5.788,27))
 add(13,46,(2.004,'C#3',1.59,25))
 add(2,42,(1.24,'D4',1.36,44),(1.389,'A4',1.485,43),(1.51,'D5',1.33,38))
 add(2,45,(1.52,'Bb3',1.39,47),(1.7,'D4',1.6,39),(1.86,'G4',1.412,46),(2.02,'D5',1.76,49))
 add(2,46,(2.02,'A5',1.693,45),(2.787,'G5',1.29,36),(3.13,'E5',.853,34))
 add(6,42,(1.51,'D6',1.91,29));add(6,46,(2,'A5',1.63,40))
 add(6,47,(2.02,'D6',1.83,23))
 add(2,48,(.055,'A4',2.592,32))
 assert len(p.bars)==48
 p.events.sort(key=lambda e:e['beat']*p.q+e['delay'])
 assert all(.05<e['beat']+e['delay']/p.q<192-e['dur']for e in p.events)
 return p
def audit(p):
 seen={};sounding={};x=read(H/'Camera.json');steps=[]
 assert x['frames']==p.duration*24 and x['music']==NAME and x['seconds']==p.duration
 for e in p.events:
  i=e['part'];n=e['n'];t=e['beat'];d=e['dur']
  assert (i,n)not in seen or seen[i,n]<t+.0001,e
  if i in (3,4,5,7,8,11,12,13):assert sounding.get(i,-1)<t+.0001
  seen[i,n]=t+d;sounding[i]=t+d
  if i in (3,9):assert n>=36
  if i in (5,10):assert n>=55
  if i==7:assert n>=50
  if i==13 and n==55:assert d*p.q>3.72
 for j,part,note in [(6023,2,'A4'),(6034,6,'A6'),(6103,6,'B5'),(6097,6,'A5'),(3,6,'A5'),
            (5,2,'A5'),(6115,6,'D6'),(7,2,'D5'),(8,6,'A5'),(6126,6,'D6'),(6127,0,'D4')]:
  cut=next(i['begin']for i in x['cameras']if i['shot']==j)
  e=min((e for e in p.events if e['name']==note and e['part']==part),key=lambda e:abs(e['beat']*18+1-cut))
  shift=(e['beat']*p.q+e['delay'])*24+1-cut
  assert abs(shift)<1.55,(j,e,shift)
  steps.append(dict(shot=j,part=part,pitch=note,cut=cut,trigger_offset=round(shift,4)))
 return steps
def music(run,check):
 p=write()
 cues=audit(p);p.write(not check)
 wav=src('wav');mp=src('m4a');perf=src('performance.json');result=src('print.json')
 if not run:return
 import concerto_mix15 as orchestra
 from concerto_mix15 import cp,spool,SR
 assert SR==48000 and p.duration==144
 trims=(.05,-.37,-.69,.68,-.27,-.32,-.25,.64,.19,-.67,-1.099,-.145,-.84,-2.1)
 orchestra.TRIM=tuple(round(v+t,4) for v,t in zip(orchestra.TRIM,trims,strict=True))
 def convert(raw,dest,opts):
  sp.run([cp.FF,'-v','error','-nostdin','-xerror','-y','-i',raw,*opts,'-ar','48000','-ac','2',
        '-metadata','title='+NAME,'-metadata','artist=Project UCL','-metadata','album=Half Past Seven',dest],check=True)
 info=read(src('json'))
 assert info['events']==p.events and info['chords']==p.bars and len(info['events'])==1038
 mark=dict(notes=sha(src('json')),mid=sha(src('mid')),cues=cues,parts=titles[:],frames=xframes(p),
  sha={m:sha(D/(m+'.py'))for m in ['evening17','air','performance','chamber_play','concerto_mix15']},
  levels=list(orchestra.TRIM),beats='4/4',bpm=p.bpm)
 with tempfile.TemporaryDirectory(dir=D,prefix='Bell-')as t:
  t=Path(t)
  if not check:
   raw=t/'first.wav';notes=[];joins=[];details={}
   spool(p,raw,notes,joins,details)
   assert len(notes)==len(p.events) and len(joins)==11 and details['soft_knee_fraction']<.029
   meter=cp.readings(raw,t/'before')
   gain=min(-16.72-meter['i'],-2.44-meter['tp'])
   convert(raw,t/wav.name,['-af',f'volume={gain:.7f}dB','-c:a','pcm_s24le'])
   convert(t/wav.name,t/mp.name,['-c:a','aac','-b:a','288k','-movflags','+faststart'])
   save(t/perf.name,notes)
   for v in (wav,mp,perf):(t/v.name).replace(v)
   mix=dict(joins=joins,raw=meter,details=details,gain=round(gain,6))
  else:mix=read(result)['mix']
  measurements=cp.readings(wav,t/'last');aac=cp.readings(mp,t/'listen')
  print('Wave',measurements,'AAC',aac,flush=True)
  assert -20.5<measurements['i']<-15.5 and measurements['tp']<=-2.01 and aac['tp']<-1.2
  assert abs(aac['i']-measurements['i'])<.49
  scenes=orchestra.scenes(p,wav)
  assert len(scenes)==6 and max(i['rms_dbfs']for i in scenes)-min(i['rms_dbfs']for i in scenes)<8.5
 with wave.open(str(wav),'rb')as st:
  assert st.getparams()[:4]==(2,3,SR,6912000)
  st.setpos(6912000-1220);assert not any(st.readframes(1220))
 notes=read(perf)
 assert len(notes)==len(p.events)
 assert {e['part']for e in notes}==set(range(14))
 assert all(0<=e['start_sample']<p.duration*SR for e in notes)
 assert min(e['tonal_samples']for e in notes)>1000
 meta=dict(session=mark,mix=mix,scenes=scenes,measurements=measurements,aac=aac,
  sha256=sha(wav),audio=sha(mp),record=sha(perf),notes=len(notes),sources=len(set(e['file']for e in notes)))
 if check:assert json.loads(json.dumps(meta))==read(result)
 else:save(result,meta)
 print('Passed',p.name,len(notes),meta['sources'],len(cues),[r['rms_dbfs']for r in scenes],flush=True)
def xframes(p):return round(p.duration*24)
if __name__=='__main__':music('--play'in sys.argv,'--check'in sys.argv)
