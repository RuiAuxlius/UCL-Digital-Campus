# PROJECT UCL  •  Edit the values below and choose Text > Run Script (Alt-P).
# No automatic execution. The packaged scene renders without enabling scripts.
SETTING = 'rain'  # overcast, rain, drizzle, spring, april, summer, autumn, winter, blue, night, snow
CAMERA = 284        # See 02 • London.txt
DAY_SEQUENCE = False  # set True with camera 11, 28 or 1981 on a fresh working copy. Adds lighting keys.
PEOPLE = True
TRAFFIC = True
USE_SHOT_LIGHT = True   # On 1801–1817 use the light from the film. False keeps SETTING.
BANNERS = True
QUALITY = 'review'  # preview, review, print
"""Eleven repeatable lighting states • astronomical north from the site survey.
UTC solar position from a low order equation-of-time / declination approximation.
"""
import bpy,math,json
from math import sin,cos,radians,pi
from mathutils import Vector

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

def tex(file): return bpy.data.images[file]
# ordinal day, hour UTC, environment, radiance multiplier, sun irradiance,
# angular radius proxy, exposure, wetness, fall, light strength, snow, RGB
SKIES=['kloofendal_overcast_puresky','kloofendal_38d_partly_cloudy_puresky','qwantani_dusk_2_puresky']
PRESETS={
 'overcast':(147,13.4,0,.78,.31,.44,-.22,.18,.02,.2,0,(.94,.97,1)),
 'rain':(263,14.7,0,1.01,.88,.312,.31,.96,.091,.068,0,(.94,.971,1)),
 'drizzle':(278,15.0,0,.54,.065,.71,.02,1,.35,.64,0,(.81,.88,1)),
 'summer':(179,14.8,1,.35,2.64,.041,-.29,.06,.0,.06,0,(1,.984,.936)),
 'autumn':(285,16.35,2,.63,2.87,.065,.15,.51,.94,.82,0,(1,.876,.727)),
 'winter':(12,9.25,0,.59,.79,.12,.13,.49,.83,.6,.02,(.75,.855,1)),
 'blue':(295,17.3,2,.245,.0,.13,.54,.89,.56,2.9,0,(.36,.573,1)),
 'night':(343,21.2,0,.055,0,.15,1.07,.79,.69,4.4,0,(.202,.34,.65)),
 'snow':(3,11.2,0,.68,.26,.32,-.28,.38,.93,.89,.91,(.84,.924,1))}
def solar(day,hour):
    g=2*pi*(day-1+(hour-12)/24)/365
    eq=229.18*(.000075+.001868*cos(g)-.032077*sin(g)-.014615*cos(2*g)-.040849*sin(2*g))
    d=.006918-.399912*cos(g)+.070257*sin(g)-.006758*cos(2*g)+.000907*sin(2*g)-.002697*cos(3*g)+.00148*sin(3*g)
    a=radians((hour*60+eq-4*.1337-720)/4);lat=radians(51.52466);b=radians(34.3)
    east=-cos(d)*sin(a);north=cos(lat)*sin(d)-sin(lat)*cos(d)*cos(a);up=sin(lat)*sin(d)+cos(lat)*cos(d)*cos(a)
    return Vector((east*sin(b)-north*cos(b),east*cos(b)+north*sin(b),up))
