"""Angled stage opening and fluted returns, with the pit open.
Local (x,y) notation is relative to the C8 datum. Depth t runs toward
the audience, u across the stage. The stage remains a concert setting.
"""
import bpy,bmesh,numpy as np
from math import hypot,cos,sin,pi,tau
from refit16 import world,groups
from gallery17 import Deck,station,units,ROOT,wipe
from seating16 import CX,CY,A,U,E
from chairs17 import spec
from forumjoinery16 import collection
WIDTH=9.13;H=3.187;TOP=H+7.729
K='9.13 metre proscenium'
S='202   /   Apron and fluted corners'
def retire(s):
 # The old Brass batch also carries the steps on house right. Keep
 # the nosings. Remove only the inlay. Similarly for the stage floor.
 log={}
 def cut(o,k):
  v=world(o);kill=[]
  for ids in groups(o):
   p=v[ids];x,y,z=p.mean(0);u=abs(x-CX)
   if k=='wear':
    remove=7.18<u<7.4 and 74.63<y<74.86 and z>8.
   else:remove=z>4
   if remove:kill.extend(ids)
  log[k]=len(kill)
  if kill:
   bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table()
   bmesh.ops.delete(bm,geom=[bm.verts[i]for i in kill],context='VERTS')
   bm.to_mesh(o.data);bm.free();o.data.update()
   assert not o.data.validate()and len(o.data.vertices)>0
 log['tower']=wipe('Matched fluted reveals')
 log['arrays']=wipe('Flown arrays')
 removed=[]
 for o in list(bpy.data.collections[K].objects):
  if any(n in o.name for n in ('weWalnut','weTeak','weCedar','weCharcoal')):
   removed.append(o.name);bpy.data.objects.remove(o,do_unlink=True)
  elif 'weWear'in o.name:cut(o,'wear')
  elif 'weBrass'in o.name:cut(o,'brass')
 log['batches']=removed
 print('Retired',log,flush=True)
 assert len(removed)==4 and log['wear'] and log['brass'] and log['tower'] and log['arrays']
 return log
def shoulder(x):
 return -.065-max(0.,abs(x)-4.565)*1.36/(6.384-4.565)
