"""Between Lectures · exhibition print with the three venues and Donaldson.
Uses the 016 lens and clearance pass. A previously printed unchanged movement
can enter the edit only after matching the 3D matrix of every frame, the cut,
exposure, temporal integration, titles, grade and original encoded stream.
Supply --fresh for a render entirely against 016. The receipt records the
actual provenance of each movement, even in a mixed-edition assembly.
"""
import os
os.environ['UCL_HALLS16']='1'
import argparse,sys,shutil,tempfile
from pathlib import Path
import lectures15 as Q
from lectures15 import A,J,D,W,L,PART,stamp,scout,typeface
assert A.VENUES
ORIGINAL=D/'logs'
OLD=W.with_name('Lectures')
RETAKES={3,5,9,11,12}
NATIVE=Q.runs.stamp
render=Q.part
spool={}
def glass(names):
 if isinstance(names,str):return NATIVE(A.binary(names))
 return NATIVE([A.binary(e) for e in names])
Q.runs.stamp=glass

def select(i,edit,rows,folder):
 assert i not in RETAKES
 prev=OLD/'print/3840'/str(i)
 movie=prev/'part3840.mp4'
 book=prev/'picture.json'
 if not (movie.is_file() and book.is_file() and (ORIGINAL/'LectureCameras15.json').exists()):return None
 old=J.load(ORIGINAL/'LectureCameras15.json')
 # The original project, rig and negative all have independent checksums.
 expected=J.load(ORIGINAL/'LectureRenderer15.json')
 assert J.sha(ORIGINAL/'LectureCameras15.json')==expected['edit']
 report=J.load(book);bind=report['binding']
 assert bind['sources']==old['sources']
 seq=[r for r in old['items'] if A.key(r)==i]
 assert bind['rows']==stamp(seq) and bind['part']==i and bind['width']==3840
 if seq!=rows:
  print('Revised framing, reprinting',i,flush=True);return None
 if A.east(i) and old['sources']['East']!=edit['sources']['East']:return None
 for n,r in enumerate(rows):
  assert J.sha(A.stage(i)/r['file'])==J.sha(OLD/'negatives'/A.stage(i).name/r['file'])==r['sha256']
  assert expected['renderer'][str(r['shot'])]==bind['binaries'][n]
 assert J.sha(prev/'cards.ass')==bind['title'] and J.sha(prev/'jobs.json')==bind['jobs']
 assert J.load(prev/'jobs.json')==[A.job(r)for r in rows]
 assert bind['grade']==typeface.filters(i,True)
 assert bind['production']=='6c8f9033118d1f5bd402e98cd83ed61d8180ee80ebde753eb096f984253d6440'  # verified pre-016 encoder
 assert J.sha(movie)==report['sha256'] and sum(s['count']for s in report['measurements'])==PART
 assert [s['shot'] for s in report['measurements']]==[r['shot'] for r in rows]
 for p in ('London','LondonCamera','london.metal'):
  assert bind['sources']['engine'][p]==J.sha(A.B/p)
 assert bind['native']==NATIVE(bind['binaries'])
 folder.mkdir(parents=True,exist_ok=True)
 title=typeface.sequence(i,rows,folder)
 if J.sha(title)!=bind['title']:return None
 J.save(folder/'jobs.json',[A.job(r)for r in rows])
 assert J.sha(folder/'jobs.json')==bind['jobs']
 dst=folder/movie.name
 if not dst.is_file() or J.sha(dst)!=report['sha256']:
  tmp=folder/'original.take'
  if tmp.exists():tmp.unlink()
  try:os.link(movie,tmp)
  except OSError:shutil.copyfile(movie,tmp)
  assert J.sha(tmp)==report['sha256']
  tmp.replace(dst)
 report.update(archive=dict(source=str(movie.relative_to(D)),report=J.sha(book),
                 edit=expected['edit'],recheck=J.sha(A.CHECK),assignment=J.sha(ORIGINAL/'LectureRenderer15.json')))
 J.save(folder/book.name,report)
 print('Matched 4K original',i,report['sha256'][:12],flush=True)
 return dst,report

