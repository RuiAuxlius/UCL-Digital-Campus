"""Editable Air over the Portico. Read the verified output of wake_pack.py.
One measurement per frame. No handlers, automatic scripts or external media.
Build from 20_London with bpy 5.2, then reopen with --check before --publish.
"""
from pathlib import Path
import argparse,sys,json,math,hashlib,os,shutil,time
import numpy as np
import bpy
from mathutils import Vector
from wake_pack import decode,unpack,stream
from wake_geometry import D,C,W,read,sha
LABEL='Air over the Portico'
DEST=D.parent/'17_Exports/London/Workshop'/(LABEL+'.blend')
TEMP=D/'tmp'/('Air_study.blend')
NAMES=['01  ·  Paving','02  ·  Steps','03  ·  Roof','04  ·  Lantern']
COLOR='Fluid'
COUNT=384
TAIL=42
CHIPS='5082ce 60dfec b4edb1 ffd173 ff8154'.split()
def rgb(hex):
 x=np.array([int(hex[i:i+2],16)/255 for i in (0,2,4)])
 return (*np.where(x<.04045,x/12.92,((x+.055)/1.055)**2.4),1.)
def section(name,scene):
 col=bpy.data.collections.new(name);scene.collection.children.link(col);return col
def obj(name,mesh,target):
 o=bpy.data.objects.new(name,mesh);target.objects.link(o);return o
