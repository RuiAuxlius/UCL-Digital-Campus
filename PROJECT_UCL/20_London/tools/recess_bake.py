"""April at the Wilkins steps. Standalone character preparation.

Only --sources consults the network. --bake rebuilds the editable pose caches
from the reduced CC BY 4.0 scans. The Blender studio reads the caches directly.
"""
from pathlib import Path
import sys,os,io,json,math,hashlib,tempfile,zipfile,shutil
for key in ('VECLIB_MAXIMUM_THREADS','OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[key]='1'
try:os.nice(15)
except OSError:pass
import numpy as np
D=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(D/'architecture'),str(D.parent/'19_Campus'),str(D.parent/'04_Scripts')]
DATA=D/'data/recess'
CLOSET=D/'data/performers'
EXTRA='015049 023046 027038 028053 042018 081050 102034 112065 102052 027048 081034 112023'.split()
REV='d4d8029fd97e4823573555a5812743d21553693a'
BASE='https://huggingface.co/datasets/digitalrealitylab/HSRD-100/resolve/'+REV+'/'
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def obj(data,out):
 rows=data.splitlines()
 v=np.asarray([list(map(float,l.split()[1:4])) for l in rows if l.startswith(b'v ')],'f4')
 uv=np.asarray([list(map(float,l.split()[1:3])) for l in rows if l.startswith(b'vt ')],'f4')
 triangles=np.asarray([[list(map(int,i.split(b'/')[:2]))for i in l.split()[1:]] for l in rows if l.startswith(b'f ')],'i4')-1
 f=triangles[:,:,0];t=uv[triangles[:,:,1]]
 assert len(f)<15000 and f.shape[1]==3 and f.min()>=0 and f.max()<len(v)
 assert np.isfinite(v).all() and np.isfinite(t).all() and v[:,2].max()<=2.22
 info={}
 if out.stem=='023046':
  # This LOD2 edition has a second UV region without a second diffuse map.
  # Preserve the original OBJ point RGB only in those corners.
  first=next(i for i,l in enumerate(rows) if l.startswith(b'usemtl') and b'_u1_v0' in l)
  count=sum(l.startswith(b'f ') for l in rows[:first]);assert count==9235
  c=np.array([list(map(float,l.split()[4:7]))for l in rows if l.startswith(b'v ')],'f4')
  rgba=np.zeros((len(f),3,4),'f4')
  rgba[:,:,:3]=np.maximum(0,(c[f]+.055)/1.055)**2.4
  rgba[count:,:,3]=1.
  info['fallback']=rgba
 np.savez_compressed(out,v=v,f=f,t=t,**info)
def source(code):
 # Verify stable archive bytes before unpacking any assets. The source ZIP is
 # never written to the project. Paths are derived from the fixed pose list.
 from urllib.request import urlopen
 import subprocess
 assert code in EXTRA
 pose='HSR0'+code[:3]+'-Body-'+code[3:]
 p=DATA/(code+'.json');row=json.loads(p.read_text())
 url=BASE+'data/'+pose[:7]+'/'+pose+'/scans/'+pose+'-Scan-LOD2.zip'
 assert url==row['locator']
 with urlopen(url,timeout=50) as f:raw=f.read(42*1024*1024)
 assert hashlib.sha256(raw).hexdigest()==row['sha256']
 with zipfile.ZipFile(io.BytesIO(raw))as z:
  obj(z.read(next(x for x in z.namelist() if x.lower().endswith('.obj'))),p.with_suffix('.npz'))
  with tempfile.TemporaryDirectory()as tmp:
   path=Path(tmp)/'diffuse.png'
   path.write_bytes(z.read(next(x for x in z.namelist() if x.lower().endswith('diffuse.png'))))
   subprocess.run(['sips','-Z','2048','-s','format','jpeg','-s','formatOptions','94',str(path),'--out',str(p.with_suffix('.jpg'))],capture_output=True,check=True)