def apply(s,key):
    day,hr,ix,power,irr,angle,ev,wet,fall,lit,snow,tint=PRESETS[key]
    s['Weather']=key;s['Sun day and UTC']=(float(day),float(hr));s.view_settings.exposure=ev
    nt=s.world.node_tree.nodes;nt['Radiance'].image=tex(SKIES[ix]+'_hdri.hdr');nt['Background'].inputs[1].default_value=power
    nt['Skylight'].inputs[2].default_value=(*tint,1)
    ob=bpy.data.objects['Solar key'];v=solar(day,hr);ob.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler();ob.data.energy=irr if v.z>0 else 0;ob.data.angle=angle
    ob.data.color=(1,.678,.377) if key=='autumn' else (1,.882,.735)
    for l in bpy.data.lights:
        if l.get('interior_watts') is not None or l.get('practical'):continue
        if l.type!='SUN':l.energy=(54 if l.type=='SPOT' else 68 if l.type=='AREA' else 24)*lit**1.58
        if l.name.startswith('Evening flood'):l.energy=max(0,lit-.82)**1.65*89
        if l.name=='Porch apron':l.energy=max(0,lit-.82)**1.39*53
    for m in bpy.data.materials:
        if not m.node_tree:continue
        nodes=m.node_tree.nodes
        for name,v in [('Autumn blend',fall),('Snow depth',snow),('Surface water',wet),('Practical intensity',1.6 if m.name.startswith('signal') else min(lit*.71,1.6) if m.name=='glow' else 0.012*lit if m.name=='glass' else 0)]:
            if name in nodes:nodes[name].outputs[0].default_value=v
    for group,name in [('11 Rain • Droplets','drizzle'),('11 Snow • Flurries','snow')]:
        if group in bpy.data.collections:
            c=bpy.data.collections[group];c.hide_render=c.hide_viewport=key!=name
    for o in bpy.data.objects:
        if o.type=='MESH' and o.get('finish','').startswith('leaf'):
            o.hide_render=o.hide_viewport=key in ('winter','snow')
        if o.name.startswith('Tilia • '):
            o['Season']=key

"""Opt-in keyed London day for the last twelve seconds of either edited camera."""

def air_day(scene):
    """Single-day animation, 7 September. Times are UTC. Only lighting is keyed."""
    import math
    sun=bpy.data.objects['Solar key']
    nodes=scene.world.node_tree.nodes
    day,a,b=scene.camera['Daylight • ordinal and UTC']
    start,end=scene.frame_start,scene.frame_end
    if start!=1 or end!=1152:raise ValueError('Activate aerial CAM 1981 before keying the sky')
    # Use a fixed dry-season leaf state. A common sky avoids image switches.
    apply(scene,'summer')
    london_light(scene,'summer')
    nodes['Radiance'].image=bpy.data.images['kloofendal_overcast_puresky_hdri.hdr']
    rooms=[]
    for m in bpy.data.materials:
        if not m.node_tree:continue
        for label,power in [('Evening room',1.12),('Evening lamp',4.74),('Practical intensity',2.61),('Gordon Street • dusk',m.get('Gordon Street',1.))]:
            n=m.node_tree.nodes.get(label)
            if n and n.type=='VALUE':rooms.append((n.outputs[0],power))
    lamps=[l for l in bpy.data.lights if l.name.startswith(('Quad | lantern','Gordon |')) and l.get('interior_watts') is not None]
    def k(obj,prop,f):obj.keyframe_insert(data_path=prop,frame=f,group='London in September')
    def fade(v,lo,hi):
        w=max(0.,min(1.,(v-lo)/(hi-lo)))
        return w*w*(3.-2.*w)
    last=None
    for frame in [*range(start,end,8),end]:
        hr=a+(b-a)*(frame-start)/(end-start)
        v=solar(day,hr)
        degrees=math.degrees(math.asin(max(-1.,min(1.,v.z))))
        twilight=fade(degrees,-7.,10.)
        daylight=fade(degrees,-.3,12.)
        cool=fade(degrees,1.,28.)
        lamp=1.-fade(degrees,-3.5,7.1)
        r=(-v).to_track_quat('-Z','Y').to_euler()
        if last is not None:r.make_compatible(last)
        last=r.copy()
        sun.rotation_euler=r
        sun.data.energy=(1.165+5.26*math.sqrt(max(.0,v.z)))*daylight if v.z>0 else 0.
        sun.data.angle=.0194
        sun.data.color=(1.,.587+.382*cool,.305+.566*cool)
        k(sun,'rotation_euler',frame)
        for prop in ['energy','angle','color']:k(sun.data,prop,frame)
        for o in lamps:
            o.energy=o['interior_watts']*(.013+.987*lamp)
            k(o,'energy',frame)
        for n,p in rooms:
            n.default_value=p*(.013+.987*lamp)
            k(n,'default_value',frame)
        scene.view_settings.exposure=.033+.717*(1.-twilight)
        k(scene.view_settings,'exposure',frame)
        for node,index,val in (
            ('Background',1,.063+.908*twilight),
            ('Skylight',2,(.238+.461*twilight,.353+.489*twilight,.682+.459*twilight,1.))):
            o=nodes[node].inputs[index]
            o.default_value=val
            k(o,'default_value',frame)
    scene['Weather']='7 September • 04.08–19.97 UTC'
    scene.frame_set(1)

