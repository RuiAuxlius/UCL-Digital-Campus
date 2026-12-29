"""Landings. Three rooms, eight bars each, one rising third passed from desk
to desk. 3/4 at 72 bpm. 20 video frames per beat, 60 per bar.
Uses the same local instrument library and soft chamber impulse as College Air.
"""
from air import Air
import sys
def landings():
 m=Air('Landings',3,72,24,2014)
 m.cuts=[(1,'20 Bedford Way'),(481,'Maple Street'),(961,'25 Gordon Street')]
 m.bars=['D6/9','Em9/D','Gmaj9/B','A6sus4','Dmaj7/F#','Bm9','G6/9','A13sus',
         'Bm7','F#m/A','Gmaj7','D/F#','Em9','Bm7/D','G6/9','A7sus · A7',
         'D/F#','A(add4)/E','Gmaj9','B7/D#','Em9','Gm6/A','D6/9','Let ring']
 def melody(i,x,v=53,t=0):m.phrase(t,i,x,v)
 # I. Stone, air and glass. The rh and lh share the same performer on piano.
 melody(1,'K:0.26 F#4:1.64@.76 A4:1.58:44@.49 E5:1.4:59@1.22 D5:.68:39')
 melody(2,'B4:2.21:50@1.56 A4:.52:41 F#4:1.01:47')
 melody(3,'G4:1.1@.97 B4:1.76:48@.76 F#5:1.22:61')
 melody(4,'E5:1.12:50 C#5:.53:41 B4:.82:38 A4:1.1:42')
 melody(5,'K:.53 A4:1.21@.48 D5:1.53:61@.74 C#5:1.24:47')
 melody(6,'F#4:1.12@.73 A4:1.5:47@.67 C#5:.7:54 B4:1.42:48')
 melody(7,'E5:1.54:56@.98 D5:1.1:49@.72 A4:.57:45 B4:1.33:51')
 melody(8,'A4+E5:1.7:43@1.28 G4+D5:.76:40@.81 C#5:.77:35')
 # Leave the bass sounding under the upper suspensions.
 for j,triad in enumerate(['D3 A3 E4','D3 G3 B3','B2 D3 A3','A2 E3 F#3','F#2 A2 E3','B2 D3 F#3','G2 D3 A3','A2 E3 G3']):
  lo,mid,hi=triad.split();m.part(1,j+1,[(.03,lo,2.88,42),(.56 if j%2 else .7,mid,2.23,34),(1.44,hi,1.6,30)])
 m.part(2,1,[(.211,'D4',2.7,28),(1.72,'A4',2.2,23)])
 m.part(2,3,[(.14,'D4',2.66,27),(2.3,'A4',2.7,31)])
 m.part(6,3,[(1.74,'F#5',2.08,23)])
 m.part(3,4,[(.39,'E3',2.54,42)])
 m.phrase(3,5,'D3:2.82 C#3:1.31 B2:1.6 D3:2.86 E3:1.92',43)
 m.phrase(7,5,'K:1.18 F#4:.81 A4:.87 C#5:1.16 B4:.82 A4:1.01 G4:1.36 B4:.52 A4:2.44',38)
 m.part(2,8,[(1.004,'E4',1.8,31),(1.517,'A4',1.3,34),(1.97,'C#5',1.3,28),(2.511,'E5',1.26,33)])
 # II. A piano answer to the clarinet. Pizzicato marks the uneven tread.
 for j,(bass,fifth,inner) in enumerate([
    ('B2','F#3','D4/F#4'),('A2','C#3','A3/C#4'),('G2','D3','B3/D4'),('F#2','A2','D4/A4'),
    ('E2','B2','G3/D4'),('D2','A2','A3/B3'),('G2','D3','G3/B3'),('A2','E3','G3/D4')]):
  b=9+j
  m.part(9,b,[(.017,bass,.61,51+j%3*3),(2.03 if j%2 else 1.53,fifth,.425,37)])
  m.part(1,b,[(.15,bass,2.49,32),(.94,inner,1.737,36),(2.421 if j%2 else 2.116,inner,.65,31)])
  if b not in (9,16):m.part(10,b,[(1.03,inner,.29,35)])
 melody(9,'F#4:.68 B4:.761 D5:1.26 C#5:.39 B4:1.21 A4:1.48',50,7)
 melody(11,'G4:.78 B4:.71 F#5:1.11 E5:.42 D5:1.38 A4:.59 F#4:.87',54,7)
 melody(9,'K:.79 F#5:.81:40@.489 E5:1.32:42@1.05 D5:1.03:36')
 melody(10,'A4+C#5:1.64:44@1.72 K:.33 E5:.74:37@.501 F#5:.66:39')
 melody(11,'G5:1.38:48@1.34 F#5:.74:40@.57 D5:1.09:42')
 melody(12,'A4:1.73:47@.61 D5:1.34:45@.45 A5:1.29:52')
 melody(13,'G4:.96:45@.71 B4:1.21@.54 F#5:1.02:56 E5:.87:43')
 melody(14,'D5:1.42:52@.96 B4:1.37@.78 F#4:.47:42 A4:1.13:45')
 melody(15,'B4:.8:51@.52 D5:.81:47@.45 E5:1.2:56@.94 B4:.53:42 A4:.47:40')
 melody(16,'D5:1.07:51 C#5:1.01:55 A4:.8:38')
 m.phrase(8,13,'K:.91 B4:1.76 F#5:1.63 D5:1.25 E5:2.12 D5:.714 C#5:1.87',40)
 m.phrase(4,14,'F#3:2.8 G3:2.86 A3:2.79',37)
 m.part(2,16,[(1.947,'A3',1.9,35),(2.201,'C#4',1.8,38),(2.44,'E4',1.56,35),(2.7,'A4',1.41,32)])
 # III. The stair and its return flight. Clarinet and strings move in contrary motion.
 for j,notes in enumerate(['F#2 A2 D3 A3 F#4','E2 A2 C#3 A3 D4','G2 D3 A3 B3 F#4',
                           'D#2 B2 F#3 A3 C#4','E2 B2 D3 G3 B3','A2 D3 G3 Bb3 E4']):
  for k,n in enumerate(notes.split()):
   m.part(1,17+j,[(.032+k*.49,n,2.994-.355*k,(47,38,36,31,30)[k])])
  if j<5:m.part(2,17+j,[(1.5,notes.split()[-1],1.63,32),(2.51,['A4','C#5','D5','F#4','G4'][j],1.45,30)])
 m.phrase(3,17,'F#2:2.81 E2:2.81 G2:2.84 F#2:1.39 D#2:1.48 E2:2.89 A2:2.72 D3:3.05',48)
 m.phrase(4,17,'A3:2.82 C#4:2.72 B3:2.78 A3:2.82 G3:2.71 Bb3:2.7 A3:2.94',43)
 m.phrase(5,17,'D4:1.46 F#4:1.45 E4:2.81 F#4:1.7 G4:1.22 F#4:2.9 B4:1.66 G4:1.23 G4:1.23 E4:1.49 F#4:3.3',39)
 m.phrase(7,17,'K:.45 F#4:.53 A4:1.77 E5:2.31 C#5:.61 D5:2.71 C#5:.92 B4:.84 F#4:1.1 G4:2.81 E4:2.28 D4:2.95',43)
 melody(17,'F#4:1.93:59@.69 A4:1.64:50@.53 E5:1.32:64 D5:.61:48')
 melody(18,'C#5:1.31:50 B4:.45:43 A4:1.08:48')
 melody(19,'B4:1.72:53@.52 D5:1.8:47@.693 F#5:.81:64 A5:1.31:59')
 melody(20,'F#5:1.44:60@.973 D#5:.92:52@.712 C#5:.67:45 B4:.76:39')
 melody(21,'B4+E5:1.89:58@1.55 D5:.711:50 A4:1.19:39')
 melody(22,'Bb4:1.41:48@1.072 E5:1.17:50 D5:.784:33')
 m.part(1,23,[(.027,'D2',3.12,42),(.079,'A2',3.77,31),(.406,'F#3',3.51,31),(.78,'B3',2.64,28)])
 m.part(0,23,[(.01,'F#4/A4/D5',4.3,49),(1.63,'E5',2.88,32),(2.344,'D5',2.79,29)])
 m.part(2,23,[(.51,'D4',3.3,28),(.96,'A4',3.01,28)])
 m.part(6,23,[(.07,'D5',2.44,25)])
 return m
if __name__=='__main__':
 x=landings()
 x.write()
 if '--play'in sys.argv:
  from chamber_play import print_take
  print_take(x,'--stems'in sys.argv)
