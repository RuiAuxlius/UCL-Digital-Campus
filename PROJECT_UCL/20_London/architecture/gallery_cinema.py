"""Two interiors selected for After the Shower #10 and #11, in metres.
Install only with gallery.prepare(). The legacy standalone studies are
unchanged. Source notes and interpretation limits are kept with the geometry
in gallery_lantern, gallery_joinery, gallery_eastwall and gallery_barrel.
The photographic gates here are static review cameras. Motion, roll and
focus animation are authored upstream in reel.py. No automatic walk changes.

本次采用 UCL Press 2024 年照片 38、39 和 Burwell 的画廊上下对景，
同 2007 年仰视图和较早的阅览室长轴照片交叉比对。直接可辨的是八面内鼓、
三道红底花饰、浅色封闭内顶、拱窗分格，以及阅览室的钟、拱龛、
深色八边花心与六边形格顶、长桌和双行开槽盖板。内鼓与楼板沿用工程标高。
连续花带按照片中相邻两大花心之间四等分复原。穹顶曲率、具体型线、
壁龛进深、挂钟刻度、饰面和侧桌灯位为建模估计。旧版的画作和塑像
依然是概略几何。静帧 2020–2022、2030–2032 分别对应片段首、中、尾。
在 20_London 执行下行可检查镜头和新增几何，无需打开 Blender。
  ../../.venv/bin/python -B architecture/gallery_audit.py --log logs/Rain19.json
"""
import campus_api as cap

PALETTE=dict(
    gcStucco='e1d3c0',gcPutty='e9decc',gcPearl='f6eddf',gcMarl='cfc1b2',
    gcTorus='b9ac9a',gcRim='98897c',gcSlot='5c5147',gcCarmine='781c24',gcSoffit='c6bba8',
    gcMesh='977b59',gcGilt='c29453',gcInk='302823',gcBrass='b69059',gcSteel='c7c4be',
    gcMirror='e5e4dd',gcSky='eaf4ff',gcBlack='241e23',gcTask='ffdc9a',gcBaize='395643',
    gcWriting='8c684e')
# The two rooms are finished differently. Use a cool white in the reading
# room, with a little warm reflected colour at the springing of each arch.
COOL=dict(gcStucco='e1dce0',gcPutty='dfdbd8',gcPearl='efeae8',gcMarl='c6bbb6',
          gcTorus='b3a59d',gcRim='90837d',gcSlot='574d4b')

def install(active):
    if 'flaxman' in active:
        import gallery_lantern as lantern,gallery_flaxman as inner
        inner.high=lantern.high
        inner.dome=lantern.dome
    if 'law' in active:
        import gallery_law as law,gallery_barrel as barrel,gallery_eastwall as wall
        import gallery_joinery as fittings
        law.ceiling=barrel.ceiling
        law.ends=wall.ends
        if not getattr(law.arcade,'film_detail',False):
            old_arcade=law.arcade
            old_study=law.study
            def arcade():
                old_arcade()
                fittings.aisle()
            def study():
                old_study()
                fittings.desks()
                fittings.recess_lamps()
            arcade.film_detail=True
            law.arcade=arcade
            law.study=study

