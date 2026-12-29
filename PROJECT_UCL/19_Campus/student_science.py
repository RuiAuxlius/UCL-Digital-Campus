"""Bloomsbury Student Centre and DMS Watson Science Library.
Architecture in metres. See Student_Science.md for measurements, sources and limits.
Call prepare before the old world, omit on old primitives only, and build afterwards.
No bpy dependency. Old meshes are never edited on disk.
"""
from math import sin, cos, pi, tau, hypot, atan2, ceil
from random import Random
import geo
from geo import group, prototype

EXCLUDE={681098586,849005554}
S='23 Student Centre / '
D='24 Science Library / '
OLD={'10 Central Campus / Student Centre','10 Central Campus / DMS Watson Building'}
PALETTE={
 'scInk':'263138','scAsh':'ded8cc','scSand':'d0bb93','scCorn':'ad955e','scGunmetal':'303333',
 'scWine':'892e3c','scRose':'ce6256','scMoss':'485e40','scOlive':'7b8e64','scAzure':'376d87',
 'scMint':'86a99d','scSea':'1d6871','scPine':'164a44','scDenim':'435371','scMarigold':'dfa13b',
 'scOxblood':'5e222a','scBond':'795746','scBlueGrey':'81929b','scPaper':'e6dfc7','scSmoke':'595152',
 'scFelt':'565958','scRubber':'2d3033','scYellow':'f5c64c','scIndigo':'353650','scCyan':'49b0c4',
 'scOchre':'bd8342','scStone':'b2aba2','scLaminate':'e1d9c1','scTile':'b5b2a6','scBrass':'987849'}
R=Random(1967)
ORIGIN=(0.,0.)
ANGLE=0.
MATRIX=(1.,0.)
def orient(x=0,y=0,a=0):
    global ORIGIN,ANGLE,MATRIX
    ORIGIN=(x,y);ANGLE=a;MATRIX=(cos(a),sin(a))
def xyz(x,y,z):
    c,s=MATRIX
    return (ORIGIN[0]+c*x-s*y,ORIGIN[1]+s*x+c*y,z)
def b(n,x,y,z,w,d,h,m='concreteFine',a=0,bevel=0):
    if min(w,d,h)<.0001:return
    rot=(a[0],a[1],a[2]+ANGLE) if isinstance(a,tuple) else a+ANGLE
    geo.box(n,xyz(x,y,z),(w,d,h),m,rot,bevel)
def wall(n,x0,y0,x1,y1,z0,z1,m='wallIvory'):
    b(n,(x0+x1)/2,(y0+y1)/2,(z0+z1)/2,abs(x1-x0),abs(y1-y0),z1-z0,m)
def c(n,x,y,z,r,h,m,k=12,r2=None):geo.cyl(n,xyz(x,y,z),r,h,m,k,r2)
def rod(n,a,b,r,m,k=7,r2=None):geo.beam(n,xyz(*a),xyz(*b),r,m,k,r2)
def ell(n,x,y,z,r,m,k=10,h=6):geo.sphere(n,xyz(x,y,z),r,m,k,h)
def ins(n,x,y,z=0,a=0,scale=1):geo.instance('SC • '+n,xyz(x,y,z),ANGLE+a,scale)
def sign(text,x,y,z,size,m='inkwhite',a=0,depth=.002):
    geo.label('Wayfinding • '+text,text,xyz(x,y,z),size,m,(pi/2,0,a+ANGLE),extrude=depth)
def plane(n,pts,m):
    geo.mesh(n,[xyz(*p) for p in pts],[tuple(range(len(pts)))],m)
def wedge(n,x0,x1,y0,y1,z0,z1,h,m):
    # Top follows the line between (y0,z0) and (y1,z1).
    p=[xyz(x,y,z+add) for add in (-h,0) for x,y,z in
       ((x0,y0,z0),(x1,y0,z0),(x1,y1,z1),(x0,y1,z1))]
    geo.mesh(n,p,geo.CUBE if y1>y0 else [tuple(reversed(f)) for f in geo.CUBE],m)
def area(n,x,y,z,power,w,d=None,target=None,color=(1,.89,.74)):
    import campus_api
    campus_api.area(n,xyz(x,y,z),power,w,d,target=xyz(*target) if target else None,color=color)
def camera(i,n,eye,tgt,lens):
    import campus_api
    campus_api.camera(i,n,xyz(*eye),xyz(*tgt),lens)
def walk(n,pts):
    import campus_api
    campus_api.route(n,[xyz(x,y,z+1.61) for x,y,z in pts])
def prepare():
    from campus_api import excavate
    # The only under-grade access is wholly inside the Student Centre envelope.
    for prefix in ('01 Site / Datum','10 Central Campus / Public realm'):
        excavate(prefix,(26.34,64.49,-9.6,31.31,73.04,1.26))
def omit(group,name,mat,center,size):
    if group in OLD:return True
    x,y,z=center
    if group=='10 Central Campus / Japanese Garden • ACBE roof' and name=='Garden steps' and 32.5<x<37.8 and y>53:return True
    # Move the procedural street light that coincided with the ramp centre line.
    if group=='10 Central Campus / Public realm' and name in ('Street standard','Luminaire'):
        if 158.5<x<159.8 and -11.62<y<-10.49:return True
    # Clear low kerb furniture from beneath the Science Library ramps.
    if group=='10 Central Campus / Malet Place • pavement':
        if name=='Kerb' and 145.85<x<164.1 and y<-9:return True
        if name in ('Bollard','Reflector') and 146.0<x<163.95 and y<-9:return True
        if mat=='INSTANCE' and 146.0<x<164 and -11.14<y<-10.02:return True
    return False

def slab(rect,z,holes=(),m='terrazzo',th=.28):
    pieces=[rect]
    for a,b0,c0,d in holes:
        nxt=[]
        for x,y,u,v in pieces:
            xa=max(x,a);xb=min(u,c0);ya=max(y,b0);yb=min(v,d)
            if xa>=xb or ya>=yb:nxt.append((x,y,u,v));continue
            nxt.extend(((x,y,xa,v),(xb,y,u,v),(xa,y,xb,ya),(xa,yb,xb,v)))
        pieces=[r for r in nxt if r[2]-r[0]>.001 and r[3]-r[1]>.001]
    for x,y,u,v in pieces:
        wall('Slab',x,y,u,v,z-th,z-.036,'concreteFine')
        wall('Floor finish',x,y,u,v,z-.036,z,m)

def guard(a0,a1,z,h=1.08,slat=False):
    x,y=a0;u,v=a1;length=hypot(u-x,v-y);a=atan2(v-y,u-x)
    if length<.1:return
    m='oakMid' if slat else 'iron'
    for z0,t,w,mat in ((.046,.092,.078,m),(h-.052,.057,.042,m),(h,.097,.053,'oakLight')):
        b('Gallery rail',(x+u)/2,(y+v)/2,z+z0,length+.032,t,w,mat,a)
    n=ceil(length/(.107 if slat else .119))
    for i in range(n+1):
        t=i/n
        b('Oak fin' if slat else 'Picket',x+(u-x)*t,y+(v-y)*t,z+h/2,.048 if slat else .021,
          .108 if slat else .033,h-.021,m,a)

def flight(x,width,y0,y1,z0,z1,n=21,gap=.87,solid=True,mat='terrazzo',central=False):
    """A straight stair with an optional half landing, tilted waist and side rails."""
    d=1 if y1>y0 else -1
    run=(abs(y1-y0)-gap)/n;rise=(z1-z0)/n;middle=n//2
    assert rise>0 and run>.22,(x,y0,y1,z0,z1)
    pieces=[(y0,y0+d*middle*run,z0,z0+rise*middle),
            (y0+d*(run*middle+gap),y1,z0+rise*middle,z1)]
    if gap>.001:pieces.insert(1,(pieces[0][1],pieces[1][0],pieces[0][3],pieces[0][3]))
    for ya,yb,za,zb in pieces:
        wedge('Folded stair waist',x-width/2,x+width/2,ya,yb,za,zb,.18,'concreteFine')
        if abs(zb-za)<.001:b('Landing finish',x,(ya+yb)/2,za-.006,width,gap,.032,mat)
        for s in (-1,1):
            xx=x+s*(width/2-.047)
            if solid:
                wedge('Concrete stair cheek',xx-.071,xx+.071,ya,yb,za+1.067,zb+1.067,1.302,'concreteFine')
            else:
                rod('Stringer',(xx,ya,za+.073),(xx,yb,zb+.073),.029,'lead')
            xx-=s*.117
            rod('Oval oak rail',(xx,ya,za+.963),(xx,yb,zb+.963),.042,'oakMid',10)
            count=max(1,round(abs(yb-ya)/(1.28 if solid else .157)))
            for j in range(count):
                p=(j+.5)/count;yy=ya+p*(yb-ya);zz=za+p*(zb-za)
                if solid:
                    rod('Stainless bracket',(xx,yy,zz+.927),(xx+s*.107,yy,zz+.838),.014,'brushedMetal',5)
                else:c('Upright',xx,yy,zz+.489,.015,.913,'iron',6)
        if central:
            rod('Centre handrail',(x,ya,za+.969),(x,yb,zb+.969),.042,'oakMid',9)
            for j in range(4):
                q=(j+.5)/4;c('Standard',x,ya+q*(yb-ya),za+q*(zb-za)+.49,.024,.94,'scGunmetal',7)
    for i in range(n):
        y=y0+d*(i*run+(gap if i>=middle else 0))
        z=z0+(i+1)*rise
        b('Riser and tread',x,y+d*.5*run,z-rise*.565,width-.094,run+.006,rise*1.13,mat)
        b('Stair nosing',x,y+d*.034,z+.002,width-.147,.048,.005,'scInk' if not solid else 'scStone')
    return [(x,ya,za)for ya,_,za,_ in pieces]+[(x,y1,z1)]

def partition(x,y,u,v,z,h,m='wallIvory',door=None):
    # One or two full-height framed openings along the wall, at offsets from its start.
    a=atan2(v-y,u-x);l=hypot(u-x,v-y)
    def seg(p,q,base,height,mat,th=.132):
        t=(p+q)*.5;b('Partition',x+cos(a)*t,y+sin(a)*t,z+base+height/2,q-p,th,height,mat,a)
    prev=0
    for p,q in sorted(door or []):
        seg(prev,p,0,h,m)
        for k in (p,q):seg(k-.052,k+.052,0,2.365,'oakLight',.155)
        seg(p,q,2.33,.086,'oakLight',.155);seg(p,q,2.373,h-2.373,m)
        prev=q
    seg(prev,l,0,h,m)
    if m=='clearPane':
        for j in range(1,ceil(l/1.24)):
            k=l*j/ceil(l/1.24)
            if any(p<=k<=q for p,q in door or []):continue
            seg(k-.016,k+.016,0,h,'scGunmetal',.052)

