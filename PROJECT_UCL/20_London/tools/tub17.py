"""Two upholstered chairs and a flown screen, seen from the end of row E.
Projected footprints are estimates from the single venue photograph.
All faces, upholstery, the aperture and the lights are scene geometry.
No footage, photograph or service is embedded or used as a backdrop.
"""
import math
from math import sin,cos,pi,tau,sqrt
from collections import Counter
from mathutils import Matrix,Vector
import bpy,bmesh,numpy as np
from refit16 import world,light
from finishes16 import bs,bind,tint,flat,color
from gallery17 import Deck
from forestage17 import CX,CY,H,A,BACK,arc,collection
def revolve(c,name,grid,mat,closed=True,fill=False):
 n=len(grid);k=len(grid[0])
 assert all(len(row)==k for row in grid)
 indices=[]
 for i in range(n-int(not closed)):
  j=(i+1)%n
  for h in range(k):
   d=(h+1)%k
   indices.append((i*k+h,j*k+h,j*k+d,i*k+d))
 if fill:
  indices.extend([list(range(k))[::-1],list(range((n-1)*k,n*k))])
 v=[tuple(float(a) for a in p)for r in grid for p in r]
 mesh=bpy.data.meshes.new(name)
 mesh.from_pydata(v,[],indices);assert not mesh.validate()
 mesh.update()
 bm=bmesh.new();bm.from_mesh(mesh)
 bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
 assert all(e.is_manifold for e in bm.edges)
 volume=bm.calc_volume(signed=True)
 if volume<0:bmesh.ops.reverse_faces(bm,faces=bm.faces[:])
 bm.to_mesh(mesh);bm.free()
 mesh.update()
 mesh.polygons.foreach_set('use_smooth',np.ones(len(indices),np.bool_))
 if fill:
  for face in list(mesh.polygons)[-2:]:face.use_smooth=False
 mesh.materials.append(mat)
 o=bpy.data.objects.new(name,mesh);c.objects.link(o)
 assert abs(volume)>.00003
 return o
