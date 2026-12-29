"""The compact arrays, upper fills and two apron cabinets.
Display geometry in metres, matching visible envelopes, hardware and counts.
The angles, mountings and placement in this recital are interpretations.
"""
from collections import Counter
from math import pi,sin,cos,sqrt,tau,asin
import numpy as np
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from forumjoinery16 import collection
from gallery17 import Deck,units
from refit16 import world
from portal17 import H
from seating16 import A,CX,CY,E
from chairs17 import spec
TITLE='203   /   House sound'
class Cabinet:
 def __init__(self,r,x,y,a):
  self.r=r;self.x=x;self.y=y
  self.axis=np.r_[cos(a),sin(a)];self.N=np.r_[sin(a),-cos(a)]
 def xy(self,u,t):return np.r_[self.x,self.y]+u*self.axis+t*self.N
 def pt(self,u,t,z):return (*self.xy(u,t),z)
 def rail(self,k,a,b,d,m,n=10):
  self.r.rod(k,self.pt(*a),self.pt(*b),d,m,n)
 def box(self,k,x,t,z,w,d,h,m):
  a=self.xy(x-w/2,t);b=self.xy(x+w/2,t)
  self.r.strip(k,a,b,-d/2,d/2,z-h/2,z+h/2,m,self.N)
 def drivers(self,name,width,depth,height,z,kind,sign):
  # Faces have their own inset and perforated metal. Only the pitched
  # halo shells taper. Keep cable channels outside their rear corners.
  w=width*.5;h=height*.5;d=depth*.5
  halo=kind=='HALO-C';low=kind=='EMS-118'
  if halo:tw=w-.029
  else:tw=w if low else w*.793
  corners=[self.xy(-tw,-d),self.xy(tw,-d),self.xy(w,d-.003),self.xy(-w,d-.003)]
  self.r.quad(('Birch case',.0031),corners,z-h,z+h,'Rack')
  rough=.0048 if halo else .007
  self.box(('Perforated grille',.0011),0.,d-.002,z,width-.015,.004,height-.019,'Mesh')
  # Round edge folded over the dark grille. Recess a separate line of
  # narrow, repeating vertical ribs; the grille itself uses a woven normal.
  for sg in (-1,1):
   self.box('Flange',sg*(w-.0072),d-.003,z,.011,.007,height-.007,'Lacquer')
   self.box('Flange',0,d-.003,z+sg*(h-.006),width-.008,.007,.009,'Rim')
   for k in (-1,1):
    u=sg*(w-.011)
    self.rail('Star head',(u,d-.001,z+k*(h-.014)),(u,d+.0011,z+k*(h-.014)),.0025,'Tin',6)
  n=max(18,round((width-.032)/.00961))
  for u in np.linspace(.016-w,w-.016,n):
   self.box('Expanded steel',u,d+.0004,z,.00134,.00163,height-.021,'Rim')
  self.box('Bottom seam',0.,-d+.002,z-h+.014,tw*1.86,.011,.011,'Casing')
  self.box('Serial plate',0,d+.0023,z-h+.031,.041,.003,.019,'Baffle')
  self.box('Red marker',.0122,d+.004,z-h+.031,.009,.001,.011,'Label')
  self.box('Silver marker',-.007,d+.004,z-h+.031,.018,.001,.0046,'Palladium')
  for sg in (-1,1):
   if halo:
    self.box(('Hinge',.001),sg*(w+.001),d-.058,z,.008,.095,height-.026,'Baffle')
    for offset in (-.064,.064):
     self.rail('Pin',(sg*(w-.004),d-.067,z+offset),(sg*(w+.016),d-.067,z+offset),.009,'Zinc',12)
     self.rail('Hole',(sg*(w+.012),d-.067,z+offset),(sg*(w+.0163),d-.067,z+offset),.004,'Rack')
    self.box('Tie plate',sg*(tw+.009),-.15,z,.007,.056,height-.004,'Alloy')
   elif low:
    self.box(('Recessed grip',.002),sg*(w+.001),-.049,z+.086,.008,.176,.096,'Black')
    self.rail('Side handles',(sg*(w+.006),-.119,z+.095),(sg*(w+.006),.018,z+.095),.016,'Rack',14)
    for e in (-1,1):
     self.box(('Bumpers',.003),sg*(w-.043),e*(d-.054),z-h-.005,.048,.051,.014,'Rubber')
   else:self.rail('Cable terminal',(sg*.046,-d+.004,z),(sg*.046,-d-.006,z),.012,'Zinc',10)
 def chain(self,heights,cap,slot):
  r=self.r;h=heights[0]+.113
  self.box(('Cradle',.003),0,0,h+.016,.522,.412,.035,'Lacquer')
  for sg in (-1,1):
   self.box('Side clamp',sg*.242,0,h+.046,.025,.306,.022,'Baffle')
   for u in (-.109,.109):
    self.rail('Linked drop',(sg*.209,u,h+.05),(sg*.209,u,cap),.008,'Tin')
    self.rail('Short sleeve',(sg*.209,u,h+.057),(sg*.209,u,min(h+.115,cap)),.016,'Baffle')
    self.rail('Pad',(sg*.209,u,cap-.031),(sg*.209,u,cap),.032,'Lacquer',14)
  x=.112 if slot>0 else -.112
  r.tube('Cable loom',[self.pt(x,-.17,heights[-1]),self.pt(x,-.24,heights[-1]),self.pt(x,-.259,heights[-1]+.084),
   self.pt(x*.91,-.222,h+.034),self.pt(x,-.188,h+.061),self.pt(x,-.128,cap)],.008,'Lead',12)
