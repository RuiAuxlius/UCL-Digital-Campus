"""Intermezzo | Between Lectures, the portrait score.

A second piece for the same players as Concertino. One turn of the quarter
note lasts 18 frames. At 24 fps eight groups of four bars last 96 seconds.
Write the editable score and SMF by default. --check verifies without writes.
--play also makes the final acoustic mix and a listening copy.
"""
import argparse
import collections
import hashlib
import json
import struct
from air import Air, D, key, gm, titles, instruments, mark, vlq, chunk
from concerto15 import (
    PIANO,LH,HARP,VC,VA,VN,BELL,CL,FL,VCP,VNP,BN,HN,CYM,
    FPS,RATE,DIV,PAN,bar,melody,strings)

NAME='Intermezzo'
N=32
SECTIONS=(
    'Main Quad in the rain | the Portico',
    'Ramsay Hall, the Cruciform and Gower Street',
    'Under the dome | Main Library',
    'Physics and mathematics | the refectory and the garden',
    'South Gate and Darwin | Science Library and the workshop',
    'Gordon Square, IOE and the Student Centre',
    'UCL East | Gaia',
    'Bloomsbury Theatre | the pit and the evening dome')
CHANGES=(
    ('D6/9','Aadd9/C#','Bm11','A13sus - A7'),
    ('Dmaj7/F#','G6/9','C#m7b5/E','F#7b9/A#'),
    ('Bm9','F#m7/A','Gmaj7 - Gm6/Bb','A7sus - A7'),
    ('D6/9','E9/G#','A13sus','D7b9'),
    ('Gm9','Ebmaj9','Cm9','F13'),
    ('Bbmaj9','Fadd9/A','Gm9','E7sus/B - E7'),
    ('A6/9','F#m11','Gmaj9#11','Bm7 - A13'),
    ('D6/9','Gmaj9/B','Em9 - A7','D6/9'))
SIGNATURES=((1,2,0,'D'),(9,2,1,'Bm'),(13,2,0,'D'),(17,-2,1,'Gm'),
            (21,-2,0,'Bb'),(25,3,0,'A'),(27,2,0,'D'))

def quad(m):
    # 00:00. Six keys, the first five familiar. A single drop in the
    # upper register starts things. The first bass is half a beat late.
    # The arc reaches F sharp, then falls into the first true downbeat.
    melody(m,PIANO,1,"""
      .179:A4:.697:58 .684:D5:.849:67 1.439:C#5:.652:46 1.976:A4:.798:54 2.548:E5:1.036:65 3.392:F#5:.805:56
      .084:A4+E5:1.514:57 1.118:C#5:.924:49 1.828:B4:1.123:46 2.664:F#4:.842:40 3.259:A4:.93:46
      .035:F#4+B4:.854:55 .64:D5:1.232:59 1.507:F#5:1.188:62 2.344:A5:.886:66 3.019:F#5:.632:53 3.606:E5:.821:46
      .089:G4+B4:1.146:49 1.166:D5:1.013:55 2.159:C#5:1.19:47 3.09:A4:.962:41
    """)
    melody(m,LH,1,"""
      .513:D2:3.272:49 .922:A2:2.273:38 1.266:F#3:2.032:44 2.343:B3:1.492:39 3.137:E4:1.018:35
      .043:C#2:3.127:45 .363:A2:2.861:37 .95:E3:1.837:36 1.558:B3:1.498:40 2.339:E4:1.046:37 3.24:E3:.789:32
      .024:B2:2.934:47 .678:F#3:2.126:41 1.275:A3:1.891:38 2.08:E4:1.531:37 3.06:F#3:.934:35
      .057:A2:3.313:43 .484:E3:1.892:36 1.228:G3:1.46:37 2.284:C#4:1.489:38 2.911:E4:1.316:33
    """)
    bar(m,VC,1,'.799:D3:3.121:39')
    strings(m,2,VC,'C#3 B2 A2',[42,48,40])
    bar(m,VA,1,'1.516:F#3:2.219:33')
    strings(m,2,VA,'A3 B3 D4,C#4',[34,39,36])
    melody(m,VN,2,"""
      .347:E4:1.427:37 1.892:A4:1.998:40
      .072:B4:1.539:43 1.685:D5:2.198:45
      .039:A4:1.536:36 1.732:F#4:1.194:33 3.041:E4:.809:31
    """)
    melody(m,HN,2,"""
      .084:E3:1.427:35 1.767:A3:1.798:37
      .071:B3:1.544:43 1.775:F#3:1.333:35
    """)
    bar(m,HARP,1,'1.426:A3:2.129:34 1.956:D4:1.975:33 2.554:A4:1.538:36')
    bar(m,HARP,3,'.087:B3:2.037:40 .442:D4:1.937:36 1.28:A4:1.527:35 1.828:D5:1.284:40 2.523:F#5:1.26:34')
    bar(m,HARP,4,'2.105:E3:1.889:39 2.486:A3:1.58:35 2.913:E4:1.227:33 3.318:A4:.994:31')
    bar(m,BELL,3,'2.402:A5:1.776:27')
    bar(m,CL,4,'1.445:B3:.507:32 2.077:C#4:.757:38 2.936:E4:.937:41')

