"""Reusable components for the UCL Engineering quadrant."""
from gower_shared import *
from campus_api import camera,area,route
ZONE='48 UCL Engineering / '
G=.028;U=3.988
def kit(n):return prototype('Eng · '+n)
def put(n,x,y,z=0,a=0,scale=(1,1,1)):
    instance('Eng · '+n,(x,y,z),a,scale)
def snap(f,n,u,t,z,scale=(1,1,1)):
    put(n,*f.p(u,t,z),f.a,scale)
def block(n,x,X,y,Y,z,Z,mat,bev=0):
    if X>x and Y>y and Z>z:box(n,((x+X)/2,(y+Y)/2,(z+Z)/2),(X-x,Y-y,Z-z),mat,0,bev)
def tiles(x,X,y,Y,z,m='terrazzo',w=.78):
    # Shallow joints above a solid load-bearing slab.
    block('Slab',x,X,y,Y,z-.156,z-.019,'granite')
    nx=max(1,round((X-x)/w));ny=max(1,round((Y-y)/w))
    a=(X-x)/nx;b=(Y-y)/ny
    for i in range(nx):
        for j in range(ny):
            box('Porcelain tile',(x+(i+.5)*a,y+(j+.5)*b,z-.011),(a-.003,b-.003,.022),m,bevel=.0008)
def barrel(f,u,t,z,w,h,mat='brushedMetal'):
    for s in (-1,1):f.rod((u,t,z+s*h*.43),(u,t+w,z+s*h*.43),.013,mat,7)
    f.rod((u,t+w,z-h/2),(u,t+w,z+h/2),.016,mat,9)
def glazed(f,w,h,z,opened=False,m='brushedMetal',double=True):
    for s in (-1,1):f.l(s*(w/2+.044),0,z,z+h+.079,.088,.132,m,'Door outer')
    f.b(0,0,z+h+.042,w,.132,.084,m,'Door head')
    for s in ((-1,1) if double else (-1,)):
        d=w/2 if double else w
        q=f.offset(s*w/2,0,s*pi/2 if opened else 0)
        # Opposite hinge directions. Both leaves are swept away from the opening.
        u=-s*d/2
        q.b(u,0,z+h*.5,d-.067,.016,h-.074,'clearPane','Laminated glass')
        for a in (.028,d-.028):q.b(-s*a,0,z+h*.5,.055,.063,h,m,'Door stile',.003)
        for v,r in ((.072,.144),(h-.031,.062)):q.b(u,0,z+v,d-.08,.062,r,m,'Door rail')
        for i in range(5):q.b(-s*(.119+i*(d-.238)/4),.014,z+1.378,.062,.004,.045,'sash','Ceramic dot')
        for v in (-1,1):barrel(q,-s*(d-.119),v*.032,z+1.053,v*.077,.654)
def monitor(f,u,t,z,d=.58):
    f.b(u,t,z+.021,d*.46,.164,.026,'engRubber','Display base',.006)
    f.b(u,t,z+.178,.057,.05,.323,'engRubber','Display stem')
    f.b(u,t+.041,z+.346,d,.046,d*.62,'engRubber','Computer display',.006)
    f.b(u,t+.067,z+.346,d*.951,.009,d*.554,'screenBlue','Desktop')
    for i in range(6):f.b(u-.074,t+.074,z+.425-i*.031,.192+.062*(i%3),.004,.008,'opalGlow','Notation')
    f.b(u,t+.263,z+.017,.365,.137,.02,'engRubber','Keyboard',.004)
    for i in range(5):f.b(u,t+.217+i*.022,z+.03,.319,.007,.007,'lead','Keys')
    sphere('Mouse',f.p(u+.245,t+.238,z+.018),(.03,.048,.017),'engRubber',8,4)
def sinklamp(x,y,z,r=.097):
    cyl('Downlight trim',(x,y,z),r,.018,'brushedMetal',14)
    cyl('Diffuser',(x,y,z-.012),r*.79,.009,'opalGlow',14)
def cleanwall(f,w,z,h,m='wallIvory'):
    f.b(0,0,z+h/2,w,.125,h,m,'Partition')
    f.b(0,.071,z+.052,w,.021,.104,'engSlate','Skirting')
def cabinet(f,u,t,z,w,h,d=.57,m='wallIvory',top='oakLight',rows=2):
    f.b(u,t,z+.054,w-.063,d-.08,.105,'engSlate','Toe recess')
    f.b(u,t,z+.048+h/2,w,d,h-.106,'oakMid','Cabinet',.005)
    for j in range(rows):
        H=(h-.119)/rows
        f.b(u,t+d*.5,z+.11+H*(j+.5),w-.013,.022,H-.012,m,'Drawer',.004)
        f.b(u,t+d*.5+.018,z+.058+H*(j+1),.097,.032,.027,'brushedMetal','Inset handle',.003)
    f.b(u,t,z+h+.002,w+.009,d+.029,.032,top,'Worktop',.005)
def tone(f,s,x,t,z,h,m='engSlate'):
    text(f,s,x,t,z,h,m)
def relief(f,x,t,z,w,h,mat,bar=.057,depth=.074,n='Frame'):
    for a in (-1,1):
        f.b(x+a*(w-bar)/2,t,z,bar,depth,h,mat,n)
        f.b(x,t,z+a*(h-bar)/2,w-2*bar,depth,bar,mat,n)
def plant(x,y,z,w,d,h):
    box('Air handling plant',(x,y,z+h/2),(w,d,h),'aluminiumPewter')
    for side in (-1,1):
        for j in range(int(h/.14)):
            box('Louvre',(x,y+side*d/2,z+.116+j*.14),(w-.051,.134,.053),'steel')
        for a in (-1,1):
            box('Plant frame',(x+side*w/2,y+a*d/2,z+h/2),(.107,.111,h+.031),'brushedMetal')
    for dx in (-.244,.244):
        r=min(w*.22,d*.41)
        cyl('Fan deck',(x+w*dx,y,z+h+.113),r,.219,'lead',16)
        cyl('Fan shadow',(x+w*dx,y,z+h+.227),r*.939,.018,'iron',16)
        for j in range(7):
            a=j*tau/7;box('Rotor',(x+w*dx+r*.5*cos(a),y+r*.5*sin(a),z+h+.248),(r*.771,r*.178,.035),'steel',a+.402)
        cyl('Axle',(x+w*dx,y,z+h+.252),r*.231,.102,'steel',10)