def graph():
 g=bpy.data.node_groups.new('Trace   /   trajectories through time','GeometryNodeTree')
 g.is_modifier=True
 def socket(name,ty='NodeSocketGeometry',io='INPUT'):
  return g.interface.new_socket(name=name,in_out=io,socket_type=ty)
 socket('Geometry')
 socket('Table','NodeSocketObject')
 q=socket('Trail frames','NodeSocketInt');q.min_value=0;q.max_value=TAIL;q.default_value=TAIL
 q=socket('Girth','NodeSocketFloat');q.min_value=.08;q.max_value=5.;q.default_value=1.
 q=socket('Inspect points','NodeSocketBool');q.default_value=False
 socket('Geometry',io='OUTPUT')
 def node(t,name,x,y,w=185):
  p=g.nodes.new(t);p.name=p.label=name;p.location=(x,y);p.width=w;return p
 def feed(p,s,a):
  if isinstance(a,(bool,int,float,str)):p.inputs[s].default_value=a
  else:g.links.new(a,p.inputs[s])
 def attr(name,typ,x,y):
  p=node('GeometryNodeInputNamedAttribute',name,x,y);p.data_type=typ
  feed(p,'Name',name);return p.outputs['Attribute']
 def calc(kind,a,b,x,y,name):
  p=node('ShaderNodeMath',name,x,y);p.operation=kind;feed(p,0,a);feed(p,1,b)
  return p.outputs[0]
 def store(m,name,typ,v,x,y):
  p=node('GeometryNodeStoreNamedAttribute',name,x,y);p.data_type=typ;p.domain='POINT'
  feed(p,'Geometry',m);feed(p,'Name',name);feed(p,'Value',v);return p.outputs['Geometry']
 src=node('NodeGroupInput','A  /  384 paths per group',-2860,780,208)
 dst=node('NodeGroupOutput','Local campus metres',2810,720)
 clock=node('GeometryNodeInputSceneTime','Five ticks per frame',-2860,60).outputs['Frame']
 frame=calc('SUBTRACT',clock,1.,-2630,60,'Zero-based time')
 row=calc('MULTIPLY',frame,float(COUNT),-2410,70,'Row in release table')
 address=calc('ADD',row,attr('Seed','INT',-2420,-193),-2180,60,'Current address')
 back=attr('Lag','INT',-2420,-430)
 lag=calc('MULTIPLY',back,float(COUNT),-2180,-346,'Stored rows behind')
 past=calc('SUBTRACT',address,lag,-1950,-180,'Trail address')
 tab=node('GeometryNodeObjectInfo','Transient solver archive',-2190,850,216)
 tab.transform_space='ORIGINAL';feed(tab,'Object',src.outputs['Table'])
 feed(tab,'As Instance',False)
 def fetch(name,t,v,address,x,y):
  p=node('GeometryNodeSampleIndex',name,x,y)
  p.data_type=t;p.domain='POINT';p.clamp=True
  feed(p,'Geometry',tab.outputs['Geometry']);feed(p,'Value',v);feed(p,'Index',address)
  return p.outputs['Value']
 age=fetch('Age of present release','INT',attr('Age','INT',-1950,340),address,-1700,490)
 m=node('GeometryNodeInputPosition','Measured position',-1940,-454)
 q=fetch('Point in flight','FLOAT_VECTOR',m.outputs[0],past,-1700,-120)
 v=fetch('3-D speed','FLOAT',attr('Speed','FLOAT',-1950,-648),past,-1700,-478)
 ttl=calc('MINIMUM',age,src.outputs['Trail frames'],-1460,404,'No path before its birth')
 old=calc('GREATER_THAN',back,ttl,-1230,352,'Outside life or time window')
 move=node('GeometryNodeSetPosition','B  /  sampled coordinates',-1430,849,206)
 feed(move,'Geometry',src.outputs[0]);feed(move,'Position',q)
 data=store(move.outputs[0],'Wind speed','FLOAT',v,-1180,860)
 cut=node('GeometryNodeDeleteGeometry','Never connect respawns',-932,853,202)
 cut.domain='POINT';feed(cut,0,data);feed(cut,'Selection',old)
 lines=cut.outputs[0]
 # Past rim radius. The coordinates themselves are never displaced.
 fade=calc('DIVIDE',back,float(TAIL+1),-916,107,'Tail fraction')
 r=calc('SUBTRACT',1.,fade,-700,105,'Recent points are thicker')
 diameter=calc('MULTIPLY',r,.063,-470,133,'Tube radius in metres')
 size=calc('MULTIPLY',diameter,src.outputs['Girth'],-250,136,'Display gain')
 path=node('GeometryNodeMeshToCurve','C  /  one curve per path',-684,849,215);feed(path,'Mesh',lines)
 rad=node('GeometryNodeSetCurveRadius','Taper towards the past',-17,813)
 feed(rad,0,path.outputs[0]);feed(rad,'Radius',size)
 ring=node('GeometryNodeCurvePrimitiveCircle','Five sides',-21,475)
 ring.mode='RADIUS';feed(ring,'Resolution',5);feed(ring,'Radius',1.)
 tube=node('GeometryNodeCurveToMesh','Sampled tails',210,845)
 if 'Scale' in tube.inputs:
  # Blender 5.2: a curve's radius is no longer an implicit profile scale.
  feed(tube,'Curve',path.outputs[0]);feed(tube,'Scale',size)
  g.nodes.remove(rad)
 else:feed(tube,'Curve',rad.outputs[0])
 feed(tube,'Profile Curve',ring.outputs[0]);feed(tube,'Fill Caps',True)
 first=calc('LESS_THAN',back,.5,-473,-280,'Head of each trail')
 dot=node('GeometryNodeMeshIcoSphere','Present location',-5,-70)
 feed(dot,'Radius',calc('MULTIPLY',src.outputs['Girth'],.118,-241,-132,'Tip radius'))
 feed(dot,'Subdivisions',1)
 heads=node('GeometryNodeInstanceOnPoints','One marker per sample',216,172,214)
 feed(heads,'Points',lines);feed(heads,'Instance',dot.outputs['Mesh']);feed(heads,'Selection',first)
 realise=node('GeometryNodeRealizeInstances','Marker mesh',468,191);feed(realise,0,heads.outputs[0])
 add=node('GeometryNodeJoinGeometry','Heads and trails',699,789)
 # Preserve the source mesh's active colour layer for Solid view.
 # Centre edges stay entirely inside the rendered trail.
 feed(add,0,tube.outputs['Mesh']);feed(add,0,realise.outputs[0]);feed(add,0,lines)
 color=attr('Wind speed','FLOAT',704,359)
 f=calc('DIVIDE',color,8.,939,362,'0–8 m/s')
 ramp=node('ShaderNodeValToRGB','D  /  local speed',1175,392,266)
 lane=ramp.color_ramp;lane.elements.remove(lane.elements[1])
 for i,col in enumerate(CHIPS):
  sw=lane.elements.new(i/4) if i else lane.elements[0]
  sw.color=rgb(col)
 feed(ramp,'Fac',f)
 paint=store(add.outputs[0],COLOR,'FLOAT_COLOR',ramp.outputs[0],1497,789)
 show=node('GeometryNodeSetMaterial','Speed in Cycles',1739,789);feed(show,0,paint)
 show.inputs['Material'].default_value=bpy.data.materials['Air / tracer']
 check=node('GeometryNodeSwitch','Raw inspection points',2084,736,235)
 check.input_type='GEOMETRY';feed(check,'Switch',src.outputs['Inspect points']);feed(check,'False',show.outputs[0]);feed(check,'True',lines)
 feed(dst,0,check.outputs[0])
 return g
