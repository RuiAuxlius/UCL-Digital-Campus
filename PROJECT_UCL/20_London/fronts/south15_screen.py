"""Anatomy Yard | 2014 aluminium screen, three framed openings.
The punched sheet is actual pierced geometry in reusable folded panels.
The abstract cell pattern is an approximation of the repeating motif in
Survey of London, fig.119. No raster image or published artwork embedded.
"""
from south15_parts import *

def perforated(key,w,h,phase):
    from shapely import Polygon,constrained_delaunay_triangles,get_coordinates
    import numpy as np
    holes=[]
    nx=max(5,round(w/.087));nz=max(5,round(h/.082))
    for i in range(1,nx):
        for j in range(1,nz):
            x=(i+.41*(j%2)-.2)*w/nx
            z=h*j/nz
            # A field of alternating, elongated diamond clusters.
            u=2*pi*x/1.117
            v=2*pi*z/2.54+phase
            y=(.56*abs(sin(v+sin(2*u)*.39))+.48*cos(u+.36*cos(3*v))
               +.33*cos(1.99*u+1.31*sin(v))+.14*cos(u*3.+v*2.))
            if y<.19:continue
            r=min(.0245,.012+.011*(y-.14))
            holes.append([(x+r*cos(-k*tau/7),z+r*sin(-k*tau/7))for k in range(7)])
    outer=[(0,0),(w,0),(w,h),(0,h)]
    poly=Polygon(outer,holes)
    assert poly.is_valid
    # True double-sided, manifold punching. Polygons use local origin at
    # the lower left to preserve numerical precision in close views.
    uv=outer+[p for ring in holes for p in ring]
    ids={p:i for i,p in enumerate(uv)}
    n=len(uv)
    v=[(x,-d,z)for d in (-.017,.003)for x,z in uv]
    fs=[]
    for a,b,c,_ in get_coordinates(constrained_delaunay_triangles(poly)).reshape(-1,4,2):
        ar=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        idx=[ids[tuple(p)]for p in (a,b,c)]
        if ar<0:idx.reverse()
        fs.append(tuple(i+n for i in idx));fs.append(tuple(reversed(idx)))
    for ring in [outer]+holes:
        for a,b in zip(ring,ring[1:]+ring[:1]):
            i,j=ids[a],ids[b]
            fs.append((i,j,n+j,n+i))
    with g.prototype('SG15 screen '+key):
        g.mesh('Aluminium punching',v,fs,M('pearl'))
        # Dark backing louvres and turned edges sit behind the metal face.
        for s in (-1,1):
            B(w*.5+s*(w*.5-.007),-.048,h*.5,.014,.093,h,'alum','Fold')
            B(w*.5,-.056,h*.5+s*(h*.5-.007),w-.031,.113,.014,'alum','Fold')
        B(w*.5,-.125,h*.5,w+.009,.024,h+.009,'greyiron','Screen cavity')
        for k in range(1,int(h/.093)):
            B(.5*w,-.091,.093*k,w-.029,.028,.029,'lead','Louvers')

