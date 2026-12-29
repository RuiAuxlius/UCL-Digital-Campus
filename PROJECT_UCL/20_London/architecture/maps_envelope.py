"""No. 25. White vertical sliding windows, attic rooms and Gordon Street bays.
A single pitched hollow skin runs around the L. Window apertures are true
cuts through both finish and structural backing, including the two dormer rows.
"""
from maps_parts import *
from teaching_math import M,L,D,su
import north_hotel as hotel
from bartlett_ssees import extrude
from shapely.geometry import box,Polygon
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
LOW=14.974
CORNICE=25.604
TOP=31.731
KNEE=30.791
TRIM='nWash'
OUTER='mpFacing'
POINTS=list(su.PLAN.exterior.coords)[:-1]
def edgeframe(i):
    p=POINTS[i];q=POINTS[(i+1)%8];return edge(M,p,q)
def window(f,x,z,w,h,number,bay=False,dorm=False):
    a=f.at(x,0,z=z)
    frame(a,0,.089,.0,w+.121,.152,h+.146,.061,TRIM,.002,'Sash box')
    frame(a,0,.144,-.014,w,.087,h+.023,.043,TRIM,.003,'Frame')
    for i in(-1,1):
        v=.13 if i>0 else .164
        a.b('Glass',0,v+.002,i*h*.251,w-.053,.008,h*.499,'clearPane')
        a.b('Glazing bar',0,v-.002,i*h*.249,.047,.064,h*.5,TRIM,.003)
        if w>1.06:
            for j in(-1,1):a.b('Vertical bar',w*.244*j,v-.004,h*.25*i,.026,.047,h*.501,TRIM)
        a.b('Transom',0,v,i*h*.262,w-.019,.049,.025,TRIM)
    a.b('Parting bead',0,.151,-.042,w+.036,.154,.071,'sash',.003)
    for i in(-1,1):
        a.b('Latch',i*w*.241,.212,-.037,.073,.061,.026,'brass',.002)
        a.b('Staff bead',i*(w/2+.04),.199,0,.061,.141,h+.041,'nWash')
    a.b('Interior sill',0,.278,-h/2-.044,w+.19,.291,.067,'nWash',.005)
    a.b('Outer sill',0,.024,-h/2-.061,w+.155,.423,.132,'nStone',.004)
    a.b('Drip',0,-.162,-h/2-.108,w+.153,.087,.038,'lead')
    if not dorm:
        N=11 if not bay else 7
        for j in range(N):
            u=(j+.5-N*.5)*(w+.09)/N
            t=.477*(w+.09)/N
            a.shape('Gauged work',[(u-t,h/2+.011),(u+t,h/2+.011),((u+t)*1.138,h/2+.251),((u-t)*1.138,h/2+.251)],-.041,.051,'terracotta'if number%4 else 'redbrick')
    if not bay:
        a.b('Blind cassette',0,.336,h/2+.115,w+.083,.103,.108,'mpIvory',.006)
        for j in range((number**2+number*3+2)%8+1):
            a.b('Slat',0,.336,h/2+.033-.051*j,w+.012,.066,.032,'mpIvory')
        for i in(0,1):
            x=w*.464+.034*i
            a.rod('Cord',(x,.337,h/2+.063),(x,.338,-.471),.0037,'nMantel',4)
        a.rod('Toggle',(w*.464-.004,.339,-.475),(w*.464+.044,.339,-.475),.009,'mpRail',7)
def openings(i,w,n):
    if i==0:return [(x,1.346) for x in (-7.868,-4.721,-1.573,1.573,4.721,7.868)]
    if i==1:
        return [(w*((j+.5)/5-.5),1.312)for j in range(5)if j>=3 or n==6]
    if i in(3,4,5,6,7):
        return [(w*((j+.5)/4-.5),1.306) for j in range(4)]
    return []
