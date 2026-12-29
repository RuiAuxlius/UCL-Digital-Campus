"""Furniture and architectural details shared by the three health libraries.

Every constructor works in metres and has an explicit local front at -Y.
Only stock items and framework are shared. Layout, materials, unusual
fittings and field references are authored by the site modules.
"""
import math, random
from math import cos,sin,pi,tau,sqrt,atan2,hypot
import geo as g
import campus_api as cap

BASE={
    'plaster':'Wall eeeae2 Ceiling eeece7 Cove f3f1e9 Slab b8b9b7',
    'wood':'Maple dcb890 Birch e0c49a Oak b6874c Cut c89e72',
    'paint':'Liner 888782 Plinth d0d0cc Mastic a9a9a6 Grey b2b1aa Soft f4f2ec Dark 30343a Coal 27282b Duct 56575b Pad e2e2db Line 66696b',
    'metal':'Steel adb1b4 Polish b8bdc0 Black 25272b Wire 737880 Satin d4d4cd Brass b1884d',
    'rubber':'Neoprene 1c1e20 Lead 25262a Trim 505256',
    'plastic':'Mask 272b30 Key 25282c Frame 383d43 Teal 388c8e Blue 175e99 Amber d88721 Red a83b38 Plum 792f50 Pearl dedfd9 White eeece8',
    'ceramic':'Ice e5e6e2',
    'carpet':'Rug 797676 Rug2 757272 Rug3 787675',
    'tile':'Lobby bfb3a1',
    'fabric':'Seat 40527e Seat2 32363c Mesh 36383f',
    'glass':'Clear b6c9cb',
    'frost':'Frost bbc6cc',
    'screen':'Monitor 1c232d Glow a9c1c8 Cyan b0dce8 Wash dcecf7',
    'light':'Tube fff1da Spot fff4e4 Diode b3d7cf',
    'paper':'Paper f2f0e5 Card d9d5c8 Ink 323840 Slip e8e0c4 Gilt d2b674 Oat b8ae93 Sea 365b66 Navy 243a60 Rose 9b4b50 Greyblue 788b9b Mustard c6952a Olive 797f54 Fern 3e5e54',
}
BINDINGS='Sea Navy Greyblue Olive Card Rose Fern Mustard Plum Dark Red Oat'.split()
def materials(code,extra=None):
    tag='l'+str(int(code[1:]))
    pa={};st={}
    for style,s in BASE.items():
        entries=s.split()
        for key,value in zip(entries[::2],entries[1::2]):
            pa[tag+key]=value
            st[tag+key]=style
    for key,style in {'Monitor':('screen',.02),'Glow':('screen',.48),'Wash':('screen',.82),
                      'Cyan':('screen',1.5),'Spot':('light',2.0),'Tube':('light',2.8),
                      'Diode':('light',1.1),'Clear':('glass',.063),'Polish':('metal',.169)}.items():
        st[tag+key]=style
    for key,v in (extra or {}).items():
        if isinstance(v,str):
            assert tag+key in st,key
            pa[tag+key]=v
        else:pa[tag+key],st[tag+key]=v
    return pa,st

def lerp(a,b,u):return (1.-u)*a+u*b
def seq(start,end,count):
    if count==1:return [(start+end)*.5]
    return [lerp(start,end,i/(count-1))for i in range(count)]

