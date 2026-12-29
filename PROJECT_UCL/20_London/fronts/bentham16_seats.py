"""Removable furniture and an interval in a lunchtime lecture.
White bent shells, sprung steel and a deliberately sparse occupied-room trace.
"""
from bentham16_parts import *
from bentham16_hall import pad,socket

SEATY=(39.937,40.786,41.657,43.857,44.663,45.458,46.296,47.121,47.947,48.749,49.568)
SEATX=(1.238,1.919,2.593,3.264,3.94)
def shell(m):
    # Bent shell in section. The first station is the rolled front edge,
    # the last rounds into the shoulder. The handhold is a hole in the
    # 10 mm sheet, including the return through its thickness.
    path=[(-.224,.413,.192,.000),(-.219,.431,.213,.004),(-.188,.446,.221,.007),
          (-.112,.446,.225,.012),(.063,.429,.224,.021),(.118,.431,.222,.014),
          (.157,.444,.216,.011),(.179,.479,.208,.015),(.184,.543,.206,.023),
          (.194,.644,.206,.029),(.216,.751,.209,.036),(.218,.767,.209,.037),
          (.223,.789,.21,.038),(.233,.828,.206,.037),(.237,.845,.192,.038)]
    # Transverse samples double as the vertical edges of the handle slot.
    limits=(-1.,-.78,-.377,-.335,0.,.335,.377,.78,1.)
    w=len(limits);n=len(path)
    for surf in(0,1,2):
        # A deliberately separate bead retains a dark line all the way
        # round the laminated shell and the pierced hand grip.
        indices={};vs=[];fs=[]
        def index(i,j,k):
            idx=i,j,k
            if idx not in indices:
                indices[idx]=len(vs)
                d,z,width,c=path[j]
                v=limits[i]
                t=1 if j<6 else .5 if j==6 else 0
                d+=k*(1-t)*.012-(1-t)*v*v*c
                z-=k*t*.012+t*c*(1-v*v)
                if j>=10:z+=.006*v*v
                if j==11 and i in (3,5):z+=.004
                if j==12 and i in (3,5):z-=.004
                vs.append((width*v,-d,z))
            return indices[idx]
        def quad(a,b,c,d):fs.append(tuple(index(*q)for q in (a,b,c,d)))
        for j in range(n-1):
            for i in range(w-1):
                if j==11 and i in (3,4):continue
                if surf==0:quad((i,j,0),(i,j+1,0),(i+1,j+1,0),(i+1,j,0))
                elif surf==1:quad((i,j,1),(i+1,j,1),(i+1,j+1,1),(i,j+1,1))
        if surf==2:
            for i in range(w-1):
                quad((i,0,0),(i+1,0,0),(i+1,0,1),(i,0,1))
                quad((i,n-1,0),(i,n-1,1),(i+1,n-1,1),(i+1,n-1,0))
            for j in range(n-1):
                quad((0,j,0),(0,j,1),(0,j+1,1),(0,j+1,0))
                quad((w-1,j,0),(w-1,j+1,0),(w-1,j+1,1),(w-1,j,1))
            for i in(3,4):
                quad((i,11,0),(i,11,1),(i+1,11,1),(i+1,11,0))
                quad((i,12,0),(i+1,12,0),(i+1,12,1),(i,12,1))
            quad((3,11,0),(3,12,0),(3,12,1),(3,11,1))
            quad((5,11,0),(5,11,1),(5,12,1),(5,12,0))
        mesh('Pressed shell' if surf!=2 else 'Shell edge',vs,fs,m if surf!=2 else 'Nickel',smooth=surf!=2)

def frame():
    for s in sides():
        x=.176*s
        for t in sides():
            d=.139*t
            P.wire((x,d,.403),(s*.207,t*.207,.017),.0101,'Steel','Splayed leg',8)
            P.post(s*.207,t*.207,.013,.0138,.025,'Grommet','Foot',8)
            P.b(x,d,.398,.043,.052,.026,'Rim','Stacking buffer')
        P.wire((x,-.149,.396),(x,.149,.396),.0113,'Steel','Spring frame',8)
        P.b(x,.075,.394,.029,.052,.022,'Rim','Spacer')
    for d in(-.101,.121):P.wire((-.179,d,.391),(.179,d,.391),.011,'Steel','Bearer',8)

