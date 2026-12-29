"""IOE · 20 Bedford Way. Shared parts. Measurements in campus metres.
World X is south along the spine. Y is east towards Bedford Way.
Export geometry stays relative to the midpoint of the automatic doors.
"""
from form import *
from titling import glyph

X0,Y0 = 381.801,235.8385
L3,L4 = .080,3.910
UNIT = (L4-L3)/24.
Z1,Z2=L3+6*UNIT,L3+18*UNIT
DROP=.888
def section(split):
    landing=L3-(DROP if split else 0.)
    riser=(L4-landing)/24.
    return landing,riser,landing+6*riser,landing+18*riser
ang=0.0
foot=[(X0,Y0),(390.85,235.79),(390.85,215.04),(354.70,215.04),(354.70,235.98)]
MATERIALS={}
PALS={
 'concrete':dict(Cast='b4aa97',PaleCast='c4bdad',ColdCast='a59f92',Recess='807969',
                 Cinder='736d60',Tie='948975',Aggregate='c4b69c',Board='bcb5a6',Lime='dbd3c0'),
 'paint':dict(Chalk='e8e5df',White='f2f1ec',Linen='dbd8ce',Grey='a29e98',Inlay='b1aaa1',
              Gasket='181819',Umber='332d2a',Shadow='49423d',Slate='565655',Roof='514f48',
              Sage='52583e',Moss='777442',Ivy='3f573c',Mute='605243'),
 'stone':dict(Terrazzo='867f76',Chip='aaa294',Chip2='685f55',Rubber='a9a8a2',Pewter='797874'),
 'brickUnit':dict(Clay='604339',Loam='523a32',Clinker='694942',Rust='765449',Tile='593e36',Damp='4e3833',
                  Paver='8c6854',Russet='9c7865',Grout='968677',Quarry='805f53'),
 'paving':dict(Flag='c0bcb5',Flag2='b6b0a9',Flag3='c7c3bd',Pale='ccc5b8'),
 'metal':dict(Black='28272a',Lacquer='25252b',Graphite='353439',Anodised='423e3d',
              Bronze='554a44',DarkBronze='3c3530',Cap='66584e',Champagne='78685d',
              Sill='88786b',Sheet='928577',Alloy='b1afaa',Nickel='b9b8b5',
              Brass='ac8955',Steel='777a79',LightSteel='dcdcd6',Iron='555555',Polish='d7d2c8'),
 'wood':dict(Oak='bc9060',Ash='cca97a',Heart='b48754',Maple='c39a6f',End='906542',
             Battens='996449',Slat='966c4d',Walnut='604632',Husk='cba07e'),
 'window':dict(Film='4a5358',Mirror='525e67',Cool='57626b',Tint='3c4447',Office='626263',
               Blind='80796b',Dusk='363d42',Day='65717a',Vestibule='343638'),
 'glass':dict(BlueGlass='a7c2c4',Clear='c0d2ce'),
 'fabric':dict(Coal='3d3b3a',Carpet='575659',Stripe='454244',Leather='a04f3c',Cocoa='56382c',Oat='b99474',
               Saddle='a86548',Felt='637784',Azure='33576c'),
 'light':dict(Opal='fff1d8',Lamp='fff8ec',Wash='d2ecff',Green='3ae3a4',Amber='f3aa44'),
 'sign':dict(Ink='313239',Indigo='233e78',Navy='152d58',Blue='405da0',Paper='fbf8ee',
             Mustard='edc345',Coral='ab493e',Sea='5eb8af',Wine='88283a',BlackInk='212123'),
}
for kind,pal in PALS.items():
    for key,tint in pal.items():
        mat='io14'+key
        assert mat not in MATERIALS
        colors[mat]=tint
        MATERIALS[mat]=kind
MATERIALS.update(io14Terrazzo='terrazzo',io14Aggregate='terrazzo',io14Rubber='linoleum')
def layer(tag):
    g.group('174 IOE / '+tag)
def xyz0(x,y,z):
    return (x-X0,y-Y0,z)
def b(x,y,z,w,d,h,m,n='',r=0.,rot=0.):
    if min(w,d,h)<1e-6:
        raise ValueError((n,m,x,y,z,w,d,h))
    g.box(n or m,xyz0(x,y,z),(w,d,h),'io14'+m,rot=rot,bevel=r)
def span(l,r,f,t,z,Z,m,n='',bevel=0.):
    b((l+r)*.5,(f+t)*.5,(z+Z)*.5,r-l,t-f,Z-z,m,n,bevel)
def c(x,y,z,r,h,m,n='',N=20,r2=None):
    g.cyl(n or m,xyz0(x,y,z),r,h,'io14'+m,N,r2)
