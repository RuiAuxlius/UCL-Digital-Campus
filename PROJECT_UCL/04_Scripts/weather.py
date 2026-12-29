"""Nine repeatable lighting states • astronomical north from the site survey.
UTC solar position from a low order equation-of-time / declination approximation.
"""
import bpy,math,json
from math import sin,cos,radians,pi
from mathutils import Vector
from finishes import tex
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
def install(s):
    col=bpy.data.collections.new('11 Lighting • London');s.collection.children.link(col)
    for i,stem in enumerate(SKIES):
        im=tex(stem+'_hdri.hdr');im.use_fake_user=True
    world=bpy.data.worlds.new('London • Cloud radiance');world.use_nodes=True;s.world=world
    nt=world.node_tree;N=nt.nodes;L=nt.links
    env=N.new('ShaderNodeTexEnvironment');env.name='Radiance';env.location=(-610,10)
    b=N.get('Background');b.location=(26,5);N.get('World Output').location=(310,5)
    filt=N.new('ShaderNodeMixRGB');filt.blend_type='MULTIPLY';filt.inputs[0].default_value=1;filt.name='Skylight';filt.location=(-224,35)
    L.new(env.outputs[0],filt.inputs[1]);L.new(filt.outputs[0],b.inputs[0])
    co=N.new('ShaderNodeTexCoord');co.location=(-1188,38);mapn=N.new('ShaderNodeMapping');mapn.location=(-924,54);mapn.inputs['Rotation'].default_value[2]=2.45
    L.new(co.outputs['Generated'],mapn.inputs[0]);L.new(mapn.outputs[0],env.inputs[0])
    def light(name,kind,pos,tgt):
        l=bpy.data.lights.new(name,kind);o=bpy.data.objects.new(name,l);col.objects.link(o);o.location=pos;o.rotation_euler=(Vector(tgt)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
        return l
    light('Solar key','SUN',(0,0,60),(0,0,0))
    for i in range(10):
        x=(i-4.5)*2.54
        l=light('Portico graze %02d'%i,'SPOT',(x,-.88,6.14),(x,.16,13.68));l.spot_size=.47;l.spot_blend=.72;l.shadow_soft_size=.22;l.color=(1,.636,.32)
    for i in [-1,1]:
        l=light('Entrance wash %d'%i,'AREA',(i*6.4,4.6,10.7),(i*6.4,-1,7));l.color=(1,.67,.39);l.shape='DISK';l.size=5.5
        for j,(x,y) in enumerate([(8.3,-45.64),(28,-14.65),(39,-33.9),(35,-3.7),(28,-24)]):
            l=light('Court lantern %d.%d'%(i,j),'POINT',(i*x,y,4.23),(i*x,y,0));l.shadow_soft_size=.45;l.color=(1,.735,.46)
    for j,x in enumerate((-26,-9,9,26)):
        l=light('Evening flood %d'%j,'AREA',(x,-14.84,4.98),(x*.83,2.8,8.48));l.shape='DISK';l.size=9;l.color=(1,.765,.544)
    l=light('Porch apron','AREA',(0,-16,6),(0,-7.8,1.62));l.shape='RECTANGLE';l.size=8;l.size_y=3;l.color=(1,.759,.531)
    s['Weather options']=' · '.join(PRESETS);apply(s,'rain')
def apply(s,key):
    day,hr,ix,power,irr,angle,ev,wet,fall,lit,snow,tint=PRESETS[key]
    s['Weather']=key;s['Sun day and UTC']=(float(day),float(hr));s.view_settings.exposure=ev
    nt=s.world.node_tree.nodes;nt['Radiance'].image=tex(SKIES[ix]+'_hdri.hdr');nt['Background'].inputs[1].default_value=power
    nt['Skylight'].inputs[2].default_value=(*tint,1)
    ob=bpy.data.objects['Solar key'];v=solar(day,hr);ob.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler();ob.data.energy=irr if v.z>0 else 0;ob.data.angle=angle
    ob.data.color=(1,.678,.377) if key=='autumn' else (1,.882,.735)
    for l in bpy.data.lights:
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
