"""The Huntley • upper pub room. Sources and limits in research/Union.md.

Two similar upstairs fireplaces are visible in Students' Union photographs.
This room is the black fireplace between glazed trophy cases (Huntley1.JPG).
Keep the upper street sashes on the same exterior wall as the ground floor.
Local elevations and all section dimensions are metres.
"""
from math import cos,sin,sqrt,pi,tau,hypot,exp,atan2
from random import Random
import geo as g
from bartlett_parts import Frame
from learn_parts import filament,loft

PALETTE=dict(
    htPigment='605F60',htSmoke='545454',htNavy='181831',htRail='F0E6D3',htPlaster='E8E2D5',
    htLeather='8E4123',htPanel='84391F',htBuff='9E4928',htPipe='71351F',htThread='B96235',htSeam='4B231A',
    htCase='B78546',htAsh='C69B65',htHoney='C89861',htEnd='945F31',htOak='A67239',htSap='AE7640',
    htBeech='996839',htDarkWood='5B351F',htBoard='43342B',htFloor='966136',htPale='BE9564',
    htCarbon='151514',htAshes='272726',htBlack='1D1E1D',htIron='353632',htBurnish='615C4E',
    htMantel='262722',htNickel='B1AA94',htSilver='C8C3B9',htGold='B9924B',htOxide='685331',htCopper='A77136',
    htRim='E1AE55',htBrass='BA9046',htWeb='382D20',htFlax='BF9741',htLamp='FFF3D1',htRice='FFCA64',
    htBlue='15365A',htCeramic='264259',htIris='DBA543',htRuby='893B29',htMint='6D8765',
    htLightBlue='527A89',htLeaf='788949',htCream='E8D9A0',htPot='EEE3CC',htIvory='E4C78E',
    htTeal='1A5464',htRed='A92229',htSash='D6D1C3',htFilm='7A8883',htHearth='41403A',htWire='251E1D')
PREFIX='55 Students’ Union UCL / Lewis’s / 03 / The Huntley · '
SETTEE='Huntley • channel-backed settee'
TABLE='Huntley • elm top and trestle'
SHADE='Huntley • paired brass lamps'
TILE='Huntley • Arts and Crafts tile'
SCROLL='Huntley • cast palmette'
CUP='Huntley • silver cup'
VASE='Huntley • covered award'
REFERENCE='https://studentsunionucl.org/venue-hire/'

def group(name):g.group(PREFIX+name)
def signed(a,p):return (-1 if a<0 else 1)*abs(a)**p
def ring(f,loop,section,m,label,smooth=True):
    # A sweep of a closed yz profile along x. The section runs anticlockwise
    # in the yz plane, starting at the low point on the side facing the room.
    n=len(section);v=[];faces=[]
    for i,t in enumerate(loop):
        for j,(a,b) in enumerate(section):
            v.append(f.p(*t(a,b)))
            if i:
                k=(i-1)*n+j;l=(i-1)*n+(j+1)%n
                faces.append((k,l,l+n,k+n))
    faces.extend([tuple(range(n-1,-1,-1)),tuple(range(len(v)-n,len(v)))])
    g.mesh(label,v,faces,m,smooth)

