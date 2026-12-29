"""A second exterior reading of the upper and lower border of the JBR
photograph. Set it out on separate layers so the 016 interpretation and
the historical extent can be compared. Only for the study model.
"""
import bpy, math, numpy as np
from mathutils import Vector
from collections import defaultdict
from random import Random
from math import cos,sin,pi,sqrt
from finishes16 import solid,bs,surface,color,tint,noise,bind,flat
from refit16 import groups,world,write
TAU=math.tau
class Pieces:
 def __init__(self,collection):
  self.col=collection
  self.meshes=defaultdict(lambda:([],[],[])); self.count=0
 def add(self,name,vertices,faces,mat):
  v,f,a=self.meshes[name];idx=len(v)
  v+=vertices
  f.extend([tuple(idx+i for i in face)for face in faces])
  a.extend([mat]*len(faces));self.count+=1
 def draw(self):
  for name,(v,f,m)in self.meshes.items():
   mesh=bpy.data.meshes.new('VF / '+name)
   mesh.from_pydata(v,[],f)
   ids={t:i for i,t in enumerate(dict.fromkeys(m))}
   for t in ids:mesh.materials.append(t)
   mesh.polygons.foreach_set('material_index',np.array([ids[t] for t in m],dtype=np.int32))
   assert not mesh.validate(verbose=False,clean_customdata=False),name
   mesh.update()
   model=bpy.data.objects.new('VF / '+name,mesh);self.col.objects.link(model)
  return self.count
 def outline(self,name,x,X,pts,m):
  assert X>x
  if sum(a*d-b*c for (a,b),(c,d) in zip(pts,pts[1:]+pts[:1]))<0:pts=pts[::-1]
  v=[(q,u,h) for q in(x,X)for u,h in pts];n=len(pts)
  faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n)for i in range(n)]
  self.add(name,v,faces,m)
 def slab(self,name,x,X,y,Y,z,Z,m):
  assert y<Y and z<Z,(name,y,Y,z,Z)
  self.outline(name,x,X,[(y,z),(Y,z),(Y,Z),(y,Z)],m)
 def bow(self,name,x,X,u,z,r,R,m,n=36,a=0.,b=pi,gap=0.):
  def at(i,t):return (u+t*cos(i),z+t*sin(i))
  for k in range(n):
   p=a+(b-a)*k/n+gap;q=a+(b-a)*(k+1)/n-gap
   self.outline(name,x,X,[at(p,r),at(p,R),at(q,R),at(q,r)],m[k%len(m)] if isinstance(m,list)else m)
 def bar(self,name,x,X,u,z,r,R,a,b,m):
  c=cos(a);s=sin(a)
  self.outline(name,x,X,[(u+t*c-h*s,z+t*s+h*c)for t,h in ((r,-b),(R,-b),(R,b),(r,b))],m)
 def pipe(self,name,start,end,r,R,m,n=8):
  a,b=Vector(start),Vector(end)
  d=(b-a).normalized();l=d.orthogonal().normalized();e=d.cross(l)
  v=[tuple(p+h*(l*cos(TAU*i/n)+e*sin(TAU*i/n)))for p,h in [(a,r),(b,R)]for i in range(n)]
  f=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n)for i in range(n)]
  self.add(name,v,f,m)
def swatch(name,c):
 m=solid(name,c,.716)
 p=bs(m);t=m.node_tree
 q=t.nodes.new('ShaderNodeNewGeometry');q.location=(-1250,190)
 n=noise(t,q,2.39,5.2,.255,(-1000,250),'Rain')
 fine=noise(t,q,174.3,2.4,.04,(-1000,-48),'Crushed lime')
 mix=t.nodes.new('ShaderNodeMixRGB');mix.location=(-744,279)
 mix.inputs[0].default_value=.326
 bind(t,n,'Fac',mix,1);bind(t,fine,'Fac',mix,2)
 a=t.nodes.new('ShaderNodeMapRange');a.location=(-559,291)
 for i,x in enumerate((.289,.711,.4,1.326),1):a.inputs[i].default_value=x
 bind(t,mix,0,a,0)
 mat=t.nodes.new('ShaderNodeMixRGB');mat.blend_type='MULTIPLY';mat.location=(-334,461)
 mat.inputs[0].default_value=1
 mat.inputs[1].default_value=flat(color(c))
 bind(t,a,0,mat,2);bind(t,mat,0,p,'Base Color')
 b=t.nodes.new('ShaderNodeBump');b.location=(-449,-84)
 b.inputs['Strength'].default_value=.381;b.inputs['Distance'].default_value=.00187
 bind(t,fine,'Fac',b,'Height');bind(t,b,'Normal',p,'Normal')
 return m
