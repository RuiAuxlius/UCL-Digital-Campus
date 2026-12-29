"""Form new chair skins, pads, edge cords and recessed rivets for the C8 print.

The five original linked chair patterns determine the section planes, the
fabric colours, and the axle/foot positions. Their two intermediate ordinates
represent a quadratic bow and a twelfth-order fall at the sides. Reconstruct
that continuous curve, then cut new sections round each bead. Dimensions in
metres. The finer radii, edge cord and fabric gathers are visual estimates.
"""
from math import pi,cos,sin
import numpy as np
from collections import Counter
CLOTH=('Opera','Berry','Fraise','Garnet','Crimson')
OLD=(-1.,-.939,-.62,0.,.62,.939,1.)
def nodes(n):
 return -np.cos(np.linspace(0.,np.pi,n))
def error(q):
 # Compute the maximum separation between the true (46,13 mm) returned
 # lacquer edge and the chords between the selected cutter stations.
 v=np.linspace(-1.,1.,10001)
 dy=(np.interp(v,q,np.square(q))-v**2)*46.
 dz=(np.interp(v,q,np.power(q,12))-v**12)*13.
 return round(float(np.hypot(dy,dz).max()),5)
def bow(p,u):
 c=p[:,p.shape[1]//2]
 a=p[:,0];b=p[:,-1]
 out=np.empty((len(c),len(u),3))
 out[:,:,0]=(a[:,0,None]+b[:,0,None])/2 + (b[:,0,None]-a[:,0,None])*(.5*u)
 for ax,n in ((1,2),(2,12)):
  out[:,:,ax]=c[:,ax,None]+u**n*((a[:,ax,None]+b[:,ax,None])*.5-c[:,ax,None])
 return out
def roundover(p,r,close=True):
 # Across the depth of the moulding round the original corners with
 # short, mutually tangent quadratic spans. Long nearly flat faces remain.
 result=[]
 for i,b in enumerate(p):
  if not close and i in (0,len(p)-1):
   result.append(b);continue
  v=p[i-1]-b;w=p[(i+1)%len(p)]-b
  av=np.linalg.norm(v[len(v)//2]);aw=np.linalg.norm(w[len(v)//2])
  x=v*min(.375,r/max(av,1.e-7));y=w*min(.375,r/max(aw,1.e-7))
  for t in (0.,.26,.5,.74,1.):
   result.append(b+(1.-t)**2*x+t*t*y)
 return np.asarray(result)
class Skin:
 def __init__(self):
  self.X=[];self.q=[];self.hard=[];self.rims=[];self.parts=0;self.panels=[]
 def grid(self,v,closed,side=True,cap=True):
  ni,nj,_=v.shape
  k=len(self.X)
  self.X.extend(v.reshape(-1,3).tolist())
  self.parts+=1
  self.panels.append((k,ni,nj))
  for i in range(ni-(not closed)):
   a=k+i*nj;b=k+((i+1)%ni)*nj
   for j in range(nj-1):
    self.q.append((a+j,a+j+1,b+j+1,b+j))
  if not closed or not cap:return
  # Intentional sharp seam where the body and the two inset panels meet.
  # Build caps in the Y-Z section, including the re-entrant seat pan.
  import shapely as sh
  for j in (0,nj-1):
   loop=[k+nj*i+j for i in range(ni)]
   coords={tuple(self.X[i][1:]):i for i in loop}
   shape=sh.Polygon(list(coords))
   assert shape.is_valid and len(coords)==ni and shape.area>1.e-8
   for t in sh.get_parts(sh.constrained_delaunay_triangles(shape)):
    self.hard.append(len(self.q))
    self.q.append(tuple(coords[tuple(u)]for u in list(t.exterior.coords)[:-1]))
   if side:self.rims.extend(zip(loop,loop[1:]+loop[:1]))
 def profile(self,p,n,r,kind,k):
  u=nodes(n)
  v=bow(p,u)
  if kind=='back' or kind=='lacquer' or kind=='lip':
   if kind in ('lip','lacquer'):
    # A narrow line of ebonised timber is visible above the nap.
    v[:,:,2]+=.00685*np.clip((v[:,:,2]-.748)/.118,0,1)
   if kind=='back':
    # Compression of the upholstery slightly below each top corner.
    # Avoid identical pinches on adjoining seats. This is real relief.
    x,y,z=v.transpose(2,0,1)
    f=np.exp(-((z-.823)/.062)**2)*np.clip((.207-y)/.058,0.,1.)
    def pleat(c,fall,spread):
     return np.exp(-((x-c+(z-.81)*fall)/spread)**2)
    d=pleat(.195-k*.003,.278,.0097)-.63*pleat(.177-k*.003,.24,.0086)
    d+=.84*pleat(-.201,.326,.009)-.29*pleat(-.185,.16,.012)
    y+=.00228*f*d
  if kind=='welt':
   # A round cord, set into the top of the fabric and closed at each side.
   # The old seam was a pair of angular, unfinished strips.
   ctr=np.mean(v[[0,2]],axis=0);ctr[:,2]-=.00061;ctr[:,1]+=.00008
   t=np.linspace(0.,np.pi*2,10,endpoint=False)[:,None]
   xyz=np.repeat(ctr[None],len(t),0)
   xyz[:,:,1]+=.00159*np.cos(t);xyz[:,:,2]+=.00164*np.sin(t)
   self.grid(xyz,True,False)
   return
  out=roundover(v,r,kind!='lip')
  if kind in ('back','pan','pad','tip'):
   # Roll the cloth towards the side gusset over the last few mm.
   centre=out[:,:,1:].mean(0)
   toward=out[:,:,1:]-centre
   toward/=np.maximum(np.linalg.norm(toward,axis=-1,keepdims=True),.0021)
   out[:,:,1:]-=toward*(.00225 if kind!='pad'else .00118)*(u**32)[:,None]
  self.grid(out,kind!='lip')
 def body(self,name,p,seed,opened):
  if name=='Lacquered back':
   self.profile(p[:77].reshape(-1,7,3),45,.0059,'lacquer',seed)
   self.profile(p[77:].reshape(-1,5,3),27,.0069,'board',seed)
  elif name=='Velvet back':
   self.profile(p[:70].reshape(-1,7,3),45,.0156,'back',seed)
   self.profile(p[70:].reshape(-1,7,3),33,.0125,'pan'if opened else'tip',seed)
  elif name=='Velvet armpad':
   self.profile(p.reshape(-1,5,3),17,.009,'pad',seed)
  elif name in ('Rubbed top return','Top welt'):
   self.profile(p.reshape(-1,7,3),45,.0035,'welt' if name=='Top welt'else 'lip',seed)
  else:raise ValueError(name)
 def rivets(self,p):
  # The two floor bolts at ankle height retain their existing footprint.
  # A rolled head with a small central socket replaces each square stud.
  boxes=p.reshape(-1,8,3)
  heads=0
  for v in boxes:
   x,y,z=v.mean(0)
   if z<.1:
    from scipy.spatial import ConvexHull
    t=ConvexHull(v)
    k=len(self.X);self.X.extend(v.tolist())
    for a in t.simplices:
     self.hard.append(len(self.q));self.q.append(tuple(int(k+j)for j in a))
    self.parts+=1;continue
   heads+=1
   y0=float(v[:,1].min());y1=float(v[:,1].max())
   rings=[(.004,y1),(.0045,y1-.0006),(.00473,y0+.00147),
    (.00435,y0+.00033),(.00369,y0),(.00204,y0),(.00151,y0+.00041),(.00151,y0+.0018)]
   k=len(self.X);n=18
   for r,a in rings:
    self.X.extend([(x+r*cos(2*pi*i/n),a,z+r*sin(2*pi*i/n))for i in range(n)])
   for j in range(len(rings)-1):
    for i in range(n):
     a=k+j*n+i;b=k+j*n+(i+1)%n;self.q.append((a,b,b+n,a+n))
   for j in (0,len(rings)-1):
    self.hard.append(len(self.q));self.q.append(tuple(k+j*n+i for i in range(n)))
   self.parts+=1
  assert heads==4
 def change(self,o):
  import bmesh,bpy
  # Work with linked collections in their own local frame. Keep the
  # existing object and its materials so all 497 instances stay linked.
  d=o.data;assert d.users==1 and len(d.materials)==1 and len(self.X)>0
  t=np.array(o.matrix_world.inverted())
  v=np.asarray(self.X)@t[:3,:3].T+t[:3,3]
  assert np.isfinite(v).all()
  d.clear_geometry()
  d.from_pydata(v.tolist(),[],self.q,shade_flat=False)
  assert not d.validate()
  bm=bmesh.new();bm.from_mesh(d)
  bm.faces.ensure_lookup_table();bm.verts.ensure_lookup_table()
  bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
  if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
  for a,b in self.rims:bm.edges.get((bm.verts[a],bm.verts[b])).smooth=False
  for i in self.hard:bm.faces[i].smooth=False
  boundary=sum(int(e.is_boundary)for e in bm.edges)
  assert not any(e.is_wire or (not e.is_boundary and not e.is_manifold)for e in bm.edges)
  assert min(f.calc_area()for f in bm.faces)>1.e-13
  bm.to_mesh(d);bm.free();d.update()
  o['Stock stations']=self.panels[0][2]if self.panels else 18
  o['Tailored panels']=self.parts;o['Edge count']=boundary
  return len(self.q)

def stations(s):
 import bpy
 return [c for c in bpy.data.collections if c.name.startswith(('Asset · BT16 chair','Asset · BT16 open','Asset · BT16 aisle arm'))]
def markers(s):
 # Only the small plates on the chair centre line are moved. The C8
 # brass lip, row characters and aisle shields remain in their own axes.
 from seating16 import seating
 from refit16 import world,write
 from scipy.spatial import cKDTree
 row=np.array([v for _,_,_,seq in seating()for v in seq])
 x,y,z,a=row.T
 new=np.stack((x-.215*np.sin(a),y+.215*np.cos(a),z+.886),axis=1)
 tree=cKDTree(new)
 hits=Counter();ids=set()
 for o in s.objects:
  if o.type!='MESH'or not any(c.name.startswith('H   /   04')for c in o.users_collection):continue
  w=world(o);d,near=tree.query(w)
  take=(d<.030)
  if not take.any():continue
  assert o.get('Finish')in ('bt16Shell','bt16Paper','bt16Bronze'),o.name
  if o.get('Finish')=='bt16Bronze':continue
  k=near[take];ids.update(map(int,k))
  # Move to the higher, less occluded part of the black return.
  w[take,2]+=.0113
  w[take,0]+=.00243*np.sin(a[k]);w[take,1]-=.00243*np.cos(a[k])
  write(o,w);hits[o['Finish']]+=int(len(k))
 assert len(ids)==497 and hits['bt16Shell']==497*8 and hits['bt16Paper']>497*12,(len(ids),hits)
 return len(ids)
def inspect(s):
 from refit16 import world
 cols=stations(s);assert len(cols)==6
 n=Counter();minimum=1.;diam=[];samples=[]
 for c in cols:
  for o in c.objects:
   if not o.get('Tailored panels'):continue
   p=world(o)
   label=o.name.split(' • ')[0]
   assert np.isfinite(p).all()
   if label=='Rubbed top return':
    assert o['Edge count']==100 and .9097<p[:,2].max()<.91
    # Resolve the lifted edge from its new vertices in the saved file.
    v=p[:45]
    u=v[:,0]/(.228*1.061)
    e=np.max(np.hypot((.227-.046*u*u)-v[:,1],(.90985-.013*u**12)-v[:,2]))
    assert e<.000005,(c.name,e)
    samples.append(float(e))
   else:assert o['Edge count']==0,(o.name,o['Edge count'])
   if label=='Top welt':
    q=p.reshape(10,45,3)
    d=np.linalg.norm(q[:5]-q[5:],axis=-1)
    diam.extend([float(d.min()),float(d.max())])
   if label=='Lacquered back':
    assert o['Stock stations']==45
    minimum=min(minimum,float(.523-2.0*np.max(np.abs(p[:,0]))))
   n['faces']+=len(o.data.polygons);n['parts']+=int(o['Tailored panels'])
   n['objects']+=1
 m=[q for q in s.objects if q.type=='EMPTY'and q.get('Seat index')is not None]
 assert len(m)==497 and all(q.instance_collection in cols for q in m)
 assert len(samples)==5 and min(diam)>.00314 and max(diam)<.00331
 assert minimum>.027 and n['objects']==30,(n,minimum)
 return dict(assemblies=len(m),patterns=len(cols),parts=n['parts'],objects=n['objects'],faces=n['faces'],
   max_node_mm=round(max(samples)*1.e3,5),diameter_mm=[round(min(diam)*1.e3,4),round(max(diam)*1.e3,4)],
   old=error(OLD),new=error(nodes(45)),stations=45)
def fit(s):
 import bpy
 from refit16 import world
 from finishes16 import tint,bs
 cols=stations(s)
 assert len(cols)==6
 indices={str(i):i for i in range(4)}
 for c in cols:
  opened='open'in c.name
  k=indices.get(c.name[-1],2)
  for o in c.objects:
   name=o.name.split(' • ')[0]
   if name not in ('Shell button','Lacquered back','Velvet back','Top welt','Rubbed top return','Velvet armpad'):continue
   obj=Skin()
   if name=='Shell button':obj.rivets(world(o))
   else:obj.body(name,world(o),k,opened)
   obj.change(o)
 for m in bpy.data.materials:
  if not m.name.startswith('Theatre 16 •'):continue
  k=m.name.rsplit('bt16',1)[-1].split('.')[0]
  if k=='Piping':tint(m,(.653,.619,.721))
  if k in CLOTH:
   p=bs(m)
   p.inputs['Sheen Weight'].default_value=.135
   p.inputs['Sheen Roughness'].default_value=.53
   # Keep fine pile. Moderate single-fibre specular changes at moving
   # focal distances. Lower frequencies remain tied to the cloth.
   for n in m.node_tree.nodes:
    if n.label=='Warp • 78 µm':n.inputs['Strength'].default_value=.349
    if n.label=='Scattered fibre ends':n.inputs[0].default_value=.78
  elif k=='Pepper':tint(m,(1.182,1.249,1.128))
  elif k=='Tin':tint(m,(.409,.413,.476))
 count=0
 for o in s.objects:
  if o.type=='LIGHT' and o.name.split('.')[0] in ('LX | Bench','LX | Copper'):
   # Frost on the two front-of-house sources softens the long shadows
   # from the chair rails on the carpet. No changes to lamp positions.
   count+=1
   o.data.size=2.067
   if o.data.shape in ('RECTANGLE','ELLIPSE'):o.data.size_y=1.416
 assert count==2,count
 x=markers(s)
 s.view_layers[0].update()
 r=inspect(s);r.update(letters=x,frost=count)
 print('Tailoring',r,flush=True)
 return r

