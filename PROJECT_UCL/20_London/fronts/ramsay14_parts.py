"""Ramsay Hall. Metres, X along Maple towards Whitfield, Y towards Grafton Way.
P is a wall whose local coordinates are distance along wall, distance out and Z.
"""
from form import *
from titling import glyph as _glyph

G=.938                       # raised court / London entrance
B=-2.810                     # lower ground
H=4.215                      # study-bedroom landing
T=(G+H)/2
S=(G+B)/2
MA={}
def paint(kind,**palette):
    for k,c in palette.items():
        colors['ra14'+k]=c
        MA['ra14'+k]=kind
paint('concrete',soffit='cfcbc2', deck='918f87',kerb='bdbab1')
paint('stone',cream='e4ddc8',granite='b9ad95',terrazzo='d2c8b1')
paint('brick',stock='977057',clinker='8c6850',buff='b4926f',fired='976352',chalk='b8ab91')
paint('brickUnit',sand='b9a183',sandB='c6af90',sandC='a58c70',brown='866c59',plinth='52433e')
paint('paving',flag='999790',grit='767574',quarry='635450',quarryB='604f48',quarryC='685854',darkTile='584c46')
paint('paint',skim='e7e2d5',white='e5e7e4',warm='efebdf',blue='244e84',ink='212338',
      seam='abafa8',navy='21355a',signal='387ba0',saffron='e18d32',pale='cccabe',
      blush='e1cdc0',linoleum='64757d',slip='414854',tar='303338',dust='b5b6b2',
      leaf='58745a',leaf2='838c59',copper='bc7660',cherry='b8453f',plum='9a2963',sage='adb6a7')
paint('metal',mullion='deded8',zinc='a2a6a4',nickel='969ea2',bead='a4a39b',bronze='8f7860',rubber='2d3033',
      enamel='e1ded4',steel='7b7e7d',mesh='428775',fold='549f87',rail='353939',fin='495958')
paint('wood',oak='854c31',maple='c09b73',walnut='532e22',sap='996044',stain='442722',ash='b48459')
paint('window',slate='465359',mist='777d78',shade='3d4546',teal='5d7277')
paint('glass',glaze='bfd3d3')
paint('light',opal='ffefd0',screen='c5dbed')
paint('sign',vellum='f6f4e8',paper='ebebdf',char='303237',gold='eda93f')
paint('fabric',felt='213556',lime='bdc74b',carpet='485460',mat='555556',denim='59778b',rose='b43966',cyan='2d99ac',
      blind='c6bcad',linen='dbd7ce',peach='bd9c92',cork='ad8159')

def group(n): g.group('174 Ramsay / '+n)

class P:
    __slots__=('x','y','a','c','s')
    def __init__(self,x=0,y=0,a=0):
        self.x=x; self.y=y; self.a=a; self.c=cos(a); self.s=sin(a)
    def p(self,x=0,d=0,z=0):
        return self.x+self.c*x+self.s*d,self.y+self.s*x-self.c*d,z
    def sub(self,x=0,d=0,a=0):
        return P(*self.p(x,d)[:2],self.a+a)
    def b(self,x,d,z,w,t,h,m,n='Section',r=0):
        if min(w,t,h)>1e-6:g.box(n,self.p(x,d,z),(w,t,h),'ra14'+m,self.a,r)
    def r(self,l,u,d,z0,z1,t,m,n='Wall',r=0):
        self.b((l+u)/2,d,(z0+z1)/2,u-l,t,z1-z0,m,n,r)
    def rod(self,a,b,r,m,n='Rail',N=8,r2=None):
        g.beam(n,self.p(*a),self.p(*b),r,'ra14'+m,N,r2)
    def post(self,x,d,z0,z1,r,m,n='Post',N=16,r2=None):
        g.cyl(n,self.p(x,d,(z0+z1)/2),r,z1-z0,'ra14'+m,N,r2)
    def poly(self,uv,d0,d1,m,n='Fold'):
        if sum(a*e-b*c for (a,b),(c,e) in zip(uv,uv[1:]+uv[:1]))<0:uv=uv[::-1]
        g.mesh(n,[self.p(u,d,v) for d in (d0,d1) for u,v in uv],g.ends(len(uv)),'ra14'+m)
    def title(self,x,d,z,txt,h,m='char',track=.005,depth=.003,lim=None):
        """Geometrically traced small signs, h is cap height. z is optical centre."""
        keys=[_glyph(False,c) for c in txt]
        width=sum(k[0] for k in keys)+track*(len(txt)-1)
        em=min(h/.7,lim/width if lim else h/.7)
        loc=x-width*em/2
        for adv,vs,fs in keys:
            if fs:g.mesh(txt,[self.p(loc+u*em,t,z-.348*em+v*em) for t in (d,d+depth) for u,v in vs],fs,'ra14'+m)
            loc+=em*(adv+track)
    def slot(self,name,x,d,z,scale=(1.,1.,1.)):
        g.instance('R14 '+name,self.p(x,d,z),self.a,scale)
    def frame(self,x,d,z,w,h,bar,deep,m,n='Frame'):
        for j in (-1,1):
            self.b(x+j*(w-bar)/2,d,z,bar,deep,h,m,n)
            self.b(x,d,z+j*(h-bar)/2,w-2*bar,deep,bar,m,n)

