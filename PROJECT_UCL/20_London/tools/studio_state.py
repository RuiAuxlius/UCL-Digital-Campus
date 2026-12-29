"""Write a reversible production checkpoint after a verified proof."""
from pathlib import Path
import sys,json,datetime,shutil
D=Path(__file__).resolve().parents[1];M=D.parent/'00_Project_Management';L=D/'logs'
key=sys.argv[1]
def read(p):return json.loads(p.read_text())
b=read(L/f'{key}.json');g=L/f'{key}_walk.json';a=read(g)if g.exists() else None
if a:assert b['sha256']==a['sha256']
s=M/'PROJECT_STATE.json';q=read(s)
if q.get('status')=='released'and not (M/'008_RELEASE.json').exists():shutil.copy2(s,M/'008_RELEASE.json')
data={k:b[k]for k in ('name','sha256','unique_mesh_polygons','objects','materials_total','cameras_total','lights_total','packed_images','modules')};data['walks']=len(b.get('tracks',{}))
if a:data.update({'collision_pass':dict(walk_frames=a['sample_count'],level='bevels'if a['full_bevel']else 'base mesh',events=a['events'] if isinstance(a['events'],int) else len(a['events']),plates=len(a['shots']),edit=a['cinema']),'unpacked':a['unpacked']})
local=D/'tests'/(key+'.blend')
if not local.exists():local=D.parent/'10_Master_Scenes'/(key+'.blend')
assert local.is_file()
data.update(file=str(local.relative_to(D.parent)),qa=str(g.relative_to(D.parent)) if a else '')
out={'project':'PROJECT UCL','phase':'London • production','units':'m','grid':'20_London/survey/report.json','status':'active','released':['10_Master_Scenes/UCL_008.blend','10_Master_Scenes/UCL_010.blend','10_Master_Scenes/UCL_East_001.blend'],'checkpoint':data,'next':sys.argv[2:],'limits':['No control-point survey','Interior measurements and circulation partly inferred','Not all UCL buildings and rooms modelled','London context is for orientation, not survey-grade reconstruction.']}
east='UCL_East_002'
p=D/'east'/'logs'/(east+'.json')
if p.exists()and (D.parent/'10_Master_Scenes'/(east+'.blend')).is_file():
 be=read(p);test=read(p.with_name(east+'_walk.json'))
 assert be['sha256']==test['sha256']
 out['released'].append('10_Master_Scenes/'+east+'.blend')
 out['east']={k:be[k]for k in ('name','sha256','objects','source_faces','packed_images')}
 out['east'].update(walks=len(be['tracks']),still_cameras=len(be['cameras']),walk_frames=test['sample_count'],events=len(test['events'])if isinstance(test['events'],list)else test['events'])
for j in ('actors','seated','cycles','traffic'):
 if j in b and isinstance(b[j],list):data[j]=len(b[j])
out['film']={'title':'After the Shower','score':'20_London/score/After the Shower.wav','fps':24,'frames':1440,'shots':{}}
for p in sorted((D/'tmp/cut/rain').glob('*/negative.json')):
 v=read(p);k=str(v['setup']['shot'])
 out['film']['shots'][k]=dict(verified=len(v['frames']),source=v['setup']['source'],spp=v['setup']['samples'],last=v['setup']['last'])
out['film']['verified_masters']={}
for v in (read(p) for p in sorted((D/'tmp/cut/rain').glob('*/negative.json'))):
 meta=v['setup'];code=meta['source']
 audit=L/(code+'_open.json')
 if not audit.is_file():continue
 last=read(audit)
 assert last['sha256']==meta['sha256'] and not last['missing'] and not last['library_links'],code
 out['film']['verified_masters'][code]=dict(sha256=last['sha256'],audit=str(audit.relative_to(D.parent)),reopened=len(last['scenarios']))
out['film']['exposed']=sum(z['verified']for z in out['film']['shots'].values())
out['film']['state']='source exposures'
final=D/'video'/'After the Shower.mp4'
if final.exists()and out['film']['exposed']==1440:
 out['film'].update(state='edited',file=str(final.relative_to(D.parent)))
