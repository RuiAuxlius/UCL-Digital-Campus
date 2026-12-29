"""London light and aerial perspective. Actual spherical sky, solar north and
a metric atmospherics pass from Cycles first-hit depth. No exterior plates.
The public functions are copied into an editable Blender text on publication.
"""
from pathlib import Path
import math
from math import sin,cos,pi
D=Path(__file__).resolve().parents[1]
def build():pass
# BEGIN EMBEDDED LIGHTING
# calibrated sets: ordinal day, UTC, environment, sky flux, beam, apparent
# diameter (rad), EV, sky tint, beam tint, e-folding distance (m), air colour
def london_seasons(presets):
 presets['april']=(117,12.28917,1,.617,6.337,.011,-.099,.025,.001,.028,0,(.981,.992,1))
 presets['spring']=(98,10.68,1,.825,2.877,.057,.179,.28,.002,.076,0,(.972,.993,1))
def flower(s,show):
 import bpy
 for obj in bpy.data.objects:
  if obj.type=='MESH'and obj.get('PG blossom'):
   obj.hide_render=obj.hide_viewport=not show
 s['Japanese Garden • cherry blossom']=bool(show)
METRIC_LIGHT={
 'april':(117,12.28916667,7,.575,6.42,.01065,-.059,(.668,.826,1.026),(1.,.981,.906),5750.,(.314,.479,.714)),
 'spring':(98,10.68,4,.963,2.911,.042,.175,(.705,.878,1.1),(1.,.896,.803),1320.,(.691,.814,.94)),
 'summer':(204,16.78,3,1.08,4.65,.018,.184,(.634,.814,1.151),(1.,.861,.696),1810.,(.757,.94,1.225)),
 'overcast':(154,13.6,4,.94,.49,.443,.25,(.782,.912,1.06),(1.,.937,.848),1370.,(.786,.861,1.026)),
 'rain':(251,15.931,5,.685,2.349,.114,.093,(.713,.857,1.067),(1.,.766,.534),719.,(.503,.576,.682)),
 'drizzle':(291,15.46,0,.637,.085,.572,.21,(.667,.838,1.),(1.,.928,.862),431.,(.477,.532,.595)),
 'autumn':(280,16.017,5,.799,3.71,.032,.039,(.739,.813,.967),(1.,.626,.306),945.,(.962,.792,.671)),
 'winter':(18,9.5,4,.574,1.54,.11,.404,(.608,.813,1.04),(1.,.78,.546),768.,(.653,.761,.88)),
 'snow':(17,11.43,0,.827,.57,.22,.12,(.795,.889,1.),(1.,.903,.787),473.,(.748,.882,.941)),
 'blue':(286,17.46,6,.206,0.,.136,.39,(.315,.49,.924),(1.,.511,.36),828.,(.113,.162,.29)),
 'night':(324,20.12,0,.037,0.,.198,.891,(.202,.337,.655),(1.,.886,.647),802.,(.013,.016,.029)),
}
SKY_FILES=['kloofendal_overcast_puresky','kloofendal_38d_partly_cloudy_puresky','qwantani_dusk_2_puresky','farm_field_puresky','overcast_soil_puresky','wasteland_clouds_puresky','belfast_sunset_puresky','kloofendal_43d_clear_puresky','sunflowers_puresky']
SKY_PEAK=[209.36,215.86,218.14,217.09,168.05,215.86,217.62,216.123,216.123]
def london_light(s,key):
 import bpy
 flower(s,key=='spring')
 for group in bpy.data.collections:
  if group.name.startswith('65 April / Recess'):
   group.hide_render=group.hide_viewport=key!='april'
 library=s.world.node_tree.nodes
 if 'Latitude 51.525'not in library:return
 ordinal,hour,index,sky,direct,size,ev,tint,warm,distance,horizon=METRIC_LIGHT[key]
 for label in ('tab200','enamel200'):
  m=bpy.data.materials.get(label)
  if m and m.node_tree and 'April face'in m.node_tree.nodes:
   m.node_tree.nodes['April face'].outputs[0].default_value=float(key=='april')
 s['Sign · appearance']='April 27, 2026'if key=='april'else'August 12, 2026'
 if s.view_settings.view_transform=='AgX':
  if key=='april':s.view_settings.look='AgX - High Contrast'
  elif s.view_settings.look=='AgX - High Contrast'and s.get('April look'):s.view_settings.look='AgX - Medium High Contrast'
 s['April look']=key=='april'
 s['Sun day and UTC']=(float(ordinal),float(hour))
 v=solar(ordinal,hour)
 az=math.atan2(v[1],v[0])
 main=bpy.data.objects['Solar key']
 main.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
 main.data.angle=size;main.data.energy=direct if v.z>0 else 0;main.data.color=warm
 library['Latitude 51.525'].inputs['Rotation'].default_value[2]=pi-math.radians(SKY_PEAK[index])-az
 library['Radiance'].image=bpy.data.images[SKY_FILES[index]+'_hdri.hdr']
 library['Skylight'].inputs[2].default_value=(*tint,1.)
 library['Background'].inputs[1].default_value=sky
 s.view_settings.exposure=ev
 level={'night':.72,'blue':1.0,'autumn':.172,'drizzle':.137,'winter':.115,'snow':.113}.get(key,.018)
 for l in bpy.data.lights:
  if l.name.startswith('Quad | lantern')and l.get('interior_watts') is not None:l.energy=l['interior_watts']*level
  if l.name.startswith('Gordon |') and l.get('interior_watts') is not None:l.energy=l['interior_watts']*level
 for n in ('btSide','btLEDstrip','btCanopyMain','btCanopySide','btOpal','btLight','btBatten'):
  mat=bpy.data.materials.get(n)
  if mat and mat.get('Gordon Street') and mat.node_tree:
   mat.node_tree.nodes['Gordon Street • dusk'].outputs[0].default_value=mat['Gordon Street']*level
 opal=bpy.data.materials.get('qOpal')
 if opal and opal.node_tree and 'Evening lamp' in opal.node_tree.nodes:opal.node_tree.nodes['Evening lamp'].outputs[0].default_value=4.74*level
 for name,power in [('farWarm',1.262),('farInterior',.741),('farCool',.0537),('farOchre',.0576),('farLibrary',.041)]:
  m=bpy.data.materials.get(name)
  if m and m.node_tree and 'Evening room'in m.node_tree.nodes:
   m.node_tree.nodes['Evening room'].outputs[0].default_value=power*level
 if s.compositing_node_group and 'Extinction' in s.compositing_node_group.nodes:
  nt=s.compositing_node_group.nodes
  nt['Extinction'].inputs[1].default_value=-2200./distance
  nt['Distant air'].inputs[7].default_value=(*horizon,1.)
