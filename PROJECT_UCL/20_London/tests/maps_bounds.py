"""Print local extrema of each named mesh group in the two building frames."""
from collections import defaultdict
import sys,runpy,os,numpy as np
from pathlib import Path
T=Path(__file__).resolve().parent
sys.argv=['maps_test.py','maps_bounds','--dry']
try:runpy.run_path(str(T/'maps_test.py'))
except SystemExit:pass
import geo,campus_api as api
from maps_math import M
from maps_parts import P
from maps_massey import F28
transforms=defaultdict(list)
transforms[None].append(('No group',None,None))
pending=[]
for parent,group,proto,pos,r,s in geo.REFS:
    m=np.asarray(geo.matrix(r),np.float32).reshape(3,3)*np.asarray(s,np.float32)
    if parent is None:transforms[proto].append((group,m,np.asarray(pos,np.float32)))
    else:pending.append((parent,proto,m,np.asarray(pos,np.float32)))
for parent,proto,m,t in pending:
    for group,Q,P0 in transforms[parent]:
        transforms[proto].append((group,Q@m,Q@t+P0))
boxes={}
for (proto,key,mat,smooth,bevel),(v,f,s,n)in geo.DATA.items():
    V=np.frombuffer(v,'f4').reshape(-1,3)
    for title,m,o in transforms[proto]:
        if m is None:title=key
        if title.startswith('56 '):a=M
        elif 'E28' in title:a=F28
        elif title.startswith('43 '):a=P
        else:continue
        xyz=V if m is None else V@m.T+o
        xy=xyz-(a.x,a.y,a.z)
        body=np.array([a.un(*xy0) for xy0 in xyz[:,:2]]) if False else None
        box=xy@np.array([[a.c,-a.s,0],[a.s,a.c,0],[0,0,1.]])
        l,h=box.min(axis=0),box.max(axis=0)
        lo,hi=boxes.get(title,(l,h))
        boxes[title]=np.minimum(lo,l),np.maximum(hi,h)
for i,(lo,hi)in sorted(boxes.items()):
    print(i.split(' / ')[-1],*np.r_[lo,hi].round(3))
