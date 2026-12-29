"""Wet stone, London stock and road surfacing. All frequency controls use scene metres.
Knobs named 'Surface water', 'Snow depth' are part of the embedded weather interface.
"""
from pathlib import Path
import math
D=Path(__file__).resolve().parents[1]
PALETTE={}
def build():pass
class Surface:
 def __init__(self,m):
  import bpy
  self.m=m;self.N=m.node_tree.nodes;self.L=m.node_tree.links
  self.N.clear()
  p=self.n('NewGeometry',-2800,78,'Local survey frame · metres')
  self.p=p.outputs['Position'];self.normal=p.outputs['Normal']
  self.bsdf=self.n('BsdfPrincipled',1796,548,'Energy conservation')
  self.out=self.n('OutputMaterial',2098,480,'Cycles and Eevee')
  self.connect(self.out.inputs['Surface'],self.bsdf.outputs[0])
  self.c=tuple(m.diffuse_color)
 def n(self,t,x,y,label=''):
  a=self.N.new('ShaderNode'+t);a.location=(x,y)
  if label:a.name=label;a.label=label
  return a
 def connect(self,a,v):
  if hasattr(v,'is_output'):self.L.new(v,a)
  else:a.default_value=v
 def inputs(self,a,*v):
  for i,vv in enumerate(v):
   if vv is not None:self.connect(a.inputs[i],vv)
  return a.outputs[0]
 def set(self,**p):
  for k,v in p.items():self.connect(self.bsdf.inputs[k.replace('_',' ')],v)
 def knob(self,name,v,x,y):
  a=self.n('Value',x,y,name);a.outputs[0].default_value=v;return a.outputs[0]
 def vector(self,p,scale,x,y,name='',op='MULTIPLY'):
  a=self.n('VectorMath',x,y,name);a.operation=op;return self.inputs(a,p,scale)
 def noise(self,p,scale,detail,x,y,name='',rough=.58,smooth=True):
  a=self.n('TexNoise',x,y,name)
  self.connect(a.inputs[0],p);a.inputs['Scale'].default_value=scale;a.inputs['Roughness'].default_value=rough;a.inputs['Detail'].default_value=detail
  a.noise_dimensions='3D';return a.outputs['Fac']
 def tex(self,stem,p,x,y,raw=True,box=False):
  import bpy
  a=self.n('TexImage',x,y,stem)
  name=stem+'.jpg';im=bpy.data.images.get(name)
  if not im:
   loc=D/'textures'/name
   if not loc.exists():loc=D.parent/'08_Textures'/name
   im=bpy.data.images.load(str(loc),check_existing=True)
  a.image=im
  if raw:im.colorspace_settings.name='Non-Color'
  self.connect(a.inputs[0],p)
  if box:a.projection='BOX';a.projection_blend=.165
  return a.outputs[0]
 def calc(self,op,v,w,x,y,name='',clamp=False):
  a=self.n('Math',x,y,name);a.operation=op;a.use_clamp=clamp;return self.inputs(a,v,w)
 def map(self,v,a,b,c,d,x,y,n='',smooth=False):
  o=self.n('MapRange',x,y,n)
  if smooth:o.interpolation_type='SMOOTHSTEP'
  o.clamp=True;return self.inputs(o,v,a,b,c,d)
 def mix(self,v,a,b,x,y,n='',op='MIX'):
  o=self.n('MixRGB',x,y,n);o.blend_type=op
  return self.inputs(o,v,a,b)
 def bump(self,height,strength,dist,x,y,n='',base=None):
  a=self.n('Bump',x,y,n);self.connect(a.inputs['Strength'],strength)
  self.connect(a.inputs['Distance'],dist);self.connect(a.inputs['Height'],height)
  if base is not None:self.connect(a.inputs['Normal'],base)
  return a.outputs[0]
 def xyz(self,p,x,y):
  a=self.n('SeparateXYZ',x,y);self.connect(a.inputs[0],p);return a.outputs
 def snow(self,col):
  up=self.xyz(self.normal,604,1383)[2];s=self.map(up,.53,.94,0,1,832,1410,'Upward cover')
  v=self.calc('MULTIPLY',s,self.knob('Snow depth',0,843,1123),1066,1382)
  return self.mix(v,col,(.753,.812,.869,1),1395,988,'Cover')
 def ground(self,key):
  paint=key in ('lane','yellowLine','catEye','postShock','tactile','laneAccent')
  road=key in ('asphalt','chipAsh','chipTrack','chipBus','gravelGutter') or paint
  path=key.startswith('concreteFlag') or key in ('sidewalk','farTile','tactile','edgeChip')
  street=key in ('chipAsh','chipTrack','chipBus','asphalt')
  quad=not (road or path)
  detail='worn_asphalt' if key in ('gravelGutter','chipTrack','chipBus') else 'asphalt_03' if road else 'brushed_concrete_03' if path else 'old_sandstone_02'
  freq=1/2.672 if road else 1/2.11 if path else 1/3.21
  uv=self.vector(self.p,(freq,freq,freq),-2506,1324,'Scanned aggregate')
  raw=self.tex(detail+'_Diffuse',uv,-2263,1522,False)
  micro=self.tex(detail+'_Displacement',uv,-2258,1066)
  tooth=self.tex(detail+'_Rough',uv,-2258,653)
  grit=self.map(raw,.012 if road else .032,.134 if road else .32 if path else .61,.432 if road else .61,1.45,-1901,1396,'Mineral range')
  dry=(.063,.057,.052,1) if key=='gravelGutter' else (.056,.054,.055,1) if key=='chipAsh' else (.062,.061,.059,1) if street else self.c
  # A layer of thermoplastic erodes at aggregate highs. Keep the wet road legible under it.
  if paint:
   grain=self.noise(self.p,55,3,-2104,2032,'Paint erosion')
   crown=self.map(grain,.282,.443,.12,1,-1886,2046,'Coverage')
   dry=self.mix(crown,(.054,.049,.044,1),self.c,-1660,1971,'Exposed fill')
  col=self.mix(.76 if not paint else .43,dry,grit,-1434,1619,'Crushed stone',op='MULTIPLY')
  # The same wet field spans all neighbouring slabs. Dressed edges remain visible.
  scale=(.623,1.176,.524) if road else (1.162,.752,.752)
  broad=self.vector(self.p,scale,-2455,258,'Wheel depressions'if road else'Subgrade')
  low=self.noise(broad,.473,3.04,-2213,231,'Drainage',.494)
  ripple=self.noise(self.p,3.526,3.36,-2212,-191,'Wind shear',.621)
  wash=self.calc('MULTIPLY',ripple,.137,-1938,-19)
  heights=self.calc('ADD',low,wash,-1703,86,'Fine undulations')
  if key in ('chipAsh','chipTrack','gravelGutter','lane','yellowLine'):
   # Tyre wear follows the actual camber in streets.asphalt(), not a photograph.
   z=self.xyz(self.p,-2500,-717)[2]
   norm=self.calc('ADD',z,.056 if not paint else .0522,-2264,-596)
   lat=self.calc('MULTIPLY',norm,-80,-2041,-595,'Metres from crown')
   centre=self.calc('SUBTRACT',lat,1.628,-1832,-532)
   mirror=self.calc('ABSOLUTE',centre,None,-1638,-528)
   band=self.calc('SUBTRACT',mirror,.788,-1434,-564)
   radius=self.calc('ABSOLUTE',band,None,-1221,-545)
   track=self.map(radius,.058,.361,1.,.0,-1010,-459,'Run-off at tyre tracks',True)
   col=self.mix(track,col,(.65,.67,.69,1),-552,1451,'Polished bitumen','MULTIPLY')
   ponding=self.calc('MULTIPLY',track,.031,-761,-393)
   heights=self.calc('SUBTRACT',heights,ponding,-562,64)
  threshold=.481 if road else .486 if path else .493
  mask=self.map(heights,threshold-.044,threshold+.083,1,.034,-279,78,'Hollows',True)
  ctrl=self.knob('Surface water',.96,-216,-334)
  saturation=self.calc('MULTIPLY',ctrl,mask,54,51,'Accumulation')
  wet=self.map(saturation,0,1,.591 if road else .418,1,224,213,'Moisture')
  base=self.calc('MULTIPLY',wet,ctrl,453,201)
  mul=(.38,.42,.446,1) if road and not paint else (.725,.76,.792,1) if paint else (.526,.562,.595,1) if path else (.44,.482,.484,1)
  color=self.mix(base,col,mul,713,859,'Dark when saturated','MULTIPLY')
  quality=self.map(tooth,.44,.973,.44,.773,-104,761,'Dry roughness')
  gloss=self.map(saturation,.36,.954,.348 if road else .381,.047,536,506,'Gloss curve')
  rough=self.mix(base,quality,gloss,1018,556,'Wet stone')
  puddle=self.map(saturation,.115,.939,.492,.052,823,-144,'Film thickness')
  coat=self.map(saturation,.007,.95,.082,.948,624,-369,'Refracting film')
  s=self.map(saturation,.181,.901,.652 if road else .328,.016,99,-564,'Water flattens pores')
  distance=.088 if detail=='asphalt_03' else .011 if detail=='worn_asphalt' else .018 if path else .022
  d=self.bump(micro,s,distance,694,-626,'Texture relief')
  roughwater=self.map(saturation,.125,.863,.296,.448,619,-978,'Ripples')
  deform=self.bump(ripple,roughwater,.0094 if road else .0056,1084,-705,'Surface tension',d)
  self.set(Base_Color=self.snow(color),Roughness=rough,IOR=1.492,Coat_Weight=coat,Coat_Roughness=puddle,Coat_IOR=1.333,Normal=deform,Coat_Normal=deform)
 def stone(self,key):
  # Metric planar courses away from rounded details. Carved profiles get only granular decay.
  slab=key in ('stone','pale','soot','trim','granite')
  casing=key in ('stone','pale','soot','granite')
  x,y,z=self.xyz(self.p,-2466,100)
  uv=self.vector(self.p,(.383,.383,.383),-2491,1431,'Stone grain')
  raw=self.tex('concrete_floor_worn_02_Diffuse',uv,-2206,1444,False,True)
  grain=self.map(raw,.027,.318,.633,1.31,-1881,1376,'Silt and chalk')
  base=self.mix(.68,self.c,grain,-1458,1348,'Mineral grain','MULTIPLY')
  sweep=self.vector(self.p,(.872,1.244,.196),-2485,664,'Gravity')
  bleed=self.noise(sweep,1.47,4.851,-2198,725,'Runs below copings',.603)
  droplets=self.vector(self.p,(8.75,9.51,.353),-2488,-308,'Small capillaries')
  dirt=self.noise(droplets,1.342,3.992,-2226,-385,'Soot',.596)
  runs=self.map(bleed,.274,.572,.361,.002,-1753,841,'Runoff',True)
  flecks=self.map(dirt,.143,.494,.363,0.,-1911,-175,'Discolouration')
  fall=self.calc('MULTIPLY',flecks,3.062,-1604,-29)
  streaks=self.calc('MULTIPLY',runs,fall,-1334,412,'Fine deposits')
  damp=self.map(z,.0,2.33,.293,.0,-1498,-282,'Damp base',True)
  rain=self.calc('ADD',runs,streaks,-1066,675,'Black crust',True)
  stain=self.calc('ADD',rain,damp,-819,707,'Capillary salts',True)
  soiled=self.mix(stain,base,(.212,.203,.178,1),-380,1007,'Patina','MULTIPLY')
  soil=self.knob('Surface water',.96,-419,155)
  exposure=self.map(z,.1,8.,.462,.152,-639,381,'Exposed blocks')
  wet=self.calc('MULTIPLY',soil,exposure,-117,314)
  tint=self.mix(wet,soiled,(.492,.553,.598,1),371,784,'Saturated edge','MULTIPLY')
  small=self.noise(self.p,84,2.37,-940,-763,'Mica')
  pores=self.bump(small,.382,.0029,-284,-792,'Oolitic pores')
  chips=self.tex('rough_plaster_03_Displacement',uv,-1850,-973,True,True)
  under=self.bump(chips,.62,.016,144,-666,'Carved faces',pores)
  if casing:
   # Projection uses the dominant tangent of an axis-aligned elevation. Suppress on caps.
   tangent=self.calc('ADD',x,y,-1911,-1560)
   a=self.n('CombineXYZ',-1666,-1464);self.inputs(a,tangent,z)
   b=self.n('TexBrick',-1337,-1441,'Blockwork · Portland');self.connect(b.inputs[0],a.outputs[0])
   for i,v in {'Scale':1.,'Brick Width':1.256 if key!='granite' else .872,'Row Height':.575 if key!='granite' else .48,'Mortar Size':.0038,'Mortar Smooth':.0042,'Color1':(.98,.985,1,1),'Color2':(.816,.804,.763,1),'Mortar':(.34,.322,.299,1)}.items():self.connect(b.inputs[i],v)
   normal=self.xyz(self.normal,-1602,-2076)
   vert=self.calc('ABSOLUTE',normal[2],None,-1359,-2124)
   wall=self.map(vert,.0,.069,.899,0,-978,-2015,'Restrict to faces')
   tint=self.mix(wall,tint,b.outputs['Color'],849,507,'Recessed bed joint','MULTIPLY')
   depth=self.calc('SUBTRACT',1.,b.outputs['Fac'],-711,-1441)
   under=self.bump(depth,wall,.0033,843,-1121,'Repointing',under)
  rough=self.map(bleed,.135,.792,.765,.376,924,164,'Weathered surface')
  self.set(Base_Color=self.snow(tint),Roughness=rough,Normal=under,Coat_Weight=.052,Coat_Roughness=.271)