class F:
    __slots__=('code','tag','x','y','z','a','u','v')
    def __init__(self,code,x=0.,y=0.,z=0.,a=0.):
        self.code=code;self.tag='l'+str(int(code[1:]))
        self.x=x;self.y=y;self.z=z;self.a=a;self.u=cos(a);self.v=sin(a)
    def p(self,x=0.,y=0.,z=0.):
        return self.x+self.u*x-self.v*y,self.y+self.v*x+self.u*y,self.z+z
    def at(self,x=0.,y=0.,z=0.,a=0.):return F(self.code,*self.p(x,y,z),self.a+a)
    def group(self,name):g.group(self.code+' / '+name)
    def asset(self,n):return g.prototype(self.code+' • '+n)
    def ins(self,n,x=0.,y=0.,z=0.,a=0.,s=1.):
        g.instance(self.code+' • '+n,self.p(x,y,z),self.a+a,s)
    def b(self,n,x,y,z,w,d,h,m,b=0,a=0):
        assert min(w,d,h)>1.e-6,(n,w,d,h)
        r=(a[0],a[1],self.a+a[2]) if isinstance(a,tuple) else a+self.a
        g.box(n,self.p(x,y,z),(w,d,h),self.tag+m,r,b)
    def slab(self,n,x,X,y,Y,z,Z,m,b=0):
        self.b(n,(x+X)*.5,(y+Y)*.5,(z+Z)*.5,X-x,Y-y,Z-z,m,b)
    def col(self,n,x,y,z,r,h,m,k=18,R=None):
        g.cyl(n,self.p(x,y,z),r,h,self.tag+m,k,R)
    def ball(self,n,x,y,z,r,m,k=14,l=8):
        if isinstance(r,(float,int)):return g.sphere(n,self.p(x,y,z),r,self.tag+m,k,l)
        # Exact ellipsoids in the local axes.
        xx,yy,zz=r
        rings=[[(x+xx*cos(j*tau/k)*sin(i*pi/l),y+yy*sin(j*tau/k)*sin(i*pi/l),z-zz*cos(i*pi/l))
                for j in range(k)]for i in range(1,l)]
        vs=[p for rr in rings for p in rr]+[(x,y,z-zz),(x,y,z+zz)]
        fs=[];o=(l-1)*k
        for j in range(k):
            u=(j+1)%k
            fs.extend([(o,u,j),(o+1,o-k+j,o-k+u)])
            for i in range(l-2):
                a=i*k+j;b=i*k+u
                fs.append((a,b,b+k,a+k))
        self.mesh(n,vs,fs,m,True)
    def tube(self,n,a,b,r,m,k=10,R=None):
        g.beam(n,self.p(*a),self.p(*b),r,self.tag+m,k,R)
    def path(self,n,pts,r,m,k=8):
        for a,b in zip(pts,pts[1:]):self.tube(n,a,b,r,m,k)
    def tor(self,n,x,y,z,major,minor,m,k=28,l=7):
        g.torus(n,self.p(x,y,z),major,minor,self.tag+m,k,l)
    def ring(self,n,x,y,z,major,minor,m,k=30,l=8):
        P=[];T=[]
        for i in range(k):
            a=tau*i/k
            for j in range(l):
                b=tau*j/l
                u=major+cos(b)*minor
                P.append((x+u*cos(a),y-minor*sin(b),z+u*sin(a)))
                v=i*l+j;w=((i+1)%k)*l+j
                T.append((v,w,w-j+(j+1)%l,v-j+(j+1)%l))
        self.mesh(n,P,T,m,True)
    def mesh(self,n,vs,fs,m,smooth=False,b=0.):
        g.mesh(n,[self.p(*v)for v in vs],fs,self.tag+m,smooth,b)
    def prism(self,n,pts,z,Z,m,b=0):
        xy=[self.p(x,y)[:2]for x,y in pts]
        g.prism(n,xy,self.z+z,self.z+Z,self.tag+m,b)
    def rnd(self,n,x,y,z,w,d,h,r,m,b=0,k=5):
        r=min(w*.492,d*.492,r);pts=[]
        for j,(sx,sy)in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for i in range(k+1):
                a=.5*pi*(j+i/k)
                pts.append((x+sx*(w/2-r)+r*cos(a),y+sy*(d/2-r)+r*sin(a)))
        self.prism(n,pts,z-h*.5,z+h*.5,m,b)
    def txt(self,t,x,y,z,size,mat='Ink',bevel=.00011,facing=pi/2):
        g.label(t[:25],t,self.p(x,y,z),size,self.tag+mat,(facing,0,self.a),
            extrude=.00048,bevel=bevel)
    def area(self,n,x,y,z,watts,w,d=None,target=None,c=(1.,.934,.844)):
        cap.area(self.code+' • '+n,self.p(x,y,z),watts,w,d,self.p(*target)if target else None,c)
    def cam(self,i,n,eye,target,lens):
        cap.camera(i,self.code+' • '+n,self.p(*eye),self.p(*target),lens)
    def route(self,n,pts,eye=1.58):
        title=n if n.startswith(self.code+' • ') else self.code+' • '+n
        cap.route(title,[self.p(*p)if len(p)==3 else self.p(*p,eye) for p in pts])
    def sign(self,t,x,y,z,w,h,m='Blue',ink='White',s=1):
        self.b('Engraved plate',x,y-.006,z,w,.012,h,m,.002)
        self.txt(t,x,y-.013,z,s*min(h*.526,w/(max(1,len(t))*.705)),ink)

def curve(a,b,c,d,k=12):
    return [tuple((1.-u)**3*x+3*u*(1-u)**2*y+3*u*u*(1-u)*z+u**3*w for x,y,z,w in zip(a,b,c,d))
        for u in seq(0,1,k+1)]

def shell(f,n,m,pts,h=.011,axis=1):
    """Interpolated broad surfaces. pts[i][j] runs across x. i flows up or away."""
    H=len(pts);W=len(pts[0]);L=W*H
    P=[(x,y,z) for row in pts for x,y,z in row]
    P+= [tuple(v+(h if j==axis else 0)for j,v in enumerate(p))for p in P]
    T=[]
    for i in range(H-1):
        for j in range(W-1):
            k=i*W+j
            T.extend([(k,k+1,k+W+1,k+W),(L+k,L+k+W,L+k+W+1,L+k+1)])
    edge=list(range(W-1))+[W-1+i*W for i in range(H-1)]+list(range(L-1,L-W,-1))+[W*i for i in range(H-1,0,-1)]
    for ra,rb in zip(edge,edge[1:]+edge[:1]):
        T.append((rb,ra,L+ra,L+rb))
    if axis==2:T=[t[::-1]for t in T]
    f.mesh(n,P,T,m,True)


