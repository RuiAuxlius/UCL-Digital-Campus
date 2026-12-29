"""Local QA for architecture/recess.py. No main scene or GPU is loaded."""
import os,sys,json,resource,argparse,tempfile
from pathlib import Path
for key in ('VECLIB_MAXIMUM_THREADS','OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[key]='1'
try:os.nice(15)
except OSError:pass
D=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(D/'architecture'),str(D),str(D.parent/'19_Campus'),str(D.parent/'04_Scripts')]
import numpy as np
import recess as R
from tools import recess_bake as B
def rss():return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6,1)
def probe():
 import bpy,campus_api
 s=B.host();assert bpy.app.background
 R.build()
 assert set(campus_api.CAMERAS)==set(range(1950,1955))
 report={'seated':[]}
 before=rss()
 top=R.animate(s,None,report)
 assert report['seated']==[] and set(report.keys())=={'recess','seated'}
 assert top.hide_render and top.hide_viewport and top.name==R.NAME
 assert len(report['recess'])==21
 visible=[o for o in s.objects if o.visible_get()]
 assert not visible,visible
 top.hide_render=top.hide_viewport=False
 bpy.context.view_layer.update()
 items=[o for o in s.objects if o.visible_get()]
 assert len(items)==len(top.all_objects)
 count=0
 for role in report['recess']:
  actor=bpy.data.objects[role['node']];me=actor.data
  assert me.uv_layers[0].name=='Measured UV'
  assert next(n.image for n in me.materials[0].node_tree.nodes if n.type=='TEX_IMAGE').packed_file
  assert not me.validate(verbose=True)
  for item in role['props']:
   prop=bpy.data.objects[item['node']]
   assert prop.parent==actor and not prop.data.validate(verbose=True)
   count+=1
 for obj in items:assert obj.type=='MESH' and not obj.animation_data
 meshes={obj.data for obj in items}
 total=sum(len(me.loop_triangles)for me in meshes)
 assert total==top['distinct triangles'] and total<135000
 print('Probe',count,'props;',len(meshes),'meshes;',len(items),'objects;',len(bpy.data.images),'images;',total,'unique triangles;',rss(),'MB peak,',round(rss()-before,1),'MB additional')
 return dict(blender=bpy.app.version_string,objects=len(items),meshes=len(meshes),triangles=total,faces=sum(len(me.polygons)for me in meshes),
             displayed_faces=sum(len(o.data.polygons)for o in items),packed_diffuse=len(report['recess']),props=count,
             disabled_visible=len(visible),enabled_visible=len(items),additional_MBrss=round(rss()-before,1),attribution=R.ATTRIBUTION)



def contact(v,f,code,item):
 # For a triangular mesh the extremum of min(front-y,top-z) is either a
 # vertex or an edge intersection with front-y=top-z.
 if code in B.BASES:return round(float(v[:,2].min())*1000,3),[]
 x,y,z=v.T;d=3.074/9 if code in B.LOWER else .28
 defects=[]
 for k in range(-3,3):
  a=-d*k-y[f];b=.165*k+.001*(code not in B.LOWER)-z[f]
  da=np.roll(a,-1,1)-a;db=np.roll(b,-1,1)-b
  u=np.clip((b-a)/(da-db+1.e-15),0,1)
  amount=max(np.minimum(a,b).max(),np.minimum(a+u*da,b+u*db).max())
  if amount>.00016:defects.append([k,round(float(amount)*1000,2)])
 if item!='Body':
  w=np.argmin(z);return round(float(z[w]-.165*np.floor(-y[w]/d))*1000.,3),defects
 gap=[min(z[(z<-.186)&(x*i>0)]+.33) for i in (-1,1)]
 gap.append(min(z[(abs(x)<.21)&(y<=0)&(y>-.245)&(z>=-.001)]))
 return [round(float(q)*1000,3) for q in gap],defects

def orient(a):
 from mathutils import Euler
 return np.array(Euler(a).to_matrix(),dtype='f8').T
def triangulate(p):
 return np.array([(f[0],f[j],f[j+1]) for f in p.f for j in range(1,len(f)-1)],'i4')
def stage():
 for area,code,name,point,angle,dye,n in R.placement():
  spin=orient((0.,0.,angle))
  with np.load(R.ASSETS/(code+'_pose.npz')) as d:
   yield code,'Body',d['v'].astype('f8'),d['f'],spin,point
  for label,p,a,ink in R.accessories(code,point,n,area=='Return flights'):
   product=R.Detail();R.DESIGNS[label](product)
   yield code,label,np.asarray(product.v)@orient(a)+p,triangulate(product),spin,point

