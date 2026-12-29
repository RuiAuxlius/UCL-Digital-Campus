"""Shared details, stationing and public-facing furniture. Distances in metres."""
from medical_lib import *
from campus_api import CAMERAS,AREAS,ROUTES
from theatre import drape
K='130 Bloomsbury Theatre / '
V=.707;G=1.795;S=G+.98;A=2.338;B=3.247;M=4.146;U=6.936;H=3.187;P=-2.363;X=-2.018
front=[(11.952,96.708,.091),(11.952,95.181,.091),(11.952,94.944,.205),(11.952,93.833,V),
       (11.864,93.326,V),(11.812,91.375,V),(11.698,89.936,V),(11.497,89.519,V+.147),
       (11.424,87.835,G),(11.306,87.764,G)]
stallspath=[(11.022,87.721,G),(10.726,86.292,G),(10.732,84.916,G),(10.762,83.037,G),(10.812,80.803,G),
            (10.849,77.972,G),(10.796,75.844,G),(10.713,75.465,G+.145),(10.493,73.741,S),(10.245,72.965,S),(10.112,70.283,S)]
def points(v):return [list(at(*p))for p in v]
def reframe(i,e,t,l):
    CAMERAS[i].update(eye=list(e),target=list(t),lens=l)
def staircase(x,y,a,z,Z,w,d,count,rails=(),m='weCarpet',edge='weBrass',n='Public stair',r='weBrass',base=None):
    f=Face(x,y,a);rise=(Z-z)/count;length=d*count
    for j in range(count):
        h=z+(j+1)*rise
        f.l(0,d*(j+.5),min(h-max(.195,abs(rise)+.045),base if base!=None else h),h,w,d+.001,m,n)
        f.b(0,d*j+.044,h+.002,w-.013,.042,.004,edge,'Contrast nosing')
        f.b(0,d*j-.002,h-.013,w-.018,.004,.026,edge,'Turned nosing')
        f.b(0,d*j+.077,h+.001,w-.012,.009,.002,'weWear','Grip strip')
    for u in rails:
        for j in sorted(set((0,count-1,*range(3,count-1,4)))):
            t=d*(j+.53);h=z+rise*(j+1)
            f.rod((u,t,h-.065),(u,t,h+.901),.019,r,10)
            cyl('Foot rosette',f.p(u,t,h+.012),.058,.024,r,16)
        for h,k in [(.914,.025),(.451,.014)]:
            f.rod((u,d*.5,z+rise+h),(u,length-.5*d,Z+h),k,r,13)
            for t,g,s in [(d*.5,z+rise+h,-1),(length-.5*d,Z+h,1)]:
                f.rod((u,t,g),(u,t+s*.173,g),k,r,12)
                for i in range(8):
                    pts=[(u,t+s*(.173+.084*sin(j*pi/8)),g-.084*(1-cos(j*pi/8)))for j in (i,i+1)]
                    f.rod(*pts,k,r,10)
                f.rod((u,t+s*.173,g-.168),(u,t,g-.168),k,r,12)
def slats(f,w,z,Z,t=0,pitch=.069,m='weWalnut',wood='weCedar',width=.042):
    f.l(0,t-.037,z,Z,w,.062,'weNearBlack','Black shadow felt')
    n=max(1,round(w/pitch))
    for j in range(n):
        f.l(w*((j+.5)/n-.5),t+.009,z,Z,width,.074,wood if j%7 in (0,4,5) else m,'Hardwood slat')
def cornice(f,w,z,t=.09):
    f.b(0,t,z,w,.065,.053,'weWalnut','Trim')
    f.b(0,t+.03,z+.024,w,.021,.011,'weGlow','Cove')
def overhead(x,y,z,r=.083):
    cyl('Black recess',(x,y,z),r,.026,'weNearBlack',12)
    cyl('Downlight',(x,y,z-.016),r*.783,.012,'weDay',12)
def egress(f,z,t=.125,c='←'):
    f.b(0,t,z,.341,.035,.138,'weGreen','Exit sign')
    tone(f,c+'   EXIT',0,t+.019,z,.062,'weTiffany')
