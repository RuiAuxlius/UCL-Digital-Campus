"""Project UCL | geometry kernel. All locations in metres in the portico frame.
Batch by component and finish. Mesh libraries have independent local origins.
"""
from math import pi,cos,sin,sqrt,tau
from contextlib import contextmanager
from collections import defaultdict
from array import array
import math
DATA={}; REFS=[]; TEXT=[]; GROUP='00 Datum'; PROTO=None
def group(name):
    global GROUP
    GROUP=name
@contextmanager
def prototype(name):
    global PROTO,GROUP
    old=PROTO,GROUP
    PROTO=name;GROUP=name
    try:yield
    finally:PROTO,GROUP=old
def instance(name,location,rot=0,scale=(1,1,1)):
    REFS.append((PROTO,GROUP,name,location,rot,scale))
def xyz(rot):
    return (0,0,rot) if isinstance(rot,(float,int)) else rot
def matrix(rot):
    a,b,c=xyz(rot);u,v=cos(a),sin(a);p,q=cos(b),sin(b);m,n=cos(c),sin(c)
    return (p*m,v*q*m-u*n,u*q*m+v*n,p*n,v*q*n+u*m,u*q*n-v*m,-q,v*p,u*p)
def rotate(verts,center,rot=0):
    x,y,z=center
    if not rot:return [(i+x,j+y,k+z) for i,j,k in verts]
    a,b,c,d,e,f,g,h,l=matrix(rot)
    return [(a*i+b*j+c*k+x,d*i+e*j+f*k+y,g*i+h*j+l*k+z) for i,j,k in verts]
def mesh(name,verts,faces,mat,smooth=False,bevel=0):
    key=(PROTO,GROUP,mat,smooth,round(bevel,4))
    if key not in DATA:DATA[key]=(array('f'),array('i'),array('i'),name)
    pos,ids,starts,_=DATA[key];offset=len(pos)//3
    for v in verts:pos.extend(v)
    for face in faces:
        starts.append(len(ids));ids.extend(offset+i for i in face)
CUBE=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def box(name,center,size,mat,rot=0,bevel=0):
    a,b,c=[abs(x)*.5 for x in size]
    vs=[(-a,-b,-c),(a,-b,-c),(a,b,-c),(-a,b,-c),(-a,-b,c),(a,-b,c),(a,b,c),(-a,b,c)]
    mesh(name,rotate(vs,center,rot),CUBE,mat,False,min(bevel,a*.48,b*.48,c*.48))
def cyl(name,center,radius,height,mat,n=24,r2=None):
    x,y,z=center
    if r2 is None:r2=radius
    vs=[(x+r*cos(tau*i/n),y+r*sin(tau*i/n),z+h) for r,h in [(radius,-height/2),(r2,height/2)] for i in range(n)]
    mesh(name,vs,ends(n),mat)