def seat(f,castors=True,fabric='Seat2',arms=True,mesh=False):
    """Library chair. Shells are lofted through profiles of changing section."""
    if castors:
        f.col('Gas lift',0,0,.256,.038,.301,'Frame',16)
        f.col('Sliding post',0,0,.175,.025,.139,'Steel',16)
        f.col('Hub',0,0,.111,.057,.045,'Frame',18,.044)
        for i in range(5):
            q=f.at(a=tau*(i+.12)/5)
            q.tube('Leg',(0,0,.123),(.273,0,.068),.028,'Frame',8,.017)
            q.col('Fork',.271,0,.058,.017,.035,'Frame',12)
            q.tube('Pivot pin',(.271,-.008,.051),(.284,.009,.029),.012,'Frame',8)
            for y in (-.021,.005):
                q.tube('Twin castor',(.284,y,.026),(.284,y+.016,.026),.026,'Neoprene',12)
                q.tube('Hub cap',(.284,y-.001,.026),(.284,y+.017,.026),.014,'Trim',10)
        f.b('Mechanism',0,.031,.373,.183,.177,.048,'Frame',.009)
        f.tube('Tension lever',(-.066,.014,.37),(-.239,-.04,.359),.006,'Steel')
        f.b('Paddle',-.219,-.04,.359,.064,.032,.015,'Neoprene',.004)
        f.b('Back stem',0,.215,.482,.079,.032,.204,'Frame',.005)
        f.b('Spring',0,.164,.386,.081,.123,.025,'Frame',.004)
    else:
        for i in (-1,1):
            c=.228*i
            for y in (-.138,.144):
                f.b('Floor slider',c,y,.006,.029,.078,.012,'Neoprene',.004)
            f.path('Bent steel',[(c,.187,.015),(c,-.164,.015),(c,-.197,.018),
                (c,-.217,.04),(c,-.218,.071),(c,-.157,.361),(c,-.143,.38),(c,-.128,.385),
                (c,.165,.385),(c,.215,.398),(c,.232,.431),(c,.23,.625)],.0122,'Polish',12)
            f.b('Upholstery cleat',c,.221,.563,.024,.034,.142,'Mask',.005)
        f.tube('Base return',(-.228,.187,.015),(.228,.187,.015),.012,'Polish')
        f.tube('Frame tie',(-.228,-.012,.385),(.228,-.012,.385),.013,'Black')
    # Seat slopes down towards the hip with a shallow raised edge.
    xy=seq(-1,1,13)
    shell(f,'Seat surround','Frame',[[(i*(.222-.023*abs(j)**5),j*.214-.018,
          .393+.012*i*i-.007*j-.013*abs(j)**8) for i in xy]for j in xy],.019,2)
    shell(f,'Seat cushion',fabric,[[(i*(.227-.024*abs(j)**6),j*.221-.018,
          .408+.014*i*i-.007*j-.016*abs(j)**8) for i in xy]for j in xy],.051,2)
    t=seq(0,1,10)
    def bp(u,v):
        return (u*(.224-.020*v-.023*(2*v-1)**8),
                .201-.057*u*u+.071*v*v-.019*sin(v*pi*1.2),.502+(.427 if castors else .347)*v+.017*(1-u*u))
    shell(f,'Lumbar support', 'Mesh' if mesh else fabric,
          [[bp(i,j) for i in xy]for j in t],.011 if mesh else .037)
    for sign in (-1,1):
        f.path('Back piping',[bp(sign,u)for u in t],.007,'Mask')
    for h in [0,1]:
        f.path('Back rail',[bp(i,h)for i in xy],.009,'Mask')
    if mesh:
        for h in seq(.067,.933,19):f.path('Woven back',[bp(i,h)for i in seq(-1,1,7)],.0016,'Trim',5)
    else:
        f.b('Back support',0,.227,.562,.097,.034,.124,'Frame',.006)
    if arms:
        for i in (-1,1):
            c=i*.252
            f.path('Armstay',[(c*.79,.083,.393),(c,.087,.411),(c,.085,.6),(c,.072,.625),(c,.046,.637)],.0145,'Frame')
            f.rnd('Arm rest',c,-.024,.646,.057,.283,.033,.028,'Neoprene',.006)