def tub(c,m,t,xy,turn):
 col=collection(c,'Rust wool   /   '+t)
 q=Deck(col,m,'Piping and feet   /   '+t)
 co,si=cos(turn),sin(turn)
 feet=[]
 def pos(x,y,z):return (xy[0]+co*x-si*y,xy[1]+si*x+co*y,H+z)
 def polar(a,r,z):return pos(r*sin(a),r*.924*cos(a)-.007,z)
 def outer(a):
  rise=max(0.,min(1.,(cos(a)+.489)/1.49))
  dome=.633+.214*rise**1.283
  # A rounded arm that curls towards the seat. Both sides have an
  # individual return and a small soft roll under the welting.
  end=np.clip((abs(a)-2.096)/.132,0.,1.)
  p=1.-sqrt(max(0.,1.-end*end))
  z0=.094+.028*p
  z1=dome-.041*p
  return [polar(a,r,z)for r,z in [
    (.313+.004*p,z0+.02),(.324+.001*p,z0+.003),(.349,z0),(.36,z0+.006),
    (.367-.007*p,z0+.021),(.38-.013*p,.276),(.394-.019*p,.397),
    (.404-.022*p,z1-.14),(.408-.024*p,z1-.064),(.405-.024*p,z1-.026),
    (.395-.029*p,z1-.008),(.381-.032*p,z1-.001),(.368-.026*p,z1+.002),
    (.345+.006*p,z1),(.326+.026*p,z1-.008),(.31+.028*p,z1-.019),
    (.303+.03*p,z1-.046),(.3+.031*p,z1-.074),(.286+.025*p,.495),
    (.29+.019*p,.438),(.296+.017*p,.354),(.302+.016*p,.195)]]
 # The normal sections follow the curve of the seat rather than a facing
 # plane. Blind-stitched panel joins are separated from the fine piping.
 aa=np.linspace(-2.226,2.226,115)
 shell=revolve(col,'Tub   /   Shell   '+t,[outer(a)for a in aa],m['Tub'],False,True)
 for j in [10,15]:
  q.tube('Arm welt',[outer(a)[j]for a in aa[1:-1]],.00263,'Apricot'if j==10 else'Ochre',9)
 for a in (-1.189,1.189):
  q.tube('Seam',[outer(a)[i]for i in range(4,18)],.0011,'Ochre',8)
 for sign in (-1.,1.):
  a=2.211*sign
  q.tube('Seated return',[outer(a)[j]for j in range(4,17)],.00192,'Apricot',9)
 def ring(a,f,z):
  # A small leading lip below the front of the cushion.
  x=sin(a);y=cos(a)
  return pos(.327*f*x,-.054+(.32 if y<0 else .295)*f*y,z)
 def pad(a):
  return [ring(a,f,h)for f,h in [
   (.075,.326),(.778,.323),(.9,.324),(.956,.335),(.996,.36),(1.,.392),
   (.994,.411),(.977,.429),(.941,.438),(.829,.441),(.65,.444),(.343,.442),
   (.099,.438),(.047,.436),(.038,.384),(.049,.353)]]
 aa=np.linspace(0.,tau,83,endpoint=False)
 cushion=revolve(col,'Tub   /   Cushion   '+t,[pad(a)for a in aa],m['Apricot'])
 # Close the centre of the radial construction with a shallow, turned button.
 q.cyl('Covered button',xy[0]+si*.054,xy[1]-co*.054,H+.323,H+.437,.024,'Apricot',28)
 for j in (2,7):
  q.tube('Cushion welt',[pad(a)[j]for a in np.linspace(0.,tau,103)],.00283,'Thread' if j==7 else'Ochre',10,False)
 def pan(a):
  return [ring(a,f,z)for f,z in [(.14,.097),(.915,.094),(.981,.102),(.99,.136),(.991,.275),(.995,.311),(.97,.339),(.14,.338)]]
 revolve(col,'Tub   /   Base   '+t,[pan(a)for a in aa],m['Tub'])
 q.cyl('Underside',xy[0]+si*.054,xy[1]-co*.054,H+.099,H+.335,.05,'Tub',28)
 for i in (-1,1):
  for j in (-1,1):
   x,y=.211*i,.207*j-.033
   foot=pos(x,y,0)
   top=pos(x*.91,y*.91,.115)
   q.pipe('Turned heel',pos(x,y,.006),top,.014,.023,'Heel',16)
   q.pipe('Foot pad',foot,pos(x,y,.009),.0145,.0145,'Black',16)
   q.pipe('Milled collar',pos(.987*x,.987*y,.014),pos(.979*x,.979*y,.022),.0156,.016,'Honey',18)
   feet.append(foot)
 q.draw()
 shell['Seat height']=.442;shell['Arm height']=.633;shell['Outline']='Estimated from photograph'
 return dict(mark=t,anchor=list(xy),back_m=.847,feet=feet,turn_deg=round(180*turn/pi,2))
def coffee(c,m,xy):
 q=Deck(c,m,'03   /   Birch and three ebonised legs')
 x,y=xy;feet=[]
 for key,r,z,Z,mat in [(('Top',.0037),.284,.447,.471,'Birch'),(('Edge',.002),.282,.44,.448,'Trim'),
    (('Rim',.0031),.272,.431,.441,'Stem'),('Spider',.163,.398,.433,'Stem')]:
  q.cyl(key,x,y,H+z,H+Z,r,mat,71)
 for a in (.137,.137+tau/3,.137-tau/3):
  u,v=cos(a),sin(a)
  def p(r,z):return (x+u*r,y+v*r,H+z)
  pt=p(.219,0);feet.append(pt)
  q.pipe('Grommet',pt,p(.219,.009),.011,.011,'Black',14)
  q.pipe('Black leg',p(.219,.008),p(.142,.421),.009,.016,'Stem',18)
  q.pipe('Tie',p(.201,.101),p(.036,.391),.0038,.0057,'Stem',10)
  q.pipe('Side tab',p(.146,.4),p(.227,.423),.008,.008,'Heel',14)
 q.draw()
 return dict(mark='Table',anchor=list(xy),legs=3,feet=feet,top=.471,diameter=.568)
def fit(c,m,plate):
 f=plate['furniture']
 places=[t['world'][:2]for t in f]
 l,r=[tub(c,m,'L' if i==0 else 'R',k,a)for i,(k,a)in enumerate(zip(places,[.308,-.372]))]
 t=coffee(c,m,places[2])
 return [l,r,t]