def views(active):
    if 'flaxman' not in active and 'law' not in active:return
    # A small local study can run with just the architecture directory in
    # sys.path. The pure lens function has no dependency on Blender.
    import sys
    from pathlib import Path
    root=str(Path(__file__).resolve().parents[1])
    sys.path.insert(0,root)
    try:
        import reel
    finally:
        sys.path.remove(root)
    for part,first,shot in (('flaxman',2020,10),('law',2030,11)):
        if part not in active:continue
        title=reel.EDL[shot-1]['title']
        for k,mark in enumerate(('In','Mid','Out')):
            p,q,mm,shift,focus,stop,roll=reel.lens(shot,.5*k)
            cap.camera(first+k,title+' • '+mark+'  [40 × 17]',
                       tuple(map(float,p)),tuple(map(float,q)),float(mm))
            meta=cap.CAMERAS[first+k]
            meta.update(ratio=40/17,focus=float(focus),aperture=float(stop),
                        roll=float(roll),shift=float(shift))
    if 'flaxman' in active:
        cap.camera(2023,'Flaxman • inner dome  [1 × 1]',(0,15.4999,9.767),(0,15.5,18.372),14.747)
        cap.CAMERAS[2023].update(ratio=1.)
        cap.camera(2024,'Flaxman • reflected arches',(.386,13.414,8.249),(2.639,19.908,12.589),26.786)
        cap.camera(2025,'Flaxman • the small order',(1.724,16.28,12.872),(2.361,21.06,14.094),47.556)
        cap.camera(2026,'Flaxman • carmine and gesso',(.271,14.703,14.392),(-1.65,16.424,18.718),38.815)
    if 'law' in active:
        cap.camera(2033,'Donaldson • the clock end',(-.018,43.219,8.398),(0,54.088,11.017),32.496)
        cap.camera(2034,'Donaldson • oak and brass',(-1.571,50.348,8.442),(-.127,54.384,10.486),41.054)
        cap.camera(2035,'Donaldson • pierced grilles',(3.828,37.643,8.125),(.516,36.73,7.747),46.966)
        cap.camera(2036,'Donaldson • gold above the arcade',(1.127,36.616,8.768),(-4.721,38.358,11.362),34.729)
        cap.camera(2037,'Donaldson • coffered barrel',(.104,39.761,9.187),(0,42.803,15.754),20.016)
        cap.camera(2038,'Donaldson • by the windows',(-8.329,31.672,8.098),(-9.991,32.718,7.679),38.247)

def desktop(p,b,node,link,rgb):
    # Plate 38 shows a darker, rubbed, mottled surface inside a lighter rim.
    # Neither a specific species of timber nor the real scratches are known.
    def texture(label,xy,scale,freq,detail,rough):
        x,y=xy
        q=node('VectorMath',x,y,'Along the desk')
        q.operation='MULTIPLY'
        q.inputs[1].default_value=scale
        link(p,q.inputs[0])
        n=node('TexNoise',x+173,y,label)
        n.inputs['Scale'].default_value=freq
        n.inputs['Detail'].default_value=detail
        n.inputs['Roughness'].default_value=rough
        link(q.outputs[0],n.inputs[0])
        return n.outputs['Fac']
    worn=texture('Patina',(-832,419),(.947,1.571,1.021),4.92,5.04,.713)
    grain=texture('Surface wear',(-832,-41),(.514,15.89,9.37),6.091,3.683,.614)
    dye=node('ValToRGB',-344,441,'Ochre and umber')
    elems=dye.color_ramp.elements
    elems.new(.431);elems.new(.577)
    for e,t,key in zip(elems,(.271,.431,.577,.746),('5a4236','79553d','926e51','aa8c69')):
        e.position=t
        e.color=rgb(key)
    link(worn,dye.inputs[0])
    wear=node('ValToRGB',-357,83,'Burnish')
    for e,x,val in zip(wear.color_ramp.elements,(.303,.693),(.693,1.202)):
        e.position=x;e.color=(val,val,val,1.)
    link(grain,wear.inputs[0])
    mix=node('MixRGB',104,421,'Surface colour')
    mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.686
    link(dye.outputs['Color'],mix.inputs[1])
    link(wear.outputs['Color'],mix.inputs[2])
    link(mix.outputs[0],b.inputs['Base Color'])
    level=node('MapRange',121,142,'Patch polish')
    for i,v in enumerate((.246,.768,.562,.361),1):level.inputs[i].default_value=v
    link(worn,level.inputs[0]);link(level.outputs[0],b.inputs['Roughness'])
    bump=node('Bump',462,-134,'Fine grain')
    bump.inputs['Strength'].default_value=.19
    bump.inputs['Distance'].default_value=.000239
    link(grain,bump.inputs['Height']);link(bump.outputs['Normal'],b.inputs['Normal'])
    b.inputs['Coat Weight'].default_value=.113
    b.inputs['Coat Roughness'].default_value=.381

