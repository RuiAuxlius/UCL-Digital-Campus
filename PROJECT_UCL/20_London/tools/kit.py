"""A compact version of the working tree for modifying the model.
Keep build inputs, a 31-view WebGL regression fixture and reproducibility notes.
Never bundle apps, general render outputs,
private reference photos, PDF sets, staging caches or absolute symlinks.
Uses the Python standard library. Archive validation streams all entries.
"""
from pathlib import Path,PurePosixPath
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED,ZIP_STORED
from collections import Counter
import argparse,json,hashlib,os,sys,shutil,unicodedata
D=Path(__file__).resolve().parents[1];P=D.parent
B=P/'18_Backups';tag='PROJECT_UCL/'
suffix='.py .c .h .sh .cpp .cc .hpp .m .mm .metal .swift .cjs .mjs .css .in .glsl .frag .vert'.split()
sources=set(suffix)
skip={'node_modules','.git','.playwright-cli','tmp','logs','tests','test','stills','proofs','__pycache__','reference','references','output','build','checks','scouts','footage','frames','plates','captures','tiles','rehearsals','snapshots','images','thumbnails','thumbs'}
def visit(path):
 for root,ds,fs in os.walk(path,followlinks=False):
  root=Path(root)
  ds[:]=[k for k in ds if k not in skip and not k.startswith('.')and not k.endswith('.app')and not (root/k).is_symlink()]
  for f in fs:
   p=root/f
   if not f.startswith('.') and not p.is_symlink() and p.is_file():yield p
def include(p,music):
 rel=p.relative_to(P);group=rel.parts[0];s=rel.parts[1:];sub=s[0]if s else ''
 name=p.name;ext=p.suffix.lower()
 if len(s)==0:return name in ('README.md','SOURCE_README.md')
 if group=='00_Project_Management':
  return name in ('ASSET_REGISTRY.json','ART_DIRECTION.md','TECHNICAL_SPEC.md','MASTER_PLAN.md')
 if group in ('02_GIS','04_Scripts','08_Textures','11_Lighting'):
  return 'QA'not in s and ext not in ('.blend','.pyc','.log','.mp4','.zip')
 if group=='19_Campus':
  return ext in sources or ext=='.md' or sub in ('geo','coverage') or (ext in ('.json','.osm','.txt') and (sub=='east'or len(s)==1))
 if group=='21_Reading_Rooms':return ext in sources or ext in ('.md','.txt','.json')or name=='reader_template.html'
 if group=='22_Estates':
  return ext in sources or sub in ('geo','sources','model') or ext=='.md' or sub=='web'and ext in ('.html','.js','.svg')
 if group!='20_London':return False
 if name in ('package-lock.json','package.json'):return True
 if sub=='research':return ext=='.md' or name in ('Sources16.json','Trace.svg','pit_fit.json','pit_anchors.json','peacegarden_ShipporiMincho-Regular.ttf','peacegarden_OFL.txt')
 if sub=='windroom'and ext in ('.json','.csv'):return True
 if sub=='acoustics' and (name=='sphere.json' or ('mix' in s and ext in ('.json','.flac','.md'))):return True
 if sub=='half' and name in ('data-check.json','half-fit.json'):return True
 if sub=='fronts' and name in ('student16_refs.json','bentham16_references.json','theatre16_views.json','Student Centre.json','Jeremy Bentham Room.json','Bloomsbury Theatre.json','entrance_fit.json','entry15_fit.json','lantern_fit.json','vault_fit.json','library_fit.json','detail_fit.json'):return True
 if sub=='video' and name in ('archive17.html','Footsteps.html','footsteps.js','round_view15.html','round_view15.js','round_view15.css'):return True
 if sub=='video' and name=='UCL in the Round.html':return False
 if sub=='video' and s[1:3]==('Campus','edition'):return name in ('projection.css','projection.js')
 if sub=='sections' and s[1:3]==('rooms','banks'):return False
 if sub=='video' and s[1:3]==('Campus','C8'):return name in ('index.html','seat.js','seat.css')
 if sub=='fronts'and name in ('theatre16_arc.json','bentham16_arc.json','forum_plan16.json','forum_section16.json','terrace17.json'):return True
 if sub=='video' and len(s)==3 and s[1] in ('Share','Campus')and ext in ('.html','.css','.js','.txt','.srt','.csv'):return True
 if sub=='fronts'and name in ('ioe14_audit.json','ramsay14_audit.json','maths14_sources.json','maths14_check.json','Gordon Stair.json','Institute of Education.json','Mathematics.json','Ramsay Hall.json','example.csv','view.jpg','measurements.json','Huntley Street.json','Malet reference.json','Malet Place.json','Gordon Square.json','Gordon reference.json','26 reference.json'):return True
 if sub=='survey':return ext in ('.json','.npz','.gz','.py','.md','.xml','.tif')
 if sub=='textures':return ext in ('.json','.hdr','.jpg','.exr','.png','.md')
 if sub=='data':return ext in ('.json','.npz','.jpg','.blend','.ttf','.txt','.md','.glb')
 if sub=='east' and 'assets'in s:return True
 if sub=='score':
  if 'library'in s:return music or ext in ('.md','.json','.txt')or name=='LICENSE'
  return ext in ('.py','.md','.json','.mid')or ext=='.wav'and len(s)==2 and name!='dry.wav'
 if sub=='climate'and 'assets'in s:return False
 if sub=='viewer'and name in ('check-halls.json','check-south.json','check-drive.json','check-arrivals.json','check-sky.json','check-street.json','check-joined.json','check-east-joined.json'):return True
 if ext in sources or ext in ('.md','.txt'):return True
 if ext in ('.js','.html','.svg') and sub in ('acoustics','folio','observatory','wake','sections','stage','atlas','fronts','half','windroom','exchange','viewer'):
  return p.stat().st_size<250000 and name not in ('RecitalHall.js','metadata.js','day.js')
 return False
