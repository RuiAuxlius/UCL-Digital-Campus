"""Rain and studio accessories. Made at the actual wrists of the scanned meshes."""
from math import *
import bpy,numpy as np
import geo
from geo import mesh,cyl,torus,box,sphere,beam
from portico import path_tube,rings_mesh,revolve
PALETTE={'parasol':'242C3B','tartan':'823443','foliage':'2C5153','rib':'302C2A','oak':'A46D42','nubuck':'794132','hemp':'DCC8A6','duck':'394152','zip':'C2B49A','brand':'DDC6AB','brass':'BF8A48','tweed':'745040','dark':'262128','latte':'BD9065','lid':'EEE7D6','shell':'758084','pack':'45463F','sling':'404441','notebook':'854232','leaves':'D7CDBB','pocket':'AA5433','cord':'242432','tag':'D7A66D'}
def colour(txt):
 def lin(x):return x/12.92 if x<.04045 else ((x+.055)/1.055)**2.4
 return tuple(lin(int(txt[i:i+2],16)/255.)for i in [0,2,4])+(1.,)
def mat(k):
 name='Carry • '+k
 m=bpy.data.materials.get(name)
 if m:return m
 m=bpy.data.materials.new(name);m.diffuse_color=colour(PALETTE[k])
 if not m.use_nodes:m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF')
 p.inputs['Base Color'].default_value=m.diffuse_color;p.inputs['Roughness'].default_value=.595
 if k in ('brass','zip','rib','shell'):p.inputs['Metallic'].default_value=.85;p.inputs['Roughness'].default_value=.32
 if k in ('parasol','tartan','foliage'):
  p.inputs['Sheen Weight'].default_value=.11;p.inputs['Coat Weight'].default_value=.332
  p.inputs['Coat Roughness'].default_value=.271
 return m
def path(name,pts,r,m,n=9):path_tube(name,pts,[r]*len(pts),m,n)
def rain(x,y,z,dx,dy,m):
 grip=(x,y,z)
 end=(x+dx,y+dy,z+.784)
 beam('Telescoping shaft',grip,end,.0065,'shell',10)
 path('Beech handle',[(x,y,z+.072),(x,y,z-.086),(x,y-.004,z-.114),(x,y-.023,z-.135),(x,y-.052,z-.131),(x,y-.063,z-.109),(x,y-.062,z-.094)],.013,'oak',12)
 x,y,z=end
 cyl('Tip',(x,y,z+.027),.011,.075,'dark',12)
 cyl('Runner',(x,y,z-.152),.018,.068,'rib',14)
 for k in range(10):
  rings=[];fs=[]
  for j in range(11):
   r=.008+.562*(j/10)
   row=[]
   for u in range(9):
    a=tau*(k+u/8)/10
    scallop=sin(pi*u/8)
    q=r*(1.-.044*scallop*r/.57)
    X=q*cos(a);Y=q*sin(a)
    row.append((x+X,y+Y,z-.259*(q/.57)**1.844+.017*scallop*sin(pi*q/.77)-(X*dx+Y*dy)*.69))
    if j and u:
     v=j*9+u;fs.append((v-10,v-1,v,v-9))
   rings.append(row)
  mesh('Stretched gore',[v for row in rings for v in row],fs,m,True)
  rib=[row[0] for row in rings]
  path('Rib',[(x,y,z-.004)for x,y,z in rib],.0031,'rib',7)
  path('Bias tape',rings[-1],.0029,m,6)
  sphere('Polished tip',rib[-1],.0052,'brass',8,5)
  beam('Strut',(x,y,z-.172),rib[5],.003,'shell',7)
