"""Joinery, packed aggregate, metalwork and stringers for the separate width study."""
import math, numpy as np, bpy, bmesh
from mathutils import Vector,Quaternion,Matrix

def remove_assembly(o,condition):
 bm=bmesh.new();bm.from_mesh(o.data)
 seen=set()
 drop=[]
 for v in bm.verts:
  if v in seen:continue
  seen.add(v);queue=[v]
  for a in queue:
   for e in a.link_edges:
    b=e.other_vert(a)
    if b not in seen:seen.add(b);queue.append(b)
  pts=np.array([(o.matrix_world@p.co)[:]for p in queue])
  if condition(pts.min(0),pts.max(0)):drop.extend(queue)
 count=len(drop)
 if count:
  bmesh.ops.delete(bm,geom=drop,context='VERTS')
  bm.to_mesh(o.data);o.data.update()
 bm.free()
 return count

def apply(c,root,width):
 X,Y,Z=root;U=X+width
 # Remove only the old sloping trim, backing, rails and sockets. Other
 # components packed into these draw batches belong to the adjacent stair.
 obj=lambda key:next(o for o in c.objects if o.name.startswith(key+' • '))
 def mat(key):return obj(key).active_material
 stone=mat('Sunken terrazzo hall');coal=mat('Folded handrail')
 strip=mat('Abrasion strip');metal=mat('Folded brass return')
 atlas=bpy.data.materials.new('Bedford • grey exposed terrazzo')
 atlas.use_nodes=True;atlas.diffuse_color=(.215,.214,.201,1.)
 n=atlas.node_tree.nodes;w=atlas.node_tree.links
 principled=n.get('Principled BSDF')
 coord=n.new('ShaderNodeTexCoord');coord.location=(-900,70)
 cells=n.new('ShaderNodeTexVoronoi');cells.location=(-690,150);cells.inputs['Scale'].default_value=265.
 cells.feature='F1';cells.voronoi_dimensions='3D'
 w.new(coord.outputs['Object'],cells.inputs['Vector'])
 grey=n.new('ShaderNodeRGBToBW');grey.location=(-460,130);w.new(cells.outputs['Color'],grey.inputs['Color'])
 ramp=n.new('ShaderNodeValToRGB');ramp.location=(-290,220);cr=ramp.color_ramp
 cr.elements[0].position=.19;cr.elements[0].color=(.072,.067,.064,1.)
 cr.elements[1].position=.806;cr.elements[1].color=(.373,.363,.344,1.)
 cr.elements.new(.434).color=(.19,.185,.175,1.)
 w.new(grey.outputs['Val'],ramp.inputs['Fac']);w.new(ramp.outputs[0],principled.inputs['Base Color'])
 bump=n.new('ShaderNodeBump');bump.location=(-242,-120)
 bump.inputs['Strength'].default_value=.21;bump.inputs['Distance'].default_value=.00045
 w.new(cells.outputs['Distance'],bump.inputs['Height']);w.new(bump.outputs['Normal'],principled.inputs['Normal'])
 principled.inputs['Roughness'].default_value=.322
 principled.inputs['Coat Weight'].default_value=.412
 principled.inputs['Coat Roughness'].default_value=.219
 faded=atlas.copy();faded.name='Bedford • terrazzo with chalk flecks'
 r=next(q for q in faded.node_tree.nodes if q.type=='VALTORGB').color_ramp
 for e in r.elements:e.color=(*[min(x*1.053,1.)for x in e.color[:3]],1.)
 for name in ['Lower reception stair','Sunken terrazzo hall']:
  obj(name).data.materials[0]=atlas if name.startswith('Lower')else faded
 removed={}
 for name in ('Folded handrail','Radius joint','Intermediate rail'):
  count=remove_assembly(obj(name),lambda a,b:a[0]>X-.045 and b[0]<U+.02)
  assert count>0
  removed[name]=count
 count=remove_assembly(obj('Sunken terrazzo hall'),lambda a,b: a[1]>Y-.02 and b[1]<Y+1.82 and
   ((a[0]>X-.38 and b[0]<X+.04) or a[0]>U-.025))
 # Two original stringers and one horizontal block.
 assert count==24,count
 removed['stringers']=count
 # Replace the pointed, freestanding slab with full-depth pitched cheeks.
 def mesh(name,vertices,faces,m,edge=.0,smooth=False):
  data=bpy.data.meshes.new('Level 3   /   '+name)
  data.from_pydata(vertices,[],faces);data.materials.append(m);data.update()
  assert not data.validate(verbose=False)
  o=bpy.data.objects.new(name,data);c.objects.link(o);o.location=root
  if edge:
   bevel=o.modifiers.new('Rolled edge','BEVEL');bevel.width=edge;bevel.segments=3
   bevel.harden_normals=True;bevel.limit_method='ANGLE'
  if smooth:
   for f in data.polygons:f.use_smooth=True
  return o
 def section(name,a,b,polygon,m,edge=.0):
  # Polygon ref: (station,elevation). Keep normals outward.
  vs=[(x,y,z)for x in (a,b)for y,z in polygon]
  l=len(polygon);f=[tuple(reversed(range(l))),tuple(range(l,2*l))]
  f.extend((j,(j+1)%l,(j+1)%l+l,j+l)for j in range(l))
  return mesh(name,vs,f,m,edge)
 def block(name,a,b,p,q,z,h,m,edge=0):
  return section(name,a,b,[(p,z),(q,z),(q,h),(p,h)],m,edge)
 for a,b,name in [(-.347,.0008,'West'),(width-.0008,width+.785,'East')]:
  section(name+'   /   sloping terrazzo',a,b,[(-.001,-.19),(1.8,-.19),(1.8,.887),(1.538,.892),(.00,.158)],faded,.003)
 block('Raised floor under bench',width+.785,390.72-X,.0,1.8,-.246,.888,atlas,.0015)
 # A sloping fascia covers the narrow triangular gap under the return.
 section('East   /   core return',width+.748,width+.786,[(0.,0.),(1.565,0.),(1.565,.889),(0.,.889)],stone,.002)
 # Offset the rubber post bases from each nosing. The two flanking posts
 # sit on the stringer. The centre knee starts one tread above the slab.
 def tube(name,points,r,m,radial=20):
  pv=list(map(Vector,points));verts=[];faces=[]
  for i,p in enumerate(pv):
   d=(pv[min(i+1,len(pv)-1)]-pv[max(i-1,0)]).normalized()
   a=d.cross(Vector((1,0,0))).normalized()
   b=d.cross(a).normalized()
   for j in range(radial):
    angle=2*math.pi*j/radial
    verts.append(tuple(p+r*(a*math.cos(angle)+b*math.sin(angle))))
    if i:
     v=(i-1)*radial+j;k=(i-1)*radial+(j+1)%radial
     faces.append((v,k,k+radial,v+radial))
  o=mesh(name,verts,faces,m,0,True)
  return o
 for j,x in enumerate([-.123,width*.50,width+.132]):
  prefix=('Return','Centre','Pier')[j]+'   /   '
  s=.135 if j==1 else .097;t=1.659
  h=.148 if j==1 else .158+s*.477
  points=[(x,s,h-.018),(x,s,h+.09),(x,s,1.015)]
  def bend(A,B,C):
   for k in range(1,13):
    a=k/12
    points.append(tuple((1.-a)**2*np.array(A)+2*a*(1.-a)*np.array(B)+a*a*np.array(C)))
  bend(points[-1],(x,s,1.115),(x,s+.113,1.171))
  points.append((x,t-.103,1.816))
  bend(points[-1],(x,t,1.865),(x,t,1.713))
  points.extend([(x,t,.973),(x,t,.868)])
  tube(prefix+'formed black steel',points,.022,coal,24)
  tube(prefix+'lower tie',[(x,s,.513),(x,t,1.257)],.012,coal,16)
  for y,k in [(s,h),(t,.889)]:
   tube(prefix+'heel',[(x,y,k-.016),(x,y,k+.034),(x,y,k+.04)],.029,strip,24)
   tube(prefix+'hood',[(x,y,k+.027),(x,y,k+.034)],.034,coal,24)
 # Side screen and split guard. Only the steel plinth below the lift
 # platform is solid. Retain the frame, sill and the existing glass.
 frame=obj('Platform lift side frame')
 M=frame.matrix_world.copy();inv=M.inverted()
 for p in frame.data.vertices:
  pt=M@p.co
  if pt.z>Z+1.5:pt.z=Z+.878
  p.co=inv@pt
 frame.data.update()
 def finish(name,grey,metallic=.0,rough=.43):
  f=bpy.data.materials.new('Bedford   /   '+name);f.use_nodes=True
  albedo=tuple(grey) if isinstance(grey,tuple) else (grey,grey,grey)
  f.diffuse_color=(*albedo,1)
  q=f.node_tree.nodes.get('Principled BSDF')
  q.inputs['Base Color'].default_value=f.diffuse_color[:]
  q.inputs['Roughness'].default_value=rough
  q.inputs['Metallic'].default_value=metallic
  return f
 steel=finish('stove enamel',(.027,.03,.036),.39,.37)
 seal=finish('satin rubber',(.008,.009,.010))
 bright=finish('nickel',(.48,.49,.5),.83,.248)
 def panel():
  m=finish('laminated glass',(.078,.12,.14),.54,.118)
  n=m.node_tree.nodes;l=m.node_tree.links
  q=n.get('Principled BSDF');out=n.get('Material Output')
  q.location=(-460,70);out.location=(140,70)
  fresnel=n.new('ShaderNodeFresnel');fresnel.location=(-630,260);fresnel.inputs['IOR'].default_value=1.53
  tr=n.new('ShaderNodeBsdfTransparent');tr.location=(-444,330)
  tr.inputs['Color'].default_value=(.896,.943,.944,1.)
  mix=n.new('ShaderNodeMixShader');mix.location=(-80,220)
  l.new(fresnel.outputs[0],mix.inputs[0]);l.new(tr.outputs[0],mix.inputs[1]);l.new(q.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],out.inputs[0])
  return m
 glass=panel()
 for k in ('Platform screen','Platform return'):obj(k).data.materials[0]=glass
 for side in (-1,1):
  p=-2.79+side*.67
  block('Platform   /   sill',p-.048,p+.048,.052,1.791,.852,.932,steel,.007)
  for j in range(1,11):
   h=.078*j
   block('Platform   /   concertina apron',p-.084,p+.084,.005,1.798,h-.012,h+.012,seal,.008)
  for v0 in (.098,1.711):
   block('Platform   /   stanchion',p-.045,p+.045,v0-.044,v0+.044,.903,1.984,steel,.007)
   for h in (.979,1.763):
    block('Platform   /   hinge',p-.051,p+.051,v0-.061,v0+.061,h,h+.09,bright,.005)
    for u in (h+.02,h+.07):
     block('Platform   /   set screw',p-.054,p+.054,v0-.004,v0+.004,u-.005,u+.005,steel,.003)
 block('Platform   /   safety edge',-3.47,-2.11,-.013,.023,.018,.059,seal,.008)
 # Repair the side between the two flights. The former base and raking
 # soffit met at the toe only. Profile follows both nosings.
 west=obj('Sunken terrazzo hall')
 removed['spine']=remove_assembly(west,lambda a,b:a[0]>X-.82 and b[0]<X+.03 and a[1]>Y-.03 and b[1]<Y+1.82)
 assert removed['spine']==16,removed
 section('Lift bay   /   tapered return',-.797,-.3467,[(-.001,-.19),(1.8,-.19),(1.8,.887),(1.538,.892),(.00,.158)],faded,.003)
 block('North   /   wall base under lining',width+.658,width+.815,.015,1.8,-.24,.888,atlas,.001)
 # Sliding A-board on the shoulder beside the west column. Each leaf is
 # hinged to a folded steel arc. No commercial artwork or borrowed pixels.
 blue=finish('wayfinding indigo',(.019,.034,.067),.05,.34)
 canvas=finish('poster paper',(.65,.634,.55))
 yellow=finish('lettering ochre',(.72,.52,.229))
 def board(name,x,y,z,w,t,h,m,r=.0):
  return block(name,x-w/2,x+w/2,y-t/2,y+t/2,z,z+h,m,r)
 x=-.475;y=2.171;r=.32
 for sgn in (-1,1):
  for side in (-1,1):
   xx=x+side*(r-.015)
   base=y+sgn*.314
   tube('A-board   /   frame',[(xx,base,.889),(xx,base,1.024),(xx,y,2.348)],.024,steel,16)
   tube('A-board   /   shoe',[(xx,base,.889),(xx,base,.951)],.031,seal,16)
   tube('A-board   /   stay',[(xx,y-.228,1.402),(xx,y+.228,1.402)],.009,bright,10)
  poly=[(y+sgn*.265-.012,1.191),(y+sgn*.265+.012,1.191),(y+.012,2.355),(y-.012,2.355)]
  section('A-board   /   folded panel',x-r+.01,x+r-.01,poly,steel,.006)
 def archleaf(name,x0,y0,z0,w,h,t,m):
  coords=[(-w/2,0),(w/2,0)]+[(w*.5*math.cos(i*math.pi/32),h+w*.5*math.sin(i*math.pi/32))for i in range(33)]
  l=len(coords)
  vs=[(x0+a,y0+j,z0+b)for j in (-t*.5,t*.5)for a,b in coords]
  faces=[tuple(range(l)),tuple(reversed(range(l,l*2)))]
  faces.extend((i,i+l,(i+1)%l+l,(i+1)%l)for i in range(l))
  return mesh(name,vs,faces,m,.005)
 archleaf('A-board   /   rolled head',x,y,2.287,.617,.056,.069,steel)
 archleaf('A-board   /   inset header',x,y-.037,2.336,.54,.004,.005,blue)
 for i in range(5):
  a=x+(i-2)*.055
  board('A-board   /   header strokes',a,y-.043,2.407,.033,.006,.081-.013*abs(i-2),yellow,.001)
 # Right-angle black lacquer return extends the existing oak desk up to
 # the arch. The aisle and both legacy routes remain clear of its end.
 end=width-1.004
 oak=next(o.active_material for o in bpy.context.scene.objects if o.name.startswith('Enquiry ledge • io14Oak'))
 board('Reception   /   return kick',.5*(end+4.134),2.657,.888,4.134-end-.061,.684,.088,seal,.005)
 board('Reception   /   return',.5*(end+4.125),2.657,.961,4.125-end,.741,.833,steel,.009)
 for j in range(4):
  dx=(4.125-end)/4
  board('Reception   /   drawer',end+(j+.5)*dx,2.269,.984,dx-.006,.03,.771,steel,.004)
 board('Reception   /   stepped oak rim',.5*(end+4.156),2.635,1.757,4.156-end+.065,.865,.294,oak,.007)
 board('Reception   /   counter top',.5*(end+4.156),2.635,2.039,4.156-end+.093,.878,.037,oak,.006)
 board('Reception   /   leaflet holder',end+.299,2.415,2.073,.248,.103,.212,seal,.004)
 board('Reception   /   display',end+.299,2.358,2.109,.238,.013,.165,canvas,.002)
 board('Reception   /   display header',end+.299,2.35,2.157,.198,.009,.098,blue)
 for j in range(3):
  board('Reception   /   display line',end+.295,2.343,2.183+.018*j,.109+.029*j,.006,.006,canvas)
 # Sparse formwork stains break up the pier without changing the stair geometry.
 concrete=finish('formwork concrete',(.315,.288,.228),0,.615)
 nodes=concrete.node_tree.nodes;links=concrete.node_tree.links
 p=nodes.get('Principled BSDF')
 coords=nodes.new('ShaderNodeTexCoord');coords.location=(-1100,0)
 k=nodes.new('ShaderNodeTexNoise');k.location=(-870,180)
 k.inputs['Scale'].default_value=5.2;k.inputs['Detail'].default_value=9.0;k.inputs['Roughness'].default_value=.713
 links.new(coords.outputs['Object'],k.inputs['Vector'])
 cr=nodes.new('ShaderNodeValToRGB');cr.location=(-616,220)
 cr.color_ramp.elements[0].position=.284;cr.color_ramp.elements[0].color=(.081,.073,.061,1.)
 cr.color_ramp.elements[1].position=.733;cr.color_ramp.elements[1].color=(.40,.352,.298,1.)
 links.new(k.outputs['Fac'],cr.inputs[0]);links.new(cr.outputs[0],p.inputs['Base Color'])
 pits=nodes.new('ShaderNodeTexNoise');pits.location=(-850,-209)
 pits.inputs['Scale'].default_value=148.;pits.inputs['Detail'].default_value=2.
 links.new(coords.outputs['Object'],pits.inputs['Vector'])
 bb=nodes.new('ShaderNodeBump');bb.location=(-388,-117);bb.inputs['Strength'].default_value=.337;bb.inputs['Distance'].default_value=.00082
 links.new(pits.outputs['Fac'],bb.inputs['Height']);links.new(bb.outputs[0],p.inputs['Normal'])
 obj('Vestibule column').data.materials[0]=concrete
 # A patch of reflected sky from each aperture on the high side.
 def aperture(name,place,target,w,h,power,angle):
  src=bpy.data.lights.new(name,'AREA')
  src.energy=power;src.shape='RECTANGLE';src.size=w;src.size_y=h
  src.color=(.625,.818,1.);src.spread=angle
  lamp=bpy.data.objects.new(name,src);c.objects.link(lamp)
  lamp.location=root+Vector(place);lamp.rotation_euler=(Vector(target)-Vector(place)).to_track_quat('-Z','Y').to_euler()
  return lamp
 aperture('Sky   /   stair glass',(.271,3.952,3.592),(.484,-.73,.0),1.757,.331,98.,.402)
 aperture('Sky   /   double doors',(1.774,3.952,3.592),(1.998,-.623,.0),1.385,.312,86.,.466)
 aperture('Sky   /   door return',(-1.785,3.952,3.592),(-1.691,-.82,.0),1.293,.431,70.,.448)
 # The public path is clear at the two new fixtures. Test distance to the
 # actual bounding boxes including projecting cap and folds.
 removed['bounds']=[[-.805,-.145,1.817,2.523],[end-.062,4.207,2.191,3.076]]
 return removed