if local.parent.name=='10_Master_Scenes' and data['file']not in out['released']:out['released'].append(data['file'])
work=[]
for check,model in (('Orchestra','Orchestra'),('Before_the_Call','Before the Call'),('Quad_Clock','Quad Clock'),('Wilkins','Wilkins'),('recital_open','Recital'),('Air','Air over the Portico'),('Inside14','Walking In'),('Edit14','Walking In Edit'),('WalkCamera','Walking Cameras'),('BedfordLanding','Bedford Landing')):
 row=L/(check+'.json');op=D.parent/'17_Exports/London/Workshop'/(model+'.blend')
 if row.is_file() and op.is_file():
  rec=read(row)
  work.append(dict(model=str(op.relative_to(D.parent)),audit=str(row.relative_to(D.parent)),sha256=rec.get('sha256')))
if (D/'half/verified.json').exists():
 score=read(D/'half/verified.json');web=read(D/'half/data-check.json')
 assert web['attacks']==score['attacks']==198 and all(score['rays'][c]['visible']==0 for c in ('audience','stage'))
 out['half_pit']=dict(web='20_London/half/index.html',mesh=web['sha256'],stations=web['stations'],piano=score['keys'],attacks=score['attacks'],probes=sum(score['rays'][c]['rays']for c in ('audience','stage')))
 work.append(dict(model='17_Exports/London/Workshop/Under the Apron.blend',audit='20_London/half/verified.json',sha256=score['sha256']))
for model in ('Malet Place','Huntley Street'):
 proof=L/(model+'.json')
 if proof.is_file():
  doc=read(proof)
  work.append(dict(model='17_Exports/London/Workshop/'+doc['blend'],audit=str(proof.relative_to(D.parent)),sha256=doc['blend_sha256']))
out['workshop']=work
out['additional_scenes']=[]
for ver,file,proof in [('21_Reading_Rooms','Reading Rooms.blend','research/reopened.json'),('22_Estates','Estates.blend','tests/reopen.json')]:
 here=D.parent/ver
 if not (here/proof).is_file():continue
 report=read(here/proof)
 assert (here/file).is_file()
 rec=dict(file=ver+'/'+file,audit=ver+'/'+proof,sha256=report['sha256'],scenes=len(report['scenes']))
 rec.update(cameras=sum(s['cameras']for s in report['scenes'].values()),walks=sum(s.get('walks',0)for s in report['scenes'].values()))
 out['additional_scenes'].append(rec)
if (L/'Before_the_Call.json').is_file():
 call=read(L/'Before_the_Call.json')
 entry=dict(total=call['frames'],sha256=call['sha256'],score=call['score_sha256'],shots=len(call['shots']),exposed=0)
 log=L/'Before_the_Call_exposure.json'
 if log.exists():
  m1=read(log)
  if m1['setup']['source']==entry['sha256']:entry['exposed']=len(m1['records'])
 done=L/'finish_Before the Call.json'
 if done.is_file()and (D/'video/Before the Call.mp4').is_file():
  m1=read(done)
  if m1['setup']['source']==entry['sha256']and m1['video_frames']==entry['total']:
   entry.update(sha256_film=m1['sha256'],file='20_London/video/Before the Call.mp4',exposed=m1['video_frames'])
 out['theatre_film']=entry
if (L/'bundle_Field.json').is_file():
 climate=read(L/'bundle_Field.json')
 day=L/'solar_browser.json'
 out['numerical']=dict(application=climate['path'],inputs=climate['inputs'],app_checked=climate['verified'],
    solar_day=read(day)if day.exists()else None)
if (D/'climate/checks/day/run.json').is_file() and 'numerical' in out:
 measure=read(D/'climate/checks/day/run.json')
 prepared=read(D/'climate/checks/day/geometry.json')
 if prepared['sha256']==out['numerical']['solar_day'].get('id'):
  out['numerical']['reference']={k:measure[k]for k in ['year','doy','wind_10m','wind_from','cloud','snap_min','thermal_dt_s','thermal_spin_days','rms_energy_balance_kWh_m2','max_energy_balance_kWh_m2','alarms']}
  out['numerical']['source_matches']=prepared['sha256']==b['sha256']