def satchel(x,y,z,bag,handle):
 # Fold the sides into the hem, retain the handle across the fingers.
 for s in [-1,1]:
  path('Hand strap',[(x+s*.041,y-.134,z-.171),(x+s*.041,y-.101,z-.048),(x+s*.012,y-.047,z),(x+s*.008,y+.045,z),(x+s*.035,y+.10,z-.045),(x+s*.04,y+.137,z-.171)],.008,handle)
 rows=[]
 for t,w,d in [(-.527,.058,.121),(-.514,.079,.171),(-.447,.080,.185),(-.358,.068,.18),(-.245,.069,.178),(-.169,.058,.166),(-.153,.042,.162)]:
  ring=[]
  for i in range(32):
   def soft(q):return copysign(abs(q)**.478,q)
   a=tau*i/32
   ring.append((x+w*soft(cos(a))+.006*sin(a*6+t*11)-.047*abs(t),y+d*soft(sin(a))+.008*sin(t*48+a),z+t+.008*sin(a*4)))
  rows.append(ring)
 rings_mesh('Book bag',rows,bag)
 path('Stitched edge',rows[-1]+rows[-1][:1],.0038,handle)
 for s in [-1,1]:
  beam('Rivet',(x-.064,y+.114*s,z-.191),(x-.072,y+.114*s,z-.191),.008,'brass')
 box('Leather mark',(x-.089,y,z-.254),(.009,.087,.037),handle,bevel=.004)
def coffee(x,y,z):
 revolve('Coffee to go',x,y,[(.031,z-.065),(.031,z-.061),(.039,z+.013),(.042,z+.063)],'lid',22)
 revolve('Sleeve',x,y,[(.036,z-.032),(.041,z+.031)],'latte',22)
 revolve('Lid',x,y,[(.045,z+.061),(.045,z+.068),(.041,z+.069),(.04,z+.078),(.027,z+.078),(.025,z+.076)],'dark',32)
 torus('Fold', (x,y,z+.064),.043,.0022,'lid',32,6)
def ruck(code,ob,p,h,m='pack',flap='tweed'):
 from mathutils.bvhtree import BVHTree
 from mathutils import Vector
 tree=BVHTree.FromPolygons([u.co for u in ob.data.vertices],[f.vertices for f in ob.data.polygons],all_triangles=True)
 x,y,z=p;z-=.026
 dx,dy={'015032':(-.002,.006),'102019':(.029,-.038),'081004':(-.026,-.071),'027025':(-.004,-.025),'023017':(-.017,-.023),'015009':(0.,-.003),'112018':(.007,-.003),'042003':(0.,-.022),'161013':(.015,.014)}[code]
 x+=dx;y+=dy
 high=h-.329
 width=.157*(h/1.72);y0=y-.194
 def shoulder(x,y,level):
  hit,_,_,d=tree.ray_cast((x,y,h-.163),(0.,0.,-1.),.314)
  if hit is None:return level
  return min(level+.047,max(level-.101,hit.z+.003))
 def front(x,y,z):
  hit,_,_,d=tree.ray_cast((x,y+.171,z),(0.,-1.,0.),.304)
  if hit is None:return y+.043
  return hit.y+.003
 rows=[]
 for d,w,t in ((.00,.094,.044),(.016,.138,.083),(.051,.166,.092),(.13,.166,.098),(.21,.17,.092),(.30,.166,.084),(.382,.153,.08),(.439,.13,.06),(.49,.078,.029)):
  rows.append([(x+w*cos(i*tau/24)*(1+.035*cos(i-2*d)),y0+t*sin(i*tau/24)-d*.031,z+d+.003*sin(i*4.7+d*7))for i in range(24)])
 rings_mesh('Rucksack',rows,m)
 for s in (-1,1):
  # Flattened tapes follow samples from each actual coat instead of floating
  # around the same nominal torso. Contour the shoulder, weave below the armpit.
  x1=x+s*.123*(h/1.74);top=shoulder(x1,y,high)
  v=[(x+s*.095,y0+.011,z+.409),(x1,y-.11,top-.057)]
  for t in (-.066,-.035,-.005,.024,.046):
   v.append((x1,y+t,shoulder(x1,y+t,high)))
  for j in range(1,9):
   X=x1+s*(.021*j/8+.016*cos(j*.686))
   Z=top-.036*j
   sample=front(X,y,Z)
   v.append((X,min(sample,v[-1][1]+.043),Z))
  v.extend([(x+s*.176,y+.024,z+.123),(x+s*.163,y-.043,z+.113),(x+s*.133,y0+.013,z+.065)])
  v=np.asarray(v)
  for j in range(2):v[1:-1]=.5*v[1:-1]+.25*(v[2:]+v[:-2])
  r=[]
  for j,u in enumerate(v):
   tangent=Vector(v[min(len(v)-1,j+1)]-v[max(0,j-1)]).normalized()
   depth=Vector((1,0,0)).cross(tangent).normalized()
   lateral=tangent.cross(depth).normalized()
   w=.016 if j>=len(v)-3 else .022
   r.append([Vector(u)+lateral*w*cos(tau*k/12)+depth*.007*sin(tau*k/12) for k in range(12)])
  rings_mesh('Webbing',r,'sling')
  box('Tri-glide',v[-5],(.039,.014,.032),'shell',bevel=.005)
 path('Carry handle',[(x-.043,y0,z+.448),(x-.034,y0-.009,z+.506),(x+.026,y0-.009,z+.509),(x+.052,y0,z+.447)],.009,'cord')
 box('Zip pocket',(x,y0-.091,z+.15),(.264,.069,.16),flap,bevel=.028)
 box('Zip',(x,y0-.13,z+.184),(.244,.004,.005),'zip')
 box('Tab',(x-.091,y0-.137,z+.166),(.008,.006,.041),'brass',bevel=.003)
 box('Woven label',(x+.031,y0-.129,z+.135),(.052,.005,.024),'brand')
