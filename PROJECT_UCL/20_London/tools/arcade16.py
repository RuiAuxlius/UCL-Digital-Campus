"""Build and remeasure eight internal spandrels below Donaldson Library.

One historic view supplies two visible arches. Six other profiles are
extrapolated using the four established bay widths on either side.
Both faces, soffit and double arris are modelled, with actual thickness.
The new high-level arcade is isolated from the historic master film.
"""
import sys,math,bmesh,bpy,json
from pathlib import Path
from collections import Counter
import numpy as np
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from refit16 import world,write
from letterpress16 import D,sha,read
PLAN=D/'fronts/bentham16_arc.json'
LAYER='JB    /    Interior arcade'
GATE='2804   /   Upper refectory'
def source():
 j=read(PLAN)
 for f,h in j['fixed_files'].items():assert h==sha(D/'fronts'/f)
 assert sha(D/'tools/arcadeprofile16.py')==j['solver']
 return j
def face(s):
 return next(o for o in s.objects if o.name.startswith('Main pier • jb16Lime'))
def panels(s,j):
 # The upper side pads formerly extended above the new crown returns.
 # Keep heights of the front-facing panels. Both pads on a jamb now fit
 # between the kick board and the spring line with the original gap.
 count=Counter()
 for o in s.objects:
  if o.type!='MESH'or not any('Piers and absorbers'in c.name for c in o.users_collection):continue
  title=o.name.split(' • ')[0]
  if title not in ('Subframe','Acoustic pad','Folded seam','Retainer'):continue
  a=world(o);z=a[:,2]-j['floor']
  end=np.zeros(len(a),bool)
  for left,right in j['opening']:
   end|=(np.abs(a[:,1]-left)<.096)|(np.abs(a[:,1]-right)<.096)
  mask=(abs(abs(a[:,0])-abs(j['axis']))<=.313)&end&(z>.88)
  if not mask.any():continue
  # Separate transforms keep the two bands aligned around each inner opening.
  finish=j['spring']-.052
  g=(finish-.937-.098)/2
  n=mask&(z>2.19)
  low=mask&~n
  z[low]=.937+(z[low]-.937)*g/1.226
  z[n]=finish-(3.487-z[n])*g/1.226
  a[:,2]=z+j['floor']
  assert max(z[mask])<j['spring']-.04
  write(o,a);count[title]+=int(mask.sum())
 print('Side panels',count,flush=True)
 assert count['Subframe']>0 and count['Folded seam']>0 and count['Retainer']>0
 return dict(count)
def fabric(s,j,layer,index,side,opening):
 x0=side*abs(j['axis'])-.387;x1=x0+.774
 # The final garden bay is a blind arch backed by the service lift.
 if side==1 and index==3:x1=7.2349
 y0,y1=opening;yc=(y0+y1)/2;r=(y1-y0)*.5
 rise=j['rise'];spring=j['floor']+j['spring']
 z1=j['floor']+4.745
 p=[];q=[];marks=[];m=88;rad=.0046
 for i,theta in enumerate(np.linspace(0,math.pi,m+1)):
  y=yc-r*math.cos(theta)
  z=spring+rise*math.sin(theta)
  if i==0:y-=.00075
  if i==m:y+=.00075
  # Rolled gypsum arris at each face, with a flat soffit between.
  row=[]
  for a in np.linspace(0,math.pi/2,5):
   row.append((x0+rad*(1-math.cos(a)),y,z+rad*(1-math.sin(a))))
  row.extend([(x0+x1-x,y,z) for x,y,z in row[::-1]])
  row.extend([(x1,y,z1),(x0,y,z1)])
  n=len(row)
  p.extend(row)
  if not i:continue
  k=(i-1)*n
  for a in range(n):
   b=(a+1)%n
   if a<9:marks.append(len(q))
   q.append([k+a,k+n+a,k+n+b,k+b])
 q.extend([list(range(n)),list(range(m*n,m*n+n))])
 name='Soffit    /    '+('Terrace'if side<0 else 'Garden')+'   '+str(index+1)
 mesh=bpy.data.meshes.new(name)
 mesh.from_pydata(p,[],q)
 assert not mesh.validate()
 bm=bmesh.new();bm.from_mesh(mesh)
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
 assert all(e.is_manifold for e in bm.edges)
 assert bm.calc_volume(signed=True)>.8
 bm.faces.ensure_lookup_table()
 for i in marks:bm.faces[i].smooth=True
 bm.to_mesh(mesh);bm.free();mesh.update()
 o=bpy.data.objects.new(name,mesh);layer.objects.link(o)
 mesh.materials.append(face(s).data.materials[0])
 o['Opening']=index+1;o['Toward']=side
 o['Blind']=side==1 and index==3
 o['Source']='UCL Laws, 2015'if side<0 and index>1 else 'Inferred from the adjacent span'