def projection(m,world_bottom,height):
 # A low-energy, dark blue test field, with a brighter bottom edge and a
 # split below the mask. Position is measured on the physical surface.
 screen=m['Screen'];p=bs(screen);t=screen.node_tree
 p.inputs['Specular IOR Level'].default_value=.085
 def node(k,x,y,label):
  a=t.nodes.new('ShaderNode'+k);a.location=(x,y);a.label=label;return a
 geo=node('NewGeometry',-1350,370,'Position on stage')
 split=node('SeparateXYZ',-1130,390,'Metres')
 bind(t,geo,0,split,0)
 def channel(inp,lo,hi,a,b):
  v=node('MapRange',-875,490-235*inp,'Crop')
  for k,z in enumerate([lo,hi,a,b],1):v.inputs[k].default_value=z
  bind(t,split,inp,v,0);return v
 v=channel(2,world_bottom,world_bottom+height,1.,0.)
 u=channel(0,CX-4.,CX+4.,0.,1.)
 ramp=node('ValToRGB',-546,107,'House blue')
 rr=ramp.color_ramp
 rr.elements[0].color=flat(color('181529'))
 rr.elements[1].color=flat(color('151C9E'))
 for h,k in [(.526,'201E40'),(.797,'20196E'),(.947,'171883')]:
  e=rr.elements.new(h);e.color=flat(color(k))
 bind(t,v,0,ramp,0)
 fl=node('ValToRGB',-546,504,'Panel joins');fl.color_ramp.interpolation='CONSTANT'
 fl.color_ramp.elements[0].color=(.641,.69,.694,1.)
 fl.color_ramp.elements[1].color=(.86,.86,.863,1.)
 for a,b in [(.196,.98),(.61,.903)]:
  p0=fl.color_ramp.elements.new(a);p0.color=(b,b,b,1.)
 bind(t,u,0,fl,0)
 mix=node('MixRGB',-221,48,'Rear projection')
 mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1.
 bind(t,ramp,0,mix,1);bind(t,fl,0,mix,2)
 bind(t,mix,0,p,'Base Color');bind(t,mix,0,p,'Emission Color')
 p.inputs['Emission Strength'].default_value=.296
def flown(col,m,plate):
 q=Deck(col,m,'04   /   Rear projection and top masking')
 w,y,z,h=plate['screen']['area']
 assert w<9.15 and h<5.15
 projection(m,z,h)
 left=CX-w*.5;right=CX+w*.5
 q.slab('Flown aperture',left,right,y,y+.004,z,z+h,'Screen')
 for t in (-1.,1.):
  x=CX+t*(w/2+.049)
  q.slab('Masking returns',x-.049,x+.049,y-.026,y+.01,z-.12,z+h+.12,'Web')
  q.slab(('Return bar',.0036),x-.032,x+.032,y+.011,y+.054,z-.108,z+h+.108,'Black')
  for a in np.linspace(z+.08,z+h-.08,23):
   q.pipe('Side eyelet',(x,y-.032,a),(x,y-.026,a),.004,.004,'Heel',8)
 for t in (z-.06,z+h+.06):
  q.slab('Full width trim',left,right,y-.026,y+.008,t-.06,t+.06,'Web')
  q.slab(('Backing batten',.006),left,right,y+.01,y+.115,t-.052,t+.052,'Black')
 q.slab('Lower black',left,right,y+.057,y+.072,H+.012,z-.11,'Web')
 q.pipe('Flying batten',(left-.235,y,z+h+.218),(right+.235,y,z+h+.218),.029,.029,'Stem',19)
 for x in np.linspace(left+.171,right-.171,5):
  q.cyl('Flown wire',x,y,H+6.113,20.316,.0037,'Black',9)
  q.cyl('Trim line',x,y,z+h+.082,H+6.123,.0052,'Black',11)
  q.cyl('Ferrule',x,y,z+h+.235,z+h+.36,.013,'Rivet',14)
  q.pipe('Batten strap',(x,y-.027,z+h+.223),(x,y+.043,z+h+.068),.011,.014,'Black',9)
 stats=q.draw()
 return dict(**stats,width_m=w,depth_y=y,base_z=z,height_m=h,max_m=[9.15,5.15],trim=z+h+.218)