def mesh(name,v,f=None,e=None):
 m=bpy.data.meshes.new(name)
 m.vertices.add(len(v));m.vertices.foreach_set('co',np.ascontiguousarray(v,'f').ravel())
 if f is not None:
  m.loops.add(f.size);m.polygons.add(len(f));m.loops.foreach_set('vertex_index',np.ascontiguousarray(f,'i4').ravel())
  m.polygons.foreach_set('loop_start',np.arange(len(f),dtype='i4')*f.shape[1])
 if e is not None:
  m.edges.add(len(e));m.edges.foreach_set('vertices',np.ascontiguousarray(e,'i4').ravel())
 m.update(calc_edges=f is not None);return m
def layer(m,key,t,x):
 a=m.attributes.new(key,t,'POINT')
 a.data.foreach_set('value',np.ascontiguousarray(x,'i4'if t=='INT'else'f').ravel())
def pigment(m,values):
 a=m.color_attributes.new(name=COLOR,type='FLOAT_COLOR',domain='POINT')
 m.color_attributes.active_color=a
 m.color_attributes.render_color_index=m.color_attributes.active_color_index
 if values is not None:a.data.foreach_set('color',np.ascontiguousarray(values,'f').ravel())
def shader(title,glow=False):
 mat=bpy.data.materials.new(title);mat.use_nodes=True
 mat.diffuse_color=rgb('74e7ed' if glow else '425564')
 n=mat.node_tree;n.nodes.clear()
 a=n.nodes.new('ShaderNodeAttribute');a.attribute_name=COLOR
 b=n.nodes.new('ShaderNodeEmission'if glow else 'ShaderNodeBsdfDiffuse')
 if glow:b.inputs[1].default_value=1.62
 c=n.nodes.new('ShaderNodeOutputMaterial')
 a.location=(-520,25);b.location=(-252,25);c.location=(16,25)
 n.links.new(a.outputs['Color'],b.inputs[0]);n.links.new(b.outputs[0],c.inputs['Surface'])
 return mat
def set_input(mod,identifier,value):
 # The 5.2 interface keeps the selected mode alongside its actual value.
 if hasattr(mod,'properties') and hasattr(mod.properties,'inputs'):
  mod.properties.inputs[identifier]['value']=value
 else:mod[identifier]=value
