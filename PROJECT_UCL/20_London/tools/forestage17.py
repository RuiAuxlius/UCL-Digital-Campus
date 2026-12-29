"""The front of the stalls in the auditorium configuration.

The two lifts, apron datum, underground system and seat inventories are the
same as the concert room. The added seats are separately editable instances.
A/B spacing follows the Project UCL transverse fit, not a claim about
physical aisle size or a venue operating plan.
"""
import math
from math import sin,cos,pi,tau,sqrt
from collections import Counter
import bpy,numpy as np
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from refit16 import world,write,groups
from finishes16 import solid,color,bs,surface
from seating16 import CX,CY,A
from gallery17 import Deck
from forumjoinery16 import collection
from chairs17 import seats
H=3.187;LOW=1.142;BACK=75.392-2.565;EDGE=BACK-3.085
SC='204   /   House configuration'
C2='05 Lift 2 • curved platform'
C1='03 Lift 1 • upper apron'
CUT=['01 Bent rim and soundboard','02 Fallboard','03 Keyboard','04 Duplex frame and scale',
     '05 Lid, hinges and prop','06 Legs and bronze casters','07 Pedal lyre','08 Bench',
     '07 Removable orchestra rail','10 Conductor','11 Music stands','12 Instruments',
     '13 Power and accessories','14 Pit lights','Floor and image marks','Rolled rail and lining',
     'String desk and accessories','Looms and backline','Keys and cues','Apron marks','Borrowed Light']
def arc(x):return BACK+20.-sqrt(400.-x*x)
def edge(x):return EDGE+23.-sqrt(529.-x*x)
def change(s):
 removed=Counter()
 room=list(s.objects)
 for o in room:
  name=o.users_collection[0].name if o.users_collection else ''
  if name in CUT:
   removed[name]+=1
  elif o.get('Seat')=='Stalls C8' or o.name.endswith('C8    /    pin'):
   removed['C8 ticket and accent']+=1
  elif o.type=='LIGHT' and ('Orchestra •'in o.name or any(n in o.name for n in ['Keyboard lamp','Cello desk','Brass return','Pit edge'])):
   removed['Concert lighting']+=1
  elif o.name.startswith('Gathered tabs • rigVelour'):
   removed['Tabs']+=1
  else:continue
  bpy.data.objects.remove(o,do_unlink=True)
 assert all(removed[k]for k in CUT) and removed['C8 ticket and accent']==2,removed
 # The six inner rams in this model telescope within fixed bases, and
 # are part of the same moving geometry as the grey marley and trims.
 moving=bpy.data.collections[C2]
 assert len(moving.objects)==6
 delta=A-LOW;measure={}
 for o in moving.objects:
  assert not o.parent and o.type=='MESH'
  assert o.data.users==1,(o.name,o.data.users)
  o.location.z+=delta
  o['Travel • metres']=delta
 s.view_layers[0].update()
 for o in moving.objects:
  p=world(o)
  measure[o.name]=np.round([p.min(0),p.max(0)],5).tolist()
 assert abs(measure['Grey marley • orLino'][1][2]-A)<.00001
 # Cover the removable channel along the front of row C. Keep the
 # original fixed below-floor structure in place.
 for o in bpy.data.collections['01 Concrete well and orchestra store'].objects:
  if not o.name.startswith('Guard bottom channel'):continue
  w=world(o);w[:,2]=np.minimum(w[:,2],A-.003);write(o,w)
 print('Scene change',sum(removed.values()),len(measure),flush=True)
 return dict(removed=dict(removed),platform=measure,lower=LOW,upper=A,travel=round(delta,4),stage=H,centre=[EDGE,BACK,75.392])
