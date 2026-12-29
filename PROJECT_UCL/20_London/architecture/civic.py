"""Temporary public installation, Wilkins west façade.

Dimensions come from the joint fit in survey/portico.json, grade C. The four
cameras are retained in Blender, not as projections. The alternative model
of the quadrangle without temporary installations uses the BANNERS control.
"""
from pathlib import Path
from math import *
import numpy as np,random,json,geo,sys
from geo import mesh,box,beam,cyl,sphere,group
from campus_api import camera,CAMERAS
D=Path(__file__).resolve().parents[1]
fit=json.loads((D/'survey/portico.json').read_text())
RW,RH,YEAR,MW,GLX,GLY,_,__,___=fit['adopted']
COL='02 Wilkins / '
PALETTE=dict(parade='431346',iris200='A888B6',tab200='B087C2',enamel200='FEFEFC',
  base200='404047',bracket200='646269',seam200='37213D',loop200='8D8580',act200='393736',memInk='474138')
PALETTE.update({'printed%02d'%i:('4D246F'if i%2 else '8F6EB2')for i in range(9)})
PITCH=2.54
def inscription():
 # The grille and flanking upright joints follow the corrected tablet, so
 # the edit changes all views consistently.
 for key,(v,i,f,n)in list(geo.DATA.items()):
  if not key[1].endswith('Return flights and cenotaph'):continue
  pts=np.frombuffer(v,dtype='f4').reshape(-1,3)
  u,y,h=pts.T
  q=(abs(abs(u)-2.073)<.006)&(y< -9.153)&(y> -9.179)&(h>2.049)&(h<2.7)
  u[q]*=MW
 for i,(p,g,n,txt,ctr,sz,m,rot,kw)in enumerate(geo.TEXT):
  if not n.startswith('War memorial /'):continue
  geo.TEXT[i]=(p,g,n,txt,ctr,sz,'memInk',rot,dict(extrude=.0011,bevel=.00062))
def letters():
 from portico import arc,xzrelief
 group(COL+'08 Bicentenary freestanding sign')
 z=.057;rx=1.228*RW;rz=1.228*RH;t=.338
 box('Aluminium sill',(.001,YEAR+.158,.029),(7.628*RW,.459,.055),'base200',bevel=.005)
 for j in range(-8,9):
  x=.437*j
  for y in (YEAR-.033,YEAR+t+.022):
   cyl('Baseplate washer',(x,y,z),.0201,.003,'bracket200',12)
   cyl('Hex bolt',(x,y,z+.006),.013,.012,'base200',6)
 def solid(poly,m='parade',d=t,offset=0,b=.004):
  xzrelief('Painted box letter',[(xx*rx,h*rz+z)for xx,h in poly],YEAR+offset,d,m,b)
 # Round-bottomed U, open C and a square L. Each return has physical thickness.
 solid([(-3.049,1),(-2.756,1)]+arc(-2.599,.448,.157,pi,tau,47)+[(-2.442,1),(-2.149,1)]+arc(-2.599,.45,.45,tau,pi,83))
 solid(arc(-1.669,.5,.495,.221,tau-.221,109)+arc(-1.669,.5,.194,tau-.53,.53,51))
 solid([(-1.182,.0),(-1.182,.996),(-.885,.996),(-.885,.27),(-.631,.27),(-.631,0)])
 solid([(-.627,.0),(-.627,1),(.357,1),(.357,0)],'tab200')
 top=[(-.61,.476),(-.302,.603),(-.302,.672)]+arc(-.135,.673,.142,pi,.0,36)+[(.032,.672),(.032,.603),(.34,.476),(.34,.354),(-.61,.354)]
 solid(top,'enamel200',.0061,-.006,.0011)
 solid([(-.157,.798),(-.153,.902),(-.135,.935),(-.117,.902),(-.113,.798)],'enamel200',.007,-.006,.0012)
 for j in range(6):
  x=-.61+j*.1741
  solid([(x,.008),(x,.354),(x+.0795,.354),(x+.0795,.008)],'enamel200',.007,-.006,.0011)
 # The front of the 2 is one unbroken outline, including the tangential return.
 solid(arc(.661,.711,.284,pi,-.738,72)+[(.490,.095),(.946,.095),(.946,.006),(.378,.006),(.378,.092)]+arc(.661,.711,.195,-.738,pi,58),'iris200')
 for cx in (1.434,2.432):
  n=112;vs=[];fs=[]
  for yy in (YEAR,YEAR+t):
   for r in (.497,.414):
    vs.extend([(rx*(cx+r*cos(i*tau/n)),yy,z+rz*(.501+r*sin(i*tau/n))) for i in range(n)])
  for j in range(n):
   k=(j+1)%n
   fs.extend([(j,k,k+n,j+n),(j+3*n,k+3*n,k+2*n,j+2*n),(j,j+2*n,k+2*n,k),(j+n,k+n,k+3*n,j+3*n)])
  mesh('Rolled metal numerals',vs,fs,'iris200',False,.0043)

