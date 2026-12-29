import sys
from pathlib import Path
sys.path.insert(0,str(Path('tools').resolve()))
from firstlight16 import *
s=open_room();s=next(a for a in bpy.data.scenes if a.name.startswith('2701'));bpy.context.window.scene=s;s.view_layers[0].update()
p=data(T/'Resections.json')['plates'][0];eye=Vector(p['eye']);d=np.array(p['basis']);cx,cy=p['principal'];f=p['focal_px'];g=bpy.context.evaluated_depsgraph_get()
print('Eye',eye,d,cx,cy,f,s.camera['Print EV'])
for u in (134,326,555,836,1090):
 for v in (475,831,1115,1337,1410,1500,1580,1674):
  vct=Vector(d@np.array([(u-cx)/f,(cy-v)/f,-1]));vct.normalize()
  hit,x,N,k,o,mat=s.ray_cast(g,eye,vct)
  if not hit:continue
  print(u,v,'→',o.name,' / ',o.users_collection[0].name,' xyz',np.array(x).round(2),' normal',np.array(N).round(2))
  if v<1200 and o.type=='MESH':
   p=x+N*.007;w=vct.reflect(N)
   hh,r,_,_,to,_=s.ray_cast(g,p,w)
   if hh:print('bounce',to.name,' / ',to.users_collection[0].name,' xyz',np.array(r).round(2))
for o in s.objects:
 if o.type=='LIGHT'and o.data.type=='SUN':print(o.name,o.data.energy,o.data.diffuse_factor,o.visible_diffuse)
q=collections.defaultdict(list)
for o in s.objects:
 if o.type not in ('MESH','EMPTY')or o.hide_render:continue
 b=np.array(o.matrix_world)
 m=np.array(o.bound_box)@b[:3,:3].T+b[:3,3]
 x,y,z=m.min(0);u,v,w=m.max(0)
 if v<95 or x>80 or u<-30 or w<0:continue
 q[o.users_collection[0].name].extend([m.min(0),m.max(0)])
for lab,pts in q.items():
 print('region',lab,len(pts)//2,np.min(pts,axis=0).round(1),np.max(pts,axis=0).round(1))

