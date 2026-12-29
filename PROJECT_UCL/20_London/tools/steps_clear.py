"""Verify reduced instances directly from the construction arrays, before joining the set."""
from pathlib import Path
import sys,json
D=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(D/'architecture'),str(D),str(D.parent/'19_Campus'),str(D.parent/'04_Scripts')]
import bpy,geo,grove
import numpy as np
from mathutils.bvhtree import BVHTree
from sightlines import camera
from collections import defaultdict
def test(name,refs,routes):
 vtx=[];faces=[];origin=0
 for p,g,n,q,a,s in refs:
  matrix=np.asarray(geo.matrix(a)).reshape(3,3)*s
  for key,(v,f,start,b) in geo.DATA.items():
   if key[0]!=n:continue
   xyz=np.asarray(v).reshape(-1,3)@matrix.T+q
   if name=='Theatre':
    print(key[2],np.round(xyz.min(0),3),np.round(xyz.max(0),3),'low edge',round(xyz[xyz[:,1]<93.66,2].min(initial=12.),3))
   first=np.r_[start,len(f)]
   for i in range(len(start)):
    faces.append(np.asarray(f[first[i]:first[i+1]])+origin)
   vtx.extend(xyz)
   origin+=len(xyz)
 print(name,len(refs),'references',len(faces),'faces')
 tree=BVHTree.FromPolygons(vtx,faces)
 results={}
 for k,path in routes.items():
  fs,p,*_=camera(path)
  track=np.column_stack([np.interp(np.arange(1,fs[-1]+1),fs,a)for a in p.T])
  flags=defaultdict(list);floor=[];arr=[]
  for o,z,r in [('eye',0,.143),('chest',.59,.17),('knees',1.09,.145)]:
   measure=[]
   for j,x in enumerate(track):
    v,b,i,d=tree.find_nearest(x-(0,0,z),2.0)
    measure.append(2.0 if v is None else d)
    if v is not None and d<r:flags[o].append(j)
    if not z:
     v,b,i,d=tree.ray_cast(x,(0.,0.,-1.),1.25)
     if v is not None:floor.append(j)
   arr.append([o,round(min(measure),4),int(np.argmin(measure))+1])
  cnt=sum(len(g)for g in flags.values())+len(floor)
  print(k,len(track),arr,cnt)
  results[k]=dict(frames=len(track),clearance=arr,hits=cnt)
 return results
geo.instance('Tilia • 0',(-16.88,94.62,.015),0.,(.83,.83,.75))
grove.after_geometry()
old=json.loads((D/'logs'/((sys.argv[1]if len(sys.argv)>1 else'Rain19')+'.json')).read_text())['routes']
r=test('Theatre',geo.REFS,{n:v for n,v in old.items()if n.startswith(('Bloomsbury Café • the window','Gordon Street • café stair'))})
geo.REFS.clear();geo.DATA.clear()
import refectory as rf,campus_api
rf.library();rf.dining_hall.build();rf.routes()
get=lambda x:{n:v for n,v in x.items()if 'Along the two aisles'in n}
chairs=[a for a in geo.REFS if 'Refectory • Shell' in a[2] and abs(a[3][0])>6.4]
before=test('Prior',chairs,get(old));r.update(test('Revised',chairs,get(campus_api.ROUTES)))
(D/'logs'/'steps_clear.json').write_text(json.dumps(dict(previous=before,revised=r),indent=2,ensure_ascii=False))
assert len(r)==3 and not sum(a['hits']for a in r.values())

