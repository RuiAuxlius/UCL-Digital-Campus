"""Small, contiguous edition of the 015 master for orbiting, editing and Cycles.
The street, the basement, the canopy and the gallery share the campus frame.
No app, Python add-ons or linked assets are needed once built.
"""
from pathlib import Path
import os,sys,json,re,time,hashlib
import bpy
from mathutils import Vector
import inside14 as base, registration15
D=base.D;L=D/'logs'
P=D.parent/'10_Master_Scenes/UCL_015.blend'
if not P.exists():P=D/'tests'/P.name
m=json.loads((L/'UCL_015.json').read_text())
study='Between Two Gates'
OUT=D.parent/'17_Exports/London/Workshop'/(study+'.blend')
TRACKS={v['id']:(k,v) for k,v in m['tracks'].items()}
code="""# Between Two Gates   /   2500 Street  •  2502 Darwin  •  2501 Making
# Doorways   2403  •  2422  •  2450  •  2460  •  2482\n# Nine reference angles with matched crops   2520–2528
"""+base.code.split('\n',1)[1]
code=code.replace('SHOT = 0\nimport bpy','SHOT = 0\nGATE = -1.0    # -1 for camera default, 0 shut, 1 open\nIRON = -1.0    # same range for Torrington Place\nimport bpy')
code+="""
from math import pi
s.view_settings.exposure=float(ob['Print EV'])
s.render.resolution_x=int(ob.get('Plate width',3840))
s.render.resolution_y=int(ob.get('Plate height',2160))
phase=float(ob.get('Gate pose',1.)) if GATE<0 else GATE
for direction,sign in (('North',1),('South',-1)):
    hinge=s.objects['SG15 '+direction+' hinge']
    t=max(0.,min(1.,(phase-(0. if sign>0 else .054))/.946))
    hinge.rotation_euler[2]=sign*pi/2.*t**3*(10.+t*(6.*t-15.))
metal=float(ob.get('Iron pose',1.)) if IRON<0 else IRON
for iron in s.objects:
    if 'Iron rest' not in iron:continue
    side=iron['Iron direction']
    t=max(0.,min(1.,(metal-(0. if side<0 else .054))/.946))
    iron.rotation_euler[2]=iron['Iron rest']+side*(pi/2.+.025)*(1.-t**3*(10.+t*(6.*t-15.)))
bpy.context.view_layer.update()
"""
assert 'GATE = -1.0' in code
def exposure(k):
 # Absolute AgX offsets, based on proof prints in the isolated study.
 if 2403<=k<=2407:return .63
 if 2424<=k<=2427 or k in {2435,2436,2439,2502,2438,340}:return .112
 if 2445<=k<=2448 or k in {2483,2490,2511}:return .184
 if 2451<=k<=2454 or k==2417:return .22
 if 2455<=k<=2459 or k in {337,338,2418,2419}:return -.03
 if 2460<=k<=2465:return 1.184
 if k>=2466 and k<2500:return .971
 if k>=2400:return .746
 return .42
TAGS=['south15','darwin15','making15','lane15','petrie15','ford']
CORE=[m['street_studies']['fronts.'+t]['collection']for t in TAGS]
ROOMS=['58 Medical Sciences','48 UCL Engineering','24 Science Library','30 Petrie Museum']
STREET=['Public realm','32 London','Roads and footways','Ground.002','Datum','Street fittings','Footways and carriageways']
RETURN=['57 Chadwick','Chadwick Building','28 Grant Museum','43 Gower Street',
        '59 Andrew Huxley','Torrington Place • South entrance','Student Central (ULU)']
TREES=['Gower Street and Torrington Place','Neighbourhood','Autumn litter · kerbs']
PALETTE=[('01   /   Two gates • five recent surveys',CORE),('02   /   Rooms along the walk',ROOMS),
  ('03   /   Site, surfaces and rails',STREET),('04   /   Neighbours',RETURN),('05   /   Canopies and fallen leaves',TREES)]
ids=sorted({int(i)for t in TAGS if t.endswith('15')for i in m['street_studies']['fronts.'+t]['installed_cameras']} |
  {k for k in TRACKS if k>=2400 or k in (101,109,110,111,334,337,338,340,341,342,343,351,352,353,2201)} |
  {i for i in [*range(201,219),*range(410,415),*range(570,578),*range(584,593),*range(2140,2149)]if str(i) in m['cameras']})
def crop(c):
 # Keep the geometry and shading of every tree over the route. City-scale
 # scattering prototypes outside it have no bearing on a through walk.
 for obj in list(c.objects):
  if not obj.instance_collection:continue
  x,y,z=obj.location
  if not (36<x<275 and -128<y<46):c.objects.unlink(obj)
 for q in list(c.children):crop(q)
