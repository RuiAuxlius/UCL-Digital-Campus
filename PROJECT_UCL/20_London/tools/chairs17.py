"""Refit the auditorium seating using the venue's illustrated seat guide.

The measured block division, labels and row arcs of Horseshoe are retained.
The 520 and 550 mm nominal seat classes are interpreted as a proportional
difference across the clear shell while preserving the fitted bank and
its shared fixed armrests. They are not a new survey of aisle widths.
"""
import math,json
from math import pi,tau,sin,cos
from collections import Counter
from pathlib import Path
import bpy,bmesh
import numpy as np
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from refit16 import world,write,groups
from forumjoinery16 import Run,collection
import seating16 as venue
D=Path(__file__).resolve().parents[1]
C=D/'tests/HouseReview17'
PAPER='https://www.bloomsburytheatre.com/sites/default/files/2026-05/Our%20Seats.pdf#page=2'
def spec(k):return json.loads((C/(k+'.json')).read_text())
def nominal(row,n):
 return 550 if {'A':(2<=n<=13 or 16<=n<=28),'B':(1<=n<=9 or 22<=n<=26),
                 'C':(1<=n<=14 or 15<=n<=24),'D':(1<=n<=24),'E':(10<=n<=13)
                 }[row] else 520
def stall_nominal(row,n):
 return 550 if {'C':3<=n<=28,'E':n in (1,2,30),'F':n<=6 or n>=26,
                'G':True,'H':True,'I':n in (1,2,31),'J':n<=3 or n>=29,
                'K':11<=n<=22,'L':12<=n<=18}.get(row,False) else 520
def section(o):
 return next(c.name.rsplit('   •   ',1)[1]for c in o.users_collection if '04   'in c.name)
def seats(s):
 a=sorted((o for o in s.objects if o.get('Seat index')is not None),key=lambda o:o['Seat index'])
 assert len(a)==497 and [o['Seat index']for o in a]==list(range(497))
 return a
def clone(source,parent,tag):
 ob=source.copy();ob.data=source.data.copy();parent.objects.link(ob)
 ob.name=tag+' • '+source.name.split(' • ')[0]
 ob.data.name=ob.name
 return ob
def punch(o,tag):
 # Remove the fixed cantilever upright, its floor shoe and the two bolt
 # heads. Keep the tip-up pivot clear of the rotating annular foot.
 w=world(o)
 sets=groups(o)
 kill=[]
 for ids in sets:
  a=w[ids]
  if a[:,2].min()<.063:kill.extend(ids)
 if kill:
  bm=bmesh.new();bm.from_mesh(o.data)
  bm.verts.ensure_lookup_table()
  bmesh.ops.delete(bm,geom=[bm.verts[i]for i in kill],context='VERTS')
  bm.to_mesh(o.data);bm.free()
  o.data.update()
  assert not o.data.validate() and len(o.data.vertices),tag
 return len(kill)
