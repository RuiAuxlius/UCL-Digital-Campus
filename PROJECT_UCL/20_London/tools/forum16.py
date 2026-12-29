"""Forward survey and solid model of the Student Centre forum.
Derive an independent, packed study. Never reopen the campus file to edit it.
"""
from pathlib import Path
import json,hashlib,math,sys,argparse
from collections import Counter,defaultdict
from math import sin,cos,pi,tau
import numpy as np
import bpy
from mathutils import Matrix,Vector
from forumsection16 import D,read,save,sha
from refit16 import world,groups
from pressure import wait_for_view,snapshot
H=D/'logs/Halls16'
ROOT=D.parent/'17_Exports/London/Workshop'
SUN=H/'Sunroom.json'
SRC=ROOT/'Gordon Street at Noon.blend'
TRIAL=D/'tests/Forum16'
FLAT=TRIAL/'CollectionStudy.json'
def load_one(path=SRC):
 wait_for_view()
 assert sha(path)==read(SUN)['sha256']
 from finder16 import open_scene
 open_scene(path)
 bpy.context.preferences.filepaths.save_version=0
 s=next(q for q in bpy.data.scenes if q.name.startswith('2902 '))
 s.use_fake_user=True;bpy.context.window.scene=s
 for q in list(bpy.data.scenes):
  if q!=s:bpy.data.scenes.remove(q)
 bpy.data.orphans_purge(do_recursive=True)
 s.view_layers[0].update()
 print('Student Centre',len(s.objects),'objects',snapshot(),flush=True)
 return s
def key(o):return o.users_collection[0].name if o.users_collection else ''
def bounds(o):
 w=np.array(o.matrix_world);v=np.asarray(o.bound_box)@w[:3,:3].T+w[:3,3]
 if o.type=='EMPTY' or not len(v):v=w[:3,3][None]
 return v.min(0),v.max(0)
def cube(a):return np.round(np.asarray(a,dtype=float),4).tolist()
def survey(s):
 results={}
 for o in s.objects:
  if o.type not in ('MESH','CURVE','EMPTY','ARMATURE','FONT'):continue
  a,b=bounds(o);t=key(o)
  if (a[0]>39.14 or a[1]>74.6 or a[2]>4.48 or b[0]<30.68 or b[1]<64.256 or b[2]<.08)and 'oak reading'not in t and 'stone and'not in t:continue
  results[o.name]=[t,o.type,cube(a),cube(b),o.hide_render,o.parent.name if o.parent else None,
    [q.material.name if q.material else ''for q in getattr(o,'material_slots',[])],o.instance_collection.name if o.instance_collection else None,
    [c.name for c in o.users_collection],bool(o.animation_data),list(o.keys())]
 counts=Counter(row[0]for row in results.values())
 save(FLAT,dict(model=sha(SRC),counts=counts,objects=results))
 print('Found',len(results),len(counts),snapshot(),flush=True)

def batches(ob):
 v=world(ob)
 for ids in groups(ob):
  f=v[ids,:];a=f.min(0);b=f.max(0)
  yield ids,a,b,(a+b)/2
