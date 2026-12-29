"""Independent handover checks. Verify local references as well as the
immutable output logs. No new geometry, no re-render, no network access.
An audit writes one small receipt after all requested tests have passed.
"""
import argparse,ast,hashlib,json,os,struct,sys,zipfile
from pathlib import Path
from PIL import Image
D=Path(__file__).resolve().parents[1];P=D.parent
W=P/'17_Exports/London/Workshop';H=D/'logs/Halls16';R=D/'sections/rooms'
V=D/'video';S=V/'Campus';Y=H/'Seven';T=H/'Tracks'
U=H/'OpenHouse';M=D/'tmp/films';HALLS=['Mezzanine','Windows','Circle','Panel']
LENS=dict(zip(HALLS,[6,9,10,6]))
REELS={2:'Mezzanine',4:'Windows',7:'Circle'}
def put(f,expected=None):
 f=Path(f).resolve(strict=True)
 if not f.is_relative_to(P)or not f.is_file():raise ValueError(f)
 k=f.relative_to(P).as_posix()
 if k not in files:
  with f.open('rb') as s:val=hashlib.file_digest(s,'sha256').hexdigest()
  files[k]=dict(bytes=f.stat().st_size,sha256=val)
 val=files[k]['sha256']
 assert expected is None or expected==val,(f,expected,val)
 return val
def read(f):
 put(f)
 return f.read_text(encoding='utf-8-sig')
def jsonf(f):return json.loads(read(f))
def data(n):
 p=H/(n+'.json')
 return jsonf(p)
def script(p):
 text=read(p)
 assert text.rfind(';')>text.index('=')
 return json.loads(text[text.index('=')+1:text.rfind(';')])
def verify(rows,cwd=D):
 for k,v in rows.items():put(cwd/k,v)
def unique(n):return sorted({int(k)for i,s in enumerate(HALLS)for k in range(3001+100*i,3001+100*i+LENS[s])if n is None or s==n})
def models():
 summary={}
 for k in HALLS:
  q=data(k);file=W/q['file']
  before='Gordon Street at Noon.blend' if k=='Mezzanine'else ('C8/'if k=='Windows'else'')+q['source']
  put(file,q['sha256']);put(W/before,q['derived'])
  verify(q['hashes'],D/'tools' if k=='Mezzanine' else D)
  assert q['packed']>=9 and q['faces']>900000 and file.stat().st_size==q['bytes']
  assert sorted(int(n)for n in q['cameras'])==unique(k)
  rays=0
  for name,v in q['cameras'].items():
   assert v['range_m'][0]>.06 and v['range_m']==sorted(v['range_m'])
   count=v.get('rays',v.get('traces'));assert count>=77
   rays+=count
  summary[k]=dict(source=before,file=q['file'],cameras=LENS[k],view_rays=rays,objects=q['objects'],faces=q['faces'],packed=q['packed'])
 a=data('Mezzanine');d=data('MezzanineLens')
 put(H/'MezzanineLens.json',a['lens'])
 assert a['diagram']==d['diagram']and a['plan']==d['plan']
 assert d['shape']['counts']==[9,12] and len(d['observed'])==21
 assert d['current']['check']['n']==6 and d['current']['check']['rms']<9<d['previous']['check']['rms']
 assert d['treads']['check']['n']==10 and d['treads']['check']['rms']<2.25
 g=a['ground'];assert not (g['fail']or g['missed']) and g['rays']>=439 and g['maximum_mm']<.4
 assert a['walk']>=280 and len(a['contacts'])==5
 for x in a['contacts']:assert max(abs(x[k])for k in ('foot_mm','seat_mm'))<1.1
 b=data('Windows')['checks'];assert b['chairs']==110 and b['support']['contacts']==440
 assert not b['cast']['overlap']and b['cast']['sole samples']>=70
 assert b['outside']['seated']>=28 and b['openings']['clear']==7
 c=data('Circle')['checks'];chairs=c['support']
 assert sum(chairs['seats'].values())==497 and chairs['measurements']==1539 and chairs['max_mm']<.01
 assert c['pivots']['poses']==120 and c['pivots']['pivots']==24 and not c['pivots']['intersections']
 assert c['rig']['maximum_delta']<.00005 and c['paths']['tested']>=978 and not c['paths']['missing']
 assert c['sound']['bounds_check']and c['sound']['cabinets']==23
 f=data('Panel');p=f['checks'];lift=f['fabrication']['lift'];screen=f['fabrication']['screen']
 assert p['support']['seats']==545 and p['support']['installed']==p['support']['number_plates']==48
 assert p['support']['surface_tests']>=700 and p['support']['min_to_edge_mm']>=40
 assert p['ceiling']['covered']==p['ceiling']['tests']>=174 and lift['travel']==1.196
 assert p['same_views']==[[3202,3302],[3209,3303]]
 assert all(0<screen[k]<=limit for k,limit in zip(['width_m','height_m'],screen['max_m']))
 return dict(rooms=summary,stair_rms=d['current']['check']['rms'],ground_mm=g['maximum_mm'],
     listeners=b['chairs'],concert=497,interview=545,lift_m=lift['travel'],alternative_rows=p['photograph'])
def takes():
 rows={}
 for j,study in REELS.items():
  q=data(f'Tracks/Roll{j}')
  verify(q['script'])
  assert q['roll']==j and q['study']==study and q['source']==data(study)['sha256']
  put(W/'Three Interiors'/q['file'],q['sha256'])
  assert q['rate']==24 and q['shutter']==.422 and q['dimensions']==[2048,858]
  assert q['frames']==len(q['gates'])==72 and q['pixel_error']<.02 and q['delta_m']<.0001
  assert q['clear_m']>.4 and .7<q['arc_m']<2
  for n,item in enumerate(q['gates'],1):assert item[0]==n and len(item[2])==9 and min(item[2])>.06
  rows[j]={k:q[k]for k in ('source','sha256','file','pixel_error','arc_m','clear_m','frames')}
 return rows
