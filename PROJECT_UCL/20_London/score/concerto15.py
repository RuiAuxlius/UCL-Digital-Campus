"""Concertino · Between Lectures. Score for the UCL campus film.

96 bars, 80 quarter notes per minute. 24 frames per second, integer pulse.
All pitches are at concert pitch. A chord book specifies five selected tones
in each bar. The actual sounding extensions also come from the solo parts.
Run without arguments for the editable score. --play prints the stereo master.
"""
from pathlib import Path
import argparse, json, math, struct, hashlib, collections
from air import Air, D, key, gm, titles, instruments, mark, vlq, chunk

PIANO, LH, HARP, VC, VA, VN, BELL, CL, FL, VCP, VNP, BN, HN, CYM = range(14)
NAME = 'Concertino'
FPS = 24
RATE = 48000
N = 96
SECTIONS = (
    'Rooftops and the Cruciform', 'The Portico', 'Reading under the dome',
    'Mathematics and physics', 'The tables and the garden', 'South Gate to Darwin',
    'Cases and moving parts', 'Gordon Square to Bedford Way', 'The Student Centre',
    'Waterworks River', 'After lectures', 'The orchestra and the return')
# 24 seconds per line. The second line below each group of symbols is the
# bass and inside voices for the accompaniment. Sheet dynamics live in the
# individual phrases. Shared notes in successive chords may be tied.
CHANGES = """
Bm11        B2  F#3 A3  C#4 D4
A6/C#       C#3 E3  A3  C#4 A3
Dadd9/A     A2  D3  F#3 D4  E4
Gmaj9       G2  D3  B3  D4  A3
Em9         E2  B2  G3  D4  B3
D/F#        D3  A3  D4  F#4 A4
Gm6/Bb      Bb2 D3  G3  D4  E4
A13sus      A2  E3  G3  D4  F#4

D6/9        D2  A2  F#3 B3  E4
Aadd9/C#    C#2 A2  E3  B3  A3
Bm9         B2  F#3 A3  C#4 D4
F#m7/A      A2  C#3 F#3 C#4 E4
Gmaj9       G2  D3  B3  D4  A4
D/F#        F#2 D3  A3  D4  F#4
Em11        E2  B2  G3  D4  A4
A13         A2  E3  G3  B3  C#4

Dmaj9/F#    F#2 D3  A3  C#4 E4
Gmaj7       G2  D3  B3  D4  F#4
Em9         E2  B2  G3  D4  F#4
F#7b9       F#2 C#3 A#3 E4  G4
Bm9         B2  F#3 A3  C#4 D4
Bm7/A       A2  F#3 B3  D4  F#4
Gmaj9       G2  D3  B3  D4  A4
F#7sus      F#2 C#3 E3  B3  E4

Bm9         B2  F#3 A3  C#4 D4
F#m7/A      A2  C#3 F#3 C#4 E4
Gmaj7       G2  D3  B3  D4  F#4
C#m7b5/E    E2  B2  G3  B3  C#4
F#7/A#      A#2 C#3 F#3 C#4 E4
Bm7/D       D3  F#3 A3  B3  F#4
E9/G#       G#2 E3  B3  D4  F#4
A13         A2  E3  G3  C#4 F#4

Dmaj9       D2  A2  F#3 C#4 E4
D7/C        C3  F#3 A3  C4  E4
Gmaj9/B     B2  D3  G3  D4  B4
Bm7         B2  F#3 A3  B3  D4
Em9         E2  B2  G3  D4  F#4
D/F#        F#2 D3  A3  D4  B3
Cmaj9       C3  E3  G3  B3  D4
D7b9        D2  A2  F#3 A3  Eb4

Gm9         G2  D3  Bb3 F4  A4
Ebmaj9      Eb2 Bb2 G3  D4  F4
Bbmaj7/D    D3  F3  Bb3 D4  F4
Cm9         C3  G3  Bb3 D4  Eb4
Am7b5/C     C3  Eb3 G3  A3  C4
D7b9        D2  A2  F#3 C4  Eb4
Gm9         G2  D3  G3  F4  Bb4
F9sus       F2  C3  G3  Bb3 Eb4

Bb6/9       Bb2 F3  Bb3 C4  D4
Gm9         G2  D3  Bb3 F4  A4
Cm9         C3  G3  Bb3 D4  Eb4
F13         F2  C3  A3  D4  Eb4
Ebmaj9      Eb2 Bb2 G3  D4  F4
D7/F#       F#2 D3  C3  A3  D4
Gm9         G2  D3  Bb3 F4  A4
A7#5        A2  F3  G3  C#4 F4

Dm9         D2  A2  F3  C4  E4
Cadd9/E     E2  C3  G3  C4  D4
Fmaj9       F2  C3  A3  E4  G4
Bb6/9       Bb2 F3  Bb3 C4  D4
Gm9         G2  D3  Bb3 F4  A4
Dm/A        A2  D3  A3  D4  F4
Gm6/Bb      Bb2 D3  G3  D4  E4
A7b9        A2  E3  G3  Bb3 C#4

Dadd9       D2  A2  F#3 D4  E4
E7/G#       G#2 E3  B3  D4  E4
F#m11       F#2 C#3 A3  B3  E4
Amaj7/E     E2  B2  G#3 C#4 E4
Bm9         B2  F#3 A3  C#4 F#4
F#m7/A      A2  C#3 F#3 C#4 E4
Gmaj9#11    G2  D3  B3  C#4 F#4
E9sus       E2  B2  E3  D4  F#4

A6/9        A2  E3  B3  C#4 F#4
Amaj9/C#    C#3 E3  G#3 B3  E4
Dmaj9       D2  A2  F#3 C#4 E4
E6/9        E2  B2  G#3 C#4 F#4
C#m9        C#3 E3  B3  D#4 G#4
F#m11       F#2 C#3 A3  B3  E4
B9sus       B2  F#3 A3  C#4 E4
E13         E2  B2  G#3 D4  F#4

Amaj9       A2  E3  G#3 B3  C#4
F#7b9       F#2 C#3 A#3 E4  G4
Bm9         B2  F#3 A3  C#4 D4
E13         E2  B2  G#3 D4  F#4
A6/C#       C#3 E3  A3  E4  F#4
Dmaj9       D2  A2  F#3 C#4 E4
Em9         E2  B2  G3  D4  F#4
A7b9        A2  E3  G3  Bb3 C#4

D6/9        D2  A2  F#3 B3  E4
A/C#        C#2 A2  E3  A3  E4
Bm11        B2  F#3 A3  C#4 E4
Gmaj9       G2  D3  B3  F#4 A4
Em9/G       G2  G3  B3  D4  E4
Gm6/A-A7    A2  D3  G3  Bb3 E4
D6/9        D2  A2  F#3 B3  E4
D6/9        D2  A2  F#3 B3  E4
"""
CHART = [None] + [s.split() for s in CHANGES.splitlines() if s.strip()]

def bar(m, part, n, line, gain=0):
    """Onset in quarters, pitch or chord, written length, velocity."""
    row=[]
    for item in line.split():
        where, note, length, v=item.split(':')
        t=float(where)
        assert 0. <= t < 4. and 1 <= n <= N,(part,n,where)
        row.append((t,note.replace('+','/'),float(length),int(v)+gain))
    m.part(part,n,row)

def melody(m,part,n,text):
    for j, phrase in enumerate(text.strip().splitlines()):
        if phrase.strip()!='-':
            bar(m,part,n+j,phrase)