if (D/'wake/paths.json').is_file()and (L/'Air.json').is_file()and 'numerical' in out:
 pp=read(D/'wake/paths.json');cc=read(D/'wake/audit.json');air=read(L/'Air.json')
 assert air['data']==pp['source']==cc['sha256'] and air['source']==b['sha256']
 out['numerical']['paths']=dict(metadata='20_London/wake/audit.json',payload=air['data'],frames=air['frames'],slots=air['paths'],
                         samples=pp['decoded_samples'],traces=pp['segments'],segments=cc['solver']['continuous'],
                         crossings=cc['checks']['crossings'],alarms=cc['solver']['alarms'])
if (D/'observatory/timecode.json').is_file()and 'numerical' in out:
 fields=read(D/'observatory/timecode.json')
 assert fields['source']==b['sha256'] and fields['samples']==fields['probes']*fields['steps'][-1][1]
 assert fields['film']==read(L/'film_fields.json')['movie_sha256']
 out['numerical']['weather_film']=dict(fields,link='20_London/observatory/film.html')
if (D/'windroom/validation.json').is_file()and 'numerical'in out:
 ww=D/'windroom'
 val=read(ww/'validation.json')
 src=read(ww/'sources.json')
 assert val['html']==src['sha'] and src['sha256']==b['sha256'] and src['mesh']['triangles']==val['triangles']
 assert sum(w['miss']for w in val['streams'])==0 and len(val['air'])>=9
 out['numerical']['live_web']=dict(link='20_London/windroom/index.html',sha256=src['sha'],master=src['source'],triangles=val['triangles'],
    transient_tests=len(val['air']),compare=read(ww/'compare.json')['all'],cells=read(ww/'site.json')['count'],max_energy_error=read(ww/'spin.json')['worst'])
 if (ww/'reference.json').exists():
  transfer=read(ww/'reference.json')
  assert transfer['signature']['master_sha256']==b['sha256'] and transfer['wrong']==0
  out['numerical']['live_web'].update(export=transfer['sha256'],linked_samples=transfer['linked_samples'],hot_start_cases=len(read(ww/'compass.json')))
if (D/'acoustics/audition.json').is_file():
 acc=read(D/'acoustics/audition.json');info=acc['metadata']
 assert info['master']==b['sha256']
 out['acoustics']={k:info[k]for k in ('master','glb','triangles','seats','samples','material_model','solver','energy')}
 out['acoustics'].update(samples_per_channel=acc['recordings']['frames'],path='20_London/acoustics/index.html',editions={f['key']:f['sha256']for f in acc['prints']})
if (D/'acoustics/mix/checks.json').exists()and 'theatre_film'in out:
 audio=read(D/'acoustics/mix/checks.json')
 assert audio['master']==out['theatre_film']['score']and audio['film']==out['theatre_film']['sha256']
 out['theatre_film']['soundtracks']={k:r['mixes']['flac']for k,r in audio['deliveries'].items()if k!='effects'}
if (D/'sections/audit.json').is_file():
 audit=read(D/'sections/audit.json')
 assert audit['source']==b['sha256']
 out['sections']={k:v for k,v in audit.items()if k!='files'}
 out['sections']['link']='20_London/sections/index.html'
if (D/'stage/checks.json').is_file():
 theatre=read(D/'stage/checks.json')
 out['music_stage']={k:theatre[k]for k in ('motion','seats','players','movingKeys','payloadSHA256')}
if (L/f'{key}_open.json').is_file():
 proof=read(L/f'{key}_open.json')
 assert proof['sha256']==b['sha256']
 data['reopened']={'controls':len(proof['scenarios']),'missing':proof['missing'],'linked':proof['library_links'],'Blender':proof['Blender']}
