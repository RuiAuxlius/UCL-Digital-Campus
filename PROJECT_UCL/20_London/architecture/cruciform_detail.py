"""A closer look at Alfred and Paul Waterhouse's former hospital.
With the legacy builders in memory these routines replace only the elements
being reworked. No file in an earlier release is edited. See research/cruciform.md.
"""
from medical import PALETTE as BASE
import cruciform_waterhouse_mats as WH
from cruciform_hub import PALETTE as HUB
from campus_api import excavate
from math import pi
import geo
WASH=dict(brickPearl='AC543B',brickWine='853C2B',stockGower='985040',stockGlaze='9D4932',stoneIvory='D8CAA9',windowEast='475765',windowSmoke='525F69',windowCharcoal='535356',glowEast='B99463')
STUDY=dict(cuGranite='B99079',cuSilt='80584C',cuMarl='94604A',cuBole='A85534',cuCookie='B06347',cuOchre='BC7352',cuRusset='9C5034',
 cuIvory='DDC8A8',cuGold='B9956C',cuSilver='AFB1A6',cuQuarry='463C3A',cuJade='2C5B5D',cuDenim='213A4D',cuInk='212632',
 cuGlaze='F0E5C8',cuBrown='7E422D',cuHoney='C9AA80',cuGreen='798E53',cuPistachio='A7BC47',cuCarpet='414647',cuCork='755E53',
 cuBlack='373332',cuSnow='DFDCD3',cuTile='3B3937',cuSeam='6A655B',cuCoral='C14639',cuMist='B4BAB6',cuForest='26505D',
 cuBlue='18647E',cuLime='C3C945',cuTeal='318699',cuWarm='E0D2AF',cuRoof='474F59',cuSlate='56626D',cuGreige='A19C8F',
 cuScarlet='AA383D',cuLine='D4A870',cuEga='8DA49B',cuVerde='77A598',cuDove='C4D7CE')
PALETTE={**BASE,**HUB,**WASH,**STUDY,**WH.PALETTE}
EXCLUDE={863409196,863409202,27432119,37982218}
G=.468;F=-2.46;C=.267;I=4.019
def omit(group,name,mat,center,size):
    if group.startswith('06 West street / Elizabeth Garrett Anderson'):return True
    if not group.startswith('06 Cruciform / '):return False
    if group.startswith('06 Cruciform / Diagonal ward'):
        x,y,z=center
        # The old short segment 118 sits under the octagonal lantern.
        # Its two hidden dormers protruded through the new slate laps.
        if ((-3.83<x<-3.70 or -.63<x<-.49) and -110.81<y<-109.61
                and 20.90<z<23.42 and name in ('Dormer cheeks','Terracotta courses','UCH | attic')):
            return True
        if name in ('Basement court buildings','Terrace parapet') and y>-97:return True
        if name=='UCH | ward' or name=='UCH | ward lit':
            if y>-98.34 and -30.7<x<25.67 and z>1:return True
            if -114.11<y<-102.533 and -5.512<x<4.39 and 2.<z<4.:return True
    return False
def prepare():
    import cruciform as old,cruciform_hub as hub
    import cruciform_waterhouse
    cruciform_waterhouse.refit(old)
    old.lodge=lambda *_:None
    old.stair=lambda *_:None
    hub.entrance=lambda:None
    hub.theatre=lambda:None
    hub.G=G;hub.F=F;hub.C=C
    # Both halls rise into the tall undercroft. Suppress only the overlapping
    # strips of suspended raft rather than lifting the rest of the library.
    prev=hub.b
    def rooms(n,p,d,*args,**opts):
        if n=='Inner edge':return
        if n=='Suspended rafts':
            a,b=p[0]-d[0]/2,p[0]+d[0]/2
            e,h=p[1]-d[1]/2,p[1]+d[1]/2
            rects=[(a,e,b,h)]
            for x,y,X,Y in ((-35.853,-134.778,-17.759,-102.627),(-34.36,-148.21,-7.007,-123.36)):
                pieces=[]
                for a,b,c,d1 in rects:
                    if a>=X or c<=x or d1<=y or b>=Y:pieces.append((a,b,c,d1));continue
                    pieces.extend(((a,b,min(x,c),d1),(max(a,X),b,c,d1),(max(a,x),b,min(c,X),min(y,d1)),(max(a,x),max(Y,b),min(c,X),d1)))
                rects=pieces
            for a,b,c,d1 in rects:
                if c-a>.014 and d1-b>.014:prev(n,((a+c)/2,(b+d1)/2,p[2]),(c-a,d1-b,d[2]),*args,**opts)
            return
        if n=='Glazed roof shoe':p=(*p[:2],p[2]-.079)
        if n=='Frameless roof':p=(*p[:2],p[2]-.079)
        prev(n,p,d,*args,**opts)
    hub.b=rooms
    oldplan=hub.plan
    def openlink(points,*args,**kw):
        if points[-2:]==[(985,1068),(1112,1068)]:
            oldplan(points[:-1]+[(1026,1068)],*args,**kw)
            oldplan([(1070,1068),(1112,1068)],*args,**kw)
            return
        if points[:2]==[(733,940),(601,1059)]:
            oldplan([(544,1113)]+points[2:],*args,**kw)
            return
        if points[:2]==[(342,1302),(497,1179)]:
            oldplan(points[:3]+[(488,1094)],*args,**kw)
            oldplan([(513,1061)]+points[3:],*args,**kw)
            return

        oldplan(points,*args,**kw)
    hub.plan=openlink
    # Ground-floor stair landing and the basement theatres are different
    # height zones. Keep the X-plan at ground level.
    for key in ('Diagonal ward','Stair lantern'):
        for bounds in [(-5.87,-114.3,-.376,4.591,-101.46,5.447),(-35.097,-133.136,-1.542,-17.682,-103.044,2.655),(-34.172,-148.03,-1.546,-6.675,-123.334,2.391)]:
            excavate('06 Cruciform / '+key,bounds)
    excavate('01 Site / Datum',(-27.8,-86.535,-4.55,23.14,-83.13,.517))
