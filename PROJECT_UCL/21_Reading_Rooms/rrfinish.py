"""Physical finishes are generated at full model scale. No external images, UVs or add-ons."""
from math import pow

# roughness, metal amount, mottling amount, detail frequency/m, bump amplitude/m
LIB={
 'wood':(.38,0,.144,2.7,.00029),
 'plaster':(.775,0,.035,42,.00067),
 'paint':(.46,0,.023,66,.00023),
 'carpet':(.85,0,.18,92,.00164),
 'fabric':(.705,0,.096,255,.00061),
 'metal':(.305,.91,.075,126,.000058),
 'ceramic':(.23,0,.014,50,.000085),
 'glass':(.046,0,0,0,0),
 'frost':(.306,0,0,0,0),
 'window':(.063,0,0,0,0),
 'light':(.29,0,0,0,0),
 'screen':(.245,0,0,0,0),
 'paper':(.81,0,.064,104,.00026),
 'rubber':(.71,0,.042,115,.00029),
 'plastic':(.365,0,.021,130,.00006),
 'stone':(.54,0,.21,12.4,.0013),
 'tile':(.317,0,.05,14,.00011),
}


def linear(h):
    if isinstance(h,(list,tuple)):return tuple(h[:3])+(1.,)
    col=bytes.fromhex(h.strip('#'))
    if len(col)!=3:raise ValueError(h)
    return tuple(pow((k/255.+.055)/1.055,2.4) if k>10 else k/3294.6 for k in col)+(1.,)


def make_resolver(module):
    import bpy
    store={}
    def pick(key):
        if key in store:return store[key]
        spec=getattr(module,'STYLE',{}).get(key,'paint')
        if isinstance(spec,str):kind,override=spec,None
        else:kind,override=spec
        rough,met,amt,hz,relief=LIB[kind]
        emit=kind in ('light','screen','window')
        if override is not None and not emit:rough=override
        col=linear(module.PALETTE[key])
        m=store[key]=bpy.data.materials.new(key)
        m.diffuse_color=col
        m.roughness=rough;m.metallic=met
        m['Construction']=kind
        m.use_nodes=True
        nn=m.node_tree.nodes;ln=m.node_tree.links.new
        def node(typ,label,x,y):
            t=nn.new('ShaderNode'+typ);t.label=label;t.location=(x,y)
            return t
        bs=next(n for n in nn if n.type=='BSDF_PRINCIPLED')
        bs.location=(140,220)
        io=bs.inputs
        io['Base Color'].default_value=col
        io['Roughness'].default_value=rough
        io['Metallic'].default_value=met
        out=next(n for n in nn if n.type=='OUTPUT_MATERIAL')
        out.location=(670,260)
        if kind in ('glass','frost'):
            io['Transmission Weight'].default_value=1.
            io['IOR'].default_value=1.475
            # Thin architectural panes have a clear light path as well as a reflection.
            tr=node('BsdfTransparent','Visible straight through',95,540)
            tr.inputs[0].default_value=tuple(.923+.077*v for v in col[:3])+(1.,)
            blend=node('MixShader','Glass and air',419,344)
            blend.inputs[0].default_value=.34 if kind=='glass' else .8
            ln(tr.outputs[0],blend.inputs[1]);ln(bs.outputs[0],blend.inputs[2])
            ln(blend.outputs[0],out.inputs['Surface'])
        if kind in ('fabric','carpet','paper'):
            io['Sheen Weight'].default_value=.19 if kind!='paper' else .046
        if kind in ('wood','ceramic','tile'):
            io['Coat Weight'].default_value=.21 if kind=='ceramic' else .085
            io['Coat Roughness'].default_value=rough*.83
        if emit:
            io['Emission Color'].default_value=col
            io['Emission Strength'].default_value=override if override is not None else {'light':3.8,'screen':.63,'window':1.55}[kind]
        if hz>0:
            tex=node('TexCoord','Object metres',-1200,45)
            coordinate=tex.outputs['Object']
            if kind=='wood':
                mul=node('VectorMath','Long grain',-969,134)
                mul.operation='MULTIPLY'
                mul.inputs[1].default_value=(1.,14.,19.)
                ln(coordinate,mul.inputs[0]);coordinate=mul.outputs[0]
            noise=node('TexNoise','Finish variation',-741,210)
            noise.inputs['Scale'].default_value=hz
            noise.inputs['Detail'].default_value=4.75 if kind in ('stone','wood','carpet')else 1.98
            noise.inputs['Roughness'].default_value=.66
            if kind=='wood':noise.inputs['Distortion'].default_value=.63
            ln(coordinate,noise.inputs['Vector'])
            ramp=node('ValToRGB','Tone range',-417,300)
            for slot,f,pos in zip(ramp.color_ramp.elements,[1.-amt,1.+amt],[.25,.75]):
                slot.position=pos
                slot.color=tuple(min(1.,v*f) for v in col[:3])+(1.,)
            ln(noise.outputs['Fac'],ramp.inputs[0]);ln(ramp.outputs[0],io['Base Color'])
            bump=node('Bump','Microrelief',-176,-197)
            bump.inputs['Strength'].default_value=.23
            bump.inputs['Distance'].default_value=relief
            ln(noise.outputs['Fac'],bump.inputs['Height']);ln(bump.outputs['Normal'],io['Normal'])
        if hasattr(module,'finish'):module.finish(key,m)
        return m
    return pick

