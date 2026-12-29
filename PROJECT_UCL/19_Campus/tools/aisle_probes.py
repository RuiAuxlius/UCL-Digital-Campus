"""Preflight aisle solids in a facility module without importing Blender.
Checks exact intersections with vertical body probes at the centre and offsets.
Mesh prototypes use conservative enclosing XY boxes. Area lights and text ignored.
"""
from pathlib import Path
from math import ceil,dist
import sys,json
D=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(D))
sys.path.insert(0,str(D.parent/"04_Scripts"))
import campus_api as cap, geo as g
import importlib
import numpy as np
pieces=[];inst={}
def capture(name,verts,faces,material,*more):
    verts=list(verts)
    v=np.array(verts);mi=v.min(axis=0);ma=v.max(axis=0)
    if g.PROTO:
        a,b=inst.get(g.PROTO,(mi,ma));inst[g.PROTO]=(np.minimum(a,mi),np.maximum(b,ma))
        return
    pieces.append((mi,ma,name,g.GROUP,verts,faces))
def run(module,log):
    m=importlib.import_module(module)
    original=g.mesh
    direct = getattr(m,'mesh',None)
    g.mesh=capture
    if direct is not None:m.mesh=capture
    try:
        m.build()
    finally:
        g.mesh=original
        if direct is not None:m.mesh=direct
    examine(log)
def examine(log):
    for _,group,name,p,r,scale in g.REFS:
        lo,hi=inst[name]
        if isinstance(scale,(int,float)):scale=(scale,)*3
        vs=g.rotate([(x*scale[0],y*scale[1],z*scale[2]) for z in (lo[2],hi[2]) for x,y in ((lo[0],lo[1]),(hi[0],lo[1]),(hi[0],hi[1]),(lo[0],hi[1]))],p,r)
        v=np.array(vs);pieces.append((v.min(axis=0),v.max(axis=0),name,group,vs,g.CUBE))
    low=np.array([q[0] for q in pieces]);high=np.array([q[1] for q in pieces])
    def intersections(x,y,piece):
        _,_,_,_,vs,fs=piece
        for face in fs:
            for j in range(1,len(face)-1):
                a,b,c=(vs[k] for k in (face[0],face[j],face[j+1]))
                u,v=x-a[0],y-a[1];d,e=b[0]-a[0],b[1]-a[1];f,h=c[0]-a[0],c[1]-a[1];det=d*h-e*f
                if abs(det)<1e-8:continue
                s=(u*h-v*f)/det;t=(d*v-e*u)/det
                if s>=-1e-7 and t>=-1e-7 and s+t<=1+1e-7:
                    yield a[2]+s*(b[2]-a[2])+t*(c[2]-a[2])
    result={}
    for title,raw in cap.ROUTES.items():
        points=[]
        for a,b in zip(raw,raw[1:]):
            count=ceil(dist(a,b)/.12)
            for j in range(count):points.append([q+(r-q)*j/count for q,r in zip(a,b)])
        pts=np.array(points)
        warnings=[]
        for i,(mn,mx,name,group,vs,fs) in enumerate(pieces):
            if not ((mn<=pts.max(axis=0)+.29).all() and (mx>=pts.min(axis=0)-1.92).all()):continue
            hits=np.where(((pts[:,0]>=mn[0]-.21)&(pts[:,0]<=mx[0]+.21)&(pts[:,1]>=mn[1]-.21)&(pts[:,1]<=mx[1]+.21)&(pts[:,2]>mn[2]-.222)&(pts[:,2]<mx[2]+1.183)))[0]
            for k in hits:
                x,y,z=pts[k]
                fail=False
                for s,t in [(0,0),(.2,0),(-.2,0),(0,.2),(0,-.2)]:
                    vals=list(intersections(x+s,y+t,pieces[i]))
                    if vals and max(vals)>z-1.18 and min(vals)<z+.219:
                        warnings.append(dict(obstacle=name,at=[round(o,3) for o in (x,y,z)],height=[round(min(vals),3),round(max(vals),3)]));fail=True;break
                if fail:break
        result[title]=dict(samples=len(points),length_m=round(sum(dist(a,b) for a,b in zip(raw,raw[1:])),2),warnings=warnings)
    print(json.dumps(result,ensure_ascii=False,indent=1))
    (D/'logs'/log).write_text(json.dumps(result,ensure_ascii=False,indent=1)+'\n')
