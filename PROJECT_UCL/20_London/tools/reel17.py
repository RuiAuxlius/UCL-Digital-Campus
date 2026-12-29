"""Show the state of individual Cycles rolls or reproduce one explicit batch.

All operations except 'run' are read-only. The quick count checks sidecars,
dimensions, size, roll, exposure settings and per-roll consistency. 'verify'
also reads the complete image for the SHA-256 comparison. The producer's own
--check handles the .blend, lens and scene dependencies.
"""
import argparse,collections,hashlib,json,os,shlex,struct,subprocess,sys
from pathlib import Path
D=Path(__file__).resolve().parents[1]
DECK=D/'tests/Production16/Batches.json'
NAMES="""
qCombined16 qMovie16 qMovieCheck16 qC8MasterPost qContactC8
qTracks17 qTakes17Pilot qTakes17r qTakes17 qRelease17
qContactDoors qMatinFull qDoorsCut qPlan17 qScope17
qBell17 qMix17 qSevenDI17 qSevenMetal17 qSevenPrint17
qSevenPress17 qFeatureCut qStripFocus17 qStripFilm17 qEveningPremiere17
qMezzaninePilot qWindowsPilot qCirclePilot qPanelPilot qDeskPilot
qMezzanineFull qWindowsFull qCircleFull qPanelFull qDeskFull
qAVBuild qAVSeat qAVDoors qAVLate qCenter17
qBench4k17
qGateOpen17 qGateAll17 qInsertionPlan17 qInsertion17
qOpenPlan17 qOpenDailies17 qOpenPosters17 qOpenFilm17
qOpenFilmWide17 qOpenKit17 qAVOpen17 qAVOpenWide17
qShowProgramme17 qScreenLaunch17 qScreenAll17 qScreenWide17
""".split()
PIN='34138060937c58481865c76cc205d8c40449b6cf54fa21c8c35dc8343579344b'
ROLLS={'C8':('C8/cycles/print',range(1,9)),'Doors':('Interiors/print',(2,4,7)),
       'Open':('Interiors/print',(2,4,7))}