def desk(f,w=1.24,d=.72,m='Maple',mode='column',modesty=False,h=.731):
    f.rnd('ABS band',0,0,h-.016,w,d,.031,.018,'Cut' if m!='White'else'Pearl',.0015)
    f.rnd('Desk top',0,0,h-.002,w-.003,d-.003,.004,.017,m,.0011)
    if mode=='disc':
        f.col('Low profile foot',0,0,.011,.243,.019,'Steel',36,.241)
        f.col('Column',0,0,(h-.027)/2,.041,h-.052,'Steel')
        f.col('Plate',0,0,h-.044,.124,.022,'Wire')
        return
    f.b('Stretcher',0,.11,h-.082,w-.17,.035,.069,'Wire',.003)
    for sign in (-1,1):
        x=sign*(w/2-.087)
        f.b('Table rail',x,0,h-.057,.047,d-.111,.046,'Steel',.002)
        if mode=='four':
            for y in (-d/2+.081,d/2-.081):
                f.b('Leg',x,y,(h-.057)*.5,.038,.038,h-.09,'Steel',.003)
                f.col('Level foot',x,y,.012,.019,.024,'Neoprene')
        else:
            f.b('Upright',x,.048,(h-.01)*.5,.059,.137,h-.109,'Steel',.006)
            f.b('Foot rail',x,0,.039,.068,d-.118,.046,'Steel',.009)
            for y in (-d/2+.097,d/2-.097):
                f.col('Level foot',x,y,.011,.022,.022,'Neoprene')
            if modesty:
                f.b('End panel',x,.032,.397,.017,d-.211,.574,'Steel',.005)
                # Backing perforation dimples in individual columns.
                for y in seq(-.135,.195,6):
                    for z in seq(.17,.622,9):
                        f.tube('Perforations',(x-.0089,y,z),(x+.0089,y,z),.0094,'Wire',7)
    if modesty:
        f.b('Rear panel',0,d/2-.085,.459,w-.199,.019,.449,'Steel',.002)
        f.b('Cable tray',0,d/2-.126,.514,w-.19,.096,.021,'Wire',.001)

def pc(f,on=False,swivel=False):
    """Desktop@UCL proportion displays with blank signage, no real data."""
    f.rnd('Display foot',0,.111,.011,.246,.194,.022,.024,'Satin' if swivel else 'Mask',.004)
    stand='Satin' if swivel else 'Frame'
    if swivel:
        f.col('Trunk',.063,.137,.148,.016,.267,'Satin')
        f.tube('Arm',(.063,.137,.256),(.2,.164,.286),.017,'Satin')
        f.tube('Return arm',(.2,.164,.286),(0,.148,.316),.016,'Satin')
        f.col('Pivot join',.2,.164,.289,.021,.067,'Mask')
    else:
        f.b('Pedestal',0,.126,.178,.061,.048,.326,stand,.005)
        f.b('Height strip',0,.152,.183,.017,.004,.196,'Trim')
    f.b('Swivel',0,.095,.309,.102,.114,.1,'Mask',.006)
    q=f.at(0,.05,.325)
    q.b('Monitor',0,0,0,.532,.043,.319,'Mask',.007)
    q.b('Lamp back',0,.03,.012,.376,.027,.215,'Frame',.008)
    for j in range(13):q.b('Cooling slot',-.14+j*.023,.044,.1,.015,.002,.003,'Mask')
    q.b('LCD',0,-.022,.004,.509,.002,.287,'Glow' if on else 'Monitor',.0005)
    q.b('Power LED',.243,-.022,-.151,.007,.002,.002,'Diode')
    q.b('Embossed label',0,-.022,-.15,.028,.001,.003,'Wire')
    if on:
        q.b('Home screen',0,-.0232,.013,.507,.0005,.231,'White')
        q.b('Header',0,-.0235,.115,.507,.0006,.065,'Navy')
        q.b('Side nav',-.211,-.0235,-.01,.081,.0006,.162,'Card')
        q.txt('LIBRARY',-.16,-.024,.113,.023,'White')
        q.b('Search',.029,-.024,.033,.29,.001,.028,'Cyan')
        for j in range(6):
            q.b('Menu',-.214,-.024,.047-.021*j,.047,.001,.007,'Greyblue')
            q.b('Index',-.043,-.024,-.001-.016*j,.134-.002*j,.001,.004,'Greyblue')
        for j,m in enumerate(('Teal','Blue','Amber')):
            q.b('Source tile',.066+.059*j,-.024,-.031,.045,.001,.069,m)
    f.rnd('Keyboard',-.02,-.193,.012,.432,.153,.021,.009,'Mask',.002)
    for dy in range(6):
        y=-.249+.022*dy
        off=.0 if dy in (5,0) else dy%3*.002
        for j in range(21):
            if (dy==0 and 3<=j<=9)or(j==16 and dy in (4,3,0)):continue
            x=-.216+.0194*j+off
            f.b('Key',x,y,.025,.017,.017,.008,'Frame' if (j+dy*2)%5 else 'Trim',.0009)
            if j<15 and dy in (1,2,3):
                f.b('Legend',x-.003,y+.002,.0292,.003,.002,.00042,'Liner')
    f.b('Space bar',-.099,-.249,.025,.13,.016,.008,'Frame',.0015)
    f.ball('Mouse',.255,-.153,.022,(.034,.056,.021),'Mask')
    f.tube('Scroll',(.252,-.127,.041),(.258,-.127,.041),.006,'Trim')
    for a,b,c,d in [
        ((.255,-.112,.016),(.349,.052,.02),(.249,.151,.006),(.139,.303,.004)),
        ((.014,-.127,.012),(-.183,-.061,.01),(-.071,.143,.013),(-.147,.302,.006)),
        ((.107,.082,.199),(.138,.19,.003),(.032,.18,.013),(.089,.305,.006))]:
        f.path('Soft cable',curve(a,b,c,d),.002,'Lead',6)
    for x in (-.135,.113):
        f.col('Cable port',x,.29,.0019,.026,.0038,'Frame',14)

