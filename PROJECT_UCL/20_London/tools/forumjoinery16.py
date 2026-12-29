"""The public steps, seen in a plan, two sections and four photographic views.

Coordinates in the existing packed Gordon Street model, metres. All new
parts are mesh solids with material nodes. No image planes, decals of
photographs or per-camera deformation. Reusable in any of the views.
"""
import math
from math import sin,cos,pi,tau
from random import Random
from collections import defaultdict
import bpy
import numpy as np
from mathutils import Vector
from masonry16 import Pieces
from finishes16 import solid,bs,surface,color,bind,noise,flat
from refit16 import light

TITLE='195   /   G to M'
def collection(parent,name):
 c=bpy.data.collections.new(name);parent.children.link(c);return c
def prepare(m):
 # Take the material of installed fittings before unhooking the old
 # geometry. Refinish only the new surfaces in this study.
 def use(k,name,hex,rough=.5,metal=0.,w=0.):
  m[k]=solid(name,hex,rough,metal,w);return m[k]
 def slab(k,col,axis=(.92,1.,1.4),coarse=1.92,pores=74.,texture=(.54,.372),strength=.000224):
  t=use(k,'Mezzanine • '+k,col)
  surface(t,axis,color(col),coarse,pores,(.68,.69,.65),(1.32,1.31,1.33),texture,strength,.226)
  return t
 for name,base in zip(['dove','fleck','fossil','mist','grey','cream','chalk'],
                       ['A59F96','ADA89F','AFABA2','B5AFA7','AAA69F','B4AEA2','A7A29A']):
  a=slab(name,base);p=bs(a);t=a.node_tree
  q=next(n for n in t.nodes if n.type=='NEW_GEOMETRY')
  small=noise(t,q,286.,2.4,.11,(-1192,-354),'Lime pinholes')
  h=t.nodes.new('ShaderNodeMapRange');h.location=(-941,-399)
  h.inputs[1].default_value=.26;h.inputs[2].default_value=.374
  h.inputs[3].default_value=.514;h.inputs[4].default_value=1.
  bind(t,small,0,h,0)
  rgb=t.nodes.new('ShaderNodeMixRGB');rgb.blend_type='MULTIPLY';rgb.location=(35,-140)
  rgb.inputs[0].default_value=.927
  t.links.new(p.inputs['Base Color'].links[0].from_socket,rgb.inputs[1]);bind(t,h,0,rgb,2)
  bind(t,rgb,0,p,'Base Color')
 slab('bed','6B625A',coarse=3.27,pores=156.)
 slab('groove','484440',coarse=22.,pores=318.,texture=(.62,.52),strength=.00039)
 slab('ash','B9B4A9',(.87,1.15,.88),1.15,101.,(.74,.48),.00042)
 slab('fair','BAB5AA',(.82,1.17,.941),1.16,97.,(.67,.419),.000381)
 slab('cement','8B857E',(.8,1.16,.894),3.31,77.,(.65,.51))
 slab('soft','D4D0C7',(.9,1.13,.94),1.426,91.,(.531,.39))
 slab('recess','565350',(.93,1.31,1.43),3.11,98.)
 for k,base in enumerate(['B98958','C09467','BF9260','B58756','B28A5F','BD8959']):
  t=use('plank'+str(k),'Oiled oak %02d'%k,base)
  surface(t,(.286,6.723,6.56),color(base),1.865,28.31,(.617,.542,.501),(1.36,1.44,1.51),(.47,.269),.000171,.199)
  p=bs(t);p.inputs['Coat Weight'].default_value=.174;p.inputs['Coat Roughness'].default_value=.269
  p.inputs['Specular IOR Level'].default_value=.326
 for k,base,axes in [('end','96643E',(3.15,3.05,9.41)),('mould','996539',(.48,9.,10.2)),
                     ('grip','AA774D',(8.2,.43,7.86)),('plug','996231',(3.76,3.71,5.7))]:
  t=use(k,'Quarter sawn • '+k,base)
  surface(t,axes,color(base),2.31,31.,(.58,.473,.42),(1.55,1.49,1.6),(.439,.242),.00018,.2)
  p=bs(t);p.inputs['Coat Weight'].default_value=.248;p.inputs['Coat Roughness'].default_value=.321
 use('lacquer','Blackened steel','312E2D',.298,.59)
 use('inox','Machined collar','ADA59B',.219,.903)
 use('bronze','Worn edge','957560',.3,.792)
 use('patina','Recessed burnish','5A4636',.35,.73)
 use('pin','Recess','27231F',.493,.151)
 use('edge','Natural aluminium','9A8F7F',.35,.803)
 use('putty','Repointing','817C76',.615,.0)
 use('pale','Flush lime joints','C6C2B8',.63,.0)
 use('strip','Under-rail light','FFF0D2',.32,.0,5.78)
 return m

