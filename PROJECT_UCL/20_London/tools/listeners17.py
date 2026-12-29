"""Five audience studies for the Wilkins lecture. Adaptations of HSRD-100.
The full 72-frame animation is retained. This tool only uses the original
retopologised meshes, their diffuse scans and the seat dimensions in the hall.
Coordinates in metres relative to a single removable stacking chair.
"""
import sys,json,math,argparse
from pathlib import Path
import numpy as np
import bpy
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from forumsection16 import D,sha,save,read
sys.path.insert(0,str(D/'architecture'))
import study_pose as fit
import roster,gait
from gait import smoothstep
from pressure import snapshot
META=D/'logs/Halls16/Listeners.json';CACHE=D/'tmp/films/C8/Listeners.blend'
TITLE='199   /   Five listeners'
# Nominal survey centres, scale, station of the leading edge of the
# original stepped seat, extra hip height and gaze.
CAST={
 '112018':(-1.904,45.472,.981,.168,.026,-.637),
 '023017':(-1.218,45.456,.969,.177,.039,.523),
 '040023':(-3.9271,49.5729,.966,.203,.013,-.071),
 '027025':(-1.26,48.739,.976,.193,.042,.127),
 '015032':(1.246,41.653,.958,.189,.015,-.402)}
def inputs():
 paths=[Path(__file__),D/'fronts/bentham16_seats.py']
 paths.extend(D/'architecture'/(k+'.py')for k in ['gait','study_pose','roster','fitting'])
 paths.extend(D/'data/performers'/(key+ext)for key in CAST for ext in ('.npz','.jpg'))
 return {p.relative_to(D).as_posix():sha(p)for p in paths}
def shell(x,y):
 # Top of the actual bent shell. Diagonalisation on the original mesh
 # can add another millimetre at the two outer corners.
 q=np.clip(abs(x)/.216,0.,1.)**2
 h=np.interp(y,[-.179,-.157,-.118,-.063,.112,.188,.219,.224,.246,.29],[.479,.4385,.417,.408,.434,.439,.427,.413,.366,.312])
 s=np.interp(y,[-.179,-.157,-.118,-.063,.112,.188,.219,.224],[.026,.016,.014,.021,.012,.007,.004,0.])
 return h+s*q
def back(x,z):
 q=np.clip(abs(x)/.201,0.,1.)**2
 y=np.interp(z,[.409,.428,.452,.479,.543,.644,.751,.845,.905],[-.067,-.123,-.159,-.179,-.184,-.194,-.216,-.237,-.276])
 return y+np.interp(z,[.409,.444,.479,.543,.644,.751,.845],[0.,.012,.015,.023,.029,.036,.038])*q
def weights(ob,j):
 i=ob.vertex_groups['Boot.'+('Left','Right')[j]].index
 return np.array([next((p.weight for p in pt.groups if p.group==i),0.)for pt in ob.data.vertices])
def correction(ob,scale,shift):
 # Invert each vertex's own skin transform to put the pressure of the
 # heel and the rolled front of the seat into the rest space shape key.
 a=fit.readback(ob).astype(float)
 n=len(a)
 v=np.empty((n,3),'f4');ob.data.vertices.foreach_get('co',v.ravel())
 J=np.zeros((n,3,3),'f4')
 for j in range(3):
  p=v.copy();p[:,j]+=.008
  ob.data.vertices.foreach_set('co',p.ravel());ob.data.update()
  J[:,:,j]=(fit.readback(ob)-a)*125.*scale
 ob.data.vertices.foreach_set('co',v.ravel());ob.data.update()
 x,y,z=(a*scale+shift).T
 notes=[]
 # Form the trousers around the seat as well as the upright part of
 # its shell. The leg in front of the lip is free.
 f=shell(x,y)
 rear=back(x,z)
 bottom=(1.-smoothstep(.229,.296,y))*smoothstep(.269,.356,z)*(1.-smoothstep(.235,.286,abs(x)))
 hip=(1.-smoothstep(.21,.262,abs(x)))*smoothstep(.391,.468,z)*(1.-smoothstep(.83,.927,z))
 garment=bottom*(1.-smoothstep(.495,.613,z))
 disp=np.zeros_like(a)
 disp[:,1]=hip*.006*np.logaddexp(0.,(rear+.009-y)/.006)
 f=shell(x,y+disp[:,1])
 # A long triangle crossing the rolled top of the lip needs supporting
 # fabric a few millimetres beyond the last vertex of the seat.
 f=np.maximum(f,np.interp(y,[.084,.163,.197,.225,.232,.25,.262],[.424,.443,.451,.45,.446,.392,.32]))
 weight=np.where((abs(x)<.183)&(y>-.087)&(y<.126)&(z>.319),z-f,1.)
 wear=np.clip(np.quantile(weight,.0015),-.012,.034)
 rolled=z-wear*garment
 goal=f+.003+.003*np.logaddexp(0.,(rolled-f-.004)/.003)
 disp[:,2]=garment*(goal-z)
 for j in (0,1):
  w=weights(ob,j)
  under=(w>.78)&(z<.093)
  assert under.sum()>3
  diff=float(np.quantile(z[under],.076))-.0023
  foot=.00152+.00122*np.logaddexp(0.,(z-diff-.0022)/.00122)
  disp[:,2]+=w*(foot-z)
  notes.append(round(diff,4))
 final=v+np.linalg.solve(J,disp[...,None])[:,:,0]
 e=np.linalg.norm(disp,axis=1)
 print(ob.name,'seat',round(wear,5),'soles',notes,'extreme',round(float(e.max()),5),np.round(np.stack([x,y,z],1)[e.argmax()],3),flush=True)
 assert np.max(abs(final-v))<.143
 ob.shape_key_add(name='Scan')
 key=ob.shape_key_add(name='Rolled lip • pressed fabric and soles',from_mix=False)
 key.data.foreach_set('co',np.ascontiguousarray(final,'f4').ravel())
 key.value=1.
 ob.data.update()
 return round(float(e.max()),6)