def windows():
    # Three casements behind the screen. Plan-north corresponds to
    # right in the photograph because the observer looks back along -Y.
    y=-46.404-Y
    for j,(cx,w)in enumerate(((112.007,1.681),(114.37,1.717),(116.62,.985))):
        x=cx-X
        for k,(z,h)in enumerate(((3.17,2.272),(10.498,1.634),(13.099,.937),(15.173,1.107))):
            B(x,-y,z+h/2,w,.164,h,('glass','smoke','greyglass','dusk')[(j+k)%4],'Yard light')
            grid(x,y+.093,w,h,z,4 if w>1.12 else 2,2,'White casement','sash',.036)
            B(x,-y-.088,z+h*.761,w,.073,.055,'ivory','Meeting rail')
            B(x,-y-.053,z-.082,w+.157,.244,.136,'grey','Cill',.007)
            B(x,-y-.043,z+h+.097,w+.196,.241,.153,'brown','Soldier course',.003)
    B(39.246,-18.99,17.497,8.137,.239,.167,'grey','Roof curb')
    # Two dark downpipes and a tall red service riser.
    for cx in (113.109,115.601,117.356):
        x=cx-X
        R((x,-y-.135,.125),(x,-y-.135,17.526),.082,'iron','Rainwater stack',12)
        for j in range(12):
            z=.173+j*1.471
            R((x,-y-.139,z),(x,-y-.139,z+.102),.114,'greyiron','Socket',11)
            B(x,-y-.029,z+.015,.244,.181,.054,'iron','Clamp')
    for j in range(5):
        x=110.033-X+j*.163
        R((x,-y-.226,1.56),(x,-y-.226,17.811),.079,'rust','Painted riser',10)
        for k in range(4):
            B(x,-y-.22,2.04+k*3.98,.174,.205,.064,'lead','Fixing')
    # Plain fire door below the folded right-hand end.
    x=112.947-X
    B(x,-y-.11,1.16,1.563,.116,2.328,'dusk','Door reveal')
    for s in (-1,1):
        B(x+s*.346,-y-.199,1.122,.681,.091,2.187,'ivory','Metal door',.004)
        for z in (.636,1.548):
            B(x+.226*s,-y-.253,z,.193,.02,.595,'smoke','Sight panel')
        B(x+.118*s,-y-.263,1.055,.036,.047,.238,'zinc','Latch')
        B(x+.346*s,-y-.258,.145,.661,.014,.196,'alum','Plate')
    B(x,-y-.296,2.189,1.291,.212,.092,'zinc','Closer')
    for cx in (114.527,115.07,115.613,116.156,116.699):
        B(cx-X,-y-.221,1.159,.512,.133,2.20,'iron','Cabinet')
        for j in range(15):B(cx-X,-y-.306,.351+j*.106,.483,.05,.046,'greyiron','Vent blade')
    # Tall square flue directly to the left of the screen in fig.119.
    # Its silhouette is clear in the photograph; its height is estimated.
    local_box(118.113,120.438,-48.422,-46.182,.01,29.146,'stock','Chimney')
    local_box(118.081,120.473,-48.465,-46.13,28.99,29.207,'coal','Crown')
    local_box(118.073,120.493,-48.483,-46.112,29.204,29.321,'lead','Capping',.012)
    local_box(118.22,120.363,-48.274,-46.334,29.319,29.351,'black','Flue opening')
    for j in range(10):
        local_box(118.094,120.45,-48.443,-46.154,3.891+j*2.669,3.922+j*2.669,'brown','Chimney band')
    for cx in (120.533,120.783):
        x=cx-X
        R((x,-y-.165,1.417),(x,-y-.165,21.866),.08,'alum','Chimney pipe',11)
        for j in range(10):
            B(x,-y-.109,2.69+j*2.054,.204,.283,.061,'casing','Pipe cradle')

def build():
    grp('13 | Anatomy Yard, punched screen')
    windows()
    w=1.115
    A=math.atan2(.657,2.09)
    def point(t,z):
        return (118.1-X-min(t,5*w)-max(t-5*w,0)*cos(A),
                -45.436-Y-max(t-5*w,0)*sin(A),z)
    def panel(key,t,z):
        g.instance('SG15 screen '+key,point(t,z),pi+(A if t>=5*w-.001 else 0.))
    def beam(u,w0,z,h,t,m='alum',n='Back frame'):
        angle=pi+(A if u>=5*w else 0.)
        x,y,_=point(u+w0*.5,z)
        g.box(n,(x-sin(angle)*t*.5,y+cos(angle)*t*.5,z),(w0,t,h),M(m),angle)
    for i in range(3):
        perforated('Top '+str(i),w-.011,1.677,pi*.446+i*1.678)
    for i in range(2):
        perforated('Post '+str(i),.559,1.327,pi*.991+i*1.231)
    perforated('Cill',w-.011,.613,1.222)
    for col in range(7):
        u=col*w
        panel('Cill',u,2.358)
        for i in range(3):
            panel('Top '+str((i+2*(col%2))%3),u,5.655+i*1.689)
        # Structural framing behind the patterned metalwork.
        for z in (2.423,5.684,7.344,9.031,10.633):
            beam(u,w,z,.109,.316)
    for u in (0.,1.816,4.493,6.9):
        for j in range(2):panel('Post '+str(j),u,2.977+j*1.337)
        beam(u,.584,4.315,2.638,.233,'greyiron')
    # Small outer return beyond the last opening.
    beam(7.461,.344,4.294,2.638,.22,'alum')
    for u in (.121,1.975,4.611,7.417):
        px,py,_=point(u,4.)
        B(px,-py+.418,4.323,.179,.703,2.713,'alum','Side return')
    B(40.343,-19.419,2.396,5.572,.974,.114,'alum','Soffit')
    B(40.343,-19.473,10.702,5.585,.964,.11,'zinc','Top')
    for z in (2.38,10.698):beam(5*w,2.238,z,.097,.592,'alum')
    for cx in (114.11,115.64,117.173):
        x=cx-X
        R((x,-19.543,.055),(x,-19.543,2.405),.049,'casing','Frame leg',9)
        R((x,-19.543,1.66),(x+.601,-19.543,2.315),.028,'zinc','Knee brace',8)
    B(112.947-X,-19.509,2.304,.72,.316,.098,'iron','Entrance fitting',.004)
    B(112.947-X,-19.509,2.252,.67,.264,.032,'opal','Entrance light',.004)

