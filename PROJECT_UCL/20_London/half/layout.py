"""Under the Apron • supplementary half pit, Bloomsbury Theatre.
Venue guide gives the use and approx. capacity. This is an arrangement study
within the lower half of the documented apron profile. No claim of a survey.
Never modifies the frozen negative or the existing 3-scene orchestra file.
"""
from pathlib import Path
import sys
F=Path(__file__).resolve().parent
sys.path[:0]=[str(F.parent/'tools'),str(F.parent/'fronts')]
from pit_probe import *
import indicator
import pit_keys as pk,pit_strings as ps,pianola
from math import pi,tau,sin,cos,asin,sqrt,atan2
X,A,H,L,B=pit.X,pit.A,pit.H,pit.LOW,pit.BACK
APRON='81    Half orchestra'
MUSIC='82    Playback'
DARK='83    Proscenium cloth'
ROOM='84    Rehearsal'
DECK='85    Study base'
POSITION=(-1.476,74.332)
AXIS=.0118
HUB=.726
CONSOLE='Pit • Keys'
# Key stems are in their own local space. Only the actual pivot rotates.
class Clavier(pk._F3):
    def __init__(self):
        super().__init__();self.n=0;self.t=0;self.steps={}
    def rr(self,x,y,z,w,d,h,r,mat,n=2,rim=0,title='Rounded casing'):
        if title=='Piano case':z=.6705;h=.063
        return super().rr(x,y,z,w,d,h,r,mat,n,rim,title)
    def box(self,x,y,z,w,d,h,mat,title='Casework'):
        if title=='Keybed':z=.7022
        if title=='Lip':z=.696
        if title=='Rail':z=.699
        if title=='Felt':y=.01715
        super().box(x,y,z,w,d,h,mat,title)
    def surface(self,points,faces,mat,title='Machined section',smooth=False):
        if title not in ('Ivory manual','Front','Sharps and flats'):
            return super().surface(points,faces,mat,title,smooth)
        if title=='Ivory manual':
            self.last=WHITE[self.n];self.n+=1
        if title=='Sharps and flats':
            self.last=BLACK[self.t];self.t+=1
        midi=self.last
        if midi not in self.steps:
            x=np.asarray(points)[:,0]
            self.steps[midi]=(float(x.min()+x.max())*.5,AXIS,HUB)
        u,v,w=self.steps[midi]
        with g.prototype(key(midi)):
            g.mesh(title,[(x-u,y-v,z-w)for x,y,z in points],faces,mat,smooth)
def key(m):return 'Note %03d • '%m+pianola.note_name(m)
WHITE=[n for n in range(21,109)if not pianola.key_type(n)]
BLACK=[n for n in range(21,109)if pianola.key_type(n)]
def keys():
    normal=pk.W;pk.W=Clavier()
    try:
        with g.prototype(CONSOLE):pk._keys()
        steps=pk.W.steps.copy()
    finally:pk.W=normal
    assert set(steps)==set(range(21,109))
    return steps
def swing(m):return asin(.00652/(AXIS+.0904)) if m in BLACK else asin(.00891/(AXIS+.1459))
def tracks():
    for m,notes,q in pianola.tracks():
        h=.00825 if m in BLACK else .00991
        distance=(.276 if m in BLACK else .37)-pianola.PIVOT
        if len(q):q[:,1]*=swing(m)/asin(h/distance)
        yield m,notes,q
def rail(steps):
    u,v=POSITION
    g.group(MUSIC+' / Keyboard • balance rail')
    for m,(x,y,z)in sorted(steps.items()):
        show.place(key(m),u+x,v+y,z=L+z)
def station(group,label,x,y,r=0.,distance=.593):
    name='%02d  %s'%(len(PLAN)+1,label)
    PLAN.append((name,x,y,r))
    g.group(APRON+' / '+group+' / '+name)
    show.place(desk.CHAIR,x,y,r)
    u=x-sin(r)*distance;v=y+cos(r)*distance
    show.stand(u,v,r,focus=True)
def string_case(n,x,y,r):
    g.group(APRON+' / Instruments')
    show.place(ps.NAMES[n],x,y,r)
