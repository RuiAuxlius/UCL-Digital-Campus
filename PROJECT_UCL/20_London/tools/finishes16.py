"""Surface, colour and illumination investigations in the three small volumes.
Use the mesh in metres. No texturing from the study photographs. Every
material is physical in all views, and all practicals stay in world space.
"""
import os,math
import bpy, numpy as np
from mathutils import Vector
from collections import Counter
from refit16 import world,write,groups,light
def bs(m):
 return next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
def flat(x):
 return tuple((*x,1.))
def color(s):
 return tuple((int(s[i:i+2],16)/255.)**2.2 for i in range(0,6,2))
def bind(t,node,out,next,input):
 t.links.new(node.outputs[out],next.inputs[input])
def noise(t,start,scale,detail,distortion,pos,name):
 n=t.nodes.new('ShaderNodeTexNoise');n.label=name;n.location=pos
 bind(t,start,0,n,0)
 n.inputs['Scale'].default_value=scale
 n.inputs['Roughness'].default_value=.635
 n.inputs['Detail'].default_value=detail
 n.inputs['Distortion'].default_value=distortion
 return n
def surface(m,scales,anchor,grain,ridges,a,b,roughstrength,depth,contrast,fibres=False):
 # Multiscale stain, fibre nap and saw cut. Positions do not change
 # when the observer walks. Tangent anisotropy follows the long grain.
 p=bs(m);t=m.node_tree
 for n in list(t.nodes):
  if n.type not in ('BSDF_PRINCIPLED','OUTPUT_MATERIAL'):t.nodes.remove(n)
 def new(k,u,v,name):
  x=t.nodes.new('ShaderNode'+k);x.label=name;x.location=(u,v);return x
 p.location=(210,245)
 next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL').location=(557,245)
 q=new('NewGeometry',-1580,310,'World / m')
 u=new('VectorMath',-1370,310,'Nap direction' if fibres else 'Sawn veneer')
 u.operation='MULTIPLY';u.inputs[1].default_value=scales
 bind(t,q,'Position',u,0)
 a1=noise(t,u,grain,3.8,.92 if fibres else .27,(-1130,310),'Wear' if fibres else 'Growth')
 a2=noise(t,u,ridges,2.4,.29,(-1130,-70),'Pile' if fibres else 'Open pores')
 mix=new('MixRGB',-914,348,'Natural variation')
 mix.inputs[0].default_value=.29
 bind(t,a1,'Fac',mix,1);bind(t,a2,'Fac',mix,2)
 mapping=new('MapRange',-680,296,'Fibre density' if fibres else 'Undulation')
 mapping.inputs[1].default_value=.5-contrast;mapping.inputs[2].default_value=.5+contrast
 bind(t,mix,0,mapping,0)
 tex=new('MixRGB',-430,276,'Folded dye' if fibres else 'Warm oil')
 for j,w in enumerate([a,b],1):tex.inputs[j].default_value=flat(tuple(x*y for x,y in zip(anchor,w,strict=True)))
 bind(t,mapping,0,tex,0);bind(t,tex,0,p,'Base Color')
 a3=new('MapRange',-656,-40,'Gloss')
 a3.inputs[1].default_value=.23;a3.inputs[2].default_value=.78
 a3.inputs[3].default_value=roughstrength[0];a3.inputs[4].default_value=roughstrength[1]
 bind(t,a2,'Fac',a3,0);bind(t,a3,0,p,'Roughness')
 b1=new('Bump',-358,-100,'Cut fibres')
 b1.inputs['Strength'].default_value=.29
 b1.inputs['Distance'].default_value=depth
 bind(t,a2,'Fac',b1,'Height');bind(t,b1,'Normal',p,'Normal')
 p.inputs['Specular IOR Level'].default_value=.18 if fibres else .221
 if fibres:
  p.inputs['Sheen Weight'].default_value= .104
  p.inputs['Sheen Roughness'].default_value=.6
  p.inputs['Sheen Tint'].default_value=(.69,.102,.145,1.)
 else:
  p.inputs['Coat Weight'].default_value=.057;p.inputs['Coat Roughness'].default_value=.35
 m.diffuse_color=flat(anchor)
