"""Orchestra furniture and practical lighting. Local +Y points towards the
conductor. The page carries the piano pitches of the actual short score.
Complete durations and performance data are in score/Borrowed Light.mid.
"""
from math import pi,tau,sqrt,sin,cos,atan2,hypot
from pathlib import Path
import json
import geo
from geo import mesh,box,beam,cyl,torus,prism,sphere,prototype,instance,group,label
from pit_shell import BAY
DIR=Path(__file__).resolve().parents[1]
P=dict(msEnamel='272730',msEbony='1a181e',msThread='574550',msPipe='555357',msBlack='22232a',
       msPewter='79797a',msFold='39343a',msBolt='c7b59f',msWarm='ffebc9',msBulb='fff0d8',
       msPad='331f27',msFelt='392e36',msVarnish='765840',msCover='572b32',
       msLeaf='e5dfd6',msVellum='faf7e8',msCopy='242326',msRed='cf473a',msGold='daad52',
       msPen='a56132',msNickel='cec3ad',msStud='7b746a',msMoss='535648')
CHAIR='Pit • concert chair'
SEAT='Pit • piano bench'
VALET='Pit • spare stool'
LAMP='Pit • lamp and tray'
PAGES='Pit • piano reduction'
PAD='Pit • empty deck'
def arc(name,coords,r,m,n=6):
    for a,b in zip(coords,coords[1:]):beam(name,a,b,r,m,n)
def bucket():
    with prototype(CHAIR):
        # Pressed timber frame, upholstered saddle and shell with curved piping.
        for s in (-1,1):
            for j in (-1,1):
                a=(s*.217,j*.189,.019);b=(s*.184,j*.132,.412)
                beam('Tubular leg',a,b,.013,'msEnamel',8)
                cyl('Foot pad',a,.017,.031,'msEbony',9)
                cyl('End ferrule',(a[0],a[1],.031),.015,.012,'msPewter',9)
            arc('Side brace',[(s*.186,.176,.412),(s*.186,-.154,.412),(s*.175,-.189,.477),
                             (s*.175,-.217,.684),(s*.175,-.263,.803)],.014,'msEnamel',9)
            beam('Centre tie',(s*.196,-.158,.273),(s*.196,.158,.273),.009,'msPipe',6)
            beam('Tube',(-.185,s*.143,.386),(.185,s*.143,.386),.01,'msBlack',7)
        # Riser, foam cushion and two upholstery welts.
        for name,c,w,d,z,r,h,m in [('Lower shell',-.004,.214,.186,.412,.029,.021,'msFold'),
            ('Seat pad',.001,.221,.197,.433,.042,.052,'msFelt')]:
            ring=[]
            for k in range(4):
                a=k*pi/2
                for j in range(6):
                    b=a+j*pi/10
                    ring.append(((w-r)*(1 if k in(0,3)else-1)+r*cos(b),c+(d-r)*(1 if k<2 else-1)+r*sin(b)))
            prism(name,ring,z-h*.5,z+h*.5,m,.009)
            if m=='msFelt':arc('Welt',[(x,y,z+.01)for x,y in ring+ring[:1]],.0028,'msThread')
        for band,(y,d,m) in enumerate(((-.238,.022,'msEnamel'),(-.213,.033,'msPad'))):
            rails=[]
            for j in range(17):
                u=j/8.-1
                rails.append([(.212*u,y+y1+.037*u*u,z-.011*u*u)for y1,z in
                      [(0,.591),(d,.606),(d-.037,.8),(.49*d-.045,.834),(-.048,.821)]])
            faces=[]
            for i in range(16):
                for k in range(5):
                    a=i*5+k;b=i*5+(k+1)%5;faces.append((a,b,b+5,a+5))
            faces.extend([(0,4,3,2,1),tuple(range(80,85))])
            mesh('Pressed chair back',[v for r in rails for v in r],faces,m,True)
            if band:arc('Backrest piping',[v[3]for v in rails],.0031,'msThread')
        for x in (-.174,.174):
            for z in (.637,.742):beam('Bronze rivet',(x,-.231,z),(x,-.29,z),.006,'msBolt',9)
    with prototype(SEAT):
        for x in (-.245,.245):
            for y in (-.131,.131):
                box('Leg',(x,y,.207),(.037,.037,.413),'msEbony',bevel=.003)
                box('Shoe',(x,y,.021),(.041,.041,.019),'msNickel')
            beam('Adjuster',(x,0,.403),(x+.067*(1 if x>0 else -1),0,.403),.032,'msEnamel',14)
        box('Frame',(0,0,.399),(.566,.315,.072),'msEbony',bevel=.008)
        box('Leather',(0,0,.473),(.581,.342,.085),'msPad',bevel=.023)
        for i in range(5):
            for j in (-1,1):
                cyl('Threaded button',(.105*(i-2),.067*j,.515),.008,.005,'msThread',10)
    with prototype(VALET):
        cyl('Ring',(0,0,.017),.145,.034,'msFold',18)
        cyl('Pedestal',(0,0,.26),.026,.493,'msEnamel',12)
        torus('Foot ring',(0,0,.191),.161,.012,'msPewter',27,7)
        for i in range(3):
            a=tau*i/3
            beam('Stirrup',(0,0,.13),(.161*sin(a),.161*cos(a),.191),.008,'msPewter',6)
        cyl('Top',(0,0,.47),.164,.034,'msEbony',24)
        cyl('Leather',(0,0,.511),.171,.055,'msPad',24)
        torus('Red welt',(0,0,.523),.171,.0024,'msThread',26,5)