class Run(Pieces):
 """Batch the little pieces by trade and finish. Bevels remain editable."""
 def __init__(self,c,m,label):
  super().__init__(collection(c,label))
  self.m=m;self.rad={};self.smooth=defaultdict(set)
 def add(self,k,v,f,m):
  zz=isinstance(k,tuple)
  if zz:
   k,r=k
   assert self.rad.setdefault(k,r)==r
  assert len(k)<53,k
  super().add(k,v,f,self.m[m] if isinstance(m,str)else m)
 def cyl(self,k,x,y,z,Z,r,m,n=14):
  assert Z>z
  self.pipe(k,(x,y,z),(x,y,Z),r,r,m,n)
 def tube(self,k,path,r,m,n=22,cap=True):
  # Rotation-minimising ring frame. Each return is a single continuous
  # skin, including transitions on and off the slope.
  T=[Vector(p)for p in path]
  D=[(b-a).normalized()for a,b in zip(T,T[1:])]
  assert all(a.length>.5 for a in D)
  L=[D[0]]+[(a+b).normalized()for a,b in zip(D,D[1:])]+[D[-1]]
  v=[];faces=[]
  lateral=L[0].orthogonal().normalized()
  for i,(p,d) in enumerate(zip(T,L)):
   if i:lateral=L[i-1].rotation_difference(d)@lateral
   lateral=(lateral-d*lateral.dot(d)).normalized()
   up=d.cross(lateral)
   v.extend([tuple(p+r*(cos(tau*j/n)*lateral+sin(tau*j/n)*up))for j in range(n)])
   if i:
    a=(i-1)*n
    for j in range(n):
     b=(j+1)%n
     faces.append((a+j,a+b,a+b+n,a+j+n))
  name=k[0] if isinstance(k,tuple)else k;offset=len(self.meshes[name][1])
  self.smooth[name].update(range(offset,offset+len(faces)))
  if cap:faces.extend([tuple(reversed(range(n))),tuple(range(len(v)-n,len(v)))])
  self.add(k,v,faces,m)
 def draw(self):
  for name,(v,f,m)in self.meshes.items():
   mesh=bpy.data.meshes.new('M / '+name)
   mesh.from_pydata(v,[],f)
   order=dict.fromkeys(m);slots={t:j for j,t in enumerate(order)}
   for item in order:mesh.materials.append(item)
   mesh.polygons.foreach_set('material_index',np.array([slots[x]for x in m],dtype=np.int32))
   if self.smooth[name]:
    mask=np.zeros(len(f),dtype=np.bool_);mask[list(self.smooth[name])]=True
    mesh.polygons.foreach_set('use_smooth',mask)
   assert not mesh.validate(verbose=False,clean_customdata=False),name
   mesh.update()
   ob=bpy.data.objects.new('M / '+name,mesh);self.col.objects.link(ob)
   if name in self.rad:
    r=self.rad[name];b=ob.modifiers.new('Soft arris  /  %.2f mm'%(1000*r),'BEVEL')
    b.width=r;b.segments=3 if r>.0013 else 2;b.use_clamp_overlap=True
    b.affect='EDGES';b.limit_method='ANGLE';b.angle_limit=.541;b.harden_normals=True
    b.miter_outer='MITER_ARC'
  return dict(components=self.count,objects=len(self.meshes),faces=sum(len(f)for v,f,m in self.meshes.values()))
STONE=['dove','fleck','fossil','mist','grey','cream','chalk']
def paving(q,st,x,X,y,Y,h,rows):
 # The bond changes direction at the top landing.
 assert X>x and Y>y
 q.slab('Lifted structural slab',x,X,y,Y,h-.272,h-.035,'ash')
 q.slab('Limestone mortar bed',x,X,y,Y,h-.036,h-.0052,'bed')
 for j,(a,b)in enumerate(zip(np.linspace(y,Y,rows+1),np.linspace(y,Y,rows+1)[1:])):
  cells=np.linspace(x,X,9)
  if j%2:cells=np.r_[x,(cells[1:]+cells[:-1])*.5,X]
  for c,d in zip(cells,cells[1:]):
   q.slab(('Running bond at landings',.00115),c+.001,d-.001,a+.001,b-.001,h-.035,h,st.choice(STONE))