def register(s,title,colname):
 col=bpy.data.collections.new(title);col.color_tag=colname
 s.collection.children.link(col);return Pieces(col)
def parapet(s):
 t=register(s,'Terrace   /   High fanlights • facade study','COLOR_03')
 t.col['Notes']='High exterior tracery, independently inferred from the upper margin of the published photograph. No interior dimensions derived from it.'
 stock=[swatch('London stock '+str(i),c)for i,c in enumerate(['B79C65','B2986C','B09263','978155','9E8563','B29569','BAA077'])]
 trim=[swatch('Lime '+str(i),c)for i,c in enumerate(['CABD9E','BFB696','CDC0A4','B3A187'])]
 mortar=swatch('Dust','77654D')
 lead=swatch('Oxidised zinc','635F52')
 arris=swatch('Portland','D0C6AC')
 rust=solid('Fluted rondel','947F61',.77)
 iron=solid('Georgian iron','E2DAC2',.347,.216)
 soot=swatch('Carbon bloom','584D3F')
 pane=solid('Secondary pane','516268',.137,.366)
 p=bs(pane);p.inputs['Coat Weight'].default_value=.93;p.inputs['Coat Roughness'].default_value=.044
 p.inputs['Coat IOR'].default_value=1.578
 rng=Random(175491)
 # A continuous weathered sill course, then the smaller rhythm of lights
 # in the photograph, about 2.4 m on centre. Keep all seven main openings.
 pitch=2.392
 low=42.259-pitch*2.5;high=low+pitch*7
 onset=6.764
 t.slab('Bed',-12.293,-12.161,low,high,5.699,6.76,mortar)
 for j in range(5):
  u=low
  n=0
  while u<high-.001:
   v=min(high,u+(.101 if n==0 and j%2 else .227));z=5.69+.073*j
   t.slab('Flemish course',-12.307-rng.uniform(.001,.005),-12.291,u+.004,v-.004,z+.005,z+.07,rng.choice(stock));n+=1;u=v
 for z,Z,x,m in [(6.045,6.096,-12.361,trim[0]),(6.096,6.144,-12.418,trim[3]),
     (6.144,6.19,-12.449,trim[1]),(6.19,6.302,-12.395,lead),
     (6.302,6.426,-12.391,lead),(6.426,6.456,-12.437,soot),
     (6.456,6.494,-12.421,trim[3]),(6.494,6.619,-12.361,stock[2]),
     (6.619,6.703,-12.385,trim[2]),(6.703,6.755,-12.413,trim[0])]:
  for j in range(14):
   u=low+pitch*.5*j
   t.slab('Crown mouldings',x,-12.262,u+.00185,u+pitch*.5-.00185,z,Z,m)
 for j in range(109):
  u=rng.uniform(low+.05,high-.05);w=rng.uniform(.0018,.0129)
  t.slab('Damp channels',-12.397,-12.393,u-w,u+w,6.447-rng.uniform(.086,.248),6.447,rng.choice([soot,mortar,lead]))
 for j in range(7):
  u=42.259+(j-2)*pitch;z=onset;r=.839
  t.slab('Pier',-12.312,-12.212,u-pitch/2,u+pitch/2,6.744,z+1.163,stock[1])
  # The cast frame and divided panes sit forward of the spandrel.
  # These are solid storm sashes over inherited dark windows.
  t.outline('Lunettes',-12.324,-12.311,[(u+r*cos(pi*i/42),z+r*sin(pi*i/42))for i in range(43)],pane)
  for R,depth,w,m in [(r+.074,-12.413,.148,trim[0]),(r+.165,-12.458,.044,trim[1]),(r+.197,-12.451,.024,trim[3])]:
   t.bow('Voussoirs',depth,-12.304,u,z,R-w/2,R+w/2,m)
  t.bow('Crown arch',-12.397,-12.307,u,z,r+.21,r+.307,stock,37,gap=.003)
  for R in (.204,.532,r-.014):
   t.bow('Traceries',-12.354,-12.321,u,z,R-.01,R+.01,iron)
  t.slab('Stool',-12.418,-12.286,u-r-.032,u+r+.032,z-.015,z+.025,iron)
  for i in range(1,6):t.bar('Spokes',-12.362,-12.325,u,z,.204,r-.013,i*pi/6,.0098,iron)
  for i in (-1,1):
   for v,d,h,w,m in [(.125,.057,.214,.302,trim[1]),(.304,.091,.064,.279,trim[2]),(.342,.121,.057,.337,trim[0])]:
    y=u+pitch*.5*i
    t.slab('Console',-12.371-d,-12.291,y-w*.5,y+w*.5,z-.348+v-h/2,z-.348+v+h/2,m)
  if j<6:
   y=u+pitch*.5;zc=z+.78
   for a in range(19):
    t.bar('Patera',-12.404,-12.312,y,zc,.043,.204,TAU*a/19,.0128,rust)
   t.bow('Bead',-12.444,-12.309,y,zc,.205,.228,trim[3],27,0.,TAU)
   t.pipe('Patera button',(-12.42,y,zc),(-12.306,y,zc),.058,.095,trim[0],16)
 return t.draw()
