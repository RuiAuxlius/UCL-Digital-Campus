"""Bind each deliverable to the same master. Verify the installed copy, the
archive renderer, the individual films and the portable editions independently.
No model or player modification. Run last, after all creative checks.
"""
from pathlib import Path
import json,hashlib,re,sys,struct,plistlib
from staging import digest,load
D=Path(__file__).resolve().parents[1];P=D.parent;L=D/'logs'
W=P/'17_Exports/London/Workshop';V=D/'video';S=V/'Share'
B=D/'viewer/build';G=B/'UCL_015/bloomsbury';A=D/'Explore/UCL London.app/Contents'
U=D/'proofs/South';F=D/'fronts'
def report(key):return load(L/(key+'.json'))
catalog={}
def put(f,ref=None):
 assert f.is_file() and f.stat().st_size,f
 rel=str(f.relative_to(P));a=dict(sha256=digest(f),bytes=f.stat().st_size)
 if ref:assert a['sha256']==ref,(rel,ref,a['sha256'])
 if rel in catalog:assert catalog[rel]==a
 catalog[rel]=a
 return a['sha256']
m=report('UCL_015');main=m['sha256']
shots={int(k)for label,x in m['street_studies'].items()if label.endswith('15')for k in x['installed_cameras']}
routes={2415,2438,2500,2501,2502,2503,2504,2511}
def site():
 put(P/'10_Master_Scenes/UCL_015.blend',main)
 assert len(shots)==98
 scan=report('UCL_015_open');walk=report('UCL_015_walk')
 actors=report('UCL_015_motion');feet=report('UCL_015_feet')
 assert main==scan['sha256']==walk['sha256']==actors['sha256']==load(G/'inside.json')['sha256']
 assert not any([scan['missing'],scan['library_links'],walk['events'],walk['unpacked'],actors['flags'],feet['flags'],m['library_count']])
 assert all(t['study_hits'] and not t['blocked_near_clip']for t in walk['street_checks'].values())
 assert sum(v['frames'] for v in m['tracks'].values())==walk['sample_count']
 nav=load(G/'walk3_probe.json')
 assert nav['samples']==walk['sample_count']*2 and not (nav['issues'] or nav['exceptions'])
 for key in ('UCL_015','UCL_015_walk','UCL_015_open','UCL_015_motion','UCL_015_feet','HingeProof15','FilmClearanceMesh15','LowLight15'):
  put(L/(key+'.json'))
 a=report('HingeProof15')
 assert a['scene']==main and a['max_error']<=1 and len(a['checks'])==24
 low=report('LowLight15');assert low['master']==main and len(low['tests'])==12 and not any(x['black']for x in low['tests'])
 models={}
 for name in ('South Gate','Darwin Building','Malet Place Gates','Petrie and Anatomy','Institute of Making'):
  p=F/(name+'.json');put(p)
  obj=load(p);f=W/obj['file'];put(f,obj['sha256'])
  assert obj['triangles']>0 and not obj['degenerates']
  with f.open('rb')as fp:
   assert struct.unpack('<4sII',fp.read(12))==(b'glTF',2,obj['bytes'])
   n,typ=struct.unpack('<I4s',fp.read(8));assert typ==b'JSON'
   gltf=json.loads(fp.read(n))
   assert gltf['asset']['version']=='2.0' and gltf['scenes']
   assert not any('uri'in a for a in gltf.get('buffers',[])+gltf.get('images',[]))
  models[name]=obj['triangles']
 return dict(geometry=scan['objects'],routes=len(m['tracks']),motion=actors['camera_samples'],street_views=len(shots),
      navigation=nav['samples'],footfalls=feet['total'],lamps=m['lights_total'],comparisons=len(a['checks']),glb=models)
