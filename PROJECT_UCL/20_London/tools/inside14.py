"""A portable three-scene interior study. Extract exactly the active site layers
from the full Blender master. No imported street meshes or automatic scripts.
Use --list for library diagnostics or --check to re-open the published study.
"""
from pathlib import Path
import bpy,sys,json,re,hashlib,math,time
from mathutils import Vector
D=Path(__file__).resolve().parents[1];sys.path.insert(0,str(D/'fronts'))
from fabric import ambience
P=D.parent/'10_Master_Scenes/UCL_014.blend'
if not P.exists():P=D/'tests/UCL_014.blend'
L=D/'logs';m=json.loads((L/'UCL_014.json').read_text())
OUT=D.parent/'17_Exports/London/Workshop/Walking In.blend'
camid=lambda name:int(name.split(' · ')[0].split()[1]) if re.match(r'^CAM \d+ · ',name)else -1
sites=[
 ('01   IOE   /   Bedford Way',2300,104,['26 Bedford Way • Institute of Education'],['ioe14'],
  [*range(2300,2309),*range(64,69),104,105,1182,1193]),
 ('02   Ramsay Hall   /   Maple Street',2325,373,['74 Fitzrovia'],['ramsay14'],
  [*range(2320,2329),*range(740,758),*range(370,378)]),
 ('03   Mathematics   /   25 Gordon Street',2363,1023,['44 No 25 Gordon Street','54 Students’ Union UCL','56 Mathematics'],['maths14','landings14'],
  [*range(2340,2349),*range(2360,2371),*range(501,510),*range(530,540),*range(1440,1456),
   311,312,313,314,*range(1023,1030),*range(1077,1092),*range(1094,1099)])]
TRACKS={v['id']:(k,v)for k,v in m['tracks'].items()}
def digest(file):
 with file.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
code="""# 104 • IOE     370 / 372 / 373 • Ramsay     1023 / 1024 / 1029 • Maths
# Change SHOT here and Run Script. Set SHOT to 0 for the walk in this scene.
SHOT = 0
import bpy
w=bpy.context.window
s=bpy.context.scene
key=int(SHOT or s['Take a walk'])
pair=[(t,o) for t in bpy.data.scenes for o in t.objects if o.type=='CAMERA' and o.get('View number')==key]
if len(pair)!=1:
    raise ValueError('Read the scene index in 01   /   Cameras')
s,ob=pair[0]
if w and w.scene!=s:w.scene=s
s.camera=ob
s.frame_start=1
s.frame_end=int(ob.get('Duration',1))
s.frame_set(1)
for area in (bpy.context.screen.areas if bpy.context.screen else []):
    if area.type=='VIEW_3D':
        a=area.spaces.active
        a.use_local_camera=False
        a.camera=ob
        a.region_3d.view_perspective='CAMERA'
print(s.name,ob.name,s.frame_end,'frames')
"""
def layers(k):
 return [m['street_studies']['fronts.'+i]['collection']for i in k]
def group(parent,name):
 g=bpy.data.collections.new(name);parent.children.link(g);return g
def setup(s,main):
 s.render.engine='CYCLES';s.render.fps=24
 s.render.resolution_x=3840;s.render.resolution_y=2160;s.render.resolution_percentage=50
 s.render.film_transparent=False;s.render.image_settings.file_format='PNG'
 s.cycles.samples=48;s.cycles.use_denoising=True;s.cycles.preview_samples=8
 s.cycles.max_bounces=8;s.cycles.glossy_bounces=3;s.cycles.diffuse_bounces=4
 s.cycles.transparent_max_bounces=12;s.cycles.transmission_bounces=8
 s.cycles.sample_clamp_indirect=9.;s.cycles.use_adaptive_sampling=True
 s.cycles.adaptive_threshold=.035
 s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
 s.view_settings.exposure=.12
 s.unit_settings.system='METRIC';s.unit_settings.scale_length=1.
 sky=ambience(s,False);sky.name=s.name+'   /   Overcast'
 for o in s.collection.objects:
  if o.type=='LIGHT' and o.data.type=='SUN':
   o.data.energy=.396;o.data.angle=.46;o.data.color=(1.,.92,.826)
 s['Take a walk']=main;s['Source']='UCL_014.blend';s['Source SHA256']=m['sha256']
 s['Units']='Metres. Campus coordinates. Studio ground is for bounced light only.'
 s['Guide']='20_London/fronts/WalkingIn.md'
