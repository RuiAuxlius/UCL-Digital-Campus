"""Flat colour for Solid view. The result is sampled at cell centres before
expanding to the four corners. Clock and LUT are data, no frame callbacks.
"""
from __future__ import annotations
import numpy as np
COLOR='Quad Clock'
def contours(coords,positions,nx,ny):
 # Same display geometry as the browser. Give sloping roofs shared eaves,
 # without averaging across the roof-parapet or wall-street discontinuity.
 # Elevations are the measured sample Z in centimetres.
 assert len(positions)==nx*ny
 assert positions[0,0]<positions[1,0] and positions[nx,1]>positions[0,1]
 Z=positions[:,2].astype('i4').reshape(ny,nx)
 V=coords[:nx*ny*4].reshape(ny,nx,4,3)
 for i,(dx,dy) in enumerate([(-1,-1),(1,-1),(1,1),(-1,1)]):
  a=np.roll(Z,-dx,1)-Z;b=np.roll(Z,-dy,0)-Z
  d=np.roll(np.roll(Z,-dy,0),-dx,1)-Z
  x=abs(a)<=53;y=abs(b)<=53;z=(x&y)&(abs(d)<=78)
  delta=np.floor(.5+(x*a+y*b+z*d)/(1+x.astype('i4')+y+z))
  V[1:-1,1:-1,i,2]+=delta[1:-1,1:-1]*.01
 return coords
def active(mesh):
 c=mesh.color_attributes.new(name=COLOR,type='FLOAT_COLOR',domain='POINT')
 mesh.color_attributes.active_color=c
 mesh.color_attributes.render_color_index=mesh.color_attributes.active_color_index
 assert mesh.color_attributes.active_color.name==COLOR
