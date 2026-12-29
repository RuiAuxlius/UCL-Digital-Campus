"""Tools, tooling marks and conservation work on Wilkins' Portland orders.
The 2026 view is predominantly light stone. The residues are patchy, with
denser runs below drip edges and small areas of dark sulphation in recesses.
"""
from math import *
import random,geo,numpy as np
from geo import box,beam,cyl,sphere,mesh
import portico
from campus_api import CAMERAS,camera
from masonry import Surface
PALETTE=dict(tabletStone='BDB5A4',memInk='333125',lampGlobe='C5D2DC',lampCap='393732',
  brushedLead='666664',soffitGold='907654',patchMortar='B2A796',
  northLamp='DDD6D0',arcadeRoof='5E8B84')
SWATCH={'stone':'C7C0AF','trim':'D0C5B3','pale':'DBD2C1','granite':'918773','step':'BAAE98','soot':'918574'}
ZONES=('flute','dado','carving','attic')
for code in ZONES:
 for k,v in SWATCH.items():PALETTE[code+'_'+k]=v
def zone(g,p):
 if p and p.startswith('W01 ·'):return 'flute'
 if g.startswith('02 Wilkins / 01 Return'):return 'dado'
 if g.startswith('02 Wilkins / 04 Pediment'):return 'carving'
 if g.startswith(('02 Wilkins / 05 Drum','02 Wilkins / 06 Lantern')):return 'attic'
 return ''
def prepare():
 globe=portico.lamps
 def light(x,y,z):
  orig=portico.sphere
  def opal(n,c,d,m,*args,**kw):
   if n!='Opal sphere':return orig(n,c,d,m,*args,**kw)
   xx,yy,zz=c
   orig(n,c,d,'lampGlobe',38,23)
   for r,h in [(.108,-.107),(.087,-.126)]:geo.torus('Globe ferrule',(xx,yy,zz+h),r,.0076,'lampCap',28,6)
   beam('Internal stem',(xx,yy,zz-.142),(xx,yy,zz-.043),.024,'lampCap',12)
   orig('Internal light',(xx,yy,zz-.023),(.054,.054,.062),'glow',16,9)
  portico.sphere=opal;globe(x,y,z);portico.sphere=orig
 portico.lamps=light
def build():
 from lapidary import cut
 from civic import MW
 cut(2.072*MW)
 # Regroup before compilation to avoid artificial bed joints on a fluted surface.
 for key in list(geo.DATA):
  p,g,m,s,b=key;z=zone(g,p)
  if z and m in SWATCH:
   new=(p,g,z+'_'+m,s,b)
   assert new not in geo.DATA
   geo.DATA[new]=geo.DATA.pop(key)
  if m=='lead'and z=='attic'and not s:
   geo.DATA[p,g,'brushedLead',s,b]=geo.DATA.pop(key)
 repair()
 for idn,n,pos,tgt,mm in [(730,'Cut letters, four courses',(-1.956,-11.053,2.281),(-1.1,-9.182,2.364),57.),
  (731,'West nosing',(-9.931,-14.131,.554),(-6.99,-9.718,1.048),70),
  (732,'Lantern and lead',(-18.94,-18.6,26.131),(-.412,14.76,25.648),83.5),
  (733,'Opal glass',(-8.138,-11.487,5.053),(-6.67,-8.43,5.18),73.)]:
  camera(idn,n,pos,tgt,mm);CAMERAS[idn]['focus']=dist(pos,tgt);CAMERAS[idn]['aperture']=8.1
def repair():
 geo.group('02 Wilkins / 10 Flashings and spot repairs')
 rng=random.Random(546784)
 # A few Dutchmen and hairline repointing runs on the wide front pier.
 for i in range(23):
  sign=rng.choice([-1,1]);x=sign*rng.uniform(1.89,5.443)
  z=rng.choice([1.12,1.71,2.30])
  w=rng.uniform(.041,.147);h=rng.uniform(.012,.057)
  box('Lime mortar stop',(x,-9.167,z-h*.5),(w,.005,h),'patchMortar',bevel=.0008)
 for x in [-5.08,-3.52,-1.961,-.391,.811,2.361,3.911,5.22]:
  box('Coping seam',(x,-9.301,2.9),(.005,.007,.185),'soot')
  box('Coping turn',(x,-9.083,2.991),(.005,.401,.007),'patchMortar')
 # Folded joints and copper saddle-clips follow the raking lead cover.
 slope=atan2(2.50,12.52)
 for s in (-1,1):
  for i in range(18):
   x=s*(i+.14)*12.51/18;z=19.489-abs(x)*2.5/12.52
   box('Turned flashing',(x,-1.003,z),(.029,.672,.019),'brushedLead',(0,s*slope,0))
   box('Front lip',(x,-1.331,z-.037),(.033,.021,.099),'brushedLead',(0,s*slope,0))
  for a in range(8):
   x=s*(a*1.471+.659)
   box('Cramp',(x,-1.099,16.708),(.051,.113,.034),'soffitGold')