def study():
 mini=report('Inside15')
 assert mini['master']==main and not mini['libraries']
 put(W/mini['file'],mini['sha256']);put(L/'Inside15.json')
 sc=mini['scenes']['Between Two Gates']
 assert shots.union(routes,range(2520,2529)).issubset(sc['cameras'])
 assert routes.issubset(sc['walks']) and sc['max_drift_m']<.003
 assert len(mini['photo_projection_transfer'])>=1
 edits={}
 for key,n in [('Edit15',2304),('RefrainEdit',1152),('FlagstonesEdit',4413)]:
  film=report(key);put(L/(key+'.json'))
  assert mini['sha256']==film['source'] and film['packed']
  assert film['samples']==n and film['fps']==24
  assert film['position_error_m']<.00025 and film['axis_error_deg']<.00025 and film['lens_error_mm']<.0001
  assert film['hinge_error_rad']<.00001
  put(W/film['file'],film['sha256'])
  edits[film['film_title']]=n
 return dict(cameras=len(sc['cameras']),walks=len(sc['walks']),metres=sc['max_drift_m'],edits=edits)
def player():
 venues=bool(m.get('houses'));code='016'if venues else'015';version='3.9'if venues else'3.8'
 bundle=report('bundle_London')
 assert bundle['inputs'][0]['sha256']==main
 plist=plistlib.loads((A/'Info.plist').read_bytes());R=A/'Resources'
 assert bundle['version']==plist['CFBundleShortVersionString']==version and bundle['verified']
 put(A/'MacOS/London',bundle['binary']);put(A/'Info.plist');put(R/'Inputs.json')
 src=load(R/'Inputs.json')
 assert src['west']['sha256']==src['journeys']['Bloomsbury']['source']==main
 assert src['journeys']['Stratford']['source']==src['east']['sha256']
 assert [src['journeys'][r]['routes'] for r in ('Bloomsbury','Stratford')]==[25,8]
 w=R/'Bloomsbury';lights=load(w/'interiors.json');assert lights['scene_sha256']==main
 put(R/'london.metal',digest(B/('london016.metal' if venues else 'london.metal')));put(w/'interiors.ucl',lights['sha256'])
 meta=load(w/'inside.json');assert shots.issubset({r['id']for r in meta['shots']})
 paths={r['id']:r for r in meta['walks']}
 assert routes.union({104,370,372,373,1023,1024,1029,3007,3010,3013}).issubset(paths)
 for k in routes.union(map(int,m['thresholds']['routes'])):
  q=paths[k];f=w/q['file'];assert f.stat().st_size==144*q['frames']
  put(f,digest(G/q['file']))
 traffic=load(G/'traffic3.json')
 put(w/'traffic3.ucl',traffic['sha256']);put(w/'traffic3_bikes.ucl',traffic['bike_sha256'])
 assert load(R/'Climate/assets/surface.json')['sha256']==main
 for region,ref in src['climate']['grids'].items():put(R/'Climate/assets'/(region+'.grid'),ref)
 follow=report('WalkCamera'+code[-2:]);assert len(follow['cameras'])==33 and follow['linked']
 put(W/code/'Walking Cameras.blend',follow['sha256']);put(W/code/'install_walks.py',digest(D/'tools/install_walks.py'))
 for site in ('Bloomsbury','Stratford'):put(D/'proofs/walks'/code/(site+'-4K.png'))
 laps=D/'Explore/inspection'/('3.9-venues.log'if venues else'3.8-south.log');put(laps);raw=laps.read_text()
 rows={r.split()[1]:r.split()for r in raw.splitlines() if r.startswith('lap ')}
 keys=load(D/'viewer/check-south.json')
 assert len(keys)==18 and all(rows[k['label']][27]=='0'for k in keys)
 if venues:
  keys=keys+load(D/'viewer/check-halls.json')
  assert len(keys)==30 and all(rows[k['label']][27]=='0'for k in keys)
  put(L/'Laps39.json')
 assert all(('solver '+s)in raw for s in ('wind','sun','heat'))
 fps={k['label']:float(rows[k['label']][7]) for k in keys}
 return dict(version=bundle['version'],inputs=len(rows),compiled_walks=len(paths),south_fps=fps)