def monitors(parent,m):
 # Low black front fills at the edge of the apron. Open grille lines
 # and feet follow the change of tangent at each point.
 q=Deck(parent,m,'05   /   Lip and front fills')
 for x in (-5.592,-4.196,-1.644,.702,3.241,5.32):
  y=arc(x)+.282
  a=math.asin(x/20.);b,d=cos(a),sin(a)
  def p(u,v,h):return (CX+x+b*u-d*v,y+d*u+b*v,H+h)
  for l in (-.259,.259):
   for v in (-.082,.082):q.pipe('Black grommet',p(l,v,0.),p(l,v,.017),.009,.009,'Heel',9)
  q.quad(('Lip monitor',.007),[p(a,b,0)[:2]for a,b in [(-.314,-.111),(.314,-.111),(.314,.111),(-.314,.111)]],H+.014,H+.119,'Black')
  for z in np.linspace(.032,.107,12):q.pipe('Perforated edge',p(-.299,-.111,z),p(.299,-.111,z),.0016,.0016,'Grille',6)
  for u in (-.304,.29):q.pipe('Front pin',p(u,-.114,.035),p(u,-.111,.035),.003,.003,'Rivet',8)
  q.tube('Tail',[p(.293+i*.013,.101+.117*sin(i*.057),.06*math.exp(-.14*i)+.0047)for i in range(46)],.0037,'Cord',9)
 q.draw()
def lightplot(s,record):
 changed=Counter();lights=[]
 for o in s.objects:
  if o.type!='LIGHT':continue
  t=o.data
  if o.name.startswith('LX |'):
   t.energy*=.0028 if o.location.z>7 else .019
   changed['stage']+=1
  elif o.name.startswith('Finder / Reflected house'):
   t.energy*=.201;changed['house']+=1
  elif o.name.startswith('Finder / Circle -1 2'):
   t.energy*=.48;changed['upper']+=1
  elif o.name.startswith('Spill / Splay'):
   t.energy*=.173;changed['spill']+=1
 for m in ('weDance','rigBlack','rigWing','rigVelour','Theatre 16 • paint • bt16Shell'):
  if m not in bpy.data.materials:continue
  k=bpy.data.materials[m]
  fac={'weDance':(.817,.894,.914),'Theatre 16 • paint • bt16Shell':(1.638,1.981,2.19)}.get(m,(.612,.631,.656))
  tint(k,fac)
  changed['materials']+=1
 def wash(k,p,q,w,u,v,col):
  l=light(s,'Panel / '+k,p,q,w,u,v,col)
  lights.append(l.name);return l
 wash('Cool drop',(CX,77.098,5.48),(CX,76.12,H),7.53,6.384,.635,(.15,.19,1.))
 wash('Stand by',(CX,73.782,8.879),(CX-.32,76.17,3.784),20.77,3.119,1.425,(1.,.879,.711))
 wash('Wing edge',(-8.131,72.4,6.237),(-7.842,74.151,H),51.52,.657,2.614,(.978,.968,1.))
 wash('Floor bounce',(1.916,74.132,6.722),(1.684,73.595,2.174),12.21,2.116,.831,(.962,.891,.852))
 wash('Back row',(3.252,62.551,12.254),(4.715,61.711,9.332),144.932,1.34,1.561,(1.,.933,.861))
 wash('Front left',(-7.518,68.769,10.631),(-8.221,70.303,7.329),196.43,.791,2.169,(.948,.98,1.))
 from silk17 import lens
 for key,position,target,watts,angle,cone in [
   ('Standby floor',(-5.741,74.163,7.411),(-6.12,76.283,H),96.93,45,.732),
   ('Warm deck',(-6.833,72.332,7.952),(-7.135,74.42,H),148.36,43,.809),
   ('Fly light',(-8.619,70.282,10.619),(-9.892,72.164,8.62),104.833,45,.623),
   ('Return light',(-7.926,68.764,10.218),(-10.172,71.302,8.153),37.14,68,.903)]:
  spot=lens(s,s.collection,'Panel / '+key,position,target,watts,angle,cone,(.914,.974,1.),.051)
  lights.append(spot.name)
 wash('Shells',(4.011,60.49,11.241),(4.265,61.198,9.662),32.46,2.113,.816,(.954,.973,1.))
 wash('House left door',(-8.909,69.713,5.48),(-10.944,68.673,2.72),28.631,.468,1.434,(1.,.931,.871))
 for key in ['Alder','Bole','Cedar','Fruit','Grain','Veneer','Oak']:
  name='Theatre 16 • wood • bt16'+key
  if name in bpy.data.materials:tint(bpy.data.materials[name],(.661,.834,1.26))
 return dict(changed=dict(changed),fixtures=lights)