def trim(src,c,m,k,nom,higher,slip,backrow=False):
 # Spread only the stitched back and the pan. All the pressings at
 # the hinge retain their relative height. Raise the upholstered crest,
 # back shell, number and welt together. Shorten the armrest surface.
 tag=f'Ch {k:02d}'
 for item in src.objects:
  ob=clone(item,c,tag)
  if slip and item.name.startswith(('Back fixing','Shell button')):punch(ob,tag)
  p=world(ob)
  if item.name.startswith(('Arm mount','Velvet armpad')):
   p[:,1]=-.03+(p[:,1]+.021)*(.24/.322)
  if item.name.startswith(('Lacquered back','Velvet back')):
   # The folded pan in the seat guide shows only a narrow black slot
   # under the padded arm. Give its upper corners a smaller radius
   # at the centre than at the cheeks, preserving the hinge line.
   cut=(p[:,1]<.068)&(p[:,2]<.63)
   up=np.clip((p[:,2]-.24)/.338,0.,1.)
   pan=not('open'in src.name)
   if pan:
    p[cut,0]*=1.076
    p[cut,2]+=.0194*up[cut]**1.19
    p[cut,1]+=.0298*up[cut]
   elif item.name.startswith('Velvet back'):
    # Keep the open insert at C8 still compatible with the ticket.
    p[cut,0]*=1.007
   if item.name.startswith('Velvet back'):
    width=p[:,0]/.247
    s=np.clip((p[:,2]-.472)/.234,0.,1.)
    p[:,1]-=.0126*s*width**2
  if (higher or backrow)and item.name.startswith(('Velvet back','Top welt','Lacquered back','Rubbed top return')):
   # Projecting curl of the top, bow across the width and a wider
   # flare under the piping. Preserve the common hinge at z=.4.
   if backrow:
    # The black outside wrap stops at the hinge. A rounded velvet
    # return can be seen below it on the back of seat E in the guide.
    lower=(p[:,2]<.49)&(p[:,1]>.088)
    if item.name.startswith('Lacquered back'):
     x=np.clip(abs(p[:,0])/.22,0,1)
     p[lower,2]=.368+.594*(p[lower,2]-.24)+.044*x[lower]**3
     p[lower,1]+=.019
    elif item.name.startswith('Velvet back'):
     p[lower,2]-=.089
     p[lower,1]+=.008
   h=np.clip((p[:,2]-.433)/.459,0.,1.)
   reveal=(p[:,1]>.069)
   x=p[:,0]/.23
   p[reveal,1]+=(.036*h**1.25-(.018*h+.006)*x*x)[reveal]
   p[reveal,0]*=(1.+.067*h**.393)[reveal]
   p[reveal,2]+=(.007*h*(x**2-.4))[reveal]
  if higher:
   u=np.clip((p[:,2]-.648)/.191,0,1)
   p[:,2]+=.1*u*(1.047-.047*u)
  if nom==520 and item.name.startswith(('Velvet back','Top welt','Lacquered back','Rubbed top return')):p[:,0]*=.94545454
  if item.name.startswith('Shell button'):
   cut=(p[:,1]<-.046)&(p[:,2]>.166)
   up=np.clip((p[:,2]-.24)/.338,0.,1.)
   p[cut,0]*=1.076*(.94545454 if nom==520 else 1.)
   p[cut,2]+=.0194*up[cut]**1.19
   p[cut,1]+=.0298*up[cut]
  write(ob,p)
  if slip and item.name.startswith(('Arm mount','Velvet armpad')):
   mirror=clone(ob,c,tag+' L')
   p=world(mirror);p[:,0]*=-1
   write(mirror,p)
   bm=bmesh.new();bm.from_mesh(mirror.data)
   bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
   bm.to_mesh(mirror.data);bm.free()
 c['Seat class']=nom;c['Headrest']='600'if higher else'500'
 c['Seat guide']=PAPER;c['Revolving base']=slip
 if higher or backrow:
  # Two exposed retaining buttons and their pressed fibre washers.
  r=Run(c,m,tag+'   /   Shell fixings')
  f=.94545454 if nom==520 else 1.
  for sg in (-1,1):
   for z,u,v in ([(.427,.142,.167),(.511,.163,.174)] if backrow else [(.314,.139,.143),(.441,.169,.16)]):
    x=f*sg*u
    r.pipe('Fibre',(x,v-.015,z),(x,v+.003,z),.0116,.0108,'Rim',12)
    r.pipe('Button',(x,v+.002,z),(x,v+.006,z),.0074,.0053,'Tin',12)
  r.draw()
 if not slip:return
 # A base that can actually rotate. Four bolts set at 90 degrees and two
 # coaxial bearing rings. The original pan catches the upper yoke.
 r=Run(c,m,tag+'   /   Turntable')
 for title,z,Z,rad,finish in [
  ('Socket foot',0.,.012,.132,'Rack'),('Turntable',.012,.023,.118,'Lacquer'),
  ('Sleeve',.023,.139,.072,'Rack'),('Flanged bearing',.136,.159,.086,'Shell'),
  ('Collar',.141,.146,.087,'Tin'),('Steel pivot',.159,.167,.068,'Nickel')]:
  r.cyl((title,.0012),0,.043,z,Z,rad,finish,48)
 for j in range(4):
  x=.099*cos(pi*.25+pi*.5*j);y=.043+.099*sin(pi*.25+pi*.5*j)
  r.cyl('Socket bolt',x,y,.021,.027,.009,'Tin',6)
 r.slab(('Yoke',.004),-.266,.266,-.003,.087,.154,.182,'Lacquer')
 for sg in (-1,1):
  a,b=sorted((sg*.244,sg*.270));u=.258*sg
  r.slab(('Arm frame',.002),a,b,-.014,.101,.162,.558,'Rack')
  r.outline(('Cheek',.003),a-.002,b+.002,[(-.121,.186),(-.129,.355),(-.147,.518),(-.142,.565),
    (.112,.565),(.115,.486),(.098,.185)],'Shell')
  for y,z in [(.081,.219),(-.094,.219),(.081,.521),(-.102,.521)]:
   r.pipe('Retainer',(u,y,z),(u+.019*sg,y,z),.005,.005,'Tin',10)
 r.draw()