def screen(x,y,r=0):
    # Rehearsal clock with three groups of segments and a fader shelf.
    f=pk._F3((X+x,y,L+1.429),g.matrix(r))
    f.rr(0,0,0,.437,.039,.266,.009,'pitBlack',2,.004)
    f.rr(0,-.0205,.002,.423,.003,.251,.008,'msEnamel',3)
    f.box(0,-.02285,.005,.403,.002,.228,'pkScreenGlass')
    indicator.screen(f)
    f.box(.187,-.023,-.119,.008,.002,.002,'pkMintLED')
    f.box(0,.037,0,.121,.034,.106,'pkSlateSteel')
    f.box(0,.048,.221,.025,.032,.391,'pkBlackSteel')
    f.box(0,.05,.48,.118,.104,.014,'pkChromeSteel')
    for u in (-.045,.045):
        f.rod((u,.05,.483),(u,.05,.466),.007,'pkNickelSteel',6)
    for j,m in enumerate(('orCable','pkFeltCloth')):
        k=j*.013
        f.cable([(-.122+k,.021,-.044),(-.11+k,.054,-.05),(-.072+k,.06,.053),
                 (.002+k,.067,.091),(.001+k,.069,.25),(.001+k,.071,.46)],.0037,m)
    for z in (.112,.234,.329,.411):f.box(.002,.066,z,.031,.018,.004,'orDado')
    f.rr(0,-.005,-.144,.484,.084,.009,.004,'pkBlackSteel')
    f.rr(.058,-.006,-.164,.116,.073,.032,.004,'pkBlackSteel')
    for i,c in enumerate(('orCable','pkAmberLED','pkRedLED','pkMintLED')):
        f.box(.081+.008*i,-.044,-.163,.004,.002,.003,c)
def fly():
    g.group(ROOM+' / Service battens')
    for i,u in enumerate((-4.193,-1.722,1.517,4.076)):
        f=pk._F3((X+u,74.273,H-.191))
        f.rr(0,0,0,1.197,.079,.042,.012,'msBlack',4,.003)
        f.rr(0,-.017,-.019,1.139,.034,.014,.008,'orLamp',3)
        for v in (-.408,.408):
            f.box(v,0,.021,.021,.036,.048,'orRolled')
            f.box(v,0,.061,.049,.084,.014,'orPlate')
        api.area('Warm return',f.p(0,-.013,-.032),10.9,1.01,.109,
           (X+u*.845,74.912,L+.426),(1.,.771,.587))
        api.area('Edge',f.p(0,-.043,-.04),5.12,.731,.056,
           (X+u*.91,73.285,L+.817),(.576,.726,1.))
    f=pk._F3((X,75.333,L+1.686))
    f.rr(0,0,0,.423,.053,.109,.006,'orDado',2)
    f.rr(0,-.028,0,.386,.008,.084,.004,'pitBlue',2)
    for t in (-.124,.124):f.box(t,-.034,0,.0023,.004,.078,'orPocket')
    api.area('Blue return',f.p(0,-.05,0),3.81,.394,.072,(X,73.21,L+.818),(.467,.652,1.))
def practical():
    # Folded headphones and a two-arm clip light fastened to the keyboard.
    g.group(APRON+' / Keyboard and rehearsal desk')
    u,v=POSITION;f=pk._F3((X+u,v,L))
    for s in (-1,1):
        a=-.085+s*.187
        f.rr(a,.386,1.058,.027,.051,.036,.004,'pkBlackSteel')
        f.cable([(a,.397,1.061),(a,.431,1.118),(a,.424,1.206),(a-s*.034,.345,1.243),
                 (a-s*.081,.241,1.236),(a-s*.082,.205,1.213)],.0047,'pkOnyxRubber',7,5)
        f.rod((a-s*.082,.205,1.205),(a-s*.082,.205,1.224),.0076,'pkBrushedSteel',10)
        f.rr(a-s*.082,.208,1.195,.157,.038,.021,.008,'pkSlateSteel',3,.002)
        f.rr(a-s*.082,.205,1.184,.146,.023,.005,.003,'orLamp',3)
        api.area('Reader • clamp',f.p(a-s*.082,.205,1.174),.618,.136,.031,
            f.p(a-s*.09,.338,.966),(1.,.836,.641))
