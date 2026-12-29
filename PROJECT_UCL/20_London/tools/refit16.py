"""Local construction study for the original photographic gates.
Each modification is a metric 3D operation. It affects the whole room,
including oblique views and shadows. Nothing depends on pixel position.
"""
import math
import bpy
import numpy as np
from mathutils import Matrix,Vector
from collections import Counter

def world(o):
 a=np.zeros(len(o.data.vertices)*3,'f')
 o.data.vertices.foreach_get('co',a)
 x=np.array(o.matrix_world)
 return a.reshape(-1,3).astype(float)@x[:3,:3].T+x[:3,3]
def write(o,w):
 x=np.array(o.matrix_world.inverted())
 a=(w@x[:3,:3].T+x[:3,3]).astype('f')
 assert np.all(np.isfinite(a))
 o.data.vertices.foreach_set('co',a.reshape(-1))
 o.data.update()
def piece(s,rule):
 count=Counter()
 for ob in s.objects:
  if ob.type not in ('MESH','EMPTY') or not ob.users_collection:continue
  k=ob.users_collection[0].name
  if not rule(k,None,None,None):continue
  if ob.type=='MESH':
   old=world(ob);w=old.copy()
  else:
   old=np.array([ob.matrix_world.translation]);w=old.copy()
  rule(k,ob,w,count)
  changed=np.linalg.norm(w-old,axis=1)>1.e-7
  if not changed.any():continue
  if ob.type=='MESH':
   assert ob.data.users==1 and not ob.data.shape_keys,ob.name
   write(ob,w)
  else:
   assert not ob.animation_data,ob.name
   m=ob.matrix_world.copy()
   m.translation=Vector(w[0].tolist())
   ob.matrix_world=m
  ob['Study']='Viewfinder / '+k
  count['objects']+=1;count['vertices or origins']+=int(changed.sum())
 return dict(count)

def student(s,fit):
 seat,rail,centre,pitch,height=fit
 assert 34.89<seat<35.08 and rail-seat>.8
 def shift(k,ob,v,n):
  if ob is None:return k in ('Six oak reading terraces','Stair stone and inset edges','Honed limestone',
   'Paired timber handrails','Paired bent rails and bronze sockets','Linen pendant lights')
  x,y,z=v.T
  if k=='Linen pendant lights':
   for j in range(5):
    m=(y>74.3)&(np.abs(x-(34.447+j*1.133))<.35)
    if not m.any():continue
    x[m]+=centre+(j-2)*pitch-(34.447+j*1.133)
    # Shorten each suspension from its rose. Do not stretch the shade.
    z[m & (z<5.42)]+=height-4.831
    if ob.type=='EMPTY':n['drums']+=1
  elif k.startswith('Paired'):
   m=np.abs(x-36.23)<.32
   if m.any():n['rail pieces']+=1
   x[m]+=rail-36.23
  else:
   if ob.name.startswith('Cross joint')and k=='Honed limestone':
    # Keep floor & landing paving coursed. Only relocate joints in
    # the faces of the six tiers and the two ascending runs.
    m=(y>65.11)&(y<74.13)&(np.abs(z-.045)>.006)&(np.abs(z-3.08)>.006)&(np.abs(z-1.5625)>.006)
   else:m=np.ones(len(v),bool)
   if ob.type=='EMPTY':
    n['outlets']+=1
    return
   if ' • fcSilver' in ob.name:
    x[np.abs(x-36.23)<.2]+=rail-36.23
    x[np.abs(x-34.043)<.06]+=seat-34.043
    return
   # The joinery keeps its edge thickness. The six limestone module
   # joints and three oak seat-front bays divide the adjusted clear span.
   x[m]=np.interp(x[m],[31.3,31.514,33.97,34.117,38.232,38.5],
                        [31.3,31.514,seat-.073,seat+.074,38.232,38.5])
   n['tiers' if k=='Six oak reading terraces' else 'stone']+=1
 a=piece(s,shift)
 assert a['drums']==5 and a['outlets']==6 and a['rail pieces']>=10,a
 return a
def groups(ob):
 # A master mesh may batch hundreds of unrelated parts using one material.
 # Do not move one end of a fitting that straddles a spatial test.
 n=len(ob.data.vertices);p=list(range(n))
 def head(i):
  while p[i]!=i:
   p[i]=p[p[i]];i=p[i]
  return i
 for e in ob.data.edges:
  a,b=e.vertices
  x,y=head(a),head(b)
  if x!=y:p[x]=y
 r={}
 for i in range(n):r.setdefault(head(i),[]).append(i)
 return r.values()