def gower(m):
    # 00:12. A small procession. The low pizzicati group the bar in
    # uneven steps. The pianist yields the tune to the clarinet for a
    # measure, then finishes it under the reed in contrary motion.
    melody(m,VCP,5,"""
      .011:F#2:.691:57 1.602:A2:.433:44 2.281:C#3:.62:48 3.204:F#2:.549:43
      .018:G2:.856:58 1.021:D3:.489:45 2.084:B2:.696:51 3.191:A2:.395:39
      .01:E2:.769:53 1.56:B2:.526:43 2.655:G2:.638:49
      .025:A#2:.89:53 1.121:C#3:.526:43 2.117:F#3:.451:47 3.289:A#2:.374:41
    """)
    melody(m,VNP,5,"""
      .571:A3:.373:39 1.048:C#4:.324:45 2.594:A3:.296:41 3.583:E4:.337:43
      .529:B3:.359:41 1.596:D4:.383:46 2.619:B3:.34:38 3.068:A3:.37:42
      .552:G3:.328:37 1.093:B3:.349:43 2.076:C#4:.337:45 3.095:B3:.361:42
      .667:A#3:.251:38 1.554:C#4:.358:44 2.669:E4:.304:37
    """)
    melody(m,CL,5,"""
      .053:F#4:.657:46 .806:A4:.639:41 1.585:D5:.825:51 2.515:C#5:.484:40 3.097:A4:.814:44
      .021:B4:1.142:48 1.237:A4:.494:35 1.856:G4:.627:42 2.655:D4:1.129:39
      .014:E4:1.144:39 1.266:G4:.738:42 2.167:B4:.677:45 3.042:C#5:.782:47
      .063:C#5:.801:44 1.044:A#4:.907:41 2.14:F#4:1.332:37
    """)
    melody(m,BN,5,"""
      .088:D3:1.116:38 1.393:F#3:.757:34 2.292:A3:1.262:39
      .029:B3:1.218:43 1.336:G3:.584:38 2.046:D3:1.44:35
      .068:E3:1.339:40 1.706:B3:.738:34 2.585:G3:1.168:41
      .037:F#3:1.237:42 1.442:E3:1.171:36 2.717:C#3:1.094:34
    """)
    melody(m,PIANO,5,"""
      .008:A4+D5:1.064:56 2.632:F#4+A4:.872:43
      .073:D4+G4:.918:46 1.677:B4:.745:49 2.538:A4:.608:40 3.048:G4:1.082:45
      .029:E4+B4:1.226:53 1.295:G4:.764:43 2.153:E4:.872:46 3.051:C#4:.822:37
      .141:C#4+G4:1.063:47 1.675:C#5:.839:47 2.678:A#4:1.326:44
    """)
    melody(m,LH,5,"""
      .598:D3+A3:.679:38 2.113:F#3+C#4:.589:41
      .032:G2:1.327:43 .689:D3+B3:.717:37 2.221:G3+B3:.648:34
      .59:G3+B3:.754:38 2.631:E3+G3:.827:37
      .035:A#2:1.659:41 .68:F#3:1.123:34 1.758:A#3:1.116:36 2.706:E4:1.216:32
    """)
    bar(m,HARP,7,'2.204:B3:1.766:34 2.551:E4:1.137:29 3.029:G4:.97:27')
    bar(m,VA,8,'.048:A#3:3.596:34')
    bar(m,VC,8,'2.107:F#2:1.747:37')


