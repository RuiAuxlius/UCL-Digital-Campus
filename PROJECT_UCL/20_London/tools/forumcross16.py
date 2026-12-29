"""Connections from the new stair out to the surrounding structure.

The bridge at L1 projects to the deep pair of blades in sheet 2.
The adjacent flight and balcony widths are reconciled with the available
clearance in this model. These are assembly assumptions, not surveyed.
"""
import math
from math import pi
from random import Random
import numpy as np
import bpy
from mathutils import Vector
from refit16 import world,groups,write,light
from forumjoinery16 import Run,TITLE,STONE,collection
from finishes16 import tint,bs

def connect(s,doc,m):
 c=bpy.data.collections[TITLE];q=Run(c,m,'06   /   First floor and borrowed light')
 shape=doc['shape'];t=shape['stations'];g=shape['ground'];M=shape['mezzanine']
 a=shape['posts'][0][2];p=shape['going'];G=shape['guard'];P=shape['posts'][0][0]
 b=shape['posts'][-1][3];w=shape['outside']
 rng=Random(7883)
 # The slab runs past the beam and the end of the lowest flight. Four
 # panels span the atrium. The adjoining upper stair has a clear opening.
 q.slab(('Transfer',.0028),31.352,40.577,a,74.119,6.626,7.185,'fair')
 q.slab('Floor beyond the opening',31.352,40.58,a,74.103,7.184,7.22,'fleck')
 q.slab(('Trim to bridge',.0029),31.345,40.578,a-.127,a+.071,6.589,7.146,'soft')
 q.slab('Bronze underside return',31.354,40.549,a-.114,a-.084,6.584,6.592,'patina')
 for i in range(8):
  x=31.35+i*1.1528
  q.slab(('Fair-faced soffit',.00123),x+.001,x+1.151,a+.013,74.117,6.598,6.628,'fair' if i%4 else 'ash')
  q.slab('Grout seam',x-.0018,x+.001,a+.018,74.11,6.599,6.61,'cement')
  for y in [a+.391,73.723]:
   for u in [x+.173,x+.954]:
    q.cyl('Plywood socket',u,y,6.59711,6.599,.0105,'cement',16)
    q.cyl('Socket plug',u,y,6.59685,6.5973,.0084,'ash',16)
  if i in (1,3,5,7):
   u=x+.53;y=a+.657
   for z,R,k in [(6.594,.048,'lacquer'),(6.591,.042,'bronze'),(6.588,.035,'pin'),(6.587,.026,'edge')]:
    q.cyl('Recess into transfer beam',u,y,z,z+.0038,R,k,28)
 # Gallery proscenium at the rear. Reinstate side returns over the void.
 q.slab(('Landing beam',.0023),31.38,40.662,65.02,65.61,6.585,7.18,'fair')
 q.slab('Mullion at reveal',31.376,40.531,65.609,65.625,6.584,6.609,'soft')
 for i,(x0,x1) in enumerate([(34.284,34.493),(38.082,38.267)]):
  q.slab(('Gallery blade',.0037),x0,x1,64.324,65.462,7.178,10.773,'fair')
  for z in [7.863,9.438]:
   q.slab('Construction line',x0,x1,65.46,65.4624,z,z+.003,'cement')
   for dx in [.042,-.042]:
    u=(x0+x1)/2+dx
    q.pipe('Stop',(u,65.461,z+.262),(u,65.4627,z+.262),.008,.008,'cement',12)
 # L1 extension. The unbroken top rail is parallel with the beam below.
 q.slab('Guard to open floor',31.4,40.61,a+.093,a+.157,7.219,7.326,'lacquer')
 q.slab(('Bridge handrail',.003),31.398,40.618,a+.084,a+.161,8.259,8.302,'patina')
 for x in np.linspace(31.431,40.594,85):
  q.slab(('Bridge blade',.0014),x-.007,x+.007,a+.1,a+.145,7.321,8.278,'lacquer')
 # The mezzanine return beside the seating has a solid slab, white
 # fascia and steel blade work. Keep the outside flight clear of it.
 def balcony(x,X,y,Y,edge,sign):
  q.slab('Gallery concrete',x,X,y,Y,2.826,3.041,'fair')
  q.slab('Gallery surface',x,X,y,Y,3.041,M,'mist')
  q.slab(('White fascia',.002),edge-.055,edge+.055,y,Y,2.742,3.104,'soft')
  q.slab(('Guard fixing',.0014),edge-.053,edge+.053,y,Y,3.085,3.22,'lacquer')
  q.slab('Bronze underline',edge-.056,edge+.056,y,Y,3.202,3.213,'bronze')
  q.slab(('Safety rail',.00145),edge-.046,edge+.046,y,Y,4.132,4.178,'lacquer')
  q.slab('Rolled edge',edge-.048,edge+.048,y,Y,4.177,4.184,'patina')
  for v in np.linspace(y+.021,Y-.021,round((Y-y)/.101)):
   q.slab(('Painted steel blades',.00107),edge-.049,edge+.049,v-.007,v+.007,3.205,4.155,'lacquer')
   q.slab('Burnished face',edge+sign*.046-.001,edge+sign*.046+.001,v-.0076,v+.0076,3.217,4.122,'patina')
  for z in [3.312,3.951]:
   q.slab('Handrail tie',edge-.035,edge+.035,y,Y,z,z+.017,'patina')
  for yy in np.linspace(y+.193,Y-.152,9):
   q.cyl('Gallery stop',edge,yy,2.741,2.743,.012,'cement',12)
 balcony(29.406,P-.139,64.487,74.273,P-.147,1)
 balcony(42.957,44.181,65.099,74.134,42.966,-1)
 q.slab('Side reveal',29.345,29.463,64.494,74.262,2.765,4.196,'fair')
 for x in [29.433,30.479,31.323]:
  q.slab(('Ground floor window mullion',.003),x-.054,x+.054,74.003,74.136,g,2.851,'sc16Frame')
 for x in (29.5,30.54):
  q.slab('Glass to study room',x,x+.884,74.077,74.102,.19,2.831,'sc16LowIron')
 q.slab(('Low spandrel',.002),29.495,31.316,74.077,74.136,g,.357,'soft')
 for v in (72.001,68.192,65.152):
  q.slab(('Side pier',.0033),29.32,29.521,v-.168,v+.209,.021,2.935,'fair')
 # Side and return beneath the upper stair, including the ribbon of
 # windows and the line of articulating lamps.
 for x in (41.155,42.829,44.081,45.021,46.377):
  q.slab('Opening bead',x-.034,x+.034,65.07,65.154,.061,2.818,'patina')
  q.slab('Window cap',x-.021,x+.021,65.15,65.176,.061,2.811,'edge')
 for a0,b0 in [(41.196,42.794),(42.868,44.048),(44.117,44.983),(45.048,46.34)]:
  q.slab('Double glazed return',a0,b0,65.104,65.129,.136,2.737,'sc16LowIron')
 for z in [.043,.141,2.29,2.716]:
  q.slab('Transom at garden',41.12,46.391,65.066,65.172,z,z+.052,'patina')
 q.slab('Corner pier',42.846,43.011,65.111,65.393,.042,2.758,'fair')
 q.slab(('Soffit return',.0028),40.671,43.045,65.129,65.388,2.809,4.081,'fair')
 q.slab(('Soffit cap',.00186),40.662,43.061,65.123,65.392,4.076,4.106,'soft')
 q.slab('Track',43.156,43.213,65.288,74.082,2.758,2.838,'soft')
 for i in range(13):
  v=65.461+.653*i
  q.cyl('Spot swivel',43.18,v,2.702,2.789,.022,'inox',16)
  q.pipe('Spot housing',(43.185,v,2.716),(43.231,v,2.591),.048,.051,'soft',20)
  q.pipe('Black baffle',(43.231,v,2.592),(43.232,v,2.59),.047,.046,'lacquer',20)
  q.pipe('Prism',(43.232,v,2.59),(43.233,v,2.586),.036,.036,'strip',20)
 q.slab('Receiver for lamps',43.135,43.235,65.281,74.077,2.806,2.841,'ash')
 return q.draw()