def curtain(x0,x1,y,z,h,n,frame='scGunmetal',side=1,opening=None,overlight=2.72):
    ranges=[(x0,x1)] if not opening else [(x0,opening[0]),(opening[1],x1)]
    for a,e in ranges:
        k=max(1,round(n*(e-a)/(x1-x0)))
        for j in range(k):
            u=a+(j+.5)*(e-a)/k
            b('Clear glazing',u,y,z+h*.5,(e-a)/k-.049,.033,h-.05,'clearPane')
            if h>3.5:b('Transom',u,y,z+overlight,(e-a)/k,.12,.078,frame)
        for j in range(k+1):
            p=a+(e-a)*j/k;b('Mullion',p,y,z+h*.5,.077,.161,h,frame)
        for r in (.085,h-.074):b('Shoe',(a+e)/2,y,z+r,e-a,.138,.13,frame)
    if opening:
        a,e=opening
        b('Overlight',(a+e)/2,y,z+(h+overlight)/2,e-a,.051,h-overlight,'clearPane')
        b('Sliding door track',(a+e)/2,y,z+overlight,e-a+.184,.278,.166,frame)
        for k in (-1,1):
            t=(a+e)/2+k*((e-a)/2+.297)
            b('Open leaf',t,y+side*.111,z+overlight*.5,.741,.034,overlight-.162,'clearPane')
            for f in (-1,1):b('Door stile',t+f*.354,y+side*.111,z+overlight*.5,.043,.065,overlight-.065,frame)
            for zz in (1.12,1.42):b('Manifestation',t,y+side*.135,z+zz,.658,.012,.035,'sash')
            c('Pull',t-k*.237,y+side*.174,z+1.219,.018,.752,'brushedMetal',8)

def pendant(x,y,z0,z1,r=.282):
    c('Drop cord',x,y,(z0+z1)/2,.009,z1-z0,'iron',6)
    c('Pendant drum',x,y,z0,r,.25,'scAsh',16,r*.789)
    c('Warm diffuser',x,y,z0-.128,r*.946,.012,'opalWarm',16)
def raft(x,y,z,w,d):
    b('Acoustic backing',x,y,z,w,d,.095,'scSmoke')
    k=max(2,round(w/.159))
    for i in range(k):
        b('Timber baffle',x+w*((i+.5)/k-.5),y,z-.085,.082,d,.114,'oakMid')
    for j in range(max(1,round(d/2.74))):
        p=y+d*((j+.5)/max(1,round(d/2.74))-.5)
        b('Linear aperture',x,p,z-.149,w*.74,.060,.018,'opalWarm')
def strip(x,y,z,w,d):
    b('LED housing',x,y,z,w+.028,d+.034,.084,'brushedMetal')
    b('Opal lens',x,y,z-.05,w,d,.024,'opalGlow')

# Loose furniture is linked at the scale of individual pieces. Dimensions in local
# space give both interiors the same worktop / chair relationship.
def furniture():
    orient()
    for suffix,fabric,base in [('ash','oakLight','scGunmetal'),('teal','fabricTeal','brushedMetal'),
                               ('charcoal','scFelt','scGunmetal')]:
        with prototype('SC • chair '+suffix):
            # The sitter looks towards +Y.
            for s in (-1,1):
                for t in (-1,1):
                    rod('Tapered leg',(s*.217,t*.219,.019),(s*.173,t*.147,.435),.011,base,6,.016)
                    c('Foot',s*.217,t*.219,.011,.014,.019,'scRubber',6)
                rod('Back support',(s*.173,-.155,.424),(s*.181,-.239,.762),.014,base,6)
            b('Shaped seat',0,0,.452,.457,.44,.053,fabric,bevel=.02)
            b('Ply back',0,-.206,.703,.443,.062,.255,fabric,(.206,0,0),.02)
    for suffix,fabric in [('olive','scMoss'),('teal','fabricTeal'),('red','fabricRed')]:
        with prototype('SC • banquette '+suffix):
            for s in (-1,1):
                for t in (-1,1):c('Sofa foot',s*.776,.276*t,.138,.022,.254,'iron',8)
                b('Arm',s*.848,0,.597,.104,.773,.703,fabric,bevel=.045)
                b('Cushion',s*.397,-.034,.414,.78,.657,.173,fabric,bevel=.062)
            b('Box frame',0,0,.267,1.756,.728,.178,'scInk')
            b('Upholstered back',0,.319,.809,1.77,.14,1.145,fabric,(-.051,0,0),.04)
    with prototype('SC • cafe table'):
        c('Base',0,0,.026,.292,.047,'iron',16)
        c('Pedestal',0,0,.364,.038,.673,'iron',10)
        c('Solid surface',0,0,.716,.517,.045,'scLaminate',24)
        c('Cup',.263,.128,.797,.044,.108,'scPaper',10,.049)
        c('Coffee',.263,.128,.85,.041,.006,'scBond',10)
    for suffix,finish,pad in [('oak','oakLight','oakDark'),('ivory','scLaminate','lead')]:
        with prototype('SC • desk '+suffix):
            b('Worktop',0,0,.73,3.18,1.401,.066,finish,bevel=.009)
            for i in (-1,1):
                b('Cable tray',0,i*.054,.657,3.033,.091,.081,pad)
                b('Rail',i*1.435,0,.683,.07,1.261,.08,pad)
                for j in (-1,1):
                    b('Worktable leg',i*1.435,j*.568,.35,.061,.055,.697,'scInk')
                    b('Floor pad',i*1.435,j*.568,.015,.078,.086,.029,'scGunmetal')
                b('Inset sockets',i*.785,0,.771,.322,.087,.018,'scInk')
                for j in (-1,1):b('Data jack',i*.785+j*.094,0,.782,.041,.033,.007,'brushedMetal')
    with prototype('SC • task light'):
        b('Desk clamp',0,0,.036,.108,.133,.07,'scInk')
        rod('Adjustable arm',(0,0,.049),(-.167,0,.394),.017,'scInk')
        rod('Adjustable arm',(-.167,0,.394),(.121,0,.581),.014,'scInk')
        c('Lamp head',.143,0,.532,.093,.107,'scInk',12,.057)
        c('Desk light',.143,0,.475,.082,.012,'opalWarm',12)
    with prototype('SC • study kit'):
        for k,mat in enumerate(('scOxblood','scSea')):
            b('Book cover',-.176,.027,.012+k*.036,.209,.275,.029,mat,.085)
            b('Paper block',-.176,.022,.014+k*.036,.203,.273,.022,'scPaper',.085)
        b('Notebook',.12,-.031,.011,.203,.283,.021,'scPaper',-.179)
        for j in range(4):
            b('Rule',.11,.046-j*.021,.022,.146,.002,.001,'scBlueGrey',-.179)
        rod('Pencil',(.24,-.12,.024),(.267,.012,.024),.005,'scMarigold',6)
    with prototype('SC • laptop'):
        b('Laptop base',0,0,.008,.336,.226,.016,'brushedMetal')
        b('Keys',0,.013,.019,.313,.119,.006,'iron')
        b('Trackpad',0,-.078,.018,.089,.044,.005,'scStone')
        b('Lid',0,.13,.122,.336,.013,.216,'scGunmetal',(-.19,0,0))
        b('Screen',0,.123,.122,.319,.005,.194,'screenBlue',(-.19,0,0))
    with prototype('SC • terminal'):
        b('Foot',0,-.032,.014,.232,.184,.022,'scGunmetal')
        b('Stand',0,.006,.155,.047,.057,.277,'scGunmetal')
        b('Monitor',0,0,.346,.557,.054,.339,'black',bevel=.009)
        b('Display',0,-.029,.353,.536,.009,.302,'screenBlue')
        b('Sidebar',-.207,-.034,.353,.117,.003,.302,'scIndigo')
        b('Document',.031,-.035,.349,.238,.003,.247,'scPaper')
        for i in range(6):b('Paragraph',.027,-.038,.421-i*.024,.184 if i%3 else .135,.003,.007,'scBlueGrey')
        b('Keyboard',0,-.316,.016,.417,.137,.024,'scInk')
        for i in range(4):b('Key bank',0,-.359+.027*i,.032,.388,.019,.011,'lead')
        ell('Mouse',.297,-.265,.028,(.034,.06,.026),'scInk',8,5)
    for i in range(3):
        with prototype('SC • stack %d'%i):
            # 2.42 m wide double-sided stack. Books have a shared solid page block
            # and raised individual tinted spines, with shelf marks and gilt lines.
            b('Plinth',0,0,.07,2.425,.581,.14,'scSmoke')
            for pos in (-1.196,0,1.196):
                b('Carcass',pos,0,1.078,.038,.63,2.053,'scLaminate' if i!=2 else 'oakMid')
                if pos:
                    b('Endcap',pos*1.019,0,1.123,.024,.59,1.968,'oakLight')
                    b('Shelf index',pos*1.032,0,1.61,.017,.329,.111,'scInk')
            for j in range(6):
                z=.166+j*.381
                b('Shelf',0,0,z,2.41,.594,.028,'scAsh')
                if j==5:continue
                for side in (-1,1):
                    for bay in (-1,1):
                        l=bay*.598-.561
                        stop=l+R.uniform(.842,1.112)
                        b('Leaves',(l+stop)/2,.149*side,z+.148,stop-l,.213,.263,'scPaper')
                        while stop-l>.033:
                            w=min(stop-l,R.uniform(.031,.074));h=R.uniform(.229,.344)
                            mat=R.choice(('scInk','scWine','scOxblood','scPine','scBlueGrey','scSea',
                                          'scIndigo','scRose','scOlive','scDenim','scPaper','scAzure','scOchre'))
                            # Closed book spine and top lip share vertices.
                            y=side*R.uniform(.264,.286);t=z+.015;u=l+w-.002
                            pts=[(l,y,t),(u,y,t),(u,y,t+h),(l,y,t+h),(u,side*.058,t+h),(l,side*.058,t+h)]
                            fs=[(0,1,2,3),(3,2,4,5)]
                            geo.mesh('Bound volume',pts,fs if side<0 else [f[::-1] for f in fs],mat)
                            if R.random()>.19:
                                plane('Call mark',[(l+.003,y+side*.001,t+.031),(u-.003,y+side*.001,t+.031),
                                    (u-.003,y+side*.001,t+.066),(l+.003,y+side*.001,t+.066)],'scAsh')
                            if R.random()>.64:
                                plane('Foil',[(l+.002,y+side*.001,t+h-.042),(u-.002,y+side*.001,t+h-.042),
                                    (u-.002,y+side*.001,t+h-.035),(l+.002,y+side*.001,t+h-.035)],'scCorn')
                            l+=w
    with prototype('SC • printing station'):
        b('Plinth',0,0,.069,.617,.591,.131,'scInk')
        b('Cabinet',0,0,.437,.687,.647,.657,'scAsh')
        for i in range(3):
            b('Paper drawer',0,-.328,.229+.147*i,.651,.025,.139,'sash')
            b('Handle',0,-.349,.262+.147*i,.27,.019,.029,'scInk')
        b('Output',0,-.267,.675,.527,.163,.119,'scInk')
        b('Scanner',0,0,.789,.738,.679,.108,'scInk')
        b('Feeder',-.117,.049,.912,.435,.548,.132,'scAsh')
        b('Control',.133,-.312,.978,.254,.078,.168,'scInk',(-.383,0,0))
        b('Screen',.132,-.356,.995,.215,.015,.124,'screenBlue',(-.383,0,0))
    with prototype('SC • smart lockers'):
        b('Cabinet',0,0,1.048,2.808,.667,2.094,'oakMid')
        for j in range(6):
            for k in range(4):
                x=(j-2.5)*.464
                b('Locker door',x,-.348,.337+k*.49,.451,.043,.475,'oakLight')
                b('Key',x+.167,-.376,.341+k*.49,.045,.023,.069,'scGunmetal')
        b('Pad',0,-.399,1.207,.233,.062,.374,'scInk')
        b('Touch screen',0,-.433,1.231,.207,.012,.247,'screenBlue')
    with prototype('SC • planter'):
        c('Plant pot',0,0,.242,.187,.468,'scPaper',14,.246)
        c('Compost',0,0,.474,.226,.018,'scBond',12)
        for i in range(19):
            a=R.uniform(0,tau);v=R.uniform(.15,.425);h=R.uniform(.75,1.58);d=(v*cos(a),v*sin(a))
            rod('Stem',(0,0,.46),(d[0]*.65,d[1]*.65,h-.153),.008,'scMoss',5)
            pts=[(d[0]*.42,d[1]*.42,h-.303),(d[0]-.073*sin(a),d[1]+.073*cos(a),h-.062),
                 (d[0]*1.423,d[1]*1.423,h),(d[0]+.067*sin(a),d[1]-.067*cos(a),h-.06),(d[0],d[1],h-.015)]
            geo.mesh('Blade',pts,[(j,(j+1)%4,4)for j in range(4)],R.choice(('scOlive','scPine','scMoss')))

