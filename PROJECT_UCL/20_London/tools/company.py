"""Build an editable cast asset library, separately from the large city."""
import sys,json,time
from pathlib import Path
D=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(D/'architecture'),str(D.parent/'19_Campus'),str(D.parent/'04_Scripts')]
import bpy,numpy as np,roster,gait
from mathutils import Vector
from math import *
def create(data,code,extras=True):
 col=bpy.data.collections.new('Cast '+code);bpy.context.scene.collection.children.link(col)
 ob=roster.raw(code,col)
 v,f,t=roster.load(code);v[:,2]-=v[:,2].min()
 bones=gait.skel(code,v);rig=gait.bind(ob,col,bones)
 w=gait.weight(v,f,bones,code);gait.attach(ob,w,bones)
 if code in gait.LANDMARKS:
  stride,limits=gait.walk(rig,v,w,bones,code)
  data[code]={'action':'walk','stride':float(stride),'period':24,'hips':limits}
 else:
  duration=gait.idle(rig,bones,code)
  data[code]={'action':'gesture','period':duration}
 rig['period']=data[code]['period'];rig['study']=code;rig['movement']=data[code]['action']
 if extras and (D/'architecture'/'wardrobe.py').exists():
  import wardrobe
  wardrobe.make(code,col,ob,rig,bones)
 for t in rig.data.bones:t.hide=False
 rig['source']=roster.CREDIT
 print(code,data[code],flush=True)
 return col,rig,ob
def check(models,data):
 s=bpy.context.scene
 level={code:[]for code in models}
 for j in range(25):
  s.frame_set(1+j)
  dg=bpy.context.evaluated_depsgraph_get()
  for code,(c,r,ob)in models.items():
   mesh=ob.evaluated_get(dg).data
   v=np.empty(len(mesh.vertices)*3,'f4');mesh.vertices.foreach_get('co',v);v=v.reshape(-1,3)
   if not np.all(np.isfinite(v)):raise ValueError(code)
   level[code].append(round(float(v[:,2].min()),5))
 for k,l in level.items():
  print('Footprint',k,min(l),max(l),flush=True)
  data[k]['contact_m']=[min(l),max(l)]
 s.frame_set(1)
 (D/'logs'/'actors_step.json').write_text(json.dumps(level))
def main():
 bpy.ops.wm.read_factory_settings(use_empty=True)
 s=bpy.context.scene;s.name='Fittings • a cycle in 24 frames';s.render.fps=24;s.frame_end=240
 data={}
 use=sys.argv[1:]or list(gait.LANDMARKS)+[x for x in gait.IDLE if x!='081010']
 models={code:create(data,code)for code in use}
 check(models,data)
 for i,(code,(col,arm,ob))in enumerate(models.items()):
  arm.location=((2-i%5)*1.67,i//5*2.1,0)
  arm.rotation_euler.z=pi
 txt=bpy.data.texts.new('Credit.txt');txt.write(roster.CREDIT)
 dest=D/'data'/'cast'/'Rehearsal.blend'
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
 dest.with_suffix('.json').write_text(json.dumps(data,indent=2))
if __name__=='__main__':main()