def read(code):
 import fitting
 raw=DATA if code in EXTRA else CLOSET
 with np.load(raw/(code+'.npz'))as d:
  v=d['v'];f=d['f'];t=d['t']
 v=fitting.repair(v,f)
 v[:,2]-=np.min(v[:,2])
 return v,f,t

# Hip, left knee, left ankle, right knee, right ankle. Millimetres in the
# survey's +Y forward, Z up frame. Derived from sections of each clothed mesh.
LANDMARKS={
 '081034':((-14,-117,905),(-115,-127,484),(-62,-116,93),(105,87,484),(175,18,94)),
 '112023':((106,12,865),(-38,-34,475),(-75,-39,89),(217,-56,475),(250,-63,91)),
 '015049':((155,-23,886),(78,-27,477),(90,-49,122),(286,18,478),(265,-81,126)),
 '023046':((-2,-24,849),(-102,-17,474),(-111,-45,89),(123,-16,474),(124,-68,89)),
 '027038':((-37,-18,851),(-95,85,467),(-100,-12,94),(80,-24,461),(61,0,92)),
 '028053':((-24,-15,844),(-87,-57,455),(-56,-74,90),(60,1,451),(54,-42,90)),
 '042018':((42,-42,960),(-96,-63,529),(-145,-86,102),(171,-63,537),(228,-68,98)),
 '081050':((-12,-76,890),(-75,-126,487),(-21,-146,93),(115,89,491),(195,36,90)),
 '102034':((-32,-59,872),(-113,70,459),(-160,92,88),(38,-142,473),(5,-150,96)),
 '102052':((15,-58,878),(-80,131,468),(-164,111,85),(93,-95,466),(61,-97,87)),
 '027048':((-72,-43,837),(-129,-27,453),(-93,-36,93),(76,49,470),(109,-6,92)),
}
# spread, left/right foot distance from current nosing, spinal lean,
# head rotation and pitch, motion family, seated pelvic height.
BODIES={
 '081034':(.11,.431,.469,-.123,.01,-.01,'wave',.119),
 '112023':(.121,.468,.449,-.087,.05,-.035,'phone',.135),
 '015049':(.102,.436,.405,.017,-.128,-.082,'selfie',.121),
 '023046':(.158,.436,.454,-.125,.041,-.109,'read',.149),
 '027038':(.121,.421,.397,-.062,.336,-.008,'pockets',.146),
 '028053':(.073,.42,.42,-.173,-.063,-.147,'message',.131),
 '042018':(.172,.473,.49,-.115,-.728,-.092,'locked',.154),
 '102052':(.135,.429,.463,.075,-.438,-.073,'seated',.12),
 '102034':(.113,.417,.408,-.109,-.755,.093,'together',.133),
 '027048':(.093,.424,.375,-.093,-.066,.018,'picture',.128),
 '023017':(.183,.447,.406,-.259,.306,-.129,'rest',.127),
 '027025':(.122,.424,.405,-.205,-.484,-.581,'writing',.128),
 '028021':(.062,.436,.411,-.151,-.024,-.184,'message',.13),
 '042003':(.176,.463,.445,-.053,-.394,.045,'folded',.151),
 '161013':(.143,.438,.458,-.107,.285,-.027,'cup',.136),
 '015032':(.108,.473,.479,-.184,-.022,-.623,'writing',.126),
 '040023':(.157,.496,.512,-.124,1.133,-.409,'folded',.162),
 '102019':(.127,.476,.493,-.174,-.082,-.095,'message',.127),
 '112018':(.136,.496,.501,-.152,-.933,-.338,'pockets',.138),
}
BASES=('081050','112065')
LOWER=('015032','040023','102019','112018')
CODES=tuple(BODIES)+BASES
SWINGS={
 '023046':((-.257,-.006,.787),None),
 '081050':((-.271,-.078,.792),None),
}
def host():
 import bpy
 bpy.ops.wm.read_factory_settings(use_empty=True)
 s=bpy.context.scene;s.render.threads_mode='FIXED';s.render.threads=1
 return s