A=P()
def sl(x0,x1,y0,y1,z0,z1,m,n='Partition',b=0):
    A.b((x0+x1)/2,-(y0+y1)/2,(z0+z1)/2,x1-x0,y1-y0,z1-z0,m,n,b)

def downlight(x,y,z,r=.091):
    A.post(x,-y,z-.017,z+.002,r,'nickel','Bezel',20)
    A.post(x,-y,z-.019,z-.016,r*.83,'rubber','Gasket',20)
    A.post(x,-y,z-.023,z-.018,r*.77,'opal','Diffuser',20)

def soffit(x0,x1,y0,y1,z,m='warm',pitch=.6):
    # A suspended ceiling. Recess the perimeter and maintain distinct shadow gaps.
    sx=x1-x0; sy=y1-y0
    sl(x0,x1,y0,y1,z+.007,z+.078,'seam','Ceiling')
    nx=max(1,round(sx/pitch)); ny=max(1,round(sy/pitch))
    for i in range(nx):
        for j in range(ny):
            A.b(x0+(i+.5)*sx/nx,-y0-(j+.5)*sy/ny,z+.003,sx/nx-.008,sy/ny-.008,.008,m,'Mineral tile',.001)
    for s in (-1,1):
        A.b((x0+x1)/2,-(y0+y1+s*(sy-.034))/2,z,sx,.034,.027,'white','Edge trim')
        A.b((x0+x1+s*(sx-.034))/2,-(y0+y1)/2,z,.034,sy,.027,'white','Edge trim')

def tubes(x,y,z,w=1.17,l=.225):
    A.b(x,-y,z-.033,w,l,.069,'white','Prismatic fitting',.008)
    A.b(x,-y,z-.077,w-.043,l-.029,.023,'opal','Diffuser',.007)
    for side in (-1,1): A.b(x+side*(w-.071)*.5,-y,z-.081,.012,l-.018,.022,'nickel','Clip')

def heel(p,w,z=G,m='warm'):
    p.b(0,.009,z+.047,w,.021,.094,m,'Skirting',.003)
    p.b(0,.019,z+.01,w,.019,.02,m,'Cove',.004)

def board(p,z,w,h,caption,m='navy',ink='paper',size=.061):
    p.b(0,.008,z,w,.017,h,m,'Enamel plate',.003)
    p.title(0,.017,z,caption,size,ink,lim=w-.052)
    for i in (-1,1):
        p.rod((i*(w/2-.016),.014,z),(i*(w/2-.016),.019,z),.0041,'nickel','Pin')

def pull(p,x,d,z,h=.31,m='nickel',r=.013):
    for i in (-1,1):
        zz=z+i*(h/2-.026)
        p.rod((x,d-.002,zz),(x,d+.007,zz),2.15*r,m,'Escutcheon',14)
        p.rod((x,d,zz),(x,d+.06,zz),r,m,'Return',12)
    p.rod((x,d+.061,z-h/2),(x,d+.061,z+h/2),r,m,'Pull handle',14)

def paper(p,x,d,z,w=.148,h=.210,m='navy',k=0):
    # Generic colour blocks and rules. No real notices or names are transcribed.
    p.b(x,d,z,w,.003,h,'paper','Notice')
    p.b(x,d+.002,z+.312*h,w*.848,.002,h*.21,m,'Printed heading')
    for i in range(4):
        b=(.75-.27*((i+2*k)%4==0))*w
        p.b(x-.377*w+b/2,d+.002,z+h*(.089-i*.092),b,.0018,h*.019,'char','Rule')
    p.b(x,d+.003,z-.353*h,.759*w,.001,h*.092,'dust','Block')

def tray(p,x,d,z,w,h,count,rows,m='walnut',window='glaze',bar=.06,t=.075):
    p.frame(x,d,z,w,h,bar,t,m,'Borrowed light')
    dx=(w-bar)/count; dz=(h-bar)/rows
    for i in range(1,count):p.b(x+(i-count/2)*dx,d,z,bar,t,h-2*bar,m,'Mullion')
    for j in range(1,rows):p.b(x,d+.001,z+(j-rows/2)*dz,w-2*bar,t-.001,bar,m,'Transom')
    for i in range(count):
        for j in range(rows):
            p.b(x+(i-(count-1)/2)*dx,d-.004,z+(j-(rows-1)/2)*dz,dx-bar,.012,dz-bar,window,'Pane')

