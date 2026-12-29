"""Wilkins Building • gallery, theatre, library, rooms and passable connections.
All elevations relative to the portico forecourt. Build after the master and before compile_scene.
See Wilkins.md for model limits and public sources.
"""
import geo
from geo import box, cyl, beam, sphere, torus, group, label, mesh, prism
from math import sin,cos,pi,tau,atan2,hypot,sqrt
from random import Random
from campus_api import excavate, camera, area, route

PALETTE={'wDaylight':'dae7ee','wWine':'722f34','wCoral':'9a4544','wJade':'36594d','wBottle':'305544','wBookBlue':'34445b',
 'wBookRed':'743227','wBookTeal':'4c6d69','wBookRust':'a06446','wOldGold':'ba9359','wPaper':'e8dfc4',
 'wLeaf':'aab1a0','wBluestone':'45505b','wFresco':'babfae','wStoneBand':'424448','wLinen':'d9c9ac',
 'wStone':'d0bfa7','wPiano':'201f25','wIvory':'f3eee1','wCharcoal':'302d34','wWineLeather':'6b3832',
 'wViolet':'4e3b5d','wMauve':'8d7496','wSienna':'af694a','wTerracotta':'8d5143','wFog':'b0bbbf',
 'wPutty':'bea889','wVelvet':'45394a','wAqua':'58878e','wYellow':'d5a038','wDarkGreen':'233d39'}
EXCLUDE=set()
G=.704;F=5.445;D=6.565;B=1.214;Y=15.5;N=-50.85+38.85/22;T=39.43+2.5*31.83/8
TOP=5.123
S=51.85-39.85/22
P='20 Wilkins / '
C='03 Wilkins / '
O='02 Wilkins / 03 Octagon and library portal'
L='06 Main Library / Donaldson range'
R=Random(7712)
BOOK=['wBookBlue','wBookRust','wBookRed','wJade','wCoral','wBottle','wBookTeal','wOldGold','wStoneBand']
# Cut a return of each side range's light-well fence before the entrance
# stairs. Ends are on the existing 1.09 m rhythm, leaving the returns intact.
FENCES={'04 Quadrangle / North Wing':(-49.,1.87), '04 Quadrangle / South Wing':(50.04,1.61231)}
def omit(group,name,mat,center,size):
    x,y,z=center;w,d,h=size
    if group in FENCES:
        xx,stop=FENCES[group]
        if abs(x-xx)<.4 and stop-.065<=y<6.691 and z<1.295 and d<1.172:return True
    if group==O:
        if name in ['Octagon','Library door','Raised door stiles','Coffered door face','Handle','Handle fastener']:return True
        if name=='Ashlar' and mat in ('shadow','darkglass') and abs(x)<.1:return True
    if (group==C+'North Cloister' and abs(x-N)<.94 or group==C+'South Cloister' and abs(x-S)<.94) and y<7.08 and 1.15<z<3.3:
        if name in ('Entry reveal','Double door','Panel bolection','Fielded panel','Pull plate') or mat=='brass':return True
    if group==C+'South Cloister' and abs(x-31.925)<1.51 and 23.5<y<24.5 and .36<z<4.74 and w<3.24:return True
    if group==L:
        if name in ('Structural core','Return'):return True
        if abs(y-T)<1.5 and -12.7<x<-11.5 and .6<z<4.6 and d<3.8:return True
    return False

def prepare():
    # A district module can import Face before begin(). Route elevation profiles
    # through the same geometry filter as geo.box when that happens.
    import wings
    wings.mesh=geo.mesh
    for key,(x,stop) in FENCES.items():
        excavate(key,(x-.51,stop,-.124,x+.51,6.81,1.38))
    # Retain masonry backing at the glazing, with open apertures to existing outdoor paths.
    excavate(C+'North Cloister',(-50.59,6.965,G-.12,-11.92,22.76,TOP+.035))
    excavate(C+'South Cloister',(11.92,6.965,G-.12,47.40,23.431,TOP+.035))
    excavate(C+'North Junction',(-50.59,6.29,G-.12,-48.1,22.76,TOP+.035))
    for key in ['North Junction','North Cloister']:
        excavate(C+key,(N-.813,6.18,.61,N+.813,7.35,3.24))
    # The junction's older solid mass lies in front of the cloister in the 008 blockout.
    # Keep the original exterior treads and the ashlar jambs, opening their full return.
    excavate(C+'South Junction',(47.79,3.87,-.41,51.723,7.015,5.168))
    for key in ['South Junction','South Cloister']:
        excavate(C+key,(46.985,6.965,G-.12,51.54,15.133,TOP+.035))
        excavate(C+key,(S-.813,6.18,.61,S+.813,7.35,3.24))
    excavate(C+'South Cloister',(30.16,23.25,.67,32.52,24.32,3.68))
    excavate(L,(-12.65,T-1.04,.751,-11.25,T+1.04,4.027))
    excavate(L,(-5.92,24.35,12.7,5.92,54.8,13.01))
    # Avoid a residual strip of side-wall material at both ends of the internal crossing.
    for key,x0,x1 in (('North',-12.33,-11.7),('South',11.7,12.35)):
        excavate(C+key+' Cloister',(x0,12.77,.63,x1,18.28,4.97))
def slab(name,x1,x2,y1,y2,z1,z2,m='wallIvory',b=0):
    if min(x2-x1,y2-y1,z2-z1)>.0001:box(name,((x1+x2)/2,(y1+y2)/2,(z1+z2)/2),(x2-x1,y2-y1,z2-z1),m,bevel=b)
def linebox(n,a,b,z,h,d,mat,bev=0):
    x,y=a;u,v=b;box(n,((x+u)/2,(y+v)/2,z),(hypot(u-x,v-y),d,h),mat,atan2(v-y,u-x),bevel=bev)
class A:
    """Elevation centred on a wall. Local positive t points out of the wall towards viewer."""
    def __init__(self,x,y,a=0):self.x=x;self.y=y;self.a=a;self.c=cos(a);self.s=sin(a)
    def p(self,u,t,z):return (self.x+u*self.c+t*self.s,self.y+u*self.s-t*self.c,z)
    def b(self,n,u,t,z,w,d,h,m,b=0,tilt=0):
        if min(w,d,h)>.0001:box(n,self.p(u,t,z),(w,d,h),m,(0,tilt,self.a) if tilt else self.a,b)
    def r(self,n,a,b,r,m,k=8):beam(n,self.p(*a),self.p(*b),r,m,k)
    def at(self,u,t=0,a=0):return A(*self.p(u,t,0)[:2],self.a+a)
    def text(self,txt,u,t,z,sz,m='wIvory'):
        label('Lettering · '+txt[:24],txt,self.p(u,t,z),sz,m,(pi/2,0,self.a),extrude=.0015,bevel=.0003)
def sidewall(f,w,low,high,opening,lintel,m='wallIvory',thick=.24):
    for s in (-1,1):f.b('Load-bearing jamb',s*(w+opening)/4,0,(low+high)/2,(w-opening)/2,thick,high-low,m)
    f.b('Lintel',0,0,(high+lintel)/2,opening,thick,high-lintel,m)
def arch(f,r,sp,base,thick=.16,m='plasterWhite',depth=.15,front=.07,n=24,fill=None,rise=None):
    h=rise or r
    for k in (-1,1):
        f.b('Architrave',k*(r+thick/2),front,(base+sp)/2,thick,depth,sp-base,m)
        for q,wd,d in [(-.06,.048,.05),(.005,.065,.12),(.063,.025,.089)]:
            f.b('Impost',k*(r+thick/2),front+.012,sp+q,thick+wd,depth+.055,d,m)
    pts=[];faces=[]
    for i in range(n+1):
        a=i*pi/n
        for t,d in ((front-depth/2,0),(front-depth/2,thick),(front+depth/2,thick),(front+depth/2,0)):
            pts.append(f.p((r+d)*cos(a),t,sp+(h+d)*sin(a)))
        if i:
            for k in range(4):
                j=i*4;kk=(k+1)%4;faces.append((j-4+k,j-4+kk,j+kk,j+k))
    faces.extend([(0,3,2,1),(4*n,4*n+1,4*n+2,4*n+3)])
    mesh('Moulded archivolt',pts,faces,m)
    if fill:
        pts=[f.p(-r,front-depth/2+.006,base),f.p(r,front-depth/2+.006,base)]
        pts+=[f.p(r*cos(i*pi/n),front-depth/2+.006,sp+h*sin(i*pi/n)) for i in range(n+1)]
        mesh('Lunette',pts,[tuple(range(len(pts)))],fill)
def frame(f,width,z0,z1,m='oakMid',t=.055):
    for i in (-1,1):f.b('Door lining',i*(width/2+.047),t,(z0+z1)/2,.094,.11,z1-z0,m,.006)
    f.b('Lining head',0,t,z1+.046,width+.18,.114,.094,m,.006)
def sign(f,title,z,w=3.0,m='wCharcoal',txt=.144):
    f.b('Interpretive panel',0,.055,z,w,.044,.363,m,.007)
    f.b('Bronze rule',0,.081,z-.164,w-.08,.009,.008,'wOldGold')
    f.text(title,0,.083,z+.008,txt)
