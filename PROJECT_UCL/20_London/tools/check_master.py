"""Reopen with execution disabled. Check embedded files, camera controls and weather.
Only the locally generated studio text is tested. Never save over the inspected file.
"""
from pathlib import Path
import hashlib,sys,json,os,re,time
import numpy as np
p=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(p))
name=sys.argv[1]
src=p.parent/'10_Master_Scenes'/(name+'.blend')
if not src.is_file():src=p/'tests'/src.name
def sha(f):
 with f.open('rb')as h:return hashlib.file_digest(h,'sha256').hexdigest()
m=json.loads((p/'logs'/(name+'.json')).read_text())
assert m['sha256']==sha(src)
import bpy
start=time.monotonic()
bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
s=bpy.context.scene;d=bpy.data
assert not d.libraries and len(d.objects)==m['objects']
missing=[im.name for im in d.images if im.source=='FILE'and not im.packed_file]
assert not missing,missing
if '--index' in sys.argv:
 from film_shelf import index
 index(src,s,m['sha256'])
for db,key in [('cameras','cameras_total'),('materials','materials_total'),('lights','lights_total')]:
 count=len(getattr(d,db));stated=m[key]
 used={o.data for o in d.objects if o.type==db[:-1].upper()} if db!='materials' else {slot.material for o in d.objects for slot in o.material_slots if slot.material}
 print(db,count,'reported',stated,'references',len(used),'saved empty slots',sum(not slot.material for o in d.objects for slot in o.material_slots) if db=='materials'else 0,flush=True)
 if 'used_datablocks'in m:assert m['used_datablocks'][db]==len(used) and count==stated,db
 else:assert len(used)<=count<=stated,db
reopened={'source':src.name,'sha256':m['sha256'],'Blender':bpy.app.version_string,'objects':len(d.objects),'cameras':len(d.cameras),
 'materials':len(d.materials),'meshes':len(d.meshes),'lights':len(d.lights),'packed':sum(bool(o.packed_file)for o in d.images),
 'missing':missing,'library_links':len(d.libraries),'original_camera':s.camera.name,'scripts':[],'scenarios':[]}
print('Packed',reopened['packed'],m['packed_images'])
if 'used_datablocks'in m:
 assert reopened['packed']==m['packed_images']
 assert sorted(im.name for im in d.images if im.packed_file)==m['packed_inventory']
 assert not d.libraries
 if 'linked_ids'in m:assert m['library_count']==m['linked_ids']==0
 assert sum(len(o.polygons)for o in d.meshes)==m['unique_mesh_polygons']
else:
 assert reopened['packed']<=m['packed_images']
 print([q.name for q in d.images if q.name.endswith('hdr')])
for k in d.texts:
 if not k.name.endswith('.py'):continue
 source=k.as_string();compile(source,k.name,'exec')
 password=hashlib.sha256(source.encode()).hexdigest();reopened['scripts'].append([k.name,password])
 if k.name=='03 • Field.py':
  assert not k.use_module
  assert m['field_reader']['sha256']==password
  assert (p/'Explore/UCL_Campus_Fields.py').read_text()==source