def study(x,y,z,kind=0,a=0):
    # 3.2 x 2.50 m including seats. Linked components can be moved individually.
    def here(name,u,v,w=0,turn=0):
        ins(name,x+cos(a)*u-sin(a)*v,y+sin(a)*u+cos(a)*v,z+w,a+turn)
    here('desk ivory' if kind==2 else 'desk oak',0,0)
    for s in (-1,1):
        for t in (-1,1):
            turn=0 if t<0 else pi
            here('chair '+('charcoal' if kind==2 else 'ash' if kind==1 else 'teal'),
                 s*.775,t*R.uniform(.918,1.038),0,turn+R.uniform(-.123,.123))
            if kind==2:here('terminal',s*.775,t*.199,.765,turn)
            elif R.random()<.55:here(R.choice(('study kit','laptop')),s*.776,t*.421,.765,turn+R.uniform(-.12,.12))
        if kind==1:here('task light',s*1.239,0,.765,0 if s<0 else pi)

def booth(x,y,z,mat='olive',light=None):
    for t in (-1,1):ins('banquette '+mat,x,y+t*.819,z,0 if t>0 else pi)
    ins('cafe table',x,y,z)
    if light:pendant(x,y,z+2.062,light,.302)

def lift(x,y,z,h,number,accent='scInk'):
    # Select a flat visitor-facing door set and tactile panel; no opening is implied.
    b('Lift core',x,y+1.112,z+h/2,2.66,2.31,h,'concreteFine')
    for s in (-1,1):b('Lift door',x+s*.324,y-.06,z+1.128,.645,.046,2.24,'brushedMetal')
    for s in (-1,1):b('Jamb',x+s*.711,y-.071,z+1.15,.093,.098,2.315,'scGunmetal')
    b('Lift head',x,y-.071,z+2.304,1.492,.098,.133,'scGunmetal')
    b('Button plate',x+.967,y-.07,z+1.148,.119,.086,.364,'scInk')
    for zz in (1.081,1.22):rod('Button',(x+.967,y-.124,z+zz),(x+.967,y-.135,z+zz),.034,'brushedMetal',8)
    sign(str(number),x-.982,y-.082,z+1.878,.37,accent)

def counter(x,y,z,w,m='oakMid',side=-1):
    b('Setback plinth',x,y,z+.109,w-.269,.71,.203,'scGunmetal')
    b('Joinery',x,y,z+.576,w-.092,.84,.847,m)
    for i in range(round(w/.096)):
        b('Rib',x+(i-round(w/.096)/2)*.096,y+side*.43,z+.563,.054,.046,.785,'oakLight')
    b('Solid worktop',x,y,z+1.017,w,.974,.074,'scLaminate',bevel=.012)
    for s in (-1,1):ins('terminal',x+s*w*.279,y,z+1.054,0 if side>0 else pi)

def coffee(x,y,z,w):
    b('Service bar',x,y,z+.509,w,1.03,1.018,'oakMid')
    b('Countertop',x,y,z+1.066,w+.068,1.103,.114,'scPaper')
    for j in range(round(w/.094)):b('Flute',x+(j+.5)*.094-w*.5,y-.527,z+.503,.049,.04,.889,'oakLight')
    b('Espresso machine',x-.457,y,z+1.373,.894,.636,.494,'brushedMetal',bevel=.027)
    b('Group head',x-.457,y-.34,z+1.417,.84,.091,.133,'scInk')
    for j in range(3):
        c('Cup',x+.368+j*.176,y-.153,z+1.236,.06,.216,'scAsh',10,.071)
        c('Tray',x-.66+j*.19,y-.243,z+1.148,.083,.036,'scInk',10)
    for j in range(4):c('Paper cup',x-.688+j*.148,y,z+1.69,.045,.127,'scPaper',9,.057)

G,M=.045,3.08
L=[7.22,11.09,14.95,18.79,22.37]
VOID=(32.1,65.1,44.18,74.1)
BASE_VOID=(26.34,64.49,31.31,73.04)
A=(14.15,55.15,47.51,72.)
B=(21.57,72.,46.84,88.32)
C=(46.84,72.,55.75,87.20)