def slice_survey(s):
 dg=bpy.context.evaluated_depsgraph_get()
 pieces={};origins={};troupe={};lights={};legend={}
 for o in s.objects:
  k=key(o);t=o.type
  if t=='LIGHT':
   lights[o.name]=[cube(np.asarray(o.matrix_world.translation)),round(float(o.data.energy),3)]
   continue
  if t not in ('MESH','EMPTY','ARMATURE'):continue
  n=o.name;a,b=bounds(o)
  if t=='MESH'and o.material_slots:
   slot=o.material_slots[0].material
   if slot:legend[n.split(' • ')[-1].split('.')[0]]=slot.name
  if b[1]<58 or a[1]>84 or b[0]<29.4 or a[0]>46.8 or a[2]>10.6 or b[2]<.01:continue
  if t=='EMPTY':
   origins[n]=[k,cube(a),cube(np.asarray(o.rotation_euler)),bool(o.hide_render)]
   continue
  if t=='ARMATURE'and 'Student Centre'in n:
   bank=[]
   for child in o.children:
    if child.type=='MESH':
     pts=world(child.evaluated_get(dg))
     def peak(x):return cube(pts[x].mean(0))if x.any()else None
     bank.append([child.name,cube(pts.min(0)),cube(pts.max(0)),peak(pts[:,2]<pts[:,2].min()+.02)])
   troupe[n]=[cube(np.asarray(o.matrix_world.translation)),cube(np.asarray(o.scale)),bool(o.animation_data),len(o.constraints),bank]
   continue
  if t!='MESH' or 'London life' in k or o.hide_render:continue
  if ('pier' not in n.lower()and
       not any(u in k for u in ['concrete','railing','Stock brick reveals','Exposed frame','Gallery and stair','Exposed soffits','Fair-faced frame','Linen pendant','Gordon entrance','Edge fascia','Contemplation and commons','Descending shadows','Handrails, nosings'])and 'pendant'not in n.lower()):continue
  result=[]
  for ids,lo,hi,(x,y,z)in batches(o):
   if hi[0]<29.3 or lo[0]>43 or hi[1]<63 or lo[1]>82.6 or hi[2]<.12 or lo[2]>10.6:continue
   if len(result)<20 or n.startswith(('Blade','Fair faced','Slab','Tie ')):result.append([cube(lo),cube(hi)])
  if result:pieces[n]=[k,result]
 save(TRIAL/'Bands.json',dict(materials=legend,islands=pieces,rig=troupe,lights=lights,empties=origins))
 print(len(pieces),len(lights),len(origins),len(troupe),snapshot())


from refit16 import write
from forumsection16 import F as SECTION
from forumplan16 import F as PLAN
import forumjoinery16 as work
import time
LENS=H/'MezzanineLens.json';OUT=ROOT/'Mezzanine.blend'
REPORT=H/'Mezzanine.json';PUBLIC=D/'proofs/Halls/Mezzanine'
def material_keys(s):
 found={}
 for o in s.objects:
  if o.type!='MESH'or not o.material_slots:continue
  m=o.material_slots[0].material
  if m is None:continue
  k=o.name.split(' • ')[-1].split('.')[0]
  if k.startswith(('fc','sc16','clearPane'))and (k not in found or o.name.startswith('Laminated glass')):
   found[k]=m
 return found
def ready():
 doc=read(LENS)
 assert doc['diagram']==sha(SECTION)and doc['plan']==sha(PLAN)
 assert doc['solver']==sha(Path(__file__).with_name('forumfit16.py'))
 return doc
def move(o,d):
 h=o.matrix_world.copy();h.translation+=Vector(d);o.matrix_world=h
def erase(o,mask):
 import bmesh
 assert o.data.users==1 and not o.data.shape_keys,o.name
 bm=bmesh.new()
 bm.from_mesh(o.data);bm.verts.ensure_lookup_table()
 drop=[bm.verts[int(i)]for i in np.flatnonzero(mask)]
 bmesh.ops.delete(bm,geom=drop,context='VERTS')
 bm.to_mesh(o.data);bm.free();o.data.update()
 return len(drop)
def prop_delta(doc,back):
 k=5 if back else 0
 row=doc['levels'][k]
 return np.array([.736 if back else .648,row[0]-(67.6729 if back else 74.1),
      row[1]-(2.57417 if back else .5508333)])
