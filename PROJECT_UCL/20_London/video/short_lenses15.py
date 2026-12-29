"""Intermezzo. New portrait negatives from the actual 3D trajectories of
Between Lectures. Times are fixed to the place (weather, sounds, passers-by).
The camera can turn, tilt and refocus. The gate is 20.25 × 36 millimetres.
Camera caches are separate and can be discarded without touching the models.
"""
from pathlib import Path
import json,math,sys,numpy as np,subprocess as sp
from contextlib import contextmanager
import lecture_cameras15 as A,lecture_scout15 as source
from lecture_cameras15 import D,V,B,L,P,J,C,T,RATE,BEAT,data,east,job
from pressure import wait_for_view
FF=P.FF;W=D/'tmp/films/Intermezzo';PLAN=W/'negatives'
RECORD=L/'TallCameras15.json';CHECK=L/'TallSafety15.json'
N=2304;PART=288
CHAPTERS=[
 ('The Portico','主庭院'),('Gower Street','上课路上'),('The library','穹顶与书架'),('Lunch hour','课间'),
 ('South Gate','南门与工坊'),('Gordon Square','从书架到台阶'),('UCL East','水岸'),('After class','剧场与回程')]
# Camera in the landscape cut, beats, portrait focal length, pan and tilt,
# window in the native move, and optional bilingual type.
def take(k,b,mm,h=0.,v=0.,start=.48,label='',ev=0.):
 return (k,b,mm,h,v,start,label,ev)
PLAN8=[
 [take(6021,5,27.,0.,1.3,.57),take(6022,4,31.6,.3,4.1,.34),
  take(6024,3,47.,-.5,-3.),take(6025,4,36.,0.,-4.,.73,'Main Quad|主庭院')],
 [take(6012,4,25.,0.,0.,.36,'Ramsay Hall|拉姆齐宿舍'),take(6014,5,20.,-.3,4.,label='Cruciform|十字楼'),
  take(6016,4,21.6,0.,-1.3,label='Grant Museum|格兰特博物馆'),take(6017,3,22.,-15.6,12.6,.41,'Gower Street|高尔街')],
 [take(6031,4,23.5,.3,.25,label='Flaxman Gallery|弗拉克斯曼雕塑廊'),take(6034,3,16.7,.25,0.,.57),
  take(6035,4,27.,.8,0.,label='Main Library|主图书馆'),take(6037,5,23.,0.,3.4,.51,'Donaldson|唐纳森阅览室')],
 [take(6043,3,19.6,1.5,-.5,.53,'Physics|物理与天文系'),take(6046,3,22.,-4.,0.,.43,'Mathematics|数学系'),
  take(6047,2,22.8,-.1,2.),take(6052,3,28.,0.,-1.,.48,'Lower Refectory|校园食堂'),
  take(6055,2,30.,-1.9,-.1),take(6057,3,42.,-.2,-2.,.3,'Japanese Garden|日本花园')],
 [take(6061,3,21.,2.7,3.2,.5,'South Gate|南门'),take(6062,3,23.7,0.,.34,.44),
  take(6066,2,21.,1.5,1.4,.54,'Darwin B40|达尔文讲堂'),
  take(6073,3,20.,-.2,.03,.31,'Science Library|科学图书馆'),take(6076,3,35.,.7,0.,.63,'Institute of Making|材料库与工坊'),
  take(6078,2,40.,-2.91,1.6,.49)],
 [take(6081,2,28.,.5,9.82),take(6083,3,25.5,-1.,0.,.52,'Archaeology|考古图书馆'),
  take(6085,2,20.,-4.6,6.1,.6),take(6086,3,22.7,.5,-1.,.28,'IOE|教育学院'),
  take(6093,3,22.5,.2,1.8,.32,'Student Centre|学生中心'),take(6095,3,12.,-3.7,4.1,.28,'The Bartlett|巴特莱特建筑学院')],
 [take(6101,4,29.,1.,-1.4,.38,'UCL East|东校区'),take(6102,3,23.,4.,3.47,.55,'Marshgate|马什盖特'),
  take(6103,4,16.,.5,.15,.38),take(6104,2,21.,-2.9,-1.,.39),take(6105,3,21.,-2.,.4,.31,'One Pool Street|普尔街一号')],
 [take(6115,4,13.85,2.1,3.15,.71,'Bloomsbury Theatre|布卢姆斯伯里剧院'),take(6121,3,18.6,.45,-.19,.42,'Orchestra Pit|乐池'),
  take(6123,3,21.,-.5,-.6,.42),take(6126,2,42.,1.84,1.42,.46),take(6127,4,31.,.2,2.61,.56)]]
