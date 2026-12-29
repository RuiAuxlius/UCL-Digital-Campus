"""Build the C8 audience room, keeping the 016 stage, foyer, pit and chairs.
The camera in the resulting blend is 2807. Source takes 7 and 8, as well as
the view from the ticket counter, are edited in separate scenes afterwards.
"""
import argparse,bpy
import numpy as np
import hashlib
from mathutils import Matrix,Vector
from seating16 import *
from letterpress16 import L,T,sha,read,save
from pressure import snapshot,wait_for_view
from finder16 import gate,open_scene,check_ray
from interval16 import set_scene
from refit16 import light
WS=D.parent/'17_Exports/London/Workshop'
OUT=WS/'Horseshoe.blend'
WORK=WS/'.Horseshoe.blend'
RECORD=L/'Horseshoe.json'
PHOTO=L/'TheatreCamera.json'
PLAN=D/'fronts/theatre16_arc.json'
SRC=WS/'Viewfinder/Bloomsbury Theatre.blend'
CASE=L.parent/'Case3.json'
STAFF=['seating16.py','house16.py','chamber_photo16.py','chamber_profile16.py','interval16.py','upholstery16.py']
def paths():
 return dict(source=sha(SRC),photo=sha(PHOTO),dimensions=sha(PLAN),
    modules={n:sha(D/'tools'/n)for n in STAFF})
def existing():
 assert sha(SRC)==read(CASE)['sha256']and read(PHOTO)['plan']==sha(PLAN)
 open_scene(SRC)
 s=bpy.context.scene
 e={int(o.name[:4]):o.view_settings.exposure for o in bpy.data.scenes}
 assert set(e)=={2706,2707}
 for o in list(bpy.data.scenes):
  if o!=s:bpy.data.scenes.remove(o)
 for o in list(bpy.data.objects):
  if o.type=='CAMERA':bpy.data.objects.remove(o,do_unlink=True)
 for o in list(bpy.data.texts):bpy.data.texts.remove(o)
 s.timeline_markers.clear()
 s['Door EV']=e[2706];s['Stalls EV']=e[2707]
 s['Place']='Bloomsbury Theatre   /   UCL'
 s['Plan']=sha(PLAN)
 s['Photography']=sha(PHOTO)
 s['Reference study']=sha(SRC)
 return s
def rehang(s,table):
 s.view_layers[0].update()
 remove={'split rows A–E','Ceiling shadow','Ash and brass tread edges','Bent walnut front','Circle','Lower slips','Upper slips','Side slips','Two plaster arcs','Stalls',
  'Walnut doors and slats','Black acoustic side panels','Rear sound position','raked floor','slips and galleries'}
 count=Counter();lamps=[]
 for o in list(s.objects):
  section=o.users_collection[0].name
  drop=section in remove
  if section=='fluted black fins':
   drop=not o.name.startswith(('Acoustic raft','Barrel','Clamp','Downlight','Rig •','Swivel'))
  if drop:
   if o.type=='EMPTY':count['assemblies']+=1
   count['retired']+=1;bpy.data.objects.remove(o,do_unlink=True);continue
  if section=='control':
   # Move the desk with its monitors and side plates. Only the desk
   # front is shortened. The workstation sizes and faders are unchanged.
   matrix=Matrix.Translation(Vector((0.,CY-15.847-60.913,M-4.146)))
   if o.name.startswith(('Console','Leg •','Wooden','Velvet','Rail','Shadow')):
    matrix=matrix@Matrix.Translation((CX,0,0))@Matrix.Diagonal((.818,1,1,1))@Matrix.Translation((-CX,0,0))
   o.matrix_world=matrix@o.matrix_world
   count['desk']+=1
  if o.type!='LIGHT':continue
  if section.startswith('Stalls   /   Fascia'):lamps.append(o)
 assert len(lamps)==24 and count['desk']>0,count
 # Keep the emission centres just ahead of the new brass inserts. The
 # remaining lights are practicals and return washes in audience space.
 for o,q in zip(sorted(lamps,key=lambda t:t.name),table['lamps'],strict=True):
  o.parent=None;o.location=q
 for o in list(s.objects):
  if o.type!='LIGHT':continue
  n=o.name.split('.')[0]
  if n=='Theatre 16 | Circle overhang':
   m=o.matrix_world.copy();m.translation=Vector((CX,CY-13.834,6.092));o.matrix_world=m
  if n=='Balcony trim':
   m=o.matrix_world.copy()
   m.translation.x=CX+(1 if m.translation.x>CX else -1)*7.582
   m.translation.z=6.126;o.matrix_world=m
  if n.startswith(('Finder / House / audio','Finder / Stalls / sconce','Finder / Stalls / door','Finder / Return / splay')):
   bpy.data.objects.remove(o,do_unlink=True)
 assert count['assemblies']==527,count
 count['lamps']=len(lamps)
 light(s,'C8 / mixer',(CX-2.136,CY-14.47,5.997),(CX,CY-15.85,5.206),13.66,2.54,.392,(.906,.933,1.))
 for i in (0,1,2,3):
  q=face(i,-1);e=DOORS[i][2]
  l=light(s,'C8 / soft door '+str(i),q.p(.127,.912,min(e+2.688,6.156 if i<3 else 12.249)),q.p(0,.092,e+1.241),(12.7,19.8,18.6,12.)[i],.387,.256,(1.,.777,.501))
  l.visible_glossy=False
 return dict(count)
