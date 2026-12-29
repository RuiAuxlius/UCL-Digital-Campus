"""PROJECT UCL • Main Q ranges. Metres, Z up, Wilkins foreground column line y=0.
See ../01_Research/wings.md for the building history, plan sources and uncertainties.
Volumes, stepped profiles and sash inserts are independent, editable mesh groups.
"""
from math import sin, cos, pi, atan2, sqrt, hypot, radians
from random import Random
import geo
from geo import box, beam, cyl, mesh, group, label, sphere, torus

HALF=12.0
WALL_Y=6.59
SILL=5.445
DRAFT=False
R=Random(1826)

class Face:
    """Local u increases to the right as viewed from the courtyard. t faces the viewer."""
    def __init__(self,x,y,a=0):
        self.x=x; self.y=y; self.a=a; self.c=cos(a); self.s=sin(a)
    def p(self,u,t,z):return (self.x+u*self.c+t*self.s,self.y+u*self.s-t*self.c,z)
    def b(self,u,t,z,w,d,h,m='stone',name='Masonry',bevel=0):
        if min(w,d,h)>0.0001:box(name,self.p(u,t,z),(w,d,h),m,rot=self.a,bevel=bevel)
    def l(self,u,t,bot,top,w,d,m='stone',name='Ashlar'):
        self.b(u,t,(bot+top)/2,w,d,top-bot,m,name)
    def rod(self,p,q,r,m='iron',n=6,r2=None):
        beam('Profile',self.p(*p),self.p(*q),r,m,n=n,r2=r2)
    def offset(self,u,t=0,a=0):
        x,y,_=self.p(u,t,0);return Face(x,y,self.a+a)
    def poly(self,path,t0,t1,m='stone',name='Arch stone'):
        # Profile is drawn CCW in the elevation. Reverse if needed to keep outward normals.
        n=len(path);path=list(path)
        if sum(path[i-1][0]*path[i][1]-path[i][0]*path[i-1][1] for i in range(n))<0:path.reverse()
        verts=[self.p(u,t,z) for t in (t0,t1) for u,z in path]
        faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]
        faces+=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
        mesh(name,verts,faces,m)

def hipped(f,w,d,z,rise,hip=None,m='slate'):
    hip=min(hip or d*.4,w/2-.05)
    v=[f.p(u,t,h) for (u,t,h) in ((-w/2,0,z),(w/2,0,z),(w/2,-d,z),(-w/2,-d,z),(-w/2+hip,-d/2,z+rise),(w/2-hip,-d/2,z+rise))]
    mesh('Hipped roof',v,[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4),(3,2,1,0)],m)
    if DRAFT:return
    for a,b in ((0,4),(1,5),(2,5),(3,4),(4,5)):beam('Rolled ridge',v[a],v[b],.067,'lead',8)
    if m=='slate':
        # Courses run parallel to the eaves. Every exposed slate is a tilted plane above
        # the waterproof layer. Hips are clipped to the convergence of the two slopes.
        for j in range(4):
            a,b=v[j],v[(j+1)%4]
            r1,r2=[(v[4],v[5]),(v[5],v[5]),(v[5],v[4]),(v[4],v[4])][j]
            nx=round(hypot(b[0]-a[0],b[1]-a[1])/.432)
            count=max(4,round(((d/2 if j%2==0 else hip)**2+rise*rise)**.5/.314))
            verts=[];faces=[]
            for i in range(count):
                k=i/count;p=(i+1)/count
                def pt(t,u,off):
                    return tuple((a[h]*(1-u)+b[h]*u)*(1-t)+(r1[h]*(1-u)+r2[h]*u)*t+(off if h==2 else 0) for h in range(3))
                length=hypot(b[0]-a[0],b[1]-a[1])*(1-k)+hypot(r1[0]-r2[0],r1[1]-r2[1])*k
                cols=max(1,round(length/.46));dt=.008/max(1,length)
                for q in range(cols):
                    a0=0 if q==0 else (q+.34*(i%2))/cols+dt
                    a1=1 if q==cols-1 else (q+1+.34*(i%2))/cols-dt
                    mid=len(verts);top=.018+.004*sin(i+13*q)
                    verts.extend((pt(k,a0,top),pt(k,a1,top),pt(p,a1,.002)))
                    if i==count-1 and r1==r2:
                        faces.append((mid,mid+1,mid+2))
                    else:
                        verts.append(pt(p,a0,.002));faces.append((mid,mid+1,mid+2,mid+3))
            mesh('Overlapping slate courses',verts,faces,'slate')
    if w>10:
        n=int((w-hip*2)/1.18)
        for i in range(1,n):
            u=(w-hip*2)*(i/n-.5)
            for t in (0,-d):f.rod((u,t,z+.01),(u,-d/2,z+rise+.01),.015,'lead',5)

def wall(f,w,d,top=13.15,m='stone'):
    # The envelope is set 37cm back to receive a full-depth window reveal.
    f.b(0,-d/2,top/2-.123,w-.168,d-.68,top+.198,m,'Structural core')
    for side in (-1,1):f.b(side*(w/2-.085),-d/2,top/2-.112,.173,d-.58,top+.186,m,'Return')
    f.b(0,-d/2,top+.01,w+.05,d-.42,.11,'lead','Lead deck')

