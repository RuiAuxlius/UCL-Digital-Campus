"""Wilkins screen masonry. Profiles, modelling of cast leaves, carved wreaths,
true rustication channels and two dentil sizes. See the 1828 contracts, Survey
of London chapter 1, and the completed project photograph 031.
"""
from cornice import *
from math import atan2

def blade(f,x,t,z,w,h,rise,m=CARVE,a=0.,label='Carved bay leaf'):
    # A ridge and two shallow scallops. Sections overlap at the heel.
    c=cos(a);s=sin(a)
    rings=[]
    for y,wide,d in ((0,.14,0),(.22,.78,.41),(.51,1,.78),(.78,.63,.951),(1,.018,1.09)):
        row=[]
        for k,b in ((-1,.0),(-.33,.13),(0,.49),(.33,.13),(1,.0)):
            u=k*wide*w*.5;v=h*y
            row.append((x+u*c-v*s,t+rise*(d+b*wide),z+u*s+v*c))
        rings.append(row)
    panel(f,label,rings,m,True)

def wreath(f):
    # The Survey drawing shows downward-pointing leaves, a rounded midrib,
    # seed balls between the shoots and a flat, curled knot at the crown.
    rng=Random(1828)
    for side in (-1,1):
        def xy(t,r,y):return (r*side*sin(t),y,1.073*r*cos(t))
        stem=[xy(.103+j*(pi-.119)/16,.117,.114)for j in range(17)]
        tube(f,stem,[.016+.006*sin(j*pi/16)for j in range(17)],CARVE,7,'Laurel')
        for j in range(10):
            start=.097+j*.281+rng.uniform(-.041,.041)
            for k in (-1,1):
                length=.461+rng.uniform(-.09,.074)
                lateral=rng.uniform(.039,.049)
                score=rng.uniform(.008,.018)
                path=[]
                for u,spread,h in ((0.,.087,0),(.225,.753,.421),(.544,1.,.811),(.787,.619,.999),(1.,.052,.633)):
                    angle=start+u*length
                    a=.119+k*(.009-.013*sin(u*pi*1.558))+.002*cos(angle*2.3)
                    t=.143+.018*h+.004*sin(1.853*j+k)
                    row=[]
                    for m,d in [(-1.,-.49),(-.485,-.11),(-.074,.37),(.43,.013),(1.,-.53)]:
                        radius=a+m*.419*lateral*spread
                        row.append(xy(angle+.016*k*m,radius,t+score*d))
                    path.append(row)
                panel(f,'Laurel',path,CARVE if (j+k)%4 else 'wcLeaf',True,rev=side>0)
            if j%2==0:
                t=start+.396
                g.sphere('Berry',f.p(*xy(t,.132,.157)),(.0098,.0092,.0097),'wcLeaf',8,5)
        # Narrow overlapping ribbons turn through the crown. Vary the return
        # so the two halves do not meet in a single mirrored spike.
        strip=[]
        for i,(x,z) in enumerate(((.0,.123),(.016,.118),(.032,.118),(.047,.131),
                            (.062,.146),(.079,.144),(.092,.138),(.112,.147))):
            t=.163+.009*cos(i*1.48+.781*side)
            v=z+.0027*sin(i*1.897+side)
            strip.append([(x*side,t-.002,v-.007),(x*side,t+.003,v),(x*side,t-.002,v+.007)])
        panel(f,'Ribbon',strip,'wcLeaf',True,rev=side>0)
        tube(f,[(.0,.161,.13),(.01*side,.171,.141),(.023*side,.17,.146),
                (.034*side,.162,.141),(.023*side,.158,.127)],.0055,CARVE,6,'Tied bow')
    g.sphere('Knot',f.p(0,.167,.125),(.021,.018,.016),CARVE,10,6)