def bevel(f,label,x,y,z,X,Y,Z,m,r=.009,n=3,smooth=False):
    """A physical rounded rectangle even when rendering without modifiers."""
    r=min(r,X*.49,Y*.49,Z*.49);steps=n+1
    # In the little end rolls, inset the side profile progressively.
    V=[];F=[]
    for sign in (-1,1):
        for i in range(steps):
            a=(i if sign>0 else n-i)*pi/(2*n)
            section=.0003+(r-.0003)*cos(a)
            dx=(X*.5-r+r*sin(a))*sign
            for j in range(4*steps):
                t=(j//steps+(j%steps)/n)*pi/2
                v=(Y*.5-r)*(1 if j//steps in (0,3) else -1)+section*cos(t)
                w=(Z*.5-r)*(1 if j//steps in (0,1) else -1)+section*sin(t)
                V.append(f.p(x+dx,y+v,z+w))
                if sign>0 or i:
                    k=len(V)-1-4*steps;l=k+1 if j+1<4*steps else k+1-4*steps
                    F.append((k,l,l+4*steps,k+4*steps))
    F.extend((tuple(reversed(range(4*steps))),tuple(range(len(V)-4*steps,len(V)))))
    g.mesh(label,V,F,m,smooth)

def settee():
    f=Frame()
    with g.prototype(SETTEE):
        # One long bench cushion, low stained stretcher and four tapered feet.
        f.b(0,.012,.153,2.039,.724,.094,'htDarkWood','Hardwood apron')
        for sx in (-1,1):
            for sy in (-1,1):
                x=.981*sx;y=.332*sy
                f.b(x,y,.112,.054,.058,.156,'htBlack','Foot',r=.004)
                f.b(x,y,.038,.056,.061,.009,'htCarbon','Pad',r=.002)
        bevel(f,'Apron in hide',0,.015,.225,2.104,.755,.156,'htPanel',.023,3,True)
        # A recessed gap below the softer upper cushion.
        f.b(0,-.063,.308,1.923,.614,.049,'htSeam','Shadow line')
        # Continuous top draped around the front roll, with a slight dip at
        # mid-span and seam puckering. These are not individual box seats.
        section=[]
        for j in range(44):
            t=tau*j/44
            section.append((.324*signed(cos(t),.36),.069*signed(sin(t),.48)))
        def cushion(u):
            x=.952*signed(sin(u),.71)
            v=.02*(1-cos(u)**.44)
            def at(y,z):
                a=(-.0105*(1-(x/.952)**2)+.00162*cos(9*x))*(.4+z/.137)
                return x,-.055+y*(1-.85*v),.377+z*(1-v*26)+a+.00092*sin(56*x+15*y)*sin(9*y)
            return at
        ring(f,[cushion(pi*(i/48-.5))for i in range(49)],section,'htLeather','Seat cushion')
        for y,z in [(-.358,.162),(-.367,.291),(-.361,.327),(-.362,.413)]:
            filament(f,[(x*.959,y+.00218*(1-x*x),z-.0061*(1-x*x))for x in (j/13 for j in range(-13,14))],
                     .0033,'htPipe','Welt',6)
        # A single undulating ribbed panel wraps over the head roll and
        # terminates at the plain back. Vertical indentations hold the seams.
        N=18;W=.944;n=10
        profile=[(.184,.322,.2),(.181,.399,.4),(.177,.44,.75),(.183,.482,.93),(.198,.562,1),
                 (.212,.647,1.03),(.233,.727,1.02),(.246,.757,1),(.256,.777,.97),(.271,.791,.86),
                 (.292,.801,.69),(.321,.803,.43),(.368,.801,.04),(.384,.799,.0),
                 (.398,.789,0),(.401,.767,0),(.401,.239,0),(.396,.217,0),(.37,.208,0),(.232,.21,0),(.198,.23,0)]
        def roll(k,a):
            t=pi*(k+a)/N;x=(2*(k+a)/N-1)*W
            bay=.0182*max(0,sin(pi*a))**.53
            V=[]
            for i,(y,z,c) in enumerate(profile):
                theta=0 if i<7 else min(pi/2,(i-7)*pi/8)
                wave=.00119*sin(7.1*z+19*t)+.0018*sin(18*z-12*t)
                c*=1-.05*sin(17*t)
                V.append((x,y-c*(bay*cos(theta)+wave)+.004*sin(8*t)*sin(pi*z)**2,
                           z+c*bay*sin(theta)+.0029*sin(t*8)))
            return V
        V=[];F=[];d=len(profile)
        for i in range(N*n+1):
            k,a=divmod(i,n)
            row=roll(k,(1-cos(pi*a/n))/2)
            for j,point in enumerate(row):
                V.append(f.p(*point))
                if i:
                    low=(i-1)*d+j;high=(i-1)*d+(j+1)%d
                    F.append((low,low+d,high+d,high))
            if not a and 0<i<N*n:
                filament(f,[(x,y-.0016,z+.0006)for x,y,z in row[2:12]],.00159,'htPipe','Pressed seam',5)
        F.extend([tuple(range(d)),tuple(reversed(range(len(V)-d,len(V))))])
        g.mesh('Channel-stitched leather back',V,F,'htLeather',True)
        # Box arms are mildly rounded and finish below the shoulders.
        for s in (-1,1):
            x=.999*s
            bevel(f,'Padded square arm',x,.0105,.462,.127,.779,.515,'htPanel',.036,6,True)
            for a in (-1,1):
                x0=x+a*.049
                filament(f,[(x0,-.368,.228),(x0,-.376,.414),(x0,-.375,.618),(x0,-.373,.685),
                          (x0,-.365,.701),(x0,-.35,.712),(x0,-.322,.714),(x0,.047,.715),(x0,.269,.716),(x0,.357,.711)],
                         .00287,'htPipe','Stitched arm edge',6)
            filament(f,[(x-.046,-.37,.699),(x-.033,-.373,.708),(x,-.374,.711),(x+.033,-.373,.708),(x+.046,-.37,.699)],
                     .0029,'htPipe','Front binding',6)
def trestle():
    f=Frame()
    with g.prototype(TABLE):
        # Stagger board stock, preserve the narrow eased arrises in the silhouette.
        for i,m in enumerate(('htOak','htSap','htOak')):
            y=.147*(i-1)
            bevel(f,'Board',0,y,.449,1.731,.146,.040,m,.0034)
            for s in (-1,1):
                f.b(s*.8655,y,.449,.00118,.141,.034,'htEnd','End grain')
        for s in (-1,1):
            x=s*.666
            f.b(x,0,.401,.112,.372,.066,'htDarkWood','Cleat',r=.006)
            f.b(x,0,.072,.073,.376,.074,'htBeech','Runner',r=.006)
            for d in (-1,1):
                f.bar((x+.035*s,.146*d,.097),(x,.123*d,.388),.071,.065,'htBeech','Trestle')
                f.rod((x+.023*s,.118*d,.161),(x+.069*s,.118*d,.161),.0083,'htEnd','Peg',8)
        f.b(0,0,.178,1.386,.037,.054,'htBeech','Stretcher')


def vase(f,label,mat,parts,n=16):
    loft(f,label,mat,[(z,0,0,r,r) for z,r in parts],n)
def lamps():
    f=Frame()
    def elbow(points):
        out=[]
        for i in range(len(points)-1):
            a,b,d,e=points[max(0,i-1)],points[i],points[i+1],points[min(i+2,len(points)-1)]
            for t in (0.,.25,.5,.75):
                out.append(tuple(.5*(2*y+(-x+u)*t+(2*x-5*y+4*u-v)*t*t+(-x+3*y-3*u+v)*t*t*t)
                                 for x,y,u,v in zip(a,b,d,e)))
        return out+[points[-1]]
    with g.prototype(SHADE):
        for y,d,r,m in ((0,.036,.092,'htBlack'),(-.026,.017,.08,'htBrass'),(-.039,.022,.066,'htOxide'),(-.062,.041,.043,'htBrass')):
            f.rod((0,y,0),(0,y-d,0),r,m,'Turned wall plate',24)
        f.rod((0,-.084,0),(0,-.145,0),.026,'htBlack','Attachment')
        for s in (-1,1):
            filament(f,elbow([(0,-.127,.012),(.033*s,-.168,.003),(.065*s,-.191,-.009),(.119*s,-.214,-.009),(.155*s,-.225,.024),(.178*s,-.235,.063),(.18*s,-.235,.112)]),.011,'htBrass','Swept arm',8)
            l=f.sub(s*.18,-.235,.082)
            vase(l,'Socket','htGold',[(0,.041),(.02,.041),(.033,.026),(.093,.023)],12)
            # The cone is open at both ends. A lit inner shade and separate
            # bulb cast a warm pool over the pitted wall below.
            V=[];F=[];N=40
            for j in range(2):
                r=.118 if j==0 else .077
                for k in range(N):
                    t=k*tau/N
                    V.append(l.p(r*cos(t),r*sin(t),.036+.186*j))
                    if j:
                        a=k;b=(k+1)%N;F.append((a,b,b+N,a+N))
            g.mesh('Parchment reflector',V,F,'htFlax',True)
            for z,r in ((.036,.118),(.222,.077)):
                filament(l,[(r*cos(t*tau/32),r*sin(t*tau/32),z)for t in range(33)],.0031,'htRim','Brass binding',6)
            for k in range(3):
                t=k*tau/3
                l.rod((0,0,.027),(.116*cos(t),.116*sin(t),.039),.0014,'htBrass','Shade spider',5)
            l.bulb(0,0,.112,(.036,.036,.047),'htLamp','Filament bulb')
def sconce(f):
    f.place(SHADE,0,0,0)
    for s in (-1,1):
        f.light('Huntley | down the plaster',(.179*s,-.254,.086),1.65,.142,.11,(.234*s,.022,-.183),(1.,.682,.293))
    f.light('Huntley | over the shade',(0,-.232,.324),1.42,.341,.108,(0,.038,.516),(1.,.823,.497))
def flower(f,x,y,z,length,width,t,m,profile=.004):
    # Petal shaped lenticular section, thickening along a raised central vein.
    V=[];F=[]
    for j in range(9):
        u=j/8;v=width*(.071+.91*sin(u*pi)**.72)
        h=profile*(.15+.85*sin(u*pi))
        for k in (-1,0,1):
            V.append(f.p(x+k*v*cos(t)+u*length*sin(t),y-h*(1-abs(k)*.687),z+u*length*cos(t)-k*v*sin(t)))
        if j:
            a=(j-1)*3;F.extend([(a,a+1,a+4,a+3),(a+1,a+2,a+5,a+4)])
    g.mesh('Lanceolate relief',V,F,m,True)
def ornament():
    f=Frame()
    with g.prototype(TILE):
        bevel(f,'Glazed rectangle',0,0,0,.114,.018,.135,'htCeramic',.003)
        for s in (-1,1):
            f.b(s*.048,-.0104,0,.005,.003,.129,'htMint','Enamel line')
            f.b(0,-.0107,s*.062,.106,.003,.004,'htIris','Enamel line')
            flower(f,s*.002,-.011,-.054,.042,.009,s*.847,'htLeaf')
            flower(f,s*.004,-.012,-.033,.043,.006,s*1.089,'htCream')
        x,z=0,.018
        for i in range(7):flower(f,x,-.012,z,.031,.009,i*tau/7,'htIris'if i%2 else'htIvory')
        f.rod((x,-.012,z),(x,-.019,z),.0116,'htRuby','Centre',10)
        f.rod((0,-.013,-.052),(0,-.013,.019),.0028,'htMint','Stem',6)
    with g.prototype(SCROLL):
        f.rod((0,0,-.042),(0,0,.046),.0036,'htBurnish','Stem',6)
        for s in (-1,1):
            flower(f,.002*s,0,-.049,.062,.011,s*.785,'htBurnish',.013)
            flower(f,.003*s,-.002,-.017,.048,.013,s*.717,'htIron',.012)
            filament(f,[(.027*s*(1+cos(t*pi/14)),.001-.004*t/23,-.036+.034*sin(t*pi/14))for t in range(1,24)],.003,'htIron','Scroll',5)
        flower(f,0,-.003,-.023,.068,.011,0,'htBurnish',.009)
        f.bulb(0,-.009,.012,(.011,.009,.014),'htBlack','Boss',8)
def fireplace(q):
    # Axial offset from the chimney breast face is positive into the room.
    # The fireplace opening is a real, recessed chamber with an iron basket.
    q.b(0,-.102,1.501,1.467,.269,3.018,'htPigment','Plastered chimney')
    q.b(0,-.241,2.710,1.472,.025,.524,'htNavy','Band')
    for s in (-1,1):q.b(s*.728,-.106,2.703,.021,.276,.511,'htNavy','Band return')
    for z,w,h,d,m in ((2.427,1.522,.036,.021,'htRail'),(2.461,1.502,.011,.032,'htPlaster')):
        q.b(0,-.263,z,w,d,h,m,'Picture rail')
        for s in (-1,1):q.b(s*(w*.5-.013),-.025,z,d,.477,h,m,'Rail return')
    sconce(q.sub(0,-.234,1.946))
    q.b(0,-.275,.576,1.241,.107,1.119,'htIron','Back plate')
    q.b(0,-.333,.493,.589,.014,.714,'htCarbon','Fire back')
    q.b(0,-.543,.048,1.453,.75,.042,'htHearth','Slate bed')
    for j in range(2):
        for i in range(6):
            q.b((i-2.5)*.238,-.761+j*.313,.072,.235,.309,.014,'htMantel' if (i+j)%3 else 'htIron','Hearth tile',r=.002)
    for s in (-1,1):
        # Layered jambs, tiled cheek and high-relief iron scrollwork.
        q.b(.446*s,-.415,.582,.335,.241,1.019,'htBlack','Cast pier')
        q.b(.361*s,-.548,.564,.133,.046,.873,'htOxide','Tile rebate')
        for i in range(6):q.place(TILE,s*.359,-.572,.211+i*.14)
        for x in (.277,.291,.432,.466,.59):
            q.c(x*s,-.548,.559,.011 if x<.445 else .018,.861,'htIron','Reed',10)
            for z in (.205,.947):
                q.c(x*s,-.548,z,.0172,.027,'htBurnish','Collar',9)
        for i in range(6):
            q.place(SCROLL,.528*s,-.575,.294+i*.113,0,(.78,.911,.857))
        for z,w,h,d,m in ((.129,.171,.109,.127,'htBlack'),(.203,.169,.035,.123,'htIron'),(.929,.177,.033,.121,'htIron'),(.977,.156,.061,.128,'htBlack')):
            q.b(.526*s,-.531,z,w,d,h,m,'Pier moulding',r=.004)
        q.rod((s*.528,-.587,.968),(s*.528,-.612,.968),.049,'htMantel','Roundel',16)
        for t in range(6):
            flower(q,.528*s,-.619,.968,.044,.011,t*pi/3,'htBurnish',.005)
        q.b(s*.249,-.453,.611,.044,.221,.48,'htBlack','Rebated opening')
        q.b(s*.248,-.522,.547,.019,.022,.672,'htBurnish','Inner moulding')
    for z,w,h,y,d,m in [(.986,.867,.131,-.432,.201,'htCarbon'),(1.067,1.281,.068,-.403,.347,'htBlack'),(1.112,1.343,.034,-.423,.401,'htIron'),(1.141,1.382,.035,-.437,.406,'htMantel')]:
        bevel(q,'Polished shelf',0,y,z,w,d,h,m,.005,2)
    for j in range(7):q.place(SCROLL,(j-3)*.118,-.547,.983,0,(.857,.981,.857))
    for z,w in ((.844,.596),(.909,.627)):
        q.b(0,-.464,z,w,.189,.049,'htIron','Hood',r=.004)
    for i in range(4):
        a=.772+i*.027
        q.b(0,-.521,a,.486,.071,.017,'htBlack' if i%2 else 'htBurnish','Damper')
    for s in (-1,1):
        q.b(.244*s,-.503,.329,.049,.131,.503,'htBlack','Fire basket')
        for z in (.101,.519):q.c(.245*s,-.591,z,.021,.047,'htIron','Finial',12)
        q.bulb(.245*s,-.591,.563,.027,'htGold','Basket button',18)
    for k in range(6):
        y=-.598-.004*k
        filament(q,[(.465*(j/16-.5),y-.072*sin(pi*j/16),.191+.056*k-.024*sin(pi*j/16))for j in range(17)],
                 .0091,'htIron','Curved fire bar',7)
    for k in range(11):
        x=(k-5)*.043
        q.rod((x,-.59,.118),(x,-.684,.459),.006,'htBlack','Grille',7)
        q.b(x,-.596,.155,.017,.087,.094,'htMantel','Ash pan',r=.002)
    q.b(0,-.459,.116,.494,.282,.064,'htCarbon','Basket floor')
    # Cold hearth. No live fire.
    rng=Random(3229)
    for i in range(23):
        q.bulb(rng.uniform(-.187,.187),rng.uniform(-.538,-.389),rng.uniform(.142,.187),
               (rng.uniform(.026,.046),rng.uniform(.023,.062),rng.uniform(.017,.042)),rng.choice(['htCarbon','htAshes']),'Fuel',6)


def urns():
    f=Frame()
    # The contents vary by shelf. Shapes and patina are inferred from the
    # published photograph; no invented winners or legible dedications.
    with g.prototype(VASE):
        f.c(0,0,.025,.064,.05,'htDarkWood','Plinth',16,.055)
        f.b(0,-.059,.024,.049,.004,.018,'htRim','Blank ribbon')
        vase(f,'Urn','htNickel',[(.049,.049),(.056,.05),(.061,.031),(.064,.021),(.105,.011),(.123,.017),
             (.132,.016),(.137,.029),(.15,.056),(.17,.063),(.201,.061),(.225,.046),(.242,.043),(.245,.049)],19)
        for z,r in ((.061,.033),(.123,.017),(.139,.034),(.226,.049),(.247,.049)):
            f.c(0,0,z,r,.006,'htGold','Cinch',16)
        vase(f,'Domed cover','htSilver',[(.25,.049),(.253,.053),(.254,.048),(.261,.046),(.274,.024),(.277,.009)],20)
        f.bulb(0,0,.2845,(.009,.009,.011),'htGold','Finial',8)
        for side in (-1,1):
            filament(f,[(side*x,0,z)for x,z in ((.044,.233),(.056,.229),(.071,.238),(.086,.239),(.094,.226),
              (.089,.215),(.069,.202),(.062,.193))],.0042,'htBrass','Loop',7)
    with g.prototype(CUP):
        f.c(0,0,.034,.074,.068,'htDarkWood','Plinth',18,.068)
        f.b(0,-.071,.034,.084,.004,.032,'htBrass','Dedication',r=.001)
        vase(f,'Engraved chalice','htSilver',
             [(.068,.061),(.075,.061),(.08,.044),(.084,.033),(.094,.027),(.105,.017),(.116,.016),
              (.12,.024),(.133,.024),(.137,.018),(.149,.02),(.153,.038),(.165,.062),
              (.19,.078),(.221,.084),(.249,.079),(.263,.087),(.271,.087),(.271,.084),
              (.253,.076),(.224,.079),(.201,.077),(.168,.054),(.162,.031)],32)
        for s in (-1,1):
            filament(f,[(s*x,.002,z)for x,z in ((.078,.243),(.089,.244),(.105,.255),
              (.123,.258),(.138,.251),(.141,.238),(.138,.226),(.129,.211),(.11,.196),(.083,.189),(.077,.181))],
                     [.006,.006,.008,.008,.006,.005,.004,.003,.005,.006,.007],'htNickel','Double scroll handle',8)
        f.c(0,.001,.088,.028,.012,'htGold','Ring',14)
        # Both lips are continuous with the cup. The metal has an open mouth.
        filament(f,[(.0854*cos(i*tau/32),.0854*sin(i*tau/32),.271)for i in range(33)],.00233,'htSilver','Rolled rim',6)
        for z,r in [(.199,.082),(.241,.081)]:
            filament(f,[(r*cos(t*tau/21),r*sin(t*tau/21),z)for t in range(22)],.00162,'htNickel','Chased rim',5)
        f.rod((0,-.081,.221),(0,-.087,.221),.023,'htGold','Medallion',12)
def salver(a,s=.1):
    # The tilted ceremonial salver is caught by three brass clips.
    for r,y,d,m in ((s,.012,.009,'htSilver'),(.87*s,0,.018,'htNickel'),(.802*s,-.006,.016,'htSilver'),(.595*s,-.012,.009,'htBrass')):
        a.rod((0,y,s+.013),(0,y-d,s+.013),r,m,'Dish',28)
    for sign in (-1,1):
        a.bar((sign*s*.439,-s*.429,.004),(sign*s*.439,s*.418,1.281*s),.009,.008,'htBrass','Stand')
    for k in range(19):
        t=k*tau/19
        a.bulb((.937*s*cos(t)),-.001,s+.013+.937*s*sin(t),.0036,'htGold','Stud',6)
def memorabilia(f):
    f.c(0,0,.047,.092,.094,'htDarkWood','Socle',16,.083)
    f.b(0,-.09,.047,.099,.009,.052,'htCopper','Nameplate')
    vase(f,'Tall faience trophy','htPot',[(.094,.072),(.112,.08),(.124,.067),(.196,.08),(.283,.078),
         (.314,.089),(.353,.091),(.401,.068),(.421,.068),(.43,.082),(.445,.083),(.456,.062)],23)
    for z,r in ((.107,.081),(.121,.068),(.327,.091),(.429,.083)):
        f.c(0,0,z,r,.009,'htGold','Burnished rim',24)
    f.bulb(0,0,.46,(.058,.058,.087),'htIris','Glazed finial')
    for k in range(13):
        t=k*tau/13
        for j in (0,1):
            z=.202+.041*j
            a=f.sub(.081*cos(t),.081*sin(t),z,t+pi/2)
            for k in (1,-1):flower(a,0,0,0,.024,.0041,k*.642,'htLeaf'if j else'htCeramic',.0018)
        filament(f,[(.08*cos(t),.08*sin(t),.196),(.078*cos(t),.078*sin(t),.284),(.092*cos(t),.092*sin(t),.329)],.00267,'htLightBlue','Fluted stalk',5)
    for s in (-1,1):
        filament(f,[(s*x,0,z)for x,z in ((.076,.241),(.093,.251),(.119,.278),(.124,.327),(.108,.371),(.077,.367))],.007,'htGold','Loop',8)
def cabinets(q):
    for side in (-1,1):
        # Cabinet x is image horizontal for the #13 camera.
        a=q.sub(1.245*side,-.173,.064)
        a.b(0,.147,.941,.847,.038,1.857,'htAsh','Case back')
        for i in range(7):a.b((i-3)*.11,.124,.927,.108,.011,1.839,'htHoney'if i%3 else'htAsh','Lining veneer')
        for sign in (-1,1):
            x=sign*.421
            a.b(x,0,.927,.054,.344,1.854,'htCase','Upright',r=.006)
            a.b(x,-.192,.925,.097,.052,1.851,'htCase','Face frame',r=.005)
            a.b(x-sign*.046,-.202,.927,.017,.043,1.744,'htHoney','Splayed stile',r=.002)
            for j in range(9):
                for y in (-.109,.071):
                    a.rod((sign*.395,y,.329+j*.155),(sign*.391,y,.329+j*.155),.0041,'htOxide','Pin hole',6)
        for h in (.063,1.806):
            a.b(0,-.019,h,.934,.401,.107,'htCase','Pediment',r=.006)
            a.b(0,-.216,h-.039,.839,.016,.019,'htHoney','Reed',r=.002)
        a.b(0,-.035,.015,.856,.321,.068,'htDarkWood','Toe')
        # Thin glazed door, a pair of butt hinges and a morticed latch.
        a.b(0,-.183,.933,.732,.007,1.661,'clearPane','Protective glass')
        for x in (-.358,.358):a.b(x,-.191,.931,.006,.013,1.673,'htGold','Door channel')
        for z in (.315,1.554):
            a.c(side*.369,-.222,z,.0081,.072,'htCopper','Hinge',12)
            for h in (-.029,.029):a.c(side*.369,-.222,z+h,.0087,.014,'htGold','Bead',10)
        a.rod((-side*.395,-.216,.966),(-side*.395,-.237,.966),.0184,'htGold','Barrel',16)
        a.b(-side*.395,-.238,.966,.0037,.003,.011,'htCarbon','Mortice')
        heights=(.123,.552,.969,1.366)if side>0 else (.123,.742,1.091,1.408)
        for j,h in enumerate(heights):
            a.b(0,-.031,h,.788,.302,.014,'clearPane','Shelf')
            a.b(0,-.173,h,.786,.012,.011,'htNickel','Edge')
            a.b(0,.114,h-.016,.786,.03,.026,'htCase','Shelf rail')
            for sign in (-1,1):
                a.b(.381*sign,-.021,h-.012,.032,.168,.013,'htBrass','Support')
            t=a.sub(0,-.036,h+.0071)
            if j==0 and side<0:memorabilia(t.sub(-.094,.021))
            elif j==1 and side>0:
                salver(t.sub(.157,.031),.149)
                t.place(VASE,-.185,0,0,.42,1.04)
            elif j==2 and side<0:
                salver(t.sub(-.199,0),.091);t.place(CUP,.104,0,0,.08,.81)
            elif j==0 and side>0:
                t.place(CUP,-.062,.016,0,.063,1.37)
                t.place(VASE,.213,-.029,0,.227,.694)
            elif j==3 and side>0:
                t.place(VASE,-.077,-.015,0,-.133,.974)
                salver(t.sub(.194,-.028,0,.196),.098)
            else:
                scale=min(1.293,(heights[j+1]-h-.044 if j<3 else .282)/.276)
                size=.94*scale
                t.place(CUP,side*(.071 if j%2 else -.077),.015,0,.044*j,size)
                if side>0 or j==3:t.place(VASE,-.213*side*(1 if j%2 else -1),-.009,0,-.102,.534)
        a.b(0,-.089,1.747,.714,.042,.011,'htRice','Concealed strip')
        a.light('Huntley | cabinet top',(0,-.116,1.713),3.8,.628,.064,(0,.103,.724),(1.,.859,.527))
        a.light('Huntley | cabinet kick',(0,-.143,.538),1.88,.428,.036,(0,.036,.12),(1.,.781,.446))
    # A light alloy stool alongside the hearth.
    f=q.sub(.986,-.651,.026,-.179)
    f.c(0,0,.415,.178,.029,'htNickel','Round seat',24)
    f.c(0,0,.434,.145,.014,'htFilm','Plate',24)
    for i in range(4):
        t=i*tau/4
        a=f.sub(a=t)
        a.bar((.186,0,.014),(.123,0,.41),.032,.031,'htNickel','Tapered leg')
        a.bar((.148,0,.162),(0,.148,.162),.017,.017,'htDarkWood','Brace')
        a.c(.189,0,.012,.024,.024,'htCarbon','Black glide',9)
def escutcheon(q):
    # Reconstructed ceremonial crest. The photographed inscription is too
    # small to transcribe. Three curved charges are purely ornamental.
    def outline(scale,y,m):
        full=[(.0,.391),(.103,.343),(.215,.32),(.302,.306),(.302,.099),(.287,-.079),(.227,-.19),(.145,-.28),(0,-.377)]
        q.section([(s*x*scale,z*scale)for s,pts in ((1,full),(-1,full[-2:0:-1]))for x,z in pts],y-.013,y,m,'Shield')
    for t,d,m in ((1.,0,'htDarkWood'),(.979,-.015,'htBurnish'),(.936,-.031,'htOxide'),(.897,-.047,'htGold'),(.85,-.06,'htTeal')):
        outline(t,d,m)
    q.section([(-.254,.035),(.254,.035),(.241,-.076),(.184,-.172),(.127,-.231),(0,-.315),(-.115,-.235),(-.193,-.154),(-.239,-.068)],-.081,-.069,'htRed','Field')
    for j in range(3):
        k=.212-.047*j
        xz=[(k*(i/10-1),-.024-.081*j+.046*sin(i*pi/20))for i in range(21)]
        filament(q,[(x,-.093,z)for x,z in xz],.0123,'htCream','Curved charge',7)
        q.b(-k,-.092,-.021-.081*j,.014,.017,.043,'htGold','Enamel finish')
    for i in range(3):
        a=q.sub(.155*(i-1),-.079,.099)
        a.b(0,0,.034,.107,.026,.080,'htIvory','Tower')
        a.b(0,0,.079,.127,.036,.018,'htGold','Corbel')
        for s in (-1,1):
            a.b(.039*s,0,.106,.03,.024,.037,'htGold','Crown')
            a.b(.031*s,-.014,.049,.012,.003,.024,'htDarkWood','Loop')
        a.b(0,-.016,.019,.019,.008,.049,'htOxide','Gate')
    for t in range(16):
        q.b(.232*cos(t*pi/15),-.086,.222+.058*sin(t*pi/15),.008,.009,.019,'htGold','Bead')


def sash(w,x):
    # The lower light is clear of the small upper glazing bars. The two
    # independently framed boxes pass one another at the meeting rail.
    a=w.sub(x,0)
    for s in (-1,1):
        a.b(s*.785,.041,1.734,.092,.429,1.997,'htSash','Box jamb')
        a.b(s*.742,.043,1.734,.025,.225,1.934,'htRail','Parting bead')
        a.b(s*.776,-.184,1.719,.127,.036,2.104,'htSash','Architrave')
        a.b(s*.839,-.209,1.718,.013,.017,2.109,'htRail','Ovolo')
        a.b(s*.714,-.213,1.722,.019,.019,2.011,'htSash','Stop')
    for z in (.781,2.693):
        a.b(0,.03,z,1.591,.402,.079,'htRail','Head')
    for z in (.721,2.758):
        a.b(0,-.194,z,1.812,.058,.083,'htSash','Frame return')
        a.b(0,-.222,z,1.797,.026,.023,'htRail','Bead')
    a.b(0,-.068,.771,1.842,.423,.048,'htRail','Interior sill')
    for j,(y,lo,hi) in enumerate(((.01,.808,1.838),(.087,1.78,2.671))):
        for s in (-1,1):
            a.b(s*.704,y,.5*(lo+hi),.048,.064,hi-lo,'htRail','Stile')
        for z in (lo+.033,hi-.033):a.b(0,y,z,1.417,.069,.066,'htRail','Meeting rail')
        a.b(0,y,(lo+hi)*.5,1.372,.007,hi-lo-.079,'clearPane','Glass')
        if j:
            for k in range(1,5):
                a.b(-.685+1.37*k/5,y,(lo+hi)*.5,.019,.038,hi-lo-.098,'htSash','Ovolo glazing bar')
            for k in (1,2):a.b(0,y,lo+k*(hi-lo)/3,1.385,.037,.018,'htSash','Ovolo glazing bar')
    a.b(0,-.033,1.817,.094,.013,.031,'htNickel','Sash fastener')
    a.rod((-.024,-.051,1.825),(.036,-.051,1.856),.0089,'htGold','Lever',9)
    for s in (-1,1):
        a.rod((s*.519,-.023,.858),(s*.519,-.057,.858),.011,'htNickel','Pull',8)
        a.b(s*.519,-.061,.858,.071,.013,.018,'htNickel','Grip',r=.002)
    # Interior radiator under the window.
    a.b(0,-.202,.425,1.164,.062,.542,'htSash','Radiator')
    for i in range(26):
        a.b((i-12.5)*.043,-.247,.419,.029,.031,.505,'htRail','Fin',r=.004)
    for s in (-1,1):
        a.c(s*.652,-.218,.127,.012,.226,'htSash','Pipe',10)
        a.c(s*.652,-.218,.261,.026,.074,'htNickel','Valve',10)
        a.rod((s*.655,-.218,.251),(s*.571,-.218,.251),.012,'htRail','Elbow',10)
def cove(f,length,teeth=True):
    # Profile points are positive into the room and measured down from the ceiling.
    section=[(.0,.0),(.186,.0),(.186,.017),(.177,.024),(.164,.027),(.158,.041),(.147,.041),
             (.138,.069),(.129,.074),(.115,.078),(.115,.095),(.101,.101),(.088,.109),(.081,.118),
             (.076,.132),(.074,.148),(.058,.148),(.049,.154),(.048,.17),(.031,.172),(.0,.172)]
    section=[(-v,3.019-z)for v,z in section]
    def pos(x):return lambda y,z:(x,y,z)
    ring(f,[pos(.0),pos(length)],section,'htPlaster','Stepped coving',False)
    if teeth and length>.126:
        n=max(1,round(length/.073))
        for j in range(n):
            f.b(length*(j+.5)/n,-.124,2.94,.031,.035,.034,'htRail','Dentil')
    for v,z,r,m in ((.071,2.872,.006,'htRail'),(.181,2.995,.006,'htPlaster')):
        f.rod((0,-v,z),(length,-v,z),r,m,'Cornice bead',8)
def apply_materials():
    import bpy,finishes
    hides={'htLeather','htPanel','htBuff','htPipe','htThread','htSeam'}
    wood={'htCase','htAsh','htHoney','htEnd','htOak','htSap','htBeech','htDarkWood','htBoard','htFloor','htPale'}
    metal={'htBlack','htIron','htBurnish','htMantel','htGold','htSilver','htNickel','htCopper','htOxide','htBrass','htRim'}
    tiles={'htCeramic','htIris','htRuby','htLeaf','htMint','htCream','htIvory','htPot','htTeal','htRed'}
    emission={'htFlax':.35,'htLamp':6.6,'htRice':2.85}
    for key,h in PALETTE.items():
        m=bpy.data.materials.get(key)
        if not m or not m.use_nodes:continue
        tree=m.node_tree
        bs=next((n for n in tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
        if bs is None or tree.nodes.get('Huntley • Surface'):continue
        def colour(scale):return tuple(min(1.,v*scale) for v in finishes.rgb(h)[:3])+(1.,)
        def node(tag,name,x,y):
            n=tree.nodes.new('ShaderNode'+tag);n.location=x,y;n.label=name;n.name='Huntley • '+name
            return n
        def feed(a,b):tree.links.new(a,b)
        def noise(tag,source,scale,detail,x,y):
            n=node('TexNoise',tag,x,y);feed(source,n.inputs['Vector'])
            n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail
            n.inputs['Roughness'].default_value=.636
            return n.outputs['Fac']
        def bump(h,x,y,amount=.25,d=.00043):
            n=node('Bump','Pores',x,y);feed(h,n.inputs['Height'])
            n.inputs['Distance'].default_value=d;n.inputs['Strength'].default_value=amount
            feed(n.outputs[0],bs.inputs['Normal'])
        inp=bs.inputs
        if key in emission:
            inp['Emission Color'].default_value=colour(1.)
            inp['Emission Strength'].default_value=emission[key]
            if hasattr(m,'cycles')and hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
        if key in tiles:
            inp['Roughness'].default_value=.247
            inp['Coat Weight'].default_value=.443
            inp['Coat Roughness'].default_value=.112
        if key in metal:
            inp['Metallic'].default_value=.91 if key in ('htNickel','htGold','htSilver')else .654
            inp['Roughness'].default_value=.178 if key in ('htNickel','htGold','htSilver')else (.387 if key=='htIron' else .255)
            if key in ('htBurnish','htMantel','htBrass'):inp['Coat Weight'].default_value=.3
        if key not in wood|hides|{'htSmoke','htPigment','htNavy','htSash','htBurnish','htIron','htMantel','htHearth','htFlax'}:continue
        p=node('NewGeometry','Surface',-1368,284).outputs['Position'];source=p
        plaster=key in {'htSmoke','htPigment'}
        dark,light=.815,1.157
        if key in wood:
            # Rotate world coordinates into the Lewis room. The plank grain
            # runs down the room; cabinet uprights run vertically.
            rot=node('VectorRotate','Room axes',-1190,280)
            rot.rotation_type='Z_AXIS';rot.inputs['Angle'].default_value=.123;feed(p,rot.inputs['Vector'])
            axes=node('VectorMath','Joinery direction',-942,291);axes.operation='MULTIPLY'
            axes.inputs[1].default_value=(.81,.053,1.88)if key not in ('htCase','htAsh','htDarkWood')else (.792,.951,.063)
            feed(rot.outputs[0],axes.inputs[0]);source=axes.outputs[0]
            dark,light=(.461,1.39)if key in ('htFloor','htOak','htPale','htSap')else(.697,1.282)
        if plaster:dark,light=.524,1.357
        if key in hides:dark,light=.673,1.265
        scale=24.73 if key in wood else 4.642 if plaster else 7.61
        h0=noise('Rubbed colour',source,scale,5.2,-717,381)
        ramp=node('ValToRGB','Diffuse variation',-423,395);feed(h0,ramp.inputs[0])
        for el,v,z in zip(ramp.color_ramp.elements,(dark,light),(.284,.701)):
            el.color=colour(v);el.position=z
        feed(ramp.outputs[0],inp['Base Color'])
        grain=noise('Fine grain',source,458.7 if key in hides else 156.8 if key in wood else 118.34,3.54,-722,-124)
        bump(grain,-326,-114,.394 if key in hides else .293,.00033 if key in hides else .0011 if plaster else .00049)
        if key in hides or key in wood:
            inp['Coat Weight'].default_value=.292 if key in hides else .186
            inp['Coat Roughness'].default_value=.259 if key in hides else .298
            r=node('MapRange','Polished contact',-403,86)
            for i,v in enumerate((.261,.638,.217 if key in hides else .277,.52)):r.inputs[i+1].default_value=v
            r.clamp=True;feed(grain,r.inputs[0]);feed(r.outputs[0],inp['Roughness'])
        if plaster:inp['Roughness'].default_value=.731
        elif key=='htNavy':inp['Roughness'].default_value=.457