def source(s,air,hidden,motion):
 positions,speed,born=unpack(motion)
 lifetime=np.zeros((len(born),motion.shape[1]),'i4')
 for j in range(1,len(born)):lifetime[j]=np.where(born[j],0,lifetime[j-1]+1)
 g=graph()
 params={a.name:a.identifier for a in g.interface.items_tree if a.in_out=='INPUT'}
 for k,name in enumerate(NAMES):
  cols=slice(k*COUNT,(k+1)*COUNT)
  src=mesh(name+' | raw sample table',positions[:,cols].reshape(-1,3))
  layer(src,'Age','INT',lifetime[:,cols]);layer(src,'Speed','FLOAT',speed[:,cols])
  raw=obj('Data  /  '+name,src,hidden);raw.hide_render=True;raw.hide_set(True);raw.display_type='BOUNDS'
  raw['Columns']=COUNT;raw['Seconds per row']=1/24
  # One strip per tracer, newest first. The geometry sampler discards
  # sections that would precede this particular release of a particle.
  ids=np.arange(COUNT*(TAIL+1),dtype='i4').reshape(-1,TAIL+1)
  e=np.stack((ids[:,:-1],ids[:,1:]),axis=2).reshape(-1,2)
  vertices=positions[137,cols].repeat(TAIL+1,axis=0)
  handle=mesh(name,vertices,None,e);pigment(handle,None)
  layer(handle,'Lag','INT',ids%(TAIL+1));layer(handle,'Seed','INT',ids//(TAIL+1))
  track=obj('Flow  /  '+name,handle,air);track.data.materials.append(bpy.data.materials['Air / tracer'])
  m=track.modifiers.new('Wind   /   transient playback','NODES');m.node_group=g
  for label,value in (('Table',raw),('Inspect points',False),('Girth',1.),('Trail frames',TAIL)):
   set_input(m,params[label],value)
  track['Release band']=k
  track['Sampling']='One point per five velocity steps. Right-handed local metres.'
  track.update_tag()
 print('Built four trajectories',flush=True)

def model(s,target,file,hidden):
 total=faces=0
 for i,(name,v,c,t)in enumerate(read(file)):
  m=mesh(name+' · %02d'%i,v,t)
  n=np.empty(3*len(v),'f');m.vertices.foreach_get('normal',n)
  n=n.reshape(-1,3)
  # A fixed, diffuse study palette for the Solid viewport. The separate
  # Cycles pass illuminates the same mesh and moving emission surfaces.
  base=((c>>11)/31*.27+((c>>5)&63)/63*.61+(c&31)/31*.12)**.38
  light=.48+.18*n[:,2]+np.maximum(0.,n@np.array([-.48,-.46,.75]))*.49
  col=np.ones((len(v),4),'f')
  col[:,:3]=np.array([.038,.066,.099])[None,:]+np.array([.267,.30,.289])[None,:]*base[:,None]
  if file=='lattice':col[:,:3]=(.143,.182,.22)
  col[:,:3]*=np.maximum(.27,light)[:,None]
  pigment(m,col)
  geo=obj(m.name,m,target);geo.data.materials.append(bpy.data.materials['Air / survey'])
  if hidden:geo.hide_render=True;geo.hide_set(True)
  total+=len(v);faces+=len(t)
 print('Architectural reference',file,total,faces,flush=True)
def prepare(s,views):
 r=s.render;r.engine='CYCLES';r.resolution_x=1920;r.resolution_y=1080;r.resolution_percentage=100
 r.fps=24;r.fps_base=1;s.frame_start=1;s.frame_end=721;s.frame_step=1
 s.unit_settings.system='METRIC';s.unit_settings.scale_length=1.
 r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB'
 r.film_transparent=False;r.threads_mode='FIXED';r.threads=2
 s.cycles.device='CPU';s.cycles.samples=20;s.cycles.max_bounces=2
 s.cycles.use_denoising=True
 if hasattr(s.cycles,'denoising_use_gpu'):s.cycles.denoising_use_gpu=False
 s.view_settings.view_transform='Standard'
 sky=bpy.data.worlds.new('Blue vault');s.world=sky;sky.use_nodes=True
 sky.node_tree.nodes.get('Background').inputs[0].default_value=(.037,.065,.095,1.)
 sky.node_tree.nodes.get('Background').inputs[1].default_value=.49
 sun=bpy.data.lights.new('High sun','SUN');sun.energy=2.561;sun.angle=.093
 key=obj(sun.name,sun,views);key.location=(-72,-71,124)
 key.rotation_euler=Vector((.63,.718,-.923)).to_track_quat('-Z','Y').to_euler()
 s.render.filepath='//AirFrames/'
 for j in range(0,31,5):s.timeline_markers.new(str(j)+' s',frame=1+j*24)
 for i,(title,q,yaw,pitch,size)in enumerate([('Main Quad',(0,-23,7.8),.493,.651,177.),
    ('Gower Street',(0,-59.,5.8),-.411,.39,83.),
    ('Over the steps',(0,-4.21,10.68),.42,.41,73.),
    ('The dome',(0,9.3,21.7),-.61,.492,65.),
    ('Plan',(0,-25,1.4),0,1.57071,250.)]):
  c=bpy.data.cameras.new('AIR  %02d   /   '%(i+1)+title);c.type='ORTHO';c.ortho_scale=size
  c.clip_end=920;c.clip_start=.1
  o=obj(c.name,c,views)
  f=Vector((math.sin(yaw)*math.cos(pitch),math.cos(yaw)*math.cos(pitch),-math.sin(pitch)))
  o.location=Vector(q)-f*230
  o.rotation_euler=f.to_track_quat('-Z','Y').to_euler()
  if i==0:s.camera=o
 # Every position is sampled in the same local coordinate system. Camera
 # changes and manual editing require no updates to the advection model.
 s.frame_set(195)
 for screen in bpy.data.screens:
  for a in screen.areas:
   if a.type!='VIEW_3D':continue
   p=a.spaces.active;p.overlay.show_overlays=False
   p.shading.type='SOLID';p.shading.light='FLAT'
   p.shading.background_type='VIEWPORT';p.shading.background_color=rgb('0f1b26')[:3]
   p.shading.color_type='VERTEX';p.shading.show_cavity=True;p.shading.cavity_type='WORLD'
   p.region_3d.view_location=(0,-20,8.);p.region_3d.view_distance=93.
   p.region_3d.view_perspective='CAMERA';p.clip_end=1200.;p.clip_start=.04
def create(path):
 info,tile=decode()
 assert info==json.loads((W/'audit.json').read_text())
 assert info['n']==COUNT*4 and info['frames']==721 and info['solver']['alarms']==0
 bpy.ops.wm.read_factory_settings(use_empty=True)
 s=bpy.context.scene;s.name=LABEL
 air=section('01   /   Air  ·  Show or hide release groups',s)
 district=section('02   /   Architecture  ·  UCL 011 study',s)
 hidden=section('04   /   Velocity archive  ·  hidden',s)
 area=section('03   /   Grid faces  ·  hidden',s)
 views=section('05   /   Cameras and lighting',s)
 shader('Air / survey');shader('Air / tracer',True)
 source(s,air,hidden,tile)
 model(s,district,'portico',False);model(s,area,'lattice',True)
 ground=np.array([[-59,-96,-.116],[59,-96,-.116],[59,45,-.116],[-59,45,-.116]])
 slab=mesh('Mount',ground,np.array([[0,1,2,3]]));pigment(slab,np.tile(rgb('253949'),(4,1)))
 obj('Mount',slab,district).data.materials.append(bpy.data.materials['Air / survey'])
 s['Source SHA-256']=info['model_sha256']
 s['Traces SHA-256']=info['sha256']
 s['Air at 10 m']=3.78;s['From true north']=235.7
 s['Timestep']='5 steps per frame. Frame 1 after 8192 warmup ticks. Frame 721 at +30 s.'
 bpy.data.texts.new('00  /  View.txt').write("""风过主院  ·  Air over the Portico
Space 播放，Shift 加左右方向键跳到首尾。1 至 721 帧对应 0 至 30 秒。
每 5 个流体步存一个时次。不同高度释放的示踪点分在 01 下四个对象中。
在各自的几何节点修改器中调整尾迹长度或粗细。Inspect points 显示对应的取样骨架。
02 源于 Bloomsbury_Study.glb。切换到求解边界时请隐藏 02，展开 03 并显示其子项。
04 存放位置、速度模、连续轨迹年龄。隐藏的表按时刻优先，每行 384 点。
05 提供五台相机。使用活动相机观看，或切换到自己的观察角度。
蓝色到青色、淡绿、金色、橙色依次表示 0、2、4、6、≥8 m/s。
流动边界条件为 10 m 标高 3.78 m/s，真北顺时针 235.7° 来风。主庭院 +Y 方位 55.7°。
这是预计算的情景。楼体和树冠有简化。轨迹用于观察流动，不代表实测或人员通行条件。

Use the timeline to play the precomputed solve. All coordinates are campus metres.
Scene light is a studio light for the physical model. It does not define the wind.
Hide the building set and reveal the grid meshes for the actual voxel boundaries.
Changing the architecture does not re-run the solver. Rebuild the site grid and solve
the pathlines in 20_London/climate to make a new experiment.
""")
 bpy.data.texts.new('01  /  Experiment.json').write(json.dumps(info,ensure_ascii=False,indent=1))
 prepare(s,views)
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
 print('Saved study',path.name,path.stat().st_size,flush=True)
def check(path,render=False):
 info,tile=decode()
 p,v,first=unpack(tile)
 bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
 d=bpy.data;s=bpy.context.scene
 assert s.frame_start==1 and s.frame_end==721 and s.render.fps==24
 assert s['Source SHA-256']==info['model_sha256'] and s['Traces SHA-256']==info['sha256']
 assert not d.libraries and not any(i.source=='FILE'for i in d.images)
 assert s.camera and len([o for o in s.objects if o.type=='CAMERA'])==5
 rows=sorted([o for o in s.objects if 'Release band'in o],key=lambda x:x['Release band'])
 assert len(rows)==4
 prop=next(a.identifier for a in rows[0].modifiers[0].node_group.interface.items_tree if a.name=='Inspect points')
 ages=np.zeros(first.shape,'i4')
 for j in range(1,len(ages)):ages[j]=np.where(first[j],0,ages[j-1]+1)
 n=0;greatest=0;dv=0;normal=[]
 for o in rows:set_input(o.modifiers[0],prop,True);o.update_tag()
 for t in [0,1,3,41,100,134,212,360,424,556,667,719,720]:
  s.frame_set(t+1)
  deps=bpy.context.evaluated_depsgraph_get()
  for o in rows:
   k=int(o['Release band']);m=o.evaluated_get(deps).data
   assert all(m.attributes.get(x)is not None for x in ['Wind speed','Seed','Lag']),(o.name,list(m.attributes.keys()))
   N=len(m.vertices)
   pos=np.empty((N,3),'f');speed=np.empty(N,'f')
   seed=np.empty(N,'i4');lag=np.empty(N,'i4')
   m.vertices.foreach_get('co',pos.ravel());m.attributes['Wind speed'].data.foreach_get('value',speed)
   m.attributes['Seed'].data.foreach_get('value',seed);m.attributes['Lag'].data.foreach_get('value',lag)
   assert (lag==0).sum()==COUNT and np.max(lag)<=TAIL
   index=seed+COUNT*k
   assert (lag<=ages[t,index]).all() and N==int(np.minimum(ages[t,k*COUNT:(k+1)*COUNT]+1,TAIL+1).sum())
   greatest=max(greatest,float(np.abs(p[t-lag,index]-pos).max()))
   dv=max(dv,float(np.abs(v[t-lag,index]-speed).max()))
   n+=N
 print('Checked vectors',n,'errors',greatest,dv,flush=True)
 assert greatest<.00002 and dv<.00002
 for o in rows:set_input(o.modifiers[0],prop,False);o.update_tag()
 for t in [1,22,61,353,721]:
  s.frame_set(t);deps=bpy.context.evaluated_depsgraph_get()
  for o in rows:
   m=o.evaluated_get(deps).data
   assert len(m.polygons)>=20*COUNT and m.color_attributes.get(COLOR)
   query=m.color_attributes[COLOR]
   vtx=m.color_attributes.active_color
   assert vtx is not None and vtx.name==COLOR,(o.name,'Active hue mismatch',vtx,list(m.color_attributes.keys()),m.color_attributes.active_color_index,m.color_attributes.render_color_index)
   assert query.domain=='POINT'
   speeds=m.attributes.get('Wind speed')
   assert speeds and len(speeds.data)==len(query.data)
   colors=np.empty((len(query.data),4),'f');u=np.empty(len(colors),'f')
   speeds.data.foreach_get('value',u);query.data.foreach_get('color',colors.ravel())
   assert np.isfinite(colors).all() and u.max()>.1
   c=np.array([rgb(k)for k in CHIPS]);ix=np.minimum(3,(u*.5).astype(int))
   blend=np.minimum(1,u*.5-ix)[:,None]
   e=float(np.abs(colors-(c[ix]+(c[ix+1]-c[ix])*blend)).max())
   assert e<.002,e
   count=len(m.vertices)
   xyz=np.empty((count,3),'f');seed=np.empty(count,'i4');lag=np.empty(count,'i4')
   m.vertices.foreach_get('co',xyz.ravel());m.attributes['Seed'].data.foreach_get('value',seed)
   m.attributes['Lag'].data.foreach_get('value',lag)
   actual=np.linalg.norm(xyz-p[t-1-lag,seed+COUNT*int(o['Release band'])],axis=1)
   rad=float(actual.max())
   assert .11790<=rad<.1183,(o.name,t,'girth',rad)
   if t>=22:assert int(((actual>.01)&(actual<.072)).sum())>COUNT*12
   normal.append([o.name,t,len(m.polygons),e,rad])
 print('Presentation frames',len(normal),'max colour error',max(r[3]for r in normal),'tip radius',max(r[-1]for r in normal),flush=True)
 if render:
  s.frame_set(313);s.render.resolution_percentage=43;s.cycles.samples=4
  s.render.filepath=str(D/'proofs/Wind.png')
  bpy.ops.render.render(write_still=True)
 return dict(file=DEST.name,version=bpy.app.version_string,sha256=sha(path),source=info['model_sha256'],
   data=info['sha256'],fps=24,frames=721,collections=len(d.collections),cameras=5,paths=info['n'],
   checkedVertices=n,maxError_m=greatest,maxError_ms=dv,presentation=normal)
def main():
 a=argparse.ArgumentParser(description=__doc__)
 a.add_argument('--check',action='store_true');a.add_argument('--render',action='store_true')
 a.add_argument('--publish',action='store_true')
 o=a.parse_args()
 TEMP.parent.mkdir(exist_ok=True)
 if not o.check:create(TEMP)
 report=check(TEMP,o.render)
 if o.publish:
  if DEST.exists():
   old=json.loads((D/'logs/Air.json').read_text());assert sha(DEST)==old['sha256'],'Edited work stays intact'
  part=DEST.with_suffix('.pending')
  shutil.copyfile(TEMP,part);assert sha(part)==report['sha256'];part.replace(DEST)
  (D/'logs/Air.json').write_text(json.dumps(report,indent=1,ensure_ascii=False))
 print('Verified',report['sha256'])
if __name__=='__main__':main()