def masses():
    for side in (-1,1):
        north=side<0; title='North' if north else 'South'
        group('03 Wilkins / '+title+' Cloister')
        x=-50.85 if north else 51.85
        a,b=sorted((side*HALF,x))
        f=Face((a+b)/2,WALL_Y); depth=16.55 if north else 17.22
        wall(f,b-a,depth,13.73)
        hipped(f.offset(0,-1.15),b-a-1.7,depth-2.3,13.72,1.22)
        if DRAFT: draft_elevation(f,b-a,11,'cloister')
        else: cloister(f,b-a,depth,north)
        group('03 Wilkins / '+title+' Junction')
        inn,out=(49.2,67.65) if north else (47.82,67.7)
        yy=6.6 if north else 4.18; dep=23.65-yy
        j=Face(side*(inn+out)/2,yy)
        wall(j,out-inn,dep,13.54,'stone')
        j.b(0,-dep/2,13.95,out-inn-3,dep-3,.84,'lead','Plant room')
        jt=Face(-55.4 if north else 55.1,28.56 if north else 27.76,pi)
        wall(jt,12.32 if north else 14.6,5.62 if north else 4.32,15.68,'brick')
        if not DRAFT:junction(j,jt,side,inn,out,yy,dep)
        group('04 Quadrangle / '+title+' Wing')
        front=-50.84 if north else 51.88
        ya=-48.82 if north else -48.22; yb=6.62 if north else 4.33
        cy=-20.77 if north else -20.66
        f=Face(front,cy,-side*pi/2)
        lo,hi=sorted(((ya-cy)*(-side),(yb-cy)*(-side)))
        depth=15.24 if north else 15.42
        fc=f.offset((hi+lo)/2)
        wall(fc,hi-lo,depth,13.12)
        wall(f.offset(0,1.20),20.13,2,14.2)
        rc=f.p(0,.72,0)
        cyl('Half rotunda • engaged colonnade',(rc[0],rc[1],7.03),4.116,14.15,'stone',n=48)
        cyl('Rotunda parapet',(rc[0],rc[1],14.23),4.92,.37,'trim',n=48)
        hipped(fc.offset(0,-.76),hi-lo-1.3,depth-1.42,13.12,1.66)
        if north:
            # Slade's studios occupy the irregular, wider plot behind the side range.
            pts=[(-79.64,-49),(-65.2,-49),(-65.2,-4.1),(-73.7,-4.1)]
            prism('Slade studios',pts,-.15,13.26,'brick')
            hipped(Face(-65.86,-26.48,pi/2),43.7,7.81,13.2,2.18,1.2,'lead')
        if DRAFT:
            for aa,bb in ((lo,-10.08),(10.08,hi)):draft_elevation(f.offset((aa+bb)/2),bb-aa,5,'side')
        else:side_range(f,lo,hi,depth,north)
        group('05 Gower / '+('North-West Wing' if north else 'Chadwick Building'))
        wi,xi,xe,gy,sy=(11.70,19.35,80.63,-48.77,-65.37) if north else (10.79,18.39,76.06,-48.20,-65.26)
        mid=side*(xi+xe)/2
        g=Face(mid,gy,pi); w=xe-xi
        wall(g,w,gy-sy,13.18)
        hipped(g.offset(0,-1.25),w-.95,gy-sy-2.5,13.17,1.55)
        xx=side*(wi+xi)/2
        for yy in (-50.95,-62.59):
            t=Face(xx,yy-3.94)
            wall(t,xi-wi,7.88,16.40)
            hipped(t.offset(0,-.68),xi-wi-1.36,6.52,16.4,.78)
        bridge=Face(xx,-58.85)
        wall(bridge,xi-wi-1.17,4.2,15.84)
        if DRAFT:
            # The draft also carries the pavilion elevation so its returns are explicit.
            for q in (-62.59,-50.95):
                draft_elevation(Face(side*wi,q,-side*pi/2),7.84,1,'tower')
                draft_elevation(Face(xx,q-3.94 if q< -54 else q+3.94,0 if q< -54 else pi),xi-wi,1,'tower')
            qx=side*(xi+abs(front))/2
            draft_elevation(Face(qx,gy,pi),abs(front)-xi,10,'street')
            draft_elevation(Face(mid,sy),w,round(w/3.45),'street')
        else:gower(side,wi,xi,xe,gy,sy,abs(front),north)
    group('06 Main Library / Donaldson range')
    rear=Face(0,55.4,pi)
    wall(rear,24.0,31.76,12.84,'brick')
    wall(rear.offset(0,-.3),14.05,31.2,17.10,'brick')
    hipped(rear.offset(0,-.85),13.25,30.3,17.08,1.06,2.5,'lead')
    if not DRAFT:library()

def prism(name,pts,z0,z1,m):
    n=len(pts)
    v=[(x,y,z) for z in (z0,z1) for x,y in pts]
    faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    mesh(name,v,faces,m)

def draft_elevation(f,w,n,kind):
    for z,h,d in ((.42,.4,.23),(5.32,.29,.38),(12.89,.49,.55)):
        f.b(0,-.13,z,w,d+.62,h,'trim')
    for i in range(n):
        u=(i-(n-1)/2)*w/n
        for z,h in ((2.87,2.22),(7.99,3.0)):
            f.b(u,-.27,z,1.35,.27,h,'darkglass')
        f.b(u+w/n*.46,-.11,8.74,.48,.6,6.44,'trim')

def build(draft=False):
    global DRAFT
    DRAFT=draft; R.seed(1826)
    masses()

# ---- Vocabulary of the Grecian ranges --------------------------------------------------

def profile(f,x,w,rows):
    """Stacked fasciae and shadow throats, with an indicated outer projection."""
    for z,h,t,m in rows:f.b(x,(t-.39)*.5,z,w,t+.39,h,m,'Cornice')
PLINTH=((.21,.42,.065,'granite'),(.49,.16,.10,'step'),(.61,.085,.06,'trim'))
STRING=((4.74,.08,.05,'trim'),(4.84,.075,.105,'stone'),(5.05,.345,.085,'stone'),
        (5.24,.08,.16,'pale'),(5.32,.079,.27,'soot'),(5.411,.119,.32,'trim'),
        (5.52,.10,.17,'pale'),(5.65,.16,.091,'stone'))