Z=8.862;W=1.431;H=4.073
def linen(j,u,v):
 # Turned hems, local diagonal tension and the slack at mid-span. The edge
 # cords sit outside the curved cloth and do not travel with a standing wave.
 x=(j-4)*PITCH+(u-.5)*W
 rise=Z+v*H
 a=sin(pi*u);b=sin(pi*v)
 seam=.0025*(exp(-min(u,1-u)*133)+exp(-min(v,1-v)*221))
 dy=-a*b*(.023+.017*sin(u*18.2+2.52*v+j*1.63))-.005*a*sin(v*4+1.78*j)-.002*b*sin(15.36*pi*v+j)
 dy+=.002*a*sin(35.38*v+u*14.9+j)+.003*b*sin(86*u+4*v)+seam
 return (x+.0024*sin(v*18.+j)*b,.139+dy,rise-.006*a*(.7+.3*b))
def eyelet(x,y,z):
 n,k=12,5;v=[];f=[]
 for i in range(n):
  a=i*tau/n
  for h in range(k):
   b=h*tau/k
   v.append((x+cos(a)*(.013+.003*cos(b)),y-.003*sin(b),z+sin(a)*(.013+.003*cos(b))))
   ii=(i+1)%n;l=(h+1)%k
   f.append((i*k+h,ii*k+h,ii*k+l,i*k+l))
 mesh('Nickel eyelet',v,f,'loop200',True)
def textiles():
 group(COL+'09 UCL200 hangings')
 for j in range(9):
  M,N=36,87
  vs=[linen(j,u/M,v/N)for v in range(N+1) for u in range(M+1)]
  fs=[(a,a+1,a+M+2,a+M+1)for a in range(N*(M+1))if a%(M+1)<M]
  mesh('Laced exhibition banner %02d'%(j+1),vs,fs,'printed%02d'%j,True)
  x=(j-4)*PITCH;r=.84
  for s in (-1,1):
   y=.149;L=x+s*r
   beam('Black sleeve',(L,y,Z-.155),(L,y,Z+H+.165),.0172,'act200',12)
   z=Z+(.5+.5*s)*H+.126*s
   beam('Black tube',(x-r-.058,y,z),(x+r+.058,y,z),.021,'act200',12)
   for i in range(13):
    v=(i+.29)/12.58
    xx,yy,zz=linen(j,.5+s*(.5-.021),v)
    eyelet(xx,yy-.003,zz)
    for a in (-1,1):beam('Cotton twine',(xx,yy-.004,zz),(L,y,zz+a*.16),.0044,'seam200',5)
   for i in range(5):
    xx,yy,zz=linen(j,(i+.192)/4.384,.5+s*(.5-.007))
    eyelet(xx,yy-.003,zz)
    for a in (-1,1):beam('Herringbone ties',(xx,yy-.003,zz),(xx+.105*a,y,z),.0043,'act200',5)
   for a in (-1,1):
    zz=Z+(.5+a*.5)*H+.126*a
    beam('Collar',(L,y,zz-.047),(L,y,zz+.047),.026,'bracket200',8)
    beam('Tie fastener',(L,y,zz),(x+s*.949,y+.062,zz+.067*a),.008,'bracket200',7)
    if a>0:beam('Upper backstay',(L,y,zz),(x+s*.915,.466,14.58),.0059,'act200',6)
def prepare():
 import portico
 old=portico.lamps
 def globe(x,y,z):
  if abs(y+8.69)<.01:x=copysign(GLX,x);y=GLY
  old(x,y,z)
 portico.lamps=globe
 def campaign():letters();textiles()
 portico.campaign=campaign
def build():
 inscription()
 for j,(k,q) in enumerate(fit['views'].items()):
  v=290+j
  camera(v,'Photo study · '+k,q['eye'],q['target'],q['lens'])
  CAMERAS[v].update(shift=q['sy'],roll=q['roll'],source=k)
 for i,name,p,t,mm,shift in [
 (294,'Laced cloth',(-5.826,-7.731,11.917),(-1.924,.0,11.003),83.,0.),
 (295,'Portico lettering',(-4.677,-16.195,.852),(-.9,-11.8,.795),43.,.031),
 (296,'Architecture of the order',(-.508,-5.64,11.423),(1.33,-.1,13.692),72.,.043),
 (297,'Quadrangle at four',(-.07,-52.685,1.712),(-.07,-.04,1.712),36.,.197),
 (298,'Eight metres above the quad',(7.551,-37.513,7.042),(-1.227,.214,8.79),33.,.058),
 (299,'West flight',(-13.177,-17.925,1.42),(-4.381,-3.172,3.507),37.,.028)]:
  camera(i,name,p,t,mm);CAMERAS[i]['shift']=shift