def strings(m,n,part,notes,vel,art=3.90):
    """Hand-led notes. Split a bow at a comma. Rest with a dash."""
    for j, (group, strength) in enumerate(zip(notes.split(),vel,strict=True)):
        tones=group.split(',')
        for i,note in enumerate(tones):
            if note!='-':
                m.part(part,n+j,[(.015+4*i/len(tones),note,art/len(tones),strength-(i%2)*2)])

def lower(m,n,part,figure,intensity):
    # The digits address the five chosen tones in the harmony ledger.
    # The fingerprints are irregular on purpose. No metronomic accents
    # are added to the first note of a measure.
    tones=CHART[n][1:]
    m.part(part,n,[(t,'/'.join(tones[int(c)] for c in str(index)),duration,intensity+sh)
          for t,index,duration,sh in figure])

# Patterns for piano left hand or harp. A pianist plays the wider spans
# as a rolled figure, leaving the top fingers free for the melodic line.
FLOW = (
    ((.021,0,3.57,1),(.556,1,2.193,-5),(1.068,2,2.106,-1),(2.179,3,1.36,-3),(3.026,4,1.22,-6)),
    ((.018,0,2.91,2),(.21,1,2.52,-4),(.743,2,1.97,-1),(1.588,3,1.549,-2),(2.653,1,1.12,-5),(3.546,2,1.01,-4)),
    ((.005,0,3.18,3),(.495,1,2.41,-3),(1.019,2,2.141,1),(1.513,3,1.65,-5),(2.017,4,1.5,-1),(2.518,3,.898,-5),(3.054,1,1.03,-2)),
    ((.007,0,3.65,3),(.24,1,3.017,-3),(.442,2,2.712,-1),(1.493,3,2.226,-6),(3.238,2,.812,-5)),
    ((.009,0,3.18,2),(.681,1,1.976,-3),(1.02,2,1.937,-1),(2.042,3,1.07,0),(2.655,4,1.17,-2),(3.024,2,1.028,-3)),
    ((.028,0,3.77,2),(.169,1,3.162,-3),(.357,2,2.981,-2),(1.37,4,1.769,-1),(2.69,3,1.457,-5)))
def accompaniment(m,start,parts,figures,vel):
    for j,(part,idx,v) in enumerate(zip(parts,figures,vel,strict=True)):
        if part is not None:
            lower(m,start+j,part,FLOW[idx],v)

def morning(m):
    # 01 / 00:00.  A, D, C sharp, A, E. The roof line rises once,
    # falls back to A, then reaches past the top of the first leap.
    # Keep the first piano attack free. Left hand comes in one note later.
    bar(m,LH,1,'.568:B2:3.291:40 .822:F#3:2.769:33 1.078:A3:2.254:38 2.284:C#4:1.411:34')
    accompaniment(m,2,[LH,LH,LH,HARP,HARP,LH,None],[0,3,5,0,1,3,0],[36,40,36,38,35,37,0])
    melody(m,PIANO,1,"""
      .172:A4:1.138:54 .709:D5:1.093:60 1.516:C#5:.895:42 2.072:A4:1.021:46 2.786:E5:1.497:59
      .174:C#5:1.624:51 1.178:B4:1.276:46 1.768:F#4:1.53:39 2.767:E4+A4:1.969:43
      .071:F#4:.886:47 .757:A4:1.048:52 1.485:D5:2.148:54 3.179:B4:1.187:43
      .028:F#4+A4:2.019:47 1.628:G4:1.011:42 2.334:D4:1.513:36
      .197:B4:1.229:48 .795:E5:1.617:56 1.596:D5:.96:45 2.143:B4:1.098:47 2.835:F#5:1.419:53
      .107:D5:1.718:48 1.456:A4:1.582:42 2.383:F#4+D5:1.652:44
      .093:G4+Bb4:2.387:47 1.912:E5:1.296:48 2.782:D5:1.257:41
      .062:A4+D5:2.041:48 2.111:G4+C#5:1.63:45 3.369:E5:.719:39
    """)
    strings(m,3,VC,'A2 G2 E2 F#2 Bb2 A2',[33,36,38,41,47,49])
    strings(m,5,VA,'D4 A3 D4 D4,C#4',[32,35,37,39])
    melody(m,CL,4,"""
      2.138:B3:.644:34 2.796:D4:.923:38 3.777:F#4:1.38:42
      1.265:E4:1.266:38 2.702:G4:1.231:40
      .016:F#4:1.523:42 1.635:E4:.738:37 2.5:D4:1.171:34
      .021:Bb3:1.411:39 1.791:D4:1.189:42 3.107:G4:.721:44
      .06:F#4:1.987:40 2.149:E4:1.255:36
    """)
    bar(m,LH,6,'.064:F#2:3.55:43 1.013:A3:1.82:36 2.625:D4:1.11:32')
    bar(m,HARP,8,'.022:A2:2.989:45 .355:E3:2.796:38 .617:G3:2.27:38 1.029:D4:1.445:38 2.263:C#4:1.669:39 2.774:E4:1.169:38 3.063:A4:1.35:41 3.353:B4:1.09:39 3.722:C#5:1.14:42')
    bar(m,HN,8,'1.609:A3:2.251:38')
    bar(m,BELL,5,'2.825:F#5:1.807:25')
    # 02 / 00:24. The same contour now opens above a D bass. Harp
    # answers on the weak halves of the beat. The horn moves down as
    # the piano rises, leaving room above it for the gallery violins.
    accompaniment(m,9,[LH,LH,HARP,HARP,LH,HARP,LH,LH],[2,0,1,2,2,0,1,3],[45,42,44,39,45,44,40,37])
    strings(m,9,VC,'D2 C#2 B2 A2 G2 F#2 E2 A2',[51,48,50,47,53,50,45,43])
    strings(m,9,VA,'B3 A3 A3,B3 C#4 D4,B3 A3 B3 D4,C#4',[38,38,39,37,42,41,39,35])
    melody(m,PIANO,9,"""
      .01:F#4+A4:1.367:60 .575:D5:1.216:68 1.493:C#5:.965:52 2.061:A4:1.013:54 2.667:E5:1.573:64
      .034:E4+C#5:1.839:56 1.051:B4:1.302:48 1.704:F#4:1.033:43 2.441:E4:1.32:40 3.073:A4:1.134:50
      .03:F#4:.933:50 .576:B4:1.294:56 1.508:D5:1.315:60 2.237:F#5:1.341:63 3.271:E5:1.332:47
      .052:A4+C#5:1.866:55 1.576:B4:1.273:46 2.168:A4:1.973:47 3.47:F#4:.806:37
      .048:A4:1.21:57 .547:B4:1.154:52 1.022:D5:1.19:59 1.716:F#5:1.706:63 2.694:A5:1.855:68
      .102:G5:1.071:50 .731:F#5:1.719:57 2.119:D5:1.242:50 2.941:B4:1.217:47
      .027:G4+B4:1.081:55 .815:C#5:.778:47 1.413:B4:1.421:51 2.115:A4:1.286:45 3.152:G4:1.018:43
      .06:E4+A4:1.75:49 1.487:D5:.941:49 2.593:C#5:1.715:46
    """)
    melody(m,HN,9,"""
      .033:F#3:1.871:43 2.056:D3:1.671:39
      .058:A3:2.831:43
      .038:B3:2.274:43 2.47:A3:1.332:36
      .046:F#3:3.011:35
    """)
    melody(m,VN,9,"""
      .047:F#4:2.115:41 2.151:A4:1.715:40
      .058:E4:1.954:35 2.038:C#4:1.839:37
      .015:D4:1.55:42 1.625:F#4:2.275:43
      .029:E4:1.986:38 2.125:F#4:1.778:39
      .024:G4:2.172:42 2.265:B4:1.681:47
      .007:A4:1.625:44 1.732:F#4:2.218:41
      .036:E4:1.919:37 2.018:G4:1.915:34
      .067:F#4:1.769:33 2.024:E4:1.633:31
    """)
    melody(m,FL,12,"""
      2.222:A4:.662:34 3.039:C#5:.754:40
      .066:D5:1.564:42 1.808:B4:1.042:36 3.029:D5:.848:38
      .019:E5:1.853:40 2.141:F#5:1.463:41
      .074:G5:1.074:44 1.207:F#5:.643:37 2.002:E5:1.699:39
      .051:D5:1.957:37 2.119:C#5:1.041:31
    """)
    bar(m,HARP,9,'.027:D3:2.111:45 .227:A3:1.99:38 .539:F#4:1.743:44 2.771:E5:1.273:40 3.527:F#5:.974:34')
    bar(m,LH,11,'.03:B2:2.851:44 1.548:A3:1.635:34 2.784:D4:1.268:38')
    bar(m,HARP,13,'1.581:D4:2.03:41 1.897:G4:1.981:40 2.224:B4:1.771:39 2.661:D5:1.49:42 3.178:F#5:1.44:35')
    bar(m,BELL,13,'2.734:A5:2.321:33')
    # Falling two-note figure just before the change of acoustic.
    bar(m,HARP,16,'2.762:C#4:1.691:32 3.107:A3:1.487:34 3.477:E3:.599:30')

