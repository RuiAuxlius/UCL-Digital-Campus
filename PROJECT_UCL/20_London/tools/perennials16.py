"""Detailed Gordon Street groups for eye-level views.
All shoots grow from local-space tufts with metre-scale blades. Reuse
meshes in every burnt-orange tub and at the perimeter benches. The
species, finishes and hidden sides of the joinery are inferred.
"""
import bpy,math,json
from pathlib import Path
from math import sin,cos,pi,tau,sqrt
from random import Random
from mathutils import Vector
from collections import Counter
import numpy as np
from finishes16 import surface,color,bs,flat
from letterpress16 import sha,D
def finish(name,code,rough=.59,metal=.0,leaf=0.):
 m=bpy.data.materials.new('Gordon   /   '+name)
 m.use_nodes=True;t=m.node_tree
 p=bs(m);v=color(code);m.diffuse_color=(*v,1.)
 p.inputs['Base Color'].default_value=(*v,1.);p.inputs['Metallic'].default_value=metal
 p.inputs['Roughness'].default_value=rough
 if leaf:
  out=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL')
  mix=t.nodes.new('ShaderNodeMixShader');trans=t.nodes.new('ShaderNodeBsdfTranslucent')
  trans.location=(-134,-258);p.location=(-123,478)
  trans.inputs[0].default_value=(*v,1.)
  mix.inputs[0].default_value=leaf
  t.links.new(p.outputs[0],mix.inputs[1]);t.links.new(trans.outputs[0],mix.inputs[2])
  t.links.new(mix.outputs[0],out.inputs[0])
  out.location=(442,0);mix.location=(208,0)
 return m
def palette():
 a=[('Pine','274524'),('Fescue','50602D'),('Sage','87915A'),('Bud','789241'),('Spring','A5B258'),('Sedge','515D39'),('Oat','CBB577'),('Foxtail','B68062'),('Light seed','E0CA8B'),('Violet','7961A1'),('Heather','A981B0'),('Cream','F5E5C6'),('Pollen','E9AD53'),('Stem','756A33'),('Maroon','773758'),('Lichen','657E52')]
 return [finish(n,k,.64,leaf=.282 if j not in (6,7,8,11,12) else .22)for j,(n,k)in enumerate(a)]
def xy(a):return Vector((cos(a),sin(a),0.))
UP=Vector((0.,0.,1.))
class Bud:
 def __init__(self):
  self.vertices=[];self.faces=[];self.mats=[];self.stats=Counter()
 def v(self,p):
  self.vertices.append(tuple(p));return len(self.vertices)-1
 def f(self,m,*f):self.faces.append(f);self.mats.append(m)
 def stem(self,p,q,r,t,m,n=4):
  a=(q-p).normalized();u=a.orthogonal().normalized();v=a.cross(u)
  base=len(self.vertices)
  for pos,rad in [(p,r),(q,t)]:
   for i in range(n):self.v(pos+rad*(u*cos(tau*i/n)+v*sin(tau*i/n)))
  for j in range(n):
   x=base+j;y=base+(j+1)%n;self.f(m,x,y,y+n,x+n)
  self.stats['stems']+=1
 def blade(self,p,angle,rise,length,w,turn,dip,mat,n=6):
  last=None
  for i in range(n+1):
   t=i/n;h=t*t;d=xy(angle+turn*t*.62);u=xy(angle+turn*t+pi*.5)
   unit=length*(.53*t+.47*h)
   q=p+unit*d+UP*(rise*(t+.28*t*(1.-t))-dip*h*t)
   size=w*(.32+.68*sin(pi*(.90*t+.084))**.81)*(1.-.555*t*t)
   twist=.58*t*(cos(angle*.87)+.4)
   across=(u*cos(twist)+UP*sin(twist))*size
   if i==n:
    top=self.v(q)
    self.f(mat,last[0],last[1],top);self.f(mat,last[1],last[2],top)
   else:
    row=(self.v(q-across),self.v(q-UP*size*.43),self.v(q+across))
    if i:
     self.f(mat,last[0],last[1],row[1],row[0])
     self.f(mat,last[1],last[2],row[2],row[1])
    last=row
  self.stats['blades']+=1
 def flower(self,p,r,mat,k,offset):
  centre=self.v(p)
  for j in range(k):
   a=j*tau/k+offset;w=xy(a)
   head=p+r*(.8*w+UP*(.34+.15*sin(j*70)))
   side=xy(a+pi*.5)*r*.344
   l=self.v(head+side);u=self.v(head+w*r*.25+UP*r*.15);v=self.v(head-side)
   self.f(mat,centre,v,u,l)
  a,b,c=[self.v(p+UP*(.31*r)+xy(j*tau/3)*r*.341)for j in range(3)]
  self.f(12,a,b,c);self.stats['flowers']+=1
 def build(self,coll,name,materials):
  g=bpy.data.meshes.new(name)
  g.from_pydata(self.vertices,[],self.faces)
  for m in materials:g.materials.append(m)
  g.polygons.foreach_set('material_index',np.asarray(self.mats,'i'))
  assert not g.validate(verbose=False)
  g.update()
  if min(t.area for t in g.polygons)<1.e-13:raise ValueError(name+' degenerate')
  ob=bpy.data.objects.new(name,g);coll.objects.link(ob)
  ob['Botanical detail']=json.dumps(self.stats,sort_keys=True)
  return dict(self.stats,faces=len(g.polygons),vertices=len(g.vertices))