def prototypes(m):
 use={}
 def get(standard,nom=550,higher=False,slip=False,backrow=False):
  key=(standard.name,nom,higher,slip,backrow)
  if key in use:return use[key]
  k=len(use)+1
  label='Rotating'if slip else 'Tall'if higher else 'Regular'
  c=bpy.data.collections.new(f'Chair   /   {label}   {nom}   {k:02d}')
  trim(standard,c,m,k,nom,higher,slip,backrow);use[key]=c
  return c
 return use,get
def layout():
 # Four stations on each stepped return from the plan. The upper
 # slips retain their depth, with 0.692 m centres for the two arms.
 ps=spec('Pivots')
 result={}
 for side in (-1,1):
  data=ps['negative_x'if side<0 else 'positive_x']['seats']
  result[side,'CS']=[(*venue.at(*item['xyz_local_m'][:2]),item['xyz_local_m'][2],item['angle_rad'])for item in data]
  result[side,'GS']=[(*venue.at(side*(9.058+.088*cos((i-3.5)*.302)),-9.163-.692*i),venue.E,pi+side*(1.227+.042*cos(i*.593)))for i in range(8)]
 return result
def sockets(c):
 # A fixed steel pedestal can be instanced separately from each upper
 # seat. The latter carries a plaque and turns with a Z-only control.
 f=bpy.data.collections.new(c.name+'   /   Fixed')
 for o in list(c.all_objects):
  if o.type!='MESH':continue
  p=world(o)
  if p[:,2].max()<.1591:
   f.objects.link(o)
   for parent in list(o.users_collection):
    if parent!=f:parent.objects.unlink(o)
 assert len(f.objects)==6,[(v.name)for v in f.objects]
 return f
def collar(col,ob,base,matrix):
 label=ob['Slip']+('   N'if ob['Arm position']<0 else'   S')+str(ob['Slip number'])
 f=bpy.data.objects.new('Foot   /   '+label,None)
 f.instance_type='COLLECTION';f.instance_collection=base
 f.empty_display_size=.052;f.matrix_world=matrix;col.objects.link(f)
 z=bpy.data.objects.new('Pivot   /   '+label,None)
 col.objects.link(z);z.empty_display_type='CIRCLE';z.empty_display_size=.204
 z.parent=f;z.location=(0,.043,.159);z.rotation_mode='XYZ'
 z.lock_location=(True,)*3;z.lock_scale=(True,)*3;z.lock_rotation=(True,True,False)
 z['Angle range']='-4° … +4°';z['Seat number']=label
 lock=z.constraints.new('LIMIT_ROTATION');lock.owner_space='LOCAL'
 lock.use_limit_z=True;lock.min_z=-math.radians(4.);lock.max_z=math.radians(4.)
 ob.parent=z;ob.matrix_basis=Matrix.Translation((0,-.043,-.159))
 ob['Turn control']=z.name
def plaque(col,ob,verts,indices,chair):
 # Keep the actual lettering, previously a single material batch.
 # Rebase each sign on its own chair for small movements.
 h=chair.matrix_world.inverted()
 ids={k:j for j,k in enumerate(indices)}
 source=ob.data
 fs=[f for f in source.polygons if f.vertices[0]in ids]
 m=bpy.data.meshes.new('Tag   /   '+chair.parent['Seat number'])
 v=verts[indices];x=np.array(h)
 m.from_pydata(v@x[:3,:3].T+x[:3,3],[],[tuple(ids[t]for t in f.vertices)for f in fs])
 for mat in source.materials:m.materials.append(mat)
 for a,b in zip(m.polygons,fs):a.material_index=b.material_index;a.use_smooth=b.use_smooth
 m.update();assert not m.validate()and len(m.polygons)
 obj=bpy.data.objects.new(m.name,m)
 obj['Follows pivot']=True
 obj.parent=chair;col.objects.link(obj)

