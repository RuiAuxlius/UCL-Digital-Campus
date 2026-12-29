"""Huntley material library. Texture coordinates are physical metres.
Mesh joints, lintels and ashlar bands must not acquire false brick bonds
from a second masonry image. Relief here is only at grain scale.
"""
from archive import properties
from form import *
import bpy
def image(file,scalar=False):
 im=bpy.data.images.get(file)or bpy.data.images.load(str(D/'textures'/file),check_existing=True)
 if not im.packed_file:im.pack()
 if scalar and im.colorspace_settings.name!='Non-Color':im.colorspace_settings.name='Non-Color'
 return im
def finish(key,base,mod=None):
    role=None
    if mod is None:
     name=base+' • '+key
     c,rough,metal,lamp=properties(key,colors[key])
    else:
     from coatings import family
     from archive import finish_data
     name,c,rough,metal,lamp,_=finish_data(mod,key);role=family(mod,key)
    if bpy.data.materials.get(name):return bpy.data.materials[name]
    mat=bpy.data.materials.new(name);mat.use_nodes=True;mat.diffuse_color=(*c,1);mat.roughness=rough;mat.metallic=metal
    tree=mat.node_tree;nodes=tree.nodes;wire=tree.links.new;bs=nodes.get('Principled BSDF');bs.location=(572,94)
    nodes.get('Material Output').location=(900,96)
    def setv(k,v):
     if bs.inputs.get(k):bs.inputs[k].default_value=v
    setv('Base Color',(*c,1));setv('Roughness',rough);setv('Metallic',metal)
    if key.startswith('jb16Floor'):
     setv('Coat Weight',.42);setv('Coat Roughness',.20)
    if key.startswith(('bt16','sc16','jb16'))and role=='fabric':
     setv('Sheen Weight',.22);setv('Sheen Roughness',.57)
    def node(kind,name,x,y):
     n=nodes.new('ShaderNode'+kind);n.location=(x,y);n.label=name;return n
    if lamp:
     setv('Emission Color',(*c,1))
     setv('Emission Strength',{'mk15FrostedCove':10.54,'mk15OpalPlane':7.81}.get(key,4.69))
     return mat
    # The diffuse rear of the illuminated cabinet reradiates light between
    # shelves. Its coating is intentionally far dimmer than the light strip.
    if key in ('mk15Lining','mk15PhialBack'):
     oak=key=='mk15Lining'
     setv('Emission Color',(.984,.833,.58,1.) if oak else (.804,.841,.88,1.))
     setv('Emission Strength',.307 if oak else .198)
    moist=key in ('ash','drip','slate','iron','lead','graphite','blue')
    glass=key.startswith('gl')and key not in ('glazed','glow')
    brick=key in ('brick','brk2','brk3','brk4','clay','pink','blue','glazed','yell','lond','pale','straw','khaki','smoke','kiln','patch','newstock','plum','umber','inkblue','ashblue','wine','londonred')
    wood=key in ('mahogany','mahogany2','paint','cedar','cut','oaklight','oakgrain','oakblood','oakdeep','bootblack','doorcoat','ebony','purpleBlack','timber')
    newglass=key in ('glClear','glDusk','glOchre','glReeded')
    if role:
     mat['Surface']=role
     glass=role in ('glass','window');newglass=role=='glass'
     brick=role in ('brick','brickUnit');wood=role=='wood'
     moist=role in ('paving','terrazzo')
    if base.startswith('Gordon') and not role:
     brick|=key in ('wing','fired','oldstock','lightstock','eff','saffron','butterstock','ochrestock','lemonstock','stock2','stock3','gault','gauged','wet26','burnt26')
     moist|=key in ('slate1','slate2','slate3','slate4','kerb','wet','soot','pave2','pave3','greenSlab','drizzle','path','wet26','paving26','lead26')
     if key=='lampShade':setv('Emission Color',(1.,.581,.244,1));setv('Emission Strength',.377)
    stone=not(metal>.1 or glass or brick or wood)
    uv=node('TexCoord','Metric local axes',-1430,336).outputs['Object']
    def multiply(label,a,b,f,x,y):
     u=node('MixRGB',label,x,y);u.blend_type='MULTIPLY';u.inputs[0].default_value=f
     for i,v in enumerate([a,b],1):
      if isinstance(v,(tuple,list)):u.inputs[i].default_value=v
      else:wire(v,u.inputs[i])
     return u.outputs[0]
    def rgb(label,a,b,f,x,y):
     u=node('MixRGB',label,x,y);u.blend_type='MIX';u.inputs[0].default_value=f
     for i,v in enumerate([a,b],1):
      if isinstance(v,(tuple,list)):u.inputs[i].default_value=v
      else:wire(v,u.inputs[i])
     return u.outputs[0]
    def noise(title,vector,x,y,k,detail=4.):
     u=node('TexNoise',title,x,y);wire(vector,u.inputs['Vector']);u.inputs['Scale'].default_value=k;u.inputs['Detail'].default_value=detail;u.inputs['Roughness'].default_value=.684
     return u.outputs['Fac']
    def stretch(title,x,y,t):
     u=node('VectorMath',title,x,y);u.operation='MULTIPLY';u.inputs[1].default_value=t;wire(uv,u.inputs[0]);return u.outputs[0]
    def range_(label,t,l,r,x,y):
     u=node('MapRange',label,x,y);u.inputs[1].default_value=.22;u.inputs[2].default_value=.76;u.inputs[3].default_value=l;u.inputs[4].default_value=r
     wire(t,u.inputs[0]);return u.outputs[0]
    def surface(file,t,x,y,label,scalar=False):
     u=node('TexImage',label,x,y);u.image=image(file,scalar);u.projection='BOX';u.projection_blend=.27;u.interpolation='Linear'
     wire(t,u.inputs[0]);return u.outputs[0]
    def relief(z,w,a,name='Relief'):
     b=node('Bump',name,255,-208);b.inputs['Strength'].default_value=a;b.inputs['Distance'].default_value=w;wire(z,b.inputs['Height']);wire(b.outputs[0],bs.inputs['Normal'])
    if role in ('asphalt','thermoplastic'):
     # London road repairs use the existing CC0 aggregate at two pitches.
     # A separate low-frequency field breaks the uninterrupted specular sheet.
     layer='asphalt_03' if ('Bay' in key or 'Fine' in key) else 'worn_asphalt'
     pitch=stretch('Resurfacing scale',-1153,148,(.307,.323,.278))
     p=surface(layer+'_Diffuse.jpg',pitch,-912,608,'Cold laid aggregate')
     dt=surface(layer+'_Displacement.jpg',pitch,-887,-302,'Fine pits',True)
     sheen=surface(layer+'_Rough.jpg',pitch,-874,-593,'Stone edges',True)
     pool=noise('Drying centres',stretch('Road fall',-1149,570,(.81,.43,1.)),-890,971,.714)
     patch=range_('Moisture',pool,.53,1.08,-467,881)
     grit=range_('Tones',p,.62,1.17,-449,534)
     tinted=multiply('Stripped and rolled',(*c,1.),grit,.64 if role=='asphalt' else .24,-151,646)
     wire(multiply('Damp colour',tinted,patch,.93 if role=='asphalt' else .38,103,830),bs.inputs['Base Color'])
     ro=range_('Broken reflection',sheen,.48,.894,-397,-580)
     wire(multiply('Damp roughness',ro,patch,.96,-72,-593),bs.inputs['Roughness'])
     setv('Coat Weight',.148 if role=='asphalt' else .087)
     wire(range_('Thin film',pool,.042,.39,52,-909),bs.inputs['Coat Roughness'])
     relief(dt,.0052 if role=='asphalt' else .0018,.55)
     return mat
    if role=='castiron':
     # Paint over iron, with variation at casting and grain scales.
     cast=noise('Pitting',uv,-918,473,68.,3.6)
     corr=noise('Bronze show-through',uv,-898,-180,7.,5.5)
     field=range_('Patina',corr,.51,1.28,-424,498)
     wire(multiply('Graphite',(*c,1),field,.9,-109,646),bs.inputs['Base Color'])
     wire(range_('Scuffed enamel',cast,.218,.568,-48,-272),bs.inputs['Roughness'])
     setv('Coat Weight',.28);setv('Coat Roughness',.188)
     relief(cast,.00066,.244)
     return mat
    if role in ('sign','paint','fabric','rubber','linoleum','steel','terrazzo','brick','concrete','paving'):
     # The surface is in SI units. Keep graphic ink and small icons crisp.
     if role=='sign':return mat
     metalwork=role=='steel'
     chip=role=='terrazzo'
     if metalwork:setv('Anisotropic IOR Level',.51)
     if role=='fabric':setv('Sheen Weight',.21);setv('Sheen Roughness',.69)
     if role in ('terrazzo','linoleum'):setv('Coat Weight',.18);setv('Coat Roughness',.372)
     if key=='mk15Studio':
      # The polish on the Materials Library floor carries the long image
      # of a bright case. Keep grit in the concrete layer underneath.
      setv('Coat Weight',.69);setv('Coat Roughness',.135)
     if role in ('concrete','brick','paving','terrazzo'):
      file={'concrete':'brushed_concrete_03','brick':'brown_brick_02','paving':'concrete_floor_worn_02','terrazzo':'concrete_floor_worn_02'}[role]
      k={'concrete':(.454,.454,.367),'brick':(.463,.463,.476),'paving':(.413,.413,.413),'terrazzo':(.745,.745,.745)}[role]
      strength={'concrete':.41,'brick':.63,'paving':.395,'terrazzo':.2}[role]
      crd=stretch('Local projection • metres',-1193,746,k)
      photo=surface(file+'_Diffuse.jpg',crd,-861,873,'Masonry albedo')
      height=surface(file+'_Displacement.jpg',crd,-861,485,'Surface relief',True)
      scale=2.06 if role=='brick'else 1.71
      hue=multiply('Albedo balance',(*[u*(1.+strength*(scale-1.)) for u in c],1.),photo,strength,-388,876)
      pace=stretch('Drips beneath the returns',-1153,-48,(16.,16.,.871))
      wash=noise('Runoff',pace,-900,-55,1.67)
      stain=range_('Subtle patina',wash,.662 if role=='concrete' else .882,1.098,-447,-50)
      col=multiply('Exposure variation',hue,stain,.8 if role=='concrete' else .47,-147,700)
      if chip:
       chips=noise('Fine stone chippings',uv,-896,-390,136.,2.)
       fac=range_('Silica',chips,.535,1.443,-473,-386)
       col=multiply('Repolished matrix',col,fac,.74,78,621)
       height=rgb('Fine pits',chips,height,.39,-128,253)
      wire(col,bs.inputs['Base Color'])
      wire(range_('Matte / polished',height,max(.15,rough-.17),min(.97,rough+.14),39,-488),bs.inputs['Roughness'])
      relief(height,{'concrete':.0038,'brick':.014,'paving':.0041,'terrazzo':.00077}[role],.37)
      return mat
     crd=stretch('Brushing direction',-1233,486,(.139,.139,59.)) if metalwork else uv
     k={'steel':13.,'paint':166.,'fabric':264.,'rubber':119.,'linoleum':94.}[role]
     v=noise('Brushed steel' if metalwork else 'Close surface grain',crd,-904,573,k,2.71)
     w=.051 if role=='paint'else .232
     var=range_('Fine contrast',v,1.-w,1.+w,-559,558)
     wire(multiply('Reflectance',(*c,1.),var,.946,-223,637),bs.inputs['Base Color'])
     wire(range_('Scuffs and rub',v,max(.119,rough-.123),min(.959,rough+.11),-146,-333),bs.inputs['Roughness'])
     relief(v,.00032 if role in ('paint','steel')else .00081,.195)
     return mat
    if glass:
     setv('Metallic',.28);setv('IOR',1.521);setv('Coat Weight',.477);setv('Coat Roughness',.108)
     r=noise('Crown glass • light waviness',stretch('Rolled vertically',-1150,40,(1.,1.,.24)),-887,47,5.61,2.2)
     wire(range_('Film roughness',r,.116,.251,-511,101),bs.inputs['Roughness'])
     if newglass:
      # Real, closed thin panes. Retain a small reflective lobe at low
      # incidence and a softer privacy light on the detached rear annexe.
      a={'glDusk':(.628,.691,.734),'glClear':(.88,.927,.899),'glOchre':(.963,.919,.826),'glReeded':(.48,.52,.506)}
      if role:a[key]=tuple(.8+.2*j for j in c)
      setv('Base Color',(*a[key],1.));setv('Metallic',.0);setv('Coat Weight',.099)
      setv('Transmission Weight',.928 if key!='glReeded'else .186)
      wire(range_('Window polish',r,.029 if key!='glReeded' else .42,.111 if key!='glReeded'else .53,-327,189),bs.inputs['Roughness'])
      # Flat, low-iron display cases, unlike the old crown glass on street.
      if key in ('mk15PaleGlass','mk15Float','mk15Flint','mk15LowIron','mk15MezzScreen'):
       guard=key=='mk15MezzScreen'
       wire(range_('Laminate' if guard else 'Polished float',r,.007 if not guard else .019,.021 if not guard else .043,-303,408),bs.inputs['Roughness'])
       setv('Transmission Weight',.991);setv('Coat Weight',.018)
       if guard:setv('Base Color',(.145,.497,.409,1.))
       else:setv('Base Color',(.991,.998,.996,1.))
      if key.startswith(('jb16','sc16','bt16')):
       wire(range_('Laminated plate',r,.012,.034,-284,488),bs.inputs['Roughness'])
       setv('Transmission Weight',.988);setv('Coat Weight',.084 if key.startswith('sc16')else .029)
       setv('Base Color',(.918,.973,.985,1.) if key.startswith('sc16')else(.993,.996,.998,1.))
      k=node('BsdfTransparent','Sun and sky through the pane',457,-85)
      k.inputs['Color'].default_value=(.88,.91,.89,1)if key!='glReeded'else(.265,.281,.26,1)
      if key in ('mk15PaleGlass','mk15Float','mk15Flint','mk15LowIron'):k.inputs['Color'].default_value=(.978,.983,.98,1.)
      if key.startswith(('jb16','sc16','bt16')):k.inputs['Color'].default_value=(.955,.971,.981,1)
      if key=='mk15MezzScreen':k.inputs['Color'].default_value=(.129,.416,.347,1.)
      path=node('LightPath','Shadow transmission',245,-327)
      mix=node('MixShader','Thin glazing',720,71)
      wire(path.outputs['Is Shadow Ray'],mix.inputs[0]);wire(bs.outputs[0],mix.inputs[1]);wire(k.outputs[0],mix.inputs[2])
      tree.nodes.get('Material Output').location=(958,94);wire(mix.outputs[0],tree.nodes.get('Material Output').inputs['Surface'])
     relief(r,.0017,.117,'Glass waviness');return mat
    if wood:setv('Coat Weight',.24);setv('Coat Roughness',.369)
    if moist:setv('Coat Weight',.12);setv('Coat Roughness',.358)
    t=stretch('Water flow',-1136,242,(11.29 if wood else 2.99,3.38,.379 if wood else .599))
    wash=noise('Wash below ledges and mullions',t,-906,341,7.4 if wood else 3.3)
    speck=noise('Mineral inclusions',uv,-913,-288,113. if brick else 147.,3.6)
    tint=range_('Irregular runoff',wash,.591 if moist else .748,1.163,-659,431)
    z=range_('Specular roughness',speck,max(.082,rough-.155),min(.96,rough+.109),-218,-504)
    wire(z,bs.inputs['Roughness'])
    c0=(*[v*1.08 for v in c],1)
    baseColor=multiply('Local tonality',c0,tint,.921,-324,486)
    if stone:
     bcoords=stretch('Raking grain · 2.67 m',-1120,774,(.374,.374,.374))
     src=surface('sandstone_cracks_Diffuse.jpg',bcoords,-753,873,'Eroded mineral grain')
     mask=surface('sandstone_cracks_Displacement.jpg',bcoords,-672,-137,'Local pores',True)
     baseColor=multiply('Diffuse stone patina',baseColor,src,.201,-8,456)
     height=rgb('Cut surface',speck,mask,.644,-79,-154)
     relief(height,.0026,.235,'Stone pores')
    elif brick:
     s=noise('Pigment oxidation',uv,-891,54,17.8)
     height=rgb('Open pores',speck,s,.364,-58,-16)
     relief(height,.00349,.337,'Fired surface')
    elif wood:relief(wash,.00114,.182,'Varnished wood')
    else:relief(speck,.00087,.178,'Brushed finish')
    if base.startswith('Gordon')and key in ('lime1','lime3','lime2','dapple','limewash','cement','porc','drizzle','soot','wing','eff','oldstock','hotlime','chalk26','plaster26','gauged'):
     # Decay of splashback with height, and standing streaks in the
     # limewash. The detritus varies at wall scale rather than block scale.
     p=node('SeparateXYZ','Above the area',-1068,-648);wire(uv,p.inputs[0])
     m=node('MapRange','Spatter reaches the plinth',-663,-642)
     m.inputs[1].default_value=-.35;m.inputs[2].default_value=1.962;m.inputs[3].default_value=.653;m.inputs[4].default_value=1.
     wire(p.outputs[2],m.inputs[0])
     dr=noise('Washed deposits',stretch('Old limewash',-1295,1134,(1.637,1.737,.259)),-981,1142,2.73,4.)
     bias=range_('Mineral stain',dr,.725,1.082,-593,1078)
     flow=multiply('Weather beneath the balcony',bias,m.outputs[0],.84,-321,873)
     baseColor=multiply('Vertical water marks',baseColor,flow,.75,274,562)
    wire(baseColor,bs.inputs['Base Color'])
    return mat