def doorway(f,width,height,z,m='oakMid',doors=True):
    frame(f,width,z,z+height,m)
    if not doors:return
    for k in (-1,1):
        ff=f.at(k*(width/2-.07),.05,-k*pi/2)
        # Leaves held along the reveals. Hardware is modelled on both faces.
        a=width*.242
        ff.b('Open articulated leaf',-k*a,0,z+height*.5,2*a,.097,height-.015,m,.01)
        for q in (-1,1):
            for h,hh in ((.219,.353),(.684,.504)):
                for u in (-.46,.46):
                    xx=-k*a+a*u
                    ff.b('Moulded panels',xx,q*.051,z+height*h,a*.826,.033,hh*height,'oakDark',.007)
                    ff.b('Fielded panels',xx,q*.069,z+height*h,a*.72,.023,hh*height-.071,m,.01)
            ff.r('Brass pull',(-k*(2*a-.16),q*.132,z+.92),(-k*(2*a-.16),q*.132,z+1.39),.019,'brass',10)
            for zt in (.92,1.39):ff.r('Pull stand-off',(-k*(2*a-.16),q*.046,z+zt),(-k*(2*a-.16),q*.132,z+zt),.019,'brass')
def glazing(f,w,base,sp,rise,m='oakLight',lamp=False):
    r=w/2
    arch(f,r,sp,base,.114,'plasterWhite',.13,.02,24,'wDaylight' if lamp else 'clearPane',rise)
    for k in range(7):
        u=(k-3)*w/6
        f.b('Glazing bar',u,.071,(sp+base)/2,.056 if k%3==0 else .026,.048,sp-base,m)
    for k in (0,.53,1):f.b('Transom',0,.074,base+k*(sp-base),w,.064,.064,m)
    for i in range(1,8):
        a=i*pi/8;f.r('Fanlight radius',(0,.072,sp),(r*cos(a),.072,sp+rise*sin(a)),.014,m)
    for i in range(12):
        a,b=i*pi/12,(i+1)*pi/12;f.r('Lunette arc',(.52*r*cos(a),.073,sp+.52*rise*sin(a)),(.52*r*cos(b),.073,sp+.52*rise*sin(b)),.016,m)
    f.b('Stone sill',0,.107,base-.04,w+.31,.35,.085,'pale',.009)
def column(x,y,base,top,r=.226,mat='plasterWhite'):
    for z,h,w,m in ((base+.093,.186,1.44,'pale'),(base+.226,.087,1.25,mat),(top-.234,.102,1.14,mat),(top-.137,.091,1.34,'pale'),(top-.049,.099,1.47,mat)):
        cyl('Turned base or collar',(x,y,z),w*r,h,m,20)
    cyl('Tapered shaft',(x,y,(top+base)/2),r,top-base-.51,mat,20,r*.846)
    box('Abacus',(x,y,top-.042),(3.08*r,3.08*r,.084),mat,bevel=.009)
def bench(f,width,z):
    for side in (-1,1):
        f.b('Bench block',side*(width/2-.185),.34,z+.203,.136,.586,.407,'oakDark',.008)
    for i in range(7):f.b('Oak slat',0,.091+.088*i,z+.424,width,.08,.05,'oakMid',.005)
    f.b('Padded seat',0,.356,z+.485,width-.048,.578,.10,'wPutty',.028)
    f.b('Bench back',0,.091,z+.683,width-.065,.131,.354,'wPutty',.025)
def lighting(title,x,y,z,watts,w,d,c=(1,.91,.8),target=None):
    # Calibrated against indoor test shots W1 40–49. Local changes preserve
    # the warm pools over the desks and the hue of exhibition case lights.
    if title in ('Reader window','Donaldson rooflight','East light'):watts*=.40
    elif title in ('Terrace light','Refectory pendants','South passage','Cloister daylight',
                  'Window wash','Chamber room','Garden daylight','Garden passage','North passage'):watts*=.65
    elif title in ('Rotunda skylight','Gallery wall wash','Desk lamp pool'):watts*=.74
    area(title,(x,y,z),watts,w,d,target=target,color=c)
def downlights(x,y,z,count,dx,dy):
    for i in range(count):
        p=(x+i*dx,y+i*dy)
        cyl('Downlight trim',(*p,z),.116,.024,'brushedMetal',12)
        cyl('Milk glass',(*p,z-.015),.085,.014,'opalGlow',12)

def floors():
    group(P+'00 Cloister approach / Rail terminations')
    for x,y in FENCES.values():
        box('Gate pier',(x,y,.56),(.34,.328,1.044),'stone')
        box('Pier cap',(x,y,1.079),(.42,.42,.112),'soot')
        box('Pier cap',(x,y,1.145),(.34,.34,.046),'trim')
    group(P+'01 Threshold / Portland stone and oak')
    sidewall(A(0,8.527),24.2,-.08,15.8,3.345,F+3.34,'stone',.256)
    # A raised fanlight between the original grilles and the internal head.
    slab('Leaded transom light',-1.67,1.67,8.18,8.228,F+3.39,F+5.52,'darkglass')
    doorway(A(0,8.152),3.197,3.291,F,'door')
    slab('Brass threshold',-1.646,1.646,8.382,8.518,F,F+.008,'brass')
    for s in (-1,1):
        for a,b in ((8.39,12.86),(18.15,23.56)):
            slab('Octagon outer return',12*s-.10,12*s+.10,a,b,-.1,15.9,'stone')
        slab('Upper party wall',12*s-.10,12*s+.10,12.86,18.15,4.953,15.89,'stone')
        linebox('Angled weather face',(s*12.0,23.44),(s*7.86,26.94),13.133,4.5,.21,'stone')
    slab('East weather face',-7.88,7.88,26.82,27.04,13.24,15.84,'stone')
    # Occupied lower ground route, with a stepped east room above it.
    slab('Octagon paving',-12.076,12.076,8.444,23.743,G-.198,G,'wStone')
    slab('Roundel floor',-11.92,11.92,8.455,9.30,F-.247,F,'oakMid')
    slab('First-floor landing',-11.91,11.91,21.70,24.331,F-.247,F,'oakMid')
    slab('North landing',-11.91,-6.2,14.014,21.70,F-.247,F,'oakMid')
    slab('North staircase west cheek',-11.91,-11.057,9.30,14.014,F-.247,F,'oakMid')
    slab('North staircase inner cheek',-6.911,-6.2,9.30,14.014,F-.247,F,'oakMid')
    slab('South landing',6.2,11.91,9.30,21.70,F-.247,F,'oakMid')
    # Square perimeter around the real circular glazed void.
    n=72;pts=[];fs=[]
    for i in range(n):
        a=i*tau/n;c=cos(a);s=sin(a);r=6.201/max(abs(c),abs(s))
        for radius,z in ((1.711,F-.246),(1.711,F),(r,F),(r,F-.246)):pts.append((radius*c,Y+radius*s,z))
    for i in range(n):
        j=i*4;k=(i+1)%n*4
        for u in range(4):
            v=(u+1)%4;fs.append((j+u,j+v,k+v,k+u))
    mesh('Oak annulus over Octagon',pts,fs,'oakMid')
    for r in (1.778,2.51,2.579,4.81,5.755):torus('Inlaid brass band',(0,Y,F+.001),r,.009,'brass',96,5)
    for i in range(72):
        a=i*tau/72;c=cos(a);s=sin(a);r=6.193/max(abs(c),abs(s))
        beam('Parquet joint',(2.55*c,Y+2.55*s,F+.001),(r*c,Y+r*s,F+.001),.0029,'oakDark',4)
    cyl('Glass floor',(0,Y,F-.03),1.71,.048,'clearPane',72)
    for z in (F-.077,F-.20):torus('Oculus rim',(0,Y,z),1.691,.056,'brushedMetal',72,8)
    for j in range(8):
        a=tau*j/8
        linebox('Oculus spider',(.42*cos(a),Y+.42*sin(a)),(1.69*cos(a),Y+1.69*sin(a)),F-.139,.119,.046,'brushedMetal')
    # The raised Donaldson floor occupies the central hall and both aisles.
    slab('Donaldson mezzanine',-11.68,11.68,26.425,55.119,D-.391,D-.036,'wallIvory')
    slab('Deep pile carpet',-11.64,11.64,26.42,55.085,D-.037,D,'carpetBlue')
    for s in (-1,1):
        slab('East vestibule',s*5.43-3.524,s*5.43+3.524,24.305,26.451,F-.255,F,'oakMid')
    for i in range(7):
        y=24.318+.304*i;z=F+.16*(i+1)
        slab('Law stair',-1.964,1.964,y,y+.305,F-.242,z,'step')
        slab('Brass nosing',-1.944,1.944,y-.013,y+.038,z-.017,z+.0015,'brass')
    for s in (-1,1):
        beam('Library stair rail',(s*1.873,24.11,F+1.004),(s*1.873,26.594,D+1.03),.041,'oakDark',12)
        for k in (0,2,4,6):
            cyl('Stair upright',(s*1.873,24.457+k*.304,F+.58+k*.16),.028,.962,'brass',10)
    slab('Library ground floor',-11.621,11.621,24.601,54.999,B-.225,B,'oakMid')
    for i in range(3):
        y=23.73+i*.302;z=G+.17*(i+1)
        slab('JBR stone tread',-1.82,1.82,y,y+.303,G-.078,z,'step')
        slab('Edge contrast',-1.83,1.83,y-.014,y+.031,z-.019,z+.001,'wStoneBand')
    for s in (-1,1):
        linebox('Library side passage',(s*8.035,23.66),(s*8.035,24.697),B-.217,.435,12.421,'wStone')
    group(P+'02 Cloisters / Marble paving')
    slab('North Cloisters floor',-50.588,-11.993,6.959,22.773,G-.095,G,'wStone')
    slab('South Cloisters floor',11.997,47.389,6.959,23.435,G-.095,G,'wStone')
    slab('Bridge threshold',30.14,32.54,23.38,23.791,G-.09,G,'step')
    slab('North door sill',N-.828,N+.828,6.395,7.11,.58,.663,'step')
    doorway(A(N,6.537),1.59,2.558,.651,'door')
    slab('South door sill',S-.828,S+.828,6.395,7.11,.58,.663,'step')
    doorway(A(S,6.537),1.59,2.558,.651,'door')
    slab('South vestibule floor',47.37,51.531,6.958,15.127,G-.097,G,'wStone')
    slab('South vestibule soffit',47.367,51.535,6.956,15.133,5.022,5.114,'plasterWhite')
    slab('Return of stone lining',51.398,51.54,6.966,15.134,G,5.024,'wallIvory')
    slab('Display terminal',47.323,51.534,14.982,15.135,G,5.024,'wallIvory')
    sign(A(49.377,14.924),'South Cloisters',3.409,2.92)
    panel(A(49.377,14.939),2.238,2.474,1.641,3)
    downlights(49.697,8.138,4.992,3,0,2.575)
    lighting('Garden lobby',49.447,11.177,4.768,311,2.663,4.581)
    doorway(A(31.34,23.697,pi),2.24,2.821,G)
    for s,end in [(-1,50.55),(1,47.40)]:
        a,b=sorted((11.987*s,end*s))
        for y in (9.102,11.473,18.212,21.799):
            slab('Belgian blue inlay',a,b,y-.075,y+.075,G,G+.003,'wStoneBand')
        for j in range(1,10):
            x=s*(12.126+3.58*j)
            slab('Transverse band',x-.093,x+.093,7.01,22.745,G,G+.0033,'wStoneBand')
        slab('Suspended plaster',a,b,6.981,22.766 if s<0 else 23.438,5.022,5.114,'plasterWhite')
        for j in range(1,30):
            x=s*(12.1+1.148*j)
            slab('Stone joint',x-.0028,x+.0028,7.03,22.706,G,G+.001,'wPutty')
    for y in (10.67,11.19,19.82,20.34):slab('Octagon inlay',-11.97,11.97,y-.066,y+.066,G,G+.003,'wStoneBand')
    for r in (1.837,2.986,5.52):torus('Stone compass',(0,Y,G+.0015),r,.013,'wStoneBand',64,5)

