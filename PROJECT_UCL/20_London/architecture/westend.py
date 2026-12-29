"""Gordon Street, east side • Bloomsbury Theatre, Café and black-box Studio.
Replacement insert for the 2026 London assembly. The 19_Campus project stays independent.
"""
from campus_api import ROUTES,excavate
import theatre,medical,recital,gordon_light,pit_play
EXCLUDE={383553353,845163822}
DETAIL=dict(weBurgundy='8d1834',wePoppy='c7283b',weRose='a51a32',weCherry='bd1f32',weRuby='951c2c',
            weCarpet='928880',weBlackBox='282730',weMask='201c23',weWear='504d50',weSlate='3b3c44',
            weWalnut='7e4f3c',weCedar='975a3e',weTeak='b87650',weAlder='bb8c63',weNearBlack='231c20',
            weBronze='6f5744',weBrass='cca467',weMirror='d7d8df',weGlass='4e585c',weCharcoal='26232a',
            wePlaster='ddb6a6',weTiffany='78ffe1',weLetter='fff3ce',wePink='ff6386',weBlue='67baff',
            weRoseGlass='ff7a94',weGlow='ffd798',weDay='fffdfa',weMint='15908d',weUmber='553237',
            weEspresso='43353a',weAsh='625a55',weStone='dad0c1',weTile='bb9a88',weDance='35333a',
            weCream='faf2e7',weGreen='37534d',weRed='d44241',weIndigo='2c2e56',weApricot='e38e69',
            weFog='899caf',weGolden='d59e51',weSill='aca497',weLime='d3cf8b',weOchre='b4512c',
            weRib='afa99d',weAged='8f877a',weSpall='69675d')
DETAIL.update(wePassIvory='e8e1d8',wePassStone='cec2b0',wePassBlack='29292d',wePassPearl='ded4bf',
              wePassAlloy='b7b199',wePassGrey='55595a',wePassLine='efefea',wePassBlue='185379',
              wePassMustard='d7962b',wePassFloor='74777a',wePassTeal='3a6667',wePassDusk='4a5364',
              wePassPine='9b7753',wePassOchre='b49d7c',wePassBuff='b5a58d',wePassUmber='958367',
              wePassBlush='bf9e80',wePassLime='d9cdb7',wePassLeaf='70914e')
PALETTE={**medical.PALETTE,**theatre.PALETTE,**DETAIL,**recital.PALETTE,**gordon_light.PALETTE,**pit_play.PALETTE}
def prepare():
    theatre.build=theatre.views  # Leave established bookmark and route positions in the catalogue.
    for q in [(-22.438,62.975,.346,-18.092,85.084,5.149),
              (-22.73,84.72,-.35,17.64,91.99,6.154),(-14.913,56.45,1.217,13.974,84.915,14.932),
              (-14.724,75.026,14.877,8.491,84.85,22.46),(4.11,73.696,-4.31,21.44,91.104,1.544)]:
        excavate(theatre.O,q)
    for key in ['01 Site / Datum','10 Central Campus / Public realm']:
        excavate(key,(-8.66,69.381,-2.339,4.43,75.465,2.468))
        excavate(key,(4.11,73.696,-4.62,21.44,91.121,1.535))
def omit(group,name,mat,center,size):
    if group!=theatre.O:return False
    return name in ('Curtain wall','Screen','Precast pier','Concrete archivolt','Sports volume') or (center[1]>90.88 and mat=='bronze')
def build():
    import westend_house,westend_lobby,westend_arrival,westend_cafe,westend_studio,westend_passage
    for m in [westend_house,westend_lobby,westend_arrival,westend_cafe,westend_studio]:m.build()
    westend_passage.build()
    # From the end of the public stalls route onto the stage for a curtain call.
    from westend_parts import X,A,H,points,route
    route('Bloomsbury Theatre • six steps to the curtain call',points([
        (6.874,71.696,A),(6.829,72.122,A),(6.698,72.476,A),(6.44,72.62,A),
        (6.022,72.634,A),(5.639,72.626,A),(5.346,72.72,A),(5.156,72.904,A),
        (5.113,73.083,A+.012),(5.117,73.248,A+.1415),(5.117,74.403,H),
        (5.058,74.576,H),(4.834,74.633,H),(4.538,74.644,H),
        (4.077,74.629,H),(3.657,74.581,H),(3.198,74.562,H),
        (2.745,74.523,H),(2.088,74.389,H),(1.228,74.229,H),(-.321,74.193,H),
        (-1.189,74.138,H),(-1.632,73.981,H),(-1.895,73.675,H),(-1.965,73.187,H)]))
