"""Build and sign the offline Apple Silicon applications in Explore.
Run from 20_London, for example: python tools/bundle.py field --build --test
Never re-sign an executable in place. Keep all model data outside source code.
"""
from pathlib import Path
import hashlib,json,sys,tempfile,plistlib,argparse,os,subprocess,shutil,datetime
D=Path(__file__).resolve().parents[1];C=D/'climate';V=D/'viewer'
E=D/'Explore';F=D/'tests'/'Badges';B=V/'build';T=D/'logs'
sys.path.insert(0,str(V))
def run(*a,cwd=D):
 print(*map(str,a),flush=True)
 subprocess.run(list(map(str,a)),check=True,cwd=cwd)
def link(src,dst):
 # Keep data separate from the development inputs. Never write through
 # to a signed bundle or copy Finder extended attributes.
 assert src.is_file() and not src.is_symlink() and not dst.exists()
 dst.parent.mkdir(parents=True,exist_ok=True)
 shutil.copyfile(src,dst);shutil.copymode(src,dst)
def digest(file):
 with file.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def mac(name):
 return E/('UCL Field Lab.app'if name=='Field'else'UCL London.app')
def icons():
 for name in ('Field','London'):(F/(name+'.iconset')).mkdir(exist_ok=True,parents=True)
 run('xcrun','clang++','-fobjc-arc','-std=c++17','-O2','-framework','Cocoa','tools/emblem.mm','-o','tests/emblem')
 run('tests/emblem',F)
 for name in ('Field','London'):run('iconutil','-c','icns',F/(name+'.iconset'))
def compile(name):
 if name=='London':run(sys.executable,V/'assembly.py')
 else:
  (C/'checks').mkdir(exist_ok=True)
  fw='Foundation Metal CoreGraphics ImageIO Cocoa MetalKit QuartzCore UniformTypeIdentifiers'
  run('xcrun','clang++','-std=c++17','-O3','-mmacosx-version-min=13.0','-arch','arm64','-fobjc-arc',
      *(s for k in fw.split()for s in ('-framework',k)),C/'Field.mm','-o',C/'checks'/name)
def district(source,dst):
 m=json.loads((source/'inside.json').read_text());east=m['site']=='east'
 files=['scene.ucl','lamps3.ucl','walk3.ucl','bookmarks.ucl','atlas.ucl','skies.ucl',
        'guide3.json','inside.json','lamps3.json']
 files+=[e['file']for e in m['walks']]
 if not east:files+=['players3.ucl','traffic3.ucl','traffic3_bikes.ucl']
 if m['source'] in ('UCL_014.blend','UCL_015.blend','UCL_016.blend') or (source/'interiors.ucl').exists():
  v=json.loads((source/'interiors.json').read_text())
  assert v['scene_sha256']==m['sha256'] and v['sha256']==digest(source/'interiors.ucl')
  files+=['interiors.ucl','interiors.json']
 for f in files:
  assert Path(f).name==f and (source/f).stat().st_size>0
  link(source/f,dst/f)
 print(m['site'],len(files),'files',m['source'],len(m['walks']),'walks',len(m['shots']),'cameras')
 return {k:m[k]for k in ('site','source','sha256')}
def data(name,res,edition=None,through=False):
 if name=='Field':
  for f in ('compute.metal','atlas.metal','assets/surface.json'):link(C/f,res/f)
  tab=json.loads((C/'assets/surface.json').read_text());assert len(tab['sheets'])==3
  for s in tab['sheets']:
   f='assets/'+s['region']+'.grid';assert digest(C/f)==s['sha256'];link(C/f,res/f)
   w=tab.get('walls',{}).get(s['region'])
   if w:
    wall='assets/'+s['region']+'.walls'
    assert digest(C/wall)==w['sha256'] and w['grid_sha256']==s['sha256']
    link(C/wall,res/wall)
  return [dict(source=tab['scene']+'.blend',sha256=tab['sha256'],site='bloomsbury')]
 bank=B/'Soundwalk.ucl'
 assert digest(bank)==json.loads((D/'score/library/Ambience/index.json').read_text())['sha256']
 link(bank,res/bank.name)
 link(B/('london016.metal'if edition=='UCL_016'else'london.metal'),res/'london.metal')
 from staging import workspace,verify
 west,climate=workspace(edition)
 provenance=verify(edition)
 metadata=[district(west,res/'Bloomsbury'),district(B/'east',res/'Stratford')]
 if through:
  import journeys
  overlay=B/edition/'Journeys'
  provenance['journeys']={label:journeys.mount(src,overlay/label,res/label)
       for label,src in (('Bloomsbury',west),('Stratford',B/'east'))}
 # Include the numerical wind and surface balance engines in the 3D viewer.
 # The static render export and the meteorological volume must agree.
 tab=json.loads((climate/'assets/surface.json').read_text())
 assert provenance['west']['sha256']==metadata[0]['sha256']
 assert tab['sha256']==metadata[0]['sha256'],'Regenerate the field volumes from the same .blend'
 link(C/'compute.metal',res/'Climate/compute.metal')
 link(V/'climate3.metal',res/'Climate/climate3.metal')
 for s in tab['sheets']:
  if s['region']in ('campus','quad','london'):
   f='assets/'+s['region']+'.grid';assert digest(climate/f)==s['sha256']
   link(climate/f,res/'Climate'/f)
   wall=tab.get('walls',{}).get(s['region'])
   if wall:
    face='assets/'+s['region']+'.walls'
    assert digest(climate/face)==wall['sha256'] and wall['grid_sha256']==s['sha256']
    link(climate/face,res/'Climate'/face)
 link(climate/'assets/surface.json',res/'Climate/assets/surface.json')
 (res/'Inputs.json').write_text(json.dumps(provenance,indent=1))
 return metadata
