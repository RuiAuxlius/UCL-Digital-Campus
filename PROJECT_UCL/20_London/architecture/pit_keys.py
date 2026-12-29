"""Three original pit instruments, in metres. See research/PitKeys.md.
The public interface is PALETTE and kits(). No text, lights, external images,
scene edits or nested dependencies on other prototypes.
"""
import math as m
import geo as g
__all__=('PALETTE','kits')

PALETTE=dict(
    pkBlackSteel='24262B',pkSlateSteel='414652',pkChromeSteel='CCD1D0',pkNickelSteel='929B9E',
    pkBrushedSteel='BAB8AF',pkDeepCopper='925E33',pkBrightCopper='C98744',
    pkBellBrass='D6A455',pkPaleBrass='E0C482',pkAntiqueBrass='AF8547',
    pkRoseWood='48271E',pkBlackWood='301F1C',pkMapleWood='D8AF78',pkAmberWood='9B451F',
    pkCherryWood='A13727',pkWineWood='6D211F',pkMahoganyWood='4F201C',pkSeaWood='1C535B',
    pkOnyxRubber='1C1E21',pkGreyRubber='45464C',pkVinylRubber='272527',
    pkFeltCloth='A1353C',pkLinenCloth='B89F7C',pkTolexCloth='3C3530',pkWeaveCloth='847058',
    pkIvory='F1ECDA',pkEbony='15181D',pkPearl='EDE9D6',pkSkin='E1DAD0',
    pkAmberGlass='B66525',pkScreenGlass='152D33',pkMintLED='A3FADB',pkAmberLED='FEBC52',pkRedLED='FF593C')
_B='pkBlackSteel';_S='pkSlateSteel';_C='pkChromeSteel';_N='pkNickelSteel'
_I='pkIvory';_E='pkEbony';_F='pkOnyxRubber';_L='pkPearl';_R='pkGreyRubber'
_H='pkBellBrass';_A='pkAntiqueBrass';_D='pkDeepCopper';_M='pkMapleWood'
_PI=m.pi;_TAU=m.tau

def _dot(v,w):return sum(a*b for a,b in zip(v,w))
def _minus(u,v):return tuple(a-b for a,b in zip(u,v))
def _cross(a,b):
    return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def _norm(v):
    d=m.sqrt(_dot(v,v))
    if d<1.e-11:raise ValueError('zero tangent')
    return tuple(a/d for a in v)
def _circle(k,n):return m.cos(_TAU*k/n),m.sin(_TAU*k/n)
def _roundrect(w,d,r,n):
    r=min(r,w*.498,d*.498)
    return [(a*(w*.5-r)+r*m.cos(t),b*(d*.5-r)+r*m.sin(t))
            for j,(a,b) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1)))
            for t in [(.5*_PI)*(j+i/n)for i in range(n+1)]]
def _sleeve(rows,n,ring=False,cap=True):
    faces=[]
    for j in range(rows if ring else rows-1):
        for k in range(n):
            a=j*n+k;b=j*n+(k+1)%n
            faces.append((a,b,(b+n)%(rows*n),(a+n)%(rows*n)))
    if not ring and cap:
        faces.extend((tuple(reversed(range(n))),tuple(range((rows-1)*n,rows*n))))
    return faces