def graph(j,image,palette,srgb):
 import bpy
 title,low,high,hexrow=palette
 nt=bpy.data.node_groups.new('Solid    /    '+title,'GeometryNodeTree')
 nt.is_modifier=True
 nt.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
 nt.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 link=nt.links.new
 def put(kind,x,y,label,line=155):
  g=nt.nodes.new(kind);g.location=x,y;g.label=label;g.name=label;g.width=line
  return g
 def feed(node,k,v):
  if isinstance(v,(float,int)):node.inputs[k].default_value=v
  else:link(v,node.inputs[k])
 def num(op,a,b,x,y,label=None):
  z=put('ShaderNodeMath',x,y,label or op);z.operation=op
  feed(z,0,a);feed(z,1,b)
  return z.outputs[0]
 def attr(title,mode,x,y):
  obj=put('GeometryNodeInputNamedAttribute',x,y,title)
  obj.data_type=mode;obj.inputs['Name'].default_value=title
  return obj.outputs['Attribute']
 source=put('NodeGroupInput',610,520,'Clock surface')
 sink=put('NodeGroupOutput',1560,520,'Preview')
 if j<3:
  clock=put('GeometryNodeInputSceneTime',-2530,420,'UTC').outputs['Frame']
  u=num('SUBTRACT',clock,1.,-2345,424,'Start at 00:00')
  t=num('DIVIDE',u,24.,-2150,424,'24 frames per half hour')
  a=num('FLOOR',t,0,-1950,527,'Index')
  lerp=num('FRACT',t,0,-1950,279,'Fraction of half hour')
  b=num('MINIMUM',num('ADD',a,1.,-1950,50),48.,-1745,50,'Stop at 24:00')
  base=attr('Cell','FLOAT_VECTOR',-1100,-620)
  def sample(offset,y,label):
   row=num('DIVIDE',offset,7.,-1510,y)
   dx=num('FRACT',row,0,-1300,y+57)
   dy=num('DIVIDE',num('FLOOR',row,0,-1300,y-131),7.,-1100,y-131)
   c=put('ShaderNodeCombineXYZ',-897,y,label+' tile')
   feed(c,0,dx);feed(c,1,dy)
   address=put('ShaderNodeVectorMath',-706,y,label+' pixel centre');address.operation='ADD'
   feed(address,0,base);feed(address,1,c.outputs[0])
   k=put('GeometryNodeImageTexture',-502,y,label,201)
   k.interpolation='Closest';k.extension='CLIP';k.inputs['Image'].default_value=image
   link(address.outputs['Vector'],k.inputs['Vector'])
   sep=put('ShaderNodeSeparateXYZ',-256,y,'Channel')
   link(k.outputs['Color'],sep.inputs[0])
   return sep.outputs[(0,2,1)[j]]
  first=sample(a,472,'Before')
  second=sample(b,-75,'After')
  dif=num('SUBTRACT',second,first,-65,40,'Change')
  mid=num('MULTIPLY',dif,lerp,138,40,'Part of interval')
  value=num('ADD',first,mid,335,199,'Interpolated sample')
 else:value=attr('Wind speed'if j==3 else'Daily exposure','FLOAT',285,215)
 factor,origin=[(102.4,20.),(2048.,0.),(256.,128.),(1.,0.),(1.,0.)][j]
 bounds=put('ShaderNodeMapRange',544,180,title)
 bounds.clamp=True;feed(bounds,0,value);feed(bounds,1,(low+origin)/factor);feed(bounds,2,(high+origin)/factor)
 paint=put('ShaderNodeValToRGB',744,180,'Linear display colours',210)
 lane=paint.color_ramp;lane.elements.remove(lane.elements[1]);colors=hexrow.split()
 for i,col in enumerate(colors):
  node=lane.elements[0]if i==0 else lane.elements.new(i/(len(colors)-1))
  node.color=srgb(col)
 link(bounds.outputs[0],paint.inputs[0])
 face=put('GeometryNodeFieldOnDomain',996,172,'One reading per face',178)
 face.data_type='FLOAT_COLOR';face.domain='FACE'
 link(paint.outputs[0],face.inputs['Value'])
 write=put('GeometryNodeStoreNamedAttribute',1225,520,'Solid viewport only',238)
 write.data_type='FLOAT_COLOR';write.domain='POINT'
 write.inputs['Name'].default_value=COLOR
 link(source.outputs[0],write.inputs['Geometry']);link(face.outputs['Value'],write.inputs['Value'])
 link(write.outputs['Geometry'],sink.inputs[0])
 return nt
def attach(objects,j,image,palette,srgb):
 menu=graph(j,image,palette,srgb)
 for o in objects:
  mod=o.modifiers.new('Preview    /    Solid','NODES')
  mod.node_group=menu
  mod.show_render=False
  mod.show_viewport=True
def expected(mesh,cells,seq,j,frame,palette,srgb):
 ids=np.array([int(mesh.attributes['Sample index'].data[i].value) for i in cells])
 if j<3:
  u=(frame-1)/24.;k=int(u)
  band=(0,2,1)[j]
  value=((1.-u+k)*seq[k,ids,band]+(u-k)*seq[min(48,k+1),ids,band])*[.01,.1,.01][j]
 else:
  name='Wind speed' if j==3 else 'Daily exposure'
  value=np.array([float(mesh.attributes[name].data[i].value)for i in cells])
 title,lo,hi,lut=palette
 ramp=np.array([srgb(s)for s in lut.split()]);w=len(ramp)-1
 t=np.maximum(0.,np.minimum(1.,(value-lo)/(hi-lo)))*w;k=np.floor(t).astype('i4');f=(t-k)[:,None]
 return (1.-f)*ramp[k]+f*ramp[np.minimum(k+1,w)]
def evaluate(dg,o,cells,seq,j,frame,palette,srgb):
 mesh=o.data
 observed=o.evaluated_get(dg).data
 colors=observed.color_attributes.active_color
 assert colors and colors.name==COLOR,observed.color_attributes.keys()
 pred=expected(mesh,cells,seq,j,frame,palette,srgb)
 rgb=np.asarray([list(colors.data[i*4].color)for i in cells])
 return float(np.max(np.abs(pred-rgb)))

