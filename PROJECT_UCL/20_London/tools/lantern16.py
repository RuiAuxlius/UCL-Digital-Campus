"""Modelling the G landing behind the lift door study.
A movable set of parts, in metres. No image maps from the photographs.
The wall of the lightwell, escape of the handrail, planted view, and door
bevel are possible constructions inferred from the views, not measured plans.
"""
import bpy,numpy as np,math,bmesh
from mathutils import Vector,Matrix
from math import sin,cos,pi,tau,atan2
from random import Random
from refit16 import groups,world,write,light
from finishes16 import bs,color,flat,surface,solid,noise,bind
from masonry16 import Pieces
from collections import Counter
from pathlib import Path
from letterpress16 import sha
LEVEL=1.228
TOP=4.709
V=Vector
UP=V((0.,0.,1.))
class Part(Pieces):
 def __init__(self,col,origin,axis=(1.,0.,0.)):
  super().__init__(col);self.o=V(origin);self.a=V(axis).normalized()
  self.b=UP.cross(self.a)
  assert abs(self.a.z)<1.e-8
 def point(self,x,y,z):
  return self.o+self.a*x+self.b*y+UP*z
 def add(self,name,vertices,faces,mat):
  super().add(name,[tuple(self.point(*p))for p in vertices],faces,mat)
 def oval(self,name,x,X,h,r,R,b,B,m,n=80):
  for k in range(n):
   t=k*pi/n;u=(k+1)*pi/n
   self.outline(name,x,X,[(r*cos(t),h+b*sin(t)),(R*cos(t),h+B*sin(t)),(R*cos(u),h+B*sin(u)),(r*cos(u),h+b*sin(u))],m)
 def cornice(self,u,v,mat,base=TOP,plinth=LEVEL):
  for d,h,H in [(.092,.0,.031),(.083,.031,.047),(.074,.047,.060),(.078,.06,.076),(.046,.076,.113),(.029,.113,.131),(.036,.131,.148),(.016,.148,.164)]:
   self.slab('Staff and cornice',-.002,d,u,v,base-H,base-h,mat)
  if plinth:
   for d,h,H in [(.031,.0,.158),(.036,.158,.174),(.027,.174,.19),(.019,.19,.216),(.024,.216,.227)]:
    self.slab('Skirting',-.002,d,u,v,plinth+h,plinth+H,mat)
 def draw(self):
  r=super().draw()
  self.meshes.clear()
  return r
def small_bevel(o,x=.0008,k=3):
 m=o.modifiers.new('Reflected edge','BEVEL');m.width=x;m.segments=k;m.limit_method='ANGLE';m.angle_limit=.584
 m.harden_normals=True
 o.modifiers.new('Surface normals','WEIGHTED_NORMAL').keep_sharp=True
def panel(name,value,rough=.6,metal=0.,emit=0.):
 return solid('Landing  /  '+name,value,rough,metal,emit)
def links(scene,label):
 c=bpy.data.collections.new(label);scene.collection.children.link(c)
 return c
def boxes(c,g):
 return sorted((x for x in c.objects if g in x.name),key=lambda a:a.name)
def brushed(m,low,high,stripe):
 p=bs(m);p.inputs['Coat Weight'].default_value=.268;p.inputs['Coat Roughness'].default_value=.169
 a=p.inputs['Roughness'].links
 if a:
  z=a[0].from_node
  assert z.type=='MAP_RANGE'
  z.inputs[3].default_value=low;z.inputs[4].default_value=high
  y=next(n for n in m.node_tree.nodes if n.type=='VECT_MATH' and n.operation=='MULTIPLY')
  y.inputs[1].default_value=(1.,1.,stripe)
 else:p.inputs['Roughness'].default_value=(low+high)/2
 p.inputs['Anisotropic'].default_value=.114
 return m
