"""Replacement botanical geometry for accessible park borders.
Shapes are horticultural interpretations, not a planting inventory."""
from math import *
from random import Random
from mathutils import Vector
from geo import mesh,group,prototype,beam,sphere
import geo
from arbor import Z,X,Y,radial,loft
from masonry import Surface
PALETTE=dict(hedgeShade='28381B',hedgeMoss='4E6B38',hedgeFlower='789447',
 hedgeBriar='536621',hedgePale='A3AB42',hedgeShoot='647139',hedgeSepal='384721',hedgeBark='4F3929',
 roseLemon='EFDCBC',roseCameo='BF6260',rosePollen='D9A437',roseSea='B92934',roseUrn='C95F23',
 roseWhite='E4DEC9',roseCopper='D93824',roseDry='893928',roseHeart='6B2227')
GREEN=('hedgeShade','hedgeMoss','hedgeFlower','hedgeBriar','hedgePale')
def leaf(p,az,L,r,up=.3,salt=0):
 # Folded leaflets with a central rib and a darker abaxial facet.
 u=radial(az);v=Z.cross(u);h=up+r.uniform(-.44,.37)
 tilt=r.uniform(-1.01,.87);a=u*cos(h)+Z*sin(h);t=(u*-sin(h)+Z*cos(h))
 b=v*cos(tilt)+t*sin(tilt)
 w=a.cross(b);s=L*r.uniform(.261,.428)
 R=r.uniform(.83,1.17)
 verts=[p,p+a*L*.366-b*s*.912,p+a*.706*L-b*s*.673+w*.061*L,p+a*L*R+w*r.uniform(-.13,.15)*L,
  p+a*.698*L+b*s*.687,p+a*.349*L+b*s*.852+w*.033*L,p+a*L*.541+w*.109*L]
 mat=GREEN[min(4,max(0,int(2.171+r.gauss(.0,1.17)+salt)))]
 mesh('Leaflet',verts,[(0,1,2,6),(6,2,3,4),(0,6,4,5)],mat,True)
def bloom(p,r,L,color,rose):
 v=radial(r.random()*tau);k=r.uniform(.046,1.02)
 w=Z*cos(k)+v*sin(k);u=Z.cross(v)
 phi=r.random()*6.28
 if rose:
  layers=[(7,1.,.51),(5,.738,.696),(4,.459,.724)]
 else:layers=[(9,1.,.316)]
 for layer,(n,R,h)in enumerate(layers):
  for b in range(n):
   # Roughly helical overlapping petals. The rim curves back and down.
   a=b*tau/n+phi+.366*layer
   t=u*cos(a)+w.cross(u)*sin(a);s=w.cross(t)
   l=R*L*r.uniform(.871,1.128)
   m=l*(.536+.115*layer)if rose else l*.308
   high=h*L*r.uniform(.883,1.197)
   verts=[p+w*(.06*L*layer),p+t*.563*l-s*.736*m+w*high*.527,p+t*.962*l-s*.685*m+w*high*.872,
    p+t*l+w*high*1.019,p+t*l*.859+s*.765*m+w*high*.92,p+t*l*.459+s*.913*m+w*high*.671,p+t*l*.511+w*high*.379]
   mesh('Ruffled petal',verts,[(0,1,2,6),(6,2,3),(6,3,4),(6,4,5,0)],color,True)
 if not rose:sphere('Pollen',p+w*.18*L,(L*.239,L*.239,L*.219),'rosePollen',6,3)
def rose(seed,colour):
 r=Random(8103+seed)
 for j in range(14):
  az=j*2.4+r.uniform(-.39,.28);L=r.uniform(.173,.476);h=r.uniform(.274,.771)
  root=radial(az)*L*.471;end=radial(az)*L+Z*h
  bend=root.lerp(end,.526)+radial(az+.547)*.077
  loft([root,bend,end],[.009,.006,.003],4,r,'hedgeBark')
  for i in range(5):
   a=az+2.398*i;run=r.uniform(.109,.234)
   st=root.lerp(bend,.474)if i==0 else bend.lerp(end,(i-1)/3.31)
   p=st+radial(a)*run+Z*r.uniform(-.063,.084)
   beam('Dog rose',st,p,.0032,'hedgeShoot',4,.001)
   for k in range(7):
    leaf(st.lerp(p,.151+.137*k),a+(-1)**k*1.143 if k<6 else a,.087*r.uniform(.764,1.245),r,.142 if k<6 else .419,(i-3.)*.476)
   if i==4 and j%3==0:bloom(p,r,.042,colour,True)
  if j%4!=2:bloom(end,r,r.uniform(.043,.075),colour,True)
