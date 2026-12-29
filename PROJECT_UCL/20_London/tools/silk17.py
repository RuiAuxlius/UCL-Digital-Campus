"""Light falling across the audience. All fittings use room coordinates."""
from collections import Counter
from math import sin,cos,pi,radians
from mathutils import Vector
import numpy as np,bpy
from finishes16 import tint,solid,bs,surface,color,bind
from refit16 import light
from gallery17 import Deck
from seating16 import U,E,CX,CY,A,at
def patina(s,c,m):
 for name in ['Alder','Bole','Cedar','Chestnut','Heart','Grain','Veneer','Teak','Fruit','Edge','Amberwood']:
  t=m[name];tint(t,(.406,.452,.511))
  p=bs(t);p.inputs['Specular IOR Level'].default_value=.184
  if 'Coat Weight'in p.inputs:p.inputs['Coat Weight'].default_value=.063
 for k in ('Shell','Rubbed'):
  t=m[k];tint(t,(2.893,3.411,3.722))
  p=bs(t);p.inputs['Specular IOR Level'].default_value=.269
  p.inputs['Coat Weight'].default_value=.071;p.inputs['Coat Roughness'].default_value=.313
 for k in ('Dust','Pepper'):
  t=m[k]
  tint(t,(1.298,1.192,1.065))
  p=bs(t);p.inputs['Sheen Weight'].default_value=.092
  p.inputs['Specular IOR Level'].default_value=.165
  p.inputs['Sheen Roughness'].default_value=.81
  # A fine second fleck in the wool, with a restrained warm bronze
  # secondary yarn. The noise is three dimensional and fixed in space.
  T=t.node_tree
  g=T.nodes.new('ShaderNodeNewGeometry');g.location=(-1041,-624)
  d=T.nodes.new('ShaderNodeTexNoise');d.location=(-823,-643);d.label='Bouclé • short loops'
  d.inputs['Scale'].default_value=229.;d.inputs['Detail'].default_value=2.
  bind(T,g,'Position',d,'Vector')
  a=T.nodes.new('ShaderNodeMapRange');a.location=(-554,-691)
  a.inputs[1].default_value=.357;a.inputs[2].default_value=.647
  a.inputs[3].default_value=.563;a.inputs[4].default_value=1.342
  bind(T,d,'Fac',a,0)
  b=T.nodes.new('ShaderNodeMixRGB');b.location=(-255,-435);b.blend_type='MULTIPLY'
  b.inputs[0].default_value=.973
  T.links.new(p.inputs['Base Color'].links[0].from_socket,b.inputs[1])
  bind(T,a,0,b,2);bind(T,b,0,p,'Base Color')
  y=T.nodes.new('ShaderNodeBump');y.location=(-187,-666);y.label='Brushed yarn'
  y.inputs['Strength'].default_value=.41;y.inputs['Distance'].default_value=.00062
  bind(T,d,'Fac',y,'Height');bind(T,y,'Normal',p,'Normal')
  for link in list(p.inputs['Roughness'].links):T.links.remove(link)
  p.inputs['Roughness'].default_value=.887
 for k in ['Opera','Fraise','Berry','Garnet','Crimson']:
  tint(m[k],(1.06,.915,.906))
 # One batch of factory-finished panels instead of alternating colours.
 # The dark variations remain, at a fraction of the previous contrast.
 palette=[]
 for i,x in enumerate(['323234','303031','353537','363638']):
  q=solid('Circle   /   Stained board '+str(i),x,.427,.096)
  surface(q,(6.27,6.27,.41),color(x),2.8,31.23,(.659,.656,.641),(1.419,1.451,1.471),(.571,.327),.000128,.169)
  p=bs(q)
  p.inputs['Specular IOR Level'].default_value=.26
  palette.append(q)
 for o in c.all_objects:
  if o.name.startswith(('M / Pressed black panel','M / Recessed panel','M / Upper gallery face')):
   for j,slot in enumerate(o.material_slots):slot.material=palette[(j+1)%4]
 # Dampen the painted acting surface. The light pool at the piano
 # stays warm. The masking beyond it should read as matte and black.
 d=bpy.data.materials['weDance'];tint(d,(.48,.51,.553))
 p=bs(d);p.inputs['Specular IOR Level'].default_value=.167
 for link in list(p.inputs['Roughness'].links):d.node_tree.links.remove(link)
 p.inputs['Roughness'].default_value=.654
 for k in ('rigBlack','weMask'):
  t=bpy.data.materials.get(k)
  if t:
   tint(t,(.341,.383,.419));p=bs(t)
   p.inputs['Sheen Weight'].default_value=.019;p.inputs['Specular IOR Level'].default_value=.089
