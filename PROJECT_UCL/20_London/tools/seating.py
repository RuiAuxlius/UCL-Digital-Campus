"""Build and photograph seated characters with a unit stair under every actor."""
from call_sheet import *
from study_pose import *
F=D/'data/cast/Break.blend'
def make(chair=False):
 data={}
 for i,code in enumerate(('015032','027006','102019','040023','102022','112018','023017')):
  col=bpy.data.collections.new(('Bench 'if chair else'Seat ')+code);s.collection.children.link(col)
  ob,rig,bones,soles,rest=specimen(code,col,'Break')
  depth=.199 if chair else .074;step=.45 if chair else .33
  rise={'102019':.009,'027006':.011,'102022':.013,'112018':.014,'023017':.03}.get(code,0.)
  period=program(ob,rig,bones,soles,rest,code,depth,rise,step)
  s.frame_set(1)
  pressure=cushion(ob,step)
  v=readback(ob)
  readings=[]
  for j in range(25):
   s.frame_set(1+round(period*j/25));v=readback(ob)
   readings.append(interference(v,h=.45 if chair else .165)[0])
  s.frame_set(1)
  arr=np.array(readings)
  print(code,'bench' if chair else 'tread',np.round(arr.min(0),5),np.round(arr.max(0),5),'hem',pressure,flush=True)
  if not chair and '--save' in sys.argv:assert arr.min()>-.001
  data[code]=(ob,rig,col)
 return data
def preview(people,prefix):
 for obj in bpy.data.objects:
  if obj.name.startswith('Plane'):obj.hide_render=True
 for j in range(-4,5):
  bpy.ops.mesh.primitive_cube_add(location=(0.,-.28*j-.14,.165*j-1.))
  b=bpy.context.object;b.dimensions=(9,.28,2.)
  if not bpy.data.materials.get('Lime'):
   m=bpy.data.materials.new('Lime');m.diffuse_color=(.32,.319,.317,1.)
  b.data.materials.append(bpy.data.materials['Lime'])
  mod=b.modifiers.new('Nosing','BEVEL');mod.width=.007;mod.segments=2
 # camera and light are swung round to the students
 s.render.resolution_x=1170;s.render.resolution_y=482
 s.render.use_persistent_data=True;s.render.threads=3
 for i in range(0,len(people),3):
  sub=list(people)[i:i+3]
  for k,(ob,rig,col)in people.items():
   col.hide_render=k not in sub
   if k in sub:rig.location.x=(1-sub.index(k))*1.111
  for j,angle in enumerate([.16,-.83]if i==0 else ([.33]if i==3 else [-.86])):
   c.location=(16*sin(angle),16*cos(angle),2.96)
   l.location=(2.70,4.7,4.33);l.rotation_euler=(Vector((0,0,.441))-l.location).to_track_quat('-Z','Y').to_euler()
   c.data.ortho_scale=3.80 if not j else 3.63;c.rotation_euler=(Vector((0,.138,.335))-c.location).to_track_quat('-Z','Y').to_euler()
   s.render.filepath=str(D/'tests'/(prefix+'_%02d_%d.png'%(i,j)))
   bpy.ops.render.render(write_still=True)
people=make()
if '--check'in sys.argv or '--save'in sys.argv:bench=make(True)
if '--save'in sys.argv:
 bpy.data.batch_remove(ids=[o for o in list(s.collection.objects)])
 s.world=None;s.camera=None
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(F),compress=True)
elif '--check' not in sys.argv:preview(people,sys.argv[1]if len(sys.argv)>1 else 'treads')