def geometry(v,f):
 from mathutils.bvhtree import BVHTree
 return dict(vertices=v,tree=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True),limits=np.array([v.min(0),v.max(0)]))
def overlap(a,b):
 l,h=a['limits'];m,n=b['limits']
 if (h<m).any()or (l>n).any():return 0
 return len(a['tree'].overlap(b['tree']))
def old_bags():
 # Conservative envelopes for non-animated accessories from study_break.
 for label,dims,marks in [
  ('Backpack',(.37,.372,.494),[(-4.503,9),(-1.493,5),(2.505,12),(1.198,4),(4.939,7)]),
  ('Cup',(.113,.113,.17),[(-3.467,8),(-4.185,8),(3.47,12)]),
  ('Flask',(.099,.099,.304),[(3.895,7)]),
  ('Book',(.322,.277,.079),[(-2.513,5),(2.235,4)])]:
  for x,n in marks:
   y,z=R.nosing(n)
   p=R.Detail();p.block('Seam',(x,y+(.12 if label=='Backpack' else .14),z+dims[2]*.5+.001),dims)
   yield (str(x),label),geometry(np.array(p.v),triangulate(p))
def library(scene,report):
 import bpy
 seats={r['code']:r for r in report['seated'] if r['place']=='Upper flight'}
 with bpy.data.libraries.load(str(D/'data/cast/Break.blend'),link=False)as(a,b):
  b.collections=[c for c in a.collections if c.startswith('Seat ')and any(k in c for k in seats)]
 for col in b.collections:scene.collection.children.link(col)
 assert len(b.collections)==6
 for frame in (1,67,134,201,267):
  scene.frame_set(frame)
  dg=bpy.context.evaluated_depsgraph_get()
  for col in b.collections:
   o=next(o for o in col.objects if o.type=='MESH');r=seats[o['study']]
   me=o.evaluated_get(dg).data
   v=np.empty((len(me.vertices),3),'f4');me.vertices.foreach_get('co',v.ravel())
   f=np.empty((len(me.polygons),3),'i4');me.polygons.foreach_get('vertices',f.ravel())
   yield (o['study'],'Existing '+str(frame)),geometry(v@orient((0.,0.,r['yaw']))+r['anchor'],f)
def routes(report,actors):
 import ashlar,travel,sightlines
 ashlar.travel_changes()
 paths={11:np.array([travel.pose(f)[0]for f in range(1,1753)])}
 for name,t in report['tracks'].items():
  if t['id'] in (116,1214):
   time,xyz,*_=sightlines.camera(report['routes'][name])
   paths[t['id']]=np.array([np.interp(np.arange(1,time[-1]+1),time,q)for q in xyz.T]).T
 result={}
 for code,path in paths.items():
  xy=path[:,:2]
  # Minimum distance to a containing XY rectangle is a conservative camera
  # clearance. Include a 35 mm margin for sampling between keyframes.
  best=1e3;ob=None
  for key,a in actors.items():
   l,h=a['limits'][:,:2]
   d=np.linalg.norm(np.maximum(np.maximum(l-xy,xy-h),0.),axis=1)
   if min(d)<best:best,ob=d.min(),key
  result[code]=dict(frames=len(xy),clear_XY_m=round(float(best-.035),3),nearest=ob)
 return result

def visibility(report,actors):
 result={}
 cameras=[(k,v['eye'],v['target'],v['lens'])for k,v in report['cameras'].items()if int(k)in (791,792,794)]
 cameras.extend((k,eye,target,lens)for k,title,eye,target,lens,ap in R.CAMERA)
 for key,eye,target,mm in cameras:
  t=np.subtract(target,eye);dist=np.linalg.norm(t);t=t/dist
  side=np.cross(t,(0.,0.,1.));side/=np.linalg.norm(side)
  up=np.cross(side,t)
  def view(x,y):
   ray=t+(side*x+up*y)*36./mm
   selected=None;nearest=dist*np.linalg.norm(ray)
   for label,item in actors.items():
    loc,n,i,d=item['tree'].ray_cast(eye,ray,nearest)
    if loc is not None:nearest=d;selected=label
   return selected
  hits=[view(i/38.,j/38.)for i in range(-18,19)for j in range(-10,11)]
  centre=view(0,0)
  result[key]={'centre_to_focus':centre,'frame_to_focus':round(sum(v is not None for v in hits)/len(hits),4),
               'additional':sorted(set(v[0]for v in hits if v))}
 return result