def camera(j):
 d=bpy.data.cameras.new(GATE);w,h=j['mosaic']
 d.lens=j['fx']*36/w;d.sensor_width=36;d.sensor_fit='HORIZONTAL'
 d.shift_x=.5-j['centre'][0]/w;d.shift_y=(j['centre'][1]-.5*h)/w
 d.clip_start=.018;d.clip_end=350;d.display_size=.062
 o=bpy.data.objects.new(GATE,d)
 m=Matrix(j['basis']).to_4x4();m.translation=Vector(j['eye'])
 o.rotation_mode='QUATERNION';o.matrix_world=m
 o['View number']=2804;o['Plate width']=3840;o['Plate height']=2560
 o['Original raster']=j['mosaic'];o['Reference']=j['source']
 o['Usage']='3:2 horizontal, 3840 x 2560. Geometry only. Historical event decor excluded.'
 return o
def apply(scenes):
 j=source()
 s=scenes[0]
 bpy.context.window.scene=s;s.view_layers[0].update()
 col=bpy.data.collections.new(LAYER)
 for a in scenes:
  a.collection.children.link(col)
  a['Loggia archive']=sha(PLAN)
  a['Interior study']='The plaster inner opening and the glazed window are separated by the aisle. Six bays inferred.'
 col['Plan']=sha(PLAN);col['Fittings']=json.dumps(panels(s,j),sort_keys=True)
 col.objects.link(camera(j))
 for side in (-1,1):
  for i,p in enumerate(j['opening']):fabric(s,j,col,i,side,p)
 s.view_layers[0].update()
 t=bpy.data.texts.new('04    /    Between the arches');t.use_fake_user=True
 t.write('JEREMY BENTHAM ROOM    /    Inside the arch\n'+
  'Select camera 2804 and set the render to 3840 x 2560 to test the interior.\n'
  'The three default views and the original campus film retain their framing.\n\n'
  '内拱与外窗隔着侧廊。内拱仅两跨能从 2015 年照片辨认，其他六跨是推断。'
  '灯位、墙面吸声材料和讲座布置来自不同时期，未重演宴会。\n\n'+j['source']+'\n'+j['map']+'\n'+j['modern']+'\n')
def check(s):
 j=source()
 layer=bpy.data.collections[LAYER]
 assert s['Loggia archive']==layer['Plan']==sha(PLAN)
 os=[o for o in layer.objects if o.type=='MESH'];assert len(os)==8
 assert layer.objects[GATE]['View number']==2804
 assert len(set((o['Opening'],o['Toward'])for o in os))==8
 assert all(o.name in s.objects for o in os)
 assert sum(o['Source'].startswith('UCL')for o in os)==2
 errors=[];count=0;room=[]
 for o in os:
  g=world(o);fs=[list(f.vertices)for f in o.data.polygons]
  tree=BVHTree.FromPolygons(g.tolist(),fs)
  x=o['Toward']*abs(j['axis']);y0,y1=j['opening'][o['Opening']-1]
  assert bool(o['Blind'])==(o['Toward']==1 and o['Opening']==4)
  if o['Blind']:assert abs(g[:,0].max()-7.2349)<1.e-5
  for u in np.linspace(-.956,.956,33):
   y=(y0+y1)/2+u*(y1-y0)*.5
   z=j['floor']+j['spring']+j['rise']*math.sqrt(1-u*u)
   for shift in (-.303,0.,.303):
    loc,n,f,d=tree.ray_cast(Vector((x+shift,y,j['floor']+2)),Vector((0,0,1)),3)
    assert loc and n.z<-.163
    errors.append(abs(z-loc.z));count+=1
  room.append([o.name,len(g),len(fs)])
 assert len(errors)==792 and max(errors)<.00093,max(errors)
 d=bpy.context.evaluated_depsgraph_get()
 cam=layer.objects[GATE]
 w,h=j['mosaic']
 mat=cam.calc_matrix_camera(d,x=w,y=h)@cam.matrix_world.inverted()
 pts=[]
 for p in j['jambs']:
  t=mat@Vector([*p,1.]);pts.append([(1+t.x/t.w)*w/2,(1-t.y/t.w)*h/2])
 err=np.linalg.norm(np.asarray(j['controls'])-pts,axis=-1)
 rms=math.sqrt(float(np.mean(err**2)))
 assert abs(rms-j['readings']['windows']['rms'])<.005
 # Cross each intrados at its midpoint. A horizontal ray in the hall
 # should find the bridge near the head, then clear it 40 mm below.
 poses=[]
 for o in os:
  side=o['Toward'];i=o['Opening']-1
  x=side*abs(j['axis']);y=np.mean(j['opening'][i])
  for up in (-.04,.04):
   eye=Vector((x-1.25*side,y,j['floor']+j['spring']+j['rise']+up))
   hit,where,no,ix,obj,m=s.ray_cast(d,eye,Vector((side,0,0)),distance=2.5)
   if up>0:assert hit and obj.name==o.name,(o.name,up,obj)
   elif o['Blind']:
    assert hit and obj.name.startswith('Existing lift enclosure') and abs(where.x-7.235)<.00002,(where,obj)
   else:assert not hit,(o.name,up,obj)
   poses.append([i,side,up,bool(hit)])
 result=dict(solid=len(room),sections=count,max_mm=round(float(max(errors))*1.e3,5),source=sha(PLAN),
  fitted=2,inferred=6,open=7,blind=1,sightlines=len(poses),camera_rms=round(rms,4),fittings=json.loads(layer['Fittings']),module=sha(Path(__file__)))
 print('Reopened the arcade',result,flush=True)
 return result
