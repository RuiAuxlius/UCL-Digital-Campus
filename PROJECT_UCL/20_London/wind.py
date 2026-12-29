"""Coherent travelling waves across three independent meshes. No Python drivers required."""
from math import sin,cos,pi
import bpy
def install(scene):
    import numpy as np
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
                # Same displacements as 008. Commit the whole array as one property update.
                xyz=np.empty(len(o.data.vertices)*3,dtype='f')
                o.data.vertices.foreach_get('co',xyz)
                x,y,z=xyz.reshape(-1,3).T
                u=np.clip((-x-.03)/1.95,0.,1.)
                phi=length*u+.56*(z-25.)
                dy=amp*u*(np.sin(phi) if q==0 else np.cos(phi))
                y+=dy;x+=.132*dy*u;z+=amp*.30*u*(np.sin(phi-.74) if q==0 else np.cos(phi-.74))
                key.data.foreach_set('co',xyz)
                for f in range(1,period+2,3):
                    w=2*pi*(f-1)/period;key.value=cos(w)-1 if q==0 else -sin(w)
                    key.keyframe_insert(data_path='value',frame=f,group='WSW breeze')
        action=o.data.shape_keys.animation_data.action
        for layer in action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for c in bag.fcurves:c.modifiers.new('CYCLES')
    scene.frame_set(1)