def place(s,c,m):
 foot={}
 use,get=prototypes(m);order=seats(s)
 stats=Counter()
 # The aisle seat tag positions move with the tall return, while
 # the aisle letter on the end cheeks stays down at armrest level.
 for row in 'ABCDE':
  col=bpy.data.collections['H   /   04   Circle   •   '+row]
  a=[o for o in col.objects if o.get('Seat index')is not None]
  high=row!='E'
  a.sort(key=lambda t:t.location.x)
  assert len(a)==2*venue.CIRCLE[ord(row)-65]
  for i,ob in enumerate(a,1):
   n=nominal(row,i)
   ob.instance_collection=get(ob.instance_collection,n,high,backrow=not high)
   ob['Circle row']=row;ob['Place']=i;ob['Seat class']=n
   stats['tall'if high else 'regular']+=1
   stats[str(n)]+=1
  if high or row=='E':
   h=venue.deck(ord(row)-65)
   for o in col.objects:
    if o.type!='MESH':continue
    w=world(o);top=w[:,2]>h+.723
    if top.any():
     if high:w[top,2]+=.100
     for g in groups(o):
      if not top[g].all():continue
      v=w[g];p=v.mean(0);closest=min(a,key=lambda ob:(np.linalg.norm(p[:2]-np.array(ob.location[:2]))))
      ax=np.array(closest.matrix_world)[:2,1]
      w[g,:2]+=.035*ax
     write(o,w);stats['numbers and shields']+=1
 # Shared arm pads at the opposite aisle end were components of a
 # separate master. They must finish at the same length at either end.
 seen=set()
 for o in list(s.objects):
  if o.type!='EMPTY' or not o.instance_collection or 'BT16 aisle arm'not in o.instance_collection.name:continue
  arm=o.instance_collection
  if arm.name in seen:continue
  seen.add(arm.name)
  for b in arm.objects:
   if b.name.startswith(('Arm mount','Velvet armpad')):
    p=world(b);p[:,1]=-.03+(p[:,1]+.021)*(.24/.322);write(b,p)
 # The circular galleries and stalls use different seat classes.
 # Preserve the numbering order around the two halves of rows M and N.
 for row in 'CDEFGHIJKLMN':
  col=bpy.data.collections['H   /   04   Stalls   •   '+row]
  a=sorted((o for o in col.objects if o.get('Seat index')is not None),key=lambda v:v['Seat index'])
  for i,ob in enumerate(a,1):
   n=stall_nominal(row,i)
   ob.instance_collection=get(ob.instance_collection,n)
   ob['Stalls row']=row;ob['Place']=i;ob['Seat class']=n
   if i==1 and row in 'FGH':ob['Right arm']='Removable, shown in place'
   stats['stalls '+str(n)]+=1
 assert stats['stalls 550']==131 and stats['stalls 520']==210,stats
 # Slip letter plates and digits are drawn once per side in Horseshoe.
 # Transform the individual number geometry with the movable seats.
 plan=layout()
 for k,name in [('CS','Lower slips'),('GS','Upper slips')]:
  col=bpy.data.collections['H   /   04   '+name+'   •   '+k]
  moves=[];refs=[];bases=[];pivots=[]
  for side in (-1,1):
   a=[o for o in col.objects if o.get('Seat index')is not None and not o.get('Slip')and (o.location.x-venue.CX)*side>0]
   a.sort(key=lambda o:o.location.y,reverse=k=='GS')
   for i,(o,(x,y,z,r))in enumerate(zip(a,plan[side,k],strict=True)):
    old=o.matrix_world.copy();refs.append(np.array(o.location[:]))
    bases.append(float(old.translation.z))
    mat=Matrix.Rotation(r,4,'Z');mat.translation=Vector((x,y,z))
    o.matrix_world=mat
    o.instance_collection=get(o.instance_collection,550,False,True)
    o['Slip']=k;o['Arm position']=side;o['Slip number']=i+1
    kind=o.instance_collection
    if kind.name not in foot:foot[kind.name]=sockets(kind)
    collar(col,o,foot[kind.name],mat);pivots.append(o)
    moves.append(np.asarray(mat@old.inverted()))
    stats['rotating '+k]+=1
  s.view_layers[0].update()
  for o in list(col.objects):
   if o.get('Seat index')is not None or o.name.startswith(('Foot   /','Pivot   /')):continue
   if o.type=='EMPTY':
    assert 'aisle arm'in o.name
    bpy.data.objects.remove(o,do_unlink=True);continue
   if o.type!='MESH':continue
   w=world(o);keep={};parts=groups(o)
   for ids in parts:
    pt=w[ids];q=pt.mean(0)
    idx=int(np.argmin(np.linalg.norm(np.array(refs)[:,:2]-q[:2],axis=1)))
    if q[2]-bases[idx]<.704:
     continue
    M=moves[idx];w[ids]=pt@M[:3,:3].T+M[:3,3];keep.setdefault(idx,[]).extend(ids)
   for idx,ids in keep.items():
    plaque(col,o,w,ids,pivots[idx])
    stats['slip plaques']+=1
   bpy.data.objects.remove(o,do_unlink=True)
 s.view_layers[0].update()
 assert stats['tall']==106 and stats['regular']==26 and stats['rotating GS']==16 and stats['rotating CS']==8
 print('Theatre seating',stats,'new prototypes',len(use),flush=True)
 return dict(stats,prototypes=len(use),guide=PAPER)

