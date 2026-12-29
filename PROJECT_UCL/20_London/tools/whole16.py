"""Complete architectural studies from the three evaluated Blender scenes.
The separately issued small GLBs in Workshop are revision layers. These files
also carry the original shells, circulation, furnishings, the pit, and static
readers. Nominal material factors stand in for the procedural shading networks.
No network references. Repeated seats and fittings share their mesh streams.
"""
from pathlib import Path
from collections import Counter
import sys,json,hashlib,struct,math,os,subprocess as sp,shutil,tempfile,argparse
import numpy as np
D=Path(__file__).resolve().parents[1]
L=D/'logs';E=D/'exchange';sys.path.insert(0,str(E))
import exchange_glb as io
import validate as verification
C=np.eye(4,dtype='f8');C[:3,:3]=io.A
root=D.parent/'17_Exports/London/Workshop'
study=root/'Three Halls.blend'
OUT=root/'Three Halls'
AUDIT=L/'Whole16.json'
models=['Student Centre','Jeremy Bentham Room','Bloomsbury Theatre']
def read(path):return json.loads(path.read_text('utf8'))
def sha(f):
 with f.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def snip(v):return round(float(min(1,max(0,v))),6)
def draw(mat):
 rgb=[snip(v)for v in mat.diffuse_color[:3]]
 block=io.pbr(mat.name,rgb)
 sig=block['pbrMetallicRoughness']
 sig.update(metallicFactor=snip(mat.metallic),roughnessFactor=snip(mat.roughness))
 if mat.node_tree:
  bs=mat.node_tree.nodes.get('Principled BSDF')
  if bs:
   em=bs.inputs.get('Emission Strength');col=bs.inputs.get('Emission Color')
   trans=bs.inputs.get('Transmission Weight');alpha=bs.inputs.get('Alpha')
   if em and em.default_value>.002 and col:
    value=em.default_value
    block['emissiveFactor']=[snip(x*min(1.,value))for x in col.default_value[:3]]
   a=sig['baseColorFactor'][3]
   if trans and trans.default_value>.05:a=min(a,max(.105,1.-trans.default_value*.755))
   if alpha and alpha.default_value<.996:a=min(a,max(.02,alpha.default_value))
   if a<1:
    sig['baseColorFactor'][3]=snip(a)
    block['alphaMode']='BLEND'
 return block
def primitive(part,mesh,tag,slots):
 # Use evaluated loop normals and preserve the seams of stone blocks and
 # upholstery. No coordinate rounding, vertex welding across meshes, or
 # simplification. Rotating the space from XYZ to XZ–Y preserves handedness.
 def get(items,field,dim=3,kind='f4'):
  arr=np.empty(len(items)*dim,kind)
  items.foreach_get(field,arr)
  return arr.reshape((-1,dim))if dim>1 else arr
 mesh.calc_loop_triangles()
 if not mesh.loop_triangles:return
 idx=get(mesh.loop_triangles,'loops',3,'i4')
 vert=get(mesh.loops,'vertex_index',1,'i4')
 xyz=get(mesh.vertices,'co')[:,[0,2,1]].copy();xyz[:,2]*=-1.
 n=get(mesh.corner_normals,'vector')[:,[0,2,1]].copy();n[:,2]*=-1.
 mi=get(mesh.loop_triangles,'material_index',1,'i4')
 prims=[];count=0
 for k in np.unique(mi):
  mask=idx[mi==k];tri=xyz[vert[mask]].astype('f8')
  normal=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
  area=np.linalg.norm(normal,axis=1)
  ok=area>0.
  part.stats['zeroAreaRemoved']+=int((~ok).sum())
  mask=mask[ok];normal=normal[ok]/area[ok,None]
  if not mask.size:continue
  ns=n[mask].copy();unit=np.linalg.norm(ns,axis=2)
  if (unit<.0001).any():
   ns=np.where((unit<.0001)[:,:,None],normal[:,None,:],ns)
  ns/=np.linalg.norm(ns,axis=2)[:,:,None]
  x=np.concatenate((xyz[vert[mask]],ns),axis=2).reshape((-1,6)).astype('<f4',copy=False)
  # Keep the first occurrence per vertex. Detect hard edges via the exact
  # split normals rather than collapsing all corners into their mean.
  x[x==0.]=0.
  q=np.ascontiguousarray(x).view('V24').ravel()
  _,sel,remap=np.unique(q,return_index=True,return_inverse=True)
  coords=x[sel];assert np.isfinite(coords).all(),tag
  attrs=dict(POSITION=part.accessor(coords[:,:3],True),NORMAL=part.accessor(coords[:,3:]))
  faces=part.accessor(remap.ravel().astype('<u2'if len(sel)<65535 else'<u4'))
  mat=slots[k] if k<len(slots)else None
  name=mat.name if mat else 'Unassigned'
  if name not in part.materials:
   block=draw(mat)if mat else io.pbr(name,[.48,.48,.48])
   part.materials[name]=part.add('materials',block)
  prims.append(dict(attributes=attrs,material=part.materials[name],indices=faces))
  part.stats['triangles']+=len(mask);part.stats['vertices']+=len(sel);count+=len(mask)
 if prims:return part.add('meshes',dict(name=tag,primitives=prims)),count
