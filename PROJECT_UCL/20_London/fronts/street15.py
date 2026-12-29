"""One set of metric paths for the Blender cameras and UCL London walk player.
Keep old walk numbers, their connections and the earlier Bedford surveys intact.
"""
import math,sys, numpy as np
from pathlib import Path
D=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(D))
from sightlines import camera
from fastcurves import curves
from gordon_cut import local
def world(points,mod):
 c,s=math.cos(mod.ang),math.sin(mod.ang)
 p=np.array(points,'d')
 p[...,:2]=p[...,:2]@np.array([[c,s],[-s,c]])+mod.foot[0]
 return p
def walk(k,raw):
 path=np.array(raw,'d')
 f,p,a,length,stats=camera(path)
 return dict(record=dict(id=k,frames=int(f[-1]),length=round(length,2),**stats),
   way=path.tolist(),keys=f,positions=p,angles=a)
def alignment():
 from promenade import station
 # Same camera pans to No 1-4 and the corner building. Follow the middle
 # of the gate, and pass between the two retractable safety bollards.
 return station('malet',[(50.21,-4.219),(46.39,-4.724),(42.23,-4.785),(35.3,-4.778),
    (30.83,-4.828),(27.03,-4.538),(21.01,-4.052),(14.32,-4.012),(5.16,-3.673),(1.51,-3.74)])
def compile_routes(info,additions):
 byid={v['id']:t for t,v in info['tracks'].items()}
 planned=set()
 def update(t,w,new=False):
  meta=w['record'];k=meta['id']
  if new:
   assert t not in info['tracks'] and str(k)not in info['cameras']and k not in byid,(k,t)
   byid[k]=t
  assert t==byid[k]and k not in planned and meta['angle_step']<2.58,(k,t,meta['angle_step'])
  planned.add(k)
  pre=info['tracks'].get(t)
  info['tracks'][t]=meta;info['routes'][t]=w['way']
  return t,k,w,pre
 for mod in additions:
  for k in getattr(mod,'REROUTE',()):
   t=byid[k];before=np.asarray(info['routes'][t])
   path=world(mod.reroute_eyes(k,local(before,mod)),mod)
   for i in (0,-1):
    if np.max(abs(path[i]-before[i]))<1.e-5:path[i]=before[i]
   yield update(t,walk(k,path))
  if mod.__name__=='lane15':
   t,w=alignment()
   yield update(t,w)
 # Compose the longer walks after all changes to the existing short walks.
 for mod in additions:
  for k,t,p,mm in getattr(mod,'walks',lambda:[])():
   w=walk(k,world(p,mod));w['lens']=mm
   yield update(t,w,True)
 for mod in additions:
  for k,t,path,mm in getattr(mod,'routes_from',lambda i:[])(info):
   w=walk(k,path);w['lens']=mm
   yield update(t,w,True)
def install(info,additions):
 import bpy,re
 from mathutils import Vector
 from workshop import frame
 d=bpy.data;scene=bpy.context.scene
 group=d.collections.new('179  /  Walks • South Gate and Malet Place');scene.collection.children.link(group)
 cams={int(o.name.split(' · ')[0].split()[-1]):o for o in d.objects if o.type=='CAMERA' and o.name.startswith('CAM ')}
 change=info['crossing']=dict(reframed=[],routes={})
 if any(mod.__name__=='lane15' for mod in additions):
  # This standing reader used to be on the back side of a wall that had no
  # street-level facade. Keep the conversational pose, on the new paving.
  k=145;r=info['actors'][k];p=d.objects[r['node']];prior=r['stand']
  assert p.get('walk_id')==k and not p.animation_data and not p.parent
  assert max(abs(a-b)for a,b in zip(p.location,[156.915,-1.417,-.0213]))<.001
  r['stand']=[156.915,-3.83,.0242,prior[3]]
  p.location=r['stand'][:3]
  change['cast']=[dict(index=k,node=p.name,was=prior,now=r['stand'])]
  # Keep the second figure alongside the lane instead of standing almost
  # against the lens of 2464 or directly on the axis of both iron gates.
  k=148;r=info['actors'][k];p=d.objects[r['node']];prior=r['stand']
  assert p.get('walk_id')==k and not p.animation_data and not p.parent
  assert max(abs(a-b)for a,b in zip(p.location,[231.826,-6.415,.0112]))<.001
  r['stand']=[221.57,-4.15,.0242,prior[3]]
  p.location=r['stand'][:3]
  change['cast'].append(dict(index=k,node=p.name,was=prior,now=r['stand']))
 for t,k,w,prior in compile_routes(info,additions):
  row=w['record'];p=w['positions'];a=w['angles']
  if prior:
   ob=cams[k];action=ob.animation_data.action
   ob.animation_data_clear()
   if not action.users:d.actions.remove(action)
  else:
   cams[k]=ob=frame(p[-1],p[0],k,t,group,w['lens'])
   ob.data.dof.focus_distance=7.5
  ob.location=p[0];ob.rotation_euler=a[0]
  ob['frames']=row['frames'];ob['walk_metres']=row['length']
  ob['Peak rotation ° per frame']=row['angle_step']
  curves(ob,w['keys'],{'location':p,'rotation_euler':a})
  change['routes'][str(k)]=dict(was=prior,title=t)
  print('WALK',t,row,flush=True)
 for mod in additions:
  for k,(eye,aim,lens) in getattr(mod,'REFRAME',{}).items():
   v=world(eye,mod).tolist();a=world(aim,mod).tolist()
   info['cameras'][str(k)].update(eye=v,target=a,lens=lens,shift=0.)
   o=cams[k];o.location=v
   A=Vector(a)-Vector(v);o.rotation_euler=A.to_track_quat('-Z','Y').to_euler()
   o.data.dof.focus_distance=A.length;o.data.lens=lens;o.data.shift_y=o.data.shift_x=0.
   change['reframed'].append(k)
 scene.frame_end=max(scene.frame_end,max(w['frames']for w in info['tracks'].values()))
 scene.frame_set(1)
 if 2460 in cams:
  scene.camera=cams[2460]
  t=d.texts['00 • UCL Studio.py']
  s,n=re.subn(r"^CAMERA = .*","CAMERA = 2460",t.as_string(),flags=re.M)
  assert n==1
  compile(s,'UCL Studio.py','exec')
  t.clear();t.write(s)
 return change
if __name__=='__main__':
 import json,importlib
 info=json.loads((D/'logs/UCL_014.json').read_text())
 for t,k,w,pre in compile_routes(info,[importlib.import_module(v)for v in sys.argv[1:]]):
  print(k,t,w['record']['frames'],w['record']['length'],round(w['record']['angle_step'],3),flush=True)

