"""Geometry-only fixture for reviewing a small summer garden section on CPU.
The landscaped entrance is built without existing trees, actors or the skyline.
The optional depth-buffer preview only requires the local C++ test helper.
"""
from pathlib import Path
import os,sys,json,math,importlib,argparse,collections
import numpy as np
D=Path(__file__).resolve().parents[1];R=D.parent;T=D/'tests'
sys.path[:0]=list(map(str,[D/'architecture',D,R/'19_Campus',R/'04_Scripts',T]))
import bpy  # registers mathutils.Vector for the bent wire profiles
import campus_api as api,geo as g,grove,terrace_lights as t
def build():
 import wings,lodges,cornice,fenestration as fen
 api.begin([grove,fen,cornice,t])
 for m in [wings,lodges]:
  for k,v in [('mesh',api._orig),('label',api._text),('instance',api._inst)]:
   if getattr(m,k,None)is v:setattr(m,k,getattr(g,k))
 gis=json.loads((R/'02_GIS/main_quad.json').read_text())
 grove.furniture()
 grove.garden_beds(gis)
 lodges.racks()
 assert not any(n.startswith('Bicycle') for _,_,n,*_ in g.REFS)
 import ground
 ground.paving()
 g.group('01 Limits')
 g.box('Ground',(0,-17,-.137),(122,74,.21),'paving')
 for s in (-1,1):
  g.group(cornice.WALL[s])
  w=39.35+s*.5;d=16.55 if s<0 else 17.22
  f=wings.Face(s*(12+w*.5),6.59)
  wings.wall(f,w,d,13.73)
  wings.hipped(f.offset(0,-1.15),w-1.7,d-2.3,13.72,1.22)
  wings.cloister(f,w,d,s<0)
  g.group('03 Wilkins / '+('North' if s<0 else 'South')+' Junction')
  fg=wings.Face(-58.425,6.6) if s<0 else wings.Face(57.76,4.18)
  w,d=(18.45,17.05)if s<0 else (19.88,19.47)
  wings.wall(fg,w,d,13.54)
  fg.b(0,-d/2,13.95,w-3,d-3,.84,'lead','Plant room')
 g.group('04 Quadrangle / Slade')
 wings.classical(wings.Face(-50.84,-39.8,math.pi/2),17.88,5,'side')
 wings.rail(wings.Face(-50.84,-39.8,math.pi/2),-8.39,8.54,1.84)
 wings.classical(wings.Face(-35.01,-48.77,math.pi),31.65,9,'side')
 api.finish()
 cornice.build()
 t.build()
def batches():
 by=collections.defaultdict(list)
 by[None]=[(None,None,None)]
 for p,b,k,pos,r,s in g.REFS:
  assert not p
  M=np.array(g.matrix(r),'f4').reshape(3,3)*np.asarray(s,'f4')
  by[k].append((b,M,np.array(pos,'f4')))
 for (key,b,m,sm,bv),(xyz,ii,ff,n) in g.DATA.items():
  x=np.frombuffer(xyz,'f4').reshape(-1,3)
  for name,M,v in by[key]:
   yield name or b,key,n,m,(x@M.T+v if name else x),ii,ff
def verify():
 from shapely.geometry import Polygon,box as rect,LineString,Point
 from shapely import contains_xy
 record={};table=[];counts=collections.Counter(v[2] for v in g.REFS)
 assert len(t.REPAIR)>100,len(t.REPAIR)
 record['remnants']=len(t.REPAIR)
 record['stands']=counts[t.STAND]
 record['bikes']=sum(counts[n]for n in t.VELO)
 record['lamps']=counts[t.POLE]
 assert not set(counts)-{k[0]for k in g.DATA},set(counts)-{k[0]for k in g.DATA}
 furniture=[]
 for title,key,n,m,v,ii,ff in batches():
  assert np.all(np.isfinite(v))and max(ii)<len(v)and min(ii)>=0
  if not (title.startswith('08 Court /')or title.startswith('07 Gardens / Terraces')):continue
  if m in t.PALETTE:
   ids=np.frombuffer(ii,'i4')
   s=np.frombuffer(ff,'i4')
   vt=v[ids].astype('f8')
   link=np.arange(1,len(vt)+1);link[np.r_[s[1:],len(vt)]-1]=s
   mag=np.linalg.norm(np.add.reduceat(np.cross(vt,vt[link]),s,axis=0),axis=1)
   if mag.min()<1.e-10:print('Inspect area',key,m,n,(mag<1.e-10).sum())
  if key in t.VELO or key in (t.STAND,t.POLE,t.BIN,'Wire seat','Café · table'):
   a,b=v.min(axis=0),v.max(axis=0)
   p=rect(*a[:2],*b[:2])
   furniture.append((key,p))
  xyz=v[(v[:,2]>.1)&(v[:,2]<2.24)]
  if len(xyz):table.append(xyz)
 v=np.vstack(table)
 for x in (-31.335,31.433):
  inside=v[(v[:,1]>=-14.65)&(v[:,1]<=3.559)]
  clearance=float(np.min(np.abs(inside[:,0]-x)))
  assert clearance>=1.61,clearance
  record[str(x)+' nearest lateral edge m']=round(clearance,3)
 marks=json.loads((D/'data/cast/marks.json').read_text())['actors']
 clearance=[]
 for i,a in enumerate(marks):
  if i>=46:continue
  if 'stand'in a:
   x,y,z=a['stand'][:3];path=Point(x,y)
  else:
   if not a.get('circuit'):continue
   z=a['circuit'][0][2];path=LineString([p[:2] for p in a['circuit']]+[a['circuit'][0][:2]])
  if z>1.38:continue
  d,key=min((path.distance(poly),key) for key,poly in furniture)
  if d<1.7:clearance.append([round(d,3),i,key])
 assert min(clearance)[0]>=.41
 record['actor_root_to_furniture_box_m']=sorted(clearance)
 # The courtyard lights and the bicycle library must compile with the
 # same ShaderNode interfaces as the production weather controls.
 for m in t.PALETTE:
  material=bpy.data.materials.new(m)
  material.use_nodes=True
 t.apply_materials()
 record['shader_graphs']=len(t.PALETTE)
 print(record,flush=True)
 (D/'logs/terrace_survey.json').write_text(json.dumps(record,indent=1,ensure_ascii=False)+'\n')
def preview(args):
 from maps_zproxy import palette
 from cornice_draw import draw
 import finishes,axis,cornice,fenestration
 pal={**finishes.PALETTE,**palette(R/'19_Campus/interiors.py'),**fenestration.PALETTE,**cornice.PALETTE,**grove.PALETTE,**t.PALETTE,**axis.PALETTE}
 assert not {q[2]for q in g.DATA}-set(pal),{q[2]for q in g.DATA}-set(pal)
 draw(T,D,args,api.CAMERAS,batches,pal)
if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('--views',default='')
 p.add_argument('--solar',action='store_true')
 p.add_argument('--sample',type=int,default=1)
 p.add_argument('--size',type=int,default=826)
 p.add_argument('--tag',default='terrace')
 args=p.parse_args()
 build();verify()
 if args.views:preview(args)