def staircase():
    group(P+'03 Library / Switchback and Membership')
    M=(G+F)/2
    for k in range(14):
        for run in (0,1):
            x=-10.045+2.072*run
            step=(M-G)/14
            y=14.019-(k+.5)*.286 if run==0 else 10.015+(k+.5)*.286
            z=(G if not run else M)+(k+1)*step
            slab('Honed limestone tread',x-.995,x+.995,y-.144,y+.144,z-.201,z,'step',.004)
            q=y+(.131 if not run else -.131)
            slab('Contrast strip',x-.992,x+.992,q-.017,q+.017,z-.01,z+.002,'wStoneBand')
            slab('Stair soffit',x-.995,x+.995,y-.142,y+.142,z-.307,z-.189,'plasterWhite')
            if k%2==0:
                for j in (-1,1):cyl('Bronze rail post',(x+j*.941,y,z+.447),.017,.923,'brushedMetal',8)
    slab('Turning platform',-11.052,-6.952,8.671,10.02,M-.252,M,'step')
    for x,z,a,b in ((-10.045,G,14.021,10.021),(-7.973,M,10.021,14.021)):
        for side in (-1,1):
            xx=x+side*.942
            for h,r,m in ((.197,.019,'iron'),(.782,.013,'brushedMetal'),(1.0,.037,'oakMid')):
                beam('Continuous handrail',(xx,a,z+h+.064),(xx,b,z+h+M-G+.067),r,m,10)
    for xx in (-11.005,-7.011):
        beam('Landing rail',(xx,8.86,M+1.),(xx,10.026,M+1.),.033,'oakMid')
    for i in range(6):
        x=-10.695+i*.627
        cyl('West baluster',(x,8.849,M+.5),.022,.996,'brass')
    beam('Return handrail',(-11.005,8.849,M+1.),(-7.011,8.849,M+1.),.041,'oakMid')
    # Upper guard at the edge of the opening over the lower flight.
    for i in range(10):
        x=-11.027+.222*i
        cyl('Landing guard',(x,14.107,F+.519),.017,1.037,'brass',8)
    beam('Balustrade',(-11.081,14.107,F+1.036),(-8.965,14.107,F+1.036),.039,'oakDark')
    for i in range(3):
        x=-11.065+1.033*i
        box('Membership gate',(x,14.83,G+.482),(.179,.763,.965),'brushedMetal',bevel=.038)
        box('Reader',(x,14.834,G+.983),(.165,.305,.034),'wPiano',bevel=.009)
        box('Gate light',(x,15.027,G+.992),(.133,.035,.023),'opalGlow')
    # Desk sits beside the gate, outside the walk lane.
    box('Membership desk',(-9.49,17.726,G+.488),(3.077,.857,.974),'oakLight',bevel=.053)
    box('Membership counter',(-9.49,17.726,G+1.021),(3.199,.916,.082),'wIvory',bevel=.017)
    for i in range(41):
        box('Desk fluting',(-10.955+i*.073,17.288,G+.47),(.039,.038,.881),'oakMid',bevel=.004)
    for xx in (-10.2,-8.91):
        cyl('Monitor neck',(xx,17.68,G+1.211),.027,.305,'iron')
        box('Catalogue PC',(xx,17.68,G+1.432),(.62,.073,.402),'black',bevel=.014)
        box('Screen',(xx,17.637,G+1.432),(.572,.01,.358),'screenBlue')
    sign(A(-9.5,18.171),'Library Membership',G+2.052,2.84,'wViolet',.167)
    slab('Enquiry backdrop',-11.894,-6.9,18.181,18.341,G,5.14,'wallIvory')
    for x in (-10.502,-8.485):
        panel(A(x,8.752,pi),M+1.413,1.432,1.879,3)
    lighting('West stair skylight',-9.21,11.617,8.907,578,3.51,4.21)
    lighting('Membership desk',-9.369,16.182,4.71,255,3.75,3.643)
    # Upper vestibule between the gallery and the Donaldson stair.
    for s in (-1,1):
        slab('Landing cheek',s*4.41-.114,s*4.41+.114,21.616,26.484,F,11.921,'wallIvory')
        panel(A(4.288*s,23.48,-s*pi/2),F+1.721,2.02,1.55,1)
    lighting('Law entrance',0,23.859,9.384,430,4,3.97)
    lighting('JBR entry',0,22.87,4.822,282,3.95,3.23)

def panel(f,z,w,h,seed=1):
    """Recessed gallery panel with plaster relief or abstract exhibition image."""
    f.b('Bolection frame',0,.049,z,w,.092,h,'oakDark',.009)
    f.b('Gesso inlay',0,.103,z,w-.092,.041,h-.092,'wOldGold')
    f.b('Relief ground',0,.13,z,w-.155,.042,h-.151,'wStone' if seed!=2 else 'wFresco')
    if seed==3:
        for i in range(14):
            x=w*(R.random()-.5)*.706;zz=z+h*(R.random()-.5)*.691
            f.b('Archive facsimile',x,.166+i*.002,zz,R.uniform(.078,.231)*w,.022,R.uniform(.061,.217)*h,R.choice(('wBookBlue','wCoral','wFresco','wPaper','wStoneBand','wBluestone')),tilt=R.uniform(-.59,.59))
    else:
        count=max(2,int(w/.476))
        for i in range(count):
            x=(i-(count-1)*.5)*(w-.15)/count
            a=(.392+.093*sin(i*2.+seed))*(h-.12)
            floor=z-.326*(h-.13)
            cyl('Draped plaster figure',f.p(x,.172,floor+a*.385),min(.177,w/(count*2.86)),a*.772,'plasterWhite',9,.079)
            sphere('Cast head',f.p(x,.177,floor+a*.878),(.078,.077,.108),'wIvory',9,6)
            for side in (-1,1):
                f.r('Plaster relief limb',(x+side*.048,.196,floor+a*.646),(x+side*.177,.184,floor+a*(.47+.19*sin(i+side))),.037,'wIvory')
        f.b('Relief shelf',0,.177,z-.349*(h-.14),w-.207,.146,.059,'plasterWhite')
def rosette(x,y,z,r):
    cyl('Sun boss',(x,y,z),r*.313,.078,'wOldGold',14)
    for i in range(10):
        a=tau*i/10
        box('Stucco palmette',(x+r*.595*cos(a),y+r*.595*sin(a),z-.012),(r*.679,r*.237,.068),'plasterWhite',a,.012)
    torus('Rosette frame',(x,y,z+.017),r,.018,'wOldGold',20,5)