def tuft(k,palette,target):
 b=Bud();rnd=Random(72351+19*k);rr=rnd.uniform
 core=[xy(i*2.39996+1.12*k)*(.094+.129*(i%3)*.5)for i in range(8)]+[Vector((0,0,0))]
 # arching sedge and upright straps in several small clumps
 for j in range([116,113,93][k]):
  i=j%len(core)
  a=2.399962*j+rr(-.45,.45);v=xy(a);r=rr(.012,.081)
  p=core[i]+r*v-UP*.018
  lean=r/.081
  w=rr(.004,.0118)if k!=2 else rr(.009,.019)
  height=rr(.185,.41)*[1.16,1.,.817][k]
  cl=rnd.choice(([0,1,3,4,1,5],[0,1,2,5,15,6],[0,1,2,15,1,3])[k])
  b.blade(p,a,height,rr(.044,.153)+lean*.103,w,rr(-.78,.72),height*lean**1.7*rr(.41,1.13),cl,8)
 for j in range((15,11,13)[k]):
  a=j*2.39996+rr(-.21,.21)+k*.91
  o=core[j%9]+xy(a)*rr(.013,.078)-UP*.022
  h=rr(.364,.582)+(k==1)*.103
  r=rr(.013,.134);way=xy(a);normal=xy(a+pi/2)
  def stem(t):return o+way*(r*t*(.214+.786*t))+normal*(.042*t*(1-t))+UP*h*t
  for n in range(4):
   b.stem(stem(n/4),stem((n+1)/4),.00246-n*.00036,.00215-n*.00036,rnd.choice([1,13,5]))
  for i in range(6):
   branch=stem(.177+.093*i)
   b.blade(branch,a+.667+i*pi+.15*j,rr(.029,.101),rr(.038,.106),rr(.006,.021),rr(-.6,.6),rr(.007,.049),rnd.choice([1,2,3,15]),4)
  q=stem(1.)
  if k==0:
   for i in range(6):
    n=xy(i*tau/6+.23*j);end=q+UP*rr(.037,.059)+n*rr(.009,.033)
    b.stem(q,end,.00091,.00059,5,3)
    for f in range(3):
     b.flower(end+xy(f*tau/3)*.006,rr(.0046,.0077),rnd.choice([11,11,11,12]),5,a+f*.351)
  if k==1:
   top=q+way*.041+UP*.154
   b.stem(q,top,.00149,.00061,6)
   for i in range(19):
    t=i/19;w=xy(a+i*2.39996);lo=q.lerp(top,t)
    mid=lo+w*(.013*(1.-t*.75))+UP*.0123
    high=mid+way*.013+UP*(.031-.019*t)
    b.stem(lo,mid,.00088,.00208,7 if i%4==0 else 6,3)
    b.stem(mid,high,.00251,.00031,rnd.choice([6,8,8]),3)
    b.blade(high,w.x,.023,.009,.00043,.2,.001,8,2)
  if k==2:
   top=q+way*.015+UP*.163
   b.stem(q,top,.00178,.00077,14)
   for i in range(14):
    t=i/14;w=xy(a+i*2.39996);lo=q.lerp(top,t)
    m=lo+w*(.005+.011*(1.-t))+UP*.0121
    b.stem(lo,m,.00162,.0038,rnd.choice([9,14,14]),4)
    b.flower(m,.0098-.004*t,rnd.choice([10,9,9,10]),4,a+t)
 return b.build(target,'Gordon   /   '+['Yarrow','Oat','Spires'][k],palette)

