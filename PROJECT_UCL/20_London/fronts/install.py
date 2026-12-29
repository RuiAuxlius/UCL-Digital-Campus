"""Commit verified street studies to a new editable master, never the film negative.
The source is read-only. Keep the released film and weather products anchored
to their own numbered master and re-export only what is explicitly requested.
"""
from workshop import *
import argparse
root=D.parent/'10_Master_Scenes';L=D/'logs'
def hold(source,additions,dest,preview=False):
 assert dest!=source and dest.startswith('UCL_') and dest[4:].isdigit()
 info=json.loads((L/(source+'.json')).read_text())
 old=root/(source+'.blend');target=(D/'tests' if preview else root)/(dest+'.blend')
 if preview and (root/(dest+'.blend')).exists():raise ValueError('That version is already released')
 rev=dest[4:]
 campus=any(hasattr(mod,'MATERIALS') for mod in additions)
 assert digest(old)==info['sha256']
 if not preview and target.exists():raise FileExistsError('Retain the existing release and choose a new version')
 for mod in additions:
  if hasattr(mod,'MATERIALS'):continue
  stamp=json.loads((L/(mod.name+'.json')).read_text())
  assert stamp['blend_sha256']==digest(W/stamp['blend'])
  assert stamp['readback']['assets'] and stamp['readback']['views']>0
  assert all(r['clearance']>0 for cat in stamp['envelopes'].values()for r in cat['nearby'])
 start=time.monotonic()
 bpy.ops.wm.open_mainfile(filepath=str(old),use_scripts=False,load_ui=False)
 bpy.context.preferences.filepaths.save_version=0
 scene=bpy.context.scene;d=bpy.data
 assert len(d.objects)==info['objects']
 info['street_predecessor']=dict(name=source,sha256=info['sha256'],packed=info['packed_inventory'],objects=info['objects'])
 info['name']=dest;info.setdefault('street_studies',{})
 for mod in additions:
  before={t.name for t in d.objects}
  if getattr(mod,'EXCAVATE',None) and not hasattr(mod,'adjust'):
   from gordon_cut import integrate
   changes=integrate(mod)
  if hasattr(mod,'MATERIALS'):
   from retain14 import retain
   cuts=retain(mod)
   if hasattr(mod,'adjust'):cuts['site_adjustment']=mod.adjust(scene)
  anchor,meta=make_layer(mod)
  if hasattr(mod,'MATERIALS'):
   meta['fabric_edits']=cuts
   from repath14 import world
   active=[];dark=[]
   for line in info['lighting']:
    if len(line)<8 or line[-1].rsplit(' / ',1)[-1] not in mod.REPLACE:
     active.append(line);continue
    dark.append(line)
   for tag,v,w,h,power,tint in mod.lights():
    eye=world(v,mod).tolist()
    if abs(math.sin(mod.ang))>.82:w,h=h,w
    active.append([mod.base+' | '+tag,eye,power,w,h,[eye[0],eye[1],eye[2]-2.],list(tint),meta['collection']+' / Arrival'])
   info['lighting']=active;meta['replaced_illumination']=dark
   for ob in list(d.objects):
    if ob.type!='LIGHT' or ob.hide_render or ob.parent or ob.name not in before:continue
    pos=ob.matrix_world.translation
    if any(sum((x-y)**2 for x,y in zip(pos,r[1]))<1.e-7 for r in dark):
     ob.hide_render=ob.hide_viewport=True;ob[rev+' • replaced']=mod.name
  if getattr(mod,'EXCAVATE',None) and not hasattr(mod,'adjust'):meta['ground_revision']=changes
  if getattr(mod,'REPLACE',()):
   archived=[]
   for oldname in mod.REPLACE:
    target_group=d.collections.get(oldname)
    assert target_group is not None and len(target_group.all_objects)>1,oldname
    assert target_group in list(scene.collection.children_recursive)
    assert not target_group.hide_render and not target_group.hide_viewport,oldname
    target_group['Superseded by']=meta['collection']
    target_group.hide_render=target_group.hide_viewport=True
    archived.append(dict(collection=oldname,objects=len(target_group.all_objects)))
   meta['superseded']=archived
  anchor.location=(*mod.foot[0],0);anchor.rotation_euler.z=mod.ang
  anchor['Metres']=True;anchor['Origin']=source;anchor['Street study']=mod.name
  cameras,columns=angles(mod,True)
  meta['installed_cameras']=list(columns)
  assert not set(columns)&set(info['cameras'])
  for i,cam in cameras.items():assert cam.name.startswith('CAM %d · '%i)
  info['cameras'].update(columns)
  key='fronts.'+mod.__name__
  info['modules'].append(key);info['layer_delta'][key]=meta['polygons']
  info['source_faces']+=meta['polygons'];info['source_vertices']+=meta['vertices']
  info['materials']=sorted(set(info['materials'])|set(meta['finishes']))
  info['street_studies'][key]=meta
  extra=sorted(set(o.name for o in d.objects)-before);meta['added_objects']=extra
  print('NEW',key,len(extra),'objects, cameras',list(cameras),flush=True)
  if hasattr(mod,'MATERIALS'):
   note=d.texts.new(rev+' • '+mod.name+'.txt')
   note.write('University College London    /    '+mod.name+'    /    '+rev+'\n')
   note.write('See fronts/'+dest+'.md for the surveys and limits. Geometry beyond visible evidence is interpreted.\n')
   note.write('The complete original geometry, cameras and walks remain in '+source+'.blend.\n')
   note.write('Local metres. Parent '+anchor.name+'. The separate glTF contains only the new parts.\n')
   note.write('\n'.join('CAM '+k+'   •   '+r['name']for k,r in columns.items())+'\n')
   continue
  title=mod.name+'    /    street study'
  note=d.texts.new(title+'.txt')
  note.write('Public street study    /    '+mod.name+'\nPredecessor '+source+'\n\n')
  note.write('Disable collection '+meta['collection']+' to compare the original volume.\n')
  if meta.get('superseded'):
   note.write('Re-enable viewport and render on these original collections for comparison.\n')
   for item in meta['superseded']:note.write('   '+item['collection']+'\n')
   if meta.get('ground_revision'):
    change=meta['ground_revision']
    note.write('See 20_London/fronts/Gordon.md for the site, ground cut and evidence.\n')
    note.write('For the untouched ground or courtyard open '+source+'.blend. Alternative local mesh data reside in this file.\n')
    for row in change['datum']['edits']+change['annexes']:
     note.write(row['object']+'   |   original mesh   '+row.get('source',row.get('original',''))+'\n')
   else:note.write('See 20_London/fronts/Malet.md for the original address and roof evidence.\n')
  note.write('The facade is an approximation based on historical sources. It is not a measured survey.\n')
  note.write('The source material and physical assumptions are recorded at 20_London/fronts/README.md.\n')
  note.write('The separate glTF already uses the site transform. Do not add a second copy.\n\n')
  note.write('Local coordinates in metres, zero at the corner, with real street bearing on the parent object.\n')
  note.write('\n'.join('CAM '+k+'   •   '+r['name']for k,r in columns.items())+'\n')
  index=d.texts.get('02 • London.txt')
  if index:
   txt=index.as_string().rstrip()+'\n\n'+title+'\n'+note.as_string()
   index.clear();index.write(txt)
 if 'fronts.quoin' in info['street_studies'] and not info.get('street_walks'):
  from promenade import install,plans
  assert {'fronts.quoin','fronts.school','fronts.ford'}<=set(info['street_studies'])
  install(info)
  info['street_walks']=[row[0] for row in plans.values()]
  guide=d.texts.new('178 • Street walks.txt')
  guide.write('Public pavements   /   24 fps   /   1.23 m/s\n')
  for i,title,*rest in plans.values():
   route=info['tracks'][title]
   guide.write(f"CAM {i}   •   {title}   /   {route['length']:.2f} m   /   {route['frames']} frames\n")
  guide.write('\nCoordinates, forward direction and gaze keys live in fronts/promenade.py.\n')
  guide.write('The three walks show public exteriors and do not establish access to the buildings.\n')
 if campus:
  if rev=='016':
   # Keep the surveyed approaches in both predecessors intact. All 016
   # optics are world-space bookmarks and carry no route replacements.
   trace=dict(routes={},source=source,spaces=[m.name for m in additions])
   from company16 import register
   trace['study']=register(scene,info)
   info['houses']=trace
  elif rev=='015':
   from street15 import install as install_routes
   trace=install_routes(info,additions)
  else:
   from repath14 import install as install_routes
   install_routes(info,additions)
   trace=info['thresholds']
  note=d.texts.new(rev+' • Read me first.txt')
  note.write('UCL • London    /    '+('Student Centre, Jeremy Bentham Room and Bloomsbury Theatre' if rev=='016' else 'South Gate to Malet Place' if rev=='015' else 'Walking in')+'\n\n')
  note.write('Choose a camera number in 00 • UCL Studio.py and run the script.\n')
  for mod in additions:
   if not hasattr(mod,'MATERIALS'):continue
   note.write('\n'+mod.name+'\n')
   for k,n,*_ in mod.cameras():note.write(str(k)+'    '+n+'\n')
  note.write('\nOriginal walks retained at 24 fps\n' if rev=='016' else '\nRevised walks at 24 fps\n')
  for k,row in trace['routes'].items():note.write(k+'    '+row['title']+'\n')
 names=[o.name.split(' · ')[0] for o in d.objects if o.type=='CAMERA'];assert len(names)==len(set(names))
 scene['Street revision']=dest;scene['Film source']=scene.get('Film source',source)
 for screen in d.screens:
  for ar in screen.areas:
   if ar.type=='VIEW_3D':
    sp=ar.spaces.active;sp.clip_end=4200;sp.clip_start=.025;sp.region_3d.view_distance=8;sp.region_3d.view_location=scene.camera.location;sp.region_3d.view_perspective='CAMERA'
    sp.overlay.show_overlays=False;sp.shading.color_type='MATERIAL';sp.shading.show_cavity=True;sp.shading.cavity_type='WORLD'
 bpy.ops.file.pack_all()
 assert not d.libraries
 missing=[im.name for im in d.images if im.source=='FILE'and not im.packed_file]
 assert not missing,missing
 info['packed_inventory']=sorted(im.name for im in d.images if im.packed_file)
 info['used_datablocks']=dict(materials=len({slot.material for ob in d.objects for slot in ob.material_slots if slot.material}),**{k+'s':len({o.data for o in d.objects if o.type==k.upper()}) for k in ('light','camera')})
 info.update(objects=len(d.objects),library_count=0,linked_ids=0,cameras_total=len(d.cameras),materials_total=len(d.materials),lights_total=len(d.lights),packed_images=len(info['packed_inventory']),unique_mesh_polygons=sum(len(q.polygons)for q in d.meshes))
 assert info['unique_mesh_polygons']>sum(x['polygons']for x in info['street_studies'].values())
 bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True)
 info.update(sha256=digest(target),seconds=time.monotonic()-start)
 (L/(dest+'.json')).write_text(json.dumps(info,indent=1,ensure_ascii=False))
 print('SAVED',dest,info['sha256'],info['objects'],info['materials_total'],info['unique_mesh_polygons'],flush=True)
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('source');a.add_argument('dest');a.add_argument('additions',nargs='+')
 a.add_argument('--preview',action='store_true')
 opt=a.parse_args();hold(opt.source,[importlib.import_module(x)for x in opt.additions],opt.dest,opt.preview)