def mineral(mat,k):
 f=Surface(mat)
 zone,sep,kind=k.partition('_')
 # In particular, never feed a cylindrical order into an axis-aligned brick grid.
 f.stone(k)
 def prior(pin):
  a=f.bsdf.inputs[pin]
  return a.links[0].from_socket if a.is_linked else a.default_value
 base=prior('Base Color')
 sk=f.p;N=f.normal
 x,y,z=f.xyz(sk,-2733,1925)
 m=zone in ('dado','tabletStone');cap=zone in ('flute','carving')
 stone=f.vector(sk,(1.147,.896,.738),-2713,2421,'Mineral beds')
 cloud=f.noise(stone,3.16,4.643,-2500,2382,'Calcite',.716)
 cloud=f.map(cloud,.252,.675,.556,1.17,-2189,2551,'Crystal clusters')
 tint=f.mix(.592 if m else .382,base,cloud,-942,2095,'Pale islands','MULTIPLY')
 g=f.vector(sk,(1.,1.,.192),-2674,3226,'Downward flow')
 soak=f.noise(g,2.856,4.35,-2387,3301,'Seepage',.599)
 wet=f.map(soak,.232,.635,.837,.022,-2115,3422,'Old runs')
 d=f.noise(stone,11.46,5.973,-2451,2926,'Water spots',.756)
 bloom=f.map(d,.167,.576,.975,.0,-2184,3054,'Salt deposits')
 w=f.calc('MULTIPLY',wet,bloom,-1802,2739,'Wet deposits')
 basew=f.map(z,.434,3.176,1.,.252,-1517,3081,'Water table')
 if not m:basew=f.map(z,11.97,13.94,.212,.887,-1507,3316,'Undercut ornaments')
 scale=f.calc('MULTIPLY',w,basew,-1265,2951,'Spotting')
 paint=f.mix(scale,tint,(.526,.351,.204,1),-669,2435,'Oxidised iron','MULTIPLY')
 # Fine fissures at a real world scale of approximately 2 m across the map.
 UV=f.vector(sk,(.501,.501,.501),-2678,-1701,'Planar tooling')
 split=f.tex('sandstone_cracks_Displacement',UV,-2305,-1554,True,True)
 joint=f.map(split,.151,.49,.613,1.,-1374,-1654,'Micro-fissures')
 paint=f.mix(.54 if m else .243,paint,joint,-220,2111,'Open grain','MULTIPLY')
 nosing=f.bump(split,.399 if m else .287,.0058,-296,-1415,'Stone particles',prior('Normal'))
 if cap:
  # A short ambient ray only on carved stone. This perturbs the dirt mask,
  # not the bounced irradiance, and leaves clean protruding detail in relief.
  ao=f.n('AmbientOcclusion',-1724,4201,'Weather sheltered by deep cutting')
  ao.samples=4;ao.inputs['Distance'].default_value=.086
  grime=f.map(ao.outputs['AO'],.024,.729,.749,.013,-1254,4154,'Soot in the recesses',True)
  paint=f.mix(grime,paint,(.125,.098,.074,1),356,2491,'Black crust on carved work','MULTIPLY')
 if m:
  # Wash down the face beneath ledges. Slight variation remains across each stone.
  cov=f.map(z,1.,2.91,.47,.08,-1067,3495,'Rising damp')
  q=f.calc('MULTIPLY',wet,cov,-874,3494,'Historic seepage')
  paint=f.mix(q,paint,(.336,.242,.189,1),81,2959,'Oxide at plinth','MULTIPLY')
 if zone=='flute':
  heights=f.calc('DIVIDE',z,7.437/9,339,3629)
  h=f.calc('FLOOR',f.calc('SUBTRACT',heights,(5.445+.577)/(7.437/9),529,3629),None,739,3629,'Column drums')
  rings=f.map(f.calc('SINE',f.calc('MULTIPLY',h,36.573,709,3329),None,911,3366),-1.,1.,.954,1.042,1102,3412)
  paint=f.mix(.91,paint,rings,1279,2919,'Selected blocks','MULTIPLY')
 f.set(Base_Color=paint,Normal=nosing)
 return f
def apply_materials():
 import bpy
 for m in list(bpy.data.materials):
  k=m.name
  if k=='tabletStone'or k.startswith(tuple(z+'_'for z in ZONES)):mineral(m,k)
  elif k=='lampGlobe':
   f=Surface(m)
   mask=f.n('Fresnel',-331,643,'Blown shell')
   mask.inputs[0].default_value=1.49
   q=f.map(mask.outputs[0],.031,.791,.234,.862,87,891)
   t=f.n('BsdfTransparent',1122,10);t.inputs[0].default_value=(.678,.75,.812,1)
   f.set(Base_Color=(.79,.845,.91,1),Metallic=.489,Roughness=.089,Coat_Weight=.351,Coat_Roughness=.047)
   mix=f.n('MixShader',2111,831);f.inputs(mix,q,t.outputs[0],f.bsdf.outputs[0]);f.out.location=(2321,869)
   f.connect(f.out.inputs[0],mix.outputs[0])
  elif k=='brushedLead':
   f=Surface(m)
   sheen=f.noise(f.p,45.,4,-1271,467,'Weathering')
   rough=f.map(sheen,.211,.694,.264,.621,-947,385,'Patina')
   f.set(Base_Color=f.c,Metallic=.869,Roughness=rough,Normal=f.bump(sheen,.172,.0014,379,0,'Grain'))