if (L/f'{key}_motion.json').is_file() and (L/f'{key}_feet.json').is_file():
 motion=read(L/f'{key}_motion.json');feet=read(L/f'{key}_feet.json')
 assert motion['sha256']==b['sha256']
 data['motion']={'camera_samples':motion['camera_samples'],'camera_flags':len(motion['flags']),'feet':feet['total'],'feet_flags':len(feet['flags'])}
if (L/'bundle_London.json').is_file():
 program=read(L/'bundle_London.json')
 if program['inputs'] and b['sha256'] in [i.get('sha256')for i in program['inputs']]:
  out['viewer']=program
out['original_stills']=[]
for p in sorted((D/'stills').glob(key+'_*.json')):
 info=read(p)
 if p.with_suffix('.png').is_file()and info['key']['sha256']==b['sha256']:
  out['original_stills'].append({'path':str(p.with_suffix('.png').relative_to(D.parent)),'id':info['key']['card']['cam'],'title':info['key']['card']['title'],'sha256':info['image_sha256'],'seconds':round(info['seconds'],1)})
out['travel_films']=[]
for p in sorted(L.glob('film_*.json')):
 rec=read(p)
 if rec.get('file','').startswith('video/') and (D/rec['file']).is_file() and rec.get('movie_sha256'):
  out['travel_films'].append({k:rec[k]for k in ('film','file','source','frames','resolution','fps','movie_sha256')})
if (D/'fronts/measurements.json').is_file():
 f=read(D/'fronts/Huntley Street.json')
 a1=read(D/'fronts/measurements.json')
 assert a1['sha256']==f['sha256']
 out['street_lab']=dict(model=f['file'],glb_sha256=f['sha256'],triangles=f['triangles'],vertex_count=f['unique_vertices'],near=f['envelopes']['eyes']['nearby'],samples=len(a1['stations']),measurements='20_London/fronts/measurements.json',page='20_London/fronts/index.html')
 if (L/'Huntley Street.json').is_file():
  b1=read(L/'Huntley Street.json')
  assert b1['sha256']==f['sha256']
  out['street_lab'].update(editable=b1['blend'],blend_sha256=b1['blend_sha256'],verified=b1['readback'])
 if (L/'UCL_012_open.json').is_file()and (L/'UCL_012.json').is_file():
  y1=read(L/'UCL_012.json');u1=read(L/'UCL_012_open.json')
  assert u1['sha256']==y1['sha256'] and y1['street_predecessor']['sha256']==b['sha256']
  out['street_revision']={k:u1[k]for k in ('sha256','source','objects','materials','cameras','packed','missing','library_links')}
  out['street_revision']['frontages']=sorted(y1['street_studies'])
  out['released'].append('10_Master_Scenes/UCL_012.blend')
  if (L/'UCL_012_motion.json').exists() and (L/'UCL_012_walk.json').exists():
   motion=read(L/'UCL_012_motion.json');check=read(L/'UCL_012_walk.json')
   assert motion['sha256']==check['sha256']==u1['sha256']
   out['street_revision']['tests']=dict(summary='20_London/fronts/UCL_012.md',routes=len(check['traces']),frames=check['sample_count'],route_flags=check['events'],camera_samples=motion['camera_samples'],motion_flags=len(motion['flags']),new_lenses=len(check['street_checks']),near_clip=sum(c['blocked_near_clip']for c in check['street_checks'].values()))
if (D/'fronts/Malet Place.json').is_file():
 v=read(D/'fronts/Malet Place.json');trace=read(D/'fronts/Malet reference.json')
 out['malet_place']=dict(model=v['file'],sha256=v['sha256'],triangles=v['triangles'],ground_sources=[r['way']for r in trace['witness']],trace_iou=trace['witness'][0]['overlap_iou'])
# The photographic source remains frozen while the editable street master advances.
if (L/'Gordon Square.json').is_file():
 row=read(L/'Gordon Square.json')
 out['gordon_square']={k:row[k]for k in ('file','blend','sha256','blend_sha256','triangles','unique_triangles','readback')}
