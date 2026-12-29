"""Between Lectures. Twelve 24-second movements, two real Blender campus scenes.
Render directly from moving camera matrices at a native 3,840 by 2,160.
There is no still-image interpolation, upscaling or temporal frame creation.
--draft gives a 960 px proof. --match enables verified draw elision only.
--part N can resume individual chapters. --check reads the entire deliverable.
"""
from pathlib import Path
import subprocess as sp,math,sys,argparse,hashlib,json,time,shutil
import numpy as np
import lecture_cameras15 as A,lecture_ambience15 as sound
import lecture_scout15 as scout,lecture_type15 as typeface
from lecture_cameras15 import J,P,D,V,T,W,L,B,N,PART,RATE,key
import dispatch15 as runs
from pressure import wait_for_view
from finish15 import chunks
c=P.c;FF=c.FF
FEATURE=V/'Between Lectures 4K.mp4'
POST=T/'UCL Between Lectures.mp4'
REPORT=L/'film_lectures.json'
PUBLISH=L/'LecturePost15.json'
def stamp(obj):
 return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def part(i,edit,rows,w,engines,folder,clean=False,software=False):
 wait_for_view()
 folder.mkdir(parents=True,exist_ok=True)
 jobs=[A.job(r,taps=1 if w==960 else None)for r in rows]
 assert len(jobs)==len(engines)and sum(j['last']-j['first']+1 for j in jobs)==PART
 batch=folder/'jobs.json';J.save(batch,jobs)
 title=typeface.sequence(i,rows,folder)
 filters=typeface.filters(i,not clean)
 colour='scale=in_range=pc:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p,setsar=1'
 writer=['-c:v','h264_videotoolbox','-b:v','61120k' if w==3840 else '8870k','-profile:v','high','-realtime','false']
 if A.VENUES and w==3840:
  # Reserve headroom for the square's moving foliage and portico lettering,
  # the sawtooth windows and the red seat repeats. Retain a constant codec.
  rate=(86,96,78,72,78,82,78,76,91,83,80,93)[i-1]
  writer[3]=f'{rate}000k'
  writer+=['-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0','-movflags','+write_colr']
 if software:writer=['-c:v','libx264','-preset','fast','-crf','15'if w==3840 else'18','-threads','3','-profile:v','high']
 params=dict(sources=edit['sources'],rows=stamp(rows),jobs=J.sha(batch),production=J.sha(Path(__file__)),native=runs.stamp(engines),
   title=J.sha(title)if not clean else None,width=w,grade=filters,colour=colour,writer=writer,part=i,binaries=engines)
 manifest=folder/'picture.json';movie=folder/f'part{w}.mp4';tmp=folder/'waiting.mp4'
 if manifest.exists()and movie.exists():
  status=J.load(manifest)
  if status['binding']==params and status['sha256']==J.sha(movie):
   print('Resumed chapter',i,movie,flush=True)
   return movie,status
 wait_for_view()
 start=time.monotonic();print('Begin chapter',i,edit['chapters'][i-1]['name'],flush=True)
 args=[FF,'-v','warning','-nostdin','-y','-f','rawvideo','-pix_fmt','rgba','-s',f'{w}x{w*9//16}','-r','24','-i','pipe:0',
    '-filter_threads','2','-vf',colour+','+filters,*writer,'-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',
    '-color_range','tv','-g','48','-an',tmp]
 def native(file,width,name='London'):return scout.cmd(name,i,width,file)
 runs.encode(args,native,w,batch,engines)
 print('Verifying chapter',i,'in',round(time.monotonic()-start,2),'s',flush=True)
 decoded=c.checked([FF,'-nostdin','-v','error','-xerror','-threads','2','-i',tmp,'-filter_threads','1',
  '-vf','scale=64:36:flags=area','-pix_fmt','gray','-f','rawvideo','pipe:1']).stdout
 proof=np.frombuffer(decoded,'u1').reshape(-1,36,64)
 assert len(proof)==PART and proof.max((1,2)).min()>3
 # Each shot is checked separately, to distinguish a strong architectural
 # cut from an omitted frame or an unintended flash inside a camera move.
 checks=[]
 for r in rows:
  j=r['first']-1-(i-1)*PART;e=j+r['end']
  rgb=proof[j:e].astype('f');bar=rgb.mean((1,2))
  delta=np.abs(np.diff(rgb,axis=0)).mean((1,2))
  test=dict(shot=r['shot'],count=len(rgb),luminance=round(float(bar.mean()),2),
     jump=round(float(np.max(np.abs(np.diff(bar)))),2),max_step=round(float(delta.max()),3),
     min_window=round(float(np.convolve(delta,np.ones(6),'valid').min()),4))
  if test['jump']>9. or test['min_window']<.13 or test['max_step']>18.:print('Inspect',test,flush=True)
  assert test['min_window']>0 and test['max_step']<60.,test
  checks.append(test)
 tmp.replace(movie)
 status=dict(binding=params,measurements=checks,sha256=J.sha(movie),seconds=round(time.monotonic()-start,2))
 J.save(manifest,status);return movie,status
def read_movie(movie,w,markers,folder,edit):
 meta=c.verify(movie,w,N,markers,folder/'readback.log')
 assert meta['audio']['peak']<-.80 and -22< meta['audio']['lufs']<-13
 atoms=chunks(movie)
 assert 'moov'in atoms and 'mdat'in atoms
 cuts={r['first']for r in edit['items']}
 meta['internal_steps']=[i for i in meta['inspect_frames'] if i not in cuts and 17<=i<N-38]
 print('Decoded',movie.name,meta['decoded_frames'],meta['decoded_audio_samples'],meta['audio'],meta['internal_steps'][:20],flush=True)
 return meta
