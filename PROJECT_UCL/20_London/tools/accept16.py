"""Read-only joined release verification. Every aggregate is checked against
the master or reel that actually supplied it. 015 is still the south walk.
Only the receipts under logs/ are written.
"""
from pathlib import Path
import json,struct,sys,hashlib
from contextlib import contextmanager
import accept15 as M
from accept15 import D,P,W,L,F,B,A,put,load,digest,report,V
H=L/'Halls16'
KEY='UCL_016';G=B/KEY/'bloomsbury';MODEL=report(KEY);master=MODEL['sha256']
NEW=['student16','bentham16','theatre16']
SHOTS={int(k)for label,x in MODEL['street_studies'].items()if label.endswith('16')for k in x['installed_cameras']}
@contextmanager
def edition(which=False):
 old=M.m,M.main,M.L,M.G,M.routes,M.shots
 try:
  M.m,M.main,M.L,M.G=MODEL,master,(H if which else L),G
  M.routes=M.routes|{95,98,99,100,114,115,119,1055,1056,1159,1162,1211,1215}
  M.shots=M.shots|SHOTS
  yield
 finally:M.m,M.main,M.L,M.G,M.routes,M.shots=old

def venue():
 put(P/'10_Master_Scenes/UCL_016.blend',master)
 q=report('HallsProof16')
 for name in [KEY,KEY+'_open',KEY+'_walk',KEY+'_feet',KEY+'_motion','HallsProof16']:
  put(L/(name+'.json'))
 o=report(KEY+'_open');w=report(KEY+'_walk');r=report(KEY+'_motion')
 assert master==o['sha256']==w['sha256']==r['sha256']==q['sha256']
 assert master==load(G/'inside.json')['sha256']==load(G/'interiors.json')['scene_sha256']
 assert not any([o['missing'],o['library_links'],w['events'],w['unpacked'],r['flags'],w['feet']['flags'],MODEL['library_count']])
 assert set(o['houses']['cameras'])==SHOTS==set(q['new_views'])
 assert len(o['houses']['actors'])>=7 and r['seated']==len(MODEL['seated'])
 seats=o['houses']['seats'];assert seats['folded']+seats['open']==seats['archived']==497
 assert q['walk_frames']==w['sample_count']==sum(z['frames']for z in MODEL['tracks'].values())
 nav=load(G/'walk3_probe.json');assert nav['samples']==2*w['sample_count']==q['nav_probes']
 assert not(nav['issues']or nav['exceptions'])
 assert q['lights']==digest(G/'interiors.ucl')
 assert len(MODEL['tracks'])==359 and q['regions']==14
 models={}
 for tag in NEW:
  block=MODEL['street_studies']['fronts.'+tag];name=block['collection'].split(' / ')[-1].strip()
  f=F/(name+'.json');put(f)
  receipt=load(f);glb=W/receipt['file'];put(glb,receipt['sha256']);put(F/(tag+'.md'))
  assert receipt['triangles']>0 and not receipt['degenerates']
  with glb.open('rb') as stream:
   assert struct.unpack('<4sII',stream.read(12))==(b'glTF',2,receipt['bytes'])
   n,kind=struct.unpack('<I4s',stream.read(8));assert kind==b'JSON'
   content=json.loads(stream.read(n))
   assert content['asset']['version']=='2.0' and content['scenes']
   assert not any('uri'in a for a in content.get('buffers',[])+content.get('images',[]))
   assert any(a.get('extras',{}).get('reference')=='UCL_015' for a in content['nodes'])
  models[name]=dict(faces=block['polygons'],triangles=receipt['triangles'],stations=block['installed_cameras'])
 return dict(sha256=master,objects=o['objects'],materials=MODEL['materials_total'],packed=o['packed'],cameras=o['cameras'],
     walks=len(w['traces']),waypoints=w['sample_count'],navigation=nav['samples'],height_tests=r['camera_samples'],
     feet=report(KEY+'_feet')['total'],seats=seats,cast=r['seated'],studies=models)
def studies():
 mini=report('Inside16');assert mini['master']==master and not mini['libraries']
 assert len(mini['scenes'])==3 and mini['packed'] and mini['materials']>100
 assert set(SHOTS)<={k for r in mini['scenes'].values()for k in r['cameras']}
 assert max(r['max_drift_m']for r in mini['scenes'].values())<.003
 put(W/mini['file'],mini['sha256']);put(L/'Inside16.json')
 whole=report('Whole16');assert whole['master']==master and whole['study']==mini['sha256']
 assert set(whole['files'])=={name+'.glb'for name in ['Student Centre','Jeremy Bentham Room','Bloomsbury Theatre']}
 for name,r in whole['files'].items():
  used=W/'Three Halls'/name;put(used,r['sha256']);put(used.with_suffix('.json'),r['record'])
  rec=load(used.with_suffix('.json'))
  assert rec['source']==whole['study'] and rec['geometry']['expanded']==rec['audit']['placedTriangles']==r['triangles']
  assert not(rec['audit']['validation']['warnings']or rec['audit']['validation']['errors'])
 put(L/'Whole16.json')
 section=report('HallsSections16');web=report('HallsSectionsWeb16')
 assert web['source']==digest(L/'HallsSections16.json') and len(web['tests'])==5
 assert section['master']==master and section['study']==mini['sha256']and section['edit']==digest(H/'LectureCameras15.json')
 assert (section['plates'],section['shots'],section['routes'],section['frames'])==(6,13,22,16091)
 assert len(web['tests'][0]['walks'])==22 and len(web['tests'][0]['clips'])==13
 assert section['max_m']<.00088 and section['max_deg']<.006
 for name,r in section['geometry'].items():
  assert r['triangles']==whole['files'][Path(r['file']).name]['triangles']
 for name,check in section['files'].items():put(D/'sections'/name,check)
 for name,check in section['videos'].items():put((V if '4K' in name else V/'Campus')/name,check)
 for file in ('HallsSections16','HallsSectionsWeb16'):put(L/(file+'.json'))
 samples=report('Frustum16')
 assert len(samples['frames'])==18 and all(s['base']>=s['candidate']>0 and s['error']==0 for s in samples['frames'])
 assert all(v==section['files'][k]for k,v in samples['files'].items());put(L/'Frustum16.json')
 checks=report('ThreeHallsWeb16')
 assert len(checks)==5 and all(c['movie']==digest(H/'Overtones/Book16.json')and c['master']==master for c in checks)
 assert len(checks[0]['plates'])==55 and len(checks[0]['links'])>=12
 art=report('HallsGallery16');assert art['sha256']==master and len(art['photos'])>=12
 for k,v in art['files'].items():put(F/k,v)
 for k in ['UCL_016.md','student16_refs.json','theatre16_views.json','bentham16_references.json']:put(F/k)
 photos={}
 for folder in ['Pair','Metal','Evening']:
  root=D/'proofs/Halls'/folder
  for record in root.glob('*-verified.json'):
   photo=load(record);assert photo['settings']['lens']==master
   for k,rec in photo['images'].items():put(root/rec['path'],rec['picture'])
   photos[record.name]=len(photo['images']);put(record)
 for k in ['HallsGallery16','ThreeHallsWeb16']:put(L/(k+'.json'))
 archive={}
 for f in (D/'proofs/Halls/Cycles').glob('Three Halls *.json'):
  info=load(f)
  assert info['study']==mini['sha256']and info['engine']=='CYCLES' and info['width']==3840 and info['height']==2160
  put(f.with_suffix('.png'),info['sha256']);put(f);archive[str(info['camera'])]=info['samples']
 assert len(archive)>=5
 return dict(objects=mini['objects'],cameras=len(SHOTS),renders=photos,references=art['photos'],cycles=archive,
   glbs=whole['files'],sections={k:section[k] for k in ('plates','shots','routes','frames','max_m','max_deg')})
