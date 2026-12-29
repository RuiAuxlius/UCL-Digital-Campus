"""Read a single revised study without modifying it. Export the evaluated
geometry with world placement, an index of the physical cameras and neutral
PBR factors. Verify separately after Blender has exited to bound RAM use.
"""
from pathlib import Path
from collections import Counter
import json,os,argparse,tempfile
import numpy as np
from whole16 import read,sha,root,D,io,matrix,primitive,check,L
OUT=root/'Rooms';H=L/'Halls16'
NAMES={'Mezzanine':3001,'Windows':3101,'Circle':3209,'Panel':3303}
def record(p,t):
 f=p.with_suffix('.pending')
 f.write_text(json.dumps(t,indent=1,ensure_ascii=False)+'\n',encoding='utf8')
 f.replace(p)
def meters(bpy,s):
 cam=s.camera
 # The depsgraph evaluates only the active scene on a background open.
 # These unparented, unscripted still cameras use their channel matrices.
 assert cam.parent is None and cam.animation_data is None
 T=np.array(cam.matrix_basis,dtype="float64")
 rd=s.render
 assert not cam.constraints and cam.data.type=='PERSP' and cam.data.sensor_fit=='HORIZONTAL'
 assert abs(np.linalg.det(T[:3,:3])-1)<.0001
 return dict(title=cam.name.partition('/')[2].strip(),pos=T[:3,3].tolist(),
       right=T[:3,0].tolist(),up=T[:3,1].tolist(),forward=(-T[:3,2]).tolist(),
       focal=cam.data.lens,sensor=cam.data.sensor_width,
       shift=[cam.data.shift_x,cam.data.shift_y],size=[rd.resolution_x,rd.resolution_y])
CREDIT=('HSRD-100 • Digital Reality Lab • https://huggingface.co/datasets/digitalrealitylab/HSRD-100 • '
 'CC BY 4.0 https://creativecommons.org/licenses/by/4.0/ • Mesh repair, posing, costumes, UV reduction and relighting by PROJECT UCL.')
def ticket(part,mesh,tag,slots):
 # 158 x 66 mm, separate printed face above the die-cut core.
 from PIL import Image
 from io import BytesIO
 assert len(slots)==2
 im=next(a.image for a in slots[0].node_tree.nodes if a.type=='TEX_IMAGE' and a.label=='Ink')
 packet=BytesIO()
 with Image.open(BytesIO(bytes(im.packed_file.data)))as img:
  assert img.size==(2528,1056)
  img.convert('RGB').save(packet,format='JPEG',quality=99,subsampling=0)
 ix=part.add('images',dict(name='Overtones • ticket for C8',bufferView=part.blob(packet.getvalue()),mimeType='image/jpeg',
   extras=dict(credit='Original artwork for PROJECT UCL, tools/letterpress16.py',source='Overtones.png')))
 tex=part.add('textures',dict(source=ix));mesh.calc_loop_triangles()
 uv=mesh.uv_layers.active.data;prims=[];count=0
 for j,slot in enumerate(slots):
  vertices={};indices=[]
  for tri in mesh.loop_triangles:
   if tri.material_index!=j:continue
   if tri.area==0:
    part.stats['zeroAreaRemoved']+=1;continue
   for k in tri.loops:
    x,y,z=mesh.vertices[mesh.loops[k].vertex_index].co
    i,l,n=mesh.corner_normals[k].vector.normalized()
    s,t=uv[k].uv;v=(x,z,-y,i,n,-l,s,1.-t)
    if v not in vertices:vertices[v]=len(vertices)
    indices.append(vertices[v])
  v=np.asarray(list(vertices),dtype='<f4')
  attrs=dict(POSITION=part.accessor(v[:,:3],True),NORMAL=part.accessor(v[:,3:6]))
  assert len(vertices)<65535 and len(indices)%3==0
  if j==0:
   attrs.update(TEXCOORD_0=part.accessor(v[:,6:8]))
   block=io.pbr(slot.name,[1.,1.,1.])
   block['pbrMetallicRoughness'].update(baseColorTexture=dict(index=tex),metallicFactor=0.,roughnessFactor=.62)
  else:block=io.pbr(slot.name,list(slot.diffuse_color[:3]))
  part.materials[slot.name]=part.add('materials',block)
  faces=part.accessor(np.array(indices,dtype='<u2'))
  prims.append(dict(attributes=attrs,material=part.materials[slot.name],indices=faces))
  count+=len(indices)//3;part.stats['vertices']+=len(vertices)
 part.stats['triangles']+=count;part.stats['tickets']+=1
 return part.add('meshes',dict(name=tag,primitives=prims)),count
