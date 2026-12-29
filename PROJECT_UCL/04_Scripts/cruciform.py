"""Waterhouse's former UCH, Gower Street. See 01_Research/cruciform.md.
Plan geometry uses © OpenStreetMap contributors (ODbL 1.0). Architectural
features and upper-storey heights are estimates interpreted from photographs.
"""
from math import pi, sin, cos, atan2, hypot, tau
from pathlib import Path
import json
import geo
from geo import box, cyl, mesh, beam, sphere, group, label, prism, instance, prototype
ROOT = Path(__file__).resolve().parents[1]
S='06 Cruciform / '
RED='redbrick'
TERRA='brick'
P='pale'

def roof(name,x,y,z,w,d,h,tw,td,mat='slate',rot=0,hips=True):
    pts=[(i*a/2,j*b/2,zz) for a,b,zz in ((w,d,0),(tw,td,h)) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    pts=geo.rotate(pts,(x,y,z),rot)
    mesh(name,pts,geo.CUBE,mat)
    if hips:
        for i in range(4):beam('Lead hip',pts[i],pts[i+4],.049,'lead',6)
    return pts

class Face:
    """Facade-local coordinates. Positive v points out of the wall."""
    def __init__(self,x=0,y=0,a=0):
        self.x=x;self.y=y;self.a=a;self.c=cos(a);self.s=sin(a)
    def p(self,u,v,z):return (self.x+u*self.c-v*self.s,self.y+u*self.s+v*self.c,z)
    def b(self,u,v,z,w,d,h,m,name='Terracotta courses'):
        box(name,self.p(u,v,z),(w,d,h),m,self.a)
    def bar(self,u,v,z,U,V,Z,r,m,n=6):
        beam('Glazing bars',self.p(u,v,z),self.p(U,V,Z),r,m,n)
    def inst(self,name,u,z,v=0,s=(1,1,1)):instance(name,self.p(u,v,z),self.a,s)
    def fan(self,u,v,z,r,rise,m,trim='sash',steps=14,th=.065):
        pts=[self.p(u+r*cos(pi*i/steps),v,z+rise*sin(pi*i/steps)) for i in range(steps+1)]
        mesh('Arched opening',pts,[tuple(range(steps,-1,-1))],m)
        if trim:
            # Stepped arch, with separate inner and outer arrises.
            for radius,dr,rad,mat in [(r,0,th,trim),(r+th*1.65,.007,th*.83,TERRA)]:
                vv=[]
                for j in range(steps+1):
                    ang=pi*j/steps
                    for shift in (-rad,rad):
                        vv.append(self.p(u+(radius+shift)*cos(ang),v+.029+dr,z+(rise+(radius-r)+shift)*sin(ang)))
                mesh('Archivolt',vv,[(i,i+2,i+3,i+1) for i in range(0,len(vv)-2,2)],mat)
    def gable(self,u,v,z,w,h,m=RED):
        vs=[self.p(u+dx,d,z+dz) for d in (v,v+.21) for dx,dz in [(-w*.5,0),(w*.5,0),(0,h)]]
        mesh('Pediment cheek',vs,[(0,1,2),(5,4,3),(0,3,4,1),(1,4,5,2),(2,5,3,0)],m)
        self.b(u,v+.22,z,w+.4,.33,.15,TERRA)
        for sign in (-1,1):
            self.bar(u+sign*(w/2+.14),v+.24,z-.02,u,v+.24,z+h+.08,.112,TERRA,8)
            self.bar(u+sign*(w/2-.25),v+.255,z+.04,u,v+.255,z+h-.14,.045,'soot')
        sphere('Ridge ball',self.p(u,v+.10,z+h+.16),.135,TERRA,n=8,rings=5)

def sash(name,w,h,arched=False,lead=False,glow=False,finish=TERRA):
    with prototype(name):
        a=Face()
        H=h-w*.49 if arched else h
        a.b(0,.035,H/2,w+.18,.10,H+.18,'shadow','Masonry reveal')
        a.b(0,.105,H/2,w,.047,H,'glow' if glow else 'darkglass' if lead else 'glass','Inset glass')
        for i in (-1,1):
            a.b(i*(w/2+.079),.105,H/2,.134,.156,H+.18,finish,'Moulded jamb')
            a.b(i*(w/2-.026),.143,H/2,.056,.083,H,'sash','Box sash')
        a.b(0,.167,.015,w+.39,.32,.128,finish,'Drip sill')
        a.b(0,.151,H*.53,w,.054,.061,'sash','Meeting rail')
        a.b(0,.146,H-.036,w,.085,.063,'sash')
        if lead:
            for k in range(1,4):a.b(0,.144,H*k/4,w,.036,.031,'sash','Light')
            for k in (-1,1):a.b(k*w/6,.144,H/2,.032,.035,H,'sash')
        if arched:
            a.fan(0,.124,H,w*.5,w*.49,'glass','sash',14,.041)
            if lead:
                for k in (.25,.5,.75):
                    a.bar(0,.158,H,cos(k*pi)*w*.48,.158,H+sin(k*pi)*w*.48,.018,'sash')
        else:
            a.b(0,.136,H+.065,w+.32,.24,.144,finish,'Lintel')
            a.b(0,.158,H+.15,w+.38,.246,.05,finish,'Hood')
def library():
    sash('UCH | ward',1.25,2.9)
    sash('UCH | ward lit',1.25,2.9,glow=True)
    sash('UCH | attic',1.27,1.99,True)
    sash('UCH | small',.79,1.7)
    sash('UCH | porters',1.35,2.46,False,True,finish='stone')
    sash('UCH | lodge arch',1.39,2.79,True,True,finish='stone')
    sash('UCH | landing',1.08,3.5,True)
    sash('UCH | Grant',1.38,2.4,False,True,finish='pale')
    with prototype('UCH | stack'):
        box('Late Victorian flue',(0,0,2.04),(2.33,1.22,4.09),RED)
        for z in (1.26,1.53,2.3,3.12,3.72,4.02):box('Stringcourse',(0,0,z),(2.46,1.31,.115),'stone' if z<1.82 else TERRA)
        for k in range(4):
            box('Canopied stack',((k-1.5)*.72,0,4.56),(.23,1.19,1.09),RED)
        box('Capping',(0,0,5.15),(2.65,1.43,.23),TERRA)
        box('Capping',(0,0,5.29),(2.81,1.55,.084),'soot')
    with prototype('UCH | iron panel'):
        for j in range(12):
            x=(j-5.5)*.15
            box('Iron spear',(x,0,1.04),(.022,.027,1.88),'iron')
            cyl('Spear tip',(x,0,2),.033,.124,'iron',5,.006)
        for z in (.20,.46,1.56,1.83):box('Caster rail',(0,0,z),(1.81,.054,.046),'black')
        box('Cast standard',(.89,0,.98),(.056,.057,1.97),'black')
        sphere('Knop',(.89,0,2.02),.058,'iron',8,4)

def tower(detail):
    with prototype('UCH | pavilion tower'):
        box('Four ward storeys',(0,0,10.58),(7.05,7.05,21.2),RED)
        box('Attic',(0,0,22.21),(6.92,6.92,2.9),RED)
        for z,w,h,m in [(1.2,7.24,.23,'soot'),(2.3,7.22,.136,TERRA),(10.92,7.19,.135,'stone'),(15.26,7.16,.105,'stone'),(15.77,7.18,.12,'stone'),(18.87,7.17,.12,'stone'),(19.18,7.17,.12,'stone'),(19.51,7.17,.12,'stone'),(19.89,7.21,.114,TERRA),(20.33,7.48,.15,TERRA),(20.63,7.66,.24,TERRA),(23.27,7.13,.178,TERRA),(23.53,7.35,.17,'lead')]:
            box('Terracotta belt',(0,0,z),(w,w,h),m)
        roof('Hipped lower cap',0,0,23.59,7.54,7.54,2.6,4.33,4.33)
        box('Ventilating lantern',(0,0,26.95),(4.31,4.31,1.6),'darkglass')
        for z in (26.19,26.35,27.58,27.74):box('Lantern rail',(0,0,z),(4.56,4.56,.09),'lead')
        roof('Canted flare',0,0,27.81,4.71,4.71,1.05,2.93,2.93)
        roof('Pointed slate',0,0,28.86,2.93,2.93,3.39,.16,.16)
        cyl('Cast pinnacle',(0,0,32.68),.065,.99,'lead',9,.031)
        sphere('Pinnacle ball',(0,0,32.48),.144,'lead')
        for k in range(4):
            a=Face(0,0,k*pi/2)
            if detail:
                for x in (-2.12,0,2.12):
                    for j,z in enumerate((2.78,7.21,11.63,16.1)):
                        a.inst('UCH | small',x,z,3.53,(1.,1.,1.36 if j<2 else 1.28))
                        if x==0:a.inst('UCH | small',x,z+2.66,3.53,(.92,1,.5))
                        elif j>1:a.gable(x,3.49,z+2.37,1.17,.43,TERRA)
                    a.inst('UCH | attic',x*.77,20.92,3.46,(.98,1,.98))
                for x in (-3.27,-.73,.73,3.27):
                    a.b(x,3.545,11.03,.143,.14,17.68,TERRA)
                for i in range(14):a.b((i-6.5)*.494,3.641,20.47,.22,.27,.2,RED)
                for i in range(9):a.b((i-4)*.513,2.182,26.97,.094,.13,1.35,'lead')
            x,y,_=a.p(3.14,3.14,0)
            roof('Corbelled turret',x,y,19.28,.42,.42,1.48,1.74,1.74,TERRA,pi/4,False)
            box('Turret',(x,y,22.14),(1.74,1.74,2.8),RED,pi/4)
            roof('Turret cap',x,y,23.53,1.91,1.91,1.62,.075,.075,'slate',pi/4)
            cyl('Turret spike',(x,y,25.23),.038,.52,'lead',6,.015)
            if detail:
                edge=Face(x,y,k*pi/2-pi/4)
                for u in (-.33,.33):
                    edge.b(u,.875,22.03,.33,.08,1.22,'shadow')
                    edge.fan(u,.919,22.64,.17,.22,'shadow',None)

def ward_block(g,detail):
    group(S+'Diagonal ward ranges')
    outline=g[27432119]
    prism('Waterhouse • diagonal wards',outline,-.24,20.46,RED)
    prism('Terracotta frieze',outline,20.46,20.77,TERRA)
    prism('Recessed slate roof',outline,20.77,20.89,'slate')
    for k in (863409198,863409199,863409200,863409201):
        prism('Basement court buildings',g[k],-.3,3.25,RED)
        prism('Terrace parapet',g[k],3.25,3.42,'lead')
    for angle in (pi/4-.018,-pi/4-.018):
        roof('Long ridge',-2.,-119.15,20.84,83,13.5,4.64,77,.24,'slate',angle)
    # The polygon is clockwise. Each segment is dressed on its exterior.
    winding=sum(x*v-y*u for (x,y),(u,v) in zip(outline,outline[1:]+outline[:1]))
    for j,((x,y),(u,v)) in enumerate(zip(outline,outline[1:]+outline[:1])):
        w=hypot(u-x,v-y)
        if w<2.9:continue
        a=Face((x+u)/2,(y+v)/2,atan2(v-y,u-x)+(pi if winding>0 else 0))
        front=j in (3,113,26,94,36,66,78,49)
        if front:
            roof('Gabled pavilion',a.x+2.4*a.s,a.y-2.4*a.c,20.84,w+.48,5.1,4.67,w*.58,2.19,'slate',a.a)
            a.b(0,-.34,22.19,w,.77,3.25,RED)
            a.gable(0,.028,23.64,w*.82,2.71)
            if detail:
                a.fan(0,.082,21.04,w*.24,2.18,'glass','sash')
                for l in (-2,-1,0,1,2):
                    h=2.1*max(.09,(1-(l/2.66)**2))**.5
                    a.b(l*w*.089,.176,21.03+h/2,.09,.075,h,'sash')
                a.b(0,.188,21.75,w*.45,.083,.072,'sash')
                for f in (-1,1):
                    a.inst('UCH | attic',f*w*.36,21,.045,(.54,1,.87))
                    a.b(f*(w*.5-.24),.042,12.05,.44,.33,22.81,TERRA)
        if not detail:continue
        for z,d,h,m in [(3.4,.17,.13,TERRA),(6.65,.13,.15,TERRA),(10.84,.161,.099,'stone'),(15.19,.12,.095,'stone'),(15.6,.12,.109,TERRA),(18.98,.12,.125,'stone'),(19.31,.12,.13,'stone'),(19.73,.12,.124,'stone'),(20.27,.28,.173,TERRA),(20.75,.49,.164,TERRA)]:
            a.b(0,.038,z,w+.06,d,h,m)
        count=2 if front else max(1,int(round(w/3.31)))
        for p in range(count):
            pos=(p-(count-1)*.5)*(w/count)*(.79 if front else 1.)
            for s,z in enumerate((2.86,7.25,11.71,16.11)):
                a.inst('UCH | ward lit' if (j*13+p*7+s*11)%19==0 else 'UCH | ward',pos,z,.11,(.94,1,.96))
                if front:
                    a.b(pos,.194,z-.315,1.48,.102,.51,'soot')
                    for q in range(7):a.b(pos+(q-3)*.193,.262,z-.31,.079,.062,.45,TERRA)
            if not front and w>=6.2:
                a.b(pos,-.81,21.86,1.85,1.98,2.25,RED)
                a.inst('UCH | attic',pos,20.95,.184,(.9,1,.91))
                roof('Dormer cheeks',*a.p(pos,-.75,22.95),2.07,2.11,.78,.21,1.8,'slate',a.a,False)
        for f in (-1,1):
            a.bar(f*(w/2-.20),.163,2.8,f*(w/2-.20),.163,20.61,.063,'soot')
    group(S+'Corbelled corner towers')
    tower(detail)
    for x,y in ((31.2,-88.39),(-34.14,-86.87),(29.54,-150.87),(-35.58,-149.05)):
        instance('UCH | pavilion tower',(x,y,0),-.023)

def stair(detail):
    group(S+'Stair lantern and central spire')
    x,y=-1.68,-108.84
    # Octagonal drum, front facet square to Gower Street.
    def octa(z,r):return [(x+r*cos((k+.5)*pi/4),y+r*sin((k+.5)*pi/4),z) for k in range(8)]
    def layer(h,r,H,R,mat):
        mesh('Central lantern',octa(h,r)+octa(H,R),geo.ends(8),mat)
    for h,r,H,R,m in [(3,6.0,21.84,6.,RED),(21.84,6.0,22.08,6.2,TERRA),(22.08,6.2,22.26,6.2,'lead'),(22.26,6.2,27.81,2.18,'slate'),(27.81,2.18,30.9,.31,RED)]:
        layer(h,r,H,R,m)
    for a,b in zip(octa(22.26,6.2),octa(27.81,2.18)):beam('Hip flashing',a,b,.054,'lead',6)
    if detail:
        for j in range(8):
            a=Face(x,y,pi*j/4)
            for x1 in (-1.44,0,1.44):
                a.inst('UCH | landing',x1,16.96,5.553,(.86,1.,1.07))
                a.inst('UCH | landing',x1,10.36,5.553,(.86,1.,.88))
            for z in (9.65,14.07,16.19,21.43):a.b(0,5.564,z,4.64,.168,.142,TERRA)
    # Belfry is in the crossing, beyond the stair projection.
    y=-118.74
    for h,r,H,R,m in [(21.5,4.37,27.6,4.37,RED),(27.6,4.37,28.41,4.51,TERRA),(28.41,4.51,29.5,3.22,'slate'),(29.5,3.22,32.9,3.22,'darkglass'),(32.9,3.41,33.14,3.41,'lead'),(33.14,3.41,35.34,2.15,'lead'),(35.34,2.35,35.61,2.35,'slate'),(35.61,2.35,41.3,.13,'lead')]:
        layer(h,r,H,R,m)
    for a,b in zip(octa(35.61,2.35),octa(41.3,.13)):beam('Spire flashing',a,b,.039,'lead',6)
    for j in range(8):
        a=Face(x,y,pi*j/4)
        for u in (-1.15,-.38,.38,1.15):a.b(u,2.998,31.19,.127,.166,3.43,'lead')
        if detail:
            for k in range(12):a.b(0,2.986,29.68+k*.26,2.42,.12,.075,'slate')
    cyl('Lightning conductor',(x,y,42.13),.039,2.04,'iron',8,.017)
    sphere('Spire orb',(x,y,41.72),.213,'brass')
    for side in (-1,1):
        for x1,y1,a in ((9.52,-108.9,.75),(18.53,-100.64,.75),(24.72,-124.83,-.75)):
            instance('UCH | stack',(x+side*x1,y1,20.63),side*a)

def lodge(g,detail):
    group(S+'Entrance lodge • Gower')
    # Chamfered corners survive at the transition to the much lower bridge.
    p=g[863409202];p=p[:15]+p[21:];prism('Cruciform • link corridor',p,-.12,7.96,RED)
    shape=[(-4.50,-92.05),(-4.44,-85.06),(-3.46,-84.08),(3.64,-84.25),(4.61,-85.31),(4.47,-92.13)]
    prism('Gate lodge • piano nobile',shape,-.1,8.38,RED)
    for z,h,m in ((.68,.18,'soot'),(2.49,.17,'stone'),(2.94,.17,'stone'),(3.45,.2,'stone'),(4.1,.24,TERRA),(4.48,.11,TERRA),(5.78,.18,'stone'),(6.36,.18,'stone'),(6.96,.18,'stone'),(7.58,.17,'stone'),(7.97,.18,TERRA),(8.29,.17,TERRA)):
        prism('Rusticated lodge courses',[(x*1.02,-88+(y+88)*1.028) for x,y in shape],z,z+h,m)
    roof('Mansard • porters lodge',.03,-88.16,8.44,9.61,8.7,3.27,6.61,5.05,'slate',-.023)
    roof('Bridge roof',-.58,-98.67,8.02,7,14.95,1.56,.12,14.9,'slate',0,False)
    if detail:
        for j in (0,1,2,3,4):
            p1,p2=shape[j],shape[j+1]
            x,y=p1;u,v=p2;w=hypot(u-x,v-y)
            a=Face((x+u)/2,(y+v)/2,atan2(v-y,u-x))
            n=3 if j==2 else (1 if j in (1,3) else 4)
            if j in (1,3):continue
            for k in range(n):
                pos=(k-(n-1)*.5)*w/n
                a.inst('UCH | porters',pos,4.85,.17,(1 if n==3 else .76,1,1.05))
                if n==3 and k==1:continue
                a.inst('UCH | lodge arch',pos,.91,.17,(1 if n==3 else .83,1,1.01))
            for f in range(n+1):
                xx=(f-n/2)*w/n
                a.b(xx,.119,6.31,.205,.22,3.29,'stone')
                a.b(xx,.18,7.87,.34,.35,.14,TERRA)
            for k in range(21):
                a.b((k-10)*w/21,.227,8.19,.155,.325,.191,TERRA)
            for x1 in ((-3.13,3.13) if n==3 else (-2.64,-.88,.88,2.64)):
                a.b(x1,-.65,9.84,1.61,1.23,2.72,'lead')
                a.inst('UCH | porters',x1,8.62,.026,(.98,1,.94))
                a.b(x1,-.23,11.11,1.77,1.15,.127,'sash')
    a=Face(-.19,-84.1,-.023)
    a.gable(.14,.02,8.38,4.61,2.05)
    if detail:
        label('Date on pediment','MDCCCCV',a.p(.15,.30,8.99),.315,'stone',(pi/2,0,pi-.023))
        a.b(0,.204,1.78,2.23,.11,3.56,'door')
        a.fan(0,.27,3.2,1.19,1.05,'darkglass','soot')
        for k in (-1,0,1):a.b(k*.865,.325,1.96,.061,.081,2.81,'brass')
        for k in range(5):a.b(0,1.89-k*.293,.076*(k+1),3.16,.322,.152*(k+1),'granite')
        for f in (-1,1):
            X,Y,_=a.p(f*1.466,1.231,0)
            a.b(f*1.466,1.231,.72,.58,.57,1.44,TERRA)
            cyl('Granite column',(X,Y,2.81),.206,2.79,TERRA,20,.185)
            for z,r,h in ((1.453,.266,.139),(1.583,.238,.108),(4.013,.225,.128),(4.234,.292,.19)):
                cyl('Abacus',(X,Y,z),r,h,TERRA,20)
            a.b(f*1.466,1.231,4.96,.39,.404,.94,TERRA)
            sphere('Ball finial',(X,Y,5.58),.237,TERRA)
        a.b(0,.82,4.53,3.46,1.73,.52,TERRA)
        a.b(0,.82,4.87,3.64,1.79,.18,RED)
        label('Terracotta inscription','UNIVERSITY COLLEGE LONDON',a.p(0,1.707,4.572),.176,'stone',(pi/2,0,pi-.023))
        for k in range(17):
            t0,t1=pi*k/17,pi*(k+1)/17
            q=[a.p(r*cos(t),v,3.023+r*sin(t)) for v in (1.09,1.482) for t,r in [(t0,1.185),(t0,1.44),(t1,1.44),(t1,1.185)]]
            mesh('Porch voussoir',q,[tuple(reversed(f)) for f in geo.CUBE],TERRA if k%2 else RED)
        for x in (-4.18,3.19):
            for y in (-94.5,-97.39,-100.1,-103.9):
                Face(x,y,pi/2 if x<0 else -pi/2).inst('UCH | lodge arch',0,4.39)
    group(S+'Terrace parapet and cast iron')
    for sign in (-1,1):
        a=Face(-.21,-84.115,-.023)
        length=26.2 if sign<0 else 22.65
        centre=sign*(4.1+length*.5)
        a.b(centre,-.498,1.55,length,.96,3.17,RED)
        for z,d,h in ((.28,1.017,.16),(2.07,1.04,.18),(2.28,1.1,.18),(3.19,1.12,.18)):a.b(centre,-.47,z,length+.19,d,h,TERRA)
        if detail:
            n=int(length/2.68)
            for k in range(n):
                xx=centre+((k+.5)/n-.5)*length
                a.b(xx,.04,2.734,2.02,.071,.543,'shadow')
                for u in (-.68,0,.68):
                    for v in (-1,1):a.bar(xx+u-.31,.113,2.746-.264*v,xx+u+.31,.113,2.746+.264*v,.045,TERRA)
                a.b(xx,.043,1.02,1.21,.099,1.64,'darkglass')
                for v in (-.52,0,.52):a.b(xx+v,.127,1.02,.064,.057,1.68,'sash')
            for j in range(19 if sign<0 else 18):
                a.inst('UCH | iron panel',sign*(2.87+j*1.8),0,.59)

def side_blocks(g,detail):
    group('06 West street / Rockefeller • University Street')
    p=g[40916732]
    prism('Medical school plinth',p,-.32,5.64,'stone')
    prism('Edwardian hospital range',p,5.64,19.85,RED)
    prism('Stone parapet',p,19.85,20.13,'trim')
    prism('Medical school flat roof',p,20.13,20.25,'lead')
    for i,j,n in ((11,12,7),(10,11,3),(7,10,3),(6,7,2),(4,5,2),(0,1,4)):
        x,y=p[i];u,v=p[j];a=Face((x+u)/2,(y+v)/2,atan2(v-y,u-x));w=hypot(u-x,v-y)
        for z,h,d,m in ((.53,.19,.3,'soot'),(5.57,.29,.48,'pale'),(5.86,.16,.38,'stone'),(15.09,.19,.43,'stone'),(15.38,.166,.65,'trim'),(19.77,.19,.35,'stone')):
            a.b(0,.06,z,w,d,h,m)
        if detail:
            for k in range(n):
                pos=(k-(n-1)*.5)*w/n
                for z in (1.49,6.61,9.66,12.52,16.24):
                    a.inst('UCH | Grant',pos,z,.076,(.99,1,.86 if z>8 else 1.17))
            for k in range(11):a.b(0,.031,.29+k*.46,w,.073,.041,'soot')
            if i==11:
                for k in range(4):
                    j=(k-1.5)*3.69
                    a.b(j,.149,10.46,.61,.61,9.05,'pale')
                    for z in (6.18,14.72):a.b(j,.196,z,.96,.74,.3,'trim')
                for k in range(10):
                    for s in (-1,1):a.b(s*(w*.5-.49),.05,6.29+k*.91,1.14,.29,.43,'pale')
                a.gable(0,.041,15.56,11.96,2.93,'stone')
                a.fan(0,.311,15.72,1.96,1.49,'glass','trim')
                for k in range(35):a.b((k-17)*.733,.29,14.95,.27,.51,.262,'trim')
    group('06 West street / Elizabeth Garrett Anderson Wing')
    p=g[37982218]
    prism('EGA • clinical block',p,-.3,23.37,'trim')
    prism('Service roof',p,23.37,23.51,'lead')
    for i,j in ((4,7),(8,10)):
        x,y=p[i];u,v=p[j];a=Face((x+u)/2,(y+v)/2,atan2(v-y,u-x));w=hypot(u-x,v-y)
        n=round(w/7.1)
        for k in range(n):
            pos=((k+.5)/n-.5)*w
            a.b(pos,.166,11.55,w/n-.61,.42,22.68,'darkglass','Curtain wall')
            if detail:
                for t in range(6):
                    z=t*3.68+2.21
                    a.b(pos,.405,z,w/n-.51,.18,1.18,'glass')
                    a.b(pos,.578,z-.71,w/n-.488,.391,.154,'trim')
                    for v in (-1,0,1):a.b(pos+v*.24*w/n,.49,z+.65,.055,.098,3.68,'lead')
                a.b(pos+w/n*.5,.43,11.93,.528,.975,23.81,'pale')
        a.b(0,.12,23.17,w+.41,1.35,.48,'lead')
    box('EGA • plant screen',(-74,-110,25.31),(28.5,28,3.7),'lead')
    box('EGA • plant roof',(-74,-110,27.25),(28.67,28.15,.21),'trim')

def build(draft=False):
    g={r['id']:r['xy'] for r in json.loads((ROOT/'02_GIS/campus_context.json').read_text())['polygons']}
    library();ward_block(g,not draft);stair(not draft);lodge(g,not draft);side_blocks(g,not draft)
