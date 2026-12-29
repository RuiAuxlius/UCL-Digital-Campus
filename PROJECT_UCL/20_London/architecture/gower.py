"""Gower Street at Torrington Place. See 20_London/research/gower.md."""
from gower_shared import *
from campus_api import camera,route,area
EXCLUDE={90261098,48161698,131667333,*range(42112140,42112150),42112151,42112152,42155126,42155127,42155128,865465679,865465680}
PALETTE=dict(
    brickDoll='B85336',brickBaked='904431',stockCoal='524942',stockSoot='716254',stockHearth='735F4D',stockAsh='66584C',stockFitz='9C8170',brickHall='955E45',gRoyal='2064B0',gOxford='062243',gFern='2A4C46',gCarnation='DA4676',gHeather='B799C7',gBlueGlaze='33588B',stockGold='977D5C',stockUmber='876857',
    stoneDoll='BAB09E',stoneStreak='948578',stoneDamp='7E7268',stoneLime='DED3B9',
    windowAmber='746657',windowGrey='47535F',glowLibrary='AB865C',glowCurtain='A89A78',
    copperDoll='639386',ironInk='161B21',metalOld='726653',oakCoffee='573622',oakEspresso='38251F',oakBoardA='996843',oakBoardB='875C3F',oakBoardC='AB764D',oakBoardD='8C6143',
    gCanvas='EBE0CA',gIvory='D7C8A8',gApple='849348',gIndigo='263454',gRose='C67872',gSky='6F9BA5',
    gDelft='245769',gSun='ECAD37',gWine='792941',gScarlet='B6432B',gBottle='2A584A',gBlack='211F22',
    gBiscuit='C88D59',gApricot='DF8355',gPeacock='34888A',gEnamel='C8D1C7',gDusk='576475',
    gFascia='101523',gSpine='E3C7A7',gCoir='705C43',gCanvasGreen='344D41',gLibrary='78483A')
def omit(group,name,mat,center,size):
    return group in ('10 Central Campus / Waterstones','09 Bloomsbury / Gordon terrace 48161698','09 Bloomsbury / Gordon terrace 131667333')
def build():
    import gower_bookshop,gower_houses
    geo.TEXT[:]=[v for v in geo.TEXT if v[1]!="10 Central Campus / Waterstones"]
    gower_bookshop.build()
    gower_houses.build()