def collect(music):
 files={}
 roots=('00_Project_Management','02_GIS','04_Scripts','08_Textures','11_Lighting','19_Campus','20_London','21_Reading_Rooms','22_Estates')
 for root in roots:
  for p in visit(P/root):
   if include(p,music):
    key=p.relative_to(P).as_posix()
    assert p.resolve().is_relative_to(P)and not any(x.startswith('.')for x in PurePosixPath(key).parts),key
    files[key]=p
 # The second venue study fits angles from vector coordinates. Carry only
 # the listed derivations, never reference photos, technical manuals or cache.
 survey=D/'tests/HouseReview17'
 names=('axis.py','plan17.py','circle17.py','pivots17.py','portal17.py',
    'sound17.py','light17.py','sight17.py','forumfit17.py','parallax17.py','Parallax.json','Flown.json','Landing.json','CircleCamera.json','Drops.json','Light.json',
    'Pivots.json','Portal.json','Slips.json','Sound.json','README.md','REVIEW.md')
 for name in names:
  p=survey/name
  assert p.is_file() and p.resolve()==p and p.suffix in ('.json','.py','.md')
  files[p.relative_to(P).as_posix()]=p
 # The reference for the new indoor renderer consists of our own
 # earlier WebGL captures. Verify each one before adding exactly 31.
 base=D/'tests/Rooms17/Final'
 marker=base/'Preserved.json'
 assert marker.is_file() and marker.resolve()==marker
 reference=json.loads(marker.read_text())
 stills=reference['stills']
 numbers={f'{100*i+j}.png'for i,n in [(30,6),(31,9),(32,10),(33,6)]for j in range(1,n+1)}
 assert set(stills)==numbers and reference['photos']==31
 files[marker.relative_to(P).as_posix()]=marker
 for n,stamp in stills.items():
  p=base/n
  assert p.resolve()==p and p.is_file() and sha(p)==stamp,n
  files[p.relative_to(P).as_posix()]=p
 for name in ('Assembly17.md','Batches.json','reel_test17.py'):
  p=D/'tests/Production16'/name
  assert p.is_file() and p.resolve()==p
  files[p.relative_to(P).as_posix()]=p
 for p in [P/'README.md',P/'SOURCE_README.md']:
  files[p.name]=p
 required=set(['20_London/windroom/accept.cjs','20_London/windroom/heat.js','20_London/windroom/template.html',
             '20_London/studio.py','20_London/tools/kit.py','20_London/Kit.md','20_London/survey/field.npz',
             '20_London/survey/city.json.gz','20_London/data/cast/Pages.blend','20_London/score/Before the Call.wav',
             '20_London/data/type/OFL.txt','20_London/data/type/DM_Sans.ttf','20_London/score/orchestration.json',
             '19_Campus/campus_api.py','19_Campus/geo/ways.json','04_Scripts/geo.py','22_Estates/tools/estate.py',
             '22_Estates/tools/import_blender.py','21_Reading_Rooms/build.py','20_London/architecture/pit_play.py',
             '20_London/architecture/medallion.py','20_London/architecture/city.py','20_London/video/edition.py',
             '20_London/viewer/surface3.metal','20_London/viewer/climate3.metal','20_London/climate/compute.metal'])
 required.update('20_London/'+k for k in (
   'fronts/curb_probe.cpp','fronts/curb_plans.py','fronts/promenade.py','fronts/coatings.py',
   'fronts/quoin.py','fronts/quoin_door.py','fronts/quoin_iron.py','fronts/quoin_yard.py',
   'fronts/brunswick26.py','fronts/Gordon reference.json','fronts/26 reference.json',
   'fronts/gordon_cut.py','fronts/gordon_survey.py','fronts/square26_survey.py',
   'fronts/install.py','fronts/review.py','tools/staging.py','tools/walk_release.py',
   'tools/optic_report.py','viewer/stride3.hpp','viewer/stride_check.mm','viewer/assembly.py',
   'viewer/shadercheck.mm','viewer/puddle_bench.py','viewer/tile_bench.py','viewer/park_bench.py','viewer/cloth_bench.py','viewer/receiver3.hpp','viewer/track3.hpp','viewer/visibility_ranges.hpp','viewer/refresh3.hpp','viewer/refresh_check.cpp','viewer/present_check.hpp','viewer/journeys.py','viewer/journey_check.hpp','stage/desk.js',
   'stage/index.html','stage/theatre.css','video/before.py','video/edition_checks.py',
   'video/soundtrack.py','video/pit_film.py','viewer/check-drive.json','viewer/check-sky.json','viewer/check-street.json',
   'viewer/check-joined.json','viewer/check-east-joined.json','fronts/ioe14.py','fronts/repath14.py',
   'fronts/landings14.py','fronts/ramsay14.py','fronts/maths14.py','fronts/retain14.py','fronts/views14.py',
   'viewer/interiors14.py','viewer/interiors14.cpp','viewer/probes14.py','viewer/check-arrivals.json','viewer/arrival_check.py','tools/inside14.py','tools/exposure14.py',
   'fronts/WalkingIn.md','fronts/WalkingIn.html','fronts/walking14.js','fronts/compare14.py','score/landings.py','video/arrival.py','video/blocking14.py','video/verify_visibility.py','fronts/proof14.cjs','tools/cuts14.py','tools/walk_cameras.py','tools/install_walks.py',
   'climate/project.py','climate/envelope.py','viewer/guide3_tests.py','viewer/guide3.py',
   'tools/pressure.py','tools/cycles_budget.py','tools/press.py','tools/expose.py'))
 required.update('20_London/'+k for k in (
   'tools/inside15.py','tools/registration15.py','tools/cuts15.py','tools/leaf_motion15.py',
   'tools/check_south.cjs','tools/accept15.py','tools/longcut15.py','tools/proof15.py','tools/exposure14.py',
   'fronts/south15.py','fronts/darwin15.py','fronts/making15.py','fronts/petrie15.py','fronts/lane15.py',
   'fronts/entry15_fit.json','fronts/detail_fit.json','fronts/lantern_fit.json','fronts/vault_fit.json','fronts/library_fit.json',
   'fronts/lantern_fit.py','fronts/entry15_fit.py','fronts/detail_fit.py','fronts/vault_fit.py','fronts/library_fit.py',
   'fronts/making15_library.py','fronts/making15_cabinet.py','fronts/lane15_vault.py','fronts/lane15_incline.py',
   'fronts/Registration.html','fronts/Registration.js','fronts/registration-viewer.js','fronts/South.html',
   'fronts/SouthMap.js','fronts/SouthGuide.js','fronts/South.js','fronts/South.css','fronts/strip15.py','fronts/atlas15.py',
   'viewer/gate15.hpp','viewer/malet15.hpp','viewer/check-south.json','viewer/verify_shadow15.py',
   'video/passage.py','video/blocking15.py','video/vertical15.py','video/refrain.py','video/one_take15.py',
   'video/dispatch15.py','video/credits15.py','video/clearance15.py','video/near15.cpp','video/near15.py',
   'video/footsteps15.py','video/Footsteps.html','video/footsteps.css','video/footsteps.js',
   'video/finish15.py','video/crossing15.py','video/letterpress15.py','video/portable15.py','video/editions15.py',
   'video/Share/index.html','video/Share/share.js','video/Share/print.css','video/Share/copy.js',
   'video/Share/发布文案.txt','video/Share/发片指南.txt',
   'tools/laps15.py','tools/check_lecture.cjs','tools/lecture_rig15.py','tools/lecture_drop15.py','tools/LectureCameras.md',
   'tools/filmspace15.py','video/lecture_frames15.py','video/Campus/stills.js','video/short_lenses15.py','video/short_test15.py','video/intermezzo15.py','video/tall_gallery15.py',
   'score/intermezzo15.py','score/intermezzo_mix15.py','score/Intermezzo.wav','score/Intermezzo.mid','score/Intermezzo.md',
   'video/lectures15.py','video/lecture_plan15.py','video/lecture_cameras15.py','video/lecture_type15.py',
   'video/lecture_places15.py','video/lecture_tests15.py','video/lecture_scout15.py','video/lecture_copy15.py',
   'video/lecture_gallery15.py','video/lecture_ambience15.py','video/lecture_package15.py',
   'video/Campus/index.html','video/Campus/cinema.css','video/Campus/cinema.js','video/Campus/places.js',
   'video/Campus/发布说明.txt','video/Campus/发布文案.txt','video/Campus/posts.js','video/Campus/沿途地点.md',
   'score/concerto15.py','score/concerto_mix15.py','score/Concertino.md','score/Concertino.wav','score/Concertino.mid',
   'score/flagstones.py','score/crossing.py','score/Crossing.wav','score/refrain.py','score/lanterns.py','score/Flagstones.wav','score/Refrain.wav','score/Lanterns.wav'))
 required.update('20_London/'+k for k in (
   'mesh_spool16.py','tools/accept16.py','tools/check_halls.cjs','tools/check_round.cjs','tools/inside16.py',
   'tools/proof16.py','tools/lecture_drop16.py','tools/studio_state.py',
   'tools/finishes16.py','tools/masonry16.py','tools/return16.py','tools/sight16.py','fronts/Viewfinder.md','tools/cases16.py','tools/refit16.py','tools/finder16.py','tools/check_finder16.cjs','fronts/rays16.py',
   'fronts/finder16.js','fronts/Viewfinder.html','fronts/viewfinder16.py','fronts/finder16.css',
   'tools/whole16.py','tools/scope16.py','tools/check_sections16.cjs','tools/check_frustum16.cjs','sections/halls16.py',
   'sections/pages16.py','sections/frustum16.js','video/overtones16.py','video/overture16.py','video/overture_sound16.py',
   'video/overture_stems16.py','acoustics/ears16.py','acoustics/venues16.py','video/curtain16.py','score/overtones16.py',
   'score/counterfoil16.py','tools/seats16.py','tools/stock16.py','tools/letterpress16.py','tools/c8render16.py',
   'tools/seating16.py','tools/house16.py','tools/houseprint16.py','tools/chamber_photo16.py','tools/chamber_profile16.py',
   'fronts/arcmap16.py','fronts/Arcade.html','fronts/arc.js','fronts/arc.css','tools/check_arcade16.cjs',
   'fronts/Light.html','fronts/light.css','fronts/light.js','fronts/light16.py','tools/check_light16.cjs',
   'fronts/forum_plan16.json','fronts/forum_section16.json','tools/forumplan16.py','tools/forumsection16.py',
   'tools/photoledger16.py','research/Sources16.md','research/Sources16.json','Building016.md',
   'tools/forumcross16.py','tools/forumstride16.py','tools/sidelight16.py',
   'Showcase016.md','Study017.md','Filming016.md','tools/listeners17.py','tools/lightcourt17.py','tools/lecturetest17.py','tools/recess17.py','tools/parvis17.py','tools/terrace17.py','fronts/terrace17.json',
   'tools/circle17.py','tools/promenade17.py','tools/riser17.py','tools/portal17.py','tools/soundhouse17.py','tools/chairs17.py','tools/gallery17.py','tools/silk17.py',
   'tools/edition17.py','tools/windows17.py','tools/forumfit16.py','tools/forum16.py','tools/forumjoinery16.py','video/c8negative16.py',
   'tools/boulevard16.py','tools/daymark16.py','tools/firstlight16.py','tools/daybreak16.py','tools/gordon16.py',
   'tools/perennials16.py','tools/junction16.py','tools/intervaltea16.py','tools/reveal16.py','tools/lantern16.py','tools/landingpose16.py','tools/upholstery16.py','tools/arcprint16.py','tools/arcadeprofile16.py','tools/arcade16.py','fronts/bentham16_arc.json',
   'video/c8aisle16.py','video/c8window16.py','video/c8velvet16.py',
   'fronts/theatre16_arc.json','tools/interval16.py','tools/court16.py','tools/stability16.py','tools/splice16.py','tools/check_horseshoe16.cjs',
   'video/c8guide16.py','video/c8window16.py','video/c8film16.py','video/c8contact16.py','video/c8press16.py',
   'video/Campus/C8/index.html','video/Campus/C8/seat.css','video/Campus/C8/seat.js','tools/check_c816.cjs',
   'tools/track17.py','tools/live17.py','tools/cutting17.py','video/interiors17.py','video/press17.py','video/street17.py',
   'video/seven_plan17.py','video/seven_audio17.py','video/seven_gate17.py','video/seven_light17.py','video/seven17.py','video/seven_press17.py',
   'score/evening17.py','score/Evening Bell.wav','score/Evening Bell.mid','score/Evening Bell.json','score/Evening Bell.print.json',
   'tools/forestage17.py','tools/tub17.py','tools/panel17.py','tests/HouseReview17/Flown.json','tests/HouseReview17/forumfit17.py',
   'fronts/details17.py','fronts/Details.html','fronts/details.css','fronts/details.js','tools/check_details17.cjs',
   'tools/tallgate17.py','video/inserts17.py','video/campus17.py','video/chapter17.py','video/final17.py','video/open_house17.py','tools/projecthouse17.py',
   'video/programme17.py','tools/check_programme17.cjs','video/archive17.py','video/archive17.html','tools/check_index17.cjs',
   'Filming017.md','tools/reel17.py','tests/Production16/reel_test17.py','video/contacts17.py','video/transfer17.py','video/enlargement17.py',
   'sections/rooms/direct.py','sections/rooms/geometry_checks.py','sections/rooms/exposure_checks.py','sections/rooms/lantern.cpp',
   'tools/lightproof17.cjs','tools/workload17.cjs','tests/Rooms17/Final/Preserved.json',
   'video/counterfoil17.py','video/matinee17.py','tools/projection17.py','tools/projector17.mm','viewer/rooms17.hpp','viewer/entry_probe17.mm','tools/roomdesk17.py','tools/carry17.py','tools/entry17.cjs','tools/mirrors17.cjs','tools/rooms_index17.py',
   'tools/accept17.py','tools/casting17.py','tools/diary16.py','tools/check_rooms17.cjs','tools/lenscheck17.cjs','tools/kinetic17.cjs',
   'sections/rooms/geometry17.py','sections/rooms/optics.cpp','sections/rooms/connect.cpp','sections/rooms/lower.cjs',
   'sections/rooms/bake.py','sections/rooms/steps.py','sections/rooms/scale.py','sections/rooms/match.py','sections/rooms/steady.py','sections/rooms/arrival.js',
   'sections/rooms/index.html','sections/rooms/doors.js','sections/rooms/echo.js','sections/rooms/room.css','sections/rooms/travel.js',
   'video/evening_room17.py','tools/check_evening17.cjs','video/Campus/Evening.html','video/Campus/edition/projection.css','video/Campus/edition/projection.js',
   'tests/HouseReview17/sight17.py','tests/HouseReview17/parallax17.py','tests/HouseReview17/Parallax.json','tests/HouseReview17/Landing.json','tests/Production16/Assembly17.md','tests/Production16/Batches.json',
   'fronts/horseshoe16.py','fronts/horseshoe.js','fronts/horseshoe.css','fronts/Horseshoe.html',
   'video/portrait_review16.py','video/focus16.py','video/chapter16.py','video/control16.py','video/encore16.py','tools/check_focus.cjs',
   'fronts/venues16_test.py','fronts/three16.js','fronts/three16.py','fronts/three16.css','fronts/Three Halls.html',
   'fronts/student16.py','fronts/student16_roof.py','fronts/student16_sight.py','fronts/student16_refs.json',
   'fronts/theatre16.py','fronts/theatre16_chairs.py','fronts/theatre16_views.json','fronts/theatre16_pit.py',
   'fronts/bentham16.py','fronts/bentham16_platform.py','fronts/bentham16_references.json',
   'viewer/venues16.py','viewer/bounce16.hpp','viewer/halls16.metal','viewer/patina16.metal','viewer/circle16.metal',
   'viewer/gordon16.hpp','viewer/coated16.metal','viewer/varnish16.metal','viewer/check-halls.json',
   'video/film16.py','video/venue_plan16.py','video/round15.py','video/round_view15.js','video/round_view15.css','video/round_view15.html'))
 assert required.issubset(files),required-files.keys()
 if music:assert '20_London/score/library/VSCO/LICENSE'in files
 assert not any(k.endswith(('.pdf','.zip','.blend1','.dylib','.mp4','.app','.pyc'))for k in files)
 return {k:files[k]for k in sorted(files)}