def eggs(f,l,r,t,z,height,count,m=CARVE):
    """A row of eggs and darts with an open half-shell and pointed leaves."""
    pitch=(r-l)/count
    for j in range(count):
        c=l+(j+.5)*pitch;rails=[]
        for v,a,depth in ((0,.041,.04),(.113,.15,.18),(.368,.239,.314),(.69,.27,.368),(.98,.24,.28)):
            rails.append([(c+pitch*a*k,t+height*depth*d,z+v*height)
                for k,d in ((-1,-.048),(-.691,.76),(0,1),(.691,.76),(1,-.048))])
        panel(f,'Egg',rails,m,True)
        # A moulded shell below, terminating in a spear between adjacent eggs.
        path=[(c+u*pitch,t+height*(.146+v*.094),z+v*height)
              for u,v in ((-.36,1),(-.35,.64),(-.29,.27),(-.164,.069),(0,.019),(.164,.069),(.29,.27),(.35,.64),(.36,1))]
        tube(f,path,height*.057,m,5,'Shell')
        if j==count-1:continue
        c+=.5*pitch
        panel(f,'Dart',[[(c+u*b*pitch,t+h*height,z+v*height)for u,h in ((-1,.046),(0,.267),(1,.046))]
                        for v,b in ((.044,.014),(.34,.16),(.91,.088),(.99,.11))],m)

def capital_face(f,l,r,depth,count):
    w=(r-l)/count
    # The repeated units in 031 have prominent curling heads, a deep black
    # incision below the tongue, lobed leaves and a distinct second course.
    for j in range(count):
        c=l+w*(j+.5)
        # Recessed ground and rolled edges at the seams of the four leaves.
        # Broad upper parts turn forward over a narrow shadow undercut. Each
        # half has four divided lobes pointing down from the centre stalk.
        for side in (-1,1):
            raised=[(c+side*w*h,depth+d,z) for h,d,z in
                    ((.461,.003,.031),(.448,.014,.103),(.427,.026,.16),
                     (.416,.047,.192),(.419,.064,.209))]
            tube(f,raised,[.006,.008,.009,.011,.009],CARVE,6,'Slender rising rib')
            for k in range(4):
                dz=(.083,.123,.156,.187)[k]
                base=depth+(.008,.012,.018,.021)[k]
                length=(.073,.079,.072,.068)[k]
                angle=-(pi-.718-.037*k)*side
                blade(f,c+side*.003,base,dz,.292*w,length,.012+.001*k,CARVE,angle,'Split lobe')
                # Recessed veins, separated at the outer ends.
                tube(f,[(c+.011*side,base+.009,dz-.006),
                    (c+.029*side,base+.013,dz-.019),
                    (c+.041*side,base+.014,dz-.038)],[.0041,.0044,.0024],'wcLeaf',5,'Vein')
        tube(f,[(c,depth+d,z)for d,z in ((.011,.027),(.016,.117),(.027,.17),(.051,.21))],
             [.005,.007,.008,.012],'wcLeaf',6,'Central stem')
        for side in (-1,0,1):
            path=[]
            for v,d,b,t in ((.161,.019,.047,.054),(.193,.036,.089,.113),
                    (.213,.061,.129,.197),(.214,.078,.153,.261),
                    (.209,.093,.164,.285),(.197,.101,.147,.263),
                    (.187,.096,.114,.231),(.182,.082,.046,.202)):
                path.append([(c+w*(u*b+t*side),depth+d-.008*abs(side)+.007*a,
                            v+abs(side)*.005) for u,a in
                         ((-1,-.26),(-.491,.15),(0,.83),(.491,.15),(1,-.26))])
            panel(f,'Tongue • return',path,'wcLeaf' if side else CARVE,True)
            if side:
                p=c+w*side*.194
                tube(f,[(p,depth+.101,.198),(p,depth+.101,.189),
                        (p,depth+.093,.184)],.006,'wcLeaf',6,'Fold')
        # Bead between the leaves. No serrations are baked into the texture.
        if j>0:
            x=c-w*.5
            for side in (-1,1):
                blade(f,x+side*.006,depth+.043,.219,.051,.036,.019,'wcLeaf',side*1.845)
    eggs(f,l-.008,r+.008,depth+.073,.247,.069,count*2,CARVE)
    # Projecting scoops above the leaf row.
    for j in range(count*3):
        c=l+w*(j+.5)/3
        for side in (-1,1):
            blade(f,c,depth+.089,.323,.021,.067,.024,'wcLeaf',side*.329)