def rod(a,d,r,m,n='',N=10,r2=None):
    g.beam(n or m,xyz0(*a),xyz0(*d),r,'io14'+m,N,r2)
def orb(x,y,z,r,m,n='',N=12,k=7):
    g.sphere(n or m,xyz0(x,y,z),r,'io14'+m,N,k)
def xypr(poly,z,Z,m,n='',r=0):
    g.prism(n or m,[(x-X0,y-Y0)for x,y in poly],z,Z,'io14'+m,r)
def bent(x,y,r,a,u,t,z,Z,m,n='',k=16):
    """Faceted glazing or metal trim. Positive angles are counter-clockwise."""
    def pt(A,R):
        return x+R*cos(A),y+R*sin(A)
    for i in range(k):
        s=a+(u-a)*i/k;e=a+(u-a)*(i+1)/k
        xypr([pt(s,r),pt(e,r),pt(e,r-t),pt(s,r-t)],z,Z,m,n)
def wallface(x,y,z,w,h,d,m,n='',out=(0,1),r=0.):
    X,Y=out
    b(x+X*d*.5,y+Y*d*.5,z,w,d,h,m,n,r,atan2(X,-Y))
def letter(x,y,z,txt,size,m='Ink',out=(0,1),depth=.006,tracking=.018,lim=None):
    """Physical outline letters. Origin on back face, z is the baseline."""
    keys=[glyph(False,char)for char in txt]
    w=sum(a for a,_,_ in keys)+tracking*max(0,len(keys)-1)
    if lim and w*size>lim:size=lim/w
    cursor=-w*size*.5
    X,Y=out
    for step,pos,faces in keys:
        if faces:
            vs=[xyz0(x-Y*(cursor+j*size)+q*X,y+X*(cursor+j*size)+q*Y,z+k*size)
                for q in (0,depth)for j,k in pos]
            g.mesh('Raised letters • '+txt,vs,faces,'io14'+m)
        cursor+=(step+tracking)*size
def ucl(x,y,z,w,m='Indigo',out=(0,1)):
    """Raised lettering on a rectangular ceramic tablet, independently drawn."""
    X,Y=out; h=w*.417
    wallface(x,y,z,w,h,.013,m,'IOE blue tablet',out)
    letter(x-Y*w*.06+X*.014,y+X*w*.06+Y*.014,z-.158*w,'UCL',w*.404,'Paper',out,.004,.002)
def arrow(x,y,z,up=0,sgn=1,r=.12,m='Ink',out=(0,1)):
    X,Y=out
    a=atan2(up,sgn)
    def p(u,h):return (x-X*0.0-Y*r*(u*cos(a)-h*sin(a)), y+X*r*(u*cos(a)-h*sin(a)), z+r*(u*sin(a)+h*cos(a)))
    for a1,a2 in [((-.56,0),(.48,0)),((.48,0),(.04,.445)),((.48,0),(.04,-.445))]:
        rod(p(*a1),p(*a2),.057*r,m,'Arrow shaft',6)
def side_prism(p,q,z,Z,h,t,m,n='',r=0.):
    """True vertical cheek, lower edge follows the flight. h is vertical depth."""
    x,y=p; u,v=q; l=math.hypot(u-x,v-y)
    s=(v-y)/l*t*.5; d=(x-u)/l*t*.5
    verts=[xyz0(i+k*s,j+k*d,lvl+a)for k in (-1,1)
        for i,j,lvl,a in ((x,y,z,0),(u,v,Z,0),(u,v,Z,h),(x,y,z,h))]
    g.mesh(n or m,verts,g.CUBE,'io14'+m,False,r)
def dotlight(x,y,z,r=.24):
    c(x,y,z-.004,r+.015,.025,'Alloy','Flush circular bezel',24)
    c(x,y,z-.017,r,.018,'Opal','Opal diffuser',24)
def baffle(x,y,z,w,d,along_y=True):
    b(x,y,z+.005,w,d,.06,'Shadow','Suspended raft')
    n=round((w if along_y else d)/.087)
    for i in range(n):
        p=(i+.5)/n-.5
        b(x+(p*w if along_y else 0),y+(0 if along_y else p*d),z-.055,
          .046 if along_y else w,d if along_y else .046,.079,('Battens','Slat','End','Slat','Slat')[i%5],'Oak acoustic blades')
    for j in range(max(1,n//14)):
        p=(j+.5)/max(1,n//14)-.5
        b(x+(p*w if along_y else 0),y+(0 if along_y else p*d),z-.10,
          .038 if along_y else w*.68,d*.68 if along_y else .038,.024,'Opal','Inset line lighting')