def fourth(s):
 # The photograph contains part of one extra arched window at the
 # right. Retain the party wall. Remove the older projecting trim in
 # just this part of the appended Donaldson collection. It is a closed
 # return, independent of the public room. Do not hollow out a new room.
 c=bpy.data.collections[s['Context']]
 changed=0
 for o in c.all_objects:
  if o.type!='MESH' or o.name.startswith('Library wall'):continue
  p=world(o);removed=[]
  for sel in groups(o):
   q=p[sel];x,y,z=q.min(0);X,Y,Z=q.max(0)
   if x>-11.96 or X>-11.46 or z<.28 or Z>5.686 or y<35.35 or Y>39.607:continue
   removed.extend(list(sel));changed+=1
  if removed:
   import bmesh
   assert o.data.users==1
   bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table()
   bmesh.ops.delete(bm,geom=[bm.verts[j]for j in removed],context='VERTS')
   bm.to_mesh(o.data);o.data.update();bm.free()
 t=register(s,'Terrace   /   One closed return','COLOR_05')
 t.col['Notes']='A single non-opening return adjacent to the room, beyond the 016 party wall. Location and fabric inferred.'
 stock=[bpy.data.materials['VF / London stock '+str(i)]for i in range(7)]
 trim=[bpy.data.materials['VF / Lime '+str(i)]for i in range(4)]
 rng=Random(8812)
 y=37.440625;z=3.976;r=1.399
 wall=bpy.data.materials['VF / Dust'];glass=solid('Venetian return','26363E',.083,.689)
 bs(glass).inputs['Coat Weight'].default_value=.93
 chalk=bpy.data.materials['VF / Georgian iron']
 lo=35.45125;hi=39.43
 t.slab('Reveal',-11.987,-11.906,lo,hi,.556,5.688,wall)
 t.slab('Blind • rail',-12.028,-11.981,y-r,y+r,1.681,z,glass)
 t.outline('Round light',-12.028,-11.981,[(y+r*cos(pi*i/48),z+r*sin(pi*i/48))for i in range(49)],glass)
 for j in range(69):
  a=.52+j*.0748;b=a+.0748;c0=(a+b)*.5
  width=(0. if c0<1.604 or a>=z+r+.23 else r if b<z-.047 else sqrt(max((r+.21)**2-max(0.,a-z)**2,0.)))
  runs=[(lo,hi)]if width<.01 else [(lo,y-width),(y+width,hi)]
  for start,stop in runs:
   u=start;n=0
   while u<stop-.011:
    v=min(stop,u+(.112 if (n==0 and j%2)or rng.random()<.14 else .222))
    if v>stop-.035:v=stop
    t.slab('Gauged stock',-12.084-rng.uniform(0,.005),-11.975,u+.003,v-.003,a+.005,b-.004,rng.choice(stock))
    u=v;n+=1
 for dx in (-r,-.816,0.,.816,r):
  t.slab('Sash / mullion',-12.062,-12.021,y+dx-.02,y+dx+.02,1.691,z, chalk)
 for a in (1.699,2.46,3.207,z):
  t.slab('Sash / rail',-12.066,-12.026,y-r,y+r,a-.024,a+.024,chalk)
 for a in (.812,r-.046):t.bow('Radial bar',-12.07,-12.022,y,z,a-.024,a+.024,chalk,n=47)
 for j in range(1,4):t.bar('Iron',-12.072,-12.02,y,z,.826,r,j*pi/4,.019,chalk)
 t.bow('Reveal arch',-12.083,-11.986,y,z,r-.021,r+.011,trim[0])
 t.bow('Radial stock',-12.128,-11.974,y,z,r+.006,r+.218,stock,51,gap=.0029)
 for a,w,b,x in [(1.619,r+.119,.106,-12.165),(1.693,r+.03,.044,-12.206),(5.636,(hi-lo)*.5,.128,-12.22)]:
  t.slab('Sill line',x,-11.974,y-w,y+w,a-b/2,a+b/2,trim[0])
 return t.draw(),changed