def flight(s,c,m,data):
 a=data['shape'];st=Random(3598);r=a['rise'];p=a['going'];g=a['ground'];h=a['mezzanine'];t=a['stations']
 x=a['seat'];X=a['cheek'];edge=a['guard'];mid=g+9*r
 q=Run(c,m,'01   /   Limestone and structure')
 paving(q,st,edge,X,t[9],t[8]-p,mid,4)
 paving(q,st,edge,X,65.1,t[-1]-p,h,1)
 # Short strips at the outer edges and deep corner bearings.
 for j,l in [(0,9),(9,21)]:
  y=t[j];Y=t[l-1]-p;z=g+j*r;Z=g+l*r
  q.outline('Cast waist',edge,X,[(Y,Z-.267),(Y,Z-.104),(y,z-.104),(y,z-.267)],'ash')
  q.outline('Dovetailed string',x-.046,x+.001,[(Y,Z-.182),(Y,Z-.02),(y,z-.02),(y,z-.182)],'cement')
 for i,y in enumerate(t):
  z=g+(i+1)*r;prev=z-r;Y=y-p
  q.outline('Riser backing',x,X,[(y-.027,prev-.194),(y-.027,z-.027),(Y,z-.027),(Y,prev-.037)],'bed')
  q.slab('Inlaid bronze reveal',x+.0007,X-.0007,y-.033,y+.0017,z-.037,z-.026,'patina')
  q.slab('Shadow of the tread',x+.0007,X-.0007,y+.0007,y+.004,z-.036,z-.03,'recess')
  # Five pale stones across the flight. The exact rail crosses a stone,
  # so the central seating bay and the stair joints are set separately.
  bands=np.linspace(x,X,6)
  for j,(u,v)in enumerate(zip(bands,bands[1:])):
   e=.00091
   q.slab(('Vertical facing',.00084),u+e,v-e,y-.03,y+.0023,prev+.00036,z-.0341,st.choice(STONE))
   k=st.choice(STONE)
   q.slab(('Tread tails',.001),u+e,v-e,Y+.00095,y-.071,z-.03,z,k)
   q.slab(('Rebated leading edge',.00148),u+e,v-e,y-.031,y+.006,z-.03,z,k)
   # Closed pocket. The dark aggregate is cut below finished stone.
   q.slab('Bed below inserts',u+e,v-e,y-.071,y-.031,z-.029,z-.008,k)
   q.slab(('Abrasive inset',.00058),u+e+.001,v-e-.001,y-.0695,y-.0325,z-.008,z-.00027,'groove')
   for f in [y-.0703,y-.0318]:
    q.slab('Slip strip key',u+e,v-e,f-.00067,f+.00067,z-.007,z-.00038,'edge')
   for xx in (u+.035,v-.035):
    q.cyl('Flush fixing',xx,y-.051,z-.006,z-.00019,.00375,'inox')
    q.cyl('Recessed hex',xx,y-.051,z-.00028,z-.00014,.0016,'pin',6)
   if j:
    q.slab('Honed joint',u-e,u+e,y+.0001,y+.00192,prev,z-.035,'pale')
    q.slab('Bedding between flags',u-e,u+e,Y+.0007,y-.071,z-.013,z-.0012,'putty')
   q.slab('Toe caulk',u+e,v-e,y+.0019,y+.0043,prev,prev+.0021,'putty')
  q.slab('Nosings   /   hairline in face',x+.0007,X-.0007,y+.0024,y+.0031,z-.0167,z-.0141,'putty')
 # Make the junction with the upper slab readable even from above.
 q.slab('Mezzanine expansion joint',edge,X,65.095,65.106,h-.013,h+.00011,'bronze')
 print('Limestone',len(t),'steps',flush=True)
 return q.draw()

