"""Gower Street shared details. Frontage coordinates u right, t outwards, z above survey datum."""
from pathlib import Path
import json
from math import *
from random import Random
import geo
from geo import box,cyl,beam,mesh,group,label,prism,instance,prototype,sphere
from wings import Face

ROOT=Path(__file__).resolve().parents[2]
WAYS={w['id']:w for w in json.loads((ROOT/'19_Campus/geo/ways.json').read_text()) if w.get('building')}
ZONE='43 Gower Street'
DOLL=ZONE+' / 82 • Waterstones / '
def line(a,b):
    x,y=a;u,v=b
    return Face((x+u)/2,(y+v)/2,atan2(v-y,u-x)),hypot(v-y,u-x)
def text(f,s,u,t,z,h,mat='inkwhite',name='Signwriting',extrude=.002):
    geo.label(name,s,f.p(u,t,z),h,mat,(pi/2,0,f.a),extrude=extrude,bevel=min(.00042,extrude*.2))
def repeat(f,key,u=0,t=0,z=0,scale=1,a=0):
    instance('Gower • '+key,f.p(u,t,z),f.a+a,scale)
def arch(f,x,t,z,r,rise,w,d,m='trim',n=14,stone=False):
    """A real voussoir ring or continuous casing around an elliptical opening."""
    def pt(a,dr):return (x+cos(a)*(r+dr),z+sin(a)*(rise+dr))
    if not stone:
        a=[pi*i/n for i in range(n+1)]
        f.poly([pt(i,w) for i in a]+[pt(i,0) for i in a[::-1]],t-d,t,m,'Arch moulding')
    else:
        for j in range(n):
            a=pi*j/n+.002;b=pi*(j+1)/n-.002
            f.poly([pt(a,0),pt(b,0),pt(b,w),pt(a,w)],t-d,t+.003*(j%2),m,'Arch voussoirs')
def roundtop(f,x,t,z,r,h,d,m,n=14):
    f.poly([(x+cos(pi*i/n)*r,z+sin(pi*i/n)*h) for i in range(n+1)],t-d,t,m,'Fanlight')
def boss(f,u,t,z,r,d,mat,n=9):
    beam('Turned boss',f.p(u,t-d,z),f.p(u,t,z),r,mat,n)
def ring(f,u,t,z,r,th,mat,n=9):
    for j in range(n):
        a=tau*j/n;b=a+tau/n
        f.rod((u+r*cos(a),t,z+r*sin(a)),(u+r*cos(b),t,z+r*sin(b)),th,mat,4)
def streetname(f,name,code,u,z,t=.075,w=1.42):
    f.b(u,t,z,w,.039,.436,'iron','Cast street plate',.006)
    f.b(u,t+.023,z,w-.031,.016,.397,'sash','Enamel',.004)
    text(f,'LONDON BOROUGH OF CAMDEN',u,t+.035,z+.124,.053,'iron')
    text(f,name,u-.05,t+.035,z-.003,min(.171,w/(len(name)*.68)),'black')
    text(f,code,u+w/2-.129,t+.035,z-.133,.074,'signalRed')
def lamp(f,x,t,z):
    """A wall-mounted lantern with a pitched hood and collar."""
    f.b(x,t,z+.21,.095,.075,.35,'iron','Backplate')
    f.rod((x,t,z+.36),(x,t+.235,z+.36),.019)
    t+=.235
    for h,r,b,m in [(0,.085,.141,'opalWarm'),(-.143,.053,.098,'iron'),(.154,.163,.038,'iron'),(.246,.029,.01,'brass')]:
        cyl('Gas lantern',f.p(x,t,z+h),r,.241 if h==0 else .079 if h==.154 else .05,m,4,b)
    for i,j in [(1,0),(-1,0),(0,1),(0,-1)]:
        f.rod((x+i*.086,t+j*.086,z-.13),(x+i*.145,t+j*.145,z+.13),.01,'iron',4)
