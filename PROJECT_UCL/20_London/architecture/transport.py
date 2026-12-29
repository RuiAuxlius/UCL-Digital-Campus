"""Moving traffic. Time is 24 frames per second. The approach, hold and release
share one longitudinal displacement per lane, avoiding passing through other cars.
"""
from math import *
from random import Random
import json,geo
from geo import group,box,cyl,beam,mesh,instance,label
import motorcar as car
import routemaster as bus
import streets
from campus_api import camera,CAMERAS,ROUTES
from wings import Face
from pathlib import Path
PALETTE=car.PALETTE
PALETTE.update(vehGreen='37BF91',vehSleep='172322',vehRed='DF2824',vehAmber='F7A43A',walkRed='D83E30',walkGreen='2FBE83',pedNo='D92A22',walkEmerald='28D789',cabRubber='292C2F')
VEHICLES=[];LIB={}
def signal(x,y,sgn):
 g=Face(x,y,sgn*pi/2)
 for h,r,m in [(0,.089,'iron'),(.448,.058,'camdenCharcoal'),(3.481,.071,'camdenCharcoal')]:
  cyl('Head support',(x,y,h/2+.018),r,h+.034,m,12)
 cyl('Foundation',(x,y,.158),.097,.341,'iron',12,.082)
 g.b(0,.165,2.836,.468,.222,1.056,'iron','Visor box',.018)
 g.b(0,.292,2.836,.447,.035,1.032,'sash','White keyline',.012)
 g.b(0,.324,2.836,.407,.035,.995,'black','Signal',.011)
 main=abs(x+10)<4
 for j,m in enumerate(('vehRed','vehAmber','vehGreen') if main else ('vehSleep','vehSleep','walkEmerald')):
  z=3.146-.313*j
  g.rod((0,.338,z),(0,.364,z),.119,'iron',24)
  g.rod((0,.355,z),(0,.378,z),.098,m,24)
  for k in range(12):
   a=pi*k/12;b=pi*(k+1)/12
   mesh('Signal brow',[g.p(.123*cos(i),d,z+.123*sin(i))for i,d in ((a,.345),(a,.531),(b,.531),(b,.345))],[(0,1,2,3)],'camdenCharcoal',True)
 g.b(.108,.109,1.142,.171,.195,.305,'ochre','Case',.023)
 g.b(.108,.205,1.142,.155,.028,.269,'coachBlack','Panel',.007)
 g.rod((.113,.214,1.058),(.113,.253,1.058),.035,'hubBright',12)
 g.b(.107,.171,2.107,.262,.144,.37,'coachBlack','Pedestrian head',.021)
 g.b(.107,.254,2.109,.215,.023,.326,'shadow','Cover')
 ped='walkRed' if main else 'pedNo'
 for a,b in [((.111,2.169),(.111,2.078)),((.111,2.091),(.082,2.014)),((.111,2.091),(.143,2.014)),((.111,2.17),(.067,2.107)),((.111,2.17),(.155,2.107))]:
  g.rod((a[0],.268,a[1]),(b[0],.268,b[1]),.009,ped,6)
 g.rod((.111,.249,2.194),(.111,.268,2.194),.022,ped,10)
 if main:
  # Separate green aspect. The moving symbol is illuminated during the halt.
  g.b(.107,.171,1.783,.262,.144,.326,'coachBlack','Walk aspect',.018)
  g.b(.107,.254,1.783,.215,.023,.301,'shadow','Cover')
  for a,b in [((.119,1.837),(.093,1.758)),((.093,1.758),(.034,1.691)),((.093,1.758),(.157,1.691)),((.114,1.817),(.056,1.809)),((.119,1.811),(.175,1.788))]:
   g.rod((a[0],.268,a[1]),(b[0],.268,b[1]),.01,'walkGreen',6)
  g.rod((.131,.249,1.866),(.131,.268,1.866),.022,'walkGreen',10)
def prepare():
 import lodges
 lodges.signal=signal
def distance(t):
 # d=0 at the Main Quad pedestrian phase. Cruise enters a smooth 3.6 second deceleration.
 t=max(0.,min(60.,t))
 if t<4.1:return (t-5.9)*5.36
 if t<7.7:return -5.36*(7.7-t)**2/(2*3.6)
 if t<15.21:return 0
 t-=15.21
 if t<3.2:return 4.886*t*t/6.4
 d=4.886*(min(t,15.524)-1.6)
 if t<15.524:return d
 x=min(t-15.524,4.23);d+=4.886*x*(1.-x/8.46)
 if t<26.51:return d
 x=min(t-26.51,2.96);d+=3.46*x*x/5.92
 if t<29.47:return d
 x=min(t-29.47,8.35);d+=3.46*x
 if t<37.82:return d
 x=min(t-37.82,3.1)
 return d+3.46*x*(1-x/6.2)