studio=d.texts['00 • UCL Studio.py'].as_string()
# The two earliest film sets predate the per-shot sky switch. Verify the
# delivered camera data in these archives against the actual negative.
# Do not apply this branch to published masters or change their checks.
if name in ('StageA','StageB') and '--short' in sys.argv:
 (p/'logs'/(name+'_studio.txt')).write_text(studio)
 reopened['audit']='Archived negative and optical curves, not current Studio controls'
 # photograph.py refreshes the shooting copy from the edit before exposure.
 import reel
 reel.refresh(s)
 reopened['lens_source']='reel.refresh(s), as in photograph.py'
 expected=[1]if name=='StageA'else[2,3,6,8]
 for seq in expected:
  plan=reel.EDL[seq-1]
  neg=json.loads((p/'tmp/cut/rain'/('%02d'%seq)/'negative.json').read_text())
  conf=neg['setup'];assert conf['sha256']==m['sha256']and name==conf['source']
  cam=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('CAM %d ·'%plan['camera']))
  assert conf['cam']==plan['camera']and conf['sky']==plan['sky']
  assert set(map(int,neg['frames']))==set(range(plan['first'],plan['last']+1))
  captured=neg['frames']
  callbacks=len(set(tuple(v['position'])for v in captured.values()))
  # render_write on 5.2 returns the outer scene state (constant over a
  # consecutive render batch). Check the immutable lens table checksum,
  # then compare actual evaluations with this table outside render_write.
  _,table=reel.channel(plan,m.get('axis_setting',{}).get('centre'))
  assert hashlib.sha256(table.tobytes()).hexdigest()==conf['lens_motion'],seq
  s.camera=cam;diff=[]
  for k in [plan['first'],(plan['last']+plan['first'])//2,plan['last']]:
   s.frame_set(k);r=neg['frames'][str(k)];a=cam.data
   observed=[*cam.location,*cam.rotation_euler,a.lens,a.dof.focus_distance,a.dof.aperture_fstop,a.shift_y]
   stored=table[k-plan['first']+1][[0,1,2,3,4,5,6,8,9,7]]
   diff.append(float(np.max(np.abs(np.subtract(observed,stored)))))
  print('ARCHIVE',seq,cam.name,plan['first'],plan['last'],diff,flush=True)
  assert max(diff)<.00025,diff
  reopened['scenarios'].append(dict(camera=plan['camera'],sky=plan['sky'],first=plan['first'],last=plan['last'],errors=diff,lens_sha256=conf['lens_motion'],outer_callback_positions=callbacks))
 reopened['seconds']=time.monotonic()-start
 (p/'logs'/(name+'_open.json')).write_text(json.dumps(reopened,indent=1,ensure_ascii=False))
 print('Passed',name,len(reopened['scenarios']),'archive cameras',reopened['seconds'])
 sys.exit(0)
def case(cam,sky,expected=None,show=True,override=True,quality='preview'):
 source=studio;options=dict(CAMERA=cam,SETTING=sky,QUALITY=quality,TRAFFIC=show,PEOPLE=show,BANNERS=show,USE_SHOT_LIGHT=override)
 for field,val in options.items():
  source,n=re.subn(r"^"+field+r" = .*",field+" = "+repr(val),source,flags=re.M);assert n==1,field
 exec(compile(source,d.texts['00 • UCL Studio.py'].name,'exec'),dict(__name__='__main__'))
 c=s.camera;actual=s['Weather']
 assert c.name.startswith('CAM %02d ·'%cam)and actual==(expected or sky),(cam,sky,expected,c.name,actual)
 w=s.render.resolution_x;h=s.render.resolution_y
 assert w==dict(preview=960,review=1920,print=3840)[quality]
 if cam==1799 or 1801<=cam<=1817:
  assert h==round(w*17/40)
  if cam>1799:
   q=m['feature'][cam-1801]
   assert s.frame_start==s.frame_current==q['first']and s.frame_end==q['last']
 elif c.get('survey_pixels'):
  x,y=c['survey_pixels'];assert h==round(w*y/x)
 else:assert h==w*9//16
 petals=[ob for ob in d.objects if ob.type=='MESH'and ob.get('PG blossom')]
 assert all(ob.hide_render==(actual!='spring') for ob in petals)
 groups=[g for g in d.collections if g.name.startswith(('10 Life','42 London life','43 Moving','44 Public'))]
 assert groups and all(g.hide_render!=show for g in groups)
 if 'peacegarden'in m['modules']:assert petals
 if 'recess'in m['modules']:
  recess=[g for g in d.collections if g.name.startswith('65 April / Recess')]
  expected_recess=show and actual=='april'
  assert recess and all((not g.hide_render)==expected_recess for g in recess)
 if 'terrace_lights'in m['modules']:
  shades=[l for l in d.lights if l.name.startswith('Quad | lantern')]
  assert len(shades)==10
  if actual=='blue':assert max(l.energy for l in shades)>26.
  if actual=='april':assert max(l.energy for l in shades)<1.
 if m.get('theatre_cues'):
  wt=[l for l in d.lights if l.name.startswith('Gordon |')]
  assert len(wt)==31 and all(l.get('interior_watts') for l in wt)
  level={'night':.72,'blue':1.,'autumn':.172,'drizzle':.137,'winter':.115,'snow':.113}.get(actual,.018)
  assert all(abs(l.energy/l['interior_watts']-level)<1e-5 for l in wt)
  sign=[mat for mat in d.materials if mat.get('Gordon Street')]
  assert len(sign)==7 and all(abs(mat.node_tree.nodes['Gordon Street • dusk'].outputs[0].default_value-level*mat['Gordon Street'])<1e-5 for mat in sign)
  spots=[d.lights[x[0]] for x in m['theatre_cues']['lighting']]
  assert len(spots)==7 and all(l.type=='SPOT'for l in spots)
  assert len([l for l in spots if l.animation_data])==5
  if cam==1815:
   book=d.lights['LX | Book']
   opening=book.energy/book['interior_watts']
   s.frame_set(1187)
   plateau=book.energy/book['interior_watts']
   s.frame_set(s.frame_start)
   assert .27<=opening<.323 and abs(plateau-1.)<1e-5,(opening,plateau)
   reopened['recital']=dict(opening=opening,plateau=plateau,spots=len(spots),street=len(wt))
 energy=d.objects['Solar key'].data.energy
 assert np.isfinite(energy)and np.isfinite(s.view_settings.exposure)
 r=dict(camera=cam,sky=actual,requested=sky,people=show,width=w,height=h,ev=round(s.view_settings.exposure,4),
  first=s.frame_start,last=s.frame_end,blossom_objects=sum(not o.hide_render for o in petals),energy=round(energy,4))
 print(r,flush=True)
 reopened['scenarios'].append(r)
print('Read',reopened['original_camera'],len(d.objects),'in',time.monotonic()-start)
if m.get('houses'):
 extra=m['houses'];names=extra['study']['actors'];visits=[]
 assert len(extra['spaces'])==3 and len(names)>=7
 for obname in names:
  body=d.objects[obname];moved=body.get('seated_id')
  assert body.type=='ARMATURE' and m['seated'][moved]['node']==obname and body.animation_data
  assert any(child.type=='MESH' and child.get('seated_id')==moved and any(md.type=='ARMATURE' and md.object==body for md in child.modifiers)for child in body.children)
  assert np.linalg.norm(np.array(body.location)-np.array(m['seated'][moved]['anchor']))<.0001
 for key16 in ('fronts.student16','fronts.bentham16','fronts.theatre16'):
  patch=m['street_studies'][key16]
  assert not d.collections[patch['collection']].hide_render and len(patch['installed_cameras'])>=3
  for j,k in enumerate(patch['installed_cameras']):
   case(int(k),('overcast','blue','summer','rain')[j%4],quality='print')
   visits.append(int(k))
 reopened['houses']=dict(actors=names,cameras=visits)
if m.get('crossing'):
 starts15={v['id']:v['frames'] for v in m['tracks'].values()}
 checked=[]
 for static,track,weather in [(2403,2500,'overcast'),(2424,2502,'summer'),(2453,2501,'blue'),
                             (2460,2415,'rain'),(2494,2504,'drizzle'),(2481,2503,'spring'),
                             (2429,2438,'autumn'),(2475,2511,'night')]:
  case(static,weather,quality='print')
  case(track,weather,quality='review')
  assert s.frame_start==1 and s.frame_end==starts15[track],(track,s.frame_end,starts15[track])
  checked.append(dict(plate=static,track=track,frames=starts15[track],weather=weather))
 reopened['crossing']=checked
if m.get('thresholds'):
 starts={v['id']:v['frames']for v in m['tracks'].values()}
 for static,track,weather in [(2300,104,'overcast'),(2308,1193,'blue'),(2325,370,'summer'),(2326,373,'rain'),(2363,1023,'overcast'),(2367,1029,'blue')]:
  case(static,weather,quality='print')
  case(track,weather,quality='review')
  assert s.frame_end==starts[track],(track,s.frame_end,starts[track])
if 'axis'in m['modules']:
 for k in (1880,1881,1882,1883,787):case(k,'april',quality='print' if k==1881 else 'preview')
if 'terrace_lights'in m['modules']:
 case(1910,'summer')
 case(1915,'blue')
if 'recess'in m['modules']:case(1952,'april',show=False)
if m.get('orchestra_pit'):
 pit=m['orchestra_pit']
 places=[o.instance_collection.name for o in s.objects if o.instance_collection]
 seats=sum('WE folding 'in c for c in places)
 assert seats==pit['circle_seats']+pit['stalls_seats']==497,seats
 if m.get('houses'):
  active=[o.instance_collection.name for o in s.objects if o.instance_collection and not o.hide_render]
  folded=sum(c.startswith('Asset · BT16 chair ')for c in active)
  opened=sum(c.startswith('Asset · BT16 open')for c in active)
  old_active=sum('WE folding 'in c for c in active)
  assert (folded,opened,old_active)==(484,13,0),(folded,opened,old_active)
  assert sum(c.startswith('Asset · BT16 aisle arm')for c in active)==30
  reopened['houses']['seats']=dict(folded=folded,open=opened,archived=seats,aisle_arms=30)
 assets={k:sum('Pit • '+k in v for v in places) for k in ('Drums','Cello','Horn','Guitar','Violin','Keys','Reeds')}
 assert all(assets.values()),assets
 views={int(o.name.split(' ·',1)[0].split(' ')[1]) for o in s.objects if o.type=='CAMERA' and o.name.startswith(('CAM 208','CAM 209'))}
 assert set(pit['stations']).issubset(views) and 2094 not in views and len(pit['stations'])==15
 path=next(v for k,v in m['tracks'].items() if k.endswith('orchestra pit'))
 reopened['orchestra_pit']=dict(layout=pit['layout'],seats=seats,instruments=assets,cameras=pit['stations'],walk=path['id'])
 case(2080,'blue',quality='print');case(2084,'autumn');case(2095,'blue');case(2064,'blue')
 case(path['id'],'blue')
 assert s.frame_start==1 and s.frame_end==path['frames']
if '--short'in sys.argv:
 case(284,'spring',show=False,quality='print');case(1811,'rain','autumn');case(1803,'blue','rain')
 case(1799,'snow');case(11,'overcast')
else:
 for i,sky in enumerate(('overcast','rain','drizzle','spring','summer','autumn','winter','blue','night','snow')):
  case((2,284,11,1660,120,28,15,293,7,1799)[i],sky,show=i%2==0,quality=['review','preview','print'][i%3])
 for i in (17,14,13,1,2,12,4,15,3,6,8,7,9,5,11,10,16):
  case(1800+i,'summer',m['feature'][i-1]['sky'],quality='review')
 case(1804,'winter',override=False,quality='print');case(284,'rain')
if 'airborne'in m['modules']:
 for rec in m['flights']:
  case(rec['id'],'summer')
  assert s.frame_start==1 and s.frame_end==rec['frames']
 source=studio
 for key,val in dict(CAMERA=1981,SETTING='summer',DAY_SEQUENCE=True).items():
  source,n=re.subn('^'+key+' = .*',key+' = '+repr(val),source,flags=re.M);assert n==1
 exec(compile(source,'London day','exec'),dict(__name__='__main__'))
 day=[]
 for frame in [1,124,411,576,839,1044,1152]:
  s.frame_set(frame)
  day.append(dict(frame=frame,sun_wm2=round(float(d.objects['Solar key'].data.energy),5),sky=round(s.world.node_tree.nodes['Background'].inputs[1].default_value,5),lamp=round(d.lights['Quad | lantern 01'].energy,5)))
 assert day[0]['sun_wm2']==day[-1]['sun_wm2']==0. and day[3]['sun_wm2']>4
 assert day[0]['lamp']>21 and day[3]['lamp']<1 and day[-1]['lamp']>21
 print('Daylight',day)
 reopened['diurnal']=day
reopened['seconds']=time.monotonic()-start
(p/'logs'/(name+'_open.json')).write_text(json.dumps(reopened,indent=1,ensure_ascii=False))
print('Passed',name,len(reopened['scenarios']),'camera and lighting states',reopened['seconds'])

