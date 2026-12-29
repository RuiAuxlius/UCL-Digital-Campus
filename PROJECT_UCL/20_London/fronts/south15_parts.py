"""Gower Street South Gate | stone, metal, timber. Drawing units are metres.
The jamb centre is zero. Y along the walk towards campus, Z vertical,
D the distance towards the observer, along negative Y on the street face.
"""
from form import *
from titling import glyph

X = 74.97
Y = -65.365
AXIS = (X,Y)
RAND = random.Random(1923)
MATERIALS = {}
def palette(family,**entries):
    for key,s in entries.items():
        colors['sg15'+key]=s
        MATERIALS['sg15'+key]=family

palette('stone',portland='e0dbce',ashlar='d6d2c5',cool='cfcbc3',pale='e8e5d8',
        drip='ada594',grey='aca795',flint='8c887b',mud='77756b',clunch='c5baa7')
palette('brick',stock='977661',russet='855545',coal='6b5248',chalk='b39c80',brick='98624f')
palette('brickUnit',sienna='976557',brown='725143',buff='a57b5f',yellow='b08f6f')
palette('concrete',plinth='979082',render='cabda6',cob='b3aa98',beam='b9b49d',kerb='a6a396')
palette('metal',iron='282828',wire='312e2c',lead='696a66',black='1e2224',bolt='42312b',
        zinc='87918b',alum='b5b6af',pearl='dbd9ce',copper='69543e',brass='b59264',
        gilt='c9a674',antique='987a50',umber='43362d',casing='7b7b70',green='476b63',
        greyiron='454c4c',rust='794732',bronze='705448',oxide='49372f')
palette('wood',oak='693f38',wine='522d2b',rose='75453d',bark='392321',edge='72463d',bar='452e29')
palette('paint',joint='736e61',warm='d2c8b2',cream='ece6d8',ivory='d9d4c5',oakpaint='96755e',
        turquoise='287372',olive='465954',oxblood='69352d',ash='a99e88',groove='877e6d',
        salt='c8bfa9',ink='37332e',drain='202325',sash='e7e3d6',navy='293d51',moss='656648')
palette('sign',night='202629',incise='484136',vcut='73634f',enamel='eee7d5',
        ochre='bb954b',azure='176eaa',red='a94531',leaf='377261')
palette('paving',seam='585450',wet='767368',york='9b9079',flag='a09580',tile='8b8375',
        grit='887f72',buffstone='9b896f',road='575454',asphalt='655f57',sett='79746c')
palette('window',smoke='455259',glass='586663',sky='748381',dusk='414843',greyglass='596165')
palette('glass',clear='adbcb9')
palette('light',opal='ffebcc',lamp='f2edd9',pilot='8cdeb5')

def grp(s):g.group('176 South Gate / '+s)
def M(m):return 'sg15'+m
def run(x,d,a,b,w,t,m,n='Bed',r=0):
    if b-a>1e-5:box(x,d,.5*(a+b),w,t,b-a,M(m),n,r)
def W(l,r,f,d,a,b,m,n='Joint',bevel=0):
    wall(l,r,f,d,a,b,M(m),n,bevel)
def B(x,d,z,w,t,h,m,n='Stone',b=0):
    box(x,d,z,w,t,h,M(m),n,b)
def R(p,q,r,m,n='Rail',N=8,r2=None):
    line(p,q,r,M(m),n,N,r2)
def V(x,d,z,r,m,n='Boss',seg=9,rs=5):
    dot(x,d,z,r,M(m),n,seg,rs)
def escutcheon(x,d,z,r,t,m,n='Boss',N=16,r2=None):
    R((x,d,z),(x,d+t,z),r,m,n,N,r2)
def solid(poly,d0,d1,m,n,b=0):
    extrude(poly,d0,d1,M(m),n,b)
def crown(x,z,r,R0,u,v,d0,d1,m,n='Moulded arc',steps=12):
    # A watertight annular sector with a quadrilateral top and bottom.
    a=[u+i*(v-u)/steps for i in range(steps+1)]
    pts=[(x+cos(w)*radius,-d,z+sin(w)*radius)
         for w in a for d,radius in [(d0,r),(d1,r),(d1,R0),(d0,R0)]]
    faces=[(0,1,2,3),(4*steps+3,4*steps+2,4*steps+1,4*steps)]
    for j in range(0,4*steps,4):
        faces.extend((j+i,j+i+4,j+(i+1)%4+4,j+(i+1)%4) for i in range(4))
    # Parametric tangent = +Z at zero, ring cross-section goes -Y then +X.
    g.mesh(n,pts,[tuple(reversed(k))for k in faces],M(m))
def piece(x0,z0,x1,z1,w,d0,d1,m,n,b=0):
    l=math.hypot(x1-x0,z1-z0);dx=(z0-z1)*w/(2*l);dz=(x1-x0)*w/(2*l)
    solid([(x0+dx,z0+dz),(x1+dx,z1+dz),(x1-dx,z1-dz),(x0-dx,z0-dz)],d0,d1,m,n,b)
def local_box(x0,x1,y0,y1,z0,z1,m,n='Block',r=0):
    W(x0-X,x1-X,Y-y1,Y-y0,z0,z1,m,n,r)
def grid(x,y,w,h,d,c,r,n='Muntins',mat='sash',radius=.018):
    # Facing the rear courtyard. c,r clear lights in each direction.
    for i in range(c+1):B(x-w/2+w*i/c,-y,d+h*.5,radius if 0<i<c else radius*1.7,.026,h,mat,n)
    for j in range(r+1):B(x,-y,d+h*j/r,w,.027,radius if 0<j<r else radius*1.7,mat,n)

