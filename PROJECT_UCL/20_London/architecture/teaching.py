"""Core teaching spaces in the 20_London ensemble. See research/teaching.md."""
import sys
from endsleigh import PALETTE as base,apply_materials as finishes
PALETTE=dict(base,tFelt='424547',tBoard='f5f3ea',tParchment='d9c696',tSoft='aea088',tChalk='f4efe0',tForest='22372c',tInk='172829',tWire='494a49',tKey='5c5338',tRose='b05546',tCivic='354572',tDeep='26394a',tMist='c5cdcb',tTeal='008a96',tLime='c0d43d',tGilt='cca556',tSage='6b885b',tAqua='559899',tSpeckle='70554a',tPlum='65384c',tSun='e0a751',tFired='e9b584',tLightClay='ecbb8c',tClay='dfad81',tTerra='785540',tPane='56737a',tCurtain='94a6a3',tTint='688987')
EXCLUDE={27703112}
WEST=('teaching_chadwick','teaching_geography')
def ranges():
    import importlib
    return [importlib.import_module(k)for k in WEST]
def prepare():
    from teaching_west import entrances_without_streets
    import teaching_huxley
    teaching_huxley.prepare()
    for b in ranges():b.C.ready()
    if 'streets' not in sys.modules:entrances_without_streets([(m.C.gx,m.C.sy)for m in ranges()])
    if 'unionlife'in sys.modules:
        import unionlife,north_hotel
        north_hotel.MATH_OPEN=True
        unionlife.MATH_A=True
def omit(group,name,mat,center,size):
    if group=='10 Central Campus / Andrew Huxley Building':
        import teaching_huxley
        return teaching_huxley.omit(group,name,mat,center,size)
    if group.startswith('05 Gower / '):return any(b.C.remove(group,name,mat,center,size)for b in ranges())
    return False
def apply_materials():
    finishes()
    import bpy,finishes as f
    for k in set(PALETTE)-set(base):
        m=bpy.data.materials.get(k)
        if not m or not m.node_tree:continue
        nt=m.node_tree
        p=nt.nodes.get('Principled BSDF')
        if p is None or nt.nodes.get('Education • position'):continue
        def node(t,x,y,l):
            a=nt.nodes.new('ShaderNode'+t);a.location=x,y;a.name=l;a.label=l;return a
        if k in ('tPane','tCurtain','tTint'):
            p.inputs['Metallic'].default_value=.48
            p.inputs['Roughness'].default_value=.086
            p.inputs['Coat Weight'].default_value=.712
            p.inputs['Coat Roughness'].default_value=.078
            continue
        metal=k in ('tWire','tGilt')
        paint=k in ('tForest','tBoard','tMist','tInk','tTeal')
        wool=k in ('tSoft','tRose','tKey','tSage','tPlum','tSpeckle','tFelt')
        c=f.rgb(PALETTE[k])
        link=nt.links.new
        v=node('NewGeometry',-975,117,'Education • position')
        q=node('TexNoise',-754,111,'Paint and weave');q.inputs['Scale'].default_value=271. if wool else 77.
        q.inputs['Detail'].default_value=4.5;q.inputs['Roughness'].default_value=.664
        link(v.outputs['Position'],q.inputs['Vector'])
        ramp=node('ValToRGB',-504,132,'Dye')
        for e,u,r in zip(ramp.color_ramp.elements,(.269,.72),((.606,1.196)if wool else (.811,1.056))):
            e.position=u;e.color=tuple(x*r for x in c[:3])+(1.,)
        link(q.outputs['Fac'],ramp.inputs[0]);link(ramp.outputs[0],p.inputs['Base Color'])
        b=node('Bump',-422,-162,'Fabric')
        b.inputs['Distance'].default_value=.00096 if wool else .00018
        b.inputs['Strength'].default_value=.348 if wool else .173
        link(q.outputs['Fac'],b.inputs['Height']);link(b.outputs[0],p.inputs['Normal'])
        p.inputs['Metallic'].default_value=.9 if metal else .0
        p.inputs['Roughness'].default_value=.283 if metal or paint else .775 if wool else .486
        if wool:p.inputs['Sheen Weight'].default_value=.159
        if paint:p.inputs['Coat Weight'].default_value=.201
def build(west=True):
    from teaching_parts import prototypes
    prototypes()
    if west:
        for b in ranges():b.build()
        import teaching_huxley
        teaching_huxley.build()
    if 'unionlife'in sys.modules:
        import north_hotel
        if north_hotel.MATH_OPEN and north_hotel.UNION_OPEN:
            import teaching_math
            teaching_math.build()