def build():
    import cruciform_lodge,cruciform_tiles,cruciform_seminar,cruciform_wards,cruciform_halls,cruciform_study,cruciform_ega
    for m in (cruciform_lodge,cruciform_tiles,cruciform_seminar,cruciform_wards,cruciform_halls,cruciform_study,cruciform_ega):m.build()
    import cruciform_waterhouse
    cruciform_waterhouse.build()
def apply_materials():
    WH.apply_materials()
    import bpy,finishes,gower,medical
    saved=dict(gower.PALETTE)
    try:
        gower.PALETTE.update(WASH);medical.apply_materials()
    finally:
        gower.PALETTE.clear();gower.PALETTE.update(saved)
    for k,h in STUDY.items():
        m=bpy.data.materials.get(k)
        if not m or not m.node_tree or m.get('cru'):continue
        m['cru']=True;n=m.node_tree.nodes;l=m.node_tree.links;bs=n['Principled BSDF']
        cloth=k in ('cuBlue','cuGreen','cuPistachio','cuCarpet','cuScarlet','cuCork')
        hard=k in ('cuGlaze','cuBrown','cuHoney','cuGranite','cuSilt','cuSeam','cuTile','cuSnow','cuEga')
        fine=k in ('cuGranite','cuSilt','cuSeam','cuTile','cuSnow','cuCork')
        mosaic=k in ('cuTile','cuSnow')
        bs.inputs['Roughness'].default_value=.739 if cloth else .228 if hard else .522
        if cloth:bs.inputs['Sheen Weight'].default_value=.34
        if hard:bs.inputs['Coat Weight'].default_value=.27
        p=n.new('ShaderNodeNewGeometry');p.location=(-1143,413)
        a=n.new('ShaderNodeTexNoise');a.location=(-917,259)
        a.inputs['Scale'].default_value=197 if cloth else 179 if fine else 48 if hard else 14
        a.inputs['Detail'].default_value=3.47
        l.new(p.outputs['Position'],a.inputs[0])
        ramp=n.new('ShaderNodeValToRGB');ramp.location=(-638,353)
        for e,f,t in zip(ramp.color_ramp.elements,(.284,1.583) if fine else (.683,1.179),(.334,.654)):
            e.position=t;e.color=tuple(min(1,q*f)for q in finishes.rgb(h)[:3])+(1.,)
        l.new(a.outputs[0],ramp.inputs[0]);color=ramp.outputs[0];rel=a.outputs[0]
        if k in ('cuCookie','cuBole','cuGranite','cuMarl','cuRusset','cuOchre','cuRoof','cuSlate'):
            stretch=n.new('ShaderNodeVectorMath');stretch.operation='MULTIPLY';stretch.location=(-917,774)
            stretch.inputs[1].default_value=(35,33,3.3);l.new(p.outputs['Position'],stretch.inputs[0])
            tide=n.new('ShaderNodeTexNoise');tide.location=(-631,794)
            tide.inputs['Scale'].default_value=.897;tide.inputs['Detail'].default_value=5.04;tide.inputs['Distortion'].default_value=.283
            l.new(stretch.outputs[0],tide.inputs[0])
            dye=n.new('ShaderNodeValToRGB');dye.location=(-441,791)
            for e,g,t in zip(dye.color_ramp.elements,(.281,1.12),(.281,.465)):
                e.position=t;e.color=(g,g*.981,g*.958,1.)
            l.new(tide.outputs['Fac'],dye.inputs['Fac'])
            mix=n.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.location=(-176,554)
            mix.inputs[0].default_value=.807;l.new(color,mix.inputs[1]);l.new(dye.outputs[0],mix.inputs[2])
            color=mix.outputs[0]
        if mosaic:
            tile=n.new('ShaderNodeTexBrick');tile.location=(-332,431)
            l.new(p.outputs['Position'],tile.inputs['Vector'])
            tile.offset=0.
            for t,v in [('Scale',1.),('Brick Width',.0168),('Row Height',.0168),('Mortar Size',.00087),('Mortar Smooth',.00039),('Color1',finishes.rgb(h)),('Mortar',finishes.rgb('726958'))]:tile.inputs[t].default_value=v
            l.new(color,tile.inputs['Color2']);color=tile.outputs[0];rel=tile.outputs[1]
        b=n.new('ShaderNodeBump');b.location=(5,-168)
        b.inputs['Strength'].default_value=.396 if fine else .249
        b.inputs['Distance'].default_value=.00191 if fine else .00062 if cloth else .00347
        b.invert=mosaic;l.new(rel,b.inputs['Height']);l.new(b.outputs[0],bs.inputs['Normal']);l.new(color,bs.inputs['Base Color'])
