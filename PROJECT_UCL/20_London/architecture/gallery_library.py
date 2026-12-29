"""Main Library. Continuous stairs and first / second floor circulation.
The floor guides describe the loop from the Portico around the dome, along
Hebrew and Jewish Studies and into the Scandinavian Room, returning by stairs.
"""
from gallery_common import *
from math import dist
ZONE='62 Wilkins / 04 Library / '
def install(w):
    for side,name in ((1,'South'),(-1,'North')):
        for label in ('Cloister','Junction'):
            x,X=sorted([11.917*side,66.767*side])
            cap.excavate('03 Wilkins / '+name+' '+label,(x,7.077,5.258,X,22.576,13.286))
        # North and south double-height junctions rise above the corridor roof.
        x,X=sorted((54.152*side,66.837*side))
        cap.excavate('03 Wilkins / '+name+' Junction',(x,7.052,13.12,X,22.62,15.475))
    # Retain the stone returns of the blockout and open the four doors.
    slab=w.slab
    def cut(n,x,X,y,Y,z,Z,m='wallIvory',b=0):
        if n=='Upper party wall':
            slab(n,x,X,y,Y,13.089,Z,m,b)
            Z=F-.061
        if n=='Landing cheek':Z=H-.169
        if n in ('Gallery ceiling','Upper east landing ceiling'):return
        slab(n,x,X,y,Y,z,Z,m,b)
    w.slab=cut
    for label in ('volumes','downlights','lighting'):
        def strip(*a,_fn=getattr(w,label),**kw):
            if not g.GROUP.endswith('03 Library / Upper landing'):
                if a[0]=='West stair skylight':a=a[:4]+(169.,)+a[5:]
                if a[0]=='Law entrance':a=a[:4]+(128.,)+a[5:]
                return _fn(*a,**kw)
        setattr(w,label,strip)
