"""Build the optional WebKit room viewer beside the two locked camera
renderers. Never rebuild an existing camera engine during a desktop upgrade.
"""
from pathlib import Path
import argparse,subprocess as sp,hashlib,json,os,tempfile
from PIL import Image
import numpy as np
import carry17
D=carry17.D;L=carry17.L;V=D/'viewer'
B=V/'build';ENGINE=B/'LondonStudio'
TEST=D/'tmp/Rooms17/WindowTest'
FLAGS=['xcrun','clang++','-std=c++17','-mmacosx-version-min=13.0','-arch','arm64','-fobjc-arc']
a=['Cocoa','WebKit','MetalKit','Metal','AVFoundation','QuartzCore','Foundation','CoreGraphics','CoreText','ImageIO','UniformTypeIdentifiers']
def build(probe=False,check=False):
 src=V/('entry_probe17.mm' if probe else 'London.mm')
 out=TEST if probe else ENGINE
 report=L/('ProbeEngine.json' if probe else 'AppEngine.json')
 out.parent.mkdir(parents=True,exist_ok=True)
 flags=[*FLAGS,'-O1' if probe else '-O3']
 if not probe:flags.extend(['-ffast-math','-DUCL_VENUES_16=1','-DUCL_OPEN_HOUSE=1'])
 for lib in (a[:2]if probe else a):flags+=['-framework',lib]
 srcs=[src,V/'rooms17.hpp'] if probe else [src,*sorted(V.glob('*.hpp')),D.parent/'04_Scripts/motion.mm']
 info=dict(script=carry17.sha(Path(__file__)),source={os.path.relpath(p,D):carry17.sha(p)for p in srcs},flags=flags)
 if check:
  info['sha256']=carry17.sha(out)
  assert json.loads(report.read_text())==info
 else:
  with tempfile.TemporaryDirectory(dir=out.parent,prefix='localtest-')as t:
   target=Path(t)/out.name
   sp.run([*flags,src,'-o',target],check=True)
   executable=sp.check_output(['file',str(target)]).decode();assert 'arm64' in executable
   info['sha256']=carry17.sha(target);target.replace(out)
  report.write_bytes(carry17.serial(info))
 print('Verified' if check else 'Compiled',out.name,info['sha256'])
 return info
def validate(folder):
 doc=json.loads((folder/'native.json').read_text())
 assert len(doc)==6 and [d['site']for d in doc]==['Mezzanine','Mezzanine','Windows','Circle','Circle','Panel']
 assert all(not m['g']and not m['more']and m['wide']>300 and m['high']>180 and m['drawn']>=30000 for m in doc)
 assert doc[0]['entry']==doc[0]['type']=='walk'
 shots=['Mezzanine-0','Windows-0','Circle-1','Circle-3209','Panel-3303']
 assert doc[4]['id']==3209 and doc[5]['id']==3303
 checks={};pixels=[]
 for tag in shots:
  f=folder/(tag+'.jpg');v=np.array(Image.open(f).convert('RGB'),dtype='f')
  assert v.shape[1]>=440 and v.shape[0]>=300
  h,w=v.shape[:2];v=v[h//3:h*2//3,w//4:w*3//4]
  sd=float(np.std(v));mean=float(np.mean(v));pixels.append(v)
  assert sd>6.7 and 5.<mean<248.,(tag,mean,sd)
  checks[f.name]=dict(mean=round(mean,2),sd=round(sd,2),sha256=carry17.sha(f))
 change=float(np.mean(np.abs(pixels[-1]-pixels[-2])))
 assert change>6.,change
 return dict(stats=checks,variants=round(change,2),observations=doc,record=carry17.sha(folder/'native.json'))
def tests(asset,mode,check=False):
 probe=asset!='app'
 evidence=D/'tests/Rooms17'/('Safari-'+mode if probe else 'Mac-3.9')
 cmd=[TEST,carry17.ROOTS[mode],evidence]if probe else [carry17.APP.parent.parent/'MacOS/London','--interior-check',evidence]
 report=L/('Safari-'+mode+'.json'if probe else 'Mac-3.9.json')
 build(probe,True)
 stamps=carry17.sha(L/('Carry-'+mode+'.json'))
 if not check:sp.run(cmd,check=True,cwd=D,timeout=480)
 result=dict(bundle=stamps,executable=carry17.sha(cmd[0]),probe=probe,**validate(evidence))
 if check:assert result==json.loads(report.read_text())
 else:report.write_bytes(carry17.serial(result))
 print(asset,mode,result['variants'],[v['sd']for v in result['stats'].values()])
def mount(res,available=False):
 info=build(False,True)
 root=res/'OpenHouse';source=carry17.ROOTS['print']
 doc=carry17.published()
 if not available:
  root.mkdir(exist_ok=False)
  for path in doc['files']:
   f=source/path
   target=root/path
   target.parent.mkdir(parents=True,exist_ok=True)
   carry17.shutil.copyfile(f,target)
 carry17.verified_tree(root,doc)
 return dict(program=info['sha256'],pages=carry17.sha(L/'Carry-print.json'),eyes=len(doc['plates']),
             size=doc['bytes'],copies=len(doc['files']),materials=doc['materials'])
if __name__=='__main__':
 ap=argparse.ArgumentParser()
 ap.add_argument('target',choices=['desktop','probe','window','app'])
 ap.add_argument('--mode',choices=list(carry17.ROOTS),default='print')
 ap.add_argument('--check',action='store_true')
 opt=ap.parse_args()
 if opt.target in ('desktop','probe'):build(opt.target=='probe',opt.check)
 else:tests(opt.target,opt.mode,opt.check)