TILT=.422
ROT=pi/2-TILT
Z=.852
def paper(x,h,d=.0):
    return x,.016+sin(TILT)*h-cos(TILT)*d,Z+cos(TILT)*h+sin(TILT)*d
def lamphouse(on=True):
    with prototype(LAMP if on else PAD):
        for i in range(3):
            a=tau*(i+.25)/3
            u,v=.254*cos(a),.254*sin(a)
            beam('Tripod',(0,0,.136),(u,v,.014),.011,'msEnamel',7)
            beam('Spreader',(0,0,.055),(.586*u,.586*v,.068),.004,'msPewter',5)
            cyl('Rubber',(u,v,.014),.014,.027,'msEbony',8)
        cyl('Post',(0,0,.396),.016,.691,'msEnamel',11)
        cyl('Slide',(0,0,.757),.011,.212,'msPewter',9)
        for z in (.078,.163,.701,.813):
            cyl('Catch',(0,0,z),.023,.038,'msBlack',10)
            beam('Wing screw',(0,0,z),(.035,0,z),.006,'msBolt',6)
            box('Knob',(.039,0,z),(.011,.04,.014),'msEnamel',bevel=.004)
        beam('Pivot',(-.057,0,.841),(.057,0,.841),.021,'msFold',12)
        box('Tray',paper(0,.154),(.5,.318,.012),'msBlack',(ROT,0,0),.005)
        box('Lip',paper(0,-.002,.032),(.5,.016,.076),'msEnamel',(ROT,0,0),.003)
        box('Soft tape',paper(0,.007,.04),(.489,.003,.029),'msPad',(ROT,0,0))
        for u in (-.234,.234):
            box('Tray bead',paper(u,.152,.006),(.006,.286,.008),'msPipe',(ROT,0,0))
        if not on:return
        for u in (-.032,.032):
            box('Clamp',paper(u,.306,.004),(.018,.048,.023),'msEnamel',(ROT,0,0),.002)
        for side in (-1,1):
            curve=[paper(side*.019,.326,.008)]
            for j in range(13):
                t=j/12
                curve.append(paper(side*(.019+.093*t),.331+.053*sin(t*pi*.92),.008+.124*t))
            arc('Flexible gooseneck',curve,.005,'msFold',6)
            x,y,z=curve[-1]
            box('Shade',(x,y,z),(.16,.039,.025),'msBlack',(-.11,0,0),.006)
            box('Milk lens',(x,y,z-.013),(.143,.027,.003),'msWarm',(-.11,0,0))
            for i in range(6):
                cyl('Diode',(x+(i-2.5)*.022,y,z-.015),.004,.002,'msBulb',6)
        # One lacquered pencil on the ledge, lead sharpened to the right.
        beam('Yellow pencil',paper(-.151,.012,.047),paper(.013,.012,.047),.0039,'msGold',6)
        beam('Lead',paper(.013,.012,.047),paper(.026,.012,.047),.004,'msPen',6,.0007)