def service():
    import gallery_timeline as display
    g.group(ZONE+'Book return, laptop lockers')
    q=Room(8.791,17.478,z=F)
    q.b('Linoleum',0,2.943,.006,5.994,5.984,.012,'glStacks')
    q.b('End wall',.032,5.648,1.991,6.07,.169,4.12,'glLatex')
    q.b('Partition',-2.343,4.678,1.998,1.469,2.001,4.12,'glLatex')
    q.wall(-2.819,3.022,0,0,4.145,'glLatex',[(.638,1.673,2.549)])
    f=q.at(.638)
    frame(f,0,0,1.308,1.813,.222,2.606,.084,'glWax',.008,bottom=False)
    board(f,0,-.127,2.897,2.421,.276,'Book returns',.148,'glBlue')
    board(f,-1.617,-.111,1.655,1.109,.506,'Laptop loans',.105,'glUCL')
    q.b('Timber lining',.812,5.545,1.354,3.617,.13,2.689,'glMaple',.008)
    q.b('Inset',.812,5.439,1.391,3.386,.105,2.399,'glLatex')
    for i,x in enumerate((-.245,1.909)):
        p=q.at(x,5.339)
        p.b('Machine body',0,-.13,1.082,1.02,.362,1.952,'glGrey',.024)
        p.b('Touch bezel',0,-.326,1.529,.571,.057,.417,'glCoffin',.014)
        p.b('Returns',0,-.362,1.532,.522,.022,.37,'tMist')
        p.b('Scan',0,-.379,1.513,.117,.016,.106,'glLake')
        p.txt('UCL',.136,-.383,1.661,.054,'glUCL')
        p.b('Book opening',0,-.327,1.102,.728,.041,.141,'glInk',.014)
        p.b('Shelf',0,-.42,.968,.892,.371,.039,J,.011)
        p.b('Plinth',0,-.177,.178,1.036,.382,.303,'glInk')
        p.b('Strip',0,-.326,1.918,.958,.018,.031,'glStrip')
        placard(p,.0,-.323,.687,.349,.219,'glPaper','glInk','Returns',.038)
    q.txt('Return your books',.834,5.372,2.282,.173,'glInk')
    p=q.at(2.811,2.603,-T)
    p.b('Laptop loans',0,0,1.101,3.132,.318,2.209,'glStone')
    for i in range(6):
        for j in range(10):
            x=(i-2.5)*.502;z=.197+j*.191
            p.b('Locker',x,-.186,z,.492,.06,.182,'glLatex',.006)
            p.b('Indicator',x+.169,-.223,z,.035,.011,.027,'glLED'if(i+j)%3 else 'glLake')
            p.b('Vent',x-.072,-.223,z,.219,.013,.024,'glGrey')
    board(p,0,-.179,2.153,2.396,.181,'Laptop loans',.109,'glUCL')
    q.light('Returns | window',.35,2.344,3.841,161.,3.894,3.117)
    notice(q.at(-1.532,3.978,T),'Borrowing and renewing',1.634,4,'glPacifica')
    q=Room(-8.97,21.597,z=F)
    q.b('Lift wall',0,0,2.053,5.837,.263,4.121,'glLatex')
    q.b('Car',.346,-.18,1.313,2.492,.196,2.656,'glGrey')
    for i in(-1,1):
        q.b('Doors',.346+i*.508,-.291,1.229,.992,.054,2.419,J)
        q.b('Reed',.346+i*1.119,-.297,1.227,.214,.14,2.422,'glInk')
    q.b('Landing indicator',.348,-.297,2.528,.416,.046,.127,'glInk')
    q.txt('1',.347,-.321,2.526,.103,'glLED')
    q.b('Call button',1.859,-.157,1.137,.141,.056,.234,'glInk')
    q.txt('▲',1.86,-.186,1.132,.07)
    for x in(-11.51,):
        for j in range(2):
            p=Room(x,20.391-1.443*j,T,F)
            p.ins('W · books '+str(j),0,0,0,s=(.751,1,.985))
    q.light('Library | lift landing',0,-2.147,3.871,94.,3.347,3.4)
    q=Room(-9.013,8.963,pi,(F+G)/2)
    # Shallow case on the half landing of the entrance stair.
    q.b('Landing case',0,.087,1.522,3.752,.255,1.911,'glInk',.017)
    q.b('Linen',0,-.052,1.536,3.467,.049,1.682,'glBone')
    q.b('Glazing',0,-.201,1.518,3.579,.015,1.826,'clearPane')
    frame(q,0,-.133,1.518,3.74,.19,1.957,.079,'glWalnut')
    display.portico(q.at(-.871,-.082,z=1.55),1.473,.976)
    display.folio(q.at(.778,-.086,z=1.527),1.093,.792,5)
    q.txt('UCL Special Collections',0,-.099,2.181,.104,'glInk')
    for x in(-.847,.732):placard(q,x,-.094,.909,.591,.253,'glPaper','glInk','Archive',.034)
    q.light('Library | half landing case',0,-1.128,2.689,34.,2.36,.617,(0,0,1.047))

