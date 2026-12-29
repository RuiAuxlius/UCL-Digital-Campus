"""True curved coffering for the Donaldson barrel. Two 3.994 m bays repeat.

Survey of London 19, fig. 38, UCL Press, 2024, and the older Commons axial
photo show alternating six-sided framed fields, dark octagonal grounds,
varied foliate relief, corner lozenges, pointed fields at the spring and
a richer transverse rib.
https://discovery.ucl.ac.uk/id/eprint/10220500/1/University-College-London.pdf#page=87
https://commons.wikimedia.org/wiki/File:UCL_Main_library_reading_room.jpg
The repetition, palette and family of profiles are photo based. The
elliptical section, each flute, arrangement at the two ends and detailed
profiles are interpolated. The room datums, bay count and aisles stay put.
"""
from gallery_common import O,g,T,tau,pi,sin,cos,hypot
from gallery_law import START,PITCH,ZONE
from gallery_ornament import ribbon,patera,plant

R=5.313;H=4.421;Z=12.006;B=2.206
FOLIATE='Donaldson • carved corolla'
ROSE='Donaldson • foliated rose'
BEAM='Donaldson • transverse mouldings'
CASSETTE=('Donaldson • barrel A','Donaldson • barrel B')

def normal(u):
    a=u/R
    x=H*sin(a);z=R*cos(a);l=hypot(x,z)
    return x/l,z/l

def curve(u,y,d=.0):
    x,z=normal(u);a=u/R
    return R*sin(a)-x*d,y,Z+H*cos(a)-z*d

def spans(poly,steps=2):
    return [(x+(u-x)*j/steps,y+(v-y)*j/steps) for (x,y),(u,v) in
             zip(poly,poly[1:]+poly[:1]) for j in range(steps)]

def plate(x,y,poly,profile,m=None,steps=2):
    # Polyline in developed coordinates. Each inset shadow line conforms
    # to the actual ellipsoidal surface even behind an octagonal rosette.
    pts=spans(poly,steps)
    def row(k,d):
        return [curve(x+k*s,y+k*t,d)for s,t in pts]
    a,b,_=profile[0]
    p=row(a,b)
    for k,d,mat in profile[1:]:
        w=row(k,d)
        ribbon('Moulded cassette',[p,w],mat,True,True,False)
        p=w
    if m:
        dirs=[row(k*t,d)for t in(1.,.66,.33)]
        ribbon('Recess',dirs,m,True,True)
        n=len(p)
        g.mesh('Infill',dirs[-1]+[curve(x,y,d)],[(n,(i+1)%n,i) for i in range(n)],m,True)

def transverse():
    with g.prototype(BEAM):
        def strip(profile,m):
            ribbon('Turning mouldings',[
             [curve((i/80-.5)*pi*R,t,d)for i in range(81)]for t,d in profile],
             m,reverse=True,smooth=False)
        strip([(-.209,-.003),(-.203,.039),(-.187,.047),(-.17,.052),
               (-.167,.083),(-.152,.093),(-.145,.105),(-.144,.149),
               (-.121,.158),(-.099,.161),(-.093,.179),(-.091,.211),
               (-.075,.221),(-.067,.229),(-.067,.249),(.067,.249),
               (.067,.229),(.075,.221),(.091,.211),(.093,.179),
               (.099,.161),(.121,.158),(.144,.149),(.145,.105),(.152,.093),
               (.167,.083),(.17,.052),(.187,.047),(.203,.039),(.209,-.003)],'gcPearl')
        strip([(-.044,.25),(-.029,.256),(.027,.256),(.044,.25)],'gcTorus')
        # Shallow cut leaf pattern in the underside fillet.
        for i in range(-49,50):
            u=i*.159
            for side in(-1,1):
                leaf=[(-.068,0),(-.004,-.045),(.061,-.027),(.027,.028)]
                p=[curve(u+x,side*(.019-y*.72),.259)for x,y in leaf]
                p.append(curve(u+.004,side*.033,.28))
                g.mesh('Reeding',p,[(4,k,(k+1)%4)if side>0 else
                       (4,(k+1)%4,k) for k in range(4)],'gcPearl',True)
        for j in range(-3,4):
            u=B*j
            for r,lo,hi,m in ((.147,.212,.256,'gcMarl'),(.118,.254,.281,'gcPearl'),
                              (.081,.281,.307,'gcMarl'),(.058,.307,.329,'glRelief')):
                O.rod('Pendent',curve(u,0,lo),curve(u,0,hi),r,m,12,r*.79)