def fittings(s,base):
 # Copy pieces from the calibrated upper landing, freeing only this
 # optical study from the earlier assumed shape of the stair and slab.
 c=links(s,'01   /   Lift casing, doors and directory');c.color_tag='COLOR_03'
 import re
 by='Lift and curved'
 source=next(o for o in bpy.data.collections if by in o.name)
 hidden=('Ceiling','White skirting','Cornice','Reveal •','Soffit • jb16Lime','Lift lobby return','Door side','Stair return','Handrail','Concealed LED','Clip','Pendant wire','Opal lamp')
 counts=Counter()
 for old in source.objects:
  if old.type!='MESH' or old.name.startswith(hidden):continue
  o=old.copy();o.data=old.data.copy();c.objects.link(o)
  o['Landing source']=old.name
  if any(k in old.name for k in ['Chocolate','BrushedBronze','DarkBronze','jb16Bronze']):
   w=world(o);omit=[]
   for idx in groups(o):
    v=w[idx];l=v.min(0);h=v.max(0)
    # Batched parts of the old landing guard and its shoe.
    if h[2]<2.32 and (h[0]>-5.33 or l[1]<28.801)and not (h[1]>31.0):omit+=idx
    if 'jb16DarkBronze'in old.name and h[1]-l[1]>1.8 and l[2]>3.871:w[idx,0]+=.00196
   write(o,w)
   if omit:
    bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm,geom=[bm.verts[n]for n in omit],context='VERTS')
    bm.to_mesh(o.data);bm.free();o.data.update();counts['removed_vertices']+=len(omit)
  if any(k in old.name for k in ['jb16LiftGlass','jb16Copper','jb16DarkBronze','jb16BrushedBronze']):
   # The narrower mobile leaves are not in the middle of the casing.
   # Retain the position of the measured outer plates and sign.
   w=world(o)
   for cells in groups(o):
    v=w[cells];cen=v.mean(0);dx=np.ptp(v,axis=0);a,b,h=cen
    if 'jb16BrushedBronze'in old.name and abs(dx[1]-.466)<.006 and dx[2]>2.:
     for k in cells:
      w[k,1]=(29.937 if b<29.76 else 29.943)+(-1. if b<29.76 else 1.)*(.0 if (w[k,1]>b)==(b<29.76) else .404)
    if ('jb16LiftGlass'in old.name or
        ('jb16Copper'in old.name and a<-5.623 and b>29.36 and b<30.167)or
        ('jb16DarkBronze'in old.name and abs(dx[1]-.31)<.005 and abs(dx[0]-.029)<.005)):
     left=b<29.76
     w[cells,1]+=.229 if left else .129
     w[cells,2]=(w[cells,2]-2.283)*1.042+2.2714
   write(o,w)
  if 'jb16Copper'in old.name:
   o.data.materials[0]=panel('Rolled bead','826C58',.232,.853)
  if 'jb16Label'in old.name:o.data.materials[0]=panel('Letter-board','465361',.587,.137)
  if 'jb16Walnut'in old.name:raise ValueError(old.name)
  if 'jb16Milk'in old.name:o.data.materials[0]=panel('Eyelight','FFE4BF',.383,0.,1.35)
  if 'jb16LiftGlass'in old.name:
   m=o.data.materials[0];p=bs(m)
   p.inputs['Roughness'].default_value=.042
   p.inputs['Coat Weight'].default_value=.97
   p.inputs['Coat Roughness'].default_value=.018
   p.inputs['Coat IOR'].default_value=1.793
   p.inputs['Metallic'].default_value=.736
   p.inputs['Base Color'].default_value=flat(color('1A1918'))
  if any(k in old.name for k in ['BrushedBronze','DarkBronze','jb16Bronze','jb16Copper','jb16Chocolate']):
   small_bevel(o,.00143,3)
  counts['parts']+=1
 assert counts['parts']>=16 and counts['removed_vertices']>135
 m=brushed(bpy.data.materials['Finder / Patinated manganese'],.194,.338,19.)
 a=brushed(bpy.data.materials['Finder / Dark oxides'],.126,.289,27.)
 b=brushed(bpy.data.materials['Finder / Folded edge'],.144,.26,49.)
 bs(m).inputs['Base Color'].default_value=flat(color('796C5A'))
 bs(a).inputs['Base Color'].default_value=flat(color('554941'))
 return dict(counts)
def wall(c,a,b,m,staff,plinth=True,base=TOP):
 a,b=V((*a,0.)),V((*b,0.))
 d=(b-a);p=Part(c,a,d.cross(UP))
 p.slab('Lime plaster',-.16,0.,0,d.length,-.09,base,m)
 p.cornice(0.,d.length,staff,base=base,plinth=LEVEL if plinth else None)
 return p.draw()