def gather():
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.context.preferences.filepaths.save_version=0
 names=[k for _,group in PALETTE for k in group]
 with bpy.data.libraries.load(str(P),link=False)as (r,w):
  bad=set(names)-set(r.collections)
  if '--list'in sys.argv or bad:
   print('Required collections not in library',bad)
   print('No camera',set(ids)-{base.camid(n) for n in r.objects})
   print([t for t in r.collections if any(k.casefold() in t.casefold()for k in ['Street fittings','neighbourhoo','ground.','torrington place','public realm','chadwick','Datum','Gower Street and','Malet Place • pav','footways','allotment'])])
   assert not bad
   return
  w.collections=names
  w.objects=[name for name in r.objects if base.camid(name)in ids]
  assert len(w.objects)==len(ids),(len(w.objects),len(ids))
 columns={c.name:c for c in w.collections}
 cams={base.camid(o.name):o for o in w.objects}
 assert len(columns)==len(names) and set(ids)==set(cams)
 s=bpy.context.scene;s.name=study;base.setup(s,2500)
 s['Source']=P.name;s['Source SHA256']=m['sha256']
 s['Guide']='20_London/fronts/South.md'
 s['Units']='Campus origin, metres. The surrounding city and stage timing live in the full master.'
 s['Photography']='20_London/fronts/lane15.md   •   original site photos are not embedded'
 s.view_settings.exposure=exposure(2460)
 for label,keys in PALETTE:
  folder=base.group(s.collection,label)
  for key in keys:
   c=columns[key]
   assert not c.hide_render,key
   base.trim(c)
   if key in TREES:crop(c)
   folder.children.link(c)
  print(label,len(folder.all_objects),'objects',flush=True)
 s.view_layers[0].update()
 lamps=base.group(s.collection,'06   /   Existing luminaires')
 # Earlier street and room lights were stored on the general lighting layer.
 # Source the full descriptions from the master, deduplicating by station.
 existing={tuple(round(v,3)for v in o.matrix_world.translation)for o in s.objects if o.type=='LIGHT'}
 for row in m['lighting']:
  if len(row)<8:continue
  name,xyz,power,w,h,aim,color,path=row[:8]
  if not any(path==tag or path.startswith(tag+' / ')for tag in ROOMS+RETURN+STREET):continue
  if not (39<xyz[0]<262 and -109<xyz[1]<31):continue
  pos=tuple(round(v,3)for v in xyz)
  if pos in existing:continue
  ld=bpy.data.lights.new(name,'AREA');ld.energy=power;ld.color=color
  ld.shape='RECTANGLE';ld.size=w;ld.size_y=h
  o=bpy.data.objects.new(name,ld);o.location=xyz
  o.rotation_euler=(Vector(aim)-Vector(xyz)).to_track_quat('-Z','Y').to_euler()
  o['Source collection']=path;lamps.objects.link(o);existing.add(pos)
 still=base.group(s.collection,'07   /   Photographic stations')
 tracks=base.group(s.collection,'08   /   Continuous walks')
 guide=['BETWEEN TWO GATES  /  UCL LONDON 015','',
  'One scene. All stations in metres. Film and walks play at 24 fps.',
  'To change view, select 02   /   Set camera.py under Scripting.',
  'Type a number into SHOT and Run Script. 0 selects the complete walk.',
  'IRON follows the same convention at Torrington Place. 2521 and 2522 start closed.',
  'GATE = -1 takes the default pose. Set 0 to close or 1 to open both Gower Street doors.',
  'For a lighter viewport you may hide 04 and 05 (neighbours and trees).',
  'For seasonal skies, the cast and traffic, open the full master or UCL London.',
  'Nothing runs automatically. Shortcuts and sources in 20_London/fronts/South.md.',
  'Map data © OpenStreetMap contributors, ODbL 1.0  /  https://www.openstreetmap.org/copyright',
  '','WALKS   /   frames, seconds, length in metres','']
 for k in sorted(ids,key=lambda k:(k not in TRACKS,k<2400,k)):
  o=cams[k];n=1
  if k in TRACKS:
   t,r=TRACKS[k];n=r['frames'];tracks.objects.link(o)
   assert o.animation_data and o.animation_data.action
   guide.append('%04d   %4d   %6.1f s   %6.2f m   %s'%(k,n,n/24,r['length'],t))
  else:
   t=m['cameras'][str(k)]['name'];still.objects.link(o)
   if k==2400:guide+=['','CAMERA STATIONS','']
   guide.append('%04d                       %s'%(k,t))
  o['View number']=k;o['Duration']=n;o['Print EV']=exposure(k);o.data.display_size=.17
 import leaf_motion15
 leaf_motion15.set_iron_phase(s,1.)
 registration15.install(base.group(s.collection,'09   /   Matched reference angles'),guide)
 s.camera=cams[2460];s.frame_start=1;s.frame_end=TRACKS[2500][1]['frames'];s.frame_set(1)
 guide+=['','Source  '+P.name,'SHA256  '+m['sha256'],'']
 for name,msg in [('01   /   Cameras','\n'.join(guide)),('02   /   Set camera.py',code)]:
  doc=bpy.data.texts.new(name);doc.use_module=False;doc.write(msg);doc.use_fake_user=True
 for screen in bpy.data.screens:
  for area in screen.areas:
   a=area.spaces.active
   if area.type=='TEXT_EDITOR':a.text=doc
   if area.type!='VIEW_3D':continue
   a.clip_start=.024;a.clip_end=1290.;a.overlay.show_overlays=False
   a.shading.type='SOLID';a.shading.color_type='MATERIAL';a.shading.show_cavity=True
   a.shading.cavity_type='WORLD';a.use_local_camera=False
   a.region_3d.view_perspective='CAMERA';a.region_3d.view_camera_zoom=7.
 bpy.ops.file.pack_all()
 print('Writing',len(s.objects),len(bpy.data.materials),'materials',flush=True)
 bpy.ops.wm.save_as_mainfile(filepath=str(OUT),compress=True)