# Stair width 1.36 m. A turn of ten winders joins the two straight flights.
R=1.058
WW=.696
DY=.281
NUM=9
CURVE=10
NSTEP=2*NUM+CURVE
RISE=(H-F)/NSTEP
STOP=NUM*DY
SOUTH=Room(9.131,11.002,z=F)
NORTH=Room(-51.183,11.032,z=F)
def treads(f,title,timber=False):
    g.group(ZONE+title)
    iron='glWalnut'if timber else 'glCoffin'
    top='glWax'if timber else 'glFawn'
    nosing='glGilt'if timber else 'glInk'
    def profile(i,r):
        if i<=NUM:return r,(NUM-i)*DY
        if i>NUM+CURVE:return -r,(i-NUM-CURVE)*DY
        a=pi*(i-NUM)/CURVE
        return r*cos(a),-r*sin(a)
    for i in range(NSTEP):
        edge1,edge2=[profile(i,a) for a in (R-WW,R+WW)]
        edge3,edge4=[profile(i+1,a)for a in (R+WW,R-WW)]
        z=RISE*(i+1)
        f.poly('Tread core',[edge1,edge2,edge3,edge4],z-RISE-.044,z-.031,iron)
        f.poly('Turned step',[edge1,edge2,edge3,edge4],z-.032,z,top)
        f.rod('Contrast',(*edge1,z-.007),(*edge2,z-.007),.017,nosing,7)
        for r in (R-WW+.061,R+WW-.061):
            x,y=profile(i+.5,r)
            f.col('Baluster',x,y,z+.462,.015 if not timber else .023,.942,iron,8)
            if timber:
                for d,l in ((.766,.037),(.221,.029),(.523,.032),(.81,.034)):f.col('Bead',x,y,z+d,l,.048,'glAsh',8)
                u,v=profile(i+.014,r)
                f.col('Baluster',u,v,z+.436,.017,.927,iron,8)
            for s,n,m in ((.071,.024,iron),(.914,.016,iron),(.988,.043,iron)):
                f.rod('Swept rail',(*profile(i,r),z+s-RISE),(*profile(i+1,r),z+s),n,m,9)
    for x in (R-WW+.062,R+WW-.062,-R+WW-.062,-R-WW+.062):
        z=H-F if x<0 else 0.
        f.col('Newel',x,STOP,z+.499,.047,1.092,iron,9)
        f.ball('Finial',x,STOP,z+1.076,.077,iron,9,5)
    q=f.at(z=H-F)
    q.b('Guarding',R,STOP+.109,.521,2.178,.033,1.033,'clearPane')
    q.rod('Upper rail',(-R+WW+.061,STOP+.111,1.064),(2.119,STOP+.111,1.064),.046,iron,9)
    for i in range(19):
        q.col('Infill',-.291+i*.133,STOP+.109,.511,.014,1.026,iron,7)
    f.b('Rear',0,-2.319,3.821,4.974,.149,7.872,'glCove')
    for s in(-1,1):
        f.b('Cheek',s*2.177,.182,3.861,.176,4.694,7.847,'glLatex')
        f.b('Guard return',s*2.041,.203,4.898,.137,4.498,1.146,iron)
    f.b('Abutment',0,STOP,5.365,.357,.21,1.933,'glLatex')
    for i in (0.,1.):
        h=1.684+i*3.719
        f.b('Sconce',0,-2.211,h,.628,.206,.187,J,.004)
        f.b('Opal glass',0,-2.164,h+.109,.546,.193,.146,'glStrip',.016)
        f.light('Reading stair | opal',.05,-1.956,h+.216,54.,1.466,1.478,(0,1.74,h-.544))
    f.light('Reading stair | roof',0,.916,7.427,78.,2.411,3.188)
    board(f.at(0,STOP,pi),-R,-.046,2.511,1.939,.264,'Scandinavian'if timber else 'History  ·  Floor 2',.129,'glWalnut')
    for s in(-1,1):
        f.col('Sign rod',R+.626*s,STOP-.041,3.391,.013,1.569,J,6)
    if not timber:
        board(f.at(2.034,1.107,-T),0,-.054,2.714,1.498,.379,'2     History',.201,'glBlue')
        for j in range(9):
            x=-1.073+j*.247
            f.b('Landing rail',x,-2.184,2.259,.093,.113,.214,'glStone')
            f.b('Landing rail cap',x,-2.242,2.291,.036,.043,.116,'glCove')
    # A rounded walking line follows the actual winder geometry.
    return [f.p(*profile(i,R),RISE*i)for i in range(NSTEP+1)]
def floor_cut(f):
    # Opening is matched to the first and last risers, leaving room for guard ends.
    x=f.x;y=f.y
    O.slab('Floor return',x-2.182,x+2.182,y-2.329,y-1.821,H-.161,H,'glWax')
    for i in(-1,1):
        a,b=sorted((x+i*1.762,x+i*2.178))
        O.slab('Stair reveal',a,b,y-1.821,y+STOP,H-.161,H,'glWax')
