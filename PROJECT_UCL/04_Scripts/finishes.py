"""Physical finishes for the quad. Spatial coordinates are in metres.
Individually modelled paving flags share a world-space wetness field.
"""
from pathlib import Path
import bpy
TEX=Path(__file__).resolve().parents[1]/'08_Textures'
PALETTE=dict(stock='89715b',greybrick='a9a69c',teak='745444',stone='c8c0ae',trim='d8d0bf',pale='dfd7c8',soot='877e6f',step='a19884',granite='817e76',mortar='534e45',brick='966a50',redbrick='854432',lodgebrick='574537',iron='252829',black='121214',brass='af8750',lead='575957',copper='658477',bronze='6f5744',slate='45464a',glass='485862',darkglass='253036',glow='665944',door='443125',wood='70523b',sash='ebe7dc',shadow='1a1819',ucl='391256',lilac='9978b3',teal='207f87',inkwhite='f7f5ef',grass='607340',meadow='8c9954',bark='594936',rust='73432e',leaf1='263e1e',leaf2='435d21',leaf3='647a2d',leaf4='7b8b38',leaf5='9d963f',ochre='c6943c',litter='99602d',aggregate='726f66',asphalt='4d4e50',signalRed='d63113',signalGreen='129862',navy='1d2639',band='61635f',sidewalk='908e82',paving='897f6e',steel='8c8d8b',white='efede4',terracotta='a35840',patina='517c73',gold='b29960',water='465159')
PALETTE.update({'paving'+str(i):v for i,v in enumerate(['8a8273','968b7b','9a9483','908c80','a69c88','a39b8d'])})
try:
    import life
    PALETTE.update(life.PALETTE)
except (ImportError,AttributeError):pass
def rgb(v):
    if isinstance(v,(tuple,list)):return tuple(v[:3])+(1,)
    v=v.lstrip('#')
    return tuple((int(v[i:i+2],16)/255)**2.2 for i in [0,2,4])+(1,)
def colour(k):
    if k not in PALETTE:print('CHECK PALETTE',k,flush=True)
    return rgb(PALETTE.get(k,'85776a'))
def tex(file):
    im=bpy.data.images.get(file)
    if not im:im=bpy.data.images.load(str(TEX/file),check_existing=True)
    return im
