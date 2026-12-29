"""Floor preview, low-memory CPU, no Blender. See maps_test.py for full checks."""
import maps_probe as probe
import numpy as np
from shapely import contains_xy,Polygon
from scipy.spatial import cKDTree
import sys
import geo as g
import campus_api as cap
import maps_earth_test
class Opt:slim=True
def check(offset=4):
    points,names,fr,_,_=probe.samples(dict(routes=dict(list(cap.ROUTES.items())[offset:]),cameras={}))
    ok=np.char.endswith(names,' / eye')
    p=points[ok];names=names[ok];fr=fr[ok];tree=cKDTree(p[:,:2]);floor=np.full(len(p),1000.);item=np.zeros(len(p),int)
    labels=['Missing'];count=0
    for (pr,title,mat,_,_),(v,i,s,n) in g.DATA.items():
        if pr:continue
        V=np.frombuffer(v,'f4').reshape(-1,3);I=np.frombuffer(i,'i4');S=np.frombuffer(s,'i4')
        sizes=np.diff(np.r_[S,len(I)])
        label=title+' '+mat+' '+n
        labels.append(label)
        for j in np.unique(sizes):
            if j<3:continue
            A=V[I[S[sizes==j,None]+np.arange(j)]].astype(float)
            a,b,c=A[:,0],A[:,1],A[:,2];normal=np.cross(b-a,c-a)
            ok=(normal[:,2]>.00015)&(np.ptp(A[:,:,:2],axis=1).min(axis=1)>.027)
            A=A[ok];normal=normal[ok]
            if not len(A):continue
            a=A[:,:,:2].min(axis=1);b=A[:,:,:2].max(axis=1)
            ids=tree.query_ball_point((a+b)*.5,(b-a).max(axis=1)*.5+.0001,p=np.inf)
            for z in np.flatnonzero([len(t)>0 for t in ids]):
                idx=np.asarray(ids[z])
                keep=(p[idx,2]>np.min(A[z,:,2]))&(p[idx,2]-np.max(A[z,:,2])<np.minimum(floor[idx]+.0005,4.))
                if not keep.any():continue
                idx=idx[keep]
                inside=contains_xy(Polygon(A[z,:,:2]),p[idx,0],p[idx,1])
                if not inside.any():continue
                idx=idx[inside]
                d=((p[idx]-A[z,0])@normal[z])/normal[z,2]
                improve=(floor[idx]>d)&(d>=0)
                idx=idx[improve]
                floor[idx]=d[improve];item[idx]=len(labels)-1;count+=len(idx)
    bad=(floor<1.328)|(floor>1.944)
    print(len(floor),'samples',count,'hits',np.min(floor),np.max(floor),bad.sum(),'outliers')
    for nt in np.unique(names[bad]):
        a=np.flatnonzero((names==nt)&bad)
        for z in a[::max(1,len(a)//3)][:3]:print(nt,fr[z],p[z].round(3),floor[z],labels[item[z]])
if __name__=='__main__':maps_earth_test.build(Opt());check()
