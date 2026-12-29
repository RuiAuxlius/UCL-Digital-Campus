"""Local component check, no bpy, no image rendering. Run from 20_London."""
import sys, math, json
from pathlib import Path
import numpy as np
from collections import defaultdict
sys.path.insert(0,'fronts')
import bentham16 as b
import bentham16_parts
import bentham16_windows as win
from coatings import surface,named

class Geometry:
    def __init__(self):
        self.units=defaultdict(list)
        self.parts=[]
        self.box=[]
        g=b.g
        old=g.mesh
        def record(name,v,f,m,smooth=False,bevel=0):
            a=np.asarray(v)
            assert np.isfinite(a).all()and surface(named(b,m)),(name,m)
            tri=np.array([(t[0],t[k-1],t[k])for t in f for k in range(2,len(t))],dtype='i4')
            self.units[g.PROTO].append((name,m,a,tri))
            old(name,v,f,m,smooth,bevel)
        try:
            g.mesh=record
            b.build()
        finally:g.mesh=old
        def put(name,m,a,t):
            self.parts.append((name,m,a,t))
            self.box.append([a.min(0),a.max(0)])
        for k in self.units[None]:put(*k)
        for par,grp,id,pos,r,scale in g.REFS:
            assert not par
            mat=np.array(g.matrix(r)).reshape(3,3)*scale
            for n,m,p,t in self.units[id]:
                put(n,m,p@mat.T+pos,t)
        self.bounds=np.array(self.box)
        self.lo,self.hi=self.bounds.transpose(1,0,2)
        print('Primitives',len(self.box),'meshes',len(g.DATA),'vertices',sum(len(x[0])//3 for x in g.DATA.values()),
              'unique polygons',sum(len(x[2])for x in g.DATA.values()),'instances',len(g.REFS))
    def nearest(self,pts,bottom=0,head=0):
        # Conservative distance to the AABB of every individual part.
        # No over-estimate from joining across a gap or an open door.
        pts=np.asarray(pts)
        ans=(10.,-1,None)
        for start in range(0,len(pts),32):
            p=pts[start:start+32]
            l=p.min(0)-[1.,1.,bottom+1.]
            h=p.max(0)+[1.,1.,head+1.]
            idx=np.flatnonzero((self.hi[:,0]>l[0])&(self.lo[:,0]<h[0])&
                (self.hi[:,1]>l[1])&(self.lo[:,1]<h[1])&(self.hi[:,2]>l[2])&(self.lo[:,2]<h[2]))
            if not len(idx):continue
            a=self.lo[idx][None,:,:]-p[:,None,:]
            c=p[:,None,:]-self.hi[idx][None,:,:]
            a[:,:,2]-=head;c[:,:,2]-=bottom
            sep=np.maximum(np.maximum(c,a),0.)
            d2=np.einsum('ijk,ijk->ij',sep,sep)
            i,j=np.unravel_index(d2.argmin(),d2.shape)
            ans=min(ans,(math.sqrt(d2[i,j]),start+i,idx[j]))
        return ans
    def ray(self,o,at,limit=50,glass=False):
        o=np.asarray(o);v=np.array(at)-o;v=v/np.linalg.norm(v)
        inv=1./np.where(abs(v)<1.e-12,1.e-12,v)
        slo=(self.lo-o)*inv;shi=(self.hi-o)*inv
        low=np.minimum(slo,shi).max(1);high=np.maximum(slo,shi).min(1)
        items=np.flatnonzero((low<limit)&(high>=np.maximum(0.,low)))
        hit=limit;desc=mat=''
        for j in items[np.argsort(low[items])]:
            if low[j]>hit:break
            name,m,vs,faces=self.parts[j]
            if not glass and b.MATERIALS[m]=='glass':continue
            q=vs[faces];a=q[:,0];u=q[:,1]-a;w=q[:,2]-a
            h=np.cross(v,w)
            det=np.einsum('ij,ij->i',u,h)
            s=o-a;t=np.cross(s,u)
            with np.errstate(invalid='ignore',divide='ignore'):
                k=np.einsum('ij,ij->i',s,h)/det
                l=(t@v)/det
                d=np.einsum('ij,ij->i',w,t)/det
                pick=(abs(det)>1.e-13)&(k>=-1.e-9)&(l>=-1.e-9)&(k+l<=1+1.e-9)&(d>1.e-5)&(d<hit)
            if pick.any():
                hit=float(d[pick].min());desc=name;mat=m
        return hit,desc,mat

def test():
    g=Geometry()
    old=np.load('logs/UCL_015_eyes.npz')
    locations={int(k):old[k]for k in '45 713 714 821 822 823 95 119 1055 1056 120'.split()}
    cameras={k:(p,a,lens)for k,n,p,a,lens in b.cameras()}
    prev=json.loads(Path('logs/UCL_015.json').read_text())['cameras']
    for k in list(locations)[:6]:
        m=prev[str(k)];cameras[k]=(m['eye'],m['target'],m['lens'])
    for k,(p,_,_)in cameras.items():locations[k]=np.array([p])
    allmin=[]
    for k,p in locations.items():
        p=p[(abs(p[:,0])<=13.63)&(p[:,1]>=23.28)&(p[:,1]<55.47)]
        e,i,prim=g.nearest(p)
        who='-' if prim is None else g.parts[prim][0]
        if k in cameras:
            pos,t,l=cameras[k]
            d,obj,m=g.ray(pos,t)
            print(f'{k:4}   eye {e:5.3f} {who:21}   axis {d:6.3f} {obj:22} {m}')
        else:
            c,j,part=g.nearest(p,1.2,.10)
            print(f'{k:4} {len(p):5} samples, eye {e:.4f}',who, p[i].round(3),'body',round(c,4),g.parts[part][0],p[j].round(3))
            allmin.append(c)
        allmin.append(e)
    print('Window openings')
    for s in [-1,1]:
        for i,y in enumerate(b.WINS):
            hits=[]
            for dy,z in ((.117,3.12),(-.416,2.883),(.326,4.211),(.002,4.412),(-.115,4.952)):
                d,n,m=g.ray((s*8.1,y+dy,z),(12.5*s,y+dy,z),limit=4.35)
                if n:hits.append(n)
            print(s,i,hits)
    print('LIGHTS',len(b.lights()),sum(t[4]for t in b.lights()))
    print('Minimum conservative eye/body clearance',min(allmin))
    assert min(allmin)>.225
if __name__=='__main__':test()