def planter(s):
 t=register(s,'Terrace   /   Portland coping and planting • study','COLOR_04')
 t.col['Notes']='A removable planting study placed along the existing roof, clear of the stair. Not a measured planter schedule.'
 stone=bpy.data.materials['VF / Portland'];shade=bpy.data.materials['VF / Lime 3']
 edge=swatch('Fresh cut','D5CFBB');dark=swatch('Rain line','948975')
 lead=swatch('Weathered lead','676866')
 earth=swatch('Soil','403428')
 rng=Random(63111)
 # Existing lower walk stays covered. Seams run from the wall out
 # towards the gutter. Flashing stands up against the brick plinth.
 for j in range(21):
  y=35.136+j*.552
  t.slab('Folded sheet',-15.505,-12.047,y,y+.546,.175,.18+rng.random()*.004,lead)
  t.slab('Standing seam',-15.501,-12.12,y+.545,y+.554,.174,.202,lead)
 t.slab('Lead flashing',-12.195,-12.153,36.3,46.954,.177,.253,lead)
 t.slab('Drip',-12.204,-12.156,36.3,46.954,.248,.262,shade)
 for j in range(13):
  y=35.71+j*.874
  t.slab('Basement voussoir',-12.304,-12.087,y,y+.87,.528,.838,stone if j%3 else shade)
  t.slab('Water course',-12.33,-12.269,y,y+.869,.827,.855,edge)
  t.slab('Undercut',-12.265,-12.097,y,y+.872,.501,.54,dark)
  for k in range(8):
   x=rng.uniform(y+.031,y+.824)
   t.slab('Spall',-12.306,-12.302,x-.013,x+.0065,.533,.554+rng.uniform(.02,.074),shade)
 x=-15.448;X=-14.23;u=43.33;U=46.469
 t.slab('Pad',x,X,u,U,.18,.229,shade)
 for a,b,c,d in ((x,X,u,u+.16),(x,X,U-.18,U),(x,x+.173,u+.16,U-.18),(X-.18,X,u+.16,U-.18)):
  t.slab('Dressed wall',a,b,c,d,.215,.432,stone)
  t.slab('Broken joint',a-.005,b+.005,c-.005,d+.005,.417,.439,dark)
  t.slab('Pitched cap',a-.009,b+.009,c-.01,d+.01,.436,.531,edge)
 t.slab('Soil',x+.174,X-.182,u+.161,U-.181,.23,.415,earth)
 greens=[solid('Leaves '+str(i),co,.606)for i,co in enumerate(['38582A','547C47','294022','476841','234F2F','416537','779044'])]
 flowers=[solid('Flower '+str(i),h,.549)for i,h in enumerate(['6C75E1','BDC2FA','523BC1'])]
 def leaf(org,size,a,h,drop,m):
  p=org;v=[]
  for j in range(6):
   f=j/5.;l=size*f*(.7+.3*f);w=.00035+size*.067*sin(pi*f)
   for d in (-w,0.,w):
    v.append((p[0]+l*cos(a)-d*sin(a),p[1]+l*sin(a)+d*cos(a),p[2]+f*h-drop*f**3-.37*abs(d)))
  faces=[(3*j+k,3*j+k+1,3*j+k+4,3*j+k+3)for j in range(5)for k in (0,1)]
  t.add('Pleated blades',v,faces,m)
 for j in range(205):
  org=(rng.uniform(x+.195,X-.214),rng.uniform(u+.226,U-.217),.414)
  h=.12+.24*(org[1]-u);r=rng.uniform(.062,.17)
  for k in range(12):
   leaf(org,r*rng.uniform(.65,1.69),rng.uniform(0,TAU),rng.uniform(.59,1.183)*h,rng.uniform(.16,.665)*h,rng.choice(greens))
  if j%3==0:
   c=org[0]+.04,org[1],.432+rng.uniform(.41,.84)*h
   t.pipe('Sprigs',org,c,.002,.001,greens[0],5)
   for k in range(6):leaf(c,.022,k*TAU/6,.012,.008,rng.choice(flowers))
 return t.draw()
def decorate(s):
 a=parapet(s);b,c=fourth(s);d=planter(s)
 return dict(lunettes=a,returning=b,earlier=c,planter=d)

