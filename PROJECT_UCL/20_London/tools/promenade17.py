"""Fixed seat rails, aisle fittings, turning steps and continuity checks."""
import bpy,numpy as np
from math import sin,cos,pi,sqrt,atan2
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from gallery17 import Deck,station,units,MAIN
from chairs17 import spec,seats
from refit16 import world
from seating16 import A,U,E,CX,CY,deck,TOPS,radial
import seating16 as room
def anchor(o,x,y):
 return np.array(o.matrix_world@Vector((x,y,0)))[:2]-[CX,CY]
def tracks(s,c,m):
 # The steel sole is flush with the underside of each .026 m shoe.
 # Break both track lines at the central stair and the mixing booth.
 r=Deck(c,m,'07   /   Continuous seat anchors')
 fixed=[o for o in seats(s)if not o.get('Slip')];row=[];blocks=[]
 for ob in fixed:
  if row and (ob.location-row[-1].location).length>.813:
   blocks.append(row);row=[]
  row.append(ob)
 if row:blocks.append(row)
 assert len(blocks)==24,[len(t)for t in blocks]
 counts=[]
 for a in blocks:
  counts.append(len(a));z=float(a[0].location.z)
  for j,o in enumerate(a):
   assert abs(o.location.z-z)<.00001
   D=units(anchor(o,-.171,0)-anchor(o,.171,0));N=np.r_[-D[1],D[0]]
   for i,y in enumerate([-.098,.151]):
    p=anchor(o,0,y)
    e1=anchor(o,.258,y) if j==0 else station(anchor(a[j-1],0,y),p,.5)
    e2=anchor(o,-.251,y) if j==len(a)-1 else station(p,anchor(a[j+1],0,y),.5)
    r.strip('Seat runner',e1,e2,-.024,.024,z-.002,z+.00298,'Rack',N,.003 if j else .023,.003 if j+1<len(a)else .023)
    r.strip('Stainless trim',e1,e2,.021,.024,z+.0024,z+.00314,'Alloy',N)
    # A small shallow fastener at the centre of each length.
    r.cyl('Retaining screw',*p,z+.002,z+.0048,.0071,'Zinc',8)
   if j==0 or j+1==len(a):
    sign=1 if j==0 else -1
    u=sign*(.258 if j==0 else .251)
    p=anchor(o,u,.029)
    p1=anchor(o,u,-.118);p2=anchor(o,u,.176)
    r.strip('Shoe weld',p1,p2,-.025,.025,z+.001,z+.0042,'Lacquer')
    for Y in (-.098,.151):
     k=anchor(o,u,Y)
     r.cyl('End nut',*k,z+.035,z+.041,.011,'Baffle',6)
     r.cyl('Thread',*k,z+.04,z+.042,.005,'Tin',12)
 return dict(blocks=counts,shoes=len(fixed)+len(blocks),**r.finish())
def build(s,c,m):
 return dict(anchors=tracks(s,c,m),row=endplates(s,c,m),fittings=fixtures(c,m))

