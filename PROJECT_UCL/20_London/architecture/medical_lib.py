from eng_lib import *
ZONE='58 Medical Sciences / '
HALL=3.766
FIRST=8.495
Q=Face(94.974,-6.59,-pi/2)
EYE=1.635
def at(x,y,z=.017):return (x,y,z+EYE)
def fxy(f,u,t,z=.017):return at(*f.p(u,t,z))
def panel(f,w,z,Z,openings,d=.304,t=-.152,m='stockArlesey',n='Return wall'):
    """Real openings, no clipping planes. Each record is u, width, bottom and top."""
    a=-w/2
    for u,b,h,H in sorted(openings):
        left=u-b/2;right=u+b/2
        f.l((left+a)/2,t,z,Z,left-a,d,m,n)
        f.l(u,t,z,max(z,h),b,d,m,n)
        f.l(u,t,min(Z,H),Z,b,d,m,n)
        a=right
    f.l((w/2+a)/2,t,z,Z,w/2-a,d,m,n)
def grid(f,w,h,z,t=.092,nx=2,ny=2,frame='sash',glass='windowGrey',r=.067,sp=.048,wt=.073,inside=0):
    if glass:f.b(0,t-.026,z,w-.021,.021,h-.018,glass,'Glazing')
    relief(f,0,t,z,w,h,frame,r,wt,'Sash')
    for i in range(1,nx):
        x=w*(i/nx-.5);f.b(x,t+.004,z,sp,wt*.907,h-r*1.6,frame,'Mullion')
    for j in range(1,ny):
        y=h*(j/ny-.5);f.b(0,t+.003,z+y,w-1.75*r,.786*wt,sp,frame,'Rail')
    if inside:
        for j in range(nx):
            for a in range(1,inside):
                f.b(w*((j+a/inside)/nx-.5),t,z,.015,.023,h-.023,frame,'Glazing bar')
def reveal(f,w,h,z,t=.092,stone='stoneWindow',th=.064,lintel=False):
    for s in (-1,1):f.b(s*(w/2+th/2),t,z,th,.173,h,stone,'Recessed reveal')
    f.b(0,t+.024,z-h/2-.062,w+.227,.251,.124,stone,'Sill',.004)
    if lintel:f.b(0,t+.017,z+h/2+.094,w+.252,.246,.188,stone,'Lintel')
def barfan(f,r,h,z,t=.118,n=4,m='sash',g='windowGrey',s=.063):
    roundtop(f,0,t-.054,z,r,h,.018,g,18)
    arch(f,0,t+.017,z,r-.042,h-.043,s,.092,m,21)
    for j in range(1,n):
        x=r*(2*j/n-1);d=h*sqrt(1-(x/r)**2)
        f.l(x,t,z,z+d,.049,.072,m,'Arched light')
def balustrade(a,b,z,Z,h=.914,rail='ironInk',r=.029,bal=.012,pitch=.14):
    f,w=line(a,b);m=max(1,round(w/pitch))
    for j in range(m+1):
        u=w*(j/m-.5);v=z+(Z-z)*j/m
        f.rod((u,0,v-.149),(u,0,v+h),bal if j not in (0,m) else .029,rail,6)
    f.rod((-w/2,0,z+h),(w/2,0,Z+h),r,rail,9)
    f.rod((-w/2,0,z+.128),(w/2,0,Z+.128),r*.661,rail,6)
def patina(f,u,z,t=.15,w=.488,s=0):
    f.b(u,t,z,w,.027,.192,'iron','Air brick')
    for j in range(5):
        f.b(u,t+.018,z+(j-2)*.034,w-.024,.009,.009,'ironInk','Grate')
    for i in (-1,0,1):f.b(u+i*w*.267,t+.023,z,.011,.013,.182,'ironInk','Grate')
def walllight(f,u,t,z):
    f.b(u,t,z,.08,.113,.131,'iron','Bracket')
    cyl('Chrome sleeve',f.p(u,t+.07,z),.068,.211,'brushedMetal',10)
    for j in (-1,1):cyl('Diffuser',f.p(u,t+.07,z+j*.108),.061,.009,'opalWarm',10)
def slope(x,X,y,Y,z,Z,m='paving'):
    mesh('Ramp',[(i,j,k+d)for d in (-.161,0.)for i,j,k in ((x,y,z),(X,y,Z),(X,Y,Z),(x,Y,z))],geo.CUBE,m)
def plaque(f,u,t,z,w,h,s,sz=.096,m='ironInk',ink='inkwhite',sub=''):
    f.b(u,t,z,w,.021,h,m,'Enamel plaque',.003)
    tone(f,s,u,t+.012,z+.036*bool(sub),sz,ink)
    if sub:tone(f,sub,u,t+.012,z-.063,sz*.641,ink)
def brassrail(f,w,t,h,z):
    for x in (-w/2,w/2):
        f.rod((x,t,z),(x,t,h),.051,'oakEspresso',9)
        sphere('Finial',f.p(x,t,h+.07),(.069,.069,.073),'oakEspresso',9,5)
    for i in range(1,round(w/.128)):
        x=(i/round(w/.128)-.5)*w
        f.rod((x,t,z),(x,t,h),.013,'iron',6)
    f.b(0,t,h,w+.043,.073,.076,'oakEspresso','Polished rail',.007)
    f.b(0,t,z+.085,w,.039,.025,'iron','Base rail')
def skydeck(name,id,z,h,m):
    p=WAYS[id]['xy']
    prism(name,p,z,h,m)
    prism('Roofing felt',p,h+.01,h+.06,'lead')
    for a,b in zip(p,p[1:]+p[:1]):
        f,d=line(a,b)
        if d>.096:f.b(0,0,h+.148,d,.161,.195,'stoneWindow','Coping')
def plaque_board(f,u,t,z,w=.622,h=.894):
    f.b(u,t,z,w,.021,h,'msCard','Noticeboard')
    for j in range(3):
        f.b(u+.002,t+.019,z+h*(.401-j*.061),w*.741,.008,.012,'inkwhite','Heading')
    for i in range(12):
        f.b(u+.051,t+.024,z+h*(.195-i*.046),w*.563,.009,.007,'gIvory','Notice')
        f.b(u-w*.341,t+.024,z+h*(.195-i*.046),w*.081,.009,.021,['msRose','gSun','msMarine'][i//4],'Floor colour')
    tone(f,'UCL',u+w*.31,t+.024,z-h*.412,w*.106,'inkwhite')
def bell(f,u,t,z,r=.162):
    sphere('Milk glass',f.p(u,t,z),(r,r,r*.78),'opalWarm',14,8)
    cyl('Cap',f.p(u,t,z+.054),r*.995,.067,'brushedMetal',14)
    for a in (0,2.094,4.188):f.rod((u+.863*r*cos(a),t+.863*r*sin(a),z+.085),(u,t,z+.478),.005,'lead',5)