def adapt(s,m,doc):
 count={};casts=0
 def add(k,n):count[k]=count.get(k,0)+int(n)
 # The packed scene is a local study. Only its first oblique flight is
 # set back here. Preserve the original treads, the rise and both ends.
 for o in list(s.objects):
  k=o.users_collection[0].name if o.users_collection else ''
  n=o.name
  if o.type=='EMPTY' and (n.startswith('Study | conversation')or n.startswith('Study | carrel')):
   x,y,z=o.matrix_world.translation
   if x>40.2 and 63.097<y<73.21 and z<.12:
    o.hide_render=True;o.hide_set(True);o.hide_viewport=True;add('unoccupied',1)
  if o.type=='ARMATURE'and n.startswith('Rest 33 •'):
   o.delta_location.x-=.928;casts+=1
  if o.type!='MESH':continue
  if k in ('Gallery and stair','Handrails, nosings, soffits and integrated lighting','Descending shadows'):
   v=world(o);changed=0
   if np.max(v[:,0])<41.5 or np.min(v[:,2])>8.41:continue
   for ids in groups(o):
    f=v[ids];a=f.min(0);b=f.max(0)
    if (41.519<a[0] and b[0]<44.152 and 64.73<a[1]and b[1]<74.449 and 2.674<a[2]and b[2]<8.42 and (b[0]>41.74 or a[0]>41.674)):
     if k=='Gallery and stair' and n.startswith(('Recessed heel','Rounded oak')):continue
     v[ids,0]-=1.145;changed+=1
   if changed:write(o,v);add('flight',changed)
  if k=='Seats beneath the suspended flight':
   v=world(o);changed=0
   for ids in groups(o):
    pts=v[ids];x,y,z=pts.mean(0)
    if y<72.521:continue
    changed+=1
    if n.startswith(('Bench return','Coping','Bench side')):
     v[ids,0]=38.362+(pts[:,0]-38.398)*.829
    elif n.startswith(('Loose red','Bolster welt')):
     v[ids,0]=38.714+(pts[:,0]-39.92)*.546
    elif n.startswith(('Canvas','Pouch','Handle','Webbing','Strap','Zip','Top handle'))or (39.021<x<39.589 and z>.547):
     v[ids,0]+=.572
    else:v[ids,0]=38.615+(pts[:,0]-38.582)*.604
   if changed:write(o,v);add('bench',changed)
 assert casts==1
 return count