for code in ('UCL_013','UCL_014','UCL_015','UCL_016'):
 if not (D/'fronts'/(code+'.md')).is_file() or not (D.parent/'10_Master_Scenes'/(code+'.blend')).is_file():continue
 doc,opened,checked,moving,footing=[read(L/(code+tail+'.json'))for tail in ('','_open','_walk','_motion','_feet')]
 assert doc['sha256']==opened['sha256']==checked['sha256']==moving['sha256']
 assert not (checked['events'] or moving['flags'] or footing['flags'] or opened['missing'] or opened['library_links'])
 assert doc['street_predecessor']['sha256']==out['street_revision']['sha256']
 out.setdefault('street_history',[]).append(out['street_revision'])
 out['previous_street_revision']=out['street_revision']
 rev={k:opened[k]for k in ('sha256','source','objects','materials','cameras','packed','missing','library_links')}
 rev['frontages']=sorted(doc['street_studies'])
 rev['tests']=dict(summary='20_London/fronts/'+code+'.md',routes=len(checked['traces']),frames=checked['sample_count'],route_flags=checked['events'],camera_samples=moving['camera_samples'],motion_flags=len(moving['flags']),foot_samples=footing['total'],foot_flags=len(footing['flags']),new_lenses=len(checked['street_checks']),near_clip=sum(c['blocked_near_clip']for c in checked['street_checks'].values()))
 rev['street_walks']=[dict(title=k,**t) for k,t in doc['tracks'].items()if t['id']in doc['street_walks']]
 if code=='UCL_016':
  rev['venues']=dict(guide='20_London/fronts/UCL_016.md',gallery='20_London/fronts/Three Halls.html',
   studios='17_Exports/London/Workshop/Three Halls.blend',cameras=sorted(int(j)for tag,v in doc['street_studies'].items()if tag.endswith('16')for j in v['installed_cameras']))
 if code in ('UCL_015','UCL_016'):
  rev['south_walks']=[dict(title=k,**t)for k,t in doc['tracks'].items()if t['id']in (2415,2438,2500,2501,2502,2503,2504,2511)]
  rev['south_guide']='20_London/fronts/South.md'
 out['street_revision']=rev
 out['released'].append('10_Master_Scenes/'+code+'.blend')
 if doc.get('thresholds'):
  rev['arrivals']=dict(guide='20_London/fronts/WalkingIn.md',cameras=sorted(int(j)for tag,d0 in doc['street_studies'].items()if tag.endswith('14')for j in d0['installed_cameras']),rerouted=sorted(map(int,doc['thresholds']['routes'])))
 if (L/'bundle_London.json').is_file()and program['inputs'][0]['sha256']==rev['sha256']:
  out['viewer']=program
  provenance=D/'Explore/UCL London.app/Contents/Resources/Inputs.json'
  actual=read(provenance)
  assert actual['west']['sha256']==rev['sha256']
  out['interactive']=actual
out['current_master']=out['released'][-1]
if (L/'InsideDelivery14.json').exists() and out['current_master'].endswith('UCL_014.blend'):
 delivery=read(L/'InsideDelivery14.json')
 assert out['street_revision']['sha256']==delivery['master']==out['interactive']['west']['sha256']
 assert out['viewer']['version']==delivery['version']
 out['interiors']={k:v for k,v in delivery.items()if k!='files'}
 out['interiors'].update(manifest='20_London/logs/InsideDelivery14.json',verified_files=len(delivery['files']),
  compare='20_London/fronts/WalkingIn.html',study='20_London/fronts/Bedford.html')
 cut=read(L/'film_arrival.json')
 if not any(r['file']==cut['file'] for r in out['travel_films']):
  out['travel_films'].append(dict(film='Walking In',file=cut['file'],source=cut['source'],frames=cut['frames'],resolution=cut['resolution'],fps=cut['fps'],movie_sha256=cut['sha256']))
 out['checkpoint_note']='The stored checkpoint and weather study share the 011 film master. Use current_master and street_revision to edit the latest campus.'
