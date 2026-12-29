"""Local setting-out measured from east face of 1–19. +u faces Gower, +v goes into the building."""
from eng_lib import *
F=Face(232.531,-193.959,atan2(54.518,2.644))
Z='53 Torrington Place / '
H=.829
B=H-24*.1655
def pt(u,v,z):return F.p(u,-v,z)
def q(u,v=0,a=0):return F.offset(u,-v,a)
def kit(n):return prototype('TP · '+n)
def put(n,x,y,z=0,a=0,scale=(1,1,1)):instance('TP · '+n,(x,y,z),a,scale)
def snap(f,n,u,t,z,scale=(1,1,1)):put(n,*f.p(u,t,z),f.a,scale)
def pin(n,u,v,z,a=0,scale=(1,1,1)):put(n,*pt(u,v,z),F.a+a,scale)
def item(n,u,v,z,w,d,h,m,b=0,a=0):box(n,pt(u,v,z),(w,d,h),m,F.a+a,b)
def slab(u,U,v,V,z,Z,m,n='Slab',b=0):
    if U>u and V>v and Z>z:item(n,(u+U)/2,(v+V)/2,(z+Z)/2,U-u,V-v,Z-z,m,b)
def rod(a,b,r,m='brushedMetal',n=8,d=None):beam('Section',pt(*a),pt(*b),r,m,n,d)
def view(i,n,p,t,l=24):camera(i,n,pt(*p),pt(*t),l)
def walk(n,p):route(n,[pt(*v) for v in p])
def light(n,u,v,z,w=46,a=1.1,d=1.1,c=(1,.89,.73)):area(n,pt(u,v,z),w,a,d,color=c)
def tiled(u,U,v,V,z,m='tpIvoryStone',s=.796):
    slab(u,U,v,V,z-.235,z-.021,'granite','Continuous bed')
    nx=max(1,round((U-u)/s));ny=max(1,round((V-v)/s))
    a=(U-u)/nx;b=(V-v)/ny
    for i in range(nx):
        for j in range(ny):
            item('Floor tile',u+(i+.5)*a,v+(j+.5)*b,z-.011,a-.0027,b-.0027,.022,m,.0006)
def wainscot(f,w,z,h,side='tpGold',d=.044):
    """Opens an angular groove across the timber battens as in the B17 photographs."""
    f.b(0,0,z+h/2,w,.021,h,'tpBark','Acoustic lining')
    r=Random(203);N=round(w/.083);s=w/N
    for k in range(N):
        x=k*s-w/2+s/2
        a=((x+12.36)/2.56)%2;v=(.062+.881*abs(1-a))*h
        m=r.choice((side,side,side,side,'tpWheat'))
        f.l(x,.018+d*.5,z,z+v-.023,s-.018,d,m,'Split acoustic strip')
        f.l(x,.014+d*.42,z+v+.023,z+h,s-.018,d*.85,m,'Split acoustic strip')
def post(f,u,t,z,h=1,r=.018,m='brushedMetal'):
    f.rod((u,t,z),(u,t,z+h),r,m,8)
    f.rod((u,t,z),(u,t,z+.042),r*1.77,m,10)
def steps(u,U,v,s,n,z,h,m='step',b='brushedMetal'):
    for i in range(n):
        slab(u,U,v+i*s,v+(i+1)*s+.012,z-.06,z+(i+1)*h,m,'Tread')
        slab(u,U,v+i*s+.027,v+i*s+.084,z+(i+1)*h,z+(i+1)*h+.004,b,'Nosing')
def rail(x,v,z,V,Z,h=.944,m='brushedMetal',n=3):
    for i in range(n+1):post(F,x,-v-(V-v)*i/n,z+(Z-z)*i/n,h,.022,m)
    for a in (.266,.473,.685,h):rod((x,v,z+a),(x,V,Z+a),.016 if a<h else .028,m)
def panes(f,x,t,z,w,h,n=4,m='tpHaze',frame='tpSilver',r=.047):
    f.b(x,t,z,w,.036,h,m,'Glass')
    for i in range(n+1):f.b(x-w/2+i*w/n,t+.033,z,r,.077,h,frame,'Mullion')
    for a in (.5,-.5,.295):f.b(x,t+.032,z+a*h,w+r,.067,r,frame,'Transom')