class _F3:
    """Local right-handed frame. Curved components are swept in local space."""
    def __init__(self,o=(0,0,0),a=(1,0,0,0,1,0,0,0,1)):self.o=o;self.a=a
    def p(self,x,y,z):
        a,b,c,d,e,f,h,i,j=self.a;u,v,w=self.o
        return (u+a*x+b*y+c*z,v+d*x+e*y+f*z,w+h*x+i*y+j*z)
    def at(self,q=(0,0,0),rot=0):
        if not rot:return _F3(self.p(*q),self.a)
        B=g.matrix(rot);A=self.a
        return _F3(self.p(*q),tuple(sum(A[3*i+l]*B[3*l+k]for l in range(3))for i in range(3)for k in range(3)))
    def surface(self,points,faces,mat,title='Machined section',smooth=False):
        g.mesh(title,[self.p(*p)for p in points],faces,mat,smooth)
    def box(self,x,y,z,w,d,h,mat,title='Casework'):
        verts=[(x+i*w*.5,y+j*d*.5,z+k*h*.5)for k in (-1,1)for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
        self.surface(verts,g.CUBE,mat,title)
    def panel(self,outline,z,Z,mat,title='Cut panel'):
        path=list(outline)
        if sum(x*v-y*u for (x,y),(u,v) in zip(path,path[1:]+path[:1]))<0:path.reverse()
        self.surface([(x,y,h)for h in (z,Z)for x,y in path],g.ends(len(path)),mat,title)
    def rr(self,x,y,z,w,d,h,r,mat,n=2,rim=0,title='Rounded casing'):
        ledge=min(rim,h*.34,r*.61)
        levels=[(-h/2,0),(h/2,0)]if not ledge else[(-h/2,ledge),(-h/2+ledge,0),(h/2-ledge,0),(h/2,ledge)]
        pts=[(x+a,y+b,z+dz)for dz,p in levels for a,b in _roundrect(w-p*2,d-p*2,r-p,n)]
        self.surface(pts,_sleeve(len(levels),4*(n+1)),mat,title)
    def rod(self,a,b,r,mat,n=7,R=None,title='Tubing'):
        g.beam(title,self.p(*a),self.p(*b),r,mat,n,R)
    def cyl(self,x,y,z,r,h,mat,n=12,R=None,title='Turned part'):
        self.rod((x,y,z-h*.5),(x,y,z+h*.5),r,mat,n,R,title)
    def lathe(self,x,y,profile,mat,n=32,ring=False,smooth=False,title='Spun metal'):
        verts=[(x+u*r,y+v*r,z)for r,z in profile for u,v in (_circle(i,n)for i in range(n))]
        self.surface(verts,_sleeve(len(profile),n,ring),mat,title,smooth)
    def hoop(self,x,y,z,r,t,h,mat,n=32,title='Hoop'):
        self.lathe(x,y,[(r-t,z-h/2),(r,z-h/2),(r,z+h/2),(r-t,z+h/2)],mat,n,True,False,title)
    def oval(self,xyz,scale,mat,n=10,k=6):
        # A small rounded, closed ellipsoid in this frame.
        verts=[(*[scale[l]*t*m.sin(j*_PI/k)for l,t in enumerate(_circle(i,n))],
                -scale[2]*m.cos(j*_PI/k)) for j in range(1,k)for i in range(n)]
        faces=_sleeve(k-1,n,False,False)
        q=len(verts);verts.extend(((0,0,-scale[2]),(0,0,scale[2])))
        for i in range(n):
            j=(i+1)%n
            faces.extend(((q,j,i),(q+1,q-n+i,q-n+j)))
        self.at(xyz).surface(verts,faces,mat,'Rounded bead',True)
    def girder(self,p,q,w,d,mat,title='Rail'):
        x,y,z=_minus(q,p)
        length=m.sqrt(x*x+y*y+z*z)
        rot=(0,m.acos(max(-1,min(1,z/length))),m.atan2(y,x))
        self.at(p,rot).box(0,0,length/2,w,d,length,mat,title)
    def wire(self,path,r,mat,n=6,title='Flexible cable'):
        """Parallel-transport section. Centres at mechanical terminals."""
        verts=[];last=None
        for i,p in enumerate(path):
            t=_norm(_minus(path[min(len(path)-1,i+1)],path[max(i-1,0)]))
            if last is None:last=(0,0,1)if abs(t[2])<.88 else(0,1,0)
            x=_norm(_cross(last,t));last=_norm(_cross(t,x))
            radius=r[i]if isinstance(r,(list,tuple))else r
            for j in range(n):
                a,b=_circle(j,n)
                verts.append(tuple(u+radius*(a*v+b*w)for u,v,w in zip(p,x,last)))
        self.surface(verts,_sleeve(len(path),n),mat,title,True)
    def cable(self,points,r=.0034,mat=_F,n=5,steps=3):
        path=[]
        for i in range(len(points)-1):
            p,q=points[i:i+2]
            a=points[max(0,i-1)];b=points[min(len(points)-1,i+2)]
            for k in range(steps):
                t=k/steps
                path.append(tuple(.5*(2*v+(w-u)*t+(2*u-5*v+4*w-h)*t*t+
                     (-u+3*v-3*w+h)*t**3)for u,v,w,h in zip(a,p,q,b)))
        self.wire(path+[points[-1]],r,mat,n)
W=_F3()

def _dial(f,x,y,z,angle,r=.0075,col=_B):
    h=r*1.64
    f.cyl(x,y,z+.00048,r*1.139,.001,_N,12)
    n=16 if r>=.01 else 12
    b=f.at((x,y,z),angle)
    b.lathe(0,0,[(r*.92,h*.03),(r,h*.16),(r*.936,h*.884),(r*.887,h*.976),
                 (r*.78,h)],col,n,False,False,'Encoder')
    b.cyl(0,0,h,r*.77,.00071,_R if col==_B else col,n)
    b.box(0,r*.427,h+.00059,r*.165,r*.86,.00052,_I,'Indicator')
    if r>.013:
        for j in range(n):
            v=b.at(rot=_TAU*(j+.5)/n)
            v.girder((r*.989,0,h*.17),(r*.919,0,h*.848),.0007,.00123,_S,'Knurl')
    for i in range(9):
        v=f.at((x,y,z+.00033),(i-4)*.564)
        v.box(0,r*1.303,0,r*.115,r*(.224 if i%4==0 else .122),.00042,
              _I if i%4==0 else _N,'Encoder scale')
def _digits(f,x,y,z,txt,h,dye):
    # Centred seven-segment instrument display. Individual etched strokes.
    chars={'0':'abcdef','1':'bc','2':'abdeg','3':'abcdg','4':'bcfg','5':'acdfg','6':'acdefg','7':'abc',
           '8':'abcdefg','9':'abcdfg','P':'abefg','A':'abcefg','E':'adefg'}
    for j,c in enumerate(txt):
        u=x+(j-.5*(len(txt)-1))*.831*h
        for s in chars[c]:
            a,b=(((0,.5),(.278,.25),(.278,-.25),(0,-.5),(-.278,-.25),(-.278,.25),(0,0))['abcdefg'.index(s)])
            f.box(u+a*h,y+b*h,z,(.494 if a==0 else .084)*h,(.079 if a==0 else .416)*h,.00044,dye,'Seven segment')
# Hairline legends cut from the surface. Each path traverses a 3 x 5 grid.
# Keeping them in the prototype avoids font lookups and thousands of objects.
_LETTERS={
 'A':'06D82 68','B':'0CDB76 7520','C':'EC02','D':'0CDB510','E':'EC02 67',
 'F':'EC0 67','G':'EC0287','H':'C0 E2 68','I':'CE D1 02','J':'CE1 10',
 'K':'C0 E62','L':'C02','M':'0C7E2','N':'0C2E','O':'0CE20','P':'0CE86',
 'Q':'0CE20 72','R':'0CE86 72','S':'EC6820','T':'CE D1','U':'C02E',
 'V':'C1E','W':'C072E','X':'C2 E0','Y':'C7E 71','Z':'CE02','0':'0CE20','1':'9D1 02','2':'CE8602','4':'C68 E2','6':'EC0286','8':'0CE20 68',' ':''
}
def _mark(f,x,y,z,txt,h,col):
    verts=[];faces=[]
    for j,c in enumerate(txt):
        for part in _LETTERS[c].split():
            pts=[(x+(j-(len(txt)-1)*.5)*.837*h+(k%3-1)*.308*h,
                  y+(k//3-2)*.25*h)for k in (int(i,16)for i in part)]
            for (a,b),(u,v) in zip(pts,pts[1:]):
                dx=u-a;dy=v-b;l=.054*h/m.hypot(dx,dy)
                dx*=l;dy*=l
                faces.append(tuple(range(len(verts),len(verts)+4)))
                for p,q in ((a-dx+dy,b-dy-dx),(u+dx+dy,v+dy-dx),
                            (u+dx-dy,v+dy+dx),(a-dx-dy,b-dy+dx)):
                    verts.append((p,q,z(p,q) if callable(z) else z))
    f.surface(verts,faces,col,'Screen print')
def _manual():
    """A0 through C8. White rear shoulders are cut round each black key."""
    pitch=.02341
    chrom={1:-.00184,3:.00184,6:-.00266,8:0.,10:.00266}
    left=.032-26*pitch
    white=[v for v in range(21,109)if v%12 not in chrom]
    black={n:left+pitch*sum(k<n for k in white)+chrom[n%12]for n in range(21,109)if n%12 in chrom}
    assert len(white)==52 and len(black)==36
    for j,k in enumerate(white):
        l=left+j*pitch+.00044;u=l+pitch-.00088
        a=black[k-1]+.00651 if k-1 in black else l
        b=black[k+1]-.00651 if k+1 in black else u
        assert l<=a<b<=u
        pts=[(l,-.144),(u,-.144)]
        if b<u:pts.extend(((u,-.092),(b,-.092)))
        pts.extend(((b,.014),(a,.014)))
        if a>l:pts.extend(((a,-.092),(l,-.092)))
        # Rounded front lip with an undercut. The backs are notched to the
        # actual accidental positions, including the first A and last C.
        levels=((-.144,.715),(-.1459,.7337),(-.1456,.7373),(-.1443,.738))
        W.surface([(x,v if j<2 else y,z) for v,z in levels for j,(x,y)in enumerate(pts)],
                  _sleeve(len(levels),len(pts)),_I,'Ivory manual')
        W.box((l+u)/2,-.142,.715,u-l-.0016,.003,.006,_L,'Front')
    for k,x in black.items():
        a=[(.00591,-.0904,.733),(.00558,-.088,.7461),(.00506,-.085,.7513)]
        W.surface([(x+s*w,v,z)for w,y,z in a for s,v in ((-1,y),(1,y),(1,.014),(-1,.014))],
                  _sleeve(3,4),_E,'Sharps and flats')
    W.box(.032,.0164,.741,1.226,.0043,.007,'pkFeltCloth','Felt')
    W.box(.032,-.146,.708,1.231,.004,.006,_D,'Rail')
def _console():
    W.rr(0,.037,.679,1.351,.356,.077,.013,_B,4,.003,'Piano case')
    W.rr(0,.117,.736,1.336,.196,.047,.011,_B,3,.0025,'Piano control bank')
    W.box(.033,-.065,.7153,1.234,.168,.0013,_E,'Keybed')
    W.box(0,-.1418,.702,1.335,.005,.012,_S,'Lip')
    W.box(0,.116,.7599,1.304,.168,.001,_S,'Control surface')
    W.box(.024,.199,.7609,1.286,.0021,.0015,'pkFeltCloth','Accent')
    for s in (-1,1):
        u=s*.669
        W.rr(u,.037,.707,.031,.362,.133,.007,'pkWineWood',3,.0019,'End cheek')
        W.rr(u,.037,.775,.0317,.359,.0028,.007,'pkCherryWood',3)
        W.box(u+s*.016,-.032,.705,.003,.158,.017,'pkMahoganyWood','Handhold')
        for t in (-.116,.029,.184):
            for z in (.666,.751):
                W.rod((u+s*.014,t,z),(u+s*.0173,t,z),.0032,_N,8)
        W.box(.652*s,.108,.763,.005,.176,.004,_N,'Trim')
    W.rr(-.618,-.059,.735,.069,.158,.039,.007,_B,3)
    for i in range(2):
        x=-.633+i*.03
        W.box(x,-.067,.755,.022,.061,.0033,_E,'Wheel slot')
        W.rod((x-.0072,-.067,.746),(x+.0072,-.067,.746),.0231,_R,24)
        for a in range(-4,5):
            W.rod((x-.007,-.067+.023*m.sin(a*.175),.746+.023*m.cos(a*.175)),
                  (x+.007,-.067+.023*m.sin(a*.175),.746+.023*m.cos(a*.175)),.0011,_B,5)
        W.box(x,-.067,.770,.015,.0021,.0017,_I,'Wheel index')
        W.box(x,-.016,.757,.018,.012,.006,_N,'Rocker')
        _mark(W,x,-.115,.75484,('PITCH','MOD')[i],.00575,_I)
    _manual()
    z=.7606
    # Long-throw fader bank to the left and a master gain dial.
    _dial(W,-.609,.131,z,.864,.018)
    _dial(W,-.609,.071,z,-.419,.0104,_N)
    for i in range(9):
        u=-.548+i*.0288
        W.box(u,.132,z,.0037,.084,.0012,_E,'Slot')
        for j in range(9):W.box(u-.007,.095+.00962*j,z,.0047 if j%4 else .007,.00087,.00098,_N,'Scale')
        t=.118+.031*m.sin(.916*i+.442)
        W.rr(u,t,z+.0042,.019,.012,.008,.0014,_B)
        W.box(u,t,z+.0086,.017,.0014,.0008,_I,'Scribe')
        W.box(u,.071,z+.0024,.016,.011,.0047,_R if i>0 else 'pkFeltCloth','Select')
        W.box(u,.057,z+.0007,.008,.0025,.0013,'pkAmberLED'if i in(0,3,4)else _B,'Cue lamp')
    # LCD with a programme number and a true segmented level display.
    W.rr(-.112,.125,z+.002,.207,.092,.0049,.004,_B)
    W.rr(-.112,.125,z+.005,.192,.076,.0017,.003,'pkScreenGlass')
    _digits(W,-.162,.128,z+.00627,'P018',.023,'pkMintLED')
    for j in range(4):
        for i in range(12):
            mtr='pkAmberLED'if i>8 else'pkMintLED'
            W.box(-.109+i*.00685,.105+.011*j,z+.00617,.0055,.005,.00042,
                  mtr if i<(11,8,6,10)[j]else _S,'LCD meter')
    _dial(W,.034,.121,z,-1.08,.0217,_N)
    _mark(W,-.608,.184,z+.00012,'STAGE 88',.009,_I)
    _mark(W,-.608,.098,z+.00012,'MASTER',.0056,_N)
    _mark(W,.034,.071,z+.00012,'BANK',.0056,_I)
    _mark(W,-.468,.184,z+.00012,'MIX',.0056,_I)
    _mark(W,.208,.184,z+.00012,'FX SEND',.0054,_I)
    for i,tag in enumerate(('LEVEL','DRIVE','TONE','MODE')):
        _mark(W,.381+.063*i,.184,z+.00068,tag,.0052,_N)
    for i in range(8):
        W.box(-.201+i*.0255,.061,z+.0027,.021,.011,.0051,_R if i!=4 else _L,'Function')
    for j in range(2):
        for i in range(8):
            W.rr(.108+i*.03,.067+.029*j,z+.0025,.0231,.0221,.0052,.0023,
                 (_E,_R,_B,'pkFeltCloth')[(i+j)%4]if i in(0,4,5)else _R)
            W.box(.108+i*.03,.063+.029*j,z+.0054,.0119,.00103,.0006,_N,'Print')
    for i in range(8):_dial(W,.109+i*.03,.151,z,m.sin(.784*i)*1.919,.0085)
    for i in range(4):
        u=.381+i*.063
        W.box(u,.112,z,.054,.148,.00093,_B,'Section')
        for j in range(2):_dial(W,u,.114+.044*j,z,1.8*m.sin(i+4*j),.011,_N if i%2 else _S)
        for j in (-1,1):
            W.box(u+.012*j,.062,z+.003,.015,.019,.006,_N if i==2 else _S,'Effect')
            W.box(u+.012*j,.081,z+.001,.0058,.003,.0013,'pkMintLED'if i+j==2 else _E,'Preamp')
    for i in range(8):W.box(.612,.07+i*.014,.761,.031,.004,.0013,_E,'Vent')
    # Recessed rear connectors, power switch and comb vents.
    W.box(-.013,.215,.694,1.274,.005,.066,_S,'Patch strip')
    for x in (-.482,-.443,-.402,-.084,-.056,-.027,.004,.117,.152,.249,.311,.384):
        W.rod((x,.217,.696),(x,.222,.696),.0097,_N,10)
        W.rod((x,.219,.696),(x,.223,.696),.00419,_E,9)
    _mark(W.at((0,.218,.697),(_PI/2,0,0)),0,.019,0,'OUTPUT',.006,_I)
    for u in (-.271,.516):
        for j in range(15):W.box(u+.009*(j-7),.219,.696,.0042,.003,.041,_E,'Vent')
    W.box(-.593,.222,.688,.041,.013,.034,_B,'IEC')
    W.box(-.532,.223,.694,.022,.014,.024,'pkFeltCloth','Switch')


def _stand():
    # Telescoping Z support. Clear between the two knees.
    for s in (-1,1):
        u=.461*s
        W.box(u,-.012,.039,.043,.529,.046,_B,'Bottom rail')
        for t in (-.252,.229):
            W.rr(u,t,.015,.061,.091,.03,.009,_F,2,.002,'Non-slip foot')
            W.box(u,t,.041,.046,.041,.049,_F,'End cap')
        W.girder((u,-.191,.041),(u,.176,.608),.043,.043,_B,'Support')
        W.girder((u,-.171,.071),(u,.046,.409),.053,.054,_S,'Telescopic sleeve')
        W.girder((u,-.217,.055),(u,-.143,.137),.083,.014,_S,'Bracket')
        W.girder((u,.174,.602),(u,.087,.605),.033,.046,_B,'Mount')
        W.box(u,.037,.611,.041,.331,.037,_B,'Arm')
        for t in (-.101,.176):W.rr(u,t,.6348,.051,.064,.013,.006,_F)
        for j in range(5):
            z=.422+.034*j;y=.055+.022*j
            W.rod((u+s*.02,y,z),(u+s*.023,y,z),.0037,_E,8)
        W.rod((u+s*.023,.029,.381),(u+s*.037,.029,.381),.0098,_C)
        W.rod((u+s*.032,.029,.381),(u+s*.048,.029,.381),.0195,_F,12)
        for t,z in ((.17,.61),(-.191,.042)):
            W.rod((u+s*.019,t,z),(u+s*.026,t,z),.0064,_N,6)
        W.girder((u,.13,.535),(.331*s,.131,.56),.032,.03,_S)
        W.box(s*.297,.13,.549,.347,.041,.038,_B,'Crossrail')
    W.box(0,.13,.549,.618,.032,.031,_S,'Link')
    for u in (-.197,.197):W.rod((u,.111,.549),(u,.097,.549),.0064,_N,6)
    # The damper, sostenuto and una corda pedals are separately pivoted.
    W.rr(.089,-.188,.0085,.243,.204,.017,.019,_F,4,.002)
    W.rr(.089,-.134,.034,.234,.084,.047,.02,_B,4,.003)
    for i in (-1,0,1):
        x=.089+i*.067
        W.box(x,-.178,.039,.036,.009,.029,_E,'Recess')
        p=W.at((x,-.169,.037),(-.122-.02*i,0,0))
        p.rr(0,-.048,0,.029,.116,.016,.011,_A,3,.003,'Brass pedal')
        p.rr(0,-.079,.006,.032,.051,.012,.014,_H,4,.0024,'Toe')
        W.cyl(x,-.111,.058,.0027,.003,_N,8)
    W.box(.089,-.143,.0588,.099,.012,.002,_N,'Pedal strip')
    # Separate rocker expression pedal and return spring.
    W.rr(-.138,-.175,.011,.101,.235,.022,.011,_F,3,.002)
    W.rr(-.138,-.177,.025,.091,.208,.021,.009,_S)
    W.rod((-.193,-.203,.044),(-.083,-.203,.044),.013,_N,12)
    p=W.at((-.138,-.203,.059),(.21,0,0))
    p.rr(0,.031,0,.087,.189,.018,.008,_B)
    for j in range(18):p.box(0,.032+.0095*(j-8.5),.012,.082,.005,.007,_R,'Tread')
    # Both pedals have their own jack. Cables clip to the back of the stand.
    for i,x in enumerate((-.138,.089)):
        s=2*i-1;t=(.117,.152)[i]
        W.rod((x,-.101,.028),(x,-.069,.028),.0059,_N)
        W.rod((t,.217,.696),(t,.25,.696),.00694,_N,9)
        def support(z):return -.191+(z-.041)*.367/.567
        W.cable([(x,-.071,.028),(x,-.044,.015),(s*.215,-.052,.0057),
            (s*.342,-.136,.0057),(s*.412,-.162,.023),(s*.43,support(.087),.087),
            (s*.43,support(.219),.219),(s*.43,support(.363),.363),
            (s*.4355,support(.447),.447),(s*.43,support(.512),.512),
            (s*.411,.174,.574),(.221,.251+.017*i,.588+.019*i),
            (t,.263,.636),(t,.251,.692)],.00341)
        for z0 in (.219,.447):
            q=W.at((s*.456,support(z0),z0),(-m.atan(.367/.567),0,0))
            width,depth=(.074,.065)if z0<.4 else(.066,.055)
            _surround(q,0,0,-.0055,width,depth,.008,.0039,.011,_F,2)
            q.box(-s*(width*.5-.005),0,0,.012,.015,.015,_R,'Retainer')
    # A short loom restraint under the keybed.
    W.box(.232,.228,.601,.019,.079,.043,_F,'Cable clip')
    W.girder((.231,.202,.604),(.231,.16,.65),.021,.014,_B)

def _headset():
    # Cups face one another. The flexible headband hangs on a steel peg.
    x=-.688
    W.rod((-.682,.015,.685),(-.731,.015,.685),.0056,_N,9)
    W.rod((-.727,.015,.685),(-.727,.015,.698),.0067,_F,8)
    f=W.at((x,.015,.547))
    for s in (-1,1):
        ear=f.at((0,s*.069,0),(-s*_PI*.5,0,0))
        ear.lathe(0,0,[(.046,-.011),(.047,-.002),(.043,.009),(.034,.014),(.025,.016)],_B,20)
        ear.hoop(0,0,.008,.044,.0017,.004,_N,18)
        ear.lathe(0,0,[(.031,-.032),(.043,-.03),(.048,-.021),(.046,-.011),
                     (.039,-.008),(.027,-.011),(.023,-.021),(.024,-.029)],'pkVinylRubber',20,True,True)
        ear.cyl(0,0,.017,.026,.003,_R,18)
        for i in (-1,0,1):ear.box(i*.007,0,.019,.0024,.016+.004*(i+1),.001,_N,'Ear grille')
        f.wire([(0,s*.086,.002),(0,s*.091,.028),(0,s*.094,.059),(0,s*.087,.071)],.0045,_S)
        f.box(-.005,s*.091,.062,.033,.011,.032,_F,'Slider')
        for a in (-1,1):
            f.cable([(a*.005,s*.091,.062),(a*.024,s*.081,.052),
                 (a*.043,s*.076,.031),(a*.048,s*.069,.003)],.0026,_N,6)
            f.rod((a*.043,s*.069,.002),(a*.0508,s*.069,.002),.0073,_S,10)
            f.rod((a*.049,s*.069,.002),(a*.0512,s*.069,.002),.0034,_C,10)
    # The band has two adjustable stainless-steel straps with a leather pad.
    for s in (-1,1):
        f.wire([(-.012+s*.008,.091*m.cos(_PI*i/19),.063+.083*m.sin(_PI*i/19))for i in range(20)],.0023,_N,5)
    f.wire([(-.012,.084*m.cos(_PI*i/20),.067+.09*m.sin(_PI*i/20))for i in range(4,17)],.0143,'pkVinylRubber',9)
    W.rod((-.691,-.055,.508),(-.691,-.055,.483),.0046,_S)
    W.rod((-.599,-.14,.689),(-.599,-.177,.689),.0069,_N,10)
    W.cable([(-.691,-.055,.484),(-.68,-.087,.392),(-.642,-.117,.336),(-.585,-.14,.36),
             (-.57,-.163,.541),(-.587,-.183,.644),(-.599,-.176,.689)],.00237)

def _mixer():
    # Compact angled monitor mixer perched above the rear right of the piano.
    for x in (.361,.573):
        W.rod((x,.206,.731),(x,.245,.813),.011,_B)
        W.girder((x,.213,.746),(x,.156,.837),.013,.016,_S)
    f=W.at((.469,.218,.836),(.268,0,0))
    f.rr(0,0,0,.274,.153,.038,.008,_B,3,.002)
    f.rr(0,0,.019,.264,.146,.003,.004,_S)
    for sign in (-1,1):f.box(sign*.134,0,.005,.006,.151,.042,'pkWineWood','Mixer cheek')
    for i in range(6):
        u=(i-3.39)*.034
        f.box(u,0,.021,.028,.136,.001,_B,'Channel')
        for j in range(2):
            _dial(f,u,.018+.027*j,.0216,m.sin(1.39*i+j)*1.82,.0075,_S if j else _N)
        f.box(u,-.029,.022,.0028,.047,.0011,_E,'Throw')
        f.box(u,-.041+.018*m.sin(i*.909+.544),.025,.018,.009,.006,_I if i not in(1,4)else'pkFeltCloth','Fader')
        f.box(u,-.059,.022,.021,.0069,.001,_I,'Tape')
        _digits(f,u,-.059,.02274,str(i+1),.0047,_B)
        for j in range(5):f.box(u-.006,-.047+.009*j,.02158,.0031,.00079,.00032,_L,'Scale')
        f.box(u,.062,.0219,.009,.003,.0011,'pkMintLED'if i in (2,4)else _R,'Lamp')
    _dial(f,.09,-.042,.021,.731,.014)
    f.box(.09,.019,.022,.044,.078,.002,'pkScreenGlass','Stereo meter')
    for i in range(2):
        for j in range(10):f.box(.084+i*.012,-.011+j*.0066,.0234,.0086,.004,.0009,
                                _S if j>7+i else'pkRedLED'if j==8 else'pkAmberLED'if j>5 else'pkMintLED','Meter')
    for x in (-.114,-.064,.026,.071):
        f.rod((x,.074,.004),(x,.084,.004),.0067,_N,9)
        f.rod((x,.081,.004),(x,.085,.004),.003,_E,9)
    for j,x in enumerate((-.114,-.064)):
        a=f.p(x,.084,.004);u=.249+.062*j
        W.rod((u,.219,.696),(u,.241,.696),.0062,_N)
        W.cable([a,(a[0],.311,.836),(a[0]+.021,.31,.754),(u+.017,.289,.656),(u,.241,.696)],.0031)

def _patch():
    """Low stage box with three audio lines and a separately keyed inlet.
    Four flexible tails mate with pit_play.cables() in the assembled pit.
    """
    q=W.at((-.548,.109,0))
    q.rr(0,0,.0038,.115,.069,.0076,.006,_F,2,.001,'Stage box pad')
    q.rr(0,0,.03,.118,.072,.048,.005,_B,3,.0017,'Stage box')
    q.rr(0,0,.055,.116,.071,.003,.004,_S,2,.0007,'Cover')
    for s in (-1,1):
        for t in (-1,1):q.cyl(.05*s,.027*t,.057,.0023,.0016,_N,7)
    _mark(q,0,.018,.05678,'STAGE INPUT',.006,_L)
    q.box(-.026,0,.0567,.0014,.041,.0005,_N,'Isolation line')
    for j,label in enumerate(('L','R','AUX','AC')):
        u=.039-.026*j
        x=u-.548
        tag=(_I,'pkFeltCloth',_R,'pkBrightCopper')[j]
        _mark(q,u,-.015,.05686,label,.0058,_I)
        q.box(u,-.004,.05677,.014,.0026,.00063,tag,'Cable colour')
        # Terminal faces are set back from the walking surface, with a
        # strain relief curving down to the low outgoing multicore bundle.
        q.rod((u,-.033,.019),(u,-.038,.019),.0108,_N,6 if j!=3 else 12)
        q.rod((u,-.037,.019),(u,-.044,.019),.0094,_B,11)
        q.rod((u,-.042,.019),(u,-.045,.019),.00861,tag,11)
        q.wire([(u,-.065,.006),(u,-.059,.0071),(u,-.053,.0097),
                (u,-.047,.0152),(u,-.043,.019)],(.00478,.0051,.0059,.0065,.0067),
                _F,8,'Stage tail')
        if j<3:
            q.rod((u,.035,.027),(u,.041,.027),.0096,_N,9)
            q.rod((u,.041,.027),(u,.058,.027),.0081,_B,10)
            q.rod((u,.047,.027),(u,.051,.027),.0084,tag,10)
            start=(-.482,-.443,-.402)[j]
            W.rod((start,.22,.696),(start,.241,.696),.0064,_B,10)
            W.rod((start,.227,.696),(start,.231,.696),.0066,tag,9)
            x1=-.505-.009*j
            W.cable([(start,.239,.696),(start,.272+.008*j,.677),
                     (x1,.206+.006*j,.557),(x1,.156,.398),
                     (x,.194,.127),(x,.19,.048),(x,.167,.027)],.00318)
        else:
            q.rr(u,.04,.029,.023,.017,.019,.004,_F,2,.001,'Supply')
            q.rod((u,.048,.029),(u,.060,.029),.0064,_F,9,.0048)
            W.rr(-.593,.238,.688,.03,.023,.024,.005,_F,2,.001,'Mains plug')
            W.rod((-.593,.249,.688),(-.593,.262,.688),.0066,_F,9,.0054)
            W.cable([(-.593,.261,.688),(-.593,.292,.662),
                     (-.555,.221,.549),(-.568,.177,.312),
                     (x,.2,.114),(x,.193,.047),(x,.169,.029)],.00422)
    W.rr(-.514,.156,.398,.032,.012,.012,.004,'pkVinylRubber',2,.001,'Velcro')
    W.box(-.498,.155,.398,.008,.015,.014,_R,'Keeper')

def _keys():
    _console();_stand();_headset();_mixer();_patch()


def _tripod(x,y,H,span,phase=0,heavy=False):
    """Three rubber shoes on the deck, clamped steel legs and a sliding column."""
    f=W.at((x,y,0))
    r=.017 if heavy else .012
    transition=min(.305,H*.716)
    f.cyl(0,0,(.048+transition)/2,r,transition-.048,_N,12)
    f.cyl(0,0,(transition+H)/2,r*.777,H-transition+.017,_C,12)
    f.cyl(0,0,.047,r+.0015,.018,_F,12)
    for j,z in enumerate((.083,.228,transition)):
        f.cyl(0,0,z,r+.006,.028,_S if j==0 else _N,12)
        f.cyl(0,0,z+.012,r+.008,.004,_C)
        if j:
            f.rod((r-.002,0,z),(r+.019,0,z),.0037,_C)
            f.box(r+.019,0,z,.005,.023,.009,_S,'Wing nut')
    for j in range(3):
        foot=f.at(rot=phase+j*_TAU/3)
        foot.rr(span,0,.014,.046,.037,.028,.009,_F,2,.003,'Foot')
        for s in (-1,1):
            v=s*.006
            foot.girder((.014,v,.232),(span-.004,v,.021),.016,.0044,_C,'Double brace')
        foot.girder((.014,0,.079),(.516*span,0,.125),.012,.006,_N,'Leg link')
        foot.rod((.516*span,-.011,.125),(.516*span,.011,.125),.0038,_B)
        foot.rod((span-.006,-.016,.021),(span-.006,.016,.021),.0048,_S)
    return f

def _head_port(f,r,z):
    """The front skin is an actual eccentric annulus around the microphone port."""
    n=64;px=-.096;py=.101;port=.046
    skin=[(x+t*u,y+t*v,z)for x,y,t in ((0,0,r),(px,py,port))
          for u,v in (_circle(j,n)for j in range(n))]
    f.surface(skin,[(j,(j+1)%n,(j+1)%n+n,j+n)for j in range(n)],'pkSkin','Ported resonant head')
    f.hoop(px,py,z+.0001,.055,.009,.003,_B,32,'Sound port')
    f.hoop(px,py,z+.0014,.053,.002,.0011,_N,32)
    f.hoop(0,0,z+.0005,r-.013,.002,.0007,_A,48)
    # A small paired-dash stamp. No branded artwork.
    for i in (-1,0,1):
        f.rr(i*.017,-.155,z+.0011,.008,.024-.011*abs(i),.0017,.003,_B)
def _drum(f,r,d,count,kind):
    """d is total shell depth. +local z is the batter, or the resonant side of the kick."""
    kick=kind=='bass';snare=kind=='snare'
    b=d*.5;finish='pkBrushedSteel'if snare else'pkSeaWood'
    n=56 if kick else 40
    f.hoop(0,0,0,r,.0072,d,finish,n,'Rolled shell')
    if not snare:f.hoop(0,0,0,r-.0069,.0014,d-.008,_M,n,'Birch lining')
    if snare:f.hoop(0,0,0,r+.002,.0023,.006,_N,n)
    for sign in (-1,1):
        side=f.at(rot=(_PI,0,0)if sign<0 else 0)
        if kick and sign>0:_head_port(f,r,b+.001)
        else:
            side.cyl(0,0,b,r+.0003,.0021,'pkSkin' if sign>0 else 'pkIvory',n,title='Tensioned head')
            if kick:
                side.cyl(0,0,b+.0018,.056,.0021,_S,24)
            elif sign>0:
                side.hoop(0,0,b+.00124,r-.012,.0011,.0003,_N,36,'Control ring')
                side.hoop(0,0,b+.00131,r-.018,.0007,.00032,'pkLinenCloth',36)
                for j in (-1,1):side.box(j*.014,r-.034,b+.00151,.026,.002,.00039,_R,'Skin mark')
        if kick:
            side.hoop(0,0,b+.0123,r+.011,.013,.035,'pkRoseWood',n,'Bent counterhoop')
            side.hoop(0,0,b+.013,r+.0118,.0012,.018,'pkCherryWood',n,'Lacquer inlay')
            side.hoop(0,0,b+.0291,r+.0119,.0128,.002,_M,n,'Ply edge')
            side.hoop(0,0,b-.005,r+.012,.004,.0032,_C,n,'Heel')
        else:
            profile=[(r-.002,b-.011),(r+.009,b-.011),(r+.009,b-.005),
                     (r+.003,b+.004),(r+.005,b+.012),(r+.003,b+.014),
                     (r-.0001,b+.013),(r-.002,b+.004)]
            side.lathe(0,0,profile,_C,n,True,False,'Triple-flange rim')
        side.hoop(0,0,b*.782,r+.0014,.0017,.0027,
                  _C if snare else _A,n,'Shell pinstripe')
        for i in range(count):
            q=side.at(rot=_TAU*(i+.5)/count)
            # Axial compression rod, detent, captive hex head and saddle.
            base=b*.338
            rim=b+(.0298 if kick else -.002)
            U=r+(.0181 if kick else .0121)
            q.rr(r+.004,0,base,.013,.027,.031,.004,_B,2,0,'Gasket')
            q.rr(r+.009,0,base,.019,.021,.027,.006,_N,2,0,'Lug')
            q.cyl(U,0,base+.003,.0069,.027,_C,9)
            q.cyl(U,0,(base+rim)*.5,.00261,rim-base,_C,7)
            q.cyl(U,0,base+.016,.0044,.008,_S,8)
            q.rr(U-.004,0,rim-.003,.021,.019,.006,.005,_N,2,0,'Tension tab')
            if kick:q.box(U-.012,0,rim,.025,.017,.005,_C,'Claw')
            q.cyl(U,0,rim+.002,.0056,.003,_B,9)
            q.cyl(U,0,rim+.005,.0049,.005,_C,8)
            q.box(U,0,rim+.009,.0057,.0057,.005,_N,'Square head')
            q.rod((U-.0032,0,base),(U+.005,0,base),.0042,_S,7)
    # Air vent and a maker's brass plate on the near side.
    q=f.at(rot=_PI/2 if not kick else 0)
    q.rod((r-.002,0,.008),(r+.003,0,.008),.0088,_H,12)
    q.rod((r,.0,.008),(r+.004,0,.008),.0044,_B,11)
    q.box(r+.0005,0,-.015,.003,.034,.017,_A,'Shell badge')
    for j in (-1,1):q.box(r+.0023,0,-.014+.004*j,.001,.023,.0012,_D,'Stamp')
    if snare:
        # Wire strainers on the lower head, joined by a real tension strap.
        for j in range(14):
            x=(j-6.5)*.0026
            f.rod((x,-.137,-b-.0024),(x,.137,-b-.0024),.00049,_N,4)
        for s in (-1,1):
            f.box(0,s*.14,-b-.0028,.043,.018,.0026,_H,'End plate')
            f.box(0,s*.156,-b-.004,.021,.028,.003,_S,'Strap')
            f.box(0,s*.17,-.042,.021,.011,.052,_N,'Snare gate')
        f.box(0,-.179,-.014,.024,.018,.042,_S,'Throw-off')
        f.rod((0,-.185,-.016),(.038,-.196,.023),.0048,_C)
        f.rod((.038,-.196,.023),(.047,-.197,.029),.006,_F)
def _sticks(f):
    # Both sticks bear on the snare hoop. The tapered shoulder clears the head.
    for s in (-1,1):
        q=f.at((0,s*.033,.08378),(.0,.0053,.49+s*.093))
        q.rod((-.199,0,0),(.139,0,0),.00696,_M,10,.0064,'Hickory pair')
        q.rod((.139,0,0),(.19,0,0),.0064,_M,10,.0037)
        q.oval((.193,0,0),(.009,.0047,.0047),_M,10,5)
        q.oval((-.199,0,0),(.0037,.00688,.00688),_M,10,5)
        for x in (-.077,-.071,.024):q.rod((x,0,0),(x+.002,0,0),.007,_D,9)
        q.box(-.021,.0,.0067,.048,.0027,.00054,'pkRoseWood','Stick mark')
def _pedal(f,hat=False):
    f.rr(0,-.118,.006,.088,.271,.012,.021,_F,3,.001,'Foot plate')
    f.rr(0,-.222,.017,.071,.058,.012,.008,_N)
    f.rod((-.037,-.198,.024),(.037,-.198,.024),.006,_C)
    board=f.at((0,-.198,.027),(.248,0,0))
    board.panel([(-.026,0),(.026,0),(.036,.145),(.029,.163),(.014,.17),
                 (-.014,.17),(-.029,.163),(-.036,.145)],-.005,.006,_N,'Footboard')
    board.rr(0,.085,.006,.046,.136,.003,.014,_S)
    for j in range(9):board.box(0,.029+j*.014,.008,.037,.003,.002,_R,'Rib')
    if hat:
        f.rod((0,-.035,.063),(0,0,.124),.0043,_N,6)
        f.girder((0,-.044,.063),(0,0,.139),.005,.015,_S)
        return
    for s in (-1,1):
        x=s*.043
        f.box(x,-.032,.017,.023,.064,.028,_S,'Spine block')
        f.girder((x,-.032,.016),(x,-.024,.135),.016,.013,_C)
        f.rod((x-.009,-.024,.136),(x+.009,-.024,.136),.013,_S,12)
    f.rod((-.069,-.024,.136),(.069,-.024,.136),.0065,_C,9)
    f.rod((-.011,-.024,.136),(.011,-.024,.136),.022,_B,14)
    f.box(0,-.043,.097,.012,.007,.066,_S,'Chain')
    for i in range(10):
        f.rod((-.009,-.043,.068+i*.006),(.009,-.043,.068+i*.006),.0026,_N,5)
    f.rod((.057,-.024,.049),(.057,-.024,.136),.0023,_C,6)
    f.rod((.057,-.024,.028),(.057,-.024,.057),.0056,_B,6)
    f.wire([(.057+.005*m.cos(t),-.024+.005*m.sin(t),.059+.0037*t/_TAU)
            for t in (_TAU*i/6 for i in range(100))],.00092,_N,4)
    f.rod((0,-.021,.136),(0,.024,.281),.0042,_N,9)
    f.rod((0,.004,.279),(0,.025,.279),.022,_S,14)
    f.rod((0,.021,.279),(0,.043,.279),.022,'pkSkin',14)
    f.rr(0,.018,.013,.044,.058,.024,.005,_S,2,0,'Clamp')
def _kitshells():
    # A compact theatre kit, player's position on -Y.
    kick=W.at((.096,.295,.289),(-_PI/2,0,0))
    _drum(kick,.254,.2032,8,'bass')
    _pedal(W.at((.096,.129,0)))
    for s in (-1,1):
        p=(.096+s*.207,.335,.139);q=(.096+s*.332,.479,.019)
        W.rod(p,q,.0098,_C,9,.0068)
        W.rod((p[0]-.012*s,p[1],p[2]),(p[0]+.018*s,p[1],p[2]),.016,_N,10)
        W.cyl(q[0],q[1],.014,.016,.028,_F,10,.011)
    # Single tom holder on the bass drum and its angled clamp.
    W.cyl(.096,.274,.551,.02,.031,_N,14)
    W.cyl(.096,.274,.597,.0099,.089,_C,12)
    W.cyl(.096,.274,.636,.018,.034,_N,12)
    W.box(.111,.274,.626,.032,.008,.009,_B,'Lock')
    rack=W.at((-.015,.26,.755),(.252,-.067,-.243))
    _drum(rack,.127,.127,6,'rack')
    # Ball-joint socket is bolted to the shell. Neither support enters a head.
    a=rack.at(rot=.313)
    a.rod((.124,0,0),(.164,0,0),.018,_N,12)
    a.box(.131,0,0,.012,.043,.036,_B,'Plate')
    end=a.p(.158,0,0);elbow=(end[0],end[1],.646)
    W.rod((.096,.274,.639),elbow,.0118,_N,10)
    W.rod(elbow,end,.0096,_C,10)
    W.oval(elbow,(.016,.016,.016),_S,9,5)
    W.oval(end,(.02,.02,.02),_N,10,6)
    a.rod((.161,0,.007),(.161,.031,.007),.003,_C,8)
    a.box(.161,.031,.007,.019,.006,.008,_B,'Key')
    # Floor tom held by three splayed adjustable legs.
    floor=W.at((.478,.002,.511),(.036,-.027,0))
    _drum(floor,.1651,.2032,6,'floor')
    for j in range(3):
        a=.812+j*_TAU/3;x,y=m.cos(a),m.sin(a)
        p=floor.p(.181*x,.181*y,-.038)
        toe=(.478+.232*x,.002+.232*y,.016)
        mid=(p[0]+.016*x,p[1]+.016*y,.229)
        W.rod(floor.p(.161*x,.161*y,-.038),p,.016,_N,9)
        W.rod(floor.p(.181*x,.181*y,.041),mid,.0061,_C,9)
        W.rod(mid,toe,.0061,_C,9)
        W.cyl(*toe[:2],.013,.0126,.026,_F,9,.0084)
        W.cyl(*p,.0121,.031,_N,10)
    snare=W.at((-.196,-.087,.585),(.059,-.054,.06))
    _drum(snare,.1651,.127,8,'snare')
    stand=_tripod(-.196,-.087,.462,.165,_PI/2)
    for j in range(3):
        a=.287+j*_TAU/3;x,y=m.cos(a),m.sin(a)
        p=snare.p(.165*x,.165*y,-.082);q=snare.p(.173*x,.173*y,-.032)
        W.rod(stand.p(0,0,.46),p,.0061,_N,8)
        W.rod(p,q,.009,_F,8)
        W.rod(stand.p(0,0,.384),((p[0]-.196)/2,(p[1]-.087)/2,(p[2]+.459)/2),.0045,_C,7)
    _sticks(snare)
    _monitoring(snare,floor)


def _rim_pickup(f,b,angle,tag):
    """Small dynamic capsule, isolating clip and a cranked support arm."""
    a=f.at((0,0,b),angle)
    q=a.at((.1651,0,0))
    q.rr(.011,0,.02,.032,.029,.009,.003,_B)
    q.rr(.013,0,-.014,.017,.029,.008,.002,_F)
    q.rr(.021,0,.003,.01,.029,.032,.003,_B)
    q.rod((.012,0,-.002),(.037,0,-.002),.0029,_N,8)
    q.rod((.03,0,-.002),(.039,0,-.002),.0092,_R,10)
    q.cyl(.018,0,.029,.009,.018,_N,12)
    q.cyl(.018,0,.039,.0063,.008,_B,12)
    q.cable([(.018,0,.039),(.018,0,.056),(.01,0,.071),
             (-.008,0,.08),(-.021,0,.09),(-.025,0,.102)],.0048,_S,8)
    for j in range(4):q.cyl(.018,0,.044+.003*j,.0052,.0011,_F,8)
    mic=q.at((-.025,0,.102),(0,-1.99,0))
    mic.lathe(0,0,[(.006,-.048),(.009,-.041),(.01,-.013),(.012,.009),
        (.011,.018),(.0095,.021)],_B,16,False,True,'Microphone')
    mic.hoop(0,0,-.013,.0106,.004,.003,tag,12)
    mic.hoop(0,0,.0,.015,.0058,.013,_F,16)
    mic.hoop(0,0,.019,.0124,.0038,.0021,_N,16)
    mic.lathe(0,0,[(.011,.019),(.0126,.022),(.0126,.033),(.011,.036),
                (.006,.038)],_R,16,False,True,'Capsule')
    for i in range(3):mic.hoop(0,0,.023+.0042*i,.01288,.001,.00095,_S,16)
    for i in range(9):
        c=mic.at(rot=_TAU*i/9)
        c.box(0,.01233,.027,.0011,.0011,.014,_S,'Grille')
    mic.cyl(0,0,-.05,.006,.018,_F,10)
    mic.cyl(0,0,-.058,.0044,.014,_R,9,.005)
    path=[mic.p(0,0,-.064),q.p(.054,0,.132),q.p(.066,0,.112),
          q.p(.05,.008,.075),q.p(.03,.013,.042),q.p(.032,.013,-.016)]
    return path

def _plug(x,y,band):
    # Cable tails are left at the edge of the drum mat for the pit multicore.
    f=W.at((x,y,.0104),(0,_PI/2,0))
    f.cyl(0,0,.012,.004,.028,_F,9,.0067)
    f.cyl(0,0,.032,.0083,.017,_B,11)
    f.cyl(0,0,.038,.009,.0048,band,11)
    f.cyl(0,0,.053,.0104,.024,_N,14)
    f.hoop(0,0,.07,.0094,.0015,.013,_C,16)
    f.cyl(0,0,.065,.0078,.004,_F,14)
    for i in range(3):
        a=f.at(rot=i*_TAU/3)
        a.cyl(0,.0041,.07,.00081,.009,_H,6)
    return f.p(0,0,0)

def _monitoring(snare,floor):
    # Keep both cables on the inside of the kit and clip them to the steel.
    line=_rim_pickup(snare,.0635,1.52,'pkFeltCloth')
    line+=[(-.188,.112,.513),(-.174,.065,.46),(-.178,-.044,.431),
           (-.179,-.084,.391),(-.179,-.086,.337),(-.17,-.083,.236),
           (-.18,-.082,.161),(-.157,-.057,.063),(-.127,-.017,.015),
           (-.096,.038,.0053),(-.073,.116,.0041),(-.014,.204,.0041),(.068,.234,.0041),
           (.197,.226,.0041),(.326,.18,.0041),(.502,.091,.0041),(.613,.053,.0053),
           _plug(.673,.05,'pkFeltCloth')]
    W.cable(line,.00296,_F,7)
    for h in (.168,.389):W.hoop(-.196,-.087,h,.0204,.0079,.012,_F,10)
    # The floor tom's microphone follows one of the splayed legs.
    line=_rim_pickup(floor,.1016,.812,_H)
    u,v=m.cos(.812),m.sin(.812)
    anchor=floor.p(.181*u,.181*v,-.038)
    hi=floor.p(.181*u,.181*v,.041)
    mid=(anchor[0]+.016*u,anchor[1]+.016*v,.229)
    toe=(.478+.232*u,.002+.232*v,.016)
    for j,(a,b)in enumerate(((hi,mid),(mid,toe))):
        for t in (.263,.592):
            p=tuple(i+t*(k-i)for i,k in zip(a,b))
            line.append((p[0]+.011*u,p[1]+.011*v,p[2]))
        W.rod(tuple(i+.566*(k-i)for i,k in zip(a,b)),
              tuple(i+.618*(k-i)for i,k in zip(a,b)),.0141,_F,9)
    line.extend([(.642,.163,.045),(.634,.138,.012),(.643,.099,.0059),_plug(.676,.082,_H)])
    W.cable(line,.00296,_F,7)

def _bronze(f,r,lower=False):
    """Spun cymbal. Bell, bow, rolled edge, vent and turning marks."""
    n=56 if r>.19 else 44
    h=.045*(r/.205)**.62
    gauge=.00167 if not lower else .00204
    profile=[(.0058,h),(.095*r,.994*h),(.152*r,.878*h),(.207*r,.647*h),
             (.239*r,.516*h),(.287*r,.468*h),(.421*r,.414*h),(.612*r,.339*h),
             (.801*r,.221*h),(.966*r,.049*h),(r,0.)]
    section=[(u,z-gauge)for u,z in profile]+profile[::-1]
    f.lathe(0,0,section,_H if not lower else _A,n,True,True,'Spun cymbal')
    # Narrow machined grooves follow the slope rather than floating above it.
    def z(u):
        for (l,L),(k,K)in zip(profile,profile[1:]):
            if l<=u<=k:return L+(K-L)*(u-l)/(k-l)
        return 0.
    for i,(a,b,t,col)in enumerate(((.27,.018,.2,_A),(.293,.011,.27,'pkPaleBrass'),
                  (.471,.006,.19,_A),(.572,.009,.25,_A),(.771,.008,.19,'pkPaleBrass'),
                  (.913,.012,.24,_A),(.941,.004,.2,_D),(.979,.012,.22,'pkPaleBrass'))):
        pts=[(u*x,u*y,z(u)+t*.001)for u in (r*a,r*(a+b))
                for x,y in (_circle(j,n)for j in range(n))]
        f.surface(pts,[(j,n+j,n+(j+1)%n,(j+1)%n)for j in range(n)],col,'Lathe lines',True)
    if not lower:
        what='RIDE 20'if r>.23 else 'CRASH 16'if r>.19 else 'HATS 14'
        _mark(f,0,-r*.675,lambda a,b:z(m.hypot(a,b))+.00024,what,.046*r,_D)
        for a,b in ((.443,.012),(.895,.009),(.964,.012)):
            pts=[(u*x,u*y,z(u)-gauge-.00017)for u in (r*a,r*(a+b))
                 for x,y in (_circle(j,n)for j in range(n))]
            f.surface(pts,[(j,(j+1)%n,n+(j+1)%n,j+n)for j in range(n)],_A,'Underside',True)
    f.hoop(0,0,h+.00021,.014,.0043,.0019,_D,20)
    return h
def _clutch(f,z):
    f.cyl(0,0,z-.008,.017,.012,_F,14)
    f.cyl(0,0,z+.006,.014,.012,_F,14)
    f.cyl(0,0,z+.014,.014,.003,_N,14)
    f.cyl(0,0,z+.022,.0064,.014,_C,8)
    for sign in (-1,1):
        f.rod((0,0,z+.017),(sign*.017,0,z+.03),.0025,_N,7,.0049)
        f.oval((sign*.014,0,z+.027),(.006,.0029,.005),_N,7,4)
def _stand_cymbal(x,y,z,r,rot,xs,ys,phase,span):
    f=W.at((x,y,z),rot);h=_bronze(f,r)
    _clutch(f,h)
    f.rod((0,0,-.098),(0,0,h+.036),.0042,_N,10)
    f.cyl(0,0,-.033,.009,.121,_C,9)
    f.cyl(0,0,h-.019,.016,.006,_N,12)
    # Pivot allows a small amount of tilt without moving the foot.
    p=f.p(0,0,-.078);q=(xs,ys,p[2]-.142)
    stand=_tripod(xs,ys,q[2],span,phase)
    tail=tuple(a+.295*(a-b)for a,b in zip(q,p))
    W.rod(p,tail,.007,_C,10)
    W.rod(tail,tuple(.11*a+.89*b for a,b in zip(p,tail)),.011,_F,10)
    for pt in (q,p):
        W.rod((pt[0]-.018,*pt[1:]),(pt[0]+.018,*pt[1:]),.013,_S,12)
        W.rod((pt[0]-.013,*pt[1:]),(pt[0]+.023,*pt[1:]),.0078,_N,8)
        W.box(pt[0]+.022,pt[1],pt[2],.008,.022,.006,_N,'Boom lock')
    W.cyl(xs,ys,(q[2]+.453)*.5,.0114,q[2]-.453,_N,11)
    for t in (.454,q[2]-.047):
        stand.cyl(0,0,t,.0149,.029,_S,12)
        stand.rod((0,-.013,t),(.0,-.029,t),.0045,_C,7)
        stand.box(0,-.029,t,.017,.006,.006,_N,'Wing nut')

def _cymbals():
    # 14-inch hats next to the snare, with the toe lever facing the stool.
    x=-.515;y=-.057
    _tripod(x,y,.755,.194,.053)
    _pedal(W.at((x,y,0),.593),True)
    W.cyl(x,y,.552,.013,.394,_C,12)
    W.cyl(x,y,.743,.018,.027,_S,12)
    W.cyl(x,y,.871,.0037,.306,_C,10)
    for s in (-1,1):
        f=W.at((x,y,.809+.007*s),(_PI if s<0 else 0,0,0))
        h=_bronze(f,.1778,s<0)
        if s>0:_clutch(f,h)
        else:
            f.cyl(0,0,h+.008,.024,.017,_F,14)
            f.cyl(0,0,h+.019,.026,.006,_N,14)
    _stand_cymbal(-.461,.348,1.194,.2032,(.169,-.152,-.328),-.503,.354,.151,.186)
    _stand_cymbal(.481,.362,1.061,.254,(.218,-.147,.317),.588,.493,.218,.208)

def _throne():
    f=_tripod(0,-.52,.458,.208,-_PI/2,True)
    f.cyl(0,0,.378,.015,.17,_N,16)
    for k in range(10):f.cyl(0,0,.322+.011*k,.016,.0027,_S,11)
    f.cyl(0,0,.427,.031,.03,_B,10)
    f.cyl(0,0,.45,.094,.019,_S,24,.139)
    f.lathe(0,0,[(.133,.453),(.156,.454),(.169,.461),(.174,.471),(.174,.506),
                 (.167,.52),(.148,.526),(.114,.528)],'pkVinylRubber',36,False,True,'Throne cushion')
    f.hoop(0,0,.505,.175,.0026,.0036,_R,36)
    f.hoop(0,0,.473,.175,.0026,.0036,_F,36)
    for s in (-1,1):
        f.rod((.039*s,0,.434),(.092*s,0,.417),.005,_C,8)
        f.rod((0,0,.434),(.041*s,0,.434),.0067,_B,8)
def _drums():
    _kitshells();_cymbals();_throne()


# Double-cut archtop. Local XY is the face, +Z towards the player looking
# down at the strings. All dimensions below are in metres.
_SCALE=.62865
_BRIDGE=.198
_NUT=_BRIDGE+_SCALE

def _curve(start,arcs):
    """Cubic sections. The first point is emitted once."""
    out=[start]
    for a,b,p,n in arcs:
        x=out[-1]
        for j in range(n):
            t=(j+1)/n;u=1.-t
            out.append(tuple(u*u*u*h+3*u*u*t*i+3*u*t*t*k+t*t*t*l for h,i,k,l in zip(x,a,b,p)))
    return out

def _mirror(right):
    return right+[(-x,y) for x,y in reversed(right[1:-1])]

def _outline():
    return _mirror(_curve((0.,0.),[
        ((.101,.0),(.203,.047),(.203,.157),15),
        ((.203,.221),(.136,.252),(.136,.297),12),
        ((.136,.329),(.16,.35),(.16,.391),8),
        ((.16,.428),(.145,.46),(.114,.46),9),
        ((.088,.46),(.088,.419),(.069,.409),7),
        ((.041,.393),(.033,.435),(.0,.435),7)]))

def _f_hole(sign):
    # A curved clef slot, two eyes and knife nicks. The plate is actually
    # cut away here. The visible lining has its own recessed colour.
    from shapely import Polygon,Point
    contour=_curve((.118,.134),[
        ((.138,.148),(.129,.164),(.12,.19),6),
        ((.115,.207),(.113,.212),(.123,.211),4),
        ((.103,.219),(.106,.229),(.093,.259),5),
        ((.089,.269),(.077,.276),(.086,.283),5),
        ((.07,.28),(.079,.265),(.083,.254),5),
        ((.095,.223),(.104,.221),(.092,.213),4),
        ((.108,.215),(.106,.2),(.114,.184),4),
        ((.119,.173),(.128,.15),(.118,.143),6)])
    p=Polygon([(sign*x,y)for x,y in contour])
    for x,y,r in ((.115,.14,.0083),(.087,.282,.0067)):
        p=p.union(Point(sign*x,y).buffer(r,quad_segs=6))
    p=p.simplify(.00019)
    assert p.geom_type=='Polygon' and p.is_valid
    return p

def _sheet(f,p,z,mat,title,reverse=False):
    """Constrained triangles along each binding / purfling / arch contour."""
    from shapely import constrained_delaunay_triangles
    lookup={};vertices=[];faces=[]
    for t in constrained_delaunay_triangles(p).geoms:
        index=[]
        for pt in list(t.exterior.coords)[:3]:
            if pt not in lookup:
                lookup[pt]=len(vertices);vertices.append((*pt,z(pt)if callable(z)else z))
            index.append(lookup[pt])
        if t.exterior.is_ccw==reverse:index.reverse()
        faces.append(index)
    f.surface(vertices,faces,mat,title)

def _archtop(f):
    from shapely import Polygon
    from shapely.geometry.polygon import orient
    outline=_outline()
    p=Polygon(outline)
    def perimeter(path,a,b,mat,title):
        n=len(path)
        f.surface([(x,y,z) for z in (a,b)for x,y in path],_sleeve(2,n,False,False),mat,title,True)
    # Bent sides, back, lining and the central sound block.
    _sheet(f,p,0.,'pkWineWood','Archtop back',True)
    _sheet(f,p,.004,'pkBlackWood','Lining')
    perimeter(outline,.0,.0032,_I,'Binding')
    perimeter(outline,.0032,.047,'pkMahoganyWood','Ribs')
    perimeter(outline,.047,.051,_I,'Binding')
    f.box(0,.200,.028,.082,.386,.05,_M,'Centre block')
    q=p;h=.051
    for inset,next_z,colour in ((.0022,.0519,_I),(.0035,.0522,'pkBlackWood'),
                (.0043,.0524,_I),(.01,.0534,'pkMahoganyWood'),(.016,.0549,'pkWineWood'),
                (.025,.058,'pkCherryWood')):
        inside=p.buffer(-inset,quad_segs=2).simplify(.00009)
        old=set(q.exterior.coords)
        _sheet(f,q.difference(inside),lambda v:h if v in old else next_z,colour,'Carved arch')
        h=next_z;q=inside
    plate=q;underside=q
    for sign in (-1,1):
        opening=_f_hole(sign)
        reveal=opening.buffer(.0013,quad_segs=2)
        assert plate.contains(reveal)
        plate=plate.difference(reveal);underside=underside.difference(opening)
        edge=set(opening.exterior.coords)
        _sheet(f,reveal.difference(opening),lambda v:.057 if v in edge else h,
               'pkAmberWood','Clef bevel')
        perimeter(list(orient(opening,-1.).exterior.coords)[:-1],.051,.057,'pkRoseWood','Clef wall')
    _sheet(f,plate,h,'pkCherryWood','Soundboard')
    _sheet(f,underside,.051,'pkBlackWood','Plate underside',True)
    f.rod((0,.0007,.022),(0,-.005,.022),.0037,_N,9)
    f.rod((0,-.004,.022),(0,-.008,.022),.0061,_C,11)
    f.rod((-.116,.459,.024),(-.116,.467,.024),.004,_N,9)
    f.rod((-.116,.466,.024),(-.116,.469,.024),.0061,_C,11)

def _neck(f):
    # Rounded neck swept along the scale. Hollow body meets its compact heel.
    sections=((.383,.029,.057),(.402,.029,.031),(.432,.028,.026),
              (.455,.027,.037),(.486,.027,.049),(.781,.0222,.053),
              (.81,.022,.05),(_NUT+.001,.0218,.049))
    n=15
    f.surface([(w*m.cos(t),y,.068-(.068-z)*m.sin(t))for y,w,z in sections
               for t in (_PI*j/(n-1)for j in range(n))],_sleeve(len(sections),n),
               'pkMahoganyWood','Set neck',True)
    bottom=.363
    def halfwidth(y):return .0288-.0074*(y-bottom)/(_NUT-bottom)
    def board(inset):
        return [(s*(halfwidth(y)-inset),y)for s,y in ((-1,bottom),(1,bottom),(1,_NUT),(-1,_NUT))]
    f.rr(0,.374,.0627,.052,.027,.0097,.004,'pkMahoganyWood',2,.0007,'Heel extension')
    f.panel(board(0),.0672,.0735,_I,'Neck binding')
    f.panel(board(.0012),.068,.074,'pkBlackWood','Fingerboard')
    f.rr(0,_NUT,.0734,.043,.005,.0074,.0014,_I,2,.00035,'Nut')
    def fret_y(i):return _BRIDGE+_SCALE*2**(-i/12)
    for i in range(1,23):
        y=fret_y(i);w=halfwidth(y)-.0011
        f.rod((-w,y,.07442),(w,y,.07442),.00088,_C,8,title='Crowned fret')
        if i not in (3,5,7,9,12,15,17,19,21):continue
        t=(y+fret_y(i-1))*.5
        for x in ((-.0086,.0086)if i==12 else(0,)):
            f.cyl(x,t,.07365,.0035,.00086,_L,14,title='Position pearl')
            f.rod((-halfwidth(t)+.001,t+x,.0705),(-halfwidth(t)-.00013,t+x,.0705),.00118,_E,8)
    # Six tuners, staggered string posts, ferrules and rear machine covers.
    head=f.at((0,_NUT,.071),(-.219,0,0))
    path=_mirror(_curve((0,-.0006),[
        ((.014,-.0006),(.02,-.0006),(.022,0),1),
        ((.023,.017),(.04,.018),(.04,.042),5),
        ((.04,.067),(.034,.098),(.041,.133),7),
        ((.041,.142),(.028,.149),(.0,.158),5)]))
    head.panel(path,-.017,0.,'pkMahoganyWood','Headstock')
    head.panel(path,0.,.0015,_I,'Binding')
    head.panel([(x*.952,y*.979)for x,y in path],.0015,.00197,_E,'Head veneer')
    head.panel([(0,.122),(.0064,.137),(0,.148),(-.0064,.137)],.00199,.0021,_L,'Inlay')
    for s in (-1,1):
        head.panel([(s*.0075,.127),(s*.017,.139),(s*.01,.137)],.00199,.0021,_L,'Inlay')
    head.panel([(-.011,.008),(.011,.008),(.008,.027),(.0,.052),(-.008,.027)],.00195,.0038,_F,'Truss plate')
    for x,y in ((.0,.042),(.006,.012),(-.006,.012)):head.cyl(x,y,.0039,.0012,.00083,_C,9)
    for j in range(6):
        s=-1 if j<3 else 1;k=min(j,5-j)
        x=s*(.0269-.0034*k);y=.038+.035*k
        head.rr(x,y,-.023,.019,.028,.0128,.0058,_N,3,.0015,'Machine')
        head.rod((x,y,-.023),(.053*s,y,-.023),.0029,_N,8)
        head.rod((s*.034,y,-.023),(.042*s,y,-.023),.0054,_C,9)
        head.rr(s*.057,y,-.023,.014,.022,.008,.005,_L,3,.0019,'Tuning key')
        head.rod((.058*s,y,-.023),(.065*s,y,-.023),.0021,_N,6)
        head.cyl(x,y,.0022,.0072,.0018,_C,14)
        head.cyl(x,y,.004,.0056,.0028,_N,6)
        head.cyl(x,y,.0085,.003,.009,_C,11,.0027)
        head.cyl(x,y,.013,.0037,.002,_C,11)
        # Wound basses taper down to the treble strings. Straight over the
        # fretboard with an individual saddle and a second break at the nut.
        radius=(.00061,.00051,.00048,.00038,.00031,.00028)[j]
        bridge,nut=_string(j)
        W.wire([f.p(bridge[0],.152,.0678),f.p(*bridge),f.p(*nut),head.p(x-.003*s,y,.009)],
               radius,_N if j<3 else _C,6,'String')
        for m0 in range(3):head.hoop(x,y,.0086+.00123*m0,.00345,.0007,.0009,_C,10)
def _string(j):
    return ((.0104*(j-2.5),_BRIDGE+.00079*(j-2.5),.081-.00018*abs(j-2.5)),
            (.00707*(j-2.5),_NUT,.07756-.000068*abs(j-2.5)))


def _hardware(f):
    """Two enclosed humbuckers, six independently compensated saddles and a bridge."""
    for k,y in enumerate((.249,.335)):
        f.rr(0,y,.0625,.091,.044,.0102,.0046,_E,3,.0012,'Pickup ring')
        f.rr(0,y,.069,.07,.036,.0108,.0034,_C,4,.0019,'Humbucker')
        f.rr(0,y,.0744,.06,.0023,.00045,.001,_N,1)
        for s in (-1,1):
            for t in (-1,1):
                f.cyl(s*.041,y+.0174*t,.0677,.00151,.00134,_C,9)
            f.cyl(s*.04,y,.0679,.00271,.0017,_N,9)
            f.box(s*.04,y,.06873,.004,.00072,.00023,_B,'Slot')
        for i in range(6):
            u=.01007*(i-2.5);v=y+(.009 if k else -.009)
            f.cyl(u,v,.07452,.00277,.00073,_S,11)
            f.cyl(u,v,.07493,.00228,.00073,_N,10)
            f.at((u,v,.07531),.783*i).box(0,0,0,.0037,.0006,.0002,_B,'Pole screw')
    for s in (-1,1):
        for v in (.152,.198):
            f.cyl(s*.038,v,.059,.007,.004,_N,14)
            f.cyl(s*.038,v,.066,.0037,.015,_C,13)
            f.cyl(s*.038,v,.073,.0062,.0021,_N,10)
            f.box(s*.038,v,.0741,.01,.001,.00024,_B,'Screw slot')
    f.rr(0,.152,.0664,.083,.016,.011,.006,_C,4,.0015,'Stop bar')
    f.rr(0,.198,.0704,.079,.017,.0079,.005,_N,3,.00097,'Bridge')
    f.rr(0,.198,.0744,.062,.014,.0024,.0024,_S)
    for j in range(6):
        (u,v,h),_=_string(j)
        f.rod((u,.141,.0678),(u,.145,.0678),.0025,_N,9)
        f.rod((u,.149,.0678),(u,.161,.0678),.00175,_B,8)
        f.rod((u,.188,.076),(u,.209,.076),.00086,_C,7)
        f.rod((u,.187,.076),(u,.189,.076),.00173,_C,8)
        f.rr(u,v,h-.00333,.0087,.0045,.00597,.0008,_C,1,.0006,'Saddle')
    # A raised, laminated guard follows the waist without covering the sound hole.
    guard=_curve((.046,.357),[
      ((.064,.367),(.089,.355),(.099,.33),5),
      ((.096,.321),(.082,.32),(.072,.3),4),
      ((.065,.278),(.074,.246),(.064,.231),6),
      ((.059,.222),(.058,.213),(.038,.213),4)])
    guard+=[(.034,.22),(.034,.225),(.046,.225),(.046,.272),(.035,.272),(.035,.311),(.046,.311)]
    # Last step back to the shoulder follows the same outline.
    from shapely import Polygon
    shape=Polygon(guard)
    assert shape.is_valid
    f.panel(guard,.0635,.0663,_I,'Guard lining')
    f.panel(list(shape.buffer(-.0014,quad_segs=1).exterior.coords)[:-1],.06626,.0673,_E,'Pickguard')
    for x,y in ((.083,.338),(.054,.228)):
        f.cyl(x,y,.061,.0037,.007,_N,9)
        f.cyl(x,y,.0674,.00195,.001,_N,9)
    # Four translucent bell dials with individual pointers and graduation marks.
    for k,(x,y) in enumerate(((.069,.091),(.113,.078),(.086,.13),(.136,.111))):
        q=f.at((x,y,.058),(.3,-.83,1.712,-1.375)[k])
        q.cyl(0,0,.001,.0076,.0029,_N,10)
        q.lathe(0,0,[(.0119,.002),(.0131,.0036),(.0127,.0054),(.0104,.007),
         (.0092,.0155),(.0078,.016)],'pkAmberGlass',16,False,True,'Bell dial')
        q.cyl(0,0,.0162,.0067,.00062,'pkPaleBrass',14)
        q.box(0,.003,.0167,.0014,.0069,.00051,_E,'Index')
        for n in range(10):
            v=q.at(rot=(n-4.5)*.522)
            v.box(0,.01187,.0057,.00062,.0013,.00057,_I if n%3 else _L,'Knob ticks')
    f.cyl(.149,.155,.059,.0097,.00195,_N,12)
    f.cyl(.149,.155,.061,.0064,.003,_C,6)
    f.rod((.149,.155,.062),(.146,.161,.079),.002,_N,8)
    f.rod((.147,.159,.073),(.145,.163,.084),.0036,_I,10,.0045)
    # Right-angle jack and a woven lead to the combo.
    x=.043;y=.065
    f.cyl(x,y,.059,.0088,.0028,_N,13)
    f.cyl(x,y,.062,.0065,.0045,_C,6)
    f.cyl(x,y,.071,.00475,.014,_N,10)
    f.cyl(x,y,.078,.0072,.0091,_S,12)
    f.rod((x,y,.078),(x,y-.016,.078),.0066,_N,9)
    f.rod((x,y-.014,.078),(x,y-.035,.078),.0052,_F,9,.0035)
    for j in range(4):
        v=y-.019-.0035*j
        f.rod((x,v,.078),(x,v-.00155,.078),.00558-.00035*j,_R,8)
    return f.p(x,y-.035,.078)

def _rack(f):
    # Light tripod stand. The foam sleeves bear against the lower bouts.
    a=f.p(0,.04,-.058);b=f.p(0,.589,-.042)
    W.rod(a,b,.0127,_B,11)
    W.rod(f.p(0,.584,-.042),f.p(0,.662,-.038),.0095,_S,11)
    W.rod(f.p(0,.553,-.043),f.p(0,.592,-.042),.0165,_R,13)
    W.rod(f.p(0,.566,-.042),f.p(.036,.566,-.042),.0042,_N,7)
    W.rod(f.p(.024,.566,-.042),f.p(.037,.566,-.042),.0098,_F,10)
    feet=[]
    for s in (-1,1):
        toe=f.p(s*.144,-.089,.09)
        toe=(toe[0],toe[1],.014);feet.append(toe)
        W.rod(a,toe,.0093,_B,10)
        W.cyl(*toe[:2],.013,.016,.026,_F,10,.012)
        f.cable([(0,.128,-.0554),(s*.029,.099,-.046),(s*.089,.055,-.029),
                 (s*.1,.014,-.02),(s*.1,.0063,.001),(s*.1,.0063,.039),
                 (s*.1,.011,.066),(s*.1,.035,.071)],.0089,_F,10)
        f.rod((s*.1,.008,.0),(s*.1,.008,.054),.01037,_R,11)
        f.oval((s*.1,.034,.071),(.01,.011,.011),_F,9,4)
        # Offset neck rest, deliberately open on the string side.
        f.cable([(0,.662,-.038),(s*.013,.669,-.012),(s*.027,.671,.014),
                 (s*.035,.671,.047),(s*.034,.671,.077),(s*.032,.675,.087)],.0097,_F,10)
        f.oval((s*.032,.675,.087),(.011,.011,.011),_R,10,5)
    f.rod((0,.661,-.038),(0,.668,.042),.007,_N,9)
    f.rod((-.019,.668,.042),(.019,.668,.042),.0099,_F,11)
    rear=(a[0],.187,.015)
    W.rod(a,rear,.011,_B,11)
    W.cyl(*rear[:2],.014,.017,.028,_F,11,.013)
    W.rod(a,(a[0],a[1]+.027,a[2]),.018,_R,12)
    W.rod((a[0]-.024,a[1],a[2]),(a[0]+.024,a[1],a[2]),.0061,_N,8)
    for toe in feet:
        W.rod(tuple(.51*i+.49*j for i,j in zip(a,toe)),
              tuple(.51*i+.49*j for i,j in zip(a,rear)),.0047,_S,7)


def _surround(f,x,y,z,w,h,r,t,d,colour,n=4):
    # Rounded rectangle with open centre, used for cabinet skin and piping.
    profile=[(0.,z),(0.,z+d),(t,z+d),(t,z)]
    rings=[(x+u,y+v,Z) for inset,Z in profile
           for u,v in _roundrect(w-2*inset,h-2*inset,r-inset,n)]
    f.surface(rings,_sleeve(4,4*(n+1),True),colour,'Piping')

def _loudspeaker(f):
    # Open-back cabinet. The cone and basket are visible through the weave
    # and from the rear. Local z=0 at the front lip, +y vertical.
    from shapely import Point,Polygon
    x=.021;y=.164
    baffle=Polygon([(u,v+.165)for u,v in _roundrect(.42,.297,.011,3)])
    aperture=Point(x,y).buffer(.118,quad_segs=12)
    for z in (-.049,-.031):
        _sheet(f,baffle.difference(aperture),z,'pkTolexCloth','Baffle',z<-.04)
    f.hoop(x,y,-.04,.12,.002,.018,'pkBlackWood',48)
    cone=f.at((x,y,0))
    cone.lathe(0,0,[(.029,-.11),(.063,-.088),(.091,-.065),(.110,-.044),(.114,-.039),
                      (.114,-.036),(.107,-.039),(.086,-.065),(.029,-.106)],
               _S,48,True,True,'Paper cone')
    cone.oval((0,0,-.106),(.034,.034,.018),_F,24,8)
    cone.lathe(0,0,[(.105,-.04),(.108,-.034),(.112,-.032),(.118,-.036),
                      (.123,-.042),(.122,-.047),(.117,-.046),(.112,-.042)],
               _R,48,True,True,'Surround')
    cone.hoop(0,0,-.052,.133,.011,.008,_N,48)
    cone.hoop(0,0,-.057,.13,.0034,.009,_S,48)
    for i in range(8):
        a=cone.at(rot=i*_TAU/8)
        a.cyl(0,.126,-.059,.0042,.005,_C,6)
        a.girder((0,.127,-.056),(0,.049,-.131),.011,.024,_N,'Basket')
        a.girder((0,.126,-.062),(0,.057,-.131),.005,.012,_S,'Brace detail')
    cone.lathe(0,0,[(.045,-.165),(.054,-.159),(.054,-.135),(.048,-.129),(.038,-.127)],
               _B,32,False,False,'Magnet')
    cone.hoop(0,0,-.139,.056,.011,.012,_N,36)
    cone.cyl(0,0,-.12,.043,.029,'pkBrightCopper',32)
    cone.cyl(0,0,-.166,.038,.003,'pkDeepCopper',32)
    cone.cyl(0,0,-.168,.035,.0015,_S,32)
    for y0 in (-.016,-.005,.006,.017):
        v=.031 if y0==-.005 else .024
        cone.box(0,y0,-.1689,v,.003,.0004,_I,'Speaker stamp')
    for j,c in enumerate((_F,'pkFeltCloth')):
        a=(.151,.192+j*.012,-.073)
        f.box(*a,.022,.009,.028,_N,'Driver terminal')
        f.cable([a,(.163,.206+j*.011,-.131),(.184,.223+j*.009,-.178),
                 (.167,.265,-.217),(.163-j*.014,.304,-.212)],.0017,c,6)
    # Real warp & weft, with offset dark picks. The cone remains legible.
    for i in range(-58,59):
        x=.00346*i+.00031*m.sin(i*1.371)
        f.box(x,.166,-.0169,.00205,.287,.0008,
              'pkWeaveCloth'if i%5 else 'pkLinenCloth','Warp')
    for i in range(-36,37):
        y=.166+.00394*i+.00034*m.sin(i*1.72)
        f.box(0,y,-.01585,.404,.00184,.0015,
              'pkWeaveCloth'if i%4 else 'pkLinenCloth','Weft')
    _surround(f,0,.166,-.022,.415,.299,.011,.0087,.012,'pkTolexCloth')
    _surround(f,0,.166,-.011,.413,.298,.01,.0023,.0033,_A)
    _surround(f,0,.166,-.011,.405,.29,.007,.0016,.0029,_I)
    # Small abstract raised maker's badge.
    f.rr(-.148,.267,-.011,.066,.021,.0074,.005,_B,3,.001,'Badge')
    for s in range(5):
        j=s-2
        a=f.at((-.148+.0081*j,.267,-.0071),-.46)
        a.rr(0,0,0,.0033,.015-.003*abs(j),.0011,.0011,_H,1)
    for s in (-1,1):f.cyl(-.148+s*.028,.267,-.007,.0014,.0016,_N,7)

def _amp_controls(f):
    # Short sloping recessed panel on the front rail.
    q=f.at((0,.348,-.006),(-.117,0,0))
    q.rr(0,0,-.018,.418,.073,.036,.004,_B,2,.0008,'Chassis')
    q.rr(0,0,.0002,.407,.064,.0017,.004,'pkAntiqueBrass',2,0,'Control strip')
    for x in (-.192,.193):
        for v in (-.022,.022):
            q.cyl(x,v,.0016,.00194,.0016,_C,8)
            q.box(x,v,.0024,.0028,.0007,.0002,_B,'Case screw')
    for i,x in enumerate((-.174,-.15)):
        q.cyl(x,.002,.0028,.0097,.0033,_B,13)
        q.cyl(x,.002,.0054,.0072,.003,_N,6)
        q.cyl(x,.002,.0069,.0044,.0012,_E,10)
        _mark(q,x,.019,.00131,'HI'if not i else'LO',.0043,_B)
        if i:continue
        q.cyl(x,.002,.009,.0051,.011,_C,11)
        q.cyl(x,.002,.021,.0078,.018,_B,12)
        for n in range(3):q.cyl(x,.002,.017+.0036*n,.00795,.00154,_R,12)
        q.cyl(x,.002,.032,.00591,.014,_F,10,.00386)
    for j,angle in enumerate((1.24,.911,-.764,.403,-.954,2.13,1.649)):
        x=-.113+.037*j
        r=q.at((x,-.002,.0013),angle)
        r.lathe(0,0,[(.0114,0.),(.0136,.002),(.0136,.004),(.01,.006),(.0095,.015)],
                _B,16,False,False,'Bakelite')
        r.hoop(0,0,.013,.00996,.0011,.0013,_N,16)
        r.panel([(-.0041,-.007),(.0041,-.007),(.0048,.004),(.001,.014),(-.001,.014),(-.0048,.004)],
                .01,.018,_F,'Pointer')
        r.box(0,.0067,.01815,.0018,.012,.0006,_I,'Index')
        for k in range(11):
            a=q.at((x,-.002,.00123),(k-5)*.468)
            a.box(0,.0156,.00015,.00081,.0032 if k%5==0 else .00182,.00051,_E,'Graduation')
        _mark(q,x,-.023,.00142,('GAIN','BASS','MID','TREBLE','LEVEL','REVERB','MASTER')[j],.0043,_B)
    for j,x in enumerate((.143,.161)):
        q.cyl(x,-.003,.003,.0067,.0039,_S,6)
        q.rod((x,-.003,.0045),(x,.004,.0172),.00187,_C,9,.0027)
        q.oval((x,.004,.0172),(.0028,.0028,.0028),_C,7,4)
        q.box(x,-.017,.0011,.012,.0015,.0004,_E,'Legend')
    q.cyl(.181,-.003,.0023,.0077,.003,_N,12)
    q.cyl(.181,-.003,.005,.0061,.003,'pkAmberGlass',11)
    q.oval((.181,-.003,.006),(.0051,.0051,.0043),'pkAmberLED',9,4)
    return q.p(-.174,.002,.038)

def _combo(f):
    # Wrapped birch shell, metal corner plates, feet, piping and a stitched handle.
    _surround(f,0,.2,-.244,.448,.4,.022,.015,.247,'pkTolexCloth',6)
    for z in (-.241,-.017):_surround(f,0,.2,z,.4488,.4008,.022,.0025,.0021,_B,6)
    _surround(f,0,.2,.002,.443,.395,.019,.0029,.0023,'pkWeaveCloth',6)
    for x in (-.177,.177):
        for t in (-.203,-.043):
            f.rod((x,-.015,t),(x,.002,t),.014,_F,12,.017)
    for sign in (-1,1):
        for top in (-1,1):
            for z in (-.244,-.025):
                # Swept quarter-circle returns over the corner radius.
                verts=[]
                for Z in (z,z+.029):
                    verts.append((sign*.225,.2+top*.164,Z))
                    verts.extend((sign*(.202+.023*m.cos(a)),.2+top*(.178+.023*m.sin(a)),Z)
                                 for a in (0,.262,.524,.785,1.047,1.309,1.571))
                    verts.append((sign*.188,.2+top*.201,Z))
                faces=[(j,j+1,j+10,j+9)[::sign*top]for j in range(8)]
                f.surface(verts,faces,_N,'Corner')
                f.rod((.223*sign,.2+top*.17,z+.014),(.2265*sign,.2+top*.17,z+.014),.0027,_C,9)
        f.box(sign*.072,.404,-.118,.043,.008,.038,_B,'Handle mount')
        f.box(sign*.072,.409,-.118,.032,.006,.031,_N,'Buckle')
        for s in (-1,1):
            f.rod((sign*.079,.411,-.118+s*.009),(sign*.079,.413,-.118+s*.009),.0025,_C,9)
    # Flexible flat strap with a padded upper edge and paired stitches.
    path=_curve((-.066,.407),[
        ((-.061,.407),(-.064,.432),(-.048,.436),5),
        ((-.033,.441),(.033,.441),(.048,.436),8),
        ((.064,.432),(.061,.407),(.066,.407),5)])
    f.surface([(x,y+b,-.118+z)for x,y in path for b,z in
               ((-.003,-.012),(.003,-.012),(.003,.012),(-.003,.012))],
               _sleeve(len(path),4),'pkVinylRubber','Handle')
    for z in (-.127,-.109):
        f.wire([(x,y+.003,z)for x,y in path],.00057,'pkWeaveCloth',5)
    f.box(0,.346,-.22,.422,.08,.041,_B,'Rear amplifier')
    f.box(0,.344,-.241,.407,.066,.003,_S,'Back plate')
    f.box(0,.057,-.226,.42,.091,.024,'pkTolexCloth','Rear brace')
    for x in (-.194,-.108,.108,.194):
        for y in (.028,.086,.364):
            f.cyl(x,y,-.244 if y>.2 else -.239,.00326,.0029,_N,7)
    for i in range(18):
        f.rr(-.076+i*.0087,.358,-.243,.004,.023,.0019,.0017,_F,2)
    for x in (-.051,-.024,.003,.052):
        f.cyl(x,.329,-.244,.008,.004,_N,6)
        f.cyl(x,.329,-.246,.004,.002,_E,9)
    f.rr(-.155,.345,-.244,.034,.024,.008,.003,_F,2)
    f.rr(-.155,.345,-.254,.029,.019,.018,.004,_B,2)
    # Tie a short supply lead across the open back.
    f.cable([(-.155,.345,-.263),(-.155,.34,-.277),(-.166,.285,-.272),
             (-.158,.166,-.258),(-.147,.109,-.271),(-.134,.098,-.253)],.004,_F,7)
    for j in range(3):
        f.wire([(-.116+.061*m.cos(t),.157+.067*m.sin(t),-.247-j*.0087)
                for t in (_TAU*i/30 for i in range(31))],.0042,_F,7)
    f.box(-.138,.097,-.254,.014,.021,.032,_B,'Cable tie')
    f.box(-.138,.094,-.231,.015,.013,.051,_S,'Hook')
    _loudspeaker(f)
    return _amp_controls(f)


def _lead(a,b):
    # Slacked loop between the two jacks. The returning cable rides over
    # the first turn before bending upwards to the front of the amplifier.
    radius=.00385
    pts=[a,(-.195,-.146,.123),(-.191,-.16,.077),(-.183,-.176,.043),
         (-.166,-.19,.017),(-.142,-.204,.006),(-.119,-.213,.00386),
         (-.082,-.218,.00386),(-.041,-.22,.00386)]
    for j in range(51):
        t=_TAU*(j-10)/40
        h=.00386+.0081*m.exp(-((j-40)/6.6)**2)
        d=.00138*max(0,j-40)
        pts.append(((.076+d)*m.cos(t),-.157+(.063+d)*m.sin(t),h))
    pts+=[(.088,-.147,.015),(.083,-.142,.031),(.078,-.14,.062),(.07,-.143,.13),
          (.066,-.152,.234),(.066,-.164,.324),(.066,-.164,.343),
          (.066,-.16,.356),(.066,-.154,.363),(.066,-.144,.368),b]
    W.wire(pts,radius,_F,8)

def _guitar():
    f=W.at((-.239,-.068,.106),(_PI/2-.134,0,.018))
    _archtop(f);_neck(f);_rack(f)
    a=_hardware(f)
    b=_combo(W.at((.239,-.094,.015),(_PI/2,0,.038)))
    _lead(a,b)

def kits():
    """Register mesh libraries once in the current geo buffer, without placement."""
    names={k[0]for k in g.DATA if k[0]}
    for name,build in (('Pit • Keys',_keys),('Pit • Drums',_drums),('Pit • Guitar',_guitar)):
        if name in names:continue
        with g.prototype(name):build()

