"""In Focus / 逐帧看课间
Both release plates are decoded from the MOVING pictures after compression.
A fresh proxy is rendered independently at the identical centre of exposure.
The browser scales the lower resolution crops. The generator never does.
"""
from pathlib import Path
import os,sys,json,hashlib,subprocess as sp,math,tempfile,argparse,shutil
os.environ['UCL_HALLS16']='1'
import numpy as np
from PIL import Image
import lecture_cameras15 as A, lecture_scout15 as scout, lecture_type15 as typ
import lectures15 as Q
from lecture_cameras15 import T,V,L,W,D,J,PART,key
from pressure import wait_for_view
REPORT=L/'InFocus16.json'
ROOT=T/'focus'
FF=Q.FF
MEDIA='In Focus.html'
LAB=W/'focus'
INDEX=LAB/'proxy.json'
# Shot, left, top in the master image, caption, location. Coordinates
# are multiples of eight to keep all sources on the same chroma grid.
TABLE=[
(6015,1352,272,'红砖拱券','Cruciform Building'),
(6022,1360,352,'穹顶与柱列','Wilkins Building'),
(6037,1328,728,'阅览室挂钟','Donaldson Reading Room'),
(6046,432,592,'电梯旁的系牌','25 Gordon Street'),
(6051,920,576,'讲台与浅碗灯','Jeremy Bentham Room'),
(6063,1864,424,'巷口的招牌','Malet Place'),
(6075,2272,672,'工坊与材料','Institute of Making'),
(6086,1504,624,'大堂和导视','Institute of Education'),
(6092,1352,152,'门楣上的字','Student Centre'),
(6093,1752,632,'阅读台阶','Student Centre'),
(6094,1256,168,'天窗与木扶手','Student Centre'),
(6103,1344,688,'中庭里的地球','Marshgate'),
(6115,1440,264,'剧场灯牌','Bloomsbury Theatre'),
(6121,1392,952,'乐池里的谱架','Orchestra pit'),
(6124,1448,560,'池座与楼座','Bloomsbury Theatre'),
(6125,664,616,'楼座的弧线','Bloomsbury Theatre')]
WINDOW=(1152,768)
def write(p,s,check):
 if check:assert p.read_text('utf8')==s,p
 else:
  q=p.with_suffix('.pending'+p.suffix)
  q.write_text(s,encoding='utf-8')
  q.replace(p)
def save(p,o,check):
 write(p,json.dumps(o,ensure_ascii=False,indent=1)+'\n',check)