if A.VENUES:
 W=D/'tmp/films/Intermezzo16';PLAN=W/'negatives'
 A.venue_plan16.upright(PLAN8,take)
def stage(i):return PLAN/('East'if east(i)else 'West')
@contextmanager
def workspace():
 # Reuse the tested scene support and spatial checks in this process.
 old=(A.PLAN,A.CHECK,A.RECORD,C.STAGE)
 try:
  A.PLAN,A.CHECK,A.RECORD=PLAN,CHECK,RECORD
  yield
 finally:A.PLAN,A.CHECK,A.RECORD,C.STAGE=old
def build(partial=False):
 original=A.ready();index={r['shot']:r for r in original['items']}
 with workspace():meta={sec:A.support(sec)[2]for sec in (1,10)}
 chapters=[];rows=[];warn=[];cursor=1
 for i,leg in enumerate(PLAN8,1):
  assert sum(t[1]for t in leg)==16 and len(leg)<10
  keys=[]
  for j,(k,beats,mm,h,b,ratio,label,ev)in enumerate(leg,1):
   src=index[k];sec=src['section'];file=A.stage(sec)/src['file']
   assert J.sha(file)==src['sha256'] and src['east']==(i==7)
   no=7000+i*10+j;keys.append(no)
   count=beats*BEAT;begin=round(ratio*(src['end']-count));last=begin+count
   assert 0<=begin<last<=src['end'] and 12.0<=mm<=65.,(k,count,src['end'])
   a=J.triad(np.fromfile(file,'<f4').reshape(-1,36))[begin:last].copy()
   a[:,3]+=math.radians(h);a[:,4]+=math.radians(b)
   assert np.abs(a[:,4]).max()<math.radians(89.9),no
   a[:,6]=mm/10.125;a[:,7]=mm/18.
   raw=J.camera(a);v=J.triad(raw)
   assert np.isfinite(raw).all()and np.max(np.abs(v[:,6]/v[:,7]-16./9))<.000002
   step=J.norm(np.diff(v[:,:3],axis=0));pan=np.degrees(J.norm(J.wrap(np.diff(v[:,3:6],axis=0))))
   if pan.max()>2. or step.max()>(.47 if src['rule'][0]==1980 else .085):warn.append([no,float(pan.max()),float(step.max())])
   out=stage(sec)/f'cam{no}.ucl';raw.tofile(out)
   row={**src,'shot':no,'origin':k,'origin_sha':src['sha256'],'offset':begin,'verse':i,'first':cursor,'end':count,
      'length':round(float(step.sum()),5),'label':label,'file':out.name,'sha256':J.sha(out),
      'seconds':round(src['seconds']+begin/RATE,8),'mm':mm,'lens_travel':0.,'ev':round(src['ev']+ev,5),
      'peak_speed':round(float(step.max())*RATE,5),'peak_turn':round(float(pan.max()),5),'adjustment':[h,b]}
   if 'sharp'in row:
    ray=raw[:,:16].reshape(-1,4,4)[:,:3,3]
    if np.min(J.dot(ray,np.asarray(row['sharp'])-v[:,:3]))<.35:warn.append([no,'focus'])
   rows.append(row);cursor+=count
   meta[10 if src['east'] else 1]['walks'].append(dict(id=no,frames=count,name=src['source'],file=out.name,length=row['length'],jumps=0))
  chapters.append(dict(id=i,name=CHAPTERS[i-1],shots=keys))
 assert cursor==N+1 and len(rows)==len({r['origin']for r in rows})
 for sec,m in meta.items():J.save(stage(sec)/'inside.json',m)
 edit=dict(sources=original['sources'],parent=J.sha(A.RECORD),frames=N,rate=RATE,items=rows,chapters=chapters,warnings=warn)
 print('Portrait cut',len(rows),N,'warnings',warn,flush=True)
 if not partial:assert not warn
 J.save(RECORD,edit);edit=J.load(RECORD)
 with workspace():A.check(edit,partial)
 return edit
