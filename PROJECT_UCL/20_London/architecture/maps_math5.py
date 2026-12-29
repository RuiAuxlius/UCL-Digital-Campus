"""Maths 500 and 505. The number of places follows UCL's room inventory.
The desks, seat backs and upholstery follow the public accessibility photographs.
The two teaching surfaces have different subjects and colour.
"""
from maps_math import *
from maps_graphics import panel,stroke
from maps_life import photocopier,blinds
CENTRES={500:(-9.634,7.973),505:(9.536,8.162)}
SAND='mpParchment'
def prepare():
    # Use physical apertures in the upper facade instead of the old backlight panels.
    tm.daylight=lambda *a,**k:None
    tm.lecture=lecture
    tm.seating_kit=seats
def seats():
    for n in(500,505):
        small=n==500
        with g.prototype('Maths | fixed seat '+str(n)):
            f=O
            for side in(-1,1):
                x=side*.239
                f.b('Anchor plate',x,.107,.021,.06,.227,.041,INK,.003)
                f.b('Support',x,.11,.296,.047,.071,.551,'nIron',.004)
                f.rod('Seat pivot',(x-.028,.026,.352),(x+.028,.026,.352),.039,METAL,9)
                f.rod('Arm',(x,-.128,.367),(x,.185,.446),.026,INK,7)
                f.rod('Bracket',(x,.137,.343),(x,.221,.679),.021,INK,7)
                if not small:
                    f.b('Arm rest',x,-.004,.632,.05,.307,.033,INK,.007)
                    f.b('Pad',x,-.022,.648,.053,.289,.025,'mpFelt',.006)
            h=.359
            f.b('Underside',0,-.013,h-.037,.466,.367,.041,'mpFelt',.009)
            cushion(f,0,-.015,h-.032,.514,.399 if small else .429,.073,.036,'tSoft'if small else SAND)
            cushion(f,0,.16,h+.045,.518,.071,.307,.029,'mpCeramic'if small else'mpParchment',True)
            f.b('Back shell',0,.231,h+.173,.531,.026,.282,'mpBeech' if small else'mpCeramic',.007)
            for x in(-.199,.199):f.rod('Fastener',(x,.221,h+.161),(x,.248,h+.161),.009,METAL,7)
            for k in(-1,1):
                f.b('Desk leg',k*.233,-.42,.347,.029,.059,.68,INK)
            f.b('Housing',0,-.429,.682,.549,.113,.046,'tWire',.004)
            f.b('Desk',0,-.431,.733,.551,.288,.051,'mpBeech' if small else'mpIvory',.006)
            f.b('Lip',0,-.572,.733,.551,.021,.055,'nSoot' if small else'brushedMetal',.003)
            f.b('Pencil ledge',0,-.548,.763,.537,.016,.007,'mpSmoke')
            f.b('Supply recess',-.17,-.474,.761,.121,.086,.011,'mpCharcoal',.004)
            for j in(-1,1):
                for k in(-1,1):
                    f.b('Socket aperture',-.17+.028*j+.012*k,-.462,.767,.005,.012,.002,'mpIvory')
def hall(n):
    x,w=CENTRES[n]
    return floor(5).at(x,9.224,pi)
class RetainedView(Room):
    def cam(self,i,title,eye,target,lens=23):
        if i==532:eye=(3.432,1.727,1.617)
        if i==533:eye=(-3.387,7.574,2.159)
        if i==534:eye=(-3.413,1.763,1.602)
        super().cam(i,title,eye,target,lens)
