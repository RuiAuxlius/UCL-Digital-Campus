"""Westward view from the Student Centre, on the same datum as the
Japanese Garden. Re-use actual Wilkins three-dimensional building fabric from
the signed 016 master. No new elevations are invented for a camera.
"""
from return16 import M,LIB,LEVELS,H,L,D,box,digest,data,snapshot,bpy,np,Path,sys,json,wait_for_view
from collections import Counter
from mathutils import Vector
import argparse
LIB=LIB.with_name('Across16.blend')
META=H/'Across16.json'
KEY='South Cloister  /  Across the Japanese Garden'
WINGS=['South Cloister','South Junction','01 The two lower cloisters','03 Octagon and library portal','North Cloister','02 Cloisters']
def shoot(s,rows=6):
 graph=bpy.context.evaluated_depsgraph_get();camera=data(H/'Resections.json')['plates'][1]
 view=np.array(camera['basis']);eye=Vector(camera['eye']);lens=camera['focal_px'];cx,cy=camera['principal']
 result=[]
 for v in np.linspace(265,351,rows):
  line=[]
  for u in np.linspace(383,709,15):
   d=Vector(view@np.r_[(u-cx)/lens,(cy-v)/lens,-1.])
   ray=s.ray_cast(graph,eye,d,distance=122.)
   if ray[0]:
    p=ray[1];line.append([*(round(x,3)for x in p),ray[4].name])
   else:line.append(None)
  result.append(line)
 return result
def load(names=WINGS):
 wait_for_view()
 assert digest(M)==data(L/'UCL_016.json')['sha256']
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.preferences.filepaths.save_version=0
 with bpy.data.libraries.load(str(M),link=False)as(a,b):
  assert not(set(names)-set(a.collections))
  b.collections=names[:]
 s=bpy.context.scene
 for sub in b.collections:s.collection.children.link(sub)
 bpy.context.view_layer.update()
 print('Loaded',snapshot(),flush=True)
 return s,b.collections
def scout():
 s,groups=load()
 for col in groups:
  objects=[o for o in col.all_objects if not o.hide_render and o.type in ('MESH','CURVE','EMPTY','FONT')]
  parts=[(o,box(o))for o in objects if o.type=='MESH']
  print(col.name,len(objects),len(parts),flush=True)
  if not parts:continue
  pts=np.asarray([b for _,b in parts])
  low=pts.min((0,1));high=pts.max((0,1))
  print(np.round(low,3),np.round(high,3),flush=True)
  for o,((x,y,z),(X,Y,Z))in sorted(parts,key=lambda j:-len(j[0].data.polygons))[:6]:print(' ',o.name,len(o.data.polygons),np.round([x,y,z,X,Y,Z],2),flush=True)
 a=shoot(s)
 print('Sightlines',sum(bool(v)for row in a for v in row),Counter(r[-1]for row in a for r in row if r).most_common(6))
 for row in a:print(row[7])

def make():
 s,children=load(['South Cloister','South Junction','02 Cloisters'])
 # The glazed rear entrance and garden look directly at the east side of
 # the south cloister. Both roof slopes and the full sash windows are kept.
 group=bpy.data.collections.new(KEY)
 group['Source']='UCL_016'
 group['Source SHA256']=digest(M)
 for c in children:group.children.link(c)
 # Blender may retain the source File entry after appending, without
 # any IDs still linked against it. Check the actual dependency graph.
 linked=[(str(i),i.library.name)for i in bpy.data.user_map()if i.library]
 assert not linked,linked[:6]
 # The host scene already has a world, physical lamps and calibrated optics.
 # Exclude the master scene's control objects from the linked architecture.
 for c in [group,*group.children_recursive]:
  for o in list(c.objects):
   if o.type in ('LIGHT','CAMERA','SPEAKER'):c.objects.unlink(o)
 assert not any(o.type in ('LIGHT','CAMERA','SPEAKER')for o in group.all_objects)
 for c in children:
  c.hide_render=False;c.hide_viewport=False
 rays=shoot(s)
 surface=Counter(r[-1]for row in rays for r in row if r)
 print('Across',len(group.all_objects),'objects,',sum(surface.values()),'westward rays',surface.most_common(6),flush=True)
 assert sum(surface.values())>50 and any('garden front'in name for name in surface)
 LIB.parent.mkdir(exist_ok=True,parents=True)
 bpy.data.libraries.write(str(LIB),{group},path_remap='RELATIVE_ALL',compress=True)
 meta=dict(source=group['Source SHA256'],sha256=digest(LIB),code=digest(Path(__file__)),
    studies=digest(H/'Resections.json'),objects=len(group.all_objects),children=[c.name for c in children],count=sum(surface.values()),rays=rays)
 META.write_text(json.dumps(meta,ensure_ascii=False,indent=1)+'\n')
def append(scenes):
 rec=data(META)
 assert rec['code']==digest(Path(__file__)) and rec['sha256']==digest(LIB) and rec['source']==data(L/'UCL_016.json')['sha256']
 with bpy.data.libraries.load(str(LIB),link=False)as(a,b):b.collections=[KEY]
 col=b.collections[0]
 assert col is not None and len(col.all_objects)==rec['objects']
 for s in scenes:
  s.collection.children.link(col)
  s['Wilkins through glass']=KEY;s['South profile']=rec['sha256']
 for sc in scenes:sc.view_layers[0].update()
 col.color_tag='COLOR_06'
 assert not any(x.library for x in bpy.data.user_map())
 print('Linked south range',len(col.all_objects),flush=True)
 return col
def inspect(s):
 rec=data(META)
 c=bpy.data.collections[s['Wilkins through glass']]
 assert c.name==KEY and [a.name for a in c.children]==rec['children']
 assert len(c.all_objects)==rec['objects'] and c['Source SHA256']==rec['source'] and s['South profile']==rec['sha256']
 assert c in list(s.collection.children) and not c.hide_render
 # Start at the outer edge of the glazing. Count real intersections with
 # either planting in the courtyard or the recovered south range behind it.
 s.view_layers[0].update()
 camera=data(H/'Resections.json')['plates'][1]
 graph=bpy.context.evaluated_depsgraph_get()
 view=np.array(camera['basis']);eye=Vector(camera['eye'])
 names={ob.name for ob in c.all_objects};hits=Counter()
 for v in np.linspace(265,351,6):
  for u in np.linspace(383,709,15):
   dx=(u-camera['principal'][0])/camera['focal_px'];dy=(camera['principal'][1]-v)/camera['focal_px']
   d=Vector(view@np.r_[dx,dy,-1.])
   from_glass=eye+d*((54.18-eye.y)/d.y)
   ok,p,n,k,o,m=s.ray_cast(graph,from_glass,d,distance=110.)
   if ok and o.name in names:hits['wall']+=1
   elif ok:hits['other']+=1
   else:hits['sky']+=1
 print('Student Centre over the Japanese Garden',hits,flush=True)
 assert hits['wall']>=30,hits
 return dict(archive=digest(META),objects=len(names),rays=dict(hits))
def check():
 bpy.ops.wm.read_factory_settings(use_empty=True)
 s=bpy.context.scene;append([s])
 r=inspect(s)
 assert r['rays']['wall']==data(META)['count']
 assert not any(i.source=='FILE'and not i.packed_file for i in bpy.data.images)
 print('Validated',KEY,r)
if __name__=='__main__':
 if '--check'in sys.argv:check()
 elif '--scout'in sys.argv:scout()
 else:make()
