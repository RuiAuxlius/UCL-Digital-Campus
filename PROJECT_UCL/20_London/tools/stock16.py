"""A small stack of processes for a pressed paper theatre ticket in Cycles.

All dimensions of the flat pattern are in mm. The actual supporting surface
is sampled from the evaluated site mesh. The card has two faces, a bevelled
print mask, the thickness of the stock and separate walls in the perforations.
"""
import math,sys
from math import sin,cos,pi
from collections import Counter
import numpy as np
import shapely as sh
from letterpress16 import *
def die():
 # Round corners, two scallops at the tear line and 25 actual holes.
 card=sh.box(1.62,1.62,156.38,64.38).buffer(1.62,quad_segs=7)
 holes=[sh.Point(126,y).buffer(1.63,quad_segs=8)for y in(0,66)]
 for y in np.linspace(3.,63.,25):
  holes.append(sh.LineString([(126,y-.54),(126,y+.54)]).buffer(.159,quad_segs=3))
 card=card.difference(sh.union_all(holes))
 assert card.is_valid and len(card.interiors)==25
 # Break up long spans before bending, so contact follows the real mesh.
 x=np.linspace(0,158,34);y=np.linspace(0,66,16)
 boxes=sh.box(x[:-1,None],y[:-1],x[1:,None],y[1:])
 pieces=sh.get_parts(sh.intersection(boxes.reshape(-1),card))
 pieces=pieces[(sh.get_type_id(pieces)==3)&(sh.area(pieces)>1e-8)]
 tris=sh.get_parts(sh.constrained_delaunay_triangles(pieces))
 assert abs(sh.area(tris).sum()-card.area)<1e-5
 by={};faces=[];rim={};edges=Counter()
 for tri in tris:
  face=[]
  for u,v in list(sh.orient_polygons(tri).exterior.coords)[:-1]:
   uv=(round(u,6),round(v,6));face.append(by.setdefault(uv,len(by)))
  assert len(set(face))==3
  faces.append(face)
  for i,j in zip(face,face[1:]+face[:1]):
   k=tuple(sorted((i,j)));edges[k]+=1
   if k in rim:
    assert rim.pop(k)==(j,i)
   else:rim[k]=i,j
 n=len(by);st=len(faces)
 assert n-len(edges)+st==-24 and max(edges.values())==2
 f=faces+[[n+i for i in r[::-1]]for r in faces]
 f.extend([[j,i,i+n,j+n]for i,j in rim.values()])
 count=Counter()
 for row in f:
  count.update(tuple(sorted((a,b)))for a,b in zip(row,row[1:]+row[:1]))
 assert set(count.values())=={2}
 assert 2*n-len(count)+len(f)==-48
 return np.array(list(by.keys())),f,dict(faces=len(f),vertices=2*n,flat=st,walls=len(rim),area_mm2=round(card.area,5),holes=25)
# Stalls C, place 8. Sightline and position computed from the stage plan in
# tools/seating16.py. The two removable rows are stowed over the pit.
def positions():
 from seating16 import c8
 *start,angle=c8()
 local=(.018,-.136)
 a,b=local
 return {1:(33.386,73.775,.554,-2.982),2:(-10.29,39.43+1.5*31.83/8-.171,2.326,pi/2-.132),
  3:(start[0]+a*cos(angle)-b*sin(angle),start[1]+a*sin(angle)+b*cos(angle),start[2]+.478,angle-.115)}
def find(s,site,uv,loc=None):
 from mathutils import Vector
 import bpy
 bpy.context.window.scene=s;s.view_layers[0].update()
 dg=bpy.context.evaluated_depsgraph_get()
 x,y,z,a=loc or positions()[site];names=Counter()
 def to_world(u,v):
  u,v=(u-79)*.001,(v-33)*.001
  return (x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a))
 def sample(u,v,t=.114):
  X,Y=to_world(u,v)
  hit,p,no,i,obj,mat=s.ray_cast(dg,Vector((X,Y,z+t)),Vector((0,0,-1)),distance=.235)
  if not hit:raise ValueError(('No support',X,Y,z))
  names[obj.name]+=1
  return p.z
 base=np.array([sample(u,v)for u,v in uv])
 zm,zM=base.min(),base.max()
 print('Contact',site,(x,y,z),round(zm,6),round(zM,6),names.most_common(6),flush=True)
 assert np.ptp(base)<.033 and max(abs(z-zm),abs(z-zM))<.038
 def bend(u,v):
  a=(u-79)/79;b=(v-33)/33
  # A corner curls up at the counterfoil. The billow is interrupted at
  # the die-cut seam. The opposite edge is held by its own weight.
  return .000083+.0005*b*b+.00018*abs(a)+.00266*(max((u-125)/33,0))**2*((.62-.38*b)**2)+.00021*max(0,b+a-.73)**2
 pos=np.array([(*to_world(u,v),h+bend(u,v))for (u,v),h in zip(uv,base)])
 stats={'distinct':len(names),'rest':[round(zm,7),round(zM,7)],'support':names.most_common(8),'centre':[x,y,round(sample(79,33)+bend(79,33)+.000304,7)],'angle':a}
 return pos,stats