def drum():
    group(P+'04 Flaxman Gallery / Coffered cupola')
    r=6.085
    # The inner plaster shell fits underneath the retained 008 roof structure.
    def p(k,j):
        a=tau*k/40;u=j*pi/16
        return (r*cos(a)*cos(u),Y+r*sin(a)*cos(u),10.844+3.58*sin(u))
    for j in range(7):
        pts=[p(i,z) for z in (j,j+1) for i in range(40)]
        mesh('Lime plaster dome',pts,[(i,40+i,40+(i+1)%40,(i+1)%40) for i in range(40)],'wallIvory' if j%2 else 'wIvory',True)
        rj=r*cos(j*pi/16)
        torus('Coffered ring',(0,Y,10.84+3.58*sin(j*pi/16)-.044),rj-.021,.083 if j<3 else .052,'plasterWhite',72,7)
        for i in range(0,40,2):
            a=p(i,j);b=p(i,j+1)
            beam('Radial rib',(a[0]*.994,Y+(a[1]-Y)*.994,a[2]-.048),(b[0]*.994,Y+(b[1]-Y)*.994,b[2]-.048),.054,'plasterWhite',7)
            if j in (1,3,5):
                x,y,z=p(i+1,j+.51)
                sphere('Gilded patera',(x*.986,Y+(y-Y)*.986,z-.066),(.086,.086,.081),'wOldGold',8,5)
    cyl('Daylit cupola',(0,Y,14.336),1.246,.027,'wDaylight',56)
    torus('Oculus fillet',(0,Y,14.306),1.176,.092,'plasterWhite',64,7)
    for i in range(12):
        a=i*pi/6
        beam('Glazing bar',(0,Y,14.303),(1.178*cos(a),Y+1.178*sin(a),14.303),.016,'wOldGold')
    for rr,z,h,m in ((6.02,10.712,.098,'plasterWhite'),(5.98,10.634,.051,'wOldGold'),(6.,10.451,.125,'plasterWhite'),(5.97,10.297,.041,'wStone')):
        torus('Gallery cornice',(0,Y,z),rr,h,m,72,8)
    lighting('Rotunda skylight',0,Y,14.064,859,3.139,3.139,(.847,.911,1))
def angel():
    # Interpretive plaster group, draped St Michael over a recumbent figure.
    group(P+'04 Flaxman Gallery / Oculus and cast')
    z=F+.856
    for a,b,c,m in ((.514,F+.025,.16,'brushedMetal'),(.347,F+.435,.764,'clearPane'),(.603,F+.814,.12,'plasterWhite')):
        cyl('Glazed plinth',(0,Y,b),a,c,m,56)
    for i in range(6):
        a=tau*i/6;cyl('Pedestal upright',(.364*cos(a),Y+.364*sin(a),F+.432),.022,.713,'brushedMetal',8)
    for i in range(64):
        a=i*tau/64;b=(i+1)*tau/64
        for rad,zz,w,d,m in [(2.019,F+.452,.573,.087,'oakLight'),(1.839,F+.338,.064,.278,'oakMid'),(2.189,F+.328,.088,.219,'oakDark'),(1.809,F+.732,.084,.494,'oakLight')]:
            linebox('Circular oak bench',(rad*cos(a),Y+rad*sin(a)),(rad*cos(b),Y+rad*sin(b)),zz,d,w,m,.005)
        if i%4==0:cyl('Bench riser',(2.037*cos(a),Y+2.037*sin(a),F+.183),.051,.371,'brushedMetal',8)
    for rad in (1.776,1.856):torus('Seat rail',(0,Y,F+.978),rad,.031,'oakMid',64,6)
    m='plasterWhite'
    def q(x,y,h):return (x,Y+y,z+h)
    def oval(a,sc,mat=m):sphere('Plaster study',q(*a),sc,mat,14,9)
    def limb(a,b,r,t):beam('Modelled plaster',q(*a),q(*b),r,m,12,t)
    oval((0,0,.076),(.741,.478,.137))
    oval((.125,-.048,.227),(.411,.219,.174))
    oval((.515,-.108,.252),(.128,.125,.137))
    for s in (-1,1):
        limb((-.171,.091*s,.201),(-.46,.143*s,.309),.129,.099)
        limb((-.46,.143*s,.309),(-.671,.151*s,.192),.095,.065)
    limb((-.157,.026,.314),(-.288,.071,.824),.106,.143)
    limb((-.288,.071,.824),(-.092,.022,1.214),.138,.169)
    limb((.021,-.18,.37),(.303,-.171,.735),.089,.121)
    limb((.303,-.171,.735),(.086,-.008,1.146),.129,.161)
    for i in range(16):
        a=tau*i/16
        limb((.159*cos(a),.157*sin(a),1.473),(.368*cos(a)-.087,.235*sin(a),.868+.069*sin(a*3)),.043,.077)
    oval((0,0,1.481),(.259,.183,.395));limb((.042,0,1.688),(.079,-.015,1.937),.094,.089)
    oval((.076,-.044,1.992),(.144,.134,.197))
    oval((.086,-.169,1.986),(.034,.029,.052))
    for i in range(17):
        a=tau*i/17;oval((.071+.131*cos(a),-.018+.113*sin(a),2.073+.049*cos(a*3)),(.049,.045,.067))
    limb((.185,.03,1.674),(.442,.017,1.966),.11,.079)
    limb((.442,.017,1.966),(.363,-.107,2.375),.08,.056);oval((.362,-.102,2.41),(.068,.062,.095))
    limb((-.173,.012,1.691),(-.421,-.011,1.437),.103,.073)
    limb((-.421,-.011,1.437),(-.661,-.179,1.529),.074,.053)
    oval((-.676,-.19,1.523),(.075,.058,.061))
    for s in (-1,1):
        for j in range(15):
            a=j/14;x=s*(.196+.144*a)
            p=(x,.101,1.454+a*.232);t=(s*(.61+.371*sin(a*2.32)),.313,.926+1.522*a)
            limb(p,t,.074,.025)
            limb((t[0]*.812,.238,t[2]+.032),(t[0]*1.064,.387,t[2]+.112),.05,.005)
def octagons():
    group(P+'04 Flaxman Gallery / Red galleries')
    r=6.102;w=2*r*(sqrt(2)-1)
    for i in range(8):
        a=i*pi/4;f=A(-r*sin(a),Y+r*cos(a),a)
        if i%2==0 and i!=6:
            sidewall(f,w+.125,F,10.881,3.51,F+4.02)
            arch(f,1.736,F+2.519,F,.207,'plasterWhite',.213,.142,26,rise=1.455)
            for j in (-1,1):column(*f.p(j*2.087,.248,0)[:2],F,10.387,.182)
            if i==0:sign(f.at(0,.102),'DONALDSON   READING   ROOM',F+4.435,3.479,'wWine',.131)
        else:
            f.b('Red gallery',0,0,(10.837+F)/2,w+.128,.24,10.837-F,'wWine')
            for j in (-1,1):
                panel(f.at(j*.988,.101),F+1.624,1.847,1.773,i%3)
                panel(f.at(j*.988,.108),F+3.485,1.847,1.554,1)
            for k in (-2.162,0,2.162):f.b('Painted stile',k,.199,F+2.381,.106,.149,4.501,'wTerracotta')
            for z in (.146,.515,2.579,4.473):
                f.b('Gallery string',0,.189,F+z,w+.039,.188,.086,'plasterWhite')
            for j in (-1,1):column(*f.p(j*2.239,.245,0)[:2],F,10.401,.123)
        for z,d,h,m in [(F+.08,.143,.159,'oakDark'),(10.114,.163,.083,'wOldGold'),(10.212,.272,.126,'plasterWhite')]:
            if z<F+1 and i%2==0:continue
            f.b('Ovolo',0,.146,z,w+.132,d,h,m)
        if i%2==1:
            lighting('Gallery wall wash',*f.p(0,3.125,9.461),202,2.956,1.88,(1,.889,.757),f.p(0,0,7.106))
    # Additional archival reading area in the west end of the north landing.
    group(P+'05 Octagon / Bicentenary cases')
    for i in range(8):
        a=i*pi/4;f=A(-r*sin(a),Y+r*cos(a),a)
        if i%2==0 and i!=4:
            sidewall(f,w+.134,G,5.213,3.303,G+3.803,'wVelvet')
            arch(f,1.626,G+2.387,G,.171,'oakLight',.188,.132,26,rise=1.39)
        else:
            f.b('Exhibition wall',0,0,(5.203+G)/2,w+.12,.24,5.203-G,'wVelvet')
            f.b('Lit plinth',0,.357,G+.206,w-.318,.498,.078,'opalWarm')
            f.b('Cabinet',0,.361,G+.677,w-.274,.574,.824,'wViolet',.013)
            f.b('Cabinet base',0,.349,G+1.113,w-.184,.665,.083,'oakLight')
            f.b('Cabinet glass',0,.644,G+1.518,w-.2,.019,.796,'clearPane')
            for j in range(10):
                u=(j-4.5)*.428
                if j%2==0:
                    cyl('Ceramic',f.p(u,.384,G+1.322),.101,.353,'wStone',12,.067)
                    torus('Ceramic lip',f.p(u,.384,G+1.506),.073,.011,'wOldGold',12,5)
                else:
                    f.b('Archive volume',u,.442,G+1.361,.279,.126,.398,BOOK[j%len(BOOK)],tilt=R.uniform(-.127,.12))
                    f.b('Volume title',u,.513,G+1.441,.169,.026,.084,'wPaper')
                f.b('Caption',u,.695,G+.914,.316,.009,.134,'wPaper')
            f.b('Cabinet lintel',0,.35,G+1.975,w-.181,.656,.114,'wViolet')
            panel(f.at(.902,.113),G+2.812,2.365,1.274,3)
            f.text(['1826','1851','1878','1907','1946','1967','2012','2026'][i],-1.235,.173,G+3.061,.481)
            f.text('TWO CENTURIES HERE',-1.238,.182,G+2.669,.134,'wPaper')
            for j in range(5):f.b('Text line',-1.24,.179,G+2.441-j*.064,1.116-.051*(j%3),.009,.018,'wMauve')
    for a in (pi/4,3*pi/4,5*pi/4,7*pi/4):
        column(3.457*cos(a),Y+3.457*sin(a),G,F-.252,.197)
        lighting('Octagon cove',4.129*cos(a),Y+4.129*sin(a),4.836,168,3.275,2.29,(1,.873,.823))
        lighting('Archive uplight',4.709*cos(a),Y+4.709*sin(a),G+.352,13,1.34,.18,(.591,.19,1.),(5.824*cos(a),Y+5.824*sin(a),2.145))
    for rr,z in ((1.891,5.115),(2.084,5.147),(3.462,5.114)):
        torus('Oculus ceiling rim',(0,Y,z),rr,.062,'plasterWhite',64,7)
    drum();angel()

