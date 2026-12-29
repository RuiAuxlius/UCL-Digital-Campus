"""Refrain. Native vertical picture and original 48 s score.
Override the long edge with --width for review proxies. Keep the full 4K
negative free of type. The release copies have their own finishing pass.
"""
from pathlib import Path
from credits15 import chapter_notes
import sys,subprocess as sp,argparse
import passage as A,vertical15 as V
from passage import D,B,DATA,F,FF,c,store,read,wait_for_view
from vertical15 import LENGTH,PART,W,STAGE
SHARE=F/'Share'
CREDITS=[('South Gate','GOWER STREET'),('Darwin Building','DARWIN WALK'),
         ('Institute of Making','MATERIALS LIBRARY'),('Malet Place','TORRINGTON PLACE')]
COUNT=sum(map(len,V.PLAN))
def sources():
 info=read(DATA/'inside.json');sha=read(D/'logs/UCL_015.json')['sha256']
 assert sha==info['sha256']==read(DATA/'interiors.json')['scene_sha256']
 assert read(D/'logs/UCL_015_walk.json')['sha256']==sha
 return V.build(DATA,STAGE)
def native(jobs,width,name='London',rehearse=False):
 return [B/('London015' if rehearse else name),'--portrait',STAGE,B/('london015.metal' if rehearse else 'london.metal'),str(width),jobs]
def scout_stamp(width,preview=False):
 return {**A.scout_stamp(width,preview),'camera':c.digest(STAGE/'edit.json'),'aperture_mm':[20.25,36.]}
def gallery(at,counts):
 s=0
 for n,nb in enumerate(counts):
  output=at/f'panel{n}.jpg'
  vf=f'scale=187:332:flags=lanczos,tile=5x{nb//5}:nb_frames={nb}:padding=3:color=202529'
  sp.run([FF,'-y','-v','error','-threads','2','-start_number',str(s),'-i',at/'%03d.png','-vf',vf,'-q:v','2','-frames:v','1',output],check=True)
  print(output.name,s,s+nb-1,flush=True);s+=nb
def scout(parts,width=640,rehearse=False):
 at=W/'scout';at.mkdir(parents=True,exist_ok=True);labels=[];jobs=[]
 for leg in parts:
  for j in leg:
   for k in range(5):
    t=1+round((j['last']-1)*.25*k)
    name=f"{len(jobs):03d}.png"
    jobs.append({**j,'first':t,'last':t,'seconds':j['seconds']+(t-1)/24.,'path':str(at/name)})
    labels.append((j['id'],t))
 store(at/'select.json',jobs);store(at/'frames.json',labels)
 store(at/'keys.json',[{**j,'taps':1}for j in jobs])
 sp.run(native(at/('keys.json' if rehearse else 'select.json'),width,rehearse=rehearse),check=True)
 store(at/'edit.json',read(STAGE/'edit.json'))
 store(at/'stamp.json',scout_stamp(width,rehearse))
 gallery(at,[5*len(leg)for leg in parts])
def gel(n):
 # A soft toe and a slightly cooler shoulder. Warm practicals remain warm.
 v=['eq=contrast=1.043:brightness=0.003:saturation=1.058']
 if n==0:v+=['fade=t=in:s=0:n=6:color=0x10181c']
 if n==3:v+=['fade=t=out:s=266:n=22:color=0x10181c']
 return v
def mix(report):
 return A.mix(report,W,STAGE,LENGTH,'Refrain')
def publish(report,parts,w,soft,grid=False,chapter=None,draft=False,match=False):
 lab=read(DATA/'interiors.json');render=c.digest(B/'London');shader=c.digest(B/'london.metal')
 edit=c.digest(STAGE/'edit.json');producer='London'
 if grid:
  accelerated=c.digest(B/'LondonCamera')
  for width,num in ((640,COUNT*5),(3840,16)):
   proof=read(D/'logs'/('RefrainVisibility_%d.json'%width))
   assert (proof['control'],proof['candidate'],proof['cameras'])==(render,accelerated,edit)
   assert len(proof['results'])==num and proof['max_error']<=1
  producer='LondonCamera'
 engines=[producer]*4
 if match:
  assert not grid
  engines=A.dispatch15.choose(True,parts,edit)
 if draft:
  assert w<=1920
  parts=[[{**j,'taps':1}for j in leg]for leg in parts]
 digests=[A.dispatch15.stamp(k) for k in engines];temp=W/str(w);temp.mkdir(exist_ok=True)
 audio=mix(report) if not chapter else None;filelist=[]
 if w==3840:
  clearance=read(D/'logs/RefrainClearance.json')
  assert clearance['edit']==edit and clearance['scene']==lab['scene_sha256']
  assert all(not r['contact']and not r['foreground']for r in clearance['cuts'])
 for i,leg in enumerate(parts):
  if chapter and chapter!=i+1:continue
  tag=lab['scene_sha256']+lab['sha256']+digests[i]+shader+edit
  p=A.expose(i,leg,w,temp/str(i+1),tag,soft,engines[i],sys.modules[__name__])
  if chapter:return print('Complete',chapter,p,flush=True)
  filelist.append("file '"+str(p.relative_to(temp))+"'")
 (temp/'print.txt').write_text('\n'.join(filelist)+'\n')
 tmp=temp/'publish.mp4';titlesfile=temp/'labels.txt'
 movie=c.Film('Refrain','Between Two Gates   /   Refrain',2500,0,tuple((i*PART+1,t+' | '+s)for i,(t,s)in enumerate(CREDITS)))
 points=c.chapters(movie,{},1,LENGTH,titlesfile)
 chapter_notes(titlesfile,'Refrain')
 A.assemble(temp,W/'mix.wav',titlesfile,tmp)
 meta=c.verify(tmp,w,LENGTH,points,temp/'readback.log',portrait=True)
 info=dict(title=movie.title,master=lab['scene_sha256'],source=lab['source'],light=lab['sha256'],renderer=render,shader=shader,
            frames=LENGTH,fps=24,width=w*9//16,height=w,seconds=LENGTH/24.,cuts=report,chapters=points,mix=audio,decode=meta,sha256=c.digest(tmp))
 print('Verified',info['sha256'],meta,flush=True)
 dst=SHARE/'Refrain 4K.mp4' if w==3840 else temp/'preview.mp4'
 if w==3840:
  SHARE.mkdir(exist_ok=True)
  info.update(film='refrain',file=str(dst.relative_to(D)),resolution=[w*9//16,w],movie_sha256=info['sha256'],
              chapter_binaries=engines,chapter_sha256=digests,edit=edit)
  store(D/'logs/film_refrain.json',info)
 tmp.replace(dst);store(temp/'report.json',info)
 print(dst,flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for arg in ('scout','software','camera','draft','rehearse','mix','match'):p.add_argument('--'+arg,action='store_true')
 p.add_argument('--width',type=int)
 p.add_argument('--chapter',type=int,choices=(1,2,3,4))
 o=p.parse_args()
 takes,parts=sources()
 if o.scout:scout(parts,o.width or 640,o.rehearse)
 elif o.mix:print(mix(takes))
 else:publish(takes,parts,o.width or (960 if o.draft else 3840),o.software,o.camera,o.chapter,o.draft,o.match)