def theatre(s,fit):
 dt,low,high,clock,hour,headset,head,sill=fit
 assert abs(sill)<.17 and 1.92<low<2.2 and high<5.883
 def shape(k,ob,v,n):
  if ob is None:return k in ('box office','06 Ticket windows and blade','stairs','05 Polished rails and pavers')or k.startswith('vestibule')
  if ob.type!='MESH':return
  for ids in groups(ob):
   pts=v[ids,:]
   left=pts.min(0);right=pts.max(0)
   x,y,z=(left+right)*.5
   if k not in ('box office','06 Ticket windows and blade'):
    # Keep the older lobby support and finish assemblies intact, but
    # move them away from the middle of the first pane. End the short
    # infill at the booth's return. No change to the stairs or their rails.
    if k=='stairs' and abs(x-12.931)<.008 and abs(y-88.675)<.008:
     pts[pts[:,1]<88.35,1]=88.637
     v[ids,:]=pts;n['lining']+=1
    if ((k.startswith('vestibule')and abs(x-13.364)<.008 and abs(y-88.072)<.008)
       or (k.startswith('05 Polished')and ob.name.startswith(('Column face','Plinth','Skirt','Arris'))
            and abs(x-13.364)<.226 and abs(y-88.072)<.226)):
     pts[:,1]+=.763
     v[ids,:]=pts;n['pier']+=1
    continue
   if x<13.46 or x>15.59 or y<85.0 or y>88.75:continue
   modern=k.startswith('06')
   u=86.846-y
   # Move the old playbill to a narrower frame between the clock and central listings.
   if not modern and left[0]>15.267 and 3.2<z<3.99 and 87.43<y<88.16:
    pts[:,1]=86.846+.866+(pts[:,1]-87.808)*.658
    n['programme']+=1
   # Clock hands, dial and turned rim are moved as a unit.
   if modern and x>15.27 and abs(u+1.454)<.149 and abs(z-3.698)<.141:
    pts[:,1]-=clock+1.454
    pts[:,2]+=hour-3.698
    n['clock']+=1
   # Move the complete headset stand and lead. A separate microphone
   # remains in front, on the visitor's left.
   elif modern and 14.485<x<14.731 and -.373<u<-.042 and 2.613<z<3.157 and left[2]>=2.59:
    pts[:,1]-=headset+.204
    pts[:,2]+=sill
    n['headset']+=1
   elif modern and 14.298<x<14.65 and .22<u<.435 and 2.61<z<3.222 and left[2]>=2.595:
    pts[:,1]+=.153
    pts[:,2]+=sill
    n['intercom']+=1
   elif x<13.697 and 1.20<u<1.756:
    # Remount the acrylic, edge trims, lettering, case and plinth.
    pts[:,0]-=dt
    pts[:,2]=np.interp(pts[:,2],[1.795,1.883,1.9195,5.8465,5.886],[1.795,low-.0365,low,high,high+.0395])
    n['sign']+=1
   elif (x<14.086 and 85.029<y<88.67) or (x<14.966 and 85.135<y<88.538 and z<4.46):
    # The window retains its glazing, rebates and split upper blind.
    # Move the staff desk, terminals, ticket trays and new public counter.
    # Old monitor housings and the new backs refer to one depth.
    zz=pts[:,2].copy()
    if x>14.79 and z<2.74:continue
    if x>=14.067 and z<3.19 and left[2]>2.43:
     pts[:,2]+=sill
    elif x<14.067:
     pts[:,2]+=np.interp(zz,[1.787,1.93,2.603,3.132,4.166,4.474,5.78],[0,0,sill,sill,head,head,0])
    else:
     pts[:,2]+=np.interp(zz,[1.79,2.43,2.59,3.19,4.16,4.47,5.78],[0,0,sill,sill,head,head,0])
    n['counter']+=1
   v[ids,:]=pts
 a=piece(s,shape)
 assert a['pier']>=21 and a['lining']==1,a
 assert a['clock']>=16 and a['headset']>=8 and a['sign']>=14,a
 return a