def clear(s,doc):
 obsolete={'Six oak reading terraces','Stair stone and inset edges','Paired timber handrails',
           'Side returns, cast joints and recessed light','Paired bent rails and bronze sockets',
           'Return above the recessed bench'}
 def off(x,z):
  return (.921*(x-35.8549)+35.8549+.057-x,0.,-.424 if z<6.1 else 0.)
 removed=Counter();updated=Counter()
 disused=[]
 def is_pier(X,Y):
  return (abs(X-31.678)<.26)&((abs(Y-74.528)<.31)|(abs(Y-64.698)<.31))
 for ob in list(s.objects):
  k=key(ob);n=ob.name
  if k in obsolete or (k=='Honed limestone' and not n.startswith('Cross joint'))or n.startswith('Half-landing •')or n.startswith('Student 16 | Stair rail'):
   removed[k]+=1;disused.append(ob);continue
  if ob.type in ('EMPTY','LIGHT'):
   u,v,h=ob.matrix_world.translation
   if (k in ('Social study and entrance','Counter vents and equipment')and 31<u<35 and (65.8<v<68.7 or 73.3<v<74.11)and min(abs(h-.554),abs(h-2.577))<.006):
    move(ob,prop_delta(doc,v<70.));updated['equipment']+=1
   elif abs(v-74.514)<.019 and 34<u<39.1 and 4.91<h<5.6 and (k=='Linen pendant lights'or ob.type=='LIGHT'):
    move(ob,off(u,h));updated['pendant or practical']+=1
   elif abs(v-64.014)<.017 and 33<u<42 and 9.4<h<10.81 and (k=='Linen pendant lights'or ob.type=='LIGHT'):
    # Pull up the roof pendants one slab to clear the opening.
    move(ob,(0,0,.706));updated['gallery lamps']+=1
   elif 77.25<v<79.5 and 39.5<u<40.9 and .028<h<2.8 and (k=='Social study and entrance'or n.startswith('Student Centre | pendant')):
    move(ob,(1.74,0,0));updated['western booth']+=1
   continue
  if ob.type!='MESH':continue
  if k in ('Honed limestone','Running bond and hand-finished margins'):
   w=world(ob);x,y,z=w.T
   mask=(y>65.101)&(y<74.17)&(x>31.303)&(x<38.376)&(z>.063)
   if not np.any(mask):continue
   # Keep each original bedding strip intact when it crosses a threshold.
   cut=np.zeros(len(w),bool)
   for ids in groups(ob):
    if mask[ids].any():
     xyz=w[ids].mean(0)
     if .069<xyz[2]<3.0798 or 65.122<xyz[1]<74.157:cut[ids]=True
   if cut.any():updated['old floor pieces']+=erase(ob,cut)
  elif k in ('Fair-faced frame','Exposed frame','Handrails, nosings, soffits and integrated lighting')and n.startswith(('Blade column face','Fair faced pier','Skirting shadow','Tie hole','Cement plug','Tie mark','Plug •','Construction line')):
   w=world(ob);mask=is_pier(*w.T[:2]);z=w[:,2]
   if not np.any(mask&(z<6.61)):continue
   drop=np.zeros(len(w),bool);moved=False
   for ids in groups(ob):
    if mask[ids].all()and z[ids].min()<6.615:
     if z[ids].max()>6.653:
      z[ids]=np.maximum(z[ids],6.611);moved=True;updated['columns shortened']+=1
     else:drop[ids]=True
   if moved:write(ob,w)
   if drop.any():updated['unseated ties']+=erase(ob,drop)
  elif k=='Linen pendant lights':
   w=world(ob);old=w.copy();x,y,z=w.T
   for ids in groups(ob):
    centre=w[ids].mean(0);u,v,h=centre
    if abs(v-74.514)<.02 and 34<u<39.05:
     j=round((u-34.5924)/.997)
     x[ids]+=off(34.5924+j*.997,h)[0]
     z[ids]-=.424*(z[ids]<6.096)
    elif abs(v-64.014)<.02 and 33<u<42 and 9<h<10.871:
     z[ids]+=.706*(z[ids]<10.735)
   if not np.array_equal(old,w):write(ob,w);updated['cables']+=1
  elif k=='Social study and entrance' and n.startswith(('Cable •','Vacuum flask •','Knurled lid •')):
   w=world(ob);old=w.copy()
   for ids in groups(ob):
    u,v,h=w[ids].mean(0)
    if 31<u<35 and (65.7<v<68.5 or 73<v<74.21) and .49<h<2.95:
     w[ids]+=prop_delta(doc,v<70.);updated['flasks']+=1
    if 39.4<u<40.88 and 77.66<v<79.18 and h>1.8:
     w[ids,0]+=1.74;updated['booth hangers']+=1
   if not np.array_equal(old,w):write(ob,w)
 for ob in disused:bpy.data.objects.remove(ob,do_unlink=True)
 s.view_layers[0].update()
 print('Clear',dict(removed),dict(updated),snapshot(),flush=True)
 assert updated['equipment']==8 and updated['pendant or practical']==10 and updated['columns shortened']>=2,updated
 return dict(removed=dict(removed),adjusted=dict(updated))