def student_shell():
    group(S+'Gordon Street / Portland frame and bronze fins')
    # Three broad bays and narrow, recessed side return. The middle bay aligns
    # with the mapped public entrance. The service passage is open under the east wing.
    for x0,x1 in ((21.57,24.97),(45.395,46.84)):
        wall('Pale brick return',x0,87.88,x1,88.305,G,19.26,'greybrick')
    for x in (24.982,31.782,38.582,45.382):
        b('Pale brick pier',x,88.079,9.639,.519,.63,19.208,'greybrick')
        b('Limestone plinth',x,88.121,.32,.541,.637,.64,'pale')
        for s in (-1,1):b('Reveal',x+s*.231,88.017,9.72,.061,.713,18.803,'trim')
    for j in range(3):
        x=28.382+j*6.8
        curtain(x-3.147,x+3.147,88.019,G,6.602,4,opening=(33.686,36.678) if j==1 else None,overlight=3.463)
        if j==1:
            b('Fascia',x,88.175,3.637,4.589,.162,.473,'scGunmetal')
            sign('STUDENT CENTRE',x,88.265,3.639,.312,'inkwhite',pi)
            b('Weather mat',x,86.892,G+.009,3.984,2.13,.018,'scFelt')
        else:b('Dado',x,88.156,.305,6.37,.332,.563,'greybrick')
        for i in range(3):
            z=L[i];h=L[i+1]-z
            curtain(x-3.153,x+3.153,87.947,z+.159,h-.607,4)
            for k in range(4):
                xx=x+(k-1.5)*1.563
                b('Ventilation panel',xx-.589,88.067,z+h*.46,.303,.233,h-.605,'bronze')
                b('Bronze return',xx-.756,88.132,z+h*.46,.073,.421,h-.602,'scGunmetal')
                for j0 in range(3):
                    b('Slot',xx-.593,88.187,z+.252+j0*.087,.251,.017,.034,'scInk')
    for i,z in enumerate(L[:4]):
        b('Spandrel',35.181,88.104,z-.135,20.441,.539,.657,'greybrick')
        b('Rebate',35.181,88.379,z-.351,20.442,.041,.043,'scStone')
        b('Sill',35.181,88.354,z+.181,20.44,.178,.096,'pale')
    b('Parapet',34.197,88.116,19.051,25.232,.553,.586,'greybrick')
    b('Cornice',34.197,88.136,19.374,25.296,.62,.116,'trim')
    # Return at the Gordon Street undercroft.
    for i in range(3):
        z=L[i];h=L[i+1]-z
        curtain(46.84,55.68,86.936,z,h-.389,6)
        b('Spandrel',51.262,86.984,z+h-.211,8.943,.403,.512,'greybrick')
    for xx in (48.31,53.898):
        for yy in (74.881,80.678,85.532):c('Portico pier',xx,yy,3.49,.241,6.99,'concreteFine',16)
    for yy in (73.252,77.193,81.155,85.138):strip(51.374,yy,6.853,6.761,.108)
    group(S+'Courtyard / Stock brick reveals and loggia')
    # Southern garden front. Ground behind the brick base, garden entry on M.
    wall('Brick base',14.156,55.157,47.496,55.512,-.139,M,'greybrick')
    wall('Service enclosure',14.155,55.159,23.737,55.544,M,L[0]-.185,'greybrick')
    curtain(23.774,47.27,55.503,M,L[0]-M-.25,15,side=-1,opening=(33.597,36.881))
    for x in (23.82,25.135,26.45,27.765,29.08,30.395,31.71,33.025,37.36,42.015,47.285):
        b('Loggia fin',x,55.216,5.004,.19,.743,3.916,'pale')
    b('Concrete lintel',30.825,55.301,L[0]-.222,33.463,.827,.446,'pale')
    sign('STUDENT CENTRE',35.239,54.877,L[0]-.233,.251,'scInk')
    for i in (0,1):
        z=L[i];h=L[i+1]-z
        for j in range(12):
            span=33.361/12;x=14.15+(j+.5)*span
            for side in (-1,1):
                b('Brick reveal',x+side*(span*.25+.452),55.351,z+h/2,span*.5-.904,.487,h,'greybrick')
                b('Bronze jamb',x+side*.87,55.5,z+1.995,.082,.216,2.491,'bronze')
            for z0,z1 in ((z,z+.758),(z+3.202,z+h)):
                b('Pale soldier course',x,55.351,(z0+z1)/2,1.811,.486,z1-z0,'greybrick')
            b('Bronze casement',x,55.54,z+1.976,1.787,.06,2.444,'clearPane')
            b('Mullion',x+.29,55.5,z+1.976,.066,.114,2.444,'bronze')
            b('Cast sill',x,55.308,z+.755,1.874,.634,.087,'pale')
            b('Soffit',x,55.315,z+3.177,1.813,.4,.057,'bronze')
    curtain(14.259,47.379,55.526,L[2],L[3]-L[2]-.102,25)
    for j in range(26):
        x=14.259+j*(47.379-14.259)/25
        b('Pale ceramic fin',x,55.266,16.87,.147,.743,3.787,'pale')
    for z in (L[2],L[3]):b('Copestone',30.825,55.251,z,33.399,.762,.237,'pale')
    # Enclosing walls, selected strip lights and a sheltered through passage.
    for x,y0,y1,z0,z1 in ((14.267,55.18,71.95,G,L[3]),(21.714,72.,88.12,G,L[3]),
                             (47.367,55.184,72.,G,L[3]),(46.704,72.,88.04,G,L[0]),
                             (55.614,72.,87.12,L[0],L[3])):
        wall('Return wall',x-.127,y0,x+.127,y1,z0,z1,'greybrick')
        if x in (47.367,55.614,46.704):
            # Return faces are treated as opaque party walls. Express floor bands.
            for z in (G,M,*L[:4]):
                if z0<=z<=z1:b('Band',x+.133,(y0+y1)/2,z,.058,y1-y0,.174,'pale')
    for x0,x1,y,z0,z1 in ((14.15,21.57,71.87,G,L[3]),(46.84,47.51,71.87,G,L[0]),
                           (47.51,55.75,72.131,L[0],L[3]),(46.72,46.84,87.632,L[0],L[3])):
        b('Return wall',(x0+x1)/2,y,(z0+z1)/2,x1-x0,.253 if x1-x0>.2 else 1.2,z1-z0,'greybrick')
    group(S+'Structure / Exposed frame')
    for x,ys in ((16.67,(58.03,64.68,70.725)),(23.351,(58.03,64.67,72.716,80.35,86.614)),
                 (31.678,(58.03,64.698,74.528,81.946)),(44.48,(58.03,64.698,74.528,81.946))):
        for y in ys:b('Fair faced pier',x,y,L[3]/2,.458,.465,L[3],'concreteFine')
    for i,z in enumerate(L[:4]):
        for y in (64.847,74.352):b('Transfer edge',38.08,y,z-.443,12.88,.486,.342,'concreteFine')
        for x in (31.821,44.464):b('Transfer edge',x,69.602,z-.439,.529,9.958,.347,'concreteFine')

def seating_tiers():
    # Deep concrete bleachers with replaceable oak seat slats and nose lights.
    for j in range(6):
        z=G+(M-G)*(j+1)/6;y=74.1-1.5*(j+.5)
        b('Terrace',32.704,y,(z+G)/2,2.695,1.503,z-G,'concreteFine')
        for k in range(5):
            b('Seat slat',32.704,y+.694-.105*k,z+.024,2.649,.098,.048,'oakLight',bevel=.005)
        b('Tread light',32.695,y+.754,z-.076,2.58,.017,.033,'opalWarm')
        for x in (31.887,33.498):b('Socket',x,y+.76,z-.249,.105,.018,.089,'sash')
    rod('Bench rail',(31.43,74.1,G+1.079),(31.43,65.1,M+1.079),.037,'oakMid')
    for i in range(10):
        q=i/9;c('Rail post',31.43,74.1-q*9.,G+(M-G)*q+.527,.023,1.08,'iron',7)

def student_below():
    group(S+'Lower study / Contemplation and commons')
    for p,q in ((-7.41,-3.72),(-3.72,G)):
        hole=[BASE_VOID] if p>-5 else []
        slab((21.84,59.671,46.443,86.105),p,hole,'carpetGrey')
        for x in (21.924,46.352):b('Tanking',x,72.887,(p+q)/2,.166,26.399,q-p,'wallIvory')
        for y in (59.738,86.018):b('Tanking',34.136,y,(p+q)/2,24.574,.15,q-p,'wallIvory')
        lift(24.117,74.039,p,q-p,'B2' if p<-5 else 'B1')
        for x in (24.014,34.317,42.369):
            for y in (62.414,70.817,78.62,83.677):strip(x,y,q-.447,3.415,.119)
        for y in (66.,79.28):area('Lower commons',34.61,y,q-.54,947,15,8)
        for x in (24.393,29.234,34.074,39.023,43.787):
            for y in (78.126,82.702):
                study(x,y,p,1 if p<-5 else 0)
        if p<-5:
            partition(32.946,59.961,32.946,74.93,p,q-p,door=[(7.41,9.62)])
            partition(32.946,74.93,46.257,74.93,p,q-p,door=[(3.81,5.705)])
            for j in range(8):
                x=34.01+j*1.526
                b('Contemplation mat',x,64.046,p+.014,1.139,3.84,.028,'scBlueGrey')
                b('Low bench',x,71.744,p+.192,1.38,.646,.364,'oakLight')
            b('Light wall',39.631,59.836,p+1.808,11.771,.093,2.051,'opalWarm')
            for j in range(78):b('Screen batten',33.868+.152*j,59.974,p+1.765,.076,.144,3.49,'oakMid')
        else:
            for y in (62.623,67.013,71.793):
                for x in (35.073,39.493,44.051):study(x,y,p,0)
            for x in (26.34,31.31):guard((x,64.49),(x,73.04),p)
            guard((26.34,73.04),(31.31,73.04),p)
    first=flight(27.597,2.366,64.49,73.04,-3.72,G,22,1.016,False)
    second=flight(30.036,2.376,73.04,64.49,-7.41,-3.72,22,1.016,False)
    for x in (26.34,31.31):guard((x,64.49),(x,73.04),G)
    guard((26.34,64.49),(31.31,64.49),G);guard((28.795,73.04),(31.31,73.04),G)

    walk('Student Centre | lower commons and contemplation room',
        [(27.597,75.168,G)]+first[::-1]+[(27.597,63.336,-3.72),(30.036,63.336,-3.72)]+second[::-1]+
        [(30.036,75.799,-7.41),(37.657,75.799,-7.41),(37.657,73.159,-7.41)])

def student_ground():
    group(S+'Ground / Gordon entrance and forum')
    for rect in (A,B):slab(rect,G,[BASE_VOID])
    for rect in (A,B):slab(rect,M,[(31.341,65.1,44.18,81.62),(26.34,64.49,31.341,74.26),(31.341,81.62,44.18,88.32)])
    # The window-facing mezzanine band flanks the double-height entry.
    for a0,a1 in [((26.34,64.49),(31.341,64.49)),((26.34,64.49),(26.34,74.26)),((26.34,74.26),(31.341,74.26)),
                  ((31.341,74.26),(31.341,88.18)),((44.18,65.1),(44.18,88.2)),((38.402,65.1),(41.681,65.1))]:
        guard(a0,a1,M,slat=True)
    counter(28.929,78.362,G,4.155,'oakMid',1)
    b('Sign board',28.944,76.436,G+1.282,4.437,.174,2.558,'scInk')
    sign('Welcome',28.944,76.531,G+1.869,.448,'inkwhite',pi)
    sign('Student Centre',28.944,76.531,G+1.316,.199,'scAsh',pi)
    for i in range(6):
        x=23.078+i*.418;b('Parcel locker',x,75.579,1.207,.413,.707,2.297,'oakMid')
        for j in range(4):
            b('Locker door',x,75.951,.443+j*.516,.398,.036,.494,'oakLight')
            b('Lock',x+.127,75.973,.452+j*.516,.042,.017,.085,'scInk')
    # Museum vitrine is represented as a cabinet only. No invented anatomical figure.
    b('Display cabinet',44.611,80.165,1.336,1.152,1.688,2.471,'oakDark')
    b('Display lining',44.023,80.165,1.36,.054,1.519,2.149,'scWine')
    b('Vitrine face',43.677,80.165,1.361,.021,1.533,2.177,'clearPane')
    for y in (79.353,80.977):b('Display frame',43.844,y,1.349,.514,.086,2.328,'oakMid')
    for z in (.199,2.498):b('Case deck',43.851,80.165,z,.542,1.673,.141,'oakDark')
    b('Museum label',43.563,80.165,1.063,.019,.674,.268,'scPaper')
    sign('JEREMY BENTHAM',43.545,80.165,1.063,.064,'scInk',-pi/2)
    for x,y in ((24.67,83.842),(29.134,83.842),(40.148,82.999),(40.148,78.477)):
        booth(x,y,G,'red' if x>33 else 'olive',L[0]-.302 if x>33 else M-.282)
    for x,y in ((31.772,84.12),(38.658,85.82),(41.738,77.238),(24.46,78.167)):ins('planter',x,y,G)
    for x,y in ((18.15,60.565),(24.07,60.565),(29.331,60.565),(41.40,60.565),(18.15,66.681),(23.772,66.681)):
        study(x,y,G,2 if x<20 else 1)
    partition(21.068,55.627,21.068,71.807,G,M-G-.282,'clearPane',[(5.61,7.39)])
    lift(24.086,68.641,G,M-G,'G')
    raft(28.291,80.974,M-.354,5.65,8.865)
    raft(38.136,81.148,L[0]-.414,9.941,9.89)
    for x in (27.763,33.617,37.782,41.97):
        if x>31.5:pendant(x,79.1,4.278,6.905,.435)
    for x in (19.038,28.92,39.335):
        for y in (58.64,62.368):strip(x,y,M-.362,5.87,.107)
    area('Forum light',36.86,78.229,6.193,1280,8.54,7.54)
    area('Welcome point',28.44,80.704,2.511,380,4.61,3.44)
    area('Ground worktables',25.552,61.51,2.617,807,14,5)
    group(S+'Forum / Grand stair and reading tiers')
    approach=flight(36.23,4.36,74.1,65.1,G,M,18,1.28,True,'terrazzo',True)
    seating_tiers()
    group(S+'Mezzanine / Garden entrance')
    for x,y in ((17.42,60.15),(22.575,60.15),(27.92,60.15),(40.875,59.117),(17.42,66.719),
                (23.242,65.761),(24.437,78.547),(28.963,78.547),(24.437,84.337),(28.963,84.337)):
        study(x,y,M,0)
    for x in (19.678,28.852,37.784,44.114):raft(x,60.47,L[0]-.429,5.28,6.016)
    for x,y in ((24.761,70.166),(38.325,57.399),(29.375,56.897)):ins('planter',x,y,M)
    area('Garden entrance',34.436,60.902,6.307,917,10,5.757)
    area('Mezzanine reading',24.091,67.6,6.484,815,8.311,11.216)
    area('Mezzanine gallery',27.118,80.725,6.484,537,6.052,8.161)
    slab((33.48,53.81,36.99,55.65),M,th=.277)
    for x in (33.606,36.863):guard((x,53.81),(x,55.241),M)
    garden=flight(35.239,3.293,49.45,53.81,.704,M,14,0,False,'step')
    passage=[(35.182,93.166,.017),(35.182,88.32,G),(35.182,84.307,G),(35.182,77.576,G)]
    passage.extend((35.182,y,z)for _,y,z in approach)
    passage.extend([(35.192,61.756,M),(35.239,55.124,M)])
    passage.extend(reversed(garden))
    passage.append((35.239,46.453,.704))
    walk('Student Centre | Gordon Street to the Japanese Garden',passage)

