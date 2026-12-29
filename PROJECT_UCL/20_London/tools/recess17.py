"""A few minutes between lectures. Moving people on the Wilkins Terrace.

The photographic plate and visitor motion use the same architectural set.
Ankle targets are in metres. The paths travel in straight lines so that
cameras elsewhere along the court also see moving figures.
"""
import bpy,numpy as np,math,sys
from math import sin,cos,pi
from mathutils import Vector, Matrix
from pathlib import Path
from listeners17 import fit,roster,gait,D,sha,save,read,points,weights
from gait import smoothstep
TITLE='200   /   Interval on the terrace'
CACHE=D/'tmp/films/C8/Interval.blend'
META=D/'logs/Halls16/Interval17.json'
G=.794
# Heading zero faces +Y. Slight divergence of the pairs gives each a
# separate path in the same general direction.
PEDESTRIANS={
 '081004':(-24.214,37.372,pi-.044,1.,.035),
 '023029':(-25.145,37.731,pi-.018,.971,.538),
 '042003':(-21.874,51.883,1.639,.966,.342),
 '161013':(-23.487,52.06,1.574,1.,.098)}
REST={
 '102019':(2,1,.537),
 '028021':(3,-1,.863),
 '027006':(5,1,.474),
 '102022':(6,-1,.945)}
def wardrobe():
 a=[Path(__file__),D/'tools/listeners17.py',D/'tools/parvis17.py']
 a+=[D/'architecture'/(v+'.py')for v in ['roster','gait','fitting','study_pose']]
 a+=[D/'data/performers'/(k+ext)for k in [*PEDESTRIANS,*REST]for ext in ('.jpg','.npz')]
 return {q.relative_to(D).as_posix():sha(q)for q in a}
def walk(s,c,key):
 x,y,az,scale,phase=PEDESTRIANS[key]
 ob,rig,bones,ankles,rest=fit.specimen(key,c,'Court')
 lengths=[(bones['Femur.'+u][0]-bones['Femur.'+u][1]).length+
          (bones['Tibia.'+u][0]-bones['Boot.'+u][0]).length+sole[3]for u,sole in zip(fit.SIDES,ankles)]
 h=min(lengths)+.24*(max(lengths)-min(lengths))
 stride=h*(1.272 if key!='161013'else 1.167)
 prior={};period={'081004':24.6,'023029':23.9,'042003':26.26,'161013':24.8}[key]
 rig.rotation_euler.z=az;rig.scale=(scale,)*3
 step=float(stride*scale/period)
 for i in range(-2,75):
  pose=gait.articulate(bones,ankles,stride,h*.991,(i-36)/period+phase,h)
  gait.key(rig,rest,bones,pose,i,prior)
  rig.location=(x-step*(i-36)*sin(az),y+step*(i-36)*cos(az),G)
  rig.keyframe_insert(data_path='location',frame=i)
 gait.ease(rig,'Between lectures • '+key,76,False)
 for f in gait.curves(rig):
  for k in f.keyframe_points:k.interpolation='LINEAR'
 rig['Path / m per second']=step*24.
 rig['Interval']='In motion'
 # Fit the photographed shoes to the masonry at every output frame.
 # Compensate for small offsets between the measured sole and the
 # miniature cap of geometry captured below the bottom of the scan.
 readings=[]
 for i in range(-2,75):
  s.frame_set(i);s.view_layers[0].update()
  v=points(ob);readings.append(float(v[:,2].min()-G))
 f=next(f for f in gait.curves(rig)if f.data_path=='location'and f.array_index==2)
 assert len(readings)==len(f.keyframe_points)
 for k,r in zip(f.keyframe_points,readings):k.co.y+=.0022-r
 f.update()
 print(key,'sole corrections',np.round([min(readings),max(readings)],5),'stride',round(stride,4),flush=True)
def sit(s,c,key):
 # A flat timber seat. Correct only the underside and the shoe contact
 # through inverse skinning in the rest space.
 index,side,f=REST[key]
 x,y,h,w,d=places()[index]
 ob,rig,bones,ankles,rest=fit.specimen(key,c,'Bench')
 rise=h-.003
 fit.program(ob,rig,bones,ankles,rest,key,.192,.068 if key=='028021' else .043,rise)
 s.frame_set(36);s.view_layers[0].update()
 a=fit.readback(ob).astype(float)
 n=len(a)
 v=np.empty((n,3),'f4');ob.data.vertices.foreach_get('co',v.ravel())
 J=np.zeros((n,3,3),'f4')
 for j in range(3):
  p=v.copy();p[:,j]+=.008
  ob.data.vertices.foreach_set('co',p.ravel());ob.data.update()
  J[:,:,j]=(fit.readback(ob)-a)*125.
 ob.data.vertices.foreach_set('co',v.ravel());ob.data.update()
 X,Y,Z=a.T
 press=(1.-smoothstep(.053,.179,Z))*smoothstep(-.244,-.123,Z)*(1.-smoothstep(.091,.158,Y))
 edge=np.interp(Y,[-.634,-.015,.018,.048,.066,.074,.096],[0.,0.,.007,.014,.013,.01,-.015])
 disp=np.zeros_like(a)
 goal=edge+.0022+.003*np.logaddexp(0.,(Z-.009-edge)/.003)
 disp[:,2]=(goal-Z)*press
 for j in (0,1):
  wt=weights(ob,j);mask=(wt>.8)&(Z<.1-rise)
  diff=float(np.quantile(Z[mask]+rise,.078))-.002
  sole=-rise+.0017+.00134*np.logaddexp(0.,(Z-diff+rise-.002)/.00134)
  disp[:,2]+=wt*(sole-Z)*(1.-smoothstep(.193,.34,Z+rise))
 final=v+np.linalg.solve(J,disp[...,None])[:,:,0]
 assert np.max(abs(final-v))<.141
 ob.shape_key_add(name='Survey')
 k=ob.shape_key_add(name='Timber and stone',from_mix=False)
 k.data.foreach_set('co',np.ascontiguousarray(final,'f4').ravel());k.value=1.;ob.data.update()
 rig.rotation_euler.z=-pi*.5*side
 rig.location=(x+side*(w*.5-.029),y+f,G+rise)
 rig['Interval']='Seated';rig['Position']=index
 print(key,'seat',index,round(np.max(abs(disp)),4),flush=True)