def matrix(m):
 m=C@np.asarray(m,dtype='f8')@C.T
 check=m[:3,:3];size=np.linalg.norm(check,axis=0)
 # A rotated child under non-uniform scale can shear its local basis.
 # Keep the original shared mesh and represent just those transforms as
 # two legal glTF nodes. Their product reproduces every world-space axis.
 assert min(size)>1e-9 and np.isfinite(m).all(),m
 err=np.max(np.abs((check/size).T@(check/size)-np.eye(3)))
 if err<.00001:return None,m.T.ravel().tolist()
 u,s,v=np.linalg.svd(check)
 if np.linalg.det(v)<0:v[-1]*=-1.;u[:,-1]*=-1.
 outer=m.copy();outer[:3,:3]=u*s
 inner=np.eye(4);inner[:3,:3]=v
 assert np.max(np.abs(outer@inner-m))<1.e-9
 return outer.T.ravel().tolist(),inner.T.ravel().tolist()
def emit(bpy,scene,i,origin,path):
 name=models[i]
 assert name in scene.name
 bpy.context.window.scene=scene;scene.frame_set(1)
 dg=bpy.context.evaluated_depsgraph_get();dg.update()
 part=io.Part(None,'Bloomsbury','H16_'+str(i+1),name)
 part.info.update(authoring=study.name,sourceSHA256=origin['sha256'],masterSHA256=origin['master'],
    edition='016',frame=1,scope='Editable venue study, static physical geometry, nominal PBR. See Three Halls.blend for animations and full shading.')
 groups={};meshes={};placements=0;total=0;types=Counter()
 for ins in dg.object_instances:
  ob=ins.object;src=ob.original
  if ob.type not in ('MESH','CURVE','FONT','SURFACE') or src.hide_render or src.name.startswith('Urban bounce'):continue
  parent=ins.parent.original if ins.is_instance and ins.parent else src
  if parent.hide_render or not ins.show_self:continue
  cols=parent.users_collection;links=[v.name for v in cols if not v.hide_render]
  if not links:continue
  group=links[0]
  slots=[s.material for s in ob.material_slots]
  id=(src.as_pointer()if ob.modifiers or ob.type!='MESH'else src.data.as_pointer(),tuple(t.name if t else None for t in slots))
  if id not in meshes:
   tag=src.name if ob.modifiers else src.data.name
   if ob.type=='MESH':
    meshes[id]=primitive(part,ob.data,tag,slots)
   else:
    mesh=ob.to_mesh()
    try:meshes[id]=primitive(part,mesh,tag,slots)
    finally:ob.to_mesh_clear()
  entry=meshes[id]
  if not entry:continue
  mesh,n=entry
  if group not in groups:groups[group]=part.node(group,0)
  outer,xfm=matrix(ins.matrix_world)
  key=parent.name+' / '+src.name if parent!=src else src.name
  anchor=groups[group]
  if outer:
   anchor=part.node(key+' / Basis',anchor,matrix=outer)
   part.stats['affineParents']+=1
  if xfm==io.IDENTITY:part.node(key,anchor,mesh=mesh)
  else:part.node(key,anchor,mesh=mesh,matrix=xfm)
  placements+=1;total+=n;types[ob.type]+=1
  if placements%3000==0:print(name,placements,total,'triangles',flush=True)
 assert placements>200 and total>160000
 part.info.update(counters=dict(part.stats),collections=sorted(groups),fallbackColours=[])
 part.doc['buffers']=[dict(byteLength=part.buffer.tell())]
 part.write(path)
 return dict(groups=len(groups),placements=placements,expanded=total,kinds=dict(types))
