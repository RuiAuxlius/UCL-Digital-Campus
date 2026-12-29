"""One Pool Street, Stratford. Architectural exterior only.
Independent East grid, east X and north Y. All dimensions in metres.
See East_Pool.md for photographic controls and assumptions.
"""
from math import pi, tau, sin, cos, hypot, atan2
from pathlib import Path
from random import Random
import json
from shapely.geometry import Polygon
from geo import box, prism, group, label, cyl, beam, sphere, mesh, instance, prototype
from campus_api import area, camera, route

PALETTE=dict(psCream='e7dfd4',psWhite='f5efe5',psGrey='807d7a',psLime='c7c1b7',
             psShadow='464449',psConcrete='53545a',psSeam='353338',psDarkRed='581629',
             psBurgundy='811939',psCrimson='ac3044',psInk='282d36',psAlum='acb8c1',
             psSoffit='d3cabc',psDimple='bcb2a5',psOchre='cb9352',psPink='d77964',
             psSage='96a387',psPine='384b42',psOrange='dd7642',psCushion='60737f')
EXCLUDE={964277508}
P='50 One Pool Street / '
ROOT=Path(__file__).resolve().parent
DECK=12.59
TRANSFER=15.56
PITCH=2.963
R=Random(552)
def draw(poly,z,Z,m,n='Cast panel'):
    pts=list(poly.exterior.coords)[:-1]
    prism(n,pts,z,Z,m)
def midpoint(a,b):
    return ((a[0]+b[0])*.5,(a[1]+b[1])*.5)
class F:
    """Right along the facade, positive t towards the observer."""
    def __init__(self,x,y,a):
        self.x=x;self.y=y;self.a=a;self.s=sin(a);self.c=cos(a)
    def p(self,x,t,z=0):
        return (self.x+x*self.c+t*self.s,self.y+x*self.s-t*self.c,z)
    def pt(self,x,t):
        return self.p(x,t)[:2]
    def at(self,x,t,a=0):
        return F(*self.pt(x,t),self.a+a)
    def b(self,n,x,t,z,w,d,h,m,b=0,r=0):
        if min(w,d,h)<=0:return
        box(n,self.p(x,t,z),(w,d,h),m,self.a+r,b)
    def post(self,x,t,low,top,r,m='concreteFine',n=16):
        cyl('Column',self.p(x,t,(low+top)/2),r,top-low,m,n)
    def text(self,text,x,t,z,h,m='inkwhite'):
        label('Fascia',text,self.p(x,t,z),h,m,(pi/2,0,self.a),extrude=.003,bevel=.0005)
    def prism(self,n,pts,z,Z,m):
        prism(n,[self.pt(x,t) for x,t in pts],z,Z,m)

def roundrect(w,d,r,dx=0,dt=0,n=9):
    out=[]
    for i,(x,y) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for k in range(n+1):
            a=(i+k/n)*pi/2
            out.append((dx+x*(w/2-r)+r*cos(a),dt+y*(d/2-r)+r*sin(a)))
    return out
def fins(f,x,t,z,w,h,n=8):
    for k in range(n):
        u=x+((k+.5)/n-.5)*w
        f.b('Claret fin',u,t,z,.031,.134,h,'psBurgundy' if k%3 else 'psCrimson',.002,-.061)
    for s in (-1,1):f.b('Louvre rail',x,t-.041,z+s*(h*.5-.043),w,.076,.078,'psDarkRed')
def patterns():
    # Shallow cast recesses below the shaded southern and western slab edges.
    for name,rows in (('PS · deep soffit',3),('PS · narrow soffit',1)):
        with prototype(name):
            for i in range(7):
                for j in range(rows):
                    x=(i-3)*.364;y=-.11-j*.346
                    cyl('Cast circular inset',(x,y,0),.132,.006,'psDimple',12)
                    cyl('Inset face',(x,y,-.0031),.118,.002,'psSoffit',12)
    with prototype('PS · lozenge precast'):
        for i in range(7):
            for k in range(3):
                x=(i-3)*.33+.116*(k%2);z=(k-1)*.238
                v=[(x-.143,-.008,z),(x,-.008,z-.084),(x+.143,-.008,z),(x,-.008,z+.084),(x,-.037,z)]
                mesh('Faceted diamond',v,[(i,(i+1)%4,4) for i in range(4)],'psGrey')
    with prototype('PS · multi stem'):
        cyl('Shrub stem',(0,0,.41),.067,.817,'bark',9)
        for i in range(7):
            a=i*2.399
            q=(.452*cos(a),.428*sin(a),1.161+(i%3)*.512)
            beam('Branch',(0,0,.364),q,.036,'bark',7,.017)
            sphere('Crown',q,(.473,.425,.697),('leaf1','leaf3','leaf4','psSage')[i%4],8,5)

