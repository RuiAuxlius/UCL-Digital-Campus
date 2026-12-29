"""Coherent travelling waves across three independent meshes. No Python drivers required."""
from math import sin,cos,pi
import bpy
def install(scene):
    cloth=bpy.data.collections['06 Lantern and flag']
    pinned=('University flag','Selvedge','Flag embroidery')
    targets=[o for o in cloth.objects if o.type=='MESH' and o.name.startswith(pinned)]
    assert len(targets)==3,[(o.name,o.type) for o in cloth.objects]
    for o in targets:
        basis=o.shape_key_add(name='Still air',from_mix=False)
        for j,(length,period,amp) in enumerate(((6.66,84,.164),(12.1,48,.054))):
            for q,fn in enumerate((sin,cos)):
                key=o.shape_key_add(name=('Swell' if not j else 'Flutter')+(' • cosine' if q else ' • sine'),from_mix=False)
                key.slider_min=-2.1;key.slider_max=2.1
                for i,v in enumerate(o.data.vertices):
                    x,y,z=v.co;u=max(0,min(1,(-x-.03)/1.95));phi=length*u+.56*(z-25.)
                    p=key.data[i].co;v1=amp*u*fn(phi)
                    p.y+=v1;p.x+=.132*v1*u;p.z+=amp*.30*u*fn(phi-.74)
                for f in range(1,period+2,3):
                    w=2*pi*(f-1)/period;key.value=cos(w)-1 if q==0 else -sin(w)
                    key.keyframe_insert(data_path='value',frame=f,group='WSW breeze')
        action=o.data.shape_keys.animation_data.action
        for layer in action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for c in bag.fcurves:c.modifiers.new('CYCLES')
    scene.frame_set(1)
