"""Cross-check new eye points against an earlier London motion cache.
This is an early warning between campus builds, not a substitute for the full audit.
Usage: ../../.venv/bin/python -B tests/we_motion.py Rain17
"""
from pathlib import Path
import json,sys,numpy as np
D=Path(__file__).resolve().parent;L=D.parent/'logs'
version=sys.argv[1]
def sample(title,points):
    p=np.array(points);d=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    t=np.linspace(0,d[-1],int(d[-1]*24/1.23)+1)
    return np.stack([np.interp(t,d,p[:,i])for i in range(3)],axis=1)
r=np.load(L/(version+'_motion.npz'));m=json.load((L/(version+'.json')).open())
data={};close={}
for k in ('we','cru'):
 d=json.load((D/(k+'_wide.json')).open())
 for name,row in d['cameras'].items():data[name]=np.array([row['eye']])
 for name,path in d['routes'].items():data[name]=sample(name,path)
for name in data:close[name]=(1.e6,None,None)
for key in r.files:
 a=r[key];idx=int(key[1:]);c=key[0]
 lo=a.min(0)[:3];hi=a.max(0)[:3];hi[2]+=2.27 if c!='t' else 4.
 if c=='t':
    car=m['traffic'][idx]['asset']
    length=car['L'];width=car['track']+.204
 elif c=='b':length=.959;width=.361
 else:length=width=.265
 for name,p in data.items():
    if (p.max(0)<lo-[length+1,length+1,.122]).any() or (p.min(0)>hi+[length+1,length+1,.122]).any():continue
    w=a[:len(p)] if len(a)>=len(p) else a[np.arange(len(p))%len(a)]
    dx,dy,dz=(p[:,:3]-w[:,:3]).T
    if c!='p':
        angle=w[:,3];sn=np.sin(angle);cs=np.cos(angle)
        rng=np.hypot(np.maximum(np.abs(dx*cs+dy*sn)-length,0),np.maximum(np.abs(dx*sn-dy*cs)-width,0))
    else:rng=np.hypot(dx,dy)-.265
    rng[(dz<-.122)|(dz>hi[2]-lo[2])]=1.e6
    j=int(rng.argmin())
    if rng[j]<close[name][0]:close[name]=(rng[j],key,j+1)
for s,rec in close.items():
 n,index,frame=rec
 if n<.719 or s in ('853','896','897','899'):
    print(s,index,frame,round(float(n),3))
