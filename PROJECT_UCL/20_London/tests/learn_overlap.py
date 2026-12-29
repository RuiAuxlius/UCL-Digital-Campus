"""Optional modelling diagnostic. Flags overlapping bounds to inspect, including
intended joints or loose bounding boxes. This is not a walkability pass.
"""
from pathlib import Path
from collections import defaultdict
import sys,numpy as np
D=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(D/'architecture'),str(D.parent/'19_Campus'),str(D.parent/'04_Scripts')]
import geo as g,campus_api as api,learn,ioe_arch as io
learn.prepare()
groups=defaultdict(list);edges=defaultdict(list)
orig=g.mesh
def store(name,v,f,m,*args):
    a=np.asarray(v)
    lo,hi=a.min(0),a.max(0)
    groups[g.PROTO].append((name,g.GROUP,np.r_[lo,hi]))
g.mesh=store
io.build();learn.build()
g.mesh=orig
for proto,group,name,c,r,s in g.REFS:
    edges[proto].append((name,group,c,r,s))
def extent(p):
    items=groups[p][:]
    for n,group,c,r,s in edges[p]:
        if not cache.get(n):cache[n]=extent(n)
        a,b=cache[n]
        v=np.array([[x,y,z]for x in(a[0],b[0])for y in(a[1],b[1])for z in(a[2],b[2])])*s
        v=v@np.asarray(g.matrix(r)).reshape(3,3).T+np.asarray(c)
        items.append((n,group,np.r_[v.min(0),v.max(0)]))
    if not p:return items
    a=np.asarray([q[2]for q in items])
    return a[:,:3].min(0),a[:,3:].max(0)
cache={};q=extent(next((p for p in groups if not p),None))
from collections import Counter
walls=[(n,group,b)for n,group,b in q if np.prod(b[3:]-b[:3])>.018 and b[5]-b[2]>.64 and n not in cache]
w=np.asarray([b for n,group,b in walls]);report={};count=Counter()
for n,group,b in q:
    if n not in cache or not any(t in n.lower()for t in ('sofa','chair','binding run','table','basket','tip seat','picnic','desk','plant','ceramic','lamp','terminal')):continue
    vol=(np.minimum(w[:,3:],b[3:])-np.maximum(w[:,:3],b[:3])).clip(min=0).prod(axis=1)
    for i in np.where(vol>.017)[0]:
        name=walls[i][0];k=(n,name);count[k]+=1
        if k not in report or report[k][0]<vol[i]:report[k]=[round(float(vol[i]),3),np.round((b[3:]+b[:3])/2,2).tolist()]
print(len(q),'primitive bounds')
for k,(v,b)in report.items():print(k,count[k],v,b)
paired={}
furniture=[(n,group,b) for n,group,b in q if n in cache]
vv=np.asarray([b for n,group,b in furniture])
for i,(n,group,b) in enumerate(furniture):
    vol=(np.minimum(vv[:i,3:],b[3:])-np.maximum(vv[:i,:3],b[:3])).clip(min=0).prod(axis=1)
    for j in np.where(vol>.019)[0]:
        p=tuple(sorted((n,furniture[j][0])))
        data=paired.get(p,[0,0,[]])
        data[0]+=1
        if vol[j]>data[1]:data[1:]=[round(float(vol[j]),3),np.round((b[3:]+b[:3])/2,2).tolist()]
        paired[p]=data
for k,v in paired.items():print(k,v)
