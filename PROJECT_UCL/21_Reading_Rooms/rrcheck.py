"""Offline geometric checks on source meshes and nested placements. No GUI or Blender.
The test volume is a vertical cylinder and the support ray is vertical. Labels,
light objects and bevel modifiers are excluded. Results describe the model only.
"""
from math import hypot, floor, pi, inf, isfinite
from collections import defaultdict
import numpy as np


def transform(loc,rot,scale,geo):
    out=np.eye(4)
    out[:3,:3]=np.array(geo.matrix(rot)).reshape(3,3)*scale
    out[:3,3]=loc
    return out


def stream(geo):
    parts=defaultdict(list)
    refs=defaultdict(list)
    for (proto,group,mat,smooth,bevel),values in geo.DATA.items():
        co,ids,first,name=values
        if not first:continue
        xyz=np.frombuffer(co,dtype='f4').reshape(-1,3)
        idx=np.frombuffer(ids,dtype='i4')
        starts=np.frombuffer(first,dtype='i4')
        if not np.all(np.isfinite(xyz)) or idx.min()<0 or idx.max()>=len(xyz):
            raise ValueError((name,'invalid mesh'))
        xyz0,xyz1=xyz.min(axis=0),xyz.max(axis=0)
        corners=np.array([[x,y,z]for x in (xyz0[0],xyz1[0])for y in (xyz0[1],xyz1[1])for z in (xyz0[2],xyz1[2])])
        parts[proto].append((group,name,mat,xyz,idx,starts,corners))
    for prototype,g,item,location,rot,scale in geo.REFS:
        refs[prototype].append((g,item,transform(location,rot,scale,geo)))

    def descend(proto,matrix,trail,prefix):
        if proto in trail or (proto not in parts and proto not in refs):
            raise ValueError(('missing prototype or recursion',proto))
        for group,name,mat,xyz,idx,starts,corners in parts[proto]:
            q=corners@matrix[:3,:3].T+matrix[:3,3]
            yield prefix+group+' / '+str(name)+' • '+mat,q.min(axis=0),q.max(axis=0),xyz,idx,starts,matrix
        for g,k,m in refs[proto]:
            yield from descend(k,matrix@m,[*trail,proto],prefix+g+' / ')
    yield from descend(None,np.eye(4),[],'')


def cut(poly,z,above):
    out=[]
    a=poly[-1]
    inside=(a[2]>=z if above else a[2]<=z)
    for b in poly:
        nxt=b[2]>=z if above else b[2]<=z
        if inside!=nxt:
            t=(z-a[2])/(b[2]-a[2])
            out.append((a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1]),z))
        if nxt:out.append(b)
        a=b;inside=nxt
    return out


def lateral(x,y,ring):
    # Parity on a possibly concave projected polygon. Vertical faces collapse to edges.
    if not ring:return inf
    d=inf
    inside=False
    a=ring[-1]
    for b in ring:
        dx,dy=b[0]-a[0],b[1]-a[1]
        if (a[1]>y)!=(b[1]>y) and x<a[0]+dx*(y-a[1])/dy:inside=not inside
        u,v=a[0]-x,a[1]-y
        t=max(0.,min(1.,-(u*dx+v*dy)/max(1e-24,dx*dx+dy*dy)))
        d=min(d,(u+t*dx)**2+(v+t*dy)**2)
        a=b
    return 0 if inside else d**.5


def level(x,y,ring):
    if lateral(x,y,ring)>1e-5:return None
    a=ring[0]
    for b,c in zip(ring[1:],ring[2:]):
        u,v,w=b[0]-a[0],b[1]-a[1],b[2]-a[2]
        i,j,k=c[0]-a[0],c[1]-a[1],c[2]-a[2]
        d=u*j-i*v
        if abs(d)>1e-9:
            return a[2]+((w*j-v*k)*(x-a[0])+(u*k-w*i)*(y-a[1]))/d
    return None


class Probe:
    def __init__(self,tag,num,xyz,walk):
        self.tag=tag;self.num=num;self.x,self.y,self.z=xyz;self.walk=walk
        self.high=self.z+(.115 if walk else .095)
        self.low=self.z-(1.27 if walk else .095)
        self.r=.175 if walk else .11
        self.body=.32
        self.obj=None
        self.ground=inf
        self.eye=.32

    def test(self,ring,lo,hi,name):
        if self.walk and lo<=self.z-1.27:
            z=level(self.x,self.y,ring)
            if z is not None and 1.27<self.z-z<=1.93:
                self.ground=min(self.ground,self.z-z)
        if hi<self.low or lo>self.high:return
        poly=cut(ring,self.low,True) if lo<self.low else ring
        if poly and hi>self.high:poly=cut(poly,self.high,False)
        d=lateral(self.x,self.y,poly)
        if d<self.body:
            self.body=d;self.obj=name
        if d<self.eye and hi>=self.z-.095:
            eye=cut(poly,self.z-.095,True) if lo<self.z-.095 and poly else poly
            self.eye=min(self.eye,lateral(self.x,self.y,eye))

    def issue(self):
        if self.body<self.r:return 'contact'
        if self.walk and not 1.374<=self.ground<=1.814:return 'support'
        return None


