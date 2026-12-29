"""Read a real numerical export, check the mapping, and exercise the Blender bridge."""
from pathlib import Path
import numpy as np,json,time,sys,hashlib
D=Path(__file__).resolve().parents[1]
path=D/'Explore/UCL_Campus_Fields.py'
where=D/'climate/checks/quad_state'
if '--data'in sys.argv:where=Path(sys.argv[sys.argv.index('--data')+1]).resolve()
result={'source':str(where.relative_to(D)),'add_on':hashlib.sha256(path.read_bytes()).hexdigest()}
if '--numpy'in sys.argv:
 import types
 module=types.ModuleType('Field')
 code=path.read_text()
 src=code[:code.index('import bpy')]+code[code.index('def state('):code.index('def place_mesh(')]+code[code.index('def probe('):code.index('class UCLFieldState')]
 exec(compile(src,str(path),'exec'),module.__dict__)
else:
 sys.path.insert(0,str(path.parent))
 import bpy
 import UCL_Campus_Fields as module
m,q=module.packet(where)
assert np.isclose(float(np.linalg.norm(m['sun']['toward_local'])),1,atol=.0001)
def field(a,n):
 return abs(float(a))<n+1e-4
def draw(cell):
 z,j,i=cell
 return [q['x'][i],q['y'][j],q['z'][z]]
# Test arbitrary cells in world metres, including canopies and empty courtyards.
cells=np.array([draw((k,j,i)) for k in (1,3,12,20) for j in range(2,192,11)for i in range(0,256,12)],'f4')
u,v,ok=module.sample(m,q,cells)
for idx,(x,y,z) in enumerate(cells):
 ii=round((x-q['x'][0])/m['grid']['dx']);jj=round((y-q['y'][0])/m['grid']['dx']);kk=round((z-q['z'][0])/m['grid']['dx'])
 vector=q['v_xyz_ms'][kk,jj,ii];length=np.linalg.norm(vector)
 good=q['mask'][kk,jj,ii]!=255 and length>.064
 assert ok[idx]==good
 if good:assert np.allclose(u[idx]*v[idx],vector,atol=1.e-5)
result['grid_samples']=len(cells);result['sampled_fluid']=int(ok.sum())
result['at_quad']=module.probe(where,(0,-28,1.5));print(result['at_quad'])
if 'wall_xyz'in q:
 k=17;result['at_wall']=module.probe(where,q['wall_xyz'][k])
 assert any(v.startswith('立面 ')for v in result['at_wall'])
if '--numpy'in sys.argv:
 for mode in module.MODES:
  if mode.startswith('wall_') and 'wall_xyz'not in q:continue
  z=1.5;stride=4
  if mode=='arrows':row=module.arrows(m,q,z,stride)
  elif mode=='traces':row=module.traces(m,q,z,stride)
  else:row=module.tiles(m,q,mode,z,stride,.08)
  p,c,w,k,n=row
  assert len(w)==len(p)and np.all(np.isfinite([p.min(),p.max(),w.min(),w.max()]))and c.min()==0 and c.max()<len(p)
  lo,high=module.bounds(m,mode);colors=module.colour(m,mode,w);assert np.all(np.isfinite(colors))and lo<high
  assert np.all(np.diff(np.sort(c,axis=1),axis=1)>0)
  if mode.startswith('wall_'):
   xyz=p.reshape((-1,4,3));normals=np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,1])
   assert np.all(abs(normals[:,2])<1.e-6) and np.all(np.linalg.norm(normals,axis=1)>1.e-4)
   assert n>100 and np.all(np.diff(w.reshape((-1,4)),axis=1)==0)
   assert n<len(q[mode])
  result[mode]=[n,len(p),len(c),k]
  print(mode,result[mode])
  del p,c,w,row
else:
 bpy.ops.wm.read_factory_settings(use_empty=True)
 s=bpy.context.scene;module.register()
 try:
  tab=s.ucl_lab;tab.directory=str(where);tab.step='4';s.cursor.location=(0,-28,1.5)
  assert bpy.ops.ucl_field.probe()=={'FINISHED'}and tab.readings.splitlines()==result['at_quad']
  print('Readings',tab.readings)
  for key in list(module.MODES):
   if key.startswith('wall_') and 'wall_xyz'not in q:continue
   tab.mode=key;tab.sun=key=='arrows'
   assert bpy.ops.ucl_field.add()=={'FINISHED'}
   col=s.collection.children[-1];o=next(v for v in col.objects if v.type=='MESH')
   if tab.sun:
    d=np.array(next(v for v in col.objects if v.type=='LIGHT').rotation_euler.to_matrix())[:,2]
    assert np.max(np.abs(d-m['sun']['toward_local']))<1e-4
   me=o.data
   assert not me.validate(verbose=True,clean_customdata=False),key
   assert me.attributes.get('ucl_value')and me.color_attributes.get('ucl_colour')
   a=np.empty(len(me.vertices),'f4');me.attributes['ucl_value'].data.foreach_get('value',a)
   assert abs(o['minimum']-float(a.min()))<1e-5 and np.isfinite(a).all()
   assert o['quantity']==key and col.hide_render and me.materials
   result[key]=[len(me.vertices),len(me.polygons),float(a.min()),float(a.max())]
   print(key,result[key])
   for item in list(col.objects):bpy.data.objects.remove(item,do_unlink=True)
   bpy.data.meshes.remove(me);bpy.data.collections.remove(col)
 finally:module.unregister()
suffix='numpy'if'--numpy'in sys.argv else'blender'
(D/'logs'/('bridge_'+suffix+'.json')).write_text(json.dumps(result,ensure_ascii=False,indent=1))
print('Verified',suffix,len(module.MODES),len(cells))