def books(m):
    # 03 / 00:48. The resonance of the atrium falls away in the
    # library. One wind instrument and piano share a single line.
    accompaniment(m,17,[LH,HARP,None,LH,LH,None,LH,None],[5,3,0,3,5,0,3,0],[36,34,0,33,36,0,31,0])
    strings(m,17,VA,'A3 B3 G3 A#3',[32,34,33,36])
    strings(m,19,VC,'E2 F#2 B2 A2 G2 F#2',[31,36,38,34,33,34])
    melody(m,PIANO,17,"""
      .066:F#4+D5:2.756:55 1.807:E5:1.483:39 2.729:A4:1.529:42
      .104:B4:2.157:48 2.734:D5:1.13:40
      .141:B3+G4:1.478:43 1.528:F#4:1.139:38 2.315:E4:1.691:39
      .116:C#4+G4:2.128:43 2.63:A#4:1.133:41
      .093:F#4+B4:3.026:48 2.618:D5:.788:44 3.174:C#5:1.263:39
      .306:A4:2.237:41 2.259:E5:1.694:44
      .112:G4+D5:2.439:46 2.368:B4:1.282:39
      .131:E4+A4:1.85:38 1.824:C#5:.979:38 2.971:A#4:1.041:35
    """)
    melody(m,CL,17,"""
      2.517:A3:.673:34 3.256:C#4:.649:37
      .032:D4:1.426:40 1.633:B3:.954:38 2.731:F#4:1.141:41
      .046:E4:2.28:44 2.568:D4:1.225:37
      .079:C#4:1.317:39 1.57:E4:.919:37 2.626:G4:1.019:39
      .018:F#4:1.781:43 1.921:D4:.951:36 3.558:C#4:.403:31
      .019:B3:2.365:40 2.665:D4:1.111:33
      .088:E4:1.421:36 1.706:D4:.913:33 2.763:A3:.989:32
      .044:B3:2.117:34 2.31:A#3:1.133:36
    """)
    bar(m,HARP,19,'.164:E3:3.352:31 1.47:B3:1.74:30 2.37:F#4:1.37:26')
    bar(m,HARP,22,'.072:A2:3.245:34 .507:F#3:2.606:32 .973:B3:2.112:30')
    bar(m,HARP,24,'.122:F#3:3.135:30 .467:C#4:2.855:31 1.687:E4:1.762:29 2.751:A#4:1.121:28')
    bar(m,BELL,18,'2.746:D6:2.245:19')
    bar(m,BELL,22,'2.37:E6:2.819:20')

def equations(m):
    # 04 / 01:12. A 3+3+2 cell passes between pizzicato desks. In bars
    # 29 and 30 the accents rotate by an eighth. Only the bassoon stays
    # on the quarter-note grid. Pianist re-enters with a compacted theme.
    for j in range(8):
        k=25+j
        _,a,b,c,d,e=CHART[k]
        v=[49,46,53,50,57,52,54,49][j]
        if j in (0,2,6):
            m.part(VCP,k,[(.023,a,.762,v+5),(1.511,b,.494,v),(3.031,a,.466,v-3)])
            m.part(VNP,k,[(.542,d,.34,v-5),(1.045,e,.41,v-7),(2.057,e,.362,v-4),(2.54,d,.351,v-8),(3.574,e,.288,v-4)])
        elif j in (1,3):
            m.part(VCP,k,[(.017,a,.693,v+4),(1.038,b,.473,v-7),(2.537,a,.62,v+3)])
            m.part(VNP,k,[(.521,e,.372,v-7),(1.527,d,.344,v),(2.023,e,.338,v-6),(3.058,d,.399,v-4)])
        elif j in (4,5):
            m.part(VCP,k,[(.027,a,.452,v-1),(.54,b,.617,v+1),(2.066,a,.711,v+2),(3.549,b,.366,v-3)])
            m.part(VNP,k,[(.017,d,.407,v-3),(1.034,e,.337,v-4),(1.521,d,.334,v-8),(2.535,e,.417,v-3),(3.053,d,.31,v-7)])
        else:
            m.part(VCP,k,[(.017,a,.627,56),(1.503,b,.721,46)])
            m.part(VNP,k,[(.536,d,.357,41),(1.072,e,.283,38)])
    melody(m,BN,25,"""
      .021:B3:.922:43 1.066:A3:.507:34 2.06:F#3:1.163:41
      .037:C#4:1.038:44 1.218:A3:.697:39 2.101:F#3:.701:36 3.003:E3:.693:35
      .029:D3:1.012:41 1.162:G3:.544:37 2.015:B3:1.271:44
      .063:G3:.741:40 1.05:B3:.609:40 2.065:C#4:1.476:41
      .024:E4:1.247:43 1.55:C#4:.834:42 2.727:A#3:.982:37
      .014:B3:2.175:42 2.474:F#3:1.196:36
    """)
    melody(m,CL,26,"""
      2.637:C#4:.527:37 3.421:E4:.466:38
      .105:G4:1.169:43 1.56:F#4:.384:34 2.079:D4:.873:38 3.235:B3:.507:35
      .143:E4:1.118:40 1.66:G4:.587:41 2.537:B4:1.264:47
      .015:A#4:1.198:42 1.539:F#4:.758:38 2.553:C#4:1.147:39
      .058:D4:1.193:38 1.532:F#4:.492:39 2.029:B4:.856:45 3.163:A4:.557:39
      .055:G#4:1.481:43 1.82:B4:.554:42 2.536:D5:1.282:46
      .022:C#5:1.488:43 1.758:B4:.882:38 2.854:A4:.878:36
    """)
    melody(m,PIANO,25,"""
      .595:F#4:.618:45 1.251:B4:1.016:55 2.162:A4:.543:43 2.627:F#4:.628:46 3.123:C#5:.842:53
      .011:E4+A4:1.073:47 1.535:C#5:.925:51 2.224:B4:.5:40 2.885:A4:.722:45
      .027:D4+B4:1.266:51 1.514:D5:.925:56 2.495:A4:.726:45 3.116:F#4:1.046:44
      .041:G4+C#5:1.431:51 1.469:B4:.72:43 2.511:G4:.831:45 3.292:E4:.452:38
      .047:C#5:.88:53 .578:F#5:1.152:59 1.534:E5:.662:46 2.083:C#5:.692:49 2.866:A#4:1.067:48
      .041:F#4+B4:1.424:56 1.431:D5:.846:51 2.457:F#5:1.357:55
      .078:B4+E5:1.086:55 1.068:D5:.927:46 1.642:B4:.755:43 2.473:F#5:1.552:58
      .034:G4+E5:1.331:52 1.484:C#5:1.109:48 2.729:A4:1.412:42
    """)
    bar(m,HARP,26,'.046:A2:1.81:37 .283:E4:1.427:33 1.564:F#4:.923:33')
    bar(m,HARP,28,'1.56:G3:1.41:33 2.241:B3:1.32:34 3.006:E4:1.29:36')
    strings(m,29,VA,'C#4 D4 D4 C#4',[33,34,38,33])
    lower(m,31,HARP,FLOW[2],38)
    bar(m,LH,32,'.087:A2:3.543:41 .686:E3:2.36:32 1.032:G3:1.436:36 1.597:C#4:2.219:34 2.979:F#4:1.127:35')
    bar(m,VC,32,'1.988:A2:2.03:45')
    bar(m,VN,32,'1.11:E4:2.712:36')
    bar(m,FL,32,'3.308:E5:.542:36')

