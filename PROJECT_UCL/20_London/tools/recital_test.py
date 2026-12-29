"""Small orthogonal checks and optional perspective projections of the actual unshaded solids."""
from pathlib import Path
import sys,numpy as np
import json,math,argparse,os
from collections import Counter
D=Path(__file__).resolve().parents[1];T=D/'tests';R=D.parent
sys.path[:0]=[str(D/'architecture'),str(R/'19_Campus'),str(R/'04_Scripts'),str(T)]
import recital as r,geo as g
from shapely.geometry import Polygon,Point,LineString
def batches():
    for (key,b,m,sm,bv),(xyz,ii,ff,n)in g.DATA.items():
        x=np.frombuffer(xyz,'f4').reshape(-1,3)
        yield b,key,n,m,x,ii,ff
def verify():
    eps=1.e-8
    shape=Polygon(r.outline())
    assert shape.is_valid and all(Polygon(r.inside(r.outline(),d)).is_valid for d in [.02,.04,.068,.086,.116])
    plan=list(r.scale_plan())
    assert len(plan)==228 and len(set(k for k,_,*a in plan))==88
    wires=[LineString((a[:2],b[:2]))for i,k,a,b,bass in plan]
    clearance=min(q.distance(shape.exterior) for q in wires)
    assert clearance>.11 and all(shape.contains(q) for q in wires)
    # Check winding, nondegeneracy and one-to-one opposite edges in batches.
    info={};volume=0.
    positions=[];nv=0;nf=0
    for b,key,n,m,pts,ids,starts in batches():
        if not b.startswith(r.G):continue
        assert np.isfinite(pts).all()and m in r.PALETTE,(m,b)
        positions.append(pts)
        nv+=len(pts);nf+=len(starts)
        st=np.asarray(starts)
        ids=np.asarray(ids)
        assert st[0]==0 and ids.min()==0 and ids.max()==len(pts)-1
        k=np.arange(len(ids))+1;k[st[1:]-1]=st[:-1];k[-1]=st[-1]
        a,b1=ids.astype('int64'),ids[k].astype('int64')
        assert (a!=b1).all(),(b,n,m)
        aa=a*len(pts)+b1
        assert np.array_equal(np.sort(aa),np.sort(a+b1*len(pts))) and len(set(aa))==len(aa),(b,n,m)
        X=pts[ids].astype('f8')-pts[0]
        cross=np.cross(X,X[k])
        area_vector=np.add.reduceat(cross,st)
        assert np.min(np.linalg.norm(area_vector,axis=1))>1e-9,(b,n,m)
        v=(X[st]*area_vector).sum()/6
        assert v>0,(b,n,m,v)
        volume+=v;info[b]=info.get(b,0)+len(starts)
    xyz=np.vstack(positions).astype(float)
    f=r.Face(*r.ANCHOR)
    rel=(xyz-[f.x,f.y,r.DECK+.002])@np.array([[f.c,f.s,0.],[f.s,-f.c,0.],[0.,0.,1.]])
    assert abs(rel[:,2].min())<.00001
    assert xyz[:,1].min()>75.4 and xyz[:,1].max()<81.
    from shapely import MultiPoint
    poly=MultiPoint(xyz[:,:2]).convex_hull
    route=[(4.448,73.106),(4.453,73.391),(4.453,74.351),(4.379,74.541),
           (4.092,74.626),(3.782,74.641),(3.484,74.651),(3.128,74.621),
           (2.745,74.498),(2.088,74.314),(1.228,74.169),(-.321,74.186),
           (-1.189,74.138),(-1.632,73.981),(-1.895,73.675),(-1.965,73.187)]
    metric=poly.distance(LineString(route))
    assert metric>.9
    # Leave a clean boundary in the 16:9 native frame.
    cover={}
    for k in (2050,2054,2056):
        q=r.api.CAMERAS[k]
        a=np.array(q['eye']);v=np.array(q['target'])-a;v/=np.linalg.norm(v)
        u=np.cross(v,[0.,0.,1.]);u/=np.linalg.norm(u)
        w=np.cross(u,v)
        proj=((xyz-a)@np.stack([u,w]).T)/((xyz-a)@v)[:,None]*q['lens']/36.
        limits=[float(v)for v in np.max(abs(proj),axis=0)]
        cover[k]=limits
        assert limits[0]<.48 and limits[1]<.27,(k,limits)
    return dict(wire_count=len(wires),unison_count=dict(Counter(sum(1 for a,b,c,d,e in plan if a==k)for k in range(88))),
        naturals=52,accidentals=36,wire_edge_clearance_m=round(clearance,4),vertices=nv,faces=nf,frame_bounds=cover,
        volume_sum_cubic_m=round(volume,6),top_m=round(float(rel[:,2].max()),4),case_m=[1.6,round(.3895-shape.bounds[1],5)],
        route_clearance_convex_m=round(metric,4),batches=info)
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--views',default='2050,2051,2052,2053,2054,2055,2056');p.add_argument('--tag',default='recital')
    p.add_argument('--size',default=721,type=int);p.add_argument('--solar',action='store_true')
    p.add_argument('--sample',default=1,type=int);a=p.parse_args()
    f=r.Face(*r.ANCHOR);z=r.DECK+.002
    r.piano(f,z);r.views(f,z)
    result=verify()
    print(result)
    (D/'logs/recital_verify.json').write_text(json.dumps(result,indent=1,ensure_ascii=False))
    if a.views:
        from cornice_draw import draw
        draw(T,D,a,r.api.CAMERAS,batches,r.PALETTE)
if __name__=='__main__':main()