def loadbody(c,s):
 import bpy
 v,f,t=read(c)
 m=bpy.data.meshes.new(c)
 m.from_pydata(v.tolist(),[],f.tolist());m.update()
 m.uv_layers.new(name='Survey').data.foreach_set('uv',np.ascontiguousarray(t.ravel(),'f4'))
 if c=='023046':
  attr=m.color_attributes.new(name='Source colour',domain='CORNER',type='FLOAT_COLOR')
  with np.load(DATA/(c+'.npz')) as raw:attr.data.foreach_set('color',raw['fallback'].ravel())
 # Pattern mask in the undistorted garment frame. Keep face, hair and
 # footwear clear and protect hands using the photographed colour in shader.
 from gait import smoothstep
 z=v[:,2]/max(v[:,2])
 torso=smoothstep(.424,.529,z)*(1.-smoothstep(.769,.858,z))
 if c=='015049':torso*=smoothstep(.559,.614,z)
 attr=m.attributes.new(name='Cloth',domain='POINT',type='FLOAT')
 attr.data.foreach_set('value',np.ascontiguousarray(torso,'f4'))
 ob=bpy.data.objects.new(c,m)
 s.collection.objects.link(ob)
 return ob,v,f

def place(s,ob,v,f,c):
 import bpy,gait,study_pose as chair
 from mathutils import Vector as V
 if c in BASES:return v.copy(),{}
 gait.LANDMARKS.update(chair.EXTRA);gait.LANDMARKS.update(LANDMARKS)
 gait.SWINGS.update(SWINGS)
 chair.CASES.update(BODIES)
 body=v
 if c=='015049':body=v[(v[:,0]<.337)&(v[:,2]<1.716)]
 bones=gait.skel(c,body)
 w=gait.weight(v,f,bones,c)
 arms={}
 if c in ('042003','042018'):
  # Keep already folded forearms intact. Their middle knuckles are close
  # to the hip crease and can otherwise follow the moving thigh.
  z=v[:,2];x,y=v[:,0],v[:,1]
  hip=bones['Balance'][0]
  q=gait.smoothstep(hip.y+.103,hip.y+.182,y)*gait.smoothstep(hip.z-.229,hip.z-.152,z)*(1.-gait.smoothstep(hip.z+.14,hip.z+.192,z))
  w*=1.-q[:,None];w[:,list(bones).index('Spine')]+=q
 arm=gait.bind(ob,s.collection,bones)
 gait.attach(ob,w,bones)
 rest={k:arm.data.bones[k].matrix_local.copy()for k in bones}
 soles=gait.get_sole(v,w,bones,c)
 pose=chair.sit(bones,soles,c,.198,.003,.093 if c in LOWER else .074,.33)
 for side in chair.SIDES:
  key='Upper arm.'+side
  if key not in bones:continue
  i=chair.SIDES.index(side);sign=2*i-1
  k=pose['Tibia.'+side]@bones['Tibia.'+side][0]
  goal=None
  if c=='023046':goal=k+V((.014*sign,.028,.114))
  if c=='161013':goal=k+V((-.026,-.039,.051))
  if c in ('015032','027025'):
   goal=k+V((-.032*sign,-.019,.124))
   if not i:goal.x=-.039
   goal.z+=.029*(1-i)
  if goal:
   elbow,p=chair.chain(bones,pose,key,'Sleeve.'+side,goal,V((sign*.18,-.254,-.62)),True)
   arms[side]=[list(k),list(elbow),list(p)]
 if c in ('112065','015049','027048','112023','081034'):pose['Head']=pose['Thorax']
 gait.key(arm,rest,bones,pose,1,{})
 s.frame_set(1)
 sitting=chair.readback(ob).copy()
 if c in ('042003','042018'):
  x,y,z=v.T
  cx,cy=(.058,.232)if c=='042003'else (.042,.141)
  radius=np.abs(x-cx)
  # Both hands clasped together. Lift both wrists onto the top of the
  # thigh, fading up the sleeves so the elbows can stay by the shirt.
  g=gait.smoothstep(-.069,-.01,y-cy+.321*radius)*gait.smoothstep(.748,.86,z)*(1.-gait.smoothstep(1.016,1.206,z))
  g*=1.-gait.smoothstep(.142,.289,radius)
  into=np.array([x-cx,.223+(y-cy)*.89-.29*radius,.356+(z-.945)*.81-.14*(y-cy)]).T
  sitting+=g[:,None]*(into-sitting)
 ob.parent=None;ob.modifiers.clear()
 bpy.data.objects.remove(arm,do_unlink=True)
 return sitting,arms