if (L/'SouthDelivery15.json').exists() and out['current_master'].endswith('UCL_015.blend'):
 delivery=read(L/'SouthDelivery15.json')
 assert out['street_revision']['sha256']==delivery['master']==out['interactive']['west']['sha256']
 assert out['viewer']['version']==delivery['player']['version']
 out['south']={k:v for k,v in delivery.items()if k!='files'}
 out['south'].update(manifest='20_London/logs/SouthDelivery15.json',verified_files=len(delivery['files']),
    compare='20_London/fronts/South.html',study='20_London/fronts/Registration.html',
    uninterrupted='20_London/video/Footsteps.html',post='20_London/video/Share/index.html')
 for name in ('arrival','passage','refrain','flagstones'):
  cut=read(L/('film_'+name+'.json'))
  if not any(r['file']==cut['file'] for r in out['travel_films']):
   out['travel_films'].append(dict(film=cut['title'],file=cut['file'],source=cut['source'],frames=cut['frames'],
                resolution=cut['resolution'],fps=cut['fps'],movie_sha256=cut['sha256']))
 out['checkpoint_note']='The original film and weather study use the 011 streets. Use current_master and street_revision for editing, south for the 015 films and the site comparisons.'
if (L/'HallsDelivery16.json').is_file() and out['current_master'].endswith('UCL_016.blend'):
 delivery=read(L/'HallsDelivery16.json')
 assert out['street_revision']['sha256']==delivery['master']==out['interactive']['west']['sha256']
 assert out['viewer']['version']==delivery['player']['version']=='3.9'
 assert delivery['south']['master']==out['previous_street_revision']['sha256']
 out['halls']={k:v for k,v in delivery.items()if k not in ('files','south')}
 out['halls'].update(manifest='20_London/logs/HallsDelivery16.json',verified_files=len(delivery['files']),
    compare='20_London/fronts/Three Halls.html',film_page='20_London/video/Campus/index.html',
    clips='20_London/video/Before the Curtain 4K.mp4',ear='20_London/fronts/Three Halls.html#screening',
    scope='17_Exports/London/Workshop/Before the Curtain Edit.blend',casebook='20_London/fronts/Viewfinder.html',
    study_file='17_Exports/London/Workshop/Viewfinder.blend',sections='20_London/sections/Halls.html',
    panos='20_London/video/Campus/UCL in the Round.html',frames='20_London/video/Campus/In Focus.html',social='20_London/video/Campus/UCL Film Kit.zip')
 out['south']=dict(delivery['south'],uninterrupted='20_London/video/Footsteps.html',post='20_London/video/Share/index.html',
                    compare='20_London/fronts/South.html',study='20_London/fronts/Registration.html')
 for name in ('arrival','passage','refrain','flagstones'):
  cut=read(L/('film_'+name+'.json'))
  if not any(r['file']==cut['file'] for r in out['travel_films']):
   out['travel_films'].append(dict(film=cut.get('title',name),file=cut['file'],source=cut.get('source','UCL_015.blend'),frames=cut['frames'],
               resolution=cut['resolution'],fps=cut['fps'],movie_sha256=cut['sha256']))
 for key,shape,title in [('film_lectures',[3840,2160],'Between Lectures'),('TallMaster16',[2160,3840],'Intermezzo'),('TallFeature15',[1080,1920],'Intermezzo · Mobile')]:
  cut=read(L/'Halls16'/(key+'.json'))
  chosen=cut.get('scenes',['UCL_016','UCL_East_002'])
  if not any(r['file']==cut['file'] for r in out['travel_films']):
   out['travel_films'].append(dict(film=title,file=cut['file'],source=chosen,frames=cut['frames'],fps=24,resolution=shape,movie_sha256=cut['sha256']))
 out['checkpoint_note']='Use current_master for editing. Halls contains the 016 venue studies, the two-campus edits and the signed app. South is the verified 015 uncut walk and film. Numerics retain their own mesh signatures.'
 out['next']=['Open 20_London/video/Campus/index.html to view the cross-campus film or select an individual location.',
   'Use 20_London/fronts/Three Halls.html for paired frames and the local reference archive.',
   'Read 20_London/Rebuild.md before changing the inputs of any published shot.']