def coffer(parity):
    with g.prototype(CASSETTE[parity]):
        ribbon('Elliptical vault',[[curve((i/96-.5)*pi*R,y)for i in range(97)]
               for y in (0,PITCH)],'gcStucco',reverse=True)
        mid=PITCH*.5
        hexagon=[(1.042,0),(.574,1.224),(-.574,1.224),(-1.042,0),
                 (-.574,-1.224),(.574,-1.224)]
        octagon=[(.784*cos(j*pi/4+pi/8),.919*sin(j*pi/4+pi/8)) for j in range(8)]
        inner=[(1.,.0,None),(.943,.033,'gcMarl'),(.866,.042,'gcPearl'),
               (.824,.019,'gcTorus'),(.794,.009,'gcMarl')]
        for i in range(-3,4):
            u=B*i
            plate(u,mid,hexagon,[(1.,-.006,None),(.989,.019,'gcMarl'),(.966,.026,'gcPutty'),
                  (.949,.052,'gcPearl'),(.92,.054,'gcPearl'),(.907,.034,'gcTorus'),
                  (.871,.016,'gcMarl'),(.846,.015,'gcPearl')],steps=4)
            if (i+parity)%2:
                plate(u,mid,octagon,[(1.042,.0,None),(1.017,.049,'gcMarl'),
                      (.978,.077,'gcPearl'),(.942,.081,'gcPearl'),
                      (.923,.051,'gcTorus'),(.898,.026,'gcRim')],
                      'gcBlack',3)
            else:
                plate(u,mid,hexagon,[(.789,-.002,None),(.769,.042,'gcTorus'),
                      (.742,.101,'gcPearl'),(.655,.103,'gcPearl'),
                      (.632,.062,'gcMarl'),(.593,.017,'gcTorus'),
                      (.562,.012,'gcMarl')],'gcPutty',3)
            for s in(-1,1):
                y=mid+s*1.483
                quad=[(.648,.212),(-.648,.212),(-.465,-.186),(.465,-.186)]
                points=[(s*x,s*v)for x,v in quad]
                plate(u,y,points,inner,steps=3)
        for i in range(-3,3):
            u=B*(i+.5)
            for s in(-1,1):
                if parity:
                    # Pointed triangular spandrels, symmetrical about the bay.
                    p=[(s*x,s*y)for x,y in ((.448,.423),(-.448,.423),(0,-.66))]
                else:
                    p=[(.411,0),(0,.517),(-.411,0),(0,-.56)]
                plate(u,mid+s*1.098,p,inner)
                plate(u,mid+s*1.098,p,[(.703,.001,None),(.64,.044,'gcPearl'),
                      (.571,.041,'gcPutty'),(.516,.006,'gcTorus')])

def ceiling():
    g.group(ZONE+'Vault • alternating fields')
    transverse()
    patera(ROSE,8,False)
    patera(FOLIATE,6,True)
    coffer(0);coffer(1)
    for j in range(7):
        y=START+PITCH*j
        O.ins(CASSETTE[j%2],0,y)
        if j:O.ins(BEAM,0,y)
        for i in range(-3,4):
            if (i+j)%2:
                u=i*B;nx,nz=normal(u)
                name=FOLIATE if (i-j)%4==1 else ROSE
                plant(name,curve(u,y+.5*PITCH,.091),nx,nz,0,.662,1.071)
        O.light('Donaldson | diffuse vault',0,y+PITCH*.49,13.994,
                96.,5.733,3.416,c=(.977,.964,.946))
        s=(-1)**j
        O.light('Donaldson | reflected uplight',s*.906,y+PITCH*.491,11.632,
                53.,3.718,3.373,(-s*1.18,y+PITCH*.48,15.581),(.884,.941,1.))