def put(z,name,stream,mode,total):
 info=ZipInfo(tag+name,(2026,12,16,0,0,0))
 info.external_attr=(0o100755 if mode else 0o100644)<<16
 info.compress_type=ZIP_STORED if name.lower().endswith(('.hdr','.glb','.jpg','.exr','.png','.npz','.gz','.blend','.tif','.flac','.mp3'))else ZIP_DEFLATED
 info.compress_level=2
 h=hashlib.sha256();n=0
 with z.open(info,'w',force_zip64=total>=2**31)as out:
  while b:=stream.read(262144):
   out.write(b);h.update(b);n+=len(b)
 assert n==total,(n,total)
 return h.hexdigest()
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def verify(file,inputs=None):
 with ZipFile(file)as z:
  book=z.read(tag+'LONDON_SOURCE_SHA256.txt').decode()
  expected={s[66:]:s[:64]for s in book.splitlines()};keys=list(z.namelist())
  assert keys==[tag+k for k in expected]+[tag+'LONDON_SOURCE_SHA256.txt']
  assert len({unicodedata.normalize('NFC',k).casefold()for k in keys})==len(keys)
  if inputs is not None:assert list(expected)==list(inputs)
  tested=0;size=0
  for key,want in expected.items():
   assert all(k and not k.startswith('.')for k in key.split('/'))
   info=z.getinfo(tag+key);size+=info.file_size
   with z.open(info)as f:
    if key.endswith('.py'):
     src=f.read();dig=hashlib.sha256(src).hexdigest()
     compile(src,key,'exec',dont_inherit=True);tested+=1
    else:dig=hashlib.file_digest(f,'sha256').hexdigest()
   assert dig==want,key
   if inputs is not None:assert sha(inputs[key])==want,key
 return dict(files=len(expected),uncompressed_bytes=size,python=tested,manifest=hashlib.sha256(book.encode()).hexdigest(),sha256=sha(file),bytes=file.stat().st_size)