def surfaces():
 index=data('RoomModels')
 assert set(index)==set(HALLS)
 summary={}
 for k,m in index.items():
  f=W/'Rooms'/m['file'];q=jsonf(f.with_suffix('.json'));a=q['audit'];v=a['validation'];g=q['geometry']
  assert m['source']==q['source']==data(k)['sha256']and q['file']==m['file']
  put(f.with_suffix('.json'),m['metadata']);put(f,m['sha256'])
  assert a['sha256']==q['sha256']==m['sha256']and f.stat().st_size==a['bytes']
  assert not (v['errors']or v['warnings'])
  with f.open('rb')as stream:
   assert struct.unpack('<4sII',stream.read(12))==(b'glTF',2,f.stat().st_size)
   size,kind=struct.unpack('<I4s',stream.read(8));assert kind==b'JSON'
   scene=json.loads(stream.read(size));assert scene['asset']['version']=='2.0'
   assert not any('uri'in item for item in scene.get('buffers',[])+scene.get('images',[]))
   ext=scene['asset']['extras']
   assert ext['sourceSHA256']==q['source'] and ext['views']==g['views']and len(g['views'])==LENS[k]
   assert len(scene.get('images',[]))==a['images']
   assert ext['luminaires']and all(x['watt']>0 and len(x['p'])==3 for x in ext['luminaires'])
   assert sorted(int(n)for n in g['views'])==unique(k)
  assert a['placedTriangles']==g['expanded']>10000000
  if k=='Circle':assert a['tickets']==a['images']==1
  assert g['frame']==(36 if k in HALLS[:2]else 1)
  summary[k]=dict(file=f.name,triangles=g['expanded'],cameras=LENS[k],textures=a['images'],report=v,frame=g['frame'])
 return summary

def openrooms():
 web=data('RoomWeb'+('Quick'if options.quick else ''))
 verify(web['files'],R)
 assert len(web['profiles'])==(2 if options.quick else 6)
 assert all(s['err']==0 and s['scroll']==[0,0] and s['metrics']['drawn']>100 for v in web['profiles']for s in v['steps'])
 lead=web['profiles'][0]
 assert lead['wasd']>.003 and lead['rise']>.003
 assert all(item.get('stick')for item in web['profiles']if item['width']<700)
 assert {item['id']for item in lead['compare']}=={3001,3101,3207,3209,3303}
 stops=script(R/'index17.js')
 docs=data('RoomModels');assert list(stops)==HALLS
 assert len(web['targets'])==4
 routes=0;count=0;movement=0;pixels=0.;ready=[]
 for series in web['targets']:
  key=series['site'];f=data('Walk'+key);b=data('Mobile'+key);s=stops[key]
  assert docs[key]['sha256']==b['source']==f['source']
  put(R/f'banks/{key}.js',b['file']);put(R/f'banks/{key}Field.js',f['asset'])
  assert b['bytes']+f['size']==s['bytes'] and b['quantized_error_m']<.00225
  assert b['raw']['within']<=b['raw']['source'] and b['triangles']>=b['far']>200000
  assert len(s['trips'])==len(series['attempts'])==len(f['routes'])==4
  assert sorted(s['order'])==unique(key)
  for walk,sim in zip(f['routes'],series['attempts'],strict=True):
   assert sim['fall']==sim['detached']==sim['blocked']==0 and sim['maxError']<1e-5
   assert abs(walk['height_mm']-sim['diff']*1000)<.8
   assert walk['distance']>3 and sim['samples']>190
   routes+=1;count+=sim['samples'];movement+=walk['distance']
  for v in series['observations']:
   ready.append(int(v['n']));pixels=max(pixels,v['error'])
 assert pixels<.003 and routes==16 and count>=14200 and sorted(ready)==unique(None)
 return dict(routes=routes,distance_with_repeats=round(movement,4),observations=count,views=len(ready),residual_px=pixels,
        browser=web['browser'],tested=[s['width']for s in web['profiles']])
def pictures():
 root=D/'fronts';js=root/'details-index.js';cat=script(js);mode=cat['mode']
 assert mode==options.edition
 f='Details-'+mode
 l=data(f);b=data(f+'-Web')
 put(js,l['index']);verify(l['code'],root)
 put(root/'Details.html',b['sheet']);put(H/(f+'.json'),b['book']);put(D/'tools/check_details17.cjs',b['source'])
 assert len(b['checks'])==6 and cat['compares']==5
 ids=[];total=[]
 for item in cat['sets']:
  k=item['code'];base=data(k)
  assert base['sha256']==item['sha']and len(item['views'])==LENS[k]
  put(root/item['blend'],item['sha']);put(root/item['report'],item['reportSha'])
  for p in item['plates']:
   f=root/p['image']
   ids.append(p['id']);put(f,p['sha']);put(root/p['small'])
   with Image.open(f)as im:assert im.size==(p['w'],p['h']);im.verify()
   if mode=='draft':continue
   m=jsonf(f.with_suffix('.json'));state=m['state']
   assert state['metal']and state['depth']==p['depth']
   assert state.get('master',state.get('study'))==item['reportSha']
   assert state.get('camera',state.get('shot'))==p['id']
   if mode=='print':
    assert max(p['w'],p['h'])==3840 and p['depth']==16 and p['samples']>=24 and state['bounces']>=7
    total.append(p['id'])
 assert len(set(ids))==len(ids)==cat['total']
 if mode=='print':assert len(total)>=18
 if mode=='pilot':assert sorted(ids)==unique(None)
 for s in b['checks']:
  assert sorted(s['pictures'])==sorted(ids)and len(s['pairs'])==s['zoom']==5 and s['pan']<=5
  if mode=='print':assert s['pan']==5
 return dict(mode=mode,views=ids,prints=total,devices=len(b['checks']))
def cut(k,frames,shots,ch):
 a=data('Seven/'+k+'Cut')
 for f,v in a['generators'].items():put((D if f=='fastcurves.py'else D/'tools')/f,v)
 put(W/a['file'],a['sha256']);put(D/a['movie'],a['source'])
 assert a['frames']==frames and a['rate']==24 and a['pixels']==[2048,858]
 assert a['channels']==ch==len(a['audio'])+1
 assert len(a['cameras'])==shots and sum(v['frames']for v in a['cameras'])==frames
 assert len(a['probes'])>=4
 e=max(v['max_px']for v in a['cameras']);assert e<.14
 diff=max(v['rmse']for v in a['probes']);assert diff<3.5
 return dict(file=a['file'],frames=frames,shots=shots,channels=ch,rmse=diff,ray_error=e)
def street():
 a=data('C8/Gordon');put(D/'proofs/Halls/C8/Gordon Street.mp4',a['sha256'])
 put(V/'street17.py',a['script']);put(D/'score/Counterfoil.wav',a['music'])
 assert a['SSIM_min']>.98 and a['frames']==216 and a['samples']==432000
 assert len(set(x for k in a['rolls']for x in k['negatives']))==216
 assert a['dB_min']>40 and -21<=a['loudness']['lufs']<=-15 and a['loudness']['peak']<=-1
 return dict(edit=cut('Street',216,3,2),quality=a['SSIM'],low=a['SSIM_min'],audio=a['loudness'])