def films():
 from zipfile import ZipFile
 out={};mesh=report('FilmClearanceMesh15')
 assert mesh['master']==main and mesh['nav']==digest(G/'walk3.ucl')
 for i,(key,name,tune,edit,n,parts) in enumerate((
  ('passage','Passage','Lanterns','Edit15',2304,26),
  ('refrain','Refrain','Refrain','RefrainEdit',1152,18),
  ('flagstones','OneTake','Flagstones','FlagstonesEdit',4413,0))):
  rec=report('film_'+key);t=report(edit);decode=rec['decode']
  assert rec['master']==main and rec['fps']==24 and rec['frames']==n and rec['seconds']==n/24.
  assert rec['resolution']==([2160,3840]if i==1 else[3840,2160])
  assert n==decode['decoded_frames'] and abs(decode['decoded_audio_samples']-n*2000)<=1024
  assert -24.<decode['audio']['lufs']<-12. and decode['audio']['peak']<-.65
  put(D/rec['file'],rec['sha256']);put(L/('film_'+key+'.json'))
  put(D/'score'/(tune+'.wav'),rec['mix']['score'])
  for ext in ('m4a','mid','print.json','performance.json'):put(D/'score'/(tune+'.'+ext))
  assert t['samples']==n
  base=D/'tmp/films'/name
  if i<2:
   assert [j['frame'] for j in rec['chapters']]==[1+int(j*n/4)for j in range(4)]
   assert len(rec['cuts'])==parts and sum(r['end']-r['start']+1 for r in rec['cuts'])==n
   assert t['sound']==digest(base/'mix.wav')
   ref=report('Clearance15' if not i else 'RefrainClearance');near=mesh['results'][i]
   assert ref['scene']==main and ref['edit']==t['edit']==rec['edit']==near['edit']==digest(base/'cameras/edit.json')
   assert len(ref['cuts'])==parts and not any(a['contact'] or a['foreground'] for a in ref['cuts'])
   assert not near['alerts'] and near['tests']==sum(a['samples'] for a in ref['cuts'])
   dispatch=report(name+'Dispatch15')
   assert dispatch['scene']==main and dispatch['edit']==t['edit'] and dispatch['chapters']==rec['chapter_binaries']
   assert dispatch['sources']['London']==rec['renderer'] and len(dispatch['shots'])==parts
   flags=set()
   for path,sha in dispatch['comparisons'].items():
    put(L/path,sha);proof=load(L/path)
    assert proof['cameras']==t['edit'] and proof['control']==rec['renderer'] and proof['candidate']==dispatch['sources']['LondonCamera']
    assert len(proof['results'])==(parts*5 if proof['width']==640 else 16)
    flags.update(a['shot']for a in proof['results']if a['worst']>1)
   selected=[x for leg in rec['chapter_binaries'] for x in leg]
   assert all(r['renderer']==p==('London' if r['shot'] in flags else 'LondonCamera')for r,p in zip(dispatch['shots'],selected,strict=True))
   put(L/(name+'Dispatch15.json'))
  else:
   assert rec['track']==2500 and rec['cuts']==t['cuts']==0 and len(rec['chapters'])==10
   assert rec['sources']['track']==t['track'] and abs(decode['ambience_samples']-2000*n)<=1024
   assert rec['mix']['primary']==t['sound']['1']==digest(base/'chamber.wav')
   assert rec['mix']['second']==t['sound']['2']==digest(base/'walk.wav')
   info=report('FlagstonesClearance')
   assert info['sources']==rec['sources'] and info['nearest']>info['limit']
   assert rec['binary']==rec['sources']['renderer'] and rec['renderer']=='London'
   notes=report('Footsteps15')
   assert notes['master']==main and notes['film']==rec['sha256'] and notes['track']==t['track']
   assert notes['frames']==n and notes['sites']==10
   for a,sha in notes['files'].items():put(V/'Steps'/a,sha)
   for f in ('FlagstonesClearance','FlagstonesVisibility_640','FlagstonesVisibility_3840','Footsteps15'):put(L/(f+'.json'))
  out[key]=dict(file=rec['file'],frames=n,seconds=n/24,resolution=rec['resolution'],track=tune,audio=decode['audio'])
 short=report('Social15');pkg=report('Phone15')
 assert short['master']==main and len(short['covers'])==4 and len(short['files'])==3
 for q,i in zip(short['files'],('refrain','refrain','passage'),strict=True):
  p=q['bind'];assert p['master']==main and p['source']==report('film_'+i)['sha256']
  assert p['frames']==out[i]['frames']==q['qa']['decoded_frames'] and q['moov'].index('moov')<q['moov'].index('mdat')
  put(S/p['name'],q['sha256'])
 for p in short['covers'].values():put(S/p['name'],p['sha256'])
 card=report('Crossing15')
 assert card['master']==main and card['source']==report('film_refrain')['sha256']
 assert card['frames']==card['qa']['decoded_frames']==360 and card['qa']['seam']<6.
 assert card['cuts'][0]['inpoint']==card['cuts'][-1]['last']+1
 assert card['mix']['pcm']==digest(D/'tmp/films/Crossing/postcard.wav')
 put(D/'score/Crossing.wav',card['mix']['score']);put(L/'Crossing15.json')
 put(D/'score/Crossing.mid');put(D/'score/Crossing.m4a')
 put(S/card['file'],card['sha256'])
 put(S/pkg['archive'],pkg['sha256']);assert len(pkg['files'])==13
 with ZipFile(S/pkg['archive'])as z:
  assert len(z.namelist())==len(pkg['files']) and z.namelist()==list(pkg['files'])
  for key,ref in pkg['files'].items():
   with z.open(key)as fp:assert hashlib.file_digest(fp,'sha256').hexdigest()==ref
 for f in ('Phone15','Social15'):put(L/(f+'.json'))
 return out