def finishes():
 m={}
 for k,h,r,metal in [
 ('Mask','17181E',.625,0.),('Slat','25252A',.464,0.),('Charcoal','28272B',.504,0.),('Tape','484546',.49,0.),
 ('Ink','18161A',.43,.46),('Enamel','F3F0E7',.41,.012),('Rivet','66635F',.37,.802),
 ('Honey','C18848',.42,.31),('Rail','29272B',.67,.16),('Screen','171634',.78,0.),('Web','05040C',.89,0.),
 ('Tub','653725',.744,0.),('Apricot','74412A',.705,0.),('Thread','84512F',.71,0.),('Ochre','582D1E',.725,0.),
 ('Heel','191718',.438,.43),('Birch','CEAA84',.424,0.),('Trim','7F5031',.4,0.),('Stem','28272A',.426,.585),
 ('Black','161619',.51,.36),('Cord','111014',.612,0.),('Grille','312E31',.46,.34)]:
  t=m[k]=solid('House   /   '+k,h,r,metal)
  if k in ('Tub','Apricot','Thread','Ochre'):
   surface(t,(1.,.98,.85),color(h),78.,1460.,(.65,.58,.542),(1.42,1.362,1.298),(.56,.814),.000168,.221,True)
   bs(t).inputs['Sheen Tint'].default_value=(.696,.402,.188,1.)
  if k in ('Birch','Honey','Slat','Mask'):
   surface(t,(.47,25.,6.),color(h),.86,12.,(.755,.681,.667),(1.248,1.23,1.259),(.35,.571),.000171,.189)
 return m
def apron(parent,m):
 q=Deck(parent,m,'01   /   Apron panels and nosing')
 # The sight line in p. 8 shows dark trim, individually jointed rectangular
 # panels, and a narrow honey-coloured lip under the stage decking.
 def mould(k,a,b,y,Y,z,Z,mat):
  angles=np.linspace(a,b,max(2,round((b-a)/.17)))
  for l,u in zip(angles[:-1],angles[1:]):
   q.quad(k,[(CX+x,arc(x)+s)for x,s in [(l,y),(u,y),(u,Y),(l,Y)]],z,Z,mat)
 mould('Cavity',-6.345,6.345,.021,.091,LOW+.031,H-.115,'Mask')
 mould('Bottom weather strip',-6.35,6.35,-.008,.023,A+.006,A+.077,'Ink')
 # Stagger the board edges by a few millimetres at each rib.
 for i in range(11):
  a=-6.344+i*1.153;b=a+1.153
  mould('Masking returns',a+.007,b-.007,.008,.028,A+.062,H-.091,'Charcoal')
  mould('Vertical stiles',a+.004,a+.043,-.018,.014,A+.017,H-.078,'Black')
  mould('Top return',a+.043,b-.008,-.016,.016,H-.207,H-.169,'Slat')
  mould('Lower return',a+.043,b-.008,-.016,.014,A+.083,A+.118,'Slat')
  l,r=a+.082,b-.079
  pts=[(CX+x,arc(x)-.024,H-.072)for x in np.linspace(l,r,13)]
  q.tube('Apron bead',pts,.0175,'Honey',18)
  q.tube('Bead shadow',[(u,v+.015,w-.015)for u,v,w in pts],.018,'Trim',12)
  for x in [a+.025,b-.031]:
   for z in (A+.104,H-.244):
    q.pipe('Pressed screw',(CX+x,arc(x)-.019,z),(CX+x,arc(x)-.022,z),.006,.006,'Rivet',10)
 for u,v in zip(np.linspace(-6.36,6.36,98),np.linspace(-6.36,6.36,98)[1:]):
  q.quad('Flush pit joint',[(CX+x,edge(x)+a)for x,a in [(u,-.105),(v,-.105),(v,.015),(u,.015)]],A-.013,A+.00064,'Tape')
 q.draw()
 return dict(bays=11,curvature_m=20.,front=[round(CX,4),round(BACK,4),H])
def iso(row,i):
 count,pitch,rad,y=((22,.531,21.79,71.031)if row=='A'else(26,.49,22.61,70.181))
 a=pitch*(i-(count+1)*.5)/rad
 return CX+rad*sin(a),y+rad*(1.-cos(a)),pi+a,pitch/.542