def coat(f,m,seed):
    # Two folds over the top of a chair. An unweighted hanging panel
    # returns over the shoulder and drops onto the front of the seat.
    vs=[];inner=[];fs=[]
    points=[(.262,.354),(.247,.477),(.239,.593),(.256,.719),(.273,.805),(.263,.856),(.231,.878),(.201,.861),(.186,.824),(.158,.763),(.131,.661),(.114,.556)]
    for i,(d,z)in enumerate(points):
        for k in range(15):
            u=k/14-.5
            x=u*(.332+.053*cos(i*.39))+.027
            dist=d+.01*sin(k*1.9+i*.117)+.005*cos(k*3.6+i*.59)
            h=z+.024*u+.017*sin(seed+u*8.)-.022*u*u+.0023*cos(i+k) if i in(0,1,11) else z+.009*u+.007*cos(k*1.35)
            vs.append(f.p(x,dist,h))
            du,dz=points[max(i-1,0)];dv,Zv=points[min(i+1,len(points)-1)]
            scale=.0045/hypot(dv-du,Zv-dz)
            inner.append(f.p(x,dist-scale*(Zv-dz),h+scale*(dv-du)))
            if k and i:
                j=i*15+k;fs.append((j-16,j-15,j,j-1))
    n=len(vs)
    edge={}
    for face in fs:
        for j,k in zip(face,face[1:]+face[:1]):
            if (k,j)in edge:edge.pop((k,j))
            else:edge[(j,k)]=True
    fs.extend([tuple(n+k for k in reversed(face))for face in fs])
    fs.extend([(k,j,n+j,n+k)for j,k in edge])
    mesh('Draped coat',vs+inner,fs,m,True)
    # Filled sleeve sections turn over the shell and close at the cuffs.
    for s in sides():
        v=[];faces=[];stitch=[]
        layers=[(.118,.237,.834,.039,.029),(.155,.252,.786,.052,.047),
                (.167,.257,.724,.057,.048),(.173,.271,.582,.049,.042),
                (.151,.302,.525,.051,.046),(.145,.319,.487,.043,.034),
                (.153,.322,.472,.047,.041),(.14,.327,.36,.039,.032),
                (.126,.321,.325,.04,.032),(.125,.317,.303,.038,.031)]
        for i,(u,d,h,r,t)in enumerate(layers):
            for k in range(12):
                a=k*pi/6;w=1+.096*sin(3*a-.5*i)
                x=s*(u+.009*cos(.5*i+seed))+.026+r*cos(a)*w
                z=h+.014*s*sin(.5*i+seed)+.004*cos(2*a+.62*i)
                v.append(f.p(x,d+t*sin(a)*w,z))
                if i:
                    j=(i-1)*12+k;l=(i-1)*12+(k+1)%12
                    faces.append((j,l,l+12,j+12))
            stitch.append(v[-9])
        faces.extend([tuple(range(11,-1,-1)),tuple(range(len(v)-12,len(v)))])
        mesh('Overcoat sleeve',v,faces,m,True)
        polyline(stitch,.0016,'Graphite','Sleeve seam',5)
        polyline(v[-24:-12]+[v[-24]],.0021,'Graphite','Cuff',5)
        f.button(.027+s*.127,.358,.322,.006,.008,'BrushedBronze','Cuff button',8)
    f.b(.026,.268,.789,.077,.005,.028,'Cloud','Collar label')
    f.b(.024,.271,.79,.039,.003,.006,'Grey','Care mark')
    for side in sides():
        pts=[vs[i*15+(14 if side>0 else 0)]for i in range(len(points))]
        polyline(pts,.0035,'Graphite','Topstitch',5)
    for i in range(3):
        f.button(.011,.263,.61-i*.078,.012,.012,'DarkBronze','Horn button',8)