def furniture():
    group(P+'06 Furniture / Components')
    for j,mat in enumerate(['wWineLeather','wDarkGreen','wBluestone']):
        with geo.prototype('W · chair %d'%j):
            for k in (-1,1):
                for side in (-1,1):
                    x=side*.207
                    beam('Raked leg',(x,k*.228,.023),(side*.187,k*.177,.435),.016 if j==2 else .024,'brushedMetal' if j==2 else 'oakDark',8,.021 if j==2 else .032)
                    cyl('Foot',(x,k*.228,.016),.022,.022,'iron',8)
                beam('Back post',(k*.19,-.185,.386),(k*.19,-.25,.884),.016 if j==2 else .023,'brushedMetal' if j==2 else 'oakDark',8)
            box('Seat frame',(0,0,.421),(.481,.439,.049),'brushedMetal' if j==2 else 'oakDark',bevel=.008)
            box('Upholstery',(0,.003,.469),(.469,.433,.067),mat,bevel=.023)
            box('Backrest',(0,-.217,.733),(.445,.077,.324),mat,(.128,0,0),.021)
            if j!=2:
                box('Crest rail',(0,-.245,.903),(.467,.063,.042),'oakDark',bevel=.012)
                for k in (-1,1):beam('Stretcher',(k*.197,-.214,.226),(k*.197,.206,.226),.014,'oakMid',7)
    with geo.prototype('W · reading table'):
        box('Writing slab',(0,0,.761),(1.543,3.39,.077),'oakMid',bevel=.016)
        box('Table frieze',(0,0,.695),(1.396,3.169,.105),'oakDark',bevel=.008)
        for s in (-1,1):
            for j in (-1,1):
                x=s*.625;y=j*1.509
                box('Jacobean foot',(x,y,.104),(.103,.103,.208),'oakDark',bevel=.007)
                cyl('Turned leg',(x,y,.399),.053,.453,'oakDark',12,.067)
                for h,r in ((.173,.071),(.218,.068),(.55,.079),(.635,.077)):cyl('Reeded bead',(x,y,h),r,.048,'oakMid',10)
                box('Desk blotter',(s*.418,j*.745,.803),(.558,1.28,.007),'wBottle',bevel=.002)
        for j in (-1,1):
            y=.927*j
            cyl('Lamp foot',(0,y,.828),.107,.053,'brass',14)
            cyl('Lamp finial',(0,y,1.088),.022,.534,'brass',10)
            for k in (-1,1):
                beam('Lamp bracket',(0,y,1.347),(0,y+k*.314,1.275),.013,'brass',7)
                cyl('Shade finial',(0,y+k*.301,1.269),.024,.066,'brass',8)
            box('Reading light',(0,y,1.189),(.196,.702,.063),'opalWarm',bevel=.012)
            box('Reflector',(0,y,1.25),(.238,.734,.093),'wBottle',bevel=.036)
            for s in (-1,1):
                box('Outlet',(s*.072,y*.57,.826),(.093,.177,.044),'brushedMetal',bevel=.005)
                for z in (-.041,.041):cyl('Outlet socket',(s*.072,y*.57+z,.852),.023,.016,'black',8)
    for v in range(3):
        with geo.prototype('W · books %d'%v):
            # Two bays at 0.9 m, six shelf pitches, book spines built individually.
            for j in (0,1):box('Case back',((j-.5)*.91,.158,1.308),(.898,.045,2.612),'oakDark')
            for j in (-1,0,1):box('Upright',(j*.91,0,1.343),(.058,.412,2.673),'oakMid',bevel=.005)
            for y,z,d,h in ((-.013,.088,.462,.176),(0,2.611,.457,.109),(0,2.708,.504,.093)):
                box('Case cornice',(0,y,z),(1.889,d,h),'oakMid',bevel=.005)
            for k in range(6):
                z=.195+.392*k
                box('Shelf',(0,.001,z),(1.84,.41,.038),'oakDark')
                box('Shelf lip',(0,-.214,z),(1.848,.019,.042),'oakMid')
                for s in (-1,1):
                    u=-.874 if s<0 else .038
                    hi=-.042 if s<0 else .869
                    pick=R.choice(BOOK)
                    while u<hi-.024:
                        w=min(hi-u,R.uniform(.024,.065));x=u+w/2;h=R.uniform(.211,.346)
                        if R.random()<.23:pick=R.choice(BOOK)
                        y=-.172+R.uniform(-.023,.031)
                        box('Bound volume',(x,y+.136,z+.019+h/2),(w-.0018,.272,h),pick)
                        if R.random()<.70:
                            box('Shelf mark',(x,y-.002,z+.061),(w*.73,.006,.037),'wPaper')
                            if R.random()<.71:box('Foil title',(x,y-.002,z+h-.035),(w*.76,.006,.009),'wOldGold')
                        u+=w+R.uniform(.0004,.0023)
    with geo.prototype('W · seminar table'):
        box('Boardroom table',(0,0,.733),(1.805,.748,.061),'oakLight',bevel=.009)
        for k in (-1,1):
            box('Folding support',(k*.756,0,.352),(.052,.058,.695),'brushedMetal')
            box('T foot',(k*.756,0,.048),(.062,.665,.045),'iron',bevel=.009)
        box('Modesty panel',(0,.25,.57),(1.536,.032,.221),'wBluestone')
def chair(x,y,z=G,rot=0,kind=2):
    geo.instance('W · chair %d'%kind,(x,y,z),rot)
def volumes(x,y,z,angle,variant=0):
    geo.instance('W · books %d'%(variant%3),(x,y,z),angle)
def deskarticles(x,y,z,ang):
    f=A(x,y,ang)
    for j in range(R.randint(1,3)):
        a=R.uniform(-.146,.146);f.b('Textbook cover',.032,0,z+.022+j*.047,.241,.325,.041,R.choice(BOOK),.003)
        f.b('Cream leaves',.032,.011,z+.021+j*.047,.227,.317,.031,'wPaper')
    for side in (-1,1):
        f.b('Open folio',side*.113,.396,z+.028,.221,.281,.023,'wPaper',tilt=.101*side)
        for j in range(5):f.b('Letterpress',side*.109,.326+.016*j,z+.042,.134,.004,.002,'wBluestone',tilt=.101*side)
    f.r('Pencil',(.227,.321,z+.011),(.291,.531,z+.011),.006,'wYellow',6)