def library(m):
    # 00:24. The contour migrates a third lower. An empty beat in the
    # piano lets the viola answer across the gallery. Warmth leaks out
    # of G major through a B flat in the bass, halfway through bar 11.
    melody(m,VA,9,"""
      .024:F#3:.927:40 1.027:B3:1.054:44 2.194:A3:.664:36 2.94:F#3:.894:38
      .085:C#4:1.817:44 2.056:A3:1.11:37 3.309:F#3:.551:31
      .041:G3:1.798:37 2.127:D4:1.632:34
      .075:D4:1.876:32 2.089:C#4:1.438:31
    """)
    strings(m,9,VC,'B2 A2 G2,Bb2 A2',[38,35,36,34])
    melody(m,HARP,9,"""
      .187:B2:2.893:41 .583:F#3:2.168:34 1.022:D4:1.896:36 2.247:F#4:1.533:29
      1.605:C#3:2.171:35 1.909:A3:1.427:30 2.337:C#4:1.113:31
      .08:G2:1.924:37 .462:D3:1.559:30 .853:B3:1.111:33 2.066:Bb2:1.629:34 2.556:E4:1.469:28
      .072:A2:2.687:34 .664:E3:1.667:29 1.183:G3:1.748:27
    """)
    melody(m,PIANO,9,"""
      .064:B4+D5:2.267:52 2.328:A4:.775:44 3.07:F#4:1.279:40
      .194:A4+C#5:1.923:45 2.166:E5:1.126:48 3.032:C#5:1.265:39
      .048:F#4+B4:1.722:45 2.18:G4+Bb4:1.323:42 3.067:E5:1.016:44
      .086:D5:1.413:44 2.024:C#5:.989:39 2.967:A4:1.149:38
    """)
    bar(m,LH,10,'.103:A2:3.32:41 .453:E3:2.021:31 1.065:A3:1.903:34')
    bar(m,LH,12,'1.463:G3:1.166:33 2.398:C#4:1.29:30')
    bar(m,CL,11,'1.11:D4:.617:34 2.142:G4:.796:38 3.055:E4:.694:32')
    bar(m,CL,12,'.046:D4:1.174:34 1.426:B3:.57:30 2.051:A3:1.762:33')
    bar(m,BELL,9,'.152:D6:2.354:21')
    bar(m,FL,10,'2.223:E5:1.359:33')
    bar(m,FL,11,'.031:D5:1.634:36 2.202:Bb4:1.228:32')

def garden(m):
    # 00:36. Two bars divided 3+3+2. The pianist interrupts the
    # arithmetic with a deliberately late, singing pickup into the
    # third bar. The first D7 carries the film towards the South Gate.
    bar(m,VCP,13,'.032:D2:.858:58 1.554:A2:.467:49 3.05:D3:.521:53')
    bar(m,VCP,14,'.016:G#2:.751:52 1.533:E3:.497:47 2.534:B2:.473:42 3.137:G#2:.619:46')
    bar(m,VNP,13,'.541:A3:.312:41 1.059:D4:.378:46 2.037:F#4:.317:41 2.608:E4:.403:44 3.607:A3:.367:38')
    bar(m,VNP,14,'.496:B3:.337:39 1.042:D4:.416:43 2.034:E4:.291:37 2.739:B3:.393:42 3.618:D4:.274:39')
    bar(m,BN,13,'.025:D3:1.418:41 1.577:F#3:.709:35 2.538:A3:1.231:38')
    bar(m,BN,14,'.072:B3:.946:39 1.115:G#3:.694:35 2.031:E3:1.698:39')
    melody(m,CL,13,"""
      .045:F#4:.727:42 .873:A4:.572:36 1.559:D5:.802:48 2.435:B4:.588:37 3.147:A4:.789:41
      .063:G#4:.923:41 1.111:F#4:.654:36 1.862:E4:.592:38 2.673:B3:.756:32
      .042:E4:1.371:38 1.775:G4:.827:39 2.849:E4:.817:36
      .029:F#4:1.261:40 1.573:C4:.797:32 2.527:A3:1.097:35
    """)
    melody(m,PIANO,13,"""
      .079:F#4+A4:1.09:54 1.59:E4+B4:.767:44 2.543:D5:1.114:52
      .043:G#4+B4:1.346:53 1.281:D5:.912:49 2.202:B4:.717:39 2.938:E5:.567:49 3.594:F#5:.537:55
      .091:A4+E5:1.678:58 1.315:D5:1.093:49 2.307:B4:.897:47 2.92:A4:1.063:43
      .134:F#4+C5:1.584:53 1.675:A4:.809:47 2.259:F#4:.892:41 3.089:Eb4:.996:40
    """)
    bar(m,LH,13,'.611:F#3+B3:.639:40 2.186:A3+D4:.763:37')
    bar(m,LH,14,'.013:G#2:2.198:43 .704:E3:1.479:35 1.302:B3:1.058:32 2.521:D4:1.169:35')
    bar(m,LH,15,'.026:A2:3.414:48 .547:E3:2.355:37 .979:G3:2.051:42 1.527:D4:1.311:36 2.661:B3:1.352:33')
    bar(m,LH,16,'.011:D2:3.272:47 .427:A2:2.848:39 1.076:F#3:2.041:41 1.685:C4:1.69:32 2.891:A3:1.152:34')
    strings(m,15,VC,'A2 D2',[43,44])
    strings(m,15,VA,'B3 C4',[37,36])
    strings(m,15,VN,'A4 F#4',[37,38])
    bar(m,HARP,15,'1.671:E3:1.933:37 2.012:B3:1.663:35 2.515:E4:1.28:31 2.947:A4:1.409:28')
    bar(m,HARP,16,'.055:D3:2.619:39 .49:A3:2.364:32 1.057:C4:1.717:33 2.103:F#4:1.617:30')
    bar(m,FL,15,'.177:A4:.917:36 1.263:B4:.533:34 1.907:D5:.962:39 2.97:E5:.786:36')
    bar(m,FL,16,'.032:F#5:1.379:42 1.573:D5:.831:34 2.607:C5:1.112:33')


