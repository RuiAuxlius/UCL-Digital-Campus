"""London stock, bright red facing brick and glazed-brick entrance finishes.
Mortar and clay use separate bump scales. The density is expressed in metres
in the facade frame so that courses coincide across multiple mesh batches.
"""
from math import sin,cos
COLORS={'mpFacing':'AF573A','mpStock':'AD9370','mpRiser':'948D85','mpCourt':'997864','mpDiamond':'474C54'}
def apply():
    import bpy,finishes
    from maps_math import M
    from maps_parts import P
    for name,col in COLORS.items():
        m=bpy.data.materials.get(name)
        if not m or not m.node_tree:continue
        t=m.node_tree;bs=t.nodes.get('Principled BSDF')
        if not bs or t.nodes.get('MAPS | masonry'):continue
        link=t.links.new
        def node(kind,x,y,label):
            n=t.nodes.new('ShaderNode'+kind);n.location=x,y;n.label=label;n.name=label;return n
        def setv(dst,value):
            if isinstance(value,bpy.types.NodeSocket):link(value,dst)
            else:dst.default_value=value
        def vector(p,f,x,y):
            n=node('VectorMath',x,y,'Scale');n.operation='MULTIPLY'
            setv(n.inputs[0],p);setv(n.inputs[1],f);return n.outputs['Vector']
        def noise(p,scale,x,y,label,detail=4.):
            n=node('TexNoise',x,y,label);setv(n.inputs['Vector'],p)
            n.inputs['Scale'].default_value=scale;n.inputs['Roughness'].default_value=.677;n.inputs['Detail'].default_value=detail
            return n.outputs['Fac']
        def remap(p,values,x,y,label):
            n=node('MapRange',x,y,label)
            for i,v in enumerate((p,)+values):setv(n.inputs[i],v)
            return n.outputs[0]
        def tint(p,z,factor,x,y):
            n=node('MixRGB',x,y,'Firing and exposure');n.blend_type='MULTIPLY'
            for i,v in enumerate((factor,p,z)):setv(n.inputs[i],v)
            return n.outputs[0]
        def bump(value,h,s,x,y,base=None,invert=False):
            n=node('Bump',x,y,'Surface relief');n.invert=invert
            setv(n.inputs['Height'],value);setv(n.inputs['Strength'],s);setv(n.inputs['Distance'],h)
            if base:link(base,n.inputs['Normal'])
            return n.outputs[0]
        base=finishes.rgb(col)
        p=node('NewGeometry',-1900,380,'MAPS | masonry').outputs['Position']
        fine=noise(p,173.,-1211,-816,'Pores')
        grit=noise(p,28.,-1231,-431,'Fine mineral inclusions',3.7)
        skin=bump(fine,.0013,.321,-455,-529)
        if name in ('mpFacing','mpStock','mpCourt'):
            q=P if name=='mpCourt'else M
            dot=node('VectorMath',-1586,706,'Wall tangent');dot.operation='DOT_PRODUCT'
            setv(dot.inputs[0],p);setv(dot.inputs[1],(q.c-q.s,q.s+q.c,.0))
            xyz=node('SeparateXYZ',-1573,572,'Height');setv(xyz.inputs[0],p)
            axes=node('CombineXYZ',-1344,683,'Tangential and vertical axes')
            setv(axes.inputs[0],dot.outputs['Value']);setv(axes.inputs[1],xyz.outputs['Z'])
            brick=node('TexBrick',-1104,702,'London bond')
            brick.offset=.5;brick.offset_frequency=2;brick.squash=1.;brick.squash_frequency=2
            shade={'mpFacing':'8D3F32','mpStock':'806D55','mpCourt':'754F43'}[name]
            mortar='857564' if name!='mpFacing'else 'A88B71'
            for k,v in (('Vector',axes.outputs[0]),('Color1',base),('Color2',finishes.rgb(shade)),('Mortar',finishes.rgb(mortar)),('Scale',1.),('Mortar Size',.0042),('Mortar Smooth',.021),('Bias',.042),('Brick Width',.225),('Row Height',.076)):
                setv(brick.inputs[k],v)
            age=noise(vector(p,(1.941,2.012,.219),-1542,151),1.787,-1296,201,'Vertical runoff',5.4)
            patina=remap(age,(.317,.691,.53,1.216),-816,93,'Runoff tint')
            splash=remap(xyz.outputs['Z'],(.1,2.27,.58,1.),-1044,-231,'Pavement splash')
            substrate=tint(brick.outputs['Color'],patina,.554,-524,531)
            substrate=tint(substrate,splash,1.,-261,473)
            relief=bump(brick.outputs['Fac'],.0087,.629,-97,-449,skin,True)
            bs.inputs['Roughness'].default_value=.791
        else:
            rough=noise(p,2.381,-1177,511,'Wear and abrasion')
            offset=remap(rough,(.17,.831,.719,1.243),-911,454,'Mottling')
            substrate=tint(base,offset,.732,-629,353)
            relief=bump(grit,.0021,.267,-146,-466,skin)
            if name=='mpDiamond':
                bs.inputs['Metallic'].default_value=.427
                bs.inputs['Coat Weight'].default_value=.152
        mottled=remap(grit,(.225,.789,.631,1.261),-831,-416,'Mineral inclusions')
        roughness=remap(fine,(.241,.739,.481,.91) if name!='mpDiamond'else(.255,.775,.232,.416),-801,-812,'Roughness variation')
        setv(bs.inputs['Roughness'],roughness)
        setv(bs.inputs['Normal'],relief)
        setv(bs.inputs['Base Color'],tint(substrate,mottled,.441,35,273))