def timber(c,m,data):
 a=data['shape'];g=a['ground'];p=a['going'];r=a['rise'];t=a['stations'];L=a['guard'];R=a['seat'];rng=Random(528)
 q=Run(c,m,'02   /   Oak, stone and power')
 asset=bpy.data.collections['Asset · Forum • double socket']
 for j,(y,z) in enumerate(data['levels']):
  w=3*p;Y=y-w;prev=z-3*r
  x=L if j<3 else a['upper_face'] if j<7 else a['benches'][0][0]
  # Upper bench ends are sheltered by a stepped stone cheek. Its
  # depth behind the handrail is inferred from the entrance view.
  free=j>=7
  if not free:
   q.outline('Folded terrace support',L,R-.005,[(Y,z-.049),(y-.028,z-.049),(y-.028,prev-.136),(Y,prev+.035)],'ash')
   q.outline('Stair-facing end panel',R-.0065,R-.0008,[(Y,z-.041),(y-.008,z-.041),(y-.008,prev+.0002),(Y,prev+.0002)],'dove')
   if j>=3:
    q.slab(('Stepped flank',.003),L,x-.002,Y,y+.009,prev,z+.127,'soft')
    q.slab(('Stepped cap',.002),L,x-.002,Y,y+.012,z+.127,z+.143,'fair')
    q.slab('Return joint',x-.0022,x-.0012,y-.005,y+.003,prev+.005,z+.12,'cement')
  else:
   q.slab(('Separate benches',.0025),x+.008,R-.008,Y+.022,y-.022,prev+.016,z-.038,'fair')
   q.slab('Black recessed plinth',x+.041,R-.041,Y+.036,y-.038,prev,prev+.024,'lacquer')
   for r0 in [x+.0015,R-.0185]:
    q.slab(('Freestanding end',.0017),r0,r0+.017,Y+.001,y+.004,prev+.015,z-.039,'fleck')
   for u,v in zip(np.linspace(x,R,6),np.linspace(x,R,6)[1:]):
    q.slab(('Back of the bench',.00115),u+.001,v-.001,Y-.001,Y+.028,prev+.015,z-.038,rng.choice(STONE))
  q.slab('Seat bed',x+.004,R-.005,Y+.001,y+.007,z-.057,z-.033,'recess')
  q.slab('Drip rebate',x+.004,R-.005,y+.006,y+.017,z-.044,z-.034,'patina')
  count=6 if j<3 else 5;cuts=np.linspace(x,R,count+1)
  for k,(u,v) in enumerate(zip(cuts,cuts[1:])):
   A=prev+.015 if free else prev+.001
   q.slab(('Honed facing',.00136),u+.001,v-.001,y-.024,y+.008,A,z-.045,rng.choice(STONE))
   if k:
    q.slab('Flush lime mortar',u-.001,u+.001,y-.01,y+.00713,A,z-.045,'pale')
   if not free:q.slab('Filled foot joint',u+.0008,v-.0008,y+.0073,y+.0103,prev,prev+.002,'putty')
  # The front arris extends 27 mm beyond each structural riser.
  for k in range(6):
   back=Y+k*w/6+.00069;front=Y+(k+1)*w/6-.00069
   if k==5:front=y+.026
   # Full-length oak boards, separated by open expansion seams.
   q.slab(('Sawn oak boards',.00149),x+.002,R-.001,back,front,z-.034,z,'plank'+str(rng.randrange(6)))
   for u in (x+.0016,R-.001):
    q.slab('End grain',u,u+.00043,back+.001,front-.001,z-.0326,z-.0013,'end')
   for x0 in [x+.054,R-.054]:
    y0=(back+front)/2
    q.cyl('Flush oak peg',x0,y0,z-.004,z+.000043,.00475,'plug',18)
    q.cyl('End of dowel',x0,y0,z+.00003,z+.000068,.0041,'end',18)
  q.slab(('Bullnose edging',.00263),x+.0015,R-.001,y+.019,y+.027,z-.029,z-.009,'mould')
  q.slab('Front inlay',x+.002,R-.003,y+.026,y+.0271,z-.024,z-.0224,'bronze')
  q.slab('End gap',x+.0005,x+.002,Y+.001,y-.002,z-.032,z-.001,'pin')
  if not free:
   # Flush double socket on each stone riser.
   o=bpy.data.objects.new('M / Double outlet %02d'%(j+1),None)
   o.instance_type='COLLECTION';o.instance_collection=asset;o.empty_display_size=.037
   q.col.objects.link(o);o.rotation_euler[2]=pi
   sx=x+(.482 if j<3 else .347)
   o.location=(sx,y+.01462,z-.178)
   q.slab(('Back box',.0023),sx-.081,sx+.081,y-.028,y+.0087,z-.224,z-.132,'putty')
 return q.draw()