def south(m):
    # 00:48. Lowered seventh in the five-note turn. The beat survives
    # in the gaps. A very short exchange among the bassoon, plucked
    # strings, piano and one quiet metal note brings the workshop to life.
    melody(m,PIANO,17,"""
      .148:D4:.821:45 .766:G4:1.224:53 1.797:F4:.711:41 2.361:D4:.787:44 3.012:A4:1.181:51
      .068:G4+Bb4:1.628:48 1.478:F4:.953:38 2.23:D4:1.509:36
      .041:Eb4+G4:1.069:46 1.239:C5:.847:51 2.098:Bb4:.926:44 2.824:G4:.877:40 3.429:D5:.753:50
      .053:A4+Eb5:1.211:54 1.177:D5:.84:49 2.045:C5:1.27:48 3.248:A4:.929:43
    """)
    bar(m,LH,17,'.217:G2:3.224:43 .609:D3:2.378:37 1.288:Bb3:1.92:35 2.713:D3:1.013:32')
    bar(m,LH,18,'.019:Eb2:3.262:43 .589:Bb2:2.738:35 1.096:G3:1.831:38 2.316:Bb3:1.394:33')
    bar(m,LH,19,'.037:C3:1.329:46 .691:G3:1.116:36 1.847:Bb3:.898:39 2.746:G3:.957:35')
    bar(m,LH,20,'.016:F2:1.852:45 .693:C3+A3:.675:38 2.27:Eb3+A3:.801:36 3.393:C4:.883:29')
    bar(m,VC,17,'2.047:G2:1.725:32')
    bar(m,VC,18,'.064:Eb2:3.617:39')
    bar(m,VA,18,'.158:G3:3.044:34')
    bar(m,BN,18,'.084:Bb3:1.293:35 1.603:G3:1.081:37 2.829:Eb3:.868:32')
    bar(m,BN,19,'.081:C3:.807:40 1.163:Eb3:.637:33 2.048:G3:.617:39 2.906:Bb3:.898:40')
    bar(m,BN,20,'.083:A3:.854:42 1.194:F3:1.038:39 2.329:C3:1.474:38')
    bar(m,VCP,19,'.047:C3:.733:53 1.103:G3:.437:43 2.501:C3:.603:45')
    bar(m,VCP,20,'.009:F2:.648:54 1.516:C3:.508:47 2.513:A2:.514:44 3.038:F2:.537:48')
    bar(m,VNP,19,'.536:Bb3:.348:43 1.602:D4:.328:39 2.136:Eb4:.308:43 3.123:Bb3:.286:38')
    bar(m,VNP,20,'.508:A3:.379:39 1.058:C4:.391:45 2.035:D4:.346:42 2.641:A3:.243:33 3.536:C4:.307:39')
    bar(m,HARP,18,'1.677:Bb3:1.567:35 2.14:F4:1.347:34 2.68:G4:1.186:32 3.188:Bb4:.911:30')
    bar(m,HARP,19,'.531:G3:1.631:37 1.316:C4:1.127:31 2.027:G4:1.254:39 3.032:Bb4:1.146:32')
    bar(m,CL,20,'1.321:F4:.638:37 2.157:A4:.753:43 3.114:C5:.749:46')
    bar(m,BELL,19,'3.452:D6:1.436:25')

