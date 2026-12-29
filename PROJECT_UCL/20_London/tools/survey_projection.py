"""Cross-check fitted lenses against bpy perspective, including distinct image widths."""
import sys,json
from pathlib import Path
D=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(D/'architecture'),str(D),str(D.parent/'19_Campus'),str(D.parent/'04_Scripts')]
from axis_fit import *
import pavement_marker,medallion_adjustment
import axis,campus_api as api
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
bpy.ops.wm.read_factory_settings(use_empty=True)
axis.views()
s=bpy.context.scene
c=bpy.data.cameras.new('Lens');o=bpy.data.objects.new('Comparison',c);s.collection.objects.link(o)
c.sensor_width=36.
s.render.resolution_percentage=100
maps={}
ref=axis.CONTROL
for k in (1880,1881,1882,1883):
 r=api.CAMERAS[k];w,h=r['fit_pixels'];q=ref[r['source']]
 c.lens=r['lens'];c.shift_y=r['shift']
 s.render.resolution_x=w;s.render.resolution_y=h
 o.location=r['eye']
 o.rotation_euler=(Vector(r['target'])-o.location).to_track_quat('-Z','Y').to_euler()
 o.rotation_euler.rotate_axis('Z',r['roll'])
 bpy.context.view_layer.update()
 xy=np.array([ref['xyr'][:2]+[.01],[5.67,-10.,2.948],[-9.56,-6.5,1.98],[-5.24,-8.3,3.67],[0,-.75,17.]])
 if k==1883:
  xyz=np.asarray([a[:3]for a in pavement_marker.markers(q['raw'])]+[xy[0]])
  expected=np.asarray([pavement_marker.project(q['raw'],a)for a in xyz])
 else:
  xyz=np.r_[xy,np.array([a['xyz']for a in data])]
  expected=project(q['params'],xyz)+[(w-1620)/2.,(h-1080)/2.+w*r['shift']]
  assert abs(c.lens-q['params'][5]*36./w)<.00001
 uv=np.array([world_to_camera_view(s,o,Vector(p))for p in xyz])
 observed=uv[:,:2]*[w,-h]+[0,h]
 error=np.linalg.norm(expected-observed,axis=1)
 print(k,w,h,'mm',c.lens,'maximum difference',max(error),'px median',np.median(error),'projected centre',observed[0 if k!=1883 else -1])
 assert max(error)<.012,(k,expected[:3],observed[:3])
 maps[k]=dict(name=r['source'],width=w,height=h,count=len(error),lens=c.lens,max_px=max(error),median_px=np.median(error))
(D/'logs/survey_projection.json').write_text(json.dumps(maps,indent=1))