def make(code,col,ob,rig,bones):
 geo.DATA.clear()
 def finish(joint,kind):
  for (_,_,m,smooth,bevel),(coords,ids,starts,n) in geo.DATA.items():
   v=np.array(coords).reshape(-1,3);starts=list(starts)+[len(ids)]
   f=[list(ids[a:b])for a,b in zip(starts,starts[1:])]
   name=kind+' • '+m
   me=bpy.data.meshes.new(name);me.from_pydata(v.tolist(),[],f)
   me.polygons.foreach_set('use_smooth',np.full(len(f),smooth,'?'));me.update();me.materials.append(mat(m))
   p=bpy.data.objects.new(name,me);col.objects.link(p);p.parent=rig;p['prop']=kind
   g=p.vertex_groups.new(name=joint);g.add(list(range(len(v))),1.,'REPLACE')
   mod=p.modifiers.new('Attached to '+joint,'ARMATURE');mod.object=rig
   if bevel:
    b=p.modifiers.new('Fold','BEVEL');b.width=bevel;b.segments=3
  geo.DATA.clear()
 if code=='015032':satchel(-.135,.213,.767,'hemp','nubuck');finish('Sleeve.Left','Tote')
 if code=='023029':satchel(-.268,.075,.767,'nubuck','dark');finish('Sleeve.Left','Tote')
 if code=='028016':rain(.227,.128,1.384,-.146,-.081,'tartan');finish('Thorax','Brolly')
 if code=='042010':rain(.372,.273,1.542,-.178,-.158,'parasol');finish('Thorax','Brolly')
 if code=='161013':coffee(.115,.159,1.366);finish('Thorax','Brew')
 if code in ('102019','042003','027025','015009','112018','161013','023017','081004'):
  ruck(code,ob,bones['Balance'][0],bones['Head'][0].z+.284,{'102019':'duck','042003':'dark','027025':'pocket','112018':'duck'}.get(code,'pack'),{'102019':'nubuck','042003':'dark','027025':'tweed'}.get(code,'tweed'));finish('Thorax','Books')
