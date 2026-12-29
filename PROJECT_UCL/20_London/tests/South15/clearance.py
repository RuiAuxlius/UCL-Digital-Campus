"""Replay retained route samples plus the two edited walks against triangles."""
from pathlib import Path
import json,math,sys,numpy as np,bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector
D=Path.cwd();T=D/'tests/South15'
sys.path[:0]=[str(D),str(D/'fronts')]
import south15 as m
from sightlines import camera
from math import dist
OFFSET=np.array([m.X,m.Y,0.])
r=json.load(open('logs/UCL_014.json'))
a=np.array(next(v for t,v in r['routes'].items() if 'South Gate' in t))
a=m.reroute_eyes(353,a-OFFSET)+OFFSET
frames,pts,rot,length,stats=camera(a)
p353=np.column_stack([np.interp(np.arange(1,frames[-1]+1),frames,ax) for ax in pts.T])
p21=np.load(T/'camera21.npy')
print('Edited',len(p353),length,stats)
tests={'21':p21-OFFSET,'353':p353-OFFSET}
for id,title,eye,aim,lens in m.cameras():tests[str(id)]=np.atleast_2d(eye)
def tree(Tri):
    idx=np.arange(len(Tri)*3,dtype='i4').reshape(-1,3)
    return BVHTree.FromPolygons(Tri.reshape(-1,3),idx,all_triangles=True)
def closest(T,p,r):
    return T.find_nearest(Vector(p),r)[-1]
def nearest(P,t,d,shifts=(0.,)):
    best=2.
    target=None;loc=None
    for p in P:
        for dz in shifts:
            z=p+[0,0,dz]
            result=t.find_nearest(Vector(z),min(best,d))
            if result[-1]!=None and result[-1]<best:
                best=float(result[-1]);target=np.round(list(result[0]),4).tolist();loc=np.round(z,4).tolist()
    return {'count':len(P),'closest':round(best,4),'at':loc,'contact':target}
newdata=np.load(T/'new.npz')
newtri=newdata['tri']
new=tree(newtri)
lo=newtri.min((0,1));hi=newtri.max((0,1))
result={'bounds':[lo.tolist(),hi.tolist()],'frames353':len(p353),'film':{},'old':{},'new':{},'flags':[],'motion':{}}
n=m0=0
with np.load('logs/UCL_014_eyes.npz')as q:
    for k in q.files:
        p=q[k]
        n+=len(p)
        if k in tests:continue
        p=p-OFFSET
        p=p[np.all((p>lo-.58)&(p<hi+.58),axis=1)]
        if len(p):
            row=nearest(p,new,.6)
            result['old'][k]=row
            if row['closest']<.32:result['flags'].append(['old',k,row])
    print('Read',n,'poses',len(q.files),'cameras',len(result['old']),'nearby')
    # The film rejoins the original route in South Quad.
    assert abs(q['21'][825:,:3]-p21[825:]).max()<.001
with np.load('logs/UCL_014_motion.npz')as q:
    for k in q.files:
        p=q[k][:,:3]-OFFSET
        m0+=len(p)
        rad=3.68 if k.startswith('t') else .41
        p=p[np.all((p>lo-rad-[0,0,2])&(p<hi+rad),axis=1)]
        if not len(p):continue
        if k.startswith('t'):
            row={'count':len(p)}
        else:
            row=nearest(np.unique(p,axis=0),new,.60,(.47,.98,1.52))
            if row['closest']<.246:result['flags'].append(['actor',k,row])
        result['motion'][k]=row
    print('Read',m0,'actor positions',len(result['motion']),'nearby')
result['eyes_read']=n;result['motion_read']=m0
for k,p in tests.items():
    p=p[np.all((p>lo-2.)&(p<hi+2.),axis=1)]
    row=nearest(p,new,1.48)
    result['new'][k]=row
    if row['closest']<.336:result['flags'].append(['new',k,row])
    print('Eye',k,row['closest'],len(p))
del new
old=np.load(T/'old.npz')
A=old['tri']
mask=(A[:,:,0].max(1)>-3.99)&(A[:,:,0].min(1)<3.)&(A[:,:,2].min(1)<4.)
q=newtri[(newtri[:,:,0].max(1)>-3.99)&(newtri[:,:,0].min(1)<3.)&(newtri[:,:,2].min(1)<4.)]
scene=tree(np.concatenate((A[mask],q)))
for k,p in tests.items():
    if k not in ('21','353'):continue
    v=p[(p[:,1]>=-3.212)&(p[:,1]<=38.14)&(p[:,0]<.5)]
    body=nearest(v,scene,1.56,(-1.05,-.52,0.,.19))
    ground=[];head=[];side=[]
    for x,y,z in v:
        gz=scene.ray_cast(Vector((x,y,z)),(0,0,-1),2.25)[0]
        hz=scene.ray_cast(Vector((x,y,z)),(0,0,1),3.)[0]
        lr=[scene.ray_cast(Vector((x,y,z)),(s,0,0),3.2)[-1]for s in [-1,1]]
        if gz is None:ground.append(9.);print('No paving',k,x,y,z)
        else:ground.append(gz.z)
        if hz is not None:head.append(hz.z-z)
        side.append(sum(l if l is not None else 3.2 for l in lr))
    rr=dict(body=body,head=min(head),ground_min=min(ground),ground_max=max(ground),width=min(side),gaps=sum(g==9 for g in ground))
    print('Walk',k,rr)
    result['film'][k]=rr
    # The old public footpath supplies the ground outside our paving.
    if body['closest']<.409 or min(side)<1. or rr['gaps']:result['flags'].append(['walk',k,rr])
print('Flags',len(result['flags']),result['flags'][:4],flush=True)
(T/'clearance.json').write_text(json.dumps(result,indent=1))