def audit(s):
 # Intersect the actual carpet faces with the centre and two shoe
 # points per fixed seat. Test the four quadrants of the revolving foot.
 v=[];p=[];n=0
 for o in s.objects:
  if o.type!='MESH':continue
  if not o.get('Slips tread')and not (o.name.startswith('C8 • ')and o.get('Finish')in ('bt16Pepper','bt16Dust')):continue
  a=world(o);delta=len(v)
  v.extend(a.tolist())
  for face in o.data.polygons:
   if face.normal.z>.995:p.append([i+delta for i in face.vertices])
  n+=1
 floor=BVHTree.FromPolygons(v,p)
 totals=Counter();hits=[];bad=[];dims={};counts=Counter()
 rows=seats(s)
 assert sum(bool(q.get('Insert'))for q in rows)==1
 for i,o in enumerate(rows):
  c=o.instance_collection
  assert o.instance_type=='COLLECTION'and np.max(abs(np.array(o.scale)-1))<.00001
  if o.get('Slip'):
   k='revolving'
   assert c['Revolving base']
   stations=[(0.,.043)]+[(.129*cos(j*pi*.5),.043+.129*sin(j*pi*.5))for j in range(4)]
  else:
   stations=[(0.,0.),(.258,-.098),(.258,.151)]
   k=('stalls'if 'Circle row'not in o else 'standard' if o['Circle row']=='E'else 'tall')
  if k!='stalls' or 'Stalls row'in o:
   if c.name not in dims:
    a=np.vstack([world(item)for item in c.all_objects if item.type=='MESH'])
    dims[c.name]=np.round(np.r_[a.min(0),a.max(0)],6).tolist()
   z=dims[c.name][-1]
   assert abs((1.01 if k=='tall'else .91)-z)<.0055,(k,c.name,z)
   if k=='revolving':
    base=o.parent.parent.instance_collection
    z0=min(world(item)[:,2].min()for item in base.all_objects)
    assert abs(z0)<.00001 and o.parent.name==o['Turn control']
    assert len(o.children)>=1 and all(x.get('Follows pivot')for x in o.children)
    assert .148<dims[c.name][2]<.163,dims[c.name]
  for x,y in stations:
   pt=o.matrix_world@Vector((x,y,0))
   p0,_,__,h=floor.ray_cast(pt+Vector((0,0,.593)),Vector((0,0,-1)),1.18)
   gap=9999. if p0 is None else round(1000*(p0.z-pt.z),4)
   totals[k]+=1;hits.append(abs(gap))
   if abs(gap)>.28:bad.append([i,k,round(pt.x,3),round(pt.y,3),round(pt.z,3),gap])
  counts[k]+=1
 print('Chairs',counts,'floor',n,'supports',totals,max(hits),len(bad),bad[:12],flush=True)
 assert not bad and len(hits)==1539
 assert counts==dict(stalls=341,tall=106,standard=26,revolving=24)
 return dict(seats=dict(counts),supports=dict(totals),measurements=len(hits),max_mm=max(hits),sizes=dims)