def studio(s,xyz,idx):
 # Leave a hole for lower landings. The distant apron gives the windows a
 # neutral bounce without claiming to include the district or street trees.
 c=group(s.collection,'%02d   /   Lighting • studio edge'%idx)
 x,y,z=xyz;z=-.29
 a=bpy.data.materials.get('Neutral • urban apron')
 if not a:
  a=bpy.data.materials.new('Neutral • urban apron');a.use_nodes=True
  t=a.node_tree.nodes.get('Principled BSDF');t.inputs['Base Color'].default_value=(.168,.163,.154,1);t.inputs['Roughness'].default_value=.73
 me=bpy.data.meshes.new('Studio / ground')
 vs=[(x+j*r,y+k*r,z)for r in (49.,230.) for j,k in ((-1,-1),(1,-1),(1,1),(-1,1))]
 me.from_pydata(vs,[],[(i,i+4,4+((i+1)%4),(i+1)%4)for i in range(4)])
 me.materials.append(a);o=bpy.data.objects.new('Urban bounce   /   hidden from editing',me);c.objects.link(o)
 o.hide_viewport=True
 return c
def expose(s,base,c):
 existing={tuple(round(v,3)for v in o.matrix_world.translation)for o in s.objects if o.type=='LIGHT'}
 added=0
 for entry in m['lighting']:
  if len(entry)<8:continue
  name,xyz,power,w,h,aim,color,path=entry[:8]
  if not any(path==tag or path.startswith(tag+' / ')for tag in base):continue
  pos=tuple(round(v,3)for v in xyz)
  if pos in existing:continue
  ld=bpy.data.lights.new(name,'AREA');ld.energy=power;ld.color=color
  ld.shape='RECTANGLE';ld.size=w;ld.size_y=h
  lamp=bpy.data.objects.new(name,ld);lamp.location=xyz
  lamp.rotation_euler=(Vector(aim)-Vector(xyz)).to_track_quat('-Z','Y').to_euler()
  lamp['Source collection']=path;c.objects.link(lamp);added+=1;existing.add(pos)
 print(s.name,added,'earlier lights',flush=True)
def trim(g):
 for c in list(g.children):
  if c.hide_render:g.children.unlink(c)
  else:trim(c)
 for o in list(g.objects):
  # Armatures intentionally have no renderable surface. They remain
  # essential to their visible children and the editable pose library.
  if o.hide_render and o.type not in ('ARMATURE','EMPTY'):g.objects.unlink(o)
def gather(*,edition=None):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.context.preferences.filepaths.save_version=0
 names=[k for title,hero,main,base,tags,ids in sites for k in base+layers(tags)]
 cameras={i for *_,ids in sites for i in ids}
 print('Reading',P.name, 'local collections and cameras',len(names),len(cameras),flush=True)
 with bpy.data.libraries.load(str(P),link=False)as (a,b):
  if '--list'in sys.argv:
   for name in sorted(a.collections):
    if re.search(r'^((26|44|54|56|74|172)\s)|Bedford Way|Ramsay Hall|Students. Union UCL|25 Gordon Street',name):print(name)
   print('Missing cameras',sorted(cameras-set(map(camid,a.objects))))
   return
  bad=set(names)-set(a.collections)
  if bad:raise ValueError((bad,[c for c in a.collections if re.search('^(26|44|54|56|74|172) ',c)]))
  b.collections=names
  b.objects=[o for o in a.objects if camid(o)in cameras]
 print('Local library loaded',len(b.collections),'collections',len(b.objects),'cameras',flush=True)
 cols={c.name:c for c in b.collections}
 cams={camid(t.name):t for t in b.objects}
 assert len(cols)==len(names) and len(cams)==len(b.objects)
 guide=['Walking In    /    UCL London','',
 'Select one of the three scenes. The active still opens at the foyer or stair.',
 'Select 02   /   Set camera.py in Scripting. Set SHOT and Run Script.',
 'For a walk in the active building, keep SHOT = 0. Space starts playback.',
 'The studio contains the active layers of each building and a neutral distant ground.',
 'For the pedestrian approaches, traffic, daylight controls and other sites see UCL_014.',
 'All lengths are metres. Walks are 24 frames per second. No scripts run on load.','',
 'Based in part on OpenStreetMap data © OpenStreetMap contributors, ODbL 1.0',
 'https://www.openstreetmap.org/copyright    /    Research in 20_London/fronts/WalkingIn.md','']
 if edition is not None:guide=edition.guide()
 for num,(title,hero,main,base,tags,ids) in enumerate(sites,1):
  s=bpy.context.scene if num==1 else bpy.data.scenes.new(title)
  s.name=title;setup(s,main)
  for name in base+layers(tags):
   c=cols[name];assert not c.hide_render,name
   if edition is None or name!=m['houses']['study']['collection']:trim(c)
   s.collection.children.link(c)
  light=studio(s,m['cameras'][str(hero)]['eye'],num)
  s.view_layers[0].update();expose(s,base,light)
  old=group(s.collection,'%02d   /   Cameras'%num)
  walks=group(old,'Walks   /   '+title);still=group(old,'Stills   /   '+title)
  guide+=['',title,'Walk '+str(main)+'   |   Still '+str(hero),'']
  for k in ids:
   if k not in cams:continue
   o=cams[k];n=1
   if k in TRACKS:
    label,row=TRACKS[k];n=row['frames'];walks.objects.link(o)
   else:
    label=m['cameras'][str(k)]['name'];still.objects.link(o)
   o['View number']=k;o['Duration']=n;o.data.display_size=.22
   guide+=['%4d    %-7s   %s'%(k,('%.1fs'%(n/24) if n>1 else ''),label)]
  s.camera=cams[hero];s.frame_start=1;s.frame_end=TRACKS[main][1]['frames'];s.frame_set(1)
  if edition is not None:edition.prepare(s,num,{k:cams[k]for k in ids if k in cams})
  assert cams[main].animation_data.action
  print('SCENE',s.name,len(s.objects),len(cams),flush=True)
 for name,body in [('01   /   Cameras','\n'.join(guide)+'\n'),('02   /   Set camera.py',code)]:
  txt=bpy.data.texts.new(name);txt.use_module=False;txt.write(body);txt.use_fake_user=True
 for screen in bpy.data.screens:
  for area in screen.areas:
   a=area.spaces.active
   if area.type=='TEXT_EDITOR':a.text=txt
   if area.type!='VIEW_3D':continue
   a.clip_start=.025;a.clip_end=1600.;a.overlay.show_overlays=False
   a.shading.type='SOLID';a.shading.color_type='MATERIAL'
   a.shading.show_cavity=True;a.shading.cavity_type='WORLD';a.use_local_camera=False
   a.region_3d.view_perspective='CAMERA';a.region_3d.view_camera_zoom=7.
 bpy.ops.file.pack_all()
 bpy.ops.wm.save_as_mainfile(filepath=str(OUT),compress=True)