def book(f,c='Teal',z=0):
    f.b(0,0,z+.004,.159,.224,.008,c,'Cover')
    f.b(.004,0,z+.014,.149,.212,.012,'Paper','Leaves')
    f.b(0,0,z+.022,.159,.224,.004,c,'Cover')
    f.b(-.076,0,z+.013,.009,.224,.02,c,'Spine')
    for j in range(3):
        f.b(.003,.064-j*.011,z+.0247,.123-j*.017,.004,.0013,'Cream','Title rule')
    f.b(.058,-.077,z+.025,.018,.03,.002,'Gold','Colophon')

def bag(f,m='Khaki'):
    f.b(0,0,.188,.324,.207,.352,m,'Canvas tote',.013)
    for u in(-.151,.151):f.b(u,0,.181,.024,.229,.324,m,'Gusset')
    f.b(0,0,.354,.292,.149,.017,'Graphite','Open lining')
    for s in sides():
        f.b(0,.097*s,.362,.335,.029,.029,m,'Hem')
        f.run([(-.076,s*.111,.311),(-.076,s*.109,.405),(-.049,s*.112,.477),(-.01,s*.114,.495),
              (.039,s*.111,.481),(.072,s*.11,.438),(.076,s*.111,.311)],.009,'Walnut','Handles',7)
        f.button(s*.074,.124,.328,.005,.014,'Gold','Stud',8)
    f.b(.047,.012,.364,.161,.037,.068,'Berry','Notebook')
    f.b(.047,.012,.399,.155,.021,.004,'Paper','Leaves')
    f.b(-.017,.104,.197,.143,.005,.093,'Card','Label')
    for j in range(4):f.b(-.042,.109,.228-.013*j,.071-.005*j,.002,.004,'Ink','Stitch')
    f.b(.021,.11,.182,.03,.005,.039,'Saffron','Patch')

def chairs():
    for i,m in enumerate(('Shell','Shell2','Shell3')):
        with kit('Chair '+str(i+1)):
            shell(m);frame()
    group('06 • Eleven rows for a public lecture')
    rng=Random(1948)
    for row,y in enumerate(SEATY):
        for j,x in enumerate(SEATX):
            for s in sides():
                # Leave the central and transverse crossing used by 95/119 free.
                a=rng.uniform(-.034,.034)
                delay=rng.uniform(-.024,.024)
                if(row,j,s)in ((4,4,1),(6,4,-1),(1,3,1),(3,0,-1),(10,4,1)):
                    a-=.204*s
                    delay+=.055
                q=Frame(s*x+rng.uniform(-.023,.023),y+delay,a=a)
                q.use('Chair '+str(rng.choices((1,2,3),weights=(6,2,1))[0]))
                if (row,j,s) in ((2,0,-1),(2,1,1),(5,2,-1),(7,4,1),(10,1,-1)):
                    coat(q,'Slate' if j==0 else ('Slate','Indigo','Aubergine','Teal')[row%4],row)
                if (row,j,s)in ((3,0,1),(9,3,-1),(0,1,-1),(2,3,1)):
                    book(q.at(.039,-.054,.443,a=-.15*s),('Teal','Navy','Sky','Saffron')[j])
                if (row,j,s)in ((1,4,-1),(7,4,1),(5,4,-1)):
                    bag(q.at(.476*s,-.045,a=-.11*s),('Khaki','Slate','Oxford')[row%3])

def cup(f,paper='Card',band='Teal'):
    f.post(0,0,.058,.032,.116,paper,'Paper cup',14,.041)
    f.post(0,0,.061,.0354,.048,band,'Band',14,.039)
    f.post(0,0,.116,.042,.009,'Letter','Lid',16)
    f.post(0,0,.124,.038,.008,'Paper','Rim',16,.036)
    f.b(0,.031,.128,.014,.005,.002,'Carbon','Slot')