def jambs(c,m,data):
 a=data['shape'];q=Run(c,m,'03   /   Blades, bearings and side panel')
 # The transfer girder stays in the old photographic study. These
 # two pairs of deep blades line up with the structural bands in plan.
 for i,(x,X,y,Y) in enumerate(a['posts']):
  z=a['ground']-.003 if i<2 else a['mezzanine']-.002
  cap=6.604
  q.slab(('Board-formed pier',.0036),x,X,y,Y,z,cap,'fair')
  q.slab(('Bearing pad',.0028),x-.009,X+.009,y-.007,Y+.007,cap,cap+.022,'cement')
  if i<2:
   q.slab(('Transfer beam',.0048),x-.013,X+.013,y-.008,74.415,cap+.022,6.934,'fair')
  for a0 in [z+.062,z+1.228,z+3.129,z+4.972]:
   if a0<cap-.016:
    q.slab('Casting split',x+.002,X-.002,Y-.002,Y+.00071,a0,a0+.0032,'cement')
    for n in [x,X]:
     q.slab('Board line',n-.00056,n+.00056,y+.002,Y-.002,a0,a0+.0032,'cement')
  for zz in np.arange(z+.476,cap-.048,1.125):
   for d in [-1,1]:
    u=x if d<0 else X
    for f in [y+.21,Y-.21]:
     q.pipe('Tie pocket',(u,f,zz),(u+.00065*d,f,zz),.0107,.0107,'cement',16)
     q.pipe('Mortar plug',(u+.00049*d,f,zz),(u+.00083*d,f,zz),.0086,.0086,'ash',16)
 # Return beside the dark bench. Positions are measured at the back
 # of the new cheek, out of its raking cap.
 yy=a['front'];xx=a['outside']
 q.slab(('Cheek return',.0027),xx,38.576,73.106,yy+.212,.044,1.119,'fair')
 q.slab(('Low cap',.00183),xx,38.58,73.106,yy+.215,1.119,1.14,'ash')
 # The side facing closes the narrow void above the lower-commons guard.
 X=a['guard'];u=31.306
 q.slab('Return at the floor',u,X+.001,73.054,yy+.001,.014,.149,'fair')
 q.slab('End of guard',u,X-.032,73.049,73.129,.119,1.137,'soft')
 q.slab('Foot of blade',31.313,X-.035,yy-.019,yy+.013,.05,.312,'fair')
 q.slab(('Side kerb',.0017),u,X-.027,73.114,yy+.013,.118,.309,'soft')
 # Short return at the edge of the upper floor slab.
 q.slab(('Landing end',.0027),X-.11,X,65.104,a['back']-a['going'],2.801,3.071,'fair')
 return q.draw()

def sweep(v):
 """Quadratic easing of mitred handrail bends, at actual radius."""
 q=[np.array(k,dtype=float)for k in v];out=[q[0]]
 for j in range(1,len(q)-1):
  a,b,c=q[j-1:j+2]
  u=a-b;w=c-b
  d=min(.043,np.linalg.norm(u)*.38,np.linalg.norm(w)*.38)
  x=b+u*d/np.linalg.norm(u);y=b+w*d/np.linalg.norm(w)
  out.extend([(1-t)**2*x+2*t*(1-t)*b+t*t*y for t in np.linspace(0,1,8)])
 return [tuple(z)for z in out+[q[-1]]]