def cast(s,doc):
 # Preserve all clothing weights and animations. Root deltas move the
 # complete figure. Uniform scaling maps the shoe and back of the lap
 # onto the two surfaces without compressing the body in one axis.
 shift=[];dg=bpy.context.evaluated_depsgraph_get();rise=doc['shape']['rise']*3
 for i,x,j in [(29,32.557,2),(30,33.323,2),(31,34.427,4),(32,33.807,7),(34,None,None)]:
  rig=s.objects['Rest %d • Student Centre'%i];a=np.array(rig.matrix_world.translation)
  child=next(o for o in rig.children if o.type=='MESH');v=world(child.evaluated_get(dg))
  if j is None:
   rig.delta_location.x+=1.74;continue
  rig.delta_rotation_euler.z+={29:-.17,30:.28,31:.31,32:.168}[i]
  y,z=doc['levels'][j]
  rear=v[v[:,1]<a[1]-.089]
  assert len(rear)>25
  foot=v[:,2].min();contact=rear[:,2].min()
  # Ignore the edge of a coat that drapes at the side of the bench.
  raw=contact-a[2]
  contact=max(a[2]-.0045,min(contact,a[2]+.0105))
  size=rise/(contact-foot)
  assert .926<size<1.03,(child.name,raw,size)
  ideal=np.array([x,y+(.057 if i==31 else .037),z+(a[2]-contact)*size+.00068])
  assert rig.parent is None and not rig.constraints
  rig.delta_location+=Vector(ideal-a);rig.delta_scale*=size
  shift.append(dict(name=rig.name,mesh=child.name,level=j+1,size=round(float(size),6),target=cube(ideal),before=cube(a),hem=round(float(raw),6)))
 s.view_layers[0].update()
 print('Reseated',[(p['level'],p['size'],p['hem'])for p in shift],flush=True)
 return shift

def contacts(s,doc,people):
 s.view_layers[0].update()
 dg=bpy.context.evaluated_depsgraph_get()
 results=[]
 for p in people:
  ob=s.objects[p['mesh']]
  t=np.array(ob.parent.matrix_world.translation);v=world(ob.evaluated_get(dg))
  y,z=doc['levels'][p['level']-1];rear=v[v[:,1]<y-.042]
  heel=v[np.argmin(v[:,2])]
  gap=heel[2]-(z-3*doc['shape']['rise'])
  low=rear[:,2].min()-z
  results.append(dict(number=p['level'],foot_mm=round(1.e3*gap,3),seat_mm=round(1.e3*low,3),path=cube(t),heel=cube(heel)))
 return results

VIEWS={3001:('The public stair',(3840,2712),None,None,None,None,-.129),
 3002:('Two crossings',(2560,3840),(35.046,69.836,10.034),None,42.245,0.,-.969),
 3003:('Oak and bronze',(2640,3840),(35.311,71.015,2.715),(39.827,70.40,2.715),21.747,.242,-.417),
 3004:('At the end of the bench',(3840,2400),(36.373,75.901,1.149),(33.718,73.372,.942),34.624,.051,-.143),
 3005:('M to G',(3840,2400),(37.106,63.679,4.619),(34.576,75.37,1.743),28.753,-.008,-.256),
 3006:('From Gordon Street',(3840,2160),(33.059,79.178,1.252),(35.717,71.168,1.664),21.056,.122,-.228)}
def make_gate(s,j,doc):
 name,size,eye,facing,focal,offset,ev=VIEWS[j];w,h=size
 import seats16
 if j==3001:
  v=doc['new_lens'];eye=v['eye'];B=v['basis']
  focal=v['focal_px']*36/1076
  u,v=v['centre'];du=(538.-u)/1076;offset=(v-380)/1076
 else:
  B=np.eye(3)if facing is None else seats16.look(eye,facing);du=0.
 label=str(j)+'   /   '+name
 a=bpy.data.cameras.new(label);a.lens=focal;a.sensor_fit='HORIZONTAL';a.sensor_width=36
 a.shift_x=du;a.shift_y=offset;a.clip_start=.012;a.clip_end=1000;a.display_size=.06;a.passepartout_alpha=1.
 o=bpy.data.objects.new('Steps   /   '+label,a);s.collection.objects.link(o)
 hM=Matrix(B).to_4x4();hM.translation=Vector(eye)
 o.rotation_mode='QUATERNION';o.matrix_world=hM
 o['Campaign']=j;o['Print EV']=ev;o['Source']=read(PLAN)['source']
 s.camera=o;s.name=label;s['Study index']=j;s['Plate exposure']=ev;s['Measured gate']=3001 if j==3001 else 0
 s.view_settings.exposure=ev;s.use_fake_user=True
 s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=50
 s.render.filepath='//Renders/Mezzanine/%d.png'%j
 s.render.use_motion_blur=False;s.render.image_settings.file_format='PNG'
 s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='16'
 s.cycles.samples=48;s.cycles.use_denoising=True
 s.cycles.max_bounces=8;s.cycles.diffuse_bounces=5;s.cycles.transparent_max_bounces=18
 s['Source study']=sha(SRC)
 s['Stair measures']=sha(LENS)
 s['Plan and section']='G = 0.045    M = 3.08    9 + 12 steps, working dimensions only'
