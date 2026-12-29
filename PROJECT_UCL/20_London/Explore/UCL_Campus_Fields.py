"""Blender bridge for the Mac field solver.
This file is the source template. Run tools/link_field.py to make the
self-contained script in Explore. The same Python text is packed in the master.
"""
bl_info={"name":"UCL • Campus Fields","author":"Project UCL","version":(1,2,0),
 "blender":(4,3,0),"location":"3D View → Sidebar → UCL","category":"Import-Export",
 "description":"Read Field Lab outputs in local campus metres. Does not replace lighting or source geometry."}
from pathlib import Path
import json,math,sys
import numpy as np
import bpy
from mathutils import Vector
from bpy.props import BoolProperty,FloatProperty,IntProperty,StringProperty,PointerProperty,EnumProperty
from bpy.types import Panel,Operator,PropertyGroup
def state(path):
 p=Path(path)
 if p.is_file():p=p.parent
 scene=json.loads((p/'conditions.json').read_text())
 if scene.get('format')!='UCL.Field.1':raise ValueError('Not a Field Lab state')
 g=scene['grid'];meta=scene['projection']
 a=g['ny'],g['nx'];k=g['nz'],*a
 b=g['h'],g['w']
 binary=p/'state.field'
 with open(binary,'rb')as f:
  if f.read(8)!=b'UCLFLD01':raise ValueError('Bad header')
 pos=8
 def read(dtype,shape):
  nonlocal pos
  n=np.memmap(binary,dtype=dtype,offset=pos,shape=shape,mode='r')
  pos+=n.nbytes
  return n
 top=read('<u2',(*b,5));mask=read('u1',k)
 v=read('<f4',(*k,4))
 panels=read('<f4',(*b,8));fabric=read('<f4',(*b,8));sky=read('<f4',b);day=read('<f4',(*b,4))
 if binary.stat().st_size!=pos:raise ValueError('Unexpected file length')
 ox,oy=meta['bottom_left_xy']
 def axis(i,dim,scale):
  return np.arange(g[dim],dtype='f8')*g[scale]+.5*g[scale]+i
 entries={'x':axis(ox,'nx','dx'),'y':axis(oy,'ny','dx'),'z':axis(0,'nz','dx'),
 'surface_x':axis(ox,'w','ds'),'surface_y':axis(oy,'h','ds'),
 'roof_cm':top[:,:,0],'tree_cm':top[:,:,1],'material':top[:,:,2],'base_cm':top[:,:,3],'clear_to_cm':top[:,:,4],
 'mask':mask,'v_xyz_ms':v[...,:3],'density_ratio':v[...,3],'T_C':fabric,'sky_view':sky}
 names=['direct','diffuse','shortwave','beam_fraction','surface_C','inside_flux','outside_flux','h_conv']
 for j,key in enumerate(names):entries[key]=panels[...,j]
 if scene['state']['day_progress']==scene['state']['day_intervals']:
  for j,key in enumerate(('beam_hours','effective_hours','daily_kWhm2','beam_kWhm2')):
   entries[key]=day[...,j]
 walls=scene.get('facades',{});count=int(walls.get('samples',0))
 if count:
  if not 0<count<=1_700_000 or walls['format']!='UCLWLL01':raise ValueError('Unsupported façade table')
  if not np.isclose(float(walls['step_m']),g['dx']*.5):raise ValueError('Wall spacing does not match the air field')
  binary=p/'facades.field'
  if binary.stat().st_size!=8+count*116:raise ValueError('Wrong wall data length')
  with open(binary,'rb')as f:
   if f.read(8)!=b'UCLWLL01':raise ValueError('Wrong wall table signature')
  pos=8
  geom=read('<f4',(count,8));sheet=read('<f4',(count,8));therm=read('<f4',(count,8))
  skyface=read('<f4',(count,));integral=read('<f4',(count,4))
  if pos!=binary.stat().st_size:raise ValueError('Unexpected wall file length')
  entries.update(wall_xyz=geom[:,:3],wall_angle=geom[:,3],wall_clearance_m=geom[:,4],
   wall_material=geom[:,5],wall_mesh_material=geom[:,6],wall_mesh=geom[:,7],
   wall_T_C=therm,wall_sky_view=skyface)
  for j,key in enumerate(names):entries['wall_'+key]=sheet[:,j]
  if 'beam_hours'in entries:
   for j,key in enumerate(('beam_hours','effective_hours','daily_kWhm2','beam_kWhm2')):
    entries['wall_'+key]=integral[:,j]
 return scene,entries
