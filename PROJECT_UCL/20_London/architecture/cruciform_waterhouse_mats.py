"""Local Waterhouse finishes, kept independent of the earlier street and ward libraries."""
PALETTE=dict(whRedBrick='99523E',whWardBrick='733926',whSmutBrick='804638',whMouldTerracotta='AE6145',whStone='CEAF8B',
 whIron='58453E',whFilletIron='78584A',whWetLead='797F7E',whOxideLead='708281',
 whPewterSlate='737D83',whHazeSlate='87918E',whWelshSlate='526575',whGreySlate='596874',
 whGalvSteel='A0998D',whOxideSlate='6B8181',whLinen='B7B3A4',clearPaneWHDormer='889999',
 clearPaneWHLodge='929EA0',clearPaneWHWard='697884',whDeep='353438')

TRANSMISSION={'clearPaneWHWard':(.949,.960,.968,1),
              'clearPaneWHLodge':(.881,.909,.943,1),
              'clearPaneWHDormer':(.773,.834,.868,1)}
def glass(f,key):
    """Thin reflection, with the same law in both directions.
    Do not feed a refractive normal through a second parallel surface.
    The back of a clear box is also treated as a thin air/glass boundary.
    """
    ward=key=='clearPaneWHWard'
    # Single, slightly rippled panes across the painted ward sashes.
    # Lodge panes have two surfaces and look through to the actual rooms.
    transmission=TRANSMISSION[key]
    thin=f.vector(f.p,(2.3,2.3,7.35),-2370,-75,'Striae')
    waves=f.noise(f.p,2.43,1.78,-2136,471,'Uneven pane')
    line=f.noise(thin,1.21,2.38,-2121,-113,'Drawn glass')
    ripple=f.bump(waves,.151,.00371,-1710,69,'Thickness')
    normal=f.bump(line,.132,.00077,-1390,169,'Faint striations',ripple)
    # Schlick from the ABSOLUTE incidence cosine, preventing black
    # bands at oblique angles through the back of a non-refracting box.
    view=f.n('NewGeometry',-1892,804,'Viewing ray')
    dot=f.n('VectorMath',-1305,727,'Cosine')
    dot.operation='DOT_PRODUCT';f.inputs(dot,view.outputs['Incoming'],normal)
    th=f.calc('ABSOLUTE',dot.outputs['Value'],None,-1012,749,'Both faces')
    grazing=f.calc('SUBTRACT',1.,th,-737,748,'Grazing',True)
    edge=f.calc('POWER',grazing,5.,-431,747,'Fifth power')
    base=.074 if ward else .041
    ratio=f.map(edge,0.,1.,base,1.,-72,741,'Thin pane reflection')
    wet=f.knob('Surface water',.92,-703,-318)
    rough=f.map(wet,0.,1.,.081,.057,-242,-236,'Wet glass')
    f.set(Base_Color=(.846,.876,.905,1),Metallic=1.,Normal=normal,Roughness=rough)
    t=f.n('BsdfTransparent',1748,1018,'Daylight and room light')
    t.inputs[0].default_value=transmission
    mix=f.n('MixShader',2154,951,'Reflected and transmitted')
    f.inputs(mix,ratio,t.outputs[0],f.bsdf.outputs[0])
    f.out.location=(2406,823);f.connect(f.out.inputs[0],mix.outputs[0])
    f.m.diffuse_color=(*f.c[:3],.16 if ward else .19)