def feature(opt):
 w=960 if opt.draft else 3840;clean=opt.clean
 edit=A.ready()
 path=W/('clean' if clean else 'print')/str(w)
 path.mkdir(parents=True,exist_ok=True);T.mkdir(parents=True,exist_ok=True)
 dst=path/'preview.mp4'if opt.draft else path/'clean.mp4'if clean else FEATURE
 report=path/'report.json' if opt.draft or clean else REPORT
 markers=typeface.notes(edit,path/'cues.txt')
 if opt.check:
  result=J.load(report)
  assert J.sha(dst)==result['sha256'] and J.sha(A.RECORD)==result['edit']
  assert result['mix']['pcm']==J.sha(sound.WAVE) and result['mix']['source']['score']==J.sha(sound.score())
  assert result['chapters']==markers
  assert read_movie(dst,w,markers,path,edit)==result['decode']
  return
 if opt.match and not opt.draft:
  route=scout.choose(edit);mapping=route['renderer']
 else:mapping={str(r['shot']):'LondonCamera'if opt.draft else'London'for r in edit['items']}
 parts=[];telemetry=[]
 for i in range(1,13):
  if opt.part and opt.part!=i:continue
  rows=[r for r in edit['items']if key(r)==i]
  engines=[mapping[str(r['shot'])]for r in rows]
  movie,record=part(i,edit,rows,w,engines,path/str(i),clean,opt.software)
  telemetry.append(dict(section=i,negative=record['sha256'],record=J.sha(movie.parent/'picture.json'),
    engines=engines,clips=record['measurements']))
  parts.append("file '"+str(movie.relative_to(path))+"'")
 if opt.part:return
 audio=sound.mix(edit)
 assert len(parts)==12 and J.load(A.RECORD)==edit
 (path/'print.txt').write_text('\n'.join(parts)+'\n')
 temp=path/'joining.mp4'
 P.assemble(path,sound.WAVE,path/'cues.txt',temp)
 meta=read_movie(temp,w,markers,path,edit)
 labels=typeface.stamps(edit,path if opt.draft or clean else T)
 details=dict(title='Between Lectures',subtitle='课间',file=str(dst.relative_to(D)),resolution=[w,w*9//16],
    edit=J.sha(A.RECORD),sources=edit['sources'],scenes=['UCL_015','UCL_East_002'],camera_test=J.sha(A.CHECK),
    frames=N,fps=RATE,seconds=N/RATE,shots=len(edit['items']),chapters=markers,locations=len(labels),
    cards=sum(bool(typeface.card(r))for r in edit['items'])if not clean else 0,parts=telemetry,
    frames_by_engine={engine:sum(r['end']for r in edit['items']if mapping[str(r['shot'])]==engine)for engine in set(mapping.values())},
    encoded_bytes=temp.stat().st_size,sha256=J.sha(temp),decode=meta,mix=audio)
 temp.replace(dst);J.save(report,details)
 print('Master verified',dst,details['sha256'],flush=True)
def social(check=False):
 info=J.load(REPORT);edit=A.ready()
 path=W/'posting';path.mkdir(exist_ok=True)
 assert info['edit']==J.sha(A.RECORD)and info['sha256']==J.sha(FEATURE)
 assert info['mix']['pcm']==J.sha(sound.WAVE)
 labels=typeface.notes(edit,path/'credits.txt')
 assert labels==info['chapters']
 if check:
  report=J.load(PUBLISH)
  assert report['source']==info['sha256']and J.sha(POST)==report['sha256']
  assert read_movie(POST,1920,labels,path,edit)==report['decode']
  return
 level=info['mix']['stereo']
 gain=min(-15.8-level['lufs'],-1.97-level['peak'])
 tmp=path/'in-progress.mp4';wait_for_view()
 vf='scale=1920:1080:flags=lanczos+accurate_rnd+full_chroma_int:in_color_matrix=bt709:out_color_matrix=bt709:in_range=tv:out_range=tv,setsar=1,format=yuv420p'
 args=[FF,'-nostdin','-v','error','-xerror','-threads','3','-y','-i',FEATURE,'-i',sound.WAVE,'-f','ffmetadata','-i',path/'credits.txt',
    '-map','0:v:0','-map','1:a:0','-map_metadata','2','-map_chapters','2',
    '-filter_threads','2','-vf',vf,'-af',f'volume={gain:.5f}dB',
    '-c:v','libx264','-threads','3','-profile:v','high','-level:v','4.1','-crf','17.5','-preset','fast',
    '-maxrate','16500k','-bufsize','33000k','-g','48','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv',
    '-c:a','aac','-b:a','288k','-ar','48000','-ac','2','-movflags','+faststart',tmp]
 print('Small edition',1920,1080,'volume',gain,'dB',flush=True)
 sp.run(args,check=True)
 q=read_movie(tmp,1920,labels,path,edit)
 assert abs(q['audio']['lufs']-level['lufs']-gain)<.56
 result=dict(source=info['sha256'],sha256=J.sha(tmp),file=str(POST.relative_to(D)),decode=q,gain=gain,bytes=tmp.stat().st_size)
 tmp.replace(POST);J.save(PUBLISH,result)
 print('Posting copy verified',POST,flush=True)
if __name__=='__main__':
 a=argparse.ArgumentParser(description=__doc__)
 for action in ['draft','match','check','clean','software','post']:a.add_argument('--'+action,action='store_true')
 a.add_argument('--part',type=int,choices=range(1,13))
 opt=a.parse_args()
 if opt.post:social(opt.check)
 else:feature(opt)