def wood(m,fac):
 base=bs(m).inputs['Base Color'].default_value[:3]
 base=tuple(x*f for x,f in zip(base,fac,strict=True))
 surface(m,(2.27,3.181,.157),base,8.,83.,(.552,.528,.429),(1.264,1.292,1.331),(.462,.232),.000132,.149)
def dyed(m,code):
 surface(m,(1.2,1.1,1.65),color(code),4.31,292.,(.67,.651,.601),(1.227,1.244,1.286),(.84,.668),.000271,.177,True)
def emission(m,h,power):
 p=bs(m)
 for k in ('Base Color','Emission Color'):p.inputs[k].default_value=flat(color(h))
 p.inputs['Emission Strength'].default_value=power
 p.inputs['Specular IOR Level'].default_value=.153
def theatre(s,d):
 dyes={'Opera':'933443','Fraise':'A13B4B','Berry':'953846','Crimson':'802332','Garnet':'852632'}
 luminous={'Pink':('FF246E',.77),'Rosebud':('BF2855',.52),'Glow':('FFDD9D',155.),'Amber':('F6993B',1.882),'Panel':('746676',.18),'Lens':('8A8781',.38),'Mint':('11FFD7',13.)}
 count=Counter()
 # Include the reusable seat collection meshes. These have no direct
 # scene link. Do not touch other halls, including shared base materials.
 for m in list(bpy.data.materials):
  if not m.name.startswith('Theatre 16 •'):continue
  tail=m.name.rsplit('bt16',1)[-1].split('.')[0]
  if tail in dyes:
   dyed(m,dyes[tail]);count['velvet']+=1
  elif tail in luminous:
   emission(m,*luminous[tail]);count['practicals']+=1
  elif ' • wood • ' in m.name and tail not in ('Dark','Bole'):
   wood(m,(.835,.796,.702));count['joinery']+=1
  elif tail in ('Shell','Rubbed'):
   tint(m,(.398,.317,.328))
   p=bs(m);p.inputs['Specular IOR Level'].default_value=.163
   count['ebonised']+=1
  elif tail=='Plaster':
   p=bs(m);x=p.inputs['Base Color']
   if x.is_linked:
    n=m.node_tree.nodes.new('ShaderNodeMixRGB');n.location=(-233,530)
    n.blend_type='MULTIPLY';n.inputs[0].default_value=1
    n.inputs[2].default_value=(1.,1.3,1.55,1.)
    m.node_tree.links.new(x.links[0].from_socket,n.inputs[1]);bind(m.node_tree,n,0,p,'Base Color')
 for o in list(s.objects):
  if o.type!='LIGHT':continue
  k=o.name.split('|')[-1].strip().split('.')[0];v=o.data
  if k=='Box office warm wash':
   v.energy=28;v.size_y=.281;o.visible_glossy=False;v.color=(1.,.919,.82);v.size=3.875;o.location.z+=.433;count['wash']+=1
  elif k=='Ticket window':
   v.energy=0.;o.visible_transmission=False;v.shape='RECTANGLE';v.size=.726;v.size_y=2.117;o.location.z=4.194;v.color=(1.,.97,.95)
  elif k=='Amber counter':
   v.energy=13.;v.color=(1.,.813,.61)
  elif k=='Ticket trough':
   v.energy=7.97;o.location.z-=.151
  elif k in ('Window north','Window south'):
   v.energy=13.826;v.color=(.972,.989,1.)
  elif k=='House lights':
   v.energy*=.522
   v.color=(1.,.942,.978)
   count['house']+=1
  elif k in ('East stalls','West stalls','Stalls centre'):
   v.energy*=.71
   v.color=(1.,.95,1.)
  elif k=='Circle overhang':
   v.energy*=.549
   v.color=(.79,.854,1.)
 # The upward light runs behind the lip, casting an amber fade up
 # the full-height veneer. The thin area sources sit outside the mesh.
 light(s,'Box / concealed',(13.726,86.846,4.409),(13.786,86.846,4.921),12.65,3.198,.03,(1.,.57,.256))
 light(s,'Box / flutes',(13.819,86.837,2.531),(13.9,86.837,2.345),11.6,3.032,.077,(1.,.608,.269))
 light(s,'Foyer / diffuse',(10.971,87.869,4.66),(13.8,87.0,3.29),6.82,.76,1.66,(.916,.973,1.))
 count['placards']=placards(s);count['fascia bulbs']=lamps(s);count.update(booth_glass(s))
 assert count['velvet']==5 and count['wash']==1 and count['house']>=12,count
 return dict(count)
