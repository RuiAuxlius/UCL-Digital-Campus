"""Review and qualify each camera of Between Lectures, separately per campus.
A measured difference above one 8-bit channel level always switches that
entire shot to the archive path. Unmeasured optics are never accelerated.
"""
import json,sys,math,os,argparse,tempfile,subprocess as sp
import numpy as np
from PIL import Image
import lecture_cameras15 as A
from lecture_cameras15 import J,P,D,B,W,L,stage,key,job,data
from pressure import wait_for_view
R=L/'LectureRenderer15.json'
def frames(row,w,quick):
 n=row['end']
 use=[0.,.5,1.]if quick else [.5]if w==3840 else [0.,.25,.5,.75,1.]
 return [1+round((n-1)*f) for f in use]
def cmd(engine,i,width,jobs):
 return [B/A.binary(engine),'--job',stage(i),B/A.binary('london.metal'),str(width),jobs]
def optical(edit,section,row):
 mark=edit['sources']
 return dict(source=mark[stage(section).name],lens=row,binary=mark['engine'])
def take(edit,rows,w,quick,dest=None):
 if dest is None:dest=W/('scout' if quick else f'compare{w}')
 dest.mkdir(parents=True,exist_ok=True)
 label=dest/'frames.json'
 old=J.load(label)if label.exists()else{}
 out={};index={};earn={}
 for r in rows:
  no=str(r['shot']);codes=frames(r,w,quick)
  out[no]=dict(optical=optical(edit,key(r),r),width=w,images={})
  index[no]=codes
  earn[no]= {'id':r['shot'],'section':key(r),'frames':codes,'count':len(codes),'delta':[]}
 for engine in (['LondonCamera']if quick else['LondonCamera','London']):
  for section in (1,10):
   q=[]
   for row in rows:
    if A.east(key(row))!=A.east(section):continue
    no=str(row['shot']);cache=old.get(no,{})
    eligible=cache.get('optical')==out[no]['optical'] and cache.get('width')==w
    for f in index[no]:
     tag=f'{engine}-{no}-{f:03d}.png';file=dest/tag
     if eligible and file.exists()and J.sha(file)==cache['images'].get(tag):
      out[no]['images'][tag]=cache['images'][tag];continue
     entry=job(row,f,f,taps=1 if quick else None);entry['path']=str(file)
     q.append(entry)
   if not q:continue
   # Keep peak power and memory bounded and provide regular break points.
   count=18 if w==3840 else 138
   for offset in range(0,len(q),count):
    work=q[offset:offset+count]
    tag='%s-%s-%04d'%(engine,stage(section).name,offset)
    jobs=dest/(tag+'.json');J.save(jobs,work);wait_for_view()
    print('Rendering',tag,len(work),'at',w,flush=True)
    with (dest/(tag+'.log')).open('wb')as log:sp.run(cmd(engine,section,w,jobs),stderr=log,check=True)
    for test in work:
     file=A.Path(test['path'])
     with Image.open(file)as im:
      assert im.size==(w,w*9//16);im.verify()
     out[str(test['id'])]['images'][file.name]=J.sha(file)
    J.save(label,{**old,**out})
 if quick:
  J.save(label,{**old,**out})
  for i in sorted(set(map(key,rows))):
   paths=[(dest/f'LondonCamera-{r["shot"]}-{f:03d}.png').name for r in rows if key(r)==i for f in index[str(r['shot'])]]
   listing=dest/f'roll{i:02d}.txt'
   listing.write_text(''.join(f"file '{p}'\n"for p in paths))
   y=len(paths)//3
   sp.run([P.FF,'-nostdin','-threads','1','-v','error','-y','-f','concat','-safe','1','-i',listing,
     '-filter_threads','1','-vf',f'scale=352:198:flags=lanczos,tile=3x{y}:padding=3:color=0x17161a',
     '-frames:v','1','-q:v','2','-threads','1',dest/f'panel{i:02d}.jpg'],check=True)
   print(f'Inspected source files for chapter {i}, {y} moving cameras',flush=True)
  return
 for row in rows:
  no=str(row['shot']);d=earn[no]
  for f in index[no]:
   def picture(binary):
    tag=f'{binary}-{no}-{f:03d}.png';p=dest/tag
    assert J.sha(p)==out[no]['images'][tag]
    with Image.open(p)as im:
     assert im.size==(w,w*9//16)
     return np.asarray(im.convert('RGB'))
   a=picture('London');b=picture('LondonCamera')
   # Compare in strips rather than holding two full int16 framebuffers.
   changed=alerts=peak=0
   for start in range(0,len(a),128):
    delta=np.abs(a[start:start+128].astype('i2')-b[start:start+128]).max(axis=2)
    peak=max(peak,int(delta.max()));alerts+=int((delta>1).sum());changed+=int((delta>0).sum())
   del a,b
   d['delta'].append(dict(frame=f,difference=changed,above=alerts,max=peak))
  d['max']=max(z['max']for z in d['delta'])
  if d['max']>1:print('Use full renderer',d['id'],d['max'],flush=True)
 J.save(label,{**old,**out})
 complete=set(earn)=={str(r['shot'])for r in edit['items']}
 if complete:
  report=dict(edit=J.sha(A.RECORD),width=w,comparison=J.sha(label),tests=earn,
          frames=sum(len(t['delta'])for t in earn.values()),total_pixels=sum(len(t['delta'])for t in earn.values())*w*w*9//16)
  J.save(L/f'LectureCompare{w}.json',report)
  print('Recorded both sets',report['frames'],report['total_pixels'],flush=True)
def compact(edit,rows,w):
 # Two sets of uncompressed 4K pixels need not live alongside the feature.
 # Keep both hashes, exact deltas, and several full resolution controls for
 # framing and title checks. Only files created under this scratch path
 # are temporary. There is no cleanup of prior renders.
 base=W/f'compare{w}';base.mkdir(parents=True,exist_ok=True)
 assert len(rows)==len(edit['items'])
 with tempfile.TemporaryDirectory(dir=W,prefix='compare-')as scratch:
  dest=A.Path(scratch)
  take(edit,rows,w,False,dest)
  report=J.load(L/f'LectureCompare{w}.json')
  assert J.sha(dest/'frames.json')==report['comparison']
  retain=[6011,6014,6021,6022,6025,6034,6037,6057,6076,6085,6091,6103,6121,6126,6127]
  if A.VENUES and w==3840:
   retain+= [6015,6046,6051,6063,6065,6075,6086,6092,6093,6094,6115,6124,6125]
  for row in rows:
   k=row['shot']
   if k in retain:
    f=frames(row,w,False)[len(frames(row,w,False))//2]
    name=f'London-{k}-{f:03d}.png'
    (dest/name).replace(base/name)
    if A.VENUES and w==3840 and report['tests'][str(k)]['max']:
     twin='LondonCamera-'+name.split('-',1)[1]
     (dest/twin).replace(base/twin)
  for x in dest.glob('*.log'):x.replace(base/x.name)
  (dest/'frames.json').replace(base/'frames.json')
def choose(edit):
 reports={};engines={r['shot']:'LondonCamera' for r in edit['items']}
 for w in (640,3840):
  file=L/f'LectureCompare{w}.json';rec=J.load(file)
  assert rec['edit']==J.sha(A.RECORD)and rec['width']==w
  assert rec['comparison']==J.sha(W/f'compare{w}'/'frames.json')
  for row in edit['items']:
   test=rec['tests'][str(row['shot'])]
   assert test['id']==row['shot'] and test['frames']==frames(row,w,False)==[t['frame']for t in test['delta']]
   if max(t['max']for t in test['delta'])>1:engines[row['shot']]='London'
  reports[file.name]=J.sha(file)
 result=dict(edit=J.sha(A.RECORD),references=reports,renderer={str(k):v for k,v in sorted(engines.items())})
 J.save(R,result)
 print('Full renderer on', [k for k,v in engines.items()if v=='London'])
 return result
if __name__=='__main__':
 cli=argparse.ArgumentParser(description=__doc__);cli.add_argument('--quick',action='store_true')
 cli.add_argument('--choose',action='store_true');cli.add_argument('--compact',action='store_true')
 cli.add_argument('--width',choices=[640,3840],type=int,default=640)
 cli.add_argument('--only',type=int,nargs='+')
 opt=cli.parse_args()
 edit=A.ready()
 if opt.choose:choose(edit)
 else:
  rows=[r for r in edit['items'] if not opt.only or key(r)in opt.only]
  assert rows
  if opt.compact:
   assert not opt.quick and not opt.only
   compact(edit,rows,opt.width)
  else:take(edit,rows,opt.width,opt.quick)