def crown(k,palette,target):
 # A detached radial spray of flat diamonds showed through close to the
 # camera. Construct each leaf on a forked twig, keeled blade and petiole.
 b=Bud();rnd=Random(28451+71*k);rr=rnd.uniform
 for j in range(7):
  a=j*2.399962+.43*k;vec=xy(a)
  h=rr(-.156,.36)
  def twig(t):return vec*(.347*t)+UP*(h*t+.057*sin(pi*t))
  for i in range(4):b.stem(twig(i/4),twig((i+1)/4),.0039-.00081*i,.0033-.00083*i,13,5)
  for i in range(8):
   root=twig(.11+.12*i);ang=a+(-1 if i%2 else 1)*rr(.22,1.128)
   heel=root+xy(ang)*.038+UP*.013
   b.stem(root,heel,.00101,.00063,13,3)
   b.blade(heel,ang,rr(-.032,.13),rr(.084,.136),rr(.024,.049),rr(-.22,.27),.031,rnd.choice([0,1,1,2,3,4,15]),6)
 return b.build(target,'Gordon   /   Twig '+str(k+1),palette)
def reset(coll,labels):
 # Only the copy opened for this study is edited.
 for o in list(coll.objects):
  if labels and not any(o.name.startswith(x)for x in labels):continue
  coll.objects.unlink(o)
def solid(name,collection,vertices,faces,materials,indices=None,bevel=0,smooth=False):
 import bmesh
 me=bpy.data.meshes.new(name);me.from_pydata(vertices,[],faces)
 for m in materials:me.materials.append(m)
 if indices is not None:me.polygons.foreach_set('material_index',np.asarray(indices,'i'))
 assert not me.validate(verbose=False)
 bm=bmesh.new();bm.from_mesh(me)
 bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
 assert not any(not e.is_manifold for e in bm.edges),name
 assert min(f.calc_area()for f in bm.faces)>1e-13
 bm.to_mesh(me);bm.free();me.update()
 ob=bpy.data.objects.new(name,me);collection.objects.link(ob)
 if bevel:
  edge=ob.modifiers.new('Eased arris','BEVEL')
  edge.width=bevel;edge.segments=3;edge.limit_method='ANGLE';edge.angle_limit=.456;edge.harden_normals=True
  edge.use_clamp_overlap=True
  ob.modifiers.new('Face weight','WEIGHTED_NORMAL').keep_sharp=True
 return ob
def disk(coll,name,mats,rad,bounds,n=128,bevel=.002):
 # Clip a circular worktop into separately finished hardwood planks.
 vs=[];fs=[];labels=[]
 for j,(a,b,z,Z)in enumerate(bounds):
  a=max(-rad,a);b=min(rad,b)
  lo=math.asin(a/rad);hi=math.asin(b/rad)
  arc=[(rad*cos(i),rad*sin(i))for i in np.linspace(lo,hi,max(4,1+round(n*(hi-lo)/tau)))]
  pts=arc+[(-x,y)for x,y in arc[::-1] if abs(x)>.000001]
  p=len(vs);v=len(pts)
  vs.extend((x,y,h)for h in (z,Z)for x,y in pts)
  fs.extend([tuple(range(p,p+v))[::-1],tuple(range(p+v,p+2*v))])
  fs.extend((p+i,p+(i+1)%v,p+v+(i+1)%v,p+v+i)for i in range(v))
  labels.extend([j%len(mats)]*(2+v))
 return solid('Gordon   /   '+name,coll,vs,fs,mats,labels,bevel)