def square(m):
    # 01:00. A cantabile in two voices across the square. The third bar
    # leaves the IOE's string line under the rising staircase of the
    # Student Centre. G natural changes to G sharp on the landing.
    strings(m,21,VC,'Bb2 A2 G2 B2,E2',[44,42,48,50])
    strings(m,21,VA,'D4 C4 Bb3 A3,G#3',[39,38,42,41])
    melody(m,VN,21,"""
      .038:F4:.776:43 .958:Bb4:1.138:47 2.231:A4:.718:38 3.151:F4:.743:41
      .062:C5:1.453:49 1.719:A4:.938:39 2.861:G4:1.066:37
      .032:G4:1.027:42 1.195:Bb4:1.226:47 2.634:D5:1.154:49
      .051:E5:1.493:44 1.823:B4:1.768:40
    """)
    melody(m,CL,21,"""
      .081:D5:1.086:46 1.267:C5:.643:37 2.08:F4:.597:43 2.816:D4:.913:36
      .074:F4:1.41:39 1.677:G4:.793:35 2.568:A4:1.174:40
      .024:Bb4:1.411:44 1.599:G4:.936:41 2.702:F4:.949:36
      .068:E4:1.109:36 1.272:D4:.867:32 2.343:B3:1.115:37
    """)
    melody(m,PIANO,21,"""
      .071:Bb4+D5:1.251:58 1.451:F5:.939:59 2.143:D5:.907:51 3.042:C5:1.079:47
      .031:F4+A4:1.227:51 1.331:C5:1.218:55 2.706:G4:1.163:44
      .062:D5:1.118:58 .724:F5:.839:53 1.636:G5:1.192:62 2.755:Bb5:.713:57 3.346:G5:.633:46
      .012:E5+A5:1.245:57 1.387:F#5:.817:49 2.073:E5:.912:54 2.901:B4:1.061:42
    """)
    bar(m,LH,21,'.074:Bb2:3.042:45 .544:F3:1.976:36 .971:Bb3:1.616:37 2.194:D4:1.426:33')
    bar(m,LH,22,'.031:A2:3.261:45 .592:F3:2.231:38 1.389:C4:1.644:37 2.679:A3:1.248:34')
    bar(m,HN,21,'.132:F3:2.093:35 2.44:Bb3:1.265:37')
    bar(m,HN,22,'.039:A3:2.317:36')
    bar(m,HARP,22,'.674:C3:1.622:36 1.128:A3:1.541:29 1.592:F4:1.694:34 2.136:C5:1.081:27')
    bar(m,LH,23,'.013:G2:2.651:51 .347:D3:1.714:39 .69:Bb3:.947:41 1.025:D4:.96:44 1.357:F4:.906:39 1.693:D4:.81:36 2.061:Bb3:1.237:42 2.366:D3:.992:38 2.707:Bb3:.858:35 3.034:D4:.943:39')
    bar(m,VNP,23,'.756:Bb3:.272:40 1.72:D4:.351:43 2.701:F4:.294:37')
    bar(m,LH,24,'.08:B2:1.553:43 .521:E3:1.109:33 2.024:E2:1.834:45 2.556:B2:1.41:39 3.11:G#3:1.012:35')
    bar(m,HARP,24,'.01:E3:2.663:46 .342:B3:1.878:36 .697:E4:1.089:42 1.03:A4:1.033:39 1.354:B4:1.079:40 1.699:E4:.86:37 2.063:G#4:1.133:43 2.372:E4:1.082:36 2.707:B3:1.04:31 3.019:E4:.982:38 3.352:G#4:1.17:34 3.664:B4:1.141:38')
    bar(m,FL,24,'.113:A4:.979:36 1.392:B4:.72:38 2.308:E5:.772:42 3.181:G#5:.707:40')


def east(m):
    # 01:12. Five notes a fifth higher, played across a different accent.
    # The arpeggio continues across bar lines like a turning sphere.
    # Flute and violin arc down on opposite sides of the horn.
    strings(m,25,VC,'A2 F#2 G2 B2,A2',[48,45,53,52])
    strings(m,25,VA,'C#4 B3 D4 B3,C#4',[41,36,44,38])
    melody(m,PIANO,25,"""
      .086:E5:.831:57 .738:A5:.814:66 1.448:G#5:.821:47 2.036:E5:1.043:56 2.761:B5:1.296:64
      .094:C#5+A5:1.645:56 1.676:F#5:1.018:48 2.556:E5:1.374:47
      .067:B4+D5:1.171:59 .967:F#5:.9:56 1.857:A5:1.487:65 3.069:F#5:.856:52
      .056:F#4+B4:.931:51 .884:D5:1.141:54 2.236:C#5:1.036:49 3.197:E5:.865:47
    """)
    melody(m,VN,25,"""
      .078:A4:1.499:45 1.717:C#5:2.09:48
      .056:E5:1.378:46 1.588:C#5:.933:38 2.678:A4:1.218:40
      .042:B4:1.241:47 1.413:D5:1.418:52 3.011:F#5:.909:48
      .041:F#5:1.219:49 1.433:D5:.733:41 2.251:E5:1.511:46
    """)
    melody(m,FL,25,"""
      .338:C#5:1.298:38 1.782:B4:.817:36 2.818:A4:.926:34
      .041:C#5:1.531:39 1.785:E5:.917:43 2.78:F#5:1.051:45
      .064:F#5:1.177:41 1.463:D5:1.241:38 2.781:B4:1.037:36
      .138:D5:1.329:40 1.57:B4:.632:33 2.344:A4:1.291:34
    """)
    melody(m,HARP,25,"""
      .035:A3:2.207:41 .524:C#4:1.629:34 1.064:E4:1.667:36 1.576:B4:1.688:42 2.064:A4:1.335:35 2.586:E4:1.338:31 3.087:C#4:1.115:37 3.568:A3:1.227:32
      .051:F#3:2.386:42 .585:A3:1.778:33 1.086:C#4:1.793:35 1.631:E4:1.471:30 2.107:B4:1.551:38 2.626:C#5:1.401:33 3.146:E5:1.094:31
      .079:G3:2.313:45 .441:B3:2.238:35 .868:D4:1.739:39 1.359:A4:1.762:36 1.873:B4:1.614:41 2.369:C#5:1.131:33 2.912:F#5:1.278:36
      .021:B2:1.957:43 .566:F#3:1.416:34 1.008:A3:1.038:36 1.426:D4:.751:32 2.015:A2:1.753:44 2.36:E3:1.518:38 2.729:G3:1.233:37 3.03:C#4:1.293:39 3.35:E4:1.198:42 3.668:A4:1.114:45
    """)
    bar(m,LH,25,'.053:A2:3.415:46 .781:E3:2.664:37 1.526:B3:1.846:36')
    bar(m,LH,26,'.089:F#2:3.069:42 .538:C#3:2.163:36 1.334:A3:1.623:34')
    bar(m,LH,27,'.031:G2:3.278:48 .514:D3:2.238:39 1.395:B3:1.807:38 2.631:F#4:1.183:34')
    bar(m,BELL,25,'.785:A5:1.023:22')
    bar(m,HN,27,'.047:D3:1.723:40 2.072:G3:1.681:44')
    bar(m,HN,28,'.113:F#3:1.75:40 2.105:E3:1.676:43')
    # The soft mallets rise to the theatre cut, then subside.
    bar(m,CYM,27,'3.558:G3:5.778:23')

