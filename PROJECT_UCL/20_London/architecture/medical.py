"""South Quadrangle, the covered way to Malet Place and Foster Court.
Evidence and limits in research/medical.md. Register after 'engineering'.
"""
from engineering import PALETTE as ENG
EXCLUDE={27703147,27703173,40205769,849005558,848060317,875290551,224890376}
REPLACE={'10 Central Campus / '+s for s in ('Medical Sciences Building','Malet passage','MRC Building')}
REPLACE.update('09 Bloomsbury / '+s for s in ('Foster Court','Medawar Building','Henry Morley Building'))
WASH=dict(stockArlesey='C6AC80',stockFins='AC885D',stockLemon='B49C79',stockCream='BEAB85',stoneChalk='D8D1BF',stoneWindow='C1B9A9',stockBlue='474452',stockRust='805132',stoneClay='A99C8B',stockCreamBlack='837359')
PALETTE=dict(ENG,**WASH,msLagoon='284557',msRose='A53161',msMoss='7C7F67',msRim='F1E2C5',msGarden='93A72C',msLime='CDDC3C',msGrey='7D807F',msLinen='C4CDCE',msPale='D9EDF0',msBottle='335654',msCard='37404B',msBrick='CB8542',msBrown='342B2A',msMarine='306088',msJade='7B9CA1',msLeaf='647A45')
def omit(group,name,mat,center,size):
    if group in REPLACE:return True
    if group=='10 Central Campus / Malet Place • pavement' and center[1]>-5.:return True
    if group=='04 Quadrangle / South Wing' and center[0]>66.19 and -18.19<center[1]<-2.518 and center[2]<3.172 and size[1]<7.64:return True
    return False
def prepare():
    from campus_api import excavate
    excavate('04 Quadrangle / South Wing',(57.202,-18.033,-.116,67.847,-2.802,3.351))
    for pre in ('01 Site / Datum','10 Central Campus / Public realm'):
        excavate(pre,(85.118,-8.548,-1.,114.452,-4.632,.104))
def build():
    import geo,medical_portal,medical_inside,medical_halls,medical_quad,medical_cafe,medical_foster,medical_edge
    geo.TEXT[:]=[v for v in geo.TEXT if v[1] not in REPLACE]
    for m in (medical_portal,medical_inside,medical_halls,medical_quad,medical_cafe,medical_foster,medical_edge):m.build()
def apply_materials():
    # Re-use the metric weathered stock brick node graph with fresh colourways.
    import bpy,finishes,gower,engineering
    saved=dict(gower.PALETTE)
    try:
        gower.PALETTE.update(WASH)
        engineering.apply_materials()
    finally:
        gower.PALETTE.clear();gower.PALETTE.update(saved)
    for k,h in PALETTE.items():
        if k in ENG or k in WASH:continue
        m=bpy.data.materials.get(k)
        if not m or not m.node_tree or m.get('ms_finish'):continue
        m['ms_finish']=True;n=m.node_tree.nodes;l=m.node_tree.links;bs=n['Principled BSDF']
        fabric=k in ('msLagoon','msRose','msBottle');stone=k in ('msMoss','msRim')
        bs.inputs['Roughness'].default_value=.68 if fabric else .482
        if fabric:bs.inputs['Sheen Weight'].default_value=.294
        if not fabric and not stone:continue
        p=n.new('ShaderNodeNewGeometry');p.location=(-1106,92)
        v=p.outputs['Position']
        if stone:
            sep=n.new('ShaderNodeSeparateXYZ');sep.location=(-914,390);l.new(v,sep.inputs[0])
            add=n.new('ShaderNodeMath');add.operation='ADD';add.location=(-724,404)
            for i in range(2):l.new(sep.outputs[i],add.inputs[i])
            comb=n.new('ShaderNodeCombineXYZ');comb.location=(-529,375)
            l.new(add.outputs[0],comb.inputs[0]);l.new(sep.outputs[2],comb.inputs[1])
            a=n.new('ShaderNodeTexBrick');a.location=(-314,395);a.offset=0.;l.new(comb.outputs[0],a.inputs['Vector'])
            for attr,vv in [('Scale',1.),('Brick Width',.0175),('Row Height',.0175),('Mortar Size',.00066),('Mortar Smooth',.00031),('Color1',finishes.rgb(h)),('Color2',finishes.rgb('D8C8AC' if k=='msRim' else '5F5949')),('Mortar',finishes.rgb('B3A793'))]:
                a.inputs[attr].default_value=vv
            tint=a.outputs[0];rel=a.outputs[1]
        else:
            a=n.new('ShaderNodeTexNoise');a.location=(-821,-47);a.inputs['Scale'].default_value=207;l.new(v,a.inputs[0])
            r=n.new('ShaderNodeValToRGB');r.location=(-524,33);l.new(a.outputs[0],r.inputs[0])
            for e,f,z in zip(r.color_ramp.elements,(.63,1.22),(.252,.754)):
                e.position=z;e.color=tuple(t*f for t in finishes.rgb(h)[:3])+(1,)
            tint=r.outputs[0];rel=a.outputs[0]
        b=n.new('ShaderNodeBump');b.location=(203,-166);b.inputs['Strength'].default_value=.37;b.inputs['Distance'].default_value=.00155 if stone else .00087;b.invert=stone
        l.new(rel,b.inputs['Height']);l.new(b.outputs[0],bs.inputs['Normal']);l.new(tint,bs.inputs['Base Color'])