def vestibule(s,m):
 # The three-leaf revolving door is drawn in plan on the mezzanine
 # and visible behind the stair. Both of its straight side doors stay
 # clear. The number and parked angle of the wings are inferred.
 from finishes16 import solid
 q=Run(bpy.data.collections[TITLE],m,'07   /   Garden vestibule')
 x=34.483;y=56.187;g=3.083;R=1.103;H=2.496
 q.cyl('Sill',x,y,g,g+.009,R+.115,'patina',76)
 q.cyl('Entrance mat',x,y,g+.009,g+.011,R+.083,'groove',76)
 for h,d,r,k in [(H-.141,.039,R+.041,'lacquer'),(H-.103,.089,R+.036,'sc16Frame'),(H-.013,.018,R+.044,'edge')]:
  q.cyl('Dark curved hood',x,y,g+h,g+h+d,r,k,96)
 q.cyl('Centre spindle',x,y,g+.011,g+H-.133,.027,'lacquer',24)
 def xyz(t,r,z):return (x+r*math.cos(t),y+r*math.sin(t),g+z)
 def panel(name,t,T,r1,r2,a,b,k):
  uv=[(t,r1),(t,r2),(T,r2),(T,r1)]
  v=[xyz(h,r,z)for z in (a,b)for h,r in uv]
  q.add(name,v,[(0,3,2,1),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4)for i in range(4)],k)
 def leaf(name,t,r0,r1,z,Z,w,ma):
  u=math.sin(t)*w*.5;v=math.cos(t)*w*.5
  P=[(x+r*math.cos(t)-sg*u,y+r*math.sin(t)+sg*v)for r,sg in [(r0,-1),(r1,-1),(r1,1),(r0,1)]]
  pts=[(a,b,k)for k in (g+z,g+Z)for a,b in P]
  q.add(name,pts,[(0,3,2,1),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4)for i in range(4)],ma)
 for i in range(2):
  theta=math.pi*i
  w=math.radians(52)
  for j in range(28):
   a=theta+w*(j-14)/14;b=theta+w*(j-13)/14
   panel('Radial glass',a,b,R,R+.012,.101,H-.131,'clearPane')
   for z0,z1,m0 in [(.011,.108,'patina'),(.972,1.012,'bronze'),(2.304,2.352,'lacquer')]:
    panel('Arc rail',a,b,R-.005,R+.019,z0,z1,m0)
  for t in (theta-w,theta+w,theta):
   leaf('Jamb',t,R-.016,R+.03,.021,2.361,.055,'lacquer')
 for j in range(3):
  t=j*math.tau/3+.477
  leaf('Parked wing',t,.015,R-.046,.098,2.316,.015,'sc16LowIron')
  leaf('Safety stile',t,R-.084,R-.014,.019,2.36,.043,'lacquer')
  for z,Z,ma in [(.018,.113,'edge'),(.974,1.017,'sc16Frame'),(2.318,2.367,'lacquer')]:
   leaf('Wing rail',t,.019,R-.042,z,Z,.041,ma)
  for v in np.linspace(.193,.953,8):leaf('Privacy mark',t,v,v+.028,1.222,1.247,.016,'sc16Vinyl')
  A=xyz(t,.375,.934);B=xyz(t,.912,.934)
  q.pipe('Push rail',A,B,.019,.019,'inox',16)
 for i in (-1,1):
  a=x+i*1.952
  for u in (a-.641,a+.641):
   q.slab(('Glass leaf jamb',.0029),u-.041,u+.041,y-.183,y-.091,g,g+2.538,'lacquer')
   q.slab('Edge stop',u-.013,u+.013,y-.096,y-.062,g+.042,g+2.427,'patina')
  q.slab(('Fanlight head',.003),a-.682,a+.682,y-.184,y-.092,g+2.39,g+2.53,'lacquer')
  q.slab('Infill',a-.59,a+.59,y-.146,y-.129,g+.045,g+2.387,'sc16LowIron')
  q.slab('Latch rail',a-.584,a+.58,y-.153,y-.11,g+.953,g+1.002,'patina')
  q.cyl('Pull handle',a-.419,y-.019,g+.872,g+1.297,.014,'inox',14)
  for z in (g+.91,g+1.259):
   q.pipe('Handle return',(a-.419,y-.139,z),(a-.419,y-.018,z),.009,.009,'inox',12)
 # Structural head, overlight, vestibule sidelights and two reserved
 # emergency light boxes. Their render is illustrative only.
 q.slab(('Fanlight',.0031),x-3.204,x+3.204,y-.212,y-.142,g+2.509,g+2.558,'lacquer')
 for u in (x-1.24,x+1.24):
  q.slab('Upright return',u-.023,u+.023,y-.204,y-.124,g+2.558,6.516,'lacquer')
 q.slab('Outer head',x-3.364,x+3.364,y-.222,y-.104,6.346,6.483,'lacquer')
 for u in (x-3.039,x+3.039):
  q.slab(('Door reveal',.003),u-.101,u+.101,y-.263,y+.145,g,6.542,'fair')
 q.slab('Bell',x-.119,x+.119,y-.135,y+.033,5.785,5.925,'lacquer')
 q.cyl('Bell rim',x,y+.051,5.788,5.833,.071,'inox',18)
 q.cyl('Hanger',x,y+.038,5.925,6.499,.008,'patina')
 m['sgreen']=solid('Exit green','08796C',.31,0,3.5);m['swhite']=solid('Exit stencil','E4FBFF',.38,0,6.3)
 for u,v,z,size in [(x-2.366,y+.069,6.342,1.0),(x+2.411,y+.069,6.342,1.0),(41.115,65.397,2.638,.81)]:
  f=size
  q.slab(('Suspended fitting',.003),u-.204*f,u+.204*f,v-.073,v,z-.094*f,z+.111*f,'lacquer')
  q.slab('Luminous housing',u-.198*f,u+.198*f,v,v+.013,z-.089*f,z+.088*f,'sgreen')
  for d in (-1,1):
   q.cyl('Sign rod',u+d*.153*f,v-.026,z+.111*f,z+.346*f,.004,'inox',12)
  q.slab('Egress graphic',u+.081*f,u+.121*f,v+.013,v+.014,z-.043*f,z+.061*f,'swhite')
  q.pipe('Path',(u-.12*f,v+.014,z+.048*f),(u-.12*f,v+.014,z-.033*f),.006*f,.006*f,'swhite',10)
  for d in (-1,1):
   q.pipe('Arrow',(u-.12*f,v+.014,z-.037*f),(u+(-.12+d*.026)*f,v+.014,z-.009*f),.006*f,.006*f,'swhite',10)
  q.pipe('Exit head',(u+.02*f,v+.014,z+.043*f),(u+.02*f,v+.015,z+.043*f),.013*f,.013*f,'swhite',14)
  for X,Z,x0,z0 in [(.016,.023,-.005,-.016),(-.005,-.016,.026,-.049),(-.005,-.016,-.043,-.017),(.007,.013,-.032,.007),(.007,.013,.035,-.003)]:
   q.pipe('Symbol',(u+X*f,v+.014,z+Z*f),(u+x0*f,v+.014,z+z0*f),.0062*f,.0062*f,'swhite',10)
 return q.draw()