def stone(name,code,k):
 # Two frequencies of veins in polished limestone. Surface roughness
 # changes independently of the veins and the sawn edges catch light.
 m=panel(name,code,.39);p=bs(m);t=m.node_tree
 col=np.array(color(code))
 a=t.nodes.new('ShaderNodeNewGeometry');a.location=(-1590,311)
 n=t.nodes.new('ShaderNodeVectorMath');n.operation='MULTIPLY';n.inputs[1].default_value=(2.69+k*.225,1.377,.89);n.location=(-1370,265)
 bind(t,a,'Position',n,0)
 v=noise(t,n,1.13+k*.111,5.7,.35,(-1150,291),'Mineral wash')
 f=noise(t,n,46.,3.77,.49,(-1150,-200),'Pores')
 j=noise(t,n,4.61,4.91,.692,(-1150,-553),'Fossils')
 ramp=t.nodes.new('ShaderNodeValToRGB');ramp.location=(-881,467)
 u=ramp.color_ramp.elements
 u[0].position=.273;u[0].color=flat(col*.352)
 u[1].position=.762;u[1].color=flat(col*1.087)
 for w,b in [(.369,.69),(.484,1.33),(.489,1.92),(.496,1.126),(.548,.71),(.594,1.09),(.643,.862),(.667,1.297)]:
  u.new(w).color=flat(col*b)
 bind(t,v,'Fac',ramp,0)
 mix=t.nodes.new('ShaderNodeMixRGB');mix.location=(-508,435);mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.36
 bind(t,ramp,'Color',mix,1);bind(t,j,'Color',mix,2)
 bind(t,mix,0,p,'Base Color')
 rough=t.nodes.new('ShaderNodeMapRange');rough.location=(-413,-58)
 for i,w in enumerate((.263,.715,.117,.307),1):rough.inputs[i].default_value=w
 bind(t,j,'Fac',rough,0);bind(t,rough,0,p,'Roughness')
 micro=t.nodes.new('ShaderNodeBump');micro.location=(-367,-333)
 micro.inputs['Strength'].default_value=.242;micro.inputs['Distance'].default_value=.000238
 bind(t,f,'Fac',micro,'Height');bind(t,micro,'Normal',p,'Normal')
 p.inputs['Coat Weight'].default_value=.498;p.inputs['Coat Roughness'].default_value=.126
 return m
def pavement(c):
 limestone=[stone('Stair landing '+str(i+1),k,i)for i,k in enumerate(['4D4744','494440','4B4846','544F4B','403B39','4D4743'])]
 mortar=panel('Grout','776C5F',.726)
 rng=Random(5739);g=Part(c,(0.,0.,0.))
 g.slab('Mortar',-5.807,1.81,26.00,33.112,LEVEL-.072,LEVEL-.0021,mortar)
 for i in range(12):
  for j in range(10):
   x=-5.76+i*.606;y=26.74+j*.606
   g.slab('Sawn limestone',x,x+.6042,y,y+.6042,LEVEL-.029,LEVEL+rng.uniform(-.00013,.00013),rng.choice(limestone))
 result=g.draw()
 for o in boxes(c,'Sawn limestone'):small_bevel(o,.00091,3)
 return result
def clear(name,rough=.022):
 # Two surface reflections, no lens-thickness distortion across the
 # rectilinear glazing bars, suitable for the thin glass in this study.
 m=panel(name,'E5F0EB',rough)
 t=m.node_tree;n=t.nodes;p=bs(m);p.inputs['Metallic'].default_value=1.
 mix=n.new('ShaderNodeMixShader');mix.location=(212,44);p.location=(-163,-173)
 tr=n.new('ShaderNodeBsdfTransparent');tr.location=(-223,202);tr.inputs[0].default_value=(.973,.986,.99,1.)
 # Schlick approximation on both thin faces. Do not use internal
 # refraction with undeflected transmission at grazing incidence.
 g=n.new('ShaderNodeNewGeometry');g.location=(-1475,534)
 dot=n.new('ShaderNodeVectorMath');dot.location=(-1258,467);dot.operation='DOT_PRODUCT'
 bind(t,g,'Normal',dot,0);bind(t,g,'Incoming',dot,1)
 last=dot;pin='Value'
 for i,(op,num) in enumerate([('ABSOLUTE',0),('SUBTRACT',1.),('POWER',5.),('MULTIPLY',.957),('ADD',.043)]):
  f=n.new('ShaderNodeMath');f.operation=op;f.location=(-1024+i*202,465)
  k=1 if op=='SUBTRACT' else 0
  bind(t,last,pin,f,k);f.inputs[1-k].default_value=num
  last=f;pin=0
 out=next(j for j in n if j.type=='OUTPUT_MATERIAL');out.location=(444,67)
 bind(t,f,0,mix,0);bind(t,tr,0,mix,1);bind(t,p,0,mix,2);bind(t,mix,0,out,0)
 return m

