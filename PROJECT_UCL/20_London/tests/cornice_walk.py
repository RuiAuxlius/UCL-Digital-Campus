"""Camera centreline and floor probes on the two new passages.
Uses the current studio sightline interpolator. Metric polygon checks in
model space. For a whole-campus Blender audit use the studio inspector.
"""
import math, json
import numpy as np
from sightlines import camera

def points(raw):
    f,locations,angles,length,stats=camera(raw)
    frames=np.arange(1,int(f[-1])+1)
    poses=np.array([np.interp(frames,f,xyz)for xyz in locations.T]).T
    return poses,dict(frames=len(poses),metres=round(length,3),**stats)
def inside(poly,P):
    # Crossing number in the stable two-dimensional projection of a face.
    a=poly[:,0];b=poly[:,1];c=np.roll(a,-1);d=np.roll(b,-1)
    X=P[:,0,None];Y=P[:,1,None]
    return ((((b>Y)!=(d>Y)) & (X<(c-a)*(Y-b)/np.where(d!=b,d-b,1.)+a)).sum(1)%2)>0
def planes(P,V):
    U=np.roll(V,-1,axis=0)
    n=np.cross(V-V[0],U-V[0]).sum(0)
    n/=max(np.linalg.norm(n),1.e-15)
    d=(P-V[0])@n
    A=P-n*d[:,None]
    k=np.argmax(np.abs(n))
    j=[(k+1)%3,(k+2)%3]
    mask=inside(V[:,j],A[:,j])
    if not mask.all():
        m=P[~mask,None,:]-V
        edge=U-V
        t=np.clip((m*edge).sum(2)/np.maximum((edge**2).sum(1),1.e-19),0.,1.)
        d[~mask]=np.sqrt(((m-t[:,:,None]*edge)**2).sum(2).min(1))
    return abs(d)
def polygons(batches,lo,hi):
    for title,p,label,m,V,fc,starts in batches():
        a,b=V.min(axis=0),V.max(axis=0)
        if (a>hi).any() or (b<lo).any():continue
        ids=np.frombuffer(fc,'i4');st=np.frombuffer(starts,'i4')
        u=V[ids]
        A=np.minimum.reduceat(u,st,axis=0);B=np.maximum.reduceat(u,st,axis=0)
        mask=np.logical_and(A<=hi,B>=lo).all(1)
        f=np.flatnonzero(mask)
        desc=title+' • '+str(p or label)+' / '+m
        for i in f:
            yield desc,u[st[i]:st[i+1] if i+1<len(st) else len(u)].astype('f8'),A[i],B[i]