def check():
 bpy.ops.wm.open_mainfile(filepath=str(OUT),load_ui=False,use_scripts=False)
 d=bpy.data;s=bpy.context.scene
 assert len(d.scenes)==1 and s.name==study and not d.libraries
 assert not [im.name for im in d.images if im.source=='FILE'and not im.packed_file]
 assert d.texts['02   /   Set camera.py'].as_string().strip()==code.strip()
 assert s['Source SHA256']==m['sha256'] and s.camera['View number']==2460
 assert all(d.collections.get(x) and not d.collections[x].hide_render for x in CORE+ROOMS)
 assert not (set(c['collection']for v in m['street_studies'].values()for c in v.get('superseded',())) & set(k.name for k in s.collection.children_recursive))
 cams={o['View number']:o for o in s.objects if o.type=='CAMERA'}
 assert set(cams)==set(ids)|set(registration15.PLATES)
 transfer=registration15.check(s,cams)
 delta=[]
 for k,o in cams.items():
  if k in registration15.PLATES:continue
  if k not in TRACKS:
   delta.append((o.matrix_world.translation-Vector(m['cameras'][str(k)]['eye'])).length)
   continue
  t,r=TRACKS[k]
  a=o.animation_data
  channels=[item for layer in a.action.layers for strip in layer.strips for bag in strip.channelbags if bag.slot_handle==a.action_slot_handle for item in bag.fcurves]
  xyz=sorted((f for f in channels if f.data_path=='location'),key=lambda f:f.array_index)
  assert len(xyz)==3 and not o.parent and not o.constraints
  for at,side in [(1,0),(r['frames'],-1)]:delta.append((Vector([f.evaluate(at) for f in xyz])-Vector(m['routes'][t][side])).length)
 assert max(delta)<.003,max(delta)
 import leaf_motion15
 leaves=leaf_motion15.leaves(s)
 for k in (2500,2501,2502,2403,2424,2453,2460,*registration15.PLATES,2460):
  view=re.sub(r'^SHOT = 0$',f'SHOT = {k}',code,flags=re.M)
  v={2403:.356,2424:0.}.get(k,cams[k].get('Gate pose',1.))
  if k in (2403,2424):view=view.replace('GATE = -1.0','GATE = '+str(v))
  exec(compile(view,'02   /   Set camera.py','exec'),{'__name__':'__main__'})
  assert all(abs(ob.rotation_euler[2]-leaf_motion15.angle(a,v))<.00001 for a,ob in leaves.items())
  it=cams[k].get('Iron pose',1.)
  for sign,p in leaf_motion15.iron(s).items():
   assert abs(p.rotation_euler[2]-p['Iron rest']-leaf_motion15.swing(sign,it))<.00001
  assert abs(s.view_settings.exposure-cams[k]['Print EV'])<.0001
  assert s.render.resolution_x==cams[k].get('Plate width',3840) and s.render.resolution_y==cams[k].get('Plate height',2160)
  assert s.camera==cams[k] and s.frame_end==s.camera['Duration']
 info={study:dict(objects=len(s.objects),cameras=sorted(cams),walks=sorted(set(cams)&set(TRACKS)),max_drift_m=max(delta),lights=sum(x.type=='LIGHT' for x in s.objects))}
 report=dict(photo_projection_transfer=transfer,master=m['sha256'],sha256=base.digest(OUT),file=OUT.name,bytes=OUT.stat().st_size,scenes=info,packed=sum(bool(i.packed_file)for i in d.images),objects=len(d.objects),materials=len(d.materials),libraries=len(d.libraries))
 (L/'Inside15.json').write_text(json.dumps(report,indent=1,ensure_ascii=False)+'\n')
 print('Verified',report['bytes'],'bytes',len(cams),'cameras',max(delta),'m peak drift',flush=True)
if __name__=='__main__':
 assert base.digest(P)==m['sha256']
 if '--check'not in sys.argv:gather()
 if '--list'not in sys.argv:check()
