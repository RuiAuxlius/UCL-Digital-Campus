"""General architectural drafting in metres. Used by the two Bloomsbury studies."""
from math import *
from geo import *


def shape_xz(name,points,y,d,mat,bevel=0):
    """Relief mounted on a wall, x right, z up, viewed facing +y."""
    pts=list(points)
    if sum(x*b-z*a for (x,z),(a,b)in zip(pts,pts[1:]+pts[:1]))>0:
        pts.reverse()
    mesh(name,[(x,v,z)for v in (y-d/2,y+d/2)for x,z in pts],ends(len(pts)),mat,False,bevel)


def swoop(name,points,r,mat,sides=8):
    for a,b in zip(points,points[1:]):beam(name,a,b,r,mat,sides)


def turn(name,x,y,profile,mat,n=36,closed=False,smooth=True):
    """Turned profile from base to crown, optionally returning along the inside."""
    vertices=[(x+r*cos(tau*i/n),y+r*sin(tau*i/n),z)for z,r in profile for i in range(n)]
    faces=[]
    for j in range(len(profile) if closed else len(profile)-1):
        a=j*n;b=(j+1)%len(profile)*n
        for i in range(n):
            k=(i+1)%n
            faces.append((a+i,a+k,b+k,b+i))
    if not closed:faces.extend((tuple(range(n-1,-1,-1)),tuple(range(len(vertices)-n,len(vertices)))))
    mesh(name,vertices,faces,mat,smooth)


def arch(name,x,y,z,r,sag,w,d,mat,n=36):
    pts=[(x+(r+p)*cos(pi*i/n),z+(sag+p)*sin(pi*i/n))for p in [0,w]for i in range(n+1)]
    shape_xz(name,pts[:n+1]+pts[:n:-1],y,d,mat)


def spandrel(name,x,y,z,r,sag,Z,d,mat,n=36):
    points=[(x+r*cos(pi*j/n),z+sag*sin(pi*j/n))for j in range(n+1)]
    shape_xz(name,points+[(x-r,Z),(x+r,Z)],y,d,mat)


def fillet(x,y,w,d,r,steps=5):
    r=min(r,w*.5,d*.5)
    return [(x+sx*(w/2-r)+r*cos(pi*.5*(j+i/steps)),y+sy*(d/2-r)+r*sin(pi*.5*(j+i/steps)))
            for j,(sx,sy)in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))) for i in range(steps+1)]


def plate(name,center,size,r,mat,bev=0,steps=5):
    x,y,z=center;w,d,h=size
    prism(name,fillet(x,y,w,d,r,steps),z-h/2,z+h/2,mat,bev)


def extrusion(name,path,offset,mat):
    """Extrude an ordered planar profile along its normal or a skew axis."""
    pts=list(path)
    # Ensure lower face normal points away from the extrusion direction.
    a,b,c=pts[:3]
    u,v,w=(r-s for r,s in zip(b,a));i,j,k=(r-s for r,s in zip(c,a))
    if (v*k-w*j)*offset[0]+(w*i-u*k)*offset[1]+(u*j-v*i)*offset[2]<0:pts.reverse()
    mesh(name,pts+[tuple(q+d for q,d in zip(p,offset))for p in pts],ends(len(pts)),mat)


def file_card(title,x,y,z,s,mat,angle=0):
    label('Lettering • '+title,title,(x,y,z),s,mat,(pi/2,0,angle),extrude=.00035,bevel=.00006)


def facet(name,points,mat,smooth=False):
    mesh(name,points,[tuple(range(len(points)))],mat,smooth)


def quad_patch(name,grid,mat,smooth=True):
    n=len(grid[0]);m=len(grid)
    mesh(name,[p for row in grid for p in row],
         [(i,i+1,i+n+1,i+n) for j in range(m-1) for i in range(j*n,(j+1)*n-1)],mat,smooth)


def floret(center,dir,length,width,bend,droop,tint,n=9):
    """A folded blade tapering to a point, with two highlights on its central rib."""
    x,y,z=center;u,v=cos(dir),sin(dir)
    grid=[]
    for i in range(n+1):
        t=i/n
        a=length*t**1.28
        w=width*(.008+sin(pi*t)**.62)*(1-.35*t)
        h=z+bend*sin(t*2.)-droop*t*t
        grid.append([(x+u*a-v*w*q,y+v*a+u*w*q,h+w*(.18-.28*abs(q)))for q in (-1,0,1)])
    quad_patch('Folded blade',grid,tint)