def bedroom(f,x,w,z,edge):
    # Mid-grey upstand and silver infill directly below the window. A bank
    # of independent claret blades on one side, with the opening light behind.
    m=R.choices(['glass','darkglass','glow'],[55,40,5])[0]
    f.b('Room glazing',x,.021,z+1.477,w-.082,.044,2.422,m)
    f.b('Lower spandrel',x,.088,z+.379,w-.091,.176,.508,'psConcrete')
    f.b('Upper spandrel',x,.071,z+2.682,w-.075,.189,.31,'psShadow')
    f.b('Brushed panel',x,.107,z+.775,w-.108,.056,.382,'psAlum')
    f.b('Sill drip',x,.128,z+.609,w-.121,.134,.037,'psWhite',.003)
    s=1 if edge else -1
    f.b('Reveal',x+s*(w*.5-.506),.076,z+1.691,.842,.057,1.873,'darkglass')
    fins(f,x+s*(w*.5-.516),.144,z+1.7,.866,1.895,8)
    f.b('Divider',x+s*(w*.5-.981),.132,z+1.736,.043,.078,1.687,'psInk')
    f.b('Venetian blind',x-s*.493,.067,z+2.48,1.494,.026,.023+R.uniform(.022,.134),'psLime')
def common(f,x,w,z):
    # Beyond the last regular bay the bedroom module opens into a shared room.
    f.b('Common room light',x,.038,z+1.51,w,.064,2.545,'glass')
    for j in range(4):f.b('Corner mullion',x+(j-1.5)*w/4,.108,z+1.49,.042,.076,2.508,'steel')
    fins(f,x-w*.331,.155,z+1.49,w*.227,2.348,11)
    fins(f,x+w*.175,.155,z+1.491,w*.205,2.346,10)
    f.b('Opaque toe',x,.095,z+.443,w,.16,.491,'psConcrete')
    f.b('Common room head',x,.08,z+2.719,w,.144,.233,'psShadow')
def core(f,x,w,z):
    f.b('Stair enclosure',x,.119,z+1.478,w,.22,2.775,'psCream')
    n=round((w-1.732)/.155)
    for j in range(n):
        f.b('Sawtooth stair',x-w*.5+.127+.155*j,.247,z+1.468,.112,.111,2.713,'psCream',0,pi/4)
    f.b('Stair slot',x+w*.5-.856,.178,z+1.469,1.429,.142,2.606,'darkglass')
    for j in range(5):f.b('Slot fin',x+w*.5-1.473+.306*j,.281,z+1.467,.091,.167,2.673,'psWhite')
    for j in range(14):
        f.b('Cast stair trace',x-w*.5+.267+.239*j,.341,z+.396+.159*j,.241,.046,.046,'psLime')
