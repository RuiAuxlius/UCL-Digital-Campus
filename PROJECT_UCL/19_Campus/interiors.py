"""Blender PBR finishes for the indoor studies. Geometry position is metric."""
import bpy,finishes
PALETTE=dict(oakLight='CEAA75',oakMid='A47045',oakDark='62402A',clearPane='B7DFE1',opalGlow='F7FBFF',opalWarm='FFE4B5',wallIvory='E9E1D3',plasterWhite='F4F1EB',concreteFine='B7B3AA',terrazzo='B8B6AE',carpetGrey='686C6F',carpetBlue='45546B',fabricTeal='126A70',fabricRed='B13227',screenBlue='87B8D3',boardGreen='254741',brushedMetal='B7B8BD')
def material(k):
    if k in bpy.data.materials:return bpy.data.materials[k]
    mat=finishes.material(k)
    if k not in PALETTE:return mat
    N=mat.node_tree.nodes;L=mat.node_tree.links;bs=N.get('Principled BSDF');out=N.get('Material Output')
    c=finishes.rgb(PALETTE[k])
    def node(typ,name,x,y):
        a=N.new('ShaderNode'+typ);a.name=name;a.label=name;a.location=x,y;return a
    if k=='clearPane':
        # Thin glazing. Set a small Fresnel reflection while passing most shadow and diffuse rays.
        t=node('BsdfTransparent','Clear glass · transmitted',335,-40);t.inputs[0].default_value=(.968,.983,.981,1)
        f=node('Fresnel','Coating',327,235);f.inputs[0].default_value=1.46
        b=node('MixShader','Surface reflection',1125,171);bs.inputs['Metallic'].default_value=.88;bs.inputs['Roughness'].default_value=.068
        atten=node('Math','Laminated glass • two-sided',761,261);atten.operation='MULTIPLY';atten.inputs[1].default_value=.16
        L.new(f.outputs[0],atten.inputs[0]);L.new(atten.outputs[0],b.inputs[0]);L.new(t.outputs[0],b.inputs[1]);L.new(bs.outputs[0],b.inputs[2]);L.new(b.outputs[0],out.inputs[0])
        mat.diffuse_color=(.48,.72,.78,.12)
    elif k in ['opalGlow','opalWarm','screenBlue','wDaylight']:
        bs.inputs['Emission Color'].default_value=c;bs.inputs['Emission Strength'].default_value={'opalGlow':5.15,'opalWarm':4.55,'screenBlue':.64,'wDaylight':1.32}[k]
        bs.inputs['Roughness'].default_value=.28
        # Area sources integrated separately, avoiding using thousands of tiny mesh lights in MIS.
        if hasattr(mat,'cycles') and hasattr(mat.cycles,'emission_sampling'):mat.cycles.emission_sampling='NONE'
    else:
        oak=k.startswith('oak');textile=k.startswith(('carpet','fabric'));metal=k=='brushedMetal'
        world=node('NewGeometry','World coordinates / m',-825,287)
        freq=node('VectorMath','Longitudinal grain' if oak else 'Texture frequency',-565,305);freq.operation='MULTIPLY'
        freq.inputs[1].default_value=(1.65,24,18) if oak else (8,8,146) if metal else (1,1,1)
        L.new(world.outputs['Position'],freq.inputs[0]);noise=node('TexNoise','Fibre' if oak else 'Surface grain',-294,305)
        noise.inputs['Scale'].default_value=2.8 if oak or metal else 200 if textile or k=='terrazzo' else 17
        noise.inputs['Roughness'].default_value=.61;noise.inputs['Detail'].default_value=3.5
        L.new(freq.outputs[0],noise.inputs[0]);mult=node('ValToRGB','Finish variation',-5,344)
        degree=.38 if oak else .31 if textile or k=='terrazzo' else .09 if k in ('wallIvory','plasterWhite') else .15
        for q,pos,scale in zip(mult.color_ramp.elements,(.22,.79),(1-degree,1+degree)):
            q.position=pos;q.color=tuple(v*scale for v in c[:3])+(1,)
        L.new(noise.outputs['Fac'],mult.inputs[0]);L.new(mult.outputs[0],bs.inputs['Base Color'])
        bump=node('Bump','Microstructure',437,-180);bump.inputs['Strength'].default_value=.39 if textile else .22;bump.inputs['Distance'].default_value=.0006 if oak or metal else .0018
        L.new(noise.outputs['Fac'],bump.inputs['Height']);L.new(bump.outputs[0],bs.inputs['Normal'])
        bs.inputs['Roughness'].default_value=.36 if oak else .25 if metal else .42 if k=='terrazzo' else .91 if textile else .69
        if oak:bs.inputs['Coat Weight'].default_value=.26
        if metal:bs.inputs['Metallic'].default_value=.87
        if textile:bs.inputs['Sheen Weight'].default_value=.25
    return mat
PALETTE.update(carpetArchive='813E36',carpetArchive2='853F39',carpetArchive3='7D3B36',carpetArchive4='833B35',hubSlateCarpet='56555A')
PALETTE.update(wDaylight='dae7ee')