def check(record_name='Inside14.json'):
 bpy.ops.wm.open_mainfile(filepath=str(OUT),load_ui=False,use_scripts=False)
 d=bpy.data
 assert len(d.scenes)==3 and not d.libraries
 assert not [i.name for i in d.images if i.source=='FILE'and not i.packed_file]
 assert d.texts['02   /   Set camera.py'].as_string().rstrip()==code.rstrip()
 info={}
 for title,hero,main,base,tags,ids in sites:
  s=d.scenes[title];assert s.camera['View number']==hero and s['Source SHA256']==m['sha256']
  actual={o['View number']:o for o in s.objects if o.type=='CAMERA'}
  assert all(s.collection.children.get(k)for k in layers(tags))
  assert all(k in actual for k in ids if k in (hero,main) or k>=2300)
  drift=[]
  for k,o in actual.items():
   if k in TRACKS:
    label,row=TRACKS[k]
    anim=o.animation_data
    try:channels=list(anim.action.fcurves)
    except AttributeError:
     channels=[q for layer in anim.action.layers for strip in layer.strips for bag in strip.channelbags if bag.slot_handle==anim.action_slot_handle for q in bag.fcurves]
    xyz=sorted([q for q in channels if q.data_path=='location'],key=lambda q:q.array_index)
    assert len(xyz)==3 and not o.parent and not o.constraints
    for time,idx in [(1,0),(row['frames'],-1)]:
     pt=Vector([q.evaluate(time) for q in xyz])
     drift.append((pt-Vector(m['routes'][label][idx])).length)
   else:drift.append((o.location-Vector(m['cameras'][str(k)]['eye'])).length)
  assert max(drift)<.003,max(drift)
  s.frame_set(1);info[title]=dict(objects=len(s.objects),cameras=sorted(actual),walks=sorted(set(TRACKS)&set(actual)),max_drift_m=max(drift),lights=sum(o.type=='LIGHT' for o in s.objects))
  print('CHECKED',title,len(actual),max(drift),info[title]['lights'],flush=True)
 record=dict(master=m['sha256'],sha256=digest(OUT),file=OUT.name,bytes=OUT.stat().st_size,scenes=info,packed=sum(bool(i.packed_file)for i in d.images),objects=len(d.objects),materials=len(d.materials),libraries=len(d.libraries))
 (L/record_name).write_text(json.dumps(record,ensure_ascii=False,indent=1)+'\n')
 print(record['bytes'],'bytes',record['objects'],'objects',record['materials'],'materials')
if __name__=='__main__':
 assert digest(P)==m['sha256']
 if '--check'not in sys.argv:gather()
 if '--list'not in sys.argv:check()