def lecture(n):
    small=n==500;f=floor(5)
    g.group(D+('05 LT 500'if small else'06 LT 505'))
    H=hall(n)
    x,w=CENTRES[n]
    door=-12.387 if small else 6.712
    dx=x-door
    hall_door(H.at(dx,-.081),1.561 if small else 1.43,'Lecture Theatre',str(n),'tForest',not small,True,True)
    # Each lecture theatre backs on to a stepped bay overlooking Gordon Street.
    side=-1 if small else 1
    H.b('Shared partition',side*w*.5,4.536,1.618,.154,9.247,3.266,'mpIvory')
    H.slab('Ribbed carpet',-w*.5+.076,w*.5-.076,.016,8.871,0,.016,'mpSmoke'if small else'mpFelt')
    for k in(-1,1):
        u=(w*.5-.134)*k
        q=H.at(u,4.383,-k*T)
        q.dado(-4.255,4.379,0,'mpSmoke',.101)
        radiator(q,0,1.886,.523)
        q.b('Service trunk',0,-.041,2.709,8.467,.119,.106,'mpWhite')
        q.b('Conduit',1.616,-.044,1.641,.086,.122,2.181,'mpWhite')
        for i in range(8):q.b('Clip',(i-3.5)*1.067,-.104,2.709,.026,.039,.119,METAL)
        q.b('Dimmer',1.61,-.111,1.291,.123,.079,.242,'mpIvory')
        switch(q,-.737,1.222)
    if small:
        for j in range(3):panel(H.at(-3.779,4.108+j*.817,T),j,.707,1.937)
    else:
        q=H.at(3.896,4.922,-T)
        q.panel(0,0,2.132,1.338,.863,WHITE,METAL)
        for i in range(5):q.b('Frame',-.424+i*.217,-.034,2.129,.017,.034,.792,'mpGrey')
        for j in range(3):q.b('Frame',0,-.033,1.894+.23*j,1.288,.029,.014,'mpGrey')
    # Sixty fixed places in 500, eighty-six in 505. Clear height 0.66 m under the rail.
    rows=6 if small else 8;run=.982 if small else .81;pitch=.551
    n_seats=0
    for j in range(rows):
        count=10 if small or j in(0,7)else 11
        y=2.113+j*run;z=.041+j*(.117 if small else .086)
        H.b('Rake',0,y+run*.5,.5*z,w-.183,run+.002,z,'mpSmoke' if small else'mpFelt')
        H.b('Tread edge',0,y+.024,z+.006,w-.169,.052,.014,'mpParchment')
        for k in range(count):
            xx=pitch*(k-(count-1)*.5)+(.0 if small else-.09)
            v=y+(.673 if small else .589)
            H.ins('Maths | fixed seat '+str(n),xx,v,z)
            if j==0:
                H.b('Modesty panel',xx,v-.559,z+.38,.549,.046,.593,'tSoft'if small else 'mpLine')
                H.b('Low trim',xx,v-.561,z+.078,.552,.064,.025,'mpFelt')
            if (n_seats+n)%11==0:
                H.ins('Maths | marked notebook',xx+.071,v-.417,z+.761,.074,.759)
            if (n_seats+n)%19==0:
                H.ins('Maths | water bottle',xx-.148,v-.467,z+.767,0,.764)
            n_seats+=1
        H.b('Aisle label',-w*.5+.261,y+.138,z+.018,.174,.124,.013,'mpSlate')
    assert n_seats==(60 if small else 86)
    end=2.113+rows*run
    H.b('Top step',0,(8.946+end)*.5,.315,w-.183,8.946-end,.633,'mpSmoke'if small else'mpFelt')
    # Low platform and board with separate pen channels, loudspeakers and screen.
    H.b('Platform',-.586,.838,.114,w-2.851,1.592,.207,'mpSmoke')
    H.b('Edge',-.586,1.618,.222,w-2.83,.054,.027,'mpIvory')
    for s in(-1,1):
        H.b('Edge strip',-.586+s*(w-2.86)*.5,.851,.224,.052,1.601,.023,'mpIvory')
    q=H.at(-.531,.083,pi,.218)
    if small:board500(q)
    else:board505(q)
    podium(q,1.844,-.742,0,'mpIvory')
    taskchair(q,-1.613,-.694,-.153,'tCivic'if small else 'tInk',.962)
    H.b('Screen case',-.538,.219,2.803,4.477,.162,.161,WHITE,.009)
    H.b('Slot',-.531,.232,2.719,4.333,.058,.016,INK)
    H.b('Bulkhead',0,2.482,3.026,w-.066,.336,.441,'mpIvory')
    for y in(3.678,6.524):H.b('Rib',0,y,3.184,w-.081,.278,.153,'mpIvory')
    H.col('Bracket',-.442,4.189,2.931,.035,.519,METAL)
    H.b('Projector',-.442,4.19,2.699,.41,.319,.134,'nWash',.019)
    H.rod('Lens',(-.529,4.034,2.698),(-.529,3.982,2.698),.051,INK,13)
    H.rod('Glass',(-.529,3.986,2.698),(-.529,3.981,2.698),.038,'glass',13)
    for j in range(9):H.b('Vent',-.379+.011*j,4.026,2.697,.006,.017,.079,'nIron')
    clock(q.at(2.862),2.173,.171)
    for i in(-1,1):
        q.b('Speaker',2.41*i,-.084,2.146,.153,.131,.351,INK,.013)
        q.b('Grille',2.41*i,-.16,2.142,.129,.026,.281,'mpFelt')
        q.rod('Cone',(2.41*i,-.175,2.083),(2.41*i,-.185,2.083),.047,'nIron',11)
    q.b('Media port',-1.934,-.067,.341,.247,.092,.193,METAL)
    for i in range(3):
        y=1.226+i*2.669
        for x0 in(-2.332,-.133,2.073):
            strip(H,x0,y,3.192,.254,1.533)
            H.b('Inset',x0,y,3.19,.386,1.666,.011,'mpWhite')
        H.light('Maths '+str(n)+' | fluorescent',-.023,y,2.921,135 if small else 147,w-1.37,1.976,c=(.999,.931,.851))
    H.light('Maths '+str(n)+' | window',0,8.279,2.011,183.,w-1.01,1.526,(0,4.483,.857),(.762,.898,1.))
    H.light('Maths '+str(n)+' | lecturer',-.188,1.673,2.411,26.,3.439,1.015,(-.311,.332,1.713))
    blinds(f,-7.866 if small else 7.868,.398,2.421,1.375,.493)
    return RetainedView(H.x,H.y,H.a,H.z)