def bridge():
    g.group(ZONE+'Bridge around the dome')
    # The bridge is cantilevered behind the upper east window, clear of its cill.
    for s in(-1,1):
        a,b=sorted((s*6.228,s*12.113))
        O.slab('Upper gallery',a,b,13.531,23.579,H-.203,H,'glStacks')
        O.slab('Soffit',a,b,13.531,23.579,H-.219,H-.174,'glLatex')
        O.slab('Ceiling',a,b,8.69,23.484,13.213,13.326,'glCove')
        O.poly('Canted landing',[(s*2.456,21.702),(s*6.232,21.702),(s*6.232,17.931)],H-.194,H,'glWax')
        O.poly('Canted ceiling',[(s*2.456,21.702),(s*6.232,21.702),(s*6.232,17.931)],13.186,13.303,'glCove')
        O.slab('Wall standing',a,b,23.51,23.659,H,13.232,'glCove')
        if s<0:
            O.slab('Upper north lobby',a,b,8.619,13.536,H-.203,H,'glStacks')
            O.slab('Soffit',a,b,8.619,13.536,H-.221,H-.174,'glLatex')
            for j in range(2):O.slab('Balcony rail',a,b,11.768+j*.421,11.833+j*.421,H+.089,H+1.174,'glAsh')
            O.slab('Lobby partition',a,b,12.91,13.081,H,13.29,'glLatex')
            notice(Room(-8.927,13.141,pi,H),'Hebrew & Jewish Studies',2.879,9,'glLake')
        else:
            floor_cut(SOUTH)
            O.slab('Shoulder wall',a,SOUTH.x-2.183,8.619,13.543,H-.149,H,'glStacks')
            O.slab('Shoulder wall',SOUTH.x+2.179,b,8.619,13.543,H-.149,H,'glStacks')
        for y in(15.351,19.676):
            O.light('Library | upper gallery',s*9.133,y,12.983,89.,3.938,4.249)
            strip(O,s*9.133,y,13.145,.361,1.981,'glStrip')
        O.light('Library | lobby',s*9.208,15.581,H-.391,99.,3.607,3.463)
        strip(O,s*9.208,15.581,H-.226,2.344,.217,'glStrip')
        # Neutral surround and labels on the four main doorways.
        for z,t in ((F,'Literature'if s<0 else 'Philosophy'),(H,'Hebrew and Jewish Studies' if s<0 else 'History')):
            q=Room(s*11.978,Y,-s*T,z)
            q.wall(-2.634,2.634,0,0,3.516,'glLatex',[(0,2.159,2.719)])
            frame(q,0,-.023,1.387,2.329,.267,2.774,.083,'glWax',.007,bottom=False)
            board(q,0,-.143,2.941,2.576,.323,t,.146,'glBlue')
            for i in(-1,1):
                p=q.at(i*1.114,.117,-i*T)
                p.b('Glazed door edge',-.536*i,0,1.285,1.068,.065,2.576,'glWax',.009)
                p.b('Glass panel',-.537*i,-.047,1.436,.786,.019,1.628,'glass')
                p.b('Glazed door edge',-.76*i,-.064,1.136,.029,.037,.486,'glGilt')
                p.b('Protection',-.537*i,-.056,.189,.917,.023,.224,J)
            placard(q,1.619,-.103,1.618,.524,.737,'glPaper','glInk','UCL',.061)
        # Rear wall and cases on the north and south approaches.
        wall=Room(11.726*s,20.198,-s*T,H)
        wall.b('Panel',0,.011,1.716,5.986,.154,3.456,'glBone')
        board(wall,0,-.118,2.45,1.995,.247,'Facilities',.133)
        hall_door(wall.at(-.482,-.079),1.072,'Facilities','2',colour='glAsh',open=False,single=True)
        O.slab('Bridge threshold',s*5.372-.988,s*5.372+.988,21.804,23.596,H-.194,H,'glWax')
    O.slab('Ash bridge',-6.241,6.241,21.703,23.664,H-.179,H,'glWax')
    O.slab('Bridge soffit',-6.241,6.241,21.705,23.658,H-.198,H-.151,'glCove')
    O.slab('East balustrade',-5.943,5.943,23.626,23.713,H,H+.998,'clearPane')
    for x in(-6.04,-3.471,-.901,.901,3.471,6.04):
        O.col('Post',x,23.624,H+.521,.027,1.069,J,12)
    O.rod('Bridge rail',(-6.127,23.624,H+1.041),(6.127,23.624,H+1.041),.047,'glWalnut',12)
    O.slab('Ceiling',-6.378,6.378,21.699,26.728,13.178,13.312,'glLatex')
    O.slab('Dome sill',-2.678,2.678,21.453,21.688,H,10.335,'glCove')
    for s in(-1,1):
        O.slab('Bridge side',s*4.05-1.654,s*4.05+1.654,21.417,21.709,H,13.224,'glLatex')
        O.slab('Gallery wall',s*4.41-.111,s*4.41+.111,23.724,26.489,H-.209,13.224,'glLatex')
        strip(O,s*3.183,22.543,13.157,1.786,.234,'glStrip')
        O.light('Gallery | bridge',s*3.183,22.586,12.876,58.,3.531,1.738)
        # The diagonal cuts to the octagon create small triangular alcoves.
        for z in(F,H):
            for y in(19.123,):
                p=Room(s*7.016,y,s*T,z)
                p.ins('W · books '+str(int(s+1)%3),0,0)
                if z==H:p.ins('W · books 1',s*1.914,0)