def gallery(z,index):
    # A pair of alternating flights reaches the shared north/south landing. Gaps
    # in the balustrade are opened on the appropriate side on each storey.
    for x in (32.1,44.18):guard((x,65.1),(x,74.1),z,slat=(index%2==0))
    openY=74.1 if index%2==1 else 65.1
    for y in (65.1,74.1):
        if y!=openY:guard((32.1,y),(44.18,y),z,slat=(index in (1,4)))
        else:
            guard((34.544,y),(41.712 if index<4 else 44.18,y),z,slat=True)
            if index<4:guard((44.08,y),(44.18,y),z)
    for x in (31.035,45.371):
        for y in (66.394,69.615,72.836):pendant(x,y,z+2.523,L[index]-.353,.204)
    b('Wayfinding',44.48,74.791,z+1.678,.414,.059,.885,'scInk')
    sign(str(index),44.484,74.832,z+1.862,.283,'inkwhite',pi)
    for j in range(3):b('Directory band',44.485,74.829,z+1.571-.067*j,.253,.01,.023,'scSand')

def seminar(x,y,w,d,z,h,number):
    partition(x,y,x+w,y,z,h,'clearPane',[(w/2-.765,w/2+.765)])
    for xx in (x,x+w):partition(xx,y,xx,y+d,z,h)
    partition(x,y+d,x+w,y+d,z,h)
    b('Board',x+w/2,y+d-.094,z+1.588,w*.763,.069,1.147,'sash')
    b('Pen rail',x+w/2,y+d-.141,z+1.019,w*.71,.139,.043,'lead')
    b('Screen',x+w*.5,y+d-.144,z+1.651,1.448,.057,.81,'scInk')
    b('Teaching display',x+w*.5,y+d-.189,z+1.651,1.382,.054,.745,'screenBlue')
    study(x+w/2,y+d*.545,z,0)
    strip(x+w/2,y+d*.53,z+h-.171,w*.66,.103)
    b('Room marker',x+.649,y-.094,z+1.625,.673,.078,.261,'scPine')
    sign(number,x+.649,y-.144,z+1.625,.132)

def student_upper():
    climbs=[]
    for k in range(4):
        z=L[k];h=L[k+1]-z
        group(S+'Level %d / Gallery and stair'%(k+1))
        for rect in (A,B,C):slab(rect,z,[VOID],'carpetGrey' if k==1 else 'terrazzo')
        x=42.923 if k%2==0 else 33.327
        yy=(65.1,74.1) if k%2==0 else (74.1,65.1)
        climbs.append(flight(x,2.264,*yy,M if k==0 else L[k-1],z,24,1.112,True))
        gallery(z,k+1)
        group(S+'Level %d / Study rooms'%(k+1))
        if k<3:
            for x in (16.984,21.714,26.444):
                for y in (59.661,63.068,68.437):
                    study(x,y,z,1 if k==1 else 0)
            for x in (18.628,25.072):raft(x,64.58,z+h-.428,5.27,12.062)
            for x in (25.453,31.51,38.787,44.104,50.432):
                for y in (79.818,84.85):
                    if (k!=1 or x>39) and (x<47 or y<84):
                        study(x,y,z,2 if k==0 and x>40 else 1)
            if k==1:
                for j in range(4):seminar(22.516+4.581*j,79.074,4.558,6.393,z,h-.278,'2.%02d'%(j+1))
            for x in (25.467,32.231,38.342,44.536,51.058):
                if k!=1 or x>40:raft(x,81.256,z+h-.431,4.812,8.643)
            for x in (25.761,37.191,48.603):strip(x,76.348,z+h-.394,5.244,.079)
            lift(52.462,74.757,z,h,str(k+1))
            if k<2:
                for x in (32.965,38.301,42.612):study(x,59.269,z,1)
            else:
                coffee(29.822,61.256,z,4.762)
                for x in (34.412,37.064,39.714,42.369,45.111):booth(x,59.773 if x>44 else 58.817,z,'olive',L[3]-.503)
                b('Menu',29.865,62.316,z+1.731,4.431,.082,1.217,'scInk')
                sign('CAFÉ',29.816,62.261,z+1.978,.418)
                sign('Coffee     Tea     Lunch',29.816,62.261,z+1.543,.184,'scSand')
            for x in (32.938,39.062,44.141):raft(x,59.381,z+h-.442,4.74,5.694)
            for x,y in ((30.361,76.806),(48.657,75.448),(29.491,56.329),(45.658,62.951)):ins('planter',x,y,z)
            for x,y,w,d,p in ((22.342,64.394,12,10,1170),(38.129,60.084,12,5,882),
                                (29.185,81.225,11,7,895),(45.303,81.225,12,8,950)):
                area('Reading level %d'%(k+1),x,y,z+h-.752,p,w,d)
        else:
            # The upper room is recessed from the three pale parapet lines.
            for x in (21.802,46.488):b('Pavilion cheek',x,72.46,z+h*.5,.253,23.206,h,'greybrick')
            curtain(21.89,46.38,60.936,z,h-.265,17,side=-1,opening=(35.377,37.798))
            curtain(21.89,46.38,83.965,z,h-.265,17,opening=(33.146,35.115))
            for x in (24.935,29.201,34.294,39.455,44.036):
                study(x,79.357,z,0)
            for x in (24.317,28.458):
                for y in (65.837,70.482,74.712):study(x,y,z,1)
            raft(36.272,79.51,L[4]-.426,17.886,6.543)
            raft(26.813,70.244,L[4]-.426,6.842,15.397)
            area('Roof reading room',35.29,78.488,L[4]-.713,831,13,6)
            area('West reading room',26.374,69.816,L[4]-.713,723,7,11)
    group(S+'Roof / Terraces and north lights')
    slab((21.613,60.751,46.623,84.133),L[4],[VOID],'lead',.312)
    # Roof glazing is a real aperture. The ridge and mullions share the same pitch.
    for side in (-1,1):
        l,r=(32.1,38.14) if side<0 else (38.14,44.18)
        zz0,zz1=(22.414,24.206) if side<0 else (24.206,22.414)
        for j in range(8):
            y=65.1+9*j/8
            plane('North light',[(l,y,zz0),(r,y,zz1),(r,y+1.125,zz1),(l,y+1.125,zz0)],'clearPane')
            rod('Roof rafter',(l,y,zz0),(r,y,zz1),.113,'pale',8)
        rod('Roof rafter',(l,74.1,zz0),(r,74.1,zz1),.113,'pale',8)
    for y in (65.1,74.1):plane('Gable light',[(32.1,y,22.37),(44.18,y,22.37),(38.14,y,24.206)],'clearPane')
    rod('Ridge',(38.14,65.1,24.206),(38.14,74.1,24.206),.13,'pale',8)
    for j in range(7):
        x=23.414+j*3.206
        for side in (-1,1):
            b('Sawtooth hood',x+side*.771,84.141,22.861,1.877,1.612,.104,'lead',(0,side*.592,0))
        plane('Louvre',[(x-1.551,84.869,22.367),(x+1.551,84.869,22.367),(x,84.869,23.388)],'scInk')
    for y in (56.017,60.238):
        for j in range(8):
            x=16.57+4.024*j
            if 34<x<39:continue
            b('Planter',x,y,19.041,2.417,.617,.509,'concreteFine')
            for k in range(6):ell('Rosemary',x-1.06+.407*k,y,19.421,(.294,.299,.267),R.choice(('scMoss','scOlive')),7,4)
    for x in (19.21,24.09,29.113,33.122,40.523,44.795):
        ins('cafe table',x,58.068,L[3])
        for s in (-1,1):ins('chair ash',x,58.068+s*.742,L[3],pi if s>0 else 0)
    for start,end in (((14.334,55.337),(47.316,55.337)),((14.334,55.337),(14.334,71.807)),
                      ((14.334,71.807),(21.726,71.807)),((47.316,55.337),(47.316,72.15)),
                      ((47.316,72.15),(55.505,72.15)),((55.505,72.15),(55.505,87.018)),
                      ((55.505,87.018),(46.683,87.018)),((46.683,87.018),(46.683,88.142)),
                      ((46.683,88.142),(21.726,88.142)),((21.726,88.142),(21.726,71.807))):
        guard(start,end,L[3],h=1.164)
    for x in (48.633,50.668,52.705,54.735):
        for j in range(7):
            y=73.358+1.904*j
            b('PV module',x,y,19.228,1.797,1.729,.1,'navy',(.206,0,0))
            for t in (-1,1):b('Bracket',x+t*.601,y,18.983,.074,.672,.394,'brushedMetal')
    area('Central rooflight',38.191,69.648,22.074,1952,9,7,color=(.844,.933,1.0))
    area('Forum crosslight',38.193,69.743,12.754,986,5,6,color=(.959,.962,1))
    walk('Student Centre | rising through the atrium',
         [(35.239,56.697,M),(35.239,62.944,M),(40.239,63.426,M),(42.923,63.679,M)]+climbs[0]+
         [(42.923,75.679,L[0]),(38.715,76.03,L[0]),(33.327,75.677,L[0])]+climbs[1]+
         [(33.327,63.757,L[1]),(38.44,63.611,L[1]),(42.923,63.679,L[1])]+climbs[2]+
         [(42.923,75.858,L[2]),(38.401,76.24,L[2]),(33.327,75.677,L[2])]+climbs[3]+
         [(33.327,63.561,L[3]),(36.592,62.803,L[3]),(36.592,59.225,L[3]),(36.592,56.77,L[3])])
    camera(50,'Student Centre | Gordon entrance and forum',(35.182,85.404,1.672),(35.36,67.39,4.799),22)
    camera(51,'Student Centre | reading terraces',(39.697,76.455,1.693),(34.582,67.487,4.195),20)
    camera(52,'Student Centre | suspended stairs',(38.209,63.274,12.691),(38.557,74.159,13.323),18)
    camera(53,'Student Centre | cafe above the garden',(32.625,62.647,16.55),(40.424,57.834,16.571),24)
    camera(54,'Student Centre | Gordon Street',(40.394,101.534,2.432),(34.83,88.328,8.88),18)