def capital(f):
    # Model local zero = top of the shaft at z 11.266.
    block(f,-.321,.321,-.007,.226,-.033,.143,'wcCarve','Anta neck')
    block(f,-.33,.33,.008,.027,-.031,.157,TRIM,'Neck ring')
    block(f,-.345,.345,.21,.234,-.031,.235,CARVE,'Acanthus ledge')
    block(f,-.352,.352,.229,.247,-.036,.248,'wcLeaf','Astragal')
    block(f,-.353,.353,.243,.323,-.032,.23,'wcCarve','Kymation')
    block(f,-.376,.376,.311,.338,-.022,.251,'wcLeaf','Fillet')
    block(f,-.382,.382,.334,.414,-.028,.25,'wcCarve','Corona')
    block(f,-.404,.404,.402,.452,-.023,.295,CARVE,'Abacus')
    block(f,-.413,.413,.448,.478,-.022,.302,TRIM,'Capping block')
    bead(f,-.39,.39,.271,.398,.018)
    capital_face(f,-.313,.313,.151,4)
    for s in (-1,1):
        side=f.offset(.32*s,.076,s*pi/2)
        # Two slender cut leaves continue round the return.
        for j in (-1,1):
            for k in (-1,1):
                blade(side,j*.034,.003,.022,.039,.164,.038,CARVE,k*.167)
            blade(side,j*.034,.008,.125,.049,.082,.044,'wcLeaf')
        eggs(side,-.097,.137,.038,.249,.068,3)

def crown_proto(f):
    # 32 large dentils, staggered undercut web, and small serration beneath.
    pitch=3.58/32.
    for j in range(32):
        p=(j-15.5)*pitch
        mould(f,p-.031,p+.031,[(.205,.002),(.308,.002),(.392,.039),(.392,.154),(.205,.154)],
              CARVE,'Drip dentils')
        for k in (-1,1):
            x=p+k*pitch*.25
            mould(f,x-.013,x+.013,[(.202,-.05),(.245,-.05),(.276,-.019),(.276,.006),(.202,.006)],
                  CARVE,'Bed mould dentils')
    # Lower bead line immediately beneath the wreath frieze, 42 units a bay.
    for j in range(42):
        x=(j-20.5)*3.58/42
        mould(f,x-.023,x+.023,[(.035,-8.17),(.078,-8.17),(.099,-8.16),(.109,-8.147),
            (.112,-8.131),(.107,-8.117),(.035,-8.115)],TRIM,'Lower dentils')

def prepare():
    with g.prototype(WREATH):wreath(ORIGIN)
    with g.prototype(ANTA):capital(ORIGIN)
    with g.prototype(DENTIL):crown_proto(ORIGIN)

def field(f,l,r,width,base,top,ground,rng):
    z,Z,rows=(.602,4.623,10) if ground else (5.643,11.271,14)
    dz=(Z-z)/rows;k=width*.5
    # Backing with a permanent, full-height opening. No ashlar shader grid
    # is carried across a moulding, glass edge or real mortar joint.
    for a,b,A,B in ((l,-k,z,Z),(k,r,z,Z),(-k,k,z,base),(-k,k,top,Z)):
        block(f,a,b,A,B,-.365,-.038,GAP if ground else BODY,'Backing')
    for j in range(rows):
        za=z+dz*j
        zb=za+dz
        sections=[(l,r,za,zb)]
        if za<top and zb>base:
            sections=[(l,-k,za,zb),(k,r,za,zb)]
            if za<base:sections.append((-k,k,za,base))
            if zb>top:sections.append((-k,k,top,zb))
        for a,b,u,v in sections:
            if b-a<.001 or v-u<.006:continue
            if ground:
                m=rng.choice((STONE,STONE,STONE,STONE,'wcShell'))
                t=rng.uniform(.0004,.002)
                # Narrow splay into each deep horizontal channel.
                y0=u+(.012 if abs(u-za)<.0005 else 0)
                y1=v-(.012 if abs(v-zb)<.0005 else 0)
                if y1-y0>.018:
                    mould(f,a+.0008,b-.0008,[(-.064,y0),(-.009,y0),(t,y0+.006),(t,y1-.006),(-.009,y1),(-.064,y1)],
                          m,'Channelled base')
                elif v-u>.02:block(f,a,b,u,v,-.064,t,STONE)
            else:
                # Staggering and contrast are deliberately restrained.
                n=max(1,round((b-a)/1.24))
                pieces=[a]+[a+(b-a)*(i+rng.uniform(-.158,.159))/n for i in range(1,n)]+[b]
                for p,q in zip(pieces,pieces[1:]):
                    r0=rng.random()
                    m='wcRepair' if r0<.024 else BODY if r0<.123 else TRIM if r0>.966 else STONE
                    block(f,p+.00088,q-.00088,u+.00105,v-.00105,-.078,rng.uniform(-.00064,.00064),m,'Limestone beds')