def main(a):
 target=B/(a.name+'.zip')
 assert a.name and all(k.isalnum()or k in '-_' for k in a.name)
 if a.action=='verify':
  info=verify(target);report=json.loads(target.with_suffix('.json').read_text())
  for k,v in info.items():assert report[k]==v
  print(info);return
 inputs=collect(not a.no_library)
 count=Counter();total=0
 for n,p in inputs.items():
  size=p.stat().st_size;total+=size;count['/'.join(n.split('/')[:2])if n.startswith('20_London/')else n.split('/')[0]]+=size
 print(len(inputs),total,'bytes',[(k,round(v/1e6,1))for k,v in count.most_common(14)],flush=True)
 if a.action=='list':return
 if a.action=='compare':print(verify(target,inputs));return
 B.mkdir(exist_ok=True)
 if target.exists()or target.with_suffix('.json').exists():raise FileExistsError(target)
 assert shutil.disk_usage(B).free>total+3.e9,'insufficient space'
 from io import BytesIO
 temp=target.with_suffix('.part')
 lines=[]
 with ZipFile(temp,'x')as z:
  for key,p in inputs.items():
   with p.open('rb')as f:dig=put(z,key,f,p.suffix=='.sh',p.stat().st_size)
   lines.append(dig+'  '+key+'\n')
  book=''.join(lines).encode()
  put(z,'LONDON_SOURCE_SHA256.txt',BytesIO(book),False,len(book))
 info=verify(temp,inputs);info.update(library=not a.no_library,archive=target.name)
 assert not target.exists()
 temp.replace(target);target.with_suffix('.json').write_text(json.dumps(info,ensure_ascii=False,indent=1)+'\n')
 print(info,flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('action',choices=['list','write','verify','compare'])
 p.add_argument('name',nargs='?',default='UCL_London_Source')
 p.add_argument('--no-library',action='store_true')
 main(p.parse_args())