# DMS axes follow the actual Malet Place wall. Local +X is right on entry and
# local +Y into the building. The transformed threshold is the mapped entrance.
DZ=(.33,3.94,7.54,11.14,14.77,18.38)
ENTRY=11.734
D_RECT=(0.,0.,30.446,34.853)
D_VOID=(16.612,6.196,20.883,11.198)
D_REAR=(1.004,23.013,3.196,29.405)

def library_ramps():
    group(D+'Malet Place / Paired approach ramps')
    c('Street standard',7.809,-2.146,2.985,.07,6.11,'iron',8,.042)
    ell('Luminaire',7.809,-2.146,6.066,(.247,.175,.074),'glow',8,5)
    z=DZ[0]
    slab((ENTRY-1.244,-1.577,ENTRY+1.244,.337),z,m='granite',th=.397)
    b('Entry mat',ENTRY,-.612,z+.009,1.747,1.116,.018,'scFelt')
    for side in (-1,1):
        x0=ENTRY+side*1.244;x1=ENTRY+side*8.054
        p=[xyz(x,y,h+off) for off in (-.421,0) for x,y,h in
           ((x0,-1.558,z),(x1,-1.558,.022),(x1,-.212,.022),(x0,-.212,z))]
        geo.mesh('Approach',p,geo.CUBE if side>0 else [f[::-1]for f in geo.CUBE],'granite')
        p=[xyz(x,y,h+off)for off in (-.933,0)for x,y,h in
           ((x0,-1.638,z+.673),(x1,-1.638,.695),(x1,-1.503,.695),(x0,-1.503,z+.673))]
        geo.mesh('Aggregate cheek',p,geo.CUBE if side>0 else [f[::-1]for f in geo.CUBE],'step')
        rod('DDA rail',(x0,-1.524,z+.944),(x1,-1.524,.966),.031,'brushedMetal',10)
        for i in range(8):
            u=(i+.5)/8
            c('Post',x0+(x1-x0)*u,-1.523,z+(.022-z)*u+.772,.021,.326,'brushedMetal',8)
        c('Bollard',x1,-1.55,.533,.081,1.057,'brushedMetal',12)
        for i in range(5):
            for j in range(7):
                c('Tactile',x1+side*(.082+.074*i),-1.368+j*.165,.028,.025,.009,'scCorn',6)
    b('Raised curb',ENTRY,-1.573,.445,2.496,.135,1.115,'step')
    rod('DDA rail',(ENTRY-1.244,-1.524,z+.944),(ENTRY+1.244,-1.524,z+.944),.031,'brushedMetal',10)
    for x in (ENTRY-.941,ENTRY+.941):c('Post',x,-1.523,z+.773,.021,.323,'brushedMetal',8)

def library_front():
    group(D+'Malet Place / Stone base and stock brick piers')
    area('Malet Place sky bounce',13.289,-6.71,8.475,1675,16.4,6.61,(12.139,0,2.522),(.852,.922,1))
    n=9;span=30.446/n
    for k,z in enumerate(DZ[:-1]):
        h=DZ[k+1]-z
        front='pale' if not k else 'stock'
        for j in range(n):
            x=(j+.5)*span
            if j==3 and not k:
                for lo,hi in ((span*3,ENTRY-.944),(ENTRY+.944,span*4)):
                    wall('Stone portal',lo,.006,hi,.475,z,z+h,'pale')
                b('Portal lintel',ENTRY,.235,z+3.118,1.893,.458,.983,'pale')
                curtain(ENTRY-1.067,ENTRY+1.067,.274,z,2.687,3,'brushedMetal',-1,(ENTRY-.80,ENTRY+.80),2.283)
                for side in (-1,1):
                    x1=ENTRY+side*1.423
                    b('Library plaque',x1,-.046,z+1.426,.504,.057,.637,'scInk')
                    b('Lower stripe',x1,-.078,z+1.144,.496,.017,.062,'scMarigold')
                    sign('UCL',x1,-.083,z+1.641,.103)
                    sign('Science',x1,-.083,z+1.463,.082)
                    sign('Library',x1,-.083,z+1.358,.082)
                b('Threshold downlight',ENTRY,.084,z+2.594,.899,.142,.041,'opalGlow')
                continue
            w=1.831 if not k else 2.125 if k==1 else 1.59
            bottom=z+(.884 if not k else .624 if k==1 else .765)
            top=z+h-(.809 if not k else .382 if k==1 else .676)
            for t in (-1,1):
                b('Recess',x+t*(span+w)/4,.19,z+h*.5,(span-w)/2,.361,h,front)
                b('Jamb',x+t*(w/2-.035),.227,(bottom+top)/2,.072,.127,top-bottom,'sash')
            wall('Dado',x-w/2,.012,x+w/2,.367,z,bottom,front)
            wall('Lintel',x-w/2,.012,x+w/2,.367,top,z+h,front)
            b('Window',x,.262,(bottom+top)/2,w,.044,top-bottom,'clearPane')
            for i in range(1,4):
                b('Glazing bar',x+w*(i/4-.5),.214,(bottom+top)/2,.036 if i!=2 else .062,.061,top-bottom,'sash')
            for i in range(4):
                b('Rail',x,.216,bottom+(top-bottom)*i/3,w,.07,.047 if i in (1,2) else .082,'sash')
            b('Stone sill',x,.113,bottom-.042,w+.211,.565,.095,'trim' if k==0 else 'soot')
            if k:
                b('Brick architrave',x,.002,top+.09,w+.269,.089,.174,'stock')
                b('Projecting pier',x-span/2+.156,-.081,z+h*.5,.318,.219,h,'stock')
                if k==1:
                    for xx in (x-w/2-.076,x+w/2+.076):
                        b('Juliet end',xx,-.159,bottom+.415,.047,.414,.909,'iron')
                    for i in range(15):
                        b('Guard upright',x+w*(i/14-.5),-.343,bottom+.397,.024,.029,.849,'iron')
                    for zz in (bottom,bottom+.798):b('Top rail',x,-.341,zz,w+.191,.057,.049,'iron')
            else:
                for zz in (.739,1.589,2.376):
                    b('Rustication joint',x-span/2+.344,.008,z+zz,.652,.014,.019,'scStone')
    for x in (0.151,30.295):
        b('Corner pier',x,-.085,11.342,.283,.267,14.729,'stock')
    for z,depth,h,m in ((.245,.389,.484,'granite'),(3.54,.452,.135,'pale'),(3.86,.592,.327,'stone'),
                        (4.079,.633,.136,'trim'),(18.401,.486,.426,'stock'),(18.647,.546,.114,'lead')):
        if z<1:
            for l,r in ((0,ENTRY-.982),(ENTRY+.982,30.446)):b('Skirt',(l+r)/2,.117,z,r-l,depth,h,m)
        else:b('Belt course',15.223,.068,z,30.487,depth,h,m)
    for x in (3.461,23.725,30.027):
        c('Downpipe',x,-.292,11.288,.049,14.302,'lead',9)
        for z in DZ[1:-1]:c('Collar',x,-.292,z+.37,.071,.084,'lead',9)
    # Basement-edge floor and side/rear elevations. Party walls remain opaque.
    for x in (.136,30.309):b('Party wall',x,17.543,9.209,.271,34.612,18.526,'stock')
    for j in range(10):
        x=1.522+j*3.0446
        for k,z in enumerate(DZ[:-1]):
            h=DZ[k+1]-z
            b('Rear pier',x-1.217,34.681,z+h/2,.611,.337,h,'stock')
            b('Rear spandrel',x+.305,34.681,z+.414,2.437,.337,.828,'stock')
            b('Rear head',x+.305,34.681,z+h-.302,2.437,.337,.604,'stock')
            curtain(x-.91,x+1.514,34.608,z+.828,h-1.432,3,'sash')
    group(D+'Roof / Roof plant and ducts')
    slab(D_RECT,DZ[-1],m='lead')
    for x in (.167,30.281):b('Parapet',x,17.413,18.617,.325,34.821,.513,'stock')
    b('Parapet',15.226,34.729,18.617,30.431,.245,.512,'stock')
    for x in (5.15,14.694,24.127):
        b('Plant curb',x,17.249,18.644,4.333,15.807,.516,'granite')
        b('AHU',x,17.249,19.501,3.972,15.493,1.248,'scBlueGrey')
        for y in (11.773,15.378,18.981,22.522):
            c('Fan cowling',x,y,20.157,1.336,.217,'lead',18)
            c('Fan well',x,y,20.268,1.242,.038,'scInk',18)
            for i in range(8):
                a=i*tau/8
                b('Fan vane',x+.688*cos(a),y+.688*sin(a),20.304,1.104,.282,.034,'lead',a+.119)
            c('Hub',x,y,20.323,.191,.083,'granite',10)
        for s in (-1,1):
            for j in range(7):b('Louvre',x+s*1.992,17.24,18.991+j*.164,.082,15.074,.05,'lead')
        b('Supply duct',x,7.815,19.165,1.308,3.582,1.146,'brushedMetal')