# END EMBEDDED LIGHTING
def aerial(s):
 import bpy
 # Transmittance-weighted mist causes speckling on clear glazing at
 # animation sample counts. Use actual camera-space distance at the first
 # surface and a far-tail taper to preserve the spherical sky.
 s.view_layers[0].use_pass_z=True
 s.view_layers[0].pass_alpha_threshold=0.
 s['Atmosphere method']='First surface depth, 2200 m normalization'
 m=s.world.mist_settings;m.start=3.;m.depth=2200.;m.falloff='LINEAR'
 group=bpy.data.node_groups.new('London • atmosphere','CompositorNodeTree')
 s.compositing_node_group=group
 group.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
 def node(t,x,y,name):
  a=group.nodes.new(t);a.name=a.label=name;a.location=(x,y);return a
 raw=node('CompositorNodeRLayers',-1592,31,'Cycles');raw.scene=s
 out=node('NodeGroupOutput',515,56,'Master')
 mix=node('ShaderNodeMix',221,68,'Distant air');mix.data_type='RGBA';mix.clamp_factor=True
 link=group.links.new
 def calc(op,x,y,k,a=None,b=None):
  o=node('ShaderNodeMath',x,y,k);o.operation=op
  for j,v in enumerate((a,b)):
   if v is not None:
    if hasattr(v,'node'):link(v,o.inputs[j])
    else:o.inputs[j].default_value=v
  return o.outputs[0]
 print('Air passes',[o.name for o in raw.outputs if o.enabled],flush=True)
 entrance=calc('SUBTRACT',-1345,-247,'Near clear air',raw.outputs['Depth'],3.)
 unit=calc('MULTIPLY',-1061,-291,'Distance in 2.2 km units',entrance,1./2200.)
 unit.node.use_clamp=True
 neg=calc('MULTIPLY',-720,-271,'Extinction',unit,-1.)
 tr=calc('EXPONENT',-510,-271,'Transmission',neg)
 diff=calc('SUBTRACT',-306,-271,'Scattered fraction',1.,tr)
 # At infinity the world shader provides the sky itself.
 taper=node('ShaderNodeMapRange',-355,-534,'Sky boundary')
 link(unit,taper.inputs[0])
 for i,k in enumerate((.597,1.,1.,.019),1):taper.inputs[i].default_value=k
 taper.clamp=True
 haze=calc('MULTIPLY',-112,-204,'Optical depth',diff,taper.outputs[0])
 link(haze,mix.inputs[0]);link(raw.outputs['Image'],mix.inputs[6])
 link(mix.outputs[2],out.inputs[0])
 s.render.use_compositing=True
def on_load(s):
 import bpy,weather
 global solar
 solar=weather.solar
 if not s.get('London image'):
  for path in (D/'textures').glob('*_hdri.hdr'):
   im=bpy.data.images.load(str(path),check_existing=True);im.use_fake_user=True
  nt=s.world.node_tree;L=nt.links;N=nt.nodes
  rot=next(o for o in N if o.type=='MAPPING')
  rot.name=rot.label='Latitude 51.525'
  for o in N:o.location.x-=148 if o.type in ('TEX_ENVIRONMENT','MAPPING','TEX_COORD') else 0
  remove=N.new('ShaderNodeVectorMath');remove.operation='MINIMUM';remove.inputs[1].default_value=(8.,8.,8.)
  remove.location=(-483,42);remove.name=remove.label='Diffuse sky without solar disc'
  L.new(N['Radiance'].outputs['Color'],remove.inputs[0]);L.new(remove.outputs[0],N['Skylight'].inputs[1])
  aerial(s)
  s['London image']=1
 london_light(s,s.get('Weather','rain'))
def animate(s,cam,report):
 on_load(s)
 report['atmosphere']={'sky_files':SKY_FILES,'states':METRIC_LIGHT,'base_weather':s['Weather']}