def board500(q):
    for j in(-1,0,1):
        q.panel(j*1.452,0,1.508,1.421,1.321,'mpWhite',METAL)
        q.b('Tray',j*1.452,-.09,.891,1.401,.116,.043,METAL)
        for k in range(3):q.b('Marker',j*1.451+.147*k,-.086,.933,.129,.026,.026,(INK,'mpAzure','mpBell')[k])
    q.txt('Fourier series',-.016,-.037,1.877,.146,INK)
    q.txt('sin x  +  sin(3x) / 3',-.002,-.039,1.562,.108,NAVY)
    q.txt('+ sin(5x) / 5 + ...',-.013,-.039,1.353,.101,NAVY)
    for side in(-1,1):
        u=1.45*side
        q.rod('Axis',(u-.612,-.037,1.479),(u+.589,-.037,1.479),.004,INK,5)
        q.rod('Axis',(u,-.037,1.099),(u,-.037,1.914),.004,INK,5)
        for c,m in ((1,'mpOxford'),(3 if side<0 else 11,'mpBell')):
            stroke(q,[(u+.587*k/72,1.479+.296*sum(sin(pi*k/72*j)/j for j in range(1,c*2,2)))for k in range(-72,73)],-.046-c*.001,.011,NAVY if c==1 else m)
def board505(q):
    q.panel(0,-.062,1.456,4.316,1.694,'boardGreen',METAL,.044)
    for j in(-1,1):
        q.b('Slider',j*2.181,-.123,1.444,.046,.124,1.752,METAL)
        q.b('Pulley',j*2.184,-.159,2.212,.082,.132,.109,INK)
    q.txt('Linear systems',-.913,-.104,1.973,.174,WHITE)
    q.txt('dx/dt  =  y',-1.098,-.107,1.598,.154,'mpIvory')
    q.txt('dy/dt  =  -x',-1.087,-.106,1.311,.152,'mpIvory')
    q.txt('x² + y²  =  C',-1.094,-.106,.907,.139,GOLD)
    q.b('Tray',0,-.161,.63,4.381,.174,.056,METAL)
    for j in range(6):q.b('Chalk',-.721+.111*j,-.179,.674,.083,.019,.021,PAPER)
    q.b('Eraser',.684,-.163,.701,.176,.103,.051,'mpHoney')
    q.rod('Axis',(.191,-.102,1.452),(1.834,-.102,1.452),.0063,PAPER,5)
    q.rod('Axis',(1.019,-.102,.781),(1.019,-.102,2.129),.0063,PAPER,5)
    for j in range(4):
        r=.15+j*.139
        stroke(q,[(1.019+r*cos(tau*k/66),1.451+r*sin(tau*k/66))for k in range(67)],-.114,.009,'mpIce'if j%2 else GOLD)
        q.shape('Arrow',[(1.019+r,1.374),(.985+r,1.466),(1.05+r,1.466)],-.137,-.121,WHITE)