def animate_day(s,cam):
    if cam==1981:return air_day(s)
    if cam not in (11,28):raise ValueError('Choose CAM 11, CAM 28 or CAM 1981 for the day sequence.')
    start=2401 if cam==11 else 1153
    L=bpy.data.lights;sun=bpy.data.objects['Solar key'];nt=s.world.node_tree.nodes
    # Lighting keys are additive to the saved geometry and camera actions.
    # One overcast sky is used across the clip to avoid hard image switches.
    times=[(0,'rain',14.7),(1,'winter',7.1),(42,'overcast',9.3),(105,'summer',13.1),(169,'summer',15.2),(206,'autumn',16.55),(244,'blue',18.2),(287,'night',20.6)]
    for df,name,hr in times:
        f=start-1 if df==0 else start+df
        apply(s,name);nt['Radiance'].image=tex(SKIES[0]+'_hdri.hdr')
        if df:
            p=solar(258,hr);sun.rotation_euler=(-p).to_track_quat('-Z','Y').to_euler()
            if p.z<0:sun.data.energy=0
        for node,idx in [('Background',1),('Skylight',2)]:
            nt[node].inputs[idx].keyframe_insert(data_path='default_value',frame=f,group='London day')
        sun.keyframe_insert(data_path='rotation_euler',frame=f,group='London day')
        for k in ['color','angle']:sun.data.keyframe_insert(data_path=k,frame=f,group='London day')
        for light in L:light.keyframe_insert(data_path='energy',frame=f,group='London day')
        s.view_settings.keyframe_insert(data_path='exposure',frame=f,group='London day')
        for m in bpy.data.materials:
            if m.node_tree and (n:=m.node_tree.nodes.get('Practical intensity')):n.outputs[0].keyframe_insert(data_path='default_value',frame=f,group='London day')
    apply(s,'rain');s['Weather']='diurnal';s.frame_set(1)

london_seasons(PRESETS)
scene=bpy.context.scene
if USE_SHOT_LIGHT and 1801<=CAMERA<=1817:
    SETTING=next(o for o in scene.objects if o.name.startswith('CAM %02d ·'%CAMERA))['Sky']
apply(scene,SETTING)
london_light(scene,SETTING)
scene.camera=next(o for o in scene.objects if o.name.startswith('CAM %02d ·'%CAMERA))
scene.frame_end=int(scene.camera.get('frames',{11:2688,21:3840,28:1440,120:1440}.get(CAMERA,2688)))
scene.frame_start=1
if scene.camera.get('first'):
    scene.frame_end=scene.camera['last']
    scene.frame_start=scene.camera['first']
    scene.frame_set(scene.frame_start)
    scene.view_settings.exposure+=scene.camera.get('ev',0.)
if DAY_SEQUENCE:animate_day(scene,CAMERA)
for collection in bpy.data.collections:
    if collection.name.startswith(('10 Life','42 London life')):collection.hide_render=collection.hide_viewport=not PEOPLE
    if collection.name.startswith(('43 Moving','44 Public')):collection.hide_render=collection.hide_viewport=not TRAFFIC
    if collection.name.startswith('65 April / Recess'):collection.hide_render=collection.hide_viewport=(not PEOPLE or SETTING!='april')
    if collection.name.startswith(('08 Bicentenary freestanding sign','09 UCL200 hangings')):collection.hide_render=collection.hide_viewport=not BANNERS
width,samples={'preview':(960,4),'review':(1920,12),'print':(3840,24)}[QUALITY]
scene.render.resolution_x=width;scene.render.resolution_y=width*9//16;scene.cycles.samples=samples

# Use the full uncropped frame of a survey camera.
if scene.camera.get('survey_pixels'):
    px,py=scene.camera['survey_pixels']
    scene.render.resolution_y=round(width*py/px)

if CAMERA==1799 or 1801<=CAMERA<=1817:
    scene.render.resolution_y=round(width*17/40)