def garden(m):
    # 05 / 01:36. Triplet undercurrent. In the garden a flute and
    # clarinet trace contrary motions and make room for a long rest.
    accompaniment(m,33,[HARP,LH,HARP,LH,HARP,LH,None,LH],[4,4,0,4,4,5,0,3],[44,37,42,36,39,34,0,33])
    strings(m,33,VC,'D2 C3 B2 B2,F#3 E2 F#2 C3 D2',[47,43,41,38,43,42,37,41])
    strings(m,33,VA,'C#4 C4 B3 A3 G3 A3 B3 C4',[37,41,36,34,33,32,39,38])
    strings(m,33,VN,'F#4 A4 G4 D4 E4 F#4 G4 A4,F#4',[36,38,39,33,35,31,36,32])
    melody(m,FL,33,"""
      .046:F#5:1.782:44 1.944:E5:.591:35 2.665:D5:1.22:40
      .031:A4:.82:35 1.012:C5:.59:37 1.744:D5:1.351:44 3.286:F#5:.58:38
      .027:G5:1.826:46 2.017:F#5:.626:39 2.789:B4:.948:37
      .124:D5:2.209:38
      .213:G4:.761:35 .995:B4:.887:38 2.054:F#5:1.243:44 3.426:E5:.432:35
      .038:D5:1.995:38 2.343:A4:1.175:35
      .248:E5:1.351:41 1.782:D5:.908:37 2.903:G4:.934:31
      .033:F#4:1.721:33
    """)
    melody(m,CL,34,"""
      .048:F#4:1.745:39 2.067:A4:1.563:43
      .079:B4:1.339:43 1.784:A4:.961:37 2.946:G4:.91:34
      .106:F#4:1.812:37 2.164:D4:.732:35 3.097:B3:.822:32
      .059:E4:1.237:39 1.44:G4:.677:37 2.265:B4:1.436:43
      .041:A4:2.58:35
      .077:G4:1.714:40 2.226:B4:1.496:37
      .044:A4:1.013:37 1.291:F#4:.61:35 2.059:Eb4:1.556:37
    """)
    melody(m,PIANO,33,"""
      .078:F#4+A4:2.209:55 1.753:C#5:.894:43 2.47:D5:1.357:47
      .047:E4+A4:1.617:49 2.049:F#4:.851:41 2.743:C5:1.236:46
      .035:D4+G4:1.627:47 1.546:B4:.938:48 2.803:D5:.931:41
      .059:F#4+B4:1.728:48 2.341:A4:.951:42 3.037:F#4:1.108:38
      .036:G4+B4:1.938:51 2.036:D5:.99:47 2.729:B4:1.242:43
      .127:F#4+A4:2.773:46 3.209:D5:.826:39
      .078:G4+B4:1.729:47 1.728:E5:1.247:48 2.881:D5:1.347:43
      .054:C4+A4:2.251:47 1.871:F#4:1.301:39 3.025:Eb4:1.122:37
    """)
    bar(m,HARP,39,'.031:C3:3.154:39 .374:G3:2.719:30 .71:B3:2.483:32 1.026:D4:1.81:39 1.758:G4:1.385:32')
    bar(m,BELL,35,'.091:G5:2.127:22')
    bar(m,BN,39,'2.688:E3:1.107:33')
    bar(m,BN,40,'.047:D3:2.517:36 2.72:F#3:.923:30')