def earlier_visitor(report):
 # The regular cast includes a stationary visitor on the lowest pavement
 # at the foot of the south return. Allow a full metre for coat and hands.
 for item in report['actors']:
  if 'stand'not in item:continue
  x,y,z=item['stand'][:3]
  if abs(x)>12 or not (-11.2<y<-.72):continue
  proxy=R.Detail();proxy.block('Seam',(x,y,z+1.05),(1.,1.,2.1))
  yield (item['role'],'Existing visitor'),geometry(np.array(proxy.v),triangulate(proxy))
def stairs():
 # Unbevelled production stones and ironwork, including both cheeks and
 # the substituted return flights. Bevels remove additional material.
 import portico,geo,ashlar
 ashlar.prepare()
 portico.stairs(False)
 for (p,g,m,s,b),(xyz,ids,starts,name)in geo.DATA.items():
  if p:continue
  v=np.frombuffer(xyz,'f4').reshape(-1,3)
  ids=np.frombuffer(ids,'i4')
  starts=np.frombuffer(starts,'i4')
  count=np.diff(np.r_[starts,len(ids)])
  pieces=[]
  for i in range(1,count.max()-1):
   q=starts[count>i+1]
   pieces.append(np.column_stack((ids[q],ids[q+i],ids[q+i+1])))
  f=np.concatenate(pieces)
  yield (g,name+' / '+m),geometry(v,f)
 geo.DATA.clear();geo.TEXT.clear();geo.REFS.clear()
def inventory():
 out={}
 for area,code,title,point,angle,dye,n in R.placement():
  src=R.ASSETS if code in B.EXTRA else R.CLOSET
  identity=json.loads((src/(code+'.json')).read_text())
  assert identity['licence']=='CC BY 4.0' and B.REV in identity['locator']
  assert identity['pose']=='HSR0'+code[:3]+'-Body-'+code[3:]
  with np.load(R.ASSETS/(code+'_pose.npz'))as d:
   count=len(d['f'])
   assert d['t'].shape==(count,3,2) and d['cloth'].shape[0]==len(d['v'])
   assert all(np.isfinite(d[k]).all()for k in d.files)
  files=[src/(code+'.npz'),src/(code+'.jpg'),R.ASSETS/(code+'_pose.npz')]
  out[code]=dict(source=identity['pose'],credit='Digital Reality Lab',licence=identity['licence'],
                 archive_sha256=identity['sha256'],mark=title,datum=point,triangles=count,
                 sha256={str(f.relative_to(D)):B.sha(f)for f in files})
 assert set(out.keys())==set(B.CODES)
 return out
def audit():
 import bpy
 s=B.host()
 report=json.loads((D/'logs/Rain19.json').read_text())
 a={};issues=[];gaps={};grips={}
 for code,item,v,f,spin,point in stage():
  q=geometry(v@spin+point,f);key=code,item
  gap,e=contact(v,f,code,item)
  if e:issues.append([code,item,'course',e])
  if item=='Body':gaps[code]=gap
  held=item in {v[0]for v in R.HELD.get(code,())}
  for k,b in a.items():
   n=overlap(b,q)
   if not n:continue
   if held and k[0]==code:grips[code+' '+item+' '+k[1]]=n
   else:issues.append([key,k,n])
  a[key]=q
 for seq in (old_bags(),earlier_visitor(report),stairs(),library(s,report)):
  for key,q in seq:
   for k,b in a.items():
    n=overlap(b,q)
    if n:issues.append([key,k,n])
 views=visibility(report,a)
 nav=routes(report,a)
 return dict(issues=issues,held_contact_pairs=grips,gaps_mm=gaps,routes=nav,visibility=views,audit_peak_MB=rss())
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--probe',action='store_true');p.add_argument('--audit',action='store_true');p.add_argument('--save',action='store_true')
 args=p.parse_args();result={}
 if args.probe:result['probe']=probe()
 if args.audit:result.update(audit=audit(),inventory=inventory())
 print(json.dumps({k:v for k,v in result.items()if k!='inventory'},ensure_ascii=False))
 if args.audit:
  check=result['audit']
  assert not check['issues']
  assert all(not check['visibility'][str(i)]['centre_to_focus']for i in (791,792,794))
  assert set(check['routes'])=={11,116,1214}
  assert all(row['clear_XY_m']>.42 for row in check['routes'].values())
  assert all(0.<=float(g)<=3.0 for v in check['gaps_mm'].values()for g in (v if isinstance(v,list)else [v]))
 if args.save:(D/'tests/recess_check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')