def euston(y):
 points=[(-208.,-225.),(-153.913,-212.485),(-102.905,-200.383),(-75.98,-191.834),(-57.153,-184.149),(-46.892,-179.991),(-27.984,-171.525),(3.496,-168.151),(71.676,-160.631),(99.,-158.9)]
 return car.curve(points,y)[0]
def placement(item,t):
 if item['road']=='Underpass':
  from euston import through_pose
  return through_pose(item,t)
 if item['road']=='Euston':
  y=item['base']+min(t,46.37)*4.161
  x=euston(y)-1.19
  a=atan2(1.12,euston(y+.56)-euston(y-.56))
  return (x,y,-.058),a,(y-item['base'])*1.039
 s=item['lane'];x=item['base']+s*distance(t);u=s*(1.614+item['drift'])
 return streets.asphalt(x,u,-.003),streets.bearing(x)+(pi if s<0 else 0),distance(t)-distance(0)
def place(fleet,b,s,road='Gower'):
 idx=len(VEHICLES);r=Random(583+idx);d=LIB[fleet]
 key='TX %02d · '%idx+fleet
 item=dict(id=idx,label=key,key=fleet,road=road,base=b,lane=s,drift=r.uniform(-.087,.079),asset=d)
 VEHICLES.append(item)
 xyz,a,_=placement(item,0)
 group('43 Moving traffic / '+key);instance(d['name'],xyz,a)
 for x in d['axles']:
  for s in (-1,1):
   p=(xyz[0]+cos(a)*x-sin(a)*s*d['track'],xyz[1]+sin(a)*x+cos(a)*s*d['track'],xyz[2]+d['r'])
   instance('Traffic · radial wheel',p,a+(pi if s<0 else 0),d['r'])
def build():
 car.wheel()
 variants=[('Hackney','cab','coachJet','LC 20 UCL'),('Hampstead','estate','coachLeaf','CX 21 WCD'),('Euston','van','coachBone','MP 25 EUS'),('Bedford','hatch','coachBerry','BF 69 QWE'),('Aldenham','estate','coachDusk','BA 73 YSD'),('Camden','hatch','coachPebble','CT 21 DUM'),('Fitzroy','estate','coachAzure','JT 19 AXB'),('Holborn','van','coachAzure','LS 23 ORC')]
 for i,(name,kind,m,plate) in enumerate(variants):LIB[name]=car.Car(kind,m,plate,i%2==0).make(name)
 LIB['390']=bus.build()
 # Anchor positions at the phase. Black cabs and local traffic use Gower Street.
 for s,data in [
 (1,[(-118.7,6),(-93.46,0),(-78.23,3),(-61.33,7),(-41.25,1),(-26.4,5),(-17.12,0),(49.92,2),(82.01,4),(110.12,0),(179.93,6),(197.45,5),(226.06,4),(250.1,0),(288.4,3),(310,2),(341.1,1),(415.03,0),(464.27,6)]),
 (-1,[(-28.845,7),(-2.64,4),(7.3,3),(21.31,0),(49.44,6),(81.67,5),(126.2,4),(161.58,0),(201.84,1),(274.22,2),(296.7,3),(333.23,5),(384.2,0),(451.8,2),(516.24,1),(555.81,6)])]:
  for x,k in data:place(variants[k][0],x,s)
 place('390',-118.61,1,'Euston')
 for k,x in [(5,-143.17),(0,-160.13),(2,-99.12),(1,-81.43)]:place(variants[k][0],x,1,'Euston')
 import sys
 if 'euston'in sys.modules:
  for k,y in [(2,-218.715),(4,-190.614),(3,-173.255),(0,-133.803),(5,-90.87),(6,-71.633),(1,-49.247)]:
   place(variants[k][0],y,1,'Underpass')
  for k,y in [(4,-98.247),(2,-72.133),(3,-44.27),(1,-13.467),(6,3.471),(0,28.725),(5,58.317),(7,69.443)]:
   place(variants[k][0],y,-1,'Underpass')
 # Walk on the west pavement rather than walking down a live carriageway.
 for title in list(ROUTES):
  if 'Cruciform to Grant' in title:
   p=ROUTES[title];ROUTES[title]=[p[0],(2.351,-81.33,1.62),(18.172,-81.806,1.613),(32.174,-81.682,1.613),(38.191,-81.706,1.605),(44.947,-82.216,1.601),(46.53,-83.37,1.606),(47.528,-87.28,1.613),(47.546,-94.549,1.613),*p[-2:]]
 for i,title,p,t,l,e in [
 (259,'A wait on Gower Street',(105.135,-72.466,1.075),(62.37,-73.311,1.923),75.,.018),
 (260,'Northward · Gower Place',(34.91,-78.814,1.714),(-37.268,-73.37,4.127),62,.076),
 (261,'Hackney carriage',(90.117,-77.546,1.151),(78.491,-73.479,1.486),59,.031),
 (262,'Outside Dillons',(224.55,-79.652,1.523),(255.748,-66.116,3.331),37,.097),
 (263,'London · Route 390',(-180.381,-56.705,1.791),(-200.631,-112.338,4.27),60,.073),
 (264,'Twenty miles per hour',(3.72,-69.921,.838),(53.615,-74.06,2.061),57,.098)]:
  camera(i,title,p,t,l);CAMERAS[i]['shift']=e