def evaluated(part,mesh,tag,slots):
 # A neutral swatch would render the scanned clothes and skin in flat
 # grey. Preserve the actual corner UVs and diffuse image on those meshes.
 if slots and slots[0] and slots[0].name.startswith('C8 • Ink,'):return ticket(part,mesh,tag,slots)
 if not any(m and m.name.startswith('Twill • ') for m in slots):return primitive(part,mesh,tag,slots)
 assert len(slots)==1 and mesh.uv_layers.active is not None,(tag,len(slots))
 mat=slots[0];name=mat.name
 code=name.split('• ')[1][:6];assert code.isdigit()
 def fetch(items,field,n=3,t='<f4'):
  q=np.empty(len(items)*n,t);items.foreach_get(field,q)
  return q.reshape(-1,n)
 mesh.calc_loop_triangles()
 tri=fetch(mesh.loop_triangles,'loops',3,'<i4')
 vi=fetch(mesh.loops,'vertex_index',1,'<i4').ravel()
 xyz=fetch(mesh.vertices,'co')[:,[0,2,1]].copy();xyz[:,2]*=-1.
 n=fetch(mesh.corner_normals,'vector')[:,[0,2,1]].copy();n[:,2]*=-1.
 uv=fetch(mesh.uv_layers.active.data,'uv',2);uv[:,1]=1.-uv[:,1]
 assert len(vi)==len(uv)
 p=xyz[vi[tri]].astype(float)
 ok=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)>0.
 part.stats['zeroAreaRemoved']+=int((~ok).sum())
 tri=tri[ok]
 if not len(tri):return None
 x=np.concatenate([xyz[vi],n,uv],axis=1)[tri.reshape(-1)]
 x[x==0.]=0.
 _,pick,ids=np.unique(np.ascontiguousarray(x).view('V32').ravel(),return_index=True,return_inverse=True)
 arr=x[pick]
 normal=arr[:,3:6];nn=np.linalg.norm(normal,axis=1);assert np.min(nn)>1.e-6
 normal/=nn[:,None]
 attrs=dict(POSITION=part.accessor(arr[:,:3],True),NORMAL=part.accessor(normal),TEXCOORD_0=part.accessor(arr[:,6:8]))
 faces=part.accessor(ids.ravel().astype('<u2'if len(arr)<65535 else'<u4'))
 if code not in part.textures:
  im=next(t.image for t in mat.node_tree.nodes if t.type=='TEX_IMAGE' and t.image is not None)
  assert im.packed_file and im.name.startswith('Wardrobe '+code)
  raw=bytes(im.packed_file.data);assert raw[:2]==b'\xff\xd8'
  view=part.blob(raw)
  ix=part.add('images',dict(name='Wardrobe '+code,bufferView=view,mimeType='image/jpeg',extras={'credit':CREDIT}))
  part.textures[code]=part.add('textures',dict(source=ix))
 if name not in part.materials:
  block=io.pbr(name,[.813]*3)
  block['pbrMetallicRoughness'].update(baseColorTexture=dict(index=part.textures[code]),metallicFactor=0.,roughnessFactor=.738)
  part.materials[name]=part.add('materials',block)
 part.stats['triangles']+=len(tri);part.stats['vertices']+=len(arr);part.stats['dressed']+=1
 p=dict(attributes=attrs,material=part.materials[name],indices=faces)
 return part.add('meshes',dict(name=tag,primitives=[p])),len(tri)
