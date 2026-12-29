"""Additive campus layer, including boolean subtraction of axis-aligned voids at construction time.
No background scripts are required when the resulting blend file is opened."""
from pathlib import Path
import math,sys
from collections import Counter
D=Path(__file__).resolve().parent;ROOT=D.parent
sys.path.insert(0,str(ROOT/'04_Scripts'))
import geo
CAMERAS={};AREAS=[];ROUTES={};VOIDS=[];OMIT=[];STATS=Counter()
def camera(number,title,eye,target,lens=26):
    assert number not in CAMERAS and math.dist(eye,target)>.01,(number,title)
    CAMERAS[number]=dict(name=title,eye=list(eye),target=list(target),lens=lens)
def area(title,xyz,watts,width,depth=None,target=None,color=(1,.89,.73)):
    if target is None:target=(xyz[0],xyz[1],xyz[2]-2.)
    AREAS.append((title,xyz,watts,width,depth or width,target,color,geo.GROUP))
def route(title,points):
    assert title not in ROUTES and len(points)>1
    ROUTES[title]=[list(map(float,q)) for q in points]
def excavate(group_prefix,bounds):
    assert len(bounds)==6 and all(bounds[i+3]>bounds[i] for i in range(3)),bounds
    VOIDS.append((group_prefix,tuple(bounds)))
_orig=geo.mesh;_text=geo.label;_inst=geo.instance
def _instance(name,location,rot=0,scale=(1,1,1)):
    if active and not geo.PROTO and any(d(geo.GROUP,name,'INSTANCE',location,(0,0,0)) for d in OMIT):
        STATS['instance_out']+=1;return
    _inst(name,location,rot,scale)
def _label(name,text,center,size,mat,rot=(math.pi/2,0,0),**opts):
    if active and not geo.PROTO and any(d(geo.GROUP,name,'TEXT',center,(0,0,0)) for d in OMIT):
        STATS['text_out']+=1;return
    _text(name,text,center,size,mat,rot,**opts)
def _prism(name,shape,z,Z,mat,bevel):
    from shapely.geometry.polygon import orient
    from shapely import constrained_delaunay_triangles
    if Z-z<.00012 or shape.is_empty or shape.area<.00001:return
    if shape.geom_type!='Polygon':
        for part in getattr(shape,'geoms',()):_prism(name,part,z,Z,mat,bevel)
        return
    if shape.interiors:
        for p in constrained_delaunay_triangles(shape).geoms:_prism(name,p,z,Z,mat,0)
        return
    points=list(orient(shape,sign=1).exterior.coords)[:-1]
    if len(points)<3:return
    _orig(name,[(x,y,h) for h in (z,Z) for x,y in points],geo.ends(len(points)),mat,False,min(bevel,(Z-z)*.15))
def _mesh(name,verts,faces,mat,smooth=False,bevel=0):
    if not active or geo.PROTO:return _orig(name,verts,faces,mat,smooth,bevel)
    if not isinstance(verts,(list,tuple)):verts=list(verts)
    if not verts:return
    axes=tuple(zip(*verts));low=tuple(map(min,axes));high=tuple(map(max,axes))
    center=tuple((a+b)*.5 for a,b in zip(low,high));size=tuple(b-a for a,b in zip(low,high))
    if any(d(geo.GROUP,name,mat,center,size) for d in OMIT):
        STATS['mesh_out']+=1;return
    cuts=[q for pre,q in VOIDS if geo.GROUP.startswith(pre) and all(high[i]>q[i]+1e-6 and low[i]<q[i+3]-1e-6 for i in range(3))]
    n=len(verts)//2
    if not cuts or len(verts)%2 or n<3 or not all(abs(verts[i][j]-verts[i+n][j])<.00001 for i in range(n) for j in range(2)) or any(abs(v[2]-(low[2] if i<n else high[2]))>.00001 for i,v in enumerate(verts)):
        return _orig(name,verts,faces,mat,smooth,bevel)
    from shapely.geometry import box,Polygon
    p=Polygon([v[:2] for v in verts[:n]]).buffer(0)
    if p.is_empty:return _orig(name,verts,faces,mat,smooth,bevel)
    layers=[(low[2],high[2],p)]
    for x,y,z,X,Y,Z in cuts:
        tool=box(x,y,X,Y);tmp=[]
        for a,b,poly in layers:
            if b<=z or a>=Z or not poly.intersects(tool):
                tmp.append((a,b,poly));continue
            if a<z:tmp.append((a,z,poly))
            if b>Z:tmp.append((Z,b,poly))
            if not tool.covers(poly):
                tmp.append((max(a,z),min(b,Z),poly.difference(tool)))
        layers=tmp
    for a,b,p in layers:_prism(name,p,a,b,mat,bevel)
    STATS['carved']+=1
active=False
def begin(modules):
    global active
    active=True
    geo.mesh=_mesh;geo.label=_label;geo.instance=_instance
    for m in modules:
        if hasattr(m,'omit'):OMIT.append(m.omit)
        if hasattr(m,'prepare'):m.prepare()
def finish():
    global active
    active=False
    print('Cutters',len(VOIDS),dict(STATS),flush=True)