def signature(app):
 # Finder marks an app with its "bundle" bit when indexing Documents.
 # Verify the live seal and check the same file tree in strict mode on
 # a metadata-free clone. No extended attribute of the original is edited.
 strict=['codesign','--verify','--deep','--strict','--verbose=1']
 if app.parent!=E:return run(*strict,app)
 # Indexing can add FinderInfo between the first metadata read and the
 # actual verification. A failed verification must identify that same
 # FinderInfo on the outer directory, not a changed file or resource.
 check=subprocess.run([*strict,app],capture_output=True)
 if not check.returncode:
  print(check.stderr.decode(errors='replace'),flush=True)
  return
 # -v emits only the generic diagnostic on some macOS versions. Verify
 # every directory and file ourselves, and only permit the FinderInfo
 # on this newly installed outer app. Never remove an extended attribute.
 out=(check.stderr+check.stdout).decode(errors='replace')
 reason='Disallowed xattr com.apple.FinderInfo found on '+str(app)
 generic='resource fork, Finder information, or similar detritus not allowed'
 if reason not in out and generic not in out:
  print(out,file=sys.stderr)
  check.check_returncode()
 marks=[]
 for p in [app,*app.rglob('*')]:
  if p.is_symlink():raise RuntimeError('Unexpected link in self-contained app: '+str(p))
 records=subprocess.check_output(['/usr/bin/xattr','-r',app],text=True)
 for line in records.splitlines():
  path,_,x=line.rpartition(': ')
  if x in ('com.apple.FinderInfo','com.apple.ResourceFork'):
   marks.append((str(Path(path).relative_to(app)),x))
 print('Seal metadata:',marks[:6],len(marks),flush=True)
 if not marks:
  # Handle a transient Finder indexing race. Require a strict pass here.
  return run(*strict,app)
 if marks!=[('.','com.apple.FinderInfo')]:
  print(out,file=sys.stderr)
  check.check_returncode()
 print('Verifying live seal and strict copy after Finder marked the outer directory',flush=True)
 run('codesign','--verify','--deep','--verbose=1',app)
 with tempfile.TemporaryDirectory(prefix='UCL_verify_')as t:
  clone=Path(t)/app.name
  run('cp','-RX',app,clone)
  run(*strict,clone)
def test(name,app,tag):
 p=app/'Contents';exe=p/'MacOS'/name;res=p/'Resources'
 signature(app)
 if name=='Field':
  folder=C/'checks'/tag
  run(exe,'--qa',res,folder)
  assert len([p for p in folder.glob('*.png')if p.stat().st_size>10000])>=12
  run(sys.executable,'-B',C/'sensors.py',folder)
 else:
  for v in ['Stratford','Bloomsbury']:
   if (res/v/'journey-joining.json').is_file():run(exe,'--connections',res/v)
   run(exe,'--probe',res/v,res/'london.metal',944)
def confirm_closed(target,name):
 # Replacing an open bundle can detach its scene and the lock used by
 # local render workers. Check both at start and immediately before swap.
 if not target.exists() or sys.platform!='darwin':return
 import fcntl
 binary=str((target/'Contents/MacOS'/name).resolve())
 visible=subprocess.check_output(['ps','-axo','comm='],text=True).splitlines()
 if any(row.strip()==binary for row in visible):
  raise RuntimeError('The existing window is open. Its installed copy was left in place.')
 marker=target/'Contents/Resources/Origin.json'
 if marker.exists():
  with marker.open('rb')as f:
   fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
   fcntl.flock(f,fcntl.LOCK_UN)