def illumination(s,m):
 # Shared sun position and room-space lights. All six cameras render
 # with these material nodes and emitters. The energy is illustrative.
 done=set()
 for ob in s.objects:
  n=ob.name
  if ob.type=='MESH' and ob.material_slots:
   item=ob.material_slots[0].material
   if not item or item in done:continue
   factor=None
   if n.startswith('Handset limestone'):factor=(.574,.512,.44)
   if n.startswith('Full height oak fin'):factor=(.714,.656,.583)
   if n.startswith(('Prefinished soffit','Folded soffit')):factor=(1.61,1.473,1.353)
   if n.startswith('Stock-brick garden'):factor=(1.176,1.401,1.552)
   if factor and item.use_nodes and any(g.type=='BSDF_PRINCIPLED'for g in item.node_tree.nodes):
    tint(item,factor);done.add(item)
  if ob.type!='LIGHT':continue
  if n.startswith('Gallery seating'):ob.data.energy*=.38
  if n.startswith('Illuminated steps'):ob.data.energy*=.4
  if n.startswith('Forum light'):ob.data.energy*=.482
  if n.startswith('Student 16 | Linen shade')and ob.location.z<6.2:ob.data.energy*=1.489
  if ob.data.type=='SUN':ob.data.energy*=1.228
 # The balustrade, limestone and bench use distinct honed finishes.
 for k in STONE:tint(m[k],(.826,.771,.698))
 for k in ['plank0','plank1','plank2','plank3','plank4','plank5']:tint(m[k],(.817,.82,.756))
 for k in ('lacquer','patina'):
  p=bs(m[k]);p.inputs['Roughness'].default_value=.351
 # Reflected sky from the southern returns and the neighbour across
 # the courtyard. Luminous area lights don't appear in primary rays.
 def add(label,a,b,w,x,y,t=(.828,.912,1.)):
  light(s,'Return • '+label,a,b,w,x,y,t)
 add('North clerestory',(46.94,69.131,4.915),(42.93,69.44,4.62),1290,7.37,2.8,(1.,.946,.853))
 add('Borrowed light',(47.171,69.19,1.506),(40.413,70.983,1.289),721,7.782,2.677,(1.,.941,.812))
 add('Side window',(49.786,67.23,4.669),(47.4,67.25,4.666),1266,8.888,5.529)
 add('Screen',(39.824,66.793,4.086),(41.794,65.242,3.401),88,1.18,.584)
 add('Reflected paving',(42.314,62.657,2.264),(42.12,70.17,.872),365,4.422,2.248,(1.,.944,.813))
 add('Glazing',(36.487,50.492,5.051),(36.042,55.644,4.75),520,9.15,3.014)
 add('Opposite limestone',(35.483,28.774,8.332),(35.49,23.568,8.051),5640,18.033,8.318,(.873,.93,1.))
 add('Behind balcony',(30.742,70.101,5.511),(31.674,70.836,4.229),356,3.756,.513)
 add('Ceiling back light',(35.64,71.12,6.539),(35.63,73.96,5.956),111,4.68,.352,(1.,.912,.786))
 add('Upper handrail',(31.921,69.487,4.255),(33.54,68.472,2.152),204,.789,1.22,(1.,.976,.882))
 # Light through the landing slots and far side of the transfer beam.
 # These are photography lights. They do not feed the thermal model.
 for name,a,b,w,area,angle in [
  ('Step slot',(35.789,69.582,5.787),(35.136,71.021,1.535),349,(.593,.192),16.4),
  ('North slot',(33.274,73.697,5.721),(32.558,74.311,.26),471,(1.713,.221),15.2),
  ('Reader side',(37.337,75.443,4.202),(39.033,73.806,1.141),132,(1.115,.764),54.35),
  ('Underside',(39.415,69.322,3.115),(41.405,69.912,5.86),104,(1.997,.791),72.18),
  ('Landing side',(30.617,69.348,3.889),(32.004,72.058,.756),94,(1.492,.411),71.34)]:
  o=light(s,'Bounce • '+name,a,b,w,*area,(1.,.927,.814))
  o.data.spread=math.radians(angle)
 return dict(palette=len(done),bounce=15)
def install(s,m,doc):
 changes=adapt(s,m,doc)
 changes.update(bridge=connect(s,doc,m),gate=vestibule(s,m),indirect=illumination(s,m))
 print('Connections',changes,flush=True)
 return changes
