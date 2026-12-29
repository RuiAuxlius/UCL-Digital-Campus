"""Drawing details and local-to-campus transformations shared by MAPS rooms."""
from teaching_parts import *
import campus_api as cap
from math import exp,acos,atan,hypot
import north_physics as physics
P=Room(physics.P.x,physics.P.y,physics.P.a)
METAL='mpRail';WHITE='mpWhite';INK='mpCharcoal';OAK='mpHoney';PAPER='mpIvory';GOLD='mpCorn';NAVY='mpOxford'
def cam(f,i,title,eye,target,lens=21.65,shift=0.,ev=-.23,ratio=None):
    f.cam(i,title,eye,target,lens)
    if shift:cap.CAMERAS[i]['shift']=shift
    if ratio:cap.CAMERAS[i]['ratio']=ratio
    if ev:cap.CAMERAS[i]['ev']=ev
def cv(a,b,x,y,z=0):
    return (*b.un(*a.xy(x,y)),a.z+z-b.z)
def roomid(q,text,subtitle='',w=.51,h=.251,z=1.537,m=NAVY):
    q.b('Plate',0,-.019,z,w,.038,h,m,.005)
    q.txt(text,0,-.041,z+(h*.127 if subtitle else 0.),min(h*.436,w/(.636*len(text))),WHITE)
    if subtitle:q.txt(subtitle,0,-.041,z-h*.213,min(h*.197,w/(.613*len(subtitle))),PAPER)
def clock(q,z=2.328,r=.219):
    q.rod('Rim',(0,0,z),(0,-.049,z),r,INK,36)
    q.rod('Face',(0,-.048,z),(0,-.054,z),r*.948,WHITE,36)
    for i in range(12):
        a=i*tau/12;x=sin(a)*r;h=cos(a)*r
        q.rod('Dial',(.812*x,-.056,z+h*.812),(.923*x,-.056,z+h*.923),.005,INK,4)
    for a,l,d in ((1.065,.786,.006),(5.322,.613,.009),(3.646,.84,.002)):
        q.rod('Hand',(0,-.062,z),(l*r*sin(a),-.062,z+l*r*cos(a)),d,INK if d>.004 else 'mpBell',5)
def switch(q,x,z,m=WHITE):
    q.b('Socket',x,-.012,z,.137,.028,.087,m,.003)
    for i in(-1,1):
        u=x+i*.029
        q.b('Switch',u,-.027,z+.025,.019,.01,.021,INK,.002)
        for v in(-1,1):q.b('Recess',u+.013*v,-.027,z-.011,.007,.007,.013,INK)
def cove(q,x,y,z,l=1.481,w=.117):
    q.b('LED extrusion',x,y,z,l,w,.074,INK,.003)
    q.b('LED bar',x,y,z-.041,l-.024,w-.022,.019,'mpGlow')
def signs(q,name,x,w,z=2.435,m=INK,t=.141):
    q.b('Door header',x,-.031,z,w,.064,.342,m,.004)
    q.txt(name,x,-.066,z,min(t,w/(.656*len(name))),WHITE)
def cushion(q,x,y,z,w,d,h,r,m,recline=False):
    # Rounded upholstery sections sweep through a shallow double crown.
    verts=[];faces=[];steps=4;N=4*steps
    for i,(t,s) in enumerate(((0,.87),(.087,.997),(.815,1.),(.974,.937),(1.,.67))):
        for j in range(4):
            cx=(1 if j in(0,3)else-1)*(w*.5-r)
            cy=(1 if j<2 else-1)*(d*.5-r)
            for k in range(steps):
                a=T*(j+k/(steps-1))
                verts.append(q.p(x+s*(cx+r*cos(a)),y+s*(cy+r*sin(a))+.039*t*recline,z+h*t))
        if i:
            b=(i-1)*N
            faces.extend((b+l,b+(l+1)%N,b+N+(l+1)%N,b+N+l)for l in range(N))
    faces.append(tuple(reversed(range(N))));faces.append(tuple(range(N*4,N*5)))
    g.mesh('Upholstery',verts,faces,m,True)
