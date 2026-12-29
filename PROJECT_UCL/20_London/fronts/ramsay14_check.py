"""Read-only geometric preflight of the replacement (no bpy or display).
The original 12 camera paths and the new cameras are compared with actual
triangles of the new geometry, before bevel. Retained surroundings are excluded.
Run from 20_London with ../../.venv/bin/python -B fronts/ramsay14_check.py.
"""
import os
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
os.environ.setdefault('VECLIB_MAXIMUM_THREADS','1')
import numpy as np
import json
from collections import Counter,defaultdict
from pathlib import Path
import ramsay14 as rh
from study import triangles

def original():
    return json.loads((Path(__file__).resolve().parent.parent/'tests/ramsay_walk.json').read_text())

def inv(frame):
    c,s=np.cos(rh.ang),np.sin(rh.ang)
    return (np.array(frame)-(rh.origin[0],rh.origin[1],0))@np.array([[c,-s,0],[s,c,0],[0,0,1]])

def track(q,count):
    arc=np.cumsum(np.r_[0,np.linalg.norm(np.diff(q,axis=0),axis=1)])
    d=np.linspace(0,arc[-1],count)
    keys=np.r_[np.arange(0,count-1,3),count-1]
    return np.column_stack([np.interp(d,d[keys],np.interp(d[keys],arc,x))for x in q.T])

def gather():
    rh.build()
    faces=defaultdict(list); rejects=[]
    for k in rh.g.DATA:
        proto,group,mat,s,b=k
        p,f=triangles(k)
        t=p[f]
        q=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
        bad=(dot(q,q)<1.e-17).sum()
        if bad:rejects.append((mat,int(bad)))
        assert np.isfinite(p).all()
        assert mat in rh.MATERIALS and mat in rh.colors
        faces[proto].append((group,mat,t))
    mats=[]; geo=[]; ids=[]
    def group(n,m,t):
        ids.append(np.full(len(t),len(mats),dtype='i4'))
        mats.append((n,m));geo.append(t)
    for n,m,t in faces[None]:group(n,m,t)
    for a,g,n,v,r,s in rh.g.REFS:
        assert n in faces and a is None
        K=np.array(rh.g.matrix(r),dtype='f4').reshape(3,3)*np.array(s,dtype='f4')
        off=np.asarray(v,dtype='f4')
        for label,m,t in faces[n]:group(g,m,t@K.T+off)
    return np.concatenate(geo),np.concatenate(ids),mats,rejects

def dot(a,b):return np.einsum('ij,ij->i',a,b)

def edge(a,b):
    u=b-a
    t=(-dot(a,u)/np.maximum(1.e-22,dot(u,u))).clip(0,1)
    q=a+u*t[:,None]
    return dot(q,q)

def distance(v,u):
    """Exact point-to-triangle Euclidean distance."""
    a,b,c=np.moveaxis(u-v[:,None],1,0)
    n=np.cross(b-a,c-a)
    ok=(dot(n,np.cross(a,b))>=0)&(dot(n,np.cross(b,c))>=0)&(dot(n,np.cross(c,a))>=0)
    den=dot(n,n);h=dot(a,n)
    return np.sqrt(np.where(ok&(den>1.e-20),h*h/np.maximum(den,1.e-30),np.minimum(edge(a,b),np.minimum(edge(b,c),edge(c,a)))))

class Clearance:
    R=.502
    def __init__(self,t,ids,names):
        self.t=t;self.ids=ids;self.names=names
        self.low=t.min(axis=1);self.high=t.max(axis=1)
    def near(self,p):
        result=np.full(len(p),self.R,dtype='f4'); obj=np.full(len(p),-1,dtype='i4')
        def walk(a,b,subset):
            v=p[a:b]
            u=v.min(axis=0)-self.R; w=v.max(axis=0)+self.R
            sub=subset[np.all((self.high[subset]>=u)&(self.low[subset]<=w),axis=1)]
            if not len(sub):return
            if b-a>48 or (len(sub)*(b-a)>64000 and b>a+1):
                h=(a+b)//2
                walk(a,h,sub);walk(h,b,sub)
            else:
                l=self.low[sub];h=self.high[sub]
                ix,jx=np.nonzero(np.all((l[None]-v[:,None,:]<self.R)&(v[:,None,:]-h[None]<self.R),axis=-1))
                if not len(ix):return
                d=distance(v[ix],self.t[sub[jx]])
                np.minimum.at(result,ix+a,d)
                k=np.abs(result[ix+a]-d)<1.e-7
                obj[a+ix[k]]=self.ids[sub[jx[k]]]
        walk(0,len(p),np.arange(len(self.low)))
        return result,obj
    def report(self):
        data=original()
        stats={}
        for name,path in data['routes'].items():
            v=track(inv(path),data['tracks'][name]['frames'])
            z=np.array([[0,0,0],[0,0,-.59],[0,0,-1.09]])
            p=(v[:,None,:]+z[None,:,:]).reshape(-1,3).astype('f4')
            # Restrict tests to the overall envelope of the new geometry.
            useful=((p[:,0]>=-36)&(p[:,0]<=36)&(p[:,1]>=-3.4)&(p[:,1]<74))
            q=p[useful]
            if not len(q):continue
            d,o=self.near(q)
            i=d.argmin()
            errs={}
            for j in np.unique(o[d<.299]):
                bad=np.where(o==j)[0]
                a=bad[d[bad].argmin()]
                errs[' / '.join(self.names[j])]=(round(float(d[a]),4),q[a].round(3).tolist())
            stats[name]={'frames':len(v),'min':round(float(d[i]),4),'below_299mm':errs}
        old={int(k):inv(v['eye'])for k,v in data['cameras'].items()if 740<=int(k)<=762}
        new={i:v for i,_,v,t,f in rh.cameras()}
        old.update({i:v for i,(v,t,f) in rh.REFRAME.items()})
        old.update(new)
        d,o=self.near(np.array(list(old.values()),dtype='f4'))
        shots={i:round(float(x),4)for i,x in zip(old,d)}
        return stats,shots

if __name__=='__main__':
    t,i,n,zero=gather()
    print('faces',len(t),'zero area',zero)
    tests=Clearance(t,i,n)
    routes,shots=tests.report()
    print(json.dumps(dict(routes=routes,camera=shots),ensure_ascii=False,indent=1))

