"""Assemble the two-format transfer kit and test every member byte for byte."""
from pathlib import Path
import hashlib,sys,json,shutil,zipfile
from zipfile import ZipInfo,ZipFile
from portable15 import sha
D=Path(__file__).resolve().parents[1];T=D/'video/Campus'
from venue_plan16 import logdir
L=logdir(D/'logs')
KIT=T/'UCL Film Kit.zip';REPORT=L/'LectureKit15.json'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def song(check,title='Concertino'):
 p=T/(title+'.m4a');src=D/'score'/p.name
 expected=read(src.with_suffix('.print.json'))['preview_sha256']
 assert sha(src)==expected
 if not check and (not p.is_file() or sha(p)!=expected):
  temp=T/'track.new';shutil.copyfile(src,temp);temp.replace(p)
 assert sha(p)==expected
 return p
def items(check):
 post=read(L/'LecturePost15.json');feature=read(L/'film_lectures.json')
 assert post['source']==feature['sha256'] and feature['frames']==post['decode']['decoded_frames']==6912
 mp4=D/post['file']
 assert sha(mp4)==post['sha256'] and mp4.parent==T
 data=read(L/'LectureGallery15.json')
 assert data['edit']==feature['edit']==sha(L/'LectureCameras15.json')
 covers=[D/f for f,s in data['files'].items()if (D/f).parent==T]
 assert len(covers)==3
 for p in covers:assert sha(p)==data['files'][str(p.relative_to(D))]['sha256']
 track=song(check);short=song(check,'Intermezzo')
 q=read(L/'TallFeature15.json');covers2=read(L/'TallCovers15.json')
 assert q['edit']==covers2['edit']==sha(L/'TallCameras15.json')
 assert q['master']==feature['sources']['West']['sha256'] and q['seconds']==96 and q['frames']==q['decode']['decoded_frames']==2304
 assert q['sources']==feature['sources']
 portrait=D/q['file'];assert portrait.parent==T and sha(portrait)==q['sha256']
 t2=[]
 for file,meta in covers2['covers'].items():
  assert sha(T/file)==meta['sha256'] and meta['pixels']==[1080,1920]
  t2.append(T/file)
 assert len(t2)==2
 etc=[T/f for f in ('发布说明.txt','发布文案.txt','沿途地点.md','Locations.srt','沿途地点.srt','UCL.srt','Shots.csv')]
 for s in etc:
  st=s.read_text(encoding='utf8')
  assert len(st)>180 and '/Users/'not in st and '/tmp/'not in st
  if s.suffix=='.srt':assert st.count(' --> ')==55
  if s.suffix=='.csv':assert len(st.splitlines())==85
 return [mp4,portrait,*covers,*t2,track,short,*etc]
def build(check):
 paths=items(check)
 if not check:
  target=KIT.with_suffix('.draft')
  assert shutil.disk_usage(T).free>sum(p.stat().st_size for p in paths)+1.3e9
  with ZipFile(target,'w')as z:
   for p in paths:
    entry=ZipInfo(p.name,date_time=(2026,12,18,0,0,0))
    entry.create_system=3;entry.external_attr=0o100644<<16;entry.file_size=p.stat().st_size
    with p.open('rb')as raw,z.open(entry,'w')as dst:shutil.copyfileobj(raw,dst,2**20)
 else:target=KIT
 checks={}
 with ZipFile(target,'r')as z:
  assert z.namelist()==[p.name for p in paths]
  for k in paths:
   with z.open(k.name)as raw:
    digest=hashlib.file_digest(raw,'sha256').hexdigest()
   assert digest==sha(k)
   checks[k.name]=digest
 record=dict(file=KIT.name,bytes=target.stat().st_size,sha256=sha(target),contents=checks)
 if check:assert record==read(REPORT)
 else:
  target.replace(KIT);REPORT.write_text(json.dumps(record,indent=1,ensure_ascii=False)+'\n')
 print(len(checks),'files',round(record['bytes']/1e6,1),'MB',record['sha256'])
if __name__=='__main__':
 if '--song'in sys.argv:print(song(False),song(False,'Intermezzo'))
 else:build('--check'in sys.argv)