def spines(c,m,data):
 q=Run(c,m,'04   /   Matched handrails')
 a=data['shape'];t=a['stations'];p=a['going'];r=a['rise'];g=a['ground'];C=a['spine']
 for j,last in [(0,8),(9,20)]:
  lo=t[j];hi=t[last];run=last-j
  y0=lo+.19;y1=hi-.211
  z0=g+j*r+.945;z1=g+(last+1)*r+.945
  def z(y):return z0+(z1-z0)*max(0,min(1,(lo+.102-y)/(lo+.102-hi)))
  def curve(rad,h):
   # An oval turn at each end. No rail crosses the open landing.
   right=sweep([(C+rad,y0,z0+h),(C+rad,lo+.102,z0+h),(C+rad,hi,z1+h),(C+rad,y1,z1+h)])
   rt=[(C+rad*cos(v),y1-rad*sin(v),z1+h)for v in np.linspace(0,pi,24)[1:-1]]
   left=sweep([(C-rad,y1,z1+h),(C-rad,hi,z1+h),(C-rad,lo+.102,z0+h),(C-rad,y0,z0+h)])
   end=[(C+rad*cos(v),y0-rad*sin(v),z0+h)for v in np.linspace(pi,2*pi,24)[1:]]
   return right+rt+left+end
  for radius,off,key in [(.0245,0.,'grip'),(.0084,-.0262,'patina')]:
   q.tube('Continuous return '+key,curve(.079,off),radius,key,28 if radius>.02 else 14)
  # Folded black steel flat over the support posts.
  spine=[(y0,z0),(lo+.102,z0),(hi,z1),(y1,z1)]
  for (y,zz),(Y,Z)in zip(spine,spine[1:]):
   q.outline(('Crest',.0015),C-.015,C+.015,[(y,zz+.096),(Y,Z+.096),(Y,Z+.136),(y,zz+.136)],'lacquer')
   q.outline('Spine highlight',C-.0152,C-.0122,[(y,zz+.131),(Y,Z+.131),(Y,Z+.135),(y,zz+.135)],'bronze')
  samples=[(y0,g+j*r+.0001)]+[(t[i]-.094,g+(i+1)*r)for i in range(j+2,last,3)]+[(y1,g+(last+1)*r)]
  for v,base in samples:
   top=z(v)
   q.slab(('Standard',.00145),C-.018,C+.018,v-.019,v+.019,base+.006,top+.12,'lacquer')
   q.slab(('Foot',.00175),C-.042,C+.042,v-.039,v+.039,base,base+.0074,'patina')
   q.slab(('Sole angle',.00062),C-.023,C+.023,v-.026,v+.026,base+.0074,base+.029,'lacquer')
   q.slab(('Head plate',.0011),C-.092,C+.092,v-.017,v+.017,top-.064,top-.053,'patina')
   for side in [-1,1]:
    u=C+side*.079
    q.cyl('Saddle barrel',u,v,top-.06,top-.015,.0115,'inox')
    q.cyl('Bronze saddle',u,v,top-.035,top-.019,.0152,'bronze')
    q.pipe('Carriage bolt',(C+side*.015,v,top+.067),(C+side*.0211,v,top+.067),.0067,.0067,'inox',16)
    for s in [-1,1]:
     xx=C+side*.031;yy=v+s*.027
     q.cyl('Socket ring',xx,yy,base+.007,base+.0088,.00535,'inox')
     q.cyl('Socket pin',xx,yy,base+.0088,base+.0092,.00255,'pin',6)
  q.slab(('Newel face',.00105),C-.019,C+.019,y0+.019,y0+.022,z0-.091,z0+.085,'lacquer')
 return q.draw()

