from pathlib import Path
import sys,json,collections,numpy as np
import bpy
from mathutils import Vector
D=Path.cwd()
def evaluate(site,dx=0.,dy=0.,dz=0.):
 folder=D.parent/'17_Exports/London/Workshop/Viewfinder'
 name=['Student Centre','Jeremy Bentham Room','Bloomsbury Theatre'][site-1]
 bpy.ops.wm.open_mainfile(filepath=str(folder/(name+'.blend')),load_ui=False,use_scripts=False)
 s=bpy.context.scene
 dg=bpy.context.evaluated_depsgraph_get()
 for a in sorted(bpy.data.scenes,key=lambda s:s.name):
  o=a.camera
  print('Testing',o.name,'basis',list(o.matrix_basis.translation),'world',list(o.matrix_world.translation))
  z=np.array(o.data.view_frame(scene=a))
  results=[]
  rm=o.matrix_basis
  for row in np.linspace(.04,.96,5):
   for col in np.linspace(.025,.975,7):
    d=Vector((z[0]+(z[3]-z[0])*col)*(1.-row)+(z[1]+(z[2]-z[1])*col)*row)
    v=(rm.to_3x3()@d).normalized()
    p=rm.translation+Vector((dx,dy,dz))+v*.0151
    hit,coord,no,id,ref,m=s.ray_cast(dg,p,v,distance=100.)
    results.append(((coord-p).length,ref.name,coord[:])if hit else (100.,'sky',()))
  print(int(a.name[:4]),np.round(np.percentile([i[0] for i in results],[0,25,50,90,100]),4),collections.Counter(i[1]for i in results).most_common(4),results[len(results)//2],flush=True)
  if site==1 and int(a.name[:4])==2702:
   for y in np.arange(82.,85.1,.2):
    p=Vector((36.056,float(y),1.757))
    hit,coord,no,id,ref,m=s.ray_cast(dg,p,Vector((0.,-1.,0.)),distance=100.)
    if hit:print(round(y,2),round((coord-p).length,3),ref.name)
evaluate(int(sys.argv[1]))