def bay(scene,record):
 w=record['window'];r,b=w['radii'];x,y,z=w['centre'];v=math.radians(w['orientation'])
 c=links(scene,'02   /   Fanlight and cornice');c.color_tag='COLOR_05'
 p=Part(c,(x,y,0),(-sin(v),cos(v),0))
 paint=panel('Putty','ABA094',.746)
 staff=panel('Gesso','F0EDE5',.592)
 trim=panel('Eggshell','DFDAD3',.327,.036)
 putty=panel('Glass stop','846F5F',.535)
 gap=panel('Parting bead','847566',.317,.342)
 glass=clear('Clear opening')
 d=.273;left=-2.86;right=1.938;S=.497
 for i in [-1,1]:
  A,B=(left,-r)if i<0 else(r,right)
  p.slab('Landing wall',-d,0,A,B,.0,TOP,paint)
  X,Y=sorted((i*r,i*(r+.034)))
  p.slab('Stucco reveal',-d,.008,X,Y,S,z,staff)
  a,h=sorted((i*(r-.015),i*(r-.069)))
  p.slab('Box frame',-.241,-.162,a,h,S,z,trim)
  f,g=sorted((i*(r-.115),i*(r-.064)))
  p.slab('Meeting stile',-.26,-.192,f,g,S,z,gap)
  f,g=sorted((i*(r-.09),i*(r-.066)))
  p.slab('Meeting stile',-.199,-.16,f,g,S,z,staff)
  for R,u in [(.728,.034),(.231,.0095)]:
   f,g=sorted((i*R*r-u,i*R*r+u))
   p.slab('Window mullions',-.256,-.198,f,g,S,z-.043,trim)
 p.slab('Sub sill',-d,0.,-r,r,0.,S,paint)
 p.slab('Cill',-d-.04,.044,-r-.043,r+.043,S-.016,S+.057,trim)
 p.slab('Cill',-.244,-.116,-r,r,S+.057,S+.143,trim)
 # Build the arch out of solids. The curved reveal is never a stencil.
 k=112
 for i in range(k):
  a=i*pi/k;t=(i+1)*pi/k
  u,w=r*cos(a),r*cos(t)
  p.outline('Head of arch',-d,0,[(u,z+b*sin(a)),(u,TOP),(w,TOP),(w,z+b*sin(t))],paint)
 p.oval('Staff bead',-d-.001,.007,z,r-.009,r+.033,b-.012,b+.033,staff,k)
 p.oval('Glazing channel',-.227,-.162,z,r-.062,r+.006,b-.072,b+.006,trim,k)
 p.oval('Glazing channel',-.231,-.184,z,r-.089,r-.059,b-.092,b-.07,putty,k)
 p.oval('Glazing channel',-.221,-.169,z,r-.101,r-.088,b-.1,b-.089,trim,k)
 p.oval('Inner arch',-.27,-.197,z,r*.695,r*.761,b*.552,b*.617,trim,88)
 p.oval('Inner arch',-.236,-.222,z,r*.685,r*.695,b*.546,b*.552,putty,88)
 for j in range(5):
  a=(j+1)*pi/6
  A=np.array([r*.714*cos(a),z+b*.58*sin(a)])
  B=np.array([(r-.093)*cos(a),z+(b-.093)*sin(a)])
  hot=np.array([-sin(a),cos(a)])*(.012 if j==2 else .008)
  p.outline('Fanlight glazing bar',-.257,-.218,[tuple(a)for a in [A-hot,B-hot,B+hot,A+hot]],trim)
 p.slab('Centre bar',-.25,-.202,-.010,.010,z,z+.591*b,trim)
 p.slab('Transom',-.297,-.177,-r+.016,r-.016,z-.072,z+.06,trim)
 p.slab('Transom',-.197,-.166,-r+.042,r-.042,z+.053,z+.07,staff)
 p.slab('Parting strip',-.216,-.184,-r+.041,r-.041,z-.079,z-.071,putty)
 pts=[((r-.033)*cos(i*pi/k),z+(b-.047)*sin(i*pi/k))for i in range(k+1)]
 pts.extend([(-(r-.033),S+.073),(r-.033,S+.073)])
 p.outline('Arched glass',-.263,-.257,pts,glass)
 p.cornice(left,right,staff,plinth=None)
 for j in range(-3,4):
  t=j*.311
  p.pipe('Safety screen',(-.558,t,.461),(-.558,t,1.989),.008,.009,putty,12)
 p.pipe('Screen top',(-.558,-r,1.989),(-.558,r,1.989),.016,.016,putty,16)
 a=tuple(p.point(0,left,0))[:2];e=tuple(p.point(0,right,0))[:2]
 pieces=p.draw()
 # Splayed corner meets the recessed lift landing.
 h=(-5.643,27.433)
 W=[(e,(-4.337,26.041)),((-4.337,26.041),h),(h,(-5.643,28.932)),((-5.485,30.60),(-5.485,32.45)),
    ((-5.485,32.45),(1.223,32.45)),((1.223,32.45),a)]
 for i,(c0,c1)in enumerate(W):pieces+=wall(c,c0,c1,paint,staff,i>=3)
 g=Part(c,(0.,0.,0.))
 g.slab('Backing',-5.764,-5.716,27.34,32.489,0.,TOP,paint)
 g.slab('Lift side',-5.721,-5.4851,30.635,32.451,1.176,TOP,paint)
 g.slab('Stair side',-5.731,-5.644,27.44,28.932,0.,TOP,paint)
 g.slab('Lift bulkhead',-5.721,-5.447,28.886,30.626,4.081,TOP,paint)
 g.slab('Flush underside',-5.668,-5.235,28.827,32.409,4.078,4.124,staff)
 # Side recess and three inset channels to the left of the moving pair.
 manganese=bpy.data.materials['Finder / Patinated manganese'];deep=bpy.data.materials['Finder / Dark oxides']
 g.slab('Telescopic side panel',-5.702,-5.668,29.207,29.532,1.236,3.321,deep)
 g.slab('Dark return',-5.697,-5.685,29.506,29.564,1.236,3.321,deep)
 for i,y0 in enumerate([29.246,29.304,29.359,29.431,29.489]):
  w=[.043,.036,.054,.041,.035][i]
  g.slab('Folded riser',-5.674,-5.662+i*.002,y0,y0+w,1.237,3.323,manganese if i in (1,4)else deep)
  g.slab('Sliding stop',-5.669,-5.658+i*.002,y0+.003,y0+.009,1.237,3.323,deep)
 # The visible underside returns in front of the casing.
 g.slab('Dropped ceiling',-5.68,-5.231,28.818,32.443,4.121,4.733,staff)
 g.slab('Dropped ceiling',-5.37,-5.213,28.81,32.437,4.096,4.126,trim)
 g.slab('Ceiling',-5.917,1.41,25.30,32.48,TOP,TOP+.129,staff)
 for x,y in [(-3.502,29.733),(-3.68,30.172)]:
  for Z,t,r0,r1,m0 in [(TOP-.018,.018,.056,.061,staff),(TOP-.022,.004,.037,.034,trim)]:
   g.pipe('Plaster coving buttons',(x,y,Z),(x,y,Z+t),r0,r1,m0,48)
 pieces+=g.draw()
 return p,dict(count=pieces,offset=d,curve=k,span=[r*2,b])
