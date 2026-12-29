"""Quick CPU checks while the main scene renders. No Blender import.
Exact triangle distances for tri and quad mesh faces with the same sampling
as the camera keyframes. Final Blender checks add bevels, fonts and floors.
"""
from collections import defaultdict
import json,math
import numpy as np
from scipy.spatial import cKDTree
import geo as g

def samples(meta):
    pts=[];names=[];origins=[];radii=[];traces={}
    def add(P,n,r):
        n0=len(names);n1=n0+len(P);traces[n]=(n0,n1)
        names.extend([n]*len(P));origins.extend(range(1,len(P)+1))
        pts.extend(P);radii.extend([r]*len(P))
    for i,c in meta['cameras'].items():
        add([c['eye']],str(i),.229)
    for k,path in meta['routes'].items():
        vv=np.asarray(path);d=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(vv,axis=0),axis=1))]
        n=int(d[-1]*24/1.23)
        f=np.r_[np.arange(0,n,3),n]
        m=np.array([np.interp(f*(d[-1]/n),d,vv[:,i])for i in range(3)])
        a=np.array([np.interp(np.arange(n+1),f,u) for u in m]).T
        for h,r,tag in ((0.,.147,'eye'),(.59,.179,'body'),(1.09,.151,'knee')):
            add(a-[0,0,h],k+' / '+tag,r)
    return np.asarray(pts),np.array(names),np.array(origins),np.array(radii),traces

def meshes():
    instances=defaultdict(list)
    pending=[]
    for parent,name,proto,c,r,s in g.REFS:
        M=np.asarray(g.matrix(r)).reshape(3,3)*np.asarray(s)
        if parent is None:instances[proto].append((M,c))
        else:pending.append((parent,proto,M,c))
    for parent,proto,M,c in pending:
        for a,o in instances[parent]:instances[proto].append((a@M,a@np.asarray(c)+o))
    for (p,title,mat,smooth,bevel),(a,b,c,n)in g.DATA.items():
        V=np.frombuffer(a,'f4').reshape(-1,3)
        I=np.frombuffer(b,'i4');S=np.frombuffer(c,'i4')
        sizes=np.diff(np.r_[S,len(I)])
        tris=[]
        for j in (3,4):
            start=S[sizes==j]
            if not len(start):continue
            tris.append(I[start[:,None]+np.arange(3)])
            if j==4:tris.append(I[start[:,None]+np.array((0,2,3))])
        if not tris:continue
        tri=np.vstack(tris)
        def stream(V):
            for j in range(0,len(tri),1800):
                T=V[tri[j:j+1800]]
                big=(np.ptp(T,axis=1).max(1)>10.)
                if big.any():
                    for u in np.where(big)[0]:yield T[u:u+1],title+' / '+n+' • '+mat
                if (~big).any():yield T[~big],title+' / '+n+' • '+mat
        if p is None:
            yield from stream(V)
        else:
            for M,o in instances[p]:
                yield from stream(V@M.T+o)

def prod(u,v):return np.einsum('ij,ij->i',u,v)
def point_delta(P,T):
    a,b,c=T[:,0],T[:,1],T[:,2]
    N=np.cross(b-a,c-a);s2=np.maximum(prod(N,N),1.e-22)
    d=prod(N,P-a)
    distance=np.full(len(P),np.inf)
    inside=np.ones(len(P),bool)
    for u,v in ((a,b),(b,c),(c,a)):
        D=v-u
        p=P-u
        inside&=prod(np.cross(D,p),N)>=-1.e-12
        t=np.clip(prod(p,D)/np.maximum(prod(D,D),1.e-22),0.,1.)
        delta=p-t[:,None]*D
        distance=np.minimum(distance,prod(delta,delta))
    valid=inside&(s2>1e-19)
    distance[valid]=d[valid]**2/s2[valid]
    return np.sqrt(distance)

def probe(meta,dest):
    pts,names,frames,r,traces=samples(meta)
    center=cKDTree(pts);eps=.265
    nearest=np.full(len(pts),eps);hit=np.zeros(len(pts),int)
    labels=[''];tests=0
    for tri,name in meshes():
        mn=tri.min(axis=1);mx=tri.max(axis=1)
        a=(mx+mn)*.5
        width=np.linalg.norm((mx-mn)*.5,axis=1)+eps
        idx=center.query_ball_point(a,width,p=np.inf)
        active=[i for i,q in enumerate(idx) if q]
        if not active:continue
        ids=np.repeat(active,[len(idx[i])for i in active]);u=np.concatenate(idx[active])
        valid=np.all((pts[u]>=mn[ids]-eps)&(pts[u]<=mx[ids]+eps),axis=1)
        if not valid.any():continue
        labels.append(name)
        tests+=valid.sum()
        t=ids[valid];u=u[valid]
        for j in range(0,len(t),30000):
            group=u[j:j+30000]
            d=point_delta(pts[group],tri[t[j:j+30000]])
            hit[group[d<nearest[group]]]=len(labels)-1
            np.minimum.at(nearest,group,d)
    bad=(nearest<r)
    report=[]
    for k,(a,b)in traces.items():
        count=int(bad[a:b].sum())
        if not count:continue
        ix=int(np.argmin(nearest[a:b]))+a
        desc=dict(name=k,frame=int(frames[ix]),alert_frames=count,nearest=round(float(nearest[ix]),4),xyz=pts[ix].round(4).tolist(),label=labels[hit[ix]])
        print('NEAR',k,desc['frame'],count,desc['nearest'],desc['xyz'],desc['label'])
        report.append(desc)
    dest.write_text(json.dumps(dict(events=report,samples=len(pts),tests=int(tests)),ensure_ascii=False,indent=2))
    print(len(report),'warnings /',len(pts),'samples /',tests,'surface tests')
