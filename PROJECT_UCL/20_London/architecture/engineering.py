"""UCL Engineering and the south end of the Gower Street university frontage.
See research/eng_sources.md. Legacy Gower frontage included the complete Roberts west wing.
"""
from gower import PALETTE as GOWER
EXCLUDE={27702997,27702973,802236338,802236339,27703019}
REPLACE={'10 Central Campus / '+s for s in ('Anatomy Building','Darwin Building','Roberts Building','Engineering Front Building','Malet Place Engineering Building')}
PALETTE=dict(GOWER,aluminiumPewter='788692',aluminiumNight='24323D',metallicBlue='376784',
    clayA='C48B5B',clayB='D39A65',clayC='C09060',clayD='DFA66D',clayE='BC8453',
    engMustard='F2AB20',engSunset='E26930',engSlate='373E4A',engLime='A7B65F',engSlateBlue='425C70',
    fabricRoyal='293982',fabricBluebell='6C87AA',fabricMidnight='2B3868',fabricSmoke='556B83',
    carpetWarm='4F4C49',carpetOlive='59604F',fabricPear='9AAE60',fabricDenim='374B7B',engBirch='BC916B',engLake='1B6771',engSand='DFD0AC',terrazzoAmber='816143',
    opalFlax='FFDB91',engAzure='245696',engPeach='FFBA8C',engCyan='8AB5C8',engSun='F7C341',
    engRubber='23252B',engVinyl='C3B69B')
def omit(group,name,mat,center,size):
    if group=='06 West street / Rockefeller • University Street':
        # Preserve the 008 solid and the 010 museum, replacing only the upper decoration.
        return name=='UCH | Grant' or center[2]>5.479 and name not in ('Edwardian hospital range','Stone parapet','Medical school flat roof')
    return group in REPLACE
def prepare():
    from campus_api import excavate
    # Stay within the Darwin footprint. This leaves the public pavements, rear approach
    # and all pre-existing traversable interiors untouched.
    for key in ('01 Site / Datum','10 Central Campus / Public realm'):
        excavate(key,(144.122,-65.106,-7.021,175.993,-52.681,.617))
def build():
    import geo, eng_room, eng_front, eng_making, eng_gower, eng_darwin, eng_rockefeller
    geo.TEXT[:]=[v for v in geo.TEXT if v[1] not in REPLACE]
    eng_front.build()
    eng_room.build()
    eng_making.build()
    eng_gower.build()
    eng_darwin.build()
    eng_rockefeller.build()
    from campus_api import route
    route('Malet Place • Engineering to the Science Library',[(225.678,-13.462,1.658),(225.635,-10.218,1.646),(224.857,-8.58,1.63),(222.58,-7.463,1.631),(208.526,-7.469,1.631),(194.267,-7.309,1.631),(185.525,-7.152,1.631),(178.541,-7.119,1.63),(169.463,-7.471,1.639),(166.762,-7.472,1.631),(164.587,-8.762,1.628)])
def apply_materials():
    import bpy,finishes,gower
    gower.apply_materials()
    for k,v in PALETTE.items():
        if k in GOWER:continue
        mat=bpy.data.materials.get(k)
        if not mat or not mat.use_nodes or mat.get('eng_finish'):continue
        mat['eng_finish']=True
        N=mat.node_tree.nodes;L=mat.node_tree.links
        bs=N['Principled BSDF']
        colour=finishes.rgb(v)
        metal=k.startswith(('aluminium','metallic'))
        clay=k.startswith('clay')
        cloth=k.startswith(('fabric','carpet'))
        polish=k=='terrazzoAmber'
        if k.startswith('opal'):
            bs.inputs['Emission Strength'].default_value=1.88
            bs.inputs['Emission Color'].default_value=colour
            mat.cycles.emission_sampling='NONE'
            continue
        if not(metal or cloth or clay or polish):
            bs.inputs['Roughness'].default_value=.43
            continue
        geo=N.new('ShaderNodeNewGeometry');geo.location=(-980,35)
        g=N.new('ShaderNodeTexNoise');g.location=(-756,130)
        g.inputs['Scale'].default_value=147 if cloth else 82 if polish else 39 if clay else 184
        g.inputs['Detail'].default_value=2.95
        L.new(geo.outputs['Position'],g.inputs['Vector'])
        t=N.new('ShaderNodeValToRGB');t.location=(-475,242)
        for q,f,x in zip(t.color_ramp.elements,(.19,.76),(.61 if not metal else .72,1.12)):
            q.position=f;q.color=tuple(c*x for c in colour[:3])+(1.,)
        L.new(g.outputs['Fac'],t.inputs[0]);L.new(t.outputs[0],bs.inputs['Base Color'])
        b=N.new('ShaderNodeBump');b.location=(115,-297)
        b.inputs['Strength'].default_value=.21 if not metal else .11
        b.inputs['Distance'].default_value=.0012 if cloth else .0034 if clay else .00063
        L.new(g.outputs['Fac'],b.inputs['Height']);L.new(b.outputs[0],bs.inputs['Normal'])
        bs.inputs['Roughness'].default_value=.22 if polish else .34 if metal else .79 if cloth else .558
        if metal:bs.inputs['Metallic'].default_value=.682
        if cloth:bs.inputs['Sheen Weight'].default_value=.29