def ready():
 m=J.load(RECORD);status=J.load(CHECK)
 assert m['parent']==J.sha(A.RECORD)and m['sources']==A.source_info()
 assert status['edit']==J.sha(RECORD)and not status['alerts']and not m['warnings']
 assert status['samples']==sum(r['end']*r['taps']for r in m['items'])
 assert [i for r in m['items']for i in range(r['first'],r['first']+r['end'])]==list(range(1,N+1))
 for r in m['items']:assert J.sha(stage(r['section'])/r['file'])==r['sha256']
 return m
def native(jobs,sec,width,engine='London'):
 return [B/A.binary(engine),'--portrait',stage(sec),B/A.binary('london.metal'),str(width),jobs]
def review(edit,size=640):
 from PIL import Image
 root=W/('rush'+str(size));root.mkdir(parents=True,exist_ok=True)
 hand=root/'roll.json';old=J.load(hand)if hand.is_file()else{}
 memo={};by={i:[]for i in range(1,9)}
 for sec in (1,10):
  todo=[]
  for r in edit['items']:
   if east(sec)!=r['east']:continue
   k=str(r['shot'])
   stamp=dict(lens=r,source=edit['sources'][stage(sec).name],renderer=edit['sources']['engine'],size=size)
   rec=memo[k]=dict(source=stamp,files={});prior=old.get(k,{})
   for at in [1,1+round((r['end']-1)*.5),r['end']]:
    name=f'{k}-{at:03d}.png';pic=root/name
    by[r['verse']].append(name)
    if prior.get('source')==stamp and pic.is_file()and J.sha(pic)==prior['files'].get(name):
     rec['files'][name]=prior['files'][name];continue
    todo.append(dict(A.job(r,at,at,1 if size<=640 else None),path=str(pic)))
  if todo:
   jobs=root/(stage(sec).name+'.json');J.save(jobs,todo)
   wait_for_view()
   log=jobs.with_suffix('.log');print('Print',size,len(todo),'frames',log.stem,flush=True)
   with log.open('wb')as f:sp.run(native(jobs,sec,size),check=True,stderr=f)
   for req in todo:
    pic=Path(req['path'])
    with Image.open(pic)as image:
     assert image.size==(size*9//16,size);image.verify()
    memo[str(req['id'])]['files'][pic.name]=J.sha(pic)
   J.save(hand,{**old,**memo})
 J.save(hand,memo)
 for i,names in by.items():
  assert len(names)%3==0
  def plate(label,files,cols,tall):
   q=root/f'{label}.txt'
   q.write_text(''.join(f"file '{n}'\n" for n in files))
   w=round(tall*9/16)
   sp.run([FF,'-nostdin','-threads','1','-v','error','-y','-f','concat','-safe','1','-i',q,
      '-filter_threads','1','-vf',f'scale={w}:{tall}:flags=lanczos,tile={cols}x{len(files)//cols}:padding=4:color=0x161515',
      '-frames:v','1','-q:v','1','-threads','1',root/f'{label}.jpg'],check=True)
  plate(f'story{i}',names,3,256)
  plate(f'mid{i}',names[1::3],len(names)//3,352)
 print('Reviewed',sum(len(x)for x in by.values()),'exposures',flush=True)
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--scout',action='store_true');p.add_argument('--check',action='store_true')
 p.add_argument('--width',type=int,default=640);p.add_argument('--partial',action='store_true');args=p.parse_args()
 if args.scout:review(ready(),args.width)
 elif args.check:
  m=ready()
  with workspace():A.check(m)
 else:build(args.partial)