def folio(f,m='Sea',w=.194,d=.26,h=.037):
    f.b('Leaves',0,0,h*.5,w-.007,d-.006,h-.005,'Paper',.001)
    f.b('Spine',-.5*w+.002,0,h*.5,.005,d,h,m,.0008)
    for z in (.0017,h-.0017):
        f.b('Case',0,0,z,w,d,.0034,m,.0007)
    f.b('Front panel',.002,.074,h+.0003,w-.034,.048,.0006,'Card')
    for j in range(4):f.b('Title rules',-.006+j*.001,.088-j*.008,h+.0007,w-.08-j*.013,.003,.0004,'Navy')
    f.b('Call label',-.061,-.082,h+.0004,.025,.041,.0008,'Paper')

def open_book(f,m='Navy'):
    f.b('Reading copy',0,0,.006,.39,.252,.011,m,.002)
    for s in (-1,1):
        f.b('Block',s*.096,0,.015,.183,.24,.019,'Slip',.001)
        for j in range(3):
            f.b('Page edge',s*.096,0,.022-j*.005,.184,.241,.0012,'Paper')
        def point(u,v):
            return (s*(.005+u*.18),v*.119,.024+.013*sin((u+.035)*pi)**.75 if u<=.965 else .024)
        rows=[[point(abs(i if s>0 else 1-i),v)for i in seq(0,1,19)] for v in (-1.,1.)]
        shell(f,'Curled page','Paper',rows,.0015,2)
        for j in range(22):
            if j in (7,15):continue
            end=.822 if j not in (6,14,21)else .565
            f.path('Ink lines',[(x,y,z+.00184)for x,y,z in (point(u,.72-j*.073)for u in seq(.115,end,6))],.00057,'Greyblue',4)
        f.path('Header',[(x,y,z+.0019)for x,y,z in (point(u,.856)for u in seq(.115,.54,6))],.0015,m,6)
    f.b('Marker',.008,-.109,.028,.008,.076,.001,'Rose')

def pad(f):
    f.b('Writing pad',0,0,.002,.191,.262,.004,'Blue',.001)
    f.b('Ruled paper',0,0,.008,.186,.257,.011,'Paper',.001)
    for j in range(19):f.b('Rules',0,.09-.011*j,.0136,.155,.00041,.00021,'Greyblue')
    f.b('Margin',-.058,0,.0137,.00052,.238,.00029,'Rose')
    f.tube('Pen',(-.044,-.068,.018),(.041,.036,.018),.004,'Navy')
    f.tube('Nib',(-.049,-.075,.018),(-.044,-.068,.018),.0008,'Polish',8,.004)
    f.tube('Cap',(.032,.024,.018),(.052,.05,.018),.005,'Polish')


def sockets(f,w=4.,z=.977,y=0.,n=3):
    f.b('Cable trunk',0,y-.026,z,w,.052,.128,'Pearl',.004)
    f.b('Lid strip',0,y-.053,z-.041,w-.008,.003,.004,'Liner')
    for x in seq(-w*.354,w*.354,n):
        f.b('Double plate',x,y-.055,z+.012,.141,.011,.08,'White',.003)
        for i in (-1,1):
            t=x+i*.033
            f.b('Rocker',t+i*.021,y-.062,z+.031,.011,.005,.019,'Pearl')
            f.b('Pin',t,y-.061,z+.023,.005,.002,.009,'Ink')
            for j in (-1,1):f.b('Slot',t+j*.012,y-.061,z+.005,.008,.002,.004,'Dark')
        f.b('Faceplate',x-.127,y-.055,z+.012,.086,.012,.08,'Pearl',.002)
        for i in (-1,1):
            f.b('Data port',x-.127+i*.016,y-.063,z+.006,.016,.005,.013,'Liner')
            f.b('Label',x-.127+i*.016,y-.063,z+.032,.025,.004,.009,'White')

