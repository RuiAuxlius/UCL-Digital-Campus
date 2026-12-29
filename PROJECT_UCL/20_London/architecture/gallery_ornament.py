"""Small carved forms shared by the two Wilkins interiors.

Survey of London 19, photos 38–39 (2024), both from below. Lobes, notches,
veins and undercuts are interpreted, not recovered plaster moulds. The red
field and the reading-room dark field are separate from these casts. Keep
each plaster type as a linked source with scale and angle at insertion.
"""
from gallery_common import O, g, pi, tau, sin, cos, hypot, atan2

def ribbon(name,rows,mat,loop=False,reverse=False,smooth=True):
    """Quad lattice. First tangent follows a row, second goes to next row."""
    rows=list(rows)
    n=len(rows[0]);f=[]
    assert min(map(len,rows))==max(map(len,rows))==n and n>1
    for i in range(len(rows)-1):
        for j in range(n if loop else n-1):
            p=i*n+j
            q=i*n+(j+1)%n
            f.append((p,p+n,q+n,q) if reverse else (p,q,q+n,p+n))
    g.mesh(name,[v for row in rows for v in row],f,mat,smooth)

def turning(f,name,section,mat,n=24,flip=False):
    # Profile upwards for a column, downwards for the inside of a well.
    angles=[(cos(j*tau/n),sin(j*tau/n))for j in range(n)]
    ribbon(name,[[f.p(r*c,r*s,z) for c,s in angles] for r,z in section],
           mat,True,flip)

def scallop(q,name,start,length,width,rise,depth,veins,mat,acanthus=False):
    """A flared leaf on +X. Z is projection. Lobes meet at the mid-vein.
    On the corymb the same grid rises up the bell and turns back over itself.
    """
    rows=[]
    for i in range(11):
        t=i*.1
        u=sin(t*pi)
        w=width*(.074+.94*u**.52*(.68+.64*t))
        row=[]
        for j in range(9):
            v=j*.25-1
            side=abs(v)
            if acanthus:
                # Tiers cut into the sides and tip curling down over the bell.
                y=w*v*(1+.191*sin(veins*t*pi-.9*side))
                x=start+depth*(t*t*.49+.58*t**5+u*.39+.082*cos(3*pi*v))
                z=rise+length*(t+.132*(1-cos(t*pi))-.29*t**10-.10*side*u)
            else:
                y=w*v*(1+.061*sin(veins*t*pi+1.5*side))
                x=start+length*t
                z=rise+depth*(.26+.86*u-.21*side+.31*cos(veins*pi*v*.5+2*t)*u-.144*t)
                if side>.99:z-=.18*depth*u
            row.append(q.p(x,y,z))
        rows.append(row)
    ribbon(name,rows,mat,reverse=not acanthus)

def patera(name,n=8,deep=False,compact=False,backing=False):
    """Face out along local +Z, extents about 0.97 times insertion radius."""
    with g.prototype(name):
        if backing:
            # Lotus bosses are bedded into the painted square. Even the
            # small garland has a rounded white rather than spiky outline.
            O.col('Plaster foot',0,0,-.036,.506,.217,'gcTorus',24,.667)
            O.col('Shallow relief bed',0,0,.066,.654,.046,'gcMarl',24,.617)
            if compact:
                O.tor('Quirk at centre',0,0,.133,.351,.036,'gcPearl',24,6)
        for j in range(n):
            q=O.at(a=tau*j/n)
            # Lobed main leaf, a convex roll on its stem, and a smaller tip
            # running into the gap between the main two if this is a large cast.
            scallop(q,'Chased leaf',.116,.847,1.831/n,.024,.117,6 if deep else 4,'glRelief')
            if compact and backing:
                q.ball('Lobe',.702,0,.088,(.264,.224,.084),'glRelief',10,6)
            if not compact:
                for side in (-1,1):
                    q.ball('Fold',.403,side*.089,.134,(.179,.057,.063),'gcPearl',8,4)
                q.rod('Vein',(.269,0,.187),(.719,0,.123),.027,'gcPearl',6,.006)
                t=q.at(a=pi/n)
                scallop(t,'Tip',.205,.552,1.06/n,-.003,.078,4,'gcMarl')
            if deep:
                for k in range(3):
                    x=.581+.115*k
                    for s in (-1,1):
                        q.ball('Crisp edge',x,s*(.167-.016*k),.103,
                               (.102,.084,.074),'glRelief',7,4)
            q.ball('Inner bud',.246*cos(pi/n),.246*sin(pi/n),.172,
                   (.087,.091,.083),'glRelief',7,4)
        O.col('Eye seat',0,0,.159,.261,.08,'gcMarl',20,.248)
        O.tor('Binding',0,0,.218,.176,.04,'gcPearl',20,6)
        O.ball('Heart',0,0,.207,(.145,.145,.114),'glRelief',14,6)

def plant(name,p,nr,nz,phi,radius,thickness=1):
    # Ellipsoid normals matter here, especially at the haunch of the vault.
    # Local +Z faces *into* the room. phi is the azimuth of the outward normal.
    g.instance(name,p,(0,atan2(-nr,-nz),phi),(radius,radius,radius*thickness))

def spiral(q,x,y,z,r,s,mat='gcMarl'):
    """A tapered volute on a local XZ face, looking in the -Y direction."""
    rows=[]
    for i in range(28):
        t=i/27
        a=pi*(.61-3.56*t)
        rad=r*(1-.837*t);tube=r*(.207-.091*t)
        def p(k):
            b=k*tau/6
            u=rad+tube*cos(b)
            return q.p(x+s*u*cos(a),y-tube*sin(b)-.098*t*r,z+u*sin(a))
        rows.append([p(k)for k in range(6)])
    ribbon('Ionic roll',rows,mat,True,s<0)
    q.rod('Eye',(x,y+.078*r,z),(x,y-.247*r,z),.189*r,'gcPearl',9)

def capital(q,mat='gcMarl'):
    """Small Corinthian bell 0.40 m high. Local z=0 is the neck bead."""
    turning(q,'Bell',[(.195,-.033),(.217,-.024),(.221,.006),(.196,.021),
                      (.19,.086),(.212,.203),(.262,.291),(.291,.327)],mat)
    q.tor('Neck bead',0,0,-.02,.208,.014,'gcPearl')
    for i in range(8):
        p=q.at(a=tau*i/8)
        scallop(p,'Acanthus',.187,.163,.08,.02,.078,7,'gcPearl',True)
        scallop(p.at(a=pi/8),'Acanthus',.194,.218,.085,.079,.113,9,mat,True)
    for i in range(4):
        f=q.at(a=pi*.5*i)
        f.b('Abacus lip',0,-.274,.338,.668,.068,.052,'gcPearl',.004)
        for s in (-1,1):
            f.rod('Caulis',(s*.067,-.215,.178),(s*.209,-.272,.31),
                  .033,mat,7,.017)
            spiral(f,s*.247,-.257,.263,.068,s,mat)
        f.ball('Fleuron',0,-.312,.319,(.054,.034,.049),'gcPearl',7,5)
    q.b('Abacus',0,0,.374,.686,.686,.051,'gcMarl',.005)