def sweep(s):
 # Trace all the solid components above the turntable, in the seated
 # position and at four small angular offsets. The foot is fixed at
 # (0,.043). Isolate the other chairs, both runs of rail and all walls
 # in these two sectors. Tests use undeformed polygon surfaces.
 from seating16 import CX,CY
 def pack(rows,cut=False):
  cloud=[];faces=[];titles=[];offset=0
  for ob in rows:
   if ob.type!='MESH'or ob.get('Follows pivot'):continue
   p=world(ob)
   if cut:
    p-=[CX,CY,0.]
    lo=p.min(0);hi=p.max(0)
    if max(-lo[0],hi[0])<6.61 or np.any(hi<[-9.96,-14.82,5.946])or np.any(lo>[9.96,-2.37,10.122]):continue
   g=ob.data;g.calc_loop_triangles()
   tri=np.empty(len(g.loop_triangles)*3,dtype=np.int32)
   g.loop_triangles.foreach_get('vertices',tri);tri=tri.reshape(-1,3)
   v=p[tri]
   if cut:
    lo=v.min(1);hi=v.max(1)
    use=np.logical_and(np.maximum(-lo[:,0],hi[:,0])>6.49,
         ((hi>[-9.811,-14.65,5.967])&(lo<[9.811,-2.27,10.126])).all(1))
   else:use=v[:,:,2].min(1)>.152
   if not use.any():continue
   ids,back=np.unique(tri[use],return_inverse=True)
   cloud.extend(p[ids].tolist());faces.extend((back.reshape(-1,3)+offset).tolist())
   offset+=len(ids);titles.extend([ob.name]*int(use.sum()))
  return np.array(cloud),faces,titles
 room,tri,tag=pack(s.objects,True)
 b=BVHTree.FromPolygons(room,tri,all_triangles=True)
 shapes={};stationary=[];axis=[];labels=[]
 for ob in seats(s):
  if not ob.get('Slip'):continue
  T=ob.matrix_world.copy()
  T.translation-=Vector((CX,CY,0.))
  key=ob.instance_collection
  if key.name not in shapes:shapes[key.name]=pack(key.all_objects)
  pts,faces,names=shapes[key.name]
  def turned(a):
   M=np.array(T@Matrix.Translation((0,.043,0))@Matrix.Rotation(math.radians(a),4,'Z')@Matrix.Translation((0,-.043,0)))
   v=pts@M[:3,:3].T+M[:3,3]
   return BVHTree.FromPolygons(v,faces,all_triangles=True)
  stationary.append(turned(0));labels.append((ob['Slip'],ob['Arm position'],ob['Slip number']))
  axis.append([(deg,turned(deg) if deg else stationary[-1])for deg in (0,-4.,-2.,2.,4.)])
 assert len(axis)==24
 failures=[];tested=0
 for i,items in enumerate(axis):
  for deg,shape in items:
   hit=sorted(set(tag[k]for k,j in b.overlap(shape)))
   for k,other in enumerate(stationary):
    if k!=i and labels[k][:2]==labels[i][:2]and other.overlap(shape):hit.append(str(labels[k]))
   if hit:failures.append([labels[i],deg,hit])
   tested+=1
 print('Pivots',tested,'tests',len(tri),'triangles',len(failures),'overlaps',failures[:4],flush=True)
 assert not failures
 return dict(poses=tested,intersections=failures,triangles=len(tri),angles_deg=[-4,-2,0,2,4],pivots=len(axis))

def rig(s):
 # Check all controller axes at the limits, with the numbers attached.
 # No keyframes, handlers or drivers. Evaluated transforms are restored.
 slips=[o for o in seats(s)if o.get('Slip')]
 transforms=np.array([np.array(o.matrix_world)for o in slips])
 assert len({o.parent.name for o in slips})==24
 zall=[o.parent for o in slips]
 letter=[o for q in slips for o in q.children if o.get('Follows pivot')]
 def tips():return np.array([(o.matrix_world@o.data.vertices[0].co)[:] for o in letter])
 on=tips()
 floor=[Vector(o.parent.parent.location)for o in slips]
 n=0;res=0.
 try:
  for a in (4.,-4.):
   for z in zall:z.rotation_euler[2]=math.radians(a)
   s.view_layers[0].update()
   for i,o in enumerate(slips):
    f=o.parent.parent
    assert (Vector(f.location)-floor[i]).length<.000002
    p=Vector((0,.043,0))
    assert (o.matrix_world@p-f.matrix_world@p).length<.000016
    T=Matrix.Translation((0,.043,0))@Matrix.Rotation(math.radians(a),4,'Z')@Matrix.Translation((0,-.043,0))
    err=np.max(abs(np.array(o.matrix_world)-transforms[i]@np.array(T)))
    assert err<.000023
    n+=1;res=max(res,err)
   run=tips()
   dist=np.linalg.norm(run-on,axis=1)
   assert min(dist)>.007,(min(dist),max(dist))
 finally:
  for z in zall:z.rotation_euler[2]=0.
  s.view_layers[0].update()
 assert np.max(abs(np.array([np.array(o.matrix_world)for o in slips])-transforms))<.000021
 print('Turning',n,len(on),res,flush=True)
 return dict(poses=n,controls=len(zall),labels=len(on),maximum_delta=round(float(res),7))