def ends(n):
    return [tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
def beam(name,a,b,radius,mat,n=8,r2=None):
    x,y,z=[j-i for i,j in zip(a,b)];l=sqrt(x*x+y*y+z*z)
    if l<1e-6:return
    if r2 is None:r2=radius
    m=math.atan2(y,x);p=math.acos(max(-1,min(1,z/l)))
    vs=[(r*cos(tau*i/n),r*sin(tau*i/n),h) for r,h in [(radius,0),(r2,l)] for i in range(n)]
    mesh(name,rotate(vs,a,(0,p,m)),ends(n),mat)
def sphere(name,center,scale,mat,n=12,rings=8):
    if isinstance(scale,(float,int)):scale=(scale,)*3
    x,y,z=center;a,b,c=scale;vs=[];faces=[]
    for j in range(1,rings):
        r=sin(pi*j/rings);h=-cos(pi*j/rings)
        vs.extend((x+a*r*cos(tau*i/n),y+b*r*sin(tau*i/n),z+c*h) for i in range(n))
    q=len(vs);vs.extend([(x,y,z-c),(x,y,z+c)])
    for i in range(n):
        k=(i+1)%n;faces.extend([(q,k,i),(q+1,q-n+i,q-n+k)])
        for j in range(rings-2):
            s=j*n;faces.append((s+i,s+k,s+k+n,s+i+n))
    mesh(name,vs,faces,mat,True)
def torus(name,center,major,minor,mat,n=40,m=8):
    x,y,z=center;vs=[];fs=[]
    for i in range(n):
        for j in range(m):
            r=major+minor*cos(tau*j/m);vs.append((x+r*cos(tau*i/n),y+r*sin(tau*i/n),z+minor*sin(tau*j/m)))
            k=(i+1)%n;h=(j+1)%m;fs.append((i*m+j,k*m+j,k*m+h,i*m+h))
    mesh(name,vs,fs,mat,True)
def label(name,text,center,size,mat,rot=(pi/2,0,0),**opts):
    TEXT.append((PROTO,GROUP,name,text,center,size,mat,rot,opts))
def prism(name,poly,z0,z1,mat,bevel=0):
    if len(poly)<3:return
    if sum(x*v-y*u for (x,y),(u,v) in zip(poly,poly[1:]+poly[:1]))<0:poly=poly[::-1]
    mesh(name,[(x,y,z) for z in [z0,z1] for x,y in poly],ends(len(poly)),mat,False,bevel)
def compile_scene(resolve):
    import bpy,numpy as np
    colls={};libs={}
    def coll(name,p=None):
        if p:
            if p not in libs:libs[p]=bpy.data.collections.new('Asset · '+p)
            return libs[p]
        parent=bpy.context.scene.collection
        parts=name.split(' / ')
        for j,part in enumerate(parts):
            uid=tuple(parts[:j+1])
            if uid not in colls:
                colls[uid]=bpy.data.collections.new(part);parent.children.link(colls[uid])
            parent=colls[uid]
        return parent
    nf=0
    for key in list(DATA):
        p,g,mat,smooth,bevel=key;pos,indices,starts,name=DATA.pop(key)
        if not len(starts):continue
        me=bpy.data.meshes.new(str(name)+' • '+mat)
        me.vertices.add(len(pos)//3);me.vertices.foreach_set('co',pos)
        me.loops.add(len(indices));me.loops.foreach_set('vertex_index',indices)
        me.polygons.add(len(starts));me.polygons.foreach_set('loop_start',starts)
        me.polygons.foreach_set('use_smooth',np.full(len(starts),bool(smooth),dtype=bool))
        me.update(calc_edges=True)
        ob=bpy.data.objects.new(me.name,me);coll(g,p).objects.link(ob)
        me.materials.append(resolve(mat));ob['finish']=mat
        if bevel>0:
            mod=ob.modifiers.new('Dressed edge','BEVEL');mod.width=bevel;mod.segments=2;mod.limit_method='ANGLE';mod.harden_normals=True
        nf+=len(starts)
    for p,g,name,txt,center,size,mat,rot,opts in TEXT:
        fo=bpy.data.curves.new(name,'FONT');fo.body=txt;fo.align_x='CENTER';fo.align_y='CENTER';fo.size=size
        fo.extrude=opts.get('extrude',.004);fo.bevel_depth=opts.get('bevel',.00045);fo.bevel_resolution=1;fo.resolution_u=6
        ob=bpy.data.objects.new(name,fo);coll(g,p).objects.link(ob);fo.materials.append(resolve(mat))
        ob.location=center;ob.rotation_euler=xyz(rot)
    for p,g,n,loc,r,scale in REFS:
        ob=bpy.data.objects.new(n,None);coll(g,p).objects.link(ob);ob.instance_type='COLLECTION';ob.instance_collection=libs[n]
        ob.empty_display_size=.24;ob.location=loc;ob.rotation_euler=xyz(r);ob.scale=(scale,)*3 if isinstance(scale,(int,float)) else scale
    print('GEOMETRY',nf,'unique faces',len(libs),'prototypes',len(REFS),'instances',len(colls),'collections',flush=True)
    return colls