def wood(name):
 m=panel(name,'543826',.251)
 surface(m,(.18,3.3,3.12),color('613D2D'),14.2,89.,(.48,.52,.52),(1.637,1.4,1.4),(.231,.384),.000192,.136)
 p=bs(m);p.inputs['Coat Weight'].default_value=.337;p.inputs['Coat Roughness'].default_value=.149
 return m
def practical(scene,group,name,o,aim,w,a,h,tint,axis=None):
 l=light(scene,name,o,aim,w,a,h,tint)
 if axis is not None:
  n=(V(o)-V(aim)).normalized();u=V(axis).normalized()
  v=n.cross(u).normalized();u=v.cross(n)
  l.rotation_mode='QUATERNION';l.rotation_quaternion=Matrix((u,v,n)).transposed().to_quaternion()
 group.objects.link(l);scene.collection.objects.unlink(l)
 return l
def guard(scene):
 c=links(scene,'03   /   Rolled bronze, walnut and concealed strip');c.color_tag='COLOR_02'
 brass=panel('Hammered patina','473C34',.373,.794)
 highlight=panel('Mirror edge','705845',.211,.885)
 kick=panel('Shoe','332B26',.268,.818)
 shade=panel('Opaline channel','FFD8A3',.32,.0,4.92)
 bracket=panel('Bronze clips','837565',.224,.828)
 timber=wood('French polished rail')
 p=Part(c,(0.,0.,LEVEL));warm=(1.,.711,.485)
 # Patch a smooth swept plate between the measured endpoints. Preserve
 # both sides of the bronze, the edges and the shadow of the foot return.
 rail=[]
 n=144
 for i in range(n+1):
  a=pi*i/n
  rail.append(V((-4.706-.794*cos(a),28.855-.692*sin(a),0.)))
 rail.extend([V((-3.895,28.982,0)),V((-3.862,29.154,0))])
 last=rail[-1].copy()
 # Termination of the handrail coming from the left of the wide image.
 start=V((-.418,29.691,0));end=V((-2.46,30.113,0))
 groups=[rail,[*[last.lerp(V((-3.351,28.614,0)),i/9)for i in range(10)]],[start.lerp(end,i/24)for i in range(25)]]
 length=0.;workers=0;lights=0;locations=[]
 def sheet(name,calc,shape,m):
  v=[tuple(point+inward*x+UP*z)for point,inward in calc for x,z in shape]
  n=len(shape);f=[tuple(reversed(range(n))),tuple(len(v)-n+j for j in range(n))]
  for i in range(len(calc)-1):
   a=n*i
   for j in range(n):
    k=(j+1)%n
    f.append((a+j,a+k,a+k+n,a+j+n))
  p.add(name,v,f,m)
 def build(t,idx,hand=True):
  nonlocal length,workers,lights
  n=len(t)-1
  normals=[]
  for i,q in enumerate(t):
   direction=(t[min(i+1,n)]-t[max(i-1,0)]).normalized()
   N=UP.cross(direction).normalized()
   if idx==2:N=-N
   normals.append(N)
  calc=list(zip(t,normals))
  def band(d,z,w,h):return [(d,z),(d+w,z),(d+w,z+h),(d,z+h)]
  sheet('Curved guard',calc,band(-.013,0.,.026,1.072),brass)
  sheet('Applied trim',calc,band(-.014,1.069,.028,.006),highlight)
  sheet('Shoe of balustrade',calc,band(-.021,.004,.042,.062),kick)
  if not hand:return
  sheet('Walnut handrail',calc,[(.074+.038*cos(a*tau/36),.881+.024*sin(a*tau/36))for a in range(36)],timber)
  sheet('Diffuser',calc,band(.0567,.851,.024,.0078),shade)
  sheet('Aluminium slot',calc,band(.048,.856,.046,.004),bracket)
  step=6 if idx==0 else 4
  for i in range(0,n,step):
   j=min(i+step,n)
   a,b=t[i],t[j]
   mid=(a+b)/2;side=(normals[i]+normals[j]).normalized()
   o=mid+side*.073+UP*(LEVEL+.843);target=mid+side*.015+UP*(LEVEL+.714)
   length+=(b-a).length
   l=practical(scene,c,'Strip %02d'%lights,o,target,(b-a).length*11.35,(b-a).length*.988,.0144,warm,b-a)
   l.data.spread=math.radians(128)
   l.visible_glossy=True
   locations.append([list(o),list(mid+side*.0+UP*(LEVEL+.733))]);lights+=1
  for j in (range(5,n,22)if idx==0 else [4]if idx==1 else[2,10,20]):
   q=t[j];w=normals[j]
   p.pipe('Socket',q+w*.011+UP*.747,q+w*.019+UP*.747,.023,.021,bracket,28)
   p.pipe('Clips',q+w*.011+UP*.747,q+w*.077+UP*.747,.0095,.0095,highlight,20)
   p.pipe('Clips',q+w*.073+UP*.745,q+w*.073+UP*.874,.009,.009,bracket,20)
   p.pipe('Clips',q+w*.073+UP*.854,q+w*.073+UP*.861,.0188,.0188,kick,24)
   workers+=1
 for j,pts in enumerate(groups):build(pts,j,True)
 n=p.draw()
 for ob in c.objects:
  if ob.type=='MESH':
   bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
   assert all(e.is_manifold for e in bm.edges),ob.name
   bm.to_mesh(ob.data);bm.free()
   if ob.name.endswith('Walnut handrail'):
    for f in ob.data.polygons:f.use_smooth=(len(f.vertices)==4)
   if 'Curved guard'in ob.name:
    for f in ob.data.polygons:
     if abs(f.normal.z)<.01:f.use_smooth=True
    small_bevel(ob,.00067,2)
 return dict(count=n,probes=locations,length=round(length,4),lights=lights,brackets=workers,panels=len(rail)-1)

