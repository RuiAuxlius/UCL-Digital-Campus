"""Repeat the packaged app's input, stairs, two hinges and climate tests.
Start the actual Metal view at 1,440 pixels with controlled key callbacks.
The render width follows the moving, overlay and stationary presets.
No keyboard events are sent to other applications. The rate reported here
is delivered frames/elapsed time, including missed display refreshes.
"""
from pathlib import Path
import sys,os,json,subprocess as sp,math,re,statistics,plistlib
from pressure import wait_for_view
from staging import digest,load
D=Path(__file__).resolve().parents[1]
A=D/'Explore/UCL London.app/Contents';R=A/'Resources'
X=A/'MacOS/London';WEST=R/'Bloomsbury'
LOG=D/'Explore/inspection/3.8-south.log';REPORT=D/'logs/Laps38.json'
BATCHES=['south','arrivals','drive','sky'];WIDTH=1440
venues='--venues'in sys.argv
if venues:
 BATCHES.append('halls')
 LOG=D/'Explore/inspection/3.9-venues.log';REPORT=D/'logs/Laps39.json'
def playlist(k):return D/'viewer'/('check-'+k+'.json')
def origin():
 a=plistlib.loads((A/'Info.plist').read_bytes())
 b=load(R/'Inputs.json')
 assert a['CFBundleShortVersionString']==('3.9' if venues else '3.8')
 assert b['west']['sha256']==load(D/('logs/UCL_016.json' if venues else 'logs/UCL_015.json'))['sha256']
 return dict(applet=digest(X),resources=digest(R/'Inputs.json'),metal=digest(R/'london.metal'),
       data=b['west']['sha256'],tests={k:digest(playlist(k)) for k in BATCHES})
def sizes(request):
 # Mirrors focus3.hpp::Optics3::choose. A field overlay suppresses
 # the still buffer. The last recorded width depends on the final
 # movement of the camera or gate, not the initial command argument.
 preset=request.get('preset',0)
 travel=(1440,1248,1920)[preset];rest=(2304,1664,2560)[preset]
 return (travel,) if request.get('field') else (travel,rest)
def audit(log):
 results=[];batches=[];solvers={}
 sections=re.split('^=== bench (\\w+) ===$',log,flags=re.M)
 assert sections[1::2]==BATCHES
 for key,body in zip(sections[1::2],sections[2::2],strict=True):
  info=load(playlist(key));names=[r['label']for r in info]
  lines=[t.split()for t in body.splitlines()if t.startswith('lap ')]
  assert [q[1]for q in lines]==names,(key,[q[1]for q in lines])
  checks=[]
  for request,line in zip(info,lines,strict=True):
   label=request['label'];numbers=dict(zip(line[2::2],map(float,line[3::2]),strict=True))
   assert all(math.isfinite(a)for a in numbers.values())
   assert numbers['w'] in sizes(request),(label,numbers['w'],sizes(request))
   assert numbers['frames']>0 and numbers['fps']>0 and numbers['dt']>0
   assert numbers['frames']+numbers['skipped']==numbers['enter']
   if request.get('ground') or key=='south':assert numbers['flying']==0,(key,label,numbers)
   if 'checkSpeed'in request:assert abs(numbers['speed']-request['checkSpeed'])<=.041
   if 'ironPhase'in request:assert 'Malet hinge '+label+' 'in body
   if 'gatePhase'in request:assert 'hinge '+label+' ' in body
   if request.get('field'):
    hit=re.search('^solver '+re.escape(label)+r' • (\d+) updates',body,re.M);assert hit and int(hit[1])>0
    solvers[key+'/'+label]=int(hit[1]);assert numbers['field']!=0
   item=dict(playlist=key,label=label,**numbers)
   results.append(item);checks.append(item)
  rates=[q['fps']for q in checks]
  batches.append(dict(name=key,runs=len(rates),median=round(statistics.median(rates),2),min=min(rates),max=max(rates)))
 more=len(load(playlist('halls')))if venues else 0
 assert len(results)==62+more and len({r['label'] for r in results})==61+more
 assert all('drive/'+s in solvers for s in ('wind','sun','heat'))
 return dict(runs=results,groups=batches,solver=solvers)
def main(check):
 source=origin()
 if not check:
  tmp=LOG.with_suffix('.incoming')
  LOG.parent.mkdir(parents=True,exist_ok=True)
  with tmp.open('wb')as f:
   for key in BATCHES:
    wait_for_view()
    print('Playback',key,flush=True)
    f.write(('\n=== bench '+key+' ===\n').encode());f.flush()
    sp.run([X,'--lap',WEST,R/'london.metal',str(WIDTH),playlist(key),'--climate',R/'Climate'],
       cwd=D,stderr=sp.STDOUT,stdout=f,check=True)
  assert origin()==source
  info=audit(tmp.read_text())
  tmp.replace(LOG)
  table=dict(source=source,readback=digest(LOG),**info)
  REPORT.write_text(json.dumps(table,ensure_ascii=False,indent=1)+'\n')
 result=load(REPORT)
 assert result==dict(source=source,readback=digest(LOG),**audit(LOG.read_text()))
 print(result['groups'],result['solver'])
if __name__=='__main__':main('--check'in sys.argv)
