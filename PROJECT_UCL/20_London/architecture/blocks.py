"""Small multi-material geometry writer for the city shell and the linked openings.
Metres, winding outward. Every face or placement retains the signed OSM id."""
from array import array
from collections import defaultdict
from math import sin,cos,pi,tau
import bpy,numpy as np
from functools import lru_cache
from geo import CUBE,ends
class Batch:
 def __init__(self):
  self.pos=array('f');self.idx=array('i');self.starts=array('i');self.mats={};self.order=array('i');self.source=array('i');self.uid=0
 def add(self,vs,fs,m):
  off=len(self.pos)//3
  for p in vs:self.pos.extend(p)
  if isinstance(m,str):
   v=self.mats.setdefault(m,len(self.mats));tex=None
  else:tex=m
  for j,f in enumerate(fs):
   self.starts.append(len(self.idx));self.idx.extend(i+off for i in f)
   self.order.append(self.mats.setdefault(tex[j],len(self.mats))if tex else v);self.source.append(self.uid)
 def quad(self,a,b,c,d,m):
  n=len(self.pos)//3;self.pos.extend(a);self.pos.extend(b);self.pos.extend(c);self.pos.extend(d)
  self.starts.append(len(self.idx));self.idx.extend((n,n+1,n+2,n+3))
  self.order.append(self.mats.setdefault(m,len(self.mats)));self.source.append(self.uid)
 def box(self,x,y,z,w,d,h,m,a=0):
  c,s=cos(a),sin(a)
  w*=.5;d*=.5;h*=.5
  self.add([(x+i*c-j*s,y+i*s+j*c,z+k)for k in(-h,h)for i,j in((-w,-d),(w,-d),(w,d),(-w,d))],CUBE,m)
 def pot(self,x,y,z,r,h,m,n=6):
  self.add([(x+r*cos(i*tau/n),y+r*sin(i*tau/n),z+u) for u in (0,h)for i in range(n)],ends(n),m)
 def write(self,name,collection,meta=True):
  import interiors
  n=len(self.starts)
  if not n:return
  me=bpy.data.meshes.new(name)
  me.vertices.add(len(self.pos)//3);me.vertices.foreach_set('co',self.pos)
  me.loops.add(len(self.idx));me.loops.foreach_set('vertex_index',self.idx)
  me.polygons.add(n);me.polygons.foreach_set('loop_start',self.starts)
  for k in self.mats:me.materials.append(interiors.material(k))
  me.polygons.foreach_set('material_index',self.order)
  me.polygons.foreach_set('use_smooth',np.zeros(n,dtype=bool))
  if meta:me.attributes.new('source_osm','INT','FACE').data.foreach_set('value',self.source)
  me.update(calc_edges=True)
  ob=bpy.data.objects.new(name,me);collection.objects.link(ob)
  if meta:ob['district']=True
  return ob
def folder(name,parent):
 c=bpy.data.collections.new(name)
 if parent:parent.children.link(c)
 return c
def layout(tree,kind,name,x,y):
 n=tree.nodes.new(kind);n.location=x,y;n.name=n.label=name;return n
class Openings:
 def __init__(self,version):
  self.rows=defaultdict(list)
  self.catalog={};self.group='London · '+version
 def place(self,tile,key,position,scale,angle,survey):
  k=self.catalog.setdefault(key,len(self.catalog))
  self.rows[tile].append((*position,*scale,angle,k,survey))
 def build(self,make,colls):
  if not self.catalog:return 0,0
  collection=folder(self.group+' • library',None)
  sources=[]
  for code,i in self.catalog.items():
   obj=make(code).write('LN.%05d  '%i+'.'.join(map(str,code)),collection,False)
   obj['aperture_rig']=i
   sources.append(obj)
  # Separate Children uses the order in the source collection. Names also sort identically.
  tree=bpy.data.node_groups.new(self.group+' • geometry','GeometryNodeTree')
  tree.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
  tree.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
  edge=tree.links.new
  source=layout(tree,'NodeGroupInput','Local façade coordinates',-630,229)
  pack=layout(tree,'GeometryNodeCollectionInfo','Openings, returns and trim',-599,-33)
  pack.inputs['Collection'].default_value=collection;pack.inputs['Separate Children'].default_value=True;pack.inputs['Reset Children'].default_value=True
  geom=layout(tree,'GeometryNodeInstanceOnPoints','Fit the surveyed perimeter',83,204)
  end=layout(tree,'NodeGroupOutput','London',396,185)
  geom.inputs['Pick Instance'].default_value=True
  edge(source.outputs[0],geom.inputs['Points']);edge(pack.outputs[0],geom.inputs['Instance'])
  edge(geom.outputs[0],end.inputs[0])
  for j,(title,key,mode)in enumerate([('Instance Index','profile','INT'),('Scale','bay_scale','FLOAT_VECTOR'),('Rotation','street_angle','FLOAT_VECTOR')]):
   n=layout(tree,'GeometryNodeInputNamedAttribute',key,-281,-22-184*j)
   n.data_type=mode;n.inputs['Name'].default_value=key;edge(n.outputs['Attribute'],geom.inputs[title])
  total=0
  for tile,rows in self.rows.items():
   a=np.array(rows,'d')
   def data(q,typ='f'):return np.ascontiguousarray(q,dtype=typ).ravel()
   me=bpy.data.meshes.new(self.group+' positions · '+tile);me.vertices.add(len(rows))
   me.vertices.foreach_set('co',data(a[:,:3]))
   me.attributes.new('profile','INT','POINT').data.foreach_set('value',data(a[:,7],'i'))
   me.attributes.new('source_osm','INT','POINT').data.foreach_set('value',data(a[:,8],'i'))
   me.attributes.new('bay_scale','FLOAT_VECTOR','POINT').data.foreach_set('vector',data(a[:,3:6]))
   r=np.zeros((len(a),3),'f');r[:,2]=a[:,6]
   me.attributes.new('street_angle','FLOAT_VECTOR','POINT').data.foreach_set('vector',r.ravel())
   me.update();obj=bpy.data.objects.new(self.group+' · '+tile,me);colls[tile].objects.link(obj)
   obj.modifiers.new('Bay, height, compass and frame','NODES').node_group=tree
   obj['district']=True;obj['openings']=True;total+=len(rows)
  return len(sources),total
