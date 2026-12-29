"""The Weatherglass • 48 seconds for the measured fields around Wilkins.

Three small movements at 90 bpm. Six 4/4 bars each; at 24 fps, a quarter is
sixteen frames. The flute's held E becomes plucked eighths and then the
ninth in the closing chord. Concert pitches, velocities from 1 to 127.
"""
from air import Air
import sys

def write():
 m=Air('The Weatherglass',4,90,18,315284)
 m.cuts=[(1,'I     /    The first light'),(385,'II    /    Through the columns'),(769,'III   /    The stone keeps the day'),(1057,'Last reflection')]
 m.bars=['D6/9','A/C#','Gmaj9/B','Em9/G','Dmaj7/F#','A7sus4',
         'Em9','D/F#','G6/9','Bm7/A','Em9','A7sus4 · A7',
         'Bm9','Dmaj9/F#','Gmaj9','Gm6/Bb','D/A · A7','D6/9']
 # Light. Let the first notes of the upright float free of the bar line.
 melody=[
  'K:.72 B4:.72:44@.79 E5:1.21:55@1.35 D5:1.28:49',
  'K:.48 A4:1.76:42@1.91 B4:.55:40@.71 C#5:.78:47',
  'D5:1.91:52@2.28 F#5:.52:44@.69 E5:1.12:48',
  'K:.75 B4:.58:39@.73 D5:1.61:45',
  'F#4:.68:43@.75 A4:.68:49@.74 C#5:1.76:52',
  'D5:.82:51@1.01 E5:.82:47@.96 A4:1.24:43']
 for bar,line in enumerate(melody,1):m.phrase(0,bar,line)
 for bar,(bass,fifth,inner,ninth) in enumerate([
  ('D2','A2','F#3','E4'),('C#3','E3','A3','E4'),
  ('B2','F#3','G3','D4'),('G2','D3','B3','F#4'),
  ('F#2','A2','D3','A3'),('A2','E3','G3','D4')],1):
  t=.13 if bar==1 else .025
  m.part(1,bar,[(t,bass,3.38,41 if bar>1 else 37),(t+.065,fifth,2.6,35),(1.32,inner,2.32,36),(2.57,ninth,1.03,35)])
 # Two separated rings in the glass. No continuous bell ostinato.
 m.part(6,1,[(1.54,'E6',2.02,25)])
 m.part(6,3,[(.036,'D6',1.74,26)])
 m.phrase(4,2,'K:1.55 E4:2.41:28 D4:3.78:34 E4:3.45:31')
 m.phrase(3,3,'B2:3.68:29 G2:1.43:34 B2:2.39:32 A2:2.77:31 D3:.97:31 E3:2.96:33')
 m.phrase(8,3,'K:2.72 A5:1.15:30 G5:1.67:36 F#5:.61:32 E5:1.27:28')
 m.phrase(7,4,'K:3.04 B3:.94:26 D4:1.43:34 E4:.6:32 F#4:1.63:35 E4:1.94:33 D4:1.39:27')
 m.phrase(2,6,'K:2.51 A3:.79:39@.49 D4:1.12:42@.49 E4:1.27:45')
 # Wind. A 3+3+2 division moves between the two sides of the ensemble.
 for bar,(low,alto,high,answer,top) in enumerate([
   ('E2','B2','G3','D4','F#4'),('F#2','A2','D3','A3','E4'),
   ('G2','D3','B3','E4','A4'),('A2','F#3','B3','D4','F#4'),
   ('E2','B2','G3','D4','F#4'),('A2','E3','G3','C#4','E4')],7):
  v=(44,52,57,51,49,44)[bar-7]
  m.part(9,bar,[(0,low,.44,v+5),(1.51,alto,.39,v-3),(3,low,.47,v-5)])
  m.part(10,bar,[(.51,answer,.28,v-3),(2.03,top,.34,v-1),(3.51,answer,.3,v-8)])
  if bar!=10:
   m.part(2,bar,[(0,high,1.15,v-4),(.996,answer,.78,v+1),(1.49,top,1.,v+4),(2.55,answer,.68,v-6),(3.03,high,.7,v-3)])
  else:
   m.part(0,bar,[(0,'B4',.8,51),(.75,'F#5',.9,57),(1.5,'E5',1.19,51),(2.94,'D5',.64,44)])
 m.phrase(7,7,'K:.26 B4:.68:44@.744 E5:1.32:54@1.473 D5:1.2:49@1.51 A4:1.21:46@1.56 F#4:.41:39@.49 A4:.57:46@.66 D5:.91:49')
 m.phrase(8,8,'K:2.73 E5:.77:38@.785 F#5:.43:39 G5:1.27:47@1.52 A5:.37:41@.52 B5:1.37:47@1.46 A5:.49:41 F#5:1.37:39')
 m.phrase(7,9,'B3:1.45:36 D4:.67:43 E4:1.77:42 F#4:2.68:36')
 m.phrase(11,9,'K:.58 D3:.81:34@.91 E3:.72:35@.982 G3:1.26:41 F#3:1.17:36 D3:1.7:31')
 m.phrase(0,11,'D5:.6:48@.75 B4:.57:41@.75 E5:1.2:50@1.47 F#5:.35:44@.51 E5:.43:41 D5:1.3:47@1.5 C#5:1.48:42')
 m.phrase(8,11,'K:1.41 G5:1.38:37 F#5:.99:35 E5:2.09:31')
 m.part(1,12,[(.09,'A2/E3',3.05,43),(.53,'G3/D4',1.23,38),(2.085,'G3/C#4',1.69,43)])
 m.part(2,12,[(3.03,'C#5',.72,40),(3.535,'E5',.77,42)])
 # Thermal lag. Keep the horn underneath the strings as the wall holds heat.
 m.phrase(3,13,'B2:2.26:47@2.51 F#3:1.33:44 A3:2.42:49@2.52 F#3:1.38:43 G3:2.98:52 D3:.9:47 Bb2:3.91:42 A2:3.72:40 D3:3.3:32')
 m.phrase(4,13,'F#3:1.34:41@1.49 B3:2.43:46 C#4:1.29:47@1.54 A3:2.35:42 B3:3.69:47 Bb3:2.23:43@2.53 G3:1.39:37 F#3:1.78:41@2.05 E3:1.76:39 F#3:3.05:29')
 m.phrase(5,13,'K:.25 E5:1.04:36 D5:1.66:41 C#5:.82:34 A4:1.38:39@1.58 D5:2.33:43 F#5:2.23:46@2.53 E5:1.31:42 D5:3.81:41 A4:2.01:37 G4:1.91:35 A4:2.68:26')
 m.phrase(12,13,'D3:3.29:32@4 F#3:3.41:37@4 G3:3.41:39@4 D3:2.95:34')
 m.phrase(7,14,'K:1.43 D4:.69:34@.77 E4:1.57:36 B4:1.78:41 A4:1.99:39 G4:1.78:32 E4:1.69:33 D4:1.91:30 C#4:1.83:28')
 m.phrase(8,14,'K:3.22 A5:.57:31 B5:1.58:42 A5:.99:38 F#5:1.38:35 E5:1.48:32 D5:1.93:29')
 for bar,(root,top) in enumerate([('B2/F#3','A3/D4'),('F#2/A2','C#4/E4'),('G2/D3','A3/B3'),('Bb2/D3','G3/E4')],13):
  m.part(1,bar,[(.036,root,3.26,47),(.761,top,2.44,40)])
 m.part(0,13,[(.03,'B4',1.41,52),(1.48,'E5',1.15,53),(2.94,'D5',1.,48)])
 m.phrase(0,14,'A4:1.52:51@1.75 D5:1.94:49 K:1.04 B4:.98:42@1.29 A4:1.43:45')
 m.phrase(2,15,'K:.025 G3:1.05:43@.49 D4:1.41:48@.47 A4:1.31:45@.51 B4:1.57:44@.48 D5:1.27:44')
 m.part(0,16,[(.09,'D5',1.43,47),(1.62,'C5',.9,40),(2.65,'Bb4',1.02,43)])
 m.part(1,17,[(.017,'A2/D3',1.54,39),(2.001,'A2/G3',1.97,42)])
 m.part(0,17,[(.12,'A4',1.54,44),(2.045,'C#5',1.055,47),(3.04,'E5',.89,39)])
 m.part(2,17,[(3.511,'A4',2.07,35)])
 m.part(1,18,[(.012,'D2/A2/F#3',2.56,41)])
 m.part(0,18,[(.071,'D4/E4/B4',2.48,41),(.212,'D5',2.13,44)])
 m.part(6,18,[(.34,'A5',2.,19)])
 assert m.duration==48 and m.cuts[1][0]-1==6*4*16
 return m

if __name__=='__main__':
 m=write()
 m.write()
 if '--score-only' not in sys.argv:
  from chamber_play import print_take
  print_take(m,'--stems'in sys.argv)