SILL_BAND=((6.285,.13,.082,'stone'),(6.39,.085,.16,'trim'),(6.45,.034,.11,'soot'))
CROWN=((11.69,.14,.19,'stone'),(11.80,.065,.25,'trim'),(11.887,.114,.29,'pale'),
       (12.04,.195,.18,'stone'),(12.185,.076,.225,'trim'),(12.319,.20,.18,'stone'),
       (12.49,.13,.238,'trim'),(12.57,.045,.38,'soot'),(12.777,.133,.405,'stone'),
       (12.88,.076,.48,'pale'),(12.957,.068,.51,'soot'),(13.042,.132,.55,'trim'),
       (13.123,.037,.54,'lead'))

def circle(f,u,t,z,r,thick,mat='iron',n=12,sides=4):
    """Ring in the local facade plane with a low-poly rectangular rolled section."""
    verts=[];faces=[]
    for i in range(n):
        a=2*pi*i/n
        for j in range(sides):
            b=2*pi*j/sides
            d=r+thick*cos(b)
            verts.append(f.p(u+d*cos(a),t+thick*sin(b),z+d*sin(a)))
    for i in range(n):
        for j in range(sides):
            k=i*sides+j; l=((i+1)%n)*sides+j
            faces.append((k,l,((i+1)%n)*sides+(j+1)%sides,i*sides+(j+1)%sides))
    mesh('Cast annulus',verts,faces,mat,smooth=True)

def sash(f,u,base,w,h,style='plain',t=0,lit=None,economy=False,rows=None):
    """Recess return, timber frame, meeting rail, glazing bars, weathering fillets."""
    g=f.offset(u,t)
    y=base+h/2; top=base+h
    appearance=lit or R.choices(('glass','darkglass','glow'),weights=(60,28,12))[0]
    g.b(0,-.234,y,w+.024,.067,h+.025,'shadow','Back reveal')
    g.b(0,-.183,y,w,.035,h,appearance,'Glass')
    frame=.064 if h>=1.8 else .05
    for sign in (-1,1):
        g.b(sign*(w/2-frame/2),-.116,y,frame,.13,h,'sash','Box sash')
        g.b(0,-.117,y+sign*(h-frame)/2,w,.13,frame,'sash','Box sash')
    rows=rows or (2 if h<1.8 else (4 if h<2.83 else 5))
    for i in range(1,rows):
        split=i==(rows+1)//2
        g.b(0,-.097 if split else -.133,base+h*i/rows,w,.068 if split else .03,.063 if split else .023,'sash','Meeting rail')
    for i in (-1,1):g.b(i*w/6,-.133,y,.024,.034,h,'sash','Glazing bar')
    if R.random()<.21 and h>2.2:
        hh=R.uniform(.11,.49)*h
        g.b(0,-.154,top-hh/2,w-.06,.016,hh,R.choice(('granite','mortar','lead')),'Interior blind')
        g.b(0,-.135,top-hh,w-.065,.024,.032,'lead','Blind weight')
    if economy:
        g.b(0,.03,base-.063,w+.28,.19,.129,'trim','Stone sill')
        g.b(0,.02,top+.10,w+.25,.17,.20,'trim','Lintel')
        return
    a=.147 if h>1.6 else .108
    for sign in (-1,1):
        x=sign*(w+a)*.5
        g.b(x,-.038,y,a,.24,h+.055,'trim','Architrave')
        g.b(x+sign*(a*.43),.072,y,.037,.062,h+.09,'pale','Fillet')
        g.b(x-sign*a*.32,.078,y,.026,.046,h+.05,'stone','Ovolo')
    g.b(0,-.025,base-.098,w+2*a+.065,.323,.195,'trim','Sill')
    g.b(0,.055,base-.023,w+2*a+.107,.31,.059,'pale','Sill lip')
    g.b(0,-.018,top+.071,w+2*a,.27,.15,'trim','Head')
    g.b(0,.061,top+.151,w+2*a+.10,.23,.052,'pale','Fillet')
    if style in ('console','pediment'):
        g.b(0,.052,top+.264,w+2*a+.032,.225,.18,'stone','Hood')
        for sign in (-1,1):
            x=sign*(w/2+.145)
            g.b(x,.122,top+.05,.124,.25,.39,'trim','Console')
            g.b(x,.18,top+.219,.179,.36,.18,'pale','Console lip')
            g.rod((x-.089,.287,top+.114),(x+.089,.287,top+.114),.077,'trim',10)
            g.rod((x-.066,.182,top-.103),(x+.066,.182,top-.103),.045,'trim',8)
        g.b(0,.156,top+.38,w+.611,.442,.125,'trim','Hood mould')
        g.b(0,.18,top+.47,w+.68,.493,.055,'pale','Hood drip')
        g.b(0,.182,top+.511,w+.672,.475,.024,'soot','Hood flashing')
        if style=='pediment':
            ht=top+.51;span=w*.5+.33
            g.poly([(-span,ht),(span,ht),(0,ht+.42)],-.02,.18,'stone')
            for s in (-1,1):
                g.poly([(0,ht+.395),(s*span,ht-.01),(s*(span+.09),ht+.082),(0,ht+.542)],.13,.39,'trim')
    elif style=='plain':
        g.b(0,.051,top+.224,w+2*a+.145,.322,.103,'trim','Lintel')
        g.b(0,.066,top+.287,w+2*a+.179,.368,.032,'soot','Lintel wash')