def flask(f,m='Teal'):
    f.post(0,0,.004,.038,.008,'Grommet','Silicone boot',20)
    f.post(0,0,.092,.037,.181,m,'Vacuum bottle',24)
    f.post(0,0,.189,.037,.018,m,'Shoulder',24,.024)
    f.post(0,0,.214,.025,.032,'Steel','Cap',20)
    f.post(0,0,.205,.0257,.004,'Trim','Seal',20)
    f.ring(0,0,.009,.035,.002,'Steel','Boot',14,5)

def pen(f,c='Ink'):
    f.wire((-.062,0,.007),(.081,0,.007),.005,c,'Pen',7)
    f.wire((-.067,0,.007),(-.014,0,.007),.007,'SatinBlack','Cap',7)
    f.b(-.033,0,.014,.037,.003,.002,'Chrome','Clip')

def laptop(f):
    # Extruded chassis and keys. One shared model on both high tables.
    f.b(0,0,.0075,.338,.238,.015,'Steel','Aluminium laptop',.003)
    f.b(0,0,.002,.337,.237,.004,'Frame','Base gasket',.001)
    f.b(0,-.047,.015,.279,.113,.001,'Aluminium','Recess')
    for i in range(6):
        for j in range(14):
            if i==5 and 4<=j<=8:continue
            x=(j-6.5)*.019
            y=-.091+.018*i
            f.b(x,y,.0157,.017,.016,.002,'Carbon','Key')
            if i!=5:f.b(x-.004,y-.003,.0169,.0024,.0023,.0005,'Sheet','Keycap')
    f.b(-.0095,-.001,.0157,.093,.016,.002,'Carbon','Space bar')
    f.b(0,.063,.015,.123,.077,.001,'Trim','Trackpad edge')
    f.b(0,.063,.0157,.119,.074,.0008,'Steel','Trackpad')
    for s in sides():
        f.b(.153*s,-.046,.0156,.014,.101,.001,'Grey','Side grille')
        for j in range(19):
            f.b(.153*s,-.093+.005*j,.0163,.011,.0015,.0006,'Frame','Perforation')
    f.wire((-.164,-.11,.017),(.164,-.11,.017),.005,'Nickel','Hinge',9)
    # Local depth d is perpendicular to the tilted display, z lies up it.
    tilt=.205
    class Lid(Frame):
        def p(self,u=0,d=0,z=0):
            return f.p(u,-.11+d*cos(tilt)-z*sin(tilt),.017+z*cos(tilt)+d*sin(tilt))
    p=Lid()
    def pane(x,z,w,h,t,d,m,n):
        g.box(n,p.p(x,d,z),(w,t,h),key(m),rot=(-tilt,0,f.a),bevel=.0013)
    pane(0,.102,.338,.204,.006,.0001,'Steel','Lid')
    pane(0,.102,.335,.201,.003,.0039,'Black','Display frame')
    pane(0,.102,.324,.183,.0012,.0057,'Screen','Display glass')
    pane(0,.198,.004,.003,.001,.0054,'Slate','Webcam')
    # Traces at 220 Hz and 440 Hz relate to the whiteboard example.
    p.fill(-.011,.105,.277,.152,.0066,'PaleBlue')
    p.fill(-.011,.174,.277,.014,.0069,'Cobalt')
    p.fill(-.047,.16,.193,.007,.0069,'Frost')
    for i,m in enumerate(('Red','Saffron','MidGreen')):
        p.fill(-.139+.01*i,.174,.005,.005,.0071,m)
    p.fill(-.087,.174,.042,.003,.0072,'Sheet')
    for i in range(4):p.fill(-.126+i*.036,.16,.021+.006*(i%2),.002,.0072,'Grey')
    for j in range(2):
        y=.127-.061*j
        p.fill(-.044,y,.2,.053,.007,'Navy')
        for k in range(9):p.fill(-.12+.019*k,y,.0008,.05,.0072,'Slate')
        p.fill(-.044,y,.199,.001,.0074,'Sky')
        def signal(t):
            phase=t*tau*(3+3*j)/75
            return (-.142+.196*t/75,y+.019*sin(phase+.31*j)*(.699+.301*sin(phase*.304)))
        for i in range(75):
            p.stroke(*signal(i),*signal(i+1),.0078,.0021,'PaleBlue' if j else 'Saffron')
        p.fill(-.058,y,.0013,.052,.0081,'Berry')
        p.ink('440'if j else'220',.07,.0073,y+.008,.012,'Navy',align=-1)
        for i in range(3):p.fill(.084,y-.007-i*.006,.038-.006*i,.0021,.0071,'Grey')
    p.fill(.121,.092,.0014,.112,.007,'Ivory')
    p.fill(.121,.127,.002,.028,.0075,'Grey')
    f.b(-.177,-.079,.008,.02,.016,.01,'Sheet','USB plug')
    f.run([(-.183,-.079,.008),(-.207,-.079,.003),(-.22,-.072,.003),(-.228,-.05,.003),
           (-.221,-.017,.003),(-.202,.023,.003),(-.212,.075,.003),(-.241,.097,.003)],
           .0028,'Ivory','USB lead',7)
    f.b(-.247,.102,.006,.035,.021,.012,'WhiteMetal','Audio interface',.001,-.63)
    f.b(-.245,.105,.012,.012,.005,.002,'Berry','Record',rot=-.63)