def check(path):
 # All mesh accessor ranges, hierarchy transforms and triangle areas are
 # also recomputed from the GLB, independently of the Blender extractor.
 info=verification.verify(path)
 assert info['sharedMeshes'] and info['materials']>16 and info['triangles']>60000,info
 js="""const v=require('gltf-validator'),fs=require('fs');const file=process.argv[1];
 v.validateBytes(fs.readFileSync(file),{format:'glb',maxIssues:800}).then(q=>{
 let z=q.issues;console.log(JSON.stringify({version:q.validatorVersion,errors:z.numErrors,warnings:z.numWarnings,
 hints:z.numHints,notes:z.numInfos,first:z.messages.filter(m=>m.severity<2).slice(0,5)}))})"""
 raw=sp.check_output(['node','-e',js,str(path)],cwd=E,text=True)
 vr=json.loads(raw)
 assert not(vr['errors'] or vr['warnings']),vr
 return {**info,'validation':vr}
def main():
 opt=argparse.ArgumentParser(description=__doc__)
 opt.add_argument('--check',action='store_true')
 opt.add_argument('--scene',type=int,choices=[1,2,3],nargs='+')
 a=opt.parse_args()
 OUT.mkdir(exist_ok=True)
 origin=read(L/'Inside16.json')
 assert origin['sha256']==sha(study)
 result=dict(master=origin['master'],study=origin['sha256'],files={})
 if not a.check:
  import bpy
  bpy.ops.wm.open_mainfile(filepath=str(study),load_ui=False,use_scripts=False)
 scenes=a.scene or (1,2,3)
 for j in scenes:
  i=j-1;f=OUT/(models[i]+'.glb');save=f.with_suffix('.json')
  if a.check:
   counts=read(save)['geometry'];receipt=check(f)
  else:
   with tempfile.TemporaryDirectory(dir=OUT)as tmp:
    path=Path(tmp)/f.name
    counts=emit(bpy,sorted(bpy.data.scenes,key=lambda s:s.name)[i],i,origin,path)
    receipt=check(path)
    assert counts['expanded']==receipt['placedTriangles']
    path.replace(f)
  item=dict(source=origin['sha256'],file=f.name,geometry=counts,audit=receipt)
  if not a.check:save.write_text(json.dumps(item,ensure_ascii=False,indent=1)+'\n')
  assert read(save)==item and sha(f)==receipt['sha256']
  result['files'][f.name]=dict(sha256=receipt['sha256'],record=sha(save),triangles=counts['expanded'])
  print(f.name,receipt['bytes'],counts,receipt['validation'],flush=True)
 if len(result['files'])==3:
  if not a.check or a.scene:AUDIT.write_text(json.dumps(result,indent=1)+'\n')
  assert read(AUDIT)==result
if __name__=='__main__':main()