def transform(x,y,r,width,u,v,z):
 return x+cos(r)*width*u-sin(r)*v,y+sin(r)*width*u+cos(r)*v,A+z


def mark(col,words,point,x,y,z,scale,mat):
 key='Inlay   /   '+words
 data=bpy.data.curves.new(key,'FONT');data.body=words
 data.align_x='CENTER';data.align_y='CENTER';data.size=scale;data.extrude=.00025;data.resolution_u=5
 data.materials.append(mat)
 ob=bpy.data.objects.new(key,data);col.objects.link(ob)
 axes=np.stack([x,y,z],axis=1);assert np.linalg.det(axes)>.9999
 ob.rotation_mode='QUATERNION';ob.rotation_quaternion=Matrix(axes).to_quaternion()
 ob.location=point
 return ob
def seating(s,parent,m):
 old=seats(s);style={}
 for row,j in [('C',1),('C',2),('C',3),('C',5),('C',11),('C',12),('D',2)]:
  chair=next(o for o in old if o.get('Stalls row')==row and o['Place']==j)
  style.setdefault(chair['Seat class'],[]).append(chair.instance_collection)
 assert len(style[550])==4 and len(style[520])==3
 arm=bpy.data.collections['Asset · BT16 aisle arm']
 count=0;classes=Counter()
 for row,n in [('A',22),('B',26)]:
  col=collection(parent,'02   /   Front stalls   •   '+row)
  q=Deck(col,m,'Fixing plates   /   '+row)
  for i in range(1,n+1):
   x,y,r,w=iso(row,i)
   nom=520 if (row=='B'and i>24)else 550
   key=f'Removable   /   {row} {i:02d}'
   o=bpy.data.objects.new(key,None);col.objects.link(o);o.empty_display_size=.049
   o.location=(x,y,A);o.rotation_euler.z=r;o.scale.x=w;o.instance_type='COLLECTION'
   o.instance_collection=style[nom][(i+int(row=='B'))%len(style[nom])]
   o['Removable']=True;o['Seat index']=497+count;o['Stalls row']=row
   o['Place']=i;o['Seat class']=nom
   o['Nominal size only']='Clear widths adapted to the extents of the model lift'
   classes[nom]+=1;count+=1
   def p(u,v,z):return transform(x,y,r,w,u,v,z)
   # The front row of the second camera faces the stage, so the labels
   # on the back face out into the audience. Matrices are right-handed.
   along=np.array([cos(r),sin(r),0.]);into=np.array([-sin(r),cos(r),0.])
   up=np.r_[0.,0.,1.]
   q.quad(('Number plaque',.0012),[p(u,v,0)[:2]for u,v in [(-.026,.236),(.026,.236),(.026,.242),(-.026,.242)]],A+.86,A+.884,'Ink')
   mk=mark(col,str(i),p(0,.2424,.872),-along,up,into,.020,m['Enamel'])
   mk['Place']=i;mk['Stalls row']=row
   # Shared foot irons terminate in a separate pad on the far aisle.
   q.quad(('Lower fixing',.001),[p(u,v,0)[:2]for u,v in [(-.27,.017),(.27,.017),(.27,.047),(-.27,.047)]],A+.0006,A+.009,'Ink')
   for u in (-.208,.209):
    q.pipe('Recessed stud',p(u,.032,.009),p(u,.032,.012),.006,.005,'Rivet',10)
   if i==n:
    end=bpy.data.objects.new('End pad   /   '+row,None)
    col.objects.link(end);end.empty_display_size=.014;end.location=p(-.251,0,0)
    end.rotation_euler.z=r;end.scale.x=w;end.instance_type='COLLECTION';end.instance_collection=arm
   if i in (1,n):
    side=1 if i==1 else -1
    shapes=[(-.145,.562),(.14,.562),(.11,.008),(-.121,.008),(-.134,.334)]
    faces=[(0,1,2,3,4),(9,8,7,6,5)]+[(k,(k+1)%5,(k+1)%5+5,k+5)for k in range(5)]
    if side<0:faces=[tuple(reversed(f))for f in faces]
    q.add(('Folded end',.0012),[p(u*side,v,z)for u in (.279,.298)for v,z in shapes],faces,'Black')
    q.tube('Plate roll',[p(.296*side,v,.5623)for v in (-.146,.14)],.0031,'Rivet',9)
    q.tube('End circle',[p(.299*side,.045*cos(t),.418+.045*sin(t))for t in np.linspace(0,tau,41)],.00165,'Enamel',8,False)
    mark(col,row,p(.3003*side,0,.418),side*into,up,side*along,.069,m['Enamel'])
  q.draw()
 return dict(places=count,stalls=389,main_circle=132,slips=24,total=len(old)+count,
             rows={'A':22,'B':26},styles={str(k):v for k,v in classes.items()})