def sides(s,c,m,data):
 a=data['shape'];t=a['stations'];p=a['going'];r=a['rise'];g=a['ground'];h=a['mezzanine']
 X=a['cheek'];W=a['outside'];L=a['guard']
 mid=g+9*r;bottom=a['front']+.267;top=a['back']-.38
 broken=[(bottom,g),(t[0]+.076,g),(t[8],mid),(t[9]+.08,mid),(t[-1],h),(top,h)]
 q=Run(c,m,'05   /   Side wall and guard')
 def level(y):
  v=np.array(broken[::-1])
  return float(np.interp(y,v[:,0],v[:,1]))
 def strip(label,x0,x1,y,Y,z,Z,off,height,ma):
  q.outline(label,x0,x1,[(y,z+off),(Y,Z+off),(Y,Z+off+height),(y,z+off+height)],ma)
 for i,((y,z),(Y,Z))in enumerate(zip(broken,broken[1:])):
  strip(('Flank wall',.00145),X,W,y,Y,z,Z,-.237,1.293,'fair')
  strip(('Precast coping',.0019),X-.0025,W+.0025,y,Y,z,Z,1.056,.032,'soft')
  strip('Folded flush reveal',X-.011,X+.002,y,Y,z,Z,.987,.053,'patina')
  strip('Low voltage rail',X-.013,X-.0107,y,Y,z,Z,.991,.011,'strip')
  # Handrail bearer sits under the grip, screw clearance above.
  strip('Recessed edge',X-.016,X-.01,y,Y,z,Z,1.029,.01,'bronze')
  strip('Slab side',L-.074,L+.005,y,Y,z,Z,-.224,.314,'ash')
  strip('Under the glass',L-.069,L-.001,y,Y,z,Z,.068,.083,'patina')
  strip('Glazing rebate',L-.06,L-.013,y,Y,z,Z,.147,.007,'lacquer')
  strip(('Glass upper shadow',.00127),L-.061,L-.011,y,Y,z,Z,1.06,.039,'lacquer')
  strip('Upper edge',L-.015,L-.01,y,Y,z,Z,1.088,.009,'bronze')
  n=max(1,round((y-Y)/1.069))
  for j in range(n):
   v=y-(y-Y)*j/n;u=y-(y-Y)*(j+1)/n
   d=level(v);e=level(u)
   strip('Laminated panels',L-.042,L-.026,v-.007,u+.007,d,e,.136,.943,'clearPane')
   for f in (v-.009,u+.009):
    q.slab('Ground glass perimeter',L-.039,L-.032,f-.0015,f+.0015,level(f)+.142,level(f)+1.076,'sc16LowIron')
   f=v if j else v-.006
   if not i and not j:f=y-.021
   q.slab(('Guard stile',.00125),L-.057,L-.013,f-.017,f+.017,level(f)+.068,level(f)+1.083,'lacquer')
   q.slab('Pressed side',L-.0134,L-.0122,f-.019,f+.018,level(f)+.178,level(f)+1.064,'patina')
   if y-Y>.5:
    q.slab('Shutter board joint',X-.00041,X+.00073,f-.0018,f+.0018,level(f)+.06,level(f)+1.056,'cement')
    for off in [.376,.821]:
     v0=f-.211
     q.pipe('Shutter tie',(X+.0002,v0,level(v0)+off),(X-.0012,v0,level(v0)+off),.0113,.0113,'cement',16)
     q.pipe('Grout cap',(X-.0012,v0,level(v0)+off),(X-.00137,v0,level(v0)+off),.0089,.0089,'ash',14)
   for side,base,xx in [(-1,X,X-.111),(1,L-.015,L+.067)]:
    v=(y-(y-Y)*j/n+u)/2;w=level(v)
    q.pipe('Offset bearing',(base,v,w+.868),(xx,v,w+.868),.0083,.0083,'inox',14)
    q.cyl('Rail pin',xx,v,w+.855,w+.929,.0068,'bronze')
    q.pipe('Socket plate',(base,v,w+.868),(base+.006*side,v,w+.868),.0231,.0231,'patina',24)
    for k in (-1,1):
     q.pipe('Flush stud',(base+.005*side,v,w+.868+k*.014),(base+.007*side,v,w+.868+k*.014),.0032,.0032,'inox',10)
   if y-Y>.41:
    at=(u+(y-(y-Y)*j/n))/2;H=level(at)
    light(s,'Recessed slot %02d.%d'%(i,j),(X-.053,at,H+.982),(X-.363,at,H+.147),4.7,.032,.459,(1.,.708,.398))
 for side,base,xx in [(-1,X,X-.111),(1,L-.021,L+.071)]:
  lines=[(base,bottom,g+.926)]+[(xx,y,z+.926)for y,z in broken]+[(base,top,h+.926)]
  q.tube('Oak / rake and return',sweep(lines),.023,'grip',24)
  q.tube('Offset inlay',sweep([(x,y,z-.022)for x,y,z in lines]),.0075,'patina',16)
  for y,z in [broken[0],broken[-1]]:
   q.pipe('Handrail end cover',(base,y,z+.926),(base+.007*side,y,z+.926),.034,.034,'bronze',24)
 # Top returns at the pre-existing upper guards.
 q.slab('Top end',L-.059,L-.008,top-.017,top+.018,h+.017,h+1.09,'lacquer')
 q.slab('Guard to gallery',L-.039,L-.026,64.833,top,h+.066,h+1.067,'clearPane')
 for z in (.062,1.061):q.slab('Landing return',L-.06,L-.012,64.837,top,h+z-.018,h+z+.018,'lacquer')
 return q.draw()

def install(s,m,data):
 c=collection(s.collection,TITLE)
 prepare(m)
 pieces=[flight(s,c,m,data),timber(c,m,data),jambs(c,m,data),spines(c,m,data),sides(s,c,m,data)]
 return dict(total={k:sum(x[k]for x in pieces)for k in pieces[0]},trades=pieces)