def audit(s,record):
 # Sample the actual tread faces at 20, 50 and 80 percent of the
 # clear stair width, just before and after each of the 18 nosings.
 # Also follow centre lines along the turning landings.
 v=[];faces=[];chips=[];low=[]
 for o in s.objects:
  if o.type!='MESH':continue
  if o.name.startswith('M / Slab upper'):continue
  if not o.get('Slips tread') and not (o.get('Finish')in ('bt16Pepper','bt16Dust')and o.name.startswith('C8 •')):continue
  a=world(o)-[CX,CY,0.];k=len(v);v.extend(a.tolist())
  for q in o.data.polygons:
   if q.normal.z>.98:faces.append([k+i for i in q.vertices])
 bvh=BVHTree.FromPolygons(v,faces)
 levels=[x for q in spec('Drops')['recommended_platforms']for x in q['tread_z_after_each_step_m']]
 def probe(q,h,key):
  p,_,_,dist=bvh.ray_cast(Vector((*q,h+.161)),Vector((0,0,-1)),.369)
  error=999. if p is None else (p.z-h)*1e3
  low.append(abs(error))
  if abs(error)>.41:chips.append([key,np.round(q,4).tolist(),round(h,4),round(error,4)])
 for side in (-1,1):
  v=spec('Slips')['negative_x'if side<0 else'positive_x']
  mark=record['negative'if side<0 else'positive']['mark']
  assert len(mark)==9 and np.max(abs(np.array(mark)[:,2]-levels))<.0001
  steps=np.vstack([p['stairs']['outside_to_inside_xy']for p in v['platforms']])
  for i,(a,f)in enumerate(steps):
   d=units(f-a)
   rise=side*np.r_[d[1],-d[0]]
   for fraction in (.2,.5,.8):
    p=station(a,f,fraction)
    probe(p+rise*.077,levels[i],f'{side} / {i} / after')
    probe(p-rise*.077,levels[i]+.14,f'{side} / {i} / before')
   if i%3==2:
    if i<8:b,g=steps[i+1]
    else:b,g=v['wall']['xy'][-1],v['platforms'][-1]['floor_return']['xy'][-1]
    for t in np.linspace(.12,.88,9):
     p=station((a+f)*.5,(np.array(b)+g)*.5,t)
     probe(p,levels[i],f'{side} / {i} / centre')
 # Three stairways of twelve steps. Half widths are read at each
 # end of a line. Cross each junction with the main gallery.
 import riser17 as floor
 for name,t in floor.TRACES.items():
  for j,(a,b)in enumerate(np.array(t[1])):
   for frac in (.12,.34,.66,.88):
    p=station(a,b,frac)
    probe(p-[0,.084],floor.height((j+1)/3),f'{name} / {j+1} / above')
    probe(p+[0,.084],floor.height(j/3),f'{name} / {j+1} / below')
 for chair in seats(s):
  if 'Circle row'not in chair:continue
  for x in (-.273,.273):
   for y in (-.119,.149):
    p=anchor(chair,x,y)
    probe(p,chair.location.z,str(chair['Seat index']))
 print('Landing',len(low),len(chips),'misplaced',chips[:15],flush=True)
 assert not chips and len(low)==978
 return dict(tested=len(low),deviation_mm=round(max(low),5),missing=chips)


def endplates(s,c,m):
 # The aisle shields on the last row are open frames. Remove the
 # infill and round transfer only on E. Preserve all seat numbers.
 from refit16 import groups
 import bmesh
 col=bpy.data.collections['H   /   04   Circle   •   E']
 retired=0
 for ob in list(col.objects):
  if ob.type!='MESH':continue
  pts=world(ob);ids=[]
  for g in groups(ob):
   if pts[g,2].max()<E+.69:ids.extend(g)
  retired+=len(ids)
  if not ids:continue
  if len(pts)==len(ids):
   bpy.data.objects.remove(ob,do_unlink=True);continue
  b=bmesh.new();b.from_mesh(ob.data);b.verts.ensure_lookup_table()
  bmesh.ops.delete(b,geom=[b.verts[i]for i in ids],context='VERTS')
  b.to_mesh(ob.data);b.free()
  ob.data.update();assert not ob.data.validate()
 assert retired>100
 all_obj=[]
 for i,(number,sign) in enumerate([(1,1),(13,-1),(14,1),(26,-1)]):
  seat=next(o for o in seats(s)if o.get('Circle row')=='E'and o['Place']==number)
  r=Deck(c,m,'11   /   Row E end   '+str(number))
  def slab(k,x,X,y,Y,z,Z,m):
   r.slab(k,*sorted((sign*x,sign*X)),y,Y,z,Z,m)
  # Real void below the cheek. The cross piece starts at 278 mm.
  slab(('Aisle toe',.002),.234,.283,-.169,.167,.003,.031,'Rail')
  slab(('Rear angle',.0015),.244,.279,.092,.126,.027,.566,'Rack')
  slab(('Leading angle',.0015),.244,.279,-.146,-.099,.027,.538,'Rack')
  slab(('Aisle plate',.002),.252,.282,-.145,.128,.301,.511,'Shell')
  slab(('Edge strip',.0005),.258,.279,-.146,.13,.51,.5115,'Rim')
  # The single letter E reads correctly from both aisle approaches.
  def letter(y,Y,z,Z):slab('Row E label',.2819,.28255,*sorted((y*sign,Y*sign)),z,Z,'Paper')
  letter(-.029,-.016,.381,.44)
  for z,y in [(.381,.024),(.406,.019),(.431,.024)]:letter(-.018,y,z,z+.009)
  slab(('Seat channel',.001),.240,.276,-.145,.129,.278,.306,'Rim')
  for y in (-.119,.107):
   for z in (.052,.478):
    u=sign*.278;r.rod('Flush rivet',(u,y,z),(u+sign*.0037,y,z),.00575,'Lacquer',12)
  report=r.draw();all_obj.append(report)
  for ob in r.col.objects:ob.matrix_world=seat.matrix_world
 return dict(removed_vertices=retired,ends=all_obj)