def poster(f,m=0):
    # A1 paper pinned to a felt pad. A different original acoustic
    # diagram on each poster. All diagrams sit on the printed sheet.
    a,b,c=[('Navy','Saffron','Berry'),('Cobalt','Paper','Sky'),('Violet','Cream','Coral'),
           ('Paper','Ink','Teal'),('Turquoise','Letter','Navy')][m%5]
    f.b(0,0,0,.435,.004,.614,a,'Printed paper')
    f.b(-.016,.0035,.233,.335,.002,.013,b,'Running head')
    f.b(-.052,.0035,.208,.261,.002,.007,b,'Credit')
    if m%3==0:
        for i in range(14):
            x=(i-6.5)*.024
            f.b(x,.004,.02,.013,.003,.188+.061*sin(i*.51)+.046*cos(i),c if i%4 else b,'Envelope')
    elif m%3==1:
        for i in range(7,0,-1):
            f.button(.007,.004+(8-i)*.00069,.019,.023*i,.001,c if i%2 else b,'Wave fronts',24)
    else:
        for i in range(8):
            f.slat(-.168,-.144+i*.034,.169,.004+i*.023,.003,.005,.014,b if i%3 else c,'Ray')
    f.lines(-.013,.004,-.222,.336,.063,4,b,m)
    for s in sides():
        f.b(.144*s,.004,.288,.05,.004,.031,'Card','Tape')
    f.b(.156,.005,-.244,.038,.004,.04,c,'Imprint')


def stool():
    with kit('High stool'):
        for i in sides():
            for j in sides():
                P.wire((i*.137,j*.115,.703),(i*.174,j*.174,.022),.011,'Steel','Stool frame',8)
                P.post(i*.174,j*.174,.014,.015,.026,'Grommet','Foot',8)
            P.wire((.159*i,-.158,.227),(.159*i,.158,.227),.011,'Steel','Brace')
            P.wire((-.159,i*.158,.227),(.159,i*.158,.227),.011,'Steel','Footrest')
        P.b(0,0,.704,.324,.287,.024,'Birch','Laminated seat',.004)
        P.b(0,0,.718,.321,.285,.004,'Shell','Seat face')
        for i in sides():
            P.b(.166*i,.124,.782,.035,.048,.172,'Shell','Low back',.005)
        P.b(0,.124,.858,.359,.044,.112,'Shell','Back',.004)

