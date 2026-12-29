"""The Great Court. Computed metric shell, no baked mesh or script dependency.

Analytical height field: C.J.K. Williams, Mathematics and Design (2001), pp. 434–440.
The 120:60 staggered topology and fixed-edge smoothing are our own reconstruction.
This is neither a structural calculation nor a shop drawing.
"""
import numpy as np
from math import pi,tau,hypot,sin,cos
import geo as g
R=22.245
E=36.625
N=46.025
S=51.125
EDGE=19.71
CROWN=20.955
def surface(x,y):
    """Williams' z1+z2+z3 evaluated in an east/north frame at the Reading Room."""
    x=np.clip(np.asarray(x,dtype=float),-E+1.e-8,E-1.e-8)
    y=np.clip(np.asarray(y,dtype=float),-S+1.e-8,N-1.e-8)
    r=np.hypot(x,y);s=y/r;c2=(x/r)**2
    u=(E-x,E+x);v=(N-y,S+y)
    outer=(1.-(x/E)**2)*(1.-y/N)*(1.+y/S)
    on_ring=(1.-c2*(R/E)**2)*(1.-s*R/N)*(1.+s*R/S)
    offset=r/R-1.
    a=offset*outer
    b=(1.-R/r)/sum(np.hypot(i,j)/(i*j) for i in u for j in v)
    p=.5*(s*s+s);q=.5*(s*s-s)
    rise=.5*((35.+10.*outer)*c2+24.*p+(15.+24.*outer)*q-1.6)
    skew=-10.*c2+10.*p*p*(1.-3.*a)+2.5*(q*offset)**2
    edge_bend=sum(np.exp(-14.*i/E) for i in u)*(np.exp(-14.*v[0]/N)+np.exp(-14.*v[1]/S))
    return EDGE+(CROWN-EDGE)*outer/on_ring + a*(rise+skew) + b*(.5*(3.5*c2+3.*s*s+.3*s)+1.05*edge_bend)
def network(steps=9):
    """Relax intermediate nodes on an unrolled parameter cylinder. Corner rays
    have more steps than mid-side rays. The mesh retains an unbroken diagonal
    rhythm across the four corner transitions and avoids fan junctions.
    """
    lengths=(34,26,34,26)
    corners=((E,-S),(E,N),(-E,N),(-E,-S),(E,-S))
    bounds=[];outer=[]
    for n,low,a,b in zip(lengths,(16,10,16,10),corners,corners[1:]):
        for j in range(n):
            bounds.append(min(j,n-j,low-j%2))
            outer.append(tuple(u+(v-u)*j/n for u,v in zip(a,b)))
    M=120;last=35
    I,J=np.indices((M,last+1));K=np.array(bounds)[:,None]
    angle=tau*(np.arange(M)-17)/M
    end=np.column_stack((R*np.cos(angle),R*np.sin(angle)))
    outer=np.array(outer)
    t=np.maximum(0.,(J-K)/(last-K))
    xy=outer[:,None,:]*(1.-t[...,None])+end[:,None,:]*t[...,None]
    # An auxiliary rectangular net guides the fairing but is not emitted.
    i,j=np.where((J>K)&(J<last))
    # Uniform stationing is retained on the perimeter and on the reading room.
    # A small extrapolator damps the diagonal creases in the starting net.
    acc=0.
    for _ in range(steps):
        x,y=xy[i,j].T
        h=surface(*xy.transpose(2,0,1));z=h[i,j]
        dx=(surface(x+.002,y)-z)*500.
        dy=(surface(x,y+.002)-z)*500.
        f=1.-.00011*(52.5-j)*2*(y*y)/(x*x+y*y)
        a,b=(i-1)%M,(i+1)%M
        txy=xy[a,j]+xy[b,j]-2.*xy[i,j]+(xy[i,j-1]-xy[i,j])*f[:,None]+(xy[i,j+1]-xy[i,j])*(2.-f[:,None])
        tz=h[a,j]+h[b,j]-2*z+(h[i,j-1]-z)*f+(h[i,j+1]-z)*(2-f)
        normal=(tz-dx*txy[:,0]-dy*txy[:,1])/(1+dx**2+dy**2)
        acc=.73*acc+.159*(txy+np.column_stack((dx*normal,dy*normal)))
        xy[i,j]+=acc
    idx=np.full_like(I,-1)
    use=(J>=K)&((J+I)%2==0)
    idx[use]=np.arange(use.sum())
    vertices=np.column_stack((xy[use],surface(*xy[use].T)))
    triangles=[]
    for a in range(M):
        for u in range(bounds[a],last-1,2):
            for d in (-1,1):
                triangles.append((idx[a,u],idx[(a+d)%M,u+1],idx[a,u+2]))
        if a%2:triangles.append((idx[a,last],idx[(a+1)%M,last-1],idx[(a+2)%M,last]))
    tri=np.asarray(triangles,dtype=np.int32)
    assert tri.shape==(3312,3) and tri.min()>=0
    v0,v1,v2=vertices[tri].transpose(1,0,2)
    cross=np.cross(v1-v0,v2-v0)
    flip=cross[:,2]<0
    tri[flip]=tri[flip,::-1]
    edges,count=np.unique(np.sort(np.vstack([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]]),axis=1),axis=0,return_counts=True)
    vertices=polish(vertices,edges,count)
    assert len(edges)==5058 and count.max()==2 and (count==1).sum()==180 and len(vertices)==1746
    return vertices,tri,edges,count