def build(s,c):
 for key,(x,y,scale,a,rise,az)in CAST.items():
  ob,rig,bones,soles,rest=fit.specimen(key,c,'Audience')
  case=list(fit.CASES[key]);case[4]=az;fit.CASES[key]=tuple(case)
  h=.414;local=[0.,a,h]
  fit.program(ob,rig,bones,soles,rest,key,.199,rise,h/scale)
  s.frame_set(36);s.view_layers[0].update()
  ob['Maximum compression / m']=correction(ob,scale,local)
  rig.scale=(scale,)*3;rig.location=local
  rig['Chair']=[x,y];rig['Gaze']=az
  rig.hide_viewport=False
  print('Fitted',key,scale,snapshot(),flush=True)
 s.frame_set(36);s.view_layers[0].update()
def points(ob):
 x=np.asarray(ob.matrix_world)
 return fit.readback(ob)@x[:3,:3].T+x[:3,3]
def mm(v):return np.round(np.asarray(v)*1000,3).tolist()

def rigged(c):
 return sorted(((o['study'],o,o.parent)for o in c.all_objects if o.type=='MESH'),key=lambda it:it[0])
def observe(s,c,strict=True):
 a=rigged(c);samples={key:[]for key in CAST}
 assert {key for key,_,_ in a}==set(CAST) and len(a)==5
 masks={key:[weights(o,j)>.78 for j in (0,1)]for key,o,rig in a}
 for key,o,rig in a:
  assert rig.type=='ARMATURE'and o.parent==rig and rig.animation_data.action and o.data.shape_keys
  assert 'CC BY 4.0'in o['source']
 for frame in [1,7,13,19,25,31,36,43,49,55,61,67,72]:
  s.frame_set(frame);s.view_layers[0].update()
  for key,o,rig in a:
   v=points(o);x,y,z=v.T
   m=(abs(x)<.217)&(y<.222)&(y>-.148)&(z>.289)&(z<.577)
   u=(abs(x)<.205)&(z>.48)&(z<.837)
   chair=float(np.min(z[m]-shell(x[m],y[m])))
   back_gap=float(np.min(y[u]-back(x[u],z[u]))) if u.any()else .215
   foot=[float(z[t].min())for t in masks[key]]
   samples[key].append([*foot,float(z.min()),chair,back_gap,float(z.max())])
 s.frame_set(36);s.view_layers[0].update()
 out={}
 for key in CAST:
  p=np.array(samples[key])
  diag=dict(min=mm(p.min(0)),max=mm(p.max(0)))
  print(key,'foot L,R, lowest, seat, back, head mm',diag,flush=True)
  if strict:
   assert .00024<p[:,:3].min()<=p[:,:2].max()<.0049,(key,diag)
   assert p[:,3].max()<.012 and p[:,3].min()>-.002,(key,diag)
  out[key]=diag
 return dict(frames=len(p),envelope_mm=out,tests=len(p)*len(a)*2)
def import_cast(s,seats):
 report=read(META)
 assert sha(CACHE)==report['sha256']and inputs()==report['build']
 with bpy.data.libraries.load(str(CACHE),link=False)as(src,dst):
  assert TITLE in src.collections
  dst.collections=[TITLE]
 c=dst.collections[0];s.collection.children.link(c)
 roles={}
 for key,o,rig in rigged(c):
  x,y=rig['Chair'];q=min(seats,key=lambda t:math.hypot(x-t.location.x,y-t.location.y))
  assert math.hypot(x-q.location.x,y-q.location.y)<.034
  M=q.matrix_world.copy()
  rig.matrix_world=M@rig.matrix_basis
  roles[key]=q.name;rig['Placed on']=q.name
 assert len(roles)==len(set(roles.values()))==5
 s.frame_start=1;s.frame_end=72;s.render.fps=24;s.frame_set(36);s.view_layers[0].update()
 print('Seated',roles,flush=True)
 return dict(arrangement=roles,credit=roster.CREDIT,anchor=36,report=sha(META))
def main():
 opt=argparse.ArgumentParser();opt.add_argument('--probe',action='store_true');opt.add_argument('--check',action='store_true')
 a=opt.parse_args()
 tmp=CACHE.with_name('Listeners.next.blend')
 if not a.check:
  bpy.ops.wm.read_factory_settings(use_empty=True)
  bpy.context.preferences.filepaths.save_version=0
  s=bpy.context.scene;c=bpy.data.collections.new(TITLE);s.collection.children.link(c)
  s.frame_start=1;s.frame_end=72;s.render.fps=24
  build(s,c)
  if a.probe:observe(s,c,False);return
  CACHE.parent.mkdir(parents=True,exist_ok=True)
  bpy.ops.file.pack_all()
  assert 'FINISHED'in bpy.ops.wm.save_as_mainfile(filepath=str(tmp),compress=True,relative_remap=True)
 path=CACHE if a.check else tmp
 bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
 q=observe(bpy.context.scene,bpy.data.collections[TITLE])
 assert len([i for i in bpy.data.images if i.packed_file])==5
 page=dict(file=CACHE.name,sha256=sha(path),build=inputs(),check=q,scans=roster.CREDIT)
 if a.check:assert read(META)==page
 else:tmp.replace(CACHE);save(META,page)
 print('Verified',CACHE.name,page['check']['tests'],flush=True)
if __name__=='__main__':main()
