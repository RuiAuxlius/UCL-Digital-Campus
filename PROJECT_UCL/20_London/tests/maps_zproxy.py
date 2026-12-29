"""Small standalone framing tool. Built with clang++ -O2 -std=c++17.
Tests composition and orientation only. Fonts, modifiers and light transport
belong to the Blender checks in maps_test.py --audit.
"""
import ast,sys,subprocess,struct
from pathlib import Path
from collections import defaultdict
import numpy as np
from PIL import Image
def palette(p):
    x=ast.parse(p.read_text())
    node=next(i for i in x.body if isinstance(i,ast.Assign) and i.targets[0].id=='PALETTE')
    return {v.arg:ast.literal_eval(v.value)for v in node.value.keywords}
def horizontal(v,f,s):
    # Fan triangulation would span an entire void when projecting the soffit
    # of a concave room. Triangulate large planar faces by their real winding.
    from array import array
    from shapely import Polygon,constrained_delaunay_triangles
    F=array('i');S=array('i')
    for l,h in zip(s,(*s[1:],len(f))):
        ids=f[l:h]
        if h-l>4 and np.ptp(v[ids,2])<.0001 and np.ptp(v[ids,:2],axis=0).min()>.862:
            k={tuple(v[i,:2]):i for i in ids};poly=Polygon(k.keys())
            if poly.is_valid and poly.area < poly.convex_hull.area-.00001:
                for tri in constrained_delaunay_triangles(poly).geoms:
                    seq=[k[p] for p in tuple(tri.exterior.coords)[:3]]
                    if tri.exterior.is_ccw!=poly.exterior.is_ccw:seq.reverse()
                    S.append(len(F));F.extend(seq)
                continue
        S.append(len(F));F.extend(ids)
    return F,S
def draw(a,geo,pal,cameras,T,R):
    C=list(map(int,a.views.split(','))) if a.views else [i for i in cameras if i>=1400]
    colors={**palette(R/'04_Scripts/finishes.py'),**palette(R/'19_Campus/interiors.py'),**pal}
    colors.update({'paving'+str(i):v for i,v in enumerate(['8a8273','968b7b','9a9483','908c80','a69c88','a39b8d'])})
    missing={k[2] for k in geo.DATA if k[2]not in colors}
    if missing:print('EXTERNAL',missing)
    import os,shlex
    args=shlex.split(os.getenv('MAPS_PICKS',''))
    names=[]
    p=subprocess.Popen([str(T/'maps_zproxy'),*args],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE if args else None)
    w=a.width*2
    p.stdin.write(struct.pack('i',len(C)))
    for i in C:
        row=cameras[i]
        h=round(w/row.get('ratio',16/9))
        p.stdin.write(struct.pack('3i8f',i,w,h,*row['eye'],*row['target'],row['lens'],row.get('shift',0.)))
    transforms=defaultdict(list);pending=[]
    transforms[None].append((None,None))
    for parent,group,proto,pos,r,s in geo.REFS:
        m=np.asarray(geo.matrix(r),np.float32).reshape(3,3)*np.asarray(s,np.float32)
        if parent is None:transforms[proto].append((m,np.asarray(pos,np.float32)))
        else:pending.append((parent,proto,m,np.asarray(pos,np.float32)))
    for parent,proto,m,t in pending:
        for Q,P in transforms[parent]:
            transforms[proto].append((Q@m,Q@t+P))
    for (proto,title,mat,smooth,bevel),(v,f,s,n)in geo.DATA.items():
        if mat in ('clearPane','suGlass'):continue
        C0=colors.get(mat,'888888')
        rgb=bytes.fromhex(C0.lstrip('#')) if isinstance(C0,str) else tuple(x*255 for x in C0[:3])
        V=np.frombuffer(v,'f4').reshape(-1,3)
        if proto is None:f,s=horizontal(V,f,s)
        header=struct.pack('3i3f',len(V),len(f),len(s),*rgb)
        for m,o in transforms[proto]:
            names.append((title,n,mat))
            p.stdin.write(header)
            p.stdin.write(v if m is None else (V@m.T+o).astype(np.float32).tobytes())
            p.stdin.write(f);p.stdin.write(s)
    p.stdin.write(struct.pack('i',0));p.stdin.close()
    for i in C:
        h=round(w/cameras[i].get('ratio',16/9))
        img=Image.frombytes('RGB',(w,h),p.stdout.read(w*h*3))
        img.resize((a.width,round(h*.5)),Image.Resampling.LANCZOS).save(T/(a.tag+'_'+str(i)+'.jpg'),quality=91)
    if args:
        for line in p.stderr.read().decode().splitlines():
            i,x,y,a0,dist=line.split()
            print(i,x,y,dist,names[int(a0)] if int(a0)>=0 else 'sky')
    assert p.wait()==0