def tall():
 edit_sig=digest(L/'TallCameras15.json')
 short=report('TallFeature15');edit=report('TallCameras15');rig=report('TallSafety15')
 gallery=report('TallCovers15');renders=report('TallRenderer15');source=report('LectureCameras15')
 assert edit['parent']==digest(L/'LectureCameras15.json') and not edit['warnings']
 assert short['sources']==source['sources']==edit['sources'] and short['master']==main
 assert put(L/'TallCameras15.json')==edit_sig==short['edit']==renders['edit']==gallery['edit']==rig['edit']
 put(L/'TallSafety15.json',short['temporal'])
 assert not rig['alerts'] and min(x['metres']for x in rig['oak'])>.28
 assert short['frames']==edit['frames']==2304 and short['seconds']==96 and short['fps']==24
 assert short['shots']==len(edit['items'])==40 and [t['frame']for t in short['chapters']]==[1+i*288 for i in range(8)]
 assert [short['width'],short['height']]==[1080,1920]
 assert short['decode']['decoded_frames']==2304 and abs(short['decode']['decoded_audio_samples']-4608000)<=1024
 assert -19<short['decode']['audio']['lufs']<-13 and short['decode']['audio']['peak']<-.9
 if 'houses'in m:
  assert renders['exposures']==280 and len(renders['renderer'])==40 and len(renders['tests'])==3
  original=report('TallMaster16')
  assert put(L/'TallMaster16.json',short['receipt'])
  assert original['sha256']==short['negative']==put(V/'Between Lectures Tall 4K.mp4')
  assert original['edit']==edit_sig and original['master']==main and original['reels']==short['reels']
  assert [original['width'],original['height']]==[2160,3840]
  assert original['decode']['decoded_frames']==2304 and abs(original['decode']['decoded_audio_samples']-4608000)<=1024
  assert original['mix']==short['mix'] and original['chapters']==short['chapters']
 else:assert renders['exposures']==240 and len(renders['renderer'])==40 and len(renders['tests'])==2
 bad=set()
 for test,signature in renders['tests'].items():
  put(L/test,signature);t=load(L/test)
  assert t['edit']==edit_sig and len(t['shots'])==40
  for k,images in t['shots'].items():
   assert len(images)==(1 if t['width']>=1920 else 5)
   if max(p['peak']for p in images)>1:bad.add(int(k))
 shots={r['shot']:r for r in source['items']}
 seq=[v for movement in short['reels'] for v in movement['engines']]
 photos=[v for movement in short['reels'] for v in movement['checks']]
 safety=sorted(rig['checked'],key=lambda r:r['shot'])
 root=D/('tmp/films/Intermezzo16' if 'houses'in m else 'tmp/films/Intermezzo');clock=1
 for r,eng,photo,chk in zip(edit['items'],seq,photos,safety,strict=True):
  original=shots[r['origin']];id=r['shot']
  assert photo['shot']==id==chk['shot'] and r['end']==photo['frames'] and photo['min_window']>0
  assert eng==renders['renderer'][str(id)]==('London' if id in bad else 'LondonCamera')
  assert chk['samples']==r['taps']*r['end'] and chk['wall']>chk['near'] and not chk['contact'] and not chk['foreground']
  assert r['origin_sha']==original['sha256'] and abs(r['seconds']-original['seconds']-r['offset']/24)<1e-6
  assert r['east']==original['east'] and r['first']==clock and 0<=r['offset']<=original['end']-r['end']
  assert r['sha256']==digest(root/'negatives'/('East'if r['east']else'West')/r['file'])
  clock+=r['end']
 assert clock==2305
 assert len(gallery['covers'])==2
 for file,row in gallery['covers'].items():put(V/'Campus'/file,row['sha256']);assert row['pixels']==[1080,1920]
 assert short['mix']['sha256']==digest(root/'mix.wav')
 rec=load(D/'score/Intermezzo.print.json')
 assert short['mix']['source']['music']==rec['sha256'] and rec['samples']==4608000
 assert [x['frame']for x in rec['final_sync']]==[x['first']for x in edit['items']if x['verse']==8]
 assert max(abs(x['lead_ms'])for x in rec['final_sync'])<3.
 for ext,k in [('wav','sha256'),('mid','midi_sha256'),('m4a','preview_sha256'),('performance.json',''),('json',''),('print.json',''),('md','')]:
  put(D/('score/Intermezzo.'+ext),rec.get(k))
 put(D/short['file'],short['sha256']);put(V/'Campus/Intermezzo.m4a',rec['preview_sha256'])
 for f in ('TallRenderer15','TallFeature15','TallCovers15'):put(L/(f+'.json'))
 return dict(file=short['file'],frames=2304,seconds=96,shots=40,chapters=8,track='Intermezzo',tests=rig['samples'],
       proof=renders['exposures'],overrides=sorted(bad),sync_ms=[row['lead_ms']for row in rec['final_sync']])