def packet(file):
 p=Path(file)
 if p.is_file():p=p.parent
 f=p/'conditions.json'
 if not f.is_file() or not(p/'state.field').is_file():raise ValueError("Choose a data export with conditions.json and state.field")
 if not 100<f.stat().st_size<500_000:raise ValueError('Bad manifest length')
 s=json.loads(f.read_text(encoding="utf-8"))
 g=s['grid'];a=s['projection']
 if s.get('format')!='UCL.Field.1' or s.get('district') not in {'quad','campus','london'}:raise ValueError('Unknown data format')
 if any(g[k]!=v for k,v in dict(nx=256,ny=192,w=1024,h=768).items()) or g['nz'] not in (52,32,28):raise ValueError('Unknown grid')
 if g['dx'] not in (1.,3.,6.) or g['ds']*4!=g['dx']:raise ValueError('Cell size')
 if abs(a['axis_Y_bearing']-55.7)>.01 or abs(a['origin_lat']-51.5246601623)>.00001 or abs(a['origin_lon']+.133696092913)>.00001:
  raise ValueError('The field is not in Quad coordinates')
 if int(s['state']['alarms']):raise ValueError('Divergent field. Reset the solver and export again.')
 if not np.all(np.isfinite([*a['bottom_left_xy'],*s['sun']['toward_local']])):raise ValueError('Non-finite transform')
 return state(p)
SCALES={'Wind':[0x102a40,0x194967,0x13777e,0x33a49b,0x95c589,0xe9d278,0xf89b57,0xe35033],
 'Thermal':[0x1e3960,0x227e9a,0x6eb8be,0xc1d5cc,0xf0d495,0xe89657,0xc8573c,0x9a2442],
 'Solar':[0x263047,0x484365,0x84516d,0xba6265,0xe98253,0xf7ae54,0xf9d87d,0xfff4c3],
 'Balance':[0x135b97,0x559ac2,0x99c7d3,0xd6e0dd,0xeae2ca,0xf0b970,0xdea580,0xaa3030]}
MODES={
 'arrows':('Local velocity • 箭头','m/s','Wind',0.,7.),
 'traces':('3D streamlines • 流线','m/s','Wind',0.,7.),
 'speed':('Wind slice • 风速','m/s','Wind',0.,7.),
 'rise':('Vertical velocity • 垂直速度','m/s','Balance',-2.,2.),
 'shortwave':('Shortwave • 短波辐照','W/m²','Solar',0.,1000.),
 'daily_kWhm2':('Daily irradiation • 日积算','kWh/m²','Solar',0.,7.5),
 'effective_hours':('Beam duration • 等效日照','h','Solar',0.,16.),
 'surface_C':('Surface • 表面温度','°C','Thermal',0.,40.),
 'inside_flux':('Back face • 内向传热','W/m²','Balance',-35.,35.),
 'h_conv':('Convection • 换热系数','W/(m²·K)','Wind',0.,36.),
 'sky_view':('Sky view • 天空可视率','fraction','Solar',0.,1.)}
# Vertical probes are separate data sets. Never project a thermal roof
# reading onto a wall, even when a legacy export lacks the new sidecar.
for k in ('shortwave','daily_kWhm2','effective_hours','surface_C','inside_flux','h_conv','sky_view'):
 label,unit,ramp,lo,hi=MODES[k]
 MODES['wall_'+k]=('立面 · '+label.split(' • ')[-1],unit,ramp,lo,hi)
def bounds(s,key):
 lo,hi=MODES[key][3:]
 a=s['forcing']
 if key in ('speed','traces','arrows'):hi=max(2.,round(a['wind_10m_ms']*1.5))
 if key in ('surface_C','wall_surface_C'):lo=a['outside_C']-7.;hi=lo+30.
 return lo,hi