def dado(f,l,r):
    block(f,l,r,5.596,6.379,-.031,.043,BODY,'Below the sills')
    block(f,-.841,.841,5.571,6.409,.026,.082,'wcAsh','Raised spandrel')
    for x in (-.851,.851):block(f,x-.011,x+.011,5.649,6.377,.018,.062,COVE,'Sunken joint')
    mould(f,l,r,[(.012,6.335),(.076,6.335),(.089,6.393),(.119,6.419),(.122,6.456),(.012,6.456)],
          'wcAsh','Sill cavetto')
    block(f,l,r,6.451,6.545,-.031,.147,TRIM,'Sill band')
    block(f,l,r,6.541,6.565,.034,.149,'wcDrip','Edge')
    block(f,-.862,.862,6.435,6.546,.118,.169,TRIM,'Sill end')
    block(f,-.861,.861,6.542,6.571,.117,.168,'wcDrip','Worn edge')
    block(f,-.788,.788,6.526,6.621,-.249,.136,TRIM,'Weathered sill')

def pilot(f):
    # A shallow, square return with an almost flush base.
    block(f,-.312,.312,5.621,11.289,-.06,.122,STONE,'Pilaster core')
    for j in range(7):
        a=5.698+(11.271-5.698)*j/7
        block(f,-.317,.317,a+.001,a+.7952,.103,.128,TRIM if j in (1,5) else STONE,'Anta')
    block(f,-.318,.318,5.548,5.693,-.012,.164,BODY,'Step')
    block(f,-.333,.333,5.644,5.713,-.039,.18,TRIM,'Plinth')
    g.instance(ANTA,f.p(0,0,11.266))

