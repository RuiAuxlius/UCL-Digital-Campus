"""Lighting and textile tests for the eight hand-held scale C8 tableaux.
The film is set during a fictional afternoon concert. The library and
campus files stay untouched. All positions and sources live in world space.
"""
import bpy,math
from mathutils import Vector
from collections import Counter
from finishes16 import bs,surface,color,bind,flat,light
from math import pi,cos,sin
def beam(s,name,eye,goal,power,full,fuzz,rad,rgb):
 src=bpy.data.lights.new('C8  /  '+name,'SPOT')
 src.energy=power;src.shadow_soft_size=rad;src.spot_size=math.radians(full)
 src.spot_blend=fuzz;src.color=rgb;src.use_shadow=True
 a=bpy.data.objects.new(src.name,src)
 s.collection.objects.link(a)
 a.location=eye;a.rotation_euler=(Vector(goal)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
 return a
def key(o):return o.name.split('|')[-1].strip().split('.')[0]
def nap(m):
 # Microscopic changes in sheen and pressed velvet follow the fibre tips,
 # across an area of a few chair widths as well as down to the last pixel.
 p=bs(m);t=m.node_tree
 def n(k,x,y,label):
  a=t.nodes.new('ShaderNode'+k);a.location=x,y;a.label=label;return a
 dye=next(x for x in t.nodes if x.label=='Folded dye')
 geom=next(x for x in t.nodes if x.type=='NEW_GEOMETRY')
 for j in [1,2]:
  slot=dye.inputs[j]
  slot.default_value=flat(tuple(x*y for x,y in zip(slot.default_value,(.639,.315,.434))))
 pile=next(x for x in t.nodes if x.label=='Cut fibres')
 fuzz=n('TexNoise',-1103,-547,'Pile yarn   /   0.69 mm')
 bind(t,geom,'Position',fuzz,'Vector')
 for field,x in [('Scale',1451),('Detail',1.89),('Roughness',.52),('Distortion',.37)]:fuzz.inputs[field].default_value=x
 rw=n('MapRange',-821,-518,'Raking wear')
 for j,val in enumerate((.254,.768,.728,1.19),1):rw.inputs[j].default_value=val
 bind(t,fuzz,'Fac',rw,0)
 mm=n('MixRGB',-97,433,'Scattered fibre ends')
 mm.blend_type='MULTIPLY';mm.inputs[0].default_value=.944
 bind(t,rw,0,mm,2);bind(t,dye,0,mm,1);bind(t,mm,0,p,'Base Color')
 finish=n('Bump',-97,-357,'Warp • 78 µm')
 finish.inputs['Distance'].default_value=.000078
 finish.inputs['Strength'].default_value=.483
 bind(t,fuzz,'Fac',finish,'Height');bind(t,pile,'Normal',finish,'Normal');bind(t,finish,'Normal',p,'Normal')
 p.inputs['Specular IOR Level'].default_value=.122
 p.inputs['Sheen Weight'].default_value=.087
 p.inputs['Sheen Roughness'].default_value=.436
 p.inputs['Sheen Tint'].default_value=(.46,.041,.068,1)
def stage(s,a,point):
 for m in list(bpy.data.materials):
  if not m.name.startswith('Theatre 16 •'):continue
  k=m.name.rsplit('bt16',1)[-1].split('.')[0]
  if k in ('Opera','Fraise','Berry','Garnet','Crimson'):nap(m);a['pile']+=1
 for o in list(s.objects):
  if o.type!='LIGHT':continue
  k=key(o)
  if k=='House lights':
   o.data.energy*=.68;a['house']+=1
  elif k in ('West stalls','East stalls','Stalls centre','Pit edge','Cello desk','Brass return'):
   o.data.energy*=.41;a['dimmer']+=1
  elif k.startswith('Fascia '):o.data.energy*=2.481
  elif k in ('East circle','West circle'):
   o.data.energy*=1.47
 # A soft return on the rear wall and a narrow spill from the profile.
 light(s,'C8    /    gallery spill',(-5.041,62.318,5.938),(-8.59,58.114,5.28),47,2.072,.981,(.881,.917,1.))
 beam(s,'Beam to stalls',(-6.298,70.214,5.453),point,39.9,14,.677,.071,(1.,.821,.653))
 # Label in the near dark, running up to a narrow bright side of the card.
 x,y,z=point
 light(s,'C8    /    pin', (x+.24,y+.118,z+.131),(x,y,z),.84,.046,.027,(1.,.809,.599))
 assert a['pile']==5 and a['dimmer']>=3
def oak(s,a,point):
 byname={}
 for o in list(s.objects):
  if o.type!='MESH'or not o.name.startswith('Oak seating plank'):continue
  assert len(o.material_slots)==1
  old=o.material_slots[0].material
  key=old.name
  if key not in byname:
   m=old.copy();m.name='C8  /  Quarter sawn oak   '+str(len(byname))
   if not m.use_nodes:m.use_nodes=True
   seed=['A56E48','A77650','AE7953','946744','AB7350'][len(byname)%5]
   surface(m,(.256,3.833,3.196),color(seed),19.,148.,(.431,.417,.364),(1.238,1.299,1.311),(.397,.608),.000161,.157)
   byname[key]=m
  o.material_slots[0].material=byname[key];a['boards']+=1
 # A shaft of light through the long slot, a narrower beam at the edge.
 beam(s,'West clerestory',(29.928,73.151,4.863),(33.323,73.983,.49),806.,36,.564,.157,(1.,.923,.837))
 beam(s,'Upper panes',(29.7,71.97,5.983),(37.442,73.083,1.482),1728.,20,.36,.093,(1.,.948,.893))
 x,y,z=point
 light(s,'C8    /    cup shadow',(x+.429,y+.215,z+.165),(x,y,z),1.562,.038,.106,(1.,.921,.851))
 assert a['boards']>0,a
def afternoon(s,a,point):
 for o in list(s.objects):
  if o.type!='LIGHT':continue
  if key(o).startswith('Reflector'):
   o.data.energy*=.447
   o.data.color=(1.,.957,.897);a['reflectors']+=1
  elif key(o).startswith('Spot ')or key(o)=='Screen wash':
   o.data.energy*=.692
 # The two broad rectangular returns are inside the reveals. Keep the
 # courtyard visible through the semicircles, even at the edge of frame.
 for j,y in enumerate((41.419,45.398,49.376)):
  light(s,'C8    /    court '+str(j),(-10.497,y,4.213),(-3.203,y+1.29,1.46),103.51,1.505,2.698,(.731,.863,1.)).visible_glossy=False
 x,y,z=point
 beam(s,'Window jamb',(x-.181,y-.502,z+.478),point,.983,43,.425,.047,(1.,.983,.915))
 assert a['reflectors']>=22,a
def set_scene(s,site,point):
 a=Counter()
 (oak,afternoon,stage)[site-1](s,a,point)
 s.view_layers[0].update()
 print('Lighting rig',site,str(dict(a)),flush=True)
 return dict(a)
