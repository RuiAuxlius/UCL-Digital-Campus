"""Fast checks for the Student Centre insert, without loading a Blender file.

Only new geometry is tested against the eye and trajectory records from
UCL_015. Report the nearest triangles within the search radius at all three
sample heights. The seated characters are placed by company16 independently.
"""
import os
os.environ.setdefault('VECLIB_MAXIMUM_THREADS','1')
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
from pathlib import Path
from collections import defaultdict,Counter
import json,math,sys
import numpy as np
from scipy.spatial import cKDTree
import student16 as m
from archive import triangles,Writer
D=m.D
OUT=D/'tests/Student16'
g=m.g
OFFSET=np.array((m.X,m.Y,0.),float)
MAX_GAP=.573

def frames():
    ids=[];pts=[];spheres=[];numbers={}
    def add(src,p,r,layer):
        if not len(p):return
        key=str(src)+' '+layer
        numbers[key]=len(p)
        ids.extend([key]*len(p))
        spheres.extend([r]*len(p))
        pts.append(p)
    def choose(p):
        p=np.atleast_2d(p)
        return p[((p>(13.45,54.35,-.9))&(p<(56.64,89.66,27.35))).all(axis=1)]
    with np.load(D/'logs/UCL_015_eyes.npz')as old:
        for key in old.files:
            raw=old[key];p=choose(raw)
            if not len(p):continue
            add(key,p,.142,'eye')
            if len(raw)>1:
                add(key,p-(0,0,.59),.17,'chest')
                add(key,p-(0,0,1.075),.157,'knee')
    for i,_,eye,aim,lens in m.cameras():
        add(i,np.array([eye])+OFFSET,.148,'new')
    for i in range(6091,6095):
        f=D/('tmp/films/Lectures/negatives/West/cam%d.ucl'%i)
        if f.is_file():
            p=np.fromfile(f,'<f4').reshape(-1,36)[:,32:35]
            add(i,p,.119,'path')
    # An optional frame cache contains the other animated characters.
    pth=D/'logs/UCL_015_motion.npz'
    if pth.is_file():
        with np.load(pth)as actors:
            for key in actors.files:
                if not key.startswith('p'):continue
                p=choose(actors[key][:,:3])
                if not len(p):continue
                for h in (.51,1.13,1.58):add(key,p+(0,0,h),.199,'actor %.2f'%h)
    return np.concatenate(pts),np.asarray(ids),np.asarray(spheres),numbers

def geometry():
    lib=defaultdict(list);protos=defaultdict(list)
    for key in g.DATA:
        p,group,mat,s,b=key
        if not p:continue
        v,t=triangles(key);lib[p].append((key,v[t]))
    for key in g.DATA:
        if key[0]:continue
        v,t=triangles(key)
        yield v[t].astype(float)+OFFSET,key[1]+' | '+g.DATA[key][3]+' | '+key[2]
    for parent,group,n,loc,r,scale in g.REFS:
        assert parent is None and n in lib
        A=np.array(g.matrix(r)).reshape(3,3)*scale
        for key,t in lib[n]:
            yield t@A.T+np.array(loc)+OFFSET,group+' | '+n+' | '+key[2]

def dot(a,b):
    return np.einsum('ij,ij->i',a,b)

def distances(p,t):
    a,b,c=t.transpose(1,0,2)
    v=np.cross(b-a,c-a);prod=dot(p-a,v)
    inside=np.ones(len(p),bool)
    edge=np.full(len(p),np.inf)
    for start,end in ((a,b),(b,c),(c,a)):
        q=end-start;d=p-start
        inside&=dot(np.cross(q,d),v)>=0.
        f=np.clip(dot(d,q)/np.maximum(1.e-25,dot(q,q)),0,1)
        residual=d-q*f[:,None]
        edge=np.minimum(edge,dot(residual,residual))
    return np.sqrt(np.where(inside,prod*prod/np.maximum(1.e-25,dot(v,v)),edge))