def player():
 with edition():
  state=M.player()
  assert state['version']=='3.9'
  return state
def film():
 with edition(True):
  long=M.lectures();phone=M.tall()
 for k in ['lecture_drop16.py','LectureCameras.md','check_focus.cjs']:put(D/'tools'/k)
 focus=load(H/'InFocus16.json');browser=load(H/'InFocusWeb16.json')
 assert focus['edit']==digest(H/'LectureCameras15.json')
 assert len(focus['rows'])==16 and len(browser['tests'])==6
 assert browser['report']==digest(H/'InFocus16.json')and browser['frames']==focus['files']['frames.js']
 assert focus['movies']=={'Between Lectures 4K.mp4':load(H/'film_lectures.json')['sha256'],'UCL Between Lectures.mp4':load(H/'LecturePost15.json')['sha256']}
 assert {a['chapter']for a in focus['rows']}==set(range(1,13))
 for chapter in (2,9,12):
  doc=H/f'Encore{chapter:02d}.json'
  print16=load(doc)
  assert print16['frames']==576 and print16['chapter']==chapter and print16['edit']==focus['edit'] and print16['samples']==1152000
  assert print16['reel']==load(H/'film_lectures.json')['parts'][chapter-1]['record']
  put(V/'Campus'/print16['file'],print16['sha256']);put(doc)
 controls=load(H/'Control16.json');assert controls['edit']==focus['edit'] and len(controls['rows'])==28
 assert controls['movie']==load(H/'film_lectures.json')['sha256']
 assert {a['chapter']for a in controls['rows']}==set(range(1,13))and all(r['edge_pixels'] for r in controls['rows'])
 for k in ['InFocus16','InFocusWeb16','Control16']:put(H/(k+'.json'))
 portrait=load(H/'VerticalCuts16.json')
 assert portrait['video']==digest(H/'TallMaster16.json')and portrait['src']==digest(H/'TallCameras15.json')
 assert portrait['samples']==120 and [row['verse']for row in portrait['rows']]==list(range(1,9))
 assert len({f['shot']for row in portrait['rows']for f in row['frames']})==40
 assert all(r['source']==load(H/'TallMaster16.json')['reels'][r['verse']-1]['sha256']for r in portrait['rows'])
 put(H/'VerticalCuts16.json')
 for k,v in focus['files'].items():put(V/'Campus/focus'/k,v)
 for k,v in focus['site'].items():put(V/'Campus'/k,v)
 return dict(landscape=long,portrait=phone,pixel_comparisons=len(focus['rows']),compression_controls=len(controls['rows']),portrait_controls=portrait['samples'])
def overture_sound():
 h=H/'Overtones'
 def item(name):
  f=h/(name+'.json');put(f);return load(f)
 b=item('Cameras');n=item('Safety');snd=item('Mix16')
 ref=digest(h/'Cameras.json')
 assert n['edit']==ref==snd['source']['edit'] and not n['alerts']
 assert n['samples']==b['frames']*8==9216 and len(b['items'])==18
 assert b['sources']['West']['sha256']==master and b['sources']==load(H/'LectureCameras15.json')['sources']
 assert all(r['length']>.04 and r['taps']==8 and r['shutter']==.295 for r in b['items'])
 assert not({r['rule'][0]for r in b['items']}&{r['rule'][0]for r in load(H/'LectureCameras15.json')['items']})
 ir=item('Response16');loc=item('Locations16');ear=item('Ears16')
 assert snd['source']['ir']==ear['field']==digest(h/'Response16.json')
 assert ir['master']==master and ir['rays']==snd['rays']==73728 and ir['edit']==ref
 assert len(ir['rooms'])==3 and len(snd['perspectives'])==6 and len(ear['takes'])==7
 assert len({m['sha256']for m in ear['takes']})==7
 assert loc['input']==ref and loc['sha256']==snd['source']['fx']and loc['samples']==snd['samples']==2304000
 assert len(loc['clips'])==18 and len(ear['phrase'])==9
 whole=report('Whole16')
 for r in ir['rooms']:
  assert r['glb']==whole['files'][r['venue']+'.glb']['sha256']
  assert r['count']>500000 and len(r['ears'])==2
  for mic in r['ears']:
   assert mic['statistics']['visible']>0 and mic['first_energy_bin_ms']+1.05>=mic['free_ms']
 for t in ear['takes']:
  assert t['frames']==264000 and 0<t['peak']<.8
  put(D/'acoustics/Halls'/t['file'],t['sha256'])
 for f in ('venues16.py','ears16.py','room.cpp','listen.py'):put(D/'acoustics'/f)
 score=D/'score';song=load(score/'Overtones.print.json')
 assert song['edit']==ref and song['sha256']==snd['source']['score']and song['events']==328
 assert song['frames']==1152 and song['seats']==13 and song['sources']>=60
 assert put(score/'Overtones.print.json')==ear['score']
 for suf,k in (('wav','sha256'),('json','score'),('m4a','preview'),('mid','midi'),('performance.json','performance')):
  put(score/('Overtones.'+suf),song[k])
 put(score/'overtones16.py',song['script'])
 for file in ('overture_sound16.py','overture16.py','overtones16.py','curtain16.py','overture_test16.py'):put(V/file)
 return dict(source=master,edit=ref,shots=len(b['items']),frames=b['frames'],audio=snd['sha256'],
    notes=song['events'],places=len(ear['takes'])-1,boundaries=sum(x['count']for x in ir['rooms']),rays=ir['rays'],mix=snd['level'])