def printer(f):
    for x in (-.237,.237):
        for y in (-.235,.235):f.col('Foot',x,y,.026,.025,.052,'Neoprene')
    f.rnd('MFD',0,0,.36,.61,.638,.643,.021,'Pearl',.004)
    for z in (.112,.241,.37,.499):
        f.b('Rear line',0,-.32,z,.576,.006,.128,'Liner')
        f.b('Tray',0,-.324,z,.571,.01,.123,'White',.003)
        f.b('Handle',0,-.333,z+.024,.173,.009,.026,'Frame',.003)
        f.b('Paper size',.209,-.33,z,.048,.004,.023,'Greyblue')
    f.b('Vent',-.19,-.32,.602,.139,.022,.037,'Greyblue')
    f.b('Status',.249,-.32,.608,.027,.023,.016,'Teal')
    f.b('Spine',0,.209,.796,.598,.203,.296,'Trim',.007)
    f.b('Shroud',.223,-.062,.761,.134,.496,.258,'Pearl',.008)
    f.b('Paper return',-.039,-.024,.691,.46,.485,.033,'Mask',.004)
    f.b('Scanner',0,-.005,.91,.614,.648,.118,'White',.006)
    f.b('Seam',0,-.008,.975,.6,.627,.01,'Mask')
    f.rnd('Lid',0,-.014,1.004,.609,.634,.058,.026,'Pearl',.004)
    f.b('Feeder',-.147,.018,1.082,.21,.447,.132,'Frame',.013)
    f.b('Feeder bed',.103,.021,1.116,.303,.355,.018,'Grey',.004,(0,-.122,0))
    f.b('Touch frame',.144,-.372,.96,.213,.032,.149,'Frame',.005,(-.71,0,0))
    f.b('Touch panel',.144,-.385,.975,.177,.006,.118,'Glow',.002,(-.71,0,0))
    f.b('Touch buttons',-.072,-.357,.938,.148,.037,.089,'Pearl',.003,(-.71,0,0))
    for i in range(4):
        f.tube('Button',(-.128+.036*i,-.369,.958),(-.128+.036*i,-.377,.966),.011,
               'Teal'if i==3 else'Greyblue',9)

def pedestal_fan(f):
    f.col('Foot',0,0,.019,.171,.029,'Steel',28,.162)
    f.col('Tube',0,0,.593,.013,1.152,'Steel',16)
    f.col('Sleeve',0,0,.37,.019,.684,'Satin',16)
    f.col('Knuckle',0,0,1.132,.041,.118,'White',16)
    q=f.at(0,-.039,1.297)
    q.tube('Housing',(0,0,0),(0,.164,0),.076,'White',21,.06)
    q.tube('Driven hub',(0,-.063,0),(0,.021,0),.042,'Satin',18)
    for j in range(3):
        ang=tau*j/3;v=cos(ang);w=sin(ang)
        q.b('Blade',.101*v,-.021,.101*w,.146,.009,.071,'Grey',.003,(.17,-ang,0))
    for r,y in [(.197,-.024),(.187,-.045),(.163,-.063),(.123,-.074),(.064,-.082),(.049,-.084),(.194,.014),(.17,.037)]:
        q.ring('Guard',0,y,0,r,.002,'Wire'if y<0 else'Steel',32,5)
    for a in seq(0,tau*31/32,32):
        v,w=cos(a),sin(a)
        q.path('Cage',[(v*r,y,w*r)for r,y in [(.044,-.084),(.13,-.074),(.171,-.059),(.194,-.034),(.197,.012),(.17,.037),(.06,.069)]],.0017,'Wire',5)
    q.tube('Cap',(0,-.085,0),(0,-.09,0),.046,'Grey',21)

def bookrun(f,seed,w=.845,journal=False):
    """Loose hardbacks and annual series, small inset paper edge at the head."""
    rr=random.Random(seed);x=-w/2;i=0
    while w/2-x>.021:
        t,h,d,m=rr.uniform(.024,.058),rr.uniform(.208,.29),rr.uniform(.151,.207),rr.choice(BINDINGS)
        count=rr.randint(4,8)if journal else (rr.randint(2,4) if rr.random()<.21 else 1)
        if journal:h=.278+rr.random()*.011;d=.196
        for _ in range(count):
            if w/2-x<.02:break
            width=min(w/2-x,t)
            q=f.at(x+width*.5,rr.uniform(-.015,.006)+d*.5)
            col=m if rr.random()<.88 else rr.choice(BINDINGS)
            q.b('Head',0,0,h-.023,width-.003,d-.007,.041,'Paper',.001)
            q.b('Case',0,0,(h-.033)*.5,width-.0005,d,h-.033,col)
            for s in (-1,1):
                q.b('Board',s*(width*.5-.00093),0,h-.0165,.00144,d,.033,col)
            q.b('Back strip',0,-d*.5-.001,h*.5,width-.0005,.006,h,col,.00115)
            q.b('Shelf mark',0,-d*.5-.0043,.037,width-.0018,.0007,.041,'Slip')
            q.b('Class rule',0,-d*.5-.0049,.045,width*.56,.0007,.003,'Ink')
            q.b('Sticker',0,-d*.5-.0046,.062,width*.83,.0009,.005,rr.choice(('Red','Blue','Teal','Mustard')))
            for dz in ([.036,.049,.062,.11] if count>1 else [.027,.044]):
                q.b('Foil',0,-d*.5-.0042,h-dz,width*.62,.0008,.0045,
                    'Gilt' if col in ('Navy','Sea','Plum','Dark')else'Paper')
            if seed%2 and i%7==0:
                q.b('Volume spine stripe',0,-d*.5-.0044,h*.5,width*.31,.00074,.069,'Card')
            x+=width+.0011;i+=1
        x+=rr.uniform(.0005,.011)

