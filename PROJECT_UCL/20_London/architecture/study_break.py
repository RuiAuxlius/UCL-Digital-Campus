"""Two articulated seating types. Students follow the verified Wilkins risers
and the chairs of the 2026 landscape. Foot and hip datums are in study_pose.py.
Furniture is left in place when the event collection is hidden.
"""
from pathlib import Path
from math import *
import geo
from geo import group,instance,cyl,box,torus,beam,mesh,prototype
from campus_api import camera,CAMERAS
D=Path(__file__).resolve().parents[1]
SRC=D/'data/cast/Break.blend'
PALETTE=dict(heavyCanvas='3A4240',navyPack='243043',clayZip='8B4429',nylonTrim='253539',campusInk='21314C',reclaimedCotton='CCBFA5',heavyMetal='838380',bottle='7D4543')
marks=[]
def prepare():
 import life
 life.build=lambda *args,**kw: None
def bag(colour):
 from portico import rings_mesh,path_tube
 def profile(label,uv,w,z,mat):
  rings=[]
  for h,rx,ry in w:
   ring=[]
   for j in range(26):
    t=tau*j/26
    s=lambda x:copysign(abs(x)**.56,x)
    ring.append((uv[0]+rx*s(cos(t))+.007*sin(23*h+4*t),uv[1]+ry*s(sin(t))+.049*h,z+h+.004*sin(t+42*h)))
   rings.append(ring)
  rings_mesh(label,rings,mat)
 profile('Campus rucksack',(0,0),[(0,.124,.065),(.017,.136,.081),(.128,.142,.087),(.21,.134,.072),(.275,.143,.076),(.338,.133,.068),(.392,.103,.053),(.411,.032,.011),(.416,.004,.004)],0.,colour)
 profile('Patch pocket',(0,-.087),[(0.,.085,.018),(.013,.102,.024),(.093,.103,.021),(.134,.097,.022),(.154,.079,.018),(.156,.02,.004)],.031,'nylonTrim')
 box('Patch label',(.046,-.108,.115),(.059,.005,.02),'reclaimedCotton',bevel=.002)
 for side in (-1,1):
  u=side*.075
  path_tube('Strap',[(u,.033,.39),(u,.085,.351),(u,.123,.321),(u,.138,.236),(u,.122,.149),(u*1.47,.064,.035)],[.012]*6,'nylonTrim',7)
  box('Pull',(side*.104,-.039,.318),(.012,.006,.034),'heavyMetal',bevel=.003)
 path_tube('Carry loop',[(-.039,.011,.391),(-.031,.019,.444),(.009,.012,.451),(.04,.014,.427),(.048,.011,.394)],[.009]*5,'nylonTrim',7)
 # Contrast piping around the front of the main zip.
 path_tube('Zip loop',[(.127*cos(a),-.055+.017*sin(a),.14+.263*sin(a))for a in [pi*i/19 for i in range(20)]],[.004]*20,'clayZip',7)
def flask():
 for z,r,h,m in [(.012,.034,.024,'heavyMetal'),(.1,.036,.166,'bottle'),(.186,.033,.014,'bottle'),(.207,.025,.032,'bottle'),(.226,.026,.014,'heavyMetal'),(.24,.027,.018,'nylonTrim')]:
  cyl('Hot water',(0,0,z),r,h,m,20)
 from portico import path_tube
 path_tube('Loop',[(.021*cos(t*pi/12),0,.264+.021*sin(t*pi/12))for t in range(25)],[.0032]*25,'heavyMetal',6)
def add(role,q,t,tint,seat='Seat',where='Upper flight'):
 marks.append(dict(code=role,anchor=list(q),yaw=t,shade=tint,seat=seat,place=where))
def stair(x,n,y=.0):
 return (x,-5.24+.28*n-.018+y,2.805+.165*(n+1)+.0009)