def cross():
    g.group(D+'17 Fifth floor / 502 and 503 details')
    f=floor(5)
    # The common-room pigeonholes and a mix of AV desks and silent workspaces
    # are part of the earlier layer. Keep the centre of the route clear.
    for j,(x,y)in enumerate(((9.871,14.215),(9.996,17.443),(9.86,20.777),(9.428,24.345),(5.93,24.351),(2.693,23.212))):
        q=f.at(x,y,.217*j,.793)
        q.ins('Maths | journal',-.191,-.099,.0,r=.376*j,s=.821)
        q.ins('Maths | water bottle',-.219,.357,.0,r=.117*j,s=.886)
        if j in(0,3):q.ins('Maths | pencil cup',.442,-.096)
        if j in(1,2,4):q.ins('Maths | backpack',.714,.63,-.775,r=.269)
    for a in((11.936,13.117),(.468,25.231),(10.858,25.694)):f.ins('Maths | pot plant',*a,.018)
    q=f.at(5.736,16.929,T)
    for i in range(11):
        for j in(-1,1):
            x=.3236*(i-5)
            q.b('Index',x,-.433,1.114+j*.648,.243,.026,.049,INK)
            q.txt(str(i+1+(j+1)*6).zfill(2),x,-.453,1.114+j*.648,.036,'mpIvory')
    for j in(0,2):
        f.ins('Maths | marked notebook',1.512,1.969+2.348*j,.784,r=.27)
    # Dark end trim and illuminated signage set the reference books into a recess.
    f.slab('Library wall',-5.553,-4.103,.309,9.221,.0,3.21,'mpIvory')
    panel(f.at(5.267,5.367,-T),5,2.566)
    f.ins('Maths | backpack',3.431,7.021,.029)
    f.ins('Maths | pot plant',-.74,1.137,.021)
    q=f.at(2.761,8.892)
    photocopier(f.at(4.746,9.159))
    marker=f.at(-1.434,9.451,pi)
    signs(marker,'STUDENT STUDY ROOM',0,1.894,2.638,'mpSlate',.116)
    f.light('Maths | 502 rear sash',5.407,25.993,1.937,147,6.879,1.759,(6.137,22.123,.871),(.812,.896,1.))
    f.walk('Mathematics 502 | student mail to the window',[(7.177,13.662,.013),(7.029,18.634,.013),(7.049,20.945,.013),(6.998,22.051,.013),(7.434,23.197,.013),(7.697,24.851,.013),(7.793,25.386,.013)])
    f.walk('Mathematics 503 | quiet room and library',[(2.551,10.389,0),(.27,10.397,0),(-.784,10.286,0),(-1.311,10.081,0),(-1.432,9.447,0),(-1.432,8.473,0),(-1.788,8.123,.016),(-2.518,8.047,.016),(-3.297,7.866,.016)])
def views():
    f=floor(5)
    for n,i in((500,1456),(505,1460)):
        p=hall(n)
        cam(p,i,'Maths '+str(n)+' | side aisle',(3.428,6.443,2.181),(.324,.423,1.519),19.613,.049,-.481)
        cam(p,i+1,'Maths '+str(n)+' | from the lectern',(-2.604,1.125,1.871),(.461,4.392,1.447),18.021,.041,-.526)
        cam(p,i+2,'Maths '+str(n)+' | teaching board',(-.348,2.683,1.494),(-.526,.114,1.689),17.337,.032,-.441)
        cam(p,i+3,'Maths '+str(n)+' | upholstery and desks',(-3.414,4.031,1.621),(.186,4.989,.917),24.411,.027,-.28)
    cam(f,1464,'Maths 502 | student pigeonholes',(7.869,15.613,1.621),(5.919,17.161,1.342),19.853,.031,-.291)
    cam(f,1465,'Maths 502 | common room and seminar groups',(4.086,21.217,1.634),(8.237,24.159,1.174),18.387,.049,-.402)
    cam(f,1466,'Maths 503 | reading corner',(-.743,7.772,1.627),(-3.746,4.331,1.398),17.793,.026,-.398)
    cam(f,1467,'Maths 503 | study cluster',(-.622,3.279,1.383),(2.989,1.844,1.127),20.257,.031,-.354)
def build():cross();views()
