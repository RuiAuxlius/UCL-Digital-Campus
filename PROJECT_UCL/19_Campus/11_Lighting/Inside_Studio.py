# PROJECT UCL  •  Edit the values below and choose Text > Run Script (Alt-P).
# No automatic execution. The packaged scene renders without enabling scripts.
SETTING = 'rain'  # overcast, rain, drizzle, summer, autumn, winter, blue, night, snow
CAMERA = 42        # Select a listed view or path from 02 • Inside Bloomsbury.txt
DAY_SEQUENCE = False  # set True with camera 11 or 28 on a fresh working copy. Adds lighting keys.
PEOPLE = True
BANNERS = True
QUALITY = 'review'  # preview, review, print
"""Nine repeatable lighting states • astronomical north from the site survey.
UTC solar position from a low order equation-of-time / declination approximation.
"""
import bpy,math,json
from math import sin,cos,radians,pi
from mathutils import Vector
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
        if l.get('interior_watts') is not None:continue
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
def animate_day(s,cam):
    if cam not in (11,28):raise ValueError('Choose CAM 11 or CAM 28 for the day sequence.')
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

scene=bpy.context.scene
apply(scene,SETTING)
scene.camera=next(o for o in scene.objects if o.name.startswith('CAM %02d ·'%CAMERA))
scene.frame_end=int(scene.camera.get('frames', {21:3840,28:1440}.get(CAMERA,2688)))
if DAY_SEQUENCE:animate_day(scene,CAMERA)
for collection in bpy.data.collections:
    if collection.name.startswith('10 Life'):collection.hide_render=collection.hide_viewport=not PEOPLE
    if 'bicenten' in collection.name.lower() or 'ucl200' in collection.name.lower():collection.hide_render=collection.hide_viewport=not BANNERS
width,samples={'preview':(960,4),'review':(1920,12),'print':(3840,24)}[QUALITY]
scene.render.resolution_x=width;scene.render.resolution_y=width*9//16;scene.cycles.samples=samples