def donaldson():
    group(P+'07 Donaldson / Arcaded law reading room')
    y0=26.504; y1=54.844;mid=.5*(y0+y1);pitch=(y1-y0)/7
    sidewall(A(0,26.668,pi),23.46,D,16.981,3.754,D+4.853,'wallIvory',.347)
    arch(A(0,26.457),1.868,D+3.224,D,.191,'plasterWhite',.162,.136,24,rise=1.602)
    slab('End wall',-11.601,11.601,54.884,55.061,D,12.749,'wFresco')
    slab('East tympanum',-6.04,6.04,54.894,55.057,12.7,16.975,'wallIvory')
    for s in (-1,1):
        a=A(5.517*s,mid,-s*pi/2)
        slab('Aisle lantern soffit',min(5.55*s,11.64*s),max(5.55*s,11.64*s),26.468,54.947,12.258,12.479,'plasterWhite')
        for j in range(8):
            y=y0+j*pitch
            for u,w,h,z,m in ((0,.732,.38,D+.19,'wStone'),(0,.608,4.196,D+2.451,'wallIvory'),(.025,.791,.176,D+4.559,'plasterWhite'),(.039,.882,.071,D+4.697,'wOldGold')):
                box('Pier and impost',(s*(5.49-u),y,z),(.692,w,h),m,bevel=.012)
            f=A(s*5.08,y,-s*pi/2)
            for k in (-1,1):f.b('Fluted pilaster',k*.189,.046,D+2.46,.072,.087,4.072,'plasterWhite')
            f.b('Recessed tablet',0,.035,D+3.282,.211,.04,1.536,'wFresco')
        for j in range(7):
            y=y0+(j+.5)*pitch
            f=A(s*5.49,y,-s*pi/2)
            arch(f,1.684,D+3.917,D+.045,.246,'plasterWhite',.571,.018,24,rise=1.155)
            f.b('Frieze',0,.018,D+5.339,pitch+.019,.55,.417,'wallIvory')
            f.b('Dentilled crown',0,.129,D+5.597,pitch+.02,.8,.173,'plasterWhite')
            f.b('Gilded fascia',0,.162,D+5.446,pitch+.035,.798,.041,'wOldGold')
            # Lit side arcade windows and deep perpendicular stacks.
            g=A(s*11.407,y,-s*pi/2)
            glazing(g,2.42,D+.264,9.148,1.117,'sash',True)
            g.b('Window seat',0,.346,D+.465,2.663,.543,.093,'oakMid',.01)
            for t in [-.97,.97]:
                g.b('Radiator cover',t,.323,D+.219,.364,.344,.405,'wStone',.006)
            for k in (-1,1):
                rot=0 if k>0 else pi
                for n in range(2):
                    volumes(s*(6.796+1.899*n),y+k*1.693,D,rot,n+j+(1 if s>0 else 0))
            # Tall book presses alternate with open cross-aisles.
            if j%3!=1:
                volumes(s*5.465,y-.898,D,-s*pi/2,j)
                volumes(s*5.465,y+.898,D,-s*pi/2,j+1)
            sign(f.at(0,.237),'LAW    /    '+str(10+j+(7 if s>0 else 0)),D+3.081,1.128,'oakDark',.115) if j%3!=1 else None
            for k in range(9):f.b('Dentil',(k-4)*.411,.459,D+5.343,.149,.185,.116,'plasterWhite')
            if j%2==0:
                lighting('Reader window',s*10.715,y,D+3.045,252,2.36,2.57,(.786,.895,1),(s*6.008,y,D+1.37))
        for j in range(3):volumes(s*(6.342+1.899*j),54.55,D,0,j)
    # Segmental vaulted soffit, coffer panels and central glazed ridge.
    group(P+'07 Donaldson / Vault and plaster enrichments')
    def vaultpoint(a,y,r=0):return ((5.36+r)*cos(a),y,12.193+(4.33+r)*sin(a))
    for j in range(7):
        ya=y0+j*pitch;yb=ya+pitch
        for i in range(24):
            a=i*pi/24;b=(i+1)*pi/24
            pts=[vaultpoint(a,ya),vaultpoint(a,yb),vaultpoint(b,yb),vaultpoint(b,ya)]
            mesh('Painted barrel vault',pts,[(3,2,1,0)],'wDaylight' if 10<=i<14 else 'wIvory')
            q=vaultpoint(a,ya,-.055);t=vaultpoint(b,ya,-.055)
            beam('Vault rib',q,t,.104,'plasterWhite',8)
            for k in (-.142,.142):
                beam('Gilt bead',(q[0],ya+k,q[2]),(t[0],ya+k,t[2]),.025,'wOldGold',6)
            if i in (1,5,9,10,11,12,13,14,15,19,23):
                beam('Panel rib',vaultpoint(a,ya,-.07),vaultpoint(a,yb,-.07),.044,'plasterWhite' if i<10 or i>14 else 'brushedMetal',7)
            if 10<=i<14:
                for k in (1,2,3):beam('Rooflight mullion',vaultpoint(a,ya+pitch*k/4,-.054),vaultpoint(b,ya+pitch*k/4,-.054),.023,'brushedMetal',6)
        for side in (-1,1):
            for k in (2.8,6.95):
                a=k*pi/24
                if side<0:a=pi-a
                q=vaultpoint(a,(ya+yb)*.5,-.084)
                sphere('Patera',q,(.174,.202,.189),'wOldGold',10,6)
                for v in range(10):
                    t=v*tau/10
                    sphere('Acanthus',(q[0]-.354*sin(a)*cos(t),q[1]+.407*sin(t),q[2]+.295*cos(a)*cos(t)),(.119,.152,.119),'plasterWhite',8,6)
        for u in (1.7,3.9):
            for s in (-1,1):downlights(s*u,ya+.75,12.023,2,0,2.3)
        lighting('Donaldson rooflight',0,(ya+yb)*.5,14.841,1170,5.55,3.858,(.897,.941,1.))
    group(P+'07 Donaldson / Reading places')
    # Two long ranks of tables, green blotters, walnut chairs, brass light fittings.
    for side in (-1,1):
        for j in range(7):
            y=y0+(j+.5)*pitch
            x=side*2.612
            geo.instance('W · reading table',(x,y,D))
            for dx in (-1.076,1.076):
                for yy in (-.758,.758):
                    chair(x+dx+R.uniform(-.05,.05),y+yy+R.uniform(-.075,.075),D,pi/2*(1 if dx>0 else -1)+R.uniform(-.073,.073),R.choice([0,0,1]))
            if j%3!=1:deskarticles(x+side*.382,y+.416,D+.81,pi/2)
            if j%2==0:
                lighting('Desk lamp pool',x,y,D+1.519,49,1.309,2.693,(1,.78,.526))
    for side in (-1,1):
        volumes(side*2.226,54.532,D,0)
        volumes(side*4.164,54.532,D,0,2)
        column(side*3.376,54.344,D,11.75,.243)
    glazing(A(0,54.653),3.467,D+.553,10.533,1.483,'sash',True)
    panel(A(0,54.615),13.951,4.376,2.322,1)
    lighting('East light',0,54.183,10.07,389,3.7,3.,(.834,.903,1),(0,48.427,8.435))

def lectern(x,y,z):
    box('Presentation console',(x,y,z+.537),(.751,.464,1.057),'oakMid',bevel=.019)
    box('Lectern top',(x,y,z+1.074),(.832,.547,.062),'oakDark',(-.155,0,0),.013)
    beam('Microphone arm',(x+.217,y,z+1.081),(x+.248,y+.133,z+1.339),.009,'black')
    sphere('Microphone',(x+.248,y+.133,z+1.339),(.026,.036,.022),'wPiano')
    label('Lectern crest','UCL',(x,y-.241,z+.769),.156,'wIvory')
def jbr():
    group(P+'08 Jeremy Bentham Room / Upper refectory')
    f=A(0,25.147)
    sidewall(f,23.15,B,D-.384,3.138,B+3.232,'wallIvory',.25)
    doorway(A(0,25.01),3.055,3.176,B,'oakDark')
    sign(A(0,24.864),'Jeremy Bentham Room',B+3.476,3.038,'wCharcoal',.187)
    slab('Raised panelled stage',-6.64,6.64,51.463,54.917,B,B+.291,'oakMid',.012)
    slab('Stage edge',-5.708,5.708,51.221,51.497,B,B+.145,'oakLight')
    slab('Speaker wall',-11.603,11.603,54.74,55.02,B,D-.341,'wallIvory')
    for x in (-8.206,8.206):
        panel(A(x,54.66),B+2.544,3.39,2.535,3)
    for i in range(13):
        x=(i-6)*1.014
        box('Oak panelling',(x,54.546,B+2.311),(.997,.127,4.616),'oakMid')
        box('Recessed oak',(x,54.472,B+2.318),(.845,.021,4.231),'oakDark')
        box('Panel field',(x,54.453,B+2.318),(.763,.029,4.141),'oakMid')
    box('Screen casing',(0,54.254,B+4.533),(7.053,.198,.135),'wCharcoal')
    box('Screen surround',(0,54.174,B+2.701),(6.588,.151,3.745),'wPiano')
    box('Projector screen',(0,54.084,B+2.699),(6.427,.04,3.566),'wIvory')
    box('Presentation image',(0,54.056,B+2.698),(6.297,.02,3.445),'wViolet')
    box('Bicentennial ribbon',(-2.91,54.035,B+2.692),(.304,.026,3.442),'wAqua')
    label('Presentation','B L O O M S B U R Y',(0,54.033,B+2.841),.389,'wIvory')
    label('Presentation','U C L    /    1 8 2 6   –   2 0 2 6',(0,54.031,B+2.172),.156,'wLinen')
    lectern(4.152,52.031,B+.291)
    for x in (-5.224,5.224):
        box('PA enclosure',(x,53.212,B+1.449),(.588,.472,1.473),'wCharcoal',bevel=.024)
        for h in (1.116,1.741):
            beam('Loudspeaker',(x,52.958,B+h),(x,52.91,B+h),.214,'wPiano',18)
        cyl('PA stand',(x,53.217,B+.487),.042,.939,'iron')
    # Concert / lecture seating. A generous central and transverse aisle stays open.
    for row in range(11):
        y=32.413+row*1.469+(.842 if row>=6 else 0)
        for side in (-1,1):
            for j in range(5):
                x=side*(1.417+j*.771)
                chair(x,y,B,0,2)
        if row%3==0:
            for s in (-1,1):geo.instance('W · seminar table',(s*6.846,y+.499,B))
    for s in (-1,1):
        for j in range(7):
            y=39.43+(j-2.5)*31.83/8
            if s==-1 and abs(y-T)<.5:continue
            f=A(s*11.411,y,-s*pi/2)
            glazing(f,2.3,B+.35,4.181,1.043,'oakLight',True)
            for u in (-1.399,1.399):
                f.b('Glazed reveal',u,.09,B+2.192,.208,.274,4.375,'plasterWhite')
            bench(f,2.18,B)
            if j in (1,3,5):lighting('Terrace light',*f.p(0,1.29,3.445),324,2.36,2.827,(.803,.899,1.),f.p(0,5.811,2.324))
    for j in range(8):
        y=25.349+j*3.983
        for x in (-8.811,8.811):
            column(x,y,B,D-.529,.164)
        box('Refectory transverse beam',(0,y,D-.503),(23.11,.375,.239),'plasterWhite',bevel=.017)
    for x in (-8.766,-4.631,0,4.631,8.766):
        box('Longitudinal beam',(x,40.077,D-.501),(.262,29.19,.214),'plasterWhite',bevel=.02)
    for j in range(7):
        y=27.338+j*3.983
        for x in (-6.734,-2.229,2.229,6.734):
            for side in (-1,1):cyl('Suspension wire',(x+.533*side,y,5.865),.007,.594,'iron',5)
            box('Pendant',(x,y,5.605),(1.721,.144,.121),'brass',bevel=.011)
            box('Pendant diffuser',(x,y,5.531),(1.707,.135,.048),'opalWarm')
        for x in (-3.598,3.598):lighting('Refectory pendants',x,y,5.371,476,5.48,3.25)
    for i in range(39):
        x=-11.51+i*.6
        slab('Timber floor joint',x,x+.004,25.317,54.726,B,B+.002,'oakDark')
        for j in range(8):
            y=25.91+j*3.462+(i%3)*.856
            slab('Matching butt joint',x,x+.593,y,y+.005,B,B+.002,'oakDark')
    group(P+'08 Jeremy Bentham Room / Terrace entrance')
    doorway(A(-12.005,T,-pi/2),1.903,3.058,.794)
    # Three outside treads meet the elevated terrace, with a broad clear threshold.
    for j in range(3):
        x=-13.24+j*.359
        slab('Terrace entrance step',x,x+.36,T-1.201,T+1.201,.754,.794+.14*(j+1),'step')
    slab('JBR sill',-12.169,-11.418,T-.958,T+.958,1.022,B,'step')
    sign(A(-12.412,T,-pi/2),'Jeremy Bentham Room',4.176,2.424,'wCharcoal',.144)
    for x in (-4.4,4.4):
        for y in (26.278,53.862):
            box('Wall speaker',(x,y,5.023),(.437,.361,.843),'wCharcoal',bevel=.025)
    box('Projector mount',(0,47.31,5.816),(.048,.048,.704),'iron')
    box('Presentation projector',(0,47.31,5.426),(.551,.453,.181),'wIvory',bevel=.022)

