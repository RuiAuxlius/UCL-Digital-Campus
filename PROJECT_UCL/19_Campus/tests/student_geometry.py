"""Quick route screen using box bounds of generated primitives in Python only.
Bounds can overstate clearance failures for sloped elements. Run audit_walk.py
on the assembled Blender file to validate paths against true triangles.
From 19_Campus run PYTHONPATH=.:../04_Scripts ../../.venv/bin/python tests/student_geometry.py
"""
import campus_api as api, student_science as sc, geo
import numpy as np
import math
from collections import defaultdict,Counter
orig=geo.mesh
things=[]
protos=defaultdict(list)
def collect(name,v,f,m,*args,**kwargs):
    if not isinstance(v,list):v=list(v)
    arr=np.asarray(v)
    if geo.PROTO:
        protos[geo.PROTO].extend(v)
    else:things.append((geo.GROUP,name,arr.min(axis=0),arr.max(axis=0)))
    return orig(name,v,f,m,*args,**kwargs)
geo.mesh=collect
sc.prepare();sc.build()
assert {q[2]for q in geo.REFS}==set(protos)
bounds={}
for k,t in protos.items():
    a=np.array(t);mins,maxs=a.min(0),a.max(0)
    bounds[k]=[(x,y,z)for x in (mins[0],maxs[0])for y in (mins[1],maxs[1])for z in (mins[2],maxs[2])]
for _,g,k,p,a,s in geo.REFS:
    arr=np.array(geo.rotate(bounds[k],p,a))
    things.append((g,k,arr.min(0),arr.max(0)))
lo,hi=(np.array([t[i]for t in things])for i in (2,3))
for title,vals in api.ROUTES.items():
    q=np.array(vals)
    samples=np.vstack([np.linspace(x,y,1+math.ceil(math.dist(x,y)/.09)) for x,y in zip(q,q[1:])])
    print(title,len(samples))
    keep=(hi>=q.min(0)-(.25,.25,1.4)).all(1)&(lo<=q.max(0)+(.25,.25,.14)).all(1)
    ix=np.where(keep)[0]
    hits={}
    for sample in samples:
        possible=((hi[ix]>=sample-(.19,.19,1.24)).all(1)&(lo[ix]<=sample+(.19,.19,.12)).all(1))
        for i in ix[possible]:
            g,k,u,v=things[i]
            if k in ('Folded stair waist',):continue
            hits.setdefault((g,k),(sample.round(2).tolist(),(u*.5+v*.5).round(2).tolist()))
    for t,x in hits.items():print(t,x)
for n,p in api.CAMERAS.items():
    q=np.array(p['eye'])
    ix=np.where((hi>=q-.22).all(1)&(lo<=q+.22).all(1))[0]
    if len(ix):print(n,[things[i][:2] for i in ix][:5])
print('protos:',len(protos),'refs:',len(geo.REFS),'primitives:',len(things))