def extension():
    import gallery_stacks as stacks
    if not any(k[0]=='Tutorial • desktop PC' for k in g.DATA):prototypes()
    bridge();service();treads(SOUTH,'Black iron stair');treads(NORTH,'North landing • timber stair',True)
    stacks.ranges()
def asc(f):
    pts=[]
    for j in range(NSTEP+1):
        if j<=NUM:x,y=R,(NUM-j)*DY
        elif j>NUM+CURVE:x,y=-R,(j-NUM-CURVE)*DY
        else:x,y=R*cos(pi*(j-NUM)/CURVE),-R*sin(pi*(j-NUM)/CURVE)
        pts.append(f.p(x,y,j*RISE))
    return pts
def views():
    import gallery_stacks as stacks
    south=asc(SOUTH);north=asc(NORTH)
    path('Main Library • Returns and History stairs',[(3.61,Y,F),(6.462,Y,F),(8.923,Y,F),(9.812,15.15,F),(10.187,14.427,F)]+south+[(8.079,14.378,H),(8.413,15.018,H),(9.22,Y,H),(11.42,Y,H)])
    path('Main Library • the bridge behind the dome',[(11.976,Y,H),(9.861,Y,H),(9.102,15.604,H),(8.531,16.297,H),(8.51,21.861,H),(8.168,22.541,H),(7.58,22.748,H),(0,22.748,H),(-7.603,22.748,H),(-8.16,22.539,H),(-8.485,21.894,H),(-8.507,16.57,H),(-8.923,15.763,H),(-9.731,15.529,H),(-12.513,Y,H)])
    path('Main Library • the wooden stairs to English', [(-55.063,Y,H),(-53.05,Y,H),(-52.364,15.27,H),(-52.241,14.586,H)]+north[::-1]+[(-50.132,14.617,F),(-49.861,15.207,F),(-49.075,15.547,F),(-47.462,Y,F)])
    path('Main Library • book returns and laptop loans',[(6.734,Y,F),(8.754,15.502,F),(9.237,15.764,F),(9.437,16.568,F),(9.437,18.712,F),(9.279,20.837,F),(8.681,21.377,F)])
    O.cam(715,'Main Library · ascending to History',(9.748,15.665,F+1.719),(9.267,10.891,F+2.398),20.239)
    O.cam(716,'Main Library · glass bridge to the Flaxman Gallery',(.326,21.839,H+1.623),(-.517,15.137,7.934),18.423)
    O.cam(717,'Main Library · upper view of Donaldson',(0,23.223,H+1.527),(0,41.561,D+1.129),28.63)
    O.cam(718,'Main Library · book returns',(9.018,18.769,F+1.613),(9.957,22.634,F+1.377),19.376)
    stacks.views()