def theatre(m):
    # 01:24. The entrance chord. At 01:27 the piano in the pit
    # carries the six-note refrain over a sustained G major ninth.
    # Winds bow out during the cadence. Leave the final 2.8 seconds
    # entirely clear of new attacks, including incidental percussion.
    melody(m,PIANO,29,"""
      .033:F#4+A4+D5:1.437:65 1.158:F#5:.856:62 1.857:A5:1.101:69 2.634:F#5:.917:56 3.269:E5:.739:48
      .012:A4:.711:57 .494:D5:.852:67 1.179:C#5:.682:47 1.783:A4:.847:52 2.348:E5:.826:61 3.016:F#5:1.011:58
      .082:B4+E5:1.09:53 .982:D5:.837:46 1.996:G4+C#5:.986:43 3.026:A4:.908:36
      .047:F#4+A4+D5:2.173:47
    """)
    melody(m,LH,29,"""
      .032:D2:3.617:51 .48:A2:2.374:42 1.007:F#3:1.876:44 1.535:B3:1.463:41 2.042:E4:1.379:36 2.526:B3:1.278:35 3.152:A2:.847:36
      .014:B2:3.236:47 .629:G3:2.306:36 1.184:B3:1.667:39 1.759:D4:1.537:37 2.727:G3:1.032:32
      .057:E2:1.91:44 .603:B2:1.206:34 1.036:G3:1.017:32 2.004:A2:1.883:42 2.624:E3:1.189:34 3.096:C#4:1.322:31
      .025:D2:2.429:43 .129:A2:2.313:33
    """)
    strings(m,29,VC,'D2 B2 E2,A2',[59,47,40])
    strings(m,29,VA,'F#3,A3 D4 B3,G3',[47,39,33])
    bar(m,VC,32,'.031:D3:1.967:31')
    bar(m,VA,32,'.069:A3:1.846:28')
    bar(m,VN,29,'.02:A4:1.108:52 1.241:D5:1.126:56 2.486:F#5:1.347:49')
    bar(m,VN,30,'.054:B4:2.329:38 2.627:A4:1.161:34')
    bar(m,VN,31,'.062:G4:1.782:33 2.074:E4:1.393:30')
    bar(m,HN,29,'.061:D3:1.521:51 1.743:F#3:1.048:45 2.965:A3:.817:42')
    bar(m,HN,30,'.047:G3:1.796:34')
    bar(m,CL,29,'.047:D5:1.27:51 1.497:A4:.789:44 2.361:F#4:1.33:41')
    bar(m,CL,31,'.122:B3:1.191:33 1.526:D4:.574:30 2.239:C#4:1.12:31')
    bar(m,FL,29,'.045:F#5:1.126:49 1.353:E5:.621:39 2.132:D5:1.556:40')
    bar(m,HARP,29,'.069:D3:2.516:49 .356:A3:2.302:42 .739:D4:2.059:45 1.051:F#4:1.807:40 1.448:A4:1.549:38 1.817:D5:1.32:41')
    bar(m,HARP,31,'1.328:B3:1.116:31 2.196:E3:1.617:32 2.511:G3:1.162:28 2.78:C#4:1.043:30')
    bar(m,HARP,32,'.092:D3:1.817:32 .166:E4:1.966:26')
    bar(m,BELL,29,'.081:D6:1.701:27')

def intermezzo():
    m=Air(NAME,4,80,N,182618)
    m.bars=[h for scene in CHANGES for h in scene]
    m.cuts=[(i*12*FPS+1,title) for i,title in enumerate(SECTIONS)]
    for index,scene in enumerate((quad,gower,library,garden,south,square,east,theatre)):
        first=len(m.events)
        scene(m)
        assert all(index*16<=e['beat']<(index+1)*16 for e in m.events[first:])
    m.events.sort(key=lambda e:e['beat']+e['delay']/m.q)
    ringing={}
    for e in m.events:
        if e['part']>HARP:
            continue
        struck=(e['unit'],e['n'])
        a=ringing.get(struck)
        if a:
            gap=e['beat']-a['beat']+(e['delay']-a['delay']-.064)/m.q
            assert gap>.17,(e,a)
            a['dur']=round(min(a['dur'],gap),5)
        ringing[struck]=e
    return m