def evening():
 program=script(S/'edition/programme.js');stage=program['stage']
 assert stage==options.stage and program['fps']==24
 checks=data('Evening/'+stage);doc=data('Evening/'+stage+('Quick' if options.quick else 'Web'))
 verify(doc['files'],S)
 assert len(doc['screens'])==(2 if options.quick else 7)
 assert all(not m['extra']and not m['over']for m in doc['screens'])
 rolls=set();movies={}
 for film in program['records']:
  k=film['key'];q=doc['films'][k]
  assert len(film['links'])==len(q['links'])
  cnt=0
  for name,val in film['links'].items():
   f=S/val;put(f,film['sources'][name][1])
   if f.suffix=='.zip':
    with zipfile.ZipFile(f)as z:
     assert z.testzip()is None and len(z.namelist())>=4
     for p in z.namelist():assert not Path(p).is_absolute()and'..'not in Path(p).parts
  for j,shot in enumerate(film['shots'],1):
   assert shot['a']==cnt and shot['index']==j
   cnt+=shot['n']
   if shot['engine']=='Cycles':
    assert shot['n']==72 and shot['folder']
    rolls.add((S/shot['folder']).resolve())
   else:assert shot['engine']=='Metal'and not shot['plate']
   if shot['room']:assert shot['room']in unique(None)
   if shot['plate']=='new':assert k in ('doors','seven')and shot['cam']in REELS
  assert cnt==film['frames']
  if not options.quick:
   assert q['cuts']==[s['a']for s in film['shots']]
   assert [v[0]for v in q['raw']]==[s['index']for s in film['shots']if s.get('folder')]
  movies[k]=dict(shots=len(film['shots']),frames=cnt)
 assert len(rolls)*72==checks['plates']
 for f,ref in checks['files'].items():
  p=(D/f).resolve()
  if p not in rolls:put(p,ref);continue
  strip=[]
  for j in range(1,73):
   a=p/f'F{j:03d}.png';r=jsonf(a.with_suffix('.json'))
   strip.append(put(a,r['sha256']))
   assert r['state']['frame']==j and r['state']['dimensions']==[2048,858]and r['state']['depth']==16
  assert len(set(strip))==72 and hashlib.sha256(''.join(strip).encode()).hexdigest()==ref
 assert sum(m['frames']for m in movies.values())==checks['frames']
 assert sum(m['shots']for m in movies.values())==checks['shots']
 return dict(stage=stage,programme=movies,screens=len(doc['screens']),exposures=checks['plates'])

def handkit(folder,name,key,tags,amount):
 f=folder/name;put(f,key['sha256'])
 assert f.stat().st_size==key['bytes']
 items=key[tags];assert len(items)>=amount
 with zipfile.ZipFile(f)as z:
  assert sorted(z.namelist())==sorted(items)and z.testzip()is None
  for filename,digest in items.items():
   assert Path(filename).name==filename and filename not in ('..','.')
   p=(D/'score' if filename.startswith(('Counterfoil.','Evening Bell.'))else folder)/filename
   put(p,digest)
   with z.open(filename)as stream:assert hashlib.file_digest(stream,'sha256').hexdigest()==digest
 return len(items)
def doors():
 q=data('Tracks/DoorsOpen');a=data('Tracks/Comparison');label=data('Tracks/Press')
 proof=put(T/'DoorsOpen.json')
 assert proof==a['export']==label['export']
 put(V/'interiors17.py',q['script']);put(V/'c8contact16.py',a['comparison'])
 put(V/'press17.py',label['program']);put(V/'c8press16.py',label['graphics'])
 assert q['frames']==576 and len(q['takes'])==8
 for scriptname,digest in q['components'].items():put((V if scriptname=='c8film16'else D/'tools')/(scriptname+'.py'),digest)
 new=[];frames=set()
 for e in q['takes']:
  j=e['shot'];assert e['frames']==72
  if j not in REELS:continue
  new.append(j);r=T/('print-%d.json'%j);put(r,e['exposures'])
  spec=jsonf(r);record=e['definition']
  assert spec['common']==record and record['backend']=='METAL' and record['engine']=='CYCLES'
  assert record['dimensions']==[2048,858] and record['depth']==16 and record['spp']>=12
  assert record['camera']==put(T/f'Roll{j}.json')==e['source']
  assert len(spec['images'])==72 and abs(e['route']-data('Tracks/Roll%d'%j)['arc_m'])<.0002
  assert hashlib.sha256(bytes.fromhex(''.join(spec['images']))).hexdigest()==e['images']
  for n,digest in enumerate(spec['images'],1):
   assert digest not in frames
   frames.add(digest)
   p=M/'Interiors'/'print'/f'{j:02d}'/f'F{n:03d}.png'
   put(p,digest);assert jsonf(p.with_suffix('.json'))['sha256']==digest
 assert new==list(REELS)and len(frames)==216
 dest=S/'Interiors';quality=[]
 for v,b,f,size in zip(q['movies'],a['data'],[V/'Doors Open.mp4',dest/'一张票 · 门里.mp4'],[(2048,858),(1920,804)],strict=True):
  assert (v['width'],v['height'])==size and v['frames']==576 and b['width']==size[0]
  assert 1152000<=v['stereo_samples']<1153024 and len(v['chapters'])==8
  assert v['correlation']>.987 and -18<v['audio']['lufs']<-15 and v['audio']['peak']<-1
  assert all(t['minimum']>0 for t in v['probes'])and len(v['probes'])==8
  put(f,v['sha256']);assert v['sha256']==b['film']and v['bytes']==f.stat().st_size
  c=b['summary'];assert c['n']==576 and c['median']>.978 and c['low']>.956 and c['minimum_db']>34.
  for i in REELS:assert b['shots'][i-1]['n']==72
  z=b['details'];put(D/'proofs/Halls/Interiors'/z['file'],z['sha256'])
  assert len(z['crops'])==3
  quality.append(dict(mean=c['mean'],low=c['low'],db=c['db'],audio=v['audio']))
 kit=handkit(dest,'Doors Open.zip',label,'files',9)
 return dict(shots=new,exposures=len(frames),release=kit,checks=quality,edit=cut('Doors',576,8,2))