def shelf(f,seed=11,bays=6,levels=6,sides=2,base=.101,pitch=.327,cap='Oak',m='Soft',booklayer=None):
    step=.888;W=step*bays;d=.265*sides
    rr=random.Random(seed)
    f.b('Stack plinth',0,0,.5*base,W-.028,d-.07,base,'Trim',.002)
    f.b('Spine back',0,0,.5*(base+pitch*levels),W,.018,base+pitch*levels,'Liner')
    for i in range(bays+1):
        x=i*step-W/2
        f.b('Stack standard',x,0,base*.45+pitch*levels*.5,.029,d+.047,base*.9+pitch*levels+.031,cap,.003)
        for sign in (-1,1):
            f.b('End facing',x,sign*(d*.5+.023),base+pitch*levels*.5,.029,.006,pitch*levels,cap,.001)
    for i in range(levels+1):
        z=base+pitch*i
        f.b('Shelf',0,0,z,W,d,.021,m if i<levels else cap,.0016)
        if i==levels:continue
        for n in range(sides):
            q=f.at(a=pi*n)
            for j in range(bays):
                x=step*(j+.5)-W/2
                outer=g.GROUP
                if booklayer:f.group(booklayer)
                q.ins('Books %02d'%rr.randrange(18),x,-d*.5+.033,z+.0105)
                if booklayer:g.group(outer)
                if i in (1,4):
                    q.b('Location tag',x+.217,-d*.5-.0007,z,.093,.002,.016,'White')
                    q.b('Tag bar',x+.184,-d*.5-.002,z,.024,.001,.012,rr.choice(('Blue','Plum','Mustard','Teal')))

def tiles(f,x,X,y,Y,z=0,s=.5,mats=('Rug','Rug2','Rug3')):
    """Large tessellated rectangular tiles separated by a very fine seam."""
    f.slab('Carpet bed',x,X,y,Y,z-.106,z-.003,'Liner')
    n=math.ceil((X-x)/s);r=math.ceil((Y-y)/s)
    for i in range(n):
        for j in range(r):
            u=lerp(x,X,i/n);v=lerp(y,Y,j/r)
            f.b('Tile',u+(X-x)/(2*n),v+(Y-y)/(2*r),z-.002,
                (X-x)/n-.00037,(Y-y)/r-.00037,.004,mats[(i*29+j*13+int(i*j/7))%len(mats)])

def ceiling(f,x,X,y,Y,h,s=.6,dx=None):
    f.slab('Ceiling deck',x-.04,X+.04,y-.04,Y+.04,h+.018,h+.152,'Ceiling')
    n=round((X-x)/(dx or s));r=round((Y-y)/s)
    for i in range(n):
        for j in range(r):
            u=lerp(x,X,(i+.5)/n);v=lerp(y,Y,(j+.5)/r)
            f.b('Acoustic tile',u,v,h+.011,(X-x)/n-.008,(Y-y)/r-.008,.022,'Ceiling')
    for i in range(n+1):f.b('Ceiling tee',lerp(x,X,i/n),(y+Y)*.5,h+.002,.01,Y-y,.004,'Plinth')
    for j in range(r+1):f.b('Ceiling tee',(x+X)*.5,lerp(y,Y,j/r),h+.0023,X-x,.01,.004,'Plinth')

def diffused(f,w=.596,d=.596,power=23,warm=(1.,.917,.789)):
    f.b('Batten',0,0,-.015,w,d,.035,'Satin',.002)
    f.b('Opal diffuser',0,0,-.032,w-.028,d-.028,.009,'Tube',.001)
    for sign in (-1,1):f.b('Seam',0,d*.227*sign,-.037,w-.026,.002,.002,'Plinth')
    if power:f.area('Soft light',0,0,-.042,power,w-.038,d-.038,c=warm)

def vent(f,w=.56):
    f.b('Plenum',0,0,-.014,w,w,.029,'Pearl',.002)
    f.b('Inlet',0,0,-.031,w*.78,w*.78,.007,'Liner')
    for i in range(4):
        q=f.at(a=i*pi/2)
        for j in range(5):
            t=w*(.374-j*.043)
            q.b('Louvre',0,-t,-.04+j*.002,t*1.92,.011,.014,'White',.002,(.45,0,0))
    f.b('Front flap',0,0,-.036,w*.374,w*.374,.024,'Pearl',.003)

def perimeter(f,width,height=2.8,m='Wall',trim='Plinth',d=.13):
    f.b('Wall',0,d*.5,height*.5,width,d,height,m)
    f.b('Skirting',0,-.008,.055,width,.016,.11,trim,.001)
    f.b('Skirting cap',0,-.009,.111,width,.018,.011,trim,.002)
    f.b('Head',0,-.012,height-.03,width,.024,.057,'Cove',.002)