def door(f,u,width=1.72,base=.71,top=4.05,text=None,stairs=True):
    g=f.offset(u)
    y0=base;h=top-base-.735
    g.b(0,-.16,(top+y0)/2,width,.08,top-y0,'shadow','Entry reveal')
    for k in (-1,1):
        xx=k*width/4
        g.b(xx,-.066,y0+h/2,width*.49,.105,h,'door','Double door')
        for s in (.2,.57,.87):
            ht=h*(.245 if s>.8 else .30)
            g.b(xx,-.005,y0+h*s,width*.356,.045,ht,'wood','Panel bolection')
            g.b(xx,.018,y0+h*s,width*.315,.022,ht-.07,'door','Fielded panel')
        g.b(.086*k,.041,base+1.05,.071,.042,.30,'brass','Pull plate')
        g.rod((.086*k,.108,base+.966),(.086*k,.108,base+1.14),.022,'brass')
        g.b(k*(width/2+.10),-.008,(top+y0)/2,.214,.27,top-y0+.06,'trim','Entrance reveal')
        g.b(k*(width/2+.17),.129,(top+y0)/2,.049,.068,top-y0+.06,'pale','Stop')
        g.b(k*(width/2+.125),.15,top-.024,.20,.346,.475,'trim','Console')
        g.b(k*(width/2+.13),.189,top+.18,.22,.466,.177,'pale','Console lip')
    g.b(0,-.07,top-.344,width,.04,.683,'darkglass','Fanlight')
    for i in (-1.5,-.5,.5,1.5):g.b(width*i/5,-.013,top-.344,.035,.069,.69,'sash','Fanlight')
    g.b(0,-.01,top-.714,width,.14,.104,'sash','Transom')
    for z,w,t,hh,m in ((.09,.51,.15,.18,'trim'),(.22,.625,.22,.094,'stone'),(.329,.8,.4,.136,'trim'),(.428,.92,.471,.064,'pale'),(.48,.91,.475,.032,'lead')):
        g.b(0,t/2,top+z,width+w,t+.12,hh,m,'Console cornice')
    if stairs:
        for j in range(5):
            g.l(0,.88+j*.145,-.08,base*(5-j)/5,width+1.10,1.8+j*.29,'step','Porch treads')
    if text:
        g.b(width*.5+.83,.06,2.08,.92,.091,.38,'black','UCL plaque')
        label('Nameplate',text,g.p(width*.5+.83,.111,2.102),.081,'pale',rot=(pi/2,0,g.a))
        label('College','UCL',g.p(width*.5+1.11,.112,1.966),.079,'pale',rot=(pi/2,0,g.a))

def pilaster(f,x,w=.62):
    f.b(x,.053,8.784,w,.238,5.473,'stone','Pilaster')
    for z,hh,width,t,m in ((5.76,.212,1.28,.25,'trim'),(5.925,.126,1.16,.24,'pale'),
                            (6.016,.081,1.095,.205,'trim'),(11.352,.068,1.05,.23,'pale'),
                            (11.466,.166,1.12,.217,'trim'),(11.571,.045,1.22,.278,'pale'),
                            (11.65,.09,1.27,.302,'trim')):
        f.b(x,(t-.03)/2,z,w*width,t+.03,hh,m,'Anta capital')
    for j in range(5):
        u=x+(j-2)*w*.211
        f.poly([(u-.047,11.513),(u,11.383),(u+.047,11.513)],.21,.251,'pale','Anthemion')

def drain(f,u,top=12.45):
    f.rod((u,.23,.20),(u,.23,top),.055,'lead',8)
    f.rod((u,.23,.23),(u,.39,.11),.055,'lead',8)
    for z in (.37,2.18,4.42,6.57,9.12,11.50):
        f.b(u,.135,z,.14,.26,.063,'iron','Holder')
    f.b(u,.23,top-.1,.261,.22,.27,'lead','Hopper')
    f.b(u,.23,top+.014,.32,.27,.054,'iron','Leaf basket')

def course(f,w,z0,z1,x=0,front=0,mat='stone',split=False):
    if z1-z0<.002 or w<=.01:return
    if z0>=4.72 and z1-z0>.69 and mat=='stone':
        # Flush-jointed Portland ashlar. A recessed bed shadows the narrow joints; no
        # equally spaced engraved lines are applied over the dressed window surrounds.
        f.b(x,-.205,(z0+z1)/2,w-.002,.363,z1-z0,mat,'Joint backing')
        rows=max(1,round((z1-z0)/.61));dh=(z1-z0)/rows
        nt=max(1,round(w/1.23));bw=w/nt
        for j in range(rows):
            edges=[0]+[bw*(i+.37*(j%2)) for i in range(1,nt)]+[w]
            for i,(a,b) in enumerate(zip(edges,edges[1:])):
                t=front+.003*sin(f.x*1.371+f.y*7.111+x*3.747+3.94*j+i*2.173)
                f.b(x+(a+b-w)*.5,(t-.091)*.5,z0+dh*(j+.5),b-a-.0045,t+.091,dh-.0047,mat,'Jointed ashlar')
    else:
        f.b(x,(-.39+front)/2,(z0+z1)/2,w,.39+front,z1-z0,mat,'Masonry')