def thin_glass(s):
 # Use the true cut sections as both sides of the insulating units.
 # Coat weight controls the exterior reflection even at oblique angles.
 count=0
 for m in bpy.data.materials:
  if not ('Student 16 • glass' in m.name or 'Student 16 • window' in m.name) or not('LowIron'in m.name or 'Cobalt'in m.name or 'Glaze'in m.name or 'Blue'in m.name or 'Neutral'in m.name or 'Solar'in m.name):continue
  p=bs(m);p.inputs['Coat Weight'].default_value=.989
  p.inputs['Coat Roughness'].default_value=.029
  p.inputs['Coat IOR'].default_value=1.915
  p.inputs['Coat Tint'].default_value=(.819,.921,.977,1.)
  p.inputs['IOR'].default_value=1.531
  p.inputs['Base Color'].default_value=(.803,.911,.951,1.)
  count+=1
 return count
def clear_day(s,student=True):
 # Analytic sky for studying the masonry. Camera, reflection
 # and shadow rays all see the same graded radiance distribution.
 t=s.world.node_tree
 p=t.nodes.get('Background')
 for n in t.nodes:
  if n.type not in ('BACKGROUND','OUTPUT_WORLD'):t.nodes.remove(n)
 q=t.nodes.new('ShaderNodeTexCoord');q.location=(-1000,99)
 v=t.nodes.new('ShaderNodeSeparateXYZ');v.location=(-791,99)
 bind(t,q,'Generated',v,0)
 r=t.nodes.new('ShaderNodeValToRGB');r.location=(-580,110)
 k=r.color_ramp;k.elements[0].position=0;k.elements[1].position=1.
 k.elements[0].color=(1.05,1.218,1.403,1.)
 k.elements[1].color=(.098,.321,.686,1.)
 k.elements.new(.23).color=(.415,.834,1.464,1.)
 k.elements.new(.68).color=(.206,.495,.898,1.)
 k.interpolation='EASE';bind(t,v,2,r,0);bind(t,r,0,p,'Color')
 p.inputs['Strength'].default_value=1.02 if student else .914
 for o in s.objects:
  if o.type!='LIGHT'or o.data.type!='SUN':continue
  o.data.energy=4.11 if student else 3.891
  o.data.color=(1.,.873,.681)
  o.data.angle=.043
  loc=Vector((-30.6,12.3,27.3))if student else Vector((-12.16,21.5,24.3))
  o.rotation_euler=(-loc).to_track_quat('-Z','Y').to_euler()
def tint(m,fac):
 p=bs(m);x=p.inputs['Base Color']
 if not x.is_linked:
  x.default_value=flat(tuple(c*r for c,r in zip(x.default_value[:3],fac,strict=True)))
  return
 n=m.node_tree.nodes.new('ShaderNodeMixRGB');n.location=(-220,718)
 n.blend_type='MULTIPLY';n.inputs[0].default_value=1.
 n.inputs[2].default_value=flat(fac)
 m.node_tree.links.new(x.links[0].from_socket,n.inputs[1]);bind(m.node_tree,n,0,p,'Base Color')
