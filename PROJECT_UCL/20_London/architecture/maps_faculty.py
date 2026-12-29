"""Additional teaching rooms of the Faculty of Mathematical and Physical Sciences.
The activation hooks touch only the earlier area modules in this same interpreter.
Build after north, unionlife and teaching. See research/maps_faculty.md.
"""
EXCLUDE=set()
PALETTE=dict(mpOxford='25385b',mpPlush='1f2f50',mpDusk='2e3e61',mpAzure='2f6888',mpCorn='eeb839',mpIvory='ece8dc',mpHague='1d4650',mpCharcoal='252b34',mpWhite='f1f3f5',mpRail='8797a0',mpHazel='895133',mpHoney='ce9960',mpBeech='c8a07b',mpSmoke='7a7268',mpFelt='4e5055',mpLine='afb0ab',mpDisplay='aedbe8',mpOff='d1cdb8',mpWave='6df6cd',mpGlow='f6f3de',mpSeat='a6b083',mpParchment='dfdac8',mpMystery='244552',mpDuck='518f94',mpBlack='111b2d',mpGold='ca9154',mpTerracotta='b46048',mpBottle='3b615c',mpCeramic='dacfba',mpNight='152538',mpSlate='527781',mpBell='ce6343',mpRusset='843a2f',mpGrey='79828b',mpCt='96c6bc',mpIce='e8f2f9')
from maps_surface import COLORS
PALETTE.update(COLORS)
def prepare():
    import maps_massey as hall
    hall.prepare()
    import importlib
    for name in ADDITIONS:importlib.import_module(name).prepare()
ADDITIONS=('maps_physics','maps_math')
def build():
    import maps_massey as hall
    hall.build()
    import importlib
    for name in ADDITIONS:importlib.import_module(name).build()
def apply_materials():
    import bpy,finishes,maps_surface
    maps_surface.apply()
    woods={'mpBeech','mpHoney','mpHazel','mpGold'}
    fabric={'mpFelt','mpPlush','mpDusk','mpSeat','mpTerracotta','mpDuck'}
    bright={'mpWave':2.63,'mpDisplay':.88,'mpGlow':3.255,'mpIce':1.062}
    for k,v in PALETTE.items():
        m=bpy.data.materials.get(k)
        if not m or not m.node_tree:continue
        t=m.node_tree;bs=t.nodes.get('Principled BSDF')
        if not bs or t.nodes.get('MAPS | grain scale'):continue
        col=finishes.rgb(v)
        if k in bright:
            bs.inputs['Emission Color'].default_value=col
            bs.inputs['Emission Strength'].default_value=bright[k]
            bs.inputs['Roughness'].default_value=.38
            continue
        if k in woods|fabric|{'mpIvory','mpSmoke','mpCharcoal','mpOxford','mpCeramic','mpWhite','mpRail','mpHague'}:
            def node(kind,x,y,n):
                ob=t.nodes.new('ShaderNode'+kind);ob.location=x,y;ob.name=n;ob.label=n;return ob
            link=t.links.new
            c=node('TexCoord',-1063,181,'MAPS | surface')
            a=node('VectorMath',-854,181,'MAPS | grain scale');a.operation='MULTIPLY'
            a.inputs[1].default_value=(.164,1.72,.987) if k in woods else (1.,1.,1.)
            link(c.outputs['Object'],a.inputs[0])
            b=node('TexNoise',-642,163,'Subtle variation')
            link(a.outputs[0],b.inputs['Vector'])
            b.inputs['Scale'].default_value=25.194 if k in woods else 13.27
            b.inputs['Detail'].default_value=5.561
            b.inputs['Roughness'].default_value=.667
            b.inputs['Distortion'].default_value=.722 if k in woods else .018
            tone=node('ValToRGB',-393,207,'Face tint')
            varied=.4 if k in woods else .174 if k in fabric else .084
            for q,x,mul in zip(tone.color_ramp.elements,(.214,.792),(1.-varied,1.+varied)):
                q.position=x;q.color=(*(min(1.,h*mul)for h in col[:3]),1.)
            link(b.outputs[0],tone.inputs[0]);link(tone.outputs[0],bs.inputs['Base Color'])
            l=node('TexNoise',-641,-243,'Tooth')
            link(a.outputs[0],l.inputs['Vector'])
            l.inputs['Scale'].default_value=187.1 if k in fabric else 129.
            l.inputs['Detail'].default_value=3.5
            bump=node('Bump',-393,-221,'Grain')
            bump.inputs['Distance'].default_value=.00168 if k in woods else .00086
            bump.inputs['Strength'].default_value=.25
            link(l.outputs[0],bump.inputs['Height']);link(bump.outputs[0],bs.inputs['Normal'])
            bs.inputs['Roughness'].default_value=.362 if k in woods else .79 if k in fabric else .531
            if k in fabric:
                bs.inputs['Sheen Weight'].default_value=.25;bs.inputs['Sheen Roughness'].default_value=.571
            if k in woods|{'mpOxford','mpCeramic'}:
                bs.inputs['Coat Weight'].default_value=.143;bs.inputs['Coat Roughness'].default_value=.348
            if k=='mpRail':
                bs.inputs['Metallic'].default_value=.77;bs.inputs['Roughness'].default_value=.375