def plate(coll,mat):
 # Each aperture is an annular strip mapped onto a square. Cells share
 # vertices in the rectilinear grid and have a separate metal bore.
 rnd=Random(874329);vs=[];fs=[];cache={};holes=0
 def vert(x,y,z):
  p=tuple(round(v,7)for v in (x,y,z))
  if p not in cache:cache[p]=len(vs);vs.append(p)
  return cache[p]
 nx,nz=19,4;dx=2.10/nx;dz=.426/nz
 for axis in (-1,1):
  for j in range(nx):
   for i in range(nz):
    x0=j*dx-1.05;z0=i*dz+.045
    cyc=[(0,0),(1,0),(1,1),(0,1)]
    n=4
    a=rnd.choice([.0,.0,.0,.275,.15,.34,.106,.097,.095,.124,.059])
    u=rnd.uniform(-.096,.096);v=rnd.uniform(-.101,.101)
    if a:holes+=1
    contour=[];seam=[];h=[]
    for side,(x,z)in enumerate(cyc):
     X,Z=cyc[(side+1)%4]
     for step in range(n):
      s=step/n
      contour.append(((x+s*(X-x)-.5),(z+s*(Z-z)-.5)))
      seam.append(([i==0,j==nx-1,i==nz-1,j==0])[side])
    for y in [.395*axis,.388*axis]:
     ext=[vert(x0+dx*(x+.5),y,z0+dz*(z+.5))for x,z in contour]
     inner=[vert(x0+dx*(.5+u+a*x/sqrt(x*x+z*z)),y,z0+dz*(.5+v+a*z/sqrt(x*x+z*z)))for x,z in contour]if a else None
     h.append((ext,inner))
     if a:
      fs.extend((ext[r-1],ext[r],inner[r],inner[r-1])for r in range(len(ext)))
     else:
      c=vert(x0+dx*.5,y,z0+dz*.5);fs.extend((ext[r-1],ext[r],c)for r in range(len(ext)))
    for r in range(len(contour)):
     for t in [0,1]:
      if (t and not a)or(not t and not seam[r-1]):continue
      left,right=h[0][t],h[1][t]
      fs.append((left[r-1],right[r-1],right[r],left[r]))
 ob=solid('Gordon   /   Folded plate',coll,vs,fs,[mat])
 ob['Pierced holes']=holes
 return holes
def furniture():
 def get(x):return bpy.data.collections['Asset · Gordon • '+x]
 orange=finish('Burnt orange','D26721',.386,.21)
 taupe=finish('Inside of trough','251F17',.79)
 steel=finish('Steel inserts','B3ABA2',.315,.81)
 timber=[]
 for n,hex in enumerate(['9F7957','A7825D','9B7359','B7895D','A07E5E','BA9267']):
  m=finish('Seasoned ash '+str(n),hex,.544)
  surface(m,(.28,3.57,3.26),color(hex),18.3+n*.529,116.,(.525,.483,.461),(1.43,1.35,1.33),(.455,.647),.000191,.128)
  timber.append(m)
 table=get('orange table');chair=get('orange chair')
 trough=get('trough');tub=get('round planter')
 reset(table,['Birch worktop','Apron','Seam','Foot','Stem'])
 reset(trough,['Reveal'])
 disk(table,'Powder-coated ring',[orange],.527,[(-.532,.532,.709,.775)],128,.004)
 disk(table,'Post',[orange],.047,[(-.06,.06,.026,.721)],40,.0021)
 disk(table,'Ring foot',[orange],.157,[(-.174,.174,.0,.026)],58,.0025)
 step=1.018/6.
 b=[(i*step-.509+.00136,(i+1)*step-.509-.00136,.775,.797)for i in range(6)]
 disk(table,'Boarded cafe table',timber,.507,b,132,.0014)
 hardware=Bud()
 for i in range(6):
  y=(i-2.5)*step;x=(.507**2-y*y)**.5-.067
  for sign in [-1,1]:
   u=Vector((sign*x,y,.79635))
   hardware.stem(u,u+UP*.00142,.00429,.00385,0,10)
 for b in (chair,table,trough,tub):
  for ob in b.objects:
   if ob.type!='MESH':continue
   if ob.name.startswith(('Powder-coated frame','Rolled steel')):
    ob.data.materials[0]=orange
    if ob.name.startswith('Rolled steel'):
     a=ob.modifiers.new('Powder-coated arris','BEVEL');a.width=.0033;a.segments=3
     ob.modifiers.new('Backing normals','WEIGHTED_NORMAL').keep_sharp=True
   if ob.name.startswith(('Seat slat','Arm pad')):
    ob.data.materials[0]=timber[2 if ob.name.startswith('Seat')else 1]
    e=ob.modifiers.new('Radiused timber','BEVEL');e.width=.003;e.segments=3;e.harden_normals=True
    ob.modifiers.new('Smooth return','WEIGHTED_NORMAL').keep_sharp=True
   if b==trough and ob.name.startswith('Container'):
    ob.data.materials[0]=taupe
    # Keep the original liner but recess its broad faces behind the holes.
    for v in ob.data.vertices:v.co.y*=.96
    ob.data.update()
 for b in (table,chair):
  if b==chair:
   hardware=Bud()
   for s in (-1,1):
    for j in (-1,0,1):
     p=Vector((s*.202,-.017+j*.129,.45595))
     hardware.stem(p,p+UP*.00137,.00395,.00344,0,9)
  # Close the small screw heads, also seen in grazing reflection.
  n=10 if b==table else 9
  for k in range(0,len(hardware.vertices),2*n):
   hardware.f(0,*list(reversed(range(k,k+n))));hardware.f(0,*list(range(k+n,k+2*n)))
  hardware.build(b,'Gordon   /   Inserts in ash',[steel])
 return dict(apertures=plate(trough,orange),boards=6,inserts=18)
