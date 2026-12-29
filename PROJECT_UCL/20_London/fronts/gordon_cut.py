"""Registration and cut lines for the 16–26 Gordon Square addition.
Preserve all unrelated original faces and all unselected city point records.
Use only explicit source_osm ids, verified collection names and horizontal
faces of the legacy triangulated datum, never a broad bounding-box removal.
"""
from pathlib import Path
import json,math,numpy as np
from math import sin,cos
from shapely import Polygon,constrained_delaunay_triangles
def local(v,site):
 c,s=cos(site.ang),sin(site.ang)
 u=np.array(v,'d')
 u[:,:2]=(u[:,:2]-site.foot[0])@np.array([[c,-s],[s,c]])
 return u
def global_xy(x,y,site):
 c,s=cos(site.ang),sin(site.ang)
 return (site.foot[0][0]+x*c-y*s,site.foot[0][1]+x*s+y*c)
def limit(site):
 a,b,c,d=site.EXCAVATE
 return Polygon([global_xy(x,y,site)for x,y in [(a,c),(b,site.NORTH_LIMIT),(b,d),(a,d)]])
def trim(face,area):
 # Subtract only plane intersections. Correct triangulation includes hollow
 # outlines if the cut happens to lie wholly inside one of the source faces.
 p=Polygon(face[:,:2])
 if p.area<1e-10 or not p.is_valid:return None
 hit=area.intersection(p)
 if hit.area<.000001:return None
 clipped=p.difference(area);z=face[0,2]
 out=[]
 for triangle in constrained_delaunay_triangles(clipped).geoms:
  if triangle.area<1e-9:continue
  v=[(x,y,z)for x,y in list(triangle.exterior.coords)[:-1]]
  out.append(v if triangle.exterior.is_ccw==p.exterior.is_ccw else v[::-1])
 assert abs(p.area-hit.area-sum(Polygon([q[:2]for q in t]).area for t in out))<2e-5
 return out,hit.area
def cutting(source,position,area):
 # Vertical edge faces are below paving and partly inside the sunken court.
 # Trim all polygons intersected by four vertical planes, with unchanged z
 # even when the plane cuts a wall at an oblique angle.
 p=np.array(position[list(source)],'d')
 if np.ptp(p[:,2])<.00001:return trim(p,area)
 # Each vertical datum edge projects to a straight line on the street map.
 from shapely import LineString
 d=p[:,:2]-p[0,:2];r=d[np.argmax((d*d).sum(axis=1))]
 rr=np.dot(r,r)
 if rr<1e-11:return
 t=(d@r)/rr
 if np.max(np.abs(d-t[:,None]*r))>1e-4:return
 a,b=min(t),max(t)
 l=LineString([p[0,:2]+r*a,p[0,:2]+r*b])
 u=l.intersection(area)
 if u.is_empty or u.geom_type!='LineString' or u.length<1.e-6:return
 q=sorted((np.array(pt)-p[0,:2])@r/rr for pt in [u.coords[0],u.coords[-1]])
 cut=Polygon([(q[0],-10),(q[1],-10),(q[1],10),(q[0],10)])
 flat=np.array([(v,z,0.)for v,z in zip(t,p[:,2])])
 piece=trim(flat,cut)
 if piece is None:return
 c,h=piece
 return [[(*tuple(p[0,:2]+r*v),z) for v,z,_ in tri]for tri in c],0.
def levels(me):
 v=np.empty((len(me.vertices),3),'f4');me.vertices.foreach_get('co',v.ravel())
 return v
def ground(ob,area):
 import bpy
 me=ob.data
 v=levels(me);lo,hi=area.bounds[:2],area.bounds[2:]
 if np.any(v[:,:2].min(axis=0)>=hi)or np.any(v[:,:2].max(axis=0)<=lo):return
 # Ground is generated in metre coordinates, not transformed units.
 if np.max(abs(np.asarray(ob.matrix_world)-np.eye(4)))>1e-4:return
 faces=[];am=[];verts=v.tolist();count=0;totals={}
 for p in me.polygons:
  source=list(p.vertices);v0=v[source]
  new=None
  if (v0[:,2].max()<-.017 and v0[:,2].min()>-.779 and (v0[:,:2].min(axis=0)<hi).all()and(v0[:,:2].max(axis=0)>lo).all()):
   new=cutting(source,v,area)
  if new is None:
   faces.append(source);am.append((p.material_index,p.use_smooth));continue
  shapes,area_lost=new
  if area_lost:
   z=str(round(float(v0[0,2]),3));totals[z]=totals.get(z,0)+area_lost
  count+=1
  for t in shapes:
   data=list(range(len(verts),len(verts)+len(t)))
   verts.extend(t);faces.append(data);am.append((p.material_index,p.use_smooth))
 if not count:return
 # Only geo.py ground primitives have no additional fields and polygon-only
 # materials. Reject unexpected source geometry instead of dropping attributes.
 extra=[a.name for a in me.attributes if a.name not in ('position','material_index','sharp_face')and not a.name.startswith('.')]
 assert len(extra)==0,(me.name,extra)
 assert me.users==1 and not me.shape_keys and len(me.uv_layers)==0
 old=me.name
 new=bpy.data.meshes.new('Re-cut • '+old);new.from_pydata(verts,[],faces)
 for m in me.materials:new.materials.append(m)
 for p,(m,s)in zip(new.polygons,am):
  p.material_index=m;p.use_smooth=s
 new.update()
 assert len(new.polygons)==len(faces)
 ob.data=new
 me.use_fake_user=True
 return dict(object=ob.name,source=old,cut=new.name,changed_polys=count,original=len(me.polygons),result=len(new.polygons),area_m2={k:round(v,3)for k,v in totals.items()})