def surround(scene,part):
 # A light court, diffuse sky, free standing branches outside the window.
 # No photos, no baked highlights and no visibility switches on geometry.
 from perennials16 import Bud,palette
 c=links(scene,'04   /   Beyond the sill');c.color_tag='COLOR_04'
 p=Part(c,part.o,part.a)
 rng=Random(34312)
 tree=Bud();m=palette();m.append(panel('Bark','564535',.793))
 lower=V((-2.821,.397,1.04))
 def branch(o,dr,w,k):
  tip=o+dr
  tree.stem(o,tip,w,w*.61,len(m)-1,9 if k>1 else 6)
  if k>=1:
   a=atan2(dr.y,dr.x)
   for j in range(4 if k<3 else 7):
    t=.52+j*.46/(3 if k<3 else 6)
    b=a+(-1 if j%2 else 1)*rng.uniform(.41,1.42)
    d=dr*.36+V((cos(b),sin(b),rng.uniform(-.63,.97)))*dr.length*rng.uniform(.192,.433)
    branch(o+dr*t,d,w*.44,k-1)
  else:
   d=dr.cross(UP);d.normalize()
   for j in range(12):
    u=tip.lerp(o,.58*j/12.)
    theta=atan2(dr.y,dr.x)+(-1. if j%2 else 1.)*rng.uniform(.21,1.925)
    tree.blade(u,theta,rng.uniform(-.08,.045),rng.uniform(.056,.121),rng.uniform(.035,.068),rng.uniform(-.5,.5),.032,rng.choice([0,1,2,3,4]),5)
 for i in range(6):
  branch(lower+V((rng.uniform(-.882,.78),rng.uniform(-1.12,1.1),rng.uniform(.0,.79))),V((rng.uniform(-.331,.381),rng.uniform(-1.448,1.52),rng.uniform(.275,1.173))),.024,3)
 for i in range(10):
  k=V((-2.78+rng.uniform(-.23,.24),1.61+rng.uniform(-.17,.276),rng.uniform(.793,2.074)))
  branch(k,V((rng.uniform(.11,.29),rng.uniform(-.967,-.44),rng.uniform(.602,1.187))),.0122,2)
 # Coordinates above in the frame of the lightwell.
 tree.vertices=[tuple(p.point(*v))for v in tree.vertices]
 f=tree.build(c,'G   /   London plane outside',m)
 sky=panel('North sky','E7F3FF',.92,.0,9.87)
 p.slab('Exterior skylight',-6.141,-6.131,-8.,8.,-2.,10.,sky)
 # Sky and canopy provide the direct light; keep the floor below matte.
 p.slab('Lower court',-6.13,-.553,-7.88,7.88,-.27,-.21,panel('Court stone','CDBEAA',.693))
 p.draw()
 return f
