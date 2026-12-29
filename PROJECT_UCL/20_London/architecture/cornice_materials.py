"""Metric Portland stone, painted sash, worked copper and pane optics.
Use the campus wetness and snow controls. No facade photograph is projected.
"""
from masonry import Surface
from cornice import PALETTE

LIMESTONE={'wcPortland','wcLight','wcShell','wcRepair','wcAsh','wcRecess','wcCove',
           'wcBed','wcDrip','wcCast','wcLeaf','wcCarve','wcShale','wcBrow'}
COPPER={'wcMint','wcTab','wcMalachite','wcOxide','wcRoof','wcRoofLight','wcSage','wcOldSheet','wcWashedSheet','wcCopper','wcSeam'}
ZINC={'wcRain','wcApron','wcRoofLead','wcGutter','wcHatch','wcSteel','wcZinc'}
GLAZING={'wcGlass','wcGlass2','wcSheet'}

def stone(f,key):
    # The carved volutes have no coursing. The same applies to the cast
    # leaves. Course arrises on the wall are in the actual geometry.
    relief=key in ('wcLeaf','wcCarve','wcCast')
    wash=key in ('wcBrow','wcDrip','wcAsh','wcRecess','wcCarve')
    x,y,z=f.xyz(f.p,-2486,123)
    uv=f.vector(f.p,(.391,.391,.391),-2511,1257,'Mineral grain')
    a=f.tex('concrete_floor_worn_02_Diffuse',uv,-2273,1328,False,True)
    values=f.map(a,.041,.341,.623,1.192,-1942,1463,'Oolite and shell fragments')
    base=f.mix(.528 if not wash else .798,f.c,values,-1658,1258,'Patched stone','MULTIPLY')
    grit=f.noise(f.p,9.84,4.553,-2087,843,'Calcium bloom',.687)
    salts=f.map(grit,.251,.589,.664,1.113,-1721,903,'Salts',True)
    base=f.mix(.51 if not wash else .825,base,salts,-1425,1252,'Mottling','MULTIPLY')
    # Broad sulphation underneath the hoods and cornices. A narrower,
    # uncorrelated mask breaks the ends of the runs into ragged edges.
    broad=f.vector(f.p,(2.764,2.649,.696),-2533,463,'Paths down the masonry')
    narrow=f.vector(f.p,(16.18,14.22,1.233),-2531,-151,'Sulphation')
    wet=f.noise(broad,1.178,3.623,-2221,473,'Mottled runs')
    streak=f.noise(narrow,1.215,3.776,-2243,-228,'Fine tails',.652)
    level=f.map(wet,.277,.642,.976,.023,-1913,411,'Old soot',True)
    runs=f.map(streak,.203,.724,1.112,.097,-1894,-176,'Narrow tails')
    coat=f.calc('MULTIPLY',level,runs,-1544,201,'Vertical accretion',True)
    # Clean between string courses. Use actual model heights at the two
    # drips. This prevents an all-over vertical stripe pattern.
    masks=[]
    for j,(h,a,w)in enumerate(((12.912,1.263,1.082),(11.265,.694,.679),
                               (9.461,.967,.746),(6.457,.669,1.262),(5.364,.854,.792),(.014,1.634,.662))):
        c=-548-316*j
        rel=f.calc('SUBTRACT',z,h,-1843,c)
        d=f.calc('ABSOLUTE',rel,None,-1623,c)
        masks.append(f.map(d,.086,a,w,.038,-1402,c,'Recess '+str(j+1),True))
    order=masks
    seq=0
    while len(order)>1:
        order=[f.calc('MAXIMUM',order[j],order[j+1],-1195+213*seq,-619-329*j)
               if j+1<len(order)else order[j] for j in range(0,len(order),2)]
        seq+=1
    amount=f.calc('MULTIPLY',order[0],coat,-477,384,'Deposits under drips',True)
    gain=1.061 if wash else .706 if relief else .584
    amount=f.calc('MULTIPLY',amount,gain,-218,621,'Strength',True)
    shade=f.mix(amount,base,(.227,.199,.158,1),113,937,'Carbon crust','MULTIPLY')
    rain=f.knob('Surface water',.96,-115,73)
    damp=f.map(z,.0,12,.224,.077,-244,-317,'Damp ground')
    moisture=f.calc('MULTIPLY',damp,rain,159,141)
    shade=f.mix(moisture,shade,(.541,.576,.623,1),431,801,'Rain wash','MULTIPLY')
    grit=f.noise(f.p,112.4,2.718,-446,-911,'Pores')
    tooth=f.bump(grit,.324,.00146,-133,-848,'Surface grain')
    h=f.tex('rough_plaster_03_Displacement',uv,-566,-1349,True,True)
    wear=f.bump(h,.462,.0034 if relief else .009,197,-798,'Worn arrises',tooth)
    bands=f.map(wet,.174,.747,.757,.464,368,-79,'Satin and chalk')
    f.set(Base_Color=f.snow(shade),Roughness=bands,Normal=wear,IOR=1.486,
          Coat_Weight=.042,Coat_Roughness=.36)