def field(f,w,kind='cloister',doorway=False,style='console',text=None):
    # Construct masonry around openings instead of painting the windows onto a plane.
    # Ground storey is horizontally channeled, with dark recessed arrises.
    gw=1.40 if not doorway else 1.73; gh=2.414
    s1,t1=1.445,3.859
    if doorway:s1,t1=.63,4.01
    for l in range(10):
        low=.60+l*.418; high=low+.405
        if high<=s1 or low>=t1:
            course(f,w-.005,low,high,front=R.uniform(-.003,.002))
        else:
            ww=(w-gw)/2
            for side in (-1,1):
                course(f,ww-.003,low,high,side*(w+gw)*.25,front=R.uniform(-.003,.002))
            if low<s1:course(f,gw,low,s1)
            if high>t1:course(f,gw,t1,high)
    if not doorway:sash(f,0,s1,gw,gh)
    else:door(f,0,gw,s1,t1,text)
    ww=1.40 if kind!='dorm' else 1.30
    base=6.5;top=9.464
    course(f,w,4.742,base)
    for k in (-1,1):course(f,(w-ww)/2,base,top,k*(w+ww)/4)
    sash(f,0,base,ww,top-base,style,rows=5)
    if kind=='street':
        course(f,w,top,10.415)
        for k in (-1,1):course(f,(w-1.27)/2,10.415,11.67,k*(w+1.27)/4)
        sash(f,0,10.415,1.27,1.252,'square')
        course(f,w,11.67,13.105)
    else: course(f,w,top,13.105)
    if kind=='cloister':
        # Three dark lights per bay with verdigris mullions and framed copper spacers.
        course(f,w,13.098,13.82,front=-.032,mat='lead')
        for j in (-1,0,1):
            u=j*w*.253
            f.b(u,.012,13.473,w*.225,.095,.48,'darkglass','Attic light')
            f.b(u-w*.119,.084,13.452,.079,.127,.60,'copper','Upright')
        f.b(w*.372,.084,13.452,.083,.128,.60,'copper','Upright')
        f.b(w*.5-.028,.089,13.44,.35,.163,.50,'copper','Spandrel')
        f.b(w*.5-.028,.189,13.44,.216,.055,.28,'lead','Spandrel inset')

def classical(f,w,n,kind,doors=(),text=None,drains=(),pilasters=True):
    pitch=w/n
    for i in range(n):
        u=(i-(n-1)*.5)*pitch
        field(f.offset(u),pitch,kind,i in doors,'pediment' if kind=='street' and i%4==1 else 'console',text if i in doors else None)
    profile(f,0,w,PLINTH+STRING+SILL_BAND+CROWN)
    if kind!='street' and pilasters:
        for i in range(n+1):
            u=(i-n*.5)*pitch
            if i in (0,n):u+=.302 if i==0 else -.302
            pilaster(f,u,.60)
    if kind=='cloister':
        profile(f,0,w,((13.791,.108,.247,'lead'),(13.865,.068,.261,'soot')))
    else:
        profile(f,0,w,((13.33,.41,.068,'stone'),(13.563,.095,.158,'soot')))
    count=max(1,round(w/.161))
    for i in range(count):f.b((i-(count-1)/2)*w/count,.241,12.666,.092,.215,.147,'trim','Dentil')
    count=max(1,round(w/1.18))
    for i in range(count):
        u=(i-(count-1)/2)*w/count
        if i%3!=1 and kind=='street':continue
        f.rod((u,.082,5.049),(u,.133,5.049),.095,'trim',10)
        circle(f,u,.137,5.049,.059,.012,'soot',10)
    for i in drains:drain(f,(i-n*.5)*pitch+.457)

def rail(f,x0,x1,t=1.93,h=1.06):
    """Quadrangle railings with a round boss, diagonal stays and stone piers."""
    w=x1-x0;n=max(1,round(w/1.076));bw=w/n;mid=(x0+x1)*.5
    f.b(mid,(t-.015)/2,.033,w,t+.05,.089,'shadow','Basement well grille')
    f.b(mid,t,.081,w,.364,.189,'granite','Parapet curb')
    for z in (.222,h-.126,h):f.b(mid,t,z,w,.046,.045,'iron','Keeper')
    for i in range(n+1):
        u=x0+i*bw
        if i%4==0 or i==n:
            f.b(u,t,.56,.328,.34,1.044,'stone','Gate pier')
            f.b(u,t,1.079,.42,.42,.112,'soot','Pier cap')
            f.b(u,t,1.145,.34,.34,.046,'trim','Pier cap')
        else:
            f.b(u,t,h*.54,.054,.061,h,'iron','Upright')
            f.b(u,t,h+.043,.078,.08,.061,'iron','Cap')
        if i==n:continue
        u+=bw*.5
        for q in (-1,1):
            f.rod((u-q*bw*.44,t,.222),(u+q*bw*.44,t,h-.132),.016,'iron',5)
        circle(f,u,t+.014,h*.536,.127,.022,'iron',12)
        f.rod((u,t-.031,h*.536),(u,t+.053,h*.536),.051,'brass',8)

def rear_windows(f,w,n,top=13.1,brick=True):
    mat='brick' if brick else 'stone'
    f.l(0,-.26,-.1,top,w,.32,mat,'Backing wall')
    for i in range(n):
        g=f.offset((i-(n-1)/2)*(w/n),.17)
        for z,h in ((1.34,2.20),(5.87,2.51),(9.51,2.15)):
            sash(g,0,z,1.23,h,economy=True)
        if i%5==1:drain(f,(i-(n-1)/2)*(w/n)+.981,top-.44)
    profile(f,0,w,((.37,.74,.065,'granite'),(4.92,.21,.052,'trim'),(top-.36,.23,.071,'trim'),(top-.08,.137,.14,'soot')))