def shafts():
    g.group(D+'10a Open brick shell')
    for i in range(8):
        f,w=edgeframe(i)
        main=box(-w*.5-.032,LOW,w*.5+.032,CORNICE)
        cuts=[]
        for n in(4,5,6):
            z=L[n]+1.64
            for j,(x,d)in enumerate(openings(i,w,n)):
                cuts.append(box(x-d/2,z-1.011,x+d/2,z+1.011))
                window(f,x,z,d,2.022,i*17+j*7+n)
        if i==0:
            for s in(-1,1):
                x=s*(w*.5-1.658)
                # A real opening into the bay. No eye-level backing board.
                for n in(4,5,6):
                    cuts.append(box(x-1.226,L[n]+.054,x+1.226,L[n]+3.041))
                bay(f.at(x))
        wall=main.difference(unary_union(cuts))
        extrude(f,'York stock and red facing',wall,0,.206,'mpStock' if i in (5,6,7) else OUTER,True)
        extrude(f,'Lime render',wall,.204,.296,'mpIvory',True)
        for n in(4,5,6):
            f.b('Skirting',.0,.303,L[n]+.061,w-.472,.027,.143,'mpFelt')
    # Two conspicuous cables and metal cleats, white-painted timber lintels.
    for x in(-9.727,6.508):
        f=M.at(x)
        f.col('Fall pipe',0,-.106,14.746,.059,21.438,'nIron',9)
        for j in range(10):
            h=4.831+j*2.174
            f.col('Ring',0,-.109,h,.073,.042,METAL,8)
            f.b('Bracket',0,-.034,h,.082,.131,.038,'nIron')
def bay(f):
    footprint=[(-1.297,0),(-.711,-.769),(.711,-.769),(1.297,0)]
    for i,(a,b)in enumerate(zip(footprint,footprint[1:])):
        u,d=edge(f,a,b)
        s=d*.707 if i!=1 else d-.334
        masks=[]
        for n in(4,5,6):
            z=L[n]+1.644
            masks.append(box(-s*.5,z-.996,s*.5,z+.996))
            window(u,.0,z,s,1.992,i+n,bay=True)
        panel=box(-d*.5-.007,LOW,d*.5+.007,25.875).difference(unary_union(masks))
        extrude(u,'Splayed brick bay',panel,.0,.206,OUTER,True)
        extrude(u,'Return plaster',panel,.204,.244,'mpIvory',True)
    for n in(4,5,6):
        f.poly('Window seat',footprint,L[n]-.214,L[n]+.001,'carpetGrey')
        f.poly('Soffit',footprint,L[n]+3.031,L[n]+3.162,WHITE)
        for k in range(3):
            f.b('Spandrel band',0,-.804,L[n]+2.95+k*.163,1.426,.079,.036,'terracotta')
    f.poly('Coping',[(x*1.049,y-.052)for x,y in footprint],25.844,25.936,'lead')
def inset(t):
    # Preserve the indexing of the original polygon even at the reentrant bend.
    return list(orient(su.PLAN.buffer(-t,join_style='mitre'),sign=1).exterior.coords)[:-1]
def opening_roof(i,w):
    if i==0:return [(-10.544,False),(-7.868,True),(-4.721,True),(-1.573,False),(1.573,False),(4.721,False),(7.868,False),(10.544,False)]
    if i in (1,3,4,5,6,7):
        n=4 if i in (1,4,5,6,7) else 3
        return [(((j+.5)/n-.5)*(w-1.216),False)for j in range(n)]
    return []
def soffit(h):
    return .076+(h-CORNICE)*(1.329-.076)/(KNEE-CORNICE)
def dormer(f,x,n,i,h,straight=False):
    z=L[n]+(1.664 if n==7 else 1.399)
    d=.122 if straight else .049 if n==7 else .699
    p=f.at(x,d)
    window(p,0,z,1.31,h,n+i,dorm=True)
    for t in(-1,1):
        a=(soffit(z+h*.5)+.233)-d
        p.b('Lead cheek',t*.716,.5*a,z,.127,a,h+.135,'lead')
        p.b('Lining',t*.657,.5*(a+.192),z,.028,a-.111,h+.051,WHITE)
    for t in(-1,1):
        a=soffit(z+t*h/2)-d+.288
        p.b('Dormer head',0,.5*a,z+t*(h/2+.08),1.547,a,.157,'mpIvory')
    if not straight:
        a=soffit(z+.5*h)-d+.331
        p.b('Lead roof',0,a*.5-.103,z+.5*h+.192,1.682,a+.109,.087,'lead')
        p.b('Cap',0,-.099,z+.5*h+.118,1.586,.278,.156,'nStone',.006)
        p.b('Drip',0,-.157,z+.5*h+.046,1.618,.224,.054,TRIM,.003)
    return box(x-.664,z-h/2,x+.664,z+h/2)
class Rake:
    # Vertical profile extrusion sheared by roof pitch. Faces retain orientation.
    def __init__(self,f,base,z,slope):self.f=f;self.base=base;self.z=z;self.slope=slope
    def p(self,x,y,z):return self.f.p(x,y+self.base+(z-self.z)*self.slope,z)
