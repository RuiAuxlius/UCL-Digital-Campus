"""Local, silent AVFoundation decode on macOS. Check all eyes and both channels.
Read each presentation timestamp and check decoded ALAC against the original
24-bit samples used in the Main 10 conformity check.
"""
from pathlib import Path
import hashlib,json,subprocess as sp,sys,argparse
D=Path(__file__).resolve().parents[1];V=D/'video';S=V/'Campus'
src=Path(__file__).with_name('projector17.mm')
run=D/'tmp/Rooms17/AVScreen';folder=D/'logs/Halls16/AV'
program=Path(__file__)
def sha(f):
 with Path(f).open('rb')as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def read(f):return json.loads(f.read_text())
shows={
 'pilot':(D/'tests/Counterfoil/AV/Test.mov',16,2048,858,10),
 'street':(D/'proofs/Halls/C8/Gordon Street.mp4',216,2048,858,8),
 'oak':(D/'tests/Counterfoil/Early/Woodwind.mp4',72,1080,1920,8),
 'ticket':(V/'C8.mp4',576,2048,858,8),
 'seat':(S/'C8/一张票.mp4',576,1920,804,8),
 'doors':(V/'Doors Open.mp4',576,2048,858,8),
 'release':(S/'Interiors/一张票 · 门里.mp4',576,1920,804,8),
 'ten':(V/'Doors Open Main 10.mov',576,2048,858,10),
 'duet':(S/'Counterfoil/票根.mp4',576,1080,1920,8),
 'seven':(V/'Half Past Seven.mp4',3456,2048,858,8),
 'wide':(V/'Half Past Seven Wide.mp4',3456,3840,1608,8),
 'public':(S/'Half Past Seven/七点半.mp4',3456,1920,804,8),
 'tall':(S/'UCL Between Lectures Tall.mp4',2304,1080,1920,8),
 'album':(S/'UCL Between Lectures.mp4',6912,1920,1080,8),
 'curtain':(S/'Before the Curtain.mp4',1152,1920,804,8)}
def compile():
 run.parent.mkdir(exist_ok=True,parents=True);folder.mkdir(exist_ok=True,parents=True)
 args=['xcrun','clang++','-std=c++17','-O2','-mmacosx-version-min=13.0','-fobjc-arc',
   '-Wno-deprecated-declarations',str(src),'-o',str(run)]
 for framework in ('AVFoundation','Foundation','CoreMedia','CoreVideo','CoreGraphics','AudioToolbox'):
  args.extend(['-framework',framework])
 sp.run(args,check=True,cwd=D)
 record=dict(source=sha(src),tool=sha(program),engine=sha(run))
 (folder/'Screen.json').write_text(json.dumps(record,indent=1)+'\n')
 print(record)
def validate(k,check=False):
 info=read(folder/'Screen.json')
 assert info==dict(source=sha(src),tool=sha(program),engine=sha(run))
 film,n,w,h,bits=shows[k]
 file=folder/(k+'.json')
 if not check:
  raw=sp.check_output([run,film,str(n),str(w),str(h),str(bits)],timeout=max(100,n//3))
  result=json.loads(raw)
 else:result=read(file)['decode']
 print(k,result['video']['frames'],result['audio']['stereo_samples'],result['audio']['offset'],result['video']['pixel_format'],flush=True)
 assert result['name']==film.name and result['playable']
 q=result['video'];a=result['audio']
 assert q['size']==[w,h]and q['frames']==n and q['fps']==24
 assert sum(q['low_bits'])==n*54*128
 assert q['max_luma']>55 and q['min_luma']<229 and q['max_change']>.004
 assert abs(n*2000-a['stereo_samples'])<=2048 and a['offset']<=2048 and a['peak']>1000
 if bits==10:
  ledger=read(D/'tests/Counterfoil/AV/Run.json'if k=='pilot'else folder.parent/'Tracks/Screening.json')
  assert q['pixel_format']=='x420'and all(m>n*8 for m in q['low_bits'])
  assert a['sha256']==ledger['film']['sound']and a['stereo_samples']==n*2000 and a['offset']==0
 else:assert q['pixel_format']=='420v'
 stamp=dict(item=film.relative_to(D).as_posix(),sha256=sha(film),bytes=film.stat().st_size,engine=info,decode=result)
 if check:assert read(file)==stamp
 else:file.write_text(json.dumps(stamp,ensure_ascii=False,indent=1)+'\n')
if __name__=='__main__':
 parser=argparse.ArgumentParser()
 parser.add_argument('--build',action='store_true');parser.add_argument('--check',action='store_true')
 parser.add_argument('items',nargs='*')
 a=parser.parse_args()
 if a.build:compile()
 for key in a.items:validate(key,a.check)