def places():
 from parvis17 import PLACES
 return PLACES

def assess(s,c,strict=True):
 roles=[(o['study'],o)for o in c.all_objects if o.type=='MESH']
 assert len(roles)==8
 logs={key:[]for key,_ in roles}
 for frame in range(1,73):
  s.frame_set(frame);s.view_layers[0].update()
  for key,o in roles:
   v=points(o)
   lo=v[:,2].min()
   if key in REST:
    j,side,f=REST[key];x,y,h,w,d=places()[j]
    band=v[(np.abs(v[:,0]-x)<w*.5)&(v[:,2]>G+.341)&(np.abs(v[:,1]-(y+f))<.29)]
    if frame==1:
     print(key,'Lowest point',np.round((band[band[:,2].argmin()]-np.array(o.parent.location)),4),flush=True)
    clearance=float(band[:,2].min()-(G+h-.003))
   else:
    # Four straight walks, left of the first guard and beyond the east
    # landing. The two moving pairs occupy separate parallel lanes.
    x,y,_=v.mean(0)
    if key in ('081004','023029'):
     assert 31.6<y<44.2 and -29.131<v[:,0].min() and v[:,0].max()<-23.535
    else:
     assert 50.61<v[:,1].min() and v[:,1].max()<53.191 and -28.43<x<-17.425
    clearance=0.
   logs[key].append([float(lo-G),clearance])
 s.frame_set(36);s.view_layers[0].update()
 report={}
 for key,values in logs.items():
  a=np.array(values)
  d=report[key]=np.round(np.stack([a.min(0),a.max(0)])*1e3,3).tolist()
  print('Travel',key,d,flush=True)
  if strict:
   assert .0002<a[:,0].min()<=a[:,0].max()<.0056,(key,d)
   assert -.0004<a[:,1].min()<=a[:,1].max()<.008,(key,d)
 return dict(parts=len(roles),frames=72,seat_and_foot_mm=report)
def link(s):
 report=read(META)
 assert report['sha256']==sha(CACHE) and wardrobe()==report['inputs']
 with bpy.data.libraries.load(str(CACHE),link=False)as(src,dst):
  assert TITLE in src.collections
  dst.collections=[TITLE]
 c=dst.collections[0];s.collection.children.link(c)
 s.frame_set(36);s.view_layers[0].update()
 assert sum(o.type=='ARMATURE'for o in c.objects)==8
 return dict(report=sha(META),users=8,seated=4,walking=4)
def test_benches(s):
 from forumjoinery16 import collection
 from parvis17 import furniture
 from collections import defaultdict,Counter
 from mathutils.bvhtree import BVHTree
 mat=bpy.data.materials.new('Inspection')
 c=collection(s.collection,'Inspection')
 furniture(c,defaultdict(lambda:mat))
 s.frame_set(36);s.view_layers[0].update()
 for ob in bpy.data.collections[TITLE].objects:
  if ob.type!='MESH' or ob['study']not in REST:continue
  f=[tuple(p.vertices)for p in ob.data.polygons];v=points(ob)
  test=BVHTree.FromPolygons(v.tolist(),f)
  for o in c.all_objects:
   d=BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get())
   hits=test.overlap(d)
   if hits:
    pts=np.array([v[list(f[i])].mean(0)-ob.parent.location[:]for i,j in hits])
    print('Edge',ob.name,o.name,len(pts),pts.min(0).round(3),pts.max(0).round(3),flush=True)
def main():
 tmp=CACHE.with_name('Interval.next.blend')
 old='--check'in sys.argv
 if not old:
  bpy.ops.wm.read_factory_settings(use_empty=True)
  bpy.context.preferences.filepaths.save_version=0
  s=bpy.context.scene;c=bpy.data.collections.new(TITLE);s.collection.children.link(c)
  s.frame_start=1;s.frame_end=72;s.render.fps=24
  for key in PEDESTRIANS:walk(s,c,key)
  for key in REST:sit(s,c,key)
  s.frame_set(36);s.view_layers[0].update()
  if '--probe'in sys.argv:assess(s,c,False);test_benches(s);return
  CACHE.parent.mkdir(parents=True,exist_ok=True)
  bpy.ops.file.pack_all()
  assert 'FINISHED'in bpy.ops.wm.save_as_mainfile(filepath=str(tmp),compress=True,relative_remap=True)
 path=CACHE if old else tmp
 bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
 q=assess(bpy.context.scene,bpy.data.collections[TITLE])
 assert len([i for i in bpy.data.images if i.packed_file])==8
 result=dict(name=CACHE.name,sha256=sha(path),inputs=wardrobe(),readings=q,credit=roster.CREDIT)
 if old:assert read(META)==result
 else:tmp.replace(CACHE);save(META,result)
 print('Verified',CACHE.name,flush=True)
if __name__=='__main__':main()