def patch():
    g.group(APRON+' / Listening')
    for x in (-3.322,-1.478,1.576,3.472):screen(x,75.248)
    for s in (-1,1):
        screen(s*5.24,pit.cheek(5.24)-.129,-s*.642)
        # Slender timber acoustic slats follow the rear edge, returned round
        # the six posts. Ceiling battens reveal the actual headroom.
        for j in range(66):
            u=s*(.768+j*.0574)
            if min(abs(abs(u)-v) for v in (2.419,4.196))<.127:continue
            g.box('Absorber batten',(X+u,75.377,L+1.017),(.029,.042,1.719),'orOak')
        g.group(ROOM+' / Raked soffit')
        for j in range(8):
            u=s*(.35+j*.639)
            a=pit.arc1(u)+.11;b=pit.cheek(u)-.229
            g.box('Ceiling grid',(X+u,(a+b)/2,H-.146),(.037,b-a,.046),'orFrame')
        g.group(APRON+' / Listening')
        f=pk._F3((X+s*.097,75.377,L+1.394))
        f.rr(0,0,0,.241,.015,.073,.006,'orDado')
        f.rr(0,-.008,0,.227,.003,.065,.005,'orPocket')
        f.rr(0,-.011,0,.062,.002,.019,.002,'orGrip')
        for a in (-.106,.106):
            f.rod((a,-.011,0),(a,-.008,0),.003,'orPlate',7)
PLAN=[]
def arrange():
    assert not PLAN
    desk.kits()
    for j in (0,1,2,3):ps.make(j)
    steps=keys()
    # Preserve the keyboard book rest model in the base production, but
    # put its parts in this capsule's own collection.
    before=show.GEAR;show.GEAR=APRON+' / Keyboard and rehearsal desk'
    try:show.placekeys(*POSITION,0)
    finally:show.GEAR=before
    rail(steps)
    PLAN.append(('01  Keys and director',POSITION[0]+.025,POSITION[1]-.56,0.))
    for k,(x,lab,a)in enumerate(((-2.752,'Violin',.035),(-3.693,'Violin',.208),
        (1.124,'Winds',-.018),(2.212,'Reeds',-.07),(3.251,'Brass',-.08))):
        station('Downstage',lab,x,pit.arc1(x)+(.446 if k==1 else .417 if k==4 else .427),a,.533 if k in (1,4) else .593)
        station('Upstage',lab,x+(.311 if k==1 else .086),74.532 if k==1 else 74.481 if k==4 else 74.409,0 if k==1 else a,.556)
    for s,instrument in ((-1,'Strings'),(1,'Brass')):
        station('Return',instrument,4.461*s,73.906,.37*s)
        station('Return',instrument,5.353*s,74.037,.68*s)
    string_case(1,-4.643,74.939,.08)
    string_case(0,-1.322,73.259,.047)
    string_case(3,1.671,73.629,-.129)
    string_case(2,2.805,74.195,.15)
    practical();patch();fly()
    return steps
def masking():
    # Optional study infill only. The raised house in Orchestra.blend
    # already has a face curtain in the removable front rows collection.
    g.group(DARK+' / House')
    for j in range(80):
        a,b=(j-40)*.1592,(j-39)*.1592
        pit.strip('Apron return • temporary',pit.arc1,.022,.055,L,H-.128,'orPocket',a,b,1)
        if j%3==1:pit.strip('Stile',pit.arc1,.055,.068,L+.05,H-.167,'orShadow',a,a+.019,1)
def cutaway():
    g.group(DECK+' / Profile')
    # The plate is visible only in the open teaching section. Its shape
    # matches the double apron lower leaf on the actual model.
    grid=sorted(set([-4.565,4.565]+list(np.linspace(-6.348,6.348,93))))
    for a,b in zip(grid,grid[1:]):
        pit.sweep('Carpet',a,b,lambda x:pit.arc1(x)+.02,lambda x:pit.cheek(x)-.016,L-.021,L,'orLino',1)
        pit.strip('Nosings',pit.arc1,.02,.044,L-.16,L-.02,'orFrame',a,b,1)
        pit.sweep('Base',a,b,lambda x:pit.arc1(x)+.043,lambda x:pit.cheek(x)-.017,L-.162,L-.021,'orBaffle',1)
        pit.strip('Recessed reveal',pit.arc1,.025,.032,L-.061,L-.052,'orStrip',a,b,1)
    for a,b in ((-6.348,-4.565),(-4.565,4.565),(4.565,6.348)):
        pit.strip('Backing',pit.cheek,.015,.101,L-.143,H-.151,'orShadow',a,b,1)
    for u in (-4.196,-2.419,-.644,.644,2.419,4.196):
        g.box('Apron column',(X+u,75.273,L+.934),(.162,.144,1.869),'orFrame')
        g.box('Plate',(X+u,75.262,L+.024),(.208,.179,.048),'orRolled')
if __name__=='__main__':
    print('X, L, A, H',X,L,A,H)
    stops=arrange();cutaway()
    print(len(PLAN),'stations',len(stops),'keys',len(g.REFS),'instances',len(g.DATA),'parts',len(api.AREAS),'lights')
    print(sum(len(q)for m,n,q in tracks()),'curve points')
