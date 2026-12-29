"""Mullard House and the last block of Torrington Place. See research/torrington.md."""
from engineering import PALETTE as ENG
EXCLUDE={48161697,1392117018,40916730,*range(748992327,748992341),42112133,42112132,42112131,1050322259,749898376,40860364,748992326,40770461,41854690,41854689,-11859924,40770463,40770457}
PALETTE=dict(ENG,verdeAntique='263936',tpIvory='E3DBC9',tpStone='C8BAA3',tpGlass='779094',tpFilter='65707C',
    tpHaze='99ADBC',tpSilver='B7BDBD',tpBark='433933',tpFog='9A9A8E',tpGold='CCA377',tpCedar='B28459',tpWheat='DCB580',
    tpPearl='9A9D9D',tpIvoryStone='C8C5B8',tpGrille='383632',tpCarbon='242329',tpGranite='655F62',tpSmoke='696466',tpGrit='5B5756',tpBrass='956B40',
    tpPetrol='1F4957',tpOchre='E5AD46',tpCoral='C85845',tpGreen='73914D',tpAzure='65ABB9',tpRed='982336',
    tpPavement='B7AAA1',tpAsphalt='47494A',tpKerb='9F9B90',tpCast='667E65',tpMark='D4CDB8',tpYellow='DCBA5D',
    tpBeige='A29C91',tpCoal='3E424D',tpSky='79869A',tpTextile='393F56',tpMartini='7B8662',tpIce='B0B6B6',
    tpPurple='542E6E',tpByzantium='832146',tpWine='72213A',tpForest='184134',tpSage='568478',tpIndigo='1A2E47',tpUmber='46322A')
# The new B17 shell is wholly within these two axis-aligned cuts. Neither reaches a public pavement.
CUT=(212.141,-234.613,226.871,-211.632)
def prepare():
    from campus_api import excavate
    import sys
    x,y,X,Y=CUT
    excavate('01 Site / Datum',(x,y,-4.3,X,Y,.1))
    if 'bloomsbury' not in sys.modules:return
    # 019 builds its separate cover after the legacy dispatcher has closed.
    # Retain the datum around the void, instead of carving a site-wide basement.
    import bloomsbury as b
    old=b.box
    def box(n,c,d,m,*a,**kw):
        if n=='Paved city' and c[0]-d[0]/2<x<X<c[0]+d[0]/2 and c[1]-d[1]/2<y<Y<c[1]+d[1]/2:
            l,r,v,z=c[0]-d[0]/2,c[0]+d[0]/2,c[1]-d[1]/2,c[1]+d[1]/2
            for i,j,I,J in ((l,v,x,z),(X,v,r,z),(x,v,X,y),(x,Y,X,z)):
                old(n,((i+I)/2,(j+J)/2,c[2]),(I-i,J-j,d[2]),m,*a,**kw)
            return
        return old(n,c,d,m,*a,**kw)
    b.box=box
    cover=b.road
    def road(w):
        if w.get('name')=='Torrington Place' and max(q[1] for q in w['xy'])<=-171.1:return False
        if w.get('name')=='Chenies Mews' and min(p[0] for p in w['xy'])>=111:return False
        if w.get('name')=='Huntley Street' and min(p[0] for p in w['xy'])>34 and max(p[0] for p in w['xy'])<311:return False
        return cover(w)
    b.road=road
def build():
    import torrington_house,torrington_lobby,torrington_theatre,torrington_west,torrington_huntley,torrington_street,torrington_chenies
    for m in (torrington_house,torrington_lobby,torrington_theatre,torrington_west,torrington_huntley,torrington_street,torrington_chenies):m.build()