def health(s,doc,inspect=False):
 import gordon16
 a=doc['shape'];t=a['stations'];r=a['rise'];p=a['going'];g=a['ground']
 dg=bpy.context.evaluated_depsgraph_get()
 hits=Counter();errors=[];fail=[]
 def check(x,y,z,kind,above=.066):
  ok,h,n,_,who,_=s.ray_cast(dg,Vector((x,y,z+above)),Vector((0,0,-1)),distance=above+.18)
  error=1.e3*abs(h.z-z)if ok else 1000.
  if not ok or error>1.51 or n.z<.80:
   fail.append([kind,cube([x,y,z]),round(error,5),who.name if ok else None])
  else:hits[kind]+=1
  errors.append(error)
 for i,y in enumerate(t):
  for x in [a['seat']+.114,a['spine']-.137,a['spine']+.157,a['cheek']-.283,a['cheek']-.037]:
   for d,n in [(.012,'leading'),(.051,'inlay'),(.188,'flag')]:
    check(x,y-d,g+r*(i+1),n)
 for i,(y,z)in enumerate(doc['levels']):
  l=a['guard']if i<3 else a['upper_face']if i<7 else a['benches'][0][0]
  for x in [l+.127,a['seat']-.121]:
   check(x,y+.008,z,'oak')
   check(x,y-.792,z,'tail')
 for i in range(8):
  for x in (a['spine']-.231,a['spine']+.251,a['cheek']-.581):
   check(x,t[8]-.438-i*.283,g+9*r,'landing')
 for i in range(8):
  for y in np.linspace(t[9]+.187,t[9]+1.518,8):
   check(a['upper_face']+.282+i*.379,y,g+9*r,'crossing',2.031)
 rep=dict(count=dict(hits),maximum_mm=round(max(errors),4),rays=len(errors),fail=fail[:10],missed=len(fail))
 print('Tread contacts',rep,flush=True)
 return rep

def make(single=False):
 s=load_one();doc=ready();m=material_keys(s)
 for ob in list(bpy.data.objects):
  if ob.type=='CAMERA':bpy.data.objects.remove(ob,do_unlink=True)
 for a in list(bpy.data.texts):bpy.data.texts.remove(a)
 s.timeline_markers.clear()
 change=clear(s,doc)
 change['new']=work.install(s,m,doc)
 import forumcross16
 change['connections']=forumcross16.install(s,m,doc)
 print('Installation',change['new']['total'],snapshot(),flush=True)
 s.view_layers[0].update()
 s.frame_set(36)
 change['readers']=cast(s,doc)
 import forumstride16
 change['descent']=forumstride16.copy_to(s)
 import sidelight16
 change['returns']=sidelight16.adjust(s)
 extra=s.objects['Upper bench • 027006']
 change['readers'].append(dict(name=extra.name,mesh=next(o.name for o in extra.children if o.type=='MESH'),level=8,size=round(extra.scale.x,6),target=cube(extra.location)))
 s['Fabrication']=json.dumps(change,ensure_ascii=False,sort_keys=True)
 print('Contacts',contacts(s,doc,change['readers']),flush=True)
 health(s,doc)
 if single:return s,doc
 batch=[s]+[s.copy()for j in range(1,len(VIEWS))]
 for view,j in zip(batch,VIEWS):make_gate(view,j,doc)
 bpy.context.window.scene=s;s.view_layers[0].update()
 return batch