def feature():
 q=data('Seven/Picture');press=data('Seven/Posters');sound=data('Seven/Sound')
 put(Y/'Picture.json',press['source']);put(Y/'Grade.json',q['code']['grade'])
 put(V/'seven17.py',q['code']['program']);put(V/'seven_press17.py',press['script'])
 put(V/'c8press16.py',press['fonts']);put(M/'Seven/With rooms.wav',sound['pcm'])
 put(D/'score/Evening Bell.wav',sound['source']['audio'])
 assert q['rate']==24 and q['shots']==66 and q['frames']==3456 and q['sizes']==[[2048,858],[1920,804]]
 source=data('Tracks/DoorsOpen')
 assert all(value==source[key]for key,value in q['takes'].items())
 dest=S/'Half Past Seven';result=[];identical=None
 for index,(v,f,size)in enumerate(zip(q['print'],[V/'Half Past Seven.mp4',dest/'七点半.mp4'],q['sizes'],strict=True)):
  assert v['chapters']==len(v['correlation'])==6 and min(v['correlation'])>.986
  assert 6912000<=v['samples']<6913024 and v['frames']==3456 and v['dimensions']==size and v['idr']>=66
  assert -19<v['level']['lufs']<-14.7 and v['level']['peak']<-1.095
  assert v['file']==f.relative_to(D).as_posix()
  put(f,v['sha256']);assert v['bytes']==f.stat().st_size
  cuts=v['checks'];assert cuts==[r for a in q['rolls']for r in a['print'][index]['checks']]
  assert len(cuts)==66 and sum(t['frames']for t in cuts)==3456
  indices=[(t['shot'],t['frames'])for t in cuts]
  assert len(set(j for j,n in indices))==66
  if identical is not None:assert indices==identical
  else:identical=indices
  assert {j:n for j,n in indices if j<9}=={k:72 for k in range(1,9)}
  assert all(t['jump']<23.5 and t['delta']<39 and t['window']>.001 for t in cuts)
  result.append(dict(level=v['level'],correlation=min(v['correlation']),min_move=min(t['window']for t in cuts)))
 gate=q['wide'];v=gate['print'];path=V/'Half Past Seven Wide.mp4'
 assert gate['native_frames']==2880 and gate['interior_frames']==576 and gate['native_size']==[3840,1608]
 assert gate['interior_input']==[2048,858] and gate['interpolation'].startswith('Lanczos')
 assert v['dimensions']==gate['native_size'] and v['frames']==3456 and v['idr']>=66
 assert v['chapters']==len(v['correlation'])==6 and min(v['correlation'])>.986
 assert -19<v['level']['lufs']<-14.7 and v['level']['peak']<-1.095
 put(path,v['sha256'])
 assert v['file']==path.relative_to(D).as_posix() and path.stat().st_size==v['bytes']
 assert v['checks']==[r for a in q['rolls']for r in a['print'][2]['checks']]
 assert [(t['shot'],t['frames'])for t in v['checks']]==identical
 assert all(t['jump']<23.5 and t['delta']<39 and t['window']>.001 for t in v['checks'])
 result.append(dict(level=v['level'],correlation=min(v['correlation']),min_move=min(t['window']for t in v['checks'])))
 pack=handkit(dest,'七点半.zip',press,'items',12)
 return dict(shots=66,cycles=576,metal=2880,release=pack,checks=result,edit=cut('Feature',3456,66,3))

def motion():
 d=D/'tests/Rooms17/Shutters'
 q=jsonf(d/'Metrics.json');put(R/'echo.js',q['program'])
 put(R/'steady.py',q['script']);put(D/'tools/kinetic17.cjs',q['test'])
 assert list(q['cameras'].keys())==['3001','3101','3202','3209','3305']
 assert len(q['captures'])==5*3*9
 verify(q['captures'],d)
 for code,r in q['cameras'].items():
  assert r['frames']==8 and r['size'][0]==536
  a,b=[r['summary'][k]for k in ('plain','timed')]
  assert b['motion']<a['motion'] and b['edge_error']<a['edge_error'] and b['ssim']>a['ssim']
  assert .89<=b['edge_energy']<=1.09
  for n in ['plain','timed','still']:
   v=jsonf(d/(code+'-'+n+'.json'));assert len(v)==8 and all(not e['error']and e['count']>0 for e in v)
   if n=='timed':assert all(bool(t['reuse'])==(i>0) for i,t in enumerate(v))
 assert q['summary']['motion']['delta_percent']<0
 return dict(scenes=list(q['cameras']),comparisons=35,results=q['summary'])

def chairfit():
 p=D/'tests/HouseReview17'
 for k in ('parallax17.py','sight17.py','forumfit17.py','README.md','Flown.json'):put(p/k)
 report=jsonf(p/'Parallax.json')
 assert 'not_issued'in report and len(report['D_midpoints_px'])==4
 base=report['fits']['published']
 assert base['D_footprint']['tested']+base['E_footprint']['tested']==300
 for key in ('D_footprint','E_footprint'):
  assert base[key]['outside']==0 and base[key]['margin_mm']>0.
 for k in ('unconstrained_E','both_moved'):
  match=report['fits'][k]
  assert match['D_footprint']['outside']+match['E_footprint']['outside']>0
  assert match['reprojection_px']['D']<base['reprojection_px']['D']
 return dict(projection=base['reprojection_px'],outside=0,count=300)
def portable():
 mode=options.edition
 folder=D/'Explore/Open House' if mode=='print'else D/'tmp/Rooms17'/('Pocket'+mode.capitalize())
 q=data('Carry-'+mode);put(D/'tools/carry17.py',q['program']);verify(q['sources'])
 assert q['mode']==mode and len(q['plates'])>=16 and len(set(q['plates']))==len(q['plates'])
 assert {3001,3101,3209,3303}<=set(q['plates']) and set(q['plates'])<=set(unique(None))
 assert len(q['files'])>24 and q['bytes']==sum(n['bytes']for n in q['files'].values())
 actual={p.relative_to(folder).as_posix()for p in folder.rglob('*') if p.is_file()and p.name!='.DS_Store'}
 assert set(q['files'])==actual
 for name,stamp in q['files'].items():
  f=folder/name
  assert f.stat().st_size==stamp['bytes']and not f.is_symlink()
  put(f,stamp['sha256'])
 passage=data('Passage17')['tests']
 assert set(passage)==set(HALLS[:3])
 assert all(p['walks']==p['eligible']==p['stops'] for p in passage.values())
 routes=[m for p in passage.values()for m in p['routes']]
 a,b,c=(sum(m[k]for m in routes)for k in ('local','matched','showCamera'))
 assert len(routes)==12 and a==5728 and b+c==a and b>=5458
 assert all(m['matched']+m['showCamera']==m['local']for m in routes)
 assert all(m['showCamera']==0 for k in HALLS[:2] for m in passage[k]['routes'])
 out=dict(files=len(actual),bytes=q['bytes'],near=a,walk=b,observations=c,reverse=sum(p['walks']for p in passage.values()),plates=q['plates'])
 if mode=='print':
  f=S/'Open House.zip';z=data('OpenHouseZip')
  assert z['manifest']==put(H/'Carry-print.json')and z['bytes']==f.stat().st_size and z['count']==len(actual)
  put(f,z['sha256'])
  with zipfile.ZipFile(f)as archive:
   assert sorted(archive.namelist())==['Open House/'+k for k in sorted(actual)]
   for k in actual:
    with archive.open('Open House/'+k)as e:assert hashlib.file_digest(e,'sha256').hexdigest()==q['files'][k]['sha256']
  out['zip']=z['bytes']
 return out