def camera_edit():
 source=overture_sound()
 h=H/'Overtones'
 project=load(h/'Blender16.json');stems=load(h/'Stems16.json')
 put(h/'Stems16.json');put(h/'Blender16.json')
 assert project['master']==stems['master']==master and project['study']==report('Inside16')['sha256']
 assert project['edit']==stems['edit']==source['edit'] and stems['mix']==source['audio']
 put(D/'tools/scope16.py',project['source']);put(V/'overture_stems16.py',stems['source'])
 assert project['stems']==digest(h/'Stems16.json') and (project['scenes'],project['frames'],project['gates'])==(4,1152,10368)
 assert project['audio']==4 and project['missing']==0 and project['pixels']<.035 and project['metres']<.00025
 assert len(project['cameras'])==18 and all(cam['source']==r['sha256']and cam['frames']==r['end']and cam['first']==r['first']for cam,r in zip(project['cameras'],load(h/'Cameras.json')['items'],strict=True))
 assert stems['samples']==2304000 and stems['bits']==24 and stems['rate']==48000 and not stems['difference']
 assert project['pcm']==[part['sha256']for part in stems['tracks']]+[source['audio']]
 for part in stems['tracks']:put(W/'Before the Curtain'/part['file'],part['sha256'])
 put(W/project['file'],project['sha256'])
 return dict(**source,work=project['sha256'],gates=project['gates'],pixels=project['pixels'],audio_layers=project['audio'])