def lecture_sources():
 edit=report('LectureCameras15')
 west=edit['sources']['West'];east=edit['sources']['East']
 assert west['sha256']==main and east['sha256']==load(D/'east/logs/UCL_East_002.json')['sha256']
 put(P/'10_Master_Scenes'/east['source'],east['sha256'])
 for dataset,src in ((G,west),(B/'east',east),(B,dict(inputs=edit['sources']['engine']))):
  for name,tag in src['inputs'].items():
   names={'London':'London016','LondonCamera':'LondonCamera016','london.metal':'london016.metal'}if 'houses' in m and dataset==B else {}
   assert digest(dataset/names.get(name,name))==tag,name
 ep=put(L/'LectureCameras15.json');safety=report('LectureSafety15')
 assert safety['edit']==ep and not safety['alerts'] and not edit['warnings']
 assert min(v['metres']for v in safety['oak'])>.28
 assert edit['frames']==6912 and edit['rate']==24
 assert len(edit['chapters'])==12 and len(edit['items'])==84
 film=D/('tmp/films/Lectures16' if 'houses'in m else 'tmp/films/Lectures')
 cursor=1;counts={a:0 for a in ('West','East')};samples=0
 for row,proof in zip(edit['items'],sorted(safety['checked'],key=lambda r:r['shot']),strict=True):
  k='East'if row['section']==10 else'West'
  assert row['east']==(k=='East')and row['first']==cursor and row['end']%18==0
  assert proof['shot']==row['shot'] and proof['wall']>proof['near']
  assert not proof['contact'] and not proof['foreground']
  assert proof['samples']==row['end']*row['taps']
  samples+=proof['samples'];cursor+=row['end'];counts[k]+=row['end']
  assert digest(film/'negatives'/k/row['file'])==row['sha256']
 assert samples==safety['samples'] and cursor==6913 and counts['East']==576
 put(L/'LectureSafety15.json')
 sound=load(film/'sound.json')
 music=load(D/'score/Concertino.print.json')
 assert sound['samples']==music['samples']==6912*2000 and music['rate']==48000
 assert music['sha256']==sound['source']['score'] and digest(film/'mix.wav')==sound['pcm']
 for ext,key in (('mid','midi_sha256'),('m4a','preview_sha256'),('wav','sha256'),('json',''),('print.json',''),('performance.json',''),('md','')):
  put(D/('score/Concertino.'+ext),music.get(key))
 return dict(edit=ep,frames=counts,tests=samples,stereo=sound['pcm'],song=music['preview_sha256'])