def audit(s,report):
 from mathutils.bvhtree import BVHTree
 # The two seats and three-legged table rest on stage, independent of
 # how many of the legs can be seen from the circle. All points in metres.
 v=[];f=[]
 for o in (s.objects['First lift • apron • weDance'],s.objects['Stage floor • weDance']):
  off=len(v);v.extend(world(o).tolist())
  f.extend([[idx+off for idx in p.vertices]for p in o.data.polygons if p.normal.z>.99])
 floor=BVHTree.FromPolygons(v,f);d=[]
 for detail in report['chairs']:
  for point in detail['feet']:
   hit,_,a,w=floor.ray_cast(Vector(point)+Vector((0.,0.,.076)),Vector((0.,0.,-1.)),.14)
   assert hit is not None,(point,detail['mark'])
   d.append(abs(hit.z-point[2]))
 assert len(d)==11 and max(d)<.000084
 boards=world(s.objects['M / Flown aperture'])
 errors=np.abs(np.ptp(boards,axis=0)-[report['screen']['width_m'],.004,report['screen']['height_m']])
 assert max(errors)<.00002
 return dict(feet=len(d),max_mm=round(max(d)*1000,4),screen_mm=np.round(errors*1000,5).tolist())

def roof(col,m):
 # Cap the house above the acoustic panels and front-of-house walkways.
 # The depth of the roof assembly is inferred. Leave the stage grid
 # behind the proscenium independent and above the house ceiling.
 q=Deck(col,m,'06   /   Unlit roof behind the rafts')
 x0=CX-11.057;x1=CX+11.057
 q.slab('Coated roof liner',x0,x1,56.99,75.677,14.565,14.749,'Mask')
 for t in np.linspace(57.054,75.355,10):
  q.slab('Beam ledger',x0,x1,t-.056,t+.056,14.415,14.566,'Black')
  q.slab('Under flange',x0,x1,t-.094,t+.094,14.401,14.418,'Grille')
 for x in np.linspace(x0,x1,21):
  q.slab('Folded ceiling joint',x-.019,x+.019,57.103,75.463,14.547,14.566,'Stem')
 # Block light leaks at the junction with the taller fly tower.
 q.slab('Head of proscenium',x0,x1,75.429,75.584,14.538,15.301,'Mask')
 return q.draw()
def rays(s):
 # Verify opaque cover beyond the suspended rafts, including a dense
 # sample near the top of the view looking up from the platform.
 sc=next(sc for sc in bpy.data.scenes if sc['Study index']==3305)
 c=sc.camera;dg=bpy.context.evaluated_depsgraph_get()
 ratio=sc.render.resolution_y/sc.render.resolution_x
 top=[];missing=[]
 for y in np.linspace(.004,.179,6):
  for x in np.linspace(.009,.991,29):
   d=Vector((x-.5+c.data.shift_x,(.5-y)*ratio+c.data.shift_y,-c.data.lens/36.))
   # This camera belongs to a different scene, with no parent or constraints.
   # Its world matrix isn't evaluated by the active depsgraph when reopened.
   assert c.parent is None and not c.constraints and not c.animation_data
   v=c.matrix_basis.to_3x3()@d;origin=c.matrix_basis.translation
   assert (origin-Vector((-1.829,75.998,4.442))).length<.00001
   ok,p,n,i,w,m=s.ray_cast(dg,origin,v,distance=55.)
   if ok:top.append((p-origin).length)
   else:missing.append((round(float(x),4),round(float(y),4),tuple(round(t,3)for t in v)))
 assert not missing,(len(missing),missing[:6])
 return dict(tests=len(top),covered=len(top),furthest_m=round(max(top),4))