def confirm(views,f):
 assert set(views)==set(f['cameras'])
 for i,pose in views.items():
  old=f['cameras'][i]
  item=old if isinstance(old['camera'],str) else old['camera']
  assert np.linalg.norm(np.array(item['eye'])-pose['pos'])<.00021,(i,pose['pos'],item['eye'])
  assert abs(item.get('lens',item.get('angle_mm'))-pose['focal'])<.0009
  if 'basis'in item:
   assert np.max(abs(np.array([pose['right'],pose['up'],-np.array(pose['forward'])]).T-item['basis']))<.00001
   assert np.max(abs(np.array(pose['shift'])-item['shift']))<.00001
def extract(src,label,key,f,target):
 import bpy
 from pressure import wait_for_view,snapshot
 wait_for_view()
 bpy.ops.wm.open_mainfile(filepath=str(src),use_scripts=False,load_ui=False)
 scenes={str(s['Study index']):s for s in bpy.data.scenes}
 assert set(scenes)==set(f['cameras']),list(scenes)
 poses={i:meters(bpy,s) for i,s in sorted(scenes.items())}
 confirm(poses,f)
 s=scenes[str(key)];bpy.context.window.scene=s
 for a in list(scenes.values()):
  if a!=s:bpy.data.scenes.remove(a)
 take=36 if s.frame_end>=36 else 1
 bpy.context.view_layer.update();s.frame_set(take)
 dg=bpy.context.evaluated_depsgraph_get();dg.update()
 print(label,src,take,len(s.objects),snapshot(),flush=True)
 part=io.Part(None,'Bloomsbury','R17_'+label,src.stem)
 fixtures=[]
 for item in dg.object_instances:
  ob=item.object
  if ob.type!='LIGHT'or ob.original.hide_render or not item.show_self:continue
  lamp=ob.data
  if lamp.energy<=.005:continue
  T=np.asarray(item.matrix_world);axis=-T[:3,2];axis/=np.linalg.norm(axis)
  x=getattr(lamp,'size',2*getattr(lamp,'shadow_soft_size',.05))
  y=getattr(lamp,'size_y',x) if getattr(lamp,'shape','')in ('RECTANGLE','ELLIPSE') else x
  fixtures.append(dict(name=ob.name,kind=lamp.type,p=T[:3,3].tolist(),d=axis.tolist(),
           watt=lamp.energy,rgb=list(lamp.color),size=[x,y],angle=getattr(lamp,'spot_size',0.)))
 assert fixtures
 part.info.update(luminaires=fixtures)
 print(len(fixtures),'sources',sum(a['watt']for a in fixtures))
 part.info.update(authoring=src.name,sourceSHA256=f['sha256'],edition='017',frame=take,
    scope='Static evaluated meshes. Nominal metallic, roughness and colour. See source Blender file for moving figures, lights, procedural finishes and photographic cameras.',
    views=poses)
 groups={};meshes={};placements=0;total=0;types=Counter();skipped=Counter()
 for ins in dg.object_instances:
  ob=ins.object;srcob=ob.original
  if ob.type not in ('MESH','CURVE','FONT','SURFACE','META'):continue
  parent=ins.parent.original if ins.is_instance and ins.parent else srcob
  if parent.hide_render or srcob.hide_render or not ins.show_self:skipped['disabled']+=1;continue
  if srcob.name.startswith('Urban bounce') or not srcob.visible_camera or not parent.visible_camera:
   skipped['indirect']+=1;continue
  links=[v.name for v in parent.users_collection if not v.hide_render]
  if not links:skipped['collection']+=1;continue
  group=links[0]
  slots=[m.material for m in ob.material_slots]
  unique=bool(ob.modifiers)or ob.type!='MESH'or bool(getattr(srcob.data,'shape_keys',None))
  identity=(unique,srcob.as_pointer() if unique else srcob.data.as_pointer(),tuple(m.name if m else None for m in slots))
  if identity not in meshes:
   tag=srcob.name if unique else srcob.data.name
   if ob.type=='MESH':meshes[identity]=evaluated(part,ob.data,tag,slots)
   else:
    mesh=ob.to_mesh()
    try:meshes[identity]=primitive(part,mesh,tag,slots)if mesh else None
    finally:ob.to_mesh_clear()
  entry=meshes[identity]
  if not entry:skipped['empty']+=1;continue
  mesh,n=entry
  if group not in groups:groups[group]=part.node(group,0)
  outer,xfm=matrix(ins.matrix_world)
  title=parent.name+' / '+srcob.name if parent!=srcob else srcob.name
  anchor=groups[group]
  if outer:
   anchor=part.node(title+' / Basis',anchor,matrix=outer)
   part.stats['affineParents']+=1
  if xfm==io.IDENTITY:part.node(title,anchor,mesh=mesh)
  else:part.node(title,anchor,mesh=mesh,matrix=xfm)
  placements+=1;total+=n;types[ob.type]+=1
  if placements%4200==0:print(label,placements,total,part.buffer.tell(),snapshot(),flush=True)
 assert placements>1500 and total>500000
 part.info.update(counters=dict(part.stats),collections=sorted(groups),fallbackColours=[])
 if label=='Circle':assert part.stats['tickets']==1
 if label=='Panel':
  # The default value of a linked input is white. The flown panel actually
  # uses a four-stop indigo ramp (tub17.projection). Use its centre at
  # reduced intensity here; the reader restores the whole position ramp.
  field=next(x for x in part.doc['materials']if x['name']=='VF / House   /   Screen')
  field['emissiveFactor']=[.00295,.00261,.01874]
  field['extras']=dict(flown=True,source='tub17.projection',bottom=5.15237,height=3.680477)
 if part.stats.get('dressed'):
  part.doc['asset']['copyright']+=' / '+CREDIT
 if label in ('Mezzanine','Windows'):assert part.stats['dressed']>=5
 part.doc['buffers']=[dict(byteLength=part.buffer.tell())]
 part.write(target)
 return dict(groups=len(groups),placements=placements,expanded=total,kinds=dict(types),skips=dict(skipped),views=poses,frame=take)