def windowproof(app=False):
 mode=options.edition
 tag='Mac-3.9' if app else 'Safari-'+mode
 q=data(tag);engine=data('AppEngine' if app else 'ProbeEngine')
 base=D/'tests/Rooms17'/tag
 assert q['probe']==(not app)and q['bundle']==put(H/f'Carry-{mode}.json')
 put(D/'tools/roomdesk17.py',engine['script']);verify(engine['source'])
 if app:
  assert mode=='print'
  root=D/'Explore/UCL London.app/Contents'
  exe=root/'MacOS/London'
  for k,stamp in data('Carry-print')['files'].items():put(root/'Resources/OpenHouse'/k,stamp['sha256'])
  put(D/'viewer/build/LondonStudio',engine['sha256'])
 else:
  exe=D/'tmp/Rooms17/WindowTest'
  assert q['executable']==engine['sha256']
 put(exe,q['executable'])
 assert q['record']==put(base/'native.json') and q['observations']==jsonf(base/'native.json')
 obs=q['observations']
 assert len(obs)==6 and obs[0]['type']=='walk' and (obs[-2]['id'],obs[-1]['id'])==(3209,3303)
 assert all(not m['g']and not m['more']and m['drawn']>=30000 for m in obs)
 assert len(q['stats'])==5 and q['variants']>6.
 for k,s in q['stats'].items():
  put(base/k,s['sha256']);assert s['sd']>6.7 and 5.<s['mean']<248.
 return dict(app=app,views=len(obs),frames=len(q['stats']),change=q['variants'],sha256=q['executable'])
def desktop():return windowproof(True)
def counterfoil():
 q=data('TwoScreens');z=data('SplitTicket');folder=S/'Counterfoil';rolls=q['rolls']
 assert put(H/'TwoScreens.json')==z['ledger']
 put(D/'tests/Counterfoil/Conform.jpg',z['proof'])
 assert len(rolls)==8 and q['source']==put(T/'DoorsOpen.json')
 put(D/'score/Counterfoil.wav',q['music']);put(V/'counterfoil17.py',q['script'])
 put(H/'TwinLenses.json',q['lenses']);upper=data('TwinLenses')['renders']
 assert len(upper)==3
 reels=data('Tracks/DoorsOpen')['takes']
 spec=q['print'];f=D/q['file']
 assert f==folder/'票根.mp4'and f.stat().st_size==spec['bytes']
 put(f,spec['sha256'])
 assert spec['chapters']==8 and spec['frames']==576 and 1152000<=spec['samples']<1153024
 assert spec['correlation']>.986 and spec['sound']['peak']<-1 and -18.1<spec['sound']['lufs']<-14.9
 assert len(spec['shots'])==8
 assert sorted(str(t['source']['upper'])for t in rolls if str(t['source']['upper'])in upper)==sorted(upper)
 for j,shot in enumerate(rolls):
  src=shot['source'];crop=shot['crop'];part=shot['movie']
  assert src['j']==j+1 and src['script']==q['script'] and src['plates']==reels[j]
  put(D/crop['file'],src['from_film']);put(M/'TwoScreens'/f'Band{j+1}.png',crop['paper'])
  assert part['shots']==[spec['shots'][j]] and part['frames']==72
  assert part['shots'][0]['paper']<1.3
  for key,bounds in [('top',('gate',996)),('bottom',('frame',692))]:
   panel=part['shots'][0][key]
   assert .001<panel['min_move']<=panel['most_move']<31 and panel['jump']<14
   x,y,w,h=crop[bounds[0]]
   assert min(x,y)>=0 and w>=1080 and h>=bounds[1]and abs(w/h-1080/bounds[1])<.002
   if key=='bottom':assert x+w<=2048 and y+h<=858
 n=handkit(folder,'Counterfoil.zip',z,'items',6)
 for name,height in [('票根封面',1440),('票根竖屏',1920)]:
  with Image.open(folder/(name+'.jpg'))as im:assert im.size==(1080,height)
 return dict(width=1080,height=1920,frames=576,shots=8,new=3,files=n,sound=spec['sound'],correlation=spec['correlation'])

def projection():
 # A fresh machine on another platform can check these archival test
 # results without an Apple device. The actual decode uses AVFoundation.
 engine=data('AV/Screen')
 put(D/'tools/projector17.mm',engine['source']);put(D/'tools/projection17.py',engine['tool'])
 assert len(engine['engine'])==64
 card={
 'pilot':(16,2048,858,'Test.mov'),'street':(216,2048,858,'Gordon Street.mp4'),
 'oak':(72,1080,1920,'Woodwind.mp4'),'curtain':(1152,1920,804,'Before the Curtain.mp4'),
 'tall':(2304,1080,1920,'UCL Between Lectures Tall.mp4'),'album':(6912,1920,1080,'UCL Between Lectures.mp4')}
 if options.stage in ('ticket','doors','premiere'):
  card.update(ticket=(576,2048,858,'C8.mp4'),seat=(576,1920,804,'一张票.mp4'))
 if options.stage in ('doors','premiere'):
  card.update(doors=(576,2048,858,'Doors Open.mp4'),release=(576,1920,804,'一张票 · 门里.mp4'),
              ten=(576,2048,858,'Doors Open Main 10.mov'))
 if options.stage=='premiere':
  card.update(wide=(3456,3840,1608,'Half Past Seven Wide.mp4'),duet=(576,1080,1920,'票根.mp4'),seven=(3456,2048,858,'Half Past Seven.mp4'),public=(3456,1920,804,'七点半.mp4'))
 summary={}
 for item,(count,width,height,name)in card.items():
  row=data('AV/'+item);report=row['decode'];path=D/row['item']
  put(path,row['sha256'])
  assert row['engine']==engine and row['bytes']==path.stat().st_size and path.name==name
  assert report['playable'] and report['name']==name
  video=report['video'];audio=report['audio']
  assert video['size']==[width,height]and video['fps']==24 and video['frames']==count
  assert sum(video['low_bits'])==count*54*128 and video['max_change']>.004
  assert abs(count*2000-audio['stereo_samples'])<=2048 and abs(audio['offset'])<=2048 and audio['peak']>1000
  if item in ('pilot','ten'):
   record=jsonf(D/'tests/Counterfoil/AV/Run.json'if item=='pilot'else T/'Screening.json')
   assert video['pixel_format']=='x420'and min(video['low_bits'])>count*8
   assert audio['offset']==0 and audio['stereo_samples']==count*2000
   assert audio['sha256']==record['film']['sound']
  else:assert video['pixel_format']=='420v'
  summary[item]=dict(frames=count,samples=audio['stereo_samples'],size=video['size'],pixel_format=video['pixel_format'])
 return dict(player='AVFoundation',tests=summary,frames=sum(v['frames']for v in summary.values()))