def lectures():
 from zipfile import ZipFile
 details=lecture_sources()
 edit=report('LectureCameras15');ep=details['edit']
 feature=report('film_lectures');post=report('LecturePost15');rig=report('LectureRig15')
 assert feature['edit']==ep==rig['edit'] and feature['sources']==edit['sources']
 assert feature['sha256']==post['source'] and feature['camera_test']==digest(L/'LectureSafety15.json')
 assert feature['resolution']==[3840,2160] and feature['frames']==6912 and feature['seconds']==288
 assert feature['locations']==55 and feature['shots']==84 and len(feature['chapters'])==len(feature['parts'])==12
 assert [x['frame']for x in feature['chapters']]==[1+i*576 for i in range(12)]
 assert rig['cameras']==84 and rig['samples']==6912 and rig['scenes']==4 and rig['packed']
 assert rig['sound']==details['stereo']==feature['mix']['pcm']and rig['stereo_samples']==6912*2000
 assert rig['position_error_m']<.00025 and rig['framing_error_px']<.025 and rig['axis_error_deg']<.00025
 put(W/rig['file'],rig['sha256'])
 for f in (feature,post):
  put(D/f['file'],f['sha256'])
  q=f['decode'];assert q['decoded_frames']==6912 and abs(q['decoded_audio_samples']-13824000)<=1024
  assert q['audio']['peak']<-.80 and -22<q['audio']['lufs']<-13
 renderer=report('LectureRenderer15')
 assert renderer['edit']==ep and len(renderer['renderer'])==84
 slow=set()
 for px,n in ((640,420),(3840,84)):
  name='LectureCompare%d.json'%px;put(L/name,renderer['references'][name]);test=load(L/name)
  assert test['frames']==n and test['edit']==ep
  for key,shot in test['tests'].items():
   assert len(shot['delta'])==n//84
   if any(d['max']>1 for d in shot['delta']):slow.add(int(key))
 engines=[a for rec in feature['parts'] for a in rec['engines']]
 clips=[a for rec in feature['parts'] for a in rec['clips']]
 for item,engine,check in zip(edit['items'],engines,clips,strict=True):
  shot=item['shot']
  assert renderer['renderer'][str(shot)]==('London'if shot in slow else'LondonCamera')
  if 'houses'in m:
   take=feature['parts'][item['section']-1]['take']
   if take['archive']:
    old=load(D/'logs/LectureRenderer15.json')
    assert item['section'] not in (3,5,9,11,12) and engine==old['renderer'][str(shot)]
    proof=load(D/'logs/LectureCameras15.json')
    assert item==next(r for r in proof['items'] if r['shot']==shot)
    assert proof['sources']['East'if item['east']else'West']['sha256']==take['sha256']
   else:assert engine==renderer['renderer'][str(shot)]+'016'
  else:assert engine==renderer['renderer'][str(shot)]
  assert check['shot']==shot and check['count']==item['end'] and check['min_window']>0
 assert sum(feature['frames_by_engine'].values())==6912
 kit=report('LectureKit15');site=V/'Campus'
 put(site/kit['file'],kit['sha256'])
 with ZipFile(site/kit['file'])as z:
  assert z.namelist()==list(kit['contents']) and len(z.namelist())==16
  for name,sig in kit['contents'].items():
   put(site/name,sig)
   with z.open(name)as stream:assert hashlib.file_digest(stream,'sha256').hexdigest()==sig
 assert kit['contents']['Concertino.m4a']==details['song']
 for f in ('cinema.css','cinema.js','index.html','places.js','posts.js','stills.js'):put(site/f)
 for k in ('Locations','沿途地点','UCL'):assert (site/(k+'.srt')).read_text().count(' --> ')==55
 gallery=report('LectureGallery15');assert gallery['edit']==ep and len(gallery['photographs'])==(30 if 'houses' in m else 23)
 for name,item in gallery['files'].items():put(D/name,item['sha256'])
 assert all(gallery['files'][g['path']]['pixels']==[3840,2160]for g in gallery['photographs'].values())
 page=report('LecturePage15')
 assert len(page['views'])==6 and not page['errors']
 for k in ('film_lectures','LecturePost15','LectureRig15','LectureRenderer15','LectureKit15','LectureGallery15','LecturePage15'):
  put(L/(k+'.json'))
 return dict(**details,seconds=288,chapters=12,shots=84,locations=55,overrides=sorted(slow),covers=3,stills=len(gallery['photographs']),
     movie=feature['file'],upload=post['file'],music='Concertino',peak=post['decode']['audio']['peak'],screens=len(page['views']))