def build(s,c,m):
 q=spec('Sound');items={p['model']:p for p in q['catalogue']}
 stats=Counter();positions=[]
 def add(o,k,x,y,z,a,sign,down=False):
  w,d,h=items[k]['body_WDH_m']
  if down:w,h=h,w
  o.drivers(k,w,d,h,z,k,sign)
  stats[k]+=1
  positions.append([k,*[round(float(v),7)for v in(x,y,z,a,w,d,h)]])
 for j,key in enumerate(['centre','stalls','sub']):
  spec_=q['suggestions'][j];assert key==spec_['role']
  for sign in ((0,) if j==0 else (-1,1)):
   x,y,z=spec_['proposed_centre_m'];ang=-sign*spec_['F_angle_rad']
   x=abs(x)*sign
   if j==2:
    z+=.012
    if sign<0:x=-6.899
   if j==2 and sign==1:
    # The right landing includes the short flight up to the apron.
    # Keep the near corner clear of both this and the band staircase.
    x=7.207;y=-2.789;ang=-.023
   r=Deck(c,m,'Stack   /   '+key+'   '+str(sign))
   o=Cabinet(r,x,y,ang)
   if j!=2:
    for h in spec_['module_centres_z_m']:
     add(o,'HALO-C',x,y,h,ang,sign)
    cap=5.186 if j else 12.354
    o.chain(spec_['module_centres_z_m'],cap,sign)
    if not j:
     r.slab('Crossbar',-.474,.474,y-.192,y+.192,cap-.017,cap+.051,'Rack')
     for sg in (-1,1):r.cyl('Suspension',sg*.326,y,cap+.041,14.589,.016,'Alloy')
   else:add(o,'EMS-118',x,y,z,ang,sign)
   r.finish()
 for sign in (-1,1):
  r=Deck(c,m,'Fills   /   '+str(sign))
  for x0 in (1.787,4.91):
   x=x0*sign;y=-2.63+20-sqrt(400-x*x)+.161
   a=asin(x/20);o=Cabinet(r,x,y,a)
   add(o,'EMS-61',x,y,H+.1045,a,sign,True)
   for u in (-.131,.131):o.box('Pads',u,.006,H+.0039,.031,.154,.0078,'Rubber')
   o.r.tube('Apron cord',[o.pt(.005,-.083,H+.087),o.pt(.006,-.144,H+.013),o.pt(.027,-.186,H+.004),
    o.pt(.294*sign,-.179,H+.005),o.pt(.551*sign,-.215,H+.004)],.0038,'Lead',8)
  for k,x,y,z,a in [('EMS-129',6.21,-1.955,9.024,.617),('EMS-81X',8.05,-5.41,9.022,.216)]:
   x*=sign;a*=-sign;o=Cabinet(r,x,y,a)
   add(o,k,x,y,z,a,sign)
   w,d,h=items[k]['body_WDH_m']
   for sg in (-1,1):
    u=sg*(w/2+.007)
    o.box('Lateral yoke',u,0,z+h*.321,.016,.041,h*.745,'Baffle')
    o.rail('Pivot',(u-sg*.037,0,z),(u+sg*.021,0,z),.019,'Rim')
   o.box('Bridge',0,0,z+h*.68,w+.038,.063,.019,'Baffle')
   o.rail('Saddle',(0,.019,z+h*.68),(0,-.539,z+h*.68),.024,'Rim')
   o.box('Back clamp',0,-.533,z+h*.68,.141,.069,.178,'Rim')
  r.finish()
 print('Sound',stats,flush=True)
 assert all(items[k]['count']==v for k,v in stats.items())
 return dict(cabinet=positions,counts=dict(stats),source=q['source'],note=q['position_note'])

def audit(s,record):
 # Independent mesh checks. The rig and cable brackets are deliberately
 # in contact with the architecture. Check cabinet shells, not the steel.
 cabinets=[];room=[];names=[];hulls=[]
 for o in s.objects:
  if o.type!='MESH':continue
  parent=o.users_collection[0].name
  if parent.startswith(('Stack   /','Fills   /')):
   if o.name.startswith('M / Birch case'):cabinets.append(o)
   continue
  p=world(o)-[CX,CY,0.]
  # Exclude the rest of the building; test the full stage and audience side.
  a=p.min(0);b=p.max(0)
  if np.any(a>[8.73,.1,11.21]) or np.any(b<[-8.73,-5.99,2.301]):continue
  n=len(room);room.extend(p.tolist());mesh=o.data
  mesh.calc_loop_triangles();tri=np.zeros(3*len(mesh.loop_triangles),np.int32)
  mesh.loop_triangles.foreach_get('vertices',tri)
  hulls.extend((tri.reshape(-1,3)+n).tolist());names.extend([o.name]*(len(tri)//3))
 r=BVHTree.FromPolygons(room,hulls,all_triangles=True)
 near=[];ov=[];engines=0
 for ob in cabinets:
  q=world(ob)-[CX,CY,0.]
  for face in range(len(q)//8):
   ids=np.arange(8)+8*face;p=q[ids]
   k=BVHTree.FromPolygons(p,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
   centre=p.mean(0)
   hits=sorted({names[i]for i,j in r.overlap(k)})
   if hits:ov.append([np.round(centre,4).tolist(),hits[:10]])
   m=min(r.find_nearest(x)[3]for x in p)
   near.append(round(float(m),6));engines+=1
 assert engines==len(record['cabinet'])==23,engines
 print('Cabinets',len(cabinets),'objects',engines,'tested against',len(hulls),'overlap',ov,flush=True)
 assert not ov,ov
 return dict(cabinets=engines,bounds_check=True,triangles=len(hulls),near=sorted(near),overlap=ov)