def study():
 light=(1.64,1.157,1.092);neutral=(1.,1.,1.)
 for code,x,h,shade in [
  ('015032',-4.014,9,(.633,.754,1.056)),('027006',-3.239,9,(1.47,.886,.673)),('102019',-1.954,5,neutral),
  ('102022',3.047,12,(1.59,.469,.48)),('040023',4.462,7,(.469,.664,.842)),('112018',1.69,4,light)]:
  add(code,stair(x,h),pi,shade)
 for t in ('heavyCanvas','navyPack','clayZip'):
  with prototype('Bag • '+t):bag(t)
 with prototype('On the steps · flask'):flask()
 group('42 London life / Reading matter')
 for x,n,code,t in [(-4.503,9,'heavyCanvas',.041),(-1.493,5,'navyPack',-.14),(2.505,12,'clayZip',.101),(1.198,4,'heavyCanvas',.134),(4.939,7,'navyPack',-.106)]:
  instance('Bag • '+code,stair(x,n,.117),t)
 for x,n,code in [(-3.467,8,'cup'),(-2.513,5,'reading'),(3.895,7,'flask'),(-4.185,8,'cup'),(2.235,4,'reading'),(3.47,12,'cup')]:
  instance('Café · '+code if code!='flask'else 'On the steps · flask',stair(x,n,.137),-.097)
 # Explicit pairs of chairs at the circular tables, avoiding the camera pull
 # from the central aisle. Side rail, table-top, body and eye are checked.
 chairs=[(q,a)for p,g,n,q,a,scale in geo.REFS if n=='Wire seat'and not p]
 def seat(k,role,heading=0.,shade=neutral,where='South café'):
  q,a=k;x,y,z=q
  px=x+.207*sin(a);py=y-.207*cos(a)
  add(role,(px,py,z+.4545),a+pi+heading,shade,'Bench',where)
 count=0
 for target,l,r in [((9.59,-26.60),'027006','102019'),((-9.59,-23.45),'040023','015032'),((-11.96,-26.6),'112018',None)]:
  a,b=target
  positions=sorted([(p,t)for p,t in chairs if abs(hypot(p[0]-a,p[1]-b)-.656)<.008],key=lambda e:e[0][1])
  if len(positions)!=2:continue
  if a>0:
   for dx,dy in ((.065,.202),(-.111,-.170)):instance('Café · cup',(a+dx,b+dy,.755))
  elif r:
   instance('Café · reading',(a-.082,b-.066,.756),-.169)
  # Pull these five occupied chairs out to clear the cast iron table base.
  for j in range(1+int(bool(r))):
   point,t=positions[j]
   i=next(i for i,u in enumerate(geo.REFS)if u[2]=='Wire seat'and u[3]==point)
   row=geo.REFS[i]
   d=.929
   seatXY=(a+(point[0]-a)*d/.656,b+(point[1]-b)*d/.656,point[2])
   geo.REFS[i]=(*row[:3],seatXY,*row[4:]);positions[j]=(seatXY,t)
  seat(positions[0],l,shade=(.717,.939,1.553) if a>0 else (.837,.475,.415),where='North café'if a<0 else'South café')
  if r:seat(positions[1],r,shade=(.543,.698,.96),where='North café'if a<0 else 'South café')
  count+=1
 for q,a,k,c in [((21.491,-10.705,.006),.047,'023017',(.944,.868,.66)),((22.21,-10.675,.006),.047,'112018',(.579,.632,.869)),((24.821,-10.446,.006),.053,'102019',(.497,.866,.996))]:
  seat((q,a),k,shade=c,where='South court')
 print('Seat mark count',len(marks),count,flush=True)
def build():
 study()
 for i,label,q,p,f,ap in [
 (790,'South café • notes',(6.192,-26.007,1.376),(9.585,-26.52,.971),45,7.1),
 (791,'A conversation',(-2.235,-6.793,4.539),(-3.625,-2.736,4.796),64,6.1),
 (792,'Between lectures',(-1.988,-7.784,4.325),(1.364,-2.934,4.472),37,9.1),
 (793,'The north terrace',(-6.384,-26.618,1.536),(-9.578,-23.558,.967),45,8.2),
 (794,'Portico • late lunch',(-5.044,-4.696,4.895),(-2.066,-2.761,4.79),37,5.8),
 (795,'At the south wing',(19.37,-15.089,1.352),(22.52,-10.831,1.059),56,8.2)]:
  camera(i,label,q,p,f);CAMERAS[i].update(focus=dist(q,p),aperture=ap)

def animate(s,cam,report):
 import bpy,people,roster
 with bpy.data.libraries.load(str(SRC),link=False)as(a,b):
  b.collections=[c for c in a.collections if c.startswith(('Seat ','Bench '))]
 collections=list(b.collections)
 if any(m['seat']=='Reader' for m in marks):
  with bpy.data.libraries.load(str(SRC.with_name('Pages.blend')),link=False)as(src,extra):
   extra.collections=[n for n in src.collections if n.startswith('Reader ')]
  collections.extend(extra.collections)
 lib={}
 for col in collections:
  arm=next(o for o in col.objects if o.type=='ARMATURE')
  ob=next(o for o in col.objects if o.type=='MESH')
  lib[(col.name.split(' ')[0],arm['study'])]=(arm,ob)
  # The walk library and both seated studies share the same UV map.
  candidates=[im for im in bpy.data.images if im.name.startswith('Wardrobe '+arm['study'])]
  mat=ob.data.materials[0]
  tex=next(n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE')
  if candidates:tex.image=sorted(candidates,key=lambda i:len(i.name))[0]
  people.tint(mat)
  prior=bpy.data.materials.get('Twill • '+arm['study'])
  if prior and prior!=mat and prior.get('costume'):ob.data.materials[0]=prior
 table={}
 parent=bpy.data.collections.new('42 London life / Study break');s.collection.children.link(parent)
 for i,q in enumerate(marks):
  key=q['place']
  if key not in table:
   c=bpy.data.collections.new('42 London life / Study break / '+key);parent.children.link(c);table[key]=c
  c=table[key]
  tem,me=lib[q['seat'],q['code']]
  ob=me.copy();arm=tem.copy();c.objects.link(arm);c.objects.link(ob)
  arm.name='Rest %02d • '%(i+1)+key;arm.location=q['anchor'];arm.rotation_euler.z=q['yaw']
  ob.parent=arm;ob.color=(*q['shade'],1.)
  for m in ob.modifiers:
   if m.type=='ARMATURE':m.object=arm
  q['node']=arm.name;arm['seated_id']=ob['seated_id']=i
  arm['height_of_unit']={'Bench':.4545,'Seat':.165,'Reader':.474}[q['seat']]
  if i>=6 and i%3:
   # Offset the resting cycles among the café tables.
   a=tem.animation_data.action
   arm.animation_data_clear()
   data=arm.animation_data_create();t=data.nla_tracks.new()
   part=t.strips.new('Listening',-i*13,a);part.repeat=480.
 bpy.data.batch_remove(ids=[o for c in collections for o in c.objects])
 bpy.data.batch_remove(ids=collections)
 report['seated']=marks
 if not any('Cast credits' in a.name for a in bpy.data.texts):bpy.data.texts.new('03 • Cast credits.txt').write(roster.CREDIT)
 print('Seated',len(marks),flush=True)