def lights():
 base=D/'tests/Rooms17'
 put(R/'direct.py');put(R/'exposure_checks.py')
 compiled=put(R/'lantern.cpp');gen=put(D/'tools/mirrors17.cjs')
 check=put(R/'geometry_checks.py');walk=put(D/'tools/workload17.cjs')
 book=put(R/'index17.js');travel=put(R/'travel.js');screen=put(R/'echo.js')
 gl=put(D/'tools/lightproof17.cjs')
 moments=jsonf(base/'Lantern.json');ray=jsonf(base/'Reproject.json')
 put(base/'Lantern.json',ray['input'])
 assert ray['algorithm']==check and ray['layers']==32
 total=len(HALLS);views=0;checked=invalid=0;ms={}
 for i,k in enumerate(HALLS):
  d=data('Mobile'+k)
  m=moments[k];v=ray['views'][k]
  assert m['source']==d['source'] and m['script']==compiled and m['geometry']>5000000 and len(m['maps'])==8
  assert len({z['lamp']for z in m['maps']})==8 and min(z['coverage']for z in m['maps'])>.15
  assert len(v['tests'])==56 and v['source']==m['file']
  r=v['result'];checked+=r['considered'];invalid+=r['in_front']
  assert sum(a[2]for a in v['tests'])==r['considered']==r['same']+r['occluded']+r['in_front']
  assert r['bad_ratio']<.025 and r['median_mm']<2.2
  sense=jsonf(base/'Mirrors'/(k+'.json'))
  assert sense['key']==k and sense['script']==gen and sense['mode']==i and sense['renderer']==screen
  assert sense['room']==d['file'] and sense['source']==d['source'] and sense['direct']==m['file']
  assert sense['maps']==18 and sense['size']==256
  for suffix,hashed in [('',d['file']),('Direct',m['file']),('Field',sense['field']),('Silver',sense['sha256'])]:
   put(R/'banks'/(k+suffix+'.js'),hashed)
  work=jsonf(base/('Submitted-'+k+'.json'))
  assert work['file']==d['file'] and work['source']==d['source'] and work['script']==walk
  assert work['optics']==travel and work['program']==screen
  assert len(work['readings'])==LENS[k]
  for n,x in work['readings'].items():
   assert len(x)==4 and x[0]['triangles']>=x[1]['triangles']>12000 and x[2]['triangles']>=x[1]['triangles']
   if int(n)==3005:assert x[1]['triangles']<x[2]['triangles']
  photo=jsonf(base/'HouseKey'/(k+'.json'));a=photo['asset']
  assert a['script']==gl and a['renderer']==screen and a['cam']==travel and a['index']==book
  assert a['geometry']==d['file'] and a['indirect']==sense['field']
  assert a['direct']==m['file'] and a['reflections']==sense['sha256']
  assert photo['scene']==d['source']
  for n,t in photo['image'].items():
   assert t['mode']==i
   put(base/'HouseKey'/(n+'.png'),t['png']);views+=1
  ms[k]=dict(layers=len(m['maps']),median_mm=r['median_mm'],ratio=r['bad_ratio'])
 assert views==31 and total==4
 audit=jsonf(base/'HouseKey'/('Exposure-'+options.edition+'.json'))
 put(R/'match.py',audit['measurements']);put(R/'exposure_checks.py',audit['script'])
 assert audit['program']==screen
 before=jsonf(base/'Final/Preserved.json');assert audit['earlier']==before['before']
 for n,v in audit['views'].items():
  put(base/'Final'/(n+'.png'),v['files'][0])
  put(base/'HouseKey'/(n+'.png'),v['files'][1])
 return dict(models=total,maps=32,reflections=72,views=views,reprojections=checked,exceptions=invalid,
     regions=ms,exposure=audit['observed'])
def contact():
 import io
 from PIL import Image
 report={}
 for label in (['C8','Doors']if options.stage in ('doors','premiere')else ['C8']):
  g=data('Tracks/Grain-'+label)
  put(V/'contacts17.py',g['script']);put(V/'c8press16.py',g['fonts'])
  q=g['enlargements'];f=D/q['path'];put(f,q['sha256'])
  assert len(q['frames'])==4
  with Image.open(f)as proof:
   assert proof.size==(1600,2000)
   for i,v in enumerate(q['frames']):
    frame=D/v['raw'];put(frame,v['sha256']);x,y,w,h=v['rectangle']
    j=282+391*i
    with Image.open(frame)as im:
     assert im.size==(2048,858)and v['frame']==36 and v['shot']==[2,4,7,8][i]
     a=im.convert('RGB').crop((x,y,x+w,y+h)).tobytes()
    assert a==proof.crop((766,j,766+w,j+h)).tobytes()
    assert hashlib.sha256(a).hexdigest()==v['display']
  if label=='Doors':
   item=g['compare'];put(D/item['path'],item['sha256'])
   assert len(item['rows'])==3
   for r in item['rows']:
    j=r['reel'];assert j in (2,4,7)
    for kind in ('pilot','print'):put(M/f'Interiors/{kind}/{j:02d}/F036.png',r[kind])
  report[label]=q['path']
 return report