def flyer(f,z,num,w=.647,h=.913,t=.047):
    # Original abstract playbills. No photographic textures or performances implied.
    g=f.offset(0,t)
    g.b(0,0,z,w,.041,h,'weNearBlack','Framed poster')
    g.b(0,.022,z,w-.046,.011,h-.046,'weCream','Mount')
    style=[('THE TEMPEST','weIndigo','weBlue','weGolden'),('ORPHEUS','weApricot','weRed','weCream'),
           ('MACBETH','weCharcoal','weRose','weCream'),('NOCTURNE','weFog','weIndigo','weLime'),
           ('MADE IN UCL','weGreen','weApricot','weCream'),('TWELFTH NIGHT','weBurgundy','weRose','weApricot'),
           ('ENSEMBLE','weLime','weNearBlack','weRed'),('ECHOES','weCharcoal','weMint','weBlue')]
    headline,bg,c,d=style[num%len(style)];q=w*.763
    g.b(0,.03,z,q,.009,h*.794,bg,'Playbill')
    if num%3==0:
        boss(g,.08*q,.038,z+h*.078,q*.25,.004,d,21)
        for j in range(16):
            x=(j/16-.465)*q
            g.b(x,.041,z+h*(-.123+.042*cos(j*.7)),q*.048,.005,.172*h,c,'Illustration')
    elif num%3==1:
        for j in range(8):
            v=j*tau/8
            boss(g,q*.154*sin(v),.038+j*.001,z+h*.018+q*.147*cos(v),q*.136,.004,c,16)
        boss(g,0,.049,z+h*.018,q*.172,.003,d,20)
    else:
        for j in range(8):
            x=q*(j-3.5)/8
            g.poly([(x-q*.048,z-h*.18),(x+q*.031,z-h*.135),(x+q*.031,z+h*(.072+.022*j))],.035,.038,d if j==4 else c)
    ink='weNearBlack' if bg in ('weLime','weApricot','weFog') else 'weCream'
    tone(g,headline,0,.039,z+h*.283,q*1.385/len(headline),ink)
    tone(g,'BLOOMSBURY',0,.039,z-h*.281,q*.088,ink)
    for j in range(3):g.b(0,.037,z-h*(.328+j*.012),q*(.538+.083*(j%2)),.004,h*.004,ink,'Credits')
def barstool(x,y,z,h=.739,m='weCharcoal'):
    cyl('Seat pad',(x,y,z+h-.036),.186,.072,m,20,.192)
    cyl('Bentwood',(x,y,z+h-.082),.184,.024,'weWear',18)
    for i in range(3):
        a=(i+.13)*tau/3
        beam('Splayed leg',(x+.226*cos(a),y+.226*sin(a),z),(x+.125*cos(a),y+.125*sin(a),z+h-.053),.022,'weNearBlack',8)
    geo.torus('Footrest',(x,y,z+.263),.186,.012,'weBronze',18,5)
def cup(f,u,t,z,h=.102):
    cyl('Ceramic',f.p(u,t,z+.5*h),h*.317,h,'weCream',16,h*.438)
    cyl('Coffee',f.p(u,t,z+h),h*.378,.002,'weUmber',16)
    ring(f,u+h*.434,t,z+h*.539,h*.235,h*.051,'weCream',12)
def roundtable(x,y,z,h=.71,r=.368):
    cyl('Table',(x,y,z+h-.017),r,.034,'weAlder',24)
    cyl('Stem',(x,y,z+h*.5),.043,h-.036,'weCharcoal',12)
    cyl('Base',(x,y,z+.022),r*.647,.045,'weWear',18,r*.572)
def bottles(f,u,t,z,w,n=14,j=0):
    rng=Random(j)
    for i in range(n):
        x=u+w*((i+.5)/n-.5);h=rng.uniform(.236,.317);m=rng.choice(['weGreen','weGreen','weUmber','weTeak','weMint','weGlass'])
        for q,r,b,sz,k in [(.327,.036,.036,.654,m),(.721,.036,.014,.134,m),(.885,.014,.014,.212,m),(.992,.017,.017,.083,'weGolden'),(.356,.0368,.0368,.338,'weCream')]:
            cyl('Bottle',f.p(x,t,z+h*q),r,h*sz,k,8,b)
        f.b(x,t+.035,z+h*.391,.024,.004,.012,m,'Label')
def cove(f,w,z,Z,t=0):
    f.l(0,t-.057,z,Z,w,.088,'weCream','Luminous reveal')
    for i in (-1,1):f.l(i*(w/2-.023),t,z,Z,.047,.075,'weTeak','Trim')
    f.l(0,t-.029,z,Z,w-.083,.043,'wePink','Rosy sign')
def vertical(f,title,z,height,t=.038):
    delta=height/len(title)
    for j,ch in enumerate(title):
        if ch!=' ':tone(f,ch,0,t,z+delta*((len(title)-1)/2-j),delta*1.032,'weDay')