def witness(s):
 # Catalogue principal scene intersections. Keep object names for QA only.
 s.view_layers[0].update()
 dg=bpy.context.evaluated_depsgraph_get()
 a=s.camera.data;w=s.camera.matrix_world;B=w.to_3x3()
 def hit(x,y):
  origin=w.translation
  d=(B@Vector((x/592.-.5+a.shift_x,(209.-y)/592.+a.shift_y,-a.lens/36))).normalized()
  start=origin.copy();result=[]
  for i in range(6):
   ok,p,n,k,o,m=s.ray_cast(dg,start,d,distance=167.)
   if not ok:break
   nm=o.name
   if not result or nm!=result[-1][0]:result.append([nm,key(o),cube(p)])
   start=p+d*.023
   if not any(x in nm.lower()for x in ['clear','bluegrey','neutral','glass','glaze','glazing','pane','sky','coat','reflect']):break
  return result
 q={(str(x)+'-'+str(y)):hit(x,y)for y in (12,25,51,76,112,130,152,165,181,187,192,199,205,213,224,236,241,252,269,282,291,300,310,341,365,379,400)for x in (9,32,50,92,106,118,137,149,165,176,199,222,258,267,281,292,307,316,321,337,354,369,393,413,439,456,475,491,521,542,553,566,583)}
 save(TRIAL/'Intersections.json',q)
 # Inspect the lights up high as well as the projected shades.
 v=s.view_settings
 print('View',v.view_transform,v.look,v.exposure,v.gamma,flush=True)

def trial(opt):
 import gordon16
 s,doc=make(single=True)
 for j in opt.probe or VIEWS:
  if s.camera:bpy.data.objects.remove(s.camera,do_unlink=True)
  make_gate(s,j,doc)
  bpy.context.window.scene=s;s.view_layers[0].update()
  id=s['Study index'];gordon16.SIZES[id]=VIEWS[id][1]
  if id==3001 and not opt.width:witness(s)
  survey=gordon16.scout(s)
  print('Gate',id,min(survey['axes']),survey['near'],survey['median'],Counter(survey['objects']).most_common(5),snapshot(),flush=True)
  if id in opt.probe and opt.width:
   gordon16.render(s,TRIAL/('%04d-%s.png'%(id,opt.suffix)),opt)


def audit_path(s,d):
 a=d['shape'];g=a['ground'];r=a['rise'];t=a['stations'];p=a['going'];x=a['spine'];X=a['cheek'];hits=0
 dg=bpy.context.evaluated_depsgraph_get()
 # Ground flags meet original work. At nose position y, measure on
 # the old mortar bed only if not still inside the inlaid key.
 for k,y in enumerate(np.linspace(t[0]+.38,t[-1]-.421,94)):
  z=g+sum(y<i+.006 for i in t)*r # end of the rebated leading edge, including the bevel
  for q in (x+.349,(x+X)*.5,X-.343):
   ok,h,n,_,who,_=s.ray_cast(dg,Vector((q,y,z+2.028)),Vector((0,0,-1)),distance=2.078)
   assert ok and abs(h.z-z)<.018,(k,q,y,z,h.z,who)
   hits+=1
 return hits
def audit_gate(s,doc):
 dg=bpy.context.evaluated_depsgraph_get();report={}
 ref=doc['new_lens']
 for sc in sorted(bpy.data.scenes,key=lambda q:q.name):
  o=sc.camera;a=o.data;j=sc['Study index']
  # The room geometry is linked between views. Probe the single active
  # depsgraph using the absolute basis of each unparented camera.
  assert o.parent is None and o.type=='CAMERA' and j==o['Campaign']
  assert not o.constraints and not o.animation_data
  assert len(sc.objects)==len(s.objects) and int(sc.name[:4])==j
  assert abs(sc.view_settings.exposure-VIEWS[j][-1])<1e-5
  w,h=VIEWS[j][1];assert (sc.render.resolution_x,sc.render.resolution_y)==(w,h)
  assert sc['Stair measures']==sha(LENS) and sc['Source study']==sha(SRC)
  assert sum(x.type=='CAMERA'for x in sc.objects)==1
  c=o.matrix_basis;eye=c.translation;B=c.to_3x3()
  scores=[];targets=Counter()
  if j==3001:
   assert np.linalg.norm(np.array(eye)-ref['eye'])<.0001
   assert np.linalg.norm(np.array(B)-ref['basis'])<.000012
   assert abs(a.lens/36*1076-ref['focal_px'])<.001
   assert np.linalg.norm(np.array([538.-a.shift_x*1076,380.+a.shift_y*1076])-ref['centre'])<.001
  for v in np.linspace(.05,.95,7):
   for u in np.linspace(.02,.98,11):
    direction=B@Vector((u-.5+a.shift_x,(.5-v)*h/w+a.shift_y,-a.lens/36.))
    ok,p,n,_,who,_=s.ray_cast(dg,eye,direction,distance=163.)
    scores.append(round((p-eye).length,4)if ok else 163.)
    targets[who.name if ok else 'Sky']+=1
  assert min(scores)>.502 and np.median(scores)>1.431
  report[str(j)]=dict(camera=sc.name,eye=cube(eye),angle_mm=round(a.lens,3),
      exposure=round(sc.view_settings.exposure,4),range_m=[min(scores),round(float(np.median(scores)),4),max(scores)],rays=len(scores),
      intersections=dict(sorted(targets.items())))
 return report