out['time_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat()
f=D/'CHECKPOINT.json';s.write_text(json.dumps(out,ensure_ascii=False,indent=2));shutil.copy2(s,f)
heading='# PROJECT UCL · London\n\n'
if 'halls'in out:
 heading+='[课间](../20_London/video/Campus/index.html) · [实景与模型](<../20_London/fronts/Three Halls.html>) · [对准实景](../20_London/fronts/Viewfinder.html) · [镜头和剖面](../20_London/sections/Halls.html) · [开场前](<../20_London/video/Before the Curtain 4K.mp4>) · [最新工程](../'+out['current_master']+') · [使用说明](../20_London/fronts/UCL_016.md)\n\n'
elif 'south'in out:
 heading+='[两扇门之间](../20_London/video/Share/index.html) · [九个现场机位](../20_London/fronts/Registration.html) · [对准实景](../20_London/fronts/Viewfinder.html) · [镜头和剖面](../20_London/sections/Halls.html) · [开场前](<../20_London/video/Before the Curtain 4K.mp4>) · [最新工程](../'+out['current_master']+') · [连续漫游](../20_London/video/Footsteps.html) · [模型与资料](../20_London/fronts/South.md)\n\n'
elif 'interiors'in out:
 heading+='[走进三栋楼](../20_London/fronts/WalkingIn.html) · [剪辑](<../17_Exports/London/Workshop/Walking In Edit.blend>) · [对准实景](../20_London/fronts/Viewfinder.html) · [镜头和剖面](../20_London/sections/Halls.html) · [开场前](<../20_London/video/Before the Curtain 4K.mp4>) · [最新工程](../'+out['current_master']+') · [现场视角](../20_London/fronts/Bedford.html)\n\n'
(M/'NEXT_ACTIONS.md').write_text(heading+''.join(f'* {x}\n'for x in out['next'])+'\nSee 20_London/CHECKPOINT.json and the latest paired build and camera audit in 20_London/logs. Earlier releases remain available in 10_Master_Scenes.\n')
with (M/'CHANGELOG.md').open('a') as h:
 if 'halls' in out:
  v=out['halls']
  row=out['current_master']+f" · UCL London {v['player']['version']} · {v['venue']['walks']} walks · {v['venue']['navigation']} directional probes. Between Lectures, Intermezzo, Before the Curtain, {v['finder']['marks']} image controls and {v['roundtrip']['views']} panoramas. {v['verified_files']} files checked."
  if row not in (M/'CHANGELOG.md').read_text():
   h.write('\n* '+datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M UTC')+' · '+row+'\n')
 elif 'south' in out:
  v=out['south']
  h.write('\n* '+datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M UTC')+' · '+out['current_master']+f" · UCL London {v['player']['version']} · {v['site']['routes']} walking routes · {v['site']['navigation']} directional probes. Between Two Gates, Refrain and Flagstones, {sum(v['study']['edits'].values())} camera poses and {v['verified_files']} file digests verified.\n")
 elif 'interiors' in out:
  rev=out['street_revision'];report=rev['tests'];version=delivery['version']
  h.write('\n* '+datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M UTC')+' · '+out['current_master']+f" · UCL London {version} · {report['routes']} walking routes · {report['frames']} samples. Walking In, {delivery['verified_poses']} camera poses and {len(delivery['files'])} file digests verified. Separate Bedford landing study.\n")
 else:h.write('\n* '+datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M UTC')+' · '+data['file']+' · '+str(data['unique_mesh_polygons'])+' mesh faces · '+str(data['walks'])+' tracking cameras. '+('Checked '+str(a['sample_count'])+' walk frames, '+str(a['events'] if isinstance(a['events'],int) else len(a['events']))+' events.' if a else 'No walk report for this file.')+'\n')