def material(k):
    if (m:=bpy.data.materials.get(k)):return m
    m=bpy.data.materials.new(k);m.use_nodes=True;m.diffuse_color=c=colour(k)
    nt=m.node_tree;N=nt.nodes;L=nt.links
    bs=N.get('Principled BSDF');bs.location=(960,120);N.get('Material Output').location=(1300,120)
    def node(t,x,y,name=''):
        a=N.new('ShaderNode'+t);a.location=(x,y)
        if name:a.name=name;a.label=name
        return a
    def setv(s,v):
        if isinstance(v,bpy.types.NodeSocket):L.new(v,s)
        else:s.default_value=v
    def param(name,v):
        if name in bs.inputs:setv(bs.inputs[name],v)
    def maths(op,x,y,v,w,name=''):
        a=node('Math',x,y,name);a.operation=op;setv(a.inputs[0],v);setv(a.inputs[1],w);return a.outputs[0]
    def remap(f,lo,hi,v,w,x,y,name=''):
        a=node('MapRange',x,y,name)
        for i,b in enumerate([f,lo,hi,v,w]):setv(a.inputs[i],b)
        return a.outputs[0]
    def mix(f,c1,c2,x,y,op='MIX',name=''):
        a=node('MixRGB',x,y,name);a.blend_type=op
        for i,b in enumerate([f,c1,c2]):setv(a.inputs[i],b)
        return a.outputs[0]
    def scaled(vec,f,x,y):
        a=node('VectorMath',x,y);a.operation='MULTIPLY';setv(a.inputs[0],vec);setv(a.inputs[1],f);return a.outputs[0]
    def noise(vec,scale,detail,x,y,name):
        a=node('TexNoise',x,y,name);setv(a.inputs['Vector'],vec);a.inputs['Scale'].default_value=scale;a.inputs['Detail'].default_value=detail;a.inputs['Roughness'].default_value=.67;return a.outputs['Fac']
    def scan(file,v,x,y,data=False):
        a=node('TexImage',x,y,file.split('_')[-1]);a.projection='BOX';a.projection_blend=.08;a.image=tex(file+'.jpg')
        if data:a.image.colorspace_settings.name='Non-Color'
        setv(a.inputs[0],v);return a.outputs[0]
    def bump(height,strength,dist):
        a=node('Bump',665,-420,'Micro-relief / metres');setv(a.inputs['Strength'],strength);a.inputs['Distance'].default_value=dist;setv(a.inputs['Height'],height);param('Normal',a.outputs[0])
    def knob(name,v,x,y):
        a=node('Value',x,y,name);a.outputs[0].default_value=v;return a.outputs[0]
    stone=k in ('stone','trim','pale','soot','step','granite','mortar')
    brick=k in ('brick','redbrick','lodgebrick','greybrick','stock')
    ground=k.startswith('paving') or k in ['sidewalk','band','asphalt']
    metal=k in ('iron','lead','copper','bronze','steel','brass','gold','patina')
    leaf=k.startswith('leaf')
    param('Base Color',c);param('Roughness',.63)
    if stone or ground or brick or metal or k in ('grass','bark','slate','wood','meadow','rust'):
        geo=node('NewGeometry',-1810,365,'Site coordinates');v=geo.outputs['Position']
        if stone or ground or k=='bark':
            stem='asphalt_02' if k=='asphalt' else 'tree_bark_03' if k=='bark' else 'old_sandstone_02' if ground or k=='step' else 'rough_plaster_03'
            freq=.34 if ground else .51 if k!='bark' else .58
            uv=scaled(v,(freq,freq,freq),-1560,530)
            texel=scan(stem+'_Diffuse',uv,-1320,730)
            relief=scan(stem+'_Displacement',uv,-465,-710,True)
            rough=scan(stem+'_Rough',uv,-820,-1060,True)
            grit=node('RGBToBW',-1000,675);setv(grit.inputs[0],texel)
            mineral=remap(grit.outputs[0],.018,.59,.65,1.22,-811,707,'Mineral patina')
            base=mix(.69,c,mineral,-520,700,'MULTIPLY')
            if stone:
                spl=node('SeparateXYZ',-1560,170);setv(spl.inputs[0],v)
                damp=remap(spl.outputs['Z'],.05,1.55,.41,.0,-1290,102,'Capillary rise')
                drip=scaled(v,(2.25,2.25,.17),-1550,-285)
                streak=noise(drip,1.6,4,-1260,-260,'Vertical wash')
                mark=remap(streak,.283,.594,.26,.0,-970,-186,'Oxide runs')
                age=maths('ADD',-710,94,damp,mark)
                base=mix(age,base,(.165,.148,.114,1),-231,490,'MULTIPLY','Water staining')
                # Open-air masonry darkens more at the base and in sheltered recesses.
                absorbed=maths('MULTIPLY',-272,48,knob('Surface water',.91,-525,-67),remap(spl.outputs['Z'],.1,6.1,.27,.041,-606,172))
                base=mix(absorbed,base,(.59,.633,.659,1),41,404,'MULTIPLY','Wet Portland stone')
                micro=noise(v,76,2,-375,-248,'Pores')
                bump(mix(.44,relief,micro,188,-505),.47,.014 if k=='step' else .009)
                param('Roughness',remap(rough,.06,.91,.39,.78,225,-716))
            elif ground:
                pudd=noise(scaled(v,(.51,.96,.8),-1590,-117),.47,4,-1340,-5,'Hollows • long waves')
                wet=knob('Surface water',.91,-1125,-279)
                mask=remap(pudd,.413,.542,1,.01,-958,93,'Pooled water')
                q=maths('MULTIPLY',-702,129,mask,wet)
                if k=='asphalt':q=maths('MULTIPLY',-502,193,q,.58)
                col=mix(q,base,(.37,.41,.43,1),-208,627,'MULTIPLY','Damp flags')
                base=col
                param('Coat Weight',maths('MULTIPLY',138,-36,q,.99))
                param('Coat Roughness',remap(q,.08,.86,.37,.025,400,15))
                param('Coat IOR',1.333)
                matte=remap(rough,.0,.95,.27,.64,-391,-881)
                param('Roughness',mix(q,matte,(.112,.112,.112,1),330,-244))
                amp=remap(q,.16,.84,.56,.016,-105,-455)
                bump(relief,amp,.024)
            else:
                base=mix(.64,base,texel,-190,265,'MULTIPLY')
                bump(relief,.74,.065)
            param('Base Color',base)
        elif brick:
            # Tangential distance for both orthogonal façades, true courses in Z.
            split=node('SeparateXYZ',-1450,410);setv(split.inputs[0],v)
            combine=node('CombineXYZ',-950,351);setv(combine.inputs[0],maths('ADD',-1190,630,split.outputs[0],split.outputs[1]));setv(combine.inputs[1],split.outputs[2])
            b=node('TexBrick',-585,440,'London bond');setv(b.inputs[0],combine.outputs[0])
            for nm,val in [('Scale',1.),('Mortar Size',.0045),('Mortar Smooth',.008),('Brick Width',.223),('Row Height',.078),('Color1',c),('Color2',tuple(a*.52 for a in c[:3])+(1,)),('Mortar',(.182,.135,.094,1))]:setv(b.inputs[nm],val)
            pat=noise(v,1.5,4,-595,-175,'Firing variance');param('Base Color',mix(.54,b.outputs[0],pat,-38,326,'MULTIPLY'));bump(b.outputs[0],.52,.03)
        else:
            n=noise(v,2.3 if metal else 7,4,-680,360,'Surface change')
            q=remap(n,.25,.77,.48,1.32,-427,411)
            param('Base Color',mix(.83,c,q,15,412,'MULTIPLY'));param('Roughness',remap(n,.26,.77,.31,.69,21,-45))
            if metal:param('Metallic',.74)
            bump(n,.35,.008 if metal else .055)
    elif k in ('glass','darkglass','glow','signalRed','signalGreen'):
        param('Roughness',.113);param('Metallic',.32);param('Coat Weight',.64);param('Coat Roughness',.072)
        param('Emission Color',c if k.startswith('signal') else (1,.52,.21,1))
        param('Emission Strength',knob('Practical intensity',.14 if k=='glow' else .003,315,-120))
    elif leaf:
        param('Roughness',.405);param('Subsurface Weight',.05);param('Subsurface Scale',.0022);param('Coat Weight',.18)
        param('Base Color',mix(knob('Autumn blend',.16,-450,300),c,rgb(['6c4218','ad5f18','c68c28','c8a83c','debb65'][int(k[-1])-1]),-50,325))
    elif k in ['ucl','lilac','inkwhite','teal']:
        param('Roughness',.39);param('Coat Weight',.29);param('Coat Roughness',.21)
    if stone or ground or brick or k in ('slate','grass','meadow'):
        g=next(n for n in N if n.type=='NEW_GEOMETRY')
        n=node('SeparateXYZ',-252,-1390);setv(n.inputs[0],g.outputs['Normal'])
        w=remap(n.outputs[2],.55,.95,0,1,-29,-1300,'Upward cover')
        fac=maths('MULTIPLY',232,-1235,w,knob('Snow depth',0,-38,-1590))
        orig=bs.inputs['Base Color'].links[0].from_socket
        param('Base Color',mix(fac,orig,(.805,.865,.934,1),650,641,'MIX','Winter cap'))
    return m