def piano(x,y,z):
    # A 2.22 m grand, keyboard on the short end. Lid hinged along the straight rim.
    xy=[(-.731,.006),(.731,.006),(.731,.501),(.702,.704),(.566,.854),(.354,1.028),(.25,1.132),(.132,1.29),(.051,1.573),(-.009,1.933),(-.103,2.101),(-.235,2.196),(-.397,2.22),(-.549,2.175),(-.658,2.09),(-.731,1.955)]
    outline=[(x+u,y+v) for u,v in xy]
    prism('Steinway rim',outline,z+.649,z+.93,'wPiano',.007)
    plate=[(x+u*.954,y+.132+v*.912) for u,v in xy]
    prism('Cast plate',plate,z+.933,z+.961,'wOldGold')
    for xx,yy in [(-.57,.151),(.57,.151),(-.436,1.931)]:
        cyl('Tapered leg',(x+xx,y+yy,z+.363),.048,.612,'wPiano',12,.089)
        cyl('Brass ferrule',(x+xx,y+yy,z+.084),.068,.062,'brass',12)
        sphere('Caster',(x+xx,y+yy,z+.047),(.042,.046,.042),'brass',8,5)
    box('Keyboard',(x,y-.036,z+.696),(1.48,.311,.108),'wPiano',bevel=.014)
    for i in range(52):
        u=(i-25.5)*.02595
        box('Ivory key',(x+u,y-.083,z+.768),(.0251,.212,.028),'wIvory',bevel=.0013)
        if (i%7) not in (1,4) and i<51:box('Ebony key',(x+u+.013,y-.034,z+.792),(.0154,.121,.036),'wPiano',bevel=.002)
    for i in range(37):
        u=-.634+i*.034;end=1.907-max(0,u+.136)*1.709
        beam('Piano wire',(x+u,y+.441,z+.971),(x+u*.892-.083,y+end,z+.971),.002,'brass',4)
    for u in (-.486,-.218,.073,.293):
        beam('Plate strut',(x+u,y+.473,z+.979),(x+u-.089,y+1.82-max(0,u+.12)*1.753,z+.979),.014,'wOldGold',6)
    pts=[(x-.731+(u+.731)*cos(.433),y+v,z+.998+(u+.731)*sin(.433)+h) for h in (0,.031) for u,v in xy]
    mesh('Raised piano lid',pts,geo.ends(len(xy)),'wPiano')
    beam('Prop stick',(x+.603,y+.637,z+.948),(x+.45,y+.543,z+1.559),.015,'wPiano',8)
    box('Score rest',(x,y+.117,z+1.075),(.813,.043,.299),'wPiano',(-.251,0,0),.008)
    for side in (-1,1):
        box('Sheet music',(x+side*.129,y+.076,z+1.117),(.251,.011,.333),'wPaper',(-.251,0,0))
        for j in range(18):
            h=.999+j*.0124
            box('Staff line',(x+side*.129,y+.039+(h-.995)*.254,z+h),(.203,.003,.0017),'black')
    for k in (-1,0,1):beam('Damper pedal',(x+k*.049,y+.09,z+.097),(x+k*.049,y-.042,z+.061),.012,'brass',7)
    for k in (-1,1):box('Lyre support',(x+k*.078,y+.11,z+.377),(.037,.056,.528),'wPiano')
    box('Piano stool',(x,y-.766,z+.506),(.662,.413,.092),'wPiano',bevel=.033)
    for i in (-1,1):
        for j in (-1,1):box('Stool leg',(x+i*.274,y-.766+j*.159,z+.244),(.046,.046,.48),'wPiano')
def garden_room():
    group(P+'09 Garden Room / Chamber recital')
    a=33.107;b=46.917;y=15.659
    slab('Carpet',a,b,y,23.419,G+.005,G+.021,'carpetGrey')
    slab('West partition',a,a+.188,y,23.434,G,5.052,'wallIvory')
    slab('East partition',b,b+.174,y,23.434,G,5.052,'wallIvory')
    slab('South partition',a,35.144,y-.111,y+.111,G,5.06,'wallIvory')
    slab('South partition',37.174,b,y-.111,y+.111,G,5.06,'wallIvory')
    slab('Door head',35.144,37.174,y-.111,y+.111,G+2.607,5.06,'wallIvory')
    doorway(A(36.159,y-.069),1.966,2.586,G+.016)
    sign(A(36.159,y-.144),'Garden Room',G+2.936,2.108,'wViolet',.156)
    for j in range(4):
        x=33.841+3.621*j
        glazing(A(x,23.291),2.421,G+.286,3.358,1.11,'sash',True)
        for side in (-1,1):
            for k in range(6):
                xx=x+(1.26+k*.056)*side
                cyl('Curtain fold',(xx,23.041+.054*sin(k*2.6),2.687),.053,3.567,'wLeaf',8)
        lighting('Garden daylight',x,22.813,2.919,244,2.397,2.048,(.804,.91,1.),(x,18.076,1.564))
    for i in range(5):
        x=34.157+i*2.831
        box('Acoustic raft',(x,19.43,4.835),(2.546,5.843,.175),'wLinen',bevel=.056)
        for k in (-1,1):box('Opal bar',(x+k*.817,19.43,4.722),(.072,4.834,.061),'opalWarm')
    for x in (35.6,40.114,44.648):lighting('Chamber room',x,19.457,4.646,333,3.846,4.71)
    piano(35.936,19.84,G+.023)
    for row in range(6):
        for j in range(6):
            chair(39.296+row*1.133,16.988+j*.818+(1.048 if j>2 else 0),G+.021,pi/2,2)
    for j in range(3):panel(A(38.873+j*2.742,15.825,pi),2.46,2.138,1.699,3)
    f=A(33.329,19.371,pi/2)
    for k in (-1,1):f.b('Acoustic lining',k*2.161,.017,2.523,1.559,.086,3.212,'oakLight')
    f.b('Television',0,.143,2.532,2.416,.154,1.425,'wPiano',.025)
    f.b('Screen',0,.223,2.532,2.332,.018,1.323,'screenBlue')
    f.text('C H A M B E R   M U S I C',0,.238,2.526,.125,'wBookBlue')
    for k in (0,1):geo.instance('W · seminar table',(34.412+2.018*k,22.386,G+.022))

def wheel(x,y,z,r):
    for rr in (.336,.588,.908):
        torus('Suspended ring',(x,y,z),r*rr,.021,'brass',36,5)
    for j in range(24):
        a=j*tau/24
        box('Oak sunburst blade',(x+.58*r*cos(a),y+.58*r*sin(a),z),(.82*r,.057,.134),'oakMid',a,.008)
        if j%6==0:cyl('Hanger',(x+.634*r*cos(a),y+.634*r*sin(a),z+.169),.006,.327,'iron',5)
    cyl('Pendant glow',(x,y,z-.032),.307*r,.076,'opalWarm',24)