def gallery():
 rows=load(U/'Strip.json');assert len(rows)==51
 for r in rows:
  put(U/r['source'],r['source_sha']);put(U/r['path'],r['sha256'])
 for tag in ('014','015'):
  paths=list((U/'Pair').glob(tag+'-*.png'))
  assert len(paths)==41
  for p in paths:put(p)
 c=report('Inside15')['sha256']
 stills={}
 for p in sorted((U/'Cycles').glob('Between Two Gates *.json')):
  q=load(p);k=q['camera']
  assert q['study']==c and q['engine']=='CYCLES' and max(q['width'],q['height'])==3840 and q['samples']>=24
  put(p);put(p.with_suffix('.png'),q['sha256'])
  stills[k]=q['samples']
 assert set(range(2520,2529)).issubset(stills) and len(stills)>=12
 real=list((U/'Metal').glob('015-*.png'));assert len(real)>=12
 for p in real:put(p)
 pages=report('Pages15');assert len(pages['records'])==20 and not pages['missing']
 for k in ('South.md','UCL_015.md','darwin15.md','south15.md','making15.md','lane15.md','South.html','South.css','South.js',
         'SouthGuide.js','SouthMap.js','Registration.html','Registration.js','registration-viewer.js'):put(F/k)
 for k in ('Footsteps.html','footsteps.js','footsteps.css','Share/index.html','Share/share.js','Share/copy.js','Share/print.css','Share/发片指南.txt','Share/发布文案.txt'):put(V/k)
 put(U/'Strip.json');put(L/'Pages15.json')
 return dict(cycles=stills,metal=len(real),pairs=41,screen_checks=len(pages['records']),links=pages['local'])
if __name__=='__main__':
 details={}
 for fn in (site,study,player,films,gallery,lectures,tall):
  if len(sys.argv)>1 and fn.__name__ not in sys.argv:continue
  details[fn.__name__]=fn()
  print('Checked',fn.__name__,len(catalog),'files',flush=True)
 if len(details)==7:
  doc=dict(master=main,**details,files=catalog)
  (L/'SouthDelivery15.json').write_text(json.dumps(doc,indent=1,ensure_ascii=False)+'\n')
  print('Complete set',len(catalog),main)
