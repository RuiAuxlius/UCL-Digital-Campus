"""Compare the highest mesh face at each EA DSM pixel centre, before and
after the work. No smoothing, local datum shift or facade recentring.
The old version includes its pitched roof. The screen sampling stops
before either terminal. Separate peak checks cover the two lanterns.
"""
from pathlib import Path
import json,sys
import numpy as np
T=Path(__file__).resolve().parent
D=T.parent
CACHE=T/'cornice_cells.npz'

def sample():
    # In a separate process so the full rasters never coexist with the
    # wing assembly or the optional CPU projector.
    sys.path.insert(0,str(D/'survey'))
    import topography as topo
    topo.check()
    e,n=topo.en(0,0)
    E,N=np.meshgrid(np.arange(-79,80)+np.floor(e)+.5,np.arange(-79,80)+np.floor(n)+.5)
    X,Y=topo.local(E,N)
    u,v=np.int32(E-528120.),np.int32(183800.-N)
    H=topo.DSM[v,u].astype(float)
    B=topo.DTM[v,u].astype(float)
    # Use the open centreline away from the podium as height reference.
    yard=B[(np.abs(X)<7.)&(Y>-22.)&(Y<-14.)]
    peak=np.minimum(np.hypot(X-60.483,Y-14.779),np.hypot(X+60.407,Y-14.885))
    strip=(np.abs(X)>=16.)&(np.abs(X)<=46.)&(Y>=7.)&(Y<22.)
    mask=strip|(peak<2.5)
    print('DTM centre court',len(yard),np.percentile(yard,[5,50,95]),'retained',int(mask.sum()))
    np.savez(CACHE,xy=np.column_stack((X[mask],Y[mask])),height=H[mask],yard=yard)

def heights(batches,xy):
    from scipy.spatial import cKDTree
    from cornice_walk import inside
    tree=cKDTree(xy)
    top=np.full(len(xy),-np.inf)
    for title,proto,label,mat,V,fc,st in batches():
        if not title.startswith('03 Wilkins / '):continue
        if V[:,2].max()<12.50:continue
        ids=np.frombuffer(fc,'i4');sta=np.frombuffer(st,'i4')
        u=V[ids].astype(float)
        A=np.minimum.reduceat(u,sta,axis=0)
        B=np.maximum.reduceat(u,sta,axis=0)
        nz=(B[:,2]>12.5)&((B[:,0]-A[:,0])>1.e-5)&((B[:,1]-A[:,1])>1.e-5)
        idx=np.flatnonzero(nz)
        if not len(idx):continue
        q=tree.query_ball_point(((A+B)/2)[idx,:2],np.max((B-A)[idx,:2]/2,axis=1),p=np.inf)
        for j,near in zip(idx,q):
            if not near:continue
            k=np.asarray(near)
            k=k[(np.logical_and(xy[k]>=A[j,:2],xy[k]<=B[j,:2])).all(1)&(top[k]<B[j,2])]
            if not len(k):continue
            poly=u[sta[j]:sta[j+1]if j+1<len(sta)else len(u)]
            h=inside(poly[:,:2],xy[k])
            if not h.any():continue
            k=k[h]
            n=np.cross(poly-poly[0],np.roll(poly,-1,axis=0)-poly[0]).sum(0)
            if abs(n[2])<1.e-10:continue
            z=poly[0,2]-(xy[k]-poly[0,:2])@n[:2]/n[2]
            top[k]=np.maximum(top[k],z)
    return top

def survey(batches):
    with np.load(CACHE)as v:
        xy=v['xy'];z=v['height'];yard=v['yard']
    return xy,z,yard,heights(batches,xy)
def report(batches,samples):
    xy,z,yard,old=samples
    new=heights(batches,xy)
    x,y=xy.T
    datum=np.median(yard)
    real=z-datum
    A=np.column_stack((real,old,new))
    def measure(v):
        err=v[:,1:]-v[:,0:1]
        return dict(n=len(v),mean_absolute_error=np.abs(err).mean(0).round(3).tolist(),
            median_absolute_error=np.median(abs(err),0).round(3).tolist(),
            rms=np.sqrt((err**2).mean(0)).round(3).tolist(),
            median_bias=np.median(err,axis=0).round(3).tolist())
    result=dict(source='survey/dsm.tif and survey/dtm.tif via OSTN15. Datum from open court cells, no per-roof correction.',
              vertical_datum_ODN=round(float(datum),4),yard_cells=len(yard),yard_5_95=np.percentile(yard,[5,95]).round(3).tolist(),
              column_order=['DSM relative to court','earlier geometry','revised geometry'],
              measurements_for=['earlier geometry','revised geometry'],profile_axis='Local Y. One metre strips. Only pixels with 16 ≤ |X| ≤ 46.')
    sel=(abs(x)<47.)&(y>=7)&(y<22)
    missing=sel&(~np.isfinite(A).all(axis=1))
    if missing.any():
        print('No mesh at',xy[missing][:5])
        raise ValueError('Uncovered roof cell')
    def qstrip(mask):
        rows=[]
        for i in range(7,22):
            v=A[mask&(y>=i)&(y<i+1)]
            stats=np.median(v,0)
            rows.append(dict(bin=i,n=len(v),median=stats.round(3).tolist(),
                surface_10_90=np.percentile(v[:,0],[10,90]).round(3).tolist()))
        return rows
    result['combined']=measure(A[sel])
    print('Both ranges',result['combined'])
    for s,key in ((-1,'North'),(1,'South')):
        S=sel&(x*s>0)
        lamp=(abs(x)>54)&(s*x>0)
        result[key]=dict(profile=qstrip(S),statistics=measure(A[S]),
                         peak_in_2_5m_radius=[float(u) if np.isfinite(u) else None for u in A[lamp].max(0).round(3)],lantern_cells=int(lamp.sum()))
        print(key,result[key]['statistics'],result[key]['peak_in_2_5m_radius'])
        for v in result[key]['profile']:print(v['bin'],*v['median'])
    (D/'research/cornice_levels.json').write_text(json.dumps(result,indent=2,ensure_ascii=False,allow_nan=False))
    return result['combined']

if __name__=='__main__':sample()