def library_stair(k):
    z,p=DZ[k:k+2];mid=(z+p)/2
    group(D+'Stairs / Oak enclosure and vermilion panels')
    slab((16.61,9.426,20.889,11.198),mid,th=.201)
    out=flight(17.682,1.975,6.196,9.426,z,mid,10,0,False,'step')
    back=flight(19.816,1.975,9.426,6.196,mid,p,10,0,False,'step')
    for a,d,y,v,l,r in ((17.682,1.975,6.196,9.426,z,mid),(19.816,1.975,9.426,6.196,mid,p)):
        for side in (-1,1):
            x=a+side*(d*.5-.052)
            wedge('Enamelled stair panel',x-.021,x+.021,y,v,l+.827,r+.827,.644,'scRose')
            rod('Varnished grip',(x,y,l+.902),(x,v,r+.902),.057,'oakDark',9)
    for x in (16.591,20.92):
        b('Stair side',x,8.817,(z+p)/2,.129,5.043,p-z,'oakLight')
    b('Oak stair back',18.744,11.217,(z+p)/2,4.487,.164,p-z,'oakMid')
    for i in range(30):
        b('Lining joint',16.659+i*.142,11.128,(z+p)/2,.009,.027,p-z,'oakDark')
    strip(18.727,10.318,p+1.471,2.977,.113)
    area('Stair return',18.727,10.311,p+1.342,148,2.947,.781)
    sign(str(k+1),18.734,11.108,mid+1.419,.62,'scPaper')
    # Rear secondary route, alternate the ascending direction.
    a,b0=(23.013,29.405)if k%2==0 else(29.405,23.013)
    flight(2.10,1.997,a,b0,z,p,21,0,False,'step')
    if k==3:
        for x in (16.622,20.872):guard((x,6.196),(x,11.198),p)
        guard((16.622,11.198),(20.872,11.198),p);guard((16.622,6.196),(18.722,6.196),p)
        for x in (1.004,3.196):guard((x,23.013),(x,29.405),p)
        guard((1.004,29.405),(3.196,29.405),p)
    else:
        for x in (1.004,3.196):guard((x,23.013),(x,29.405),p)
    return out+[(17.682,10.189,mid),(19.816,10.189,mid)]+back

def library_ground():
    group(D+'Ground / The welcome point')
    z=DZ[0]
    slab(D_RECT,z,m='scOxblood')
    b('Entrance runner',ENTRY,1.658,z+.013,3.807,2.68,.025,'scFelt')
    for i in range(17):b('Ribbed mat',ENTRY,.402+i*.149,z+.031,3.711,.021,.011,'scRubber')
    for x in (9.596,10.816,12.652,13.872):
        b('Gate housing',x,2.721,z+.478,.244,1.274,.956,'brushedMetal',bevel=.023)
        b('Reader',x,2.319,z+.971,.213,.384,.055,'scInk')
        b('Indicator',x,2.249,z+1.002,.078,.098,.019,'signalGreen')
        b('Fin',x,2.852,z+1.149,.056,.973,.449,'clearPane')
    b('Security office',7.932,3.82,z+.59,2.28,1.68,1.179,'oakDark')
    b('Desk',7.932,3.82,z+1.21,2.39,1.79,.073,'scAsh')
    for dy in (-1,1):b('Office glass',7.932,3.82+dy*.813,z+2.116,2.283,.026,1.761,'clearPane')
    ins('terminal',8.162,3.655,z+1.247,pi/2)
    b('Floor directory',15.209,3.184,z+1.557,1.737,.121,2.328,'scInk')
    sign('Science Library',15.209,3.112,z+2.426,.172)
    for j,txt in enumerate(('4    Research Grid','3    Mathematics','2    Medical Sciences','1    Life Sciences','G   Library Help')):
        sign(txt,15.209,3.112,z+2.051-j*.305,.132,'scSand' if j%2 else 'scPaper')
    partition(.352,9.787,9.111,9.787,z,3.302,'clearPane',[(5.11,6.652)])
    partition(9.111,5.527,9.111,9.787,z,3.302,'clearPane',[(.27,1.684)])
    coffee(4.284,8.61,z,5.572)
    for x in (1.97,4.882):
        for y in (2.477,5.972):booth(x,y,z,'red',3.574)
    b('Coffee sign',4.273,9.311,z+2.212,4.29,.09,.651,'scInk')
    sign('C O F F E E',4.273,9.258,z+2.227,.289)
    group(D+'Ground / Help desks and short loan collection')
    for x in (6.156,11.386):
        counter(x,13.577,z,4.789,'scAsh',-1)
        for dx in (-1.284,1.284):
            pendant(x+dx,13.347,z+2.431,3.61,.246)
            ins('chair charcoal',x+dx,14.497,z,pi)
    for x,msg in ((6.156,'ISD Service Desk'),(11.386,'Library Help')):
        b('Desk fascia',x,13.077,z+.564,2.526,.048,.306,'scAsh')
        sign(msg,x,13.044,z+.564,.19,'scInk')
    # Self-service loan kiosks and charging lockers next to the library desks.
    for x in (16.412,18.323):
        b('Self issue',x,13.777,z+.583,1.451,.921,1.166,'scAsh')
        b('Scanner',x,13.622,z+1.179,1.258,.59,.037,'scGunmetal')
        ins('terminal',x,13.929,z+1.198)
        sign('Self-service',x,13.304,z+.774,.12,'scInk')
    for i in range(10):
        x=21.047+i*.484
        b('Locker',x,13.901,z+1.161,.48,.65,2.243,'scAsh')
        for j in range(9):
            b('Locker door',x,13.555,z+.204+j*.239,.451,.056,.217,'sash')
            b('Lock',x+.143,13.519,z+.203+j*.239,.062,.023,.048,'scInk')
    for x in (6.459,10.532,14.609,18.677,22.733,26.808):
        for y in (21.785,26.559,31.378):
            if y>29 and x<8:continue
            study(x,y,z,2 if x>=14 else 1)
    for y in (16.854,18.891):
        for x in (4.216,6.743,9.27,11.797,18.224,20.751,23.278,25.805):
            ins('stack %d'%R.randrange(3),x,y,z)
    for x in (23.422,27.658):study(x,3.098,z,1)
    for x,y in ((.819,11.161),(15.432,11.616),(28.76,16.307),(28.714,32.663)):ins('planter',x,y,z)
    for x in (7.727,14.495,22.058):
        for y in (11.188,15.556,20.387,25.412,30.474):
            rod('Services',(x-3.011,y,3.389),(x+3.011,y,3.389),.054,'sash',8)
    for j in range(7):
        b('Exposed concrete rib',2.135+j*4.314,22.763,3.503,.176,22.256,.312,'plasterWhite')
    for x in (23.596,26.384):lift(x,6.753,z,3.33,'G')
    for x in (23.117,26.405):booth(x,10.896,z,'teal',3.597)
    seminar(4.157,28.31,4.421,5.86,z,3.334,'PG')
    # High stools and single-study enclosures on the cafe side of the help point.
    for x in (1.873,3.251,4.629,6.007):
        y=10.909
        for s in (-1,1):b('Acoustic cheek',x+s*.633,y,z+1.12,.081,1.618,2.24,'scBlueGrey')
        b('Acoustic back',x,y+.783,z+1.12,1.278,.078,2.24,'scDenim')
        b('Liner',x,y-.034,z+2.221,1.361,1.716,.103,'scAsh')
        b('Work surface',x,y+.444,z+.757,1.193,.601,.059,'scLaminate')
        strip(x,y,z+2.092,.766,.077)
        ins('chair charcoal',x,y-.327,z)
    for x in (10.051,10.858):ins('printing station',x,9.632,z,pi)
    for x in (27.755,28.645):ins('printing station',x,13.901,z)
    # Tablet stands and modest pin-ups at the reception point.
    for x in (6.013,11.135):
        b('Display holder',x,13.248,z+1.269,.343,.067,.399,'brushedMetal',(-.1,0,0))
        b('Insert',x,13.209,z+1.262,.321,.021,.367,'scPaper',(-.1,0,0))
        b('Insert header',x,13.213,z+1.387,.273,.026,.071,'scInk',(-.1,0,0))
        for i in range(4):b('Guide',x,13.187,z+1.291-i*.044,.229,.016,.014,'scBlueGrey')
    for x in (9.081,13.835):
        ins('planter',x,12.727,z)

# The main library stair rises into a transverse lobby. A clear aisle along
# x=14.44 connects the lobbies, the stacks and the reading positions at the back.
SUBJECTS=('Library Help','Life Sciences','Medical Sciences','Mathematics','Engineering')
SUBCOLOUR=('scWine','scOlive','scRose','scAzure','scOchre')
def library_lighting(k):
    z,p=DZ[k:k+2];top=p-.283
    group(D+('Level %s / Suspended lighting'%('G' if not k else k)))
    for j in range(9):
        x=1.728+j*3.371
        for i in range(8):
            y=2.272+i*4.219
            if ((6<y<11.93 and 14.93<x<28.21) or (x<3.65 and 21.5<y<30.982)
                or (k==4 and x>7.46 and y>28.44) or (not k and y<10 and x<9.95)):continue
            strip(x,y,top-.381,2.494,.155)
            for dx in (-.914,.914):
                c('Suspension cable',x+dx,y,top-.165,.007,.346,'brushedMetal',5)
    for x,y,w,d,watts in ((6.251,5.524,10,8,981),(16.381,3.567,8,4,724),
                         (25.079,5.23,8,8,959),(8.281,15.692,13,10,1496),
                         (22.936,16.91,12,11,1554),(8.5,26.963,12,10,1550),(22.683,27.082,12,10,1590)):
        area('Reading lamps %s'%k,x,y,top-.544,watts*(.765 if not k else .885),w,d,color=(1,.947,.868))
    if k:
        for x in (3.616,9.769,15.923,22.077,28.231):
            for y in (3.75,14.94,26.13):
                # Reinforced downstands are carried past the stair opening.
                if not (y==3.75 and 15<x<22.9):
                    b('Soffit rib',x,y,top-.109,.211,7.399,.219,'plasterWhite')
        for y in (12.963,23.476):
            rod('Service pipe',(.394,y,top-.173),(30.147,y,top-.173),.047,'scStone',8)
            for x in (4.188,8.894,13.6,18.306,23.012,27.718):
                b('Hanger',x,y,top-.116,.034,.111,.237,'brushedMetal')
    # Lighting below the metal-clad mezzanine soffit is part of the stair itself.
    if k<4:
        strip(18.675,5.402,top-.183,3.641,.142)