def enlargement():
 q=data('Tracks/Enlargement')
 put(V/'enlargement17.py',q['script']);put(V/'contacts17.py',q['typesetter'])
 out=D/'proofs/Halls/Interiors/At the Gate'
 assert not q['trial']and len(q['results'])==3
 roll={};n=0
 for j,a in zip((2,4,7),q['results'],strict=True):
  assert a['frame']==36 and a['shot']==j
  put(out/a['info'],a['card'])
  idx=T/f'Roll{j}.json'
  assert jsonf(idx)['sha256']==a['scene']
  for mode,size,v,p in zip(['print','screen'],[[2048,858],[3840,1608]],a['records'],a['sources'],strict=True):
   p=D/p;assert p==M/f'Interiors/{mode}/{j:02d}/F036.png'
   assert jsonf(p.with_suffix('.json'))==v
   s=v['state']
   assert s['dimensions']==size and s['frame']==36 and s['mode']==mode and s['shot']==j
   assert s['volume']==a['scene'] and s['depth']==16 and s['spp']==16 and s['bounce']==6
   put(p,v['sha256']);put(D/'tools/live17.py',s['code']);put(idx,s['camera'])
  u,v=a['records'];k,z=u['state'],v['state']
  assert set(k)==set(z)and all(k[f]==z[f]for f in k if f not in ('mode','width','dimensions'))
  assert abs(u['mean']-v['mean'])<1.6
  native=out/a['native'];put(native,v['sha256'])
  assert jsonf(native.with_suffix('.json'))==v
  x,y,w,h=a['region'];assert 0<=x<=3840-w and 0<=y<=1608-h
  assert (w,h)==(715,373)
  with Image.open(native)as big,Image.open(out/a['info'])as card:
   assert card.size==(1600,1600)and big.size==(3840,1608)
   raw=big.convert('RGB').crop((x,y,x+w,y+h)).tobytes()
   assert hashlib.sha256(raw).hexdigest()==a['native_crop']
   assert raw==card.crop((821,1020,821+w,1020+h)).tobytes()
  n+=w*h;roll[j]=[u['seconds'],v['seconds']]
 assert n==q['pixel_check']==800085
 return dict(pixels=n,render_seconds=roll)

def chapters():
 # Match the independent chapter proofs to the unrecompressed video
 # signal of the long print, including cut and caption frames.
 plan=jsonf(U/'Cut.json')
 index=M/'OpenHouse'
 meter=index/'Input1920.u8';screen=U/'Movie1920.json'
 check_all=screen.exists() and meter.exists()
 if check_all:put(meter,jsonf(screen)['report']['comparison']['table'])
 samples=576*128*72
 data={}
 for part,take in ((5,4),(9,2),(12,7)):
  name='Chapter %02d'%part
  journal=U/(name+'.json')
  if not journal.is_file() and options.quick:continue
  rec=jsonf(journal)
  dep=rec['inputs'];row=rec['report']
  put(V/'chapter17.py',dep['proof']);put(U/'Cut.json',dep['film'])
  put(index/'Locations.ass',dep['labels']);put(T/('Tall-%d.json'%take),dep['raw'])
  assert dep['music']==plan['sources']['music'] and dep['original']==plan['sources']['original']
  put(D/rec['excerpt'],row['sha256'])
  ref=index/(name+'.u8')
  put(ref,row['measured'])
  assert row['frames']==row['unique']==576 and ref.stat().st_size==samples
  assert len(row['channels'])==2 and min(row['channels'])>.97
  assert [q['shot'] for q in row['shots']]==[q['shot'] for q in plan['shots'] if q['part']==part]
  assert all(v['min_delta']>0 and v['rmse']<7.35 for v in row['shots'])
  if check_all:
   with meter.open('rb')as f:
    f.seek(samples*(part-1))
    assert f.read(samples)==ref.read_bytes()
  data[part]=row['sha256']
 assert data
 return dict(parts=data,checked_against_master=check_all)

def opengate():
 cut=jsonf(U/'Cut.json')
 assert cut['frames']==6912 and cut['seconds']==288 and cut['rate']==24
 assert cut['inputs']=={'Print':6372,'Metal':324,'Cycles':216}
 put(V/'campus17.py',cut['code'])
 for ref,name in {'camera':H/'LectureCameras15.json','print':H/'film_lectures.json',
                  'base':V/'inserts17.py','capture':D/'tools/tallgate17.py'}.items():put(name,cut['sources'][ref])
 original=data('film_lectures')
 assert original['sha256']==cut['sources']['original']and original['cards']==44
 assert original['mix']['pcm']==cut['sources']['music']
 assert [x['name']for x in original['chapters']]==cut['names']
 assert [q['start'] for q in cut['shots']]+[6912]==[0]+[q['stop']for q in cut['shots']]
 assert len(set(q['shot'] for q in cut['shots']))==len(cut['shots'])==87
 assert len(cut['labels'])==55
 assert all(q['n']==q['stop']-q['start']and q['n']%18==0 and (q['part']-1)*576<=q['start']<q['stop']<=q['part']*576 for q in cut['shots'])
 for src,n in cut['inputs'].items():assert sum(q['n']for q in cut['shots'] if q['stock']==src)==n
 inserts=read(V/'inserts17.py')
 assert 'dispatch.encode' in inserts and '3840x2160'in inserts
 photos=jsonf(U/'Pictures.json')
 assert {tuple(r['dimensions'])for r in photos.values()}=={(1800,2400),(3200,1800)}
 for p,item in photos.items():
  dst=S/'Open Edit'/p;put(dst,item['sha256'])
  with Image.open(dst)as im:assert list(im.size)==item['dimensions']
  for shot in item['images']:put(D/shot['path'],shot['sha256'])
 guide=jsonf(U/'Guide.json');assert guide['cut']==put(U/'Cut.json')
 verify(guide['files'],S/'Open Edit')
 for f in guide['files']:
  if f.endswith('.srt'):assert read(S/'Open Edit'/f).count(' --> ')==55
  if f.endswith('.csv'):assert len(read(S/'Open Edit'/f).splitlines())==88
 timings={q['shot']:q['start']/24 for q in cut['labels']}
 assert all(timings[k]==f for k,f in ((8017,96),(2,198),(7,264),(6127,283.5),(6052,101.25)))
 contact=jsonf(U/'Contact.json');assert len(contact)==9
 for j,item in contact.items():
  put(D/item['file'],item['sha256'])
  q=next(r for r in cut['shots'] if r['shot']==int(j))
  assert q['start']<=item['tick']<q['stop'] and item['tick']-q['start']==item['source']
  with Image.open(D/item['file'])as im:assert im.size==(1920,1080)
 tests=jsonf(U/'Pickups.json');taken=jsonf(U/'Overscan.json')
 assert len(tests)==len(taken)==6 and sum(k['print']['frames']for k in taken.values())==324
 for j,r in taken.items():
  expect=tests[j];assert expect==r['info']
  assert expect['geometry']==[3840,2160] and expect['rate']==24 and expect['commands']['taps']==8
  assert r['print']['frames']==expect['commands']['last']-expect['commands']['first']+1
  assert 0<r['print']['min']<=r['print']['max']<22
  if not options.quick:put(M/'OpenHouse/Camera'/(j+'.mp4'),r['print']['hash'])
 for j in REELS:
  for n in (36,37):
   rel=f'{j:02d}/F{n:03d}.png'
   p=M/'Interiors/print'/rel
   doc=jsonf(p.with_suffix('.json'));g=doc['open_gate'];ex=g['capture']
   state=ex['state']
   assert g['scope_lines']==[147,1005]and g['projection_error_px']<.0025
   assert state['dimensions']==[2048,1152]and state['depth']==16 and state['spp']==16
   assert state['tallgate']==cut['sources']['capture'] and ex['seconds']==doc['seconds']
   put(p,doc['sha256']);put(M/'Interiors/perforations'/rel,g['edges'])
   test=g['test']
   put(D/'tests/Counterfoil/ScopeDirect'/rel,test['direct'])
   assert test['mean']<9 and test['rmse']<20
 return dict(chapters=12,shots=87,locations=55,inputs=cut['inputs'],comparison=6)