def counters():
    group('07 • Window counters and loose tables')
    stool()
    with kit('Notebook'):laptop(P)
    for s in sides():
        for j in range(2):
            f=Frame(10.44*s,WINS[j],a=-s*pi/2)
            # A high table with steel stretcher and a plug channel,
            # set off the sill to leave the radiator and controls free.
            for i in sides():
                for d in sides():
                    f.b(i*.913,d*.242,.529,.049,.048,1.043,'WhiteMetal','Table frame')
                    f.post(i*.913,d*.242,.016,.029,.034,'Trim','Adjuster')
                f.b(i*.913,0,.224,.04,.505,.041,'WhiteMetal','Footrest')
                f.b(0,i*.222,1.021,1.823,.033,.047,'WhiteMetal','Apron')
            f.b(0,-.218,.256,1.838,.032,.05,'Steel','Tie')
            f.b(0,0,1.069,2.095,.631,.049,'Maple','Binding',.005)
            f.b(0,0,1.095,2.095,.629,.005,'Shell2','HPL')
            f.b(0,-.184,1.098,.416,.094,.009,'Nickel','Lid')
            f.b(0,-.187,1.103,.383,.008,.004,'Black','Cable slot')
            if j==1 or s>0:
                f.use('High stool',-.487,.508,.002,.113*s)
                f.use('High stool',.602,.561,.002,-.182)
            else:
                f.use('High stool',.411,.488,.002,-.268)
            p=f.at(0,0,1.098)
            if j:
                p.use('Notebook',-.47,-.01,a=.11)
                book(p.at(.45,.021,a=-.092),'Slate')
                flask(p.at(-.76,-.106),'Navy')
                pen(p.at(.414,.143,a=.057))
            else:
                book(p.at(.028,.044,a=-.036),'Oxford')
                book(p.at(.048,.041,.025,a=.137),'Berry')
                pen(p.at(.221,.128,a=-.19),'Cobalt')
                cup(p.at(.763,.089),band='Berry'if s>0 else'Teal')
            for i in range(3):
                p.b((.112 if j else -.612)+i*.017,.002+i*.026,.0015+i*.0017,.312,.211,.0012,
                    'Paper'if i!=1 else 'PaleBlue','Flyers',rot=(i-1)*.159)
            q=p.at(.141 if j else -.583,.055,.005,a=.16)
            q.b(-.069,-.008,.003,.098,.147,.002,'Sky','Cover')
            for k in range(9):q.b(.057,-.078+k*.014,.004,.093-.014*(k%3),.003,.001,'Grey','Text')
        # Student display boards and papers above the perimeter rails.
        for j in (0,1):
            f=Frame(s*WALL,BAY0+(j+1)*PITCH,a=-s*pi/2)
            poster(f.at(0,.079,1.591),2*j+int(s>0))
    for s in sides():
        f=Frame(s*3.691,ENTRY+.004,a=pi)
        for j in (0,3):poster(f.at((j-2)*1.034,.076,1.545),j+s+2)
    for x,z,m in ((-3.34,1.59,2),(3.34,1.55,0)):
        poster(Frame(x,MAIN[1]-.421,Z+z),m)

