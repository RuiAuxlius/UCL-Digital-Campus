"""Replay the 288 integrated samples of the browser probe as an editable
solar rig. Daylight and direct irradiance use different scales. No drivers,
handlers or internet access are needed to scrub the saved Blender timeline.
"""
from form import *
import csv,hashlib,json,os
import numpy as np
import bpy
from mathutils import Vector
import school
sys.path.insert(0,str(D))
from fastcurves import curves
SENSOR='P01    •    Brick above north bow'
FIELD='02   •   West light   /   22 June 2026 UTC'
LIGHT='Huntley   •   5 minute sun'
fields=['solar_alt_deg','azimuth_deg','total_Wm2','direct_Wm2','exterior_C','inside_flux_Wm2']+['cell_%d_C'%j for j in range(1,17)]
def values():
 rows=list(csv.DictReader((F/'example.csv').open()))
 assert len(rows)==288
 m={k:np.asarray([float(r[k])for r in rows],dtype=float)for k in fields}
 pos=[float(rows[0][ax+'_m'])for ax in 'xyz']
 assert all(r['date']=='2026-06-22' and r['utc']=='%02d:%02d'%(i//12,(i%12)*5) for i,r in enumerate(rows))
 sun=[];watts=[];colour=[];sky=[];east=.5635260489375714;north=.8260982944957639
 yaw=school.ang
 for i in range(288):
  alt=m['solar_alt_deg'][i];z=sin(alt*pi/180);a=m['azimuth_deg'][i]*pi/180
  E,N=sin(a)*cos(alt*pi/180),cos(a)*cos(alt*pi/180)
  x,y=east*E-north*N,north*E+east*N
  sun.append([x*cos(yaw)+y*sin(yaw),-x*sin(yaw)+y*cos(yaw),z])
  dni=0
  if z>0:
   mass=1/(z+.50572*(6.07995+alt)**-1.6364)
   dni=1361*(1+.033*cos(2*pi*173/365))*(.7**(mass**.678))*(1-.978*.27**1.547)
  watts.append(dni*.003283);sky.append(.012+.364*max(0.,min(1.,.18+z*3.1))+.39*max(0,z))
  rise=max(0,min(1.,z*2.65))
  colour.append([1.,.502+.411*rise,.276+.568*rise])
 return pos,m,np.array(sun),watts,colour,sky
def bake(shoot,cam):
 # Scene currently being edited remains active. Link only the architectural
 # collections. Independent world, lamp, sky intensity and shadow masses.
 pos,m,sun,w,col,sky=values();t=np.arange(1,289,dtype='f4')
 s=bpy.data.scenes.new(FIELD)
 for c in shoot.collection.children:
  if c.name.startswith(('172 ','173 ','175 ')):s.collection.children.link(c)
 for ob in shoot.collection.objects:
  if ob.type=='LIGHT'and ob.data.type=='POINT':s.collection.objects.link(ob)
 s.camera=cam;s.render.engine='CYCLES';s.cycles.samples=16;s.cycles.use_denoising=True;s.cycles.max_bounces=4
 s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
 s.render.fps=24;s.frame_start=1;s.frame_end=288;s.unit_settings.system='METRIC'
 s.view_settings.view_transform='AgX';s.view_settings.look=shoot.view_settings.look;s.view_settings.exposure=.14
 s.world=shoot.world.copy();s.world.name=FIELD
 curves(s.world.node_tree,t,{'nodes["Background"].inputs[1].default_value':sky},'Huntley • Skylight')
 capture=bpy.data.collections.new('174  /  Daylight rig and field observations');s.collection.children.link(capture)
 light=bpy.data.lights.new(LIGHT,'SUN');light.angle=.0138
 o=bpy.data.objects.new(LIGHT,light);o.location=(5,-12,18);capture.objects.link(o)
 Q=[]
 for vec in sun:
  q=(-Vector(vec)).to_track_quat('-Z','Y')
  if Q and q.dot(Q[-1])<0:q.negate()
  Q.append(q)
 o.rotation_mode='QUATERNION'
 curves(o,t,{'rotation_quaternion':np.array([tuple(q)for q in Q])},'Direction · five minutes UTC')
 curves(light,t,{'energy':w,'color':col},'Sun light • photographic scale')
 watch=bpy.data.objects.new(SENSOR,None);watch.empty_display_type='SPHERE';watch.empty_display_size=.069
 watch.location=pos;capture.objects.link(watch)
 for k,v in m.items():watch[k]=float(v[0])
 curves(watch,t,{'["'+k+'"]':v for k,v in m.items()},'P01 • Surface and inner layers')
 # Exact same reduced height-field triangles used by the numerical experiment.
 from site_context import city
 a,_=city(school)
 mesh=bpy.data.meshes.new('Distant buildings · shadow mesh')
 mesh.vertices.add(a.size//3);mesh.vertices.foreach_set('co',(np.round(a*128)/128).astype('f4').ravel())
 mesh.loops.add(a.size//3);mesh.loops.foreach_set('vertex_index',np.arange(a.size//3,dtype='i4'))
 mesh.polygons.add(len(a));mesh.polygons.foreach_set('loop_start',np.arange(0,a.size//3,3,dtype='i4'))
 mesh.update(calc_edges=True)
 cover=bpy.data.objects.new(mesh.name,mesh);capture.objects.link(cover)
 cover.visible_camera=False;cover.visible_glossy=False;cover.visible_transmission=False;cover.visible_diffuse=False
 cover.visible_shadow=True;cover.hide_select=True;cover.display_type='BOUNDS'
 for h in (0,4,8,12,16,20):s.timeline_markers.new('%02d:00 UTC'%h,frame=h*12+1)
 for label,k in [('Short wave','total_Wm2'),('Face temperature','exterior_C'),('Into room','inside_flux_Wm2')]:
  j=int(np.argmax(m[k]));s.timeline_markers.new('%02d:%02d   %s'%(j//12,j%12*5,label),frame=j+1)
 s['CSV SHA-256']=hashlib.sha256((F/'example.csv').read_bytes()).hexdigest()
 s['Description']='One frame per 5 min UTC. See the P01 empty for temperature through 16 wall cells. Scenario only. The light rig is scaled for photography.'
 s.frame_set(186)
 return dict(steps=len(t),fps=24,day='2026-06-22',utc=True,channels=len(m),shadow_triangles=len(a),source=s['CSV SHA-256'])
def verify():
 pos,m,sun,w,col,sky=values()
 s=bpy.data.scenes[FIELD];p=s.objects[SENSOR]
 assert (s.frame_start,s.frame_end)==(1,288)and s.camera
 assert hashlib.sha256((F/'example.csv').read_bytes()).hexdigest()==s['CSV SHA-256']
 err=angle=power=0.;n=0
 def scan(ob):
  a=ob.animation_data
  return {(f.data_path,f.array_index):f for f in a.action.layers[0].strips[0].channelbag(a.action_slot).fcurves}
 v=scan(p);q=scan(s.objects[LIGHT]);g=scan(s.objects[LIGHT].data);sk=scan(s.world.node_tree)
 from mathutils import Quaternion
 for i in range(288):
  for k,u in m.items():
   f=v['["'+k+'"]',0];err=max(err,abs(float(f.evaluate(i+1))-u[i]));n+=1
  rot=Quaternion([q['rotation_quaternion',j].evaluate(i+1)for j in range(4)])
  angle=max(angle,(rot@Vector((0,0,1))-Vector(sun[i])).length)
  power=max(power,abs(g['energy',0].evaluate(i+1)-w[i]),abs(sk['nodes["Background"].inputs[1].default_value',0].evaluate(i+1)-sky[i]))
 assert err<.0001 and angle<1e-5 and power<1e-5,(err,angle,power)
 return {'checked_wall_keys':n,'max_error':err,'sun_vector_error':angle,'light_error':power}