def inspect(path):
 from finder16 import open_scene
 open_scene(path);s=bpy.context.scene;doc=ready()
 assert len(bpy.data.scenes)==len(VIEWS)and s['Study index']==3001
 assert not bpy.data.libraries and not [i.name for i in bpy.data.images if i.source=='FILE'and not i.packed_file]
 assert len([t for t in bpy.data.texts if t.use_module])==0
 entry=json.loads(s['Fabrication'])
 touches=contacts(s,doc,entry['readers'])
 assert len(touches)==5 and all(-.45<p[j]<1.45 for p in touches for j in ('foot_mm','seat_mm')),touches
 rays=health(s,doc)
 assert rays['missed']==0 and rays['rays']==439 and rays['maximum_mm']<.34
 import forumstride16 as stride
 assert sha(stride.META)==entry['descent']['report']
 assert s.frame_current==36 and s.frame_start==1 and s.frame_end==72
 moving=bpy.data.collections[stride.TITLE]
 assert all(not o.hide_viewport for o in moving.objects)
 moving.hide_viewport=True;s.view_layers[0].update()
 sweep=audit_path(s,doc)
 moving.hide_viewport=False;s.view_layers[0].update()
 shots=audit_gate(s,doc)
 import forumcross16
 scripts=['forum16','sidelight16','forumcross16','forumjoinery16','forumfit16','forumstride16','forumsection16','forumplan16','masonry16','finishes16','gordon16']
 h={p+'.py':sha(Path(__file__).with_name(p+'.py'))for p in scripts}
 info=dict(file=OUT.name,sha256=sha(path),bytes=path.stat().st_size,derived=sha(SRC),diagram=sha(SECTION),plan=sha(PLAN),lens=sha(LENS),hashes=h,
  cameras=shots,changes=entry,walk=sweep,contacts=touches,ground=rays,objects=len(bpy.data.objects),packed=sum(bool(i.packed_file)for i in bpy.data.images),
  faces=sum(len(k.polygons)for k in bpy.data.meshes),materials=len(bpy.data.materials))
 print('Pass',len(shots),'cameras',sum(t['rays'] for t in shots.values()),'rays',sweep,'over steps',info['objects'],'objects',info['packed'],'packed',snapshot(),flush=True)
 return info