def apply_materials():
 import bpy
 for m in list(bpy.data.materials):
  key=m.name
  if key in ('asphalt','chipAsh','chipBus','chipTrack','lane','yellowLine','catEye','gravelGutter','tactile','edgeChip','sidewalk','farTile','band') or key.startswith(('concreteFlag','paving')):
   Surface(m).ground(key)
  elif key in ('stone','pale','soot','trim','granite','step'):
   Surface(m).stone(key)
  elif key in ('cover','edgeChip','rustLine','postShock','camdenPost','camdenCharcoal','paintRubber'):
   b=Surface(m)
   dirt=b.noise(b.p,36.,4,-1744,131,'Oxidation')
   normal=b.bump(dirt,.47,.0025,392,-183,'Scale')
   c=b.mix(.42,b.c,dirt,-444,499,'Weather variation','MULTIPLY')
   b.set(Base_Color=c,Normal=normal,Roughness=.31 if key!='paintRubber' else .447,Metallic=.724 if key!='paintRubber' else 0)
def on_load(s):
 import weather
 apply_materials()
 for m in __import__('bpy').data.materials:
  if m.node_tree:
   for k,v in zip(('Surface water','Snow depth'),(weather.PRESETS[s.get('Weather','rain')][7],weather.PRESETS[s.get('Weather','rain')][10])):
    if n:=m.node_tree.nodes.get(k):n.outputs[0].default_value=v