def sequence(edit,only=None):
 for n,x,y,zh,en in TABLE:
  r=next(f for f in edit['items']if f['shot']==n)
  if only and key(r)not in only:continue
  t=1+round((r['end']-1)/2)
  zero=r['first']-1+t-1
  assert 0<=zero<A.N and (zero//PART)+1==key(r) and r['taps']==8
  assert x%8==y%8==0 and 0<=x<=3840-WINDOW[0] and 0<=y<=2160-WINDOW[1]
  yield r,t,dict(number=n,chapter=key(r),name=zh,place=en,x=x,y=y,frame=zero+1,
      seconds=round(zero/24,7),lens=r['sha256'],time='%02d′%02d″ %02d'%(zero//1440,zero//24%60,zero%24))
def proxy(edit):
 # Reproduce preview sampling before delivery compression, so H.264
 # degradation of the preview cannot make the released master look better.
 opt=J.load(scout.R)
 assert opt['edit']==J.sha(A.RECORD)
 LAB.mkdir(parents=True,exist_ok=True)
 rows=list(sequence(edit));proof={};short={}
 for engine in ('LondonCamera','London'):
  for campus in (1,10):
   jobs=[]
   for r,t,h in rows:
    k=r['shot']
    if A.east(key(r))!=A.east(campus) or opt['renderer'][str(k)]!=engine:continue
    raw=LAB/f'proxy{k}.png'
    job=A.job(r,t,t,taps=1)
    short[k]=dict(job=job.copy(),source=edit['sources'][A.stage(campus).name]['sha256'],lens=r['sha256'],
       engine=A.binary(engine),frame=h['frame'])
    job.update(path=str(raw));jobs.append(job)
   if not jobs:continue
   q=LAB/f'{engine}-{campus}.json';J.save(q,jobs)
   wait_for_view()
   with q.with_suffix('.log').open('wb')as log:
    sp.run(scout.cmd(engine,campus,960,q),check=True,stderr=log)
 for r,t,row in rows:
  n=r['shot'];i=key(r);tmp=LAB/str(i);tmp.mkdir(exist_ok=True)
  ass=typ.sequence(i,[a for a in edit['items']if key(a)==i],tmp)
  tick=(row['frame']-1)%PART
  grade='scale=in_range=pc:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p,setsar=1,'
  grade+=f'settb=expr=1/24,setpts={tick},'+typ.filters(i,still=n).split(',fade=')[0]
  grade+=',setpts=0,scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24'
  raw=LAB/f'proxy{n}.png';out=LAB/f'work{n}.png'
  sp.run([FF,'-nostdin','-v','error','-y','-threads','1','-framerate','24','-i',raw,
     '-filter_threads','1','-vf',grade,'-frames:v','1','-threads','1',out],check=True,cwd=tmp)
  with Image.open(out)as im:assert im.size==(960,540);im.verify()
  proof[str(n)]=dict(**short[n],raw=J.sha(raw),picture=J.sha(out),title=J.sha(ass),grade=grade)
 assert len(proof)==len(TABLE)
 save(INDEX,dict(edit=J.sha(A.RECORD),renderers=J.sha(scout.R),proof=proof),False)
 print('Recorded',len(proof),'real independent 960 × 540 exposures',flush=True)
def decode(file,frame,x,y,den,dst,thumb=False):
 w,h=WINDOW
 if den==4:
  command=['-i',file]
  vf='null'if thumb else f'crop={w//4}:{h//4}:{x//4}:{y//4}'
 else:
  # Seek at the exact PTS. Require the decoded frame timestamp to agree
  # too, using an input-side seek of at most 48 frames before it and
  # copyts. This also catches an unexpected edit / offset time base.
  t=(frame-1)/24.
  command=['-ss',f'{max(0.,t-1.0):.8f}','-copyts','-i',file]
  vf=f"select='lt(abs(t-{t:.9f}),0.0001)',scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24"
  vf+=f',crop={w//den}:{h//den}:{x//den}:{y//den},setpts=PTS-STARTPTS'
 with tempfile.TemporaryDirectory(dir=LAB)as tmp:
  item=Path(tmp)/'clip.png'
  sp.run([FF,'-v','error','-nostdin','-xerror','-threads','2',*command,'-an','-sn','-dn','-filter_threads','1',
     '-vf',vf,'-frames:v','1','-threads','1','-compression_level','5',item],check=True,timeout=95)
  assert item.is_file(),(file,frame)
  if dst.exists()and J.sha(dst)==J.sha(item):return
  item.replace(dst)
def measure(files):
 with Image.open(files[0])as im:
  assert im.size==(960,540)
  # Check the source crop and its pixel alignment, not just its file size.
  ref=np.array(im.convert('RGB'))
 means=[];low=[]
 for name,den in zip(files[1:],(4,2,1),strict=True):
  with Image.open(name)as im:
   assert im.size==tuple(a//den for a in WINDOW)
   a=np.array(im.convert('L'),dtype=np.float32)
   low.append(a.reshape(48,a.shape[0]//48,72,a.shape[1]//72).mean(axis=(1,3)))
   assert a.std()>4.
   means.append(round(float(a.mean()),3))
 err=[round(float(np.abs(c-low[2]).mean()),4)for c in low[:2]]
 assert err[0]<25 and err[1]<7.5,(files,err,means)
 return dict(means=means,delta=err)
def printset(edit,check,sections=None):
 assignment=J.load(INDEX)
 assert assignment['edit']==J.sha(A.RECORD) and assignment['renderers']==J.sha(scout.R)
 album=[];outputs={};stats={};sources={}
 if sections:
  target=LAB/'tests'
 else:
  target=ROOT
  feature=J.load(Q.REPORT);post=J.load(Q.PUBLISH)
  assert feature['edit']==assignment['edit'] and post['source']==feature['sha256']
  assert post['decode']['decoded_frames']==feature['decode']['decoded_frames']==A.N
  for record,file in [(feature,Q.FEATURE),(post,Q.POST)]:
   assert record['sha256']==J.sha(file)
   sources[file.name]=record['sha256']
 target.mkdir(parents=True,exist_ok=True)
 for r,t,view in sequence(edit,sections):
  i=key(r);n=r['shot'];rec=assignment['proof'][str(n)]
  assert rec['frame']==view['frame']and rec['lens']==view['lens'] and rec['job']==A.job(r,t,t,taps=1)
  folder=W/f'print/3840/{i}'
  if (folder/'cards.ass').is_file():assert J.sha(folder/'cards.ass')==rec['title']
  mini=LAB/f'work{n}.png';assert J.sha(mini)==rec['picture']
  if sections:
   movie=folder/'part3840.mp4';small=folder/'test1920.mp4';frame=(view['frame']-1)%PART+1
   if not small.exists():
    sp.run([FF,'-nostdin','-v','error','-y','-threads','2','-i',movie,'-an','-vf','scale=1920:1080:flags=lanczos',
          '-c:v','libx264','-preset','veryfast','-crf','18','-threads','2',small],check=True)
  else:
   frame=view['frame'];movie=Q.FEATURE;small=Q.POST
   assert feature['parts'][i-1]['take']['sha256']==rec['source']
  files=[target/(str(n)+k+'.png')for k in ('-view','-540','-1080','-2160')]
  if not check:
   for f,s,den in zip(files,[mini,mini,small,movie],[4,4,2,1],strict=True):
    decode(s,frame,view['x'],view['y'],den,f,thumb=f==files[0])
  stats[n]=measure(files)
  with Image.open(mini)as p, Image.open(files[1])as q:
   a=np.array(p);x=view['x']//4;y=view['y']//4
   assert np.array_equal(a[y:y+192,x:x+288],np.array(q))
  outputs.update({f.name:J.sha(f)for f in files});album.append(view)
  print('Read',n,frame,stats[n],flush=True)
 write(target/'frames.js','window.focusUCL='+json.dumps(album,separators=(',',':'),ensure_ascii=False)+';\n',check)
 outputs['frames.js']=J.sha(target/'frames.js')
 rec=dict(edit=assignment['edit'],proxies=J.sha(INDEX),movies=sources,rows=album,files=outputs,checks=stats)
 if not sections:
  assert {row['chapter']for row in album}==set(range(1,13))
  rec['site']={f:J.sha(T/f)for f in [MEDIA,'focus.css','focus.js']}
  save(REPORT,rec,check)
 else:save(LAB/'tests.json',rec,check)
if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('--proxy',action='store_true')
 parser.add_argument('--check',action='store_true')
 parser.add_argument('--chapters',type=int,nargs='+')
 opt=parser.parse_args();edit=A.ready()
 if opt.proxy:proxy(edit)
 else:printset(edit,opt.check,opt.chapters)
