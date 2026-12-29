"""Make the orchestra platform visible through the 013–015 building core.

The full building carries a much earlier brick auditorium prism ending at
1.217 m. The dedicated pit model has always had the correct floor at 1.142 m
and the dressed platform above it. Cut only the footprint of its lift shaft.
Construct a replacement watertight prism for every selected horizontal course,
leaving the remainder of the object, matrix and collections untouched.
"""
import math
from collections import defaultdict
from shapely import Polygon, constrained_delaunay_triangles
import numpy as np

def boundary():
    # Same curved steel edge, jamb flats and split stair as architecture/pit_shell.
    x=-2.018
    a=6.464
    def base(u):
        return 69.742 + 23. - math.sqrt(23.**2-u**2) - .091
    def edge(u):
        return 75.392 - max(0.,abs(u)-4.565)*1.36/(6.384-4.565)+.045
    foot=[(x+u,base(u))for i in range(73) for u in [-a+2.*a*i/72]]
    # Notch for the lower end of the pit stair on house right.
    foot.extend([(x+a,71.122),(x+8.25,71.122),(x+8.25,72.273),(x+a,72.273)])
    foot.extend((x+u,edge(u))for u in (a,4.565,-4.565,-a))
    outline=Polygon(foot)
    assert outline.is_valid and outline.area>60 and base(a)<71.122
    return outline

def cap(shape,low,high,points,surfaces):
    """Add triangulated caps and quads around both outer and inner loops."""
    from shapely.geometry.polygon import orient
    if shape.is_empty or shape.area<1e-9:return
    if shape.geom_type!='Polygon':
        for part in shape.geoms:cap(part,low,high,points,surfaces)
        return
    shape=orient(shape,sign=1.)
    written={}
    def vertex(xy,z):
        key=(*xy,z)
        if key not in written:
            written[key]=len(points)
            points.append(key)
        return written[key]
    for ring in [shape.exterior,*shape.interiors]:
        pts=list(ring.coords)
        for a,b in zip(pts,pts[1:]):
            surfaces.append((vertex(a,low),vertex(b,low),vertex(b,high),vertex(a,high)))
    triangles=constrained_delaunay_triangles(shape)
    assert abs(sum(face.area for face in triangles.geoms)-shape.area)<1.e-6
    for triangle in triangles.geoms:
        ring=triangle.exterior
        xyz=list(ring.coords)[:-1]
        if not ring.is_ccw:xyz=xyz[::-1]
        surfaces.append(tuple(vertex(p,low)for p in reversed(xyz)))
        surfaces.append(tuple(vertex(p,high)for p in xyz))

def islands(n,faces):
    parent=list(range(n))
    def find(i):
        while parent[i]!=i:
            parent[i]=parent[parent[i]]
            i=parent[i]
        return i
    for sides in faces:
        a=find(sides[0])
        for x in sides[1:]:
            b=find(x)
            if b!=a:parent[b]=a
    groups=defaultdict(list)
    for sides in faces:groups[find(sides[0])].append(sides)
    return list(groups.values())

def trim(pts,faces):
    poly=boundary()
    out=[];cells=[];report=[]
    for bag in islands(len(pts),faces):
        idx=sorted({i for f in bag for i in f})
        q=pts[idx]
        lo=float(q[:,2].min());hi=float(q[:,2].max())
        hit=None
        if lo<1.218 and hi>-.24 and hi<1.219:
            bottom=[f for f in bag if all(abs(float(pts[i,2])-lo)<1e-6 for i in f)]
            if len(bottom)==1:
                shape=Polygon(pts[list(bottom[0]),:2]).buffer(0)
                if shape.intersection(poly).area>.001:
                    assert np.logical_or(np.abs(q[:,2]-lo)<1e-6,np.abs(q[:,2]-hi)<1e-6).all()
                    assert len(idx)==2*len(bottom[0])
                    hit=shape.difference(poly)
        if hit is None:
            order={i:k+len(out)for k,i in enumerate(idx)}
            out.extend(q.tolist())
            cells.extend(tuple(order[i]for i in face)for face in bag)
        else:
            assert hit.is_valid
            cap(hit,lo,hi,out,cells)
            report.append([round(lo,4),round(hi,4),round(shape.area-hit.area,4)])
    exposed=sum(r[2] for r in report if 1.141<r[1]<1.218)
    assert exposed>56.0 and abs(exposed-poly.area)<1.,(report,poly.area)
    return out,cells,report

def recut():
    import bpy
    obj=bpy.data.objects.get('Bloomsbury Theatre • lodgebrick')
    assert obj and obj.type=='MESH' and not obj.hide_render
    assert np.allclose(obj.matrix_world,np.identity(4))
    old=obj.data
    xyz=np.empty((len(old.vertices),3),'f4')
    old.vertices.foreach_get('co',xyz.ravel())
    faces=[tuple(p.vertices)for p in old.polygons]
    pos,tri,cuts=trim(xyz.astype('d'),faces)
    mesh=old.copy()
    mesh.name='016 • Well through occupied building core'
    mesh.clear_geometry()
    mesh.from_pydata(pos,[],tri)
    mesh.update(calc_edges=True)
    assert len(mesh.materials)==1 and len(mesh.polygons)==len(tri)
    obj['015 • before opening the well']=old.name
    old.use_fake_user=True
    obj.data=mesh
    return dict(object=obj.name,before=len(faces),after=len(tri),courses_m_m_m2=cuts,
                original=old.name,deck_m=1.142,former_prism_top_m=1.217)