def apply_materials():
    import bpy,finishes,engineering
    engineering.apply_materials()
    for k,h in PALETTE.items():
        if k in ENG:continue
        m=bpy.data.materials.get(k)
        if not m or not m.node_tree or m.get('tp_finish'):continue
        m['tp_finish']=True
        nt=m.node_tree;bs=nt.nodes['Principled BSDF']
        c=finishes.rgb(h)
        def node(what,n,x,y):
            a=nt.nodes.new('ShaderNode'+what);a.label=a.name=n;a.location=(x,y);return a
        def wire(a,b,i=0):nt.links.new(a,b.inputs[i])
        def var(f):return tuple(min(1.,v*f) for v in c[:3])+(1.,)
        def noise(v,scale,f,x,y):
            n=node('TexNoise',f,x,y);wire(v,n,'Vector')
            n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=3.45;n.inputs['Roughness'].default_value=.665
            return n
        def colour(v,f,pts,x,y):
            a=node('ValToRGB',f,x,y);wire(v,a)
            r=a.color_ramp
            for i,(p,col) in enumerate(pts):
                e=r.elements[i] if i<2 else r.elements.new(p);e.position=p;e.color=col
            return a.outputs[0]
        def bump(v,rough,d):
            b=node('Bump','Surface relief',260,-333);wire(v,b,'Height')
            b.inputs['Strength'].default_value=rough;b.inputs['Distance'].default_value=d
            wire(b.outputs[0],bs,'Normal')
        if k in ('tpHaze','tpGlass','tpFilter','tpCast'):
            bs.inputs['Metallic'].default_value=.44;bs.inputs['Coat Weight'].default_value=.58
            bs.inputs['Roughness'].default_value=.157 if k!='tpCast' else .297
            continue
        stone=k in ('tpAsphalt','tpPavement','tpKerb','tpGranite','tpIvoryStone','tpStone','tpMark')
        wood=k in ('tpCedar','tpWheat','tpGold','tpBark','tpUmber')
        textile=k in ('tpGranite','tpSmoke','tpGrit','tpSky','tpTextile','tpCoal','tpMartini','tpIce','tpBeige')
        metal=k in ('tpSilver','tpBrass','tpPearl','tpCarbon','tpGrille')
        bs.inputs['Roughness'].default_value=.51
        if not (wood or stone or metal or textile or k=='verdeAntique'):continue
        pos=node('NewGeometry','World coordinate',-1315,90).outputs['Position']
        if k=='verdeAntique':
            # Bastite serpentinite, from the UCL Urban Geology walk. Two warped sets of mineral veins.
            warp=noise(pos,2.96,'Fold',-1110,-136)
            w=node('VectorMath','Warp distance',-857,-157);w.operation='SCALE';wire(warp.outputs['Color'],w);w.inputs['Scale'].default_value=.564
            v=node('VectorMath','Vein coordinates',-651,60);v.operation='ADD';wire(pos,v);wire(w.outputs[0],v,1)
            n=node('TexVoronoi','Fracture',-411,71);n.feature='DISTANCE_TO_EDGE';wire(v.outputs[0],n,'Vector')
            n.inputs['Scale'].default_value=2.769
            tint=colour(n.outputs['Distance'],'Bastite',[(.001,finishes.rgb('B7BA9D')),(.007,finishes.rgb('7D927A')),(.018,finishes.rgb('36423D')),(.051,var(1.22)),(.092,var(.669)),(.245,var(.485))],-164,206)
            a=node('MixRGB','Green matrix',91,238);a.blend_type='MULTIPLY';a.inputs[0].default_value=.695
            wire(tint,a,1);wire(warp.outputs['Fac'],a,2);wire(a.outputs[0],bs,'Base Color')
            bs.inputs['Roughness'].default_value=.227;bs.inputs['Coat Weight'].default_value=.195
            bump(warp.outputs['Fac'],.129,.0009)
            continue
        if wood:
            a=node('VectorMath','Grain',-1091,109);a.operation='MULTIPLY';wire(pos,a);a.inputs[1].default_value=(1.8,2.3,.125)
            pos=a.outputs[0]
        n=noise(pos,132 if textile else 37 if wood else 53 if stone else 156,'Finish',-853,111)
        tint=colour(n.outputs[0],'Inherent variation',[(.22,var(.561 if not metal else .768)),(.76,var(1.198))],-598,220)
        if stone or textile:
            w=noise(pos,3.31 if stone else 4.76,'Wear',-764,-227)
            c1=colour(w.outputs[0],'Patina',[(.3,var(.397)),(.684,var(1.26))],-427,-119)
            n1=node('MixRGB','Traffic variation',-86,81);n1.inputs[0].default_value=.416
            wire(tint,n1,1);wire(c1,n1,2);tint=n1.outputs[0]
        wire(tint,bs,'Base Color');bump(n.outputs[0],.279 if stone else .168,.0039 if stone else .00096)
        bs.inputs['Roughness'].default_value=.296 if metal else .673 if wood else .796 if textile else .536
        if metal:bs.inputs['Metallic'].default_value=.569
        if textile:bs.inputs['Sheen Weight'].default_value=.201
