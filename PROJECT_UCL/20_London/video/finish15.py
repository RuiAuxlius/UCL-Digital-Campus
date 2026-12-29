"""Make the phone and horizontal publishing files from the real 3D masters.
Use --proof with the two 960 proxies. Use --check for a read-only full decode.
"""
from pathlib import Path
import json,sys,subprocess as sp,struct,argparse,time
import campus as c,passage as P,refrain as R,letterpress15 as art
F=c.VIDEO;D=c.D;FF=c.FF;W=art.W;L=D/'logs';S=R.SHARE
from credits15 import CREDITS
def chunks(path):
 n=path.stat().st_size;where=0;atoms=[]
 with path.open('rb')as f:
  while where<n:
   f.seek(where);length,name=struct.unpack('>I4s',f.read(8))
   if length==1:length=struct.unpack('>Q',f.read(8))[0]
   if not length:length=n-where
   assert 7<length<=n-where
   atoms.append(name.decode('ascii'));where+=length
 assert atoms.index('moov')<atoms.index('mdat') and where==n
 return atoms
def specs(tall,proof):
 x=R if tall else P
 home=x.W/('960' if proof else '3840')
 rec=P.read(home/'report.json' if proof else L/('film_refrain.json' if tall else 'film_passage.json'))
 src=home/'preview.mp4'if proof else D/rec['file']
 wave=x.W/'mix.wav'
 assert c.digest(src)==rec['sha256'] and rec['frames']==x.LENGTH
 assert rec['master']==P.read(L/'UCL_015.json')['sha256']
 assert c.levels(wave)==rec['mix']['stereo']
 return x,rec,src,wave
def copy(tall,zh,proof,check=False):
 x,r,src,wav=specs(tall,proof)
 root=W/'proof' if proof else S
 root.mkdir(parents=True,exist_ok=True)
 v='UCL 48s'+('' if zh else ' EN') if tall else 'UCL 96s'
 out=root/(v+'.mp4');tmp=W/('encode '+v+'.mp4')
 w,h=(1080,1920)if tall else(1920,1080)
 cmd=['scale=%d:%d:flags=lanczos+accurate_rnd+full_chroma_int:in_color_matrix=bt709:out_color_matrix=bt709:in_range=tv:out_range=tv'%(w,h),'setsar=1','format=yuv420p']
 if tall:
  text=art.track(zh);cmd+=['ass='+text.name]
 gain=round(min(-15.65-r['mix']['stereo']['lufs'],-1.82-r['mix']['stereo']['peak']),3)
 name='UCL / Between Two Gates'
 if tall:name+=' / '+('两扇门之间' if zh else 'A walk through Bloomsbury')
 args=[FF,'-nostdin','-y','-v','error','-threads','2','-i',src,'-i',wav,'-map','0:v:0','-map','1:a:0','-map_metadata','-1','-map_chapters','-1',
    '-metadata','title='+name,'-metadata','artist=PROJECT UCL','-metadata','comment='+CREDITS,
    '-metadata','composer=PROJECT UCL / '+('Refrain' if tall else 'Lanterns'),
    '-filter_threads','2','-vf',','.join(cmd),'-af',f'volume={gain}dB',
    '-c:v','libx264','-threads','3','-crf','18' if not proof else '21','-preset','medium' if not proof else 'veryfast',
    '-profile:v','high','-level:v','4.1','-pix_fmt','yuv420p','-maxrate','14500k','-bufsize','25000k',
    '-g','48','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv',
    '-c:a','aac','-ar','48000','-ac','2','-b:a','256k','-movflags','+faststart',tmp]
 log=W/(v+'.log')
 bind=dict(master=r['master'],frames=x.LENGTH,source=c.digest(src),track=c.digest(wav),titles=c.digest(text)if tall else '',
       name=out.name,shape=[w,h],gain_db=gain,release=c.digest(Path(__file__)))
 rec=W/(v+(' dailies' if proof else '')+'.json')
 prior=P.read(rec)if rec.exists()else {}
 if check or (prior.get('bind')==bind and out.exists() and c.digest(out)==prior['sha256']):
  assert prior['bind']==bind and c.digest(out)==prior['sha256']
  picture=out
 else:
  P.wait_for_view()
  print('Encode',v,'from',src,flush=True)
  sp.run(args,cwd=W,check=True);picture=tmp
 status=c.verify(picture,1920,x.LENGTH,[],log,portrait=tall)
 txt=log.read_text(encoding='utf-8')
 assert all(t in txt for t in ('Video: h264','yuv420p','OpenStreetMap','HSRD-100','Digital Reality Lab')),txt[:750]
 assert status['audio']['peak']<-.79 and -17.3<status['audio']['lufs']<-14.,status
 data=dict(bind=bind,moov=chunks(picture),bytes=picture.stat().st_size,sha256=c.digest(picture),qa=status)
 if picture==tmp:tmp.replace(out)
 if not check:P.store(rec,data)
 else:assert data==prior
 print('Checked',out.name,status['decoded_frames'],round(data['bytes']/1e6,2),'MB',status['audio'],flush=True)
 return data
def plates(proof=False):
 base=W/'proof' if proof else S
 base.mkdir(exist_ok=True)
 out={}
 for key,t in [('Tall',1.91),('Feed',2.70),('Lamp',46.31),('Wide',91.274)]:
  tall=key!='Wide'
  a,r,film,w=specs(tall,proof)
  # The wide movie has end titles at 92.15 s. Choose an adjacent clean frame.
  dest=base/('UCL '+key+'.jpg');art.plate(film,key,t,dest)
  out[key]=dict(time=t,source=c.digest(film),name=dest.name,bytes=dest.stat().st_size,sha256=c.digest(dest))
 return out
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for arg in ('proof','check','covers','phone','wide'):p.add_argument('--'+arg,action='store_true')
 opt=p.parse_args()
 if opt.covers:print(plates(opt.proof));sys.exit()
 series=[(True,True),(True,False),(False,False)]
 if opt.phone:series=series[:2]
 if opt.wide:series=series[-1:]
 records=[copy(k,z,opt.proof,opt.check) for k,z in series]
 if len(series)==3:
  label=W/'proof.json' if opt.proof else L/'Social15.json'
  if opt.check:
   was=P.read(label);assert was['files']==records
   for a in was['covers'].values():assert c.digest(S/a['name'])==a['sha256']
  else:P.store(label,dict(master=records[0]['bind']['master'],files=records,covers=plates(opt.proof)))