def library_carrels(x,y,z,k,count):
    # A set of single-sided desks looking out onto Malet Place. A single
    # continuous cable shelf, reading downlights and privacy fins separate seats.
    w=1.406
    for i in range(count+1):
        xx=x+i*w
        b('Partition fin',xx,y,z+.668,.061,.924,1.333,'oakMid')
        if not i:continue
        u=xx-w*.5
        b('Work surface',u,y,z+.736,w-.035,.862,.058,'scLaminate')
        b('Felt pin board',u,y-.421,z+1.035,w-.066,.044,.527,SUBCOLOUR[k])
        b('Small power',u,y-.393,z+.818,.21,.034,.086,'scInk')
        b('Task light',u,y-.364,z+1.261,.878,.08,.038,'opalWarm')
        ins('chair charcoal',u,y+.728,z,pi+R.uniform(-.128,.128))
        if i%3:ins('study kit' if i%2 else 'laptop',u,y+.071,z+.766,pi+.027)

def library_room(k):
    z,p=DZ[k:k+2];h=p-z-.28
    accent=SUBCOLOUR[k]
    title=D+'Level %d / '%k
    group(title+'Lobby and carrels')
    slab(D_RECT,z,[D_VOID,D_REAR],m='carpetBlue' if k in (2,3) else 'carpetGrey')
    # Continuous high-contrast runner on the main floor axis.
    b('Runner',14.428,17.737,z+.005,1.866,28.662,.009,accent)
    for x in (23.596,26.384):lift(x,6.753,z,h,k)
    for x in (1.24,12.065,28.918):ins('planter',x,4.625,z)
    library_carrels(1.504,1.158,z,k,9)
    library_carrels(16.178,1.158,z,k,9)
    partition(.276,6.953,13.223,6.953,z,h,'clearPane',[(4.921,6.685)])
    b('Floor plaque',11.522,6.884,z+1.829,2.676,.114,1.199,accent)
    sign('%02d'%k,11.532,6.819,z+2.054,.465)
    sign(SUBJECTS[k],11.535,6.819,z+1.542,.223)
    b('Landing marker',18.765,11.341,z+1.467,3.67,.098,1.081,accent)
    sign(SUBJECTS[k],18.765,11.398,z+1.466,.342,'inkwhite',pi)
    if k==4:
        research_grid(z,h)
        return
    group(title+SUBJECTS[k])
    for x in (2.669,6.831,10.919):study(x,9.747,z,kind=2 if k in (1,3) else 1)
    if k==3:
        b('Reading room index',3.265,6.886,z+1.712,4.248,.065,.594,'scInk')
        sign('Physics and Chemistry',3.263,6.843,z+1.719,.249)
    ins('printing station',29.237,6.973,z)
    for x in (23.175,25.971,28.755):booth(x,10.879,z,'olive' if k==1 else 'teal',z+h-.051)
    # Double-sided book presses, with the central walkway visible between the end panels.
    for i in range(6):
        y=13.964+1.867*i
        for x in (3.859,6.362,8.865,11.368,17.638,20.141,22.644,25.147):
            if i==5 and x<4.1:continue
            ins('stack %d'%R.randrange(3),x,y,z)
        for x,s in ((12.644,1),(16.366,-1)):
            b('Shelf label',x,y,z+1.643,.039,.52,.246,accent)
            sign('%s %02d'%(SUBJECTS[k][:3].upper(),i+1),x+s*.025,y,z+1.643,.095,'inkwhite',s*pi/2)
        if i%2==0:ins('planter',28.961,y,z)
    # Borrowing guide, quiet study seats and paired bookable rooms.
    for x in (6.171,10.549,18.124,22.502,26.88):
        for y in (26.262,31.741):
            if x==26.88:continue
            study(x,y,z,kind=2 if y<28 and k==1 else 1)
    study(27.214,26.055,z,kind=2)
    seminar(24.792,29.411,4.816,4.696,z,h,'%d.02'%k)
    for x in (6.259,10.39,18.513,22.511):
        pendant(x,31.841,z+2.513,z+h-.032,.273)
    for x in (4.013,14.089,23.399):ins('planter',x,33.967,z)

def research_grid(z,h):
    group(D+'Level 4 / Engineering')
    for y in (8.978,10.804,12.63):
        for x in (3.803,6.306,8.809,11.312):ins('stack %d'%R.randrange(3),x,y,z)
    for x in (3.91,8.069,12.228):study(x,15.907,z,kind=2)
    for j in range(7):
        x=22.424+j*.537
        b('Charging bay',x,10.851,z+1.022,.531,.64,2.041,'scInk')
        for i in range(8):
            b('Laptop door',x,10.514,z+.147+i*.248,.511,.059,.219,'scAsh')
            b('Keyhole',x+.157,10.473,z+.147+i*.248,.064,.027,.053,'scGunmetal')
    group(D+'Level 4 / Research Grid')
    partition(.292,18.725,29.876,18.725,z,h,'clearPane',[(12.944,15.362),(25.336,26.874)])
    b('Research Grid sign',10.161,18.614,z+1.839,5.638,.117,1.273,'scPine')
    sign('Research Grid',10.161,18.543,z+2.048,.408)
    sign('Graduate study',10.161,18.543,z+1.519,.183,'scSand')
    # AV rooms and general study tables at the rear.
    for i in range(4):
        seminar(5.186+i*6.157,28.325,6.081,5.498,z,h,'4.%02d'%(i+1))
        area('Grid AV',8.226+i*6.157,31.167,z+h-.673,203,3,2)
    for x in (6.046,10.434,18.185,22.573,26.961):
        for y in (21.579,25.584):study(x,y,z,kind=0 if y>23 else 1)
    for x in (6.046,10.434,18.185,22.573,26.961):
        raft(x,23.511,z+h-.535,3.762,6.755)
    # Tea point and lockers outside the glass screen.
    coffee(21.511,17.368,z,4.628)
    for x in (18.431,21.463,24.495):booth(x,14.049,z,'olive',z+h-.012)
    for j in range(6):
        x=26.731+j*.495
        b('Storage',x,17.712,z+1.013,.494,.646,2.028,'oakMid')
        for i in range(4):
            b('Locker front',x,17.371,z+.259+i*.497,.478,.059,.479,'oakLight' if (j+i)%3 else 'scMint')
            b('Lock',x+.159,17.329,z+.259+i*.497,.062,.028,.068,'scInk')
    for x,y in ((4.313,19.882),(12.504,23.457),(16.179,21.117),(29.307,27.479)):ins('planter',x,y,z)

def library():
    ang=atan2(.362,-30.433)
    orient(155.049-ENTRY*cos(ang),-11.908-ENTRY*sin(ang),ang)
    library_ramps()
    library_front()
    library_ground()
    z=DZ[0]
    climb=[(2.234,-3.259,.018),(2.234,-.835,.022),(ENTRY-8.054,-.835,.022),
        (ENTRY-1.244,-.835,z),(ENTRY,-.835,z),(ENTRY,.674,z),(ENTRY,4.89,z),(17.682,4.89,z)]
    for k in range(5):
        if k:library_room(k)
        library_lighting(k)
        if k<4:
            p=DZ[k+1]
            climb.extend(library_stair(k))
            climb.extend([(19.816,4.89,p),(17.682,4.89,p)])
    z=DZ[4]
    climb.extend([(14.428,4.89,z),(14.428,14.603,z),(14.428,19.707,z),(14.428,23.635,z),(19.826,23.635,z)])
    walk('Science Library | Malet Place to the Research Grid',climb)
    z=DZ[3]
    walk('Science Library | mathematics stacks to reading room',
         [(19.816,5.084,z),(14.428,5.084,z),(14.428,12.443,z),(14.428,16.765,z),(9.855,16.765,z),
          (3.136,16.765,z),(1.551,16.765,z),(1.551,20.499,z),(14.428,20.499,z),
          (14.428,25.238,z),(14.428,29.032,z),(20.537,29.032,z)])
    camera(55,'Science Library | Malet Place',(16.318,-7.415,1.786),(11.701,.272,3.016),22)
    camera(56,'Science Library | library help',(11.834,4.81,1.955),(10.348,13.599,1.865),22)
    camera(57,'Science Library | oak and vermilion stair',(17.679,5.122,5.562),(18.613,9.883,6.786),19)
    camera(58,'Science Library | mathematics',(14.446,12.281,12.747),(12.854,20.51,12.676),24)
    camera(59,'Science Library | Research Grid',(14.384,20.035,16.394),(20.898,27.541,16.357),21)
    orient()

def build():
    R.seed(1967)
    orient()
    furniture()
    student_shell()
    student_below()
    student_ground()
    student_upper()
    group(S+'Shared facilities / Printing and smart lockers')
    for p in (-7.41,-3.72):
        ins('printing station',22.638,85.369,p)
    for p in (G,M,L[0],L[1],L[2]):ins('printing station',15.36,71.176,p)
    ins('printing station',22.837,83.16,L[3])
    for x,y,z in ((41.618,85.454,-7.41),(28.584,87.398,M),(51.167,85.934,L[1]),(34.754,82.985,L[3])):
        ins('smart lockers',x,y,z)
    group(S+'Ground / Forum directory')
    b('Directory',39.608,74.217,G+1.102,1.777,.141,2.168,'scInk')
    b('Directory plinth',39.608,74.217,G+.031,1.868,.743,.062,'bronze')
    sign('Student Centre',39.609,74.295,G+1.961,.196,'inkwhite',pi)
    for j,txt in enumerate(('4   Terrace','3   Café','2   Quiet study','1   Study spaces','M   Japanese Garden','G   Welcome','B1   Study spaces','B2   Contemplation')):
        sign(txt,39.604,74.295,G+1.623-.167*j,.109,'scSand' if j%2 else 'inkwhite',pi)
    # Stainless steel stair inlays, honest joints to the terrazzo finish.
    for j in range(9):
        b('Set out joint',35.373,75.262+1.455*j,G+.001,16.308,.005,.002,'scStone')
    for j in range(11):
        b('Set out joint',27.952+1.456*j,81.091,G+.001,.005,12.698,.002,'scStone')
    library()