def release(i,edit,rows,w,engines,folder,clean=False,software=False):
 pair=None
 if not (opt.fresh or software or clean or w!=3840 or i in RETAKES):
  pair=select(i,edit,rows,folder)
 if not pair:pair=render(i,edit,rows,w,engines,folder,clean,software)
 neg=pair[1];b=neg['binding'];keep='archive'in neg
 k='East' if A.east(i)else'West'
 engine=b['binaries']
 spool[i]=dict(archive=keep,scene=b['sources'][k]['source'],sha256=b['sources'][k]['sha256'],
               shader=b['sources']['engine']['london.metal'],binary=b['native'],lens=b['rows'],
               engines=engine if keep else[A.binary(x)for x in engine])
 return pair

def receipt(path,check):
 sheet=J.load(path)
 edit=A.ready();by={};sources=set()
 assert sheet['edit']==J.sha(A.RECORD)
 assert sheet['camera_test']==J.sha(A.CHECK)
 assert [v['section'] for v in sheet['parts']]==list(range(1,13))
 for rec in sheet['parts']:
  i=rec['section']
  q=[r for r in edit['items']if A.key(r)==i]
  if not check:
   proof=spool[i];rec.update(take=proof,engines=proof['engines'])
  else:proof=rec['take']
  assert not (i in RETAKES and proof['archive'])
  assert rec['engines']==proof['engines'] and len(q)==len(rec['clips'])
  assert proof['lens']==stamp(q)
  assert rec['negative'] and rec['record'] and len(proof['binary'])==64
  if proof['archive']:
   site='East'if A.east(i)else'West'
   ref=J.load(ORIGINAL/'LectureCameras15.json')['sources'][site]
  else:ref=edit['sources'][A.stage(i).name]
  assert proof['scene']==ref['source'] and proof['sha256']==ref['sha256']
  sources.add(Path(proof['scene']).stem)
  for row,name in zip(q,proof['engines'],strict=True):by[name]=by.get(name,0)+row['end']
 assert sum(by.values())==A.N
 metadata=dict(scenes=sorted(sources),frames_by_engine=by,
      reshot=[r['section']for r in sheet['parts']if not r['take']['archive']],
      production='Native per-frame offline Metal · 24 fps · architectural models and cameras from Blender')
 if check:
  assert all(sheet[k]==v for k,v in metadata.items())
 else:
  sheet.update(metadata);J.save(path,sheet)
 print('Sources',sorted(sources),by,'New movements',metadata['reshot'],flush=True)

def run(args):
 global opt
 opt=args;Q.part=release
 if opt.archive_test:
  edit=J.load(ORIGINAL/'LectureCameras15.json')
  with tempfile.TemporaryDirectory(dir=D/'tmp')as td:
   for i in sorted(set(range(1,13))-RETAKES):
    if (OLD/'print/3840'/str(i)/'picture.json').exists():
     assert select(i,edit,[r for r in edit['items']if A.key(r)==i],Path(td)/str(i))
  return
 if opt.post:Q.social(opt.check);return
 Q.feature(opt)
 if opt.part:return
 report=W/('clean'if opt.clean else'print')/('960'if opt.draft else'3840')/'report.json' if opt.draft or opt.clean else Q.REPORT
 receipt(report,opt.check)
if __name__=='__main__':
 cli=argparse.ArgumentParser(description=__doc__)
 for k in ['draft','match','check','clean','software','post','fresh','archive-test']:cli.add_argument('--'+k,action='store_true')
 cli.add_argument('--part',type=int,choices=range(1,13))
 opt=cli.parse_args()
 if opt.archive_test:
  A.stage=lambda i:OLD/'negatives'/('East'if A.east(i)else'West')
  A.CHECK=ORIGINAL/'LectureSafety15.json'
 run(opt)
