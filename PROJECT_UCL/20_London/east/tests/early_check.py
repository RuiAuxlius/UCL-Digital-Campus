"""Cheap plan probes before Cycles. Approximate z extents. Use --audit for QA."""
import math,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];C=ROOT/'19_Campus';L=ROOT/'20_London'
sys.path[:0]=list(map(str,(L/'east',L/'architecture',C/'east',C,ROOT/'04_Scripts')))
from east_parts import *
from shapely.geometry import Point,MultiPoint
import ops
from collections import defaultdict
make='--all'in sys.argv
mods=[ops];old=[ops.old]
if make:
    import riverside,river_detail,mg
    mods=[mg,ops,river_detail];old=[riverside,mg.old,ops.old]
items=defaultdict(list);sweeps=defaultdict(list)
def runmesh(n,v,f,m,*args):
    if not v:return
    if not g.PROTO and min(q[2]for q in v)>19.1 and not make:return
    v=tuple(v)
    items[g.PROTO].append((g.GROUP,n,v))
if make:
    j=json.loads((Path(__file__).parent/'E01_source.json').read_text())
    route_list=j['routes']
    camera_list={int(k):v for k,v in j['cameras'].items()}
else:
    cap._orig=runmesh;g.mesh=runmesh
    cap.begin(mods)
    for m in old:m.build()
    cap.finish()
    kit()
    for m in mods:m.build()
    route_list=cap.ROUTES;camera_list=cap.CAMERAS
for k,(name,pts)in enumerate(route_list.items(),90):
    d=0
    for i,(a,b) in enumerate(zip(pts,pts[1:])):
        length=math.dist(a,b)
        N=ceil(length/.116)
        for j in range(N+1):
            x,y,z=[u+(v-u)*j/N for u,v in zip(a,b)]
            sweeps[round(x),round(y)].append((x,y,z,k,name))
for i,a in camera_list.items():
    if not make and i<60:continue
    x,y,z=a['eye']
    sweeps[round(x),round(y)].append((x,y,z,i,a['name']))
labels=defaultdict(dict)
def scan(group,n,v):
    ax,ay,az=zip(*v)
    x,y,z=min(ax)-.267,min(ay)-.267,min(az)-.113
    X,Y,Z=max(ax)+.267,max(ay)+.267,max(az)+.113
    shape=None
    if (X-x)*(Y-y)>4200:return
    for i in range(round(x),round(X)+1):
        for j in range(round(y),round(Y)+1):
            if (i,j)not in sweeps:continue
            for u,w,l,k,name in sweeps[i,j]:
                if not(x<u<X and y<w<Y and z<l and l-(1.09 if k>=90 else 0)<Z):continue
                if shape is None:
                    shape=MultiPoint([(a,b)for a,b,c in v]).convex_hull
                dist=shape.distance(Point(u,w))
                if dist>.245:continue
                key=group[0:2]+' '+n
                if key not in labels[k,name]or dist<labels[k,name][key][0]:
                    f=(mg.F if make and u<0 else ops.Q if l<14.11 else ops.W)
                    labels[k,name][key]=dist,*f.un(u,w),l
if make:
    def around(n,v,f,m,*args):
        if not g.PROTO:
            if g.GROUP.startswith(('01 Queen','02 Olympic','45 Marsh','47 Marsh','40 Marsh','54 One','51 One','50 One')) and isinstance(v,(list,tuple)):scan(g.GROUP,n,v)
        elif g.PROTO.startswith(('Park |','MG |')):items[g.PROTO].append((g.GROUP,n,v))
    cap._orig=around;g.mesh=around
    cap.begin(mods)
    for m in old:m.build()
    cap.finish()
    kit()
    for m in mods:m.build()
for a in items[None]:scan(*a)
for p,b,t,a,r,s in g.REFS:
    if not p:
        xyz=(s,)*3 if isinstance(s,(int,float))else s
        for _,n,v in items[t]:
            scan(b,t+' '+n,g.rotate([(x*xyz[0],y*xyz[1],z*xyz[2])for x,y,z in v],a,r))
for k,name in sorted(labels):
    print(k,name,end=' | ')
    for a,m in list(labels[k,name].items())[:8]:print(a,':',' '.join('%.2f'%v for v in m),end='; ')
    print()
print('Total',len(labels),'flagged candidate paths and views')