def tower(title,a,L,D,levels,n1,n2):
    # Broad sides face outwards on opposite fronts. Extended solar shade
    # is on the southwest exposure of the west tower and southeast of the east one.
    group(P+title+' / 01 Rounded glazing')
    top=TRANSFER+levels*PITCH
    body=roundrect(L,D,.846)
    a.prism('Dark continuous envelope',body,TRANSFER,top,'darkglass')
    a.prism('Perimeter of transfer storey',roundrect(L-.95,D-1.03,.838),DECK,TRANSFER,'glass')
    cw=5.571
    end=4.94
    W=(L-cw-2*end)/(n1+n2)
    corex=-L*.5+end+n1*W+cw*.5
    for x in (-L*.5+2.633,-4.562,4.562,L*.5-2.633):
        for s in (-1,1):a.post(x,s*(D*.5-.478),DECK,TRANSFER,.316,'psCream',16)
    for side in (-1,1):
        face=a.at(0,D*.5*side,0 if side==1 else pi)
        first,second=(n1,n2) if side==1 else (n2,n1)
        x0=-L*.5+end
        for j in range(round(L/1.36)):
            face.b('Lower mullion',-L*.5+.836+j*1.341,-.486,DECK+1.501,.074,.16,2.881,'psAlum')
        for k in range(levels):
            z=TRANSFER+k*PITCH
            for s in (-1,1):
                common(face,s*(L*.5-(end+.801)/2),end-.801,z)
            for x,n in [(x0,first),(x0+first*W+cw,second)]:
                for j in range(n):bedroom(face,x+(j+.5)*W,W,z,(j+k//6)%2)
                for j in range(n+1):
                    for u in (-.092,.092):
                        face.b('Paired return',x+W*j+u,.168,z+1.47,.152,.365,2.896,'psCream',.004)
            core(face,corex*side,cw,z)
    for s in (-1,1):
        f=a.at(s*L*.5,0,s*pi/2)
        for k in range(levels):
            z=TRANSFER+k*PITCH
            for j in range(6):
                f.b('End bay',(j-2.5)*(D-1.61)/6,.029,z+1.476,(D-1.61)/6-.036,.052,2.437,'glass')
            for u in (-1,1):
                fins(f,u*D*.326,.095,z+1.482,1.837,2.43,15)
                for x in (.756,1.866,4.731):f.b('Corner light',u*x,.092,z+1.473,.041,.07,2.478,'steel')
    group(P+title+' / 02 Projecting precast')
    outer=roundrect(L+2.352,D+1.515,1.171,0,.417)
    for k in range(levels+1):
        z=TRANSFER+k*PITCH
        a.prism('Underlip',outer,z-.124,z+.041,'psCream')
        a.prism('Shadow joint',roundrect(L+2.202,D+1.372,1.134,0,.417),z+.042,z+.069,'psGrey')
        a.prism('Weathered upper edge',outer,z+.07,z+.143,'psWhite')
        a.prism('Rounded upstand',roundrect(L+.18,D+.18,.891),z+.133,z+.404,'psConcrete')
        a.prism('Shading trim',roundrect(L+.241,D+.234,.91),z+.402,z+.443,'psCream')
        for j in range(16):
            instance('PS · deep soffit',a.p((j-7.5)*(L-.94)/16,D*.5+.124,z-.126),a.a,((L-.94)/40.768,1,1))
        for s in (-1,1):
            f=a.at(s*L*.5,0,s*pi/2)
            for i in range(4):instance('PS · deep soffit',f.p((i-1.5)*2.55,.122,z-.126),f.a)
    group(P+title+' / 03 Blue green roof and services')
    a.prism('Living roof',roundrect(L-1.18,D-1.28,.566),top+.443,top+.467,'psSage')
    a.b('Lift overrun',corex,0,top+.732,cw,11.388,2.234,'psLime')
    a.b('Coping',corex,0,top+1.875,cw+.115,11.528,.084,'psCream')
    for s in (-1,1):
        x=corex+s*7.319
        a.b('Equipment housing',x,0,top+.891,7.042,4.123,.911,'psGrey')
        for j in range(7):
            a.b('Louvre',x,2.092,top+.519+.12*j,7.036,.06,.057,'psInk')
        for j in range(3):
            a.post(x+(j-1)*2.232,0,top+1.342,top+1.474,.703,'psInk',16)
            for i in range(-4,5):a.b('Fan screen',x+(j-1)*2.232+i*.134,0,top+1.482,.025,1.295,.025,'steel')
def north(f,L):
    group(P+'03 Urban room / North entrance')
    for s in (-1,1):
        x=s*1.052
        f.b('Entrance leaf',x,.033,1.389,2.065,.034,2.597,'clearPane')
        f.b('Manifestation',x,.061,1.466,2.047,.018,.076,'psAlum')
        for dx in (-.993,.993):
            f.b('Sliding door',x+dx,.08,1.337,.071,.104,2.668,'psInk')
        f.b('Entry hem',x,.084,.164,2.056,.122,.144,'steel')
        f.b('Mat',x,-1.255,.101,2.093,2.447,.047,'psGrey')
        f.b('Wayfinding',s*3.36,.18,1.84,1.019,.165,1.476,'psInk')
        f.text('UCL',s*3.36,.27,2.183,.257)
        f.text('ONE POOL STREET',s*3.36,.27,1.84,.075)
        f.text('UCL EAST',s*3.36,.27,1.603,.066,'psOrange')
    f.b('Sliding gear',0,.097,2.762,4.265,.272,.234,'psInk')
    f.b('Entry soffit',0,.85,3.226,8.77,2.236,.192,'psInk')
    f.b('Leading trim',0,1.97,3.242,8.851,.102,.436,'psShadow')
    f.text('UCL     One Pool Street',0,2.031,3.252,.316)
    for j in range(6):
        f.post((j-2.5)*1.345,1.48,3.091,3.137,.086,'opalGlow',12)
    f.b('Flush sill',0,.692,.048,7.427,1.79,.083,'granite')
    f.b('Welcome mat',0,.843,.094,4.206,1.497,.016,'iron')
    area('Pool entrance',f.p(0,1.357,3.037),142,4.29,1.62)
    # Short lobby return and visible reception furniture only.
    for x in (-4.35,4.35):
        f.b('Atrium timber return',x,-4.327,1.811,.184,6.672,3.69,'oakMid')
        for i in range(16):f.b('Fin',x*.968,-6.733+.381*i,1.849,.135,.077,3.647,'oakLight')
    f.b('Atrium display wall',0,-7.42,1.902,8.781,.18,3.729,'psShadow')
    f.b('Backdrop',0,-7.315,1.812,7.795,.057,3.162,'oakLight')
    f.text('UCL',-1.427,-7.256,1.645,1.15,'psOrange')
    f.post(.81,-4.784,.108,1.107,1.398,'psLime',44)
    f.post(.81,-4.784,1.107,1.181,1.46,'oakLight',44)
    f.b('Screen',.74,-4.493,1.427,.598,.072,.378,'psInk')
    f.b('Screen stand',.74,-4.493,1.266,.047,.079,.223,'steel')
    area('Reception',f.p(.75,-4.312,3.366),192,3.63,3.114)
def podium(p):
    poly=Polygon(p)
    dark=poly.buffer(-.214,join_style=2).buffer(.114)
    public=poly.buffer(-1.54,join_style=2)
    group(P+'01 Podium / Structural floors')
    draw(dark,-.04,.094,'terrazzo','Ground plate')
    for z in (4.427,8.478,DECK):
        draw(dark,z-.163,z,'psGrey','Floor plate')
    # The plan is clockwise. Reverse each edge to look at it from outside.
    fronts=[]
    for i,(a,b) in enumerate(zip(p,p[1:]+p[:1])):
        x,y=a;u,v=b
        fronts.append((F(*midpoint(a,b),atan2(y-v,x-u)),hypot(x-u,y-v)))
    entry,span=fronts[3]
    public=public.difference(Polygon([entry.pt(x,t) for x,t in ((-4.38,1),(4.38,1),(4.38,-7.531),(-4.38,-7.531))]))
    draw(public,.094,3.88,'psCushion','Opaque ground return')
    draw(poly.buffer(-1.53,join_style=2),4.277,12.502,'psInk','Teaching core')
    for k,(low,up) in enumerate(((.094,4.427),(4.427,8.478),(8.478,DECK))):
        group(P+'02 Podium / Glazing and precast %d'%(k+1))
        for i,(f,L) in enumerate(fronts):
            # Angled pieces preserve the actual plan returns at the junction.
            hh=(1.188 if k==0 else 1.788)
            lintel=up-.369*hh
            f.b('Concrete shadow course',0,-.067,lintel,L+.071,.218,hh,'psSeam')
            f.b('Sill band',0,-.161,low+.119,L+.181,.289,.291,'psConcrete')
            num=max(1,round(L/2.48))
            for j in range(num):
                w=L/num;x=(j+.5)*w-L/2
                f.b('Grey spandrel',x,.059,lintel,w-.013,.177,hh-.042,'psConcrete' if (i+j+k)%4 else 'psShadow',.008)
                if L>3.9:instance('PS · lozenge precast',f.p(x,.152,lintel-.085),f.a,(w/2.514,1,.85 if k==0 else 1))
                f.b('Lower flashing',x,.027,lintel-hh/2,w-.008,.264,.035,'steel')
            n=max(1,round(L/(1.443 if not k else 1.576)))
            if i==3 and not k:n=9
            w=L/n
            for j in range(n):
                x=(j+.5)*w-L/2
                top=lintel-.46*hh
                h=top-low
                if not k and i==3 and abs(x)<1.98:continue
                f.b('Curtain wall',x,-.116,top-h/2,w+.005,.038,h,'clearPane' if not k else R.choice(['glass','glass','darkglass']))
                if w>.85:
                    f.b('Glazing upright',x-w*.5,-.064,top-h/2,.064,.147,h,'psAlum')
                    if not k and j%4==0:f.post(x,-.633,low,top+.292,.149,'concreteFine')
                    if k and (j%4==0 or (i==6 and j%6==1)):
                        f.b('Vent back',x,-.064,top-h/2,.684,.056,h,'psGrey')
                        for r in range(8):f.b('Vent blade',x+(r-3.5)*.079,.003,top-h/2,.041,.137,h,'psLime')
                    if not k and i in (1,6,9,10,26) and j%3==0:
                        f.b('Window table',x,-.769,.895,1.205,.664,.066,'oakLight')
                        f.post(x,-.768,.097,.871,.066,'iron')
                        f.b('Ceiling strip',x,-.874,3.231,1.047,.039,.058,'opalWarm')
                    if not k and i in (11,13,15,20) and j%2==0:
                        for v in range(10):f.b('Privacy screen',x+(v-4.5)*w/10,.027,1.637,.07,.159,3.048,'psGrey',.003,.283)
            if k==2 and L>.77:
                f.b('Guard glazing',0,-.221,DECK+.742,L+.04,.022,1.123,'clearPane')
                f.b('Balustrade cap',0,-.221,DECK+1.291,L,.052,.046,'brushedMetal')
                for j in range(max(1,round(L/1.21))):
                    f.b('Guard post',-L*.5+j*L/max(1,round(L/1.21)),-.221,DECK+.665,.044,.059,1.294,'brushedMetal')
    north(entry,span)
    f,l=fronts[6]
    f.b('Cafe sign',l*.343,.209,3.754,5.483,.114,.832,'psShadow')
    f.text('Pool Street Café',l*.343,.273,3.761,.373)
    f,l=fronts[1]
    f.text('Urban Room',0,.197,3.752,.411)
    f,l=fronts[14]
    f.b('South lobby',l*.355,.119,1.59,4.72,.283,3.036,'glass')
    for u in (-2.274,0,2.274):f.b('Aluminium return',l*.355+u,.274,1.594,.095,.209,3.041,'steel')
    f.b('South canopy',l*.355,.748,3.189,5.418,1.632,.361,'psGrey')
    f.text('UCL EAST',l*.355,1.584,3.186,.244)
    return entry

def landscape(a,b):
    group(P+'04 Podium garden / Living roof')
    for f,x,y,w,d in [(a,-5.547,-14.082,9.415,2.113),(a,8.421,-18.432,5.226,2.753),
            (a,-12.514,-10.174,3.931,2.512),(b,13.283,10.622,7.845,3.293),(b,-4.297,10.66,10.681,2.481)]:
        f.prism('Planter',roundrect(w,d,.561,x,y),DECK,DECK+.546,'psGrey')
        f.prism('Sedum',roundrect(w-.124,d-.124,.534,x,y),DECK+.546,DECK+.613,'meadow')
        for i in range(max(1,round(w/2.2))):
            xx=x+(i+.5)*w/round(w/2.2)-w/2
            instance('PS · multi stem',f.p(xx,y,DECK+.596),R.random()*pi,R.uniform(.77,1.18))
        for i in range(round(w*3)):
            u=x+R.uniform(.5-w/2,w/2-.5)
            sphere('Shrubs',f.p(u,y+R.uniform(-.673,.673),DECK+.786),(.421,.366,.342),R.choice(['leaf2','leaf3','leaf4','psSage']),8,4)
        for i in range(6):f.b('Planter seat',x,y+d*.5-.186+i*.081,DECK+.548,w-.984,.072,.049,'teak')

def build():
    R.seed(552)
    p=next(row['xy'] for row in json.loads((ROOT/'ways.json').read_text()) if row['id']==964277508)
    patterns()
    entry=podium(p)
    wa=atan2(p[26][1]-p[27][1],p[26][0]-p[27][0])
    ea=atan2(p[7][1]-p[6][1],p[7][0]-p[6][0])
    a=F(*p[0],wa).at(21.27,-6.884)
    b=F(*p[6],ea).at(19.42,7.361)
    tower('05 West / Sixteen residential levels',a,43.49,11.975,16,5,5)
    tower('06 East / Twelve residential levels',b,40.207,11.975,12,4,5)
    landscape(a,b)
    camera(50,'One Pool Street · Thornton Street',(34.587,72.668,2.17),(84.431,5.737,30.371),19.75)
    camera(51,'One Pool Street · river elevation',(-11.741,5.619,4.79),(74.268,-7.981,30.757),22.4)
    camera(52,'One Pool Street · north entrance',entry.p(1.417,13.01,1.706),entry.p(0,0,3.449),24)
    camera(53,'One Pool Street · claret fins',a.p(-26.819,15.177,33.747),a.p(-16.208,5.884,36.194),40)
    camera(54,'One Pool Street · terrace planting',b.p(8.654,12.889,14.628),b.p(-4.791,9.014,16.263),23)
    camera(55,'One Pool Street · roofscape',(132.403,-87.366,91.541),(84.726,1.62,24.668),25)
    camera(56,'One Pool Street · south yard',(101.34,-7.772,1.726),(89.148,2.748,12.926),17)
    camera(57,'One Pool Street · wraparound shade',b.p(25.818,-16.063,19.774),b.p(16.081,-4.734,24.174),36)
    camera(58,'One Pool Street · park approach',(29.606,132.006,2.098),(85.322,5.541,32.76),36.8)
    camera(59,'One Pool Street · café windows',(75.328,34.945,1.722),(87.578,26.431,3.161),27)
    route('One Pool Street · north forecourt',[entry.p(x,t,z) for x,t,z in ((-3.651,15.227,1.64),(-2.798,12.05,1.62),(-1.271,8.382,1.65),(-.176,5.141,1.65),(0,2.802,1.65))])

def apply_materials():
    """Finish only One Pool Street's private palette, leaving shared assets unchanged."""
    import bpy
    concrete={'psCream','psWhite','psGrey','psLime','psShadow','psConcrete','psSoffit','psDimple'}
    for name,hexval in PALETTE.items():
        mat=bpy.data.materials.get(name)
        if not mat or not mat.use_nodes:continue
        nodes=mat.node_tree.nodes
        bs=nodes.get('Principled BSDF')
        if bs is None or nodes.get('Pool Street finish'):continue
        if name in ('psDarkRed','psBurgundy','psCrimson','psAlum','psInk'):
            bs.inputs['Roughness'].default_value=.297
            bs.inputs['Metallic'].default_value=.73 if name=='psAlum' else .345
            bs.inputs['Coat Weight'].default_value=.31
            continue
        if name not in concrete:continue
        dark=name in ('psConcrete','psGrey','psShadow')
        hue=tuple((int(hexval[k:k+2],16)/255)**2.2 for k in (0,2,4))
        def node(kind,title,x,y):
            v=nodes.new('ShaderNode'+kind);v.label=v.name=title;v.location=x,y;return v
        wire=mat.node_tree.links.new
        geom=node('NewGeometry','Pool Street finish',-910,357)
        dust=node('TexNoise','Washed aggregate',-628,124)
        mottling=node('TexNoise','Panel variation',-634,522)
        for n,k in [(dust,143 if dark else 228),(mottling,1.69)]:
            wire(geom.outputs['Position'],n.inputs['Vector'])
            n.inputs['Scale'].default_value=k
            n.inputs['Detail'].default_value=3.1
        blend=node('MixRGB','Sand and cement',-353,374)
        blend.inputs[0].default_value=.674 if dark else .417
        wire(mottling.outputs['Fac'],blend.inputs[1]);wire(dust.outputs['Fac'],blend.inputs[2])
        ramp=node('ValToRGB','Precast tone',-115,444)
        for pt,x,v in zip(ramp.color_ramp.elements,(.24,.77),(.67,1.32) if dark else (.866,1.109)):
            pt.position=x;pt.color=tuple(q*v for q in hue)+(1.,)
        wire(blend.outputs[0],ramp.inputs[0]);wire(ramp.outputs[0],bs.inputs['Base Color'])
        pits=node('Bump','Exposed chips',-46,73)
        pits.inputs['Strength'].default_value=.282 if dark else .165
        pits.inputs['Distance'].default_value=.0017 if dark else .00089
        wire(dust.outputs['Fac'],pits.inputs['Height']);wire(pits.outputs['Normal'],bs.inputs['Normal'])
        bs.inputs['Roughness'].default_value=.767 if dark else .597