def cloister(f,w,depth,north):
    outer=0 if north else 10
    classical(f,w,11,'cloister',doors=(outer,),drains=(3,7))
    # Well on either side of the entrance steps. Leave the portico and outer doors open.
    if north:rail(f,-w/2+4.15,w/2-4.21,2.05)
    else:rail(f,-w/2+4.21,w/2-4.15,2.05)
    back=f.offset(0,-depth,pi)
    back.b(0,-.202,6.831,w,.347,13.719,'brick','Stock-brick garden front')
    profile(back,0,w,((.27,.54,.055,'granite'),(4.91,.18,.136,'trim'),(12.96,.183,.146,'trim'),(13.68,.198,.14,'lead')))
    for i in range(11):
        g=back.offset((i-5)*w/11)
        arched_light(g,.57,3.16,.932,t=.141)
        sash(g,0,5.815,1.448,3.145,t=.208,economy=True)
        sash(g,0,10.278,1.395,1.664,t=.208,economy=True)
        if i in (1,5,9):drain(g,1.406,13.067)
    for k in (-1,1):
        rb=f.offset(k*w*.26,-depth*.63)
        rb.b(0,0,14.64,2.47,1.22,.76,'lead','Extract housing')
        rb.b(0,0,15.084,2.59,1.32,.15,'slate','Vent hood')
        for j in range(6):rb.b(0,.61,14.41+j*.095,2.21,.047,.039,'shadow','Grille')

def junction(f,back,side,inn,out,yy,dep):
    w=out-inn
    jwide=12.32 if side<0 else 14.60
    rear_windows(back,jwide,4,15.5,True)
    rear_windows(f.offset(side*w/2,-dep/2,side*pi/2),dep,5,13.49,True)
    for s in (-1,1):rear_windows(back.offset(s*jwide/2,-2.1,s*pi/2),4.2,1,15.5,True)
    # Set-back roof enclosures and secondary stacks at the junctions.
    for i in range(2):
        u=(2*i-1)*3.8
        back.b(u,-2.22,16.33,2.05,1.02,1.48,'brick','Stack')
        back.b(u,-2.22,17.12,2.21,1.14,.19,'trim','Stack cap')
        for k in (-1,0,1):
            cyl('Chimney pot',back.p(u+k*.57,-2.22,17.52),.19,.64,'brick',12,.158)

def engaged_column(g):
    u,v,_=g.p(0,.024,0)
    for z,h,r,r2,m in [(5.72,.18,.532,.514,'trim'),(5.878,.128,.493,.459,'stone'),
                       (5.995,.11,.46,.405,'pale'),(6.084,.066,.41,.397,'trim'),
                       (8.483,4.74,.372,.324,'stone'),(10.92,.123,.356,.358,'trim'),
                       (11.212,.479,.336,.49,'stone'),(11.492,.112,.491,.548,'trim')]:
        cyl('Engaged Corinthian',(u,v,z),r,h,m,24,r2)
    for z,r,sz in ((5.85,.474,.041),(6.061,.407,.034),(10.908,.343,.025)):
        torus('Torus',(u,v,z),r,sz,'trim',24,6)
    # Splayed leaves and split volutes with a small die above.
    for j in range(-3,4):
        a=j*.451
        p=g.offset(0,.024,a)
        for k in (0,1):
            x=.046*(1-2*k)
            p.rod((x,.341,10.966+k*.146),(x*1.64,.44+.062*k,11.198+k*.212),.061,'trim',5,.021)
            p.rod((x*1.64,.44+.062*k,11.198+k*.212),(x*1.87,.492+.061*k,11.135+k*.216),.038,'trim',5,.009)
    g.b(0,.052,11.59,1.076,.975,.121,'trim','Abacus')
    for s in (-1,1):
        circle(g,s*.364,.471,11.405,.095,.032,'pale',12)
        g.rod((s*.364,.445,11.405),(s*.364,.495,11.405),.062,'stone',10)