def curtain():
 state=camera_edit()
 h=H/'Overtones';t=V/'Campus'
 def item(name):
  f=h/(name+'.json');put(f);return load(f)
 art=item('Book16');feature=item('Print16');share=item('Post16');render=item('Renderer')
 assert art['edit']==render['edit']==state['edit']
 assert art['negative']==digest(h/'Print16.json')and art['release']==digest(h/'Post16.json')
 assert art['ear']==digest(h/'Ears16.json') and art['score']==digest(D/'score/Overtones.print.json')
 assert share['negative']==feature['sha256']and len(feature['reels'])==2
 assert art['starts']=={'8011':0.,'8017':15.75,'8024':30.75}
 for book,file,w in [(feature,V/'Before the Curtain 4K.mp4',3840),(share,t/'Before the Curtain.mp4',1920)]:
  assert book['edit']==state['edit'] and book['source']==master and book['script']==digest(V/'overture16.py')
  assert book['samples']==state['frames']*8 and book['mix']==digest(h/'Mix16.json')
  assert book['audio']==state['audio'] and book['file']==str(file.relative_to(D))
  put(file,book['sha256']);assert book['bytes']==file.stat().st_size
  q=book['decode'];assert (q['width'],q['height'],q['frames'],q['fps'])==(w,w*1608//3840,1152,24)
  assert abs(q['samples']-2304000)<1025 and -22.<q['audio']['lufs']<-13 and q['audio']['peak']<-.91
  assert len(q['chapters'])==4 and len(q['metrics'])==18 and sum(a['length']for a in q['metrics'])==1152
  assert all(a['min_window']>.0001 and a['peak_step']<43. for a in q['metrics'])
 modes={}
 for size,freq in [(640,90),(3840,18)]:
  key='LectureCompare'+str(size)
  test=item(key)
  assert digest(h/(key+'.json'))==render['references'][key+'.json']
  assert test['width']==size and test['frames']==freq and test['edit']==state['edit']
  for shot,rec in test['tests'].items():modes[shot]=max(modes.get(shot,0),rec['max'])
 assert render['renderer']=={k:('London'if v>1 else'LondonCamera')for k,v in modes.items()}
 for leg,roll in enumerate(feature['reels'],1):
  expected=[render['renderer'][str(v['shot'])]+'016'for v in load(h/'Cameras.json')['items']if v['section']==leg]
  assert roll['frames']==576 and roll['input']['engines']==expected and roll['input']['test']==digest(h/'Renderer.json')
  assert roll['input']['movie_code']==feature['script']
  assert len(roll['input']['crops'])==9
  sig=[digest(B/e)for e in expected]
  proof=sig[0]if len(set(sig))==1 else hashlib.sha256((''.join(sig)+digest(V/'dispatch15.py')).encode()).hexdigest()
  assert roll['input']['renderer']==proof
 for file,key in art['art']['images'].items():put(t/file,key)
 from zipfile import ZipFile
 put(t/art['kit'],art['sha256'])
 with ZipFile(t/art['kit'])as z:
  assert len(z.namelist())==len(art['contents'])==4 and z.namelist()==list(art['contents'])
  for part,ref in art['contents'].items():
   put((D/'score'if part.endswith('.m4a')else t)/part,ref)
   with z.open(part)as stream:assert hashlib.file_digest(stream,'sha256').hexdigest()==ref
 return dict(**state,uhd=feature['sha256'],post=share['sha256'],comparisons=108,files=art['contents'])
def roundtrip():
 label=load(H/'RoundPrint15.json');check=load(H/'RoundWeb15.json');rig=load(H/'RoundCameras15.json')
 assert label['sha256']==check['sha256'] and label['views']==len(rig['rows'])>=20
 assert label['edges']==label['views']*12 and label['rays']==label['views']*6
 assert rig['sources']['West']['sha256']==master and label['master']==digest(H/'RoundCameras15.json')
 assert len(check['cases'])==3 and len(check['cases'][0]['note'])>=label['views']
 put(V/'Campus/UCL in the Round.html',label['sha256']);put(V/'Campus/vistapoints.js',label['index'])
 for k in ['RoundPrint15','RoundWeb15','RoundCameras15']:put(H/(k+'.json'))
 return {k:label[k]for k in ('size','views','rays','edges','review')}
def finder():
 study=load(H/'Finder16.json');source=report('Inside16')['sha256']
 assert study['source']==source and study['total']==141
 labs=load(H/'Cases16.json');ref=load(H/'Resections.json')
 put(H/'Resections.json',study['rays']);put(H/'Finder16.json');put(H/'Cases16.json')
 sights=load(H/'FinderVisibility16.json')
 assert sights['source']==study['sha256'] and sights['data']==digest(H/'Cases16.json')
 assert sights['rays']==441 and len(sights['rows'])==7 and all(r['centre']>.3 and r['median']>.48 and r['near']<16 for r in sights['rows'])
 put(H/'FinderVisibility16.json');put(F/'Viewfinder.md')
 put(H/'Return16.json',study['surroundings'])
 assert load(H/'Return16.json')['source']==master
 assert ref['plates'][-1]['circle_probe']['n']==16 and study['adjustments']['2']['exterior']['lunettes']>2000
 assert labs['Student Centre.blend']['cases']['linen']==5 and labs['Bloomsbury Theatre.blend']['cases']['bulbs']==24
 put(W/'Viewfinder.blend',study['sha256'])
 assert len(labs)==3 and len(ref['plates'])==7 and len(study['cameras'])==7
 assert all(x['gate_px']<.24 for x in study['cameras'])
 cases={}
 for i,site in enumerate(['Student Centre','Jeremy Bentham Room','Bloomsbury Theatre'],1):
  k=site+'.blend';rec=labs[k];f=H/('Case'+str(i)+'.json')
  assert load(f)==rec and rec['viewfinder']==study['sha256']and rec['objects']>300
  put(W/'Viewfinder'/k,rec['sha256']);put(f)
  for row in rec['lenses']:cases[row['id']]=rec['sha256']
 assert set(cases)=={d['id']for d in ref['plates']}
 rear=labs['Student Centre.blend']['cases']['across']
 background=load(H/'Across16.json')
 put(H/'Across16.json',rear['archive']);put(D/'tools/court16.py',background['code'])
 assert background['source']==master and background['studies']==digest(H/'Resections.json')
 assert background['count']==60 and background['objects']==rear['objects'] and rear['rays']['wall']>=30
 assert sum(rear['rays'].values())==90
 assert labs['Student Centre.blend']['cases']['fillets']==108
 assert labs['Student Centre.blend']['cases']['lamp_error_mm']<.35
 assert labs['Bloomsbury Theatre.blend']['cases']['chairs']==497
 assert labs['Jeremy Bentham Room.blend']['cases']['lights']==18
 chapters=load(H/'FinderBook16.json');browser=load(H/'FinderWeb16.json')
 assert chapters['model']==study['sha256']and chapters['lenses']==study['rays']
 assert chapters['marks']==study['total'] and len(chapters['images'])==10
 put(H/'FinderBook16.json',browser['book']);put(H/'FinderWeb16.json')
 assert len(browser['checks'])==5 and all(a['all']==141 and a['extra']==3 and a['model']==study['sha256'] for a in browser['checks'])
 for name,signature in chapters['reader'].items():put((F/name).resolve(),signature)
 studies={};variants={}
 for name,sig in chapters['images'].items():
  p=(F/name).resolve();doc=p.with_suffix('.json')
  put(p,sig);put(doc);info=load(doc);k=info['camera']
  assert info['sha256']==sig and info['engine']=='CYCLES'and info['lenses']==study['rays']
  if info['local_update']:
   assert info['study']==study['sha256'] and info['samples']>=24 and max(info['width'],info['height'])==3840
   if 'volume'in info:assert info['volume']==cases[k]
   studies[k]=info
  else:
   assert info['study']==study['source']and info['samples']>=12 and max(info['width'],info['height'])==1920
   variants[k]=info
 assert set(studies)==set(cases) and set(variants)=={2702,2703,2706}
 assert all(v['exposure']==studies[k]['exposure'] for k,v in variants.items())
 for c in ref['plates']:
  if 'previous_fit'in c:
   assert c['fit']['rms']<c['previous_fit']['rms']and c['separate']['rms']<c['previous_separate']['rms']
 return dict(study=study['sha256'],cameras=len(studies),images=len(chapters['images']),marks=study['total'],volumes=len(labs),controls=len(variants))
def chamber():
 c=H/'C8';path=c/'Horseshoe.json';doc=load(path);src=doc['files']
 print_id=put(W/'Horseshoe.blend',doc['sha256'])
 put(W/'Viewfinder/Bloomsbury Theatre.blend',src['source'])
 for code,sig in src['modules'].items():put(D/'tools'/code,sig)
 put(path);put(c/'TheatreCamera.json',src['photo'])
 plan=F/'theatre16_arc.json';arc=load(plan)
 put(plan,src['dimensions'])
 assert 4.66<arc['facade']['sag']<4.70 and len(arc['stalls'])==11 and len(arc['circle'])==4
 put(D/'research/pit_fit.json')
 assert arc['sha']==load(D/'research/pit_fit.json')['source_sha'] and arc['pages']==[3,5]
 view=load(c/'TheatreCamera.json');prev=load(H/'Resections.json')['plates'][-1]
 assert view['plan']==src['dimensions'] and view['id']==2807 and view['size']==[1400,933]
 assert [(q['observed'],q['in_fit']) for q in view['markers']]==[(q['observed'],q['in_fit']) for q in prev['markers']]
 assert view['fit']['n']==9 and view['separate']['n']==5 and view['arc']['n']==16
 assert view['fit']['rms']<7<prev['fit']['rms'] and view['separate']['rms']<13<prev['separate']['rms'] and view['arc']['rms']<6
 assert doc['controls']['gate_px']<.05 and doc['controls']['marks']==14
 t=doc['tests'];assert t['footpoints']==1491 and t['worst_mm']<.002 and t['invalid']==[]
 assert [t['contacts'][n]//3 for n in ('Stalls','Circle','Upper slips','Lower slips')]==[341,132,16,8]
 assert all(abs(n['delta'])<.10 for n in doc['sightlines'][-2:]) and len(doc['model']['lamps'])==24
 return dict(blend=print_id,seats=t['footpoints']//3,rays=t['footpoints'],facade=arc['facade']['sag'],fit=view['fit']['rms'],
             held=view['separate']['rms'],previous=prev['separate']['rms'])
def curve():
 c=H/'C8';tested=chamber();folder=D/'proofs/Halls'
 doc=load(c/'Plate.json');test=load(c/'PlateWeb.json')
 put(c/'Plate.json',test['assembly']);put(c/'PlateWeb.json');put(c/'Horseshoe.json',doc['model'])
 put(D/'tools/check_horseshoe16.cjs',test['code'])
 assert len(test['checks'])==5
 for x in test['checks']:
  assert x['seats']==497 and x['loaded']==3840 and len(x['checks'])==5 and not x['err']
  assert abs(x['after']-tested['held'])<.011 and abs(x['before']-tested['previous'])<.011
 put(F/'horseshoe-data.js',doc['data'])
 for code,sig in doc['code'].items():put(F/code,sig)
 p=folder/'Horseshoe/Horseshoe 2807.png';pic=load(p.with_suffix('.json'))
 put(p.with_suffix('.json'));put(p,doc['photo']);put(folder/'Viewfinder/Viewfinder 2707.png',doc['original'])
 assert pic['depth']==16 and pic['sha256']==doc['photo'] and pic['dimensions']==[3840,2559]
 spec=pic['spec'];put(D/'tools/houseprint16.py',spec['code']);put(c/'TheatreCamera.json',spec['photo'])
 assert spec['blend']==tested['blend'] and spec['engine']=='CYCLES' and spec['samples']>=24
 return dict(**tested,photo=doc['photo'],layouts=len(test['checks']))
def counterfoil():
 c=H/'C8';music=load(c/'Music.json');score=D/'score';signatures={}
 a=load(c/'Letterpress.json');f=put(c/'Letterpress.json')
 assert a['pixels']==[2528,1056] and a['mm']==[158,66] and a['pixels_per_mm']==16
 put(D/'data/type/DM_Sans.ttf',a['font'])
 put(V/'Campus/C8/Ticket.png',a['sheets']['Overtones.png'])
 put(c/'Music.json');put(score/'counterfoil16.py',music['script'])
 for k,suffix in [('sha256','wav'),('preview','m4a'),('performance','performance.json'),('midi','mid'),('score','json')]:
  signatures[k]=put(score/('Counterfoil.'+suffix),music[k])
 assert music['frames']==576 and music['samples']==1152000 and music['events']==136
 assert [r[0]for r in music['cues']]==list(range(1,577,72)) and min(music['rms'])>-50
 assert -18.<music['levels']['i']<-15 and music['levels']['tp']<-.9
 take=[];occurrences=[];pages=[];images=objects=0
 for site in (1,2,3):
  file=c/f'Location{site}.json';doc=load(file);pages.append(put(file))
  assert doc['source']==load(H/f'Case{site}.json')['sha256'] and doc['site']==site
  if site==3:assert doc['prop']['house']==load(c/'Horseshoe.json')['sha256']
  for code,sig in doc['code'].items():put(D/'tools'/code,sig)
  assert doc['art']==f and doc['study']==digest(H/'Finder16.json')
  images+=doc['images'];objects+=doc['objects']
  card=doc['prop']
  assert card['holes']==25 and card['faces']==3448 and card['walls']==520 and sum(r[1]for r in card['support'])==968
  occurrences.append(put(W/'C8'/doc['name'],doc['sha256']))
  for k,grp in doc['scenes'].items():
   j=int(k);take.append(j)
   assert j==grp['number'] and grp['frames']==72 and grp['gates']==7 and max(grp['camera_error'])<.000016
   assert min(grp['centres'])>.102
   if j in (3,5,8):assert min(grp['prop'])>=9
 assert take==list(range(1,9))
 edit=load(c/'Edit.json');e=put(c/'Edit.json')
 put(D/'tools/splice16.py')
 assert edit['frames']==576 and edit['fps']==24 and edit['pixels']==[2048,858]
 assert edit['rays']==5184 and edit['peak']<.003 and edit['packed']==images and edit['objects']==objects
 assert edit['wav']==signatures['sha256'] and edit['sources']==occurrences
 for j,data in edit['shots'].items():
  assert data['metres']>.04 and data['frames']==72 and data['gate']<.003
  if int(j)in(3,5,8):assert data['focus'][0]<data['focus'][1]
 put(W/'C8 Edit.blend',edit['sha256'])
 return dict(edit=e,shots=len(take),music=music['sha256'],images=images,objects=objects,notes=music['events'],volumes=pages)
def room():
 c=H/'C8';arts=D/'proofs/Halls';site=load(H/'Case2.json')
 v=site['cases']['interior']
 put(W/'Viewfinder/Jeremy Bentham Room.blend',site['sha256'])
 put(D/'tools/arcade16.py',v['module'])
 p=F/'bentham16_arc.json';ref=load(p);put(p,v['source'])
 for n,h in ref['fixed_files'].items():put(F/n,h)
 put(D/'tools/arcadeprofile16.py',ref['solver'])
 assert (v['solid'],v['inferred'],v['fitted'],v['open'],v['blind'])==(8,6,2,7,1)
 assert v['sections']==792 and v['max_mm']<.93 and v['sightlines']==16
 read=ref['readings'];samples=read['shaped']['check']
 assert samples['n']==6 and read['shaped']['fit']['n']==10 and read['windows']['n']==8
 assert samples['rms']<2.5<read['flat']['check']['rms'] and abs(v['camera_rms']-read['windows']['rms'])<.005
 sheet=arts/'Arcade/Arcade 2804.png';doc=load(sheet.with_suffix('.json'))
 put(sheet.with_suffix('.json'));put(sheet,doc['sha256'])
 info=doc['spec']
 assert info['camera']==2804 and info['dimensions']==[3840,2560] and info['spp']>=24 and info['metal']
 assert not info['anchor'] and info['model']==site['sha256'] and info['control']==v['source']
 assert doc['engine']=='CYCLES' and doc['depth']==16 and doc['distance']>.4
 put(D/'tools/arcprint16.py',info['script']);put(H/'Case2.json',info['source'])
 return dict(plate=doc['sha256'],model=info['model'],arches=v['solid'],samples=samples,flat=read['flat']['check']['rms'])
def lightpaths():
 c=H/'C8';doc=load(c/'Daybreak.json')
 study=doc['selection']
 put(c/'Daybreak.json')
 put(c/'Location1.json',doc['report'])
 loc=load(c/'Location1.json')
 assert loc['sha256']==doc['model']and study==loc['prop']['solar']
 put(W/'C8/Student Centre.blend',doc['model'])
 for module,key in study['scripts'].items():put(D/'tools'/module,key)
 put(H/'Parterre.json',study['garden'])
 garden=load(H/'Parterre.json')
 assert garden['source']==master and garden['objects']==study['objects']==328
 assert study['group_and_assets']==455
 put(H/'SunPaths.json',study['log'])
 a=load(H/'SunPaths.json')
 put(D/'climate/physics.hpp',a['physics'])
 assert a['source']==study['scripts']['daymark16.py']
 assert a['set']==619 and a['locations']==934 and a['rays']==a['set']*a['locations']
 assert a['model']==loc['source'] and a['garden']==study['garden']
 rec=doc['verification'];k=study['time']
 assert rec['path']==k and (k['day'],k['utc_minute'])==(172,712)
 assert 61.85<k['alt']<61.88 and 175.18<k['az']<175.22
 row=next(i for i in a['june']if i[3]==712)
 assert row[0:2]==rec['grid']==[9,5]
 assert row[7]==rec['through'] and rec['facade_count']==3
 assert all(len(items)==2 and all(v.startswith('Laminated rooflight')for v in items)for _,items in rec['sections'])
 assert study['parent']==load(c/'Glass.json')['model']
 return dict(time=k,probes=a['rays'],objects=study['group_and_assets'],through=len(row[7]))
def researchplate():
 a=load(H/'ArcPrint.json');b=load(H/'ArcWeb.json')
 put(H/'ArcPrint.json',b['sheet']);put(H/'ArcWeb.json');put(D/'tools/check_arcade16.cjs',b['script'])
 for rel,sig in a['files'].items():put((F/rel).resolve(),sig)
 put(H/'Case2.json',a['case'])
 assert len(b['checks'])==5 and all(r['study']==3840 and r['peaks']==[1.73,7.40]and r['error']<1.05 and not r['err']for r in b['checks'])
 assert a['probes']==6 and a['old']>7.39 and a['new']<1.74
 assert a['source']==load(F/'bentham16_arc.json')['ref_archive']
 return dict(sizes=5,samples=6,original=a['old'],updated=a['new'],plate=a['study'])
def details16():
 c=H/'C8';arts=D/'proofs/Halls'
 for j,key,label,script in [(1,'Glass','Across the Japanese Garden','c8window16.py'),(2,'Arch','Through the Arcade','c8aisle16.py')]:
  p=c/(key+'.json');a=load(p)
  put(p);put(V/script,a['code']);put(H/('Case%d.json'%j),a['case'])
  loc=load(c/('Location%d.json'%j))
  image_model=loc['prop']['solar']['parent'] if j==1 else loc['sha256']
  assert a['model']==image_model and a['new']!=a['old']
  u=a['control'];assert (u['engine'],u['dimensions'],u['shot'],u['frame'],u['depth'])==('CYCLES',[2048,858],2*j,36,16)
  put(arts/'C8'/(label+'.png'),a['result'])
  if j==1:assert a['glass']['rays']['wall']==60
  else:assert a['arcade']['sections']==792
 audit=load(c/'Edging.json');put(c/'Edging.json');put(V/'c8velvet16.py',audit['code'])
 put(c/'Horseshoe.json',audit['report']);put(arts/'C8/Velvet and Lacquer.png',audit['sheet'])
 put(arts/'Horseshoe/Horseshoe 2807.png',audit['result'])
 edge=audit['samples']
 assert edge==load(c/'Horseshoe.json')['model']['patterns']and edge['stations']==45
 assert edge['new']<.08<edge['old'] and edge['letters']==edge['assemblies']==497
 assert edge['frost']==2 and edge['objects']==30 and edge['faces']>45000
 return dict(plates=3,stations=45,curvedge=edge['new'],prior=edge['old'])
def negative(record):
 p=H/'C8/Finishing.json';put(p);v=load(p)
 put(V/'c8negative16.py',v['script']);put(V/'C8 ProRes 4444.mov',v['sha256'])
 put(D/'score/Counterfoil.wav',v['wave'])
 assert v['source']==record and v['packets']==v['frames']==576 and v['chapters']==8
 assert v['codec']=='ap4h' and v['timecode']=='01:00:00:00'and v['transfer']=='sRGB'
 assert (v['width'],v['height'],v['input'])==(2048,858,'yuv444p10le')
 assert v['pcm']=='s24le'and v['stereo']==1152000 and len(v['pcm_hash'])==64
 assert set(v['psnr'])=={'y','u','v'}and all(m['worst']>38 for m in v['psnr'].values())
 return dict(movie=v['sha256'],packets=v['packets'],psnr=v['psnr'],samples=v['stereo'])
def stability(title):
 # Rebuild the exact aggregate used before encoding. The pairwise statistics
 # remain verifiable even if working PNGs have been archived separately.
 rec=H/'C8/Stability-print.json';doc=load(rec);put(rec)
 put(D/'tools/stability16.py',doc['script'])
 assert doc['mode']=='print' and len(doc['pairs'])==8
 unique=set();records={}
 for j,(take,stats)in enumerate(zip(title['takes'],doc['pairs']),1):
  matches=stats['pairs'];assert take['shot']==stats['shot']==j and len(matches)==71
  ids=[];levels=[]
  for k,x in enumerate(matches,1):
   assert x['frame']==k and x['spp']==take['definition']['spp'] and x['active']>50
   a,b=x['images'];first,last=x['luma']
   if k==1:ids.append(a);levels.append(first)
   assert a==ids[-1] and first==levels[-1]
   ids.append(b);levels.append(last)
  assert hashlib.sha256(b''.join(bytes.fromhex(u) for u in ids)).hexdigest()==take['images']
  # 16x16 block measurements cover the central 848 scanlines. Export
  # measures all 858 lines, and its per-frame sidecars are hash-bound.
  # Compare the full-gate sensor readings with their actual aggregate.
  full=[];manifest=hashlib.sha256()
  for n,h in enumerate(ids,1):
   p=D/'tmp/films/C8/cycles/print'/f'{j:02d}/F{n:03d}.json'
   raw=p.read_bytes();manifest.update(hashlib.sha256(raw).digest())
   meta=json.loads(raw)
   assert meta['sha256']==h and meta['state']==dict(take['definition'],frame=n)
   full.append(meta['mean'])
  assert manifest.hexdigest()==take['logs']
  assert round(max(abs(a-b)for a,b in zip(full,full[1:])),3)==take['change']
  assert round(sum(full)/len(full),3)==take['mean']
  # Reconstruct an admissible mean for the ten excluded lines, accounting
  # for the two rounded measurements and float32 accumulation of the crop.
  assert all(-.2 <= (858*f-848*c)/10 <=255.2 for f,c in zip(full,levels))
  unique.update(ids)
  records[str(j)]=dict(pairs=len(matches),maximum=take['change'],crop_max=round(max(abs(a-b)for a,b in zip(levels,levels[1:])),4),
       local95=max(item['local'][2]for item in matches),step95=max(item['step'][2]for item in matches))
 assert len(unique)==576
 return records
def light():
 report=H/'Light16.json';browser=H/'LightWeb16.json'
 book=load(report);view=load(browser);put(report,view['article']);put(browser)
 assert len(view['checks'])==5 and len(set(k['width']for k in view['checks']))==5
 assert all(q['compare']==6 and q['one']==8 and q['pans']==1 and not q['errors']for q in view['checks'])
 assert book['frames']==[2902,2901,2903,2904,2905,2906,2804,2807]
 assert book['pairs']==6 and book['workfiles']==4
 for name,sig in book['files'].items():put((F/name).resolve(),sig)
 for plate in book['frames']:
  images=[f for f in book['files'] if f.endswith(' '+str(plate)+'.png')and '/proofs/'in f]
  assert len(images)==1
  with (F/images[0]).open('rb')as fd:
   header=fd.read(26)
   assert max(struct.unpack('>II',header[16:24]))==3840 and header[24:26]==bytes([16,2])
 return dict(frames=book['frames'],pairs=6,views=5,workfiles=4)
def ticket():
 ready=counterfoil();c=H/'C8';out=V/'Campus/C8'
 title=load(c/'Export.json');record=put(c/'Export.json')
 assert title['source']==ready['edit'] and title['music']==digest(c/'Music.json')
 assert len(title['takes'])==8 and title['frames']==576 and title['inputs']>1e8
 put(V/'c8film16.py',title['script']);put(D/'tools/c8render16.py',title['exposure'])
 for k,v in enumerate(title['takes'],1):
  assert v['shot']==k and v['frames']==72 and v['slow']>0 and v['change']<14 and v['seconds']>0
  x=v['definition'];assert x['shot']==k and x['engine']=='CYCLES' and x['mode']=='print'
  assert x['index']==title['exposure'] and x['dimensions']==[2048,858] and x['depth']==16
  assert x['spp']>=8 and x['backend']=='METAL' and x['bounces']>=5
  assert x['volume']==ready['volumes'][0 if k<=3 else 1 if k<=5 else 2]
 quality=load(c/'Contact.json')
 assert quality['exports']==record;put(c/'Contact.json');put(V/'c8contact16.py',quality['code'])
 assert len(title['video'])==len(quality['data'])==2
 for i,(movie,proof)in enumerate(zip(title['video'],quality['data'])):
  put([V/'C8.mp4',out/'一张票.mp4'][i],movie['sha256'])
  assert (movie['width'],movie['height'])==[(2048,858),(1920,804)][i] and movie['frames']==576
  assert 1152000<=movie['stereo_samples']<1153024 and movie['correlation']>.987
  assert -18.<movie['audio']['lufs']<-15 and movie['audio']['peak']<-1 and len(movie['chapters'])==8
  assert len(movie['probes'])==8 and all(p['minimum']>0 for p in movie['probes'])
  s=proof['summary'];t=proof['contact']
  assert proof['film']==movie['sha256'] and s['n']==576 and s['low']>.956 and s['median']>.978 and s['minimum_db']>34
  assert len(t['crops'])==8 and all(m['mae']<8 for m in t['crops'])
  put(D/'proofs/Halls/C8'/t['name'],t['sha256'])
 info=load(c/'Press.json');assert info['export']==record
 put(c/'Press.json');put(out/'C8.zip',info['archive']);put(V/'c8press16.py',info['script'])
 from zipfile import ZipFile
 with ZipFile(out/'C8.zip')as z:
  assert list(z.namelist())==list(info['files']) and len(z.namelist())==9
  for name,sig in info['files'].items():
   put((D/'score' if name.startswith('Counterfoil.')else out)/name,sig)
   with z.open(name)as data:assert hashlib.file_digest(data,'sha256').hexdigest()==sig
 prog=load(c/'Programme.json');view=load(c/'Web.json')
 put(c/'Programme.json',view['assembly']);put(c/'Web.json')
 put(V/'c8guide16.py',prog['script']);put(D/'tools/check_c816.cjs',view['code'])
 assert prog['edit']==ready['edit'] and prog['export']==record and prog['press']==digest(c/'Press.json')
 for name,sig in prog['files'].items():put((out/name).resolve(),sig)
 assert len(view['checks'])==5 and all(m['stills']==8 and m['duration']==24 and not m['err'] for m in view['checks'])
 return dict(**ready,stability=stability(title),finishing=negative(record),frames=title['frames'],seconds=title['seconds'],stats=[p['summary']for p in quality['data']],press=info['archive'])
def upper():
 rec=H/'Reflection.json';doc=load(rec);put(rec)
 put(W/doc['file'],doc['sha256']);put(D/'tools/reveal16.py',doc['code'])
 put(H/'Recess.json',doc['pose']);q=load(H/'Recess.json')
 put(D/'tools/landingpose16.py',q['source'])
 put(D/'tools/lantern16.py',doc['geometry']['script'])
 assert q['paired']==digest(H/'Resections.json')and q['photo']==digest(D/'tests/Bentham16/lift3.jpg')
 assert q['rms']<4 and q['window']['rms']<1.6
 assert doc['source']==load(H/'Case2.json')['sha256']
 assert len(doc['cameras'])==2 and sum(h['marks']for h in doc['cameras'])==32
 for camera in doc['cameras']:
  assert camera['gate_px']<.1 and all(t['miss']<.14 for t in camera['targets'])
 assert doc['faces']>60000 and doc['geometry']['guard']['panels']>=144
 assert len(doc['glass'])==2 and all(sum(m.values())==221 for m in doc['glass'])
 hits=doc['glass'][1]
 assert hits['Arched glass']>18 and hits['Inner arch']>0 and hits['Curved guard']>22
 paths=doc['light_paths']
 assert paths['points']==len(paths['tests'])and paths['reached']>=paths['points']-5
 assert all('Curved guard'in item[1] or 'Clips'in item[1]for item in paths['tests'])
 return dict(sha256=doc['sha256'],marks=32,faces=doc['faces'],light=paths['reached'],glass=hits['Arched glass'])
def landing():
 stats=upper();frames={}
 for i in [2905,2906]:
  pic=D/f'proofs/Halls/Landing/Landing {i}.png'
  meta=pic.with_suffix('.json');put(meta);z=load(meta);q=z['spec'];im=z['image']
  assert q['camera']==i and q['width']==3840 and q['source']==digest(H/'Reflection.json')
  assert q['engine']=='CYCLES'and q['spp']>=24 and q['bounce']>=7
  put(pic,im['sha256'])
  with pic.open('rb')as fp:
   raw=fp.read(26);assert raw[24:26]==bytes([16,2])and list(struct.unpack('>II',raw[16:24]))==im['dimensions']
  frames[str(i)]=im['dimensions']
 return dict(**stats,frames=frames)
def solarroom():
 rpt=H/'Sunroom.json';put(rpt);n=load(rpt)
 put(W/n['file'],n['sha256'])
 for k,h in n['hashes'].items():put(D/'tools'/k,h)
 assert n['source']==load(H/'Case1.json')['sha256']
 assert n['marks']==56 and max(v['gate_px']for v in n['controls'])<.16
 assert n['objects']>6500 and n['packed']>=38
 assert n['faces']>=15322 and n['survey']['hits']==81
 assert n['survey']['added']>=70 and n['coffee']['tests']==32 and n['coffee']['worst_mm']<.026
 assert n['props']['ticket']['holes']==25 and n['props']['press']==digest(H/'C8/Letterpress.json')
 assert n['settings']['log']==digest(H/'SunPaths.json')and n['settings']['garden']==digest(H/'Parterre.json')
 assert len(n['sunlight']['through'])==14 and n['sunlight']['path']['utc_minute']==712
 assert all(v['near']>.3 for v in n['eyes'])
 assert list(n['cameras'])==['2901','2902','2903','2904']
 return dict(sha256=n['sha256'],faces=n['faces'],shots=n['cameras'],objects=n['objects'],solar=n['sunlight']['path'])
def noon():
 state=solarroom();rpt=H/'Sunroom.json';frames={}
 for j in range(2901,2905):
  pic=D/f'proofs/Halls/Noon/Noon {j}.png'
  ref=pic.with_suffix('.json');put(ref);doc=load(ref);shot=doc['state'];p=doc['image']
  assert shot['noon']==digest(rpt)and shot['camera']==j and shot['depth']==16
  assert shot['spp']>=24 and shot['metal'] and shot['bounces']>=7 and shot['width']==3840
  assert max(p['dimensions'])==3840 and p['clip']<.08
  put(pic,p['sha256']);frames[str(j)]=p['dimensions']
  with pic.open('rb')as r:
   header=r.read(26);assert header[24:26]==bytes([16,2]) and list(struct.unpack('>II',header[16:24]))==p['dimensions']
 return dict(**state,frames=frames)
def south():
 before=M.main
 a=dict(site=M.site(),study=M.study(),films=M.films(),gallery=M.gallery())
 assert before==M.main and before==MODEL['street_predecessor']['sha256']
 return dict(master=before,**a)
if __name__=='__main__':
 details={}
 tasks=(venue,studies,player,film,curtain,roundtrip,finder,curve,room,lightpaths,researchplate,details16,noon,landing,light,ticket,south)
 if sys.argv[1:]==['overture_sound']:print(overture_sound())
 if sys.argv[1:]==['upper']:print(upper())
 if sys.argv[1:]==['solarroom']:print(solarroom())
 if sys.argv[1:]==['counterfoil']:print(counterfoil())
 if sys.argv[1:]==['chamber']:print(chamber())
 if sys.argv[1:]==['camera_edit']:print(camera_edit())
 for fn in tasks:
  if len(sys.argv)>1 and fn.__name__ not in sys.argv:continue
  details[fn.__name__]=fn()
  print('Checked',fn.__name__,len(M.catalog),'files',flush=True)
 if len(details)==len(tasks):
  doc=dict(master=master,**details,files=M.catalog)
  (L/'HallsDelivery16.json').write_text(json.dumps(doc,indent=1,ensure_ascii=False)+'\n')
  print('Verified',len(M.catalog),master)