def border(seed,colour):
 r=Random(8612+seed)
 for i in range(28):
  p=Vector((r.uniform(-.673,.673),r.uniform(-.42,.42),.0));a=r.random()*tau
  v=p+radial(a)*.137+Z*r.uniform(.218,.474);beam('Floral stem',p,v,.0041,'hedgeShoot',4,.002)
  for k in range(11):leaf(p.lerp(v,.072*k+.108),a+2.4*k,r.uniform(.11,.175),r,.6,k*.114-.821)
  if i%2:bloom(v,r,r.uniform(.039,.067),colour,False)
def briar():
 r=Random(9881)
 for j in range(13):
  v=Vector((r.uniform(-.61,.622),r.uniform(-.375,.375),.0));p=v*.431
  t=v+Z*r.uniform(.446,.987);beam('Evergreen branch',p,t,.017,'hedgeBark',6,.006)
  for k in range(11):
   st=p.lerp(t,.26+k*.071);a=k*2.4+1.74*j;end=st+radial(a)*r.uniform(.155,.396)+Z*r.uniform(-.051,.142)
   beam('Box shoot',st,end,.0042,'hedgeShoot',4,.0013)
   for i in range(8):leaf(st.lerp(end,.191+i*.111),a+(-1)**i*.946,r.uniform(.091,.147),r,.57,k*.104-1.19)
def build():
 refs={n for p,g,n,*rest in geo.REFS}
 for name in sorted(refs):
  if not name.startswith(('QS | roses ','SQ | border ','SQ | briar')):continue
  for k in list(geo.DATA):
   if k[0]==name:del geo.DATA[k]
  with prototype(name):
   if 'roses' in name:
    i=int(name[-1]);rose(i,('roseSea','roseLemon','roseCameo')[i])
   elif 'border' in name:
    i=int(name[-1]);border(i,('roseUrn','roseWhite','roseCopper')[i])
   else:briar()
def apply_materials():
 import bpy
 for k in GREEN+('roseLemon','roseSea','roseCameo','roseCopper','roseWhite','roseUrn'):
  m=bpy.data.materials.get(k)
  if not m:continue
  f=Surface(m)
  n=f.noise(f.p,3.536,3.3,-1823,347,'Horticultural variation')
  b=f.map(n,.211,.776,.421,1.246,-1351,366)
  c=f.mix(.828,f.c,b,-674,693,'Verge','MULTIPLY')
  if k in GREEN:
   fall=f.knob('Autumn blend',0,-1673,732)
   c=f.mix(f.calc('MULTIPLY',fall,.437,-771,269),c,(.226,.171,.039,1),-19,713,'Late leaves')
  c=f.snow(c)
  f.set(Base_Color=c,Roughness=.548,Specular_IOR_Level=.318)
  tr=f.n('BsdfTranslucent',1680,63,'Thin veins')
  f.connect(tr.inputs[0],c);m=f.n('MixShader',2073,336,'Raking light')
  f.inputs(m,.219,f.bsdf.outputs[0],tr.outputs[0]);f.out.location=(2304,438);f.connect(f.out.inputs[0],m.outputs[0])
 for k in ('qsGrass','sqLawn','sqPeat'):
  m=bpy.data.materials.get(k)
  if not m:continue
  f=Surface(m)
  uv=f.vector(f.p,(.473,.473,.473),-2333,986,'Cropped turf')
  a=f.tex('sparse_grass_Diffuse',uv,-1721,1012,False,True)
  d=f.tex('sparse_grass_Displacement',uv,-1718,437,True,True)
  n=f.noise(f.p,.438,4.275,-1572,7,'Shaded lawn')
  tone=f.mix(n,(.043,.051,.017,1),(.198,.291,.05,1),-867,334,'Grass cover')
  col=f.mix(.617 if k!='sqPeat'else .168,a,tone,15,818,'Understorey')
  col=f.mix(.534,col,d,342,645,'Shade','MULTIPLY')
  f.set(Base_Color=f.snow(col),Roughness=.893,Normal=f.bump(d,.748,.057,549,-56))