def floor(s):
 objects=[o for o in s.objects if o.get('Seat index')is not None]
 assert len(objects)==545 and sorted(o['Seat index']for o in objects)==list(range(545))
 assert len({o['Seat index']for o in objects if o.get('Stalls row')})==389
 assert len([o for o in objects if o.get('Slip')])==24
 assert not any(o.get('Seat')=='Stalls C8'for o in s.objects)
 v=[];f=[]
 for key in ('Grey marley • orLino','First lift • apron • weDance','Stage floor • weDance'):
  o=s.objects[key];a=world(o);offset=len(v);v.extend(a.tolist())
  for face in o.data.polygons:
   if face.normal.z>.99:f.append([i+offset for i in face.vertices])
 floor=BVHTree.FromPolygons(v,f)
 def gap(x,y,z):
  hit,normal,i,d=floor.ray_cast(Vector((x,y,z+.075)),Vector((0.,0.,-1.)),.153)
  assert hit is not None,(x,y,z)
  return abs(hit.z-z)
 raised=[o for o in objects if o.get('Removable')]
 assert sorted(o['Place']for o in raised if o['Stalls row']=='A')==list(range(1,23))
 assert sorted(o['Place']for o in raised if o['Stalls row']=='B')==list(range(1,27))
 probes=[];clear=[];rear=[]
 for o in raised:
  x,y,r,w=iso(o['Stalls row'],o['Place'])
  assert np.linalg.norm(np.asarray(o.location)-[x,y,A])<.00002
  assert o.instance_collection and 'Regular'in o.instance_collection.name
  for u in (-.263,0.,.258):
   for v in (-.122,.021,.169):
    a=o.matrix_world@Vector((u,v,0))
    probes.append(gap(*a))
    z=a.x-CX
    clear.append(min(6.366-abs(z),arc(z)-.013-a.y,a.y-edge(z)-.015))
  if o['Stalls row']=='A':
   for u in (-.215,0.,.215):
    a=o.matrix_world@Vector((u,-.251,.42));rear.append(arc(a.x-CX)-a.y)
 # Probe the whole transfer line under the front rail.
 for x in np.linspace(-6.341,6.341,91):
  for f in (.012,.5,.988):
   y=(1-f)*edge(x)+f*arc(x)
   probes.append(gap(CX+x,y,A))
 print('Supports',len(probes),max(probes),min(clear),'clear',min(rear),flush=True)
 assert min(clear)>.002 and max(probes)<.000045 and len(probes)==705
 ref=[o for o in s.objects if o.type=='FONT'and o.get('Place')]
 assert len(ref)==48
 return dict(seats=len(objects),installed=len(raised),number_plates=len(ref),surface_tests=len(probes),max_mm=round(max(probes)*1000.,4),
   min_to_edge_mm=round(1000*min(clear),3),min_to_lip_m=round(min(rear),4))