def fixtures(c,m):
 # The small beam just above the head of the side stairs and the
 # angled fixing frames casting shadows on the absorptive panels.
 r=Deck(c,m,'12   /   Gallery sides')
 for side in (-1,1):
  v=spec('Slips')['negative_x'if side<0 else'positive_x']
  p=np.array(v['wall']['xy'])
  def q(y,z,forward=.0):
   i=np.clip(np.searchsorted(p[:,1],y)-1,0,len(p)-2)
   n=units(p[i+1]-p[i])
   xy=[np.interp(y,p[:,1],p[:,0]),y]+side*forward*np.r_[-n[1],n[0]]
   return (*xy,z)
  z=E+.329
  g=np.linspace(-5.449,-2.676,17)
  r.tube('LX ladder',[q(y,z,.229)for y in g],.0228,'Rim',16)
  for y in g[::4]:
   r.rod('Tie',q(y,z,.0),q(y,z,.233),.0132,'Lacquer')
   r.rod('Bolt plate',q(y,z,-.01),q(y,z,.025),.048,'Baffle')
  for y in (g[2],g[13]):
   r.rod('Half coupler',q(y,z+.033,.227),q(y,z-.075,.227),.044,'Lacquer',14)
   for dx in (-.077,.077):
    r.rod('Trunnion',q(y+dx,z-.061,.235),q(y+dx,z-.233,.278),.0114,'Alloy')
   base=np.array(q(y,z-.201,.267))
   axis=np.r_[-.763*side,.123,-.635]
   r.rod('Ellipsoidal',base-axis*.042,base+axis*.212,.078,'Rack',18)
   for d in (-.03,.062,.138,.178,.212):
    r.rod('Barn doors',base+axis*(d-.011),base+axis*d,.089,'Lacquer')
   r.rod('Glass',base+axis*.201,base+axis*.224,.061,'Mirror')
   r.tube('Strain relief',[q(y-.133,z+.028,.2),q(y-.072,z+.013,.311),q(y+.086,z-.087,.34),
    q(y+.115,z-.171,.327),q(y+.054,z-.241,.277)],.0078,'Lead',8)
  for j in range(11):
   y=-3.689+.031*j
   r.rod('Trailing cord',q(y,z-.041,.244),q(y,z-.477,.285),.0033,'Lead')
  # A third pale cylindrical column is glimpsed past the slips.
  x=side*8.852;y=-5.755
  r.cyl('Pier',x,y,E+.424,14.432,.17,'Ecru',32)
  r.cyl('Pier foot',x,y,E+.443,E+.51,.188,'Rim',30)
  # Heel trim to the high wall set behind the brass handrail.
  y=-5.674
  a=q(y,E-.209,.018)
  for yy in np.linspace(-4.802,-1.26,12):
   b=q(yy,E-.209,.022)
   r.rod('Panel shadow bead',a,b,.0092,'Casing')
   a=b
 return r.finish()