def reduction():
    """Condensed rehearsal score. True piano pitches on a grand staff.
    Rhythm is abbreviated for legibility at this scale. The editable MIDI
    supplies exact durations, dynamics and articulation.
    """
    data=json.loads((DIR/'score/orchestration.json').read_text())['events']
    with prototype(PAGES):
        M='msCopy'
        # Duplex paper. A slightly splayed back folio, binders tape, folded
        # corners, and a brass book clip all remain modelled in side view.
        box('Binder',paper(0,.151,.0095),(.44,.282,.005),'msCover',(ROT,0,0),.001)
        ink=[];faces=[]
        def plane(points,depth=.0154):
            start=len(ink);ink.extend(paper(u,v,depth) for u,v in points)
            faces.append(tuple(range(start,len(ink))))
        def stroke(a,b,w=.0002):
            x,y=a;u,v=b
            c=w*.5/max(.00001,hypot(u-x,v-y));dx=(y-v)*c;dy=(u-x)*c
            plane([(x-dx,y-dy),(u-dx,v-dy),(u+dx,v+dy),(x+dx,y+dy)])
        def dot(x,y,rx,ry,r=0.,n=8):
            plane([(x+rx*cos(t)*cos(r)-ry*sin(t)*sin(r),y+rx*cos(t)*sin(r)+ry*sin(t)*cos(r)) for t in (tau*i/n for i in range(n))],.01546)
        def sign(x,v,upper):
            if upper:
                arc=[(x+.0021*t*cos(a),v+.0018*t*sin(a)+.005)for a,t in [(i*.34,.05+.046*i)for i in range(29)]]
                arc+= [(x-.0016,v+.0086),(x+.0016,v+.0147),(x+.0024,v+.0152),(x+.0029,v+.0143),(x+.0021,v+.0113),(x-.0006,v-.0027),(x-.002,v-.0038),(x-.0028,v-.0028)]
            else:
                arc=[(x-.0016,v+.0075),(x-.0016,v+.0088),(x+.0001,v+.01),(x+.0019,v+.0087),(x+.002,v+.0061),(x+.0008,v+.0034),(x-.0019,v+.0011)]
                for z in (.006,.0084):dot(x+.0038,v+z,.00049,.00049)
            for a,b in zip(arc,arc[1:]):stroke(a,b,.00042)
            dot(*arc[-1],.0007,.0007)
            for u,h in ((x+.008,v+.0092),(x+.012,v+.0061)):
                for k in (-1,1):
                    stroke((u+.0005*k,h-.0026),(u+.0007*k,h+.0026),.00021)
                    stroke((u-.0013,h+.00068*k-.0003),(u+.0013,h+.00068*k+.0003),.00046)
        observed=0
        for half in range(2):
            side=2*half-1;centre=side*.106
            box('Rehearsal part',paper(centre,.152,.0135),(.205,.274,.003),'msLeaf',(ROT,0,0))
            box('White top sheet',paper(centre,.152,.0151),(.203,.272,.00023),'msVellum',(ROT,0,0))
            label('Score title','BORROWED   LIGHT' if not half else 'II     •     READING ROOM',paper(centre,.275,.01561),
                  .0065,M,(ROT,0,0),extrude=.00007,bevel=.000007)
            # Two bars on each system, ten bars to a page.
            left=centre-.091;right=centre+.091
            for j in range(5):
                v=.244-j*.0477;first=half*40+j*8
                for staff in range(2):
                    y=v-.0214*staff
                    for i in range(5):
                        h=y+.00235*i
                        stroke((left,h),(right,h),.000173)
                    sign(left+.006,y,not staff)
                    for t in (0,1,2):
                        x=left if t==0 else left+.024+t*.079
                        stroke((x,y),(x,y+.0094),.00024 if t<2 else .00045)
                    for evt in data:
                        if evt['part']!=staff or not first<=evt['beat']<first+8:continue
                        observed+=1
                        note=evt['name'];idx='CDEFGAB'.index(note[0])+7*int(note[-1])-(30 if not staff else 18)
                        u=left+.026+(evt['beat']-first)*.0191
                        h=y+.001175*idx
                        dot(u,h,.00149,.00115,.32)
                        for step in range(-2,idx-1,-2) if idx<0 else range(10,idx+1,2):
                            stroke((u-.00224,y+.001175*step),(u+.00224,y+.001175*step),.00027)
                        stem=1 if idx<4 else -1
                        t=u+.00128*stem
                        stroke((t,h),(t,h+stem*.0093),.000244)
                        if evt['dur']<.94:stroke((t,h+stem*.0091),(t+.00189,h+stem*.00686),.00064)
                        if 'b' in note:
                            stroke((u-.00252,h-.0011),(u-.00252,h+.0034),.00024)
                            dot(u-.0022,h,.00048,.00068,-.6)
                stroke((left,v-.0214),(left,v+.0094),.00051)
                stroke((right,v-.0214),(right,v+.0094),.00035)
                if first in (8,48,64):
                    x=left+.028
                    box('Cue mark',paper(x,v+.0136,.01568),(.021,.0036,.00014),'msRed',(ROT,0,0))
                if first in (0,40,56):
                    stroke((left+.05,v-.007),(left+.117,v-.004),.00038)
                    stroke((left+.05,v-.007),(left+.117,v-.0098),.00038)
            for xi in (-.012,.012):
                box('Brass page finger',paper(centre*1.81+xi,.071,.01599),(.0015,.097,.001),'msGold',(ROT,0,0))
        mesh('Two hands • score in D',ink,faces,'msCopy')
        assert observed==sum(e['part']<2 for e in data),observed
        box('Cloth spine',paper(0,.15,.015),(.006,.282,.002),'msEbony',(ROT,0,0))
        for k in range(12):
            beam('Ring',paper(-.006,.051+k*.018,.017),paper(.006,.051+k*.018,.017),.00086,'msNickel',6)
        for u,n in ((-.182,1),(.082,0),(.124,1),(.147,0)):
            box('Rehearsal flag',paper(u,.285,.012),(.014,.028,.0005),'msGold' if n else 'msRed',(ROT,0,0))
    return observed
def kits():
    bucket();lamphouse();lamphouse(False);return reduction()