def wall(f,key):
    brick=key.endswith('Brick')
    q=f.vector(f.p,(9.06,9.06,.633),-2426,-402,'Rain streaks')
    soot=f.noise(q,1.62,3.76,-2089,-387,'Washed mineral')
    glaze=f.noise(f.p,21.43,2.81,-2048,-91,'Uneven firing')
    grain=f.noise(f.p,178.4,2.71,-1990,-719,'Pores')
    normal=f.bump(grain,.234,.00093,-986,-697,'Fired grain')
    c=f.c
    if brick:
        # Project onto each actual wall, including the two near-45° wings.
        # x+y would stretch a brick to many metres on one of these diagonals.
        tang=f.vector(f.normal,(0.,0.,1.),-2501,833,'Horizontal axis','CROSS_PRODUCT')
        norm=f.n('VectorMath',-2251,825,'Unit tangent')
        norm.operation='NORMALIZE';f.inputs(norm,tang)
        dot=f.n('VectorMath',-1970,814,'Distance along face')
        dot.operation='DOT_PRODUCT';f.inputs(dot,f.p,norm.outputs[0])
        xyz=f.xyz(f.p,-2102,361)
        pair=f.n('CombineXYZ',-1622,769,'Course plane')
        f.inputs(pair,dot.outputs['Value'],xyz['Z'],0.)
        tile=f.n('TexBrick',-1316,815,'Metric stretcher bond')
        tile.offset=.5;tile.offset_frequency=2
        for name,v in [('Vector',pair.outputs[0]),('Scale',1.),('Brick Width',.222),
                ('Row Height',.075),('Mortar Size',.0041),('Mortar Smooth',.032),
                ('Color1',tuple(.762*x for x in c[:3])+(1,)),
                ('Color2',tuple(1.168*x for x in c[:3])+(1,)),('Mortar',(.144,.114,.082,1)if key=='whWardBrick'else(.252,.183,.134,1))]:
            f.connect(tile.inputs[name],v)
        c=tile.outputs[0]
        block=f.calc('SUBTRACT',1.,tile.outputs[1],-853,-142,'Mortar joint')
        normal=f.bump(block,.35,.0052,-493,-142,'Recessed pointing',normal)
    burn=f.map(glaze,.29,.748,.811,1.149,-1038,270,'Firing')
    mark=f.map(soot,.273,.597,.574,1.067,-1027,-407,'Rain marks',True)
    c=f.mix(.87,c,burn,-632,645,'Fired colour','MULTIPLY')
    c=f.mix(.793,c,mark,-130,482,'Sheltered dirt','MULTIPLY')
    wet=f.knob('Surface water',.92,-263,-427)
    coat=f.calc('MULTIPLY',wet,.063 if brick else .156,153,-382,'Water film')
    rough=f.map(glaze,.236,.793,.683 if brick else .572,.473 if brick else .342,156,-114,'Firing gloss')
    f.set(Base_Color=f.snow(c),Roughness=rough,Normal=normal,Coat_Weight=coat,Coat_Roughness=.286)

def roof(f,key):
    slate=key.endswith('Slate')
    rooflead=key.endswith('Lead')
    uv=f.vector(f.p,(3.883,3.774,1.31),-2378,696,'Run-off')
    broad=f.noise(uv,1.15,3.55,-1977,762,'Exposure')
    speck=f.noise(f.p,19.16,3.1,-1987,257,'Corrosion' if not slate else 'Foliate cleavage')
    grain=f.noise(f.p,103.2,2.3,-1990,-258,'Scuffs')
    scale=f.map(broad,.261,.734,.694,1.16,-1514,883,'Damp and dry',True)
    c=f.mix(.837,f.c,scale,-991,878,'Variation','MULTIPLY')
    if not slate:
        tarnish=(.096,.159,.153,1)if rooflead else(.248,.104,.047,1)
        product=f.calc('MULTIPLY',broad,speck,-1451,363,'Patching')
        amount=f.map(product,.266,.427,0.,.511,-947,364,'Patina',True)
        c=f.mix(amount,c,tarnish,-359,822,'Weathering')
    micro=f.bump(grain,.174,.00134 if slate else .000723,-833,-502,'Mineral texture')
    normal=f.bump(speck,.171,.00149 if slate else .00116,-447,-143,'Layering',micro)
    wet=f.knob('Surface water',.92,-15,-552)
    coat=f.calc('MULTIPLY',wet,.234 if slate else .163,331,-477,'Water film')
    rough=f.map(speck,.258,.682,.611 if slate else .526,.384 if slate else .296,26,109,'Thin film')
    f.set(Base_Color=f.snow(c),Normal=normal,Metallic=0. if slate else .481 if rooflead else .352,
          Roughness=rough,Coat_Weight=coat,Coat_Roughness=.207)

def apply_materials():
    import bpy
    from masonry import Surface
    for key in PALETTE:
        m=bpy.data.materials.get(key)
        if not m or not m.node_tree or m.get('wh_finish'):continue
        f=Surface(m)
        if key.startswith('clearPaneWH'):glass(f,key)
        elif key.endswith(('Terracotta','Brick','Stone')):wall(f,key)
        elif key.endswith(('Slate','Lead','Iron','Steel')):roof(f,key)
        elif key=='whLinen':
            n=f.noise(f.p,213.,2.76,-990,151,'Weave')
            f.set(Base_Color=f.c,Normal=f.bump(n,.17,.00054,48,-201),Roughness=.84,Sheen_Weight=.174)
        else:f.set(Base_Color=f.c,Roughness=.779)
        m['wh_finish']=True