def bark():
 # Ribbing, stipple and pin knots are in world metres. Keep the shoot
 # and tie anchor points of the saplings from the base plan.
 oak=finish('Young bark','5D4C3E',.737)
 surface(oak,(3.57,3.47,.562),color('665345'),11.66,101.,(.248,.255,.193),(2.17,2.09,1.85),(.65,.837),.00117,.139)
 pine=finish('Weathered pine','907053',.668)
 surface(pine,(3.91,4.15,.293),color('927553'),14.5,82.,(.293,.311,.33),(1.64,1.571,1.47),(.503,.751),.000587,.139)
 cloth=finish('Vulcanised tie','29251D',.594)
 screws=finish('Galvanised stud','888381',.271,.719)
 count=Counter()
 for k in range(2):
  c=bpy.data.collections['Asset · Gordon • sapling '+str(k)]
  for o in list(c.objects):
   if o.type!='MESH':continue
   for key,m in [('Trunk',oak),('Lateral',oak),('Tip',oak),('Stake',pine),('Tie',cloth)]:
    if key not in o.name:continue
    count[key]+=1
    o.data.materials[0]=m
    if key!='Tie':
     for f in o.data.polygons:f.use_smooth=len(f.vertices)==4
    else:
     e=o.modifiers.new('Rubber edge','BEVEL');e.width=.0039;e.segments=3;e.harden_normals=True
    break
  rivets=Bud()
  for j in (-1.,1.):
   for s in (-1.,1.):
    p=Vector((j*.233,.025*s,1.018))
    rivets.stem(p,p+Vector((0,.0056*s,0)),.00854,.00844,0,20)
    rivets.stem(p,p+Vector((0,.0081*s,0)),.00483,.00453,0,6)
  i=0
  for n in [20,6]*4:
   rivets.f(0,*list(reversed(range(i,i+n))));rivets.f(0,*list(range(i+n,i+2*n)));i+=2*n
  rivets.build(c,'Gordon   /   Brace studs',[screws])
 assert all(count[key] for key in ['Stake','Trunk','Tie']),count
 return dict(count)
def build():
 mats=palette();protos=[]
 for name,op,n in [('perennials',tuft,3),('leaf spray',crown,2)]:
  for k in range(n):
   c=bpy.data.collections['Asset · Gordon • '+name+' '+str(k)]
   assert c.instance_offset.length<1e-6
   reset(c,None)
   protos.append(op(k,mats,c))
 result=dict(script=sha(Path(__file__)),library=protos,street=furniture(),bark=bark())
 print('Botany',result,flush=True)
 return result
def check(record):
 assert record['script']==sha(Path(__file__))
 plants=[o for o in bpy.data.objects if 'Botanical detail' in o]
 byname=[o for o in plants if o.name.startswith(('Gordon   /   Yarrow','Gordon   /   Oat','Gordon   /   Spires','Gordon   /   Twig '))]
 assert len(byname)==5
 assert sum(len(o.data.polygons)for o in byname)==sum(x['faces']for x in record['library'])
 assert bpy.data.objects['Gordon   /   Folded plate']['Pierced holes']==record['street']['apertures']
 assert all(not o.hide_render for o in plants)
 return sum(len(o.data.polygons) for o in byname)

