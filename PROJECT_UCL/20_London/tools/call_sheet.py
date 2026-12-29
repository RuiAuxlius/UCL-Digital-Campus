"""Render actual geometry at calibration scale, using an orthographic camera."""
from pathlib import Path
import sys,math
D=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(D/'architecture'),str(D.parent/'19_Campus'),str(D.parent/'04_Scripts')]
import roster,bpy
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.render.fps=24
s.world=bpy.data.worlds.new('Day')
w=s.world.node_tree.nodes.get('Background');w.inputs[0].default_value=(.551,.602,.693,1);w.inputs[1].default_value=.642
bpy.ops.mesh.primitive_plane_add(size=400)
bpy.ops.object.light_add(type='AREA',location=(-1.5,-5.6,5.2));l=bpy.context.object;l.data.energy=627;l.data.size=4;l.rotation_euler=(Vector((0,0,.8))-l.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(0.,-16.,1.033));c=bpy.context.object;c.data.lens=71;c.data.type='ORTHO';c.data.ortho_scale=5.72;c.rotation_euler=(math.pi/2,0,0);s.camera=c
s.render.engine='CYCLES';s.cycles.samples=4;s.cycles.use_denoising=True;s.cycles.max_bounces=3;s.view_settings.look='AgX - Medium High Contrast'
s.render.resolution_percentage=100;s.render.resolution_x=1300;s.render.resolution_y=480
s.render.threads_mode='FIXED';s.render.threads=3
def run(cast,prefix):
 prior=[]
 for j in range(0,len(cast),5):
  for ob in prior:ob.hide_render=True
  codes=cast[j:j+5];prior=[]
  for i,code in enumerate(codes):
   p=roster.raw(code,s.collection);p.location.x=(i-2)*1.113;p.rotation_euler.z=math.pi
   prior.append(p)
   bpy.ops.object.text_add(location=(p.location.x,-.54,1.943))
   t=bpy.context.object;t.rotation_euler=(math.pi*.5,0.,0.);t.data.align_x='CENTER';t.data.size=.101;t.data.body=code
   if not bpy.data.materials.get('Ink'):m=bpy.data.materials.new('Ink');m.diffuse_color=(.067,.071,.073,1)
   t.data.materials.append(bpy.data.materials['Ink']);prior.append(t)
  print(codes)
  s.render.filepath=str(D/'tests'/(prefix+'_%d.png'%(j//5)))
  bpy.ops.render.render(write_still=True)
if __name__=='__main__':run(sys.argv[1:]or sorted(p.stem for p in roster.SRC.glob('*.npz')),'castF')