def bed(v,c):
 """Type-specific contact correction after the dual quaternion skin pass."""
 from gait import smoothstep
 v=v.copy();x,y,z=v.T
 if c in BASES:
  z[:]=np.maximum(.0012,z-.00025)
  return v
 if c=='028021':
  # Gather the free hem of the coat on the stone beside the wearer.
  # The open coat runs below the standing hip and must not follow the boot.
  hem=(y<.14)&(z<.055)
  z[hem]=.0025+.007*np.logaddexp(0.,(z[hem]-.0025)/.007)
 # Main stairs have 28 cm runs, return stairs have 34.16 cm runs.
 d=(3.074/9 if c in LOWER else .28)
 near=(abs(x)<.233)&(y>-.288)&(y<.007)&(z>-.115)
 h=float(np.quantile(z[near],.033))
 weight=(1-smoothstep(.018,.192,z))*(1-smoothstep(.011,.13,y))*smoothstep(-.136,-.087,z)
 z-=min(.06,max(-.039,h))*weight
 support=.0022+.004*np.logaddexp(0.,(z-.0022)/.004)
 z+=(support-z)*weight
 # The convex portion under the back pocket meets the next riser.
 y+=np.maximum(0.,-.28+.012-y)*(1.-smoothstep(.151,.208,z))
 for sign in (-1,1):
  foot=(z<-.211)&(x*sign>=0)
  if foot.sum()<3:continue
  depth=np.quantile(z[foot]+.33,.085)
  z[foot]=-.3284+.0023*np.logaddexp(0.,(z[foot]+.3284-depth)/.0023)
  y[foot]+=max(0.,d+.011-float(np.min(y[foot])))
 return v
def resolve(v,c):
 # Correct tiny tread intrusions on the final triangles as well as the
 # original points. Regions just ahead of a riser have a small safety offset.
 out=v.copy();x,y,z=out.T
 if c in BASES:
  z[:]=np.maximum(.0012,z);return out
 if c=='028021':z[y<.126]=np.maximum(.002,z[y<.126])
 d=3.074/9 if c in LOWER else .28
 for n in (-2,-1,0,1):
  front=-d*n+.008;alt=.165*n+.0018
  inside=(y<front)&(z<alt)
  shift=inside&((front-y)<(alt-z))
  y[shift]=front
  z[inside&~shift]=alt
 return out
def compact(s,ob,c,v,ratio):
 import bpy
 from gait import smoothstep
 m=ob.data
 m.vertices.foreach_set('co',np.ascontiguousarray(v.ravel(),dtype='f4'));m.update()
 # Keep the greatest triangle density at the face and fingertips.
 h=ob.vertex_groups.new(name='Reduction priority')
 z=v[:,2]
 g=smoothstep((.53 if c not in BASES else 1.25),(.68 if c not in BASES else 1.49),z)
 g=np.maximum(g,.75*smoothstep(.105,.265,v[:,1])*smoothstep(.016,.234,z))
 mask=np.rint(g*16).astype(int)
 for k in np.unique(mask):h.add(np.flatnonzero(mask==k).tolist(),1-k/16.,'REPLACE')
 mod=ob.modifiers.new('Study LOD','DECIMATE');mod.ratio=ratio
 mod.use_collapse_triangulate=True;mod.vertex_group=h.name;mod.vertex_group_factor=8.
 bpy.context.view_layer.update()
 evaluated=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
 mesh=evaluated.data
 points=np.empty((len(mesh.vertices),3),'f4');mesh.vertices.foreach_get('co',points.ravel())
 faces=np.empty((len(mesh.polygons),3),'i4');mesh.polygons.foreach_get('vertices',faces.ravel())
 tex=np.empty((len(faces),3,2),'f4');mesh.uv_layers[0].data.foreach_get('uv',tex.ravel())
 cloth=np.empty(len(points),'f4');mesh.attributes['Cloth'].data.foreach_get('value',cloth)
 info={'cloth':cloth}
 if c=='023046':
  data=np.empty((len(faces),3,4),'f4')
  mesh.color_attributes['Source colour'].data.foreach_get('color',data.ravel());info['fallback']=data
 return points,faces,tex,info