# Extra frame-accurate sync points in the last scene. Frames are numbered
# from 1. Beat and sampler clock stay independent of the human timing data.
SPOTS=(
    (84.,LH,'D2','Bloomsbury Theatre'),
    (87.,PIANO,'A4','Into the pit'),
    (89.25,PIANO,'F#5','Keyboard and music stands'),
    (91.5,PIANO,'G4','Twilight dome'),
    (93.,LH,'D2','Evening lights in the Quad'))

def spot_check(m):
    result=[]
    for t,part,note,caption in SPOTS:
        anchor=min((e['beat']*m.q+e['delay'] for e in m.events
                    if e['part']==part and e['name']==note),key=lambda x:abs(x-t))
        assert abs(t-anchor)<1/FPS,(t,caption,anchor)
        result.append(dict(title=caption,frame=round(t*FPS)+1,seconds=t,part=part,
                           note=note,written_attack_s=round(anchor,6)))
    return result


def midi(m):
    """Type 1. Concert pitch, tempo, changing key signatures, cue & chord text."""
    end=DIV*m.length*m.bar
    def track(rows):
        last=0
        buf=bytearray()
        for tick,cmd in sorted(rows):
            assert last<=tick<=end
            buf.extend(vlq(tick-last)+cmd)
            last=tick
        return chunk(b'MTrk',buf+vlq(end-last)+b'\xff\x2f\x00')
    conductor=[
        (0,mark(3,m.name+' | Between Lectures')),
        (0,b'\xff\x51\x03'+round(1e6*m.q).to_bytes(3,'big')),
        (0,b'\xff\x58\x04'+bytes((m.bar,2,24,8)))]
    for b,k,mode,_ in SIGNATURES:
        conductor.append(((b-1)*DIV*m.bar,b'\xff\x59\x02'+struct.pack('bB',k,mode)))
    for j,h in enumerate(m.bars):
        conductor.append((j*DIV*m.bar,mark(6,h)))
    for f,cue in m.cuts:
        conductor.append((round((f-1)*DIV/(FPS*m.q)),mark(7,cue)))
    for t,_,_,label in SPOTS[1:]:
        conductor.append((round(t*DIV/m.q),mark(1,label)))
    tracks=[track(conductor)]
    for i,name in enumerate(titles):
        ch=9 if i==CYM else i+(i>=9)
        rows=[(0,mark(3,name)),(0,bytes((176+ch,10,PAN[i])))]
        if ch!=9:
            rows.append((0,bytes((192+ch,gm[i]))))
        release={}
        for e in m.events:
            if e['part']!=i:
                continue
            n=e['n']
            tick=max(1,round((e['beat']+e['delay']/m.q)*DIV))
            if n in release:
                j=release[n]
                old,cmd=rows[j]
                rows[j]=(min(old,tick-1),cmd)
            rows.append((tick,bytes((144+ch,n,e['vel']))))
            release[n]=len(rows)
            rows.append((min(end-1,tick+round(DIV*e['dur'])),bytes((128+ch,n,0))))
        tracks.append(track(rows))
    return chunk(b'MThd',struct.pack('>HHH',1,len(tracks),DIV))+b''.join(tracks)

def readback(blob,m):
    """Walk the SMF data independently, including exact end ticks per track."""
    from io import BytesIO
    src=BytesIO(blob)
    assert src.read(8)==b'MThd\x00\x00\x00\x06'
    fmt,tracks,clock=struct.unpack('>HHH',src.read(6))
    assert (fmt,tracks,clock)==(1,1+len(titles),DIV)
    def number():
        x=0
        for _ in range(4):
            b=src.read(1)[0]
            x=(x<<7)+(b&127)
            if b<128:
                return x
        raise ValueError('invalid variable-length MIDI integer')
    cues=[]
    bars=[]
    keys=[]
    sync=[]
    for desk in range(-1,tracks-1):
        assert src.read(4)==b'MTrk'
        size=int.from_bytes(src.read(4),'big')
        limit=src.tell()+size
        held={}
        tick=0
        notes=[]
        while src.tell()<limit:
            tick+=number()
            op=src.read(1)[0]
            if op==255:
                tag=src.read(1)[0]
                x=src.read(number())
                if tag==47:
                    assert not held and tick==m.length*m.bar*clock and not x
                    break
                if tag==81:
                    assert tick==0 and int.from_bytes(x,'big')==750000
                if tag==1:
                    sync.append((tick,x.decode()))
                if tag==7:
                    cues.append((1+round(tick*m.q*FPS/clock),x.decode()))
                if tag==6:
                    bars.append((tick,x.decode()))
                if tag==89:
                    keys.append((tick,*struct.unpack('bB',x)))
            elif op//16==12:
                src.read(1)
            else:
                n,v=src.read(2)
                assert n<128 and v<128
                if op//16==9:
                    assert n not in held and v>0
                    held[n]=tick
                    notes.append((tick,n,v))
                elif op//16==8:
                    assert tick>held.pop(n)
                else:
                    assert op//16==11
        else:
            raise ValueError('missing end of track')
        assert src.tell()==limit
        assert notes==sorted((round((e['beat']+e['delay']/m.q)*clock),e['n'],e['vel'])
                             for e in m.events if e['part']==desk)
    assert not src.read()
    assert cues==m.cuts
    assert sync==[(round(t*clock/m.q),label) for t,_,_,label in SPOTS[1:]]
    assert bars==[(i*m.bar*clock,s) for i,s in enumerate(m.bars)]
    assert keys==[((b-1)*m.bar*clock,k,v) for b,k,v,_ in SIGNATURES]

