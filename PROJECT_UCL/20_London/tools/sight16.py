"""Check real sightlines after resection and after library extraction.
This uses the saved Blender meshes, including props and glass. A low
projection residual alone does not establish that a camera can see.
"""
from cases16 import *
from mathutils import Vector
from collections import Counter
def measure(index):
 docs=data(CHECK)
 rows=[]
 for v,(file,info) in enumerate(index.items()):
  path=FILES/file
  assert digest(path)==info['sha256'] and info['viewfinder']==docs['sha256']
  open_scene(path)
  base=bpy.context.scene
  dg=bpy.context.evaluated_depsgraph_get()
  for scene in sorted(bpy.data.scenes,key=lambda s:s.name):
   key=int(scene.name[:4]);o=scene.camera
   assert o.parent is None and o['View number']==key
   # Scenes in a wing of this study share geometry, pose and lighting.
   # Require exactly the same scene objects except for the fixed optics.
   assert {o for o in base.objects if o.type!='CAMERA'}=={o for o in scene.objects if o.type!='CAMERA'}
   cols=np.asarray(o.data.view_frame(scene=scene))
   low=cols.min(0);high=cols.max(0);r=o.matrix_basis.to_3x3()
   start=o.matrix_basis.translation;current=[];names=Counter();sky=0
   for y in np.linspace(.05,.95,7):
    for x in np.linspace(.04,.96,9):
     offset=Vector(low+np.array([x,y,0])*(high-low))
     direction=(r@offset).normalized()
     hit,p,no,face,target,placement=base.ray_cast(dg,start+direction*.002,direction,distance=120)
     if hit:
      current.append((p-start).length);names[target.name]+=1
     else:
      current.append(120.);sky+=1
   a=dict(view=key,rays=len(current),sky=sky,shortest=round(min(current),4),
          median=round(float(np.median(current)),4),near=sum(d<.21 for d in current),
          dominant=names.most_common(3),centre=round(current[31],4))
   print(key,a['shortest'],a['median'],a['near'],a['dominant'][0],flush=True)
   assert a['shortest']>.028 and a['near']<16 and a['median']>.48 and a['centre']>.3 and sky<44,a
   rows.append(a)
 return dict(data=digest(INDEX),source=docs['sha256'],rays=sum(i['rays']for i in rows),rows=rows)
if __name__=='__main__':
 report=measure(data(INDEX));save=T/'FinderVisibility16.json'
 body=json.dumps(report,ensure_ascii=False,indent=1)+'\n'
 if '--check'in sys.argv:assert body==save.read_text()
 else:save.write_text(body)