def student(s,d):
 a=Counter();seat,rail,centre,pitch,height=d[2702]['fabrication']
 for o in list(s.objects):
  if o.type=='LIGHT':
   k=o.name.split('|')[-1].strip().split('.')[0];v=o.data
   if k=='Forum light':v.energy=268;v.color=(1.,.964,.943)
   elif k=='Forum crosslight':v.energy=462.;v.color=(.84,.93,1.)
   elif k=='Open stair daylight':v.energy*=.77;v.color=(.821,.906,1.)
   elif k=='Gallery seating':v.energy*=.5
   elif k.startswith('Linen shade ') and int(k[-2:])<=5:
    x,y,z=o.matrix_world.translation;j=int(k[-2:])-1
    transform=o.matrix_world.copy()
    transform.translation=Vector((centre+(j-2)*pitch,y,z+height-4.831))
    o.matrix_world=transform
    a['linen']+=1
   elif k=='pendant' and abs(o.location.y-79.1)<.02:
    o.location.z+=.628;a['roses']+=1
  if o.type=='EMPTY'and o.instance_collection and abs(o.matrix_world.translation.y-79.1)<.015 and abs(o.matrix_world.translation.z-4.288)<.014:
   mat=o.matrix_world.copy();mat.translation.z+=.628
   o.matrix_world=mat;a['up']+=1
  if o.type=='MESH' and o.name.startswith('Cable • fcDark'):
   w=world(o);m=(np.abs(w[:,1]-79.1)<.016)&(np.abs(w[:,2]-4.288)<.02)
   if m.any():
    w[m,2]+=.628;write(o,w);a['cords']+=1
  if o.type=='MESH'and o.name.startswith(('Handset limestone','Pointed bed joint','Cross joint • sc16','Ashlar • fc','Stone • fc')):
   if 'Honed limestone'in o.users_collection[0].name or 'Running bond'in o.users_collection[0].name:
    if o.data.users!=1 or len(o.material_slots)!=1:continue
    m=o.material_slots[0].material.copy();o.material_slots[0].material=m
    flag=o.name.startswith('Handset')
    if flag:
     p=bs(m);rgb=p.inputs['Base Color'].default_value[:3]
     base=tuple(v*f for v,f in zip(rgb,(.654,.686,.681)))
     surface(m,(1.,1.,1.15),base,2.31,86.,(.585,.555,.541),(1.372,1.399,1.397),(.488,.319),.000178,.219)
     a['flags']+=1
    else:
     tint(m,(.337,.307,.286));a['joints']+=1
 a['glass']=thin_glass(s)
 clear_day(s)
 # The deep reveal to the right of the paired stairs is hit by
 # late morning daylight through the clerestory and the court.
 light(s,'Forum / side skylight',(29.306,72.31,5.613),(32.58,72.359,1.191),411,1.728,2.577,(.873,.929,1.))
 light(s,'Forum / reflection',(32.113,71.44,6.744),(33.014,71.314,1.041),141,.76,1.183,(.982,.967,.944))
 assert a['linen']==5 and a['glass']>=1 and a['up']==3 and a['roses']==3 and a['cords']and a['flags'],a
 return dict(a)
def landing(s,d):
 count=Counter()
 for m in bpy.data.materials:
  if m.name.startswith('Finder / '):
   if not m.name.endswith('Black mirror'):
    tint(m,(.514,.643,.682))
    p=bs(m);p.inputs['Coat Weight'].default_value=.12
    p.inputs['Coat Roughness'].default_value=.293
    count['bronze']+=1
   else:
    p=bs(m);p.inputs['Coat Weight'].default_value=.827
    p.inputs['Coat IOR'].default_value=1.67
    p.inputs['Coat Roughness'].default_value=.061
  if 'jb16Cove'in m.name:
   p=bs(m);p.inputs['Emission Strength'].default_value=.394
   count['cove']+=1
  if 'jb16Glass'in m.name and 'glass'in m.name.lower():
   p=bs(m);p.inputs['Coat Weight'].default_value=.926
   p.inputs['Coat Roughness'].default_value=.058;p.inputs['Coat IOR'].default_value=1.65
   p.inputs['Base Color'].default_value=(.783,.851,.9,1.)
   count['glass']+=1
 for o in list(s.objects):
  if o.type!='LIGHT':continue
  v=o.data
  if 'Gallery bounce'in o.name:o.visible_glossy=False;v.energy=74.;v.color=(.853,.923,1.)
  if 'Lift lobby'in o.name:v.energy*=.687;v.color=(1.,.991,.966)
  if 'Stair light'in o.name:o.visible_glossy=False;v.energy=68;v.color=(1.,.94,.837)
  if 'Underrail'in o.name:v.energy*=.636
  if 'Bronze head'in o.name:v.energy=.484
  if 'Whistler landing'in o.name:v.energy*=.91;v.color=(.93,.958,1.)
  if 'Vitrine soffit'in o.name:v.energy=22.
  if 'Cove over display'in o.name:v.energy*=1.32
 light(s,'Window / cool return',(-2.399,30.076,2.368),(-5.49,29.783,2.579),7.2,.426,1.554,(.644,.78,1.))
 light(s,'Gallery / lamp',(-4.486,31.327,2.988),(-5.651,29.93,2.63),3.2,.113,1.594,(1.,.957,.883))
 clear_day(s,False)
 return dict(count)