def laboratory(m):
    # 06 / 02:00. The city sound has the foreground for the first two
    # bars. The shape of the opening now fits a minor third at the top.
    # On the descending stair the bassoon takes the end of the sentence.
    bar(m,LH,41,'.163:G2:3.558:39 .489:D3:3.181:31 1.151:Bb3:2.26:33')
    bar(m,HARP,42,'1.875:Eb3:1.947:32 2.167:Bb3:1.789:30 2.515:F4:1.345:25')
    accompaniment(m,43,[LH,HARP,LH,HARP,LH,None],[1,0,3,2,1,0],[36,38,35,40,39,0])
    melody(m,PIANO,41,"""
      .161:D4:.883:43 .726:G4:1.627:53 1.62:F4:.987:38 2.141:D4:1.052:42 2.914:A4:1.731:49
      .184:G4:2.131:44 2.718:Bb4:1.359:36
      .089:D4+A4:1.368:48 1.758:Bb4:1.187:42 2.852:F4:1.209:38
      .087:Eb4+G4:1.567:45 1.629:Bb4:.924:48 2.177:C5:.978:52 3.097:D5:1.277:48
      .052:G4+C5:1.646:47 1.823:A4:1.271:42 2.923:Eb4:1.037:37
      .138:F#4+A4:1.674:51 1.724:C5:1.182:45 2.571:Eb5:1.306:48
      .023:Bb4+D5:1.437:51 1.473:A4:1.144:45 2.303:G4:1.33:44 3.324:D4:.721:37
      .036:Eb4+G4:1.922:48 2.039:Bb4:.851:44 2.843:A4:1.173:39
    """)
    strings(m,42,VC,'Eb2 D3 C3 C3 D2 G2 F2',[32,39,37,34,43,46,40])
    strings(m,43,VA,'F3 Bb3 A3 F#3 D4 Bb3,A3',[31,34,32,37,36,34])
    melody(m,CL,42,"""
      2.263:Bb3:.67:33 3.118:D4:.81:36
      .062:F4:1.482:39 1.651:D4:1.137:38 2.995:Bb3:.852:34
      .07:C4:1.062:38 1.373:Eb4:.681:37 2.107:G4:1.011:41 3.212:Bb4:.639:39
      .128:A4:1.872:42 2.282:G4:1.381:37
      .083:F#4:1.192:42 1.542:Eb4:1.137:39 2.87:C4:.954:34
    """)
    melody(m,BN,45,"""
      2.115:Eb3:1.447:35
      .027:D3:1.65:39 2.025:F#3:1.119:35 3.37:A3:.486:35
      .029:Bb3:1.693:42 1.935:A3:.722:35 2.852:G3:1.029:36
      .035:Eb3:1.929:37 2.127:C3:1.28:34
    """)
    bar(m,LH,48,'.057:F2:2.944:41 .268:C3:2.69:36 .481:G3:2.317:35 1.48:Bb3:.88:31 2.276:A3:1.549:35')
    bar(m,HARP,48,'2.592:C4:1.247:34 2.917:F4:1.136:38 3.274:G4:.998:36 3.59:A4:.828:39')
    # 07 / 02:24. A different grouping of short notes under the long
    # line. Pizzicato desk and harp trade 3+2+3 in the displays. Soft
    # glockenspiel doubled at a tenth or a twelfth, never a click track.
    for j in range(8):
        k=j+49
        _,a,b,c,d,e=CHART[k]
        va=[52,48,55,53,55,56,57,46][j]
        if j<7:
            grid=(.016,1.522,2.538) if j%2==0 else (.018,1.08,2.48)
            m.part(VCP,k,[(grid[0],a,.687,va+4),(grid[1],b,.413,va-5),(grid[2],a,.581,va)])
            m.part(VNP,k,[(.532,e,.33,va-7),(1.229,d,.321,va-11),(2.03,e,.401,va-4),
                        (3.046,d,.347,va-9),(3.55,e,.239,va-12)])
        if j in (0,3,4,6):
            m.part(HARP,k,[(.063,b,1.897,44),(.338,c,1.514,39),(1.523,d,1.166,42),(2.552,e,1.251,38)])
        if j in (1,2,5):
            m.part(LH,k,[(.102,a,1.709,42),(.881,c,1.287,37),(1.838,d,1.198,36),(2.652,b,1.047,40)])
    melody(m,PIANO,49,"""
      .056:F4+Bb4:1.215:54 1.158:A4:.733:45 1.784:F4:.685:40 2.536:C5:1.501:56
      .055:Bb4:1.211:51 1.07:D5:.902:55 1.825:C5:.732:42 2.503:G4:1.33:48
      .032:Eb4+G4:1.473:52 1.679:Bb4:.748:44 2.305:D5:.971:57 3.168:C5:1.004:49
      .042:F4+A4:1.331:49 1.324:G4:.798:43 2.57:Eb4+A4:1.289:46
      .018:Bb4:.899:51 .577:Eb5:1.483:60 1.514:D5:.692:44 2.106:Bb4:.769:49 2.74:F5:1.193:58
      .034:A4+D5:1.38:54 1.055:C5:.873:45 2.077:F#4+A4:1.123:50 3.173:C5:.903:47
      .091:Bb4+D5:1.67:57 1.551:F5:.885:56 2.422:G5:.713:61 3.096:D5:1.229:44
      .054:A4+C#5:1.743:52 2.124:G4+B4:1.082:41 3.183:F4+A4:1.238:39
    """)
    bar(m,BELL,49,'2.588:C6:1.219:28')
    bar(m,BELL,51,'2.381:Bb5:1.457:22')
    bar(m,BELL,53,'.553:G5:1.32:29 2.724:F6:1.345:22')
    bar(m,BELL,55,'2.431:G5:1.229:28')
    melody(m,FL,51,"""
      2.056:G4:.433:36 2.682:Bb4:.399:35 3.242:C5:.497:37
      .052:D5:1.571:40 1.747:C5:1.183:37
      .078:G4:1.462:37 1.72:Bb4:.712:36 2.66:Eb5:1.17:42
      .096:D5:1.059:41 1.438:F#5:.502:41 2.075:E5:.857:38 3.012:C5:.733:37
      .039:Bb4:1.39:40 1.56:D5:1.829:44
      .045:C#5:1.924:39 2.327:A4:1.126:34
    """)
    strings(m,53,VA,'G3 A3 Bb3 C#4',[36,38,38,34])
    strings(m,55,VC,'G2 A2',[46,43])
    bar(m,HARP,56,'.059:A2:3.415:44 .396:C#3:2.726:35 1.177:G3:2.189:42 1.89:C#4:1.592:36 2.637:F4:1.161:38')
    bar(m,HN,56,'.077:G3:2.889:31')

def square(m):
    # 08 / 02:48. Same A–D at a darker key change. The viola leads
    # across the garden. Flute enters above the clarinet towards Newsam.
    accompaniment(m,57,[LH,HARP,LH,LH,HARP,LH,HARP,LH],[5,3,0,2,1,3,0,5],[39,38,42,39,37,36,38,35])
    strings(m,57,VC,'D2 E2 F2 Bb2 G2 A2 Bb2 A2',[44,40,45,47,44,38,41,39])
    melody(m,VA,57,"""
      .029:A3:.923:44 1.077:D4:1.283:49 2.456:C4:.773:42 3.431:A3:.556:36
      .034:E4:2.066:45 2.297:D4:1.43:41
      .051:C4:1.16:46 1.243:A3:1.136:38 2.541:C4:1.308:42
      .033:D4:1.932:48 2.111:F4:1.731:44
      .071:D4:1.269:42 1.656:G3:2.153:39
      .029:A3:3.542:35
      .06:G3:1.714:41 2.073:Bb3:1.679:36
      .048:C#4:3.456:34
    """)
    strings(m,59,VN,'A4 G4 F4 A4,D4 E4 E4',[37,40,38,34,37,33])
    melody(m,PIANO,57,"""
      .233:A4:.829:45 .83:D5:1.578:54 1.743:C5:.901:43 2.299:A4:.848:47 2.999:E5:1.411:55
      .181:C5:1.622:48 1.824:G4:1.325:43 3.044:E4:1.379:39
      .03:A4+C5:1.939:52 1.832:E5:1.06:47 2.59:F5:1.619:58
      .089:D5:1.618:52 1.822:C5:.959:44 2.555:Bb4:1.589:46
      .048:G4+Bb4:1.824:50 1.872:A4:.821:38 2.524:D5:1.543:51
      .051:F4+A4:2.216:47 2.668:D5:1.316:42
      .089:G4+Bb4:1.571:45 2.273:D5:1.126:44 3.334:E5:.81:37
      .033:G4+C#5:1.824:50 1.962:A4:1.359:37
    """)
    melody(m,CL,58,"""
      2.24:E4:.707:34 3.128:G4:.75:38
      .027:A4:1.906:42 2.241:C5:1.598:39
      .041:Bb4:1.615:44 1.799:A4:.992:37 2.993:G4:.888:38
      .102:F4:1.594:41 1.767:D4:.676:34 2.627:A3:1.234:36
      .028:D4:2.339:39 2.694:F4:1.123:37
      .051:G4:2.029:42 2.284:E4:1.398:38
      .036:C#4:1.877:39 2.098:E4:1.242:34
    """)
    bar(m,FL,61,'1.985:F5:.709:37 2.936:D5:.911:39')
    bar(m,FL,62,'.064:A4:1.462:36 1.628:D5:1.977:39')
    bar(m,FL,63,'.05:Bb4:.872:39 1.235:A4:.597:33 2.059:G4:1.055:35')
    bar(m,FL,64,'.036:E4:1.22:30')
    bar(m,HARP,64,'2.152:E3:1.413:35 2.464:G3:1.597:38 2.837:C#4:1.529:41 3.166:E4:1.335:42 3.563:A4:1.145:47')