def apply_materials():
 import bpy
 from masonry import Surface
 for j in range(9):
  m=bpy.data.materials.get('printed%02d'%j)
  if not m:continue
  ob=next(o for o in bpy.data.objects if o.get('finish')==m.name)
  # Layout is generated from the topological grid. No projected image.
  me=ob.data;tex=me.uv_layers.new(name='Millimetre cloth')
  links=np.empty(len(me.loops),'i4');me.loops.foreach_get('vertex_index',links)
  uv=np.column_stack([(links%37)/36,(links//37)/87]).astype('f4')
  tex.data.foreach_set('uv',uv.ravel())
  f=Surface(m)
  pr=f.n('TexImage',-380,570,'Printed face')
  loc=D/'textures/hangings'/('%02d.png'%(j//2 if j%2==0 else 5))
  pr.image=bpy.data.images.load(str(loc),check_existing=True)
  pr.image.name='West Front · panel '+loc.stem
  pr.interpolation='Linear'
  t=f.n('TexCoord',-931,291,'Unrolled UV')
  f.connect(pr.inputs[0],t.outputs['UV'])
  yarn=f.noise(f.p,379.,1.25,-454,139,'Poplin')
  bump=f.bump(yarn,.13,.00034,434,-129,'Cotton')
  # Ink shadows have a deeper key than the slightly glossy polyester white.
  luma=f.n('RGBToBW',-39,1124,'Printed ink density')
  f.connect(luma.inputs[0],pr.outputs[0])
  dyeLoad=f.map(luma.outputs[0],.035,.69,.541 if j%2 else .603,1.,208,1311,'Substrate scattering',True)
  dyeColour=f.mix(.763,pr.outputs[0],dyeLoad,881,915,'Print and substrate','MULTIPLY')
  f.set(Base_Color=dyeColour,Roughness=.681,Normal=bump,Sheen_Weight=.082,Sheen_Roughness=.45)
  dye=f.n('BsdfTranslucent',1703,73,'Transmitted pigment')
  f.connect(dye.inputs[0],dyeColour)
  mix=f.n('MixShader',2109,331,'Fabric transmission')
  f.inputs(mix,.081,f.bsdf.outputs[0],dye.outputs[0]);f.connect(f.out.inputs['Surface'],mix.outputs[0]);f.out.location=(2351,330)
  ob['reference']='UCL Bicentennial, observed spring 2026. Original print study at 720 × 2048.'
 for k in ['parade','iris200','tab200','enamel200','base200','bracket200','act200','loop200','seam200','memInk']:
  m=bpy.data.materials.get(k)
  if not m:continue
  b=Surface(m)
  fine=b.noise(b.p,147.,2.23,-734,52,'Pigment breakup')
  raw=k in ('parade','iris200','tab200','enamel200')
  q=b.map(fine,.218,.784,.207 if raw else .374,.281 if raw else .599,181,316,'Paint shine')
  normal=b.bump(fine,.074,.00021,275,-27,'Orange peel')
  base=b.c
  if k in ('enamel200','tab200'):
   # Distinct appearances recorded 27 April and 12 August. It is unknown
   # whether these are different finishes or the result of reflections.
   flip=b.knob('April face',0.,-866,748)
   april=(.177,.112,.228,1.)if k=='enamel200'else(.923,.938,.945,1.)
   base=b.mix(flip,base,april,133,833,'Documentary colour')
  b.set(Base_Color=base,Metallic=.269 if raw else (0 if k=='memInk'else .675),Roughness=q,Normal=normal,Coat_Weight=.391 if raw else .062,Coat_Roughness=.127)
 # Match the observed 4 centred lines on the tablet, with their own width.
 obs=[o for o in bpy.data.objects if o.name.startswith('War memorial / line')and o.type=='FONT']
 if obs:
  bpy.context.view_layer.update()
  for o in obs:
   w,h,_=tuple(o.dimensions)
   if w>.02:o.scale.x=(4.14*MW-.078)/w
   if h>.01:o.scale.y=.103/h
def animate(s,cam,report):
 import bpy
 # Modest cloth breathing. All four edges are firmly tied. Two independent
 # cyclic modes share a material point with the actual printed labels.
 for ob in bpy.data.objects:
  if not ob.name.startswith('Laced exhibition'):continue
  j=int(ob.get('finish')[-2:])
  ob.shape_key_add(name='Restrained',from_mix=False)
  xyz=np.array([v.co[:]for v in ob.data.vertices],dtype=np.float32)
  u=(xyz[:,0]-(j-4)*PITCH)/W+.5;v=(xyz[:,2]-Z)/H
  for k in range(2):
   T=82+3*j if k==0 else 43+j*2
   seq=ob.shape_key_add(name='Westerly %d'%(k+1),from_mix=False);seq.slider_min=-1.25;seq.slider_max=1.25
   wave=xyz.copy()
   wave[:,1]+=(.023 if k==0 else .0098)*np.sin(pi*u)*np.sin(pi*v)*np.cos(u*4+k*3.12+v*(3.+6.*k)+j*.448)
   seq.data.foreach_set('co',wave.ravel())
   for h in range(13):
    seq.value=sin(h*tau/12+k*.64+j*.421);seq.keyframe_insert(data_path='value',frame=1+T*h/12,group='Taut cloth')
  for lay in ob.data.shape_keys.animation_data.action.layers:
   for st in lay.strips:
    for bag in st.channelbags:
     for cr in bag.fcurves:cr.modifiers.new('CYCLES')
 report['photo_resection']={k:{v:q[v]for v in ('median_px','rms_px','dims')}for k,q in fit['views'].items()}

