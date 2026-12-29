"""Flagstones, a walk in three. 92 bars at 90, one bar every two seconds.
An independent through-composed companion to the two edits. 4413 frames,
with the last 125 ms of the release kept only in the standalone recording.
"""
from air import Air
import sys,math
def through():
 s=Air('Flagstones',3,90,92,1826015)
 s.cuts=[(1,'Oak'),(385,'The corridor'),(769,'South Quad'),(1153,'Changing direction'),
    (1537,'Under the arch'),(1921,'Sunlight'),(2305,'Petrie'),(2689,'Darwin'),
    (3073,'Engineering'),(3457,'Foster Court'),(3841,'Torrington Place'),(4225,'Lanterns')]
 # Chord, bass, fifth/second inversion, viola voice and upper common tone.
 book={
 'E':'Eb6/9 Eb2 Bb2 G3 F4','e':'Eb/G G2 Eb3 Bb3 Eb4','P':'Ebmaj9 Eb2 Bb2 D4 G4',
 'B':'Bb6 Bb2 F3 D4 G4','b':'Bb/D D3 F3 Bb3 F4','V':'Bb13 Bb2 F3 Ab3 D4',
 'v':'Bb7sus Bb2 F3 Ab3 Eb4','X':'Bb7b9 Bb2 F3 Ab3 Cb4',
 'C':'Cm9 C3 G3 Bb3 D4','c':'Cm7/Bb Bb2 Eb3 G3 C4','J':'C7/E E2 C3 Bb3 E4',
 'A':'Abmaj9 Ab2 Eb3 C4 G4','a':'Ab6/C C3 Eb3 Ab3 F4','M':'Abm6 Ab2 Eb3 Cb4 F4',
 'G':'Gm7 G2 D3 Bb3 F4','g':'G7/B B2 D3 G3 F4','K':'G7b9 G2 D3 B3 Ab4',
 'F':'Fm9 F2 C3 Ab3 Eb4','f':'Fm7/Ab Ab2 F3 C4 Eb4','Q':'F7/A A2 F3 C4 Eb4',
 'D':'Dbmaj9 Db3 Ab3 C4 F4','d':'Db/F F2 Db3 Ab3 Db4','Y':'Gbmaj7 Gb2 Db3 Bb3 F4',
 'T':'Eb7/G G2 Eb3 Bb3 Db4','N':'Bbm7 Bb2 F3 Ab3 Db4','R':'Eb/Bb Bb2 Eb3 G3 Eb4',
 'r':'Adim7 A2 Eb3 Gb3 C4','S':'Abmaj7/Eb Eb2 Ab2 C4 G4','U':'Abm6/Bb Bb2 F3 Cb4 Eb4'}
 groups=['EbCAGCFv','eFaBcgCV','PGeAFCQV','AEMRFaVB','FMdYNTrX','EbCeAFvB',
         'PGCAeJFB','CGcAfGKc','AbCGAaQV','eTADfBrv','PeCAeFUv','ESRE']
 harmony=sum((list(x)for x in groups),[])
 assert len(harmony)==s.length
 for k,tag in enumerate(harmony,1):
  symbol,a,b,c,d=book[tag].split();s.bars.append(symbol)
  i=(k-1)//8;r=(k-1)%8
  if k>=89:continue
  pulse=round(3.1*math.sin((k%8)*.64))+(3 if i in (3,5,8,10)else -2 if i in (0,4)else 0)
  # The alternation between two dotted quarters and three light pulses
  # keeps the step and the music moving against each other.
  def setline(desk,line,by=0):
   s.part(desk,k,[(t,p,n,l+by+pulse)for t,p,n,l in line])
  if i in (0,2,3,7,10):
   pattern=[
    [(.018,a,2.93,40),(.524,b,1.816,33),(.99,c,1.739,37),(1.54,d,1.252,29),(2.335,b,.727,30)],
    [(.023,a,2.561,42),(.213,c,1.627,33),(1.013,b,1.71,36),(2.016,d,.977,37),(2.518,c,.543,29)],
    [(.012,a,2.712,44),(.509,b,2.123,32),(1.027,c,1.686,39),(2.097,d,.998,37)],
    [(.021,a,2.833,40),(.51,b,1.722,35),(1.026,c+'/'+d,1.462,32)]][r%4]
   setline(1,pattern,-3 if i==7 else 1)
  elif i in (1,5,9):
   setline(2,[(.063,a,2.427,41),(.282,b,1.961,36),(.5,c,1.52,39),
     (1.48,d,1.208,41),(2.012,c,.837,36),(2.506,b,.736,32)] if r%2==0 else
    [(.056,a,2.316,43),(.5,b,1.479,36),(1.04,c,1.419,38),(2.02,d,.954,38)])
  elif i in (6,8):
   setline(9,[(.012,a,.61,52),(1.557,b,.456,47)]+([(2.547,a,.395,39)] if r in (2,6) else []))
   setline(10,[(.502,c,.345,44),(1.046,d,.483,46),(2.06,c,.402,47)]+([(2.518,d,.322,43)]if r%2 else []))
   if r%2==0:setline(2,[(.028,a,2.16,36),(.233,b,1.317,32),(1.53,d,1.36,38)])
  else:
   setline(1,[(.019,a,2.819,37),(.675,b,2.09,33),(1.523,c,1.39,30)])
   if r in (0,2,3,6):setline(2,[(1.84,c,.872,26),(2.026,d,1.557,31)])
  if i in (0,1,3,4,5,7,9,10) and k>3:
   setline(3,[(.014,a,2.962 if r%4!=3 else 2.64,41)],-3 if i in (1,4) else 1)
  if i in (1,2,3,4,7,9,10) or 4<=k<=8:
   setline(4,[(.027,c,2.917,35)],-2 if i in (2,7) else 1)
  if i in (3,5,8,10) or k in (23,24,61,62):
   setline(5,[(.012,d,2.97,34)],4 if 81<=k<87 else 0)
 # The right hand introduces the three notes of the short film. The
 # intervals contract in the passage and open into sixths on the street.
 def song(desk,at,lines,volume=48):
  for j,line in enumerate(lines):
   if line:
    end=s.phrase(desk,at+j,line,volume)
    assert end<3.101,(j,at,end)
 song(0,1,['K:.35 G5:1.05@.668 F5:.657:40@.51 Bb5:1.562:51@1.44',
   'G5:.97:41@.85 F5:1.17@1 Bb4:1.161:40@1.076',
   'Eb5:1.28@1.016 G4:.49:36 Bb4:1.423:43@1.35',
   'C5:1.917@1.714 Bb4:.753:40@.65 Ab4:.582:36',
   'D5:.902@.89 Bb4:.601:42 F4:1.408:41',
   'G4:1.531 C5:.48:41 G4:.913:38',
   'F4+Ab4:1.818@1.41 Eb5:1.432:47',
   'D5:1.315@1.122 C5:.45:42 Bb4:1.12:39'],47)
 song(7,9,['K:.273 G4:1.131 F4:.539 Eb4:1.015',
   'C4:1.447 Eb4:.601 F4:.866:43',
   'Ab4:1.137 G4:.406 F4:1.304:40','D4:1.131:41 K:.573 F4:.417 G4:.676',
   'Bb4:1.414 C5:.393 Eb5:1.134:47','D5:1.417 B4:.645 G4:.863:40',
   'Eb4:1.928:40 G4:.829','F4:2.073:41'],44)
 song(0,11,['K:1.424 C5+Eb5:1.574:42','D5:1.132:44 Bb4:.473:39 F4:1.349:34'])
 song(0,15,['K:.559 G4+D5:1.411 Bb4:.562:41 G4:.451:37','Ab4:1.161 F4:.757 D4:.927:40'],46)
 song(5,17,['G4:2.024 Bb4:.72','D5:1.428 C5:.466 Bb4:.834','G4:2.951',
    'K:.441 G4:1.217 Ab4:.607 C5:.663','Eb5:1.383 C5:.538 Ab4:.976',
    'G4:1.853 Eb4:.938','F4:1.469 G4:.517 C5:.88','Bb4:2.041:38'],39)
 song(0,19,['K:.812 Eb5:.823:44 D5:.48:39 Bb4:.814','G5:1.926:46@1.471 Eb5:1.342:41'])
 # Outdoor answer in long flute and close piano.
 song(8,25,['Eb5:1.87 G5:.978','F5:.417 G5:.563 Bb5:.996 G5:.83',
   'F5:1.467 Eb5:.487 Cb5:.962:40','Bb4:2.18:40',
   'K:.501 C5:1.578 Ab4:.733','Eb5:1.129 C5:.429 Ab4:1.313:39',
   'F5:.771 D5:.731 C5:.422 Bb4:.894','D5:2.163:39'],43)
 song(0,25,['C5+G5:1.753:45@1.592 Eb5:1.22:41','Bb4+F5:2.244:48',
   'Cb4+Ab4:1.947@1.494 Cb5:1.303:41','Bb4:1.49@1.1 G4:.533 Eb4:1.291:37',
   'K:1.155 Eb4+Ab4:1.603:39','F4+C5:1.344:42@1.05 Eb4:1.616:37',
   'Ab4+D5:1.816:43@1.52 C5:1.255:37','Bb4:2.176:38'],44)
 # Under the brick vault, let the footfalls through. The bassoon walks
 # chromatically into the low clarinet response.
 song(11,33,['F3:1.972 C4:.731','Cb4:1.415 Ab3:.562 F3:.91','Db3:1.822 F3:.952',
    'Gb3:2.534:36','K:1.197 Bb3:.723 Ab3:.879','G3:2.394:39',
    'Gb3:1.104 Eb3:.86 C3:.978','D3:1.731:33'],40)
 song(7,35,['K:.518 Db4:1.186 Eb4:.481 F4:.676','Gb4:1.958 F4:.929:37',
   'Db4:1.531 Bb3:1.103','Eb4:1.47 Db4:.462 Bb3:.96','C4:1.583 Gb4:1.173','F4:2.27:35'],40)
 song(0,41,['K:.105 Bb4+G5:1.356:53@.809 F5:.628:43@.512 Bb5:1.644:54@1.493',
   'G5:.952:49 F5:.928 Bb4:.986:40','C5+Eb5:1.248@.885 G4:.63 Bb4:1.36',
   'D5:1.371 Eb5:.51 G5:.992:51','G5:1.517 Eb5:.563 C5:.876:45',
   'Ab4:.61 Eb5:.883 F5:.422 Ab5:.82','C5+Eb5:1.108@.941 D5:.599 Bb4:1.237',
   'F4+Bb4:2.173:44'],49)
 for k,n in [(41,'G5'),(45,'Eb5'),(64,'G5'),(82,'G5'),(90,'G5')]:s.part(6,k,[(.09,n,2.216,26 if k!=41 else 30)])
 song(7,43,['Eb4:1.57 G4:.573 Bb4:.762','Bb4:.937 G4:.424 Eb4:1.377','C4:2.327:41',
   'K:.646 F4:1.326 Eb4:.942','C4:1.028 F4:.458 Ab4:.417 G4:.954','F4:1.822:38'],43)
 # The Petrie entrance. A light canon on three notes, placed against
 # pizzicato pairs. Piano and divisions of the first violin trade phrases.
 song(0,49,['K:.191 G5:.52 F5:.39 D5:1.23@.831 Bb4:.823',
   'D5:.722 Bb4:.312 K:.336 G4:.734@.507 Bb4:.824',
   'Eb5:1.112 G5:.453 Bb5:1.023@.833 G5:.469:43','Eb5:1.813:48 C5:.891:41',
   'G5:1.11 Eb5:.419 D5:.467 Bb4:.823','C5:.776 G4:.417 K:.35 Bb4:1.33',
   'Ab4:1.083 C5:.487 Eb5:.527 F5:.701','D5:1.012 Bb4:1.271:43'],48)
 song(5,51,['K:1.473 G4:.516 F4:.406 Eb4:.527','C4:1.537 Eb4:1.218',
    'G4:1.744 Bb4:.968','Bb4:1.418 G4:.78 E4:.633','F4:1.497 Ab4:.471 C5:.864','Bb4:2.313:36'],39)
 song(7,57,['G4:1.077 C5:.926 D5:.759','Bb4:1.946 G4:.748',
    'Eb4:.552 G4:.773 Bb4:1.389','C5:2.118:41 K:.293 Bb4:.467',
    'Ab4:1.08 F4:.698 Eb4:1.109','D4:1.828 G4:.833',
    'Ab4:1.233 G4:.521 D4:.956','Eb4:2.045:41'],47)
 song(0,57,['Eb4+Bb4:2.16:42','K:1.084 F4+D5:1.651:40','K:1.532 G4+Eb5:1.371',
    'G5:1.157 C5:.572 Bb4:1.201:39','','K:.525 Bb4:1.508 F4:.818:37',
    'G4+B4:1.63:45@1.14 D5:.703 F5:1.047','G5:2.22:50'],42)
 # A quicker exchange at the engineering frontage, with two high replies.
 song(8,65,['K:.19 C5:.787 Eb5:.466 G5:1.179@.923 Ab5:.53',
    'F5:.491 D5:.512 Bb4:1.296','C5:.562 Eb5:.442 G5:.491 C6:.929@.787 G5:.494',
    'D5:1.686:41 F5:.921','Eb5:.941 C5:.432 Ab4:1.445',
    'C5:1.41 Ab4:.546 F4:.821','A4:1.026 C5:.508 Eb5:.492 G5:.871',
    'F5:1.16 D5:.469 Bb4:.881:38'],43)
 song(0,67,['K:.55 C5:.45 Bb4:.941@.55 G4:1.334','Bb4:1.822 D5:.978',
    'C5+G5:1.623 Eb5:1.091:43','C5:1.217 F4:1.168','G4+Eb5:1.78@1.545 C5:.962',
    'Ab4+D5:1.232@.968 C5:.486 Bb4:1.277:40'],47)
 # A chorale for the final stretch. The inner suspension falls to D
 # before the piano takes the melody the last time.
 song(5,73,['G4:1.367 Bb4:.662 Eb5:.857','Db5:2.159 C5:.798','C5:.913 Bb4:.481 Ab4:1.496',
    'F4:2.853:36','Ab4:1.368 C5:.594 Eb5:.789','D5:1.437 C5:.494 Bb4:.866',
    'C5:1.821 A4:.954','Bb4:2.083:39'],41)
 song(12,73,['Eb4:2.796','Bb3:2.531:31','Ab3:2.86','Db4:2.643',
   'C4:2.776','F4:2.654:36','Eb4:2.687','Ab3:1.341 F3:1.094:28'],33)
 song(0,77,['K:.518 F4:1.053 C5:.403 Ab4:.951','D5:1.086 F5:.416 Bb4:1.147',
   'Gb4+C5:1.986@1.433 Eb5:1.327','Ab4+D5:1.538:45@1.1 C5:.498 F4:.948:38'],43)
 song(0,81,['K:.098 Bb4+G5:1.176@.827 F5:.59:45@.498 Bb5:1.522:56',
   'G5:.746 F5:.63 Eb5:.765 D5:.736','Eb5:1.187 C5:.475 Bb4:1.176:43',
   'G5:1.271 C5:.578 Ab4:.941','Bb4+Eb5:1.36@1.021 G4:.498 Bb4:1.266',
   'C5:1.537 Eb5:.476 F5:.819','Eb5:1.302 Cb5:.532 Ab4:.99',
   'F4+Bb4:1.241@.867 Ab4:.686 D5:1.282:43'],51)
 song(7,82,['Eb4:.644 F4:.613 G4:1.286','G4:1.429 Eb4:1.252',
   'C4:2.284:39','G4:1.036 F4:.523 Eb4:1.329','C4:1.783 Ab3:.889',
   'Cb4:2.486:38','Bb3:1.063 D4:1.368:36'],41)
 song(0,89,['G4+Eb5:1.652:48@1.221 F5:.582:40 Bb5:1.166:45',
    'G5:1.695:41@1.087 Eb5:.715 C5:1.094:38',
    'Bb4:1.152:42@.918 F4:.588:30 G4:1.605:36@1.42','Eb4+G4+Bb4+F5:2.769:35'],37)
 for k,b,c,d in [(89,'Eb2','Bb2','G3'),(90,'Eb2','Ab2','C4'),(91,'Bb2','F3','Eb4'),(92,'Eb2','Bb2','G3')]:
  s.part(1,k,[(.004,b,2.929,43 if k==89 else 38),(.116 if k==92 else .476,c,2.444,35),(.232 if k==92 else 1.032,d,1.946,32)])
  if k<92:s.part(3,k,[(.02,b,2.94 if k!=91 else 2.623,39-(k-89)*2)])
 s.part(2,90,[(1.416,'C4',1.19,31),(1.831,'Eb4',1.28,34),(2.289,'G4',1.61,29)])
 s.part(4,89,[(.04,'G3',2.831,36)]);s.part(4,90,[(.017,'Ab3',2.739,32)])
 s.part(4,91,[(.021,'G3',2.499,31)]);s.part(5,89,[(.137,'Eb4',3.941,34)])
 return s
if __name__=='__main__':
 m=through();m.write()
 if '--play'in sys.argv:
  import chamber_play as chamber
  chamber.print_take(m,'--stems'in sys.argv)