def entrance(f,w=1.1,h=2.129,d=.14,frame='Trim',face='Oak',side=-1,
             glass=False,open_angle=86,style='wide'):
    """Doorway centred at wall midline. Positive side denotes a right hinge."""
    for k in (-1,1):
        f.b('Lining',k*(w*.5-.022),0,h*.5,.044,d+.01,h,frame,.003)
        for j in (-1,1):
            f.b('Architrave',k*(w*.5-.013),j*(d*.5+.014),h*.5,.075,.028,h+.009,frame,.004)
    f.b('Top jamb',0,0,h-.026,w-.074,d+.013,.052,frame,.002)
    for k in (-1,1):
        f.b('Square head',0,k*(d*.5+.014),h-.018,w+.044,.029,.075,frame,.003)
    f.b('Threshold strip',0,.001,.003,w-.071,d,.006,'Steel',.001)
    ww=w-.095;hh=h-.057
    q=f.at(side*ww*.5,0,0,-side*open_angle*pi/180).at(-side*ww*.5)
    t=.068 if glass else .084
    for j in (-1,1):q.b('Stile',j*(ww*.5-t*.5),0,.009+hh*.5,t,.046,hh-.009,face,.002)
    if glass or style=='wide':
        lo,hi=(.162,hh-.085)if glass else(.872,hh-.238)
        q.b('Kick',0,0,.005+lo*.5,ww-2*t,.046,lo-.009,face,.002)
        q.b('Head rail',0,0,(hi+hh)*.5,ww-2*t,.046,hh-hi,face,.002)
        q.b('Vision',0,0,(lo+hi)*.5,ww-2*t,.009,hi-lo,'Clear')
        for z in (lo,hi):q.b('Bead',0,0,z,ww-2*t,.053,.019,frame,.002)
        if glass:
            for z in (.892,1.507):
                for x in seq(-ww*.34,ww*.34,10):
                    q.tube('Door glass mark',(x,-.005,z),(x,.005,z),.011,'White',10)
    else:q.b('Panel',0,0,hh*.5+.0045,ww-2*t,.046,hh-.009,face,.002)
    for k in (-1,1):
        x=-side*(ww*.5-t*.61)
        for z in (.927,1.213):
            q.tube('Spigot',(x,0,z),(x,k*.071,z),.009,'Polish')
        q.tube('Pull',(x,k*.071,.883),(x,k*.071,1.26),.012,'Polish',12)
        q.tube('Escutcheon',(x,k*.022,.824),(x,k*.028,.824),.016,'Steel',12)
    for z in (.193,.4*hh,.8*hh,hh-.141):
        q.col('Knuckle',side*(ww*.5-.001),0,z,.009,.08,'Steel',12)
    q.b('Foot plate',0,-.023,.074,ww-.014,.002,.121,'Steel')

def placard(f,w=.36,h=.494,ink='Blue',title='STUDY',data=False):
    f.b('Frame',0,-.006,0,w,.012,h,'Satin',.001)
    f.b('Paper',0,-.013,0,w-.024,.002,h-.024,'Paper')
    f.b('Plate',0,-.015,h*.316,w-.034,.002,.25*h,ink)
    f.txt(title,0,-.017,.319*h,min(h*.114,w/max(5,len(title))),'White')
    for j in range(6):
        y=(.113-j*.074)*h
        f.b('Copy',-w*.139,-.015,y,w*(.523-.04*(j%3)),.0007,h*.02,'Greyblue')
    if data:
        for j,val in enumerate((.24,.13,.22,.335)):
            f.b('Graph',w*(.174+j*.063),-.015,(-.305+val*.5)*h,.042*w,.001,val*h,ink)
    else:
        f.b('Panel',.26*w,-.015,-.127*h,.244*w,.001,.344*h,'Amber')
        f.tube('Ring',(.26*w,-.016,-.079*h),(.26*w,-.018,-.079*h),.068*w,'Paper',18)
    f.b('Foot',0,-.015,-.411*h,w*.792,.001,h*.034,ink)

def kit(f,*,chair=True,conference=False,books=True,run=True,devices=True,station=True):
    if chair:
        with f.asset('Task'):seat(f)
    if conference:
        with f.asset('Seminar'):seat(f,False,'Seat2',False,True)
    if devices:
        with f.asset('Multifunction'):printer(f)
    if station:
        with f.asset('Desktop'):pc(f)
        with f.asset('Desktop active'):pc(f,True,True)
    if run:
        for i in range(18):
            with f.asset('Books %02d'%i):bookrun(f,71+i*379,journal=i in (1,2,3,8,10))
    if books:
        with f.asset('Reading'):open_book(f)
        with f.asset('Pad'):pad(f)
        for j,m in enumerate(('Blue','Oat','Rose','Fern','Sea','Mustard')):
            with f.asset('Monograph '+str(j)):folio(f,m,.178+j*.003,.251+j*.003,.019+.005*j)