def apply_materials():
 import bpy,finishes
 from busproof import apply_materials as bus_finishes
 bus_finishes()
 for key in ['vehRed','vehAmber','vehGreen','walkEmerald','walkRed','walkGreen','pedNo']:
  m=bpy.data.materials.get(key)
  if not m:continue
  b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
  b.inputs['Base Color'].default_value=(.008,.012,.017,1)
  b.inputs['Emission Color'].default_value=finishes.colour(key)
  b.inputs['Emission Strength'].default_value=3.147 if key in ('vehGreen','walkEmerald','walkRed','pedNo')else 0.
  b.inputs['Coat Weight'].default_value=.33
  m.cycles.emission_sampling='NONE'
def linear(ob):
 if not ob.animation_data:return
 for la in ob.animation_data.action.layers:
  for st in la.strips:
   for bag in st.channelbags:
    for c in bag.fcurves:
     for k in c.keyframe_points:k.interpolation='LINEAR'
def animate(s,cam,report):
 import bpy
 for item in VEHICLES:
  d=item['asset'];col=bpy.data.collections[item['label']]
  ob=next(o for o in col.objects if o.instance_collection.name=='Asset · '+d['name'])
  ob['unit']='m';ob['route']=item['road'];ob['direction']=item['lane'];ob['tyre_radius']=d['r']
  tyres=[o for o in col.objects if o!=ob]
  assert len(tyres)==4
  xyz,a,_=placement(item,0.)
  for o in tyres:
   x,y=o.location.x-xyz[0],o.location.y-xyz[1]
   o.parent=ob
   o.location=(cos(a)*x+sin(a)*y,-sin(a)*x+cos(a)*y,d['r'])
   o.rotation_euler=(0,0,0 if o.location.y>0 else pi)
  times=sorted(set([0.,4.1,7.7,15.21,18.41,30.734,34.964,41.72,44.68,53.03,56.13,60.,46.37]+[j*.33333333333 for j in range(181)]))
  from fastcurves import curves
  frames=sorted(set(round(24*t)+1 for t in times))
  xyz,yaw,spin=zip(*(placement(item,(f-1)/24)for f in frames))
  path={'location':xyz,('rotation_euler',2):yaw}
  if item['road']=='Underpass':
   from euston import tilt
   path[('rotation_euler',1)]=[tilt(item,(f-1)/24)for f in frames]
  curves(ob,frames,path)
  for w in tyres:
   curves(w,frames,{('rotation_euler',1):[roll/d['r']*copysign(1,w.location.y) for roll in spin]})
 # The main pedestrian crossing has a complete red + amber start cycle.
 for k,times in [('vehRed',[(0,0),(6.6,1),(14.98,0)]),('vehGreen',[(0,1),(4.23,0),(14.98,1)]),('vehAmber',[(0,0),(4.23,1),(6.6,0),(13.67,1),(14.98,0)]),('walkRed',[(0,1),(7.719,0),(13.33,1)]),('walkGreen',[(0,0),(7.719,1),(13.33,0)])]:
  m=bpy.data.materials.get(k)
  if not m:continue
  b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
  p=b.inputs['Emission Strength'];last=0
  for t,v in times:
   f=round(t*24)+1
   if f>1:p.default_value=last;p.keyframe_insert(data_path='default_value',frame=f-1)
   p.default_value=last=v*3.94;p.keyframe_insert(data_path='default_value',frame=f)
  linear(m.node_tree)
 report['traffic']=VEHICLES
