"""Surveyed entrances share a curve between Blender, the Metal viewer and
the walking library. Inputs are metres at eye height, not foot positions."""
import json,math,sys,numpy as np
from pathlib import Path
D=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(D))
from sightlines import camera
from fastcurves import curves
import landings14 as land
from landings14 import L,x1,x2,X1,X2,y0,y1,Y,turns
from gordon_cut import local

def world(points,mod):
 c,s=math.cos(mod.ang),math.sin(mod.ang);p=np.array(points,'d')
 p[...,:2]=p[...,:2]@np.array([[c,s],[-s,c]])+mod.foot[0]
 return p
def ascent(i):
 z=L[i]+1.62;p,q=turns(i);p+=1.62;q+=1.62;Z=L[i+1]+1.62
 # Eight/ten metre stair pitch lines with short movements parallel to the
 # landing wall before turning. The bends are entirely on the platforms.
 return [
 (X1,13.587,z),(X1,y0-.073,z+.07),(X1,y1-.129,p),(X1,17.207,p),
 (X1+.059,17.405,p),(X1+.206,17.582,p),(X1+.416,Y,p),
 (x1-.087,Y,p+.062),(x2-.15,Y,q),(X2-.401,Y,q),
 (X2-.197,17.59,q),(X2-.059,17.422,q),(X2,17.209,q),(X2,y1+.068,q+.064),
 (X2,y0+.141,Z),(X2,14.055,Z)]
def traverse(i):
 z=L[i]+1.62
 return [(4.395,13.152,z),(4.291,12.739,z),(4.016,12.418,z),(3.621,12.301,z),
 (2.44,12.301,z),(2.07,12.445,z),(1.822,12.773,z),(X1,13.083,z)]
def maths(k,v):
 # Preserve all library handoffs, including the end of walk 1092 and the
 # first key of 1023. The separate 395 starts under the actual iron canopy.
 if k==395:return [(0.,-.97,1.697),(.007,-3.14,1.683),(.026,-4.987,1.678),*v[3:]]
 # Follow the kerb a few steps before turning into the portico, keeping
 # a clear aisle beside the standing student outside the right-hand arch.
 porch=[v[0],(1.874,-4.786,1.678),(1.276,-4.703,1.681),(.774,-4.393,1.684),
  (.385,-3.885,1.686),(.101,-3.18,1.686),
  (0.,-2.466,1.688),(.0,-.964,1.69),(0.,.169,1.719),(0.,2.613,1.721)]
 if k==312:return [*porch,(-.074,3.225,1.718),(-.335,3.622,1.715),(-.743,3.841,1.712),*v[8:]]
 entrance=[*porch,(.171,3.309,1.715),(.47,3.72,1.715),(1.20,5.10,1.71),(2.48,6.55,1.704)]
 if k==313:return [*entrance[:-1],(1.796,5.928,1.711),(2.334,6.361,1.71),(2.839,6.527,1.706),(4.40,6.55,1.702),*v[8:]]
 if k in (314,1023,1094):
  floors,tail={314:(3,59),1023:(4,78),1094:(1,21)}[k]
  p=entrance+[(2.939,7.22,1.705),(3.307,8.263,1.704),(3.312,9.345,1.704),
              (2.97,10.573,1.707),(2.231,11.974,1.714),(1.891,12.674,1.717)]
  for i in range(floors):
   if i:p+=traverse(i)
   p+=ascent(i)
   if i<floors-1:p.append((4.453,13.755,L[i+1]+1.62))
  return p+list(v[tail:])
 i={1024:4,1029:5,1077:6,1078:7,1097:1}[k]
 return [v[0],*traverse(i),*ascent(i),*v[19:]]
def plans(info,mods):
 for t,data in info['tracks'].items():
  k=data['id'];project=None
  if k in (312,313,314,395,1023,1024,1029,1077,1078,1094,1097):project='landings14'
  if k in (104,1182,1193):project='ioe14'
  if project not in mods:continue
  mod=mods[project]
  before=np.array(info['routes'][t]);v=local(before,mod)
  p=maths(k,v) if project=='landings14' else mod.reroute_eyes(k,v,raw_points=True)
  path=world(p,mod)
  assert np.max(abs(path[-1]-before[-1]))<1.e-5 and (k==395 or np.max(abs(path[0]-before[0]))<1.e-5),k
  path[-1]=before[-1]
  if k!=395:path[0]=before[0]
  yield t,k,path
def install(info,additions):
 import bpy
 from mathutils import Vector
 mods={mod.__name__:mod for mod in additions}
 cameras={int(o.name.split(' · ')[0].split()[-1]):o for o in bpy.data.objects if o.type=='CAMERA' and o.name.startswith('CAM ')}
 trace={};new=[]
 for t,k,path in plans(info,mods):
  frames,xyz,angles,total,stats=camera(path)
  ob=cameras[k];action=ob.animation_data.action;assert action.users>=1
  ob.animation_data_clear()
  if not action.users:bpy.data.actions.remove(action)
  ob['frames']=int(frames[-1]);ob['walk_metres']=total;ob['Peak rotation ° per frame']=stats['angle_step']
  curves(ob,frames,{'location':xyz,'rotation_euler':angles})
  info['routes'][t]=path.tolist()
  trace[str(k)]=dict(was=info['tracks'][t],title=t)
  info['tracks'][t]=dict(id=k,frames=int(frames[-1]),length=round(total,2),**stats)
  print('WALK',k,round(total,3),int(frames[-1]),round(stats['angle_step'],4),flush=True)
 for mod in additions:
  for k,(eye,aim,lens)in getattr(mod,'REFRAME',{}).items():
   v=world(eye,mod).tolist();a=world(aim,mod).tolist()
   w=info['cameras'][str(k)]
   w.update(eye=v,target=a,lens=lens,shift=0.)
   o=cameras[k];o.location=v
   A=Vector(a)-Vector(v);o.rotation_euler=A.to_track_quat('-Z','Y').to_euler()
   o.data.dof.focus_distance=A.length;o.data.lens=lens;o.data.shift_y=0.;o.data.shift_x=0.
   new.append(k)
 info['thresholds']=dict(reframed=new,routes=trace)
 scene=bpy.context.scene
 scene.frame_end=max(scene.frame_end,max(w['frames'] for w in info['tracks'].values()))
 scene.frame_set(scene.frame_current)
if __name__=='__main__':
 import ioe14
 info=json.loads((D/'logs/UCL_013.json').read_text())
 check={}
 for title,k,path in plans(info,dict(landings14=land,ioe14=ioe14)):
  f,x,a,length,test=camera(path)
  check[k]=[list(map(float,v))for v in path]
  print(k,len(path),round(length,3),int(f[-1]),round(test['angle_step'],4))
 (D/'tests/Before14/routes.json').write_text(json.dumps(check,indent=1)+'\n')
