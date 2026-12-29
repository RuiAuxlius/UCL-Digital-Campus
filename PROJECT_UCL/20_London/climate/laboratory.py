"""Build and exercise the UCL numerical instruments, one process at a time.

All paths resolve from this source file. Requires Apple's C++ command line
tools and a Metal-capable Apple Silicon Mac. Uses the active Python for the
bpy and NumPy steps. No network requests. Example from 20_London

    python climate/laboratory.py build controls
    python climate/laboratory.py grid --source UCL_011
    python climate/laboratory.py lab atlas
    python climate/laboratory.py day audit

Only grid changes the published spatial domain. Only a reference day or
repack changes the data in observatory. Other tests stay in climate/checks.
"""
import argparse,subprocess as sp,sys,hashlib,json,shlex,datetime,os,shutil
from pathlib import Path
C=Path(__file__).resolve().parent
L=C.parent
P=C/'checks'
A=C/'assets'
FRAME=('Foundation','Metal')
IMAGE=(*FRAME,'CoreGraphics','ImageIO')
VIEW=(*IMAGE,'Cocoa','MetalKit','QuartzCore','UniformTypeIdentifiers')
TARGETS={'raster':(), 'walls':(), 'bench':FRAME,'wall_check':FRAME,'solar_day':FRAME,'pathlines':FRAME,'meter':IMAGE,'Field':VIEW}
def digest(src):
 with open(src,'rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def invoke(*args,output=None):
 argv=list(map(str,args))
 print('›',shlex.join(argv),flush=True)
 sp.run(argv,check=True,cwd=L,stdout=output)
def run(*args):invoke(sys.executable,'-Bu',*args)
def tool(key):return P/(key if TARGETS[key] else key+'.dylib')
def build(key):
 libs=TARGETS[key]
 src=C/(key+('.mm' if libs else '.cpp'))
 output=tool(key);stage=output.with_suffix(output.suffix+'.stage')
 options=['xcrun','clang++','-std=c++17','-O3','-mmacosx-version-min=13.0','-arch','arm64']
 options+=['-fobjc-arc']if libs else ['-dynamiclib']
 for lib in libs:options+=['-framework',lib]
 invoke(*options,src,'-o',stage)
 stage.replace(output)
 print('binary',key,digest(output),flush=True)
def geometry():
 desc=json.loads((A/'surface.json').read_text())
 for r in desc['sheets']:
  key=r['region']
  assert digest(A/(key+'.grid'))==r['sha256']
  if key in ('campus','quad'):
   w=desc['walls'][key]
   assert w['grid_sha256']==r['sha256'] and digest(A/(key+'.walls'))==w['sha256']
 print('Verified geometry',desc['scene'],desc['sha256'])
 return desc
def control():
 invoke(tool('bench'),C,'controls')
 invoke(tool('wall_check'),C)
 temp=L/'tests/face_review_gpu.log'
 with temp.open('w')as out:
  for key in ('synthetic','quad','campus'):invoke(tool('wall_check'),C,'aperture',key,output=out)
 run('tests/face_review_aperture.py','synthetic','quad','campus','--compare',temp)
def publish():
 run('climate/day_pack.py',P/'day')
def main():
 p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
 p.add_argument('stages',nargs='+',choices=('build','grid','compare','controls','wind','lab','atlas','smoke','day','repack','audit'))
 p.add_argument('--targets',default=','.join(TARGETS),help='Comma-separated build targets')
 p.add_argument('--source',help='Blender file stem for grid')
 p.add_argument('--tag',default='PlotC',help='Window capture directory name')
 opt=p.parse_args()
 if not opt.tag.isalnum():p.error('Use a short alphanumeric output name')
 P.mkdir(parents=True,exist_ok=True)
 for stage in opt.stages:
  print(datetime.datetime.now(datetime.timezone.utc).isoformat(),stage,flush=True)
  if stage=='build':
   for target in opt.targets.split(','):build(target)
   continue
  if stage=='grid':
   if not opt.source or not opt.source.replace('_','').isalnum():p.error('Specify --source for grid')
   run('climate/project.py',opt.source)
   assert geometry()['scene']==opt.source
   continue
  info=geometry()
  if stage=='compare':
   for region in ('quad','campus'):invoke(tool('wall_check'),C,region,500,P/(region+'.csv'))
  elif stage=='controls':control()
  elif stage=='wind':
   for region,n in [('quad',4500),('campus',2900),('london',2100)]:
    invoke(tool('bench'),C,region,n)
    run('climate/report.py',region)
  elif stage=='lab':
   invoke(tool('Field'),'--qa',C,P/opt.tag)
   run('climate/sensors.py',P/opt.tag)
  elif stage=='atlas':
   invoke(tool('meter'),C,'quad',386,P/'quad_state')
   run('climate/decode.py',P/'quad_state')
   run('climate/sensors.py',P/'quad_state')
   run('tools/link_field.py')
   run('tools/check_fields.py','--numpy')
   run('tools/check_fields.py')
  elif stage=='smoke':
   invoke(tool('solar_day'),C,P/'dayfast',64,1,30,1)
   run('climate/day_pack.py',P/'dayfast','--smoke')
  elif stage=='day':
   invoke(tool('solar_day'),C,P/'day',11264,7,10,5)
   save={'scene':info['scene'],'sha256':info['sha256'],
    'grid':digest(A/'quad.grid'),'walls':digest(A/'quad.walls'),
    'kernels':{x:digest(C/x)for x in ('compute.metal','wall_buffer.hpp','engine.hpp','physics.hpp','solar_day.mm')}}
   (P/'day/geometry.json').write_text(json.dumps(save,indent=2))
   publish()
  elif stage=='repack':publish()
  elif stage=='audit':invoke('node','tools/check_day.mjs')
 print('Complete',', '.join(opt.stages),flush=True)
if __name__=='__main__':main()