def hopper(f,z,bottom=.12,t=.08,mat='iron',h=.315):
    """Cast iron rainwater head, ears, sockets and downpipe."""
    cyl('Hopper',f.p(0,t,z),.113,h,mat,8,.211)
    cyl('Hopper lip',f.p(0,t,z+h*.45),.239,.058,'lead',8,.225)
    cyl('Downpipe',f.p(0,t,(z+bottom)/2),.069,z-bottom,mat,10)
    for k in range(max(1,ceil((z-bottom)/2.21))):
        a=z-.38-k*2.21
        if a<bottom:continue
        cyl('Collar',f.p(0,t,a),.087,.087,mat,8)
        f.b(0,t-.066,a,.287,.049,.051,'lead','Fixing')
    f.rod((0,t,bottom),(0,t+.12,bottom-.11),.073,mat,8)
def sign_letters(f,u,t,z,h):
    """Hand-drawn, separate slab serif capitals on the fascia. No embedded fonts."""
    widths={'W':1.28,'A':.88,'T':.79,'E':.736,'R':.827,'S':.685,'O':.935,'N':.9}
    word='WATERSTONES'
    def letter(g,c):
        def shape(path):
            g.poly([(x*h,z+y*h) for x,y in path],t,t+.012,'inkwhite','Cut serif')
        def bar(x,y,X,Y,w):
            a=atan2(Y-y,X-x);dx=-sin(a)*w*.5;dy=cos(a)*w*.5
            shape([(x+dx,y+dy),(x-dx,y-dy),(X-dx,Y-dy),(X+dx,Y+dy)])
        def curve(cx,cy,r,b,a0,a1,k=.096):
            def pt(i,dr):a=a0+(a1-a0)*i/16;return (cx+(r-k*dr)*cos(a),cy+(b-.057*dr)*sin(a))
            shape([pt(i,0) for i in range(17)]+[pt(i,1) for i in range(16,-1,-1)])
        def terminal(x,y):bar(x-.138,y,x+.138,y,.049)
        if c=='O':curve(.465,.5,.461,.52,0,tau,.133)
        if c=='W':
            for x in (.105,.583):
                bar(x,.983,x+.313,0,.137);bar(x+.32,0,x+.611,1,.061);terminal(x,.987)
            terminal(1.17,.987)
        if c=='A':
            bar(.072,.013,.424,1,.067);bar(.424,1,.774,.024,.13);bar(.199,.36,.661,.36,.058)
            for x in (.09,.752):terminal(x,.022)
        if c=='T':
            bar(.394,.977,.394,.028,.133);terminal(.394,.024);bar(.025,.969,.766,.969,.073)
            for x in (.05,.739):bar(x,.981,x,.805,.052)
        if c in 'ER':
            bar(.129,0,.129,1,.131);terminal(.129,.023);terminal(.129,.978)
            if c=='E':
                for y,X in ((.035,.67),(.509,.54),(.971,.66)):
                    bar(.123,y,X,y,.07)
                    a=.14 if y<.5 else -.14
                    bar(X,y,X+.032,y+a,.055)
                bar(.54,.52,.54,.626,.055)
            else:
                bar(.12,.973,.394,.973,.055);curve(.377,.731,.322,.269,-pi/2,pi/2,.125)
                bar(.12,.492,.414,.492,.052);bar(.385,.477,.714,.012,.136);terminal(.703,.02)
        if c=='N':
            for x in (.118,.78):
                bar(x,.015,x,.985,.063);terminal(x,.979);terminal(x,.024)
            bar(.116,.974,.779,.02,.129)
        if c=='S':
            curve(.339,.749,.298,.273,.38,4.79,.112);curve(.339,.255,.322,.278,pi+.375,tau+pi/2,.105)
            bar(.307,.54,.405,.471,.102)
    u-=h*(sum(widths[c] for c in word)+.098*(len(word)-1))/2
    for c in word:
        letter(f.offset(u),c)
        u+=h*(widths[c]+.098)