def colour(s,key,v):
 lo,hi=bounds(s,key)
 col=np.asarray(SCALES[MODES[key][2]],dtype='u4')
 a=((col[:,None]>>np.asarray([16,8,0],dtype='u4'))&255)/255.
 t=np.linspace(lo,hi,len(a))
 out=np.ones((len(v),4),'f4')
 for k in range(3):out[:,k]=np.interp(v,t,a[:,k])
 return out
def normals(t):
 ref=np.zeros_like(t)
 take=np.abs(t[:,2])<.925
 ref[take,2]=1;ref[~take,1]=1
 a=np.cross(t,ref);a/=np.linalg.norm(a,axis=-1,keepdims=True).clip(1e-6)
 return a,np.cross(t,a)
def ring(r,n,a,b):
 q=np.arange(n,dtype='f4')*(math.tau/n)
 return (a[:,None]*np.cos(q)[:,None]+b[:,None]*np.sin(q)[:,None])*r
def gridz(m,q,z):
 # Nearest actual lattice centre. Z in this display is relative to the quad.
 dx=m['grid']['dx'];k=int(np.clip(math.floor(z/dx),0,len(q['z'])-1))
 return k,float(q['z'][k])
def arrows(m,q,z,stride):
 k,actual=gridz(m,q,z);step=max(2,stride)
 j,i=np.mgrid[0:len(q['y']):step,0:len(q['x']):step]
 vec=q['v_xyz_ms'][k,j,i]
 speed=np.linalg.norm(vec,axis=-1);take=(q['mask'][k,j,i]!=255)&(speed>.05)
 x=q['x'][i[take]];y=q['y'][j[take]]
 starts=np.stack((x,y,np.full(len(x),actual)),axis=-1).astype('f4')
 v=speed[take];u=vec[take]/v[:,None]
 span=m['grid']['dx']*step
 # Keep the tail centred on the measurement point.
 d=(.21+.62*np.clip(v/max(m['forcing']['wind_10m_ms']*1.45,1.),0,1))[:,None]*span
 a,b=normals(u);n=6
 sides=ring(.025*span,n,a,b);p=starts+.63*u*d
 points=[starts[:,None]+sides,p[:,None]+sides,p[:,None]+3.035*sides,(starts+u*d)[:,None]]
 # Flat end + annular shoulder + cone. Reuse vertices so the arrow is closed.
 faces=[]
 for r in range(n):
  h=(r+1)%n
  faces+=[[r,h,n+h],[n+h,n+r,r],[n+r,n+h,2*n+h],[2*n+h,2*n+r,n+r],[2*n+r,2*n+h,3*n]]
 for r in range(1,n-1):faces.append([0,r+1,r])
 ind=np.asarray(faces,'i4')[None]+np.arange(len(v),dtype='i4')[:,None,None]*(3*n+1)
 return np.concatenate(points,axis=1).reshape(-1,3),ind.reshape(-1,3),np.repeat(v,3*n+1),actual,len(v)
def sample(m,q,p):
 g=m['grid'];dx=g['dx'];o=np.asarray([*m['projection']['bottom_left_xy'],0.],dtype='f4')
 w=(p-o)/dx;n=np.asarray([g['nx'],g['ny'],g['nz']],dtype='i4')
 ids=np.clip(np.floor(w).astype('i4'),0,n-1)
 ok=np.all((w>=0)&(w<n),axis=1)&(q['mask'][ids[:,2],ids[:,1],ids[:,0]]!=255)
 # Do not bend a line around an obstacle by treating the opposite side as a neighbour.
 w-=.5;base=np.floor(w).astype('i4');alpha=(w-base).astype('f4')
 out=np.zeros_like(p);tot=np.zeros(len(p),'f4')
 for dz in (0,1):
  for dy in (0,1):
   for di in (0,1):
    b=np.array([di,dy,dz],dtype='i4');idx=np.clip(base+b,0,n-1)
    k,j,i=idx[:,2],idx[:,1],idx[:,0]
    weight=np.prod(np.where(b,alpha,1-alpha),axis=1)*(q['mask'][k,j,i]!=255)
    tot+=weight;out+=weight[:,None]*q['v_xyz_ms'][k,j,i]
 out/=tot[:,None].clip(.0001)
 mag=np.linalg.norm(out,axis=-1);ok&=(mag>.064)&np.isfinite(mag)&(mag<99.)
 return out/mag[:,None].clip(.0001),mag,ok