def contact_pass(v,f,c):
 # Decimation can lift the under-foot extremum in low-density sole meshes.
 # Make both shoes bear on the stone at 1.2–2.0 mm, tapering out below
 # the ankle. This leaves the photographic silhouette at the calf intact.
 import fitting
 from gait import smoothstep
 x,y,z=v.T
 datum=0. if c in BASES else -.33
 for shoe in fitting.islands(v,f,datum-.022,datum+.112,4):
  low=min(z[shoe])-datum
  if low>.015:continue
  z[shoe]+=(np.clip(low,.0012,.002)-low)*(1.-smoothstep(.009,.079,z[shoe]-datum))
 if c not in BASES:
  lip=.046 if c=='042003' else .028
  z[y<lip]=np.maximum(z[y<lip],.0018)
  seat=(abs(x)<.235)&(y<=.005)&(y>-.248)&(z<.082)
  if seat.any():
   z[seat]-=max(0.,min(z[seat])-.0022)*(1.-smoothstep(.016,.082,z[seat]))
 return v
def clean(v,f,t,attrs):
 # Collapse can generate a coincident pair on an open cuff or shoelace.
 # Keep corner and point attributes in step with the selected triangles.
 q=np.unique(np.sort(f,axis=1),axis=0,return_index=True)[1]
 q.sort();r=f[q]
 normals=np.cross(v[r[:,1]]-v[r[:,0]],v[r[:,2]]-v[r[:,0]])
 q=q[np.linalg.norm(normals,axis=1)>1.e-10]
 used,indices=np.unique(f[q].reshape(-1),return_inverse=True)
 extra={k:arr[used] if k=='cloth' else arr[q] for k,arr in attrs.items()}
 return v[used],indices.reshape(-1,3).astype('i4'),t[q],extra
def bake(c,folder=DATA):
 import bpy,resource
 assert c in CODES
 s=host();ob,v,f=loadbody(c,s)
 seated,arm=place(s,ob,v,f,c)
 fitted=resolve(bed(seated,c),c)
 ratio=.657
 if c in ('028053','027025','015049'):ratio=.726
 if c in ('023046','027038','027048','042003','102052'):ratio=.582
 if c in ('081034','112023','023017'):ratio=.553
 if c in LOWER:ratio=.602 if c in ('015032','040023') else .538
 if c in BASES:ratio=.469
 pts,tri,uv,attrs=compact(s,ob,c,fitted,ratio)
 pts,tri,uv,attrs=clean(contact_pass(resolve(pts,c),tri,c),tri,uv,attrs)
 assert np.isfinite(pts).all() and len(tri)<8100 and np.isfinite(uv).all()
 np.savez_compressed(folder/(c+'_pose.npz'),v=pts,f=tri,t=uv,**attrs)
 print(c,len(tri),pts.min(0).round(3),pts.max(0).round(3),'max displacement',round(float(np.max(np.linalg.norm(fitted-seated,axis=1))),4),'RSS',round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6,1),'arms',arm,flush=True)
if __name__=='__main__':
 if '--sources'in sys.argv:
  for code in EXTRA:source(code)
 elif '--bake'in sys.argv:
  for code in [c for c in sys.argv[1:] if c in CODES]or CODES:bake(code)
 else:print('Use --sources, or --bake with optional pose codes')