def issue():
 batch=make();s=batch[0];bpy.context.window.scene=s
 text=bpy.data.texts.new('01   /   Mezzanine • Student Centre')
 text.use_fake_user=True
 text.write("""UCL   /   STUDENT CENTRE   /   THE PUBLIC STAIR
Select one of six scenes, then Numpad 0 and F12. Frame 36 is the print.
Play frames 1 to 72 for the two descents. The default scale is 50%.
Choose 100% for the 3840-pixel long side. Materials, sunlight, seated figures and all geometry
are shared. The path between flights is open across the landing. The ends turn inwards.

Each of the 21 risers can be read in plan and section, including the short end line at the floor.
The first nine lead to a deep landing. The next twelve reach the mezzanine.
The plan also gives a bench at the landing and one at the top. The publication has no measured
dimensions for these components. Width, colours and furniture are reconstructions, and the
exposed length of the upper wood is an interpretation of the photograph. The balcony returns,
artificial lights, plants, desks and fittings are studies. Do not use for access planning.

This local edition derives from Gordon Street at Noon. The campus motion file has a separate
release history. Late changes in this study can be inspected in the collection labelled 195.
Use the accompanying research notes for sources and visual differences. No reference image
has been applied to a surface in place of modelled architecture.

在场景菜单切换视角。数字键盘 0 看构图，F12 渲染，比例改为 100% 可得长边 3840 像素。
第 36 帧是出图机位，播放第 1 到 72 帧可看两人下楼。\n第 195 组是根据平面图、剖面图和公开照片重做的楼梯、座面、平台、护栏和梁板。
楼层标高沿用模型内的坐标，尺寸未经实测。上段座面收边、色彩、灯光与人物位置为推定。
本研究和校园母版分开保存。请勿将它用于通行或施工判断。

Figures based on HSRD-100 by Digital Reality Lab. CC BY 4.0.
https://huggingface.co/datasets/digitalrealitylab/HSRD-100
https://creativecommons.org/licenses/by/4.0/
Relit, fitted to new armatures, seated, animated and costumed for these views.
Map data © OpenStreetMap contributors • ODbL 1.0 • openstreetmap.org/copyright
"""+read(PLAN)['source']+'\n'+read(SECTION)['source']+'\n'+read(SECTION)['photo']+'\nAdditional reading and limitations • 20_London/fronts/Details.html\n')
 for sc in bpy.data.screens:
  for area in sc.areas:
   k=area.spaces.active
   if area.type=='TEXT_EDITOR':k.text=text
   if area.type=='VIEW_3D':
    k.use_local_camera=False;k.camera=s.camera;k.clip_start=.016;k.overlay.show_overlays=False
    k.region_3d.view_perspective='CAMERA';k.shading.type='SOLID';k.shading.color_type='MATERIAL'
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.file.pack_all()
 tmp=OUT.with_name('.mezzanine_next.blend')
 assert 'FINISHED'in bpy.ops.wm.save_as_mainfile(filepath=str(tmp),compress=True,relative_remap=True)
 del batch,s
 info=inspect(tmp)
 tmp.replace(OUT);save(REPORT,info)
def plate(opt):
 import gordon16
 from PIL import Image
 from finder16 import open_scene
 j=opt.plate
 public=opt.width>=2400
 location=PUBLIC if public else TRIAL
 location.mkdir(parents=True,exist_ok=True)
 im=location/('Mezzanine '+str(j)+(''if public else ' '+opt.suffix)+'.png')
 doc=im.with_suffix('.json');r=read(REPORT)
 assert r['sha256']==sha(OUT)
 for p,sig in r['hashes'].items():assert sig==sha(D/'tools'/p)
 state=dict(master=sha(REPORT),camera=j,spp=opt.spp,width=opt.width,bounces=opt.bounce,metal=opt.metal,depth=16 if opt.width>=1920 else 8)
 if opt.check:
  item=read(doc);assert item['state']==state and item['image']['sha256']==sha(im)
  p=item['image'];w,h=VIEWS[j][1]
  with Image.open(im)as f:
   assert list(f.size)==p['dimensions']==[round(x*opt.width/max(w,h))for x in (w,h)]
   lum=np.asarray(f.convert('L'))
  with im.open('rb')as f:
   f.seek(24);assert f.read(2)==bytes([state['depth'],2])
  assert lum.std()>10 and abs(lum.mean()-p['mean'])<.002
  assert abs(p['ev']-VIEWS[j][-1])<.001 and p['clip']<.08
  print('Verified',im.name,p['seconds'],p['mean'],flush=True)
  return
 open_scene(OUT)
 s=bpy.data.scenes[r['cameras'][str(j)]['camera']]
 gordon16.SIZES[j]=VIEWS[j][1]
 report=gordon16.render(s,im,opt)
 save(doc,dict(state=state,image=report))


def main():
 p=argparse.ArgumentParser()
 p.add_argument('--survey',action='store_true');p.add_argument('--slices',action='store_true')
 p.add_argument('--probe',nargs='*',type=int);p.add_argument('--suffix',default='test')
 p.add_argument('--plate',type=int,choices=list(VIEWS));p.add_argument('--metal',action='store_true')
 p.add_argument('--threads',type=int,default=1);p.add_argument('--width',type=int,default=576)
 p.add_argument('--spp',type=int,default=3);p.add_argument('--bounce',type=int,default=4)
 p.add_argument('--check',action='store_true')
 o=p.parse_args();TRIAL.mkdir(exist_ok=True,parents=True)
 if o.survey:survey(load_one())
 elif o.slices:slice_survey(load_one())
 elif o.probe is not None:trial(o)
 elif o.plate:plate(o)
 elif o.check:assert inspect(OUT)==read(REPORT)
 else:issue()
if __name__=='__main__':main()