def atria(m):
    # 09 / 03:12. Triplets climbing through the stair void. The accents
    # are in pairs of groups of three until bar 71, which breaks the flow.
    # Pizzicato is in the tiny gaps, between the pianist's left hand notes.
    for j,pattern in enumerate(((0,1,2,3,4,3,1,2,4,3,2,3),
                                (0,1,2,4,3,2,1,2,4),
                                (0,1,2,3,4,3,1,3,4,3,1,2),
                                (0,1,2,3,2,1,3,4,3),
                                (0,1,2,3,4,3,2,1,2,3,4,2),
                                (0,1,2,4,3,2,3,4,3))):
        k=65+j
        _,a,b,c,d,e=CHART[k]
        v=[44,41,44,40,47,44][j]
        part=HARP if j%2 else LH
        lower(m,k,part,[(.017+i/3.,q,(2.557 if i==0 else 1.015 if i%3==0 else .71),
             (0,-8,-5,0,-4,-9,1,-8,-6,-3,-7,-11)[i])for i,q in enumerate(pattern)],v)
        if j%2:
            m.part(LH,k,[(.019,a,2.179,43),(1.057,c,1.345,35),(2.354,d,1.417,38)])
        if j in [0,1,4,5]:
            m.part(VNP,k,[(.711,d,.39,40),(1.686,e,.351,47),(2.679,d,.377,42)])
    strings(m,65,VC,'D2 G#2 F#2 E2 B2 A2 G2 E2',[46,45,45,44,49,47,46,39])
    strings(m,65,VA,'A3 B3 A3 G#3 A3,C#4 C#4 B3 A3,G#3',[38,38,34,37,42,41,37,33])
    melody(m,PIANO,65,"""
      .069:F#4+A4:1.067:56 .69:D5:1.436:62 1.716:E5:.746:51 2.334:F#5:1.385:62 3.372:D5:.882:48
      .05:B4+E5:1.174:56 1.034:D5:1.021:48 1.721:B4:.689:44 2.375:G#4+B4:1.031:52 3.41:E5:.847:46
      .041:A4+C#5:1.316:56 1.05:B4:.727:44 1.749:C#5:1.214:52 2.767:E5:1.32:56
      .063:G#4+B4:1.75:51 1.764:C#5:.969:47 2.703:E5:1.682:57
      .023:F#4+B4:1.152:58 .723:D5:.92:57 1.421:F#5:1.163:62 2.148:A5:1.341:67 3.194:F#5:.957:54
      .061:C#5+E5:1.602:59 1.386:C#5:1.061:48 2.02:B4:1.081:48 2.753:A4:1.351:45
      .038:F#4+A4:1.107:54 .772:B4:1.07:55 1.517:C#5:.887:51 2.24:D5:1.792:58
      .056:A4+B4:1.677:50 2.124:G#4+B4:1.458:45
    """)
    melody(m,CL,65,"""
      .033:D4:1.152:39 1.419:E4:.651:36 2.111:F#4:1.461:43
      .037:G#4:1.244:44 1.395:F#4:.541:35 2.012:E4:.919:41 3.339:B3:.488:37
      .023:C#4:1.168:42 1.362:E4:.473:38 2.079:A4:1.588:44
      .081:G#4:2.097:42 2.66:E4:1.021:39
    """)
    melody(m,VN,67,"""
      .052:F#4:1.903:38 2.118:A4:1.694:40
      .012:B4:1.741:43 1.968:G#4:1.879:39
      .041:F#4:1.424:42 1.587:B4:2.243:47
      .047:A4:1.862:43 2.085:F#4:1.769:38
      .036:D4:1.395:41 1.578:A4:1.343:42 3.113:B4:.867:40
      .037:A4:1.952:38 2.093:G#4:1.243:36
    """)
    melody(m,FL,68,"""
      2.605:B4:.733:35 3.391:C#5:.55:39
      .041:D5:1.495:43 1.674:E5:.759:37 2.772:F#5:.969:42
      .042:E5:1.364:41 1.686:C#5:.717:37 2.618:A4:1.128:39
      .074:B4:.851:40 1.113:D5:.68:41 2.026:F#5:1.511:44
      .061:E5:1.724:40 2.236:B4:1.232:34
    """)
    lower(m,71,HARP,FLOW[3],42)
    lower(m,72,LH,FLOW[0],37)
    bar(m,BELL,69,'2.178:A5:1.433:26')
    bar(m,HN,71,'.048:D3:2.022:33 2.227:G3:1.622:34')
    bar(m,HN,72,'.044:E3:2.438:32')
    # 10 / 03:36. A major. The water figure rises every three eighths,
    # running across the 4/4 bar. The inner strings and flute drift apart.
    # The first three entries quote the opening theme a fifth higher.
    strings(m,73,VC,'A2 C#3 D3 E3 C#3 F#2 B2 E2',[40,35,43,39,42,40,37,35])
    strings(m,73,VA,'C#4 B3 A3 B3 B3 A3 A3 G#3',[34,32,38,36,35,37,35,32])
    strings(m,73,VN,'E4 E4 F#4 G#4 G#4 F#4 E4 D4',[36,33,40,39,37,38,35,31])
    for j,notes in enumerate(('A3 C#4 E4 B4 A4 E4','C#4 E4 G#4 B4','D3 F#3 A3 E4 A4 C#5',
                             'E3 G#3 C#4 F#4 B4','C#3 G#3 B3 E4 G#4 B4','F#3 A3 B3 C#4 E4',
                             'B2 F#3 A3 C#4 E4 B4','E3 B3 D4 F#4')):
        k=73+j
        chord=notes.split()
        offset=(j%3)*.126
        m.part(HARP,k,[(.045+offset+.504*i,t,1.549 if i%3 else 2.177,
                   [36,33,40,37,40,35,33,32][j]+(0,-4,-7,2,-3,-6)[i])for i,t in enumerate(chord)])
    melody(m,PIANO,73,"""
      .263:E5:1.184:48 .844:A5:1.108:59 1.675:G#5:1.063:42 2.196:E5:1.321:45 2.956:B5:1.697:55
      .139:G#5:1.796:50 1.578:F#5:1.644:40 2.845:C#5:1.622:42
      .117:A4+E5:1.95:54 1.744:D5:1.254:44 2.753:F#5:1.412:51
      .087:B4+E5:2.667:50
      .088:G#4+B4:1.857:48 1.973:D#5:1.316:48 2.921:E5:1.262:51
      .067:A4+C#5:2.138:51 2.116:B4:1.046:43 2.961:A4:1.458:39
      .036:F#4+B4:1.865:47 1.677:E5:2.094:45
      .097:G#4+D5:1.881:42 1.984:B4:1.677:41
    """)
    melody(m,FL,74,"""
      2.359:G#4:.636:32 3.186:B4:.791:35
      .051:A4:1.736:39 2.047:B4:.709:37 2.928:A4:.883:41
      .098:E5:1.464:43 1.749:F#5:.834:39 2.894:G#5:.818:37
      .014:G#5:1.226:39 1.457:B4:2.107:41
      .072:F#5:1.433:42 1.658:E5:1.011:35 2.777:C#5:1.129:37
      .055:B4:2.433:36
    """)
    bar(m,LH,73,'.075:A2:3.213:42 .489:E3:2.845:35 1.444:B3:1.499:33')
    bar(m,LH,75,'.118:D2:3.473:44 1.472:A2:2.183:34 2.966:F#3:1.138:32')
    bar(m,LH,77,'.113:C#3:2.885:38 .761:B3:1.917:32')
    bar(m,LH,78,'.031:F#2:3.15:39 .566:C#3:2.92:34 1.583:A3:1.94:32')
    bar(m,HN,75,'.086:F#3:1.977:31 2.294:A3:1.421:33')
    bar(m,HN,76,'.053:B3:2.541:33')
    bar(m,BELL,73,'.907:A5:1.14:23')
    bar(m,BELL,77,'2.955:E6:1.919:21')
    bar(m,VCP,80,'2.11:B2:.57:38 3.048:E3:.521:47 3.669:G#2:.28:34')