def metal(f,key):
    oxidised=key in COPPER
    verdigris=key in ('wcMint','wcTab','wcRoof','wcRoofLight','wcSage','wcOldSheet','wcWashedSheet','wcCopper')
    broad=f.vector(f.p,(1.274,1.121,.533),-2417,725,'Copper carbonate')
    ox=f.noise(broad,1.739,4.536,-2037,864,'Bloom',.647)
    course=f.vector(f.p,(9.75,5.834,1.261),-2435,188,'Shedding water')
    traces=f.noise(course,1.421,3.216,-2052,276,'Runnels')
    field=f.mix(.374,ox,traces,-1544,863,'Streaks')
    variation=f.map(field,.237,.688,.472 if oxidised else .613,1.249,-1298,917,'Variations')
    c=f.mix(.806,f.c,variation,-941,1024,'Worked faces','MULTIPLY')
    dark=f.map(traces,.213,.544,.42 if oxidised else .24,0.,-1213,487,'Deep oxide',True)
    c=f.mix(dark,c,(.187,.394,.318,1)if oxidised else (.436,.401,.348,1),
            -422,869,'Uneven wash','MULTIPLY')
    fine=f.noise(f.p,87.648,2.114,-1128,-84,'Hammer marks')
    tooth=f.bump(fine,.152,.000876,-682,-156,'Fine corrosion')
    dent=f.bump(ox,.243,.00429,-194,-148,'Slightly dished sheet',tooth)
    water=f.knob('Surface water',.96,-146,-392)
    wet=f.calc('MULTIPLY',water,.177,217,-381,'Film')
    rough=f.map(field,.347,.689,.614 if oxidised else .558,.36,285,251,'Tarnish')
    # The light-green carbonate is a dielectric on top of a metal core.
    f.set(Base_Color=f.snow(c),Metallic=.121 if verdigris else .273 if oxidised else .484,
          Roughness=rough,Normal=dent,Coat_Weight=wet,Coat_Roughness=.227)
def glass(f,key):
    # One face per pane avoids parallel coincident glass layers. Main boxes
    # and reveals are modelled physically. Dark reflections and slight waviness
    # of the thin glass are independent of the view or exposure preset.
    attic=key=='wcSheet'
    striae=f.vector(f.p,(2.72,3.196,9.283),-2358,-182,'Drawn grain')
    a=f.noise(striae,2.442,2.39,-2045,-53,'Faint striations')
    b=f.noise(f.p,2.853,1.914,-2064,417,'Wavering reflections')
    norm=f.bump(a,.127,.000821,-1447,178,'Grain')
    norm=f.bump(b,.158,.00451 if not attic else .00242,-922,207,'Unequal thickness',norm)
    reflect=(.418,.476,.556,1)if attic else (.272,.296,.317,1)if key=='wcGlass'else (.362,.396,.42,1)
    f.set(Base_Color=reflect,Roughness=.058 if attic else .049,Normal=norm,Metallic=1.)
    t=f.n('BsdfTransparent',1822,963,'Transmission')
    t.inputs[0].default_value=(.814,.866,.899,1) if not attic else (.734,.814,.846,1)
    fr=f.n('Fresnel',-117,791,'Air to glass');fr.inputs[0].default_value=1.506
    f.connect(fr.inputs['Normal'],norm)
    inv=f.calc('SUBTRACT',1.,fr.outputs[0],194,1034)
    double=f.calc('MULTIPLY',inv,fr.outputs[0],493,966)
    pair=f.calc('ADD',fr.outputs[0],double,788,866,'Both surfaces',True)
    mix=f.n('MixShader',2133,817,'Thin crown glass')
    f.inputs(mix,pair,t.outputs[0],f.bsdf.outputs[0])
    f.out.location=(2387,741);f.connect(f.out.inputs[0],mix.outputs[0])
def joinery(f,key):
    metal=key in ('wcIron','wcFrame','wcGold')
    painted=key in ('wcPutty','wcPaint')
    wood=key in ('wcWood','wcWorn','wcPolish')
    p=f.vector(f.p,(44.734,23.244,2.786),-2381,711,'Oak grain')if wood else f.p
    n=f.noise(p,1.124 if wood else 64.241,3.22,-1861,773,'Finish')
    wear=f.map(n,.261,.713,.466 if wood else .786,1.175,-1475,796,'Wear',True)
    base=f.mix(.781 if wood else .391,f.c,wear,-489,985,'Fibre','MULTIPLY')
    normal=f.bump(n,.189,.00112,92,79,'Brush grain')
    f.set(Base_Color=base,Normal=normal,Metallic=.582 if metal else 0.,
          Roughness=.352 if wood else .391 if painted else .322 if metal else .738,
          Coat_Weight=.137 if wood else .04,Coat_Roughness=.316)

def install():
    import bpy
    for key in PALETTE:
        mat=bpy.data.materials.get(key)
        if not mat or not mat.node_tree:continue
        f=Surface(mat)
        if key in LIMESTONE:stone(f,key)
        elif key in COPPER or key in ZINC:metal(f,key)
        elif key in GLAZING:glass(f,key)
        else:joinery(f,key)