def cloisters():
    for side in (-1,1):
        north=side<0
        name='North Cloisters' if north else 'South Cloisters'
        group(P+'10 Cloisters / '+name)
        out=50.54 if north else 47.393
        # Exhibition wall, transverse ceiling bands, radial oak luminaires.
        yc=16.34 if north else 15.497
        for i in range(5):
            x=side*(15.421+i*7.286)
            if not north and i>=2:continue
            wheel(x,yc,4.674,1.294)
            box('Plaster beam',(x+side*3.657,yc,4.901),(.36,12.804,.26),'plasterWhite',bevel=.009)
            lighting('Cloister daylight',x,yc,4.49,516,5.956,5.459)
        if not north:
            for x in (29.66,36.59,43.71):
                wheel(x,11.432,4.663,1.21)
                lighting('South passage',x,11.847,4.465,431,5.936,4.448)
            lighting('Garden passage',31.376,19.218,4.705,233,2.76,4.544)
        end=50.56 if north else 47.36
        for j in range(10):
            x=side*(13.785+(3.532 if north else 3.623)*j)
            if not north and abs(x)>29.4:continue
            f=A(x,22.701 if north else 23.344)
            glazing(f,2.36,G+.28,3.405,1.098,'sash',True)
            if j%2==0:bench(f.at(0,.297),2.356,G)
            if j%3==0:lighting('Window wash',*f.p(0,.787,3.11),259,2.375,2.44,(.824,.908,1),f.p(0,5.418,1.358))
        for j in range(5):
            x=side*(16.68+j*6.594)
            if abs(x)>end-1.:continue
            f=A(x,10.784 if north else 8.023,pi)
            f.b('Exhibition spine',0,0,2.842,5.079,.217,4.371,'wallIvory')
            f.b('Dado',0,.134,1.032,5.095,.153,.624,'wPutty')
            f.b('Interpretive wall',0,.21,2.679,4.65,.165,2.438,'wVelvet',.011)
            panel(f.at(.726,.307),2.764,2.55,1.738,3)
            f.text(str([1826,1851,1907,1946,2026][j]),-1.328,.299,3.231,.371)
            f.text('UCL  /  BLOOMSBURY',-1.313,.31,2.802,.107)
            for k in range(8):f.b('Exhibition text',-1.359,.312,2.624-.071*k,1.163-.033*(k%3),.009,.021,'wLinen')
            if j%2==0:bench(f.at(0,.342),2.58,G)
        for y in (8.392,19.209):
            if not north and y>14:continue
            downlights(side*13.175,y,4.995,11,side*3.203,0)
        f=A(-11.981 if north else 11.981,Y,-pi/2 if north else pi/2)
        frame(f,4.797,G,4.583,'oakLight')
        sign(f,'Octagon    /    Main Library',4.638,3.247,'wViolet',.167)
        for j in (-1,1):
            column(*f.p(j*2.471,.141,0)[:2],G,5.036,.138)
        # Internal lining at the cut face of the facade.
        if north:
            slab('Entry passage',-50.588,-50.493,6.97,22.776,G,5.024,'wallIvory')
            lighting('North passage',-48.772,10.452,4.739,318,2.571,4.62)
            sign(A(-48.437,22.589),'North Cloisters',3.898,2.93)
        else:
            slab('Garden approach',28.52,29.36,16.581,23.43,G,5.03,'wallIvory')
            slab('South terminal',47.253,47.389,6.967,9.465,G,5.025,'wallIvory')
            slab('South terminal',47.253,47.389,14.559,23.429,G,5.025,'wallIvory')
            slab('Cased opening head',47.253,47.389,9.465,14.559,4.399,5.025,'wallIvory')
            frame(A(47.237,12.012,-pi/2),4.955,G,4.283,'oakLight')
            sign(A(47.237,12.08,-pi/2),'South Cloisters',4.641,2.93)
    # Coved ceilings and enclosing side walls to the upstairs lobbies.
    group(P+'03 Library / Upper landing')
    for s in (-1,1):
        a,b=sorted((s*5.994,s*11.92))
        slab('Gallery ceiling',a,b,8.69,23.31,10.878,11.078,'plasterWhite')
        for y in (14.684,17.433):downlights(s*7.32,y,10.834,3,s*1.73,0)
    for s in (-1,1):
        for j in range(4):
            volumes(-11.437,14.922+j*1.904,F,pi/2,j) if s==-1 and j>0 else None
    lighting('Upper landing',-8.994,16.414,9.717,493,4.611,4.371)
    slab('Upper east landing ceiling',-4.48,4.48,21.685,26.623,11.538,11.738,'plasterWhite')
    slab('Octagon vestibule ceiling',-5.13,5.13,8.619,9.438,10.866,11.04,'plasterWhite')
def cameras_and_routes():
    camera(40,'Wilkins · open portico',(0,5.481,7.055),(0,15.63,7.71),25)
    camera(41,'Flaxman · the oculus',(-1.066,10.963,7.114),(.23,15.901,8.241),17)
    camera(42,'Donaldson · law reading room',(0,27.972,D+1.641),(0,44.826,D+3.561),21)
    camera(43,'Donaldson · study places',(-4.613,34.53,D+1.546),(2.423,40.186,D+2.344),24)
    camera(44,'Octagon · Two Centuries Here',(4.787,15.831,G+1.604),(-3.612,15.287,G+1.992),20)
    camera(45,'Jeremy Bentham Room · lecture',(0,27.47,B+1.678),(0,49.371,B+2.19),23)
    camera(46,'Garden Room · chamber recital',(44.857,20.042,G+1.696),(35.36,19.571,G+1.349),22)
    camera(47,'Wilkins · North Cloisters',(-45.758,14.396,G+1.634),(-20.17,17.161,G+2.15),25)
    camera(48,'Main Library · gallery stair',(-9.975,16.39,G+1.576),(-9.162,10.496,3.416),19)
    camera(49,'Wilkins · South Cloisters',(28.648,13.047,G+1.621),(13.671,16.71,2.861),24)
    def walk(n,points):route(n,[(x,y,z+1.62) for x,y,z in points])
    law=[(0,22.724,F),(0,24.234,F),(0,26.425,D),(0,29.003,D),(0,34.187,D),(0,45.643,D),(0,50.978,D)]
    walk('Wilkins · Portico to Donaldson',[(0,3.158,F),(0,7.841,F),(0,10.044,F),(1.826,11.847,F),(2.992,13.596,F),(3.68,15.5,F),(3.253,17.396,F),(2.041,19.451,F),(0,21.336,F)]+law)
    walk('Wilkins · North Cloisters to Octagon',[(N,3.43,.015),(N,3.82,.054),(N,4.97,.63),(N,6.536,.652),(N,7.31,G),(N,13.657,G),(-48.63,14.938,G),(-47.201,15.615,G),(-26.589,15.615,G),(-13.235,15.615,G),(-7.743,15.615,G),(-3.298,15.615,G),(0,15.615,G)])
    m=(G+F)/2
    walk('Main Library · Membership to Flaxman',[(-3.341,15.61,G),(-7.88,15.61,G),(-9.684,15.642,G),(-10.44,15.469,G),(-10.476,14.654,G),(-10.257,14.09,G),(-10.056,13.782,G+.169),(-10.056,10.042,m),(-10.042,9.641,m),(-9.821,9.439,m),(-8.236,9.439,m),(-7.962,9.662,m),(-7.962,10.004,m),(-7.962,14.059,F),(-7.962,14.789,F),(-7.544,15.511,F),(-6.27,15.52,F),(-3.638,15.52,F)])
    walk('Jeremy Bentham Room · from Octagon',[(0,15.52,G),(0,22.431,G),(0,23.659,G),(0,24.621,B),(0,26.788,B),(0,36.331,B),(0,48.924,B),(-.647,49.346,B),(-6.425,49.373,B),(-7.501,49.225,B),(-8.182,48.692,B),(-9.32,48.659,B),(-10.389,49.184,B),(-11.583,T,B),(-12.163,T,B),(-13.293,T,.794),(-17.981,T,.794)])
    walk('Wilkins · South Cloisters to Octagon',[(S,2.731,.012),(S,3.518,.076),(S,4.972,.632),(S,6.537,.656),(S,7.345,G),(S,10.585,G),(49.715,11.567,G),(48.837,12.017,G),(47.32,12.017,G),(45.071,12.017,G),(36.124,12.223,G),(30.292,12.323,G),(27.32,13.212,G),(24.191,15.298,G),(21.55,15.579,G),(12.371,15.579,G),(7.231,15.579,G),(3.422,15.58,G),(0,15.58,G)])
    walk('Garden Room · from Japanese Garden',[(31.34,29.183,.706),(31.34,25.264,G),(31.34,22.007,G),(31.34,14.782,G),(31.758,13.771,G),(32.576,13.469,G),(35.206,13.469,G),(36.078,13.961,G),(36.159,15.518,G),(36.159,17.629,G+.023),(37.275,18.236,G+.023),(38.121,19.631,G+.023),(38.121,20.875,G+.023)])
def build():
    R.seed(7712)
    furniture();floors();staircase();octagons();donaldson();jbr();garden_room();cloisters();cameras_and_routes()