def night(m):
    # 11 / 04:00. A small band behind the door. The first six bars have
    # written-in uneven eighths and a quiet back beat. The breath before
    # the pit comes from the entire rhythm section stopping together.
    for j,walk in enumerate(('A2 C#3 E3 G2','F#2 A#2 C#3 C3','B2 D3 F#3 F3','E3 B2 G#2 C3',
                              'C#3 A2 B2 C#3','D3 A2 D3 D#3','E3 B2 D3 B2')):
        k=81+j
        m.part(VCP,k,[(t,p,d,v+(-1 if j in (1,3)else 2))for p,t,d,v in
              zip(walk.split(),(.013,1.046,2.021,3.032),(.906,.78,.858,.651),(59,47,53,46),strict=True)])
        if j<6:
            _,a,b,c,d,e=CHART[k]
            m.part(VNP,k,[(1.047,e,.307,44),(1.689,d,.274,35),(3.053,e,.352,47)])
    melody(m,LH,81,"""
      .039:A2:1.093:50 .667:G#3+C#4:.723:44 2.667:E3+B3:.474:40 3.096:G#3+C#4:.528:38
      .122:F#2:.84:43 .702:A#3+E4:.781:42 2.099:E3+G3:1.233:44
      .027:B2:1.659:51 1.369:A3+D4:.574:44 2.693:A3+C#4:.654:43
      .666:G#3+B3:.478:43 1.988:E3:.711:38 2.68:D4+F#4:.632:39
      .067:C#3:1.239:44 .692:A3+E4:.818:44 2.352:E3+B3:.728:40 3.076:A3+C#4:.519:37
      .038:D3:1.239:49 1.046:F#3+C#4:.671:42 2.645:A3+E4:.697:41
      .059:E2:2.92:46 .583:B2:2.277:35 1.725:G3+D4:.911:42 2.702:B3+E4:1.01:39
      .087:A2:3.336:51 .367:E3:3.166:43 .724:G3:2.69:41 1.118:Bb3:.821:39 1.144:C#4:2.457:42
    """)
    melody(m,PIANO,81,"""
      .058:E4+A4:.814:55 .773:C#5:1.273:61 1.715:B4:.566:46 2.021:E4+A4:.648:50 2.702:E5:1.231:59
      .035:A#4+C#5:1.182:53 1.694:E5:.539:48 2.059:G5:.562:53 2.674:F#5:.778:55 3.687:C#5:.427:37
      .057:F#4+D5:1.571:56 1.678:C#5:.609:47 2.051:B4:1.167:50 3.604:A4:.54:43
      .052:D4+G#4:1.236:54 1.406:B4:.597:43 2.023:D5:.899:52 3.081:F#5:.886:57
      .011:A4+E5:1.259:58 1.11:C#5:.731:47 1.776:B4:.511:43 2.097:A4:.746:49 2.777:F#5:1.312:58
      .075:A4+D5:1.043:52 1.053:C#5:.636:46 1.698:A4:.76:43 2.339:E5:1.258:54
      .032:G4+B4:1.681:48 1.786:F#5:1.269:52 2.959:E5:1.152:49
      .078:G4+Bb4:2.441:52 2.729:C#5:1.008:44
    """)
    melody(m,CL,81,"""
      2.638:C#4:.447:37 3.113:E4:.516:38
      .087:F#4:.872:43 1.074:A#4:.489:41 1.765:G4:.604:40 2.597:F#4:1.149:39
      .046:D4:1.043:43 1.237:C#4:.447:37 1.764:B3:.683:39 2.992:F#4:.793:41
      .057:G#4:.786:45 1.006:B4:.387:38 1.722:G#4:.661:43 2.617:E4:1.118:36
      .078:F#4:.808:39 1.073:E4:.523:34 1.716:C#4:1.443:38
      .027:D4:1.204:41 1.743:F#4:.583:41 2.532:A4:1.148:44
      .035:B4:1.362:47 1.719:A4:.762:42 2.767:G4:1.049:39
      .064:E4:2.541:34
    """)
    melody(m,BN,84,"""
      2.323:E3:.513:33 3.148:G#3:.654:37
      .047:A3:1.458:41 2.083:C#4:1.147:38
      .033:B3:.81:39 1.023:A3:.545:37 1.675:F#3:1.361:40
      .049:G3:1.669:41 2.055:B3:1.398:39
      .032:E3:3.284:42
    """)
    strings(m,87,VC,'E2 A2',[39,49])
    strings(m,87,VA,'G3 G3',[34,40])
    strings(m,87,VN,'G4 E4',[33,40])
    bar(m,HN,88,'.013:E3:1.819:38 2.074:A3:1.818:44')
    # The measured crest of the bowed roll is at 3.33 s. The roll
    # therefore starts in bar 87 and arrives at 04:24, not at 04:27.
    bar(m,CYM,87,'3.56:G3:5.826:23')
    bar(m,HARP,88,'2.051:E3:1.848:37 2.372:A3:1.61:39 2.71:C#4:1.481:41 3.066:E4:1.322:44 3.322:A4:1.21:47 3.691:C#5:.903:49')
    # 12 / 04:24. Concertino. The piano states the motto against
    # rising violas. High strings carry the second half of the phrase.
    # The final appearance is a single piano line at half the weight.
    accompaniment(m,89,[LH,HARP,LH,HARP,LH,None],[2,1,2,2,0,0],[48,46,48,48,45,0])
    strings(m,89,VC,'D2 A2,C#3 B2 G2 G2 A2',[59,53,57,59,61,52])
    strings(m,89,VA,'F#3,A3 E3,A3 B3,A3 D4 B3,D4 Bb3,C#4',[44,41,45,49,48,44])
    melody(m,HN,89,"""
      .018:D3:1.567:49 1.722:F#3:2.063:47
      .019:E3:2.081:43 2.295:A3:1.48:45
      .071:B3:1.312:47 1.576:A3:.707:39 2.421:F#3:1.427:42
      .023:G3:1.815:47 2.028:B3:1.836:49
      .051:B3:1.511:53 1.732:G3:.891:45 2.961:E3:.844:42
      .032:D3:1.82:39 2.136:E3:1.383:36
    """)
    melody(m,VN,89,"""
      .045:F#4:1.461:45 1.627:A4:2.136:50
      .026:E4:1.127:40 1.298:F#4:.907:41 2.326:A4:1.483:47
      .024:B4:1.452:49 1.706:D5:1.594:52 3.511:A4:.459:40
      .019:B4:.971:49 1.123:D5:1.124:51 2.362:F#5:1.532:56
      .045:G5:1.588:59 1.817:F#5:.819:47 2.86:E5:1.066:49
      .067:D5:1.799:44 2.016:C#5:1.344:42
    """)
    melody(m,PIANO,89,"""
      .015:F#4+A4:1.175:65 .555:D5:1.387:72 1.48:C#5:.876:51 2.044:A4:.935:55 2.649:E5:1.605:68
      .078:A4+C#5:1.537:62 1.174:B4:1.123:52 1.789:F#4:.988:47 2.548:E4+A4:1.087:54 3.497:C#5:.75:49
      .023:F#4+B4:.968:61 .694:D5:1.302:61 1.635:F#5:1.016:64 2.565:A5:1.084:70 3.322:E5:.969:55
      .025:B4+D5:1.186:59 .967:G5:.832:62 1.62:B5:1.152:69 2.617:A5:1.362:61
      .043:B4+E5:1.507:66 1.273:D5:.861:54 1.796:B4:1.066:49 2.726:G4+B4:1.267:47
      .077:G4+Bb4:1.88:50 2.064:E4+A4:1.394:42
      .117:A4:.913:46 .831:D5:1.166:56 1.833:C#5:.778:39 2.352:A4:1.253:40 3.153:E5:1.945:46
      .047:F#4+A4+D5:3.011:45
    """)
    melody(m,CL,89,"""
      2.098:F#4:.671:39 3.01:A4:.896:44
      .012:B4:1.528:47 1.668:A4:.817:42 2.691:E4:1.105:37
      .024:D4:1.464:42 1.634:F#4:.773:41 2.568:A4:1.21:48
      .032:G4:1.171:46 1.243:B4:1.276:48 2.709:D5:.999:51
      .045:E5:1.336:53 1.499:D5:1.04:43 2.693:B4:1.015:43
      .046:G4:1.367:42 1.626:E4:.816:38 2.669:C#4:.819:34
    """)
    melody(m,FL,91,"""
      1.983:D5:.77:38 2.806:E5:.918:42
      .028:F#5:1.211:48 1.478:G5:.889:44 2.601:B5:1.271:52
      .037:B5:1.304:52 1.574:A5:.771:43 2.707:G5:1.006:42
      .056:E5:1.128:39 1.662:D5:.532:31 2.403:C#5:1.02:30
    """)
    bar(m,BELL,89,'.611:D6:1.911:27')
    bar(m,BELL,93,'.059:G5:2.102:30')
    bar(m,HARP,89,'.073:D3:2.486:45 .427:A3:2.119:43 .76:D4:1.971:42 1.208:F#4:1.426:41 1.628:A4:1.274:39')
    bar(m,LH,90,'.046:C#2:2.48:48 .639:A2:2.237:39 1.539:A3:2.180:43 2.717:C#4:1.332:37')
    bar(m,LH,92,'.029:G2:2.862:54 .528:D3:2.572:42 1.098:B3:1.831:40')
    bar(m,HARP,93,'.039:E3:2.157:49 .253:G3:2.128:47 .546:B3:1.836:43 .842:D4:1.693:42 1.275:B4:1.367:36')
    bar(m,LH,94,'.052:A2:3.446:47 .283:D3:1.789:39 .617:G3:2.148:39 2.262:C#4:1.292:35')
    bar(m,VC,95,'.015:D2:4.381:45')
    bar(m,VA,95,'.065:A3:3.762:29')
    bar(m,VN,95,'.072:F#4:3.686:31')
    bar(m,LH,95,'.035:D2:5.125:44 .415:A2:4.636:39 1.066:F#3:4.355:34 2.481:B3:3.762:30')
    bar(m,HARP,96,'.074:D3:2.569:35 .22:A3:2.41:29 .491:E4:2.345:24')