def traces(m,q,z,stride):
 # Midpoint integration in arc length. These instantaneous streamlines
 # are not trajectories of raindrops, pedestrians, or unsteady air parcels.
 k,level=gridz(m,q,z)
 dx=m['grid']['dx'];step=max(6,stride*2)
 j,i=np.mgrid[1:len(q['y']):step,1:len(q['x']):step]
 x=q['x'][i.ravel()];y=q['y'][j.ravel()]
 p=np.stack((x,y,np.full(len(x),level)),axis=-1).astype('f4')
 dr=.423*dx;r=.047*dx
 n=5;pts=[];vals=[];faces=[]
 u,v,ok=sample(m,q,p);p=p[ok];u=u[ok];v=v[ok]
 prevRing=np.zeros(len(p),'i4');cross=None;count=0;num=0
 ii=np.stack([np.arange(n),np.roll(np.arange(n),-1)],axis=-1).astype('i4')
 for segment in range(68):
  if not len(p):break
  if cross is None:a,b=normals(u)
  else:
   a=cross-u*np.sum(u*cross,axis=-1,keepdims=True)
   axes=np.linalg.norm(a,axis=-1,keepdims=True)
   a/=axes.clip(1e-5);bad=axes[:,0]<.1
   if bad.any():a[bad]=normals(u[bad])[0]
   b=np.cross(u,a)
  rad=r*min(1.,.39+segment/4.,.36+(67-segment)/5.)
  xyz=p[:,None]+ring(rad,n,a,b)
  now=np.arange(len(p),dtype='i4')*n+count
  if segment:
   sides=np.concatenate((prevRing[:,None,None]+ii,now[:,None,None]+ii[:,::-1]),axis=-1)
   faces.append(sides.reshape(-1,4))
  else:num=len(p)
  count+=len(p)*n;pts.append(xyz.reshape(-1,3));vals.append(np.repeat(v,n))
  um,vm,ok1=sample(m,q,p+u*(.5*dr))
  pn=p+um*dr;un,vn,ok2=sample(m,q,pn)
  good=ok1&ok2&(np.sum(un*u,axis=-1)>-.3)
  prevRing=now[good];cross=a[good];p=pn[good];v=vn[good];u=un[good]
 if not faces:raise ValueError("No unobstructed flow at this height")
 return np.concatenate(pts),np.concatenate(faces),np.concatenate(vals),level,num