def edge(scene,angle):
 # A possible polished inner return on each of the two panes. Model it as
 # a cut in the glass with an eased transition and a solid turned edge.
 # The splay is an estimate. It is independent of the two camera positions.
 from refit16 import brushed
 c=links(scene,'05   /   Oblique edge of lift safety glass');c.color_tag='COLOR_01'
 d=Part(c,(0.,0.,0.))
 glass=brushed('Back-silvered glass','4D5151',.883,.014,0.,.74)
 p=bs(glass);p.inputs['Coat IOR'].default_value=1.617
 p.inputs['Coat Roughness'].default_value=.008
 gasket=panel('Flexible glazing seal','1C1B1B',.488)
 seam=panel('Lift edge','493E34',.243,.737)
 A=-5.6434
 panels=[]
 for side in [-1,1]:
  def at(t):return 29.758+(.229 if side<0 else .129)+side*(.275+t)
  v=.0992;H=A+math.tan(math.radians(angle))*v
  pts=[(A-.001,t)for t in [at(0),at(v)]]
  pts.extend([(H,at(v)),(A,at(0))])
  # Build a closed extrusion with a true reflecting facet.
  a=[(u,t,z)for z in [1.3928,3.1495]for u,t in pts]
  f=[(0,1,2,3),(7,6,5,4)]+[(i,i+4,4+(i+1)%4,(i+1)%4)for i in range(4)]
  d.add('Oblique glass bevel',a,f if side==1 else[tuple(reversed(t))for t in f],glass)
  y0,y1=sorted((at(v),at(v+.0061)))
  d.slab('Seal',A-.002,H+.0014,y0,y1,1.389,3.155,gasket)
  y0,y1=sorted((at(v+.006),at(v+.011)))
  d.slab('Jamb of aperture',A-.001,H+.0029,y0,y1,1.381,3.166,seam)
  y0,y1=sorted((at(-.001),at(v)))
  for z in [1.3888,3.1495]:
   d.slab('Seal',A-.001,H+.0001,y0,y1,z,z+.004,gasket)
  panels.append(dict(normal=[cos(math.radians(angle)),-side*sin(math.radians(angle)),0],span=[A,H,at(0),at(v)]))
 d.draw()
 for o in c.objects:
  if o.type=='MESH':
   bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
   assert all(e.is_manifold for e in bm.edges)
   bm.to_mesh(o.data);bm.free();o.data.update()
   small_bevel(o,.00024,3)
 return dict(panels=panels,angle=angle)