def belt(f,l,r,slot=None):
    def b(a,d,p,m=STONE,n='Fascia'):
        if slot is None or a>.621:return block(f,l,r,a,d,-.356,p,m,n)
        for x,X in ((l,slot-.756),(slot+.756,r)):block(f,x,X,a,d,-.356,p,m,n)
    b(.012,.419,.053,BODY,'Basement')
    b(.412,.585,.084,STONE,'Basement step')
    b(.582,.619,.064,TRIM,'Weather lip')
    b(4.619,4.682,.044,BODY)
    b(4.682,4.739,.115,TRIM)
    b(4.731,4.804,.089,STONE)
    b(4.803,5.157,.106,BODY,'Wreath frieze')
    b(5.151,5.254,.129,'wcCove','Shadow line')
    mould(f,l,r,[(-.35,5.213),(.126,5.213),(.149,5.22),(.168,5.245),
                 (.203,5.258),(.223,5.266),(.231,5.289),(-.35,5.289)],CARVE,'Ogee')
    b(5.274,5.308,.267,'wcDrip','Throat')
    b(5.296,5.412,.324,BODY,'Water table')
    b(5.407,5.433,.309,'wcShale','Birdsmouth')
    b(5.427,5.516,.241,TRIM)
    b(5.503,5.566,.133,'wcDrip')
    b(5.563,5.601,.111,TRIM)
    b(5.595,5.706,.094,STONE)
    # One restrained level, three fasciae and a deep overhanging corona.
    b(11.265,11.555,.028,BODY)
    b(11.55,11.671,.067,COVE)
    mould(f,l,r,[(-.351,11.623),(.079,11.623),(.094,11.644),(.122,11.659),(.153,11.688),
                 (.161,11.708),(.183,11.719),(.183,11.755),(-.351,11.755)],CARVE,'Cyma')
    b(11.752,11.808,.186,TRIM)
    b(11.804,11.934,.114,BODY)
    b(11.93,12.063,.124,STONE)
    b(12.059,12.184,.134,STONE)
    b(12.18,12.237,.142,'wcAsh')
    mould(f,l,r,[(-.351,12.213),(.126,12.213),(.141,12.225),(.152,12.253),(.175,12.271),
                 (.203,12.286),(.209,12.317),(-.351,12.317)],CARVE,'Bolection')
    b(12.314,12.359,.222,TRIM)
    b(12.354,12.449,.179,BODY)
    b(12.444,12.743,.157,'wcBrow','Attic frieze')
    b(12.739,12.778,.202,CARVE)
    b(12.772,12.826,.23,'wcCarve')
    b(12.821,12.986,.234,'wcCove')
    b(12.981,13.017,.435,'wcCarve')
    b(13.013,13.054,.471,CARVE)
    b(13.049,13.148,.497,BODY,'Corona')
    b(13.143,13.185,.537,TRIM,'Drip')
    b(13.181,13.233,.534,'wcDrip','Coping')
    b(13.228,13.252,.539,'wcZinc','Outer edge')
    # Shorter masonry joints below the sill and the shadowed undercroft.
    # Different alignments let the breaks disappear under the next bed.
    rng=Random(round(61771*f.x+f.y*32))
    for z,Z,t,avg in ((4.819,5.145,.106,1.44),(5.297,5.395,.324,1.393),
                      (11.271,11.539,.028,1.307),(12.461,12.738,.157,1.772)):
        n=round((r-l)/avg)
        for k in range(1,n):
            x=l+(r-l)*(k+rng.uniform(-.152,.157))/n
            f.b(x,t-.0003,(z+Z)*.5,.004,.0039,Z-z,'wcBed','Pointing')
            if rng.random()>.726:
                h=rng.uniform(.021,.057)
                block(f,x-.008,x+.022,z+.012,z+h,t-.007,t+.003,'wcAsh','Patch')
    # Segment joints are real volumes on the dark lower acroterion.
    n=max(1,round((r-l)/1.32))
    for i in range(n):
        x=l+(r-l)*(i+.5)/n
        f.b(x,.298,5.411,.005,.056,.026,'wcShale','Stop joint')
        f.b(x,.528,13.199,.008,.018,.066,'wcZinc','Coping joint')
def build(q):
    rng=Random(17292+q.s)
    q.group('18 · Ashlar and Corinthian order')
    slot=q.bays[5]-q.f.x
    belt(q.f,-q.w*.5,q.w*.5,slot)
    for i,x in enumerate(q.bays):
        f=q.front(x);l,r=q.widths(i)
        w=1.73 if i==10 else 1.514 if i==5 else 1.198
        bottom=.093 if i==5 else .63 if i==10 else 1.452
        field(f,l,r,w,bottom,4.011 if i in (5,10)else 3.859,True,rng)
        field(f,l,r,1.204,6.56,9.388,False,rng)
        dado(f,l+(.313 if x+l>q.lo+.001 else 0),r-(.313 if x+r<q.hi-.001 else 0))
        # Each medallion axis is on the three-part upper subdivision.
        width=r-l
        for k in (-1,0,1):
            c=(r+l)/2+(k+.5)*width/3
            if x+c>q.hi-.174:c=q.hi-.248-x
            g.instance(WREATH,f.p(c,0,4.972))
        g.instance(DENTIL,f.p((r+l)/2,0,12.824),0,(width/3.58,1,1))
        if i<10:pilot(q.front(q.edges[i+1]))