def finishes():
    """Small variations in the substrate. Do not modify the gl* library."""
    import bpy,finishes as paint
    for key,h in PALETTE.items():
        m=bpy.data.materials.get(key)
        if not m or not m.node_tree or m.get('Wilkins detail'):continue
        nt=m.node_tree
        b=nt.nodes.get('Principled BSDF')
        if not b:continue
        m['Wilkins detail']=True
        col=paint.rgb(h)
        b.inputs['Base Color'].default_value=col
        if key in ('gcSky','gcTask'):
            b.inputs['Emission Color'].default_value=col
            b.inputs['Emission Strength'].default_value=1.685 if key=='gcSky' else 2.75
            b.inputs['Roughness'].default_value=.263
            if hasattr(m,'cycles') and hasattr(m.cycles,'emission_sampling'):
                m.cycles.emission_sampling='NONE'
            continue
        if key=='gcMirror':
            b.inputs['Metallic'].default_value=.955
            b.inputs['Roughness'].default_value=.057
            b.inputs['Coat Weight'].default_value=.22
            b.inputs['Coat Roughness'].default_value=.064
            continue
        link=nt.links.new
        def node(kind,x,y,name):
            a=nt.nodes.new('ShaderNode'+kind);a.location=x,y
            a.name=a.label=name
            return a
        p=node('NewGeometry',-1071,291,'Architectural position • m').outputs['Position']
        if key=='gcWriting':
            desktop(p,b,node,link,paint.rgb)
            continue
        polished=key in ('gcGilt','gcMesh','gcBrass','gcInk','gcSteel')
        pigment=key in ('gcCarmine','gcBlack','gcBaize')
        scale=97. if pigment else 91. if polished else 4.216 if key=='gcSoffit' else 32.
        noise=node('TexNoise',-668,395,'Surface granulation')
        noise.inputs['Scale'].default_value=scale
        noise.inputs['Detail'].default_value=3.812
        noise.inputs['Roughness'].default_value=.681
        link(p,noise.inputs['Vector'])
        tint=node('ValToRGB',-371,393,'Faint mottling')
        for t,loc,level in zip(tint.color_ramp.elements,(.217,.794),
                        (.638,1.203)if polished else (.81,1.164)if pigment else(.906,1.038)):
            t.position=loc;t.color=(level,level,level,1)
        link(noise.outputs['Fac'],tint.inputs[0])
        mix=node('MixRGB',231,316,'Paint binder')
        mix.blend_type='MULTIPLY'
        mix.inputs[0].default_value=1.
        mix.inputs[1].default_value=col
        if key in COOL:
            coord=node('SeparateXYZ',-727,24,'Room')
            link(p,coord.inputs[0])
            fun=node('Math',-486,15,'East lining')
            fun.operation='GREATER_THAN';fun.inputs[1].default_value=24.
            link(coord.outputs['Y'],fun.inputs[0])
            alt=node('MixRGB',-121,27,'Gallery and Library')
            alt.inputs[1].default_value=col
            alt.inputs[2].default_value=paint.rgb(COOL[key])
            link(fun.outputs[0],alt.inputs[0])
            link(alt.outputs[0],mix.inputs[1])
        link(tint.outputs['Color'],mix.inputs[2])
        link(mix.outputs[0],b.inputs['Base Color'])
        bump=node('Bump',401,-145,'Contact grain')
        bump.inputs['Distance'].default_value=.000149 if polished else .000243
        bump.inputs['Strength'].default_value=.217 if pigment else .151
        link(noise.outputs['Fac'],bump.inputs['Height'])
        link(bump.outputs['Normal'],b.inputs['Normal'])
        b.inputs['Roughness'].default_value=.566 if pigment else .71
        if key=='gcPearl':
            b.inputs['Subsurface Weight'].default_value=.054
            b.inputs['Subsurface Scale'].default_value=.0016
        if polished:
            b.inputs['Metallic'].default_value=.82 if key!='gcInk'else .629
            b.inputs['Roughness'].default_value=.273 if key!='gcMesh'else .408
            b.inputs['Coat Weight'].default_value=.21
            b.inputs['Coat Roughness'].default_value=.207
