"""Construct the desktop tour in small processes. Examples from 20_London.
    python tools/walk_release.py east scene walk light
    python tools/walk_release.py west scene walk light cast
    python tools/walk_release.py west test package wind
    python tools/walk_release.py west scene walk light cast climate test --west UCL_013 --bank viewer/build/bloomsbury/players3.ucl
    python tools/walk_release.py west package probe --west UCL_013
"""
from pathlib import Path
import argparse, json, hashlib, sys, subprocess, shlex, datetime, os, shutil
from staging import workspace,verify_weather,verify_traffic
D=Path(__file__).resolve().parents[1]
V=D/'viewer'
B=V/'build'
LOG=D/'logs'
def read(p):return json.loads(p.read_text())
def digest(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run(ledger,script,*args):
 cmd=[sys.executable,'-Bu',script,*map(str,args)]
 print(datetime.datetime.now(datetime.timezone.utc).isoformat(),shlex.join(cmd),flush=True)
 with (LOG/(ledger+'.log')).open('w')as out:
  proc=subprocess.run(cmd,cwd=D,stdout=out,stderr=subprocess.STDOUT)
 if proc.returncode:
  print((LOG/(ledger+'.log')).read_text(errors='replace')[-2000:])
  proc.check_returncode()
def main():
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument('site',choices=('east','west'))
 ap.add_argument('steps',nargs='+',choices=('scene','walk','light','cast','traffic','test','build','climate','wind','package','probe'))
 ap.add_argument('--west',default='UCL_011')
 ap.add_argument('--preview',action='store_true',help='Read an unreleased west master from tests. Packaging is disabled.')
 ap.add_argument('--east',default='UCL_East_002')
 ap.add_argument('--bank',type=Path,help='Optional existing animation bank. The shared part must match the source library.')
 ap.add_argument('--proof',type=Path,default=D/'tests/Wind011',help='New directory for wind verification')
 ap.add_argument('--recheck',action='store_true',help='Bake from original actor sources and compare sampled poses in Blender')
 a=ap.parse_args();east=a.site=='east'
 name='east' if east else 'bloomsbury';key=a.east if east else a.west
 west,climate=workspace(a.west)
 dest=B/name if east else west
 suffix=a.west[4:]
 meta=(D/'east' if east else D)/'logs'/(key+'.json')
 ledger=read(meta);sha=ledger['sha256']
 if a.preview:
  assert not east and not set(a.steps).intersection(('package','probe','climate','wind')) and not (D.parent/'10_Master_Scenes'/(key+'.blend')).exists()
  assert sha==digest(D/'tests'/(key+'.blend'))
 else:assert sha==digest(D.parent/'10_Master_Scenes'/(key+'.blend'))
 for step in a.steps:
  print('Step',step,name,sha,flush=True)
  if step=='scene':
   run('export_'+key,'viewer/export3.py',key,dest,*(['--east']if east else []),*(['--test']if a.preview else []));continue
  if step=='test':
   run('guides'+suffix,'viewer/guide3_tests.py',LOG/(a.west+'.json'),D/'east/logs'/(a.east+'.json'),'--native','--out',D/'tests'/('guides'+suffix));continue
  if step=='climate':
   if east or climate==D/'climate':
    ap.error('This step is for separately numbered west exports. Use climate/laboratory.py for the archive.')
   climate.mkdir(parents=True,exist_ok=True)
   run('vclimate_'+key,'climate/project.py',key,'--output',climate)
   verify_weather(climate,key,sha)
   shutil.copyfile(D/'climate/compute.metal',climate/'compute.metal')
   shutil.copyfile(V/'climate3.metal',climate/'climate3.metal')
   continue
  if step=='build':
   run('v_walk','viewer/assembly.py');continue
  info=read(dest/'inside.json')
  assert info['sha256']==sha==read(dest/'scene.json')['sha256']
  assert info['site']==name
  if step=='walk':
   run('vguide_'+key,'viewer/guide3.py',meta,dest/'guide3.json','--campus',name)
   run('vnav_'+key,'viewer/walk3.py',dest/'scene.ucl',dest,'--check','--tracks',dest)
  if step=='light':
   run('vlight_'+key,'viewer/lamps3.py',meta,dest,'--check','--walls',dest/'scene.ucl')
   if not east and 'thresholds'in ledger:run('vrooms_'+key,'viewer/interiors14.py',dest)
  if step=='cast':
   if east:ap.error('The moving cast is in Bloomsbury')
   more=['--verify']if a.recheck else (['--bank',a.bank.resolve()]if a.bank else [])
   run('vcast_'+key,'viewer/players3.py',meta,dest,*more)
   assert read(dest/'players3.json')['scene_sha256']==sha
  if step in ('cast','traffic'):
   if east:ap.error('The traffic streams are in Bloomsbury')
   run('vtraffic_'+key,'viewer/traffic3.py',meta,dest)
   verify_traffic(dest,sha)
  if step=='wind':
   assert not east and read(climate/'assets/surface.json')['sha256']==sha
   more=['--viewer',B/'London016','--shader',B/'london016.metal']if key=='UCL_016'else[]
   run('vwind_'+key,'viewer/wind_verify.py','--render',dest,'--out',a.proof.resolve(),'--with-keys','--climate',climate,*more)
  if step=='package' or step=='probe':
   assert not east,'Package both campuses from the west entry'
   assert read(climate/'assets/surface.json')['sha256']==sha
   assert read(B/'east/inside.json')['sha256']==read(D/'east/logs'/(a.east+'.json'))['sha256']
   run('pack_London'+('Check'if step=='probe'else''),'tools/bundle.py','london',*(['--check']if step=='probe'else['--build','--test']),'--tag','LondonD'+suffix,'--edition',a.west)
 print('Completed',*a.steps)
if __name__=='__main__':main()