def post(r,side,data):
 # The ends of the 2.044 m section are cut to vertical jambs. Build
 # the cladding along the surveyed plan instead of skewing the camera.
 a=np.array(data['inner_xy']);b=np.array(data['outer_xy'])
 d=units(b-a);L=np.linalg.norm(a-b)
 N=side*np.r_[d[1],-d[0]]
 assert N[1]<-.7 and abs(np.dot(N,d))<1e-7
 def at(u,t):return a+u*d+t*N
 def part(name,u,v,t,T,h,Z,mat):
  def cut(w,e):return at(max(w,(-e*N[0])/d[0]),e)
  r.quad(name,[cut(u,t),cut(v,t),cut(v,T),cut(u,T)],h,Z,mat)
 part('Hardwood ground',-.176,L,-.177,-.032,A,TOP,'Dark')
 part('Door leaf',-.057,L,-.041,-.026,A+.081,TOP-.062,'Bole')
 part('Hinge strip',-.044,.036,-.039,-.001,A,TOP,'Heart')
 part('Hinge line',-.008,.010,-.009,-.002,A+.103,TOP-.067,'Brass')
 part('Cover strip',L-.051,L,-.041,-.004,A,TOP-.035,'Teak')
 part('Tall string',L-.025,L-.011,-.007,-.001,A+.05,TOP-.054,'Brass')
 n=49;w=(L-.084)/n
 for i in range(n):
  u=.036+(i+.505)*w
  m=['Grain','Bole','Heart','Cedar','Chestnut','Heart','Alder'][(i*11+side+i//8)%7]
  t=-.0046+.0015*sin(5.114*i+side)
  part(('Splayed wood flutes',.00151),u-.0127,u+.0127,-.033,t,A+.097,TOP-.056,m)
  part('Small quirk',u-.0113,u-.0091,t-.0007,t+.00071,A+.108,TOP-.069,'Veneer')
 # Toe flush with the finish line, including where lift 1 tapers.
 part('Lower toe',-.057,L,-.086,-.001,A,A+.093,'Dark')
 part('Kick rail',-.061,L,-.082,-.002,H-.038,H+.049,'Rack')
 part('Kick edge',-.053,L,-.021,-.001,H+.045,H+.06,'Rail')
 part('Lintel shoe',-.066,L,-.039,-.0007,TOP-.053,TOP,'Bole')
 # Return into the first black panel and the edge of the high wall.
 e=np.array(max(data['wall_return_measured'],key=lambda v:abs(v[0])))
 d2=units(e-b);nrm=side*np.r_[d2[1],-d2[0]]
 r.strip('Angled hinge jamb',b,e,-.157,-.006,A,TOP,'Dark',nrm,-.002,.004)
 for j in range(18):
  x=station(b,e,(j+.08)/18);y=station(b,e,(j+.76)/18)
  r.strip('Turned ribs',x,y,-.026,-.0006,A+.025,TOP-.035,'Bole'if j%3 else 'Chestnut',nrm)
 # Side-mounted theatrical lamp and safety wire in front of the jamb.
 # Keep the three-metre light ladder outside both the slip and seat rows.
 x=.701
 for u in (x-.158,x+.158):
  r.rod('Side ladder',(*at(u,.263),H+2.247),(*at(u,.263),H+3.008),.0156,'Rack')
  for z in (H+2.26,H+2.947):
   r.rod('Bracket',(*at(u,-.041),z),(*at(u,.273),z),.014,'Rim')
   r.rod('Wall plate',(*at(u,-.003),z),(*at(u,.019),z),.045,'Lacquer')
 for j in range(4):
  z=H+2.309+.213*j
  r.rod('Rung',(*at(x-.183,.263),z),(*at(x+.183,.263),z),.017,'Rim')
 z=H+2.561
 a1=np.r_[at(x,.283),z];ld=np.r_[.981*N-d*.146,-.219];ld/=np.linalg.norm(ld)
 def bar(name,u,v,w,t):r.rod(name,a1+ld*u,a1+ld*v,w,t,22)
 bar('Luminaire',-.069,.209,.079,'Lacquer')
 for t in [.009,.039,.072,.094,.143,.173,.241]:
  bar('Lamp rings',t,t+.009,.085,'Baffle')
 bar('Hood',.197,.254,.079,'Casing')
 bar('Lens',.246,.255,.065,'Mirror')
 bar('Pupil',.254,.256,.044,'Frost')
 r.tube('Cloth lead',[(*at(x,.144),z),(*at(x,.062),z-.115),(*at(x+.039,.081),z-.194),
   (*at(x+.101,.153),z-.206),(*at(x+.149,.248),z-.124),(*at(x+.145,.27),z+.365),
   (*at(x+.151,.042),z+.412),(*at(x+.15,-.033),z+.353)],.0064,'Lead',10)
 return dict(centreline_m=round(float(L),6),ribs=49,returns=18)
def head(r):
 r.slab('Beam',-4.582,4.582,-.253,-.041,H+7.238,TOP,'Chestnut')
 for j in range(14):
  t=H+7.255+j*.0341
  r.slab('Narrow bands',-4.575,4.575,-.294,-.245,t,t+.024,('Grain','Bole','Alder','Chestnut')[j%4])
 r.slab('Edge',-4.574,4.574,-.298,-.243,H+7.236,H+7.256,'Brass')
 for j in range(42):
  u=(j-21)*.218
  h=H+7.237
  r.slab('Underside',u+.001,u+.217,-.237,-.012,h-.001,h+.019,'Bole'if j%3 else 'Chestnut')
 # Narrow shadow behind the lintel. Stage masking is retained.
 r.slab('Lintel lining',-4.579,4.579,-.009,.057,H+7.238,TOP,'Black')
def build(s,c,m):
 log=retire(s);q=spec('Portal')
 r=Deck(c,m,'01   /   Doors set to plan')
 log['splays']=[post(r,sign,q[name])for sign,name in [(-1,'negative_x'),(1,'positive_x')]]
 log['faces']=r.finish()
 r=Deck(c,m,'02   /   Over the piano');head(r)
 return dict(log,beam=r.finish(),width=WIDTH,angle=q['recommended_angle_deg'])
def audit(s):
 # Test the lower finishing against the actual lift shoulder at every
 # vertex. Both faces are planar here. Also test the visible opening.
 results=[]
 for side in (-1,1):
  pts=[]
  for o in bpy.data.collections['01   /   Doors set to plan'].objects:
   a=world(o)-[CX,CY,0.];pts.extend(a[(a[:,0]*side>0.)].tolist())
  q=np.array(pts)
  outer=abs(q[:,0]);h=q[(q[:,2]<H+.076)&(outer<6.384)]
  clear=min(y-shoulder(x)for x,y,z in h)
  width=min(outer)
  a=[len(q),len(h),round(float(width),6),round(float(clear)*1000,3)]
  print('Jamb',side,a,flush=True)
  assert width>=4.56498 and abs(width-4.565)<.00001 and clear>.008
  results.append(a)
 return dict(lower=results,clear_m=round(sum(r[2]for r in results),5))