def assemble(name,opt):
 target=mac(name)
 key='local.bloomsbury.ucl.'+name.lower()
 revision=opt.edition if name=='London' else None
 through=name=='London' and opt.journeys
 special=getattr(opt,'interiors',False)
 if special:
  if not through or revision!='UCL_016' or opt.build:
   raise ValueError('Use the separate roomdesk17 desktop build with UCL_016 --journeys.')
  import roomdesk17
  roomdesk17.build(False,True)
 if through and revision not in ('UCL_013','UCL_014','UCL_015','UCL_016'):raise ValueError('Specify a tested journey edition from UCL_013 to UCL_016.')
 version=('3.9' if through and revision=='UCL_016' else '3.8' if through and revision=='UCL_015' else '3.7' if through and revision=='UCL_014' else '3.6' if through else '3.5' if revision and revision!='UCL_011' else '3.4') if name=='London' else '3.2'
 if opt.check:
  if revision:
   mounted=json.loads((target/'Contents/Resources/Origin.json').read_text())
   assert mounted['inputs'][0]['source']==revision+'.blend'
   if special:assert mounted['rooms']==roomdesk17.mount(target/'Contents/Resources',True)
   if through:
    assert mounted['version']==version
    import journeys
    for label in ('Bloomsbury','Stratford'):
     p=target/'Contents/Resources'/label
     for doc in ('joining.json','walk3_probe.json','verified.json'):
      assert digest(p/('journey-'+doc))==digest(B/revision/'Journeys'/label/doc)
     for r in journeys.load(p/'journey-joining.json')['journeys']:
      assert digest(p/('journey-%d.ucl'%r['key']))==r['sha256']
  return test(name,target,opt.tag)
 confirm_closed(target,name)
 if opt.build and revision=='UCL_016':
  import assembly
  assembly.compile_sources(venues=True)
 elif opt.build:compile(name)
 if not (F/(name+'.icns')).exists():icons()
 E.mkdir(exist_ok=True);T.mkdir(exist_ok=True)
 if target.exists():
  marker=target/'Contents'/'Resources'/'Origin.json'
  if target.is_symlink()or not marker.is_file()or json.loads(marker.read_text())['bundleID']!=key:
   raise RuntimeError('Unexpected prior file at '+str(target))
  signature(target)
 # Build on the same APFS device outside Finder-synchronised Documents.
 with tempfile.TemporaryDirectory(prefix='UCL_staging_')as d:
  path=Path(d);app=path/target.name;p=app/'Contents';res=p/'Resources';binary=p/'MacOS'/name
  source=C/'checks'/name if name=='Field'else B/('London016' if revision=='UCL_016' else name)
  if special:source=roomdesk17.ENGINE
  link(source,binary);link(F/(name+'.icns'),res/(name+'.icns'))
  origin=dict(bundleID=key,created=datetime.datetime.now(datetime.timezone.utc).isoformat(),inputs=data(name,res,revision,through),version=version)
  if special:origin['rooms']=roomdesk17.mount(res)
  (res/'Origin.json').write_text(json.dumps(origin,indent=1))
  cfg=dict(CFBundleName=target.stem,CFBundleDisplayName=target.stem,CFBundleExecutable=name,
   CFBundleIdentifier=key,CFBundleDevelopmentRegion='zh_CN',CFBundleIconFile=name+'.icns',
   CFBundlePackageType='APPL',CFBundleVersion=version+'.0',
   CFBundleShortVersionString=version,
   CFBundleInfoDictionaryVersion='6.0',LSMinimumSystemVersion='13.0',LSApplicationCategoryType='public.app-category.education',
   NSPrincipalClass='NSApplication',NSHighResolutionCapable=True,NSSupportsAutomaticGraphicsSwitching=True,
   NSHumanReadableCopyright='PROJECT UCL  •  Independent student project  ·  London 2026')
  (p/'Info.plist').write_bytes(plistlib.dumps(cfg))
  run('codesign','--force','--sign','-','--timestamp=none',app)
  signature(app)
  if opt.test:test(name,app,opt.tag)
  if special:
   # Exercise WebGL on the signed copy, including the step from a
   # campus viewpoint. A failed probe leaves the existing app intact.
   evidence=D/'tests/Rooms17'/'BeforeInstall'
   subprocess.run([binary,'--interior-check',evidence],cwd=D,timeout=480,check=True)
   print('Room comparison',roomdesk17.validate(evidence)['variants'])
  prior=path/'sealed.app'
  confirm_closed(target,name)
  if target.exists():target.rename(prior)
  try:
   app.rename(target);signature(target)
  except BaseException:
   if target.exists():target.rename(app)
   if prior.exists():prior.rename(target)
   raise
  files=sorted(f for f in target.rglob('*')if f.is_file())
  origin.update(path=str(target.relative_to(D)),files=len(files),size=sum(f.stat().st_size for f in files),
    signature='local ad hoc',verified=bool(opt.test),binary=digest(target/'Contents'/'MacOS'/name))
  (T/('bundle_'+name+'.json')).write_text(json.dumps(origin,indent=1))
  print(target,origin['size'],origin['binary'])
if __name__=='__main__':
 a=argparse.ArgumentParser(description=__doc__)
 a.add_argument('name',choices=['field','london','icons','both'])
 a.add_argument('--test',action='store_true');a.add_argument('--build',action='store_true')
 a.add_argument('--check',action='store_true');a.add_argument('--tag',default='Pack')
 a.add_argument('--interiors',action='store_true',help='Add the offline Open House viewer to the desktop edition')
 a.add_argument('--journeys',action='store_true',help='Mount the verified continuous tours packaged separately by viewer/journeys.py')
 a.add_argument('--edition',help='Numbered main campus, e.g. UCL_013. The Field Lab keeps its reference grids.')
 opt=a.parse_args()
 if opt.name=='icons':icons()
 elif opt.name=='both':
  for name in ('Field','London'):assemble(name,opt)
 else:assemble(opt.name.title(),opt)