def lighting(s,part):
 c=links(s,'06   /   Reflected daylight and local fittings')
 def beam(k,o,p,energy,a,b,tint,axis=None,gloss=False):
  ob=practical(s,c,k,o,p,energy,a,b,tint,axis)
  ob.visible_glossy=gloss;return ob
 beam('Open court',part.point(-.412,.06,2.51),part.point(1.893,.0,2.265),23.,1.814,1.72,(.847,.899,1.),part.b)
 beam('Light on plane',part.point(-5.11,.0,4.351),part.point(-3.,.0,2.11),362.,3.332,2.387,(1.,.931,.794),part.b)
 beam('North gallery',(-1.632,32.17,3.414),(-5.691,29.532,2.773),82.,2.18,1.635,(.849,.918,1.))
 beam('Returned light',(-3.752,30.366,4.647),(-5.369,29.812,1.788),29.87,1.971,1.03,(1.,.943,.869))
 beam('Stair',(-4.791,27.643,4.393),(-5.228,28.979,2.05),18.66,1.190,1.14,(1.,.717,.452))
 beam('Landing',(-3.718,28.487,4.547),(-2.594,29.276,2.041),17.,.65,.837,(1.,.906,.857))
 beam('Pin hole',(-5.478,29.758,3.671),(-5.699,29.758,2.361),.094,.019,.017,(1.,.877,.692)).data.spread=math.radians(78)
 beam('Pale return',(-2.683,31.049,2.882),(-5.617,29.952,2.559),8.61,.172,1.388,(.843,.912,1.))
 beam('Over door',(-3.731,31.633,3.991),(-5.361,30.612,2.596),25.,1.852,.242,(.993,.962,.914))
 beam('Warm oak scatter',(-4.803,27.979,3.837),(-5.66,28.303,2.99),20.13,1.496,1.038,(1.,.722,.428))
 beam('Reflected head',(-3.856,31.036,3.802),(-5.457,30.273,2.859),36.7,.752,1.532,(1.,.882,.716))
 beam('Beside arch',(-3.633,28.525,3.976),(-4.15,30.121,1.241),8.81,.512,.648,(1.,.889,.762))
 beam('Edge of lightwell',(-2.177,29.706,3.701),(-5.519,29.61,2.517),.83,.111,.63,(.657,.783,1.),gloss=False)
 beam('Wall wash',(-3.342,29.229,3.123),(-5.492,29.796,2.74),1.71,.943,.711,(.866,.962,1.),gloss=False)
 beam('Raking over door',(-4.333,30.968,2.96),(-5.581,30.262,2.655),9.98,.781,1.486,(1.,.814,.583),gloss=False)
 return len(c.objects)
def construct(s,src,rec,angle):
 t=fittings(s,src)
 slab=links(s,'07   /   Limestone flags')
 p,b=bay(s,rec)
 return dict(parts=t,sill=b,pavement=pavement(slab),guard=guard(s),splay=edge(s,angle),
             branches=surround(s,p),lights=lighting(s,p),script=sha(Path(__file__)))

