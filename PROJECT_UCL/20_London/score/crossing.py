"""Crossing. Five measures for a fifteen-second moving postcard.
A small answer to Refrain, with the two hinge sounds on different beats.
Each quarter note occupies eighteen frames in the portrait print.
"""
import sys
from air import Air
def five():
 m=Air('Crossing',4,80,5,121572)
 m.bars=['Eb6/9','Cm9','Abmaj9','Bb7sus4 / Bb7b9','Eb6/9']
 m.cuts=[(1,'Portico'),(55,'Oak hinge'),(145,'Cases'),(253,'Iron'),(343,'Loop')]
 # A rising sixth resolves down the scale in bar three. Stagger upper notes
 # of each chord to leave room for the short bright answer in the harp.
 m.part(0,1,[(.119,'G4/Bb4/G5',1.24,56),(.91,'F5',.742,45),(1.47,'Bb5',1.844,59),(2.545,'G5',.794,48)])
 m.part(0,2,[(.08,'G4/Eb5',1.543,49),(1.06,'D5',.625,47),(1.51,'Eb5',1.,54),(2.273,'G5',.989,54),(3.031,'Bb5',1.426,60)])
 m.part(0,3,[(.01,'Eb5/C6',1.825,60),(.991,'Bb5',.935,47),(1.514,'G5',1.56,51),(2.357,'Eb5',1.25,52),(3.019,'C5',1.56,46)])
 m.part(0,4,[(.009,'Bb4/Eb5',1.32,53),(.997,'F5',1.164,47),(2.041,'Cb5/D5',1.76,51)])
 m.part(0,5,[(.036,'G4/C5/Eb5',3.479,54),(.493,'F5',2.957,33)])
 for b,(z,tones) in enumerate([('Eb2','Bb2 G3 C4 G4'),('C3','G3 D4 Eb4 Bb4'),('Ab2','Eb3 C4 G4 Bb4'),
       ('Bb2','F3 Ab3 Eb4 D4'),('Eb2','Bb2 Eb3 G3 C4')],1):
  a,c,d,e=tones.split()
  m.part(3,b,[(.013,z,3.87,44 if b<5 else 39)])
  m.part(1,b,[(.035,z,2.6,46),(.487,a,1.73,39),(.982,c,1.64,42)])
  if b<5:
   m.part(2,b,[(.154,d,1.37,39),(.644,e,.94,43),(1.591,a,1.15,36),(2.117,c,1.63,42),(2.63,e,1.457,34)])
   m.part(9,b,[(.012,a,.731,49),(1.48,z,.481,45),(2.07,a,.48,52)])
   m.part(10,b,[(.514,d,.443,43),(1.547,c,.471,39),(2.537,e,.516,46),(3.027,d,.58,36)])
 m.part(4,1,[(.018,'G3',3.74,33)])
 m.part(4,2,[(.035,'Eb4',3.81,36)])
 m.part(4,3,[(.031,'C4',3.915,41)])
 m.part(4,4,[(.026,'Ab3',3.891,42)])
 m.part(4,5,[(.021,'G3',3.5,30)])
 m.part(5,3,[(.056,'G4',1.89,34),(2.012,'C5',1.913,37)])
 m.part(5,4,[(.012,'Bb4',1.948,37),(2.008,'Ab4',1.978,34)])
 m.part(5,5,[(.028,'G4',3.372,29)])
 m.part(6,3,[(1.495,'G5',1.74,28)])
 m.part(6,5,[(.083,'Eb5',2.595,26)])
 return m
if __name__=='__main__':
 score=five();score.write()
 if '--play'in sys.argv:
  from chamber_play import print_take
  print_take(score,'--stems'in sys.argv)