def concertino():
    """One score, twelve scenes. Keep section markers on the cutting frame."""
    m=Air(NAME,4,80,N,190215)
    m.bars=[row[0] for row in CHART[1:]]
    m.cuts=[(i*576+1,title) for i,title in enumerate(SECTIONS)]
    for scene in (morning,books,equations,garden,laboratory,square,atria,night):
        scene(m)
    m.events.sort(key=lambda e:e['beat']+e['delay']/m.q)
    # A re-struck key or harp string damps its previous note. Keep the
    # damper clear for 64 ms before rearticulation, including offbeats.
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


# Sounding keys, starting bar, number of sharps and minor flag. The jazz
# section is on the dominant side. The borrowed G minor has a full scene.
SIGNATURES=((1,2,0,'D'),(25,2,1,'Bm'),(33,2,0,'D'),(41,-2,1,'Gm'),
            (49,-2,0,'Bb'),(57,-1,1,'Dm'),(65,2,0,'D'),(73,3,0,'A'),(87,2,0,'D'))
DIV=960
PAN=(60,53,31,90,75,40,95,69,53,84,39,81,82,40)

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
        (0,mark(3,'Concertino | Between Lectures')),
        (0,b'\xff\x51\x03'+round(1e6*m.q).to_bytes(3,'big')),
        (0,b'\xff\x58\x04'+bytes((m.bar,2,24,8)))]
    for b,k,mode,_ in SIGNATURES:
        conductor.append(((b-1)*DIV*m.bar,b'\xff\x59\x02'+struct.pack('bB',k,mode)))
    for j,h in enumerate(m.bars):
        conductor.append((j*DIV*m.bar,mark(6,h)))
    for f,cue in m.cuts:
        conductor.append((round((f-1)*DIV/(FPS*m.q)),mark(7,cue)))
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
    assert bars==[(i*m.bar*clock,s) for i,s in enumerate(m.bars)]
    assert keys==[((b-1)*m.bar*clock,k,v) for b,k,v,_ in SIGNATURES]

def check(m, *, require_samples=True):
    assert len(m.bars)==m.length==N and all(len(r)==6 for r in CHART[1:])
    assert len(m.cuts)==12 and all(f==1+j*576 for j,(f,t) in enumerate(m.cuts))
    assert m.duration==288 and FPS*m.duration==6912 and RATE*m.duration==13_824_000
    assert len(titles)==len(instruments)==14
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
    if require_samples:
        missing = [str(f.relative_to(D)) for f in files if not f.is_file() or f.stat().st_size <= 44]
        if missing:
            raise FileNotFoundError(f"{len(missing)} instrument samples unavailable. To validate score and MIDI only, use --check-score.")
    return dict(distinct_takes=len(files),desks=stats)

def score(m,verify=False,*,score_only=False):
    if score_only and not verify:
        raise ValueError("Score-only mode is read-only")
    audit=check(m, require_samples=not score_only)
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
          ('sample references •' if score_only else 'sample files •'),m.duration,'s •',FPS*m.duration,'frames •',
          len(m.cuts),'cues • MIDI readback OK',flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    group=parser.add_mutually_exclusive_group()
    group.add_argument('--check',action='store_true',help='validate existing score and MIDI without writing')
    group.add_argument('--check-score', action='store_true', help='validate score, MIDI and instrument metadata without the sample bank')
    group.add_argument('--play',action='store_true',help='write the score, then render the full acoustic mix')
    options=parser.parse_args()
    performance=concertino()
    score(performance,verify=options.check or options.check_score,score_only=options.check_score)
    if options.play:
        from concerto_mix15 import print_take
        print_take(performance)