def furnishing():
    # The legacy study modules expose their linked desks and plants with
    # deterministic extents. These conservative boxes can be checked before
    # a master is loaded. On L4 every piece shares the same floor datum.
    from itertools import combinations
    shapes={'shared station 2':(-1.59,-1.283,1.59,1.283),
            'planter':(-.567,-.499,.451,.413),
            'printing station':(-.369,-.387,.369,.34),
            'smart lockers':(-1.404,-.44,1.404,.334)}
    extents=[]
    def put(label,x,y,s):
        a,b,c,d=s
        extents.append((label,(x+a,y+b,x+c,y+d)))
    for i,(n,u,v,x,y) in enumerate(m.L4_MOVES):
        assert m.fixture_location(n,u,v,m.L[3])==(x,y,m.L[3])
        put(n+' '+str(i+1),x,y,shapes[n])
    put('Retained planter',40.507,82.656,shapes['planter'])
    for i,x in enumerate((32.977,36.089,39.164,42.307,45.323)):
        put('Retained sofa '+str(i+1),x,79.75,(-.972,-1.322,.972,1.322))
    for i,x in enumerate((24.935,29.201)):
        put('Retained reading table '+str(i+1),x,79.357,(-1.59,-1.286,1.59,1.286))
    put('Booth',24.657,84.552,(-2.754,-2.584,2.754,.069))
    def separation(a,b):
        return math.hypot(max(0.,a[0]-b[2],b[0]-a[2]),
                          max(0.,a[1]-b[3],b[1]-a[3]))
    nearest=min((separation(a,b),u,v) for (u,a),(v,b)in combinations(extents,2))
    # The sloped screen returns project into the room from the valley line.
    # Include the inside ledge and its fittings in the conservative boundary.
    edge=min((m.roof.VALLEY-.172-b[3],u)for u,b in extents)
    assert min(nearest[0],edge[0])>.04,(nearest,edge)
    x,y=m.forum.HELP
    helpdesk=(x-1.251,y-.412,x+1.251,y+.412)
    px,py=m.forum.PASSAGES[1]
    near=separation(helpdesk,(26.33,58.86,29.51,61.394))
    gate=separation(helpdesk,(px-.457,py-1.813,px+.457,py+1.814))
    assert min(near,gate)>.274
    return dict(upper_floor_nearest=nearest,folded_wall_lower_bound=edge,
                help_to_old_table=near,help_to_gate=gate)

def check():
    m.build()
    assert not g.TEXT and len(set(i for i,*_ in m.cameras()))==len(m.cameras())
    lev=np.array(m.L)
    assert len(m.forum.FRONT_ROW)==5 and len(m.forum.DRUMS)==17 and 1.70==m.entrance.WIDTH
    assert len(m.street.SILLS)==len(m.street.HEADS)==3
    assert np.all(np.diff(lev)>3.5)
    ids={};draws=Counter();polys=Counter();uses=Counter()
    for key,d in g.DATA.items():
        assert key[2] in m.MATERIALS and key[2] in m.colors
        path=key[1]
        draws[path]+=1;polys[path]+=len(d[2])
    for _,_,n,*_ in g.REFS:uses[n]+=1
    count=sum(polys.values())
    assert 150000<=count<=350000
    writer=Writer(m);blob=writer.data()
    pack=writer.record(Path('Student Centre.glb'),blob)
    assert not pack['degenerates'],pack['degenerates']
    del writer,blob
    q,src,r,samples=frames()
    tree=cKDTree(q,leafsize=28)
    best=np.full(len(q),MAX_GAP,float)
    near=np.full(len(q),-1,int)
    geom=0;labels=[];pairs=0
    for v,label in geometry():
        geom+=len(v);i=len(labels);labels.append(label)
        assert np.isfinite(v).all()
        b0=np.min(v,axis=1);b1=np.max(v,axis=1)
        center=(b0+b1)*.5
        extent=np.max(b1-center,axis=1)+MAX_GAP
        far=tree.query(center,p=np.inf)[0]
        keep=np.flatnonzero(far<extent)
        for j in range(0,len(keep),360):
            take=keep[j:j+360]
            hit=tree.query_ball_point(center[take],r=extent[take],p=np.inf,return_sorted=False)
            if len(hit)==0:continue
            at=np.concatenate(hit).astype('i4')
            if not len(at):continue
            ix=np.repeat(take,np.fromiter(map(len,hit),int))
            around=np.min(np.minimum(q[at]-b0[ix],b1[ix]-q[at]),axis=1)>-MAX_GAP
            at=at[around];ix=ix[around]
            if not len(at):continue
            exact=distances(q[at],v[ix])
            improve=exact<best[at]
            if improve.any():
                near[at[improve]]=i
                np.minimum.at(best,at[improve],exact[improve])
            pairs+=len(at)
    assert geom==pack['triangles']
    close={}
    for u in np.flatnonzero(best<MAX_GAP):
        key=src[u]
        if key in close and close[key]['gap']<=best[u]:continue
        close[key]=dict(gap=float(best[u]),limit=float(r[u]),at=q[u].round(4).tolist(),item=labels[near[u]])
    conflict={k:v for k,v in close.items() if v['gap']<=v['limit']}
    report=dict(master='UCL_015',new_polygons=count,direct_meshes=sum(draws.values()),
                lights=len(m.lights()),cameras=len(m.cameras()),pack=pack,draws=draws,
                polys=polys,instances=uses,samples=samples,query_points=len(q),pairs=pairs,
                tested_triangles=geom,radius=MAX_GAP,within_radius=close,conflicts=conflict,
                furnishings=furnishing())
    print('Polygons',count,'traced triangles',geom,'samples',len(q),'contacts tested',pairs,
          'within radius',len(close),'conflicts',len(conflict))
    for key,row in sorted(close.items()):
        print('!' if key in conflict else ' ',key,round(row['gap'],4),row['at'],row['item'])
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/'check.json').write_text(json.dumps(report,ensure_ascii=False,indent=1)+'\n')
    return not conflict
if __name__=='__main__':
    sys.exit(0 if check() else 1)