def roof():
    g.group(D+'10b Hollow mansard with dormers')
    sections=((CORNICE,.076),(KNEE,1.329),(TOP,3.682))
    rings=[inset(t)for z,t in sections]
    for i in range(8):
        f,w=edgeframe(i);a=(i+1)%8
        cuts=[]
        for k,(x,vertical)in enumerate(opening_roof(i,w)):
            for n in (7,8):cuts.append(dormer(f,x,n,i+k,1.749 if n==7 else 1.614,vertical))
        if i==0:
            rect=box(-9.344,CORNICE,-3.217,31.284)
            flat=rect.difference(unary_union(cuts))
            extrude(f,'Brick dormer',flat,.077,.281,OUTER,True)
            extrude(f,'Dormer plaster',flat,.277,.314,'mpIvory',True)
            f.b('Street cornice',-6.281,.175,31.244,6.261,.613,.195,'terracotta')
            f.b('Lead covering',-6.281,1.474,31.393,6.236,3.025,.114,'lead')
            for x in(-9.383,-3.171):
                f.b('Return wall',x,.622,28.44,.107,1.079,5.789,OUTER)
                f.b('Dormer liner',x,.939,28.353,.131,.498,5.903,'mpIvory')
        for j in(0,1):
            z,t=sections[j];Z,U=sections[j+1]
            face=[(f.un(*M.xy(*rings[idx][k]))[0],sections[idx][0])for idx,k in ((j,i),(j,a),(j+1,a),(j+1,i))]
            r=Polygon(face).difference(unary_union(cuts))
            q=Rake(f,t,z,(U-t)/(Z-z))
            extrude(q,'Slate fold',r,.0,.139,'slate',True)
            extrude(q,'Plaster behind the eaves',r,.133,.238,'mpIvory',True)
        f.b('Fascia',0,.138,25.61,w,.325,.173,'lead')
        f.b('Soffit',0,.042,25.507,w,.166,.252,OUTER)
        f.b('Lead kerb',0,.022,25.836,w,.254,.149,'lead')
    extrude(M,'Lead flat',su.PLAN.buffer(-3.655,join_style='mitre'),TOP-.127,TOP,'lead')
    # Broad side stacks flank the eight front windows. Keep the rear plant.
    for side in(-1,1):
        q=M.at(13.179*side,1.518)
        q.b('Brick stack',0,0,28.858,.659,2.79,6.736,OUTER)
        for z in(31.997,32.205):q.b('Weathering',0,0,z,.741,2.971,.113,'terracotta')
        q.b('Cap',0,0,32.294,.856,3.116,.111,'lead')
    for i in range(117):
        x=(i-58)*.236
        if -9.643<x<-3.016:continue
        M.b('Parapet picket',x,-.223,26.306,.019,.022,.814,'nIron')
    for u,v in ((-13.719,-9.623),(-3.035,13.726)):
        M.b('Parapet rail',.5*(u+v),-.223,26.624,v-u,.031,.041,'nIron')
    # Roof pipes, flashing and a short downstand along the return.
    for y in(4.123,8.883):
        f=M.at(.0,y)
        f.rod('Standing seam',(-9.913,0,31.749),(9.986,0,31.749),.024,'nIron',6)
class Walls(Frame):
    def at(self,x=0,y=0,a=0):return Walls(*self.xy(x,y),self.a+a)
    def poly(self,n,pts,z,Z,m,b=0):
        if n=='University Hotel • upper mass':return
        if n in ('Projecting bay','Band'):
            if z>LOW and n!='Band':return
            if z<LOW:Z=min(LOW,Z)
        super().poly(n,pts,z,Z,OUTER if m=='redbrick' else m,b)
    def b(self,n,x,y,z,w,d,h,m,b=0,r=0):
        if n in ('Hotel enclosure','Door head'):
            a=z-h/2;h=LOW-a;z=a+h/2
        if n=='Hotel enclosure':
            u,v=M.un(self.x,self.y)
            if v>1. and u<0:m='mpStock'
        if n=='Brick panel'and z>LOW:return
        if n=='Stack'and z>25:
            a=z+h/2;h=a-31.279;z=a-h/2
        super().b(n,x,y,z,w,d,h,OUTER if m=='redbrick'else m,b,r)
    def ins(self,n,x,y,z=0,r=0,s=1):
        if n.startswith('University Hotel')and z>LOW:return
        super().ins(n,x,y,z,r,s)
def prepare():
    old=hotel.union;roof0=hotel.roof
    def union(f):
        hotel.roof=lambda *a:None
        try:old(Walls(f.x,f.y,f.a))
        finally:hotel.roof=roof0
    hotel.union=union
def build():
    shafts();roof()