def polish(v,e,n,steps=126):
    free=np.ones(len(v),bool);free[e[n==1]]=False
    i,j=e.T;avg=np.bincount(e.ravel())
    vel=np.zeros((len(v),2))
    for _ in range(steps):
        a=v[j]-v[i];l=np.linalg.norm(a,axis=1)
        f=a*(.454+.546*(l/2.11)**2-1.09/np.maximum(l,.25))[:,None]
        delta=np.array([np.bincount(i,weights=h,minlength=len(v))-np.bincount(j,weights=h,minlength=len(v))for h in f.T]).T/avg[:,None]
        x,y,z=v.T
        dx=(surface(x+.002,y)-z)*500
        dy=(surface(x,y+.002)-z)*500
        h=(delta[:,2]-delta[:,0]*dx-delta[:,1]*dy)/(1.+dx**2+dy**2)
        vel=.67*vel+.142*(delta[:,:2]+np.column_stack((dx*h,dy*h)))
        v[free,:2]+=vel[free]
        v[:,2]=surface(v[:,0],v[:,1])
    return v
def check(v,t,e,n):
    a,b,c=v[t].transpose(1,0,2)
    l=np.linalg.norm(v[e[:,0]]-v[e[:,1]],axis=1)
    cross=np.cross(b-a,c-a)
    areas=np.linalg.norm(cross,axis=1)*.5
    footprint=cross[:,2].sum()*.5
    target=2*E*(N+S)-30*R*R*sin(tau/60)
    assert abs(footprint-target)<.0001 and np.min(areas)>.063
    return {'interior members':int((n==2).sum()),'internal nodes':len(v)-int((n==1).sum()),'panes':len(t),
        'total m':round(float(l[n==2].sum()),3),'edge limits':[round(float(x),4)for x in (l.min(),l.max())],
        'glass area':round(float(areas.sum()),2),'panel limits':[round(float(x),3)for x in (areas.min(),areas.max())],
        'elevation m':[round(float(x),3) for x in [v[:,2].min(),v[:,2].max()]]}
def roof(f):
    g.group('52 Great Court / 01 • Triangulated roof')
    v,t,e,n=network();check(v,t,e,n)
    vv=[];faces=[]
    for ids in t:
        pts=v[ids]
        c=pts.mean(0)
        start=len(vv)
        for x,y,z in pts*.982+c*.018:vv.append(f.p(x,y,z+.026))
        faces.append((start,start+1,start+2))
    g.mesh('3,312 individually shaped glazing panels',vv,faces,'bmGlass')
    # Each exposed beam receives the mean adjacent facet normal, so the
    # bottom flanges and edge seals follow the turning shell rather than world Z.
    a,b,c=v[t].transpose(1,0,2);nn=np.cross(b-a,c-a)
    normals=np.zeros_like(v)
    for k in range(3):np.add.at(normals,t[:,k],nn)
    normals/=np.linalg.norm(normals,axis=1)[:,None]
    i,j=e.T;axis=v[j]-v[i]
    w=np.cross(normals[i]+normals[j],axis);w/=np.linalg.norm(w,axis=1)[:,None]
    u=np.cross(axis,w);u/=np.linalg.norm(u,axis=1)[:,None]
    for r,key in ((1,'bmZinc'),(2,'bmRoof')):
        sel=n==r;aa=v[i[sel]];bb=v[j[sel]];a=w[sel]*(.134 if r==1 else .068)
        depth=.343 if r==1 else .194
        down=-u[sel]*depth;up=u[sel]*.044
        ring=np.stack((aa-a+down,aa+a+down,aa+a+up,aa-a+up,bb-a+down,bb+a+down,bb+a+up,bb-a+up),axis=1)
        verts=[f.p(*p) for p in ring.reshape(-1,3)]
        faces=[tuple(8*k+h for h in t) for k in range(len(aa)) for t in g.ends(4)]
        g.mesh('Perimeter' if r==1 else '4,878 box members',verts,faces,key)
    g.group('52 Great Court / 02 • Welded nodes')
    for p,norm in zip(v,normals):f.rod(p-.224*norm,p+.039*norm,.103,'bmRoof','Node',6)
if __name__=='__main__':print(check(*network()))