def check(geo,tracks,cameras):
    probes=[]
    for a in tracks:
        for row in a['keys']:
            probes.append(Probe(a['name'],row[0],row[1:4],True))
    for k,m in cameras.items():
        probes.append(Probe('CAM '+str(k),int(k),m['eye'],False))
    cells=defaultdict(list)
    for p in probes:cells[floor(p.x/.64),floor(p.y/.64),floor(p.z/.52)].append(p)
    low=[];high=[];by_cell=[]
    for pts in cells.values():
        low.append((min(p.x for p in pts)-.32,min(p.y for p in pts)-.32,min(p.z-(1.93 if p.walk else .095)for p in pts)))
        high.append((max(p.x for p in pts)+.32,max(p.y for p in pts)+.32,max(p.high for p in pts)))
        by_cell.append(pts)
    low=np.array(low);high=np.array(high)
    ext0=np.full(3,np.inf);ext1=np.full(3,-np.inf)
    nf=0;placed=0;narrow=0
    for name,a,b,xyz,idx,starts,mat in stream(geo):
        nf+=len(starts);placed+=1
        ext0=np.minimum(ext0,a);ext1=np.maximum(ext1,b)
        group=np.flatnonzero(((b>=low)&(a<=high)).all(axis=1))
        if not len(group):continue
        # Truncate batches before computing loop positions for dense shelves and walls.
        for s in range(0,len(starts),8192):
            e=min(s+8192,len(starts))
            offset=starts[s]
            end=starts[e]if e<len(starts)else len(idx)
            positions=xyz[idx[offset:end]]@mat[:3,:3].T+mat[:3,3]
            st=starts[s:e]-offset
            fmin=np.minimum.reduceat(positions,st,axis=0)
            fmax=np.maximum.reduceat(positions,st,axis=0)
            cache={}
            for i in group:
                l,h=low[i],high[i]
                q=np.flatnonzero((fmax[:,0]>=l[0])&(fmin[:,0]<=h[0])&(fmax[:,1]>=l[1])&
                                 (fmin[:,1]<=h[1])&(fmax[:,2]>=l[2])&(fmin[:,2]<=h[2]))
                for k in q:
                    if k not in cache:
                        cache[k]=(positions[st[k]:st[k+1] if k+1<len(st)else None].tolist(),fmin[k].tolist(),fmax[k].tolist())
                    ring,mn,mx=cache[k]
                    for p in by_cell[i]:
                        if not (mn[0]-.32<=p.x<=mx[0]+.32 and mn[1]-.32<=p.y<=mx[1]+.32):continue
                        if mx[2]<p.low and (not p.walk or not (mn[0]<=p.x<=mx[0] and mn[1]<=p.y<=mx[1])):continue
                        p.test(ring,mn[2],mx[2],name);narrow+=1
    rows={}
    for p in probes:
        r=rows.setdefault(p.tag,dict(samples=0,contacts=0,support=0,clear_body=.32,clear_eye=.32,ground=None,flags=[]))
        r['samples']+=1
        if p.body<r['clear_body']:
            r.update(closest_frame=p.num,closest_surface=p.obj)
        r['clear_body']=min(r['clear_body'],round(p.body,5))
        r['clear_eye']=min(r['clear_eye'],round(p.eye,5))
        if isfinite(p.ground):
            g=round(p.ground,4)
            r['ground']=[g,g] if r['ground'] is None else [min(r['ground'][0],g),max(r['ground'][1],g)]
        issue=p.issue()
        if issue:
            r['contacts' if issue=='contact' else 'support']+=1
            if len(r['flags'])<18:
                r['flags'].append(dict(kind=issue,frame=p.num,at=[round(q,3)for q in (p.x,p.y,p.z)],
                                       nearby=p.obj,clear=round(p.body,4),floor=round(p.ground,4)if isfinite(p.ground)else None))
    return dict(mesh_placements=placed,instanced_faces=nf,samples=len(probes),narrow=narrow,
                bounds_m=[ext0.round(4).tolist(),ext1.round(4).tolist()],probes=rows,
                contacts=sum(q['contacts'] for q in rows.values()),support=sum(q['support']for q in rows.values()),
                scope='Mesh source. Vertical test cylinders, .175 m walk and .11 m camera. Lateral readings capped .32 m. No bevel/labels.')