def side_range(f,lo,hi,depth,north):
    for aa,bb in ((lo,-10.035),(10.035,hi)):
        w=bb-aa;g=f.offset((aa+bb)/2)
        classical(g,w,5,'side',drains=(2,))
        rail(g,-w/2+.56,w/2-.37,1.84)
    for s in (-1,1):
        # Advance by a little over one metre either side of the bowed centre.
        g=f.offset(s*7.40,1.20)
        classical(g,5.36,1,'side')
        g.b(0,-.38,13.83,5.35,1.72,1.06,'stone','Lifted parapet')
        profile(g,0,5.44,((14.257,.141,.198,'pale'),(14.380,.122,.26,'soot')))
        g.b(s*2.606,-.562,7.003,.148,1.56,14.16,'stone','Return')
        for z,h,t,m in (*PLINTH,*STRING,*SILL_BAND,*CROWN):
            g.b(s*(2.63+t/2),-.50,z,t+.123,1.36,h,m,'Raking return')
        rail(g,-2.22,2.22,2.12)
    # Six engaged capitals articulate the five faceted chords of each half-round bay.
    arc=f.offset(0,.72); r=4.73; step=pi/5
    for j in range(-2,3):
        h=arc.offset(0,0,j*step).offset(0,r*cos(step/2))
        w=2*r*sin(step/2)
        field(h,w,'side',j==0,'console',('Slade School' if north else 'South Wing') if j==0 else None)
        h.b(0,-.18,13.84,w,.43,1.14,'stone','High parapet')
        if j:
            rail(h,-w*.48,w*.48,1.72)
        else:
            for sign in (-1,1):
                h.b(sign*1.48,1.302,.604,.137,2.62,.101,'trim','Cheek coping')
                h.rod((sign*1.40,.31,1.618),(sign*1.40,1.789,1.618),.042,'iron',8)
                h.rod((sign*1.40,1.789,1.618),(sign*1.40,3.021,1.027),.042,'iron',8)
                for t,bot in ((.33,.55),(1.43,.55),(2.172,.42),(2.97,.09)):
                    h.rod((sign*1.4,t,bot),(sign*1.4,t,1.62-max(0,t-1.78)*.48),.031,'iron',6)
    center=arc.p(0,0,0)
    for j in range(6):
        g=arc.offset(0,0,(j-2.5)*step).offset(0,r+.008)
        engaged_column(g)
    for z,h,t,m in (*PLINTH,*STRING,*CROWN,(14.108,.369,.072,'stone'),(14.392,.159,.173,'trim'),(14.478,.053,.20,'lead')):
        cyl('Rotunda band',(center[0],center[1],z),r+t,h,m,n=72)
    for j in range(89):
        b=arc.offset(0,0,(j-44)*pi/89)
        b.b(0,r+.25,12.664,.104,.22,.144,'trim','Dentil')
    width=hi-lo; cen=(lo+hi)*.5
    if north:
        # The Slade studios extend beyond the rear alignment of Lewis's original wing.
        # Oblique back follows the real, skewed plot boundary.
        a=(-79.64,-49.);b=(-73.7,-4.11)
        dx,dy=b[0]-a[0],b[1]-a[1]
        back=Face((a[0]+b[0])/2,(a[1]+b[1])/2,atan2(-dy,-dx))
        rear_windows(back,hypot(dx,dy),12,13.16)
        rear_windows(Face(-69.46,-4.07,pi),8.32,2,13.17)
        rear_windows(Face(-66.01,1.08,-pi/2),10.15,3,13.07)
        # North-lit roof lantern / studio strip.
        s=Face(-59.13,-21,pi/2)
        for j in range(4):
            x=-18.3+12.22*j
            s.b(x,0,14.38,11.44,5.03,1.18,'lead','Studio rooflight')
            for k in (-1,1):
                b1=s.p(x-5.57,k*2.39,14.789)
                b2=s.p(x+5.57,k*2.39,14.789)
                b3=s.p(x+5.57,0,16.16)
                b4=s.p(x-5.57,0,16.16)
                mesh('Studio glazing',[b1,b2,b3,b4],[(0,1,2,3) if k>0 else (3,2,1,0)],'glass')
                for p in range(13):
                    u=x-5.57+p*11.14/12
                    s.rod((u,k*2.411,14.816),(u,0,16.194),.032,'lead',6)
    else:
        rear_windows(f.offset(cen,-depth,pi),width,15,13.09,True)
        # South range retains a line of service stacks rather than Slade's studio roof.
        for i in range(4):
            u=lo+6.1+i*12.96
            f.b(u,-11.65,14.14,1.12,1.78,2.15,'brick','Chimney')
            f.b(u,-11.65,15.224,1.22,1.92,.152,'trim','Coping')
            for k in (-.55,0,.55):cyl('Clay pot',f.p(u,-11.65+k,15.61),.163,.655,'brick',n=10,r2=.129)

def arched_light(g,base,spring,r,t=.09,stone='trim',mat='darkglass',bars=True):
    arc=[(r*cos(i*pi/18),spring+r*sin(i*pi/18)) for i in range(19)]
    g.poly([(-r,base),(r,base)]+arc,t-.09,t-.037,mat,'Arched glazing')
    for j in range(13):
        a=(j+.013)*pi/13;b=(j+.987)*pi/13
        rr=r+.17
        g.poly([(r*cos(a),spring+r*sin(a)),(rr*cos(a),spring+rr*sin(a)),(rr*cos(b),spring+rr*sin(b)),(r*cos(b),spring+r*sin(b))],t-.06,t+.119,stone,'Voussoir')
    for s in (-1,1):g.b(s*(r+.079),t+.03,(spring+base)/2,.16,.18,spring-base,stone,'Jamb')
    g.b(0,t+.03,base-.093,2*r+.453,.254,.176,stone,'Sill')
    if bars:
        g.b(0,t+.006,spring,r*2,.072,.087,'sash','Transom')
        for i in range(-2,3):
            u=r*i/3;h=spring-base+sqrt(r*r-u*u)
            g.b(u,t+.003,base+h*.5,.032 if i!=0 else .076,.054,h,'sash','Glazing bar')
        for j in range(1,5):
            g.b(0,t+.009,base+(spring-base)*j/5,r*2,.054,.031,'sash','Glazing bar')

def tower(f,w):
    field(f,w,'tower',False,'console')
    for s in (-1,1):
        for j in (0,1):pilaster(f,s*(w*.5-.444-j*.78),.613)
    profile(f,0,w,PLINTH+STRING+SILL_BAND+CROWN)
    for i in range(round(w/.148)):
        f.b(-w/2+.076+i*.148,.256,12.651,.084,.207,.16,'trim','Dentil')
    f.b(0,.210,12.343,1.235,.09,.367,'darkglass','Vent')
    f.b(0,-.201,14.778,w,.331,3.311,'stone','Attic')
    sash(f,0,13.999,1.192,1.125,'square',t=.19)
    for k in (-1,1):
        for j in (0,1):f.b(k*(w/2-.37-.85*j),.023,14.814,.61,.17,2.723,'stone','Anta')
    profile(f,0,w,((13.37,.369,.07,'stone'),(13.599,.089,.114,'pale'),(15.962,.217,.095,'trim'),(16.114,.1,.218,'lead'),(16.279,.24,.051,'stone'),(16.423,.069,.091,'soot')))