def material():
 import bpy
 m=bpy.data.materials.new('C8 • Ink, hot foil and tooth')
 m.use_nodes=True;m.diffuse_color=(.73,.62,.49,1)
 nt=m.node_tree
 p=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED');p.location=(306,272)
 next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL').location=(626,270)
 def node(k,label,x,y):
  n=nt.nodes.new('ShaderNode'+k);n.location=(x,y);n.label=label;return n
 def join(n,a,v,b):nt.links.new(n.outputs[a],v.inputs[b])
 coord=node('TexCoord','Flat pattern',-1100,213)
 for k,fn in enumerate(['Overtones.png','Emboss.png']):
  check=read(L/'Letterpress.json')
  assert sha(T/fn)==check['sheets'][fn]
  tex=node('TexImage','Letterpress'if k else'Ink',-828,568-k*374)
  data=bpy.data.images.load(str(T/fn),check_existing=False)
  if k:data.colorspace_settings.name='Non-Color'
  data.pack();tex.image=data;tex.extension='EXTEND'
  join(coord,'UV',tex,'Vector')
  if not k:join(tex,0,p,'Base Color')
 fleck=node('TexNoise','Paper grain / 0.19 mm',-827,-192)
 fleck.inputs['Scale'].default_value=5233;fleck.inputs['Detail'].default_value=2.86
 fleck.inputs['Distortion'].default_value=.37
 join(coord,'Object',fleck,'Vector')
 fibre=node('Bump','Stock',-388,-68)
 fibre.inputs['Distance'].default_value=.000071;fibre.inputs['Strength'].default_value=.3
 join(fleck,'Fac',fibre,'Height')
 press=node('Bump','Plate',-93,137)
 press.inputs['Distance'].default_value=.000081;press.inputs['Strength'].default_value=.765
 join(tex,0,press,'Height');join(fibre,0,press,'Normal');join(press,0,p,'Normal')
 rough=node('MapRange','Ink depth',-368,400)
 for j,value in enumerate([.234,.71,.459,.769],1):rough.inputs[j].default_value=value
 join(tex,0,rough,0);join(rough,0,p,'Roughness')
 p.inputs['Specular IOR Level'].default_value=.213
 return m
def place(s,k):
 import bpy
 from mathutils import Vector
 uv,faces,info=die()
 pos,contact=find(s,k,uv)
 xyz=np.vstack((pos+[0.,0.,.000304],pos))
 centre=np.array(contact['centre'])
 m=bpy.data.meshes.new('C8 / Perforated counterfoil')
 m.from_pydata((xyz-centre).tolist(),[],faces)
 assert not m.validate();m.update()
 u=m.uv_layers.new(name='Press')
 for face in m.polygons:
  v=face.index
  face.material_index=int(v>=info['flat'])
  face.use_smooth=v<2*info['flat']
  for j in face.loop_indices:
   a,b=uv[m.loops[j].vertex_index%len(uv)]
   u.data[j].uv=(a/158,b/66)
 m.materials.append(material())
 body=bpy.data.materials.new('C8 • Paper core')
 body.diffuse_color=(.788,.694,.493,1);body.roughness=.831;m.materials.append(body)
 obj=bpy.data.objects.new('C8  /  Stalls     •     film prop',m)
 obj.location=Vector(centre)
 obj['Pressed stock']='304 µm';obj['Source']='tools/letterpress16.py';obj['Seat']='Stalls C8'
 s.collection.objects.link(obj);s.view_layers[0].update()
 assert all(i.packed_file for i in bpy.data.images if i.name.startswith(('Emboss','Overtones')))
 return dict(**info,**contact)
if __name__=='__main__':
 print(die()[2],positions())