def recipes():
 data=json.loads(DECK.read_text('utf8'))
 table={k:data[k] for k in NAMES}
 raw=json.dumps(table,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()
 if hashlib.sha256(raw).hexdigest()!=PIN:
  raise ValueError('制作清单已改动。请核对 Batches.json 与当前版本，不执行。')
 commands={}
 for key,rows in table.items():
  batch=[]
  for label,line,critical in rows:
   args=shlex.split(line);script=D/args[0]
   if not (label.isalnum() and critical is True and script.is_file()
           and script.resolve()==script and script.suffix=='.py'
           and script.parent in [D/r for r in ('tools','fronts','video','score')]):
    raise ValueError((key,label,script))
   batch.append((label,args))
  commands[key]=batch
 return commands
def summary(nums):
 groups=[]
 for n in nums:
  if not groups or n!=groups[-1][1]+1:groups.append([n,n])
  else:groups[-1][1]=n
 return ','.join(str(a) if a==b else f'{a}–{b}' for a,b in groups)
def frame(path,j,n,deep):
 meta=path.with_suffix('.json')
 if not path.exists() and not meta.exists():return None
 r=json.loads(meta.read_text('utf8'));s=r['state']
 if not (s['shot']==j and s['frame']==n and s['mode']=='print' and s['engine']=='CYCLES'
         and s['depth']==16 and s['dimensions']==[2048,858] and s['spp']==16
         and s.get('bounces',s.get('bounce'))==6 and s['backend']=='METAL'
         and len(r['sha256'])==64 and path.stat().st_size==r['bytes']):
  raise ValueError('记录不符')
 with path.open('rb') as f:
  if f.read(26)!=b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR'+struct.pack('>IIBB',2048,858,16,2):
   raise ValueError('图像格式有变')
  if deep:
   f.seek(0)
   if hashlib.file_digest(f,'sha256').hexdigest()!=r['sha256']:raise ValueError('摘要不符')
 s.pop('frame')
 return json.dumps(s,sort_keys=True),r['sha256'],r['bytes']
def overscan(path,j,n,recipe,deep):
 r=json.loads(path.with_suffix('.json').read_text())
 if 'open_gate'not in r:return None
 g=r['open_gate'];s=g['capture']['state'].copy()
 expected=json.loads(recipe);expected.update(frame=n,dimensions=[2048,1152],mode='open')
 board=s.pop('tallgate')
 if len(board)!=64 or s!=expected or g['scope_lines']!=[147,1005] or not 0<=g['projection_error_px']<.0025:
  raise ValueError('整幅摄影记录有变')
 margin=path.parents[2]/'perforations'/path.parent.name/path.name
 with margin.open('rb')as f:
  if f.read(26)!=b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR'+struct.pack('>IIBB',2048,294,16,2):
   raise ValueError('上下两带格式有变')
  if deep:
   f.seek(0)
   if hashlib.file_digest(f,'sha256').hexdigest()!=g['edges']:raise ValueError('上下两带摘要不符')
 if len(g['edges'])!=64 or len(g['uncompressed_rgb48be'])!=64:raise ValueError('缺少整帧校验')
 return recipe+board,g['uncompressed_rgb48be'],r['bytes']+margin.stat().st_size
def scan(name,deep):
 base,ids=ROLLS[name];done=volume=0;seen=set();bad=[]
 for j in ids:
  folder=D/'tmp/films'/base/('%02d'%j)
  synced=None;miss=[]
  for n in range(1,73):
   path=folder/('F%03d.png'%n)
   try:
    info=frame(path,j,n,deep)
    if info and name=='Open':info=overscan(path,j,n,info[0],deep)
    if info is None:miss.append(n);continue
    recipe,signature,size=info
    if signature in seen:raise ValueError('原帧重复')
    if synced and recipe!=synced:raise ValueError('同镜参数有变')
    synced=recipe;seen.add(signature);done+=1;volume+=size
   except (OSError,ValueError,KeyError,TypeError,AttributeError) as err:
    bad.append((path.relative_to(D),str(err)));miss.append(n)
  print(f'{name:6s} {j:02d}   {72-len(miss):2d}/72   '+('待核 '+summary(miss) if miss else '齐全'),flush=True)
 total=72*len(ids)
 print(f'{done}/{total} 帧   {volume/(1<<30):.2f} GiB   '+('已复算 SHA-256' if deep else '快速清点'))
 for path,issue in bad[:6]:print(path,issue,file=sys.stderr)
 return 1 if bad else 3 if deep and done<total else 0


def execute(name,commands,start):
 import fcntl
 logfile=D/'logs/Reel17'
 logfile.mkdir(exist_ok=True,parents=True)
 with (logfile/'Exclusive.lock').open('a') as lock:
  try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  except BlockingIOError:raise SystemExit('已有一个手动批次在运行。')
  env=dict(os.environ,UCL_HALLS16='1',VECLIB_MAXIMUM_THREADS='1',OPENBLAS_NUM_THREADS='1')
  for k,v in [('UCL_RENDER_RESERVE',30),('UCL_QUEUE_MIB',330),('UCL_WORKING_SET_BYTES',5726633984)]:
   env.setdefault(k,str(v))
  for i,(label,args) in enumerate(commands,start=1):
   if i<start:continue
   print(f'{name} {i}/{len(commands)}   {label}   {shlex.join(args)}',flush=True)
   out=logfile/(name+'-'+label+'.log')
   with out.open('ab') as f:
    f.write(('\n== '+shlex.join(args)+' ==\n').encode());f.flush()
    rc=subprocess.run([sys.executable,'-B','-u',*args],cwd=D,env=env,stdout=f,stderr=subprocess.STDOUT).returncode
   if rc:
    print(f'已停止，第 {i} 项返回 {rc}。请看 {out.relative_to(D)}',file=sys.stderr)
    return rc if rc>0 else 1
 return 0
def main():
 ap=argparse.ArgumentParser(description=__doc__)
 subs=ap.add_subparsers(dest='op')
 for op in ('status','verify'):
  action=subs.add_parser(op);action.add_argument('name',nargs='?',choices=tuple(ROLLS))
 subs.add_parser('list')
 for op in ('show','run'):
  action=subs.add_parser(op);action.add_argument('name',choices=NAMES)
  if op=='run':action.add_argument('--start',type=int,default=1,help='1-based row in show')
 a=ap.parse_args()
 if not a.op or a.op in ('status','verify'):
  result=[scan(name,a.op=='verify')for name in ([getattr(a,'name',None)] if getattr(a,'name',None)else ROLLS)]
  return 1 if 1 in result else max(result)
 table=recipes()
 if a.op=='list':
  for k,rows in table.items():print(f'{k:25} {len(rows):2d}   {rows[0][1][0]}')
  return 0
 seq=table[a.name]
 if a.op=='show':
  for i,(label,args)in enumerate(seq,1):print(f'{i:2d}  {label:23s}  {shlex.join(args)}')
  return 0
 if not 1<=a.start<=len(seq):ap.error('没有这一行')
 return execute(a.name,seq,a.start)
if __name__=='__main__':sys.exit(main())