def resolve():
 m={}
 for v in bpy.data.materials:
  if not v.name.startswith('Theatre 16 •'):continue
  key='bt16'+v.name.rsplit('bt16',1)[-1].split('.')[0]
  if key in MATERIALS:m.setdefault(key,v)
 # The smaller C8 rebuild may need finishes optimised out of the stock volume.
 from finishes16 import solid
 for token in {item[2]for item in g.DATA}:
  if token in m:continue
  assert token in MATERIALS and token in colors
  print('New solid',token)
  m[token]=solid('C8   /   '+token,colors[token],.59,.37 if MATERIALS[token]=='metal'else .017)
 return m
def compile(s):
 d=bpy.data
 root=d.collections.new('01   /   The circle   •   C8')
 s.collection.children.link(root)
 sub={}
 def section(h):
  assert h.startswith('C8 / ')
  h=h[5:]
  if h not in sub:
   sub[h]=d.collections.new('H   /   '+h);root.children.link(sub[h])
  return sub[h]
 mats=resolve()
 index=0
 for (proto,label,mat,smooth,bevel),(co,ind,starts,title)in g.DATA.items():
  assert proto==None
  me=d.meshes.new('C8 • '+title+' • '+mat)
  me.vertices.add(len(co)//3);me.vertices.foreach_set('co',co)
  me.loops.add(len(ind));me.loops.foreach_set('vertex_index',ind)
  me.polygons.add(len(starts));me.polygons.foreach_set('loop_start',starts)
  me.polygons.foreach_set('use_smooth',np.full(len(starts),bool(smooth),dtype=bool))
  me.update(calc_edges=True);assert not me.validate(),(title,mat)
  v=d.objects.new(me.name,me)
  section(label).objects.link(v)
  me.materials.append(mats[mat]);v['Finish']=mat
  if bevel>.0001:
   k=v.modifiers.new('Corner radius','BEVEL')
   k.width=bevel;k.segments=2;k.limit_method='ANGLE';k.harden_normals=True
 for proto,label,n,o,r,sc in g.REFS:
  assert proto is None and sc==(1,1,1)
  v=d.objects.new('C8 / '+n,None)
  v.instance_type='COLLECTION';v.instance_collection=d.collections['Asset · '+n]
  v.location=o;v.rotation_euler[2]=r;v.empty_display_size=.056
  section(label).objects.link(v)
  if n.startswith('BT16 aisle'):continue
  v['Seat index']=index
  if dist(o,c8()[:3])<.01:v.name='C8   /   Stalls   •   C 08';v['Insert']=True
  index+=1
 assert index==497
 s.view_layers[0].update()
def tailoring(s):
 from finishes16 import tint,bs,emission
 from interval16 import beam
 from refit16 import world,write
 tally=Counter()
 for coll in bpy.data.collections:
  if not coll.name.startswith(('Asset · BT16 chair','Asset · BT16 open')):continue
  for o in coll.objects:
   if o.type!='MESH':continue
   m=o.material_slots[0].material
   k=m.name.rsplit('bt16',1)[-1].split('.')[0]
   p=world(o);w=p.copy()
   # A narrower return of lacquer and the raised piped crown. Leave the
   # folding seat, hinge line and pan unchanged, including the open C8.
   if k in ('Piping','Garnet','Fraise','Opera','Berry','Crimson','Shell','Rubbed'):
    a=(p[:,2]>.659)&(np.abs(p[:,0])<.241)&(p[:,1]>.039)
    if a.any():
     f=np.clip((p[a,2]-.659)/.154,0.,1.)
     w[a,0]*=1.+.061*f
     if k not in ('Shell','Rubbed'):w[a,2]+=.0216*f
     write(o,w);tally['retrimmed']+=1
 for m in list(bpy.data.materials):
  if not m.name.startswith('Theatre 16 •'):continue
  k=m.name.rsplit('bt16',1)[-1].split('.')[0]
  if k in ('Opera','Fraise','Berry','Garnet','Crimson'):
   tint(m,(1.037,2.42,1.565));tally['dyes']+=1
  elif k in ('Shell','Rubbed'):
   tint(m,(.492,.458,.417))
   bs(m).inputs['Specular IOR Level'].default_value=.107
  elif k=='Piping':
   tint(m,(.413,.335,.341));bs(m).inputs['Specular IOR Level'].default_value=.063
  elif k=='Plaster':tint(m,(.524,.431,.421))
  elif k=='Glow':emission(m,'FFE5AF',214.)
 for o in list(s.objects):
  if o.type!='LIGHT':continue
  if o.name.startswith('Fascia '):o.data.energy*=2.306
  if 'Return / cove'in o.name:o.data.energy*=.31;o.visible_glossy=False
  if 'Canopy / bounce'in o.name:o.data.energy*=.34
 for j,(y,z,pwr,angle)in enumerate([(-8.443,5.121,53.1,30),(-12.981,5.216,93.3,32.1),(-9.939,4.576,46.1,41.3)]):
  src=beam(s,'Gallery wash '+str(j),at(-8.85,y-.039)+(6.103,),at(-9.844,y)+(z,),pwr,angle,.77,.085,(1.,.932,.814))
  src.visible_glossy=False
 for i,(x,y,z)in enumerate([(-3.264,-13.367,5.831),(-5.821,-12.82,5.942),(-.729,-14.238,5.869)]):
  light(s,'Stalls return '+str(i),at(x,y)+(z,),at(x+.392,y+.31)+(3.638,),11.7,1.28,.882,(.985,.972,1.)).visible_glossy=False
 assert tally['dyes']==5 and tally['retrimmed']>=10,tally
 return dict(tally)
def create(with_roll=True):
 s=existing()
 report=model()
 report['changes']=rehang(s,report)
 compile(s)
 from stock16 import positions
 report['fittings']=set_scene(s,3,positions()[3][:3])
 report['tailoring']=tailoring(s)
 if with_roll:
  import upholstery16
  report['patterns']=upholstery16.fit(s)
 s['Chamber']=json.dumps(report,sort_keys=True)
 gate(s,read(PHOTO),s['Stalls EV']-.18)
 s['Guide']='20_London/fronts/Horseshoe.html'
 s.render.filepath='//Renders/Horseshoe-'
 s.render.use_sequencer=False
 s.render.use_compositing=False
 s.render.use_persistent_data=False
 s.cycles.device='CPU'
 s.render.resolution_percentage=50
 t=bpy.data.texts.new('00   /   The horseshoe');t.use_fake_user=True
 t.write("""THE HORSESHOE    /    BLOOMSBURY THEATRE

Camera 2807 sits in the stalls. The circle, slip seats, wall returns,
lighting boom, rakes and mix position are built from the public
licensing plans, 2018, pages 3 and 5. Keep the original Viewfinder file
for the comparison. This volume uses a closed auditorium for the film.
The camera and details use the venue's published visual story, page 7.
Levels between recorded spot heights and many details are inferred.
The full orchestra pit leaves rows A and B clear.

此册保留了 016 的乐池、舞台、售票厅和座椅铰链。
在印片版中，各排座椅共用六个可编辑样件，包含扶手、绒布靠背和滚边。
按许可图的踏步、弧线及标高重新建造了封闭演出状态的观众厅。
C8 电影中的票是另加的道具，在 C8 Edit.blend 可编辑。
本地对照页在 20_London/fronts/Horseshoe.html。
建筑模型供建筑研究与视觉创作，不供现场导航或工程施工。

"""+read(PHOTO)['url']+'\n'+survey['sheet']+'\n')
 for sc in bpy.data.screens:
  for a in sc.areas:
   sp=a.spaces.active
   if a.type=='VIEW_3D':
    sp.use_local_camera=False;sp.camera=s.camera
    sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=3.2
    sp.shading.type='SOLID';sp.shading.color_type='MATERIAL';sp.overlay.show_overlays=False
    sp.clip_start=.01;sp.clip_end=1600
   if a.type=='TEXT_EDITOR':sp.text=t
 bpy.context.preferences.filepaths.save_version=0
 print('Calculated',report['supports'],report['changes'],snapshot(),flush=True)
 wait_for_view()
 assert 'FINISHED'in bpy.ops.wm.save_as_mainfile(filepath=str(WORK),compress=True,relative_remap=True)

def checkfloor(s):
 from mathutils.bvhtree import BVHTree
 tables=sorted((o for o in s.objects if o.get('Seat index')is not None),key=lambda x:x['Seat index'])
 coords=[(v,k,b,j+n)for k,b,n,positions in seating()for j,v in enumerate(positions)]
 assert len(tables)==len(coords)==497
 assert len([t for t in tables if t.get('Insert')])==1
 # Intersect each foot and chair centre with physical tread polygons only.
 # Unrelated light fittings, armrest shoes and seat instances are excluded.
 vs=[];fs=[]
 for o in s.objects:
  if o.type!='MESH' or not o.name.startswith('C8 • ') or o.get('Finish')not in ('bt16Pepper','bt16Dust'):continue
  m=o.matrix_world
  i0=len(vs);vs.extend([m@v.co for v in o.data.vertices])
  for p in o.data.polygons:
   if p.normal.z>.997:fs.append([i0+v for v in p.vertices])
 tree=BVHTree.FromPolygons(vs,fs)
 hits=[];worst=[];counts=Counter()
 for i,(o,(expected,sec,row,n))in enumerate(zip(tables,coords,strict=True)):
  assert o.instance_type=='COLLECTION' and o.get('Seat index')==i and np.linalg.norm(np.asarray(o.location)-expected[:3])<.000012
  assert np.max(np.abs(np.array(o.scale)-1))<.00001
  # The chair frame carries a foot at +258 mm in local X.
  for x,y in ((0.,0.),(.258,-.098),(.258,.151)):
   a=o.matrix_world@Vector((x,y,0))
   loc,no,face,depth=tree.ray_cast(a+Vector((0,0,.6)),Vector((0,0,-1)),1.24)
   off=100 if loc is None else round(1000*(float(loc.z)-a.z),4)
   hits.append(abs(off));counts[sec]+=1
   if abs(off)>.28:worst.append((sec,row,n,round(x,3),round(y,3),round(a.x,3),round(a.y,3),round(a.z,3),off))
 print('Foot contact',len(hits),'large residuals',len(worst),max(hits),worst[:16],flush=True)
 return dict(contacts=dict(counts),footpoints=len(hits),worst_mm=round(max(hits),5),invalid=worst)
def sightlines(s,photo):
 s.view_layers[0].update()
 dg=bpy.context.evaluated_depsgraph_get()
 eye=Vector(photo['eye']);rays=[]
 for i,m in enumerate(photo['markers']):
  p=Vector(m['xyz']);v=p-eye
  hit,x,_,j,o,_=s.ray_cast(dg,eye,v.normalized(),distance=v.length+.62)
  diff=(x-eye).length-v.length if hit else None
  name=o.name if hit else 'Sky'
  rays.append(dict(point=m['name'],hit=name,delta=round(diff,5)if hit else None))
 for x,y in [(454,46),(492,70),(550,80),(585,106),(480,115),(553,136),(632,110),(637,55),(556,50)]:
  u=(x/784-.5);v=(.5-y/522)*933/1400
  r=Vector(np.array(photo['basis'])@np.r_[np.r_[u,v]+photo['shift'],-photo['lens']/36]).normalized()
  hit,p,n,j,o,_=s.ray_cast(dg,eye,r,distance=120)
  if hit:print('Trace',x,y,o.name,o.users_collection[0].name,np.round(p,2))
 print('Views',[(v['point'],v['hit'].split(' • ')[1]if ' • 'in v['hit']else v['hit'],v['delta'])for v in rays],flush=True)
 return rays
def inspect(path,opt):
 open_scene(path)
 s=bpy.context.scene
 assert len(bpy.data.scenes)==1 and not bpy.data.libraries
 assert not [o.name for o in bpy.data.images if o.source=='FILE'and not o.packed_file]
 assert s['Plan']==sha(PLAN) and s['Photography']==sha(PHOTO)and s['Reference study']==sha(SRC)
 doc=read(PHOTO);gate_check=check_ray(s,doc)
 record=json.loads(s['Chamber'])
 assert record['supports']['n']==497 and len(record['lamps'])==24
 assert len([o for o in s.objects if o.name.startswith('Fascia ')and o.type=='LIGHT'])==24
 hits=checkfloor(s);visible=sightlines(s,doc)
 if 'patterns' in record:
  import upholstery16
  for k,v in upholstery16.inspect(s).items():assert v==record['patterns'][k],(k,v,record['patterns'][k])
 else:assert opt.inspect and opt.before
 if not opt.inspect:
  assert not hits['invalid']and hits['footpoints']==1491
  assert doc['fit']['rms']<8 and doc['separate']['rms']<16 and doc['arc']['rms']<7
  assert all(m['delta']!=None and abs(m['delta'])<.10 for m in visible if m['point'] in ('Upper exit light','Balcony end','Sound screen','Exit sign','Brass push'))
  assert 'Opening'in visible[-2]['hit'] and 'Timber' in visible[-1]['hit']
  assert not any(o.name in ('Ceiling shadow','split rows A–E') and len(o.objects) for o in bpy.data.collections)
  assert len(record['fittings'])>0 and record['tailoring']['dyes']==5
 return dict(sha256=sha(path),bytes=path.stat().st_size,objects=len(s.objects),lights=sum(o.type=='LIGHT'for o in s.objects),
       images=sum(1 for x in bpy.data.images if x.packed_file),controls=gate_check,model=record,tests=hits,
       sightlines=visible,files=paths(),id=2807)
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for flag in ('check','inspect','retry','create','before'):p.add_argument('--'+flag,action='store_true')
 opt=p.parse_args()
 if opt.before:assert opt.create and opt.inspect and not opt.check
 if opt.create or not (opt.check or opt.inspect or opt.retry):create(not opt.before)
 v=inspect(OUT if opt.check else WORK,opt)
 if not opt.inspect:
  if not opt.check:WORK.replace(OUT)
  save(RECORD,v,opt.check)
  print('Accepted',OUT.name,v['objects'],v['tests']['footpoints'],v['tests']['worst_mm'],flush=True)