def check(P,batches):
    floor=np.where(P[:,1]<3.571,.012,-999.)
    n=len(P);nearest=np.full(3*n,.5);Q=np.concatenate([P,P-(0,0,.59),P-(0,0,1.09)])
    true=0;tested=0;worst={}
    lo=Q.min(0)-(.51,.51,1.711);hi=Q.max(0)+(.51,.51,.51)
    for desc,V,a,b in polygons(batches,lo,hi):
        if b[2]<P[:,2].max()-.04:
            H=np.flatnonzero(np.logical_and(P[:,:2]>=a[:2]-.0001,P[:,:2]<=b[:2]+.0001).all(1))
            if len(H):
                N=np.cross(V-V[0],np.roll(V,-1,axis=0)-V[0]).sum(0)
                if abs(N[2])>1.e-9:
                    idx=H[inside(V[:,:2],P[H,:2])]
                    h=V[0,2]-(P[idx,:2]-V[0,:2])@N[:2]/N[2]
                    floor[idx]=np.maximum(floor[idx],np.where(h<P[idx,2]-.04,h,-999.))
                    true+=len(idx)
        ix=np.flatnonzero(np.logical_and(Q>=a-.501,Q<=b+.501).all(1))
        if not len(ix):continue
        dist=planes(Q[ix],V)
        tested+=len(ix)
        nearest[ix]=np.minimum(nearest[ix],dist)
        if dist.min()<.26:
            k=ix[np.argmin(dist)]
            worst[desc]=(round(float(dist.min()),4),int(k%n)+1,int(k//n),Q[k].round(3).tolist())
    H=P[:,2]-floor
    if worst:print('Near',worst)
    if H.min()<1.465 or H.max()>1.774:
        q=(H<1.465)|(H>1.774)
        print('Range',len(H[q]),P[q][:4],floor[q][:4])
    assert nearest.min()>.186
    assert H.min()>=1.465 and H.max()<=1.774
    return dict(minimum_clearance_capped_at_50cm=nearest.reshape((3,n)).min(axis=1).round(4).tolist(),
        camera_above_floor=[round(H.min(),4),round(H.max(),4)],assumed_yard_samples=int((P[:,1]<3.571).sum()),
        floor_hits=true,nearest_point_tests=tested)
def report(routes,batches):
    records={}
    for title,raw in routes.items():
        poses,stats=points(raw)
        checks=check(poses,batches)
        records[title]={**stats,**checks}
        print(title,stats,checks,flush=True)
    return records

def legacy(log,batches,views):
    """Audit interference between new work and earlier paths. Frustum and
    ground coverage still require the full inspector. Distances are capped
    at 75 cm and only the two ranges and octagon shoulder mesh participate.
    """
    from scipy.spatial import cKDTree
    cap=.75
    P=[];keys=[];kept=[];times=[];count=0
    scene=json.loads(log.read_text())
    cameras=scene['cameras']
    assert not set(map(str,views)).intersection(cameras)
    def attach(q,name,t):
        keys.append(name)
        P.append(q)
        times.append(t)
    for tag,v in list(cameras.items())+list(views.items()):
        attach([v['eye']],'CAM '+str(tag),[0])
    for name,path in scene['routes'].items():
        q,_=points(path)
        count+=len(q)
        x,y,z=q.T
        keep=(abs(x)>11.64)&(abs(x)<67.66)&(y>-1.86)&(y<24)&(z<21.99)
        if not keep.any():continue
        kept.append(name)
        for h,tag in zip((0.,.59,1.09),('eye','chest','knee')):
            attach(q[keep]-(0.,0.,h),tag+' • '+name,np.flatnonzero(keep)+1)
    keys=np.array(keys)
    lookup=np.repeat(np.arange(len(keys)),[len(a)for a in P])
    frame=np.concatenate(times)
    Q=np.vstack(P)
    tree=cKDTree(Q)
    nearest=np.full(len(Q),cap)
    face=np.full(len(Q),-1)
    faces=[]
    probes=0
    for title,p,label,m,V,fc,st in batches():
        if not(p and p.startswith('Wilkins • ') or title.startswith('03 Wilkins / ') and (' / 1'in title or ' / 2'in title)):continue
        ids=np.frombuffer(fc,'i4')
        u=V[ids]
        sta=np.frombuffer(st,'i4')
        A=np.minimum.reduceat(u,sta,axis=0).astype('f8')
        B=np.maximum.reduceat(u,sta,axis=0).astype('f8')
        half=(B-A).max(1)/2
        big=half>4.
        q=tree.query_ball_point((A+B)*.5,np.where(big,0.,half+cap),p=np.inf)
        near=np.flatnonzero(big|np.array([bool(j)for j in q]))
        faces.append((title,p,label,m))
        for j in near:
            k=np.asarray(q[j])if not big[j]else np.arange(len(Q))
            D=Q[k]
            ok=np.logical_and(D>=A[j]-cap,D<=B[j]+cap).all(1)
            if not ok.any():continue
            k=k[ok];probes+=len(k)
            poly=u[sta[j]:sta[j+1]if j+1<len(sta)else len(u)]
            d=planes(Q[k],poly.astype('f8'))
            better=d<nearest[k]
            nearest[k[better]]=d[better]
            face[k[better]]=len(faces)-1
    entries=[]
    for idx in sorted(set(lookup[nearest<cap])):
        hits=np.flatnonzero(lookup==idx)
        k=int(hits[nearest[hits].argmin()])
        entries.append(dict(name=keys[idx],frame=int(frame[k]),position=Q[k].round(4).tolist(),
                  clearance=round(float(nearest[k]),4),against=faces[face[k]]))
    entries.sort(key=lambda d:d['clearance'])
    out=dict(reference=log.name,old_paths=len(scene['routes']),old_cameras=len(cameras),new_cameras=len(views),
             frames=count,routes_in_region=len(kept),frames_in_region=(len(Q)-len(cameras)-len(views))//3,
             polygon_tests=probes,minimum_capped_at_75_cm=round(float(nearest.min()),4))
    print('Interference',out,flush=True)
    for e in entries[:20]:print(e)
    out['closer_than_75_cm']=entries
    return out
