"""Load a narrow real 3D slice around the Student Centre and the Jeremy
Bentham Room for reflected street light and the upper library facade.
No billboard geometry, sky photographs or camera-dependent materials.
"""
from pathlib import Path
import sys,json,os,hashlib
import bpy,numpy as np
from pressure import wait_for_view,snapshot
D=Path(__file__).resolve().parents[1];L=D/'logs';H=L/'Halls16'
M=D.parent/'10_Master_Scenes/UCL_016.blend'
LIB=D/'tmp/sets/Return16.blend';META=H/'Return16.json'
LEVELS={1:'Gordon Street   /   Surroundings',2:'Donaldson   /   Upper facade'}
def digest(path):
 with path.open('rb')as h:return hashlib.file_digest(h,'sha256').hexdigest()
def data(p):return json.loads(p.read_text(encoding='utf8'))
def box(o):
 m=np.array(o.matrix_world)
 v=np.array(o.bound_box)@m[:3,:3].T+m[:3,3]
 if o.type in ('EMPTY','ARMATURE'):return np.array([m[:3,3],m[:3,3]])
 return np.array([v.min(0),v.max(0)])
def use(k,o):
 if o.hide_render or o.type not in ('EMPTY','MESH','CURVE','FONT','ARMATURE'):return False
 if k=='Donaldson range':return True
 if k in ('Bernard Katz Building','North Wing','South Wing','86 Japanese Garden'):
  if k=='86 Japanese Garden':
   return not any(('Walks' in c.name or 'stations' in c.name.lower()) for c in o.users_collection)
  (x,y,z),(X,Y,Z)=box(o)
  return X>12 and x<60 and Y>-24 and y<64 and Z>1.23
 (x,y,z),(X,Y,Z)=box(o)
 if X<-16 or x>127 or Y<71 or y>143 or z>36 or Z<-.82:return False
 if k.endswith('Theatre'):
  return Y>=84.874 and X>=-11 and Z>-.4
 if k.startswith('50 '):
  return 'Common surface'in o.users_collection[0].name 
 if k.startswith('172 '):return Y>=83.23 and x<101 and (X>52 or x<0)
 if k.startswith(('48 ','49 ')):return y<121 and X>1.
 return True
def make():
 wait_for_view()
 signature=data(L/'UCL_016.json')['sha256']
 assert signature==digest(M)
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.context.preferences.filepaths.save_version=0
 keys=['130 Bloomsbury Theatre','172  /  Bloomsbury Theatre','50 Gordon Street','48 Gordon House','49 Christopher Ingold','172  /  Gordon Square',
       '42 London life / Student Centre and theatre','Donaldson range','86 Japanese Garden','Bernard Katz Building','North Wing','South Wing']
 with bpy.data.libraries.load(str(M),link=False)as(a,b):
  assert not(set(keys)-set(a.collections))
  b.collections=keys
 s=bpy.context.scene
 print('Appended',len(b.collections),snapshot(),flush=True)
 for k in b.collections:s.collection.children.link(k)
 bpy.context.view_layer.update()
 print('Opened',snapshot(),flush=True)
 roots={j:bpy.data.collections.new(t)for j,t in LEVELS.items()}
 count={}
 for c in b.collections:
  k=c.name;j=2 if k=='Donaldson range'else 1
  seen=[o for o in c.all_objects if use(k,o)]
  visible=set(seen)
  for o in seen:
   while o.parent:
    o=o.parent;visible.add(o)
  sub=bpy.data.collections.new('Return   /   '+k)
  for o in sorted(visible,key=lambda o:o.name):
   sub.objects.link(o)
  roots[j].children.link(sub)
  vals=[box(o)for o in seen if o.type=='MESH']
  lo=np.min(vals,axis=(0,1)) if vals else [0]*3
  hi=np.max(vals,axis=(0,1)) if vals else [0]*3
  count[k]=dict(objects=len(sub.objects),meshes=len(vals),faces=sum(len(o.data.polygons)for o in seen if o.type=='MESH'),
                box=np.round([lo,hi],3).tolist())
  print(k,count[k],flush=True)
 LIB.parent.mkdir(exist_ok=True,parents=True)
 assert not any(x.library for x in bpy.data.user_map())
 print('ID users checked',len(bpy.data.libraries),flush=True)
 bpy.data.libraries.write(str(LIB),set(roots.values()),path_remap='RELATIVE_ALL',compress=True)
 record=dict(sha256=digest(LIB),source=signature,bytes=LIB.stat().st_size,correspondence=count)
 META.write_text(json.dumps(record,ensure_ascii=False,indent=1)+'\n')
 print(LIB.name,record['bytes'],record['sha256'],flush=True)
def link(s,site):
 rec=data(META)
 assert rec['source']==data(L/'UCL_016.json')['sha256']and rec['sha256']==digest(LIB)
 with bpy.data.libraries.load(str(LIB),link=False)as(a,b):
  b.collections=[LEVELS[site]]
 col=b.collections[0]
 s.collection.children.link(col)
 # Each scene retains all geometry in this slice, including its own
 # windows, occlusion, reflected colour and shadows in other views.
 col.color_tag='COLOR_04';col['Source']='UCL_016'
 col['Archive']=rec['sha256']
 s['Context']=col.name
 assert len(col.all_objects)>=20
 assert not any(x.library for x in bpy.data.user_map())
 return col
def check():
 bpy.ops.wm.read_factory_settings(use_empty=True)
 for i in LEVELS:
  s=bpy.data.scenes.new('Site '+str(i));c=link(s,i)
  print(c.name,len(c.all_objects))
 assert not [i.name for i in bpy.data.images if i.source=='FILE'and not i.packed_file]
 assert not any(x.library for x in bpy.data.user_map()) and digest(M)==data(META)['source']
if __name__=='__main__': (check if '--check'in sys.argv else make)()

