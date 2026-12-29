"""Check that the 014 interior models, cameras, gallery, player and edit agree.
Read-only on creative and application files. Produces one portable audit JSON.
Run after all deliveries from the current release have been copied in place.
"""
from pathlib import Path
import json, hashlib, struct, re, plistlib, subprocess, os, sys, math
from staging import digest,load
D=Path(__file__).resolve().parents[1]
L=D/'logs';P=D.parent;A=D/'Explore/UCL London.app/Contents';R=A/'Resources'
W=P/'17_Exports/London/Workshop';U=D/'proofs/WalkingIn'
def report(name):return load(L/(name+'.json'))
def verify():
 manifest={};master=report('UCL_014');sha=master['sha256']
 def put(p,hash0=None):
  assert p.is_file() and p.stat().st_size>0,p
  key=str(p.relative_to(P))
  stamp=digest(p)
  if hash0:assert stamp==hash0,(p,stamp,hash0)
  manifest[key]=dict(sha256=stamp,bytes=p.stat().st_size)
  return stamp
 put(P/'10_Master_Scenes/UCL_014.blend',sha)
 reopened=report('UCL_014_open');audit=report('UCL_014_walk');moving=report('UCL_014_motion')
 assert sha==reopened['sha256']==audit['sha256']==moving['sha256']
 assert not any([reopened['missing'],reopened['library_links'],audit['events'],moving['flags'],report('UCL_014_feet')['flags']])
 assert len(master['thresholds']['routes'])==14
 shots={int(k)for label,s in master['street_studies'].items()if label.endswith('14')for k in s['installed_cameras']}
 assert len(shots)==38
 bundle=report('bundle_London')
 assert bundle['inputs'][0]['sha256']==sha
 plist=plistlib.loads((A/'Info.plist').read_bytes())
 assert bundle['version']==plist['CFBundleShortVersionString']=='3.7' and bundle['verified']
 put(A/'MacOS/London',bundle['binary'])
 src=load(R/'Inputs.json')
 assert src['west']['sha256']==src['journeys']['Bloomsbury']['source']==sha
 assert src['journeys']['Stratford']['source']==src['east']['sha256']
 assert [src['journeys'][k]['routes']for k in ['Bloomsbury','Stratford']]==[25,8]
 west=R/'Bloomsbury'
 put(R/'london.metal',digest(D/'viewer/build/london.metal'))
 lights=load(west/'interiors.json');assert lights['scene_sha256']==sha
 put(west/'interiors.ucl',lights['sha256'])
 meta=load(west/'inside.json')
 assert shots.issubset({s['id']for s in meta['shots']})
 idmap={w['id']:w for w in meta['walks']}
 assert all(k in idmap for k in (104,370,372,373,1023,1024,1029,3007,3010))
 for k in master['thresholds']['routes']:
  a=idmap[int(k)]
  assert (west/a['file']).stat().st_size==a['frames']*144
  put(west/a['file'],digest(D/'viewer/build/UCL_014/bloomsbury'/a['file']))
 traffic=load(D/'viewer/build/UCL_014/bloomsbury/traffic3.json')
 put(west/'traffic3.ucl',traffic['sha256']);put(west/'traffic3_bikes.ucl',traffic['bike_sha256'])
 assert load(R/'Climate/assets/surface.json')['sha256']==sha
 for region,f in src['climate']['grids'].items():put(R/'Climate/assets'/(region+'.grid'),f)
 for key in ('Gordon Stair','Mathematics','Institute of Education','Ramsay Hall'):
  a=load(D/'fronts'/(key+'.json'));g=W/a['file'];put(g,a['sha256'])
  with g.open('rb')as stream:
   assert struct.unpack('<4sII',stream.read(12))==(b'glTF',2,g.stat().st_size)
  assert a['triangles']>0 and not a['degenerates']
 mini=report('Inside14');timeline=report('Edit14');follow=report('WalkCamera')
 assert mini['master']==sha and not mini['libraries']and timeline['source']==mini['sha256']
 brief=dict(camera_count=sum(len(q['cameras'])for q in mini['scenes'].values()),
           walks=sum(len(q['walks'])for q in mini['scenes'].values()),shots=len(shots),updated_routes=len(master['thresholds']['routes']))
 assert timeline['samples']==1440 and timeline['packed']and timeline['position_error_m']<.0003
 for f in (mini,timeline):put(W/f['file'],f['sha256'])
 assert len(follow['cameras'])==33 and follow['linked']
 put(W/'Walking Cameras.blend',follow['sha256'])
 for site in ('Bloomsbury','Stratford'):put(D/'proofs/walks'/(site+'-4K.png'))
 print('Source',sha,'models, player and routes verified.',brief,flush=True)

 pairs=report('Pairs14')
 assert len(pairs)==12 and len(set(p['view']for p in pairs)&shots)==12
 for r in pairs:
  for tag in ('013','014'):
   root=U/'Compare'if tag=='013'else U
   name=f"{tag}-{r['view']}"
   put(root/(name+'.png'),r[tag]['full'])
   put(U/'Compare'/(name+'.jpg'),r[tag]['preview'])
 for p in U.glob('014-*.png'):
  if str(p.relative_to(P))not in manifest:put(p)
 assert len(list(U.glob('014-*.png')))>=21
 for w,n in ((640,75),(3840,12)):
  a=report(f'Visibility14_{w}')
  assert len(a['results'])==n and a['max_error']<=1
  put(L/f'Visibility14_{w}.json')
 music=report('film_arrival')
 assert music['master']==sha and music['source']=='UCL_014.blend'
 assert music['resolution']==[3840,2160] and music['frames']==1440 and music['fps']==24
 assert [k['frame']for k in music['chapters']]==[1,481,961]
 assert len(music['cuts'])==15 and sum(c['end']-c['start']+1 for c in music['cuts'])==1440
 assert music['edit']==a['cameras'] and digest(D/'tmp/films/Arrival/mix.wav')==timeline['sound']
 put(D/music['file'],music['sha256'])
 put(D/'score/Landings.wav',music['mix']['score'])
 for f in ('score/Landings.mid','score/Landings.m4a','fronts/WalkingIn.html','fronts/walking14.js','fronts/WalkingIn.md',
           'fronts/ioe14.md','fronts/maths14.md','fronts/ramsay14.md','fronts/UCL_014.md',
           'logs/WalkCamera.json','logs/film_arrival.json','logs/Edit14.json','logs/Inside14.json',
           'logs/UCL_014_open.json','logs/UCL_014_feet.json','logs/UCL_014_motion.json','logs/UCL_014_walk.json',
           'logs/Pairs14.json','Explore/inspection/3.7-inside.log'):put(D/f)
 # The paired stair study and the physical stills are separate products.
 pair=report('BedfordLanding')
 base14=report('Inside14')['sha256']
 assert pair['parent']==base14 and all(not s['error_m']>.005 and s['probes']==96 for s in pair['scenes'])
 put(W/pair['file'],pair['sha256'])
 put(D/'fronts/entrance_fit.json',pair['fit'])
 for f in ('fronts/Bedford.md','fronts/Bedford.html','logs/BedfordLanding.json'):put(D/f)
 a0=None
 for i in (1,2):
  p=U/'Bedford'/f'Bedford-{i}.json';v=load(p)
  assert v['model']==pair['sha256']and [v['width'],v['height']]==[960,720]
  camera=(v['matrix'],v['lens'],v['ev'])
  if a0 is not None:assert camera==a0
  a0=camera;put(p);put(p.with_suffix('.png'),v['image'])
 for i in (2300,2325,2363):
  p=U/'Cycles'/f'Walking In {i}.json';v=load(p)
  assert v['study']==base14 and v['camera']==i and v['engine']=='CYCLES'and v['samples']>=28
  assert [v['width'],v['height']]==[3840,2160]
  put(p);put(p.with_suffix('.png'),v['sha256'])
 keys=load(D/'viewer/check-arrivals.json')
 text=(D/'Explore/inspection/3.7-inside.log').read_text()
 logs={row.split()[1]:row.split()for row in text.splitlines()if row.startswith('lap ')}
 assert len(logs)==42
 fps=[float(logs[k['label']][7]) for k in keys]
 assert len(keys)==13 and all(logs[k['label']][27]=='0' for k in keys)
 assert all('solver '+name in text for name in ('wind','sun','heat'))
 for k in keys:
  if 'rise' in k:
   values=re.search('stair '+k['label']+r' from .*? dz ([-.0-9]+) xy',text)
   v=float(values[1])
   assert v/k['rise']>=1.,(k,v)
 summary=dict(master=sha,version=bundle['version'],indoor=brief,installed_laps=len(logs),indoor_fps=[min(fps),max(fps)],pairs=len(pairs),
    verified_poses=timeline['samples'],delivery=music['file'],files=manifest)
 target=L/'InsideDelivery14.json'
 target.write_text(json.dumps(summary,indent=1,ensure_ascii=False)+'\n')
 print('Delivery checked',len(manifest),'files •',len(logs),'input tests •',timeline['samples'],'frames')
if __name__=='__main__':verify()