def solid(name,hexcol,r=.55,metal=0,emit=0):
 m=bpy.data.materials.new('VF / '+name);m.use_nodes=True
 col=flat(color(hexcol));m.diffuse_color=col;p=bs(m)
 p.inputs['Base Color'].default_value=col;p.inputs['Metallic'].default_value=metal
 p.inputs['Roughness'].default_value=r
 if emit:
  p.inputs['Emission Color'].default_value=col
  p.inputs['Emission Strength'].default_value=emit
 return m
def placards(scene):
 from mathutils import Matrix
 # The printed material is composed for the film project. Sized in metres,
 # placed in front of the pane. It can be edited in Blender at any angle.
 col=bpy.data.collections.new('Tickets   /   Programme, clock sightline and card sleeves')
 scene.collection.children.link(col)
 paper=solid('Uncoated cream','EEE7D3',.71)
 black=solid('Printing ink','211D1D',.69)
 red=solid('Madder','992C3E',.56)
 blue=solid('Engraving blue','1B3648',.561)
 foil=solid('Bronze film','C8934A',.33,.41)
 clear=solid('Clips','9A857B',.35,.45)
 def panel(name,x,y,z,w,h,t,m):
  me=bpy.data.meshes.new(name)
  co=[(a*t*.5,b*w*.5,c*h*.5)for c in(-1,1)for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
  me.from_pydata(co,[],[(3,2,1,0),(4,5,6,7)]+[(j,(j+1)%4,4+(j+1)%4,4+j)for j in range(4)])
  me.materials.append(m);o=bpy.data.objects.new(name,me)
  col.objects.link(o);o.location=(x,y,z)
 def line(text,x,y,z,size,m):
  geo=bpy.data.curves.new('VF / '+text,'FONT')
  geo.align_x='CENTER';geo.align_y='CENTER';geo.size=size;geo.body=text
  geo.resolution_u=5;geo.fill_mode='BOTH';geo.materials.append(m)
  o=bpy.data.objects.new('Notice / '+text,geo)
  col.objects.link(o)
  o.rotation_mode='QUATERNION';o.rotation_quaternion=Matrix(((0,0,-1),(-1,0,0),(0,1,0))).to_quaternion()
  o.location=(x,y,z)
 x=13.951;y=88.119
 panel('Window / insert',x,y,3.697,.302,.206,.0011,paper)
 for sign in (-1,1):
  panel('Window / adhesive strip',x-.0014,y+.112*sign,3.786,.044,.011,.00082,clear)
 line('BLOOMSBURY THEATRE',x-.001,y,3.745,.017,black)
 panel('Notice / rule',x-.001,y,3.72,.228,.00142,.00027,black)
 line('TICKET COLLECTION',x-.001,y,3.688,.018,black)
 line('Please have your order',x-.001,y,3.652,.015,black)
 line('number to hand',x-.001,y,3.633,.015,black)
 # An original concert handbill. Keep the induction loop clear.
 x=13.949;z=3.046
 panel('Rehearsals / card',x,y,z,.301,.205,.001,paper)
 panel('Rehearsals / ink',x-.001,y,z+.081,.297,.039,.00028,red)
 line('STUDENT PERFORMANCES',x-.0015,y,z+.08,.016,paper)
 line('OVERTONES',x-.0013,y+.047,z+.027,.024,blue)
 line('Before the Curtain',x-.0013,y+.047,z-.009,.018,black)
 line('PIANO    /    STRINGS',x-.0014,y+.047,z-.051,.012,red)
 for i in range(17):
  h=.059+.029*math.sin(i*.54)+.014*math.sin(i*1.451)
  panel('Sound / line',x-.0011,y-.067-.004*i,z-.059+h/2,.0029,h,.00021,(red,foil,blue)[i%3])
 return len(col.objects)
def lamps(s):
 # Pin lights reflected in the brass return. These light the timber as
 # well as being directly visible. The projectors remain on the live boom.
 fixtures=bpy.data.collections.new('Stalls   /   Fascia and circulation lighting')
 s.collection.children.link(fixtures)
 for j in range(36):
  if j%3==1:continue
  u=(17.5-j)*8.345/18
  c=math.atan(.052*u)
  dv=.221
  x=-2.018+u-math.sin(c)*dv;y=65.228+.026*u*u+math.cos(c)*dv
  d=bpy.data.lights.new('Fascia practical','POINT');d.color=(1.,.643,.302);d.shadow_soft_size=.034
  d.energy=.658
  o=bpy.data.objects.new('Fascia %02d'%j,d);o.location=(x,y,7.108);fixtures.objects.link(o)
 # A pair of warm wall washes under the circle; unlike a fill from above
 # these still reach the shadowed door on the opposite side of the house.
 for j,(y,z)in enumerate([(62.162,6.661),(66.965,5.816)]):
  light(s,'Stalls / sconce %d'%j,(-11.954,y,min(z-.082,6.188)),(-12.596,y,z-1.498),11.3,.318,.083,(1.,.817,.515))
 light(s,'House / audio',(-3.636,62.511,5.804),(-2.018,60.612,5.111),28.6,2.76,.495,(.964,.98,1.))
 light(s,'Stalls / door',(-10.944,62.474,5.982),(-12.475,62.162,5.53),9.01,.233,.638,(1.,.751,.395))
 for j,x in enumerate((-9.2,-3.76,2.97)):
  light(s,'Canopy / bounce %d'%j,(x,64.24,5.9),(x,59.837,5.643),25.85,2.32,.614,(.92,.954,1.)).visible_glossy=False
 light(s,'Return / splay',(-9.56,63.401,5.298),(-12.642,62.619,5.611),16.41,1.451,1.662,(1.,.951,.898))
 light(s,'Return / cove',(-6.288,65.932,4.955),(-5.279,63.414,6.533),21.83,5.353,2.091,(.86,.912,1.)).visible_glossy=False
 return len(fixtures.objects)
def booth_glass(s):
 out=Counter()
 for o in s.objects:
  if o.type!='MESH' or len(o.material_slots)!=1:continue
  if o.name.startswith(('Notation • opalGlow','Desktop • screenBlue')) and o.data.users==1:
   v=world(o)
   k=(v[:,1]>59.)&(v[:,1]<61.1)&(np.abs(v[:,0]+2.)<2.07)&(v[:,2]>4.92)&(v[:,2]<5.74)
   if k.all() and k.any():
    o.material_slots[0].material=solid('Standby panel','151A21' if 'Desktop' in o.name else '394147',.281,.452)
    out['standby']+=1
  if o.name.startswith('Ticket glass • bt16FlintGlass'):
   assert o.data.users==1
   m=o.material_slots[0].material.copy();o.material_slots[0].material=m
   p=bs(m);p.inputs['IOR'].default_value=1.36
   p.inputs['Base Color'].default_value=(.968,.982,.973,1.)
   p.inputs['Transmission Weight'].default_value=.999
   p.inputs['Specular IOR Level'].default_value=.288
   p.inputs['Roughness'].default_value=.025
   for edge in list(p.inputs['Roughness'].links):m.node_tree.links.remove(edge)
   out['ticket glazing']+=1
 return dict(out)
def finish(s,i,d):
 return {3:theatre,2:landing,1:student}[i](s,d)