def brushed(name,hexcolour,metal,roughness,stripes=1.,clear=0):
 mat=bpy.data.materials.new('Finder / '+name)
 mat.use_nodes=True;nt=mat.node_tree
 b=nt.nodes.get('Principled BSDF')
 rgb=tuple((float(int(hexcolour[i:i+2],16))/255.)**2.2 for i in range(0,6,2))
 b.inputs['Base Color'].default_value=(*rgb,1.)
 b.inputs['Metallic'].default_value=metal
 b.inputs['Roughness'].default_value=roughness
 b.inputs['Coat Weight'].default_value=clear
 b.inputs['Coat Roughness'].default_value=.073
 if 'Anisotropic' in b.inputs:b.inputs['Anisotropic'].default_value=.24 if metal>.6 else 0.
 if stripes>0:
  # Coordinate system is metric. Combine mm-scale directional scratches
  # and broad, quiet hand polishing. Both change roughness and normals.
  def add(t,x,y):
   n=nt.nodes.new(t);n.location=(x,y);return n
  def join(n,o,d,i):nt.links.new(n.outputs[o],d.inputs[i])
  g=add('ShaderNodeNewGeometry',-1360,230)
  f=add('ShaderNodeVectorMath',-1140,230);f.operation='MULTIPLY'
  f.inputs[1].default_value=(.75,1.,stripes)
  join(g,'Position',f,0)
  tex=add('ShaderNodeTexNoise',-916,280)
  join(f,0,tex,0)
  tex.inputs['Scale'].default_value=26.
  tex.inputs['Roughness'].default_value=.61;tex.inputs['Detail'].default_value=2.6
  alt=add('ShaderNodeTexNoise',-916,-120)
  join(g,'Position',alt,0)
  alt.inputs['Scale'].default_value=2.13;alt.inputs['Detail'].default_value=4.3
  mul=add('ShaderNodeMath',-666,170);mul.operation='MULTIPLY'
  join(tex,'Fac',mul,0);join(alt,'Fac',mul,1)
  r=add('ShaderNodeMapRange',-488,204)
  join(mul,0,r,'Value')
  r.inputs['From Min'].default_value=.10;r.inputs['From Max'].default_value=.48
  r.inputs['To Min'].default_value=roughness-.057;r.inputs['To Max'].default_value=roughness+.085
  join(r,'Result',b,'Roughness')
  n=add('ShaderNodeBump',-471,-87)
  n.inputs['Strength'].default_value=.144;n.inputs['Distance'].default_value=.000087
  join(tex,'Fac',n,'Height');join(n,'Normal',b,'Normal')
 mat.diffuse_color=(*rgb,1.)
 return mat

def light(s,name,origin,target,power,width,h,col,with_shadow=True):
 ld=bpy.data.lights.new('Finder / '+name,'AREA')
 ld.shape='RECTANGLE';ld.size=width;ld.size_y=h;ld.energy=power;ld.color=col;ld.use_shadow=with_shadow
 ob=bpy.data.objects.new('Finder / '+name,ld)
 s.collection.objects.link(ob)
 ob.location=origin
 ob.rotation_euler=(Vector(target)-Vector(origin)).to_track_quat('-Z','Y').to_euler()
 return ob

def wilkins(s):
 surface={'BrushedBronze':brushed('Patinated manganese','88725B',.84,.272,34.,.19),
          'DarkBronze':brushed('Dark oxides','645043',.77,.31,19.,.19),
          'Bronze':brushed('Folded edge','785F44',.79,.278,38.,.17),
          'LiftGlass':brushed('Black mirror','191C22',.68,.102,0.,.57)}
 count=Counter()
 for ob in s.objects:
  if ob.type!='MESH' or not ob.users_collection or 'Lift and curved' not in ob.users_collection[0].name:continue
  for k,m in surface.items():
   if ('jb16'+k) in ob.name:
    assert len(ob.material_slots)==1 and ob.data.users==1
    ob.material_slots[0].material=m
    count[k]+=1
 # The visible dark strip is a sealed panel. No claim about the space
 # beyond the doors. Place clips and light on the inside of the curve.
 z=1.228;u=-5.711;v=29.758
 warm=(1.,.659,.368)
 for j in range(12):
  a=(j+.5)*math.pi/12
  x=u+1.005-.794*math.cos(a);y=v-.903-.692*math.sin(a)
  # rail on the exterior of the ellipse (towards the stair)
  x-=.064*math.cos(a);y-=.064*math.sin(a)
  light(s,'Underrail %02d'%j,(x,y,z+.805),(x+.122*math.cos(a),y+.122*math.sin(a),z+.432),.86,.152,.011,warm)
 light(s,'Bronze head',(-5.47,29.758,3.665),(-5.69,29.74,3.216),1.81,.046,.04,warm)
 light(s,'Stair light',(-4.407,27.58,4.51),(-4.86,28.736,2.647),113,1.987,1.251,(1.,.787,.554))
 light(s,'Gallery bounce',(-2.188,29.196,4.331),(-5.424,29.888,2.61),168,2.446,.874,(1.,.93,.805))
 light(s,'Vitrine soffit',(4.613,29.53,3.806),(5.536,29.53,2.341),36,1.262,.401,(1.,.812,.561))
 assert len(count)==4,count
 count['task lighting']=16
 return dict(count)
def detail(s,site,d):
 if site==1:return student(s,d[2702]['fabrication'])
 if site==3:return theatre(s,d[2706]['fabrication'])
 if site==2:return wilkins(s)