def lens(s,c,k,p,q,power,spot,softness,tint=(1.,.95,.921),r=.067):
 l=bpy.data.lights.new('Spill / '+k,'SPOT')
 l.energy=power;l.color=tint;l.shadow_soft_size=r
 l.spot_size=radians(spot);l.spot_blend=softness;l.use_shadow=True
 o=bpy.data.objects.new(l.name,l);c.objects.link(o)
 o.location=p;o.rotation_euler=(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler()
 return o
def lights(s,c,m):
 stats=Counter()
 def stop(ld,val):ld.energy*=val
 for o in s.objects:
  if o.type!='LIGHT':continue
  name=o.name.split('.')[0];v=o.data
  if name.startswith('LX |'):
   k=name[5:]
   stop(v,{'Copper':.254,'Book':.371,'Bench':.16,'Apron':.223,
         'Contour':.24,'Lavender':.317,'Silk':.212,'Mask L':.14,'Mask R':.14,'Edge':.128,'Iris':.21}.get(k,.215))
   stats['recital']+=1
  elif name.startswith('Fascia'):
   stop(v,.942);o.location.y-=.012
   stats['pearls']+=1
  elif name.startswith('Theatre 16'):
   x=name.split('| ')[-1]
   if 'stage door'in x:stop(v,.167)
   if x.endswith('circle'):stop(v,1.42);v.color=(1.,.923,.874)
   if 'stalls'in x.lower():stop(v,1.79)
  elif name.startswith('House lights'):
   k=o.location.y
   if k>69.1:stop(v,.531)
   if k<62.7:stop(v,1.28);v.color=(1.,.922,.865)
  elif name.startswith('Balcony trim'):
   o.location.z=5.492;stop(v,.64)
  elif name.startswith(('C8  /  Gallery wash','Finder / C8 / soft door')):
   stop(v,.691)
  elif name.startswith('C8  /  Beam to stalls'):stop(v,.89)
 # Narrow scallops between, rather than on, the double doors. These
 # illuminate the folded cut edges. A second group lights the rear
 # shoulders of the circle. The point coordinates below are local XY.
 bulbs=[]
 for side in (-1,1):
  for j,(x,y,h,X,Y,H,p,diam)in enumerate([
    (8.975,-12.21,6.214,9.88,-12.18,5.56,95.,66),
    (8.718,-7.86,6.231,9.635,-7.953,5.488,85.,64),
    (7.28,-4.016,5.491,8.732,-4.163,4.629,64.,58),
    (7.11,-14.856,11.117,6.451,-12.975,8.657,202.,83),
    (7.63,-11.26,11.118,6.513,-9.72,7.379,164.,68),
    (7.41,-3.28,10.937,7.819,-3.232,8.88,92.,71),
    (7.302,-6.18,11.085,8.59,-6.35,8.569,110.,68)]):
   a=(*at(side*x,y),h);b=(*at(side*X,Y),H)
   t=lens(s,c,'Splay %d %d'%(side,j),a,b,p,diam,.87)
   bulbs.append(t.name)
  for j,(x,y,z,X,Y,Z,p,w,h)in enumerate([
    (5.542,-15.877,10.672,5.472,-13.391,9.047,64.,3.8,.582),
    (3.581,-15.846,10.554,3.581,-12.928,8.817,42.,3.085,.483),
    (5.686,-11.235,10.863,5.531,-11.462,7.926,77.,2.067,.52),
    (6.645,-6.285,9.571,8.401,-5.716,8.14,19.2,2.68,.31),
    (8.427,-10.576,5.85,4.101,-11.213,4.454,37.,4.,.457)]):
   k='Circle %d %d'%(side,j)
   o=light(s,k,(*at(x*side,y),z),(*at(X*side,Y),Z),p,w,h,(1.,.937,.913))
   c.objects.link(o);s.collection.objects.unlink(o);bulbs.append(o.name)
 # Nearly flush pearls. Give the outer reflector a low intensity, and
 # leave the specular glint in the selected central glass.
 bs(m['Glow']).inputs['Emission Strength'].default_value=274
 return dict(changed=dict(stats),added=bulbs)
def build(s,c,m):
 patina(s,c,m)
 from forumjoinery16 import collection
 report=lights(s,collection(c,'06   /   House left and right'),m)
 report['reflected']=lighting_adjustments(s,c,m)
 return report

def lighting_adjustments(s,c,m):
 # Distinct lighting circuits for the cases above the stage,
 # the curtain call and the house. Light returns to the stalls
 # from the edge of the stage as well as directly overhead.
 from refit16 import groups,world,write
 from forumjoinery16 import collection
 c=collection(c,'09   /   Ceiling returns')
 log=Counter()
 col=bpy.data.collections['H   /   03   Circle   •   two curving soffits']
 for o in col.objects:
  if o.type!='MESH':continue
  if o.get('Finish')not in ('bt16Casing','bt16Satin','bt16Rack','bt16Glow','bt16Opal'):continue
  q=world(o)
  for ids in groups(o):
   p=q[ids];x,y,z=p.mean(0)
   if z>U-.393 or np.ptp(p[:,2])>.024 or max(np.ptp(p[:,:2],axis=0))>.166:continue
   top=U-.489 if z<U-.48 else U-.413
   # Flush trim with a 6 mm projection. The trim and diffuser stay
   # distinct. Leave the plaster itself and the monitor mount alone.
   p[:,2]=top+(p[:,2]-top)*.129
   q[ids]=p;log['rings']+=1
   if o.get('Finish')in ('bt16Glow','bt16Opal'):
    log['eyes']+=1
  write(o,q)
 assert log['eyes']==21 and log['rings']==84,log
 for side in (1,-1):
  for j,(x,y,z,X,Y,Z,p,w,h)in enumerate([
    (3.443,-3.83,8.867,3.211,-9.314,3.341,354.,4.611,.809),
    (5.165,-4.11,6.895,3.99,-10.246,3.496,131.,2.788,.987),
    (4.045,-9.41,6.079,3.876,-14.069,4.22,61.,3.07,.351),
    (3.129,-3.864,8.94,3.265,-11.54,8.937,146.,3.29,.91)]):
   o=light(s,'Reflected house %d %d'%(side,j),(*at(side*x,y),z),(*at(side*X,Y),Z),
      p,w,h,(1.,.944,.897))
   c.objects.link(o);s.collection.objects.unlink(o);log['reflectors']+=1
  for j,(x,y,z,X,Y,Z,p,d,soft)in enumerate([
   (8.186,-12.41,5.937,9.965,-12.571,5.765,303.,54.,.873),
   (8.014,-14.297,6.024,9.449,-15.239,5.739,106.,62.,.732),
   (8.154,-10.053,5.929,9.513,-9.865,5.113,135.,59.,.751),
   (7.241,-6.199,5.691,9.319,-6.104,4.47,119.,60.,.846),
   (5.734,-4.271,10.919,7.406,-2.689,8.88,96.,45.,.788),
   (5.424,-6.286,10.894,8.093,-5.331,8.239,97.,64.,.929),
   (6.986,-3.782,10.263,8.84,-3.854,9.382,164.,52.,.811),
   (2.461,-12.63,5.857,2.453,-16.956,5.446,74.,37.,.681)]):
   lens(s,c,'Door wash %d %d'%(side,j),(*at(side*x,y),z),(*at(side*X,Y),Z),
    p,d,soft,(1.,.91,.792),r=.087)
   log['wash']+=1
 # Matte dark carpet on the platform behind E, lighter wool on the
 # public aisles. Acoustic casing has a satin finish, not copper.
 for key,base in [('Dust','938D82'),('Pepper','968879')]:
  t=m[key].copy();t.name='Circle   /   E row • '+key
  tint(t,(.473,.557,.673))
  for o in s.objects:
   if o.type=='MESH'and o.name.startswith(('C8 • Aisle stair','C8 • Front tread','M / Landing carpet','M / Re-laid tread','M / Re-laid radial tier','M / Re-laid side stair','M / Re-laid centre')):
    for slot in o.material_slots:
     if slot.material==m[key]:slot.material=t
 for key in ('Piping','Garnet','Crimson','Fraise','Opera','Berry'):
  p=bs(m[key])
  if key!='Piping':
   p.inputs['Sheen Weight'].default_value=.251
   p.inputs['Sheen Roughness'].default_value=.48
   p.inputs['Sheen Tint'].default_value=(.803,.148,.163,1.)
  tint(m[key],(1.234,1.317,1.295))
 for k in ['Grain','Cedar','Alder','Bole','Heart','Chestnut']:
  tint(m[k],(.613,.752,.811))
 tint(m['Plaster'],(1.772,1.615,1.708))
 # The doors use the same wood species as the parapet. Finish them
 # differently, with a clearer amber oil rather than dark stain.
 varnish={}
 for o in bpy.data.collections['H   /   05   Absorptive fins   •   stalls'].objects:
  if o.type!='MESH':continue
  for slot in o.material_slots:
   t=slot.material
   if not t or ' • wood • 'not in t.name:continue
   if t.name not in varnish:
    x=t.copy();x.name='Circle   /   Threshold '+t.name.split('bt16')[-1]
    tint(x,(2.95,2.5,1.862));varnish[t.name]=x
   slot.material=varnish[t.name]
 # The metalwork in the source image reads as brushed, champagne brass.
 for k in ('Brass','Gold'):
  tint(m[k],(.996,1.156,1.29))
  bs(m[k]).inputs['Metallic'].default_value=.731
 # The centre line of each practical sits directly on the face of the
 # wood. A 5 mm rim remains visible even at shallow incidence.
 r=Deck(c,m,'10   /   Pearl facings')
 from seating16 import front
 pts=np.array([front((i-18)/18)for i in range(37)])
 for j,(a,b)in enumerate(zip(pts,pts[1:])):
  if j%3==1:continue
  D=(b-a)/np.linalg.norm(b-a);N=np.r_[-D[1],D[0]]
  p=(a+b)*.5
  for k,v1,v2,R,f in [('Glazed reflector',.1305,.135,.039,'Gold'),('Pearl rim',.134,.137,.031,'Pearl'),('Pearl glass',.136,.14,.026,'Glow')]:
   r.rod(k,(*(p+N*v1),U+.172),(*(p+N*v2),U+.172),R,f,20)
  log['glass']+=1
 print('House trim',log,flush=True)
 return dict(log,plates=r.finish())