def apply_materials():
    """Metric bond and chipped edges follow the complete terrace, across shared assets.
    Use world-space sampling for the masonry and local texture for print/fabric.
    """
    import bpy,finishes
    for key,col in PALETTE.items():
        m=bpy.data.materials.get(key)
        if not m or not m.node_tree or m.get('gower_finish'):continue
        m['gower_finish']=True
        nodes=m.node_tree.nodes;links=m.node_tree.links
        bs=nodes['Principled BSDF']
        c=finishes.rgb(col)
        def node(kind,label,x,y):
            t=nodes.new('ShaderNode'+kind);t.location=(x,y);t.label=t.name=label;return t
        def setv(a,v):
            if isinstance(v,bpy.types.NodeSocket):links.new(v,a)
            else:a.default_value=v
        def vec(op,a,b,x,y,title):
            t=node('VectorMath',title,x,y);t.operation=op;setv(t.inputs[0],a);setv(t.inputs[1],b);return t.outputs[0]
        def noise(v,f,x,y,n):
            t=node('TexNoise',n,x,y);setv(t.inputs['Vector'],v);t.inputs['Scale'].default_value=f;t.inputs['Detail'].default_value=3.5;t.inputs['Roughness'].default_value=.694;return t.outputs[0]
        def fmap(a,b,d,e,f,x,y,title):
            t=node('MapRange',title,x,y)
            for k,v in enumerate((a,b,d,e,f)):setv(t.inputs[k],v)
            return t.outputs[0]
        def multiply(a,b,k,x,y,title):
            t=node('MixRGB',title,x,y);t.blend_type='MULTIPLY'
            for i,v in enumerate((k,a,b)):setv(t.inputs[i],v)
            return t.outputs[0]
        def bump(v,amount,distance):
            n=node('Bump','Finish relief',716,-447);setv(n.inputs['Height'],v)
            n.inputs['Strength'].default_value=amount;n.inputs['Distance'].default_value=distance
            setv(bs.inputs['Normal'],n.outputs[0])
        if key.startswith(('window','glow')):
            bs.inputs['Metallic'].default_value=.43
            bs.inputs['Roughness'].default_value=.132
            bs.inputs['Coat Weight'].default_value=.66;bs.inputs['Coat Roughness'].default_value=.092
            if key.startswith('glow'):
                bs.inputs['Emission Color'].default_value=c
                bs.inputs['Emission Strength'].default_value=.48
            continue
        if key.startswith(('g','oak','metal','iron','copper')):
            if key.startswith('g') and key!='gCoir':
                bs.inputs['Roughness'].default_value=.48
                bs.inputs['Coat Weight'].default_value=.164
                continue
            v=node('NewGeometry','Surface coordinates',-1115,-119).outputs['Position']
            if key.startswith('oak'):v=vec('MULTIPLY',v,(.33,4.177,1.73),-897,-81,'Quarter sawn')
            n=noise(v,8.31 if key!='gCoir' else 116,-654,-105,'Grain')
            metal=key.startswith(('iron','copper','metal'))
            light=fmap(n,.29,.72,.432,1.24,-412,81,'Old varnish' if not metal else 'Patina')
            setv(bs.inputs['Base Color'],multiply(c,light,.747,-177,186,'Tone'))
            setv(bs.inputs['Roughness'],fmap(n,.27,.71,.304,.642,-67,-252,'Lustre'))
            bs.inputs['Metallic'].default_value=.572 if metal else 0
            bump(n,.296,.002 if metal else .0016)
            continue
        geo=node('NewGeometry','Position in metres',-2028,222)
        v=geo.outputs['Position']
        xyz=node('SeparateXYZ','Elevation',-1808,540);setv(xyz.inputs[0],v)
        age=noise(vec('MULTIPLY',v,(1.75,1.75,.228),-1700,-113,'Vertical wash'),1.7,-1423,-173,'Rain streaks')
        wash=fmap(age,.295,.619,.389,1.076,-1162,-99,'Carbon deposits')
        micro=noise(v,126,-988,-593,'Aggregate')
        damp=fmap(xyz.outputs[2],.017,1.18,.389,1.,-866,-342,'Porous base')
        aged=multiply(wash,damp,.814,-553,-108,'Stains')
        brick=key.startswith(('stock','brick'))
        if brick:
            axis=node('Math','Horizontal axis',-1522,641);axis.operation='ADD'
            setv(axis.inputs[0],xyz.outputs[0]);setv(axis.inputs[1],xyz.outputs[1])
            uv=node('CombineXYZ','Brick coursing',-1303,661)
            setv(uv.inputs[0],axis.outputs[0]);setv(uv.inputs[1],xyz.outputs[2])
            tile=node('TexBrick','Flemish bond',-979,766)
            tile.offset=.5;tile.offset_frequency=2
            for k,a in [('Vector',uv.outputs[0]),('Scale',1.),('Mortar Size',.004),('Mortar Smooth',.0025),('Brick Width',.218),('Row Height',.074),('Color1',tuple(i*.526 for i in c[:3])+(1,)),('Color2',tuple(i*1.16 for i in c[:3])+(1,)),('Mortar',(.22,.192,.158,1))]:
                setv(tile.inputs[k],a)
            tone=tile.outputs[0]
            height=node('Math','Joint relief',-259,-619);height.operation='SUBTRACT'
            setv(height.inputs[0],micro);setv(height.inputs[1],tile.outputs[1])
            bump(height.outputs[0],.49,.0063)
        else:
            mineral=noise(v,5.73,-968,697,'Freestone')
            dust=fmap(mineral,.326,.702,.419,1.125,-617,612,'Firing')
            tone=multiply(c,dust,.698,-281,615,'Mineral colour')
            bump(micro,.458,.0042)
        base=multiply(tone,aged,.781,27,380,'London weathering')
        wet=node('Value','Surface water',-276,-758);wet.outputs[0].default_value=.91
        setv(bs.inputs['Roughness'],fmap(wet.outputs[0],0,1,.815,.597,243,-238,'Moisture'))
        up=node('SeparateXYZ','Snow direction',-179,-1054);setv(up.inputs[0],geo.outputs['Normal'])
        cap=fmap(up.outputs[2],.52,.927,0,1,19,-1027,'Upward faces')
        snow=node('Value','Snow depth',-152,-1273);snow.outputs[0].default_value=0
        mix=node('Math','Snow coverage',294,-947);mix.operation='MULTIPLY'
        setv(mix.inputs[0],snow.outputs[0]);setv(mix.inputs[1],cap)
        top=node('MixRGB','Winter cover',675,477)
        setv(top.inputs[0],mix.outputs[0]);setv(top.inputs[1],base);setv(top.inputs[2],(.82,.86,.912,1))
        setv(bs.inputs['Base Color'],top.outputs[0])
