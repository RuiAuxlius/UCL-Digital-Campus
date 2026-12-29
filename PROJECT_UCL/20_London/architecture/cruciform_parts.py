"""Shared construction library. East façade looks out toward +Y."""
from medical_lib import *
from cruciform_detail import G,F,C,I
from campus_api import ROUTES,CAMERAS,AREAS
from gower_shared import lamp as lantern
H=pi/2
D='85 Waterhouse / '
A=Face(-.178,-84.108,pi-.023)
def jamb(f,w,z,Z,t,d,m,n='Casing'):
    for s in (-1,1):f.l(s*(w+.069)*.5,t,z,Z,.071,d,m,n)
    f.b(0,t,Z+.035,w+.144,d,.072,m,n)
def row(f,d,t,z,Z,w=1.24,h=2.171,opening=(),th=.22,m='wallIvory'):
    """Through openings. w and h can be overridden separately for each bay."""
    panel(f,d,z,Z,[(x,w,z,z+h) if isinstance(x,(float,int)) else x for x in opening],th,t,m)
def curve(f,t,z,r,H_,width,d,m,steps=19):
    arch(f,0,t,z,r,H_,width,d,m,steps)
def dressed(f,t,z,r,h,b,d,m='cuCookie',alt='cuIvory',steps=15):
    for i in range(steps):
        a=pi*i/steps+.003;q=pi*(i+1)/steps-.003
        f.poly([((r+j)*cos(k),z+(h+j)*sin(k)) for k,j in ((a,0),(q,0),(q,b),(a,b))],t-d,t+.004*(i%2),alt if i%2 else m,'Dressed arch')
def round_opening(f,z,r,h,Z,t,d,m='wallIvory',n=18):
    """Fill the wall vertically between the crown of the arch and a straight lintel."""
    f.poly([(-r,Z),(r,Z)]+[(r*cos(i*pi/n),z+h*sin(i*pi/n))for i in range(n+1)],t-d,t,m,'Arch soffit')
def band(f,t,z,w,d,h,m='cuCookie'):
    f.b(0,t,z,w,d,h,m,'Terracotta course')
def ucl(f,x,t,z,w,title,h=.32,col='cuInk',cap=''):
    f.b(x,t,z,w,.022,h,col,'Building plaque')
    f.b(x,t+.014,z-.461*h,w,.014,.076*h,'cuBlue','Ribbon')
    tone(f,title,x-.067*w,t+.017,z+.077*h,min(h*.432,.99*w/max(3,len(title))),'inkwhite')
    tone(f,'UCL',x+w*.387,t+.022,z-.217*h,h*.258,'inkwhite')
    if cap:tone(f,cap,x-.084*w,t+.023,z-.222*h,h*.182,'cuSnow')
def mark(f,p,q):
    return [fxy(f,x,t,z)for x,t,z in p]+q
def step(f,z,Z,w,d,n,m='stoneWindow',edge='cuSilt'):
    for j in range(n):
        v=z+(j+1)*(Z-z)/n
        f.l(0,-d*(j+.5),z-.027,v,w,d+.002,m,'Step')
        f.b(0,-d*j-.013,v-.019,w+.004,.037,.039,edge,'Nosing',.002)
def half(f,x,t,z,h,m,w=.331):
    f.b(x,t,z,w,.02,h,m,'Paper')
    for j in range(9):
        y=z+h*(.361-j*.09)
        f.b(x,t+.014,y,w*(.589+.044*(j%4)),.013,h*(.076 if not j else .011),'cuWhite' if False else'cuMist','Text')
def dressing(f,u,t,z,r=.071):
    cyl('Lamp trim',f.p(u,t,z),r+.016,.039,'cuSilver',12)
    cyl('Disc',f.p(u,t,z-.023),r,.013,'opalFlax',13)
def spot(f,u,t,z,w,d,b,size=.251):
    dressing(f,u,t,z,size)
    area('Indirect pool',f.p(u,t,z-.093),b,w,d,color=(1,.91,.798))
def matte(f,u,t,z,w,h,b=.043):
    relief(f,u,t,z,w,h,'oakCoffee',b,b*1.489)
    f.b(u,t,z,w-.043,.017,h-.062,'cuHoney','Board')
def old(x,y,d,w=0):
    return Face(x,y,d).offset(w)