def openhouse():
 from zipfile import ZipFile
 result=opengate()
 for k in ('campus17.py','open_house17.py','inserts17.py'):put(V/k)
 put(D/'tools/projecthouse17.py')
 gates=set();cost=0.;error=0.
 for j in REELS:
  ledger=jsonf(T/f'Tall-{j}.json')
  assert ledger['active']==[147,1005]and ledger['format']=='RGB48BE'
  assert ledger['code']==put(D/'tools/tallgate17.py')
  assert [f['frame']for f in ledger['frames']]==list(range(1,73))
  assert len(ledger['comparisons'])==2
  for n,row in enumerate(ledger['frames'],1):
   gates.add(row['full']);cost+=row['seconds'];error=max(error,row['px'])
   assert len(row['full'])==64 and row['px']<.0025
   rel=f'{j:02d}/F{n:03d}.png'
   f=M/'Interiors/print'/rel;ref=f.with_suffix('.json')
   put(ref,row['parent']);doc=jsonf(ref)
   assert doc['open_gate']['uncompressed_rgb48be']==row['full']
   assert doc['open_gate']['capture']['state']['dimensions']==[2048,1152]
   assert doc['sha256']==row['scope']and doc['open_gate']['edges']==row['edges']
   if not options.quick:put(f,row['scope']);put(M/'Interiors/perforations'/rel,row['edges'])
 assert len(gates)==216
 kit=jsonf(U/'Pack.json')
 for k,g in {'movie':'Movie1920','guide':'Guide','posters':'Pictures'}.items():put(U/(g+'.json'),kit[k])
 wd=S/'Open Edit';verify(kit['members'],wd);put(wd/'Open House.zip',kit['sha256'])
 with ZipFile(wd/'Open House.zip')as z:
  assert len(kit['members'])==11 and set(kit['members'])==set(z.namelist())
  if not options.quick:
   for n,sig in kit['members'].items():
    with z.open(n)as src:assert hashlib.file_digest(src,'sha256').hexdigest()==sig
 formats=[]
 for w in ((1920,3840)if options.uhd else(1920,)):
  s=jsonf(U/f'Movie{w}.json');r=s['report'];src=s['sources']
  assert src['cut']==put(U/'Cut.json')and src['camera']==put(U/'Overscan.json')
  assert src['takes']=={str(j):put(T/f'Tall-{j}.json')for j in REELS}
  assert s['coverage']==result['inputs']and r['frames']==r['unique_luma']==6912
  assert len(r['chapters'])==12 and r['faststart']and s['captioned']and s['mixed']==(w==3840)
  put(D/s['file'],r['sha256'])
  assert r['width']==w and r['height']==w*9//16 and r['sound']['master_samples']==13824000
  assert r['sound']['correlation']>.986 and -18.1<r['sound']['levels']['lufs']<-14.8
  a=r['comparison'];assert a['per_frame']and a['observations']==6912*128*72 and a['luma_rmse']<5.8
  assert len(a['shots'])==87 and all(q['count']==q['unique']and q['absolute_delta'][0]>0 for q in a['shots'])
  if not options.quick:put(M/'OpenHouse'/f'Input{w}.u8',a['table'])
  av=jsonf(H/'AV'/f'open{w}.json')
  assert av['sha256']==r['sha256']and av['item']==s['file'] and av['decode']['playable']
  assert av['decode']['video']['frames']==6912
  assert abs(av['decode']['audio']['stereo_samples']-13824000)<=2048
  formats.append(dict(width=w,levels=r['sound']['levels'],luma=a['luma_rmse']))
 result.update(dict(negative_seconds=round(cost,3),maximum_deviation_px=error,gate_frames=216,screen=formats))
 return result

if __name__=='__main__':
 if not __debug__:raise SystemExit('Run verification without -O')
 todos={f.__name__:f for f in (models,takes,surfaces,openrooms,pictures,street,evening,doors,feature,motion,chairfit,portable,windowproof,desktop,counterfoil,projection,lights,contact,enlargement,opengate,openhouse,chapters)}
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument('steps',choices=tuple(todos),nargs='+')
 ap.add_argument('--quick',action='store_true')
 ap.add_argument('--edition',choices=['draft','pilot','print'],default='print')
 ap.add_argument('--stage',choices=['rush','ticket','doors','premiere'],default='premiere')
 ap.add_argument('--uhd',action='store_true')
 options=ap.parse_args()
 files={};result={}
 for name in options.steps:
  result[name]=todos[name]()
  print('Verified',name,len(files),flush=True)
 manifest=dict(data=result,files=files,source=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
               site=options.edition,stage=options.stage,browser=('quick'if options.quick else 'full'))
 name='-'.join(options.steps)+('-quick'if options.quick else '')
 if any(k in options.steps for k in ('pictures','portable','windowproof','lights')):name+='-'+options.edition
 if set(('evening','projection','contact'))&set(options.steps):name+='-'+options.stage
 if options.uhd:name+='-uhd'
 U.mkdir(parents=True,exist_ok=True)
 file=U/(name+'.json');temp=file.with_suffix('.pending')
 temp.write_text(json.dumps(manifest,ensure_ascii=False,indent=1)+'\n')
 temp.replace(file)
 print(len(files),'verified files',file.name)