def ambience(scene,fixture=True):
 # North-west London overcast light. Embedded CC0 environment as in volume 20.
 sky=bpy.data.worlds.new('Huntley • Rain clearing');scene.world=sky;sky.use_nodes=True
 n=sky.node_tree.nodes;w=sky.node_tree.links.new
 bg=n.get('Background');bg.inputs['Strength'].default_value=.637
 h=n.new('ShaderNodeTexEnvironment');h.location=(-459,242);h.image=image('overcast_soil_puresky_hdri.hdr')
 spin=n.new('ShaderNodeMapping');spin.location=(-720,243);spin.inputs['Rotation'].default_value[2]=2.14
 tx=n.new('ShaderNodeTexCoord');tx.location=(-942,239)
 w(tx.outputs['Generated'],spin.inputs['Vector']);w(spin.outputs['Vector'],h.inputs['Vector']);w(h.outputs['Color'],bg.inputs['Color'])
 from mathutils import Vector
 L=bpy.data.lights.new('Sunbreak • four o’clock','SUN');L.energy=1.528;L.angle=.132;L.color=(1,.838,.668)
 light=bpy.data.objects.new('Sunbreak',L);light.location=(4,-12,17)
 light.rotation_euler=Vector((.379,.691,-.583)).to_track_quat('-Z','Y').to_euler();scene.collection.objects.link(light)
 if not fixture:return sky
 P=bpy.data.lights.new('Octagonal lamp','POINT');P.energy=18.8;P.color=(1,.572,.24);P.shadow_soft_size=.26
 lantern=bpy.data.objects.new('Lantern glow',P);lantern.location=(11.217,-1.312,4.581);scene.collection.objects.link(lantern)
 return sky