def gower(side,wi,xi,xe,gy,sy,front,north):
    # 1980s pavilions, each with a glazed arched link set between two raised bays.
    tw=xi-wi;xx=side*(wi+xi)*.5
    for y in (-62.59,-50.95):
        a=Face(side*wi,y,-side*pi/2)
        tower(a,7.86)
        bx=Face(xx,y-3.94 if y< -54 else y+3.94,0 if y< -54 else pi)
        tower(bx,tw)
        # The exposed outside ends of the square pavilions rise above both wings.
        o=Face(side*xi,y,side*pi/2)
        o.b(0,-.043,14.79,7.84,.35,3.286,'stone','Attic return')
        profile(o,0,7.88,((13.36,.35,.1,'trim'),(16.38,.125,.155,'soot')))
        for z,sgn in ((-54.89,0),(-58.65,pi)):
            if (y< -54)!=(sgn==pi):continue
            p=Face(xx,z,sgn)
            p.b(0,-.1,14.79,tw,.246,3.31,'stone','Attic return')
            profile(p,0,tw,((13.33,.32,.093,'trim'),(16.389,.115,.112,'soot')))
    center=Face(side*(wi+.585),-56.749,-side*pi/2)
    center.b(0,-.15,8,3.93,.32,15.9,'stone','Coved link')
    arched_light(center,8.968,13.409,1.39,.142)
    sash(center,0,5.712,2.32,2.62,'square',t=.296)
    door(center,0,1.97,.145,4.06,stairs=False)
    profile(center,0,3.97,((4.93,.24,.092,'soot'),(5.077,.073,.21,'trim'),(15.776,.18,.124,'trim'),(15.899,.056,.156,'lead')))
    # Former west wings. The register counts the pavilion at the court end as a bay.
    inner=Face(side*(xi+front)/2,gy,pi)
    n=10
    classical(inner,front-xi,n,'side',doors=([1] if north else [8]),drains=(3,6))
    rail(inner,-(front-xi)/2+.11,-(front-xi)/2+((front-xi)*(.09 if north else .775)))
    rail(inner,-(front-xi)/2+((front-xi)*(.224 if north else .918)),(front-xi)/2-.11)
    street=Face(side*(xi+xe)/2,sy)
    width=xe-xi;n=round(width/3.3)
    classical(street,width,n,'street',doors=([2] if north else [n-3]),drains=(4,9,n-4),pilasters=False)
    for s in (-1,1):pilaster(street,s*(width*.5-.41),.73)
    # Return facade, and the short stretch of courtyard side visible beyond the side ranges.
    rr=Face(side*xe,(gy+sy)/2,side*pi/2)
    rear_windows(rr,gy-sy,5,13.2)
    tail=xe-(66.07 if north else 67.26)
    if not north and tail>1:
        rear_windows(Face(side*(xe-tail*.5),gy,pi),tail,3,13.1,True)
    for i in range(3):
        u=width*(i*.327-.326)
        street.b(u,-6.76,14.35,3.11,2.13,1.474,'lead','Air handling unit')
        for j in range(6):street.b(u,-5.663,14.022+j*.138,2.81,.122,.067,'shadow','Louvre')

def library():
    # Donaldson's lower arcade and the smaller, set-back upper reading-room range.
    for k in (-1,1):
        g=Face(k*12.0,39.43,k*pi/2)
        w=31.83;n=8; pitch=w/n
        g.b(0,-.241,6.38,w,.411,12.966,'brick','Library wall')
        profile(g,0,w,((.31,.62,.08,'granite'),(4.913,.267,.27,'trim'),(5.101,.124,.316,'pale'),(8.926,.132,.16,'trim'),(12.411,.221,.121,'stone'),(12.661,.27,.213,'trim'),(12.817,.081,.266,'lead')))
        up=g.offset(0,-4.99);up.b(0,-.151,14.92,31.28,.314,4.28,'brick','Attic arcade')
        profile(up,0,31.49,((16.83,.195,.102,'trim'),(16.987,.152,.179,'lead')))
        for i in range(n):
            u=(i-(n-1)*.5)*pitch
            arched_light(g.offset(u),5.711,8.94,1.378,.166)
            arched_light(up.offset(u),13.462,14.964,1.237,.185,mat='soot',bars=False)
            h=up.offset(u);r=1.082
            arc=[(r*cos(j*pi/12),14.978+r*sin(j*pi/12)) for j in range(13)]
            h.poly(arc,.166,.219,'darkglass','Lunette')
            sash(g,u,.87,2.143,3.41,'plain',t=.19)
            for j in (-1,1):
                x=u+j*(pitch*.5-.247)
                for z,r,ht,m in ((.566,.289,.464,'granite'),(.843,.257,.135,'trim'),(2.671,.191,3.551,'stone'),(4.461,.247,.183,'trim'),(4.636,.291,.15,'pale')):
                    cyl('Paired arcade',g.p(x,.333,z),r,ht,m,n=12)
            if i<n-1:
                x=u+pitch/2
                g.rod((x,.06,10.155),(x,.17,10.155),.375,'trim',18)
                circle(g,x,.193,10.155,.264,.043,'pale',16)
                g.rod((x,.15,10.155),(x,.256,10.155),.138,'stone',12)
        for j in (-1,1):drain(g,w*.42*j,12.378)
        rear_windows(Face(k*9.585,55.39,pi),4.96,1,12.581)
    r=Face(0,55.43,pi)
    r.b(0,-.184,8.516,14.05,.507,17.031,'brick','East gable')
    for u in (-4.336,0,4.336):
        arched_light(r.offset(u),5.711,8.94,1.396,.245)
        arched_light(r.offset(u),13.01,14.947,1.257,.242)
        sash(r,u,1.0,1.90,3.194,t=.327)
    profile(r,0,14.16,((.38,.74,.19,'granite'),(4.939,.295,.243,'trim'),(5.123,.114,.319,'pale'),(8.93,.132,.24,'trim'),(12.647,.165,.249,'trim'),(16.897,.134,.224,'pale'),(17.014,.136,.29,'lead')))
