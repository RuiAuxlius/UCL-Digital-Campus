"""Ramsay Hall and Ian Baker House. See research/ramsay.md.
All five blocks are parameterised in metres in the Maple Street frame.
"""
from medical import PALETTE as M
from torrington import PALETTE as T
BASE={**M,**T}
EXCLUDE={1527797911,1527797910,238538152,248989218,294886275,294886274,294886284,294886285,42999373,40916736}
WASH=dict(brickTubbs='965436',brickRome='B94C33',stockMaple='896149',stockHouse='8D694E',stockIYMCA='B5734E',
          stockBaker='A48663',stockTruffle='734635',stoneMaple='D6CFB7',stoneRim='E0D8C6',windowDorm='47515A',windowBed='666762',windowTeal='375B67',glowRoom='B19570',glowKitchen='C9B48E')
PALETTE=dict(BASE,**WASH,rhInk='272931',rhBlue='105389',rhGalv='869194',rhDark='3B4347',rhWhite='E0DDD4',rhTeal='2E7676',
   rhSteel='455157',rhMesh='286759',rhCopper='875953',rhTactile='D3A967',rhRoad='4D5357',rhKerb='AAA596',rhGrit='7E7C73',rhYellow='EABD57',
   rhSand='AFADA1',rhTablet='C7C9BE',rhChalk='D1D1C6',rhMoss='67774D',rhLime='B4BB3B',rhBottle='345459',rhDusk='465968',
   rhMist='758790',rhCurd='F5DFB3',rhFrost='E8E2D5',rhCoral='AD564C',rhAmber='D48722',rhOcean='24698C',rhMagenta='B13D6C',rhSky='79BAD7')
# Continuous cut beneath the London Wing dining hall. The outer 19_Campus
# pad is constructed after campus_api.finish, so split the four edges there.
PIT=(20.41,-420.362,31.784,-396.327)
def prepare():
    import sys
    from campus_api import excavate
    x,y,X,Y=PIT
    excavate('01 Site / Datum',(x,y,-4.83,X,Y,.14))
    if 'bloomsbury' not in sys.modules:return
    import bloomsbury as b
    original=b.box
    def with_pit(name,p,d,m,*a,**kw):
        if name=='Outer datum':
            x1,y1,x2,y2=p[0]-d[0]/2,p[1]-d[1]/2,p[0]+d[0]/2,p[1]+d[1]/2
            if x1<x<X<x2 and y1<y<Y<y2:
                for l,r,w,e in ((x1,x,y1,y2),(X,x2,y1,y2),(x,X,y1,y),(x,X,Y,y2)):
                    original(name,((l+r)/2,(w+e)/2,p[2]),(r-l,e-w,d[2]),m,*a,**kw)
                return
        return original(name,p,d,m,*a,**kw)
    b.box=with_pit
def build():
    import ramsay_shell,ramsay_london,ramsay_upper,ramsay_blocks,ramsay_baker,ramsay_street,ramsay_maple
    for part in (ramsay_shell,ramsay_london,ramsay_upper,ramsay_blocks,ramsay_baker,ramsay_street,ramsay_maple):part.build()
def apply_materials():
    import bpy,medical,gower,finishes,torrington
    torrington.apply_materials()
    old=dict(gower.PALETTE)
    try:
        gower.PALETTE.update(WASH);medical.apply_materials()
    finally:
        gower.PALETTE.clear();gower.PALETTE.update(old)
    for k,col in PALETTE.items():
        if not k.startswith('rh'):continue
        m=bpy.data.materials.get(k)
        if not m or not m.node_tree or m.get('rh_finish'):continue
        m['rh_finish']=True
        n=m.node_tree.nodes;l=m.node_tree.links;bs=n.get('Principled BSDF')
        metal=k in ('rhSteel','rhMesh','rhGalv','rhBlue','rhCopper')
        cloth=k in ('rhCoral','rhMist','rhDusk','rhLime','rhBottle','rhOcean','rhMagenta')
        hard=k in ('rhSand','rhKerb','rhRoad','rhGrit','rhTablet','rhChalk')
        bs.inputs['Roughness'].default_value=.296 if metal else .782 if cloth else .428 if hard else .501
        if metal:bs.inputs['Metallic'].default_value=.576
        if cloth:bs.inputs['Sheen Weight'].default_value=.389
        if not(metal or cloth or hard):continue
        p=n.new('ShaderNodeNewGeometry');p.location=(-1083,270)
        noise=n.new('ShaderNodeTexNoise');noise.location=(-894,243)
        noise.inputs['Scale'].default_value=62 if hard else 205;noise.inputs['Detail'].default_value=3.566
        l.new(p.outputs['Position'],noise.inputs[0]);c=finishes.rgb(col)
        ramp=n.new('ShaderNodeValToRGB');ramp.location=(-591,360)
        for e,f,t in zip(ramp.color_ramp.elements,(.429 if hard else .69,1.291),(.241,.719)):
            e.color=tuple(min(1.,q*f)for q in c[:3])+(1.,);e.position=t
        l.new(noise.outputs[0],ramp.inputs[0]);l.new(ramp.outputs[0],bs.inputs['Base Color'])
        b=n.new('ShaderNodeBump');b.location=(-118,-208)
        b.inputs['Strength'].default_value=.39 if hard else .243
        b.inputs['Distance'].default_value=.0036 if hard else .00078
        l.new(noise.outputs[0],b.inputs['Height']);l.new(b.outputs[0],bs.inputs['Normal'])
        if hard:
            broad=n.new('ShaderNodeTexNoise');broad.location=(-915,-142)
            broad.inputs['Scale'].default_value=.691;broad.inputs['Detail'].default_value=6.116
            broad.inputs['Roughness'].default_value=.652
            l.new(p.outputs['Position'],broad.inputs[0])
            wet=n.new('ShaderNodeValToRGB');wet.location=(-670,-168)
            for e,t,f in zip(wet.color_ramp.elements,(.414,.592),(.11,.576)):
                e.position=t;e.color=(f,f,f,1.)
            l.new(broad.outputs[0],wet.inputs[0]);l.new(wet.outputs[0],bs.inputs['Roughness'])
            bs.inputs['Coat Weight'].default_value=.23;l.new(wet.outputs[0],bs.inputs['Coat Roughness'])