def wall_tiles(m,q,key,stride,lift):
 if 'wall_xyz'not in q:raise ValueError("此数据没有立面。请在新版 Field Lab 导出庭院或校区。")
 if key not in q:raise ValueError("Wait for the daily integral and export again")
 p=q['wall_xyz'];d=float(m['facades']['step_m']);u=q['wall_angle']
 # Points were scanned along the dominant component of each normal.
 # Decimate on the other horizontal axis and z, never by list order.
 nx=np.cos(u);ny=np.sin(u)
 x,y=m['projection']['bottom_left_xy']
 t=np.where(abs(nx)>=abs(ny),p[:,1]-y,p[:,0]-x)
 ok=(np.floor(t/d).astype('i4')%stride==stride//2)&(np.floor(p[:,2]/d).astype('i4')%stride==stride//2)
 ids=np.flatnonzero(ok)
 if len(ids)==0:raise ValueError("No façade data at this spacing")
 a=nx[ids];b=ny[ids];v=p[ids].copy()
 v[:,0]+=lift*a;v[:,1]+=lift*b
 # Keep sampled values on their own cell, with clear gaps when filtering.
 # No artificial infill of missing windows or corners.
 half=.493*d
 step=half/np.maximum(abs(a),abs(b))
 tangent=np.column_stack((-b*step,a*step,np.zeros(len(ids),'f')))
 dz=np.array((0,0,half),'f')
 verts=np.stack((v-tangent-dz,v+tangent-dz,v+tangent+dz,v-tangent+dz),axis=1)
 return verts.reshape(-1,3),np.arange(4*len(ids),dtype='i4').reshape(-1,4),np.repeat(q[key][ids],4),None,len(ids)
def tiles(m,q,key,z,stride,lift):
 if key.startswith('wall_'):return wall_tiles(m,q,key,stride,lift)
 wind=key in ('speed','rise')
 if wind:
  k,level=gridz(m,q,z)
  field=q['v_xyz_ms'][k]
  value=np.linalg.norm(field,axis=-1)if key=='speed'else field[:,:,2]
  height=np.full_like(value,level);valid=(q['mask'][k]!=255)
  u,v,dx=q['x'],q['y'],m['grid']['dx'];step=1
 else:
  if key not in q:raise ValueError("The daily integral was still being calculated when the file was saved")
  value=q[key];height=q['roof_cm'].astype('f4')*.01+lift
  valid=np.ones_like(value,dtype='?')
  u,v,dx=q['surface_x'],q['surface_y'],m['grid']['ds']
  level=None;step=stride
 # Decimation selects one sample without blending across eaves and roads.
 # Even strides choose the higher coordinate of the two middle pixels.
 start=step//2
 row,col=np.where(valid[start::step,start::step]);row=row*step+start;col=col*step+start
 x=u[col].astype('f4');y=v[row].astype('f4')
 z=height[row,col]
 vals=np.array(value[row,col],copy=True)
 offsets=(np.asarray([[-.5,-.5],[.5,-.5],[.5,.5],[-.5,.5]],dtype='f4')*step-(.5 if step%2==0 else 0.))*dx
 ll=np.stack((x,y),axis=-1)[:,None]+offsets[None]
 xyz=np.empty((len(z),4,3),'f4');xyz[:,:,:2]=ll;xyz[:,:,2]=z[:,None]
 return xyz.reshape(-1,3),np.arange(len(z)*4,dtype='i4').reshape(-1,4),np.repeat(vals,4),level,len(z)
def place_mesh(where,m,key,points,cells,value):
 if not(len(points)and len(cells)) or not(np.all(np.isfinite(value)) and np.all(np.isfinite(points))):raise ValueError("Empty or non-finite data")
 if len(points)!=len(value) or cells.min()<0 or cells.max()>=len(points):raise ValueError("Inconsistent field geometry")
 name="UCL · "+MODES[key][0]+"   "+m['district']
 me=bpy.data.meshes.new(name)
 me.vertices.add(len(points));me.vertices.foreach_set('co',np.ascontiguousarray(points,'f4').ravel())
 me.loops.add(cells.size);me.loops.foreach_set('vertex_index',np.ascontiguousarray(cells,'i4').ravel())
 me.polygons.add(len(cells));me.polygons.foreach_set('loop_start',np.arange(0,cells.size,cells.shape[1],dtype='i4'))
 me.update(calc_edges=True)
 # A numeric point field is retained alongside the display ramp. The
 # unquantised numbers remain available in the Spreadsheet and in GN.
 raw=me.attributes.new('ucl_value','FLOAT','POINT')
 raw.data.foreach_set('value',np.ascontiguousarray(value,'f4').reshape(-1))
 ramp=me.color_attributes.new('ucl_colour','BYTE_COLOR','POINT')
 ramp.data.foreach_set('color_srgb',np.ascontiguousarray(colour(m,key,value),'f4').ravel())
 me.color_attributes.active_color=ramp
 material=bpy.data.materials.new(name);material.use_nodes=True
 nt=material.node_tree;nt.nodes.clear()
 out=nt.nodes.new("ShaderNodeOutputMaterial");out.location=(200,140)
 tag=nt.nodes.new("ShaderNodeVertexColor");tag.layer_name=ramp.name;tag.location=(-370,150)
 light=nt.nodes.new("ShaderNodeEmission");light.location=(-60,125)
 nt.links.new(tag.outputs["Color"],light.inputs["Color"]);nt.links.new(light.outputs[0],out.inputs[0])
 me.materials.append(material)
 obj=bpy.data.objects.new(name,me);where.objects.link(obj)
 obj['quantity']=key;obj['unit']=MODES[key][1];obj['display interval']=list(bounds(m,key));obj['minimum']=float(value.min());obj['maximum']=float(value.max())
 obj['numeric attribute']='ucl_value';obj['origin']='Field Lab '+m['district']
 obj['reference level m']='Main Quad floor'
 obj.visible_shadow=False;obj.visible_glossy=False;obj.visible_diffuse=False
 return obj
def sun_reference(where,s):
 # A disabled angular guide keyed to the same solar vector. A lighting
 # decision remains with the artist. The source solar normal irradiance
 # remains in the properties in physical units.
 beam=Vector(s['sun']['toward_local'])
 if beam.length<.8 or beam.length>1.2:raise ValueError("Invalid sun vector")
 lamp=bpy.data.lights.new("UCL · measured axis",'SUN')
 lamp.angle=math.radians(.533);lamp.energy=0
 lamp['DNI W per m2']=s['forcing']['DNI'];lamp['DHI W per m2']=s['forcing']['DHI']
 ob=bpy.data.objects.new("UCL · Solar direction   /   unlit guide",lamp)
 where.objects.link(ob);ob.hide_render=True;ob.location=Vector((0,-24,2))+beam*23
 ob.rotation_euler=beam.to_track_quat('Z','Y').to_euler()
 ob['Azimuth from true north']=s['sun']['bearing_deg'];ob['Altitude deg']=s['sun']['altitude_deg']
 return ob
def build(scene,path,key='arrows',z=None,stride=2,lift=.085,orient=False,enabled=True):
 if key not in MODES or stride not in (1,2,4,8):raise ValueError('Unsupported field configuration')
 m,q=packet(path);g=m['grid']
 if z is None:z=g['plane_centre_m']
 if key=='arrows':result=arrows(m,q,z,stride)
 elif key=='traces':result=traces(m,q,z,stride)
 else:result=tiles(m,q,key,z,stride,lift)
 xyz,cells,value,level,n=result
 group=bpy.data.collections.new("70 Field Lab   /   "+MODES[key][0]+" · "+m['district'])
 try:
  obj=place_mesh(group,m,key,xyz,cells,value)
  obj["Samples or seeds"]=int(n)
  if level is not None:obj["Centre or seed z"]=float(level)
  else:obj["Display offset m"]=float(lift)
  group['Input conditions']=json.dumps({k:v for k,v in m.items()if k!='assembly'},ensure_ascii=False)
  group['Source folder']=str(path);group['Survey']='Independent simulation, not a measured observation'
  if orient:sun_reference(group,m)
  group.hide_render=not enabled
  scene.collection.children.link(group)
 except BaseException:
  for ob in list(group.objects):bpy.data.objects.remove(ob,do_unlink=True)
  bpy.data.collections.remove(group)
  raise
 return obj
def probe(path,co):
 m,q=packet(path);g=m['grid'];ox,oy=m['projection']['bottom_left_xy']
 def sub(d):return (int(math.floor((co[1]-oy)/d)),int(math.floor((co[0]-ox)/d)))
 j,i=sub(g['dx']);k,z=gridz(m,q,co[2]);r,c=sub(g['ds'])
 if j<0 or j>=g['ny'] or i<0 or i>=g['nx'] or not(0.<=co[2]<g['dx']*g['nz']):raise ValueError('Move the 3D cursor inside the air domain')
 v=q['v_xyz_ms'][k,j,i];mag=float(np.linalg.norm(v))
 result=[
  f"Z {z:.2f} m · "+(f"{mag:.2f} m/s   W {v[2]:+.2f}"if q['mask'][k,j,i]!=255 else 'solid'),
  f"Roof / ground {float(q['roof_cm'][r,c])*.01:.2f} m",
  f"{q['surface_C'][r,c]:.2f} °C   {q['shortwave'][r,c]:.1f} W/m²",
  f"Back {q['inside_flux'][r,c]:+.2f} W/m²",
  f"SVF {q['sky_view'][r,c]:.3f}"]
 if 'wall_xyz'in q:
  xyz=q['wall_xyz'];dist=np.linalg.norm(xyz-np.asarray(co,'f'),axis=1)
  h=int(np.argmin(dist))
  if dist[h]<=1.88*g['dx']:
   result.extend([f"立面 {h}   Δ {dist[h]:.2f} m",f"{q['wall_surface_C'][h]:.2f} °C    {q['wall_shortwave'][h]:.1f} W/m²",f"背面 {q['wall_inside_flux'][h]:+.2f} W/m²"])
 return result
class UCLFieldState(PropertyGroup):
 directory:StringProperty(name='数据目录',description='Folder containing state.field and conditions.json',subtype='DIR_PATH')
 mode:EnumProperty(name='物理量',items=[(k,v[0],v[1])for k,v in MODES.items()],default='arrows')
 step:EnumProperty(name='图层采样',items=[(str(i),'1 / '+str(i),'Every '+str(i)+' cells along each axis')for i in (1,2,4,8)],default='4')
 plane:FloatProperty(name='Z / m',min=0,max=168,default=1.5,description='Local metre height, nearest lattice centre')
 lift:FloatProperty(name='抬高 / m',min=0,max=2,default=.085,description='Display offset, not a solver input')
 sun:BoolProperty(name='添加太阳方向参考',default=False,description='Zero-strength Sun guide using this UTC snapshot')
 render:BoolProperty(name='渲染时可见',default=False)
 readings:StringProperty(name="Probe",default='')
class UCL_OT_Field(Operator):
 bl_idname="ucl_field.add";bl_label="叠加数据";bl_description="Add a new 3D result layer. Original model remains intact";bl_options={'REGISTER','UNDO'}
 def execute(self,context):
  s=context.scene;q=s.ucl_lab
  try:
   obj=build(s,bpy.path.abspath(q.directory),q.mode,q.plane,int(q.step),q.lift,q.sun,q.render)
  except Exception as err:self.report({'ERROR'},str(err));return {'CANCELLED'}
  self.report({'INFO'},f"{obj.name} · {len(obj.data.polygons):,} faces")
  return {'FINISHED'}
class UCL_OT_Read(Operator):
 bl_idname="ucl_field.probe";bl_label="读取 3D 游标处数据"
 def execute(self,context):
  s=context.scene;q=s.ucl_lab
  try:q.readings="\n".join(probe(bpy.path.abspath(q.directory),tuple(s.cursor.location)))
  except Exception as err:self.report({'ERROR'},str(err));return {'CANCELLED'}
  return {'FINISHED'}
class UCL_PT_Board(Panel):
 bl_space_type="VIEW_3D";bl_region_type="UI";bl_category="UCL";bl_label="Field Lab  /  校园微气候"
 def draw(self,context):
  s=context.scene;q=s.ucl_lab;t=self.layout
  t.prop(q,'directory');t.prop(q,'mode')
  if q.mode in ('arrows','traces','speed','rise'):t.prop(q,'plane')
  else:t.prop(q,'lift')
  if q.mode not in ('rise','speed'):t.prop(q,'step')
  if q.mode.startswith('wall_'):t.label(text='立面 1/1 保留全部样点',icon='INFO')
  t.prop(q,'sun');t.prop(q,'render')
  t.operator("ucl_field.add",icon='MESH_GRID')
  t.label(text="Solid → Color → Attribute",icon='COLOR')
  t.separator();t.operator("ucl_field.probe",icon='PIVOT_CURSOR')
  for row in q.readings.splitlines():t.label(text=row)
CLASSES=(UCLFieldState,UCL_OT_Field,UCL_OT_Read,UCL_PT_Board)
def register():
 if hasattr(bpy.types.Scene,'ucl_lab'):return
 for c in CLASSES:bpy.utils.register_class(c)
 bpy.types.Scene.ucl_lab=PointerProperty(type=UCLFieldState)
def unregister():
 if hasattr(bpy.types.Scene,'ucl_lab'):del bpy.types.Scene.ucl_lab
 for c in reversed(CLASSES):bpy.utils.unregister_class(c)
if __name__=='__main__':register()