def stalls():
    group('08 • Interval bookstall')
    # A temporary event table in the south aisle.
    f=Frame(8.767,48.507,a=-pi/2-.073)
    for i in sides():
        for j in sides():
            f.wire((.582*i,j*.194,.715),(.753*i,j*.263,.017),.016,'Steel','Folding leg')
            f.post(.753*i,j*.263,.014,.02,.027,'Grommet','Foot')
        f.wire((.662*i,.227,.362),(.662*i,-.227,.362),.012,'Pewter','Brace')
    f.b(0,0,.736,1.913,.742,.054,'Lipped','Maple edging',.003)
    f.b(0,0,.767,1.912,.74,.009,'Ivory','Laminate')
    q=f.at(0,0,.772)
    for i in range(3):
        book(q.at(.131,.103,.024*i,a=.067*i),('Teal','Card','Indigo')[i])
    pen(q.at(.04,.237,a=-.13))
    cup(q.at(-.812,-.064),band='Teal')
    cup(q.at(.767,-.125),band='Slate')
    q.b(-.346,0,.031,.402,.229,.054,'Card','Leaflet box')
    q.b(-.346,.019,.091,.347,.083,.094,'Birch','Paper')
    for k in range(9):
        q.b(-.509+k*.042,.019,.144,.032,.129,.188+.044*sin(k*.98),('Cobalt','Ink','Paper','Berry','Saffron')[k%5],'Jacket')
        q.b(-.509+k*.042,.085,.162,.017,.004,.048,'Paper' if k%3 else 'Grey','Book tag')
    for j in range(3):
        q.b(.483+j*.019,.039+j*.026,.007+j*.009,.239,.242,.012,('Navy','Sky','Cream')[j],'Prints',rot=-.126*j)
    for s in sides():
        q.wire((.566+.134*s,-.194,.017),(.566+.151*s,-.197,.318),.006,'Bronze','Print stop')
    q.b(.566,-.227,.192,.364,.052,.337,'Letter','Bookstall stand')
    q.b(.566,-.199,.228,.304,.005,.227,'Navy','Card')
    q.ink('Interval',.566,-.195,.246,.056,'Paper',limit=.245)
    for j in range(8):q.b(.566,-.194,.204-.008*j,.167+.023*sin(j),.001,.002,'Saffron','Type')
    bag(f.at(-.466,-.112,a=.261),'Aubergine')
    # A temporary pinboard and two sheets taped over the edge of the
    # folding table. These refer to the market photographs, re-dressed
    # with the lunch lecture's sound study and independent artwork.
    r=q.at(-.38,-.288,.419)
    r.b(0,-.016,0,.721,.034,.783,'Birch','Portable easel')
    r.b(0,.002,0,.709,.007,.763,'Acoustic2','Felt cover')
    for s in sides():
        r.b(.337*s,.002,0,.018,.018,.821,'Lipped','Pine stile')
        r.wire((s*.286,-.037,-.09),(s*.286,.153,-.412),.01,'Steel','Fold-out foot')
        r.b(.284*s,.036,-.41,.063,.28,.018,'Nickel','Foot plate')
    poster(r.at(-.012,.009,.052,a=.002),0)
    for s in sides():
        a=r.at(.154*s,.009,-.304)
        a.b(0,0,0,.24,.005,.119,'Paper','Small card')
        a.lines(.006,.004,-.019,.199,.046,4,'Grey',7+s)
        a.b(-.032,.005,.019,.131,.003,.014,'Cobalt','Heading')
        a.button(.004,.008,.048,.011,.009,'Saffron','Pin',10)
    # A folded paper notice has a perforated edge and two strips of tape.
    for j in range(2):
        p=f.at(-.29+j*.56,.377,.569)
        p.b(0,0,0,.534,.006,.411,'Sheet' if j else 'Paper','Folding notice')
        p.b(-.044,.004,.148,.366,.003,.041,'Cobalt' if j else 'Navy','Headline')
        for s in sides():
            p.b(.227*s,.004,.177,.047,.003,.041,'Card','Masking tape')
            p.lines(.119*s,.004,-.092,.204,.114,6,'Grey',14+s+j)
        if j:
            for k in range(16):
                p.b((k-7.5)*.028,.005,.057,.021,.003,.066+.048*sin(k*.71),'Berry' if k%3 else 'Coral','Diagram')
        else:
            p.b(-.149,.005,.043,.151,.003,.108,'Sky','Print')
            p.lines(.084,.004,.043,.257,.101,6,'Grey',34)
    p=q.at(.833,.169)
    p.post(0,0,.056,.041,.111,'WhiteMetal','Pen pot',18)
    p.post(0,0,.112,.037,.003,'Carbon','Interior',18)
    for j in range(5):
        a=j*tau/5
        m=('Red','Cobalt','Navy','Berry','Saffron')[j]
        p.wire((.014*cos(a),.014*sin(a),.106),(.034*cos(a),.034*sin(a),.178+.008*sin(j)),.005,m,'Marker',7)


def build():
    chairs()
    counters()
    stalls()
