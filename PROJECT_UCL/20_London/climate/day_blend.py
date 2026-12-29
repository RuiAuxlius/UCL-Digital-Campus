"""Quad Clock. Field Lab result as a portable Blender animation.
Contains no frame handler and does not need permission to run Python.
"""
import sys,os,json,math,hashlib
from pathlib import Path
import numpy as np
from clock_face import TEX,sha,L,C,D,W,H
import bpy,clock_preview
from mathutils import Vector,Quaternion
DEST=L.parent/'17_Exports/London/Workshop/Quad Clock.blend'
FINAL=DEST
REPORT=L/'logs/Quad_Clock.json'
if '--build' in sys.argv:DEST=L/'tmp/Check clock'/FINAL.name
TIMES=range(1,1154,24)
def prop(f):return json.loads(f.read_text())
def metadata():
 a=prop(L/'observatory/audit.json')['domain']
 b=prop(L/'logs/clock_face.json')
 assert a['sources']['series.bin']==b['source']
 return a,b
def field(a):
 n=a['samples']
 h=a['horiz']
 pp=np.fromfile(D/'points.bin',dtype='<i2').reshape(n,8)
 xyz=pp[:,:3].astype('f4')*.01
 material=pp[:,4].astype('u2').astype('u1')
 angle=pp[:,3].astype('u2').astype('f4')*(2*math.pi/65533.)
 v=np.linalg.norm(pp[:,5:8].astype('f4'),axis=1)/256.
 dose=np.fromfile(D/'dose.bin',dtype='<f4').reshape(n,4)[:,0]
 fac=pp[:,3].astype('u2')!=65535
 assert not fac[:h].any() and fac[h:].all()
 t=np.zeros_like(xyz);z=np.zeros_like(xyz)
 t[:h,0]=.25025;z[:h,1]=.25025
 t[h:,0]=-np.sin(angle[h:]);t[h:,1]=np.cos(angle[h:])
 t[h:]*=(.2492/np.max(abs(t[h:,:2]),axis=1))[:,None]
 z[h:,2]=.24932
 coords=np.stack((xyz-t-z,xyz+t-z,xyz+t+z,xyz-t+z),axis=1).reshape(-1,3)
 clock_preview.contours(coords,pp[:h],a['width'],a['height'])
 ids=np.arange(n,dtype='i4')
 uv=np.stack(((ids%W+.5)/(7*W),(ids//W+.5)/(7*H)),axis=1).astype('f4')
 return coords,uv,material,v,dose
def build_faces(group,name,start,end,arrays):
 coords,uv,material,v,dose=arrays
 count=end-start
 me=bpy.data.meshes.new(name)
 me.vertices.add(count*4)
 me.vertices.foreach_set('co',coords[start*4:end*4].ravel())
 me.loops.add(count*4);me.loops.foreach_set('vertex_index',np.arange(count*4,dtype='i4'))
 me.polygons.add(count);me.polygons.foreach_set('loop_start',np.arange(0,4*count,4,dtype='i4'))
 me.update(calc_edges=True)
 assert not me.validate(clean_customdata=False)
 mapping=me.uv_layers.new(name='Cell',do_init=False)
 mapping.uv.foreach_set('vector',np.repeat(uv[start:end],4,axis=0).ravel())
 for k,ty,arr in [('Sample index','INT',np.arange(start,end,dtype='i4')),
                    ('Assembly','INT',material[start:end].astype('i4')),('Wind speed', 'FLOAT',v[start:end]),('Daily exposure','FLOAT',dose[start:end])]:
  attr=me.attributes.new(k,ty,'FACE')
  attr.data.foreach_set('value',np.ascontiguousarray(arr))
 clock_preview.active(me)
 ob=bpy.data.objects.new(name,me)
 ob['First sample']=start;ob['Last sample']=end-1
 group.objects.link(ob)
 return ob
def linear(owner):
 if not owner.animation_data:return
 for l in owner.animation_data.action.layers:
  for s in l.strips:
   for b in s.channelbags:
    for c in b.fcurves:
     for k in c.keyframe_points:k.interpolation='LINEAR'
def camera(collection,name,eye,target,scale):
 d=bpy.data.cameras.new(name);d.type='ORTHO';d.ortho_scale=scale
 d.clip_start=.02;d.clip_end=1100.
 ob=bpy.data.objects.new(name,d);collection.objects.link(ob)
 ob.location=eye;ob.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
 return ob

PALETTES=[
 ('Exterior temperature • °C',9.,43.,'16355f 187e9a 64b7bd c1d5cc f0d495 e89657 c8573c 9a2442'),
 ('Incident shortwave • W/m²',0.,980.,'1c2941 364362 6b5073 a95c65 e78753 ffb968 ffe690 fffbe4'),
 ('Through the rear face • W/m²',-9.,9.,'20356c 18628e 679ec3 99c5dc d6ded1 f7cf93 e7985d d0553e 8e2735'),
 ('Air speed • m/s',0.,8.,'102a40 194967 13777e 33a49b 95c589 e9d278 f89b57 e35033'),
 ('Day integral • kWh/m²',0.,8.,'172639 264b68 356477 628782 a7b888 ebd27d f4b958 f38746 df4837')]
def srgb(hex):
 def sr(x):return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
 return *(sr(s/255.) for s in bytes.fromhex(hex)),1.
def shader(image):
 ng=bpy.data.node_groups.new('Quad daylight   /   read time & sample','ShaderNodeTree')
 for title,*r in PALETTES:ng.interface.new_socket(name=title,in_out='OUTPUT',socket_type='NodeSocketColor')
 conn=ng.links.new
 def put(k,x,y,name):
  n=ng.nodes.new('ShaderNode'+k if k!='NodeGroupOutput' else k)
  n.location=(x,y);n.label=name;n.name=name
  return n
 def feed(socket,value):
  if isinstance(value,(float,int)):socket.default_value=value
  else:conn(value,socket)
 def calc(kind,a,b,x,y):
  n=put('Math',x,y,kind);n.operation=kind
  feed(n.inputs[0],a);feed(n.inputs[1],b)
  return n.outputs[0]
 result=put('NodeGroupOutput',1480,200,'Field layers')
 clock=put('Value',-2130,0,'UTC · half-hour index')
 for frame,value in ((1,0.),(1153,48.)):
  clock.outputs[0].default_value=value
  clock.outputs[0].keyframe_insert('default_value',frame=frame)
 linear(ng)
 t=clock.outputs[0];a=calc('FLOOR',t,0,-1920,380);fraction=calc('FRACT',t,0,-1920,135)
 b=calc('MINIMUM',calc('ADD',a,1.,-1920,-165),48.,-1740,-165)
 addresses=put('UVMap',-810,5,'Cell addresses');addresses.uv_map='Cell'
 def texture(index,y,key):
  edge=calc('DIVIDE',index,7.,-1550,y)
  dx=calc('FRACT',edge,0,-1340,y+60)
  dy=calc('DIVIDE',calc('FLOOR',edge,0,-1340,y-200),7.,-1150,y-200)
  offset=put('CombineXYZ',-947,y,key+' offset');feed(offset.inputs[0],dx);feed(offset.inputs[1],dy)
  vector=put('VectorMath',-693,y,key+' address');vector.operation='ADD'
  conn(addresses.outputs[0],vector.inputs[0]);conn(offset.outputs[0],vector.inputs[1])
  tex=put('TexImage',-480,y,key);tex.image=image;tex.interpolation='Closest';tex.extension='CLIP'
  conn(vector.outputs[0],tex.inputs[0])
  return tex.outputs[0]
 before=texture(a,526,'Prior');after=texture(b,-282,'Next')
 blend=put('MixRGB',-110,276,'Between half hours')
 for j,u in enumerate((fraction,before,after)):conn(u,blend.inputs[j])
 extract=put('SeparateXYZ',90,278,'Normalised physical data')
 conn(blend.outputs[0],extract.inputs[0])
 components=[extract.outputs[0],extract.outputs[2],extract.outputs[1]]
 for j,attr in enumerate(('Wind speed','Daily exposure')):
  tag=put('Attribute',125,-202-265*j,attr);tag.attribute_name=attr;components.append(tag.outputs['Fac'])
 for j,((title,low,high,colors),v,factor,sub)in enumerate(zip(PALETTES,components,[102.4,2048.,256.,1.,1.],[20.,0.,128.,0.,0.])):
  y=680-j*315
  k=put('MapRange',630,y,title)
  k.clamp=True
  feed(k.inputs[0],v);feed(k.inputs[1],(low+sub)/factor);feed(k.inputs[2],(high+sub)/factor)
  ramp=put('ValToRGB',890,y,title+' · display');lane=ramp.color_ramp
  lane.elements.remove(lane.elements[1]);colors=colors.split()
  for i,h in enumerate(colors):
   at=lane.elements[0]if i==0 else lane.elements.new(i/(len(colors)-1))
   at.color=srgb(h)
  conn(k.outputs[0],ramp.inputs[0]);conn(ramp.outputs[0],result.inputs[j])
 return ng

def coat(ng,j):
 title=PALETTES[j][0]
 m=bpy.data.materials.new(title);m.use_nodes=True
 nt=m.node_tree;nt.nodes.clear()
 clock=nt.nodes.new('ShaderNodeGroup');clock.node_tree=ng;clock.location=(-338,70);clock.width=305
 em=nt.nodes.new('ShaderNodeEmission');em.location=(85,70)
 out=nt.nodes.new('ShaderNodeOutputMaterial');out.location=(305,70)
 nt.links.new(clock.outputs[j],em.inputs[0]);nt.links.new(em.outputs[0],out.inputs[0])
 return m
def config(s,hero,j,desc):
 s.world=bpy.data.worlds.new('Air   /   '+s.name)
 s.world.color=srgb('101820')[:3]
 s.render.engine='CYCLES';s.cycles.samples=4;s.cycles.use_denoising=False;s.cycles.max_bounces=1
 s.render.resolution_x=3840;s.render.resolution_y=2160;s.render.resolution_percentage=100
 s.render.image_settings.file_format='PNG';s.render.fps=24
 s.render.image_settings.color_mode='RGB'
 s.view_settings.view_transform='Standard'
 s.view_settings.look='None'
 s.frame_start=1;s.frame_end=1153
 s.render.filepath='//Clock/'+str(j+1)+'/f'
 s.camera=hero
 s['Layer']=PALETTES[j][0];s['Scale min']=PALETTES[j][1];s['Scale max']=PALETTES[j][2]
 s['Day']=desc['date'];s['Local time']='UTC · summer London +1 hour'
 s['Model']=desc['scene'];s['Source SHA-256']=desc['source']
 s['Solver steps']=desc['wind_steps']
 for idx,f in enumerate(TIMES):
  s.timeline_markers.new('%02d:%02d UTC'%(idx//2,30*(idx%2)),frame=f)
 s.frame_set([721,625,840,721,721][j])
def guide(a):
 d=bpy.data.texts.new('00   •   Quad Clock    /    使用说明')
 d.write("""QUAD CLOCK      /      FIELD LAB                                 22 JUNE 2026
University College London   ·   Main Quadrangle

Three weather layers play a numerical day from 00:00 to 24:00 UTC.
Choose the Scene at the top right and press Space. In Solid, a Geometry Nodes
modifier reads the same field as the Cycles shader, at the active frame.
01  External surface temperature   /   9 to 43 °C
02  Incident shortwave radiation   /   0 to 980 W/m²
03  Rear heat flux, inward positive   /   −9 to +9 W/m²
04  Wind speed at the air probes   /   0 to 8 m/s, fixed mean
05  Integrated shortwave   /   0 to 8 kWh/m², fixed daily total

右上角选择场景。用空格播放或拖动时间线。实体视图的几何节点与渲染材质读取同一张数据图。
若手动关闭预览修改器，请按 Z 选择渲染视图。
01 外表温度。02 短波辐照。03 朝室内或深土为正的背面热流。
04 是求解末段的平均风速。05 是全天总量。最后两层保持静止。
每个时间标记对应一次完整记录。间隔按线性插值显示。
本项目只读取已求解的表面样本。如需更改边界条件，请使用 Field Lab。
场景中每一个小面都有唯一 Sample index，与观测台和导出表格逐项对应。
看不到屋檐下方或窗洞内部时，请回到主建筑工程查看完整几何。

Frame 1 = 00:00, 577 = 12:00, 1153 = 24:00 UTC. Interpreted envelope
materials and prescribed indoor boundary. No measurements inside rooms.
Please see 20_London/climate/README.md and observatory/audit.json.

""")
 d.write('Source   '+a['source']+'\n'+str(a['samples'])+' positions   /   '+str(a['facets'])+' wall positions\n')
 d.write('Derived geometry © OpenStreetMap contributors · Environment Agency · OS Open Data\n')

def build():
 a,b=metadata();assert sha(TEX)==b['sha256']
 bpy.ops.wm.read_factory_settings(use_empty=True)
 image=bpy.data.images.load(str(TEX))
 image.name='Linear RGB    /    49 snapshots    /    UCL'
 image.colorspace_settings.name='Non-Color';image.use_half_precision=False
 assert tuple(image.size)==(W*7,H*7)
 image.pack();image.filepath='//Clock/Solar clock.png'
 ng=shader(image)
 arrays=field(a);obs=a['horiz']
 rig=bpy.data.collections.new('20    /    Reading positions')
 hero=camera(rig,'A    /    Both wings',(-29.,-175.,143.),(1.,-11.,5.),171)
 camera(rig,'B    /    Gower Street',(10.,-243.,100.),(1.,-14.,7.5),124)
 camera(rig,'C    /    Plan',(0.,.0001,302.),(0.,.0002,0.),345.)
 camera(rig,'D    /    At the portico',(37.,-66.,50.),(1.,4.,12.),79.)
 for j,(k,*_) in enumerate(PALETTES):
  title='%02d    /    %s'%(j+1,k)
  mat=coat(ng,j)
  if j==0:
   root=bpy.context.scene;s=root;s.name=title
  else:s=bpy.data.scenes.new(title)
  col=bpy.data.collections.new(title);s.collection.children.link(col);s.collection.children.link(rig)
  if j==0:
   base=[build_faces(col,'01    /    Top samples',0,obs,arrays),
         build_faces(col,'02    /    Wall samples',obs,a['samples'],arrays)]
   for ob in base:ob.data.materials.append(mat)
  else:
   for ob in base:
    item=bpy.data.objects.new(ob.name.split('    /    ')[1]+'  •  '+title,ob.data);col.objects.link(item)
    for key in ('First sample','Last sample'):item[key]=ob[key]
    item.material_slots[0].link='OBJECT';item.material_slots[0].material=mat
  clock_preview.attach(list(col.objects),j,image,PALETTES[j],srgb)
  config(s,hero,j,a)
  s.frame_set(721)
 guide(a)
 bpy.context.window.scene=root
 for screen in bpy.data.screens:
  for area in screen.areas:
   v=area.spaces.active
   if area.type=='VIEW_3D':
    v.overlay.show_overlays=False;v.region_3d.view_perspective='CAMERA';v.clip_end=2000.
    v.shading.type='SOLID';v.shading.light='FLAT';v.shading.color_type='VERTEX'
    v.shading.background_type='WORLD';v.shading.show_cavity=False;v.shading.show_shadows=False;v.shading.show_specular_highlight=False
   if area.type=='TEXT_EDITOR':v.text=bpy.data.texts.get('00   •   Quad Clock    /    使用说明')
 DEST.parent.mkdir(exist_ok=True,parents=True)
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(DEST),compress=True)
 print('Quad Clock',DEST.stat().st_size,sha(DEST),flush=True)
def check(render=False):
 a,b=metadata()
 bpy.ops.wm.open_mainfile(filepath=str(DEST),load_ui=False,use_scripts=False)
 levels=sorted(bpy.data.scenes,key=lambda s:s.name)
 assert not bpy.data.libraries
 imgs=[p for p in bpy.data.images if p.source=='FILE']
 assert len(levels)==5 and len(imgs)==1
 im=imgs[0]
 assert im.packed_file and im.colorspace_settings.name=='Non-Color'
 assert hashlib.sha256(im.packed_file.data).hexdigest()==b['sha256']
 ng=next(n for n in bpy.data.node_groups if 'Quad daylight'in n.name)
 step=ng.nodes['UTC · half-hour index'].outputs[0]
 pos=[int(x['i']) for x in a['stations'].values()]+[0,a['horiz']-1,a['horiz'],a['samples']-1]
 src=np.memmap(D/'series.bin',mode='r',dtype='<i2',shape=(49,a['samples'],3))
 measured=0
 high=np.zeros(3);delta=0
 for i in range(49):
  for k in pos:
   x=k%W+W*(i%7);y=k//W+H*(i//7);p=(x+y*7*W)*4
   c=np.asarray(im.pixels[p:p+3])
   m=c*np.array((102.4,256.,2048.))-np.array((20.,128.,0.))
   rv=src[i,k]*np.array((.01,.01,.1))
   high=np.maximum(high,abs(m-rv))
   measured+=1
 print('Packed comparison',measured,high,flush=True)
 assert np.all(high<np.array([.002,.003,.02]))
 reads=0
 preview_count=0;preview_error=0
 for j,s in enumerate(levels):
  bpy.context.window.scene=s
  assert s.render.engine=='CYCLES' and len(s.timeline_markers)==49 and s.frame_end==1153
  assert s['Source SHA-256']==a['source']
  assert s.camera and len([o for o in s.objects if o.type=='CAMERA'])==4
  objects=[o for o in s.objects if o.type=='MESH']
  assert len(objects)==2 and sum(len(o.data.polygons)for o in objects)==a['samples']
  for o in objects:
   assert o.active_material.name==PALETTES[j][0]
   assert o.data.uv_layers.get('Cell') and o.data.attributes.get('Wind speed')
  for f in [1,11,97,285,577,811,1134,1153]:
   s.frame_set(f);delta=max(delta,abs(step.default_value-(f-1)/24.))
   reads+=1
   dg=bpy.context.evaluated_depsgraph_get()
   for o in objects:
    n=len(o.data.polygons);lo=o['First sample']
    assert o['Last sample']==lo+n-1 and o.data.attributes['Sample index'].data[0].value==lo
    cells=sorted(set([k-lo for k in pos if lo<=k<lo+n]+np.linspace(0,n-1,32).round().astype(int).tolist()))
    err=clock_preview.evaluate(dg,o,cells,src,j,f,PALETTES[j],srgb)
    preview_error=max(preview_error,err);preview_count+=len(cells)
    assert err<.0029,(s.name,f,o.name,'Solid display RGB',err)
  if render:
   for f in ([97,721] if j<=1 else [721]):
    s.frame_set(f)
    s.render.threads_mode='FIXED';s.render.threads=4
    s.render.resolution_x=1024;s.render.resolution_y=576;s.cycles.samples=4
    s.render.filepath=str(L/'proofs'/('Clock_%d_%04d.png'%(j+1,f)))
    bpy.ops.render.render(scene=s.name,write_still=True)
 assert delta<.0001,delta
 proof={'file':str(DEST.name),'sha256':sha(DEST),'model':a['source'],'samples':a['samples'],
   'scenes':[s.name for s in levels],'views':4,'marker_count':49,'render_checked':render,
   'solid_rgb_max_error':preview_error,'solid_comparisons':preview_count,'timeline_maximum_error':delta,'timeline_checks':reads,'texture_checks':measured,'maximum_error':high.tolist()}
 report=REPORT
 if DEST!=FINAL:
  if '--publish'in sys.argv:
   if not render:raise ValueError('Please run with --render to verify all five scenes before publication')
   if FINAL.exists() and (not REPORT.exists() or sha(FINAL)!=prop(REPORT)['sha256']):
    raise FileExistsError('The installed version has been edited. The checked build is in '+str(DEST))
   FINAL.parent.mkdir(exist_ok=True,parents=True)
   os.replace(DEST,FINAL)
  else:report=DEST.with_suffix('.json')
 destination=report.with_suffix('.pending')
 destination.write_text(json.dumps(proof,ensure_ascii=False,indent=1))
 os.replace(destination,report)
 print('Checked',proof,flush=True)
if __name__=='__main__':
 if '--build'in sys.argv:build()
 if '--check'in sys.argv:check('--render'in sys.argv)