def dig(objects,site):
 area=limit(site);datum=[]
 for ob in objects:
  if ob.type!='MESH' or ob.parent or ob.hide_render or ob.get('district'):continue
  if len(ob.data.polygons)>150000:continue
  # Only test near-horizontal slabs spanning many complete houses. Size
  # estimates from actual coordinates are independent of object names.
  box=list(ob.bound_box)
  if max(x[0]for x in box)<62.89 or min(x[0]for x in box)>135:continue
  if max(x[1]for x in box)<63. or min(x[1]for x in box)>92.:continue
  if max(x[0]for x in box)-min(x[0]for x in box)<48:continue
  if max(x[2]for x in box)>.06 or min(x[2]for x in box)>-.019:continue
  row=ground(ob,area)
  if row:datum.append(row)
 print('DATUM',datum,flush=True)
 m={}
 for row in datum:
  for k,v in row['area_m2'].items():m[k]=m.get(k,0)+v
 # Confirm the aperture on each surface with aggregate horizontal area.
 for z,k in [('-0.72',1),('-0.3',2),('-0.22',1)]:assert abs(m.get(z,0)-area.area*k)<.05,(z,m,area.area)
 # Roads, footways and the underlying park have different extents. Pair
 # each top and underside instead of demanding a full overlap for them.
 for a,b in [('-0.254','-0.024'),('-0.255','-0.026'),('-0.27','-0.03')]:
  assert m.get(a,0)>8 and abs(m[a]-m.get(b,0))<.1,(a,b,m)
 assert .835<(m['-0.254']+m['-0.255'])/area.area<1,(m,area.area)
 # Only three unadorned slabs are crossed. Preserve kerb, pavement and
 # street tree data. No partial cut of a top surface above the zero plane.
 assert len(datum)==3 and len(m)==9,datum
 assert -.9<min(float(x)for x in m) and max(float(x)for x in m)<-.014
 return dict(aperture_plan_m2=round(area.area,4),faces_by_z=m,edits=datum)
def indices(me):
 att=me.attributes['source_osm'];a=np.empty(len(att.data),dtype='i4');att.data.foreach_get('value',a)
 return att.domain,a
def context(site):
 import bpy,bmesh
 removed=[];osm=site.REPLACE_OSM
 for ob in list(bpy.data.objects):
  if ob.type!='MESH' or not ob.get('district') or not 'source_osm'in ob.data.attributes:continue
  me=ob.data
  kind,a=indices(me);mask=np.isin(a,osm)
  if not mask.any():continue
  assert kind in ('POINT','FACE')and me.users==1
  old=me.name;new=me.copy()
  new.name='Replaced • '+old
  bm=bmesh.new();bm.from_mesh(new)
  if kind=='POINT':
   bm.verts.ensure_lookup_table();elements=[bm.verts[i]for i in np.flatnonzero(mask)]
   bmesh.ops.delete(bm,geom=elements,context='VERTS')
  else:
   bm.faces.ensure_lookup_table();elements=[bm.faces[i]for i in np.flatnonzero(mask)]
   bmesh.ops.delete(bm,geom=elements,context='FACES')
  bm.to_mesh(new);bm.free();new.update()
  other,b=indices(new)
  assert other==kind and np.array_equal(a[~mask],b)
  if kind=='POINT':
   for key in ('profile','bay_scale','street_angle'):
    xtype=me.attributes[key].data_type
    n=3 if xtype=='FLOAT_VECTOR'else 1
    def scan(mesh):
     v=np.empty((len(mesh.vertices),n),np.int32 if n==1 else np.float32)
     mesh.attributes[key].data.foreach_get('vector' if n==3 else 'value',v.ravel())
     return v
    assert np.array_equal(scan(me)[~mask],scan(new)),key
  ob.data=new;me.use_fake_user=True
  removed.append(dict(object=ob.name,original=old,result=new.name,domain=kind,deleted={str(h):int(np.sum(a==h))for h in osm}))
 print('ANNEXES',removed,flush=True)
 assert any(e['domain']=='POINT'for e in removed) and any(all(n>0 for n in e['deleted'].values())and e['domain']=='FACE'for e in removed)
 return removed
def integrate(site):
 import bpy
 return dict(datum=dig(list(bpy.context.scene.objects),site),annexes=context(site))