def check(m):
    assert len(m.bars)==m.length==N and all(len(r)==4 for r in CHANGES)
    assert len(m.cuts)==8 and all(f==1+j*288 for j,(f,t) in enumerate(m.cuts))
    assert m.duration==96 and FPS*m.duration==2304 and RATE*m.duration==4_608_000
    assert len(titles)==len(instruments)==14
    assert [e['name'] for e in m.events if e['beat']<4 and e['part']==PIANO]==[
        'A4','D5','C#5','A4','E5','F#5']
    assert m.events[0]['beat']*m.q+m.events[0]['delay']>.115
    assert m.events[-1]['beat']*m.q+m.events[-1]['delay']<93.2
    samples=collections.defaultdict(dict)
    files=set()
    for name in ('instruments','chamber','pit_band'):
        for r in json.loads((D/(name+'.json')).read_text()):
            samples[r['unit']][r['root']]=r
    # The engine can access at most six seconds after the attack of
    # each take. Check durations, layer choices and concert transposition
    # against its metadata, without a numerical or audio dependency.
    stats=[]
    for i,desk in enumerate(titles):
        events=[e for e in m.events if e['part']==i]
        diffs=[]
        last=-1
        for e in events:
            n,v,u=e['n'],e['vel'],e['unit']
            at=e['beat']*m.q+e['delay']
            dur=e['dur']*m.q
            assert 0<=at<at+dur<=m.duration and 0<v<128 and n==key(e['name'])
            if i in (VC,VA,VN,CL,FL,BN,HN):
                assert at>=last-.11,(desk,at,last)
                last=at+dur
            if i<=LH:
                u='p1' if v<42 and n<78 else 'p2'
            r=samples[u][min(samples[u],key=lambda j:(abs(j-n),j>n))]
            path=D/'library/VSCO'/r['file']
            files.add(path)
            diffs.append(abs(r['root']-n))
            free=min(6.,r['duration']-r['attack']/r['rate'])*2**((r['tuned']-n)/12.)
            assert free>=dur+.26 and diffs[-1]<=3,(i,e,r)
        stats.append(dict(part=desk,events=len(events),max_semitones=max(diffs),
                          midi_range=[fn(e['n'] for e in events) for fn in (min,max)],
                          velocities=[fn(e['vel'] for e in events) for fn in (min,max)]))
    assert all(f.is_file() and f.stat().st_size>44 for f in files)
    return dict(distinct_takes=len(files),desks=stats,final_sync=spot_check(m))

def score(m,verify=False):
    audit=check(m)
    binary=midi(m)
    readback(binary,m)
    record=dict(name=m.name,bpm=m.bpm,meter=[m.bar,4],frames=m.duration*FPS,
                parts=titles,chords=m.bars,markers=m.cuts,events=m.events,
                key_changes=[(b,name) for b,_,_,name in SIGNATURES],
                fps=FPS,rate=RATE,samples=m.duration*RATE,seed=m.seed,
                ticks_per_beat=DIV,audit=audit,midi_sha256=hashlib.sha256(binary).hexdigest())
    raw=(json.dumps(record,indent=1,ensure_ascii=False)+'\n').encode('utf-8')
    for ext,data in [('.mid',binary),('.json',raw)]:
        p=D/(NAME+ext)
        if not verify:
            p.write_bytes(data)
        assert p.read_bytes()==data,p
    print(NAME,'•',len(m.events),'notes •',len(titles),'desks •',audit['distinct_takes'],
          'sample files •',m.duration,'s •',FPS*m.duration,'frames •',
          len(m.cuts),'cues • MIDI readback OK',flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    group=parser.add_mutually_exclusive_group()
    group.add_argument('--check',action='store_true',help='validate existing score and MIDI without writing')
    group.add_argument('--play',action='store_true',help='write the score, then render the full acoustic mix')
    options=parser.parse_args()
    performance=intermezzo()
    score(performance,verify=options.check)
    if options.play:
        from intermezzo_mix15 import print_take
        print_take(performance)