def after_geometry():
    # Append the optional pit track after all existing journeys. Keep the
    # long-standing arrival and Euston bookmarks stable in the viewer.
    extra='Bloomsbury Theatre • down into the orchestra pit'
    if extra in ROUTES:ROUTES[extra]=ROUTES.pop(extra)
    from westend_parts import front
    name='TeamUCL Gym • Gordon Street via the Theatre and third-floor reception'
    if name in ROUTES and ROUTES[name][1][1]<95.:
        ROUTES[name]=[[x,y,z+1.63]for x,y,z in front]+ROUTES[name][4:]
def apply_materials():
    import bpy,finishes
    light={'weGlow':5.3,'weLetter':3.18,'weDay':4.79,'wePink':1.31,'weBlue':3.12,'weRoseGlass':.845,'weTiffany':2.877}
    for k,h in DETAIL.items():
        m=bpy.data.materials.get(k)
        if not m or not m.node_tree or m.get('gordon15'):continue
        m['gordon15']=True;n=m.node_tree.nodes;l=m.node_tree.links;bs=n['Principled BSDF']
        cloth=k in ('weBurgundy','wePoppy','weRose','weCherry','weRuby','weCarpet','weMask','weBlackBox')
        timber=k in ('weCedar','weWalnut','weTeak','weAlder','weUmber','weEspresso','wePassPine')
        metal=k in ('weBrass','weBronze','weMirror','weGlass','wePassAlloy')
        if cloth:
            bs.inputs['Sheen Weight'].default_value=.121 if k!='weMask' else .034
            bs.inputs['Sheen Roughness'].default_value=.489
        if k in light:
            bs.inputs['Emission Color'].default_value=finishes.rgb(h)
            bs.inputs['Emission Strength'].default_value=light[k]
            if hasattr(m,'cycles') and hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
            continue
        if metal:
            bs.inputs['Metallic'].default_value=.983 if k=='weMirror' else .719
            bs.inputs['Roughness'].default_value=.066 if k=='weMirror' else .211
            continue
        bs.inputs['Roughness'].default_value=.742 if cloth else .405
        if timber or k in ('weDance','weStone','weCharcoal','weCream','weNearBlack','wePassStone'):
            bs.inputs['Coat Weight'].default_value=.274
        p=n.new('ShaderNodeNewGeometry');p.location=(-1170,413);v=p.outputs['Position']
        if timber:
            scale=n.new('ShaderNodeVectorMath');scale.operation='MULTIPLY';scale.location=(-953,391)
            scale.inputs[1].default_value=(38,39,2.068);l.new(v,scale.inputs[0]);v=scale.outputs[0]
        cladding=k in ('weRib','weAged','weSpall')
        if cladding:
            scale=n.new('ShaderNodeVectorMath');scale.operation='MULTIPLY';scale.location=(-953,391)
            scale.inputs[1].default_value=(15.33,5.21,1.097);l.new(v,scale.inputs[0]);v=scale.outputs[0]
        a=n.new('ShaderNodeTexNoise');a.location=(-742,383)
        a.inputs['Scale'].default_value=3.518 if timber else 256 if cloth else 2.271 if cladding else 86
        a.inputs['Detail'].default_value=3.75;a.inputs['Distortion'].default_value=.227
        l.new(v,a.inputs[0])
        ramp=n.new('ShaderNodeValToRGB');ramp.location=(-479,371)
        for e,f,t in zip(ramp.color_ramp.elements,(.664,1.165) if cladding else (.318,1.55) if timber or k=='weCarpet' else (.68,1.22),(.284,.698)):
            e.position=t;e.color=tuple(min(1,q*f)for q in finishes.rgb(h)[:3])+(1.,)
        l.new(a.outputs[0],ramp.inputs[0]);l.new(ramp.outputs[0],bs.inputs['Base Color'])
        b=n.new('ShaderNodeBump');b.location=(-317,-101)
        b.inputs['Strength'].default_value=.373 if cloth else .203
        b.inputs['Distance'].default_value=.00147 if not timber else .00047
        if cladding:
            grit=n.new('ShaderNodeTexNoise');grit.location=(-708,-127);grit.inputs['Scale'].default_value=188
            grit.inputs['Detail'].default_value=4.17;l.new(p.outputs['Position'],grit.inputs[0])
            l.new(grit.outputs[0],b.inputs['Height']);b.inputs['Distance'].default_value=.004
            bs.inputs['Roughness'].default_value=.716
        else:l.new(a.outputs[0],b.inputs['Height'])
        l.new(b.outputs[0],bs.inputs['Normal'])
    recital.materials()
    gordon_light.materials()
    pit_play.materials()
def animate(s,cam,report):
    recital.lighting(s,report)
    pit_play.confirm(s,report)