def build(label,a):
 f=read(H/(label+'.json'));src=root/f['file']
 assert src.parent==root and src.stat().st_size==f['bytes'] and sha(src)==f['sha256']
 out=OUT/(src.stem+'.glb');side=out.with_suffix('.json')
 temp=OUT/(src.stem+'.next.glb');meta=temp.with_suffix('.json')
 if a.check or a.issue:
  use,anchor=(out,side)if a.check else(temp,meta)
  rec=read(anchor)
  assert rec['source']==f['sha256'] and rec['file']==out.name and rec['sha256']==sha(use)
  confirm(rec["geometry"]["views"],f)
  audit=check(use)
  assert audit['placedTriangles']==rec['geometry']['expanded'] and len(rec['geometry']['views'])==len(f['cameras'])
  if a.issue:
   rec.update(audit=audit);record(meta,rec)
   temp.replace(out);meta.replace(side)
  assert read(side)==rec and rec['audit']==audit and audit['sha256']==rec['sha256']
  print(out.name,audit['bytes'],audit['placedTriangles'],audit['validation'])
  return dict(file=out.name,sha256=audit['sha256'],metadata=sha(side),source=f['sha256'])
 geo=extract(src,label,NAMES[label],f,temp)
 record(meta,dict(source=f['sha256'],file=out.name,sha256=sha(temp),geometry=geo))
 print(temp.name,temp.stat().st_size,geo['expanded'],geo['skips'],flush=True)
def main():
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument('room',nargs='?',choices=NAMES)
 c=ap.add_mutually_exclusive_group();c.add_argument('--issue',action='store_true');c.add_argument('--check',action='store_true')
 a=ap.parse_args();OUT.mkdir(exist_ok=True)
 if a.room:return build(a.room,a)
 if not a.check:ap.error('Choose one scene to prepare or publish.')
 index={name:build(name,a)for name in NAMES}
 record(H/'RoomModels.json',index)
if __name__=='__main__':main()
